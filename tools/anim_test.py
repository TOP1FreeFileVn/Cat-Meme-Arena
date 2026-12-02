"""Cat animations (Hoạt ảnh tab) in a real browser:  python tools/anim_test.py [out_dir]   (needs python tools/serve.py running)

Makes a custom cat from the smoke-test photo, then fills the four states through the same command the buttons use, with test files built
here from the game's own fixed-cat frames (so no outside art):
  idle   = GIF on a flat green background      -> background keyed out
  attack = GIF that is already transparent     -> kept as is
  hurt   = two separate JPG-like pictures on a gradient (no flat background) -> AI cut-out
  win    = several PNG files in one drop, unsorted names -> sorted by name
Also: a GIF picked as the cat picture becomes the idle animation by itself.
Checks frame counts, fps from the GIF delays, background method, that the frames really are transparent, saving across a reload
(IndexedDB), and takes screenshots of the tab and of a fight.
"""
import base64
import io
import json
import os
import sys
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parent))
import smoke_test as st  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / "out" / "anim")
OUT.mkdir(parents=True, exist_ok=True)
B = os.environ.get("CATARENA_BASE", "http://127.0.0.1:8778/")


def cells(cat, n):
    meta = json.loads((ROOT / "assets" / "cats" / cat / "frames.json").read_text(encoding="utf-8"))
    sheet = Image.open(ROOT / "assets" / "cats" / cat / "frames.webp").convert("RGBA")
    cw, ch = meta["cell"]
    out = []
    for k in range(min(n, meta["count"])):
        out.append(sheet.crop(((k % meta["cols"]) * cw, (k // meta["cols"]) * ch, (k % meta["cols"] + 1) * cw, (k // meta["cols"] + 1) * ch)))
    return out


def durl(data, mime):
    return f"data:{mime};base64," + base64.b64encode(data).decode()


def gif(frames, ms, transparent):
    buf = io.BytesIO()
    if transparent:
        fr = []
        for f in frames:
            p = f.convert("RGBA")
            q = p.convert("RGB").quantize(colors=255)
            mask = p.getchannel("A").point(lambda a: 255 if a < 128 else 0)
            q.paste(255, mask=mask)
            q.info["transparency"] = 255
            fr.append(q)
        fr[0].save(buf, "GIF", save_all=True, append_images=fr[1:], duration=ms, loop=0, transparency=255, disposal=2)
    else:
        fr = []
        for f in frames:
            bg = Image.new("RGB", f.size, (70, 190, 110))
            bg.paste(f, mask=f.getchannel("A"))
            fr.append(bg)
        fr[0].save(buf, "GIF", save_all=True, append_images=fr[1:], duration=ms, loop=0)
    return durl(buf.getvalue(), "image/gif")


def on_gradient(f):
    w, h = f.size
    bg = Image.new("RGB", (w, h))
    px = bg.load()
    for y in range(h):
        for x in range(w):
            px[x, y] = (int(120 + 100 * x / w), int(160 + 60 * y / h), int(220 - 90 * x / w))
    bg.paste(f, mask=f.getchannel("A"))
    buf = io.BytesIO()
    bg.save(buf, "JPEG", quality=90)
    return durl(buf.getvalue(), "image/jpeg")


def png(f):
    buf = io.BytesIO()
    f.save(buf, "PNG")
    return durl(buf.getvalue(), "image/png")


pop, mew, clap = cells("pop_cat", 7), cells("mewing_cat", 10), cells("clap_cat", 6)
FILES = {
    "idle": [gif(pop, 125, False)],                       # 8 fps
    "attack": [gif(clap[:6], 80, True)],                  # 12.5 fps
    "hurt": [on_gradient(mew[0]), on_gradient(mew[5])],
    "win": [png(m) for m in mew[:5]],
}
bad = []
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=st.CHROME) if hasattr(st, "CHROME") else p.chromium.launch(channel="chrome")
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(B + "?q=high")
    pg.wait_for_function("window.CatCustom && window.CatCustom.presets", timeout=120000)
    pg.evaluate("url => { document.getElementById('cutnext').disabled = true; window.CatCustom.run('load_image', {url}) }", st.test_photo())
    pg.wait_for_function("document.getElementById('cutnext').disabled===false", timeout=600000)
    pg.click("#cutnext")
    pg.wait_for_function("window.CatCustom.run('get_state').screen==='card'", timeout=180000)
    pg.click("[data-tab=anim]")
    pg.wait_for_timeout(400)
    pg.screenshot(path=str(OUT / "1_empty.png"))
    want = {"idle": (7, 8, "xoá màu nền"), "attack": (6, 13, "ảnh đã trong suốt"), "hurt": (2, 8, "AI tách nền"), "win": (5, 8, "ảnh đã trong suốt")}
    for state, urls in FILES.items():
        r = pg.evaluate("([state, urls]) => window.CatCustom.run('anim_add', {state, urls})", [state, urls])
        print(state, r)
        n, fps, how = want[state]
        if not r.get("ok") or r["frames"] != n or abs(r["fps"] - fps) > 1 or r["background"] != how:
            bad.append(f"{state}: got {r}, want {n} frames ~{fps} fps via {how}")
    # every frame must be transparent around the cat (corners)
    corners = pg.evaluate("""async () => { const d = await (await import('./src/anim.js')).loadAnim(), o = {};
        for (const [k, s] of Object.entries(d.states)) o[k] = s.frames.map(f => { const g = f.getContext('2d'), W = f.width, H = f.height;
          return [[1, 1], [W - 2, 1], [1, H - 2], [W - 2, H - 2]].map(([x, y]) => g.getImageData(x, y, 1, 1).data[3]); }).flat();
        return o; }""")
    for k, v in corners.items():
        opaque = sum(1 for a in v if a > 60)
        if opaque > len(v) * .1:
            bad.append(f"{k}: {opaque} of {len(v)} corner pixels not transparent")
    pg.wait_for_timeout(600)
    pg.screenshot(path=str(OUT / "2_filled.png"))
    # survives a reload (IndexedDB), only for the same main picture
    pg.reload()
    pg.wait_for_function("window.CatCustom && window.CatCustom.presets", timeout=120000)
    pg.evaluate("document.getElementById('mine') && document.getElementById('mine').click()")
    pg.wait_for_function("window.CatCustom.run('get_state').hasCat", timeout=60000)
    pg.wait_for_timeout(1500)
    got = pg.evaluate("window.CatCustom.run('anim_get')")
    print("after reload:", got)
    if set(got) != set(FILES):
        bad.append(f"after reload got {got}")
    # fight: the clock is paused and stepped, so the screenshots show the animation states
    pg.clock.install()
    pg.clock.pause_at(int(pg.evaluate("Date.now()")) + 1000)
    pg.evaluate("window.CatCustom.run('fight',{id:'pop',seed:5})")
    for k in range(6):
        pg.clock.run_for(1500)
        pg.locator("#courtslot").screenshot(path=str(OUT / f"3_fight_{k}.png"))
    pg.evaluate("window.CatCustom.run('anim_fps',{state:'idle',fps:4})")
    if pg.evaluate("window.CatCustom.run('anim_get').idle.fps") != 4:
        bad.append("fps change not kept")
    pg.evaluate("window.CatCustom.run('anim_clear',{state:'win'})")
    if "win" in pg.evaluate("window.CatCustom.run('anim_get')"):
        bad.append("clear did not remove win")
    # a GIF chosen as the cat picture itself: first frame becomes the main picture, the whole GIF the idle animation
    gp = OUT / "main.gif"
    gp.write_bytes(base64.b64decode(FILES["idle"][0].split(",", 1)[1]))
    pg.clock.resume()
    pg.evaluate("window.CatCustom.go('make')")
    pg.evaluate("document.getElementById('cutnext').disabled = true")
    pg.set_input_files("#file", str(gp))
    pg.wait_for_function("document.getElementById('cutnext').disabled===false", timeout=600000)
    pg.click("#cutnext")
    pg.wait_for_function("(window.CatCustom.run('anim_get').idle||{}).frames===7", timeout=120000)
    print("GIF as the cat picture -> idle:", pg.evaluate("window.CatCustom.run('anim_get')"))
    pg.click("[data-tab=anim]")
    pg.wait_for_timeout(500)
    pg.screenshot(path=str(OUT / "4_gif_main.png"))
    shown = set()                 # the workshop showcase plays the idle animation
    for k in range(10):
        pg.wait_for_timeout(110)
        shown.add(pg.evaluate("(()=>{const g=window.CatCustom.gl;if(!g||!g.show||!g.show[0]||!g.show[0].anim)return -1;return g.show[0].anim.indexOf(g.showCats[0].st)})()"))
    print("showcase idle frames seen:", sorted(shown))
    print("debug show:", pg.evaluate("(()=>{const g=window.CatCustom.gl;return {keys:g&&g.show&&g.show[0]?Object.keys(g.show[0]):null,mode:g&&g.mode,screen:window.CatCustom.run('get_state').screen}})()"))
    if len(shown - {-1}) < 3:
        bad.append(f"showcase does not animate: {shown}")
    if errs:
        bad.append(f"page errors: {errs}")
    b.close()
print("screenshots in", OUT)
print("RESULT:", "PASS" if not bad else "FAIL\n  - " + "\n  - ".join(bad))
sys.exit(1 if bad else 0)

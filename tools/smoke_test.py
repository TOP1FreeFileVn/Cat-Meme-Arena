"""Smoke test of the web game in headless Chrome (Playwright). Run before saying a step is done.

  python -m http.server 8778 --bind 127.0.0.1          (in the project folder, another terminal)
  python tools/smoke_test.py [out_dir] [--mobile]

Checks: no failed requests, no request leaving the project, no page errors, preset cat -> card -> fight -> result,
photo -> cut-out -> idea -> card (power inside the allowed range), share-code round trip. Writes screenshots to out_dir
(default out/smoke). --mobile emulates a mid-range phone (4x CPU slowdown, touch) and prints the cut-out timings.
The test photo is built here from a project cat picture pasted on a striped background, so no extra asset is needed.
"""
import base64
import io
import json
import sys
import time
from pathlib import Path

from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
BASE = "http://127.0.0.1:8778/"
CHROME = "C:/Program Files/Google/Chrome/Application/chrome.exe"


def test_photo() -> str:
    bg = Image.new("RGB", (900, 1200), (60, 120, 90))
    d = ImageDraw.Draw(bg)
    for i in range(-1200, 900, 90):
        d.polygon([(i, 1200), (i + 45, 1200), (i + 1245, 0), (i + 1200, 0)], fill=(200, 170, 120))
    cat = Image.open(ROOT / "assets/cats/pop_cat/000.png").convert("RGBA")
    cat = cat.resize((int(cat.width * 1.3), int(cat.height * 1.3)))
    bg.paste(cat, ((900 - cat.width) // 2, (1200 - cat.height) // 2 + 60), cat)
    buf = io.BytesIO()
    bg.save(buf, "JPEG", quality=88)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def main() -> int:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    mobile = "--mobile" in sys.argv
    out = Path(args[0]) if args else ROOT / "out" / "smoke"
    out.mkdir(parents=True, exist_ok=True)
    fails, errors, outside = [], [], []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME, headless=True,
                              args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
        ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, has_touch=mobile, is_mobile=mobile)
        pg = ctx.new_page()
        if mobile:
            ctx.new_cdp_session(pg).send("Emulation.setCPUThrottlingRate", {"rate": 4})
        pg.on("pageerror", lambda e: errors.append(str(e)[:300]))
        pg.on("response", lambda r: fails.append(f"{r.status} {r.url}") if r.status >= 400 and not r.url.endswith("favicon.ico") else None)
        pg.on("request", lambda r: outside.append(r.url[:120]) if not r.url.startswith((BASE, "data:", "blob:")) else None)
        t0 = time.time()
        pg.goto(BASE, wait_until="load")
        pg.wait_for_timeout(600)
        print(f"page load {time.time() - t0:.1f} s")
        pg.screenshot(path=str(out / "1_home.png"))

        # preset -> card -> fight -> result
        pg.click("#presets [data-id=clap]")
        pg.wait_for_function("window.CatCustom.run('get_state').screen==='card'", timeout=60000)
        pg.wait_for_timeout(900)
        pg.screenshot(path=str(out / "2_card_preset.png"))
        pg.evaluate("window.CatCustom.run('fight',{id:'pop',seed:5})")
        pg.click("#speed")
        pg.click("#speed")
        pg.wait_for_function("document.getElementById('result').className.includes('on')", timeout=180000)
        pg.wait_for_timeout(400)
        pg.screenshot(path=str(out / "3_result.png"))
        print("fight:", pg.inner_text("#rtitle"), "|", pg.inner_text("#rtext"))

        # photo -> cut -> idea -> card
        pg.evaluate("window.CatCustom.go('home')")
        t1 = time.time()
        pg.evaluate("url => { window.CatCustom.run('load_image', {url}) }", test_photo())
        pg.wait_for_function("document.getElementById('cutnext').disabled===false", timeout=600000)
        cut_s = time.time() - t1
        pg.wait_for_timeout(300)
        pg.screenshot(path=str(out / "4_cut.png"))
        t2 = time.time()
        pg.evaluate("window.CatCustom.run('cut_tap',{x:0.1,y:0.1}).then(()=>window.CatCustom.run('cut_undo'))")
        pg.wait_for_function("!document.getElementById('frame').classList.contains('busy')", timeout=120000)
        print(f"first cut-out {cut_s:.1f} s, tap + undo {time.time() - t2:.1f} s")
        pg.click("#cutnext")
        pg.wait_for_timeout(500)
        pg.screenshot(path=str(out / "5_idea.png"))
        t3 = time.time()
        pg.click("#traits [data-k]:nth-child(1)")
        pg.wait_for_function("window.CatCustom.run('get_state').screen==='card'", timeout=180000)
        pg.wait_for_timeout(900)
        pg.screenshot(path=str(out / "6_card.png"))
        st = pg.evaluate("window.CatCustom.run('get_state')")
        print(f"idea -> card {time.time() - t3:.1f} s | {st['name']} | power {st['power']} | code {st['code']}")
        ok_power = 950 <= st["power"] <= 1050
        ok_code = pg.evaluate("c => JSON.stringify(window.CatCustom.decode(c))", st["code"]) == json.dumps(st["cfg"], separators=(",", ":"))
        bad_code = pg.evaluate("window.CatCustom.decode('CAT-ZZZ-ZZZZ')") is None
        b.close()
    problems = []
    if fails:
        problems.append(f"failed requests: {fails[:5]}")
    if errors:
        problems.append(f"page errors: {errors[:5]}")
    if outside:
        problems.append(f"requests outside the project: {sorted(set(outside))[:5]}")
    if not ok_power:
        problems.append(f"power {st['power']} outside 950..1050")
    if not ok_code:
        problems.append("share code does not decode back to the same cat")
    if not bad_code:
        problems.append("a garbage code was accepted")
    print("RESULT:", "PASS" if not problems else "FAIL")
    for x in problems:
        print("  -", x)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())

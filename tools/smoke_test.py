"""Smoke test of the web game in headless Chrome (Playwright). Run before saying a step is done.

  python -m http.server 8778 --bind 127.0.0.1          (in the project folder, another terminal)
  python tools/smoke_test.py [out_dir] [--mobile]

Checks: no failed requests, no request leaving the project, no page errors, preset cat -> card -> fight -> result,
photo -> cut-out -> workshop (stats, look, coins; power inside the allowed range) -> fight, share-code round trip. Writes screenshots to out_dir
(default out/smoke). --mobile emulates a mid-range phone (4x CPU slowdown, touch) and prints the cut-out timings.
The test photos are built here from a project cat picture pasted on a drawn background, so no extra asset is needed.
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


def test_photo(hard: bool = False) -> str:
    """A project cat pasted on a soft two-tone background (normal photo) or on loud stripes (hard photo: the fast
    cut-out model keeps the whole picture, so the game must fall back to the slower one)."""
    bg = Image.new("RGB", (900, 1200), (60, 120, 90))
    d = ImageDraw.Draw(bg)
    if hard:
        for i in range(-1200, 900, 90):
            d.polygon([(i, 1200), (i + 45, 1200), (i + 1245, 0), (i + 1200, 0)], fill=(200, 170, 120))
    else:
        for y in range(1200):
            d.line([(0, y), (900, y)], fill=(70 + y // 20, 110 + y // 30, 120 - y // 40))
        d.rectangle([0, 950, 900, 1200], fill=(120, 96, 78))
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
        pg.evaluate("url => { document.getElementById('cutnext').disabled = true; window.CatCustom.run('load_image', {url}) }", test_photo())
        pg.wait_for_function("document.getElementById('cutnext').disabled===false", timeout=600000)
        cut_s = time.time() - t1
        pg.wait_for_timeout(300)
        pg.screenshot(path=str(out / "4_cut.png"))
        t2 = time.time()
        pg.evaluate("window.CatCustom.run('cut_tap',{x:0.1,y:0.1}).then(()=>window.CatCustom.run('cut_undo'))")
        pg.wait_for_function("!document.getElementById('frame').classList.contains('busy')", timeout=120000)
        print(f"automatic cut-out {cut_s:.1f} s, first tap fix (loads the fix tool) + undo {time.time() - t2:.1f} s")
        share = pg.evaluate("window.CatCustom.run('get_state').kept")
        t3 = time.time()
        pg.click("#cutnext")
        pg.wait_for_function("window.CatCustom.run('get_state').screen==='card'", timeout=180000)
        enter_s = time.time() - t3
        pg.wait_for_timeout(700)
        pg.screenshot(path=str(out / "5_workshop_power.png"))
        t3 = time.time()
        pg.click("#traits [data-k]:nth-child(1)")
        pg.wait_for_function("window.CatCustom.run('get_state').name==='Mèo Ú'", timeout=180000)
        card_s = time.time() - t3
        st = pg.evaluate("window.CatCustom.run('get_state')")
        print(f"cut -> workshop {enter_s:.1f} s, quick style -> new stats {card_s:.1f} s | {st['name']} | power {st['power']} | code {st['code']}")

        # move slots: one move per slot, picking another replaces it, "empty" clears the slot, power stays in range
        pg.click("#moves [data-slot=atk][data-skill=dart]")
        pg.wait_for_function("window.CatCustom.run('get_state').cfg.skills.includes('dart')", timeout=60000)
        pg.click("#moves [data-slot=def][data-skill=ghost]")
        pg.wait_for_function("window.CatCustom.run('get_state').cfg.skills.includes('ghost')", timeout=60000)
        mv1 = pg.evaluate("window.CatCustom.run('get_state')")
        pg.click("#moves [data-slot=atk][data-skill=roar]")
        pg.wait_for_function("window.CatCustom.run('get_state').cfg.skills.includes('roar')", timeout=60000)
        pg.click("#moves [data-slot=def][data-skill='']")
        pg.wait_for_function("!window.CatCustom.run('get_state').cfg.skills.includes('ghost')", timeout=60000)
        mv2 = pg.evaluate("window.CatCustom.run('get_state')")
        pg.wait_for_timeout(400)
        pg.screenshot(path=str(out / "5b_workshop_moves.png"))
        moves_ok = (sorted(mv1["cfg"]["skills"]) == ["dart", "ghost"] and mv2["cfg"]["skills"] == ["roar"]
                    and 950 <= mv1["power"] <= 1050 and 950 <= mv2["power"] <= 1050)
        print(f"move slots: {mv1['cfg']['skills']} (power {mv1['power']}) -> {mv2['cfg']['skills']} (power {mv2['power']})")
        st = mv2

        # look tab: free items apply, a locked item needs coins, buying takes coins
        pg.click("#tabs [data-tab=look]")
        pg.click("#rims [data-id=gold]")
        pg.click("#auras [data-id=fire]")
        pg.click("#accs [data-id=glasses]")
        pg.click("#rims [data-id=rainbow]")           # 150 coins, more than the wallet holds (100 + 5 for the lost test fight): must be refused
        look1 = pg.evaluate("window.CatCustom.run('get_state')")
        pg.click("#rims [data-id=neon]")               # 60 coins: bought
        look2 = pg.evaluate("window.CatCustom.run('get_state')")
        pg.wait_for_timeout(900)
        pg.screenshot(path=str(out / "6_workshop_look.png"))
        pg.click("#tabs [data-tab=id]")
        pg.fill("#say", "Tới công chuyện!")
        pg.wait_for_timeout(300)
        pg.screenshot(path=str(out / "6b_workshop_id.png"))
        look_ok = (look1["look"]["rim"] == "gold" and look1["look"]["aura"] == "fire" and [a["id"] for a in look1["look"]["acc"]] == ["glasses"]
                   and look1["coins"] == st["coins"] and look2["look"]["rim"] == "neon" and look2["coins"] == st["coins"] - 60 and look2["power"] == st["power"])
        print(f"look: {look2['look']['rim']} rim, {look2['look']['aura']} aura, {[a['id'] for a in look2['look']['acc']]}, coins {look1['coins']} -> {look2['coins']}, power {st['power']} -> {look2['power']}")
        pg.evaluate("window.CatCustom.run('fight',{id:'giga',seed:3})")
        pg.wait_for_timeout(2500)
        pg.screenshot(path=str(out / "6c_fight_custom.png"))
        pg.evaluate("window.CatCustom.go('card')")
        st = pg.evaluate("window.CatCustom.run('get_state')")
        ok_power = 950 <= st["power"] <= 1050
        ok_code = pg.evaluate("c => JSON.stringify(window.CatCustom.decode(c))", st["code"]) == json.dumps(st["cfg"], separators=(",", ":"))
        bad_code = pg.evaluate("window.CatCustom.decode('CAT-ZZZ-ZZZZ')") is None

        # hard photo: the fast model fails, the fallback must still find the cat
        pg.evaluate("window.CatCustom.go('home')")
        t4 = time.time()
        pg.evaluate("url => { document.getElementById('cutnext').disabled = true; window.CatCustom.run('load_image', {url}) }", test_photo(hard=True))
        pg.wait_for_function("document.getElementById('cutnext').disabled===false", timeout=600000)
        hard_share = pg.evaluate("window.CatCustom.run('get_state').kept")
        pg.wait_for_timeout(300)
        pg.screenshot(path=str(out / "7_cut_hard.png"))
        print(f"hard photo cut-out {time.time() - t4:.1f} s, keeps {hard_share:.0%} of the picture (normal photo kept {share:.0%})")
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
    if not moves_ok:
        problems.append(f"move slots: got {mv1['cfg']['skills']} power {mv1['power']}, then {mv2['cfg']['skills']} power {mv2['power']}")
    if not look_ok:
        problems.append(f"look / wallet check failed: before {look1['look']} coins {look1['coins']}, after {look2['look']} coins {look2['coins']}")
    for name, v in (("normal", share), ("hard", hard_share)):
        if not 0.08 <= v <= 0.6:
            problems.append(f"{name} photo: the cut keeps {v:.0%} of the picture (the cat is about 25%)")
    print("RESULT:", "PASS" if not problems else "FAIL")
    for x in problems:
        print("  -", x)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())

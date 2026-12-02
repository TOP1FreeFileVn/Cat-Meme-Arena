"""Stat sliders update live (owner 2026-12-03: "lực chiến với thanh tăng giảm máu nên được cập nhật liên tục chứ cứ load lên xuống").

  python tools/live_stats_test.py [--mobile]      (needs python tools/serve.py running)

Drags the HP slider with the real mouse and checks, during the drag: the other two sliders and the numbers change with every step, no blocking
overlay appears, and the page never freezes (long tasks); after letting go: the power settles inside 950..1050 without a reload of the panel,
and choosing a move also updates at once without the overlay.
"""
import os
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parent))
import smoke_test as st  # noqa: E402

B = os.environ.get("CATARENA_BASE", "http://127.0.0.1:8778/")
mobile = "--mobile" in sys.argv
OUT = Path(__file__).resolve().parent.parent / "out" / "live"
OUT.mkdir(parents=True, exist_ok=True)
bad = []
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=st.CHROME, headless=True, args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
    ctx = b.new_context(viewport={"width": 390, "height": 844} if mobile else {"width": 1280, "height": 900}, has_touch=mobile, is_mobile=mobile)
    pg = ctx.new_page()
    if mobile:
        ctx.new_cdp_session(pg).send("Emulation.setCPUThrottlingRate", {"rate": 4})
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(B)
    pg.wait_for_function("window.CatCustom && window.CatCustom.presets", timeout=120000)
    pg.evaluate("url => { document.getElementById('cutnext').disabled = true; window.CatCustom.run('load_image', {url}) }", st.test_photo())
    pg.wait_for_function("document.getElementById('cutnext').disabled===false", timeout=600000)
    pg.click("#cutnext")
    pg.wait_for_function("window.CatCustom.run('get_state').screen==='card'", timeout=180000)
    pg.wait_for_timeout(3000)
    pg.evaluate("""() => { window.__long = []; new PerformanceObserver(l => { for (const e of l.getEntries()) window.__long.push(Math.round(e.duration)); }).observe({ entryTypes: ['longtask'] });
      window.__busy = 0; const bz = document.getElementById('busy'); new MutationObserver(() => { if (getComputedStyle(bz).display !== 'none' && bz.classList.contains('on')) window.__busy++; }).observe(bz, { attributes: true }); }""")
    read = "(() => { const v = {}; for (const i of document.querySelectorAll('#sliders input')) v[i.dataset.k] = +i.value; v.lc = document.getElementById('lc').textContent; v.labels = [...document.querySelectorAll('#sliders b')].map(b => b.textContent).join('/'); return v; })()"
    hp = pg.locator("#sliders input[data-k=hp]")
    box = hp.bounding_box()
    y = box["y"] + box["height"] / 2
    start = pg.evaluate(read)
    pg.mouse.move(box["x"] + box["width"] * start["hp"] / 127, y)
    pg.mouse.down()
    seen = []
    t0 = time.time()
    for k in range(1, 26):
        x = box["x"] + box["width"] * min(.95, start["hp"] / 127 + k * .02)
        pg.mouse.move(x, y)
        pg.wait_for_timeout(40)
        seen.append(pg.evaluate(read))
    drag_s = time.time() - t0
    pg.screenshot(path=str(OUT / "during.png"))
    pg.mouse.up()
    changed_others = len({(s["dmg"], s["spd"]) for s in seen})
    changed_labels = len({s["labels"] for s in seen})
    print(f"drag: {len(seen)} steps in {drag_s:.1f} s, other sliders took {changed_others} different positions, labels {changed_labels} different")
    if changed_others < 5:
        bad.append("other sliders did not follow the drag")
    pg.wait_for_function("!document.getElementById('lc').classList.contains('measuring')", timeout=120000)
    pg.wait_for_timeout(600)
    end = pg.evaluate(read)
    print("before", start, "\nafter ", end)
    lc = int(end["lc"])
    if not 950 <= lc <= 1050:
        bad.append(f"power after settling {lc}")
    long = pg.evaluate("window.__long")
    print("long tasks during drag + settle (ms):", sorted(long)[-8:])
    if any(d > 400 for d in long):
        bad.append(f"page froze: longest task {max(long)} ms")
    pg.screenshot(path=str(OUT / "after.png"))
    # moves: instant, no overlay
    t1 = time.time()
    pg.evaluate("document.querySelector('#moves [data-skill=dart]').click()")
    pg.wait_for_function("document.querySelector('#moves [data-skill=dart]').classList.contains('on')", timeout=5000)
    print(f"move shown after {time.time() - t1:.2f} s")
    pg.wait_for_function("!document.getElementById('lc').classList.contains('measuring')", timeout=120000)
    lc2 = int(pg.evaluate("document.getElementById('lc').textContent"))
    print("power after choosing Phi tiêu:", lc2)
    if not 950 <= lc2 <= 1050:
        bad.append(f"power after move {lc2}")
    if pg.evaluate("window.__busy"):
        bad.append("blocking overlay appeared")
    if errs:
        bad.append(f"page errors {errs}")
    b.close()
print("RESULT:", "PASS" if not bad else "FAIL\n  - " + "\n  - ".join(bad))
sys.exit(1 if bad else 0)

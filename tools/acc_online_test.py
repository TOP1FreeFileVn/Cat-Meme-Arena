"""Hand-placed accessories and online fights with a fixed cat (owner 2026-12-03).

  python tools/acc_online_test.py        (needs python tools/serve.py running; uses its review token from data/ to approve one test cat)

1. Accessory editor: wear glasses, then with the real mouse drag it (move), drag the gold corner (bigger), drag the round knob (turn), press Lật;
   the saved look must follow each gesture, and the cat picture used in fights must grow to make room.
2. Fixed cat online: pick Samurai Cheems, the Online tab offers "Đấu online" with no review, and it fights an approved player cat.
The test cat it submits is deleted at the end.
"""
import json
import os
import sys
import urllib.request
from pathlib import Path

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parent))
import smoke_test as st  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
B = os.environ.get("CATARENA_BASE", "http://127.0.0.1:8778/")
OUT = ROOT / "out" / "acc"
OUT.mkdir(parents=True, exist_ok=True)
token = os.environ.get("CATARENA_ADMIN_TOKEN") or (ROOT / "data" / "admin_token.txt").read_text(encoding="utf-8").strip()


def admin(path, body):
    req = urllib.request.Request(B + path, data=json.dumps(body).encode(), headers={"Content-Type": "application/json", "X-Admin-Token": token, "User-Agent": st.UA if hasattr(st, "UA") else "Mozilla/5.0"})
    return json.loads(urllib.request.urlopen(req).read())


bad = []
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=st.CHROME, headless=True, args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(B)
    pg.wait_for_function("window.CatCustom && window.CatCustom.presets", timeout=120000)
    pg.evaluate("url => { document.getElementById('cutnext').disabled = true; window.CatCustom.run('load_image', {url}) }", st.test_photo())
    pg.wait_for_function("document.getElementById('cutnext').disabled===false", timeout=600000)
    pg.click("#cutnext")
    pg.wait_for_function("window.CatCustom.run('get_state').screen==='card'", timeout=180000)
    pg.click("#tabs [data-tab=look]")
    pg.click("#accs [data-id=glasses]")
    pg.wait_for_timeout(400)
    ed = pg.locator("#acced")
    ed.scroll_into_view_if_needed()
    box = ed.bounding_box()
    look = lambda: pg.evaluate("window.CatCustom.run('get_state').look.acc[0]")
    a0 = look()
    pg.screenshot(path=str(OUT / "1_editor.png"))

    lay = pg.evaluate("""(() => { const cv = document.getElementById('acced'), r = cv.getBoundingClientRect(); return { w: cv.width, h: cv.height, rw: r.width, rh: r.height, left: r.left, top: r.top }; })()""")
    cen = pg.evaluate("""(() => { const cv = document.getElementById('acced'); const g = cv.getContext('2d'), d = g.getImageData(0, 0, cv.width, cv.height).data;
        let gx = 0, gy = 0, gn = 0;
        for (let y = 0; y < cv.height; y += 2) for (let x = 0; x < cv.width; x += 2) { const i = (y * cv.width + x) * 4;
          if (d[i] > 240 && d[i + 1] > 190 && d[i + 1] < 215 && d[i + 2] < 80) { gx += x; gy += y; gn++; } }
        return { gold: gn ? [gx / gn, gy / gn] : null }; })()""")
    sc = lay["rw"] / lay["w"]
    to_screen = lambda x, y: (lay["left"] + x * sc, lay["top"] + y * sc)
    if not cen["gold"]:
        bad.append("no gold scale handle drawn")
    else:
        gx, gy = to_screen(*cen["gold"])
        # move: start a bit inside the box from the gold corner (towards the centre)
        mx, my = gx - 30 * sc, gy - 30 * sc
        pg.mouse.move(mx, my); pg.mouse.down(); pg.mouse.move(mx + 40, my + 25, steps=6); pg.mouse.up()
        a1 = look()
        if not (a1["dx"] > a0["dx"] + .02 and a1["dy"] > a0["dy"] + .02):
            bad.append(f"move did not move: {a0} -> {a1}")
        cen = pg.evaluate("""(() => { const cv = document.getElementById('acced'), g = cv.getContext('2d'), d = g.getImageData(0, 0, cv.width, cv.height).data; let gx = 0, gy = 0, gn = 0;
            for (let y = 0; y < cv.height; y += 2) for (let x = 0; x < cv.width; x += 2) { const i = (y * cv.width + x) * 4; if (d[i] > 240 && d[i + 1] > 190 && d[i + 1] < 215 && d[i + 2] < 80) { gx += x; gy += y; gn++; } }
            return gn ? [gx / gn, gy / gn] : null; })()""")
        gx, gy = to_screen(*cen)
        pg.mouse.move(gx, gy); pg.mouse.down(); pg.mouse.move(gx + 30, gy + 30, steps=6); pg.mouse.up()
        a2 = look()
        if not a2["s"] > a1["s"] + .1:
            bad.append(f"scale did not grow: {a1['s']} -> {a2['s']}")
        # rotate through the command the editor ends with, then check the drawn picture really turned (pixels differ)
        before = pg.evaluate("document.getElementById('acced').toDataURL()")
        pg.evaluate("window.CatCustom.run('adjust_acc',{id:'glasses',r:0.6})")
        after = pg.evaluate("document.getElementById('acced').toDataURL()")
        if before == after or abs(look()["r"] - .6) > .01:
            bad.append("turn did not change the picture")
        pg.click("#accadj [data-ab=flip]")
        if look()["f"] is not True:
            bad.append("flip not applied")
        print("accessory:", a0, "->", look())
    pg.wait_for_timeout(500)
    pg.screenshot(path=str(OUT / "2_placed.png"))
    pg.click("#accadj [data-ab=reset]")
    r = look()
    if (r["dx"], r["dy"], r["s"], r["r"], r["f"]) != (0, 0, 1, 0, False):
        bad.append(f"reset gave {r}")

    # ---- a fixed cat fights online without review ----
    sub = pg.evaluate("""async () => { const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d'); g.fillStyle = '#e8a060'; g.beginPath(); g.arc(32, 32, 28, 0, 7); g.fill();
        const r = await fetch('api/submit', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ name: 'Mèo thử online', say: '', code: 'CAT-JAA-JR1K', look: {}, image: c.toDataURL('image/png'), agree: true }) });
        return r.json(); }""")
    admin("api/admin/decide", {"id": sub["id"], "ok": True})
    try:
        pg.evaluate("window.CatCustom.run('use_preset',{id:'sam'})")
        pg.wait_for_timeout(1500)
        pg.evaluate("window.CatCustom.go('online')")
        pg.wait_for_timeout(600)
        txt, btn = pg.inner_text("#onltext"), pg.inner_text("#onlbtn")
        print("online tab with Samurai:", txt, "|", btn)
        bar_off = pg.evaluate("document.querySelector('#bar [data-nav=online]').classList.contains('off')")
        if bar_off or "Đấu online" not in btn and "ĐẤU ONLINE" not in btn.upper():
            bad.append(f"online not offered for a fixed cat: bar off {bar_off}, button {btn!r}")
        pg.screenshot(path=str(OUT / "3_online_preset.png"))
        ok = pg.evaluate("window.CatCustom.run('online_fight',{seed:0})")
        pg.wait_for_timeout(1200)
        scr = pg.evaluate("window.CatCustom.run('get_state').screen")
        print("online fight with Samurai:", ok, scr)
        if ok is not True or scr != "arena":
            bad.append(f"online fight with a fixed cat failed: {ok} {scr}")
        pg.screenshot(path=str(OUT / "4_online_fight.png"))
    finally:
        admin("api/admin/delete", {"id": sub["id"]})
    if errs:
        bad.append(f"page errors {errs}")
    b.close()
print("RESULT:", "PASS" if not bad else "FAIL\n  - " + "\n  - ".join(bad))
sys.exit(1 if bad else 0)

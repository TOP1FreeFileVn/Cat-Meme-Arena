"""Reporting and blocking online cats:  python tools/report_test.py        (needs python tools/serve.py running)

Submits and approves one test cat, fights it with a fixed cat, reports it with the real buttons, adds two more reports from other addresses
(127.0.0.2, 127.0.0.3) and checks the cat left the online list and waits for review with the reasons shown; approving clears the reports;
blocking hides it from this player. The test cat is deleted at the end.
"""
import http.client
import json
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parent))
import smoke_test as st  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
token, bad = (ROOT / "data" / "admin_token.txt").read_text(encoding="utf-8").strip(), []


def call(method, path, body=None, src="127.0.0.1", admin=False):
    c = http.client.HTTPConnection("127.0.0.1", 8778, source_address=(src, 0), timeout=20)
    c.request(method, path, json.dumps(body) if body is not None else None, {"Content-Type": "application/json", **({"X-Admin-Token": token} if admin else {})})
    return json.loads(c.getresponse().read())


def want(name, got, exp):
    print(f"{name}: {got}")
    if got != exp:
        bad.append(f"{name}: got {got}, want {exp}")


with sync_playwright() as p:
    b = p.chromium.launch(executable_path=st.CHROME, headless=True, args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
    pg = b.new_page(viewport={"width": 390, "height": 844})
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto("http://127.0.0.1:8778/")
    pg.wait_for_function("window.CatCustom && window.CatCustom.presets")
    call("POST", "/api/admin/reset_limits", {"go": 1}, admin=True)
    sub = pg.evaluate("""async () => { const c = document.createElement('canvas'); c.width = c.height = 64; c.getContext('2d').fillRect(8, 8, 48, 48);
        return (await fetch('api/submit', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ name: 'Mèo thử báo cáo', code: 'CAT-JAA-JR1K', look: {}, image: c.toDataURL(), agree: true }) })).json(); }""")
    i = sub["id"]
    state = lambda: next((s for s in ("pending", "approved", "rejected") for x in call("GET", f"/api/admin/pending?state={s}", admin=True)["items"] if x["id"] == i), None)
    others = []
    try:
        call("POST", "/api/admin/decide", {"id": i, "ok": True}, admin=True)
        others = [x["id"] for x in call("GET", "/api/online") if x["id"] != i]
        pg.evaluate("ids => localStorage.setItem('catblock', JSON.stringify(ids))", others)            # so the fight picks the test cat
        pg.evaluate("window.CatCustom.run('use_preset',{id:'pop'})")
        pg.wait_for_timeout(1200)
        want("online fight starts", pg.evaluate("window.CatCustom.run('online_fight',{seed:0})"), True)
        pg.wait_for_timeout(800)
        pg.click("#oppreport")
        pg.screenshot(path=str(ROOT / "out" / "report.png"))
        pg.click("#oppwhy .chip")
        pg.wait_for_timeout(600)
        want("after one report", state(), "approved")
        call("POST", "/api/report", {"id": i, "reason": "x"})            # same address again: must not count
        want("same person twice", state(), "approved")
        call("POST", "/api/report", {"id": i, "reason": "Nội dung không phù hợp"}, src="127.0.0.2")
        call("POST", "/api/report", {"id": i, "reason": "Không phải ảnh mèo"}, src="127.0.0.3")
        want("after three people", state(), "pending")
        want("gone from online", i in [x["id"] for x in call("GET", "/api/online")], False)
        it = next(x for x in call("GET", "/api/admin/pending?state=pending", admin=True)["items"] if x["id"] == i)
        want("reviewer sees the reasons", it["reports"], "Có người trong ảnh · Nội dung không phù hợp · Không phải ảnh mèo")
        call("POST", "/api/admin/decide", {"id": i, "ok": True}, admin=True)
        want("approved again", state(), "approved")
        pg.click("#oppblock")
        want("blocked: no one left to fight", pg.evaluate("window.CatCustom.run('online_fight',{seed:0})"), False)
        pg.evaluate("window.CatCustom.run('fight',{id:'clap'})")
        want("buttons hidden in an ordinary fight", pg.evaluate("document.getElementById('oppmod').hidden"), True)
    finally:
        call("POST", "/api/admin/delete", {"id": i}, admin=True)
    if errs:
        bad.append(f"page errors {errs}")
    b.close()
print("RESULT:", "PASS" if not bad else "FAIL\n  - " + "\n  - ".join(bad))
sys.exit(1 if bad else 0)

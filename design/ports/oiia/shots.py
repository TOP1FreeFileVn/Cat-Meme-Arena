"""Screenshots of an OIIA Cat fight in three.js (?q=high) and in the 2D fallback (?gl=0): one shot per interesting moment.

  python design/ports/oiia/shots.py [base url] [out dir]
"""
import os
import sys

from playwright.sync_api import sync_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("CATARENA_BASE", "http://127.0.0.1:8778/")
OUT = sys.argv[2] if len(sys.argv) > 2 else "out/oiia_shots"
os.makedirs(OUT, exist_ok=True)
STATE = """(()=>{const S=window.CatCustom.__sim();if(!S)return null;const f=S.f.find(f=>f.o&&f.o.k==='oiia');if(!f)return null;const o=f.o;
  return {t:S.t,over:S.over,st:o.st,mv:o.mv,pt:o.pt,ech:o.ech.length,young:o.ech.some(q=>q.age<.2&&Math.hypot(q.x-q.fx,q.y-q.fy)>1),infV:o.infV}})()"""
WANT = [("split", lambda s: s["young"]), ("near_charge", lambda s: s["st"] == "charge" and s["mv"] == 0 and s["pt"] > .4),
        ("near_spin", lambda s: s["st"] == "active" and s["mv"] == 0), ("infect_charge", lambda s: s["st"] == "charge" and s["mv"] == 2 and s["pt"] > .5),
        ("infect_spin", lambda s: s["st"] == "active" and s["mv"] == 2), ("infect_hit", lambda s: s["infV"] > .2), ("echoes", lambda s: s["ech"] >= 4 and s["st"] == "idle")]
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="C:/Program Files/Google/Chrome/Application/chrome.exe", headless=True, args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
    for gl in ("1", "0"):
        pg = b.new_page(viewport={"width": 1366, "height": 768}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(f"{BASE}?q=high&gl={gl}"); pg.wait_for_function("window.CatCustom && window.CatCustom.presets")
        pg.evaluate("window.CatCustom.run('use_preset',{id:'oiia'})"); pg.wait_for_timeout(1200)
        got = set()
        for seed in (3, 5, 8):
            pg.evaluate(f"window.CatCustom.run('fight',{{id:'giga',seed:{seed}}})")
            for _ in range(900):
                s = pg.evaluate(STATE)
                if s and s["over"] >= 0:
                    break
                if s:
                    for name, ok in WANT:
                        if name not in got and ok(s):
                            pg.screenshot(path=f"{OUT}/gl{gl}_{name}.png"); got.add(name)
                if len(got) == len(WANT):
                    break
                pg.wait_for_timeout(40)
            if len(got) == len(WANT):
                break
        print("gl", gl, "shots", sorted(got), "errors", errs[:3]); pg.close()
    b.close()

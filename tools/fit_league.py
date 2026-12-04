"""Balance the 35 league rivals (src/league.js) with real fights and write their stats into the STATS line there.

  python tools/fit_league.py      (server on 8778 must be running; run again after changing the fight rules or RIVALS)
The measured power climbs from 870 (first rival, easy) to 1045 (last one); 1000 = wins half its fights against the standard cats.
"""
import json
import re
from pathlib import Path

from playwright.sync_api import sync_playwright

import smoke_test as st

F = Path(__file__).resolve().parent.parent / "src" / "league.js"
JS = """w=>{const C=CatCustom,r=C.league.rival(w),goal=w<7?870+w*15:965+80*(w-7)/27;let lo=.6,hi=1.6,best=null;
 for(let i=0;i<11;i++){const m=(lo+hi)/2,c={hp:r.w[0],dmg:r.w[1],spd:r.w[2],skills:[...r.cfg.skills]};C.normalize(c,null,1000*m);const lc=C.measured(c);
  if(!best||Math.abs(lc-goal)<Math.abs(best.lc-goal))best={s:[c.hp,c.dmg,c.spd],lc:Math.round(lc),goal:Math.round(goal)};if(lc<goal)lo=m;else hi=m}return best}"""

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=st.CHROME)
    pg = b.new_page()
    pg.goto("http://127.0.0.1:8778/?gl=0")
    pg.wait_for_function("window.CatCustom&&window.CatCustom.presets")
    out = []
    for w in range(35):
        out.append(pg.evaluate(JS, w))
        print(w, out[-1], flush=True)
    b.close()
t = F.read_text(encoding="utf-8")
t, n = re.subn(r"const STATS = .*;", lambda _: "const STATS = " + json.dumps([o["s"] for o in out], separators=(",", ":")) + ";", t)
assert n == 1
F.write_text(t, encoding="utf-8", newline="\n")
print("worst miss", max(abs(o["lc"] - o["goal"]) for o in out))

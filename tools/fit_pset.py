"""Recompute PSET in index.html: how far the power formula is off for each set of moves, so the first measurement usually lands in range.

  python tools/fit_pset.py [--new]     (server on 8778 must be running; run after tools/fit_cat_power.py whenever the fight rules change)

--new: only the sets that are not in PSET yet (after adding moves or passives on top of unchanged rules); the rest keep their value.
"""
import json
import re
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

import smoke_test as st

F = Path(__file__).resolve().parent.parent / "index.html"
JS = """async k=>{const C=CatCustom;let z=0;const W=[[34,33,33],[55,25,20],[20,55,25],[25,20,55]];
 for(const[hp,dmg,spd]of W){const c={hp,dmg,spd,skills:k?k.split('+'):[]};await C.settle(c);z+=Math.log(C.power(c)/1000)-Math.log(C.measured(c)/1000)/3}return Math.exp(z/W.length)}"""

t = F.read_bytes().decode("utf-8")
old = json.loads(re.search(r"const PSET=(\{.*?\});", t)[1])
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=st.CHROME)
    pg = b.new_page()
    pg.goto("http://127.0.0.1:8778/?gl=0")
    pg.wait_for_function("window.CatCustom&&window.CatCustom.presets")
    sl = pg.evaluate("CatCustom.SLOTS")
    keys = set(old) | {"+".join(sorted(x for x in (a, d, ps) if x)) for a in ["", *sl["atk"]["o"]] for d in ["", *sl["def"]["o"]] for ps in ["", *sl.get("pas", {"o": []})["o"]]}
    pg.set_default_timeout(0)
    new = {k: old[k] if "--new" in sys.argv and k in old else round(pg.evaluate(JS, k), 3) for k in sorted(keys)}
    b.close()
t = F.read_bytes().decode("utf-8")            # read again: the file may have been edited while the fights ran
t, n = re.subn(r"const PSET=\{.*?\};", lambda _: "const PSET=" + json.dumps(new, separators=(",", ":")) + ";", t)
assert n == 1
F.write_bytes(t.encode("utf-8"))
print(len(new), "sets, from", min(new.values()), "to", max(new.values()))

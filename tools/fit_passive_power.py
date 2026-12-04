"""Fit the power coefficients of the passives only, leaving the rest of PW in index.html untouched.

  python tools/fit_passive_power.py [n_cats=360] [seeds=12]      (server on 8778 must be running)

Why not tools/fit_cat_power.py: that refits every coefficient, which would shift the formula for all existing cats. The passives were
added on top of unchanged rules (cats without a passive fight exactly as before), so only their own factors are new. Each sampled cat
has random stats, 0-1 attack, 0-1 defence and one passive; its factor is the mean gap between logit(win rate against the reference
pool) and what the formula says without the passive. Writes the result into PW in index.html; then run tools/fit_pset.py --new.
"""
import json
import re
import sys
from pathlib import Path

import numpy as np
from playwright.sync_api import sync_playwright

import smoke_test as st

F = Path(__file__).resolve().parent.parent / "index.html"
JS = """([n, seeds]) => { const C = window.CatCustom, {newSim, step, SLOTS, BASE8} = C.sim;
  let s = 24680; const r = () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296 };
  const pool = BASE8.map(k => ({hp: 27, dmg: 27, spd: 26, skills: [k]})).concat([{hp: 34, dmg: 33, spd: 33, skills: []}]), pick = a => a[Math.floor(r() * a.length)], rows = [];
  for (let i = 0; i < n; i++) { const pas = SLOTS.pas.o[i % SLOTS.pas.o.length], skills = [];
    if (r() < .65) skills.push(pick(SLOTS.atk.o)); if (r() < .65) skills.push(pick(SLOTS.def.o));
    const c = {hp: 8 + Math.round(r() * 44), dmg: 8 + Math.round(r() * 44), spd: 8 + Math.round(r() * 44), skills: [...skills, pas]};
    let w = 0, t = 0;
    for (let j = 0; j < pool.length; j++) for (let q = 0; q < seeds; q++) { const flip = q % 2, S = newSim(flip ? pool[j] : c, flip ? c : pool[j], 5000 + i * 131 + j * 17 + q);
      while (S.over < 0) { step(S); S.ev.length = 0 } if (S.over === (flip ? 1 : 0)) w++; t++ }
    rows.push({pas, win: w / t, base: 6 * Math.log(C.power({...c, skills}) / 1000)}) }
  return rows }"""


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 360
    seeds = int(sys.argv[2]) if len(sys.argv) > 2 else 12
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=st.CHROME)
        pg = b.new_page(); pg.goto("http://127.0.0.1:8778/?gl=0"); pg.wait_for_function("window.CatCustom&&window.CatCustom.presets"); pg.set_default_timeout(0)
        rows = pg.evaluate(JS, [n, seeds]); b.close()
    t = F.read_bytes().decode("utf-8")
    pw = json.loads(re.search(r"const PW=(\{.*?\}\});", t)[1])
    for k in sorted({r["pas"] for r in rows}):
        g = [r for r in rows if r["pas"] == k and .04 < r["win"] < .96]            # saturated win rates say nothing about the size of the gap
        gap = np.array([np.log(r["win"] / (1 - r["win"])) - r["base"] for r in g])
        pw["skills"][k] = round(float(gap.mean()), 4)
        print(f"{k}: {len(g)} cats, factor on power x{np.exp(gap.mean() / 6):.3f}, spread {gap.std():.2f}")
    t, c = re.subn(r"const PW=\{.*?\}\};", lambda _: "const PW=" + json.dumps(pw, separators=(",", ":")) + ";", t)
    assert c == 1
    F.write_bytes(t.encode("utf-8"))


if __name__ == "__main__":
    main()

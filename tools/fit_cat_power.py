"""Fits the "lực chiến" (power) formula of index.html from its own match simulation.

Owner 2026-11-29: "sẽ có công thức để mèo tạo ra trong một khoảng lực chiến". The formula is multiplicative:

    LC = 1000 * (hp/H0)^a * (dmg/D0)^b * (speed/S0)^c * product(skill factors)

Method: sample random cats (stats and 0-2 skills over a wide range), play each against a fixed reference pool in the
page's simulation (headless Chrome via Playwright), then least-squares fit logit(win rate) on ln(hp), ln(dmg), ln(speed)
and one flag per skill. LC = 1000 * exp(logit / 6), so LC 1000 = wins half its matches against the pool.

  python -m http.server 8778 --bind 127.0.0.1      (in the project folder, another terminal)
  python tools/fit_cat_power.py [n_cats=500] [seeds=12]

Prints the coefficients as the JS constant PW to paste into index.html, and the fit error.
"""
import json
import sys

import numpy as np
from playwright.sync_api import sync_playwright

CHROME = "C:/Program Files/Google/Chrome/Application/chrome.exe"
URL = "http://127.0.0.1:8778/"
JS = """([n, seeds]) => { const {newSim, step, real, SK, BASE8} = window.CatCustom.sim;
  let s = 12345; const r = () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296 };
  const pool = BASE8.map(k =>   // reference pool stays the first 8 moves so LC keeps its meaning
 ({hp: 27, dmg: 27, spd: 26, skills: [k]})).concat([{hp: 34, dmg: 33, spd: 33, skills: []}]);
  const rows = [];
  for (let i = 0; i < n; i++) {
    const nsk = Math.floor(r() * 3), skills = [];
    while (skills.length < nsk) { const k = SK[Math.floor(r() * SK.length)]; if (!skills.includes(k)) skills.push(k) }
    const c = {hp: Math.round(r() * 80), dmg: Math.round(r() * 80), spd: Math.round(r() * 80), skills};
    let w = 0, t = 0;
    for (let j = 0; j < pool.length; j++) for (let q = 0; q < seeds; q++) {
      const flip = q % 2, S = newSim(flip ? pool[j] : c, flip ? c : pool[j], 5000 + i * 131 + j * 17 + q);
      while (S.over < 0) step(S); if (S.over === (flip ? 1 : 0)) w++; t++ }
    const st = real(c); rows.push({hp: st.maxhp, dmg: st.dmg, speed: st.speed, skills, win: w / t}) }
  return {rows, SK} }"""


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 500
    seeds = int(sys.argv[2]) if len(sys.argv) > 2 else 12
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME, headless=True)
        pg = b.new_page()
        pg.goto(URL, wait_until="load")
        pg.wait_for_function("window.CatCustom && window.CatCustom.sim", timeout=60000)
        pg.set_default_timeout(0)
        data = pg.evaluate(JS, [n, seeds])
        b.close()
    rows, sk = data["rows"], data["SK"]
    lo = 0.5 / (9 * seeds)
    y = np.array([np.log(min(max(r["win"], lo), 1 - lo) / (1 - min(max(r["win"], lo), 1 - lo))) for r in rows])
    x = np.array([[1.0, np.log(r["hp"]), np.log(r["dmg"]), np.log(r["speed"])] + [1.0 if k in r["skills"] else 0.0 for k in sk] for r in rows])
    w, *_ = np.linalg.lstsq(x, y, rcond=None)
    pred = x @ w
    win = np.array([r["win"] for r in rows])
    pwin = 1 / (1 + np.exp(-pred))
    r2 = 1 - ((y - pred) ** 2).sum() / ((y - y.mean()) ** 2).sum()
    print(f"cats {n}, matches per cat {9 * seeds}, R^2 (logit) {r2:.3f}, mean |win% error| {100 * np.abs(win - pwin).mean():.1f}")
    pw = {"k": 6, "b": round(float(w[0]), 4), "hp": round(float(w[1]), 4), "dmg": round(float(w[2]), 4), "speed": round(float(w[3]), 4),
          "skills": {k: round(float(v), 4) for k, v in zip(sk, w[4:])}}
    print("const PW=" + json.dumps(pw, separators=(",", ":")) + ";")
    print("skill factors on LC:", {k: round(float(np.exp(v / 6)), 3) for k, v in zip(sk, w[4:])})
    print("exponents on LC: hp %.2f dmg %.2f speed %.2f" % (w[1] / 6, w[2] / 6, w[3] / 6))


if __name__ == "__main__":
    main()

"""OIIA Cat sim check: events fire, hit sizes match the original x1.2, background-worker LC == page LC, no page errors.

  python design/ports/oiia/check.py [base url]      (default: CATARENA_BASE or http://127.0.0.1:8778/)
"""
import os
import sys

from playwright.sync_api import sync_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("CATARENA_BASE", "http://127.0.0.1:8778/")
JS = """async () => { const C = window.CatCustom, {newSim, step} = C.sim, P = Object.fromEntries(C.presets.map(p => [p.id, p.cfg])), out = {};
  for (const opp of ['pop', 'clap', 'giga', 'sam', 'me']) { const foe = opp === 'me' ? {hp: 40, dmg: 40, spd: 40, skills: ['dart']} : P[opp]; if (!foe) continue;
    let ev = {}, w = 0, dmg = {}, len = 0, maxEch = 0, esc = 0;
    for (let q = 0; q < 10; q++) { const S = newSim(P.oiia, foe, 300 + q); while (S.over < 0) { step(S); const o = S.f[0].o; maxEch = Math.max(maxEch, o.ech.length); if (S.f[1].esc) esc++;
        for (const e of S.ev) { const k = e.k + (e.mv !== undefined ? ':' + e.mv : '');
          if (e.k.startsWith('oiia')) ev[k] = (ev[k] || 0) + 1; if (e.k === 'hit' && e.t !== S.f[0]) { const kk = e.kind + ':' + Math.round(e.amt * 10) / 10; dmg[kk] = (dmg[kk] || 0) + 1 } } S.ev.length = 0 }
      if (S.over === 0) w++; len += S.t }
    out[opp] = {wins: w + '/10', avgT: Math.round(len / 10), ev, maxHit: dmg, maxEchoes: maxEch, escSteps: esc} }
  { let esc = 0, inZone = 0; for (let q = 0; q < 10; q++) { const S = newSim(P.giga, P.oiia, 500 + q); while (S.over < 0) { step(S); S.ev.length = 0; const o = S.f[1].o, e = S.f[0];
        if (o.st === 'charge' && o.zones.some(z => Math.hypot(e.x - z.x, e.y - z.y) < z.r + e.R * .5)) inZone++; if (e.esc) esc++ } } out.escape = {stepsFoeInRed: inZone, stepsSteering: esc} }
  const pre = C.presets.find(p => p.id === 'oiia'); out.stats = {hp: pre.maxhp, speed: pre.speed, R: pre.R};
  out.lcWorker = Math.round(await C.measuredA(P.oiia)); out.lcPage = Math.round(C.measured(P.oiia)); out.frames = C.frames.oiia; return out }"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="C:/Program Files/Google/Chrome/Application/chrome.exe", headless=True)
    pg = b.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(BASE); pg.wait_for_function("window.CatCustom && window.CatCustom.presets"); pg.wait_for_timeout(1500)
    r = pg.evaluate(JS)
    for k, v in r.items():
        print(k, v)
    ok = r["lcWorker"] == r["lcPage"] and not errs and r["frames"] == 25 and r["stats"] == {"hp": 1000, "speed": 172, "R": 46}
    kinds = {k for v in r.values() if isinstance(v, dict) and "maxHit" in v for k in v["maxHit"] if k.startswith("spin:")}
    ok = ok and {"spin:158.4", "spin:328.8"} <= kinds and r["escape"]["stepsSteering"] > 0
    print("errors", errs[:3]); print("OK" if ok else "FAIL"); b.close()
    sys.exit(0 if ok else 1)

"""Checks the Banana Cat port in a headless Chrome: events fire, damage numbers match the original x1.2, the half damage while
bawling, the puddle slow, background workers measure the same power as the page, frames and sounds load, no page errors.
Also saves fight screenshots (three.js with ?q=high, and the 2D fallback ?gl=0) to out/banana_check/.

  python tools/serve.py --port 8783      (in another shell)
  CATARENA_BASE=http://127.0.0.1:8783/ python design/ports/banana/check.py
"""
import json
import os
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[3]
BASE = os.environ.get("CATARENA_BASE", "http://127.0.0.1:8783/")
OUT = ROOT / "out" / "banana_check"
OUT.mkdir(parents=True, exist_ok=True)
bad = []

SIM = """() => { const {newSim, step} = window.CatCustom.sim, P = Object.fromEntries(window.CatCustom.presets.map(p => [p.id, p.cfg])),
  dummy = {hp: 60, dmg: 20, spd: 20, skills: ['dart']}, n = {}, mn = {}, mx = {}, guard = {on: [], off: []}, firstJet = {}, wins = {};
  let slowSeen = 0, slowSteps = 0, slowMoved = 0, freeMoved = 0, freeSteps = 0;
  for (const opp of ['dummy', 'sam', 'larry', 'mew', 'clap', 'giga', 'pop']) { wins[opp] = 0;
    for (let seed = 1; seed <= 8; seed++) { const S = newSim(P.ban, opp === 'dummy' ? dummy : P[opp], seed), B = S.f[0], E = S.f[1];
      while (S.over < 0) { const px = E.x, py = E.y, free = !E.o && !(E.stun > 0 || E.hold || E.daze > 0 || E.dash > 0 || E.kb > 0 || E.slow > 0 || E.sx || E.sy || E.angry > 0 || E.esc);
        step(S); const wasSlow = !!E.banSlow, near = Math.hypot(E.x - B.x, E.y - B.y) < E.R + B.R + 2;
        if (free && !near && opp === 'dummy') { const d = Math.hypot(E.x - px, E.y - py); if (d > 0 && E.x > E.R + 1 && E.x < 359 - E.R && E.y > E.R + 1 && E.y < 359 - E.R) { if (wasSlow) { slowMoved += d; slowSteps++ } else { freeMoved += d; freeSteps++ } } }
        if (E.banSlow) slowSeen++;
        for (const e of S.ev) { n[e.k] = (n[e.k] || 0) + 1;
          if (e.k === 'banjet' && !((opp + seed) in firstJet)) firstJet[opp + seed] = +S.t.toFixed(2);
          if (e.k === 'hit' && e.t === E) { const a = Math.round(e.amt * 100) / 100; mn[e.kind] = Math.min(mn[e.kind] ?? 1e9, a); mx[e.kind] = Math.max(mx[e.kind] ?? 0, a) }
          if (e.k === 'hit' && e.t === B && e.kind === 'dart') guard[B.o.bawl ? 'on' : 'off'].push(Math.round(e.amt * 100) / 100) }
        S.ev.length = 0 }
      if (S.over === 0) wins[opp]++ } }
  return {n, mn, mx, guard: {on: [...new Set(guard.on)], off: [...new Set(guard.off)]}, firstJet, wins, slowSeen, slow: slowSteps ? slowMoved / slowSteps : 0, free: freeSteps ? freeMoved / freeSteps : 0} }"""

with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="C:/Program Files/Google/Chrome/Application/chrome.exe", headless=True, args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
    pg = br.new_page(viewport={"width": 1280, "height": 900})
    errors = []
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.on("console", lambda m: errors.append(m.text) if m.type == "error" and "404" not in m.text else None)
    pg.on("response", lambda r: errors.append(f"{r.status} {r.url}") if r.status >= 400 and not r.url.endswith("favicon.ico") else None)
    pg.goto(BASE + "?q=high")
    pg.wait_for_function("window.CatCustom && window.CatCustom.presets.some(p=>p.id==='ban')", timeout=60000)

    pre = dict(pg.evaluate("window.CatCustom.presets.map(p=>[p.id,[p.maxhp,Math.round(p.speed*10)/10,Math.round(p.R*100)/100]])"))
    print("Banana Cat preset (hp, speed, R):", pre.get("ban"))
    if pre.get("ban") != [1000, 176, 33.12]: bad.append(f"HP/speed/R should be 1000 / 440x0.4=176 / 72x1.15x0.4=33.12, got {pre.get('ban')}")

    r = pg.evaluate(SIM)
    print("events:", {k: v for k, v in r["n"].items() if k.startswith("ban")})
    print("smallest damage to the enemy by kind:", r["mn"])
    print("largest damage to the enemy by kind:", r["mx"])
    print("dart damage taken by Banana: while bawling", r["guard"]["on"][:6], "| otherwise", r["guard"]["off"][:6])
    print("enemy step length: in a puddle %.3f, outside %.3f (ratio %.3f); steps in a puddle: %d" % (r["slow"], r["free"], r["slow"] / r["free"] if r["free"] else 0, r["slowSeen"]))
    print("first bawl jets at (s):", dict(list(r["firstJet"].items())[:10]))
    print("Banana wins of 8:", r["wins"])
    for k in ("bancharge", "banwave", "banhit", "banmiss", "banbawl", "banjet", "banjethit", "bansniff", "bantear"):
        if not r["n"].get(k): bad.append(f"event {k} never fired")
    if r["mn"].get("tear") != 12: bad.append(f"a puddle tick should take 10 x 1.2 = 12, smallest {r['mn'].get('tear')}")
    if r["mn"].get("wave") != 270: bad.append(f"a flood should take 225 x 1.2 = 270, smallest {r['mn'].get('wave')}")
    if r["mx"].get("wave") != 540: bad.append(f"the post-bawl flood should take 270 x 2 = 540, largest {r['mx'].get('wave')}")
    if r["mn"].get("jet") != 48: bad.append(f"a jet tick should take 40 x 1.2 = 48, smallest {r['mn'].get('jet')}")
    if not r["guard"]["on"] or not r["guard"]["off"] or abs(min(r["guard"]["on"]) * 2 - min(r["guard"]["off"])) > .02:
        bad.append(f"bawling should halve incoming damage: {r['guard']}")
    if not r["free"] or abs(r["slow"] / r["free"] - .7) > .02: bad.append(f"puddle slow should be 0.7, measured {r['slow'] / r['free'] if r['free'] else None}")

    same = pg.evaluate("(async()=>{const C=window.CatCustom,c=C.presets.find(p=>p.id==='ban').cfg;return [Math.round(await C.measuredA({...c,skills:[]})), Math.round(1000*Math.exp(Math.log((p=>p/(1-p))(Math.min(.98,Math.max(.02,C.poolWin(c)))))/6))]})()")
    print("power (LC) worker / page:", same)
    if same[0] != same[1]: bad.append(f"workers and page disagree: {same}")

    nsounds = len(json.loads((ROOT / "assets" / "sfx" / "copied.json").read_text(encoding="utf-8")))
    pg.mouse.click(5, 5)            # sounds decode after the first tap
    try:
        pg.wait_for_function(f"window.CatCustom.sounds==={nsounds} && (window.CatCustom.frames.ban||0)===15", timeout=45000)
    except Exception:
        pass
    media = pg.evaluate("[window.CatCustom.frames, window.CatCustom.sounds]")
    print("frames", media[0], "| sounds", media[1], "of", nsounds)
    if media[0].get("ban") != 15: bad.append(f"banana frames: {media[0].get('ban')}")
    if media[1] != nsounds: bad.append(f"sounds {media[1]} of {nsounds}")

    # a fight against Samurai Cheems with a seed where Banana bawls; screenshots at a flood and while bawling
    seed = pg.evaluate("""() => { const {newSim, step} = window.CatCustom.sim, P = Object.fromEntries(window.CatCustom.presets.map(p => [p.id, p.cfg]));
      for (let s = 1; s < 400; s++) { const S = newSim(P.ban, P.sam, s); let jet = false; while (S.over < 0 && S.t < 30) { step(S); if (S.ev.some(e => e.k === 'banjet')) jet = true; S.ev.length = 0 } if (jet) return s } return 1 }""")
    for tag, q in (("3d", "?q=high"), ("2d", "?gl=0")):
        pg.goto(BASE + q)
        pg.wait_for_function("window.CatCustom && window.CatCustom.presets.some(p=>p.id==='ban')", timeout=60000)
        pg.evaluate("window.CatCustom.run('use_preset',{id:'ban'})")
        pg.wait_for_timeout(600)
        pg.evaluate(f"window.CatCustom.run('fight',{{id:'sam',seed:{seed}}})")
        cond = {"puddles": "f.o.p.length>=6&&f.o.wind<=0", "flood": "f.o.waves.some(w=>w.age>.12)", "bawl": "f.o.bawl==='bawl'&&f.o.bt>.6"}
        for name, c in cond.items():
            try:
                pg.wait_for_function(f"(()=>{{const S=window.CatCustom.__sim();const f=S&&S.f.find(f=>f.o&&f.o.k==='ban');return !!f&&S.over<0&&{c}}})()", timeout=60000, polling=16)
                pg.locator("#fight").screenshot(path=str(OUT / f"{tag}_{name}.png")) if pg.locator("#fight").count() else pg.screenshot(path=str(OUT / f"{tag}_{name}.png"))
            except Exception as ex:
                bad.append(f"{tag}: never saw {name} ({str(ex)[:80]})")
    print("screenshots in", OUT, "| seed", seed)
    if errors: bad.append(f"page errors: {errors[:5]}")
    br.close()

print("PROBLEMS:\n- " + "\n- ".join(bad) if bad else "ALL OK")
sys.exit(1 if bad else 0)

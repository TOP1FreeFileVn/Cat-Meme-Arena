"""Check the Huh Cat port in a headless Chrome: events fire, damage = original x 1.2, worker power = page power, no page errors,
and screenshots of a Huh fight with three.js (?q=high) and the 2D fallback (?gl=0) into out/huh_check/.

  set CATARENA_BASE=http://127.0.0.1:8784/   (default) and run:  python design/ports/huh/check.py
"""
import json
import os
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[3]
BASE = os.environ.get("CATARENA_BASE", "http://127.0.0.1:8784/")
CHROME = "C:/Program Files/Google/Chrome/Application/chrome.exe"
OUT = ROOT / "out" / "huh_check"
OUT.mkdir(parents=True, exist_ok=True)

SIMS = """async () => { const C = window.CatCustom, {newSim, step} = C.sim, P = Object.fromEntries(C.presets.map(p => [p.id, p.cfg])), out = {};
  const run = (a, b, seed, hook) => { const S = newSim(a, b, seed), ev = {}, dmg = {}, self = []; if (hook && hook.start) hook.start(S);
    while (S.over < 0) { if (hook && hook.each) hook.each(S); step(S); for (const e of S.ev) { if (e.k.startsWith('huh')) { const key = e.k + (e.k === 'huhtake' ? (e.enemy ? ':enemy' : ':self') : e.k === 'huhfire' || e.k === 'huhglorp' ? (e.hit ? ':hit' : ':miss') : ''); ev[key] = (ev[key] || 0) + 1 }
        if (e.k === 'hit' && e.t === S.f[1]) dmg[e.kind] = [Math.min((dmg[e.kind] || [1e9])[0], Math.round(e.amt)), Math.max((dmg[e.kind] || [0, 0])[1], Math.round(e.amt))];
        if (e.k === 'huhself') self.push(e.amt) } S.ev.length = 0 } return {S, ev, dmg, self} };
  const merge = (acc, r) => { for (const k in r.ev) acc.ev[k] = (acc.ev[k] || 0) + r.ev[k]; for (const k in r.dmg) acc.dmg[k] = [Math.min((acc.dmg[k] || [1e9])[0], r.dmg[k][0]), Math.max((acc.dmg[k] || [0, 0])[1], r.dmg[k][1])]; acc.self.push(...r.self) };
  for (const opp of ['pop', 'clap', 'sam', 'larry', 'mew', 'giga', 'me', 'ghost']) { const foe = opp === 'me' ? {hp: 40, dmg: 40, spd: 40, skills: ['dart', 'shield']} : opp === 'ghost' ? {hp: 40, dmg: 40, spd: 40, skills: ['ghost']} : P[opp];
    const acc = {ev: {}, dmg: {}, self: []}; let w = 0, len = 0;
    for (let q = 0; q < 10; q++) { const r = run(P.huh, foe, 300 + q); merge(acc, r); if (r.S.over === 0) w++; len += r.S.t }
    out[opp] = {wins: w + '/10', avgT: Math.round(len / 10), ...acc} }
  { const acc = {ev: {}, dmg: {}, self: []};            // cows: skip the opening saucer so the cow -> cow -> UFO cycle runs
    for (let q = 0; q < 6; q++) merge(acc, run(P.huh, {hp: 60, dmg: 20, spd: 20, skills: []}, 500 + q, {start: S => { S.f[0].o.opened = true }})); out.cows = acc }
  { const acc = {ev: {}, dmg: {}, self: []}, hp = [];            // the saucer can never lock on (enemy always untouchable): it takes Huh, -120, never a KO
    for (let q = 0; q < 4; q++) { const r = run(P.huh, {hp: 60, dmg: 0, spd: 20, skills: []}, 700 + q, {each: S => { S.f[1].ghost = 99; if (S.t > 6) S.f[1].hp = 0 }}); merge(acc, r); hp.push(Math.round(r.S.f[0].hp)) } out.selfTake = {...acc, huhHp: hp} }
  out.lc = Math.round(await C.measuredA(P.huh)); out.lcPage = Math.round(1000 * Math.exp(Math.log((p => p / (1 - p))(Math.min(.98, Math.max(.02, C.poolWin(P.huh))))) / 6));
  out.preset = C.presets.find(p => p.id === 'huh'); return out }"""

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME, headless=True, args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
    pg = b.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
    pg.goto(BASE, wait_until="load", timeout=120000); pg.wait_for_function("window.CatCustom && window.CatCustom.presets")
    r = pg.evaluate(SIMS)
    bad = []
    pre = r.pop("preset")
    print("preset", {k: pre[k] for k in ("id", "maxhp", "speed", "R")})
    if pre["maxhp"] != 1000 or abs(pre["speed"] - 168) > 1e-6 or abs(pre["R"] - 72 * 1.15 * .4) > 1e-6: bad.append("HP / speed / radius")
    for k, v in r.items(): print(k, json.dumps(v, ensure_ascii=False))
    alldmg = {}
    for k in ("pop", "clap", "sam", "larry", "mew", "giga", "me", "ghost", "cows"):
        for kind, (lo, hi) in r[k]["dmg"].items(): alldmg[kind] = [min(alldmg.get(kind, [1e9])[0], lo), max(alldmg.get(kind, [0, 0])[1], hi)]
    want = {"cow": 312, "laser": 264, "glorp": 216}            # 260 / 220 / 180 x 1.2 (custom foe with Khiên takes 70%)
    for kind, v in want.items():
        if alldmg.get(kind, [0, 0])[1] != v: bad.append(f"{kind}: biggest hit {alldmg.get(kind)} want {v}")
    if not r["me"]["ev"].get("huhroom"): bad.append("never abducted the enemy")
    if not (r["me"]["ev"].get("huhfire:hit") and r["me"]["ev"].get("huhglorp:hit")): bad.append("alien laser / glorp never hit")
    if not r["cows"]["ev"].get("huhgotcha") or not r["cows"]["dmg"].get("cow"): bad.append("cows never caught anyone")
    if r["selfTake"]["self"] != [120] * 4: bad.append(f"self abduction {r['selfTake']['self']} hp {r['selfTake']['huhHp']}")
    if r["lc"] != r["lcPage"]: bad.append(f"worker LC {r['lc']} != page LC {r['lcPage']}")
    print("biggest hits", alldmg, "| LC", r["lc"], "page", r["lcPage"])
    pg.close()
    for gl, cows in (("1", False), ("0", False), ("1", True), ("0", True)):            # a Huh fight: saucer, abduction, the saucer room, laser and ZEEP; cows = skip the opening saucer
        pg = b.new_page(viewport={"width": 1366, "height": 768}); pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
        pg.goto(f"{BASE}?q=high&gl={gl}", timeout=120000); pg.wait_for_function("window.CatCustom && window.CatCustom.presets")
        pg.evaluate("window.CatCustom.run('use_preset',{id:'huh'})"); pg.wait_for_timeout(1500)
        pg.evaluate("window.CatCustom.run('fight',{id:'pop',seed:5})")
        if cows: pg.evaluate("window.CatCustom.__sim().f[0].o.opened=true")
        seen = set()
        for _ in range(900):
            st = pg.evaluate("(()=>{const S=window.CatCustom.__sim();if(!S)return null;const o=S.f[0].o,v=o.ev;return [S.t,S.over,v?v.kind+':'+v.ph:'',o.alien]})()")
            if not st or st[1] >= 0: break
            tag = st[2]
            if tag in ("ufo:hunt", "ufo:lift", "laser:aim", "laser:fire", "zeep:charge", "cow:hunt", "cow:carry") and tag not in seen:
                if tag == "ufo:lift": pg.wait_for_timeout(450)
                seen.add(tag); pg.screenshot(path=str(OUT / f"gl{gl}{'c' if cows else ''}_{tag.replace(':', '_')}.png"), clip={"x": 300, "y": 0, "width": 766, "height": 768})
            if ({"cow:carry", "ufo:lift"} if cows else {"laser:fire", "zeep:charge", "laser:aim"}) <= seen: break
            pg.wait_for_timeout(30)
        print("gl", gl, "cows" if cows else "", "shots", sorted(seen)); pg.close()
    b.close()
print("page errors:", errs[:5] or "none")
print("PROBLEMS:", bad if bad else "none")
sys.exit(1 if bad or errs else 0)

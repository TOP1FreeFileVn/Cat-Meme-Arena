"""Check of the Ninja Cat port in headless Chrome (Playwright).

  python tools/serve.py --port 8781          (another terminal)
  CATARENA_BASE=http://127.0.0.1:8781/ python design/ports/ninja/check.py [out_dir]

Checks: HP 1000; dart 80, slash 130, poison 8 x 5 then 30 per tick (the original divides by DAMAGE_MULT, so the screen shows
the script numbers); substitution dodges hits above 100 and only those; ambush; background workers measure the same power
as the page; no page errors. Screenshots of a fight in three.js (?q=high) and in 2D (?gl=0) at the lane, a dart, a log.
"""
import json
import os
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[3]
BASE = os.environ.get("CATARENA_BASE", "http://127.0.0.1:8781/")
CHROME = "C:/Program Files/Google/Chrome/Application/chrome.exe"

SIM = """() => { const {newSim, step} = window.CatCustom.sim, P = Object.fromEntries(window.CatCustom.presets.map(p => [p.id, p.cfg])), N = P.ninja;
  const foes = {dummy: {hp: 60, dmg: 20, spd: 20, skills: ['dart']}, brute: {hp: 40, dmg: 60, spd: 30, skills: ['claw', 'shield']}, ...Object.fromEntries(Object.entries(P).filter(([k]) => k !== 'ninja'))};
  const out = {}, bad = [];
  for (const [id, foe] of Object.entries(foes)) { const n = {}, dealt = {}, taken = []; let wins = 0, games = 0, big = 0, deny = 0, ticks = {s1: 0, s2: 0}, firstErupt = null;
    for (let seed = 1; seed <= 12; seed++) { const flip = seed % 2, S = newSim(flip ? foe : N, flip ? N : foe, seed), me = S.f[flip], e = S.f[1 - flip];
      while (S.over < 0) { const hp0 = me.hp; step(S);
        for (const ev of S.ev) { n[ev.k] = (n[ev.k] || 0) + 1;
          if (ev.k === 'hit' && ev.t === e) { const a = Math.round(ev.amt / (e.has('shield') ? .7 : 1) * 100) / 100; (dealt[ev.kind] = dealt[ev.kind] || {})[a] = ((dealt[ev.kind] || {})[a] || 0) + 1;
            if (ev.kind === 'venom') ticks[me.o.ps === 2 || a === 30 ? 's2' : 's1']++ }
          if (ev.k === 'hit' && ev.t === me && ev.amt > 100) big++;
          if (ev.k === 'nindeny') deny++;
          if (ev.k === 'ninsub') taken.push(Math.round(hp0 - me.hp));
          if (ev.k === 'ninerupt' && firstErupt === null) firstErupt = +S.t.toFixed(2) }
        S.ev.length = 0 }
      games++; if (S.over === flip) wins++ }
    if (big !== deny) bad.push(`${id}: ${big} hits above 100 landed on the ninja but only ${deny} were refused by the dodge rule`);
    out[id] = {n, dealt, wins, games, ticks, firstErupt, hpLostOnSub: [...new Set(taken)]} }
  return {out, bad: bad.slice(0, 20), nbad: bad.length} }"""

# one clean poison run: a dart lands, nothing else hurts the target, count the ticks of each stage and their times
POISON = """() => { const {newSim, step} = window.CatCustom.sim, N = window.CatCustom.presets.find(p => p.id === 'ninja').cfg;
  const S = newSim(N, {hp: 127, dmg: 0, spd: 0, skills: []}, 3), me = S.f[0], e = S.f[1]; me.o.cd = 99; me.x = 60; me.y = 180; e.x = 300; e.y = 180; e.hold = true;
  me.o.darts.push({x: e.x - 60, y: e.y, dx: 1, dy: 0}); const log = [];
  for (let i = 0; i < 60 * 12 && S.over < 0; i++) { e.x = 300; e.y = 180; step(S); for (const ev of S.ev) if ((ev.k === 'hit' && ev.t === e) || ev.k.startsWith('nin')) log.push([+S.t.toFixed(3), ev.k, ev.kind || '', ev.amt ? Math.round(ev.amt * 100) / 100 : '']); S.ev.length = 0 }
  return log }"""

# substitution: an exact hit through a fish mine owned by a stand-in attacker (mine damage = dmg x 1.7, no other rule touches it):
# 99.9 is taken, 100.1 is dodged; hits while aiming, open after a miss, or without smoke are taken; the ambush follows 0.7 + 0.45 s later
SUB = """() => { const {newSim, step} = window.CatCustom.sim, N = window.CatCustom.presets.find(p => p.id === 'ninja').cfg, r = {};
  const mk = () => newSim(N, {hp: 60, dmg: 20, spd: 20, skills: []}, 9);
  const hit = (S, amt) => { const t = S.f[0], b = t.hp, x0 = t.x, y0 = t.y; S.zones.push({x: t.x, y: t.y, r: 16, ty: 'mine', o: {dmg: amt / 1.7, angry: 0, has: () => false}, life: 7, arm: 0});
    S.ev.length = 0; step(S); const ev = S.ev.map(e => e.k); S.ev.length = 0; return {lost: Math.round((b - t.hp) * 10) / 10, ev, ghost: +t.ghost.toFixed(2), moved: Math.round(Math.hypot(t.x - x0, t.y - y0))} };
  let S = mk(); r.h99 = hit(S, 99.9); S = mk(); r.h101 = hit(S, 100.1); r.again = hit(S, 500); r.cdAfter = +S.f[0].o.cd.toFixed(2);
  S = mk(); S.f[0].o.st = 'aim'; S.f[0].o.ax = 1; S.f[0].o.ay = 0; r.aiming = hit(S, 300);
  S = mk(); S.f[0].o.open = .5; r.open = hit(S, 300); S = mk(); S.f[0].o.bomb = 3; r.noSmoke = hit(S, 300);
  S = mk(); hit(S, 200); const t0 = S.t; let amb = null; for (let i = 0; i < 200 && amb === null; i++) { step(S); for (const e of S.ev) if (e.k === 'ninreveal') amb = {amb: e.amb, dt: +(S.t - t0).toFixed(2)}; S.ev.length = 0 } r.reveal = amb;
  return r }"""


def main() -> int:
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "out" / "ninja"
    out.mkdir(parents=True, exist_ok=True)
    errors, fails, problems = [], [], []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME, headless=True, args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
        ctx = b.new_context(viewport={"width": 1280, "height": 900})
        pg = ctx.new_page()
        pg.on("pageerror", lambda e: errors.append(str(e)[:300]))
        pg.on("response", lambda r: fails.append(f"{r.status} {r.url}") if r.status >= 400 and not r.url.endswith("favicon.ico") else None)
        pg.goto(BASE + "?q=high", wait_until="load")
        pg.wait_for_function("window.CatCustom && window.CatCustom.presets", timeout=20000)
        pre = dict(pg.evaluate("window.CatCustom.presets.map(p=>[p.id,p.maxhp])"))
        if pre.get("ninja") != 1000: problems.append(f"HP {pre.get('ninja')}")
        res = pg.evaluate(SIM)
        for id_, r in res["out"].items():
            print(f"{id_:6} wins {r['wins']}/{r['games']}  events", {k: v for k, v in r["n"].items() if k.startswith("nin")}, "| dealt", r["dealt"], "| ticks", r["ticks"], "| first erupt", r["firstErupt"], "| hp lost on sub", r["hpLostOnSub"])
        if res["nbad"]: problems.append(f"dodge rule: {res['bad'][:3]}")
        allk = {}
        for r in res["out"].values():
            for k, d in r["dealt"].items():
                allk.setdefault(k, set()).update(float(a) for a in d)
        if allk.get("dart") != {80.0}: problems.append(f"dart damage {allk.get('dart')} (want 80)")
        if allk.get("slash") != {130.0}: problems.append(f"slash damage {allk.get('slash')} (want 130)")
        if not allk.get("venom") or not allk["venom"] <= {5.0, 30.0}: problems.append(f"poison damage {allk.get('venom')} (want 5 and 30)")
        tot = {k: sum(r["n"].get(k, 0) for r in res["out"].values()) for k in ("ninaim", "ninthrow", "nindart", "ninslash", "ninsub", "ninreveal", "ninerupt", "nintick", "ninwall", "nindeny")}
        print("totals", tot)
        for k in ("ninthrow", "nindart", "ninslash", "ninsub", "ninerupt", "nintick", "ninwall"):
            if not tot[k]: problems.append(f"event {k} never fired")
        log = pg.evaluate(POISON)
        s1 = [x for x in log if x[1] == "hit" and x[2] == "venom" and x[3] == 5]
        s2 = [x for x in log if x[1] == "hit" and x[2] == "venom" and x[3] == 30]
        print("poison run:", [x for x in log if x[1] != "hit" or x[2] != "venom"][:6], "| stage-1 ticks", len(s1), [x[0] for x in s1], "| stage-2 ticks", len(s2), [x[0] for x in s2])
        if len(s1) != 8 or len(s2) != 4: problems.append(f"poison: {len(s1)} ticks of 5 and {len(s2)} of 30 (want 8 and 4)")
        sub = pg.evaluate(SUB)
        print("substitution:", json.dumps(sub))
        if sub["h99"]["lost"] != 99.9 or sub["h101"]["lost"] != 0 or "ninsub" not in sub["h101"]["ev"] or sub["again"]["lost"] != 0 or sub["h101"]["moved"] < 20:
            problems.append(f"substitution threshold wrong: {sub}")
        if sub["aiming"]["lost"] != 300 or sub["open"]["lost"] != 300 or sub["noSmoke"]["lost"] != 300: problems.append(f"substitution should not fire while aiming / open / without smoke: {sub}")
        if not sub["reveal"] or abs(sub["reveal"]["dt"] - .7 - .45) > .05 or not sub["reveal"]["amb"]: problems.append(f"ambush should come 0.7 + 0.45 s after the dodge: {sub['reveal']}")
        same = pg.evaluate("(async()=>{const C=window.CatCustom,c=C.presets.find(p=>p.id==='ninja').cfg;return [Math.round(await C.measuredA({...c,skills:[]})), Math.round(1000*Math.exp(Math.log((p=>p/(1-p))(Math.min(.98,Math.max(.02,C.poolWin(c)))))/6))]})()")
        print("power: worker", same[0], "page", same[1])
        if same[0] != same[1]: problems.append(f"workers and page measure different power: {same}")

        def shots(tag: str) -> None:            # the page clock is faked, so each screenshot shows exactly the frame that matched
            pg.evaluate("window.CatCustom.run('use_preset',{id:'ninja'})")
            pg.wait_for_timeout(1500)
            pg.clock.install()
            pg.clock.pause_at(int(pg.evaluate('Date.now()')) + 1000)
            got = set()
            for foe, seed in (("sam", 4), ("clap", 2), ("larry", 3), ("giga", 5)):
                pg.evaluate(f"window.CatCustom.run('fight',{{id:'{foe}',seed:{seed}}})")
                for _ in range(60 * 45):
                    pg.clock.run_for(17)
                    st = pg.evaluate("(()=>{const S=window.CatCustom.__sim();if(!S)return null;const f=S.f[0],o=f.o,v=S.ninV&&S.ninV[0];return{over:S.over,st:o.st,aim:o.t,darts:o.darts.length,logs:v?v.logs.filter(l=>l.t>.12&&l.t<.4).length:0,cuts:v?v.cuts.filter(c=>c.t>.03&&c.t<.1).length:0,ps:o.ps,amb:f.ghost>0}})()")
                    if not st or st["over"] >= 0: break
                    want = None
                    if st["st"] == "aim" and st["aim"] > .3 and "lane" not in got: want = "lane"
                    elif st["darts"] and "dart" not in got: want = "dart"
                    elif st["logs"] and "log" not in got: want = "log"
                    elif st["cuts"] and "cut" not in got: want = "cut"
                    elif st["ps"] == 2 and "erupt" not in got: want = "erupt"
                    if want:
                        got.add(want)
                        pg.screenshot(path=str(out / f"{tag}_{want}.png"))
                    if len(got) == 5: break
                if len(got) == 5: break
            print(tag, "screenshots:", sorted(got))

        shots("gl")
        pg = ctx.new_page()
        pg.on("pageerror", lambda e: errors.append(str(e)[:300]))
        pg.goto(BASE + "?gl=0", wait_until="load")
        pg.wait_for_function("window.CatCustom && window.CatCustom.presets", timeout=20000)
        shots("2d")
        b.close()
    if errors: problems.append(f"page errors: {errors[:3]}")
    if fails: problems.append(f"failed requests: {fails[:5]}")
    print("PROBLEMS:" if problems else "OK", *problems, sep="\n  ")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())

"""Checks the Giga Cheems port in a real browser (Playwright, headless Chrome).

  python design/ports/gcheems/check.py            (server: python tools/serve.py --port 8782; base URL from CATARENA_BASE)

* rules: over many fights every form (A, B, C, D, E) and the whip fire, tiers II and III open, damage equals the original x1.2
  (A 336, B 312, C 84 / 96 / 228, D 552, E 360, whip 108) and Giga Cheems takes 25% less (Clap's 420 lands as 315);
* the vanish of Tam Ảnh gives the radius back at the end of every form;
* background workers measure the same power as the page;
* no page errors; screenshots of a fight in three.js (?q=high) and in the 2D fallback (?gl=0) go to out/gcheems/.
"""
import os
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[3]
BASE = os.environ.get("CATARENA_BASE", "http://127.0.0.1:8782/")
CHROME = "C:/Program Files/Google/Chrome/Application/chrome.exe"
OUT = ROOT / "out" / "gcheems"
OUT.mkdir(parents=True, exist_ok=True)

SIM = r"""() => { const C = window.CatCustom, {newSim, step} = C.sim, P = Object.fromEntries(C.presets.map(p => [p.id, p.cfg]));
  const me = P.gch, foes = [{hp:30,dmg:30,spd:30,skills:[]}, {hp:20,dmg:40,spd:30,skills:['dash']}, P.clap, P.sam, P.pop, P.larry, P.mew, P.giga];
  const n = {}, dmg = {}, took = {}, bad = [], wins = [0, 0]; let fights = 0;
  for (let s = 0; s < 40; s++) for (const foe of foes) { const flip = s % 2, S = newSim(flip ? foe : me, flip ? me : foe, 900 + s), g = S.f[flip], e = S.f[1 - flip]; fights++;
    let wasOut = false;
    while (S.over < 0) { step(S); let lastHit = null;
      for (const ev of S.ev) { n[ev.k] = (n[ev.k] || 0) + 1;
        if (ev.k === 'gchcast') n['cast_' + ev.mv] = (n['cast_' + ev.mv] || 0) + 1;
        if (ev.k === 'gchtier') n['tier' + ev.lv] = 1;
        if (ev.k === 'hit' && ev.t === e) lastHit = ev;
        if (ev.k === 'hit' && ev.t === g && ev.kind === 'clap') took.clap = ev.amt;
        if (ev.k === 'gchhit' && lastHit && foe.skills && !foe.orig) { (dmg[ev.kind] = dmg[ev.kind] || new Set()).add(Math.round(lastHit.amt * 1000) / 1000); } }
      S.ev.length = 0;
      if (g.o.out) wasOut = true;
      if (!g.o.mv && g.o.out) bad.push('out without a form');
      if (!g.o.mv && Math.abs(g.R - 85 * 1.15 * .4) > 1e-9) bad.push('radius not restored ' + g.R); }
    if (Math.abs(g.R - 85 * 1.15 * .4) > 1e-9) bad.push('radius at the end ' + g.R);
    wins[S.over === flip ? 0 : 1]++; }
  return { fights, wins, n, dmg: Object.fromEntries(Object.entries(dmg).map(([k, v]) => [k, [...v]])), took, bad: [...new Set(bad)].slice(0, 5),
    hp: C.presets.find(p => p.id === 'gch') }; }"""


SHOTS = [("A_warn", "A", "m&&m.k==='A'&&o.mt>.35"), ("A_cut", "A", "(m&&m.k==='A'&&o.mt>m.warn+.12)||!m"),
         ("B_cut", "B", "(m&&m.k==='B'&&m.done)||!m"), ("E_air", "E", "(m&&m.k==='E'&&o.mt>m.warn+.3)||!m"),
         ("C_ghosts", "C", "(m&&m.k==='C'&&o.mt>.9)||!m"), ("D_hush", "D", "(m&&m.k==='D'&&o.mt>1.08)||!m"), ("D_click", "D", "(m&&m.k==='D'&&m.done)||!m")]


def main() -> int:
    problems, errors = [], []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME, headless=True, args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
        pg = b.new_page(viewport={"width": 1280, "height": 900})
        pg.on("pageerror", lambda e: errors.append(str(e)))
        pg.goto(BASE + "?q=high")
        pg.wait_for_function("window.CatCustom && window.CatCustom.presets.length", timeout=60000)
        r = pg.evaluate(SIM)
        print("fights", r["fights"], "| Giga Cheems wins / losses", r["wins"])
        print("events", {k: v for k, v in sorted(r["n"].items()) if k.startswith(("gch", "cast_", "tier"))})
        print("damage dealt by kind", r["dmg"], "| Clap's clap on Giga Cheems", r["took"])
        print("preset", {k: r["hp"][k] for k in ("maxhp", "speed", "R")})
        want = {"A": 336, "B": 312, "C0": 84, "C1": 96, "C2": 228, "D": 552, "E": 360, "whip": 108}
        for k, v in want.items():
            got = r["dmg"].get(k)
            if not got or any(abs(x - v) > 1e-6 for x in got): problems.append(f"{k}: want {v}, got {got}")
        for k in ("cast_A", "cast_B", "cast_C", "cast_D", "cast_E", "gchwhip", "tier2", "tier3", "gchclick", "gchghost", "gchland", "gchcrack"):
            if not r["n"].get(k): problems.append(f"never fired: {k}")
        if abs(r["took"].get("clap", 0) - 315) > 1e-6: problems.append(f"armor: a clap should land as 315, got {r['took'].get('clap')}")
        if r["hp"]["maxhp"] != 2200 or abs(r["hp"]["speed"] - 176) > 1e-9: problems.append(f"stats {r['hp']}")
        problems += r["bad"]
        same = pg.evaluate("(async()=>{const C=window.CatCustom,c=C.presets.find(p=>p.id==='gch').cfg;return [Math.round(await C.measuredA({...c,skills:[]})), Math.round(C.measured({...c,skills:[]}))]})()")
        print("power: workers / page", same)
        if same[0] != same[1]: problems.append(f"workers {same[0]} != page {same[1]}")
        # fights on screen: three.js and the 2D fallback
        for tag, q in (("gl", "?q=high"), ("2d", "?gl=0")):
            pg.goto(BASE + q)
            pg.wait_for_function("window.CatCustom && window.CatCustom.presets.length", timeout=60000)
            pg.wait_for_function("window.CatCustom.frames.gch===3", timeout=60000)
            pg.click("#bar [data-nav=cat]"); pg.click("#roster [data-cat=gch]")
            pg.wait_for_function("window.CatCustom.run('get_state').screen==='mine'", timeout=60000)
            # fast-forward the fight to each moment (the page keeps drawing; a loaded machine renders too slowly to wait in real time)
            seen = []
            for key, kind, cond in SHOTS:
                ok = False
                for seed in range(1, 9):
                    pg.wait_for_function(f"window.CatCustom.run('fight',{{id:'pop',seed:{seed}}})", timeout=60000, polling=1000)
                    pg.wait_for_function("(()=>{const S=window.CatCustom.__sim();return S&&S.f.some(f=>f.o&&f.o.k==='gch')})()", timeout=60000)
                    pg.wait_for_timeout(2500)            # intro (cats slide in)
                    # skip ahead (events of the skipped part are dropped) to the cast of this form; D needs tier III, so the foe gets more HP
                    ok = pg.evaluate("(()=>{const S=window.CatCustom.__sim(),step=window.CatCustom.sim.step,f=S.f.find(f=>f.o&&f.o.k==='gch'),e=S.f.find(x=>x!==f),o=f.o;"
                                     f"if('{kind}'==='D'){{e.maxhp=e.hp=6000}}for(let n=0;n<4000&&S.over<0;n++){{const m=o.mv;if(m&&m.k==='{kind}'&&o.mt<.05)return true;step(S);S.ev.length=0}}return false}})()")
                    if ok: break
                if not ok: continue
                try:                                 # then the page plays it in real time until the moment to capture
                    pg.wait_for_function("(()=>{const S=window.CatCustom.__sim(),f=S.f.find(f=>f.o&&f.o.k==='gch'),o=f.o,m=o.mv;return S.over>=0||(" + cond + ")})()", timeout=60000, polling=30)
                except Exception:
                    continue
                pg.screenshot(path=str(OUT / f"{tag}_{key}.png")); seen.append(key)
            print(tag, "screenshots:", seen)
        b.close()
    if errors: problems.append(f"page errors: {errors[:3]}")
    print("PROBLEMS:" if problems else "OK", problems if problems else "")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())

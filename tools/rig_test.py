"""The jointed cats really move (src/rigs.js): python tools/rig_test.py [--2d]      (needs python tools/serve.py running)

Steps fights with a paused clock and grabs the court at fixed moments of each move: Samurai Cheems sheathed / drawing / swinging / cutting /
putting the sword back, the flame form (hat gone), Giga Cheems' forms A, B, D, E, and Giga Cat's bar and GIGACHAD freeze.
Writes one contact sheet per cat to out/rig/ (look at them) and fails if a moment never came up or the page threw an error.
"""
import io
import os
import sys
from pathlib import Path

from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parent))
import smoke_test as st  # noqa: E402

B, GL = os.environ.get("CATARENA_BASE", "http://127.0.0.1:8778/"), "0" if "--2d" in sys.argv else "1"
OUT = Path(__file__).resolve().parent.parent / "out" / "rig"
OUT.mkdir(parents=True, exist_ok=True)
SAM = {"sheathed": "o.st==='idle'&&S.t>.2", "drawing": "o.st==='charge'&&o.mv==='B'&&p>.2&&p<.36", "drawn": "o.st==='charge'&&o.mv==='B'&&p>.75", "cut B": "(o.st==='active'||o.st==='recover'&&p<.12)&&o.mv==='B'",
       "re-sheath": "o.st==='recover'&&p>.4&&p<.7", "cut C": "(o.st==='active'||o.st==='link')&&o.mv==='C'", "cut D": "o.st==='recover'&&o.mv==='D'&&p<.12", "flame, no hat": "o.flame&&o.st==='charge'&&p>.6"}
GCH = {"sheathed": "!o.mv&&S.t>.2", **{f"{k} warn": f"o.mv&&o.mv.k==='{k}'&&o.mt>o.mv.warn*.8&&o.mt<o.mv.warn" for k in "ABE"}, **{f"{k} cut": f"o.mv&&o.mv.k==='{k}'&&o.mt>o.mv.warn+.1&&o.mt<o.mv.warn+.3" for k in "ABE"},
       "D draw": "o.mv&&o.mv.k==='D'&&o.mt>.35&&o.mt<.5", "D click": "o.mv&&o.mv.k==='D'&&o.mt>1.25&&o.mt<1.5"}
GIGA = {"bar lv1": "o.lv===1", "bar lv3": "o.lv===3", "GIGACHAD": "o.lv===4&&!window.__g&&(window.__g=1)", "after": "o.lv===4&&S.t>(window.__gt=window.__gt||S.t)+.5"}
LAR = {"summon": "o.mins.length&&o.mins.some(m=>m.age>.1&&m.age<.3)", "run": "o.mins.some(m=>m.st==='run'&&m.age>.8)", "thrown": "o.mins.some(m=>m.st==='fly')", "dizzy": "o.mins.some(m=>m.st==='dizzy')"}
NIN = {"scarf": "o.st==='roam'&&S.t>.6", "aim": "o.st==='aim'&&o.t>.2", "dash": "o.st==='dash'", "ambush eyes": "S.f[0].ghost>0&&o.st==='aim'", "skull": "o.ps===2&&S.f[1].hp>0"}
bad = []
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=st.CHROME, headless=True, args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(f"{B}?q=high&gl={GL}")
    pg.wait_for_function("window.CatCustom && window.CatCustom.presets")
    pg.wait_for_timeout(2500)
    pg.clock.install()
    pg.clock.pause_at(int(pg.evaluate("Date.now()")) + 1000)
    ids = [a for a in sys.argv[1:] if not a.startswith("--")] or ["sam", "gch", "giga", "larry", "ninja"]
    for cid, want in (("sam", SAM), ("gch", GCH), ("giga", GIGA), ("larry", LAR), ("ninja", NIN)):
        if cid not in ids:
            continue
        pg.evaluate(f"window.CatCustom.run('use_preset',{{id:'{cid}'}})")
        pg.clock.run_for(1500)
        got = {}
        for foe, seed in (("gch", 2), ("larry", 3), ("giga", 5), ("huh", 1)) if cid != "sam" else (("larry", 3), ("giga", 5), ("gch", 2), ("clap", 7)):
            pg.evaluate(f"window.CatCustom.run('fight',{{id:'{foe}',seed:{seed}}})")
            for _ in range(60 * 30):
                pg.clock.run_for(17)
                hit = pg.evaluate("w=>{const S=window.CatCustom.__sim();if(!S)return null;if(S.over>=0)return 'over';const o=S.f[0].o,p=o.pt/Math.max(1,o.pn);for(const[k,c]of w)if(new Function('S','o','p','return '+c)(S,o,p))return k;return ''}",
                                  [[k, c] for k, c in want.items() if k not in got])
                if hit == "over":
                    break
                if hit:
                    if hit == "GIGACHAD":
                        pg.clock.run_for(900)
                    if hit in ("skull", "ambush eyes"):
                        pg.clock.run_for(150)
                    if hit.startswith("cut"):
                        pg.clock.run_for(34)
                    got[hit] = Image.open(io.BytesIO(pg.locator("#courtslot").screenshot())).convert("RGB").resize((420, 420))
                if len(got) == len(want):
                    break
            if len(got) == len(want):
                break
        names = [k for k in want if k in got]
        sheet = Image.new("RGB", (420 * 3, 440 * ((len(names) + 2) // 3)))
        for n, k in enumerate(names):
            sheet.paste(got[k], (n % 3 * 420, n // 3 * 440 + 20))
            ImageDraw.Draw(sheet).text((n % 3 * 420 + 6, n // 3 * 440 + 4), k, fill="white")
        sheet.save(OUT / f"{cid}{'_2d' if GL == '0' else ''}.png")
        print(cid, "moments:", names)
        if len(names) < len(want):
            bad.append(f"{cid}: never saw {[k for k in want if k not in got]}")
    if errs:
        bad.append(f"page errors {errs[:3]}")
    b.close()
print("RESULT:", "PASS" if not bad else "FAIL\n  - " + "\n  - ".join(bad))
sys.exit(1 if bad else 0)

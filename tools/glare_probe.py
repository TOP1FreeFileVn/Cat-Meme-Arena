"""Measure glare in fights: for every fixed cat, play a fight with a paused clock, grab the court every ~0.2 s and score each frame.

  python tools/glare_probe.py [out_dir] [--cats sam,mew] [--seconds 24]

Score per frame (inside the court only):
  white = share of pixels that are near-white (all channels >= 240), i.e. blown-out by bloom / additive effects
  lum   = mean brightness 0..255
The court has cream lines and white sticker rims even at rest, so the first frames give a baseline; "glare" = white - baseline.
Writes the brightest frames per cat as PNG plus glare.json. Owner 2026-12-02: effects "chói lóa quá" — this keeps it measurable.
"""
import io
import json
import os
import sys
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parent))
import smoke_test as st  # noqa: E402

args = [a for a in sys.argv[1:] if not a.startswith("--")]
OUT = Path(args[0] if args else Path(__file__).resolve().parent.parent / "out" / "glare")
OUT.mkdir(parents=True, exist_ok=True)
B = os.environ.get("CATARENA_BASE", "http://127.0.0.1:8778/")
CATS = None
SECONDS = 24
for i, a in enumerate(sys.argv):
    if a == "--cats":
        CATS = sys.argv[i + 1].split(",")
    if a == "--seconds":
        SECONDS = float(sys.argv[i + 1])


def score(png: bytes):
    im = Image.open(io.BytesIO(png)).convert("RGB").resize((180, 180))
    px = list(im.getdata())
    white = sum(1 for r, g, b in px if r >= 240 and g >= 240 and b >= 240) / len(px)
    lum = sum(.299 * r + .587 * g + .114 * b for r, g, b in px) / len(px)
    return white, lum


res = {}
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=st.CHROME) if hasattr(st, "CHROME") else p.chromium.launch(channel="chrome")
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(B + "?q=high")
    pg.wait_for_function("window.CatCustom && window.CatCustom.presets && window.CatCustom.sounds >= 0", timeout=120000)
    ids = CATS or pg.evaluate("window.CatCustom.presets.map(p=>p.id)")
    pg.clock.install()
    pg.clock.pause_at(int(pg.evaluate("Date.now()")) + 1000)
    for cid in ids:
        foe = "clap" if cid == "pop" else "pop"
        pg.evaluate(f"window.CatCustom.run('use_preset',{{id:'{cid}'}})")
        pg.clock.run_for(1500)
        pg.evaluate(f"window.CatCustom.run('fight',{{id:'{foe}',seed:3}})")
        frames, base = [], None
        for k in range(int(SECONDS * 5)):
            pg.clock.run_for(200)
            s = pg.evaluate("(()=>{const S=window.CatCustom.__sim();return S?{over:S.over,t:S.t}:null})()")
            png = pg.locator("#courtslot").screenshot()
            w, l = score(png)
            if base is None and k >= 2:
                base = w
            frames.append((w, l, k, png, s and s["t"]))
            if s and s["over"] >= 0 and k > 10:
                break
        base = base or 0
        top = sorted(frames, key=lambda f: -f[0])[:2]
        for n, f in enumerate(top):
            (OUT / f"{cid}_{n}.png").write_bytes(f[3])
        avg = sum(f[0] for f in frames) / len(frames)
        res[cid] = {"baseline_white": round(base, 4), "peak_white": round(top[0][0], 4), "peak_glare": round(top[0][0] - base, 4),
                    "avg_glare": round(avg - base, 4), "peak_lum": round(max(f[1] for f in frames), 1), "peak_t": top[0][4], "frames": len(frames)}
        print(f"{cid:6} peak glare {res[cid]['peak_glare']:.3f}  avg {res[cid]['avg_glare']:.4f}  peak lum {res[cid]['peak_lum']}  at t={top[0][4]}", flush=True)
    b.close()
(OUT / "glare.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
print("worst:", ", ".join(f"{k} {v['peak_glare']:.3f}" for k, v in sorted(res.items(), key=lambda kv: -kv[1]["peak_glare"])[:5]))

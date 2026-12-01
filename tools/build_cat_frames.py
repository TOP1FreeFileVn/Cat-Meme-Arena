"""Builds the animation sheets and copies the sounds of the fixed cats from the Shorts project (../catmeme).

Owner 2026-11-30: fixed cats must play their pictures and sounds as in the original project. The original keeps one PNG
per frame; a web page cannot afford 50 separate requests, so this tool packs the frames each cat actually uses into one
WebP sheet per cat, with the white sticker outline already drawn in (the game used to draw that outline at run time).

  python tools/build_cat_frames.py

Reads (never writes) ../catmeme. Writes assets/cats/<cat>/frames.webp + frames.json and assets/sfx/*.
Frame choice follows the original rules:
  pop_cat   idle/000 (mouth closed) + cast/000..005 (attack_frames in fighters/pop_cat.tres: the mouth opens on every pump)
  clap_cat  idle/000 + cast/000..043 (the whole 44-frame meme clip at 15 fps; scripts/skills/clap.gd picks frames from it)
Giga Cat has one picture per level (assets/cats/giga_cat/000.png, lv2..lv4.png), so it needs no sheet.
"""
import hashlib
import json
import math
import os
import shutil
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC = Path(os.environ.get("CATMEME_DIR", ROOT.parent / "catmeme"))            # a worktree elsewhere sets CATMEME_DIR
H = 260                 # picture height in the sheet, px
CATS = {"pop_cat": [("idle", [0]), ("cast", list(range(0, 6)))],
        "clap_cat": [("idle", [0]), ("cast", list(range(0, 44)))],
        "mewing_cat": [("idle", [0]), ("cast", list(range(0, 35)))],
        # @CATS
}            # Mewing Cat (2026-12-01): mewing loop, gaze = cast 33
SOUNDS = {  # name in the web game: file in ../catmeme
    "pop": "sfx/pop.wav", "boom": "sfx/boom.wav", "bump": "sfx/bump.wav", "hit": "sfx/hit.wav", "ko": "sfx/ko.wav",
    "wall_tap": "sfx/wall_tap.wav", "wall_slam": "sfx/wall_slam.wav", "impact_mid": "sfx/impact_mid.wav", "impact_heavy": "sfx/impact_heavy.wav",
    "giga_meow2": "sfx/giga_meow2.wav", "giga_meow3": "sfx/giga_meow3.wav", "giga_meow4": "sfx/giga_meow4.wav",
    "clap_cat_smack": "sfx/clap_cat_smack.wav", "clap_cat_whiff": "sfx/clap_cat_whiff.wav", "clap_cat_clap4": "sfx/clap_cat_clap4.wav",
    "cat_disappear": "sfx/cat_disappear.wav", "voice_clap": "assets/cats/clap_cat.ogg"}
# @SOUNDS
SOUNDS.update({"mewing_laser": "sfx/mewing_laser.wav", "mewing_zap": "sfx/mewing_zap.wav", "charge": "sfx/charge.wav"})            # Mewing Cat; its meme music loop (mewing_voice) is NOT copied: unknown source
SOUNDS.update({"larry_bone": "sfx/larry_bone.wav", "larry_rattle": "sfx/larry_rattle.wav", "larry_growl": "sfx/larry_growl.wav",
               "kimono_wind": "sfx/kimono_wind.wav"})            # Evil Larry (2026-12-01)
for _n in ("tier_2", "tier_3", "charge_b", "charge_c", "charge_d", "release_01", "release_02", "release_03", "contact_01", "contact_02",
           "contact_03", "sheath", "finish_hit", "miss", "release_fire_01", "release_fire_02", "release_fire_03", "burn"):
    SOUNDS["sam_" + _n] = f"sfx/samurai_cheems/{_n}.wav"       # Samurai Cheems (2026-12-01): same files the original audio script plays
# Samurai Cheems is a layer rig in the original. The web game uses four composed pictures (all layers share one 680x647 canvas):
# hat + sheathed (idle), hat + drawn sword (cutting), and the same two without the hat (flame form, the hat falls off).
SAMURAI = [("idle/000.png",), ("body", "blade", "grip", "paw", "hat"), ("body", "sheath", "grip"), ("body", "blade", "grip", "paw")]


def sticker(im: Image.Image) -> Image.Image:
    """The picture at height H with a white rim and a dark edge, the same recipe as sticker() in index.html."""
    w = round(H * im.width / im.height)
    im = im.convert("RGBA").resize((w, H), Image.LANCZOS)
    r = max(4.0, H * 0.032)
    pad = math.ceil(r + 5)
    size = (w + pad * 2, H + pad * 2)
    alpha = Image.new("L", size, 0)
    alpha.paste(im.getchannel("A"), (pad, pad))

    def ring(color, radius):
        out = Image.new("RGBA", size, (0, 0, 0, 0))
        solid = Image.new("RGBA", size, color)
        solid.putalpha(alpha)
        for a in range(24):
            out.alpha_composite(Image.composite(solid, Image.new("RGBA", size, (0, 0, 0, 0)), alpha).transform(
                size, Image.AFFINE, (1, 0, -math.cos(a / 24 * math.tau) * radius, 0, 1, -math.sin(a / 24 * math.tau) * radius), Image.BILINEAR))
        return out

    out = ring((20, 32, 43, 255), r + 2.5)
    out.alpha_composite(ring((255, 255, 255, 255), r))
    out.alpha_composite(im, (pad, pad))
    return out


def main() -> None:
    for cat, parts in CATS.items():
        frames, names = [], []
        for folder, idx in parts:
            for i in idx:
                f = SRC / "assets" / "cats" / cat / folder / f"{i:03d}.png"
                frames.append(sticker(Image.open(f)))
                names.append(f"{folder}/{i:03d}.png")
        cw, ch = frames[0].size
        assert all(f.size == (cw, ch) for f in frames), "frames of one cat must share a size"
        cols = math.ceil(math.sqrt(len(frames)))
        rows = math.ceil(len(frames) / cols)
        sheet = Image.new("RGBA", (cols * cw, rows * ch), (0, 0, 0, 0))
        for n, f in enumerate(frames):
            sheet.paste(f, ((n % cols) * cw, (n // cols) * ch))
        out = ROOT / "assets" / "cats" / cat
        out.mkdir(parents=True, exist_ok=True)
        sheet.save(out / "frames.webp", "WEBP", quality=92, method=6)
        (out / "frames.json").write_text(json.dumps({"cell": [cw, ch], "cols": cols, "count": len(frames), "idle": 0, "cast0": 1, "fps": 15,
                                                     "source": [f"../catmeme/assets/cats/{cat}/{n}" for n in names]}, indent=1), encoding="utf-8")
        print(f"{cat}: {len(frames)} frames, cell {cw}x{ch}, sheet {sheet.size}, {(out / 'frames.webp').stat().st_size // 1024} KB")
    sam = SRC / "assets" / "cats" / "samurai_cheems"
    frames, names = [], []
    for parts in SAMURAI:
        if len(parts) == 1:
            im = Image.open(sam / parts[0])
        else:
            im = Image.new("RGBA", (680, 647), (0, 0, 0, 0))
            for n in parts:
                im.alpha_composite(Image.open(sam / "layers" / f"{n}.png").convert("RGBA"))
        frames.append(sticker(im))
        names.append("+".join(parts))
    cw, ch = frames[0].size
    sheet = Image.new("RGBA", (cw * 2, ch * 2), (0, 0, 0, 0))
    for n, f in enumerate(frames):
        sheet.paste(f, ((n % 2) * cw, (n // 2) * ch))
    out = ROOT / "assets" / "cats" / "samurai_cheems"
    out.mkdir(parents=True, exist_ok=True)
    sheet.save(out / "frames.webp", "WEBP", quality=92, method=6)
    (out / "frames.json").write_text(json.dumps({"cell": [cw, ch], "cols": 2, "count": 4, "idle": 0, "names": ["sheath_hat", "drawn_hat", "sheath", "drawn"],
                                                 "source": [f"../catmeme/assets/cats/samurai_cheems/{n}" for n in names]}, indent=1), encoding="utf-8")
    Image.open(sam / "idle" / "000.png").save(out / "000.png")
    shutil.copyfile(SRC / "assets" / "cats" / "mewing_cat" / "idle" / "000.png", ROOT / "assets" / "cats" / "mewing_cat" / "000.png")
    # @COPIES
    (ROOT / "assets" / "cats" / "evil_larry").mkdir(parents=True, exist_ok=True)            # Evil Larry: one picture (frames_dir evil_larry_meme)
    shutil.copyfile(SRC / "assets" / "cats" / "evil_larry_meme" / "000.png", ROOT / "assets" / "cats" / "evil_larry" / "000.png")
    print(f"samurai_cheems: 4 frames, cell {cw}x{ch}")
    sfx = ROOT / "assets" / "sfx"
    sfx.mkdir(parents=True, exist_ok=True)
    rows = []
    for name, rel in SOUNDS.items():
        src = SRC / rel
        dst = sfx / (name + src.suffix)
        shutil.copyfile(src, dst)
        rows.append((dst.name, rel, hashlib.sha256(dst.read_bytes()).hexdigest(), dst.stat().st_size))
    (sfx / "copied.json").write_text(json.dumps([{"file": a, "from": "../catmeme/" + b, "sha256": c, "bytes": d} for a, b, c, d in rows], indent=1), encoding="utf-8")
    print(f"sounds: {len(rows)} files, {sum(r[3] for r in rows) // 1024} KB")


if __name__ == "__main__":
    main()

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
        "oiia_cat": [("idle", [0]), ("cast", list(range(30, 54)))],            # OIIA Cat: attack_frames 0..23 = cast/030..053 (sorted file order)
        "banana_cat": [(".", list(range(0, 15)))],            # Banana Cat: frames 0..14 (windup 0..4, crying 5..14)
        "huh_cat": [(".", list(range(0, 18)))],            # Huh Cat (2026-12-01): idle 0, quay đầu "huh?" 7..17 (windup/attack/recovery của .tres)
        "alien_cat": [(".", list(range(0, 15)))],          # Mèo Ngoài Hành Tinh của Huh: 0..4 gồng, 5..9 ra đòn, 10..14 thu
        # @CATS
}            # Mewing Cat (2026-12-01): mewing loop, gaze = cast 33
SOUNDS = {  # name in the web game: file in ../catmeme
    "pop": "sfx/pop.wav", "boom": "sfx/boom.wav", "bump": "sfx/bump.wav", "hit": "sfx/hit.wav", "ko": "sfx/ko.wav",
    "wall_tap": "sfx/wall_tap.wav", "wall_slam": "sfx/wall_slam.wav", "impact_mid": "sfx/impact_mid.wav", "impact_heavy": "sfx/impact_heavy.wav",
    "giga_meow2": "sfx/giga_meow2.wav", "giga_meow3": "sfx/giga_meow3.wav", "giga_meow4": "sfx/giga_meow4.wav",
    "clap_cat_smack": "sfx/clap_cat_smack.wav", "clap_cat_whiff": "sfx/clap_cat_whiff.wav", "clap_cat_clap4": "sfx/clap_cat_clap4.wav",
    "cat_disappear": "sfx/cat_disappear.wav", "voice_clap": "assets/cats/clap_cat.ogg"}
SOUNDS.update({"nin_" + _n: f"sfx/ninja_dart/{_n}.wav" for _n in (
    "aim", "throw_1", "throw_2", "dart_hit", "dart_wall", "dash", "swing", "slash_hit", "substitute", "reveal", "poison", "erupt", "erupt_tick")})
# Ninja Cat (2026-12-01): only the CC0 recordings of sfx/ninja_dart/CREDITS.md. NOT copied: smoke_poof, poison_seep, poison_end (ElevenLabs,
# commercial right not checked) and assets/voices/ninja_cat.ogg (no source record).


def ninja_sheet() -> None:
    """Ninja Cat: frames 0..10 of ../catmeme/assets/cats/ninja_cat with the project's own headband (assets/ninja_dart/headband.png)
    placed like Fighter._head_top + hat_offset (0, 0.13), hat_width 0.62, pivot at the band's centre (fighters/ninja_dart_cat.tres)."""
    src = SRC / "assets" / "cats" / "ninja_cat"
    band = Image.open(SRC / "assets" / "ninja_dart" / "headband.png").convert("RGBA")
    frames, pics = [], []
    for n in range(11):
        im = Image.open(src / f"{n:03d}.png").convert("RGBA")
        a = im.getchannel("A")
        x0, y0, x1, y1 = a.getbbox()
        px, rows = a.load(), max(1, int((y1 - y0) * 0.3))
        xs = [x for y in range(y0, y0 + rows) for x in range(x0, x1, 2) if px[x, y] > 127]
        cx = sum(xs) / len(xs) if xs else (x0 + x1) / 2
        bw = round(0.62 * im.width)
        bh = round(bw * band.height / band.width)
        b = band.resize((bw, bh), Image.LANCZOS)
        im.alpha_composite(b, (round(cx - bw / 2), round(y0 + 0.13 * im.height - bh / 2)))
        pics.append(im)
        frames.append(sticker(im))
    cw, ch = frames[0].size
    cols = math.ceil(math.sqrt(len(frames)))
    sheet = Image.new("RGBA", (cols * cw, math.ceil(len(frames) / cols) * ch), (0, 0, 0, 0))
    for n, f in enumerate(frames):
        sheet.paste(f, ((n % cols) * cw, (n // cols) * ch))
    out = ROOT / "assets" / "cats" / "ninja_cat"
    out.mkdir(parents=True, exist_ok=True)
    sheet.save(out / "frames.webp", "WEBP", quality=92, method=6)
    pics[0].save(out / "000.png")
    (out / "frames.json").write_text(json.dumps({"cell": [cw, ch], "cols": cols, "count": len(frames), "idle": 0,
                                                 "source": [f"../catmeme/assets/cats/ninja_cat/{n:03d}.png + ../catmeme/assets/ninja_dart/headband.png" for n in range(11)]},
                                                indent=1), encoding="utf-8")
    print(f"ninja_cat: {len(frames)} frames with headband, cell {cw}x{ch}, {(out / 'frames.webp').stat().st_size // 1024} KB")


SOUNDS.update({"cry_gather": "sfx/cry_gather.wav", "cry_wave": "sfx/cry_wave.wav", "cry_splash": "sfx/cry_splash.wav"})            # Banana Cat: CC0 water (rubberduck); its crying voice is NOT copied: unknown source
SOUNDS.update({"huh_flap": "sfx/kimono_flap.wav", "huh_laser": "sfx/laser.wav", "huh_charge": "sfx/void_charge.wav", "huh_gnarp": "sfx/alien_gnarp.wav",
               "huh_zeep": "sfx/alien_zeep.wav", "huh_glorp": "sfx/alien_glorp.wav", "huh_zeepglorp": "sfx/alien_zeep_glorp.wav", "huh_hum": "sfx/alien_ufo_hum.wav",
               "huh_boing": "sfx/boing.wav", "huh_trombone": "sfx/sad_trombone.wav", "huh_tick": "sfx/tick.wav"})            # Huh Cat (2026-12-01): tiếng "huh?" (assets/cats/huh_cat.ogg) KHÔNG chép: chưa rõ nguồn
SOUNDS["gch_charge_a"] = "sfx/samurai_cheems/charge_a.wav"            # Giga Cheems: thế A rút kiếm (các tiếng khác dùng chung sam_*)


def gch_frames() -> None:
    """Giga Cheems (2026-12-01). The original draws a cut-out rig (assets/cats/giga_cheems/rig + Samurai Cheems' katana layers,
    scripts/giga_cheems_view.gd). The web game uses three pictures composed from the same layers and joints:
    0 katana sheathed at the hip (rest), 1 sword arm raised with the burning blade up (red-lane warning), 2 blade out forward (the cut).
    Joints, grip offsets and angles are the constants of giga_cheems_view.gd; the arm turns about the shoulder as one piece."""
    rig = SRC / "assets" / "cats" / "giga_cheems" / "rig"
    lay = SRC / "assets" / "cats" / "samurai_cheems" / "layers"
    padx, padb = 300, 60                       # room for the blade on either side (the picture is mirrored to face right)
    cw, chh = 572 + 2 * padx, 700 + padb
    S_J, G_J = (91, 312), (55, 598)            # shoulder and grip of the sword arm, px of the 572x700 picture
    KG, KGU, KTIP, KSC, KAX = (267, 350), (325, 370), (600, 459), 0.933, 0.316   # katana layer: grip, guard, tip, scale, own axis

    def aff(im, ang, s, piv, at):           # rotate im by ang (y down) and scale s about piv, piv lands on `at` of the canvas
        c, sn = math.cos(ang), math.sin(ang)
        data = (c / s, sn / s, piv[0] - (c * at[0] + sn * at[1]) / s, -sn / s, c / s, piv[1] - (-sn * at[0] + c * at[1]) / s)
        return im.convert("RGBA").transform((cw, chh), Image.AFFINE, data, Image.BICUBIC)

    def rot(p, ang, piv):
        c, sn = math.cos(ang), math.sin(ang)
        return (piv[0] + c * (p[0] - piv[0]) - sn * (p[1] - piv[1]), piv[1] + sn * (p[0] - piv[0]) + c * (p[1] - piv[1]))

    def katana(names):
        im = Image.new("RGBA", (680, 647), (0, 0, 0, 0))
        for n in names:
            im.alpha_composite(Image.open(lay / f"{n}.png").convert("RGBA"))
        return im

    poses = [("sheath", 0.0, 0.5, ("sheath", "grip")), ("raised", 0.6, -1.95, ("blade", "grip")), ("cut", 0.3, -2.75, ("blade", "grip"))]
    frames, blade = [], []
    S0 = (S_J[0] + padx, S_J[1])
    for name, arm, sword, parts in poses:
        im = Image.new("RGBA", (cw, chh), (0, 0, 0, 0))
        for n in ("body", "arm_r_upper", "arm_r_fore", "arm_r_hand"):
            im.alpha_composite(aff(Image.open(rig / f"{n}.png"), 0.0, 1.0, (0, 0), (padx, 0)))
        for n in ("arm_l_upper", "arm_l_fore"):
            im.alpha_composite(aff(Image.open(rig / f"{n}.png"), arm, 1.0, S_J, S0))
        g = rot((G_J[0] + padx, G_J[1]), arm, S0)
        im.alpha_composite(aff(katana(parts), sword - KAX, KSC, KG, g))
        im.alpha_composite(aff(Image.open(rig / "arm_l_hand.png"), arm, 1.0, S_J, S0))     # the fist closes over the grip
        k = sword - KAX
        gu = (g[0] + KSC * (math.cos(k) * (KGU[0] - KG[0]) - math.sin(k) * (KGU[1] - KG[1])), g[1] + KSC * (math.sin(k) * (KGU[0] - KG[0]) + math.cos(k) * (KGU[1] - KG[1])))
        tp = (g[0] + KSC * (math.cos(k) * (KTIP[0] - KG[0]) - math.sin(k) * (KTIP[1] - KG[1])), g[1] + KSC * (math.sin(k) * (KTIP[0] - KG[0]) + math.cos(k) * (KTIP[1] - KG[1])))
        frames.append(sticker(im))
        sc = H / chh
        pad = (frames[-1].size[1] - H) / 2
        fw, fh = frames[-1].size
        blade.append([round((pad + p * sc) / d, 4) for p, d in ((gu[0], fw), (gu[1], fh), (tp[0], fw), (tp[1], fh))])
    fw, fh = frames[0].size
    sheet = Image.new("RGBA", (fw * 2, fh * 2), (0, 0, 0, 0))
    for n, f in enumerate(frames):
        sheet.paste(f, ((n % 2) * fw, (n // 2) * fh))
    out = ROOT / "assets" / "cats" / "giga_cheems"
    out.mkdir(parents=True, exist_ok=True)
    sheet.save(out / "frames.webp", "WEBP", quality=92, method=6)
    (out / "frames.json").write_text(json.dumps({"cell": [fw, fh], "cols": 2, "count": 3, "idle": 0, "names": [p[0] for p in poses],
                                                 "blade": blade, "source": ["../catmeme/assets/cats/giga_cheems/rig/*.png",
                                                 "../catmeme/assets/cats/samurai_cheems/layers/{sheath,blade,grip}.png"]}, indent=1), encoding="utf-8")
    shutil.copyfile(SRC / "assets" / "cats" / "giga_cheems" / "idle" / "000.png", out / "000.png")
    print(f"giga_cheems: 3 frames, cell {fw}x{fh}")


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


def rig_layers() -> None:
    """Layers of the two jointed cats (src/rigs.js redraws them every frame, 2026-12-03: "con cheem có rút kiếm hay gì đó"). Every layer of a
    cat shares one canvas (Samurai 680x647, Giga 572x700), so only the size changes; the joints in src/rigs.js are in source pixels."""
    sam = SRC / "assets" / "cats" / "samurai_cheems" / "layers"
    gch = SRC / "assets" / "cats" / "giga_cheems" / "rig"
    jobs = [("samurai_cheems", sam, ("body", "hat", "sheath", "grip", "blade", "paw"), .62),
            ("giga_cheems", gch, ("body", "arm_l_upper", "arm_l_fore", "arm_l_hand", "arm_r_upper", "arm_r_fore", "arm_r_hand"), .5)]
    for cat, src, names, k in jobs:
        out = ROOT / "assets" / "cats" / cat / "rig"
        out.mkdir(parents=True, exist_ok=True)
        for n in names:
            im = Image.open(src / f"{n}.png").convert("RGBA")
            im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS).save(out / f"{n}.webp", "WEBP", quality=90, method=6)
        print(f"{cat} rig: {len(names)} layers, {sum(f.stat().st_size for f in out.glob('*.webp')) // 1024} KB")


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
    ninja_sheet()
    shutil.copyfile(SRC / "assets" / "cats" / "oiia_cat" / "idle" / "000.png", ROOT / "assets" / "cats" / "oiia_cat" / "000.png")            # OIIA Cat
    shutil.copyfile(SRC / "assets" / "cats" / "banana_cat" / "000.png", ROOT / "assets" / "cats" / "banana_cat" / "000.png")            # Banana Cat roster picture
    for _n in ("cow", "ufo"):            # Huh Cat: bò và đĩa bay (Fluent Emoji 3D của Microsoft, MIT), ảnh đứng yên của Huh
        shutil.copyfile(SRC / "assets" / "huh_items" / f"{_n}.png", ROOT / "assets" / "cats" / "huh_cat" / f"{_n}.png")
    shutil.copyfile(SRC / "assets" / "cats" / "huh_cat" / "000.png", ROOT / "assets" / "cats" / "huh_cat" / "000.png")
    rig_layers()            # Samurai Cheems and Giga Cheems: jointed pictures
    gch_frames()            # Giga Cheems: three composed pictures + the roster picture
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

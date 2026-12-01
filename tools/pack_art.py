"""Turns AI-drawn pictures (design/gen/<name>/source.png) into game assets and writes their source record.

  python tools/pack_art.py nav_home sk_claw acc_crown ...      (no names = every nav_/sk_/acc_ folder)

- Removes the soft semi-transparent glow the image model leaves around the white sticker rim (hard alpha cut + 1 px soften).
- Trims to the object, pads to a square, resizes: nav_/sk_ -> assets/ui/<name>.png at 192 px, acc_ -> assets/acc/<name>.png at 512 px.
- Appends/refreshes the row in SOURCES.md next to the files (tool, route, date, prompt file, sha256 of the source).
Also writes design/gen/sheet_a.png: every packed picture on the cream panel colour, to check by eye.
"""
import hashlib
import json
import sys
from pathlib import Path

from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
GEN = ROOT / "design" / "gen"
OUT = {"nav_": ("ui", 192), "sk_": ("ui", 192), "aura_": ("ui", 192), "ui_": ("ui", 192), "dt_": ("ui", 128), "mk_": ("ui", 256), "acc_": ("acc", 512)}


def pack(name: str) -> Path:
    folder, size = next(v for k, v in OUT.items() if name.startswith(k))
    im = Image.open(GEN / name / "source.png").convert("RGBA")
    a = im.getchannel("A").point(lambda v: 255 if v >= 200 else 0).filter(ImageFilter.GaussianBlur(1.2))
    im.putalpha(a)
    box = a.point(lambda v: 255 if v > 8 else 0).getbbox()
    im = im.crop(box)
    side = round(max(im.size) * 1.04)
    sq = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    sq.alpha_composite(im, ((side - im.width) // 2, (side - im.height) // 2))
    sq = sq.resize((size, size), Image.LANCZOS)
    dst = ROOT / "assets" / folder / f"{name}.png"
    dst.parent.mkdir(parents=True, exist_ok=True)
    sq.save(dst, optimize=True)
    return dst


def record(names):
    for folder in {OUT[next(k for k in OUT if n.startswith(k))][0] for n in names}:
        f = ROOT / "assets" / folder / "SOURCES.md"
        rows = {}
        if f.exists():
            for line in f.read_text(encoding="utf-8").splitlines():
                if line.startswith("| `"):
                    rows[line.split("`")[1]] = line
        for n in names:
            if OUT[next(k for k in OUT if n.startswith(k))][0] != folder:
                continue
            log = json.loads((GEN / n / "log.json").read_text(encoding="utf-8"))
            src = hashlib.sha256((GEN / n / "source.png").read_bytes()).hexdigest()[:16]
            rows[f"{n}.png"] = (f"| `{n}.png` | GPT Image via 9router `{log['route']}` (model reported: {log.get('returned_model', '?')}), "
                                f"{log['date']} | `design/gen/{n}/prompt.txt` | {src}… |")
        head = ("# Nguồn hình\n\nVẽ bằng AI theo phong cách C (mập dễ thương) (học từ Capybara Go, không vệt bóng; `docs/ART_STYLE.md`, `design/styles/capy_like.txt`), chủ dự án duyệt phong cách ngày 2026-11-30.\n"
                "Hình do mô hình OpenAI tạo; theo điều khoản của OpenAI, người dùng sở hữu đầu ra và được dùng thương mại.\n"
                "Xử lý sau: `tools/pack_art.py` (cắt quầng mờ, cắt sát, đưa về hình vuông).\n\n"
                "| File | Công cụ | Lời nhắc | SHA-256 ảnh gốc (16 ký tự đầu) |\n|---|---|---|---|\n")
        f.write_text(head + "\n".join(rows[k] for k in sorted(rows)) + "\n", encoding="utf-8")


def sheet(paths):
    cell = 200
    cols = 7
    s = Image.new("RGBA", (cols * cell, -(-len(paths) // cols) * cell), "#f6ecd2")
    for i, p in enumerate(paths):
        im = Image.open(p)
        im.thumbnail((cell - 20, cell - 20))
        s.alpha_composite(im, ((i % cols) * cell + (cell - im.width) // 2, (i // cols) * cell + (cell - im.height) // 2))
    s.save(GEN / "sheet_a.png")


if __name__ == "__main__":
    names = sys.argv[1:] or sorted(p.name for p in GEN.iterdir() if p.is_dir() and p.name.startswith(tuple(OUT)) and (p / "source.png").exists())
    paths = [pack(n) for n in names]
    record(names)
    sheet(paths)
    print(len(paths), "packed")

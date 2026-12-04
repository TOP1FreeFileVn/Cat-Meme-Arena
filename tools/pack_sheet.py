"""Cắt một tờ 2 x 2 hình (nền hồng cánh sen, vẽ bằng tools/gen_image.py qua Gemini: mô hình này không trả nền trong suốt) thành 4 icon.

    python tools/pack_sheet.py <thư mục trong design/gen> <tên 1> <tên 2> <tên 3> <tên 4> [--size 192] [--to assets/ui]

Thứ tự tên: trên trái, trên phải, dưới trái, dưới phải. Ghi <tên>.png (vuông, trong suốt) và thêm dòng vào SOURCES.md cạnh file.
"""
import hashlib, json, sys
from pathlib import Path
import numpy as np
from PIL import Image
from pack_paws import cut

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    a = sys.argv[1:]
    size, to = 192, "assets/ui"
    if "--size" in a:
        i = a.index("--size"); size = int(a[i + 1]); del a[i:i + 2]
    if "--to" in a:
        i = a.index("--to"); to = a[i + 1]; del a[i:i + 2]
    sheet, names = a[0], a[1:5]
    d = ROOT / "design" / "gen" / sheet
    raw = (d / "source.png").read_bytes()
    log = json.loads((d / "log.json").read_text(encoding="utf-8"))
    px = cut(np.array(Image.open(d / "source.png").convert("RGB")))
    h, w = px.shape[:2]
    out = ROOT / to
    src = out / "SOURCES.md"
    lines = src.read_text(encoding="utf-8").rstrip("\n").split("\n")
    for n, name in enumerate(names):
        q = px[(n // 2) * h // 2:(n // 2 + 1) * h // 2, (n % 2) * w // 2:(n % 2 + 1) * w // 2]
        ys, xs = np.where(q[..., 3] > 24)
        im = Image.fromarray(q[ys.min():ys.max() + 1, xs.min():xs.max() + 1].copy(), "RGBA")
        side = round(max(im.size) * 1.06)
        sq = Image.new("RGBA", (side, side), (0, 0, 0, 0)); sq.paste(im, ((side - im.width) // 2, (side - im.height) // 2))
        sq.resize((size, size), Image.LANCZOS).save(out / f"{name}.png", optimize=True)
        row = f"| `{name}.png` | Gemini image via 9router `{log.get('route', '?')}` (tờ 2 x 2, ô {n + 1}; cắt bằng `tools/pack_sheet.py`), {log.get('date', '?')} | `design/gen/{sheet}/prompt.txt` | {hashlib.sha256(raw).hexdigest()[:16]}… |"
        lines = [l for l in lines if not l.startswith(f"| `{name}.png`")] + [row]
        print(name, "ok")
    src.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""Cắt hai tờ hình tay mèo (4 tay / tờ, nền hồng cánh sen) thành các file trong suốt ở assets/paw/.

    python tools/pack_paws.py

Đọc design/gen/paws_a1 và paws_b1 (vẽ bằng tools/gen_image.py), ghi assets/paw/paw_<id>.png và assets/paw/SOURCES.md.
Mô hình trả ảnh không có kênh trong suốt nên phải tách nền theo màu. Vệt bóng (nếu mô hình lỡ vẽ) được tô lại bằng màu nền của món:
chủ dự án không nhận hình có vệt bóng.
"""
import hashlib, json, sys
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SHEETS = {"paws_a1": ["white", "orange", "black", "grey"], "paws_b1": ["box", "mitten", "dino", "lucky"]}
SIZE = 256


def cut(rgb: np.ndarray) -> np.ndarray:
    """Nền hồng cánh sen → trong suốt, gỡ viền hồng ở mép."""
    f = rgb.astype(np.float32)
    r, g, b = f[..., 0], f[..., 1], f[..., 2]
    m = np.minimum(r, b) - g                                  # hồng cánh sen: đỏ và lam cao, lục thấp
    a = np.clip(1 - (m - 40) / 110, 0, 1)
    bg = np.array([253, 20, 249], np.float32)
    aa = np.maximum(a, .02)[..., None]
    col = np.clip((f - (1 - aa) * bg) / aa, 0, 255)           # màu thật của điểm ở mép (bỏ phần nền lẫn vào)
    return np.dstack([col, a * 255]).astype(np.uint8)


def unshine(px: np.ndarray, name: str) -> np.ndarray:
    if name != "box":
        return px
    r, g, b, a = (px[..., i].astype(np.int32) for i in range(4))
    body = (a > 200) & (r > 170) & (g < 80) & (b < 80)        # đỏ nền của găng
    base = np.median(px[body][:, :3], axis=0)
    shine = (a > 200) & (r > 215) & (g > 82) & (b > 70) & (g < 170)   # mảng hồng nhạt = vệt bóng
    px[shine, :3] = base
    return px


def main() -> int:
    out = ROOT / "assets" / "paw"
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    for sheet, names in SHEETS.items():
        d = ROOT / "design" / "gen" / sheet
        src = d / "source.png"
        raw = src.read_bytes()
        log = json.loads((d / "log.json").read_text(encoding="utf-8")) if (d / "log.json").exists() else {}
        px = cut(np.array(Image.open(src).convert("RGB")))
        h, w = px.shape[:2]
        for n, name in enumerate(names):
            q = px[(n // 2) * h // 2:(n // 2 + 1) * h // 2, (n % 2) * w // 2:(n % 2 + 1) * w // 2].copy()
            q = unshine(q, name)
            ys, xs = np.where(q[..., 3] > 24)
            q = q[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
            im = Image.fromarray(q, "RGBA")
            k = SIZE / max(im.size)
            im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
            im.save(out / f"paw_{name}.png", optimize=True)
            rows.append(f"| `paw_{name}.png` | {log.get('tool', 'Gemini image')} `{log.get('route', 'ag/gemini-3.1-flash-image')}`, {log.get('date', '2026-12-04')} | `design/gen/{sheet}/prompt.txt` (ô {n + 1} trên 4) | {hashlib.sha256(raw).hexdigest()[:16]}… |")
            print(f"paw_{name}.png {im.size}")
    (out / "SOURCES.md").write_text("\n".join([
        "# Nguồn hình tay mèo", "",
        "Vẽ bằng AI theo phong cách C (mập dễ thương) (`docs/ART_STYLE.md`, `design/styles/capy_like.txt`), 2026-12-04.",
        "Hình do mô hình Gemini của Google tạo qua 9router; theo điều khoản của Google, người dùng được dùng đầu ra cho mục đích thương mại và tự chịu trách nhiệm về nội dung.",
        "Xử lý sau: `tools/pack_paws.py` (tách nền hồng, cắt sát, tô lại vệt bóng trên găng đấm bốc, thu về 256 px).", "",
        "| File | Công cụ | Lời nhắc | SHA-256 ảnh gốc (16 ký tự đầu) |", "|---|---|---|---|", *rows, ""]), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())

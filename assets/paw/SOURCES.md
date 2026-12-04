# Nguồn hình tay mèo

Vẽ bằng AI theo phong cách C (mập dễ thương) (`docs/ART_STYLE.md`, `design/styles/capy_like.txt`), 2026-12-04.
Hình do mô hình Gemini của Google tạo qua 9router; theo điều khoản của Google, người dùng được dùng đầu ra cho mục đích thương mại và tự chịu trách nhiệm về nội dung.
Xử lý sau: `tools/pack_paws.py` (tách nền hồng, cắt sát, tô lại vệt bóng trên găng đấm bốc, thu về 256 px).

| File | Công cụ | Lời nhắc | SHA-256 ảnh gốc (16 ký tự đầu) |
|---|---|---|---|
| `paw_white.png` | tools/gen_image.py via 9router `ag/gemini-3.1-flash-image`, 2026-12-04 | `design/gen/paws_a1/prompt.txt` (ô 1 trên 4) | 40e6da79d56b0296… |
| `paw_orange.png` | tools/gen_image.py via 9router `ag/gemini-3.1-flash-image`, 2026-12-04 | `design/gen/paws_a1/prompt.txt` (ô 2 trên 4) | 40e6da79d56b0296… |
| `paw_black.png` | tools/gen_image.py via 9router `ag/gemini-3.1-flash-image`, 2026-12-04 | `design/gen/paws_a1/prompt.txt` (ô 3 trên 4) | 40e6da79d56b0296… |
| `paw_grey.png` | tools/gen_image.py via 9router `ag/gemini-3.1-flash-image`, 2026-12-04 | `design/gen/paws_a1/prompt.txt` (ô 4 trên 4) | 40e6da79d56b0296… |
| `paw_box.png` | tools/gen_image.py via 9router `ag/gemini-3.1-flash-image`, 2026-12-04 | `design/gen/paws_b1/prompt.txt` (ô 1 trên 4) | b0611f2b7cedeee7… |
| `paw_mitten.png` | tools/gen_image.py via 9router `ag/gemini-3.1-flash-image`, 2026-12-04 | `design/gen/paws_b1/prompt.txt` (ô 2 trên 4) | b0611f2b7cedeee7… |
| `paw_dino.png` | tools/gen_image.py via 9router `ag/gemini-3.1-flash-image`, 2026-12-04 | `design/gen/paws_b1/prompt.txt` (ô 3 trên 4) | b0611f2b7cedeee7… |
| `paw_lucky.png` | tools/gen_image.py via 9router `ag/gemini-3.1-flash-image`, 2026-12-04 | `design/gen/paws_b1/prompt.txt` (ô 4 trên 4) | b0611f2b7cedeee7… |

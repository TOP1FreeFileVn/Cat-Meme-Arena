# Giga Cheems

Chép từ dự án gốc `../catmeme` ngày 2026-12-01 (chủ dự án: "bổ sung mèo từ game vào"), bằng `tools/build_cat_frames.py`. Không vẽ mới.

| File | Lấy từ | Ghi chú |
|---|---|---|
| `000.png` | `../catmeme/assets/cats/giga_cheems/idle/000.png` | Hình đứng (thẻ mèo, màn chọn mèo) |
| `frames.webp` + `frames.json` | `../catmeme/assets/cats/giga_cheems/rig/` (body, arm_l_*, arm_r_*) + `../catmeme/assets/cats/samurai_cheems/layers/` (sheath, grip, blade) | 3 hình ghép: tra kiếm bên hông, giơ kiếm lên (lúc hiện đường đỏ), kiếm chĩa ra trước (lúc chém). Khớp vai / tay cầm kiếm và góc kiếm lấy đúng hằng số trong `scripts/giga_cheems_view.gd`; cánh tay cầm kiếm xoay quanh vai như một khối |

Nguồn gốc theo `../catmeme/assets/cats/giga_cheems/SOURCES.md`: hình đứng là ảnh sửa bằng AI (`cx/gpt-image-2.5` qua 9router, 2026-11-18):
thân là ảnh Giga Cat dạng 4 (ảnh AI gigachad cat trên Pinterest), đầu và nón từ Samurai Cheems. Các lớp tay (`rig/`) cắt từ chính hình
đó. Kiếm là lớp của Samurai Cheems (nguồn ghi ở `assets/cats/samurai_cheems/SOURCES.md`). Lửa, vệt chém, màn đen trắng vẽ bằng code
(`index.html`, `src/stage3d.js`).
Rủi ro bản quyền khi làm game: **cao** (theo `../catmeme/docs/risk_assessment.md`: meme Samurai Cheems của nurakid, chó Balltze (Cheems),
thân từ ảnh gigachad cat; muốn bán thật thì vẽ lại nhân vật mới và đổi tên).

`rig/*.webp` (2026-12-03): các lớp body, arm_l_*, arm_r_* trong `../catmeme/assets/cats/giga_cheems/rig/`, chỉ thu nhỏ; `src/rigs.js` ghép lại theo khớp. Nguồn và rủi ro như trên.

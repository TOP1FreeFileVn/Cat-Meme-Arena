# Huh Cat

Chép từ dự án gốc `../catmeme` ngày 2026-12-01 bằng `tools/build_cat_frames.py`:

- `frames.webp` + `frames.json`: khung 000..017 của `../catmeme/assets/cats/huh_cat/` (đứng yên = 000; quay đầu "huh?" = 007..017, đúng
  `windup_frames` / `attack_frames` / `recovery_frames` của `fighters/huh_cat.tres`), thêm viền sticker như các mèo có sẵn khác.
- `000.png`: `../catmeme/assets/cats/huh_cat/000.png` (ảnh trong danh sách mèo).
- `cow.png`, `ufo.png`: `../catmeme/assets/huh_items/cow.png`, `ufo.png` = Microsoft Fluent Emoji, kiểu 3D ("Cow", "Flying saucer"),
  https://github.com/microsoft/fluentui-emoji (`assets/<tên>/3D/`), **giấy phép MIT** (cho phép thương mại; giữ ghi công Microsoft).

Nguồn khung hình theo `../catmeme/assets/cats/huh_cat/SOURCES.md`: cắt từ video tổng hợp meme trên YouTube
(https://www.youtube.com/watch?v=lSytizU_nnA). Con mèo là Ben ("Bender"); Know Your Meme ghi chủ là TikTok @planetvenus500, nguồn khác ghi
@benchonkycat / Nellie Cage. Clip gốc tháng 9/2021 đã bị xoá. **Không có giấy phép**, hình của bên thứ ba dùng kiểu meme.
Rủi ro bản quyền khi làm game: **cao** (`../catmeme/docs/risk_assessment.md`). Chủ dự án chấp nhận tạm (2026-12-01); muốn gỡ thì đặt
`HIDE_RISK='high'` trong `index.html`.

Tiếng "huh?" của bản gốc (`../catmeme/assets/cats/huh_cat.ogg`) **không** chép: dự án gốc không có hồ sơ nguồn cho file đó.

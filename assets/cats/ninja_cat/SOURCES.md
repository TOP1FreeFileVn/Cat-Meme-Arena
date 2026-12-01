# Ninja Cat

Dựng từ dự án gốc `../catmeme` ngày 2026-12-01 bằng `tools/build_cat_frames.py` (hàm `ninja_sheet`):

- `frames.webp`, `frames.json`: 11 khung `../catmeme/assets/cats/ninja_cat/000.png` .. `010.png` (đúng `frames_dir`, `idle_frame`,
  `windup_frames` 0..4, `attack_frames` 5..10, `recovery_frames` 4..0 của `fighters/ninja_dart_cat.tres`), mỗi khung đã gắn băng đô và viền
  sticker trắng. `000.png`: khung 0 có băng đô (hình trong danh sách mèo).
- Băng đô: `../catmeme/assets/ninja_dart/headband.png`, **của dự án gốc** (vẽ bằng code, `tools/make_ninja_dart_band.py`, không dùng hình
  ngoài; `../catmeme/assets/ninja_dart/SOURCES.md`). Đặt như bản gốc: đỉnh đầu (`Fighter._head_top`) + `hat_offset` (0, 0,13), rộng 0,62
  chiều ngang hình, tâm băng ở điểm đó.

Nguồn hình mèo theo `../catmeme/assets/cats/ninja_cat/SOURCES.md`: **chưa xác minh** (meme mèo 3D low-poly "Kung Fu Cat" lan truyền trên
TikTok/Douyin, không rõ tác giả). **Không có giấy phép.** Rủi ro bản quyền khi làm game: **vừa** (`../catmeme/docs/risk_assessment.md`,
dòng `ninja_cat`). Chủ dự án chấp nhận tạm (2026-12-01); muốn gỡ thì đặt `HIDE_RISK='medium'` trong `index.html`.

Bộ chiêu (phi tiêu độc, trảm, thế thân, độc hai giai đoạn) là ý tưởng của khán giả **@DigoMoon** (bình luận YouTube, ảnh chụp ở
`../catmeme/design/viewer_requests/source/ninja_cat_dart_comment_digomoon.png`); giữ ghi công. Kunai, khúc gỗ, vệt chém, khói, giọt độc:
vẽ bằng code trong `index.html` và `src/stage3d.js`.

Không chép: tiếng mèo `../catmeme/assets/voices/ninja_cat.ogg` (không có hồ sơ nguồn).

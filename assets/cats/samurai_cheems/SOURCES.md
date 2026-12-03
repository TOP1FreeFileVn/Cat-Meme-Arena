# Samurai Cheems

Chép từ dự án gốc `../catmeme` ngày 2026-12-01 (chủ dự án: "bổ sung mèo từ game vào"), bằng `tools/build_cat_frames.py`. Không vẽ mới.

| File | Lấy từ | Ghi chú |
|---|---|---|
| `000.png` | `../catmeme/assets/cats/samurai_cheems/idle/000.png` | Ảnh ghép sẵn: đội nón, tra kiếm |
| `frames.webp` + `frames.json` | `idle/000.png` và các lớp trong `layers/` (body, hat, sheath, grip, blade, paw) | 4 hình: đội nón tra kiếm, đội nón cầm kiếm, không nón tra kiếm, không nón cầm kiếm (dạng lửa) |

Nguồn gốc theo `../catmeme/assets/cats/samurai_cheems/README.md`: các lớp được tạo bằng công cụ vẽ ảnh qua 9router ngày 2026-10-30 từ hai
ảnh tham khảo đăng lại trên mạng (không phải tranh mã mở); việc tạo ảnh không xác lập quyền với ảnh tham khảo gốc.
Rủi ro bản quyền khi làm game: **vừa** (theo `../catmeme/docs/risk_assessment.md`; meme Samurai Cheems của Benson/BensonHub, chó Cheems).
Chủ dự án chấp nhận rủi ro tạm thời (2026-12-01): "giờ tôi sẽ chấp nhận rủi ro vài con khi có tiền rồi xóa sau".

`rig/*.webp` (2026-12-03): các lớp body, hat, sheath, grip, blade, paw trong `../catmeme/assets/cats/samurai_cheems/layers/`, chỉ thu nhỏ; `src/rigs.js` ghép lại theo khớp. Nguồn và rủi ro như trên.

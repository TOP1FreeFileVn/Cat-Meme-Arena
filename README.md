# Cat Meme Arena (web)

Web game: người chơi chụp ảnh mèo nhà mình, game tự cắt nền, chọn một ý tưởng, nhận thẻ mèo có chỉ số và chiêu trong
khoảng lực chiến cho phép, rồi cho đấu với mèo có sẵn hoặc mèo của người khác qua mã thách đấu.

Đây là bản thử (prototype) trong một file `index.html`. Dự án quay video Shorts nằm riêng ở `../catmeme`.

## Chạy

```
python tools/serve.py          # chỉ máy này
python tools/serve.py --lan    # thêm điện thoại cùng Wi-Fi, in ra địa chỉ
```

rồi mở `http://127.0.0.1:8778/`.

## Cấu trúc

| Đường dẫn | Nội dung |
|---|---|
| `index.html` | Toàn bộ game: giao diện, cắt nền, luật trận đấu, công thức lực chiến, bộ lệnh `CMDS` |
| `assets/cats/<id>/000.png` | Ba mèo có sẵn (Pop Cat, Clap Cat, Giga Cat), chép từ `../catmeme`; nguồn ở `SOURCES.md` cạnh ảnh |
| `assets/fonts/` | Be Vietnam Pro Black (OFL), giấy phép cạnh file |
| `src/stage3d.js` | Phần hình bằng three.js: sân đấu, mèo, hiệu ứng, khung trưng bày mèo. Chỉ vẽ, không chứa luật |
| `tools/build_cat_frames.py` | Ghép khung hình động và chép âm thanh của mèo có sẵn từ `../catmeme` vào `assets/` |
| `assets/sfx/` | Âm thanh chép từ dự án gốc, nguồn ở `SOURCES.md` |
| `tools/fit_cat_power.py` | Tính hệ số công thức lực chiến từ chính mô phỏng trong `index.html` |
| `tools/serve.py` | Máy chủ chạy thử: file tĩnh (kèm header cho phép chạy nhiều luồng) và API duyệt mèo đấu online |
| `tools/admin.html` | Trang duyệt của chủ dự án, mở tại `/admin?token=...` (địa chỉ đầy đủ do `serve.py` in ra lúc khởi động) |
| `data/` | Ảnh người chơi gửi duyệt và token trang duyệt. Không nằm trong git |
| `tools/smoke_test.py` | Bài kiểm tra tự động bằng Chrome không giao diện |
| `vendor/`, `models/` | Thư viện và model của bên thứ ba, kèm hồ sơ nguồn |
| `docs/` | Đánh giá nền tảng, đề xuất kinh doanh, nghiên cứu cách kiếm tiền (2026-11-29) |

## Mã mở dùng trong game

| Thành phần | Ở đâu | Giấy phép | Dùng để |
|---|---|---|---|
| Transformers.js 3.8.1 (Hugging Face) kèm ONNX Runtime Web (Microsoft) | `vendor/transformers/` | Apache-2.0 / MIT | Chạy model trong trình duyệt |
| three.js 0.186.1 | `vendor/three/` | MIT | Vẽ sân đấu, mèo và hiệu ứng bằng WebGL |
| U²-Netp `BritishWerewolf/U-2-Netp` | `models/` | Apache-2.0 | Tự cắt mèo khỏi nền (4,6 MB, khoảng 1 giây) |
| SlimSAM `Xenova/slimsam-77-uniform` | `models/` | Apache-2.0 | Sửa bản cắt theo điểm chạm (khoảng 14 MB, chỉ tải khi cần) |

Nguồn, phiên bản và SHA-256 ở `vendor/SOURCES.md` và `models/SOURCES.md`. Game không gọi ra mạng ngoài; ảnh của người chơi
được xử lý ngay trên máy họ.

## Kiểm tra

```
python tools/smoke_test.py            # máy tính
python tools/smoke_test.py out/smoke_mobile --mobile   # giả lập điện thoại chậm 4 lần
```

Kế hoạch và nhật ký từng bước: `docs/ROADMAP.md`.

## Lực chiến

`LC = 1000 × e^(b/6) × máu^0,76 × sát thương^0,89 × tốc độ^0,41 × hệ số chiêu`. Hệ số khớp từ 500 mèo ngẫu nhiên, mỗi
con 108 trận. Sau khi tính bằng công thức, game đo lại bằng 108 trận với 9 mèo chuẩn và chỉnh chỉ số cho tới khi lực
chiến đo được nằm trong 950 đến 1050. Tính lại hệ số: bật máy chủ như trên rồi chạy `python tools/fit_cat_power.py`.

## Chưa có

AI thật để đọc ý tưởng, âm thanh, đấu qua mạng, thanh toán, kiểm tra trên điện thoại. Xem `CLAUDE.md`.

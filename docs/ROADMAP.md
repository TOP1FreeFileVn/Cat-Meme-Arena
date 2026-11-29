# Chiến lược và các bước (lập 2026-11-30)

## Mục tiêu

Đưa một bản web chơi được lên mạng, kéo người xem từ Shorts vào, và đo ba con số quyết định có làm tiếp hay không.
Tiền đến sau: thứ được bán là ý tưởng của người chơi (lượt AI dựng ý tưởng thành mèo), không phải hình meme.

Ba con số (ngưỡng do Gemini đề xuất, chưa kiểm chứng; xem `game_business_proposal.md`):

| Chỉ số | Làm tiếp | Dừng hoặc sửa |
|---|---|---|
| Người xem Short có lời kêu gọi → mở game | từ 0,15% | dưới 0,05% |
| Quay lại sau 1 ngày | từ 30% | dưới 15% |
| Người chơi ngày đầu tạo từ 2 mèo, hoặc đấu Boss từ mã | từ 25% | thấp hơn |

## Nguyên tắc sắp thứ tự

1. Việc nào có thể làm cả kế hoạch đổ thì làm trước. Người xem Shorts dùng điện thoại, nên điện thoại đi trước AI và tiền.
2. Mỗi bước có điều kiện "xong khi", kiểm bằng `tools/smoke_test.py` và ảnh chụp.
3. Chưa đo được thì chưa tối ưu, chưa có người chơi thì chưa bán.

## Các bước

| # | Bước | Xong khi | Cần chủ dự án | Trạng thái |
|---|---|---|---|---|
| 1 | **Nền móng**: thư viện và model nằm trong dự án (không phụ thuộc CDN), có bài kiểm tra tự động | `smoke_test.py` PASS, không có yêu cầu nào ra ngoài dự án | Đồng ý tạo git | Xong 2026-11-30 (trừ git) |
| 2 | **Chạy tốt trên điện thoại**: cắt nền và cân lực chiến đủ nhanh, giao diện vừa màn hình, chụp ảnh trực tiếp | Trên máy giả lập chậm 4 lần: cắt lần đầu dưới 20 giây, tạo thẻ dưới 2 giây. Chủ dự án thử trên điện thoại thật thấy ổn | Thử trên điện thoại thật | Tiếp theo |
| 3 | **AI thật đọc ý tưởng**: server nhỏ giữ key, AI trả về đúng khuôn chỉ số và chiêu, từ chối ý tưởng mượn nhân vật có chủ, giới hạn lượt | Gõ ý tưởng lạ ra mèo hợp ý; ý tưởng "mèo Pikachu" bị từ chối; key không nằm trong trang | Chọn AI nào cho bản thật, cấp key | |
| 4 | **Vòng lặp với Shorts**: link `?c=CAT-...` mở thẳng trận thách đấu Boss, bảng "mèo của tuần", gửi mèo (ảnh + mã) cho kênh | Mở link từ điện thoại vào trận trong 2 chạm | Cách nhận mèo người chơi gửi | |
| 5 | **Âm thanh**: tiếng va chạm, chiêu, thắng thua, bằng bản ghi CC0 có ghi nguồn | Mỗi tiếng có `SOURCES.md`; có nút tắt tiếng | Nghe và duyệt | |
| 6 | **Đo lường**: đếm ẩn danh số người mở game, tạo mèo, đấu, quay lại hôm sau | Xem được ba con số ở trên | Chọn công cụ đếm | |
| 7 | **Đưa lên mạng**: hosting tĩnh miễn phí, tên miền, điều khoản sử dụng và chính sách quyền riêng tư (quyền dùng ý tưởng và ảnh của người chơi) | Mở được bằng link công khai trên điện thoại | Tài khoản hosting, tên game, tên miền | |
| 8 | **Chạy thử 2 tuần với Shorts** rồi quyết | Có đủ khoảng 1.500 người chơi để đọc ba con số | Đăng Shorts có lời kêu gọi | |
| 9 | **Kiếm tiền** (chỉ khi bước 8 đạt): gói lượt AI, gói tắt quảng cáo và tiện ích, mạng quảng cáo khi vượt 100.000 khách mỗi tháng | Xem `monetization_research.md` | Tài khoản thanh toán (Paddle) | |

Để sau, không nằm trong chuỗi này: bản mèo tự vẽ trên Google Play, đấu qua mạng, Roblox.

## Nhật ký

### Bước 1, 2026-11-30

- Chép Transformers.js 3.8.1 và ONNX Runtime Web vào `vendor/transformers/`, model SlimSAM vào `models/`; ghi nguồn, giấy
  phép và SHA-256 ở `vendor/SOURCES.md`, `models/SOURCES.md`. Game không còn gọi ra CDN.
- Viết `tools/smoke_test.py`: mèo có sẵn → thẻ → đấu → kết quả; ảnh → cắt nền → ý tưởng → thẻ; mã chia sẻ. Kết quả PASS.
- Đo tốc độ (Chrome không giao diện, vẽ bằng phần mềm nên chậm hơn máy thật có GPU):

| | Máy tính | Giả lập điện thoại (chậm 4 lần) |
|---|---|---|
| Mở trang | 1,1 giây | 1,3 giây |
| Cắt nền lần đầu | 18 giây | 80 giây |
| Chạm sửa một lần | khoảng 0,7 giây | khoảng 3,5 giây |
| Ý tưởng → thẻ mèo | 4,1 giây | 8,1 giây |

- Kết luận: tốc độ trên điện thoại là rủi ro lớn nhất, nên bước 2 là điện thoại.
- Dung lượng tải lần đầu: khoảng 36 MB cho bộ cắt nền (22 MB thư viện + 14 MB model), chỉ tải khi người chơi chọn ảnh.
- Còn lại của bước 1: chưa tạo git (chờ chủ dự án đồng ý).

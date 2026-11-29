# Đánh giá hình thức kinh doanh: Web, Google Play, Roblox (2026-11-29)

Game được đánh giá: game mobile mèo vẽ lại (tier C, tự vẽ) kiểu Capybara Go, đánh tự động kiểu roguelike, làm bằng
Godot, kéo người chơi từ kênh YouTube Shorts (khoảng 2 triệu người xem/tháng, nam 25–34, 97% người mới).
Các con số phí và chia doanh thu là ước lượng, cần kiểm lại trước khi đưa vào pitch.

## So sánh

| | **Web** (CrazyGames, Poki, web riêng) | **Google Play** | **Roblox** |
|---|---|---|---|
| Kiếm tiền bằng | Quảng cáo trong game (chủ yếu), portal chia doanh thu với bạn | Mua trong game (gói, battle pass, gacha skin) + quảng cáo có thưởng | Game pass, vật phẩm mua lẻ, Premium Payouts; đổi Robux ra tiền qua DevEx |
| Bị cắt bao nhiêu | Portal giữ khoảng một nửa doanh thu quảng cáo | Google lấy 15% (1 triệu USD đầu mỗi năm), sau đó 30% | Roblox giữ khoảng 30% mỗi giao dịch. Đổi ra tiền theo tỷ giá DevEx (khoảng 0,0038 USD/Robux) nên thực nhận chỉ cỡ 25–30% số tiền người chơi bỏ ra |
| Chi phí bắt đầu | Gần như 0 | 25 USD phí tài khoản. Tài khoản cá nhân mới phải cho khoảng 12 người test kín 14 ngày trước khi phát hành | 0, nhưng phải đủ 13 tuổi, xác minh danh tính và có tối thiểu 30.000 Robux mới rút được tiền |
| Dùng lại code Godot | Có (xuất web), nhưng bản web của dự án đang có lỗi chưa sửa | Có (xuất Android), dùng được gần hết | Không. Phải viết lại toàn bộ bằng Luau trong Roblox Studio, hình 2D cũng phải làm lại |
| Hợp với khán giả Shorts | Tốt nhất: bấm link là chơi, không cần cài | Khá: cần cài app, mỗi bước thêm vào lại mất bớt người | Kém: người chơi chủ yếu dưới 18, game phải hợp kiểu chơi Roblox (chơi nhiều người, tycoon, obby) |
| Rủi ro bản quyền hình mèo meme | Thấp–vừa, portal có thể gỡ khi có khiếu nại | Cao nhất: một khiếu nại có thể làm gỡ app, nặng thì khoá tài khoản | Cao: Roblox kiểm duyệt gắt chuyện IP |
| Tiềm năng doanh thu | Thấp: chỉ quảng cáo, giá quảng cáo trên web thấp | Cao nhất nếu giữ chân người chơi tốt (mô hình của Capybara Go) | Có thể rất cao nếu game thành hit, nhưng phải cạnh tranh trong một hệ khác hẳn |

## Đánh giá từng nền tảng

**Web: để thử, không phải nguồn tiền chính.**
Rẻ và nhanh nhất để đo xem người xem Shorts có chịu bấm vào chơi không, chơi bao lâu, có quay lại không. Tiền quảng
cáo trên web nhỏ; thứ có giá trị nhất ở đây là số liệu để đưa vào pitch.

**Google Play: nên là nguồn tiền chính.**
- Mô hình kết hợp: miễn phí, quảng cáo có thưởng (xem quảng cáo để hồi sinh hoặc nhân đôi phần thưởng), mua gói hoặc
  battle pass, và skin mèo.
- Mèo trong app phải là bản tự vẽ lại (tier C), không dùng hình cắt từ meme.
- Cần làm thêm: tích hợp thanh toán và quảng cáo (Godot có plugin AdMob và Google Play Billing), chính sách quyền riêng
  tư, và đợt test kín 14 ngày.
- Pháp lý Việt Nam: game cho người Việt có nạp tiền thường cần giấy phép theo Nghị định 147/2024; game online nhiều
  người chơi (G1) phải là doanh nghiệp mới được cấp phép. Cách an toàn lúc đầu là phát hành quốc tế và tắt thị trường
  Việt Nam trên Play Console. Hỏi người làm luật hoặc làm publisher trước khi bật nạp tiền.

**Roblox: để sau, nếu làm thì là một dự án riêng.**
Không dùng lại được gì từ Godot, khán giả lệch với kênh, tiền rút ra bị cắt sâu. Chỉ đáng làm khi có ý tưởng hợp Roblox
(ví dụ đấu trường mèo nhiều người chơi hoặc sưu tầm mèo); kênh Shorts có thể dùng để quảng bá.

## Thứ tự đề xuất

1. **Web trước** (2–4 tuần): bản nhỏ với khoảng 6 mèo thử nghiệm, gắn link vào Shorts, đo tỷ lệ bấm, thời gian chơi
   và tỷ lệ quay lại sau 1 ngày (D1). Đây là số liệu cho cuộc thi khởi nghiệp.
2. **Google Play** khi D1 đủ tốt: mô hình kết hợp ở trên, phát hành quốc tế, chưa mở Việt Nam cho tới khi rõ giấy phép.
3. **Roblox** chỉ khi hai bước trên đã có kết quả và có ý tưởng riêng cho nó.

Điểm yếu lớn nhất: kênh nhiều view nhưng ít người theo dõi (khoảng 0,13% người xem đăng ký), nên số người đi từ video
sang game nhiều khả năng thấp. Bước 1 là để đo chuyện này trước khi bỏ nhiều công sức.

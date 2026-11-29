# Nghiên cứu cách kiếm tiền cho game web (2026-11-29)

Bối cảnh: game web tự thiết kế mèo, dùng mèo meme thật (chủ dự án đã quyết), chạy trên web riêng, kéo người chơi từ kênh
Shorts (khoảng 6,1 triệu lượt xem / 28 ngày). Các tài liệu liên quan: `game_business_proposal.md`, `platform_business_eval.md`.

Độ tin cậy: phần lớn nguồn là blog của chính các mạng quảng cáo hoặc bài tổng hợp; số liệu thật do developer tự công bố rất
hiếm. Chỗ nào là ước lượng của mình thì ghi rõ.

## 1. Kết luận chính

1. **Quảng cáo trên web riêng gần như không ra tiền ở quy mô ban đầu.** Ước lượng vài chục USD mỗi tháng (mục 3).
2. **Các mạng quảng cáo tốt cho game đều có ngưỡng vào cao**, và AdSense khó duyệt web game (mục 2).
3. **Tiền trực tiếp từ người chơi (gói ủng hộ / tắt quảng cáo) có thể gấp nhiều lần quảng cáo** ở cùng số người chơi,
   nhưng bán hàng trong game dùng hình meme làm rủi ro bản quyền tăng theo.
4. **Tiền lớn nằm ở bản mèo tự vẽ trên Google Play.** Bản web meme có giá trị chính là số liệu và người chơi đầu tiên.

## 2. Các nguồn thu và điều kiện

### Quảng cáo trên web riêng

| Kênh | Điều kiện vào | Ghi chú |
|---|---|---|
| Google AdSense H5 Games Ads (quảng cáo xen giữa và có thưởng) | Phải có tài khoản AdSense đã duyệt, rồi nộp đơn riêng; duyệt cả tên miền và từng game | Người dùng trên diễn đàn AdSense (5/2026) báo web game rất khó được duyệt. Game nhịp nhanh dễ bị bấm nhầm quảng cáo và bị hạn chế tài khoản |
| Nitro (NitroPay) | Ít nhất 100.000 lượt khách hoặc 300.000 lượt xem trang mỗi tháng (theo trang của họ) | Trả tiền sau 7 ngày (họ tự nói) |
| Venatus | Không công bố ngưỡng | Trả sau 90 ngày. Một developer mất khoảng 80 email và một tuần để tích hợp |
| Playwire | Ngưỡng traffic cao hơn, không công bố số | Trả sau 60 ngày |
| Playgama Ad | Không công bố | Có quảng cáo có thưởng, là đối tác Google MCM |

Kinh nghiệm đặt quảng cáo (từ các bài trên): thanh dính dưới màn hình mang lại phần lớn doanh thu hiển thị; quảng cáo xen
giữa ít lượt hơn nhưng giá cao hơn nhiều (một trường hợp: ít hơn 4,5 lần số lượt nhưng chiếm khoảng 60% doanh thu); quảng
cáo có thưởng chỉ nên là tuỳ chọn. Người chơi ở Mỹ có giá trị gấp 5–10 lần người chơi ở Mỹ Latinh. Cấu hình xin đồng ý
quyền riêng tư sai làm giảm doanh thu mà không báo lỗi.

### Tiền trực tiếp từ người chơi

| Kênh | Tình trạng với người bán ở Việt Nam | Ghi chú |
|---|---|---|
| Stripe | Không mở tài khoản được ở Việt Nam | |
| Lemon Squeezy | Đã đóng đăng ký mới 16/11/2026, ngừng xử lý thanh toán 31/3/2027 | Không dùng |
| Paddle | Nhận người bán ở Việt Nam (theo các bài tổng hợp); họ là bên đứng bán, lo thuế ở nước người mua | Phí khoảng 5% + 0,5 USD mỗi giao dịch. Họ duyệt từng doanh nghiệp, có thể từ chối game dùng hình meme |
| Ko-fi / Patreon | Ko-fi cần PayPal hoặc Stripe; Patreon trả qua Payoneer | Chưa xác minh riêng cho Việt Nam |

### Phía YouTube

- Super Thanks có ở Việt Nam (trang trợ giúp YouTube). Hội viên kênh cần từ 500 người đăng ký.
- YouTube Shopping liên kết với Shopee ở Việt Nam (nguồn bên thứ ba, chưa xác minh).
- Kênh hiện chủ yếu là người xem mới, nên các nguồn này nhỏ; giá trị của kênh là đưa người vào game.

## 3. Ước lượng cho kênh này

Giả định: khoảng 6,5 triệu lượt xem Shorts mỗi tháng, tất cả có lời kêu gọi vào game.

| Tỷ lệ người xem → người chơi | Người chơi mới / tháng | Quảng cáo / tháng | Gói 4,99 USD, 0,5–2% người chơi mua |
|---|---|---|---|
| 0,05% (xấu) | khoảng 3.250 | 15–28 USD | 70–275 USD |
| 0,15% (ngưỡng Gemini đề xuất) | khoảng 9.750 | 46–83 USD | 205–825 USD |
| 0,5% (rất tốt) | khoảng 32.500 | 153–276 USD | 690–2.750 USD |

Cách tính:
- **Quảng cáo:** theo một trường hợp thật duy nhất tìm được, web game Imposter Game thu 1.279,55 USD trong 3 tháng qua Venatus
  với 50.000–90.000 người chơi mỗi tháng, tức khoảng 4,7–8,5 USD cho mỗi 1.000 người chơi mỗi tháng. Game đó có nhiều
  người chơi ở Mỹ; nếu người chơi của ta chủ yếu ở nước giá quảng cáo thấp thì số còn nhỏ hơn. Và với dưới 100.000 khách
  mỗi tháng thì chưa vào được mạng quảng cáo tốt.
- **Gói mua:** tỷ lệ 0,5–2% là giả định (các bài benchmark ghi 0,5–1% là "chấp nhận được" cho game casual, không có nguồn
  gốc rõ). Mỗi giao dịch 4,99 USD còn khoảng 4,24 USD sau phí Paddle.

## 4. Rủi ro bản quyền tăng theo tiền

Chủ meme đã từng kiện game và hàng hoá:
- Grumpy Cat được xử thắng khoảng 710.000 USD (2018) trong vụ một công ty đồ uống dùng hình ngoài phạm vi hợp đồng.
- Tác giả Keyboard Cat và Nyan Cat kiện Warner Bros. và 5th Cell vì đưa hai meme vào game Scribblenauts (2013); hai bên dàn
  xếp, không công bố số tiền.

Web miễn phí ít bị để ý. Bán vật phẩm hoặc gắn quảng cáo trên game dùng hình meme là dùng hình cho mục đích thương mại, nên
khả năng bị khiếu nại tăng theo doanh thu và độ nổi tiếng.

## 5. Đề xuất theo giai đoạn

**Giai đoạn 1: bản web meme, mục tiêu là số liệu.**
- Chưa gắn mạng quảng cáo (chưa đủ traffic để vào mạng tốt, tiền quá nhỏ, và tránh ảnh hưởng tài khoản AdSense của kênh).
- Một nút ủng hộ (Ko-fi hoặc tương đương) nếu muốn có tiền sớm: ít rủi ro hơn bán vật phẩm.
- Đo: tỷ lệ người xem → người chơi, quay lại sau 1 ngày, tỷ lệ tạo mèo, người chơi đến từ nước nào.

**Giai đoạn 2: khi vượt khoảng 100.000 khách mỗi tháng.**
- Nộp vào một mạng quảng cáo chuyên game (Nitro, Venatus, Playgama Ad): thanh dính dưới màn hình + quảng cáo có thưởng tuỳ chọn.
- Thêm gói tắt quảng cáo + tiện ích qua Paddle, chỉ bán thứ do dự án tự làm (hiệu ứng, ô chứa, tua nhanh).

**Giai đoạn 3: bản mèo tự vẽ trên Google Play.**
- Mô hình kết hợp mua trong game + quảng cáo có thưởng. Các bài benchmark ghi game casual kết hợp thu khoảng 0,15–0,50 USD
  mỗi người chơi mỗi ngày, so với 0,01–0,05 USD nếu chỉ có quảng cáo (số từ blog, chưa kiểm chứng).
- Dùng số liệu giai đoạn 1 để đi pitch.

## 6. Việc còn phải kiểm tra

- PayPal / Ko-fi / Paddle có nhận tài khoản cá nhân ở Việt Nam cho trường hợp này không.
- Ngưỡng vào của Venatus và Playgama Ad.
- Tài khoản quảng cáo của web có liên quan thế nào tới tài khoản AdSense đang nhận tiền YouTube.
- Doanh thu hiện tại của kênh từ Shorts (để so với các con số ở mục 3).

## Nguồn

- https://blog.nitropay.com/best-ad-network-for-web-games/ (blog của mạng quảng cáo Nitro, 17/11/2026)
- https://impostergame.net/devlog/130k-mau-zero-marketing (developer tự công bố, 13/5/2026)
- https://mobidictum.com/monetizing-web-game-rocketgoal-playgama/ (bài quảng bá của Playgama, 6/8/2026)
- https://support.google.com/adsense/answer/9959170 và https://support.google.com/adsense/thread/431027688
- https://getpaidatlas.com/provider/paddle , https://notevibes.com/blog/lemon-squeezy-shutdown-where-to-move , https://fianto.xyz/blog/stripe-supported-countries-asia
- https://www.npr.org/sections/thetwo-way/2018/01/25/580588088/grumpy-cat-awarded-710-000-in-copyright-infringement-suit
- https://www.gameinformer.com/b/news/archive/2013/05/02/nyan-cat-and-keyboard-cat-creators-sue-warner-bros-and-5th-cell.aspx
- https://support.google.com/youtube/answer/10879035 (Super Thanks)
- https://www.juegostudio.com/blog/arpdau-benchmarks-by-game-genre (benchmark, blog)

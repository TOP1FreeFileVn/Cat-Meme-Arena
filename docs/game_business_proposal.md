# Đề xuất kinh doanh cho game "tự thiết kế mèo" (2026-11-29)

Bản chung của Claude và Gemini (gemini-4-neon xhigh qua 9router, hỏi ngày 2026-11-29). Gemini không tra mạng được,
nên mọi con số ngưỡng và giá bán dưới đây là ước lượng của nó, chưa kiểm chứng. Bản đánh giá nền tảng và pháp lý
trước đó: `platform_business_eval.md`. Chủ dự án chưa chốt bản này.

## Hai bên đồng ý

- Game là việc kinh doanh; kênh Shorts chỉ là marketing. Kênh hiện 97% người xem mới, tỷ lệ đăng ký 0,13%, nên việc
  đầu tiên phải đo là có bao nhiêu người xem chịu sang chơi.
- Người chơi ghép mèo từ bộ phận vẽ sẵn (không tải ảnh lên) + ngân sách điểm cứng cho chỉ số và kỹ năng.
- Tiền không mua được sức mạnh: mọi thứ trả tiền đều nằm trong cùng trần lực chiến.
- Không NFT, không bán chỗ lên video. In mèo ra đồ thật: bỏ khỏi kế hoạch gần.
- Phát hành quốc tế trước, tắt thị trường Việt Nam cho tới khi có công ty và giấy phép.

## Gemini phản biện, và kết luận chung

| Chủ đề | Kế hoạch cũ (Claude) | Gemini phản biện | Kết luận chung |
|---|---|---|---|
| Phong cách vẽ | Mèo vẽ lại kiểu pastel béo tròn | Tệp nam 25–34 xem vì meme "bựa"; pastel dễ làm mất họ | Giữ mèo tự vẽ (bản quyền), nhưng biểu cảm và phụ kiện phải hài kiểu meme. Thử mèo vẽ lại trên Shorts trước khi làm game |
| Cổng cân bằng | Mô phỏng vài chục trận, ngoài 35–65% thắng thì từ chối | Bị từ chối con mèo vừa làm gây ức chế; niềm vui của thể loại là tìm ra combo mạnh | Không từ chối. Ngân sách điểm cứng + mô phỏng chạy ngầm để **xếp hạng lực chiến** (A/B/C) và ghép cặp ngang hạng. Vẫn đúng yêu cầu "lực chiến trong phạm vi chấp nhận" |
| AI chấm ý tưởng | Có ngay trong game, 3 lượt miễn phí/ngày | Bỏ ở bản đầu: tốn tiền, dễ bị spam, chưa chứng minh được vòng chơi | **Chủ dự án quyết.** Đề xuất: bản đầu chưa gọi AI trong game; dùng AI phía kênh để chấm ý tưởng trong bình luận (không tốn server). Thêm vào game khi các chỉ số ở dưới đạt |
| Kiếm tiền | Chỉ bán đồ trang trí + battle pass | Chỉ bán trang trí không đủ sống với game một người làm; battle pass quá nặng nội dung | Xem bảng nguồn thu bên dưới: bán tiện ích và **chiều rộng** (thêm lối chơi), không bán sức mạnh. Bỏ battle pass ở giai đoạn đầu |
| Nền tảng đầu tiên | Web (Poki/CrazyGames) | Godot 4 trên web nặng, tải chậm trên điện thoại; người xem Shorts hầu hết dùng điện thoại; portal chủ yếu là học sinh chơi máy tính | Chưa chốt. Bản web của dự án vốn đang lỗi. Thử 1–2 ngày: nếu bản web nhẹ (dưới ~15 MB) và chạy được trên Safari iPhone thì web; không thì Android trước. Dù chọn gì cũng nên bắt đầu đợt test kín 14 ngày của Google Play sớm |
| Mèo đấu với nhau | Chỉ chia sẻ bằng mã, không server | Thiếu đấu với "bóng" mèo người khác thì động lực tối ưu mèo tụt nhanh | Bản đầu: mã chia sẻ + thách đấu Boss từ Shorts. Đấu với bóng mèo người khác (lưu cấu hình mèo trên server miễn phí) làm ở bước 2, vì có server và dữ liệu người chơi thì phải có chính sách quyền riêng tư và xem lại pháp lý |

## Làm cho con mèo thật sự là "của họ"

- Tự đặt tên mèo, tên chiêu và câu "gáy" hiện trong trận (cần lọc từ ngữ xấu).
- Lịch sử chiến đấu gắn trên mèo: số trận thắng, danh hiệu, "vết sẹo" theo thành tích (ví dụ thắng khi còn 1 máu).
- Thanh chỉnh tính cách (hung hăng / nhát / tham ăn) đổi cách mèo di chuyển.
- Thẻ nhân vật và video trận đấu xuất ra được để khoe.

## Nguồn thu, xếp theo doanh thu so với công sức

1. **Gói tắt quảng cáo + tiện ích** (Gemini gợi ý 4,99–6,99 USD): bỏ quảng cáo bắt buộc, tua nhanh trận, thêm ô chứa mèo.
2. **Gói kỹ năng / hệ mới** (2,99–4,99 USD mỗi gói): thêm lối chơi (triệu hồi, độc, phản đòn), sức mạnh ngang gói miễn phí.
3. **Quảng cáo có thưởng**: hồi sinh, thêm lượt đổi kỹ năng trong lượt chơi một mình, sau này thêm lượt AI.
4. **Hiệu ứng khoe**: đòn kết liễu, tiếng kêu, khung tên, màn ăn mừng. Rẻ để làm hơn vẽ thêm bộ phận.
5. Để sau: battle pass theo mùa, in mèo ra đồ thật.

## Vòng lặp Shorts → game

1. Cuối mỗi Short hiện to **mã của con mèo thắng** kèm lời thách: "Con này thắng 40 trận liền, bạn tạo được con hạ nó không?"
2. Người xem mở game, nhập mã, đấu với đúng con mèo trong video.
3. Mèo người chơi nào hạ được Boss / hay nhất thì lên Short kế tiếp, ghi tên người tạo.
4. Đường vào game: tên game ngắn, dễ gõ, hiện cố định trong video; gắn "video liên quan" của Shorts tới một video có link
   tải trong mô tả; link trên kênh và bình luận ghim. (Cần kiểm tra lại tính năng "video liên quan" trong YouTube Studio.)

## Bản đầu tiên (4–6 tuần) và điều kiện làm tiếp

**Có:** khoảng 20–30 bộ phận hài, 12–18 kỹ năng có combo rõ, 100 điểm chỉ số, xếp hạng lực chiến, một lượt chơi 10 trận,
nhập mã thách đấu Boss, xuất thẻ nhân vật. **Chưa có:** AI trong game, thanh toán, đấu với bóng mèo người khác.

Đo sau khoảng 1.500–2.000 người chơi đến từ Shorts (ngưỡng do Gemini đề xuất, chưa kiểm chứng):

| Chỉ số | Làm tiếp | Dừng / sửa |
|---|---|---|
| Người xem Short có lời kêu gọi → mở game | ≥ 0,15% | < 0,05%: tệp meme không chuyển sang game |
| Quay lại sau 1 ngày (D1) / 7 ngày (D7) | D1 ≥ 30%, D7 ≥ 8% | D1 < 15%: sửa cách chơi trước mọi thứ khác |
| Người chơi ngày đầu tạo ≥ 2 mèo hoặc đấu Boss từ mã | ≥ 25% | Thấp: tính năng tạo mèo chưa phải lý do họ ở lại |

## Việc chủ dự án cần quyết

1. AI chấm ý tưởng: có ngay trong bản đầu, hay để bước 2?
2. Bản đầu trên web hay Android?
3. ~~Phong cách vẽ~~ **Đã quyết 2026-11-29:** bản web dùng mèo meme thật, chấp nhận rủi ro bị gỡ; có sập thì lúc đó
   chuyển sang hướng dự phòng.

## Hệ quả của quyết định dùng meme thật trên web

- Poki và CrazyGames nhiều khả năng không nhận game dùng hình meme, nên bản web chạy trên web riêng (hosting tĩnh miễn phí).
- Không đưa bản meme lên Google Play: một khiếu nại có thể khoá tài khoản developer, ảnh hưởng cả bản sau này.
- Giữ kênh YouTube an toàn: tài khoản quảng cáo của web không dùng chung với tài khoản AdSense đang nhận tiền YouTube
  (cần kiểm tra lại cách Google liên kết hai bên), hoặc bản web thử nghiệm chưa gắn quảng cáo.
- Làm hình mèo thành một "gói hình" tách khỏi code, để khi cần thì thay bộ mèo vẽ lại vào mà không sửa game.
- Tên miền và tên game không chứa tên meme hay tên nhân vật có chủ.

## Cập nhật 2026-11-29 (sau trao đổi với chủ dự án)

- **Thứ được bán là ý tưởng của người chơi, không phải hình meme.** Vì vậy AI chấm và dựng ý tưởng thành mèo có ngay
  trong bản đầu (quyết định 1 ở trên: có ngay), cùng một server nhỏ giữ key AI và giới hạn lượt.
- **Dàn mèo gồm hai phần:** vài mèo meme nổi tiếng có sẵn để người chơi chọn, và mèo do người chơi tự làm.
  - Mèo meme có sẵn: 4–6 con đang kéo view cho kênh; là lựa chọn chơi ngay, là Boss trong mã thách đấu từ Shorts, và là
    nhóm mèo chuẩn để xếp hạng lực chiến cho mèo mới (các con này đã có skill và mô phỏng trong game hiện tại).
  - Tránh các meme có chủ hay kiện (Nyan Cat, Grumpy Cat).
  - Mèo người chơi làm: đề xuất ghép từ bộ phận do dự án tự vẽ, không dựa trên hình meme, để khi phải gỡ mèo meme thì
    mèo và ý tưởng của người chơi vẫn còn nguyên. (Chủ dự án chưa chốt điểm này.)
- Nguồn thu từ ý tưởng: gói lượt AI, lượt ý tưởng cấp cao, giải đấu ý tưởng theo tuần, đặt làm mèo thật; chợ ý tưởng để sau.
- Điều khoản sử dụng phải cho dự án quyền dùng ý tưởng và mèo của người chơi (có ghi tên người tạo); AI lọc ý tưởng mượn
  nhân vật có chủ; lưu mọi ý tưởng và kết quả chấm.
- **Mèo người chơi = ảnh chụp mèo thật của họ, tách nền bằng công cụ có sẵn trong game** (chủ dự án, 2026-11-29; thay
  cho đề xuất "ghép từ bộ phận vẽ sẵn" ở trên). Hệ quả:
  - Tách nền và kiểm tra "có phải mèo không" chạy ngay trên máy người chơi; ảnh chỉ lưu trên máy họ cho tới khi họ chủ
    động gửi đi. Xoá thông tin vị trí trong ảnh (EXIF) trước khi lưu.
  - Mã chia sẻ không chứa được ảnh. Muốn mèo ảnh thật đấu với người khác hoặc lên Shorts thì phải gửi ảnh lên server,
    khi đó cần kiểm duyệt (AI xem ảnh + nút báo cáo), chính sách quyền riêng tư và điều khoản cho phép dùng ảnh.
  - AI có thể đọc cả ảnh lẫn ý tưởng để đề xuất chỉ số và skill (mèo béo → trâu máu...).
  - Giấy phép của model tách nền phải cho dùng thương mại; kiểm tra trước khi chọn.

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
| 1 | **Nền móng**: thư viện và model nằm trong dự án (không phụ thuộc CDN), có bài kiểm tra tự động | `smoke_test.py` PASS, không có yêu cầu nào ra ngoài dự án | Đồng ý tạo git | Xong 2026-11-30 |
| 2 | **Chạy tốt trên điện thoại**: cắt nền và cân lực chiến đủ nhanh, giao diện vừa màn hình, chụp ảnh trực tiếp | Trên máy giả lập chậm 4 lần: cắt lần đầu dưới 20 giây, tạo thẻ dưới 2 giây. Chủ dự án thử trên điện thoại thật thấy ổn | Thử trên điện thoại thật | Phần mềm xong 2026-11-30; chờ thử trên điện thoại thật |
| 2b | **Đồ hoạ three.js**, ưu tiên các màn tạo mèo (chủ dự án 2026-11-30: giữ nguyên mèo và chiêu, làm lại hiệu ứng bằng three.js, chú trọng nhất là custom mèo) | Sân đấu, mèo, hiệu ứng và khung trưng bày vẽ bằng three.js; kiểm tra tự động vẫn đạt; có bản 2D dự phòng | Xem và góp ý | Bản đầu xong 2026-11-30 |
| 2c | **Xưởng mèo** (chủ dự án 2026-11-30: 90% công sức cho phần tự tạo mèo, thu tiền ở vài chỗ ngay trong đó) | Một màn hình tạo mèo với ba mục Sức mạnh, Dáng vẻ, Danh tính; món có giá mở bằng xu; kiểm tra tự động đạt | Xem và góp ý; chốt giá và cách mua xu | Bản đầu xong 2026-11-30 |
| 2d | **Duyệt trước khi đấu online** (chủ dự án 2026-11-30) | Mèo chưa duyệt không đấu online được và ảnh không lộ ra; duyệt xong thì đấu được với mèo đã duyệt của người khác; đổi ảnh, tên, câu gáy thì phải duyệt lại | Duyệt thử trên trang `/admin`; chọn nơi đặt máy chủ thật | Bản thử một máy xong 2026-11-30 |
| 3 | **AI chấm ý tưởng** (phần phụ): server nhỏ giữ key, AI cho điểm và một câu nhận xét, từ chối ý tưởng mượn nhân vật có chủ; quá tải thì bỏ qua, game vẫn chạy | Gõ ý tưởng thì có điểm và nhận xét; key không nằm trong trang; có trần chi tiêu mỗi ngày | Chọn AI nào, cấp key | |
| 4 | **Vòng lặp với Shorts**: link `?c=CAT-...` mở thẳng trận thách đấu Boss, bảng "mèo của tuần", gửi mèo (ảnh + mã) cho kênh | Mở link từ điện thoại vào trận trong 2 chạm | Cách nhận mèo người chơi gửi | Link thách đấu xong 2026-12-01; còn bảng "mèo của tuần" và gửi mèo cho kênh |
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
- Git: tạo ngày 2026-11-30 sau khi chủ dự án đồng ý; `.gitattributes` giữ nguyên từng byte của file bên thứ ba.

### Bước 2, 2026-11-30 (phần mềm)

Đo trước khi sửa: phần chậm là bộ mã hoá ảnh của SlimSAM (14 giây trên máy tính, một luồng), không phải việc tải file.
Thử các hướng:

| Hướng | Kết quả đo | Dùng không |
|---|---|---|
| Chạy nhiều luồng (trang "cross-origin isolated") | 14 → 7 giây với 4 luồng | Có: `tools/serve.py` và file `_headers` gửi sẵn các header cần thiết |
| Chạy bằng card đồ hoạ (WebGPU) | 7,5 đến 10 giây trên card tích hợp của máy này, không nhanh hơn | Không |
| Bản model fp32 / fp16 thay bản lượng tử hoá | Không nhanh hơn | Không |
| Model nhỏ U²-Netp cho việc tự cắt | Khoảng 1 giây, và trên 7 ảnh mèo thật lấy được cả con mèo, trong khi SlimSAM với một điểm giữa ảnh hay chỉ lấy cái mũi | Có |

Đã làm:
- Tự cắt bằng U²-Netp (4,6 MB). SlimSAM chỉ tải khi người chơi chạm để sửa, hoặc khi ảnh quá khó (bản cắt nhanh lấy trên 85%
  hoặc dưới 1% ảnh). Bộ cắt bắt đầu tải ngay khi người chơi bấm nút chọn ảnh.
- Chạm sửa: chạm vào mảnh rời khỏi con mèo thì bỏ ngay (0,1 giây, không cần SlimSAM); chạm vào phần dính liền hoặc phần nền
  thì SlimSAM tách đúng mảng đó. Có hoàn tác nhiều bước và nút quay về bản cắt tự động.
- Cân lực chiến: đo trên các luồng chạy nền (không đứng hình), lưu kết quả đã đo, thêm bảng bù theo 37 bộ chiêu (`PSET`) và
  nội suy giữa hai lần đo, nên thường chỉ cần 1 đến 3 lần đo thay vì tới 9.
- Bài kiểm tra có thêm ảnh khó (nền sọc) và kiểm tra bản cắt giữ khoảng 25% ảnh.

| | Máy tính trước | Máy tính sau | Giả lập điện thoại trước | Giả lập điện thoại sau |
|---|---|---|---|---|
| Tự cắt nền (lần đầu, tính cả tải bộ cắt) | 18 giây | 4 đến 5 giây | 80 giây | 16 đến 20 giây |
| Ý tưởng → thẻ mèo | 4,1 giây | 1,4 đến 2,3 giây | 8,1 giây | 1,8 đến 2,3 giây |
| Chạm sửa lần đầu (tải SlimSAM) | (đã tính ở trên) | khoảng 10 giây | (đã tính ở trên) | 36 đến 38 giây |
| Ảnh khó (phải dùng SlimSAM) | 18 giây | 11 đến 16 giây | 80 giây | 25 đến 62 giây |

Số đo dao động giữa các lần chạy. Mục tiêu "dưới 20 giây và dưới 2 giây" trên giả lập mới đạt sát nút. Chưa đo trên điện
thoại thật: cần chủ dự án thử (`python tools/serve.py --lan`, mở địa chỉ in ra trên điện thoại cùng Wi-Fi; qua Wi-Fi thường
trang không chạy nhiều luồng được nên đây là trường hợp chậm nhất).

Còn yếu: ảnh mờ, độ phân giải thấp thì bản cắt tự động hay thiếu một phần (ví dụ mảng lông tối trên đầu), người chơi phải
chạm thêm; lần chạm sửa đầu tiên trên điện thoại chậm.

### Bước 2b, 2026-11-30 (đồ hoạ three.js, bản đầu)

- Chép three.js 0.186.1 (MIT) vào `vendor/three/`, ghi nguồn và SHA-256.
- `src/stage3d.js`: một canvas WebGL duy nhất chuyển giữa các khung. Luật trận đấu không đổi (cùng hạt giống cho cùng kết quả:
  trận kiểm tra vẫn là "Pop Cat hạ Clap Cat, còn 202 máu sau 14,8 giây").
- Khung trưng bày mèo (màn chính, màn ý tưởng, thẻ mèo): mèo sticker đứng trong không gian 3D, xoay nhẹ và nghiêng theo chuột hoặc
  theo độ nghiêng điện thoại, có đèn rọi, đĩa sáng dưới chân, bụi sáng bay, vệt bóng lướt qua sticker; lúc ra thẻ có chớp sáng.
- Sân đấu: mặt sân có vệt sáng lăn tăn, tia lửa và vòng sóng toả sáng khi trúng đòn, vết cào, khiên dạng bong bóng, bóng mờ khi
  húc hoặc tàng hình, phi tiêu có vệt sáng, bọt độc, hạt hồi máu, K.O. có vòng nổ và pháo giấy xoay 3D.
- Chữ (thanh máu, số sát thương, FIGHT!, K.O.) vẫn vẽ bằng canvas 2D đè lên trên cho nét.
- Tự hạ chất lượng khi máy chậm (giảm độ nét, rồi tắt toả sáng). Không có WebGL thì dùng bản vẽ 2D cũ.
- Sửa lỗi có sẵn từ trước: lò xo co giãn của mèo bị "nổ" khi máy chạy dưới khoảng 20 khung hình/giây, làm mèo biến mất.
- Chưa làm: âm thanh; hiệu ứng riêng cho từng ý tưởng trên thẻ mèo; đo tốc độ khung hình trên điện thoại thật.

### Bước 2c, 2026-11-30 (xưởng mèo, bản đầu)

Chủ dự án: "phần AI chỉ đánh giá ý tưởng; 90% nên làm tốt phần custom mèo cho người chơi và thương mại hoá vài chỗ trong này".

- Bỏ màn "chọn ý tưởng" riêng. Sau khi cắt ảnh, người chơi vào thẳng xưởng mèo với một bộ chỉ số cân bằng có sẵn, chơi được ngay.
- Mục **Sức mạnh**: tám kiểu chọn nhanh, ba thanh chỉ số, tám chiêu (tối đa 2). Lực chiến luôn tự về khoảng 950 đến 1050.
- Mục **Dáng vẻ** (không đổi lực chiến): viền sticker 5 kiểu, hào quang 6 kiểu (hạt three.js, hiện cả trên bục lẫn trong trận),
  phụ kiện 6 món vẽ bằng code (kính râm, nơ, băng ninja, sừng quỷ, vòng thánh, vương miện), mỗi món chỉnh được ngang, dọc, cỡ.
- Mục **Danh tính**: tên, câu gáy hiện lúc ra sân, và ô ý tưởng (để dành cho AI chấm điểm).
- **Chỗ thu tiền**: 8 trong 17 món Dáng vẻ có giá 40 đến 150 xu. Ví bắt đầu 100 xu, thắng trận được 20, thua được 5. Nút số xu ở
  góc là chỗ sẽ đặt "mua xu"; hiện chỉ báo chưa nối thanh toán.
- Sửa lỗi: khung hình đầu tiên của trận có thể cho khoảng thời gian âm, làm vòng lặp tạo hạt hào quang chạy mãi và treo trang.
- Chưa làm: mã chia sẻ mang theo dáng vẻ; nhiều ô chứa mèo; hiệu ứng ra sân và ăn mừng; kéo thả phụ kiện trực tiếp trên hình;
  bản vẽ 2D dự phòng không có hào quang.

### Bước 2c tiếp, 2026-11-30 (chiêu chia theo ô)

Chủ dự án lấy Super Smash Bros (Mii Fighter) làm mẫu và chọn đúng một điểm: chiêu chia theo ô.

- Mục Sức mạnh: hai ô chiêu, mỗi ô là một lưới thẻ có biểu tượng, tên và mô tả; chọn một thẻ hoặc "Bỏ trống".
  Tấn công: Cào, Phi tiêu, Húc, Gầm, Độc. Hộ thân: Khiên, Ngủ hồi máu, Tàng hình.
- Chiêu, luật trận đấu và công thức lực chiến không đổi. Ba mèo có sẵn và mã của người khác không bị ràng buộc theo ô
  (Clap Cat vẫn có Gầm + Húc, Giga Cat vẫn có Khiên + Ngủ hồi máu), giống các nhân vật có sẵn của Smash không theo luật Mii.
- Mèo mới vào xưởng với Cào + Khiên. Đổi chiêu và đổi chỉ số giờ làm trên bản sao, cân xong mới áp dụng.
- Bài kiểm tra thêm phần ô chiêu: chọn, thay, bỏ trống; lực chiến vẫn trong khoảng.

### Bước 2d, 2026-11-30 (duyệt trước khi đấu online, bản thử một máy)

Chủ dự án: "muốn vác mèo đánh online phải duyệt".

- Xưởng mèo có mục **Đấu online** với các trạng thái: chưa gửi, đang chờ duyệt, đã duyệt, bị từ chối (kèm lý do), đã đổi nên phải
  duyệt lại. Trước khi gửi, người chơi phải đánh dấu đồng ý: ảnh là mèo của họ, không có người, không phải nhân vật có bản quyền,
  và cho phép dùng ảnh, tên, câu gáy trong game và video.
- Thứ được duyệt: ảnh, tên, câu gáy. Chỉ số, chiêu và dáng vẻ không cần duyệt (dáng vẻ lấy từ danh mục, lực chiến game tự kiểm).
- **Trang duyệt** `/admin?token=...`: xem ảnh trên nền ô vuông, tên, câu gáy; Duyệt, Từ chối (chọn lý do), Thu hồi, Xoá hẳn.
- **Trận online**: đấu với một con mèo đã duyệt của người khác, thấy ảnh, viền, phụ kiện, hào quang và câu gáy của họ. Nhờ vậy
  dáng vẻ mua bằng xu có người khác nhìn thấy.
- Máy chủ `tools/serve.py`: ảnh chưa duyệt chỉ người duyệt xem được; giới hạn 6 lần gửi mỗi giờ mỗi địa chỉ; ảnh PNG tối đa 450 KB;
  dáng vẻ gửi lên được lọc lại theo danh mục; không phục vụ thư mục `data/`.
- Bài kiểm tra thêm 12 điểm: chưa duyệt thì không đấu được, thiếu đồng ý thì không gửi được, ảnh chờ duyệt không công khai, từ chối,
  duyệt, đấu được, đổi tên thì phải duyệt lại, token sai bị chặn. Đạt ở cả hai chế độ.
- Game đặt trên hosting tĩnh không có máy chủ này thì mục Đấu online tự ẩn; phần còn lại chạy bình thường.
- Chưa làm: máy chủ thật và đăng nhập cho người duyệt; AI lọc ảnh trước để bớt việc duyệt tay; nút báo cáo; điều khoản và chính sách
  quyền riêng tư; bảng xếp hạng; chống gian lận kết quả.

### Mèo có sẵn theo dự án gốc, 2026-11-30

Chủ dự án: "mấy mèo cố định không được sửa, kĩ năng máu nó phải giống dự án gốc".

- Ba mèo có sẵn giờ lấy số từ `../catmeme`: Pop Cat 1000 máu, Black Cat Clapping 1000 máu, Giga Cat 1200 máu; tốc độ 420 / 430 / 420 px/s
  và bán kính 72 / 92 / 80 (×1,15) của bản gốc, nhân 0,4 vì sân web 360 so với sân gốc 900. Chúng không gây sát thương khi va chạm thường,
  đúng như bản gốc.
- Chiêu chép từ script gốc:
  - **Pop Cat**: bong bóng bơm mỗi 0,22 giây, to thêm 12,1 px mỗi nhịp từ 20 px, không giới hạn; chạm địch thì nổ, sát thương 1,6 × bán
    kính, cả hai văng ra; bị đánh gần lúc đang thổi thì bóng vỡ ngay mặt (25% sát thương vào chính nó); nghỉ 0,8 giây.
  - **Black Cat Clapping**: địch vào tầm 360 px thì gồng 0,8 giây với làn báo trước 360 × 230, lao 150 px trong 0,12 giây rồi vỗ: trúng 350
    máu và hất văng 2100 px/s nảy tường; hụt thì tự choáng 0,8 giây; nghỉ 0,56 giây. Địch tung chiêu trượt thì vỗ mỉa 2,93 giây, địch nổi 💢
    (lao vào, 30% đòn hụt, không né làn); mỉa 3 lần thì cú vỗ kế là ENCORE (làn ×1,4, gồng 0,6 giây, sát thương ×2).
  - **Giga Cat**: không có chiêu; mỗi lần ăn đòn tiến hoá 1 cấp (nghỉ 0,8 giây), to dần 80 / 88 / 98 / 110, đổi hình theo cấp; chạm địch là
    quật 60 máu × 1 / 1,5 / 2 / 5, hất văng 650 px/s × 1 / 1,5 / 2 / 10, nghỉ 0,7 giây.
- Thêm vào mô phỏng: bán kính riêng từng con, cú văng có nảy tường, choáng, 💢, và "chiêu trượt" của mèo người chơi (phi tiêu bay hụt, gầm
  ngoài tầm, húc không trúng). Mèo người chơi tạo không đổi: cùng hạt giống vẫn ra cùng kết quả (kiểm tra bằng mã `CAT-4MN-5W0G`, lực chiến 1012).
- Xưởng mèo: chọn mèo có sẵn thì chỉ xem (máu, mô tả chiêu), không có mục chỉnh; mọi lệnh chỉnh đều bị từ chối.
- **Khác bản gốc** (cần biết):
  - Black Cat Clapping chỉ có một hình, chưa có đoạn phim vỗ tay 44 khung và hình bàn tay; chưa có "form 2" bắt tay.
  - Giga Cat lên cấp 4: dừng hình 0,9 giây và chữ GIGACHAD, chưa có cảnh đen trắng 2,4 giây.
  - Làn vỗ tay kiểm tra bằng hình tròn thay cho đường viền thật của con mèo; độc của mèo người chơi không làm Giga tiến hoá từng nhịp.
  - Chưa có tiếng. Mới có 3 trong số hơn 70 con mèo của dự án gốc.
- **Cân bằng đo được** (40 trận mỗi cặp): mèo người chơi lực chiến khoảng 1000 thắng Pop Cat 18%, thắng Black Cat Clapping 85%, thắng Giga Cat
  0%. Giữa các mèo có sẵn: Clap thắng Pop 5%, Clap thắng Giga 20%, Giga thắng Pop 45%. Lực chiến đo theo cách của game: Pop 1232, Clap 839,
  Giga 1913. Chưa chỉnh gì vì chủ dự án yêu cầu giữ đúng bản gốc; cần quyết có nâng khoảng lực chiến của mèo người chơi hay không.
- Sửa lỗi: luồng chạy nền bỏ mất dấu "mèo có sẵn" nên tính lực chiến của chúng sai; bài kiểm tra giờ so hai cách tính.

### Mèo có sẵn: hình động, âm thanh, hệ số sát thương, 2026-11-30

Chủ dự án báo bản web không chạy hình động như bản gốc và yêu cầu đối chiếu lại hình, sát thương và âm thanh. Đối chiếu với `../catmeme`:

| Hạng mục | Bản gốc | Bản web trước đó | Giờ |
|---|---|---|---|
| Hình Pop Cat | Khung ngậm miệng; mỗi nhịp bơm chạy 6 khung há miệng trong 0,11 giây | Một hình tĩnh | Như bản gốc |
| Hình Black Cat Clapping | Đoạn phim meme 44 khung, 15 khung/giây; mỗi trạng thái (gồng, lao, đắc ý, vỗ mỉa) dùng một đoạn khung | Một hình tĩnh | Như bản gốc |
| Hướng mặt | Không lật theo hướng chạy; Clap quay về phía địch khi ra chiêu | Lật theo hướng chạy | Như bản gốc |
| Sát thương | Mọi đòn nhân `DAMAGE_MULT` 1,2: vỗ 350 thành 420, quật 60 thành 72, bóng 1,6 thành 1,92 mỗi px | Thiếu hệ số 1,2 | Đã nhân 1,2 |
| Âm thanh | Tiếng pop, boom, va chạm, tường, quật, meow tiến hoá, vỗ trúng, vỗ hụt, đoạn vỗ mỉa, mèo bị hạ | Không có tiếng | 17 file chép từ bản gốc, phát đúng lúc và đúng mức dB |
| Màu số sát thương | Vàng dưới 100, đỏ từ 100 | Theo loại chiêu | Như bản gốc |

- `tools/build_cat_frames.py` đọc khung hình và âm thanh từ `../catmeme`, ghép khung thành một tấm WebP mỗi con (Pop 7 khung 69 KB, Clap 45
  khung 429 KB) có vẽ sẵn viền sticker, và chép 17 file âm thanh (1,1 MB). Nguồn ghi ở `assets/sfx/SOURCES.md` và `frames.json`.
- Có nút "Tiếng: bật/tắt" ở sân đấu. Trình duyệt chỉ cho phát tiếng sau lần chạm đầu tiên.
- Bài kiểm tra thêm: cú vỗ lấy đúng 420 máu, cú quật cấp 1 lấy đúng 72 máu, tải đủ 7 và 45 khung, giải mã đủ 17 file tiếng.
- **Vẫn khác bản gốc**: tiếng mèo mất máu của bản gốc là tiếng "hurt" của Minecraft (tài sản Mojang), chưa chép, đang dùng `hit.wav`; chưa vẽ
  hai bàn tay của Clap trên làn báo trước; Giga cấp 4 chưa có cảnh đen trắng; chưa có "form 2" bắt tay; mới có 3 con mèo.
- Số liệu cân bằng ở mục trước được đo khi chưa có hệ số 1,2, nên mèo có sẵn giờ còn mạnh hơn so với mèo người chơi.

### Bố cục màn hình rộng và camera ngắm, 2026-11-30

Chủ dự án: "bạn đang dùng tiết kiệm diện tích của web, bố trí cho đẹp và hợp lý; sân đấu hình vuông cũng được vì có thể dùng camera aim".

- Từ 920 px bề ngang trở lên (máy tính, máy tính bảng nằm ngang) mọi màn hình chia hai cột: hình lớn bên trái, điều khiển bên phải, khung
  game rộng tới 1240 px thay vì cột 430 px ở giữa. Điện thoại giữ bố cục một cột như cũ.
  - Màn chính: ba mèo có sẵn trong khung lớn; nút tạo mèo, mèo có sẵn và ô nhập mã ở bên phải.
  - Cắt ảnh: ảnh lớn bên trái, hướng dẫn và nút bên phải.
  - Xưởng mèo: con mèo 3D chiếm nửa trái, ba mục chỉnh ở nửa phải (cuộn riêng).
  - Sân đấu: sân vuông cao gần hết màn hình; bên phải là thẻ hai đấu sĩ, kết quả và danh sách đối thủ.
- **Thẻ hai đấu sĩ** (cả điện thoại lẫn máy tính): hình, tên, máu theo trận, và chiêu (mèo có sẵn thì câu mô tả đầu của bản gốc).
- **Camera ngắm**: sân vẫn vuông; camera bám theo hai con mèo, lại gần khi chúng sát nhau và mở rộng khi chúng tách xa, không ra ngoài sân.
  Chữ (thanh máu, số, biển chữ) dùng chung khung nhìn với three.js. Nhân tiện sửa lệch cũ: lớp chữ và lớp three.js trước đây dùng hai tỷ lệ
  khác nhau (lệch tới khoảng 5% ở mép sân).
- Kiểm tra tự động đạt ở cả hai chế độ; đã xem ảnh chụp ở 1366×768 và 390×844. Chưa thử trên máy tính bảng thật.

### Thanh điều hướng, 2026-11-30

Chủ dự án: "ý là mình gắn các chức năng sao cho thông minh", chọn "kiểu bar".

- **Thanh luôn hiện** với năm mục: Trang chính, Mèo của tôi, Đấu, Online, Cửa hàng. Dưới cùng trên điện thoại, cột bên trái từ 920 px.
  Mục đang mở tô vàng. Chưa có mèo thì Mèo của tôi, Đấu, Online mờ đi; bấm vào sẽ về Trang chính kèm lời nhắc tạo mèo.
- **Số xu** hiện ngay trên mục Cửa hàng. **Trạng thái duyệt** hiện trên mục Online: "chờ", "được", "sửa" (bị từ chối hoặc đã đổi ảnh,
  tên, câu gáy). Mèo có sẵn hoặc bản không có máy chủ duyệt thì mục Online mờ.
- **Màn Online riêng**: bảng gửi duyệt và đấu online chuyển từ xưởng mèo ra đây, kèm số mèo đã được duyệt.
- **Màn Cửa hàng riêng**: mọi món có giá (viền, hào quang, phụ kiện) ở một chỗ, số xu, nút Mua xu (chưa nối tiền thật). Đang có mèo tự
  tạo thì mua xong đeo luôn; nút xu trong xưởng mèo dẫn tới đây. Mục Dáng vẻ trong xưởng vẫn giữ nguyên.
- Bỏ nút "Thẻ mèo" ở sân đấu vì trùng với "Mèo của tôi". Nút "Quay lại" trong luồng tạo mèo giữ lại (lùi một bước, khác Trang chính).
- Sửa lỗi lộ ra khi thêm thanh: dòng thông báo lúc ẩn nằm đè đúng chỗ thanh và chặn cú bấm; giờ nó không nhận cú bấm và bám theo khung nhìn.
- Kiểm tra tự động thêm 6 mục cho thanh (đi tới từng màn, mua món 40 xu và đeo luôn); đạt ở cả hai chế độ. Đã xem ảnh 1366×768 và 390×844.
- Chưa làm: thanh chưa có phím tắt; trong trận đấu thanh vẫn hiện (chưa có chế độ toàn màn hình).

### Phong cách hình và bộ hình đầu tiên, 2026-11-30

Chủ dự án: "dùng gpt img gen các icon… nhưng trước hết cho tôi 1 style để đồng bộ cả project", xem 6 mẫu (A Sticker, B Đồ chơi 3D,
C Truyện tranh, D Pixel, E Vẽ tay fantasy, F Phẳng tối giản; ảnh so sánh `design/gen/style_compare.png`) rồi **chọn A**.

- Luật phong cách và đoạn mô tả dán vào mọi lệnh vẽ: `docs/ART_STYLE.md`.
- Công cụ: `tools/gen_image.py` (GPT Image `cx/gpt-5.6-sol-image` qua 9router, nền trong suốt) và `tools/pack_art.py` (bỏ quầng mờ quanh
  viền, cắt sát, đưa về hình vuông, ghi `SOURCES.md`). Lời nhắc và nhật ký từng hình ở `design/gen/<tên>/`; ảnh gốc lớn không đưa vào git.
- 19 hình: 5 biểu tượng thanh điều hướng, 8 biểu tượng chiêu (`assets/ui/`), 6 phụ kiện (`assets/acc/`, 512 px).
- Trong game: thanh điều hướng, thẻ chiêu và chip đặc điểm dùng hình mới; phụ kiện đeo lên mèo dùng hình mới (chưa tải xong thì vẽ bằng
  code như cũ); ô chọn phụ kiện ở xưởng mèo và cửa hàng có hình nhỏ của món.
- Ghi chú: mô hình không theo cỡ ảnh xin (trả 1536×1024 hoặc 1774×887); không báo tên mô hình thật nên bản ghi nguồn ghi tên tuyến 9router.
- Chưa vẽ: biểu tượng viền và hào quang, huy hiệu xu, màn chờ, nút. Bộ ba mèo có sẵn giữ nguyên hình gốc.
- Cùng ngày, chủ dự án: "chọn cái cũ đi mà bỏ cái stroke trắng ở ngoài và bỏ mấy cái bóng trắng" (sau khi xem thêm 6 mẫu G đến L,
  `design/gen/style_compare_2.png`). Phong cách A bản 2: chỉ viền mực, không viền trắng ngoài cùng, không vệt bóng trắng. Vẽ lại cả 19 hình;
  bản đầu lưu ở `design/gen/_v1/`.
- Cùng ngày, chủ dự án chê bản AI ("cách phối màu hơi AI", "stroke không đều", "tệ quá"), xem ref Pinterest (`design/refs/`, không vào git)
  rồi chọn "vẽ icon bằng vector". Bỏ 19 hình AI; thay bằng 19 icon SVG tự viết trong `tools/make_icons.py` (`assets/icons/`): nét mực dày đều
  3,6/64, màu phẳng từ bảng `PAL`, mảng tối hình lưỡi liềm góc dưới phải, không viền trắng, không vệt bóng. Phụ kiện đeo lên mèo cũng là SVG.
- Cùng ngày, chủ dự án: "thôi cho gpt gen đi bạn làm tệ quá". Quay lại bộ GPT bản 2 trong game (`assets/ui/`, `assets/acc/`); icon vector
  giữ ở `assets/icons/` nhưng không dùng. Vẽ thêm 2 mẫu GPT theo ref Pinterest để chủ dự án chọn có nâng cấp không: casual bóng bẩy
  (`design/gen/ref_r1_casual/`) và vật phẩm vẽ tay (`design/gen/ref_r2_item/`); so sánh ở `design/gen/gpt_compare.png`.
- Cùng ngày, chủ dự án: "cho stroke đều tý đi". Vẽ lại bằng GPT với yêu cầu nét đơn dày đều (đoạn "UNIFORM MONOLINE" trong
  `docs/ART_STYLE.md`): 14 món đã thay (5 thanh điều hướng, 8 chiêu, kính râm). 5 phụ kiện còn lại (nơ, băng ninja, sừng, vòng thánh,
  vương miện) vẫn là bản cũ vì 9router báo lỗi tài khoản vẽ ảnh (401 "invalidated oauth token", 403 "No account entitled to image
  generation"). Bản trước lưu ở `design/gen/_v2/`.
- 2026-12-01: chủ dự án hỏi "style giống capybara go được không". Rút đặc điểm từ ảnh App Store (`design/refs/capybara_go/`, không vào git)
  thành phong cách C "mập dễ thương" (`design/styles/capy_like.txt`): viền nâu đen dày đều, khối mập tròn, tô phẳng hai tông, màu ấm.
  Lần vẽ đầu còn vệt bóng nhỏ, chủ dự án nhắc "đừng để bóng bóng"; đã cấm hẳn trong mô tả và vẽ lại cả 19 món, đã thay vào game.
  9router đã được chủ dự án đăng nhập lại; mô hình `cx/gpt-image-2.6-sunburst`.
- 2026-12-01: thêm 6 hình phong cách C: 5 hào quang (`aura_*`) hiện trong ô chọn ở xưởng mèo và cửa hàng, đồng xu (`ui_coin`) cạnh số xu.
  Viền sticker vẫn là chấm màu (bản thân nó là màu nên không cần hình).

### Thêm chiêu và tách tab Làm mèo, 2026-12-01

Chủ dự án: "thêm nhiều lựa chọn kĩ năng cho mèo đi nhỉ nên làm tab làm mèo riêng vì tab đó sẽ đầy đủ công cụ hơn".

- **9 chiêu mới** (luật trong khối SIM, hiệu ứng ở cả three.js và bản 2D):
  - Tấn công: Cuộn len (3,5 s ném len lệch hướng ngẫu nhiên, nảy tường 3 lần, 55% sát thương), Vồ (4 s: đứng thu mình 0,5 s, đánh dấu
    chỗ đối thủ đang đứng, bay tới trong 0,3 s; trúng thì 150% và choáng 0,4 s; né được), Búi lông (4,5 s khạc chậm, rơi thành vũng dính
    3,5 s làm chậm 50%), Bẫy cá (4 s thả cá tại chỗ, tối đa 3 con, sống 7 s; dẫm phải thì nổ 170% và hất văng), Liên hoàn (va chạm thứ 3
    đau 220% và hất văng).
  - Hộ thân: Gai (dội lại 30% đòn va chạm), Chín mạng (một lần mỗi trận sống lại với 30% máu), Nhanh nhẹn (22% né hẳn đòn), Liều mạng
    (dưới 45% máu: sát thương 145%, tốc độ 120%).
- **Lực chiến**: khớp lại công thức với 17 chiêu (`tools/fit_cat_power.py 1000 12`: R^2 0,80, lệch trung bình 6,7 điểm %). Nhóm mèo chuẩn
  vẫn là 8 chiêu đầu (`BASE8`). Hệ số chiêu mới (nhân vào lực chiến): Cuộn len 1,21, Vồ 1,03, Búi lông 1,13, Bẫy cá 1,26, Liên hoàn 1,25,
  Gai 1,28, Chín mạng 1,22, Nhanh nhẹn 1,31, Liều mạng 1,21. Vồ gần như không làm mạnh lên nên mèo chọn Vồ được bù chỉ số cao hơn.
  Bảng bù `PSET` chưa có bộ chiêu mới (dùng 1,0); `settle()` vẫn đo lại nên vẫn vào khoảng, chỉ có thể đo nhiều lần hơn.
- **Mã chia sẻ** kiểu mới (bit 29 bật): chỉ số + số thứ tự chiêu của từng ô. Mã cũ (mặt nạ 8 chiêu) vẫn đọc được.
- **Icon** 9 chiêu mới + icon tab Làm mèo, phong cách C. Icon Liên hoàn vẽ lại sau khi chủ dự án chê bản đầu "vô lý" (trông như cái bánh).
- **Tab**: thanh có 6 mục. Làm mèo = xưởng cũ. Mèo của tôi = thẻ mèo (hình như bản tải về), danh sách chiêu, mã, tải thẻ, vào trận,
  đấu online. Mã chia sẻ chuyển từ xưởng sang Mèo của tôi.
- Kiểm tra tự động thêm: mỗi chiêu mới phải xảy ra trong trận, mèo Bẫy cá + Chín mạng vẫn trong khoảng lực chiến và mã mang đúng hai chiêu,
  thanh có 7 mục kiểm tra.
- Bẫy cá ở bản three.js vẽ bằng chính icon Bẫy cá (bản 2D vẽ con cá đơn giản). Chưa làm: tiếng riêng cho chiêu mới (phải là bản ghi CC0).

### Bảo mật, 2026-12-01

Chủ dự án hỏi về chống dịch ngược và tấn công mạng. Đã kiểm tra và làm:
- Chèn mã qua chữ người chơi (XSS): tên và câu gáy của người khác hiện bằng `textContent` hoặc đã lọc `< > &`; trang duyệt lọc đủ. Không thấy lỗ.
- Thêm header `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: no-referrer` (server thử và `_headers`).
- Server thử không phục vụ `.py`, `.md`, `.tsv`, `data/`, `.git`, `out/`, `design/refs/` (đã thử: 404).
Nguyên tắc chống gian lận (code web không giấu được): việc gì có giá trị thì server quyết. Bắt buộc trước khi có tiền thật: ví xu lên server.
Khi có xếp hạng online: server chạy lại trận (mô phỏng tất định) để kiểm kết quả. Khi đưa lên mạng: HTTPS, Cloudflare chống DDoS,
đóng gói làm rối code, giới hạn lượt gọi API (đã có cho gửi duyệt), khoá AI chỉ ở server.

### Bước 4, phần link thách đấu, 2026-12-01

- `?c=CAT-XXX-XXXX` mở trang chính với bảng "Bạn bị thách đấu!" (mã, lực chiến, chiêu của mèo đối thủ). Lần đầu có mèo sẵn sàng (bấm mèo có
  sẵn, "Chơi tiếp" mèo đã lưu, hoặc làm xong mèo từ ảnh) là vào trận với mèo đó ngay: 1 chạm với mèo có sẵn hoặc mèo đã lưu.
- Tab Mèo của tôi có nút "Gửi lời thách cho bạn bè": điện thoại mở bảng chia sẻ, máy tính chép link. Lệnh mới `challenge_link`, `accept_challenge`.
- Link chỉ mang chỉ số và chiêu (như mã), chưa mang ảnh mèo: mèo đối thủ trong trận vẫn dùng hình mặc định. Mang ảnh cần máy chủ lưu ảnh
  (giống phần duyệt online), để sau.
- Kiểm tra tự động: mở link, bấm Black Cat Clapping, phải vào trận với đúng mã đối thủ.
- 2026-12-01, chủ dự án: "tab làm mèo sao không ấn vào luôn làm mèo... ấn tạo mèo nó phải ra tab làm mèo". Tab Làm mèo luôn mở được: chưa có
  mèo tự làm thì ra màn bắt đầu (Chọn ảnh mèo, Chụp ảnh, kéo thả); có rồi thì vào xưởng (màn bắt đầu có nút "Tiếp tục chỉnh"). Nút "Tạo mèo
  từ ảnh" ở trang chính chuyển sang tab Làm mèo và mở chọn ảnh. Xưởng có nút "Mèo mới". Chọn mèo có sẵn thì mở tab Mèo của tôi (mèo có sẵn
  không chỉnh được); thẻ của mèo có sẵn chỉ ghi máu, mô tả chiêu thật và "Giữ đúng như video của kênh" thay cho mã.
- 2026-12-01, chủ dự án: "check lại xem thiết kế web bạn đang có vấn đề". Soát mọi màn ở 390×844 và 1366×768, sửa: thanh vàng trống ở trang chính
  (thuộc tính `hidden` bị `display:flex` đè; thêm `[hidden]{display:none!important}`); ô chiêu gọn lại thành ô icon + tên, mô tả chỉ hiện cho chiêu
  đang chọn (mục Sức mạnh trên điện thoại ngắn còn khoảng 1/3); Mèo của tôi bỏ hàng mã lặp (mã đã có trên thẻ), gom nút Thách bạn / Chép mã /
  Tải thẻ; chữ trên thanh điều hướng một dòng; ô xu ở cửa hàng không bị ép; màn Làm mèo, Online, Cửa hàng canh giữa trên máy tính; nút Mèo
  mới đứng cạnh Quay lại; xưởng trên máy tính cao theo màn hình.
- 2026-12-01, chủ dự án (ảnh màn 1920px): "có web nào làm phần dư 2 bên không". Bỏ giới hạn 1240px: trên màn rộng game phủ kín bề ngang, thanh điều hướng sát mép trái, mỗi màn tối đa 1640px canh giữa trên cùng nền.

### Vẽ mèo (Atrament), 2026-12-01

Chủ dự án: "nếu họ không có mèo thì họ có thể vẽ mèo và khi vẽ mèo thì duyệt khá nhanh"; chọn Atrament ("ok dùng atrament làm đi ok vì sau còn
phải tích hợp trên android nữa"). So sánh đã làm: Atrament (MIT, 15 KB, có tô màu và tẩy) được chọn; perfect-freehand (MIT, chỉ có nét),
Fabric.js và miniPaint (MIT, nặng và phức tạp), tldraw (bản miễn phí bắt hiện chữ "Made with tldraw") bị loại.
- `vendor/atrament/` (5.1.0, ghi nguồn và SHA-256 trong `vendor/SOURCES.md`), nạp khi mở bảng vẽ.
- Màn Làm mèo có nút "Không có ảnh? Vẽ mèo". Bảng vẽ 600×600 nền trong suốt: Bút, Tô màu, Tẩy, 3 cỡ, 13 màu, Hoàn tác (30 bước), Xoá hết,
  khuôn mèo mờ (không lưu). Tô màu tràn ra mép khung thì tự hoàn tác và nhắc khép kín nét. "Xong" cắt sát hình rồi vào xưởng như mèo từ ảnh
  (cùng khoảng lực chiến). Quay lại từ xưởng thì về bảng vẽ.
- Lệnh mới: `open_draw`, `draw_tool`, `draw_undo`, `draw_clear`, `draw_done`.
- Gửi duyệt online mang cờ `drawn`; trang duyệt hiện nhãn "Tranh vẽ" để chủ dự án duyệt nhanh. Vẫn phải duyệt (chưa có tự duyệt).
- Android sau này: bảng vẽ là canvas + pointer events nên chạy trong WebView/TWA được; Atrament nhận cả lực bấm của bút cảm ứng.
- Kiểm tra tự động: vẽ nét, tô ra nền (phải bị hoàn tác), Xong, vào xưởng với lực chiến trong khoảng.
- 2026-12-01, chủ dự án: "tính năng vẽ mèo lỏ quá... cải thiện như mã mở đi... UI hơi đơn sơ", "làm đầy đủ icon cho bảng vẽ nữa". Bảng vẽ bản 2:
  thanh công cụ có icon (Bút chì nét theo tốc độ tay, Bút dạ nét đều, Tô màu, Tẩy, Hút màu, Đối xứng, Khuôn, Hoàn tác, Làm lại, Xoá hết), cỡ bút
  kéo 2..60 có chấm xem trước, 16 màu lông mèo + ô tự chọn màu, 3 khuôn (ngồi, mặt, nằm), phím tắt (B M G E I S, Ctrl+Z/Y, [ ]), nút Xong ở trên.
  Vẽ đối xứng: ghi nét bằng Atrament rồi vẽ lại nét lật ngang khi nhấc tay (điểm ghi lại tính theo khung hiển thị nên lật quanh bề ngang hiển thị).
  Tô màu tự viết (bỏ `fill.js` của Atrament: nó lấy vị trí bấm theo khung hiển thị nên tô lệch trên điện thoại): loang theo màu, vùng trống chạm
  mép thì từ chối và nhắc khép nét, màu lan 2 điểm ảnh dưới nét, theo cả đối xứng. Màn Làm mèo: dải 3 bước và 3 thẻ có hình (Ảnh mèo nhà bạn,
  Chụp ngay, Tự vẽ). 19 icon mới phong cách C (`dt_*`, `mk_*`).
- 2026-12-01, chủ dự án: "thiết kế lại web chọn mèo các thứ giống các game bình thường đi nhìn loạn quá". Sảnh kiểu game: logo + xu trên cùng,
  con mèo đang chọn đứng giữa sân 3D có bảng tên và lực chiến (chưa có mèo thì ba mèo có sẵn), nút ĐẤU to (chưa có mèo: "Chơi ngay" dẫn sang
  Chọn mèo), hai nút Chọn mèo / Làm mèo, ô nhập mã thu gọn. Tab "Mèo của tôi" đổi thành "Chọn mèo" kiểu màn chọn nhân vật: thẻ lớn của mèo
  đang chọn + nút Vào trận / Chỉnh mèo / Thách bạn / Chép mã / Tải thẻ; lưới "Mèo của bạn" (mèo đã lưu + ô Làm mèo) và "Mèo có sẵn", chạm là
  chọn. Bảng thách đấu có sẵn lưới mèo, bấm là vào trận. Thanh điều hướng: "Trang chính" thành "Sảnh".
  Sửa lỗi: chọn mèo có sẵn trước đây lưu đè lên mèo tự làm của người chơi (mất mèo khi tải lại trang); giờ chỉ lưu mèo tự làm.
- 2026-12-01: Cửa hàng kiểu game: băng rôn xu (icon xu, số dư, nút Mua xu), tiêu đề nhóm trên dải ruy băng vàng, mỗi món là thẻ có hình lớn trên nền xanh, tên và nhãn giá có đồng xu; món đã có ghi "Đã có", món đang đeo có viền vàng.
- 2026-12-01, chủ dự án: "bỏ mấy cái khuôn gợi ý làm mặc định khi vào". Bảng vẽ mở ra không có khuôn; muốn dùng thì bấm Khuôn hoặc chọn một trong ba mẫu.

### Mang mèo từ game Godot sang, đợt 1, 2026-12-01

Chủ dự án: "bổ sung mèo từ game vào", "những cái gì anime minecraft nyan cat không mang sang", loại cả Ricardo và Rich Cat; chấp nhận tạm rủi
ro bản quyền với các con khác ("khi có tiền rồi xóa sau"). Mỗi mèo có sẵn có nhãn `risk` (cột Game của `../catmeme/docs/risk_assessment.md`);
`HIDE_RISK` trong `index.html` ẩn cả nhóm theo mức. Đợt 1 (mèo hot nhất kênh): Samurai Cheems, Evil Larry, Mewing Cat, Ninja Dart Cat,
Giga Cheems, Banana Cat, Huh Cat, Oiia Cat.
- **Samurai Cheems** (xong): máu 1000, tốc độ 430, bán kính 83 (x1,15 x 0,4). Chép `scripts/skills/samurai_cheems.gd`: tầng II (máu ≤ 70% hoặc
  6 s), tầng III (≤ 35% hoặc 12 s); quạt kiếm B 456 px 200° gồng 58 tick 280 máu; Tam Ảnh C 3 đường 620 px (0°, ±22°) rộng 150/165/190, gồng
  42/36/48, 55/65/160 máu, hồi 6 s; Đoạn Không D 740 x 240, gồng 72, 600 máu, hồi 9 s; ≤ 75% máu thì quạt kiếm thành đòn chính; ≤ 400 máu hoá
  lửa (vùng to 10%, quạt gồng x1,2, lửa sàn 64 px 12 máu / 0,25 s sống 2,5 s, đốt người 9 máu / 0,3 s trong 2,4 s); kiểm tra đường thoát của
  đối thủ trước khi chém; bị đẩy lệch khỏi chỗ đứng thì huỷ chiêu; trúng thì văng 1750 x hệ số, nảy tường 0,8. Nhất Thiểm (A) tắt như bản gốc.
  Mọi sát thương x1,2. Lực chiến đo được 1182. Khác bản gốc: không có bộ khung xương (rig) xoay kiếm, thay bằng 4 hình ghép từ các lớp gốc
  (đội nón / rơi nón x tra kiếm / cầm kiếm); vệt kiếm và lửa vẽ đơn giản hơn `samurai_cheems_fx.gd`. 18 tiếng CC0 chép từ bản gốc.
- **Evil Larry** (xong): máu 1100, tốc độ 410, bán kính 75. Chép `scripts/skills/evil_larry.gd`: BONE RUSH mở trận ở 0,6 s (đường đỏ rộng 190,
  gồng 0,4 s, 3 bộ xương lao 1700 px/s trong 0,35 s, 100 máu nếu còn đứng trong đường) và một lần khi nổi điên; cứ 3 s BONE YEET (túm 0,25 s,
  quay 0,55 s, vòng 90 px khoá 0,15 s trước khi ném, bay 0,45 s, 110 máu; trượt thì xương nứt -75); xương 150 máu, tối đa 4, sống 7 s, chạm đối
  thủ 30 máu (nổi điên 45) và mất 40; dưới 50% máu: xương 650 px/s, cứ 0,7 s quay về phía đối thủ. Mọi sát thương x1,2. Lực chiến đo được 1355.
  Không làm phần biến mèo khác thành Larry (bản gốc chỉ có ở trận đội). Xương vẽ bằng code như bản gốc, trên lớp chữ (có ở cả 3D và 2D).
- **Hiệu ứng three.js cho mèo có sẵn** (chủ dự án: "làm vfx bằng three js"): `src/stage3d.js` có bộ dùng chung: vùng cảnh báo vẽ bằng shader (đường
  thẳng, quạt, vòng tròn; viền nét đứt chạy, phần đậm lan theo tiến độ gồng), laser shader, lửa aura shader, sét (dải gấp khúc phát sáng),
  bộ xương (hình vẽ sẵn thành texture). Samurai Cheems và Evil Larry đã chuyển sang bộ này; bản 2D (`?gl=0`) vẫn vẽ bằng canvas.
- **Mewing Cat** (xong): máu 1200, tốc độ 400, bán kính 80. Chép `scripts/skills/mewing.gd`: AURA +850/s tới 10.000 (tăng cả khi bị choáng),
  mỗi lần bị đánh -1.000; sát thương x(1 + aura/10.000). AURA GAZE: chờ 0,6 s lần đầu rồi 1,2 s; gồng mắt 0,55 s, hai tia laser rộng 34 từ hai
  mắt chạy tới tường trong 1,4 s theo 1 trong 3 kiểu (quét 2,2 rad, lắc, xoay tròn), hướng đầu lệch ngẫu nhiên tới 1,2 rad; chạm đối thủ thì
  600 máu/giây x aura, trả thành cục 25. Mọi sát thương x1,2. Lực chiến đo được 1338. Khác bản gốc: KHÔNG chép đoạn nhạc meme `mewing_voice`
  (không rõ nguồn, nhiều khả năng nhạc có bản quyền); hiệu ứng tường (vết cháy, khói) thay bằng tia lửa three.js.

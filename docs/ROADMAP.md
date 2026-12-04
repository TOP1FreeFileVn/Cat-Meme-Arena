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
- **Ninja Cat** (xong): máu 1000, tốc độ 440, bán kính 84 (`fighters/ninja_dart_cat.tres`). Chép `scripts/skills/ninja_dart.gd` (bộ chiêu của
  khán giả @DigoMoon): PHI TIÊU ĐỘC 3 s một lần (lần đầu ở 1 s): đứng thủ thế 0,45 s, làn báo hướng rộng 92 khoá vào chỗ đối thủ đang đứng (đối thủ
  lách ra như các làn báo khác), phóng 3000 px/s; trúng 80, chậm 0,35 s, dính độc. Ném xong 0,16 s thì lao theo làn đó (3000 px/s, tối đa 860, dừng
  khi cách đối thủ 60 hoặc chạm tường) và TRẢM một nhát 130 (tầm 236 + 0,6 bán kính đối thủ, mở 1,25 rad mỗi bên); trúng thì hất, hụt thì hở sườn
  0,75 s; thu tay 0,3 s. THẾ THÂN: một đòn trên 100 (tính lúc chạm) thì né hết, để lại khúc gỗ, hiện ở chỗ trống tốt nhất trong 10 điểm ngẫu nhiên
  (xa đối thủ, xa chỗ cũ), tàng hình 1,6 s (mọi đòn trượt), phi tiêu kế ra sau tối đa 0,7 s thành ÁM KÍCH; 6 s một lần; không né khi đang ra đòn,
  đang hở sườn hay bị choáng. ĐỘC: 5 s đầu 8 nhịp 5 (tổng 40), rồi PHÁT ĐỘC 30 mỗi 0,75 s trong 3 s; dính phi tiêu thứ hai khi đang độc thì phát
  ngay. Bản gốc chia mọi sát thương cho DAMAGE_MULT rồi nhân lại, nên số trên màn hình là đúng số trong script (80, 130, 5, 30): không nhân 1,2.
  Lực chiến đo được 846 (thấp hơn khoảng 950-1050; mèo có sẵn giữ số gốc, không cân lại). Hình: 11 khung gốc gắn băng đô của dự án gốc (vẽ bằng
  code) theo đúng cách bản gốc đặt mũ. Rủi ro game: vừa. 13 tiếng CC0 chép từ bản gốc.
  Khác bản gốc: làm chậm dùng luật chậm chung của web (chạy 50% tốc độ) thay cho 35% của bản gốc; hất khi trúng trảm dùng cú hất chung (như Evil
  Larry); tàng hình dùng trạng thái tàng hình chung của web (mờ đi, đòn trượt) và không ẩn mèo khỏi đối thủ như bản gốc (mèo web không nhắm);
  KHÔNG chép 3 tiếng ElevenLabs (`smoke_poof`, `poison_seep`, `poison_end`: quyền thương mại chưa kiểm tra) và tiếng mèo `ninja_cat.ogg` (không
  rõ nguồn); phần nhìn đơn giản hơn `ninja_dart.gd` (không có khăn quàng bay, mắt sáng khi ám kích, đầu lâu khi phát độc, dải chữ HUD).
- **Giga Cheems** (xong): máu 2200, tốc độ 440, bán kính 85 (x1,15 x 0,4); thân Giga dạng 4 nhận ít hơn 25% sát thương (cả độc). Chép
  `fighters/giga_cheems.tres` và `scripts/skills/giga_cheems.gd`: tầng II (máu ≤ 70% hoặc 6 s), tầng III (≤ 35% hoặc 12 s); nghỉ 1 s đầu trận,
  0,25 s giữa các thế. Mỗi thế hiện đường đỏ trước. A Nhất Thiểm (xa hơn 360): đường dài tới 620 rộng 170, 0,5 s, lướt 0,15 s, 280 máu, hất
  văng 1,6. B Trảm Ngang: đường 440 x 230, 0,45 s, 260 máu, hất 0,8, nứt sàn. E Bánh Xe Lửa (xa hơn 300, 45%): đường tới sau lưng đối thủ 190,
  0,5 s, bay 0,6 s, trúng ở 45 đến 80% đường bay trong 90 px, 300 máu. C Tam Ảnh (tầng II, cách 200 đến 650, hồi 6 s): biến mất, ba nhát cắt
  ngang chỗ đối thủ (lệch 0,5 / -0,6 / 0 rad, dài 600, rộng 100/120/170), mỗi nhát đỏ 0,42 s trước, chém ở 0,45 / 0,85 / 1,35 s, 70/80/190 máu,
  hiện lại ở 1,6 s. D Đoạn Không (tầng III, một lần): hành lang 760 x 200 qua đối thủ, đỏ 1,2 s, 5 vết cắt treo, cạch, 460 máu, nghỉ 1 s.
  Chạm người ngoài thế: xoay quất kiếm 90 máu, hất 1,4, nghỉ 0,9 s. Hất văng chép theo `Fighter.knock` (đổi hướng chạy, tăng tốc) như Evil Larry.
  Mọi sát thương x1,2 (336, 312, 84/96/228, 552, 360, 108). Lực chiến đo được 1913 (mạnh nhất nhóm mèo có sẵn: bản gốc là mèo hợp thể, máu
  bằng tổng máu còn lại của hai con, không phải mèo đấu cân bằng). Khác bản gốc: không có bộ khung xương (rig) vung kiếm theo khớp vai /
  khuỷu / cổ tay; thay bằng 3 hình ghép từ chính các lớp rig và kiếm gốc (tra kiếm, giơ kiếm, chĩa kiếm), quay mặt theo hướng thế đang chém;
  Bánh Xe Lửa không nhấc hình lên cao và lộn nhào, thay bằng một vòng xoay hình 0,32 s; lúc biến mất (Tam Ảnh) bán kính tạm về 0 nên không vẽ,
  không va chạm, nhưng thanh máu vẫn hiện (bản gốc ẩn cả thanh máu). Vệt lửa (đuôi than hồng -> đầu trắng, lửa liếm phía ngoài cung), vết cắt
  treo và màn đen trắng làm bằng shader three.js (màn đen trắng là một bước hậu kỳ, chỉ bật trong Đoạn Không); bản 2D vẽ bằng canvas
  (đen trắng bằng `saturation`). Âm thanh: đúng các tiếng `giga_cheems_view.gd` phát, dùng chung các file `sam_*` đã chép, thêm `gch_charge_a`
  (CC0). Rủi ro bản quyền: cao.
- **Banana Cat** (xong): máu 1000, tốc độ 440, bán kính 72 (x1,15 x 0,4). Chép `scripts/skills/tears.gd` và `cry_wave.gd`: cứ 0,35 s để lại
  một vũng nước mắt (bán kính 90, +0,3 mỗi lần trúng, tối đa 110; sống 4 s; tối đa 10 vũng); đối thủ đứng trong vũng (tâm cách vũng ≤ bán kính
  vũng + nửa bán kính mèo) chậm 30% và mất 10 máu mỗi 0,25 s (cả hai tắt lúc Banana gồng sóng). CRY FLOOD mở ở 3 s rồi cứ 6 s: gồng 0,5 s
  (đứng yên), ngắm chỗ đối thủ sắp tới (vị trí + vận tốc x (0,5 + thời gian bay) x 0,65), tung bức sóng rộng 350, dài 180, 950 px/s, sống
  1,35 s, 225 máu, trúng một lần, đẩy 75 dọc hướng sóng; tung xong gom hết vũng. NỖI BUỒN 0..100: +0,25 mỗi máu mất, +20 mỗi lần sóng trượt;
  buồn hơn thì vũng to hơn (tới +40%) và rơi dày hơn (tới 43%). Đầy thì BAWLING: hai làn đỏ 0,9 s (rộng 64 + 30) rồi hai tia nước mắt từ hai
  mắt quét ngược chiều nhau 45°/s trong 4,5 s, bắt đầu lệch ±0,45 rad quanh hướng đối thủ, dài tới tường; mỗi 0,2 s tia chạm thì 40 máu và đẩy
  45 dọc tia, tia làm ướt sàn chỗ nó rơi (330 px từ mắt); trong lúc khóc Banana chỉ nhận nửa sát thương. Khóc xong: nỗi buồn về 0 và tung ngay
  một CRY FLOOD x2 sát thương, rộng hơn 30%. Bị choáng thì huỷ sóng đang gồng và dừng khóc. Mọi sát thương x1,2 (12 / 270 / 540 / 48). Lực chiến
  đo được 1656 (cao nhất trong các mèo có sẵn; số chép đúng bản gốc, không chỉnh).
  Khác bản gốc: KHÔNG chép tiếng khóc (`assets/cats/banana_cat.ogg`, không rõ nguồn); 3 tiếng nước CC0 (rubberduck, OpenGameArt) chép nguyên.
  Vệt nước nối các vũng (`cry_trail_visual.gd`) và ảnh sóng biển thật (`cry_wave_visual.gd`) không mang sang: vũng, sóng và tia vẽ bằng shader
  three.js (bản 2D `?gl=0` vẽ bằng canvas, vũng nằm dưới mèo). Lực đẩy chung của bản gốc khi trúng đòn to (Arena.knock) làm giống Evil Larry
  (đối thủ chạy nhanh 0,4 s theo hướng bị đẩy). Đối thủ thấy làn đỏ thì lách ra (bản gốc: AI tránh vùng cảnh báo).
- **Huh Cat** (xong): máu 1000, tốc độ 420, bán kính 72. Chép `scripts/skills/huh.gd` (sure_hit bật, tempo 2,5: mọi thời gian của bò và UFO
  chạy nhanh gấp 2,5; Mèo Ngoài Hành Tinh chạy tốc độ thường). Mở trận ở giây 1 bằng UFO: bay tới 0,875 (giây "huh?" ở 0,75, sau đó chậm còn
  60%), tia sáng 110 px luôn ở ngay trên đối thủ, đứng trong sáng 0,5 là bị bắt cóc (choáng 3/2,5 + 0,3 s, hút lên 3); nếu 4 không bắt được
  (chỉ khi đối thủ đang Tàng hình) thì UFO bắt nhầm Huh: -120 máu trừ thẳng, không bao giờ hạ gục. Bắt cóc đối thủ thì vào phòng đĩa bay: hai
  con mèo được đặt giữa sân cách tâm 225 (x0,4), đối thủ choáng 0,6, Huh hoá Mèo Ngoài Hành Tinh (giữ máu) và luân phiên tới hết trận
  LASER (ngắm 0,9, khoá đường ở 65%, rộng 70 mỗi bên + nửa bán kính, 220 máu, choáng 0,3, hất; hụt tính là tung chiêu trượt) và ZEEP (chớp 0,35,
  biến 0,1, hiện ra sau lưng đối thủ 170, vòng GLORP 230 gồng 0,6, 180 máu, văng 900 nảy tường 0,8; hụt thì tự choáng 0,6), nghỉ 1,5 s giữa
  các chiêu. Bò (khi UFO không bắt được đối thủ: 2 con rồi lại UFO): vòng tím 360 ngay chỗ đối thủ, bay lên 0,8, gồng 1,85, bổ nhào 0,22; trong
  vòng (+0,3 bán kính) thì bị cắp lên 1,3 (choáng 1,9), thả 0,35, 260 máu, choáng 0,7; hụt thì bò cắm đầu. Mọi đòn x1,2 (bò 312, laser 264,
  GLORP 216). Lực chiến đo được 1913 (cao nhất các mèo có sẵn: trận nào UFO cũng bắt cóc được đối thủ ở khoảng giây 2,8).
  Khác bản gốc: "đang có lá chắn va chạm" (`has_contact_guard`) của bản gốc tính là đang Tàng hình; KHÔNG chép tiếng "huh?"
  (`assets/cats/huh_cat.ogg`, chưa rõ nguồn) và tiếng nền phòng đĩa bay (`alien_room_loop.wav`, web chưa có trình phát lặp); tiếng đĩa bay
  (`alien_ufo_hum`) phát một lần thay vì lặp. Phần hình: phòng đĩa bay là một shader three.js (bỏ bàn điều khiển và cửa sổ có sao/Trái Đất);
  cánh bò là một hình vẽ sẵn; bỏ chấm đếm bò dưới chân Huh; vẫn hiện sao choáng khi bị tia kéo giữ. Bản 2D (`?gl=0`): mèo bị cắp / bị hút
  không bay lên (chỉ có dây nối tới bò), phòng đĩa bay chỉ có viền và vòng đèn (không phủ được sàn dưới mèo), ZEEP không chớp / biến mất.
  Bò và đĩa bay là emoji 3D Fluent của Microsoft (MIT) chép từ dự án gốc; 11 tiếng tự tạo bằng code của dự án gốc.
- 2026-12-01: **OIIA Cat** mang từ game Godot sang (`fighters/oiia_cat.tres`, `scripts/skills/oiia.gd`, hình vẽ theo `scripts/oiia_replay_fx.gd`).
  Số chép nguyên: máu 1000, tốc độ 430, bán kính 100 (x1,15 x KS). Chiêu tự chọn theo đúng thứ tự gốc: Lây xoay (có bản sao ≥ 0,8 s tuổi và địch
  cách nó < 260) > Xoay gần (địch < 340) > Phân thân. Xoay gần: vòng 230, gồng 0,7 s, xoay 0,32 s, 132 (x1,2 = 158,4). Phân thân: xoay 0,45 s,
  3 bản sao cách 500, lệch 0,8 rad, trong sân thu vào 103 px, không gây sát thương, nghỉ 3 s. Lây xoay: vòng 230 ở bản sao, gồng 0,95 s, xoay 0,38 s,
  274 (x1,2 = 328,8), chính OIIA xoay theo (vòng 230). Mỗi lần xoay, mọi bản sao đủ tuổi xoay theo dưới vòng đỏ 160; mỗi chiêu chỉ trúng một lần.
  Nghỉ giữa chiêu 0,355 s; khoá từng chiêu 0,533 s (Lây xoay x5/3); bắt đầu trận chờ 0,45 s. Bản sao vĩnh viễn, tối đa 4 (echo_limit 4 của bản gốc,
  câu giới thiệu gốc ghi "không giới hạn" là cũ). Xoay gần xong để lại một bản sao ở chỗ đứng. Hụt không tự choáng (Arena.MISS_STUN tắt ở bản gốc).
  Địch thấy vòng đỏ thì lách ra như Telegraph.escape gốc (64 điểm quanh vòng, độ bẻ lái 3/s).
  Lực chiến đo: **1130** (luồng nền = trên trang). Thắng 0-3/10 trước Pop, Clap, Giga, Samurai và một mèo tự tạo trong `design/ports/oiia/check.py`.
  Khác bản gốc: (1) không có tiếng: bài OIIA (`assets/cats/oiia_cat.ogg`, đoạn 0,39 s và 3,2 s) không có hồ sơ nguồn nên không chép; chỉ dùng
  `charge` và `wall_tap` đã có; (2) hất văng khi trúng dùng kiểu chung của bản web (kb 0,4 s, hướng ra xa mèo OIIA) thay cho Fighter.knock;
  (3) đường thoát khi không có điểm thoát quanh vòng (bản gốc dò viền sân) bị bỏ; (4) phần nhìn: ảnh bản sao nhuộm màu bằng canvas, vòng gạch,
  cung vàng xoay, chấm đầu cung, vệt bay ra, ba bóng quay quanh địch khi Lây xoay trúng: vẽ bằng three.js (`GL.oiiaDraw`, `OIIA_FX`) và bản 2D
  (`oiiaPaint`) từ cùng một danh sách `oiiaLook`; vòng toả 0,3 s khi xoay (`GL.oiiaRing`). Mèo chạy vòng 24 khung cast, nhanh dần tới x4 khi gồng.
  Rủi ro bản quyền: medium. Kiểm tra: `python design/ports/oiia/check.py`, ảnh `design/ports/oiia/shots.py`.
- Cách làm đợt này: 5 bản sao chạy song song, mỗi bản một worktree và một cổng server riêng, giao `design/ports/<mèo>/patch.py` chỉ chèn code trước các mốc `/*@...*/`; gộp lần lượt vào main, chạy lại `build_cat_frames.py`, smoke test desktop + mobile và `check.py` của từng con.
  Lực chiến đo được (số gốc, không chỉnh): Ninja 846, OIIA 1130, Banana 1656, Huh 1913, Giga Cheems 1913.

### Cloudflare, 2026-12-02

Chủ dự án: "làm gì kiểu quản lý cloudflare online các thứ dần". Bước 1 (xong): bản Cloudflare của phần online, chạy thử trên máy.
- `functions/api/[[path]].js` làm lại API của `tools/serve.py` trên Pages Functions: hồ sơ ở D1 (`cloudflare/schema.sql`), ảnh ở R2,
  giới hạn 6 lần gửi mỗi giờ mỗi địa chỉ (bảng `hits`), mã duyệt là secret `ADMIN_TOKEN`. `functions/admin.js` trả trang duyệt khi đúng mã.
- `tools/build_site.py` chép phần người chơi cần vào `dist/` (211 file, 57 MB; file lớn nhất 21,6 MB, dưới giới hạn 25 MB của Pages).
- `wrangler` 4.170 cài trong dự án (`package.json`: `npm run dev` / `npm run deploy`).
- Smoke test qua hết với bản Cloudflare trên máy (cổng 8790), kể cả 12 bước duyệt online. Smoke test đọc mã duyệt từ `CATARENA_ADMIN_TOKEN` nếu có.
Bước 2 (chờ chủ dự án): đăng nhập Cloudflare, bật R2, tạo D1 / R2 / project, đặt secret, deploy. Các bước ở `docs/CLOUDFLARE.md`.
Trước khi mời người lạ gửi ảnh: điều khoản, chính sách quyền riêng tư, đăng nhập thật cho người duyệt (Cloudflare Access).

### Tài khoản, 2026-12-02

Chủ dự án: "làm đăng nhập google facebook hoặc đn kiểu bình thường xây cơ sở dữ liệu local trước". Xong trên bản Cloudflare chạy trên máy
(D1 local): đăng ký / đăng nhập email + mật khẩu, Google và Facebook (luồng OAuth đã viết, bật khi có khoá ứng dụng), đăng xuất, xoá tài khoản,
lưu mèo + xu + đồ đã mua lên tài khoản và lấy về trên máy khác. Nút "Đăng nhập" ở góc trên Sảnh; hộp thoại theo bộ nhận diện của game.
Lệnh mới trong CMDS: account, register, login, login_with, logout, delete_account, cloud_save. Chi tiết và cách lấy khoá Google / Facebook:
`docs/CLOUDFLARE.md`. Kiểm tra: `tools/account_test.py` qua; smoke test qua trên cả `tools/serve.py` (máy tính + điện thoại) và bản Cloudflare.
Còn thiếu trước khi cho người ngoài dùng: chính sách quyền riêng tư (Google / Facebook đều đòi), quên mật khẩu (cần dịch vụ gửi email),
xác minh email.

### Chính sách quyền riêng tư, 2026-12-02

Chủ dự án: "làm trang chính sách quyền riêng tư đi". `privacy.html` theo bộ nhận diện của game, viết theo đúng code: dữ liệu chỉ nằm trên máy, dữ liệu gửi
duyệt (ảnh, tên, câu gáy, mã, dáng vẻ; dùng trong game và video của kênh như ô đồng ý ghi), tài khoản (email, tên, băm mật khẩu, Google / Facebook,
bản lưu), cookie (chỉ sid và oauth_state), Cloudflare là nơi lưu, thời hạn lưu, cách xoá (mục #xoa-du-lieu), trẻ dưới 16 tuổi cần cha mẹ đồng ý.
Đã kiểm tra: game không gọi máy chủ bên thứ ba nào (phông, mô hình, thư viện đều nằm sẵn). Còn chờ chủ dự án: tên người vận hành và email liên hệ.

### Lên mạng, 2026-12-02

Chủ dự án chọn đưa lên Cloudflare thật (thay vì đường hầm tạm), đăng nhập wrangler, bật R2 (gắn thẻ; chi phí ở `docs/CLOUDFLARE.md`, mục
"Kiểm soát chi phí"). Đã tạo D1 `catarena` + bảng, R2 `catarena-photos`, project Pages `catarena`, secret `ADMIN_TOKEN`; game chạy ở
https://catarena.pages.dev/. Lỗi gặp: OneDrive biến file thành reparse point nên wrangler bỏ qua 2 file functions → thêm `tools/cf.py` (chạy từ thư
mục ngoài OneDrive). Cloudflare chặn User-Agent Python → smoke test gửi User-Agent riêng. Smoke test + account test qua trên bản thật.
Chưa làm: điền tên / email trong chính sách quyền riêng tư, khoá Google / Facebook, đăng nhập thật cho trang duyệt (Cloudflare Access).

### Bớt chói hiệu ứng, lần 2 (cùng Gemini), 2026-12-02

Chủ dự án: "hiệu ứng chiêu bạn phối hợp với gemini neon high sửa lại vì nó chói lóa quá". Cách làm: `tools/glare_probe.py` đánh trận từng mèo có sẵn,
chụp sân mỗi 0,2 s và đo tỉ lệ điểm ảnh gần trắng; khung chói nhất gửi `ag/gemini-4-neon-xhigh` qua `tools/ask_gemini.py` (9router) để chẩn đoán, sửa,
đo lại, gửi lại nghiệm thu. Nguyên nhân Gemini chỉ ra: hạt cộng sáng chồng không giới hạn + bloom rộng, không tone mapping (kênh nào quá 1 là cắt
thành trắng), lõi trắng trong shader hạt, vòng K.O. quá to, chớp trắng toàn màn hình.
Đã sửa (`src/stage3d.js`, chỉ phần hình): NeutralToneMapping 1.05; lớp giới hạn HDR mềm giữ sắc trước bloom; bloom .5/.5/1.05 → .34/.18/1.08;
hạt sáng, vòng, vệt chém, laser Mewing, lửa aura dùng cộng sáng có alpha (không cộng mãi thành trắng); bỏ lõi trắng của hạt, giới hạn giữ sắc ở
vòng và vùng cảnh báo; K.O. và trúng đòn ít hạt hơn, vòng nhỏ hơn và nằm dưới mèo; sticker mèo không vượt ngưỡng toả sáng và bỏ vệt bóng lướt
(đúng quy tắc 'không bóng'); lõi sét 2.2 → 1.55; chớp màn hình 2D còn 16%.
Đo (tỉ lệ sân gần trắng ở khung chói nhất, trước → sau): Samurai 69% → 1,3%, Mewing 36% → 3,5%, Ninja 29% → 0,4%, Larry 25% → 0,7%,
Giga 25% → 1,1%, Huh 21% → 1,8%, Giga Cheems 15% → 2,3%. Gemini nghiệm thu vòng 2: hết chói, sảnh không bị nhạt; nó thấy vòng 1 làm cú đánh
yếu quá nên đã tăng lại bloom, lõi laser / sét và hạt lửa vừa phải. Smoke test qua (máy tính + điện thoại).
Ngân sách từ giờ: hiệu ứng mới không để khung chói nhất vượt ~12% (`python tools/glare_probe.py --cats <id>`).
  Đính chính 2026-12-03: một chú thích `//` chèn ở vòng 2 đã nuốt code trong `src/stage3d.js` (lỗi cú pháp), game lặng lẽ rơi về bản vẽ 2D; các số đo
  sau vòng 2 và ảnh Gemini nghiệm thu vòng 2 là bản 2D. Đã sửa, đo lại bằng three.js thật rồi hỏi Gemini lần 3: không còn chói; cú đánh hơi yếu →
  bloom .42/.25/1.08, hạt sáng alpha .3, vòng / vệt chém / laser alpha thấp hơn (không làm tối chữ bên dưới), lõi sét 1.35, chớp sticker .3, nhát chém
  khoá của Samurai bớt trắng xanh. Đo bằng three.js: Samurai 5,1%, Mewing 2,1%, còn lại dưới 1%. Smoke test giờ báo lỗi nếu three.js không bật được.

### Hoạt ảnh cho mèo tự làm, 2026-12-03

Chủ dự án: "phần tạo mèo có thể chia cái dạng anm và người chơi có thể up gif hoặc các ảnh cho anm đó workflow phải tiện nhất".
- Tab mới **Hoạt ảnh** trong xưởng: 4 ô (Đứng yên, Tấn công, Bị đánh, Chiến thắng). Mỗi ô: bấm hoặc kéo thả một GIF hoặc nhiều ảnh (nhiều ảnh xếp theo tên),
  xem trước chạy ngay trong ô, thanh tốc độ, nút Thay / Xoá. Chọn GIF làm ảnh mèo ngay từ bước đầu thì khung đầu là ảnh chính và cả GIF tự thành
  Đứng yên (không phải tải lên lần hai).
- Tự xử lý (`src/anim.js`): giải mã GIF bằng code tự viết (không thư viện ngoài, có xử lý disposal và xen dòng); xoá nền tự chọn cách: ảnh đã trong suốt
  thì giữ, mép một màu thì xoá màu đó (tức thì), còn lại dùng AI tách nền sẵn có cho từng khung; một khung bao chung cho mọi khung để hình không giật;
  cao 300 px; tối đa 36 khung (nhiều hơn thì lấy cách đều và giảm tốc độ); tốc độ lấy từ GIF (2..24 khung/giây).
- Trong trận: Đứng yên lặp; ra chiêu hoặc đánh trúng chạy Tấn công một lượt; trúng đòn chạy Bị đánh; thắng thì lặp Chiến thắng, thua dừng ở khung cuối
  Bị đánh. Khung trưng bày ở Sảnh và xưởng chạy Đứng yên. Viền sticker và phụ kiện áp lên từng khung. Chỉ phần hình: luật, lực chiến, mã không đổi.
- Lưu trong IndexedDB, gắn với ảnh chính (đổi ảnh chính thì hoạt ảnh cũ không dùng nữa). **Chưa** lên tài khoản và **không** hiện online: người khác
  vẫn chỉ thấy ảnh chính đã duyệt (hoạt ảnh là hình mới, muốn hiện online thì phải đưa vào quy trình duyệt; chờ chủ dự án quyết).
- Lệnh CMDS: anim_add (files hoặc urls), anim_clear, anim_fps, anim_get. Kiểm tra: `tools/anim_test.py` (đủ 3 cách xoá nền, số khung, tốc độ, góc trong
  suốt, còn sau khi tải lại, GIF làm ảnh chính, khung trưng bày chạy, ảnh trận đấu) qua; smoke test máy tính qua. Smoke test điện thoại hết giờ chờ ở
  ba bước khác nhau trong ba lần chạy lúc máy bận (Godot + OneDrive ~60% CPU); cần chạy lại khi máy rảnh.

### Chỉ số và lực chiến cập nhật liên tục, 2026-12-03

Chủ dự án: "cái lực chiến với thanh tăng giảm máu nên được cập nhật liên tục chứ cứ load lên xuống này bạn xem lại thuật toán".
Trước: chỉ tính khi thả thanh trượt, hiện màn chờ "Đang cân lại lực chiến…", chạy settle (tới 7 lượt × 108 trận), rồi vẽ lại cả khối; tỉ lệ thắng
220 trận chạy liền trên luồng chính; mỗi lần lưu lại mã hoá ảnh mèo thành PNG. Giờ:
- Đang kéo: công thức `normalize()` (tức thì, đã bù theo bộ chiêu bằng PSET) co giãn hai chỉ số kia; thanh, số máu / sát thương / tốc độ và lực chiến
  (ước tính) đổi theo từng bước kéo, không màn chờ, không vẽ lại khối.
- Dừng tay 0,35 s hoặc thả: settle + đo bằng trận thật ở luồng nền; xong thì thanh và lực chiến trượt mượt (0,32 s) về kết quả. Kéo tiếp thì bỏ kết quả
  cũ. Mã chia sẻ chỉ đổi khi đo xong (không bao giờ hiện mã tạm). Số lực chiến hơi mờ lúc đang đo, không có màn chờ.
- Chọn chiêu: đổi ngay theo công thức, đo ở nền, không màn chờ.
- Tỉ lệ thắng đo dần (nhường máy sau mỗi trận); ảnh mèo chỉ mã hoá PNG một lần cho mỗi ảnh.
Kiểm tra `tools/live_stats_test.py` (kéo chuột thật): máy tính: 2 thanh kia đổi theo 17/25 bước, số đổi cả 25 bước, việc dài nhất 98 ms, lực chiến cuối trong
950..1050; giả lập điện thoại (CPU chậm 4 lần): việc dài nhất 222 ms. Smoke test máy tính qua; điện thoại qua mọi bước trừ giải mã tiếng (24/70) lúc máy bận.

### Tự đặt phụ kiện, đấu online bằng mèo có sẵn, 2026-12-03

Chủ dự án: "cái icon gắn với mèo thì nên cho mình tự setup vì máy tự set up không chuẩn với lại cho đấu online thì dùng cả mèo mình có sẵn".
- Phụ kiện: ba thanh trượt (ngang, dọc, cỡ, phạm vi hẹp) thay bằng khung đặt trực tiếp trên hình mèo ở tab Dáng vẻ: kéo phụ kiện để đặt, kéo góc vàng
  đổi cỡ, kéo núm tròn xoay, nút Lật / Đặt lại / Bỏ; bấm phụ kiện kia để chọn nó. Thêm góc xoay `r` và lật `f`; phạm vi dx -0,7..0,7, dy -0,6..1,
  cỡ 0,3..3 (đặt được ra ngoài viền mèo); khung ảnh mèo tự nới vừa đủ chứa phụ kiện. Cùng bộ kẹp ở game (`accClean`), `tools/serve.py` và
  `functions/api/[[path]].js`. Lệnh `adjust_acc` nhận thêm r, f, reset.
- Đấu online: mèo có sẵn đấu ngay với mèo đã duyệt của người khác, không duyệt, không gửi gì lên (lệnh `online_fight`, nút Online không bị tắt nữa).
- `tools/serve.py`: hàng chờ kết nối 5 → 256. Hàng chờ mặc định từ chối kết nối khi trang tải ~200 file cùng lúc, đó là nguyên nhân các lỗi chập chờn
  trong kiểm tra mấy ngày qua ("network error", thiếu tiếng, không tải được module three.js, link thách đấu không hiện). Sau khi sửa: smoke test máy tính
  và điện thoại qua (70/70 tiếng).
- Mới: `tools/check_syntax.py` (kiểm tra cú pháp mọi script, kể cả script trong index.html), `tools/acc_online_test.py` (kéo chuột thật để đặt, đổi cỡ,
  lật, đặt lại phụ kiện; mèo có sẵn đấu online với một mèo thử đã duyệt rồi xoá nó). Cả hai qua.

### Bù động tác còn thiếu của mèo có sẵn, 2026-12-03

Chủ dự án: "anm hay skill bạn chuyển thể từ game gốc sang nó đang chưa đủ như con cheem có rút kiếm hay gì đó vài con nó chưa đủ". Soát cả 11 con với
`../catmeme`; luật trận đã đủ, thiếu phần hình. Các dòng "khác bản gốc" cũ ở trên về rig, khăn, đầu lâu, 0,9 giây GIGACHAD không còn đúng.
- **Samurai Cheems, Giga Cheems**: `src/rigs.js` chép bộ khớp của `samurai_cheems_fx.gd` và `giga_cheems_view.gd` (số gốc), vẽ lại con mèo từ các lớp
  hình gốc mỗi khung (`assets/cats/<mèo>/rig/`, xuất bằng `rig_layers()` trong `tools/build_cat_frames.py`). Samurai: kiếm trượt khỏi bao, bao mờ đi, thụt
  lùi lấy đà, lao theo nhát chém, tra kiếm, nón rơi khi hoá lửa, vệt chém lưỡi liềm (thay dấu cào và dải trắng). Giga Cheems: rút kiếm ở hông, vung theo
  vai / khuỷu / cổ tay, xoay người, lộn nhào nhấc khỏi sàn, lưỡi kiếm cháy, vệt lửa theo đúng đường mũi kiếm. Vệt chém là tứ giác màu: three.js `GL.quads`,
  bản 2D tô bằng canvas.
- **Giga Cat**: thanh tiến hoá 4 nấc; lên GIGACHAD dừng hình đen trắng 2,4 s như bản gốc (trước là 0,9 s).
- **Ninja Cat**: khăn quàng, mắt sáng khi ám kích, đầu lâu khi phát độc, giọt mồ hôi khi hở sườn. **Evil Larry**: vòng triệu hồi, xương vung tay chân, la hét khi
  bị ném, mắt chéo khi cắm đầu.
- Còn thiếu so với gốc: Samurai không có ảo ảnh lúc lướt và tia loé trên lưỡi kiếm (quy tắc không bóng); Giga Cheems lúc biến mất vẫn hiện thanh máu;
  vệt nước nối vũng của Banana; bàn điều khiển trong phòng đĩa bay của Huh; tiếng không rõ nguồn. "Bắt Tay" của Clap mặc định tắt ở bản gốc nên không mang sang.
- Kiểm tra: `python tools/rig_test.py [mèo] [--2d]` chụp từng khoảnh khắc của chiêu vào `out/rig/`. GPU tích hợp: Pop / Clap 131 khung/giây, Samurai / Clap 107,
  Giga Cheems / Samurai 71. Chói nhất 1,2%. Smoke test qua.

### Chuyển hướng sang app Android, 2026-12-03

Chủ dự án: "dùng tài khoản viện đăng app... làm web ít lợi nhuận"; "ăn chia doanh thu nhưng tôi phải xong game". Ngừng làm tính năng riêng cho web; app dùng lại
game này và máy chủ Cloudflare. Cần văn bản của viện trước khi đăng (đồng ý đăng, game thuộc về chủ dự án, cách chia tiền).

Danh sách để xong bản đăng store:
- [x] Cài được như ứng dụng, chạy toàn màn hình, mở lại và đấu được khi mất mạng (`manifest.webmanifest`, `sw.js`, `assets/app/`). Máy thử: thêm `?sw=1`.
- [x] Báo cáo và chặn mèo của người khác (Google Play đòi với nội dung người dùng gửi): 3 người báo thì mèo rời online, quay lại hàng chờ duyệt kèm lý do.
      `tools/report_test.py`. Bảng mới `reports`: chạy `schema.sql --remote` TRƯỚC khi deploy, không thì trang duyệt lỗi.
- [x] Đóng gói app Android thử (`android/`, `python tools/build_android.py [--install] [--url ...]` → `out/catarena-debug.apk`), chạy trên BlueStacks (Android 9, WebView 129).
- [ ] Thử trên điện thoại thật; bản `.aab` ký khoá thật để nộp store.
- [ ] Bản store tắt mèo rủi ro cao (`HIDE_RISK`), đủ chơi với mèo còn lại và mèo tự làm.
- [ ] Mua xu bằng Google Play Billing; xu do máy chủ giữ (hiện sửa được trong trình duyệt).
- [ ] Điền tên người vận hành và email vào `privacy.html`; trang điều khoản.
- [ ] Các chế độ chơi của phiên song song: chốt chế độ nào vào bản đầu.

### App Android thử và giao diện mới, 2026-12-03 (chưa commit, chưa deploy)

**App** (Java thuần, WebView mở trang Cloudflare, không Gradle; đồ nghề ở `%LOCALAPPDATA%/catarena-android`). Đã thử trên BlueStacks: vào game, đấu, nút Back, chọn ảnh từ máy
→ cắt nền, bảng chia sẻ, chép mã, lưu thẻ mèo, màn báo lỗi khi không vào được trang. Chưa thử: điện thoại thật, camera, mở lại khi mất mạng (BlueStacks không tắt mạng được),
đăng nhập, đấu online trong app. `tools/app_eval.mjs` chạy JS bên trong app để kiểm tra.
- WebView 129 vẽ sai `source-in` khi tô kín canvas (mèo thành ô trắng): dùng `source-atop` thay thế.
- Samurai / Giga Cheems từ 20 lên 51-55 khung/giây: máy chậm thì `src/rigs.js` vẽ lại thưa hơn. Cắt nền: lần đầu 17,5 s (gồm tải mô hình), sau đó 6,9 s.
- Phiên song song định nghĩa `window.CatBridge` (quảng cáo, gói nạp, Firebase); app chưa có phần này. Cầu nối hiện có là `window.AndroidApp` (share, copy, save).

**Giao diện** (chủ dự án: "thiết kế lại full UI... đang tệ lắm... nhìn ref các game khác"). Học bố trí từ Capybara Go, Survivor.io, Archero 2, Brawl Stars (ảnh Google Play, chỉ xem):
cảnh vẽ phủ kín, nhân vật đứng trong cảnh, một nút chính to, icon hai cạnh, thanh dưới tối có ô nổi, thẻ mèo màu theo giá, thanh máu kèm mặt ở đỉnh màn đấu.
`src/ui.css` + `src/ui.js`, cảnh ở `assets/bg/`, sân khấu 3D nhận cảnh qua `setShow(..., {scene})`.
- Thanh dưới còn 5 mục (bỏ Đấu: nút ĐẤU ở Sảnh); khi đấu, cắt ảnh, vẽ thì ẩn. Máy tính hiện khung dọc như điện thoại thay cho bố cục ngang cũ.
- Smoke test máy tính và `--mobile`, anim, live_stats, acc_online PASS. `rig_test.py` qua phần Samurai rồi trình duyệt thử sập ở con sau.
- Tương phản (chủ dự án: "bảo gemini và bạn cùng check"): `tools/contrast_test.py` đo chữ trên ảnh thật, từ 31 chỗ yếu còn 5, cả 5 là chữ bị che hoặc màn đang tối.
  Gemini neon xhigh soát hai lượt (22 điểm, rồi 8 điểm, 7,5/10). Quy tắc ghi ở cuối `src/ui.css`: vàng đậm chỉ cho nút chính, ô đang chọn xanh nhạt, chữ nhỏ nhất 11px.
- Gara + leo giải (chủ dự án xem 7 game cùng kiểu rồi chọn: "cats đi"): `src/league.js`. Sảnh có 4 ô lắp quanh mèo (5 ô từ 2026-12-04, thêm Tay mèo); ĐẤU vào thẳng trận với đối thủ kế tiếp; 5 giải x 7 bậc,
  thua không tụt, qua giải được thưởng xu một lần (tổng 260). Chỉ mèo tự làm; mèo có sẵn đấu như cũ. Chỉ số đối thủ do `tools/fit_league.py` cân; thử bằng `tools/league_test.py`.
  Chưa làm: hình riêng cho đối thủ (đang dùng hình icon chiêu, hết hạn mức vẽ), bậc giải chưa lưu lên tài khoản.
- Tường ép (chủ dự án: "1 thêm đi xem"): từ giây 20 hai tường gai tiến vào, chạm mất 5% máu tối đa mỗi 0,5 giây (`K.sq*` trong khối SIM). Không còn trận hết giờ; 10% trận dài nhất từ 30 xuống 25 giây.
  Áp dụng cho mọi trận, kể cả mèo có sẵn: đây là điểm khác bản gốc `../catmeme` (mèo có sẵn thường xong trước giây 20 nên gần như không đổi). Đã khớp lại PW, PSET, đối thủ leo giải; mã thách đấu cũ vượt trần nhẹ thì tự hạ chỉ số.
- Không chuyển sang engine (2026-12-04): cắt nền, xưởng mèo, online đều là JS; chỉ tính lại nếu điện thoại thật bị giật.
- Hướng mới (chủ dự án 2026-12-04): 70% công sức cho hệ thống chiêu và nội tại; giữ chân bằng Kèo tự do và Hành trình (đã có). Bản thiết kế ô Nội tại (8 cái, đã qua Gemini phản biện): `docs/SKILL_SYSTEM.md`, chờ duyệt.
- App thử trên BlueStacks nhớ địa chỉ máy chủ lần trước (mở bằng icon vẫn vào bản trên máy). Đo 2026-12-04 lúc máy đang 94% CPU: trận 20-45 khung/giây; mỗi khung game chỉ tốn 1-3 ms, tường ép không làm nặng thêm.
- Tay mèo (chủ dự án 2026-12-04: "sẽ có skin tay mèo và 2 cái tay đó lâu lâu sẽ được dùng để tương tác skill"): `src/paws.js`. Mèo tự làm có hai tay rời; mèo có sẵn không có (giữ hình gốc).
  Tay diễn theo sự kiện của trận: va chạm / Cào / Liên hoàn thì quét tay, Phi tiêu / Cuộn len / Búi lông thì ném, Bẫy cá thì đặt xuống, Húc chĩa hai tay, Vồ giơ tay rồi đập đất, Gầm chụm miệng,
  Tàng hình che mắt, Khiên / Gai bắt chéo đỡ, Nhanh nhẹn né được thì vẫy trêu, Liều mạng nắm tay rung, Ngủ hồi máu khoanh tay, trúng đòn thì giật tay, thắng thì giơ tay. Chỉ là hình, không đổi kết quả trận.
  Skin: món Dáng vẻ thứ tư (`look.paw`, lệnh `set_look {paw}`): 4 kiểu lông miễn phí, 4 kiểu mua bằng xu (Găng len 40, Găng đấm bốc 60, Vuốt khủng long 90, Tay thần tài 120). Chọn ở tab Dáng vẻ, Cửa hàng và ô thứ năm của gara.
  Vẽ ở cả three.js (`pawM`, `showPaw` trong `src/stage3d.js`) và lớp 2D. Hình: `assets/paw/` (Gemini qua 9router, `tools/pack_paws.py` tách nền và tô lại vệt bóng trên găng). Hai máy chủ giữ khoá `paw` khi lưu dáng vẻ của mèo online.
  Chưa làm: tay chưa có trên thẻ mèo / ảnh nhỏ, chưa nằm trong mã chia sẻ; mèo online duyệt trước ngày này hiện tay trắng; đối thủ Hành trình và Kèo tự do dùng tay trắng.
- Nội tại đợt 1 (chủ dự án 2026-12-04: "làm đợt 1 nội tại đi nhớ chỉnh chu mọi thứ hiệu ứng sfx thì eleven lab có rồi"): ô thứ ba "Nội tại" với Mài vuốt, Bật tường, Ép góc, Lột xác.
  Luật, số đo và chỗ khác bản thiết kế: `docs/SKILL_SYSTEM.md` mục 7. Hình: `src/passive_fx.js` (vạch đếm, đường ngắm, vết nứt tường, vỏ lột; có ở cả three.js và lớp 2D), tay mèo có dáng riêng cho từng nội tại.
  Tiếng: 13 file `assets/sfx/pas_*.ogg` tạo bằng ElevenLabs (`tools/gen_sfx.py`, hồ sơ ở `assets/sfx/SOURCES_ELEVENLABS.md`). Icon: 4 hình phong cách C (`tools/pack_sheet.py`).
  Mã chia sẻ của mèo có nội tại dài thêm một ký tự (`CAT-XXX-XXXXX`); mã cũ đọc như trước; hai máy chủ nhận cả hai độ dài. Gara ở Sảnh có 6 ô. Đối thủ leo giải từ giải 2 có nội tại (`tools/fit_league.py` cân lại).
  Lực chiến: chỉ khớp thêm 4 hệ số mới (`tools/fit_passive_power.py`), các hệ số cũ giữ nguyên; `tools/fit_pset.py --new` tính mức bù cho các bộ chiêu mới. Thử: `tools/passive_test.py`, `tools/sim_digest.py` (luật cũ không đổi: 204 trận giống hệt).
  Chủ dự án xác nhận 2026-12-04: gói ElevenLabs của tài khoản có quyền dùng thương mại.
- 2026-12-04 (tối): nội tại đợt 1 qua hết bộ thử: `passive_test`, `league_test`, `sim_digest`, smoke test máy tính và `--mobile` đều PASS (smoke test giờ đếm cả 13 tiếng nội tại).
  Còn một cặp lệch hẳn trong mẫu thử: `combo+shield+whet` thắng `claw+thorns+molt` 24/24 dù cả hai cùng khoảng lực chiến. Chưa làm: ảnh chụp nội tại ở bản không WebGL, đo chói cho trận có nội tại, thử trên BlueStacks.
- 2026-12-04 (tối): slide một trang cho P-Innovation 2027 ở `docs/pinnovation/` (`slide.html` → PDF). Chủ dự án: link chơi thử trong slide "khóa mọi tính năng trừ đánh giả lập giới hạn 3-4 con mèo".
  Đã làm bản giới thiệu: `?demo=1` hoặc `python tools/cf.py deploy --demo`; chỉ còn Kèo tự do với Giga Cat, Samurai Cheems, Black Cat Clapping, Pop Cat; thử bằng `tools/demo_test.py` (PASS).
  Đã đưa lên mạng 2026-12-04 20:46 (chủ dự án cho phép): `catarena.pages.dev` là bản giới thiệu; `python tools/demo_test.py <thư mục ảnh> https://catarena.pages.dev/ --live` PASS.

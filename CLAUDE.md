# catarena-web: quy tắc dự án

Web game "tạo mèo của bạn rồi cho đấu". Tách khỏi dự án quay Shorts `../catmeme` ngày 2026-11-29 (chủ dự án: "giữ 2
project, 1 web, 1 quay short"). Hai dự án độc lập: không sửa `../catmeme` khi làm việc ở đây, và ngược lại.

## Chạy

`python tools/serve.py` trong thư mục này, rồi mở `http://127.0.0.1:8778/` (thêm `--lan` để điện thoại cùng Wi-Fi vào được).
Dùng server này thay cho `python -m http.server`: nó gửi các header để bộ cắt nền chạy nhiều luồng. Mở file bằng cách bấm đúp
sẽ không chạy được phần cắt nền. Khi đưa lên mạng, file `_headers` làm việc tương tự.

Bản Cloudflare (tài khoản, duyệt online thật): `python tools/cf.py dev` (cổng 8790) và `python tools/cf.py deploy` → https://catarena.pages.dev/.
Không chạy `wrangler pages dev/deploy` thẳng trong thư mục OneDrive này (wrangler bỏ qua file OneDrive đã đồng bộ; xem `docs/CLOUDFLARE.md`).

## Đã chốt với chủ dự án (2026-11-29)

- Game là việc kinh doanh; kênh Shorts chỉ là nơi kéo người chơi. Thứ được bán là ý tưởng của người chơi (lượt AI dựng
  ý tưởng thành mèo...), không phải hình meme. Chi tiết: `docs/game_business_proposal.md`, `docs/monetization_research.md`,
  `docs/platform_business_eval.md`.
- Mèo người chơi = ảnh chụp mèo thật của họ, tách nền ngay trong game, thành hình 2D như mèo trong video. 2026-12-01: ai không có ảnh mèo thì tự
  vẽ trong game (Atrament, `vendor/atrament/`); mèo vẽ vẫn phải duyệt mới lên online, trang duyệt gắn nhãn "Tranh vẽ". Vẫn có vài
  mèo meme nổi tiếng để chọn sẵn; chủ dự án chấp nhận rủi ro bị gỡ. Hình mèo phải thay được mà không sửa code.
- Hệ thống custom phải tiện nhất: ít thao tác nhất từ ảnh đến trận đấu.
- Mọi mèo tạo ra nằm trong một khoảng lực chiến (950 đến 1050): công thức + đo lại bằng trận thật (`settle()` trong
  `index.html`, hệ số từ `tools/fit_cat_power.py`). Đổi luật trận đấu thì chạy lại tool và dán hệ số mới, rồi `tools/fit_pset.py`, `tools/fit_league.py`.
- Trận đấu ở đây không đăng Shorts, nên không áp các quy tắc video (độ dài 25 giây, nhịp, hook). Trận chậm cũng được.
- Giao diện phải trông như game thật, cùng bộ nhận diện với video của kênh (sân xanh biển, bảng kem viền mực, nút vàng).
- 2026-11-30: "giữ nguyên tất cả mèo lẫn kĩ năng, vfx làm lại bằng three js cho đẹp thôi, nó chú trọng nhất là làm custom mèo".
  Nghĩa là: không đổi mèo, chiêu hay luật; phần hình và hiệu ứng làm bằng three.js (`src/stage3d.js`); và việc quan trọng nhất
  của game là trải nghiệm tự tạo mèo, nên công sức làm đẹp ưu tiên cho các màn tạo mèo (ảnh, ý tưởng, thẻ mèo) trước sân đấu.

- 2026-11-30: "phần AI chỉ đánh giá ý tưởng hay gì đó; 90% nên làm tốt phần custom mèo cho người chơi và thương mại hoá vài chỗ
  trong này". Nghĩa là: AI là phần phụ (chấm điểm ý tưởng), không phải thứ dựng nên con mèo; công sức dồn vào xưởng mèo (người chơi
  tự chỉnh sức mạnh, dáng vẻ, danh tính); thu tiền đặt ngay trong phần tạo mèo. Hiện có: món Dáng vẻ (viền, hào quang, phụ kiện)
  mở bằng xu, xu kiếm khi đấu, mua xu bằng tiền thật chưa nối. Món trả tiền không bao giờ đổi lực chiến.

- 2026-11-30: lấy từ Mii Fighter của Super Smash Bros đúng một điểm: "chiêu chia theo ô". Mèo người chơi tạo có hai ô (Tấn công:
  Cào, Phi tiêu, Húc, Gầm, Độc; Hộ thân: Khiên, Ngủ hồi máu, Tàng hình), mỗi ô chọn một chiêu hoặc bỏ trống. Tám chiêu và luật của
  chúng không đổi. 2026-12-01 chủ dự án: "thêm nhiều lựa chọn kĩ năng cho mèo" → thêm 9 chiêu (Tấn công: Cuộn len, Vồ, Búi lông, Bẫy cá,
  Liên hoàn; Hộ thân: Gai, Chín mạng, Nhanh nhẹn, Liều mạng). Nhóm mèo chuẩn đo lực chiến vẫn là 8 chiêu đầu (`BASE8`) để thang lực chiến
  giữ nguyên nghĩa. Mã chia sẻ kiểu mới ghi chiêu theo ô; mã cũ vẫn đọc được.
- 2026-12-01: "nên làm tab làm mèo riêng vì tab đó sẽ đầy đủ công cụ hơn". Thanh điều hướng có 6 mục: Sảnh (mèo đang chọn + nút ĐẤU),
  Làm mèo (ảnh, chụp, tự vẽ, rồi xưởng chỉnh chỉ số, chiêu, dáng vẻ, danh tính), Chọn mèo (kiểu màn chọn nhân vật: thẻ mèo, mèo của bạn, mèo có
  sẵn), Đấu, Online, Cửa hàng. 2026-12-01: "thiết kế lại... giống các game bình thường". Chủ dự án KHÔNG chọn: loại võ sĩ, mũ và trang phục tách ô, đội mèo đã lưu. Chỉ học cách làm, không chép hình hay
  giao diện của Nintendo.

- 2026-12-03: "thiết kế lại full UI... đang tệ lắm... nhìn ref các game khác". Giao diện kiểu game di động: cảnh vẽ phủ kín (`assets/bg/`), một nút chính, icon hai cạnh,
  thanh dưới 5 mục (Cửa hàng, Chọn mèo, Sảnh, Làm mèo, Online); mọi máy dùng khung dọc. Hình thức ở `src/ui.css`, bố cục ở `src/ui.js`.
- 2026-12-03: "cats đi": học cách chơi của CATS (Crash Arena Turbo Stars): Sảnh là gara lắp đồ, ĐẤU là vào trận ngay, leo giải (`src/league.js`). Đổi luật trận hay đối thủ thì chạy
  `python tools/fit_league.py` rồi `python tools/league_test.py`.
- 2026-12-04: "cái mình aim 70% phải là hệ thống custom skill lẫn nội tại phải làm thật sự hay"; giữ chân bằng chế độ mô phỏng (Kèo tự do) và vượt ải (Hành trình).
  Chiêu mới học từ game cùng thể loại và bàn với Gemini trước; bản thiết kế ở `docs/SKILL_SYSTEM.md`. Không chuyển sang engine (cắt nền là JS).
- 2026-12-04: "sẽ có skin tay mèo và 2 cái tay đó lâu lâu sẽ được dùng để tương tác skill". Mèo tự làm có hai tay rời (`src/paws.js`): là món Dáng vẻ (`look.paw`, không đổi lực chiến)
  và diễn theo chiêu (ném, quét, đỡ, đập đất...). Chỉ là hình; mèo có sẵn không có tay. Thêm chiêu mới thì thêm dáng tay cho nó.
- 2026-12-04: "làm đợt 1 nội tại đi nhớ chỉnh chu mọi thứ". Ô thứ ba "Nội tại" (Mài vuốt, Bật tường, Ép góc, Lột xác): luật trong `pasTick` / `pasSlam` / `pasContact` (khối SIM),
  hình ở `src/passive_fx.js`, bản thiết kế và số đo ở `docs/SKILL_SYSTEM.md`. Nội tại không được làm đổi trận của mèo không có nội tại: sau khi sửa luật chạy `python tools/sim_digest.py`,
  rồi `python tools/passive_test.py`. Thêm nội tại: `tools/fit_passive_power.py`, `tools/fit_pset.py --new`, `tools/fit_league.py`.
- 2026-12-04: link chơi thử ghi trong slide dự thi P-Innovation 2027 (`docs/pinnovation/`): "khóa mọi tính năng trừ đánh giả lập giới hạn 3-4 con mèo". Bản giới thiệu = chỉ màn Kèo tự do với
  Giga Cat, Samurai Cheems, Black Cat Clapping, Pop Cat (`DEMO` trong `index.html`, `ctx.demo` trong `src/sandbox.js`); thử: `?demo=1`, `python tools/demo_test.py`; đưa lên mạng: `python tools/cf.py deploy --demo`.
  Từ 2026-12-04 `catarena.pages.dev` chạy bản giới thiệu này; đưa bản đầy đủ lên link đó thì hỏi chủ dự án trước.
  Khoá ở giao diện và bộ lệnh; mã và hình của các phần khác vẫn nằm trong gói tải về. Thêm màn hay lệnh mới thì bản giới thiệu tự chặn (danh sách cho phép, không phải danh sách cấm).
- 2026-12-03: hoạt ảnh cho mèo tự làm (tab Hoạt ảnh, `src/anim.js`): 4 trạng thái, mỗi ô nhận GIF hoặc nhiều ảnh, tự tách khung / xoá nền / căn;
  "workflow phải tiện nhất". Hiện chỉ trên máy người chơi (IndexedDB), chưa lên online vì chưa qua duyệt.
- 2026-11-30: "muốn vác mèo đánh online phải duyệt". Đấu trên máy mình thì tự do và không gửi gì đi. Đấu online (đấu với mèo của
  người chơi khác, người khác thấy ảnh mình) chỉ được sau khi chủ dự án duyệt ảnh, tên và câu gáy. Đổi một trong ba thứ đó thì
  phải duyệt lại. Chỉ số, chiêu, dáng vẻ đổi tự do. Mèo có sẵn không gửi duyệt được. Ảnh chưa duyệt không ai khác xem được.
  2026-12-03: "cho đấu online thì dùng cả mèo mình có sẵn": mèo có sẵn đấu online ngay (gặp mèo đã duyệt của người khác), không cần duyệt,
  không gửi gì lên. Phụ kiện: "nên cho mình tự setup vì máy tự set up không chuẩn" → người chơi tự đặt (kéo, đổi cỡ, xoay, lật) ở tab Dáng vẻ.

- 2026-11-30: "mấy mèo cố định không được sửa, kĩ năng máu nó phải giống dự án gốc". Mèo có sẵn (Pop Cat, Black Cat Clapping, Giga
  Cat) dùng đúng máu, tốc độ, kích thước và chiêu của `../catmeme` (đọc `fighters/<mèo>.tres` và `scripts/skills/*.gd`, đổi độ dài theo
  tỷ lệ sân 900 → 360). Người chơi không chỉnh được gì ở mèo có sẵn. Thêm hay sửa mèo có sẵn thì chép số từ dự án gốc, không tự đặt.
  Các chỗ khác bản gốc phải ghi vào `docs/ROADMAP.md`. 2026-12-01: mang thêm mèo từ game Godot sang, nhưng "những cái gì anime minecraft
  nyan cat không mang sang" (Sukuna, Gojo, Yuta, Joseph, Minecraft Ocelot, Ender Dragon, Lucky Block, Nyan Cat).

## Chưa thật trong bản hiện tại

- AI chấm ý tưởng chưa có: ô "ý tưởng" trong mục Danh tính chỉ lưu lại. Tám "kiểu chọn nhanh" là quy tắc từ khoá, không phải AI.
  Khi nối AI thật cần một server nhỏ giữ key; key không được nằm trong trang.
- Mua xu bằng tiền thật chưa nối; ví xu lưu trong trình duyệt nên sửa được, chưa dùng cho tiền thật.
- Mã chia sẻ chỉ mang chỉ số và chiêu, chưa mang dáng vẻ.
- Phần duyệt và đấu online là bản thử chạy trên một máy (`tools/serve.py`, trang `/admin`, ảnh lưu ở `data/submissions/`, không đưa
  2026-12-02: đã có bản Cloudflare (Pages + Functions + D1 + R2, `docs/CLOUDFLARE.md`, `npm run dev`), cùng API; chưa đưa lên mạng (cần chủ dự án đăng nhập Cloudflare).
  2026-12-02: tài khoản (email + mật khẩu, Google, Facebook khi có khoá) và lưu mèo / xu lên tài khoản, chỉ ở bản Cloudflare; `tools/account_test.py`.
  vào git). Chưa có: máy chủ thật, đăng nhập cho người duyệt, AI lọc trước, nút báo cáo, điều khoản sử dụng và chính sách quyền
  riêng tư đầy đủ. Trận online là đấu với mèo đã lưu của người khác, mô phỏng trên máy người chơi; không phải đấu trực tiếp.
- Trận đấu là mô phỏng rút gọn trong `index.html`, không phải game Godot của `../catmeme`.
- Âm thanh: mèo có sẵn dùng file chép từ `../catmeme`. Âm thanh mới là bản ghi CC0 / mã mở có ghi nguồn, hoặc tạo bằng ElevenLabs (chủ dự án 2026-12-04: "sfx thì eleven lab có rồi";
  `tools/gen_sfx.py`, hồ sơ ở `assets/sfx/SOURCES_ELEVENLABS.md`); không tổng hợp bằng code. Chủ dự án xác nhận 2026-12-04: gói ElevenLabs của tài khoản có quyền dùng thương mại.
- Chưa thử trên điện thoại thật; giả lập cho thấy cắt nền và cân lực chiến còn chậm (số đo ở `docs/ROADMAP.md`).

## Kế hoạch

Chiến lược, thứ tự các bước, điều kiện xong và nhật ký ở `docs/ROADMAP.md`. Làm xong bước nào thì cập nhật trạng thái và
nhật ký ở đó. Trước khi báo xong: `python tools/check_syntax.py` rồi `python tools/smoke_test.py` (thêm `--mobile` để giả lập điện thoại).

## Quy tắc

- Thêm asset nào (hình, font, tiếng, model, thư viện) là ghi nguồn và giấy phép ngay cạnh file (`SOURCES.md`).
  Đồ của bên thứ ba phải được chủ dự án đồng ý trước. Chỉ dùng thứ có giấy phép cho phép thương mại.
- Mọi thao tác của người chơi là một lệnh trong `CMDS` (`window.CatCustom.run(tên, tham số)`); nút bấm và agent AI dùng
  chung bộ lệnh đó. Thêm tính năng thì thêm lệnh trước, rồi mới nối nút.
- Icon và phụ kiện vẽ bằng GPT Image theo phong cách C "mập dễ thương" (chủ dự án 2026-12-01, học đặc điểm từ Capybara Go, không chép
  hình hay giao diện của họ): mô tả ở `design/styles/capy_like.txt`, ghi chú ở `docs/ART_STYLE.md`. Tuyệt đối không vệt bóng, chấm sáng,
  quầng sáng. Vẽ: `python tools/gen_image.py <tên> "<món>" --style-file design/styles/capy_like.txt`, rồi `tools/pack_art.py`.
- Phần hình và hiệu ứng không được đổi kết quả trận đấu (luật nằm trong khối SIM).
- Hình vẽ bằng three.js nằm ở `src/stage3d.js`; canvas 2D trong `index.html` là lớp chữ (thanh máu, số, biển chữ) và là bản dự
  phòng khi máy không có WebGL (`?gl=0` để thử). Thêm hiệu ứng thì thêm ở cả hai, hoặc ghi rõ bản 2D không có.
- Hiệu ứng không được chói (chủ dự án nhắc 2026-12-01 và 12-02): sau khi thêm hay sửa hiệu ứng, chạy `python tools/glare_probe.py --cats <id>`;
  khung chói nhất không quá ~12% sân gần trắng. Màu HDR cho hạt / vòng thì dùng cộng sáng có alpha (`PADD`) và giữ sắc (`hcap`), không lõi trắng.
- Chụp ảnh kiểm tra phần hình thì mở với `?q=high` (khoá chất lượng cao; mặc định game tự hạ chất lượng khi máy chậm).
- Kiểm tra bằng Chrome không giao diện (Playwright) và xem ảnh chụp trước khi báo là xong.
- Không thêm dòng Co-Authored-By của Claude vào commit. Chỉ commit khi được yêu cầu.
- Không in hay lưu khoá API vào file.
- `data/` chứa ảnh người chơi gửi và token của trang duyệt: không commit, không chép ra ngoài, không in token vào chat hay tài liệu.
- Chi phí Cloudflare (2026-12-02, tài khoản đã gắn thẻ): R2 là chỗ duy nhất có thể trừ tiền. Thêm dịch vụ trả phí, nới giới hạn gửi ảnh, hay
  thêm thứ ghi nhiều vào R2 / D1 thì tính lại và cập nhật mục "Kiểm soát chi phí" trong `docs/CLOUDFLARE.md` trước, và báo chủ dự án.
- Danh mục viền, hào quang, phụ kiện có ở ba nơi (`index.html`, `tools/serve.py`, `functions/api/[[path]].js`); tay mèo ở `src/paws.js` và hai máy chủ đó. Thêm món thì sửa đủ các nơi.

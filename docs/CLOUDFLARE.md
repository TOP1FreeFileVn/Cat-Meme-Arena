# Đưa game lên Cloudflare

Chủ dự án 2026-12-02: "làm gì kiểu quản lý cloudflare online các thứ dần". Game là trang tĩnh trên **Cloudflare Pages**; phần duyệt
và đấu online là **Pages Functions** (`functions/`), cùng đường dẫn và câu trả lời như `tools/serve.py` (bản thử một máy), nên game
và trang duyệt không phải sửa gì.

| Phần | Ở đâu | Ghi chú |
|---|---|---|
| Trang game | `dist/` (do `python tools/build_site.py` tạo, không vào git) | chỉ chép `index.html`, `_headers`, `assets/`, `models/`, `src/`, `vendor/`; bỏ ghi chú `.md` và code `.py` |
| API `/api/*` | `functions/api/[[path]].js` | submit, status, update, online, ảnh, các lệnh duyệt |
| Trang duyệt `/admin?token=` | `functions/admin.js` (đóng gói `tools/admin.html` vào code, không để công khai) | |
| Hồ sơ mèo gửi duyệt | D1 `catarena`, bảng ở `cloudflare/schema.sql` | |
| Ảnh người chơi | R2 `catarena-photos` | ảnh chưa duyệt chỉ người có mã duyệt xem được |
| Mã duyệt | secret `ADMIN_TOKEN` | không nằm trong code; khi thử trên máy thì ở `.dev.vars` (không vào git) |

## Tài khoản (2026-12-02)

Chủ dự án: "làm đăng nhập google facebook hoặc đn kiểu bình thường xây cơ sở dữ liệu local trước".

- Đăng nhập bằng email + mật khẩu (băm PBKDF2-SHA256 100 000 vòng, muối riêng), Google, Facebook: `functions/api/auth/[[path]].js`.
- Phiên đăng nhập: cookie `sid` HttpOnly, SameSite=Lax, 30 ngày (Secure khi chạy https); cơ sở dữ liệu chỉ giữ sha256 của cookie.
  POST từ trang khác bị chặn (kiểm tra Origin). Đăng nhập / đăng ký tối đa 30 lần mỗi giờ mỗi địa chỉ.
- Bản lưu trên tài khoản (`functions/api/save.js`, bảng `saves`) = đúng hai khoá localStorage của game: `catcustom` (mèo, ảnh, chỉ số,
  chiêu, dáng vẻ) và `catwallet` (xu, đồ đã mua). Vừa đăng nhập: tài khoản có bản lưu thì lấy về, chưa có thì đẩy bản trên máy lên; sau
  đó mỗi lần game lưu thì 3 giây sau đẩy lên. Xu vẫn do trình duyệt gửi lên nên vẫn sửa được: chưa dùng được cho tiền thật.
- Xoá tài khoản (nút trong hộp Tài khoản) xoá người dùng, phiên, liên kết Google / Facebook và bản lưu.
- Bảng: `users`, `identities`, `sessions`, `saves` trong `cloudflare/schema.sql`.
- Bản `tools/serve.py` không có tài khoản: `/api/auth/me` trả `{"off": true}` và game ẩn nút.
- Kiểm tra: `python tools/account_test.py` (đăng ký, lưu, máy thứ hai đăng nhập nhận lại đúng xu, sai mật khẩu, đăng xuất, xoá).

### Bật Google / Facebook (cần chủ dự án tạo ứng dụng)

Nút Google / Facebook chỉ hiện khi có khoá. Địa chỉ quay về (redirect URI) là `<địa chỉ trang>/api/auth/google/callback` và
`<địa chỉ trang>/api/auth/facebook/callback` (khi thử trên máy: `http://127.0.0.1:8790/...`).

- Google: Google Cloud Console → APIs & Services → Credentials → OAuth client ID (Web application), thêm redirect URI ở trên.
  Màn "OAuth consent screen" cần tên app, email hỗ trợ, link chính sách quyền riêng tư khi đưa cho người ngoài dùng.
- Facebook: developers.facebook.com → tạo app (loại Consumer) → Facebook Login → thêm redirect URI. App cần chính sách quyền riêng tư và
  hướng dẫn xoá dữ liệu trước khi bật chế độ Live.
- Khoá đặt làm secret, không bao giờ để trong code: khi thử trên máy thì thêm vào `.dev.vars` (`GOOGLE_CLIENT_ID=`, `GOOGLE_CLIENT_SECRET=`,
  `FACEBOOK_APP_ID=`, `FACEBOOK_APP_SECRET=`); trên mạng thì `npx wrangler pages secret put GOOGLE_CLIENT_SECRET --project-name catarena`, ...

## Chính sách quyền riêng tư (2026-12-02)

`privacy.html` (đường dẫn `/privacy.html`, có mục `#xoa-du-lieu` dùng làm link "hướng dẫn xoá dữ liệu" cho Facebook). Link từ hộp Đăng nhập, hộp
Tài khoản và ô đồng ý khi gửi duyệt. Viết theo đúng những gì code làm; đổi cách thu thập / lưu dữ liệu thì sửa trang này cùng lúc.
Trước khi đưa lên mạng phải điền hai chỗ `[ĐIỀN ...]` (tên người vận hành, email liên hệ), và nên nhờ người hiểu luật xem lại
(Nghị định 13/2023/NĐ-CP). Đây là link điền vào màn "OAuth consent screen" của Google và mục Privacy Policy URL của Facebook.

## Đang chạy trên mạng (2026-12-02)

- Game: **https://catarena.pages.dev/** · chính sách: https://catarena.pages.dev/privacy · trang duyệt: https://catarena.pages.dev/admin
- Trang duyệt (chủ dự án 2026-12-02 chọn "tài khoản game"): chỉ mở cho tài khoản game có mã người dùng nằm trong secret `ADMIN_USERS`
  (danh sách id, ngăn bằng dấu phẩy). Dùng id chứ không dùng email vì email chưa được xác minh: người khác có thể đăng ký trước bằng email của chủ dự án.
  Mã trong link (`?token=`) không còn được nhận. Script (smoke test) vẫn gửi secret `ADMIN_TOKEN` qua header `X-Admin-Token`; bản sao của nó ở
  `data/cloudflare_admin_token.txt` (không vào git, không chép ra ngoài). Thêm người duyệt: họ tạo tài khoản, tra id
  (`npx.cmd wrangler d1 execute catarena --remote --command "SELECT id FROM users WHERE email='...'"`), đặt lại `ADMIN_USERS`, deploy lại.
  Khi thử trên máy, `ADMIN_USERS` nằm trong `.dev.vars`.
- Tài khoản Cloudflare của chủ dự án; D1 `catarena` (vùng APAC), R2 `catarena-photos`, project Pages `catarena`, secret `ADMIN_TOKEN`.
- 2026-12-02: smoke test (kể cả 12 bước duyệt online) và `tools/account_test.py` qua trên bản thật; dữ liệu thử tự xoá, cơ sở dữ liệu còn 0 dòng.

## Thử trên máy và đưa lên

```
npm install                                                                   # lần đầu: cài wrangler
npx.cmd wrangler d1 execute catarena --local --file cloudflare/schema.sql     # lần đầu và mỗi khi schema.sql có bảng mới (--remote cho bản thật)
python tools/cf.py dev                                                        # chạy thử ở http://127.0.0.1:8790/
python tools/cf.py deploy                                                     # đưa lên catarena.pages.dev
```

**Dùng `tools/cf.py`, không chạy `wrangler pages dev / deploy` thẳng trong thư mục này.** Thư mục dự án nằm trong OneDrive; OneDrive biến file đã
đồng bộ thành "file trên mây" (reparse point), Node coi chúng là đường tắt và wrangler lặng lẽ bỏ qua: lần deploy đầu mất `functions/admin.js` và
`functions/api/[[path]].js` (trang /admin và /api/online trả về trang game). `tools/cf.py` chép mọi thứ wrangler cần sang
`%LOCALAPPDATA%/catarena-stage` rồi chạy từ đó; dữ liệu D1 / R2 local vẫn ở `.wrangler/state` của dự án.
Trong PowerShell gõ `npx.cmd` thay cho `npx` (máy chặn chạy script .ps1).

Smoke test với bản Cloudflare: đặt `CATARENA_BASE` (`http://127.0.0.1:8790/` hoặc `https://catarena.pages.dev/`) và `CATARENA_ADMIN_TOKEN`
(`.dev.vars` khi thử trên máy, `data/cloudflare_admin_token.txt` với bản thật). Cloudflare chặn User-Agent mặc định của Python, nên smoke test gửi
User-Agent riêng.

## Đưa lên mạng lần đầu (đã làm 2026-12-02)

1. `npx wrangler login`: chủ dự án đăng nhập tài khoản Cloudflare trong trình duyệt.
2. Bật R2 trong trang Cloudflare (gói miễn phí 10 GB, Cloudflare có thể đòi thẻ dù không trừ tiền).
3. `npx wrangler d1 create catarena` rồi dán `database_id` vào `wrangler.toml`.
4. `npx wrangler r2 bucket create catarena-photos`
5. `npx wrangler d1 execute catarena --remote --file cloudflare/schema.sql`
6. `npx wrangler pages project create catarena --production-branch main`
7. `npx wrangler pages secret put ADMIN_TOKEN --project-name catarena` (gõ một mã dài ngẫu nhiên, giữ riêng)
8. `python tools/cf.py deploy` → `https://catarena.pages.dev`.

Các lần sau chỉ cần `python tools/cf.py deploy`.

## Kiểm soát chi phí (2026-12-02)

Chủ dự án đã gắn thẻ Visa vào tài khoản Cloudflare để bật R2, và dặn: "ghi vào md kiểm soát cái đó nha". Mục này phải giữ đúng với
cấu hình thật; thêm dịch vụ Cloudflare nào thì ghi vào bảng dưới, và kiểm tra nó có tính tiền khi vượt mức hay không.

| Dịch vụ | Gói | Mức miễn phí | Vượt mức thì |
|---|---|---|---|
| Pages (trang game) | Free | 500 lần deploy / tháng, băng thông không giới hạn | không deploy được thêm, không tính tiền |
| Pages Functions (API) | Workers Free | 100 000 yêu cầu / ngày | yêu cầu bị từ chối tới hôm sau, không tính tiền |
| D1 (`catarena`) | Free | 5 GB, 5 triệu dòng đọc / ngày, 100 000 dòng ghi / ngày | bị từ chối, không tính tiền |
| **R2 (`catarena-photos`)** | **Trả theo dùng** | 10 GB lưu, 1 triệu lượt ghi, 10 triệu lượt đọc / tháng; tải về miễn phí | **TÍNH TIỀN vào thẻ** (khoảng 0,015 USD mỗi GB lưu thêm mỗi tháng) |

R2 là chỗ duy nhất có thể trừ tiền. Lúc gắn thẻ, ngân hàng có thể giữ tạm khoảng 1 USD để kiểm tra rồi hoàn lại.

Code đang chặn việc đốt dung lượng R2 (`functions/api/[[path]].js`): mỗi địa chỉ gửi tối đa 6 ảnh mỗi giờ, mỗi ảnh tối đa 450 KB,
hàng chờ duyệt tối đa 500 con. Dù bị phá, dung lượng vẫn ở mức vài trăm MB. **Không nới các giới hạn này mà không tính lại chi phí.**
Mèo bị từ chối vẫn giữ ảnh tới khi người duyệt bấm xoá: nên xoá định kỳ trong trang `/admin`.

Việc chủ dự án làm:
- [ ] Bật thông báo phí: dash.cloudflare.com → Manage account → Billing → Notifications (có phí là nhận email).
- [ ] Mỗi tháng xem R2 → Overview (dung lượng, số lượt ghi / đọc) và Billing (hoá đơn phải là 0 USD).
- [ ] Muốn chắc tuyệt đối: thay bằng thẻ ảo hoặc thẻ hạn mức thấp.
- [ ] Cẩn thận email giả Cloudflare đòi nhập lại thẻ; chỉ thao tác trong dash.cloudflare.com.

Muốn dừng hẳn mọi khả năng tính tiền: xoá các ảnh trong bucket rồi xoá bucket `catarena-photos` (game vẫn chạy, chỉ phần gửi duyệt hỏng),
hoặc gỡ thẻ trong Billing.

## Chưa có (trước khi mời người lạ gửi ảnh)

- Điều khoản sử dụng và chính sách quyền riêng tư (người chơi gửi ảnh lên máy chủ).
- Đăng nhập thật cho người duyệt (bây giờ là một mã trong đường link; có thể thay bằng Cloudflare Access miễn phí).
- Nút báo cáo, AI lọc ảnh trước.
- Tên miền riêng (tuỳ chọn).

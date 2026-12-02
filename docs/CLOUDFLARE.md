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

## Thử trên máy

```
npm install                      # lần đầu: cài wrangler
npx wrangler d1 execute catarena --local --file cloudflare/schema.sql     # lần đầu, và mỗi khi schema.sql có bảng mới
npm run dev                      # dựng dist/ rồi chạy ở http://127.0.0.1:8790/
```

Smoke test với bản này: đặt `CATARENA_BASE=http://127.0.0.1:8790/` và `CATARENA_ADMIN_TOKEN` (lấy trong `.dev.vars`).
2026-12-02: `python tools/smoke_test.py` qua hết với bản Cloudflare chạy trên máy, kể cả 12 bước của phần duyệt online.

## Đưa lên mạng lần đầu (cần chủ dự án)

1. `npx wrangler login`: chủ dự án đăng nhập tài khoản Cloudflare trong trình duyệt.
2. Bật R2 trong trang Cloudflare (gói miễn phí 10 GB, Cloudflare có thể đòi thẻ dù không trừ tiền).
3. `npx wrangler d1 create catarena` rồi dán `database_id` vào `wrangler.toml`.
4. `npx wrangler r2 bucket create catarena-photos`
5. `npx wrangler d1 execute catarena --remote --file cloudflare/schema.sql`
6. `npx wrangler pages project create catarena --production-branch main`
7. `npx wrangler pages secret put ADMIN_TOKEN --project-name catarena` (gõ một mã dài ngẫu nhiên, giữ riêng)
8. `npm run deploy` → địa chỉ `https://catarena.pages.dev` (tên có thể khác nếu đã có người dùng).

Các lần sau chỉ cần `npm run deploy`.

## Chưa có (trước khi mời người lạ gửi ảnh)

- Điều khoản sử dụng và chính sách quyền riêng tư (người chơi gửi ảnh lên máy chủ).
- Đăng nhập thật cho người duyệt (bây giờ là một mã trong đường link; có thể thay bằng Cloudflare Access miễn phí).
- Nút báo cáo, AI lọc ảnh trước.
- Tên miền riêng (tuỳ chọn).

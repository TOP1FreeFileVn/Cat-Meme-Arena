# Kinh tế Game & Lộ trình Mở khoá (`catarena-web`)

Lập ngày: 2026-12-03  
Tham chiếu thực chiến: **`Ball VS Ball [Fusion Mode]`** (Roblox, ATYS 3 — >220M visits, 5K–20K CCU), **PvZ Fusion**, và dữ liệu kênh **`@CatMemeArena`** (8,58M views).

---

## 1. Mục tiêu thiết kế kinh tế

1. **Tạo động lực quay lại nhiều ngày (D1 / D7):** Người chơi mới không có sẵn hết mọi thứ trong 5 phút đầu; cần cày theo nhịp ngày để mở dần 8 mèo ngôi sao của kênh, 9 kỹ năng nâng cao, ô lưu mèo và dáng vẻ.
2. **Không Pay-to-Win:** Mọi mèo custom dù dùng chiêu miễn phí hay chiêu mở khoá đều tự cân về khoảng **LC 950–1050** (`settle()`). Mua kỹ năng là mua **chiều rộng lối chơi**, không mua sức mạnh vượt trần.
3. **Sạch pháp lý thương mại:** Không bán trực tiếp mèo meme bằng tiền thật; mèo có sẵn chỉ mở bằng **Xu cày trong game** (hoặc hạ Boss trong `Cat Odyssey`). Tiền thật / gói VIP chỉ bán **tiện ích & đồ tự làm** (x2 Xu, nâng trần ngày, ô lưu mèo, Hiệu ứng Nổ K.O., lượt AI chấm mèo, dáng vẻ tự vẽ).
4. **Kéo traffic trực tiếp từ YouTube Shorts:** Hệ thống **Gift Code** (học từ `Ball VS Ball`) để chủ kênh thả mã thưởng Xu ở cuối Short / tab Community.

---

## 2. Nguồn thu Xu & Nhịp chơi mỗi ngày (Kiểm soát tiến trình)

Mục tiêu nhịp chơi hợp lý cho người chơi miễn phí: **15–20 phút / ngày**, kiếm tối đa khoảng **`125 – 145 xu / ngày`** (đủ thấy tiến bộ mỗi ngày nhưng không thể "cày nát game" trong 1 tối).

| Cơ chế kiểm soát | Giới hạn / ngày | Phần thưởng / Chi phí | Tác dụng giữ chân (D1 / D7) |
|---|---|---|---|
| **Xu khởi đầu** | 1 lần duy nhất | `100 xu` | Đủ thử mua 1–2 món nhỏ hoặc 1 chiêu nâng cao |
| **Đấu thường** | **Trần `80 xu / ngày`** | Thắng `+12 xu`, Thua `+5 xu` | Chơi ~7–10 trận là chạm trần xu ngày (đánh tiếp vẫn vui) |
| **Vé Hành Trình (`Cat Odyssey`)** | **`3 Vé / ngày`** *(hồi lúc 00:00)* | Thưởng mốc lớn **chỉ nhận 1 lần đầu** (`10 → 120 xu`); đánh lại ải cũ `+5 xu` trong trần ngày | Chống spam cày phá đảo trong 1 tiếng; mỗi Run 5–8 phút → 3 vé vừa đẹp ~20 phút/ngày |
| **Điểm danh chuỗi 7 ngày** | **1 lần / ngày** | Ngày 1→7: `+15 / +20 / +25 / +30 / +35 / +40 / +80 xu` | Lý do mở game mỗi ngày để không đứt chuỗi |
| **3 Nhiệm vụ ngày** | **Reset mỗi ngày** (`+30 xu`) | Đấu 2 trận (`+10`), Vượt 2 ải Odyssey (`+10`), Thử Sandbox / chỉnh build (`+10`) | Dẫn người chơi đi qua đủ 3 trụ cột game trong 10–15 phút |
| **Tạo mèo mới (Remake)** | **1 lượt miễn phí / ngày** *(mèo đầu tiên free)* | Làm thêm trong cùng ngày tốn **`40 xu/lượt`** | Ngăn spam cắt/gửi ảnh, tạo thêm bể tiêu xu sạch |
| **Gift Code từ kênh Shorts** | **1 lần / mã** | `40 – 100 xu / mã` | Kéo trực tiếp người xem từ `@CatMemeArena` vào web |

### Lộ trình cảm nhận của người chơi theo ngày (Pacing Curve)
- **Ngày 1 (~15–20 phút):** Nhận điểm danh (`+15`) + cày đấu & nhiệm vụ (`+80–110`) + 3 Vé Odyssey → mở được **1–2 chiêu nâng cao** hoặc **Ninja Cat (`120 xu`)**, thấy rõ mục tiêu **Samurai Cheems (`350 xu` / giảm còn `200 xu` khi hạ ải 4)**.
- **Ngày 2–3 (~15 phút/ngày):** Giữ chuỗi điểm danh + hạ Mini-Boss Samurai Cheems → **mở được `Samurai Cheems`** (điểm chạm giữ chân D3).
- **Tuần 1 (Ngày 4–7):** Mở thêm 2–3 mèo kênh + chiêu hot (`Bẫy cá`, `Chín mạng`) + nhận mốc **Ngày 7 (`+80 xu`)**.
- **Tuần 2–4:** Cày mở dàn Huyền thoại (`Banana`, `Huh`, `Giga Cheems` — hoặc phá đảo 10 ải mở thẳng `Giga Cheems`), tích xu mua Dáng vẻ & Hiệu ứng K.O.

> **Bảo mật tiến trình (bắt buộc trước khi bật thanh toán thật):** Hiện bộ đếm ngày (`dailyEarned`, `odyTickets`, `checkin`, `quests`) lưu ở `localStorage` để thử nghiệm nhanh; trước khi mở mua xu bằng tiền thật, chuyển kiểm tra ngày & cấp thưởng lên Cloudflare Worker/D1 theo đồng hồ server (không tin giờ máy người chơi).

---

## 3. Bể tiêu Xu (~6.000+ xu nội dung)

### 3.1. Mở khoá 11 mèo có sẵn từ kênh
- **Mở sẵn miễn phí (3 con khởi đầu):** `Pop Cat` (`pop`), `Black Cat Clapping` (`clap`), `Giga Cat` (`giga`).
- **8 mèo ngôi sao khoá sẵn** (vẫn có thể gặp làm **đối thủ** để người chơi thấy chiêu mà muốn mở; **hạ Boss đó trong `Cat Odyssey` được giảm ~40% giá Xu**):

| Mèo (`id`) | Giá chuẩn | Giá sau khi hạ trong Odyssey | Ghi chú |
|---|---:|---:|---|
| Ninja Cat (`ninja`) | `120 xu` | `70 xu` | Mục tiêu mở khoá ngày 1–2 |
| OIIA Cat (`oiia`) | `180 xu` | `100 xu` | |
| Mewing Cat (`mew`) | `260 xu` | `150 xu` | |
| **Samurai Cheems (`sam`)** | `350 xu` | `200 xu` | Ngôi sao 6,4M view của kênh — mồi kéo D1–D3 |
| Evil Larry (`larry`) | `450 xu` | `260 xu` | |
| Banana Cat (`ban`) | `550 xu` | `320 xu` | |
| Huh Cat (`huh`) | `700 xu` | `400 xu` | |
| **Giga Cheems (`gch`)** | `900 xu` | `500 xu` *(miễn phí nếu phá đảo 10 ải)* | Đích đến cuối cùng |

### 3.2. Mở khoá 17 Kỹ năng Custom (mở 1 lần dùng mãi)
- **8 chiêu gốc miễn phí (`BASE8`):** `claw`, `dart`, `dash`, `roar`, `poison`, `shield`, `nap`, `ghost`.
- **9 chiêu nâng cao (mở bằng Xu ngay trong Xưởng mèo):**

| Chiêu (`id`) | Ô | Giá mở khoá |
|---|---|---:|
| Cuộn len (`yarn`) | Tấn công | `80 xu` |
| Búi lông (`hairball`) | Tấn công | `80 xu` |
| Vồ (`pounce`) | Tấn công | `100 xu` |
| Gai (`thorns`) | Hộ thân | `100 xu` |
| Liều mạng (`rage`) | Hộ thân | `120 xu` |
| Bẫy cá (`mine`) | Tấn công | `150 xu` |
| Liên hoàn (`combo`) | Tấn công | `150 xu` |
| Nhanh nhẹn (`dodge`) | Hộ thân | `160 xu` |
| Chín mạng (`lives`) | Hộ thân | `200 xu` |

> Lưu ý triển khai: trên bản public (`*.pages.dev` / tên miền thật) bật khoá 9 chiêu nâng cao mặc định; chạy local `127.0.0.1` mặc định tắt khoá chiêu (bật thử bằng `?econ=strict`) để không làm gãy `tools/smoke_test.py` của phiên song song.

### 3.3. Tạo mèo mới & Ô lưu mèo
- **Mèo tự tạo đầu tiên:** Miễn phí `0 xu`.
- **Làm lại mèo mới (đổi ảnh / vẽ lại):** Miễn phí **1 lượt / ngày**; làm thêm trong cùng ngày tốn **`40 xu / lượt`**.
- **Mở thêm Ô lưu mèo** *(giai đoạn sau, khi có kho nhiều mèo)*: Ô 1 miễn phí · Ô 2 (`150 xu`) · Ô 3 (`300 xu`) · Ô 4 (`500 xu`).

### 3.4. Cửa hàng Dáng vẻ & Hiệu ứng Nổ K.O.
- Viền sticker (`60–150 xu`), Hào quang (`40–120 xu`), Phụ kiện (`50–150 xu`).
- **Hiệu ứng Nổ K.O. (`K.O. Explosions`)** *(sắp thêm ở `stage3d.js`)*: `150 – 400 xu`.

---

## 4. Điểm thu tiền thật (khi triển khai thanh toán / Mobile)

1. **Gói Khởi Đầu (`Starter Pack` — \$0,99–\$1,99):** `250 xu` + 1 Hiệu ứng K.O. độc quyền (học từ gói 49 Robux của `Ball VS Ball` để phá rào cản mua lần đầu).
2. **Gói VIP / Supporter (\$3,99–\$4,99):** **x2 Xu kiếm được**, nâng trần ngày từ `80 → 200 xu/ngày`, tặng Ô lưu mèo 2 + khung tên VIP trên BXH + tắt quảng cáo.
3. **Cứu Chuỗi / Hồi Tim (`Keep Streak` / `+1 Heart`):** xem 1 **Rewarded Ad** (Mobile/mạng game Web) hoặc dùng Xu khi thua sát nút ở Odyssey / Arena Streak.
4. **Đổi thẻ / Tăng trần xu ngày (`+40 xu`):** tự nguyện xem 1 **Rewarded Ad** (tối đa 2 lần/ngày).

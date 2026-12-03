# GDD Benchmark & Bóc Tách Cơ Chế: Dòng Game Weapon Ball / Physics Auto-Battler

> Tài liệu đối chiếu từ nguồn công khai (Google Play, App Store, Roblox, Wiki cơ chế Earclacks, review người chơi) dùng để viết **GDD (Game Design Document)**, thiết kế cân bằng, và tối ưu **CPI / Retention / LTV** cho bản phát hành **Cat Meme Arena** (Web + Android Google Play).

---

## 1. Giải phẫu nền tảng Physics & Scaling Math (Gốc *Earclacks* — DNA của mọi game Weapon Ball)

Hầu hết game Weapon Ball trên Google Play đều chuyển thể từ bộ quy tắc vật lý 2D & công thức tăng sức mạnh theo số đòn trúng (**Per-Hit Scaling**) của *Earclacks*:

### 1.1. Năm trụ cột vật lý tạo độ "cuốn mắt" (Hypnotic Physics)
1. **Chuyển động & Trọng lực:** Đấu sĩ chạy theo động lượng 2D + lực cản tuyến tính nhẹ (damping) để không tăng tốc vô hạn, hoặc bật tường giữ động năng cao.
2. **Va chạm đàn hồi (Restitution):** Vận tốc sau bật tường/va chạm tuân theo hệ số đàn hồi $e$:
   $$\mathbf{v}_f = \mathbf{v}_i - (1 + e)(\mathbf{v}_i \cdot \mathbf{n})\mathbf{n}$$
   Hệ số $e$ cao (như Lời nguyền **Siêu Nảy** trong Cat Meme Arena) tạo các pha bật tường hỗn loạn, dễ quay clip.
3. **Vận tốc góc vũ khí ($\omega$):** Vũ khí quay độc lập quanh tâm bóng; một số vũ khí (như *Hammer*) gắn trực tiếp sát thương vào vận tốc quay hiện tại.
4. **Clash & Parry (Đỡ đòn vũ khí):** Khi **vũ khí chạm vũ khí**, sát thương bị triệt tiêu và **chiều quay bị đảo ngược**. Ngoại lệ tạo chiều sâu khắc chế: *Hammer* miễn nhiễm parry (chỉ đảo chiều địch), *Shield* phản đòn/đạn.
5. **Hitstop (Khựng khung hình 2–5 frames):** Đóng băng mô phỏng vài chục mili-giây khi trúng đòn chí mạng hoặc đụng vũ khí để tạo cảm giác "nặng tay" dù game hoàn toàn tự đánh (Cat Meme Arena đã có `V.freeze` + `V.trauma` + `V.white` rất tốt ở bước này).

### 1.2. Bảng 12 mẫu Scaling gốc (*Earclacks*) & đối chiếu với dàn mèo **Cat Meme Arena**

| Mẫu Weapon Ball gốc | Chỉ số gốc & Cơ chế Scaling mỗi lần đánh trúng | Dạng **Super** (nâng cấp đỉnh) | Đã có / Tương đương trong **Cat Meme Arena** |
|---|---|---|---|
| **Sword** | 100 HP · **+1 DMG / hit** (lưỡi đỏ dần theo sát thương) | Quay nhanh **×2** (2 vòng/s) | **Samurai Cheems** (3 tầng kiếm + hoá Hoả dưới 400 HP) — sâu hơn vì có làn báo trước & kỹ năng né |
| **Spear** | 100 HP · **+0,5 độ dài & +0,5 DMG / hit** | Gắn tâm đánh 2 đầu, quay **×1,5** | Chưa có mẫu tăng tầm liên tục — có thể biến thành thẻ Buff đột biến |
| **Dagger** | 100 HP · **+tốc độ quay / hit** (không tăng DMG nền) | Kích thước **×5** | Chiêu **Liên Hoàn (`combo`)** + thẻ `combo_over` (nổ 220% mỗi 2 đòn) |
| **Bow** | 100 HP · **+1 mũi tên / hit** (bắn theo loạt) | Bắn 2 tia góc mở, **+2 tên / hit** | Chiêu **Phi Tiêu (`dart`)** + đột biến **Mưa Phi Tiêu (`dart_fan`)** bắn quạt 3 tia |
| **Scythe** | 100 HP · **+1 tầng Độc / hit** (rút 1 HP / 2,5s) | Thêm lưỡi hái đối diện (2 lưỡi) | **Ninja Cat** + chiêu **Độc (`poison`)** + đột biến **Kịch Độc (`toxic_stack` ×3 tầng + chậm)** |
| **Wrench** | DMG cố định 1 · **+1 trụ súng bất tử tại điểm đánh / hit** | Nhiều trụ hơn / bắn nhanh hơn | **OIIA Cat** (tối đa 4 bản sao cố định trên sân, cùng xoay & kích Lây Xoay) — kịch tính hơn Wrench! |
| **Shuriken** | Đạn xuyên + **+0,2 nảy tường / hit** (+1 nảy mỗi 5 hit) | Nảy & tốc độ cao hơn | Chiêu **Cuộn Len (`yarn`)** + đột biến **Len Nảy Điên (`yarn_bounce`: 6 nảy, +20%/nảy)** |
| **Staff** | Cầu lửa AoE · **+DMG & +bán kính nổ / hit** | Nổ lớn hơn | **Pop Cat** (thổi bóng không giới hạn, càng bơm nổ càng to & đau — kèm rủi ro vỡ ngay mặt!) |
| **Flask** | Ném lọ tạo vũng · **DPS vũng tăng dần khi địch đứng trong** | Vũng rộng hơn | **Banana Cat** (để lại vũng nước mắt làm chậm 30% + rút máu + tích Nỗi Buồn bắn **BAWLING**) |
| **Hammer** | **+1 max tốc quay & +1 DMG / hit**, **miễn nhiễm Parry** | Tốc độ quay cực đại | **Giga Cat** (ăn đòn tiến hóa 4 cấp, to dần, Lv4 **GIGACHAD** DMG ×5, hất văng ×10) |
| **Shield** | Phản đạn & phóng to vùng che chắn | Phản mạnh hơn | Chiêu **Khiên (`shield`)** + **Phản Đòn (`thorns`)** + thẻ **Khiên Mở Màn** |
| **Unarmed** | Thuần tốc độ & va chạm cơ thể | — | **Black Cat Clapping** (gồng VỖ 420 sát thương + vỗ mỉa kích **💢** + **ENCORE**) |

> **Kết luận quan trọng cho GDD:** Game Weapon Ball gốc thắng nhờ **1 quy tắc tăng tiến cực dễ hiểu bằng mắt** (nhìn là thấy kiếm dài ra / bóng to ra / đạn dày lên). **Cat Meme Arena** không chỉ có đủ các dạng scaling đó mà còn nâng lên 1 bậc nhờ **kịch bản meme có cao trào & phản đòn (counterplay)** — ví dụ Pop Cat bị đánh lúc đang thổi sẽ vỡ bóng vào mặt, Clap Cat vỗ hụt sẽ tự choáng, Mewing Cat tích AURA nhưng bị đánh mất 1.000 AURA.

---

## 2. Giải phẫu chi tiết 5 đối thủ trực tiếp

### 2.1. **Weapon Ball Battles** — *SayGames Ltd* (Google Play / App Store · **>1M+ lượt tải**)
- **Mô hình:** Hybrid-casual Idle Strategy + Physics Auto-Battler.
- **Core Loop:**
  1. **Trước trận:** Xếp đội hình / ghép (merge) các bóng vũ khí mang vào sân.
  2. **Trong trận:** Thả bóng nảy tự động qua nhiều đợt quái (**Wave**) đến **Boss cuối ải**.
  3. **Giữa trận (Roguelike Draft):** Tạm dừng trận cho **chọn 1 trong 3 thẻ Booster ngẫu nhiên** (tăng DMG, tốc đánh, hồi máu, chí mạng).
  4. **Ngoài trận (Meta):** Dùng vàng nâng cấp chỉ số cố định (ATK / Attack Speed / HP) và mở khóa bóng vũ khí mới.
- **Monetization:**
  - **Interstitial Ads:** Bật dày giữa các màn/lần thử.
  - **Rewarded Ads:** ×2 vàng cuối màn, hồi sinh khi thua Boss, lấy thêm booster.
  - **IAP:** Các gói từ **\$1.99 – \$4.99** (Starter Pack / gói vàng nhỏ) lên tới **\$9.99 – \$19.99+** (gói tiến độ / gỡ quảng cáo).
- **Điểm yếu bị người chơi phàn nàn nhiều nhất (Review 1–2★):**
  - **"Ad Hell":** Quảng cáo ép buộc xuất hiện quá dày làm gãy mạch xem bóng va chạm vốn đang gây nghiện → tụt đánh giá sao & rớt D1/D7.
  - **Spike độ khó:** Một số ải Boss tăng máu đột ngột nhằm ép người chơi xem quảng cáo/nạp tiền.

---

### 2.2. **Weapon Ball League** — *(Google Play)*
- **Mô hình:** Class-based Collector + Asynchronous PvP League.
- **Core Loop:**
  - Chọn **1 trong 7 Hệ (Class):** Warrior, Vampire, Tank, Rogue, Mage, Archer, Fighter — mỗi hệ gắn nhóm vũ khí riêng.
  - Sưu tầm **37+ vũ khí** (từ kiếm sắt cơ bản đến lưỡi hái hút hồn) qua **Gacha / Spin**.
  - Leo giải đấu **Rookie → Pro → Master** tích điểm **LP** đua BXH toàn cầu.
  - Có **Friend Code** nhập mã bạn bè vào đấu 1v1 thử build.
- **Monetization:** Vòng quay Gacha/Spin vũ khí + Rewarded Ads nhận lượt quay + IAP.
- **Điểm yếu:** Meta thiên về lực chiến từ vũ khí hiếm (cảm giác *pay-to-win*); thiếu trải nghiệm chọn Buff biến hóa trong từng chuyến đi.

---

### 2.3. **Weapon Ball Fight: Simulator** — *(Google Play)*
- **Mô hình:** Sandbox + Prediction Betting + Content-Creation Simulator.
- **Core Loop:**
  - **16 vũ khí tăng sức mạnh theo từng hit** (dao găm, rìu, búa, lưỡi hái, nỏ, bom, khiên…).
  - **Sandbox tùy biến sâu:** 1v1, đấu đội tới **4v4**, hoặc **Battle Royale 8 bóng**; chỉnh tự do máu, tốc độ, kích thước, màu sắc, tên.
  - **Dự đoán thắng thua (Prediction / Betting):** Xem chỉ số & tỷ lệ thắng, đoán đúng bên thắng để giữ chuỗi điểm (Streak) mở khóa nội dung mới.
  - **Tournament 8 nhánh** + **Daily Fight** mỗi ngày.
  - Tối ưu **quay clip ngắn** chia sẻ TikTok / YouTube Shorts / Reels.
- **Monetization:** Rất nhẹ tay (ưu tiên sandbox miễn phí + Rewarded Ads nhẹ để giữ rating cao và kéo lan truyền clip).
- **Điểm yếu:** **Meta progression mỏng** — người chơi thử vài kèo Sandbox + 1–2 giải Tournament là thấy gần hết nội dung → khó giữ D7/D30 và ARPU thấp nếu chạy quảng cáo mua user (UA).

---

### 2.4. **Ball x Ball: Battle Arena** (*Amobear VN*) & **Ball x Ball: Weapon Battle** (*Rynkah Limited*) — *(Google Play)*
- **Mô hình:** Action-Idle Arcade + Boss Rush (đáng chú ý: **Amobear VN là studio Việt Nam**, chứng minh mô hình này chạy UA từ VN ra toàn cầu được).
- **Core Loop:**
  - Nhân vật dạng bóng/emoji (có biến thể gắn trend meme như *Emoji / Tungtung*) tự tấn công khi di chuyển/nảy trong đấu trường kín.
  - Nhặt/trang bị hoặc ghép (merge) vũ khí (dao, súng, vũ khí nặng) + nâng 4 chỉ số gốc (**HP, DMG, Attack Speed, Move Speed**) qua từng màn Boss.
- **Monetization:** Công thức Hybrid-casual chuẩn — Rewarded Ads (hồi sinh, ×2 vàng, mở khóa vũ khí) + Interstitial giữa màn + IAP Remove Ads / gói tiền.
- **Điểm yếu:** Diện mạo bóng/emoji đơn giản, dễ bị nhầm lẫn giữa hàng chục bản clone cùng từ khóa `Ball x Ball` trên Play Store.

---

### 2.5. **Ball VS Ball [Fusion Mode]** — *ATYS 3* (Roblox · **>220M visits, 5K–20K CCU**)
- **Mô hình:** Live-Ops PvP Auto-Battler + Collection + Fusion.
- **Core Loop:**
  - Đấu 1v1 / 2v2 tự động; mỗi vòng **Draft 1 trong 3 bóng ngẫu nhiên**, kèm **1 lượt miễn phí chọn thẳng bóng từ kho cá nhân** mỗi trận (tạo tính chiến thuật cao).
  - **40+ bóng kỹ năng độc bản** (*Bomb* thả mìn, *Thief* máu càng thấp ném dao càng điên, *Vampire* hút máu, *Laser*, *Zone* kiểm soát sàn, *Shackles* khống chế).
  - **Fusion Mode:** Hợp thể sức mạnh 2 bóng để tạo bước ngoặt giữa trận.
  - **Trading** trao đổi bóng trùng + **Gift Code** (mở khóa sau khi chơi xong trận đầu tiên — rất khôn để chống bot farm code!).
- **Monetization:**
  - 2 tiền tệ (**Coins** quay gacha bóng + mua hiệu ứng nổ K.O.; **Diamonds** quay cao cấp / reroll).
  - **Starter Pack giá siêu rẻ** (49 Robux ~ \$0.60), **Keep Streak** trả phí giữ chuỗi thắng (19 Robux), **Explosions Gacha** (mỹ phẩm ăn tiền mạnh không phá cân bằng).

---

## 3. Ma trận đối chiếu tổng hợp cho GDD **Cat Meme Arena**

| Hệ thống | Weapon Ball Battles *(SayGames)* | Weapon Ball League | Weapon Ball Fight | Ball VS Ball *(Roblox)* | **Cat Meme Arena** *(Hiện tại + Roadmap)* |
|---|---|---|---|---|---|
| **Vật lý & Đấu trường** | 2D bounce + waves | 2D bounce 1v1 | 2D bounce 1v1 / 4v4 / 8-BR | 2D bounce 1v1 / 2v2 | **3D Three.js + 2D fallback**, hitstop, trauma, 11 kịch bản chiêu độc bản |
| **Roguelike chọn Buff** | Có (1/3 booster) | Không | Không | Draft 1/3 bóng | **Đã có:** Hành trình 10/5 ải (**18 thẻ Buff/Đột biến**) + **Luyện Ngục (8 Lời nguyền ×2,5 xu)** |
| **Sandbox & Chia sẻ kèo** | Không | Friend Code 1v1 | Mạnh nhất (Sandbox + 8-Tour) | Custom / PvP | **Đã có:** Sàn kèo `X vs Y` + link `?vs=a,b` + mô phỏng 10 trận + mã mèo `CAT-XXX-XXXX` |
| **Sáng tạo nội dung (UGC)** | Không | Không | Chỉ đổi màu/chỉ số | Không | **ĐỘC QUYỀN:** Tự cắt ảnh AI tại máy (`U²-Netp`/`SlimSAM`) + Bảng vẽ mèo + Auto-Balance 1000 LC + duyệt `/admin` |
| **Tiến trình giữ chân (D1–D7)** | Nâng chỉ số + Boss | Leo hạng + Gacha 37 vũ khí | Yếu (dễ hết mục tiêu) | 40+ bóng + Fusion + Streak | **Đã có:** Mở khóa dần 8 mèo sao (giảm 40% khi hạ Boss) + 9 chiêu nâng cao + Quà 7 ngày + 3 Nhiệm vụ ngày + 3 Vé/ngày + Gift Code |
| **Độ sạch quảng cáo** | Kém (bị chê *Ad Hell*) | Trung bình | Tốt | Roblox IAP | **Thiết kế mục tiêu:** 0 Interstitial ở 2 trận đầu; ưu tiên **4 điểm Rewarded Ads tự nguyện** + Starter Pack / Remove Ads |

---

## 4. Chuyển hóa thành hành động cụ thể cho bản Google Play chạy Ad (UA)

Vì trường hỗ trợ **tài khoản Tổ chức + ngân sách chạy Ad (UA)**, GDD và bản build cần nhấn mạnh 4 bài học rút trực tiếp từ 5 đối thủ trên:

### 4.1. Tránh vết xe đổ "Ad Hell" của SayGames nhưng vẫn tối đa LTV
| Vị trí quảng cáo / IAP | Học từ đối thủ nào | Quy tắc triển khai trong **Cat Meme Arena** |
|---|---|---|
| **Rewarded #1 — Hồi +1 Tim Hành trình** | SayGames (Revive) + Ball VS Ball (Keep Streak) | Chỉ hiện khi mất tim cuối ở ải ≥ 3; tối đa **1 lần/chuyến**. Tỷ lệ bấm cao nhất game. |
| **Rewarded #2 — Thêm +1 Vé Hành trình** | Capybara Go / Stamina cap | Khi dùng hết 3 vé/ngày (`docs/ECONOMY.md`), cho xem ad lấy tối đa +2 vé/ngày. |
| **Rewarded #3 — ×2 xu thắng ải Boss** | SayGames / Amobear | Hiện nút tùy chọn gọn ngay bảng kết quả Boss (không tự bật popup). |
| **Rewarded #4 — Đổi thẻ Buff miễn phí** | Roguelike Draft | Thay cho tốn 10 điểm Reroll trong Shop Hành trình. |
| **Interstitial (tiết chế)** | Rút kinh nghiệm 1★ của SayGames | **Khoá hẳn ở 2 trận đầu tiên**; sau đó tối đa 1 lần / 3 trận thường, **không bao giờ cắt ngang** lúc đang chọn Buff/Lời nguyền. |
| **IAP #1 — Gói Khởi Đầu (\$0.99 – \$1.99)** | Ball VS Ball (49R Starter Pack) | Mở ngay Samurai Cheems + 300 xu + **tắt Interstitial vĩnh viễn**. |
| **IAP #2 — Gói Xu + Hiệu ứng K.O.** | Ball VS Ball (Explosions) | Mỹ phẩm K.O. & viền/hào quang — tăng doanh thu cá voi mà **không phá cân bằng 1000 LC**. |

### 4.2. Ba kịch bản Video Ad 15 giây (UA Creative) tối ưu CPI rẻ
Dựa trên những gì đã giúp *Earclacks* và *Weapon Ball Fight* bùng nổ trên Shorts/TikTok:
1. **Hook "Lật kèo Buff Luyện Ngục":** 3 giây đầu thấy mèo bị áp đảo dưới mưa Thiên Thạch → bật 3 thẻ Buff (icon Style C phóng to) → lật kèo K.O. nổ tung màn hình.
2. **Hook "Tự chụp ảnh mèo nhà mình lên đấu Samurai Cheems":** Quay cảnh chụp ảnh con mèo thật → AI cắt nền trong 2 giây → thả vào sân 3D hạ gục Samurai Cheems. *(Không đối thủ Weapon Ball nào có hook này!)*
3. **Hook "Kèo tranh cãi X vs Y":** *"Giga Cat Lv4 vs Giga Cheems — ai thắng?"* → chạy cảnh cao trào 10 giây, cắt ngay trước đòn kết liễu → CTA *"Tải về tự kiểm chứng"*.

### 4.3. Hai nâng cấp nên ưu tiên đưa vào Roadmap v1.1 (từ Benchmark)
1. **Hợp thể / Cộng hưởng chiêu (`M3a/M3b` trong `docs/GAME_MODES.md`):** Học trực tiếp từ *Ball VS Ball [Fusion Mode]* & *PvZ Fusion* — tạo đỉnh cao nội dung cho D7+ và video chạy ad.
2. **Tournament 8 nhánh & Dự đoán thắng thua (`Daily Fight`):** Học từ *Weapon Ball Fight: Simulator* — chỉ mất 2–3 phút/ngày, cực hợp vòng chơi hằng ngày 15–20 phút đã thiết kế trong `docs/ECONOMY.md`.

---

## 5. Thiết kế FTUE (60 giây đầu) & Vòng lặp Session 15 phút/ngày

Trong các game Hybrid-Casual chạy quảng cáo trả phí (UA), **40%–55% người chơi quyết định xóa hay giữ app ngay trong 3 phút đầu tiên**. So sánh với *Weapon Ball Battles* (vào trận trong 10 giây) và *Capybara Go* (mở khóa dần từng tính năng):

```mermaid
flowchart LR
    A["0–15s: Mở App\n(Sảnh 3D có sẵn 3 mèo)"] --> B["15–45s: Trận 1\n(Pop/Clap/Giga đánh ngay,\n0 quảng cáo xen kẽ)"]
    B --> C["1–3p: Nhận thưởng +12 xu\nMở Quà Ngày 1 (+15 xu)\n& Mở Hành Trình 5 Ải"]
    C --> D["3–7p: Chọn 3 Thẻ Buff\nđầu tiên + Hạ Boss ải 3\n(Khoảnh khắc Aha!)"]
    D --> E["7–12p: Thử Tự Cắt Ảnh /\nVẽ Mèo nhà mình\n(Hook giữ chân độc quyền)"]
    E --> F["Ngày 2–3: Hạ Samurai\nCheems → Giảm giá 40%\n→ Mở khóa ngôi sao đầu tiên"]
```

### Quy tắc vàng cho FTUE (bắt buộc giữ khi đóng gói Android)
1. **Không ép đăng nhập khi mới mở app:** Chơi ngay dưới dạng khách (lưu cục bộ), chỉ gợi ý đồng bộ tài khoản sau trận thứ 3 hoặc khi gửi mèo đấu online.
2. **Không bật Interstitial Ad trong 2 trận đầu tiên:** Học bài học 1★ của *Weapon Ball Battles* (SayGames) — để người chơi trải nghiệm đủ vòng *Đánh → Thắng → Chọn Buff* trước khi thấy quảng cáo đầu tiên.
3. **Điểm chạm "Aha!" phải đến trong 5 phút đầu:** Người chơi thấy rõ 2 thứ mà đối thủ Weapon Ball không có: **(a) Thẻ Buff Style C đổi hẳn lối đánh** và **(b) Mèo của chính họ tự cắt ảnh vào đánh 3D**.

---

## 6. Bảng Toán học Kinh tế & Vòng đời 7 Ngày (Khớp 100% `src/progression.js`)

### 6.1. Tổng bể tiêu Xu (Content Sink) hiện có
| Hạng mục tiêu Xu | Số lượng | Tổng giá gốc | Tổng giá tối ưu *(có giảm 40% Boss)* |
|---|---:|---:|---:|
| **8 mèo ngôi sao khoá sẵn** (`ninja` → `gch`) | 8 con | `3.510 xu` | `1.500 xu` *(nếu hạ hết Boss + phá đảo 10 ải mở free `gch`)* |
| **9 kỹ năng custom nâng cao** (`yarn` → `lives`) | 9 chiêu | `1.140 xu` | `1.140 xu` |
| **Cửa hàng Dáng vẻ** *(viền, hào quang, phụ kiện)* | 15+ món | `~1.200 xu` | `~1.200 xu` |
| **Làm lại mèo mới vượt miễn phí/ngày** + **Hiệu ứng K.O.** *(v1.1)* | — | `~1.500 xu` | `~1.500 xu` |
| **TỔNG BỂ TIÊU XU** | | **`~7.350 xu`** | **`~5.340 xu`** |

### 6.2. Mô phỏng thu nhập 7 ngày đầu (3 nhóm người chơi)

*Thông số thật trong code:* Khởi đầu `100 xu` · Trần đấu thường `80 xu/ngày` (`+12` thắng / `+5` thua) · `3 Vé Hành Trình/ngày` · Điểm danh 7 ngày (`+15/+20/+25/+30/+35/+40/+80`) · 3 Nhiệm vụ ngày (`+30 xu/ngày`).

| Ngày | Người chơi **F2P thuần** *(0 xem ad, ~15p/ngày)* | Người chơi **Xem 3 Rewarded Ads/ngày** *(+1 Vé, ×2 Boss, +40 xu)* | Người mua **Starter Pack (\$1.49)** *(+300 xu + Samurai + bỏ Interstitial)* | Mốc mở khóa cảm xúc (Milestone) |
|---|---:|---:|---:|---|
| **Ngày 1** | `100` (gốc) + `15` (checkin) + `30` (quest) + `80` (trần đấu) + `60` (mốc Odyssey đầu) = **`285 xu`** | **`~365 xu`** | **`~665 xu`** + Samurai Cheems | Mở ngay **Ninja Cat (120 xu)** + 1 chiêu nâng cao (`yarn`/`pounce`) |
| **Ngày 2** | `+20 + 30 + 80 + 40` = **`+170 xu`** *(tổng 455)* | **`+250 xu`** *(tổng 615)* | **`+250 xu`** *(tổng 915)* | Hạ Mini-Boss **Samurai Cheems** → giảm giá còn `200 xu` → **Mở Samurai!** |
| **Ngày 3** | `+25 + 30 + 80 + 30` = **`+165 xu`** *(tổng 620)* | **`+245 xu`** *(tổng 860)* | **`+245 xu`** *(tổng 1.160)* | Mở **OIIA Cat (100–180 xu)** + thử chế độ **Luyện Ngục (×2,5 xu)** |
| **Ngày 4–6** | `~+150 xu/ngày` *(tổng ~1.070)* | `~+230 xu/ngày` *(tổng ~1.550)* | `~+230 xu/ngày` *(tổng ~1.850)* | Mở **Mewing Cat**, **Evil Larry**, mở chiêu hot **Bẫy cá (150)** & **Chín mạng (200)** |
| **Ngày 7** | `+80` (mốc ngày 7) + `30 + 80` = **`+190 xu`** *(tổng ~1.260)* | **`+270 xu`** *(tổng ~1.820)* | **`+270 xu`** *(tổng ~2.120)* | Mở **Banana Cat / Huh Cat**, bắt đầu đua phá đảo 10 ải săn **Giga Cheems** |

> **Chứng minh cân bằng cho Nhà phát hành:**
> - Sau **7 ngày**, người chơi F2P mới mở được ~25%–30% tổng bể nội dung (`~1.260 / 5.340 xu`) → **vẫn còn ít nhất 3–4 tuần mục tiêu rõ ràng** (giữ D7–D30 vượt xa *Weapon Ball Fight: Simulator*).
> - Người chịu khó xem **3 Rewarded Ads/ngày** tiến nhanh hơn **~45%–50%** mà không bị ép buộc → tối ưu tỷ lệ *Opt-in Rewarded Ad* (mục tiêu **55%–65% DAU** có xem ít nhất 1 Rewarded Ad/ngày).

---

## 7. Bộ KPI Mục tiêu & Unit Economics cho Chiến dịch Chạy Ad (UA)

Bảng mốc tham chiếu chuẩn cho game **Hybrid-Casual Android** (để team chạy Ad của Trường theo dõi & quyết định tăng ngân sách):

### 7.1. Mốc KPI sống còn (Soft Launch Benchmarks)
| Chỉ số | Mốc Đạt (Có thể tối ưu) | Mốc Tốt (Scale ngân sách) | Ghi chú đo lường |
|---|---:|---:|---|
| **CPI — SEA / LATAM (Tier-2/3)** | \$0.15 – \$0.30 | **< \$0.15** | Video ad meme mèo + tự cắt ảnh mèo thường kéo CTR rất cao |
| **CPI — US / EU (Tier-1)** | \$0.80 – \$1.50 | **< \$0.80** | Thị trường kênh `@CatMemeArena` (khán giả nói tiếng Anh) trả eCPM cực cao |
| **D1 Retention** | ≥ 32% | **≥ 40%** | Quyết định bởi 60 giây FTUE & 0 Interstitial ở 2 trận đầu |
| **D7 Retention** | ≥ 10% | **≥ 15%** | Quyết định bởi Quà 7 ngày + Hành trình Luyện Ngục + mở Samurai Cheems |
| **D30 Retention** | ≥ 3% | **≥ 5%** | Quyết định bởi Fusion + Đấu Online UGC + cập nhật mèo/Gift Code theo Shorts |
| **Thời lượng chơi / ngày** | 10–15 phút | **15–22 phút** | Khớp trần `80 xu/ngày` + `3 Vé Hành Trình` |
| **Rewarded Ads / DAU** | 2.0 – 3.0 lượt | **3.5 – 5.0 lượt** | Đến từ 4 điểm thưởng (Hồi Tim, +1 Vé, ×2 Boss, Reroll Buff) |
| **Interstitial / DAU** | 1.5 – 2.5 lượt | **2.0 – 3.0 lượt** | Tiết chế để giữ đánh giá Store **≥ 4.3★** |
| **Tỷ lệ chuyển đổi IAP** | 1.0% – 1.5% | **≥ 2.5%** | Chủ lực là gói **Starter Pack (\$0.99–\$1.99)** & **Remove Ads** |
| **ROAS D7 / D30** | D7 ≥ 45% | **D30 ≥ 110%–130%** | Điểm hòa vốn để Trường tự tin tái đầu tư ngân sách Ad |

### 7.2. 14 sự kiện Firebase Analytics bắt buộc gắn trước khi chạy Ad
Đưa vào lớp `src/telemetry.js` (trên Web log nhẹ, trên Android Capacitor bắn thẳng sang **Firebase Analytics**):

| Nhóm | Tên sự kiện (`event_name`) | Tham số (`params`) | Mục đích phân tích |
|---|---|---|---|
| **FTUE** | `ftue_first_fight_start` / `ftue_first_fight_end` | `cat_id`, `won`, `sec` | Đo tỷ lệ rớt trước khi hết trận đầu tiên |
| **FTUE** | `custom_cat_created` | `method` (`photo`\|`draw`), `sec` | Đo tỷ lệ dùng tính năng UGC độc quyền |
| **Core** | `ody_run_start` | `mode` (`10`\|`5`\|`purgatory`), `ticket_left` | Đo độ cuốn của 3 chế độ Hành trình |
| **Core** | `ody_stage_result` | `mode`, `stage`, `won`, `hearts` | Phát hiện ải nào quá khó gây bỏ game (tránh lỗi spike của SayGames) |
| **Core** | `ody_buff_pick` / `ody_curse_pick` | `card_id`, `stage` | Cân bằng thẻ nào bị chê / thẻ nào quá mạnh |
| **Core** | `sandbox_fight` | `left`, `right`, `buff_cnt` | Đo mức dùng Sàn kèo & kéo share link `?vs=` |
| **Economy** | `cat_unlock` / `skill_unlock` | `id`, `price`, `discounted`, `day_n` | Kiểm chứng đường cong mở khóa D1–D7 |
| **Economy** | `daily_claim` | `type` (`checkin`\|`quest`\|`code`), `coins` | Đo hiệu quả chuỗi 7 ngày & Gift Code từ Shorts |
| **Monetize** | `ad_rv_offer` / `ad_rv_complete` | `placement` (`revive`\|`ticket`\|`x2`\|`reroll`) | Đo tỷ lệ bấm từng vị trí Rewarded Ad |
| **Monetize** | `ad_int_show` | `match_num`, `screen` | Kiểm tra xem Interstitial có làm tăng tỷ lệ thoát app không |
| **Monetize** | `iap_view` / `iap_purchase` | `sku`, `price_usd`, `day_n` | Đo chuyển đổi Starter Pack / Remove Ads cho báo cáo ROAS |

---

## 8. Checklist Kỹ thuật & Pháp lý nộp Google Play (Bản tài khoản Trường)

Trước khi bàn giao bản build `.aab` cho thầy/Trường nộp lên Google Play Console:

- [ ] **Đóng gói chuẩn Native Wrapper (Capacitor):** Toàn bộ HTML/JS/CSS/Three.js/Assets đóng gói cục bộ trong app (chơi được cả khi offline ở chế độ đấu máy/Odyssey) — tránh bị từ chối lỗi *Minimum Functionality*.
- [ ] **Tuân thủ luật UGC (User-Generated Content) của Google Play:**
  - [ ] Nút **Báo cáo (Report)** ngay trên màn Đấu Online (gửi `id` mèo bị báo cáo vào hàng chờ `/admin`).
  - [ ] Nút **Chặn (Block)** để người chơi ẩn ngay mèo không muốn thấy trên máy mình.
  - [ ] Giữ cơ chế **duyệt tay trước khi hiện công khai (`/admin`)** + hộp tích đồng ý điều khoản trước khi gửi ảnh (đã có).
  - [ ] Cập nhật đầy đủ [privacy.html](file:///c:/Users/dangp/OneDrive/Documents/catarena-web/privacy.html) và khai báo **Data Safety Form** (ảnh tải lên, ID tài khoản, AdMob/Firebase SDK).
- [ ] **Trang Store Listing (An toàn bản quyền 100%):**
  - [ ] **App Icon `512×512` & Feature Graphic `1024×500`** vẽ hoàn toàn theo **Style C** (nhân vật mèo + thẻ Buff + vương miện), **không dán ảnh chụp mặt người thật** (Gigachad) lên Store Listing.
  - [ ] Giữ công tắc **`HIDE_RISK`** (và lý tưởng nhất là đọc cờ cấu hình từ server `/api/config`) để tắt nóng bất kỳ nhân vật meme nào nếu có cảnh báo DMCA mà không cần chờ duyệt bản mới.
  - [ ] Rà soát toàn bộ âm thanh trong `assets/sfx/` đảm bảo không chứa đoạn nhạc bản quyền hãng đĩa.
- [ ] **Cách ly tuyệt đối khỏi GA YouTube cá nhân của thành viên:**
  - [ ] Play Console, AdMob ID, Google Play Billing và Keystore phát hành **100% do tài khoản Tổ chức của Trường quản lý**; không gắn Gmail/số điện thoại/CCCD/ví thanh toán của GA kênh `@CatMemeArena` (hoặc bất kỳ thành viên nào đang giữ GA).
  - [ ] Chốt rõ bằng văn bản/email giữa **Team – Thầy – Trường**: tỷ lệ chia doanh thu (sau phí Google & thuế), tỷ lệ chia nội bộ trong Team, quyền sở hữu mã nguồn & thương hiệu, quyền vận hành song song bản Web cho kênh Shorts.

---

## 9. Tóm tắt Pitch 1 Trang (Team gửi Thầy / Ban phụ trách dự án Trường)

> **Tên dự án:** **Cat Meme Arena** — *Physics Auto-Battler + Roguelike Buffs + AI Cat Creator*  
> **Đơn vị phát triển:** Team dự án **Cat Meme Arena** (phối hợp phát hành & chạy UA cùng tài khoản Tổ chức của Trường).  
> **Thể loại tham chiếu:** Hybrid-Casual Weapon Ball Arena (*Weapon Ball Battles* — SayGames >1M tải; *Ball VS Ball* — Roblox >220M lượt chơi; *Capybara Go*).  
> **Lợi thế cạnh tranh cốt lõi (3 điểm không đối thủ nào có cùng lúc):**
> 1. **Kênh phân phối sẵn có (Zero-CAC Organic Engine):** Gắn trực tiếp với kênh YouTube Shorts **`@CatMemeArena`** (8,58 triệu lượt xem / 61 video, khán giả quốc tế nói tiếng Anh), giúp giảm mạnh CPI và cung cấp sẵn chất liệu video quảng cáo đã chứng minh tỷ lệ giữ chân cao.
> 2. **UGC Tạo mèo bằng AI ngay trên thiết bị (`U²-Netp` / `SlimSAM`) + Tự cân bằng lực chiến (`Auto-Balance 1000 LC`):** Người chơi chụp ảnh mèo nhà mình hoặc tự vẽ, đưa lên đấu Online công bằng (có hệ thống kiểm duyệt `/admin`), biến mỗi người chơi thành một nguồn tự quay clip lan truyền.
> 3. **Hệ thống giữ chân & kiếm tiền bài bản ngay từ v1.0:** Đã hoàn thiện **Hành trình chọn Buff (10/5 ải)**, **Luyện Ngục (Buff + Lời nguyền ×2,5 xu)**, **Sàn kèo tự do `X vs Y`**, **Kinh tế kiểm soát nhịp 15–20 phút/ngày** (mở dần 8 mèo sao + 9 kỹ năng + Quà 7 ngày + 3 Nhiệm vụ ngày + 3 Vé/ngày + Gift Code) và bộ **40 icon Style C vẽ đồng bộ**.
>
> **Kế hoạch ra mắt đề xuất (4 tuần):**
> - **Tuần 1:** Gắn lớp cầu nối **AdMob Rewarded + IAP + Firebase Analytics** + nút **Report/Block UGC** + đóng gói Android `.aab` (Capacitor) & hoàn thiện Store Listing (Icon 512×512, Banner, 6–8 Screenshots).
> - **Tuần 2:** Nộp Google Play & chạy **Soft Launch** (test CPI, D1, Rewarded Opt-in trên 1.000–2.000 lượt cài đầu tiên từ nguồn Ad Trường + kênh Shorts).
> - **Tuần 3–4:** Tinh chỉnh cân bằng/độ khó theo dữ liệu Firebase, ra mắt bản v1.1 (**Hợp thể Mèo Fusion + Hiệu ứng nổ K.O.**), mở rộng ngân sách UA theo ROAS D7/D30.

---

## 10. Bảng phân công đầu việc cho Team (Chạy song song tới Soft Launch)

*(Gắn tên thành viên tương ứng với từng vai; nếu team 2–3 người có thể kiêm 2 vai gần nhau.)*

| Vai trò trong Team | Đầu việc ưu tiên Tuần 1 (Chuẩn bị nộp Play Store) | Đầu việc Tuần 2–4 (Soft Launch & Scale) |
|---|---|---|
| **1. Game Design / Economy (GD)** | Hoàn thiện GDD từ file này; chốt bảng giá gói IAP (`Starter Pack`, `Remove Ads`, gói Xu); thiết kế bộ luật **Hợp thể Mèo (`M3b`)** & 3 kịch bản video chạy Ad 15s. | Theo dõi 14 sự kiện Firebase (`ody_stage_result`, `ad_rv_complete`, D1/D7); chỉnh độ khó ải gây rớt user & cân bằng giá mở khóa. |
| **2. Client / Android Dev** | Gắn `src/monetize.js` (cầu nối AdMob Rewarded + Interstitial + IAP) & `src/telemetry.js` (Firebase); đóng gói **Capacitor → Android `.aab`** chạy mượt trên máy thật (tối ưu FPS & dung lượng tải). | Sửa bug thiết bị Android (máy RAM yếu, WebGL fallback 2D); code tính năng v1.1 (**Fusion + K.O. Explosions + Tournament 8 nhánh**). |
| **3. Backend / Moderation Dev** | Thêm API + nút **Report & Block** cho Đấu Online; chuyển bộ đếm ngày/quà/xu sang kiểm tra đồng hồ server (Cloudflare D1) trước khi bật IAP thật; thêm cờ `HIDE_RISK` đọc từ `/api/config`. | Vận hành bảng duyệt `/admin` hằng ngày; kiểm soát spam/anti-cheat Gift Code & theo dõi tải R2/D1. |
| **4. Art / UI & UA Creative** | Vẽ **App Icon `512×512` + Feature Graphic `1024×500`** (Style C, sạch bản quyền) + 6–8 ảnh Store Listing (EN + VI); rà soát đồng bộ UI mobile. | Dựng **3–5 biến thể Video Ad 15s** (lật kèo Buff, tự cắt ảnh mèo thật, kèo `X vs Y`) để team Ad của Trường A/B test kéo CPI thấp nhất; vẽ dần các mèo rủi ro cao sang Style C. |
| **5. QA / Publishing Ops** | Test toàn bộ luồng trên 3–5 máy Android thật (màn nhỏ, mạng yếu, offline, mua IAP test, xem Ad test, đổi ngôn ngữ EN/VI); điền nháp **Data Safety Form** & checklist bàn giao cho Thầy/Trường. | Theo dõi review Google Play mỗi ngày (trả lời nhanh đánh giá 1–3★), ghi nhận lỗi crash (Crashlytics) & đối soát doanh thu/ROAS định kỳ với Trường. |

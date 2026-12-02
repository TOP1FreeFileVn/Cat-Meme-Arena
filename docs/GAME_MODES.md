# Thiết kế Chế độ chơi & Lộ trình triển khai (`catarena-web`)

Lập ngày: 2026-12-02  
Cảm hứng cốt lõi: mô hình chế độ chơi gây nghiện của **PvZ Fusion** (*Odyssey*, *Purgatory*, *Abyss*, *Fusion Challenges*), cơ chế **Hợp Thể giữa trận & ghép hình mô-đun** của **Cassette Beasts** (Godot), cùng gu nội dung của kênh YouTube **`@CatMemeArena`** (1v1 vật lý, Giải đấu 8 mèo, Đánh Boss, sáng tạo bộ chiêu).

---

## 1. Nguyên tắc bất biến (khớp `CLAUDE.md`)

1. **Không phá luật lõi & cân bằng PvP:** Mèo người chơi ở Đấu thường, Mã thách đấu `?c=...` và Online vẫn bị khoá trong khoảng **LC 950–1050**. Mọi thẻ buff, đột biến, lời nguyền, hợp thể mạnh chỉ áp dụng **bên trong chế độ chơi tương ứng** thông qua một lớp `runMods` truyền vào `SIM` (mặc định rỗng `null` → trận đấu thường không đổi dù chỉ 1 byte).
2. **Không sửa số liệu mèo có sẵn (`ORIG`):** 11 mèo gốc (`clap`, `nin`, `oiia`, `sam`, `pop`, `mew`, `larry`, `ban`, `giga`, `huh`, `gch`) giữ nguyên máu, tốc độ, bán kính và chiêu từ `../catmeme`. Các chế độ mới tận dụng chính độ chênh lực chiến `839 → 1913` này làm thang độ khó tự nhiên.
3. **Nhẹ cho server (Cloudflare Pages + D1 + R2):** 100% mô phỏng trận đấu, tính buff, sinh nhánh đấu chạy trên máy người chơi. Server D1 chỉ lưu: kỷ lục điểm/chuỗi thắng, huy hiệu mở khoá, bảng xếp hạng tuần và sự kiện tuần.
4. **Mọi thao tác đi qua `CMDS`:** Thêm lệnh vào `window.CatCustom.run(...)` trước rồi mới nối nút bấm.
5. **Kiếm tiền không Pay-to-Win:** Đồ trả tiền / xu chỉ là dáng vẻ (viền, hào quang, phụ kiện, hiệu ứng K.O., khung thẻ) và tiện ích (thêm ô lưu mèo, tua nhanh/mô phỏng nhiều trận ở Sandbox). Không bán sức mạnh vào bảng xếp hạng PvP.

---

## 2. Bản đồ 5 chế độ chơi

| # | Chế độ | Vai trò chính | Móc nối YouTube / Kiếm tiền | Ưu tiên |
|---|---|---|---|---|
| 1 | **Sàn Kèo Tự Do (`Sandbox X vs Y`)** | Phễu 0 ma sát: người từ Shorts vào nghịch đấu kèo ngay trong 5 giây mà chưa cần chụp/vẽ mèo | Đánh trúng comment *"A vs B pls!"*; gói tiện ích: Tua x2, Đấu 10 trận xem % thắng | **Đợt 1** |
| 2 | **Hành Trình Mèo (`Cat Odyssey` — 10 Ải + Luyện Ngục + Hợp Thể)** | **Chế độ át chủ bài giữ chân (D1)**: roguelike 5–8 phút/ván, chọn Thẻ Đột Biến + Lời Nguyền + mò Công thức Hợp Thể để hạ dàn Boss LC `1913` | Cày Xu mua Dáng vẻ; gắn **Huy hiệu Boss** lên Thẻ mèo; nguyên liệu quay Short *"Mèo fan build gãy game hạ Giga Cheems"* | **Đợt 1** |
| 3 | **Leo Chuỗi Online (`Arena Streak` — 3 Tim)** | Thay đấu online 1 trận lẻ tẻ bằng 1 Run leo chuỗi 10 thắng / 3 mạng + Bảng Xếp Hạng Tuần | Nơi Dáng vẻ (phụ kiện, hào quang, viền) được người chơi khác nhìn thấy nhiều nhất | **Đợt 2** |
| 4 | **Giải Đấu 8 Mèo (`8-Cat Tournament`)** | Nhánh loại trực tiếp 8 con (Tứ kết → Bán kết → Chung kết), đúng format video dài của kênh | Thưởng Cúp vàng + cộng dồn số lần vô địch trên Thẻ mèo | **Đợt 2** |
| 5 | **Vực Sâu Tuần (`Weekly Abyss` / Săn Vé Lên Video)** | Mỗi tuần 1 luật dị bẻ meta (Siêu Nảy, 2v1 Boss, Cấm Chiêu Hot) + Bảng Top để chọn mèo lên Short tuần sau | Kéo người chơi quay lại đều mỗi tuần; khép kín vòng lặp **Shorts → Web → Shorts** | **Đợt 3** |

---

## 3. Thiết kế chi tiết chế độ át chủ bài: `Cat Odyssey` (Hành Trình Mèo)

### 3.1. Cấu trúc 10 ải (dùng đúng 11 mèo `ORIG` + mèo chuẩn/online)

Người chơi chọn **1 con mèo tự tạo** (hoặc mèo có sẵn để chơi thử — mèo có sẵn không tính điểm xếp hạng Luyện Ngục) bước vào hành trình 10 ải với **2 mạng (2 Tim)** (thua 1 trận mất 1 Tim, được đấu lại ải đó và được đổi build giữa trận nếu muốn).

| Ải | Loại ải | Đối thủ | Mức LC tham khảo | Thưởng cơ bản |
|---|---|---|---|---|
| 1 | Khởi động | Mèo chuẩn ngẫu nhiên (hoặc mèo online đã duyệt) | ~1000 | +10 điểm Shop, chọn 1/3 Thẻ Đột Biến |
| 2 | Mèo kênh | `clap` (Black Cat Clapping) hoặc `nin` (Ninja Cat) | 839–846 | +15 điểm Shop, chọn 1/3 Thẻ |
| 3 | Mèo kênh | `oiia` (OIIA Cat) | 1130 | +15 điểm Shop, chọn 1/3 Thẻ |
| 4 | **Mini-Boss 1** | `sam` (Samurai Cheems) | 1182 | +25 điểm Shop, **Thẻ Hiếm**, mở chọn Lời Nguyền |
| 5 | Thử lửa | `pop` (Pop Cat) hoặc `mew` (Mewing Cat) | 1232–1338 | +20 điểm Shop, chọn 1/3 Thẻ |
| 6 | Mèo online / Tinh anh | Mèo online (hoặc chuẩn) + 1 buff nhỏ | ~1250 | +20 điểm Shop, chọn 1/3 Thẻ |
| 7 | **Mini-Boss 2** | `larry` (Evil Larry) hoặc `ban` (Banana Cat) | 1355–1656 | +30 điểm Shop, **Thẻ Hiếm** + hồi 1 Tim |
| 8 | Đại cao thủ | `giga` (Giga Cat) | 1913 | +25 điểm Shop, chọn 1/3 Thẻ |
| 9 | Đại cao thủ | `huh` (Huh Cat) | 1913 | +30 điểm Shop, **Shop cuối (mua nhiều thẻ)** |
| 10 | **ĐẠI BOSS** | `gch` (Giga Cheems) | 1913 | **Cúp Odyssey + Huy hiệu Diệt Giga Cheems + Xu x hệ số Lời Nguyền** |

> **Chế độ ngắn (Thử nhanh 5 ải):** Cho người chơi mới trên điện thoại chọn bản nhanh 5 ải (`clap → sam → larry → giga → gch`) khi chưa quen bản 10 ải.

---

### 3.2. Shop Thẻ Đột Biến (`runMods`) — 18 thẻ đợt đầu

Sau mỗi trận thắng, hiện 3 thẻ ngẫu nhiên (ưu tiên hiện ít nhất 1 thẻ khớp với 2 chiêu con mèo đang cầm để người chơi luôn thấy tương tác rõ). Có nút **Đổi thẻ (Reroll)** tốn điểm Shop trong Run.

**Nhóm A — Thẻ nâng cấp chung (mọi mèo đều dùng được):**
1. **Máu Khổng Lồ:** +25% máu tối đa (cộng dồn).
2. **Nanh Sắc:** +20% sát thương mọi đòn.
3. **Bánh Xe Gió:** +18% tốc độ chạy & lực đâm va chạm.
4. **Hồi Chiêu Thần Tốc:** Giảm 20% thời gian hồi mọi chiêu chủ động.
5. **Khiên Mở Màn:** Đầu trận nhận giáp ảo 250 máu (vỡ rồi mới trừ máu thật).
6. **Hút Máu Điên Cuồng:** Hồi máu bằng 15% sát thương gây ra.
7. **Nhất Kích Mở Trận:** Đòn trúng đầu tiên trong trận gây sát thương x2.
8. **Chống Văng:** Giảm 50% lực bị hất văng (cực hữu ích khi gặp Clap / Giga / Samurai Cheems).

**Nhóm B — Thẻ Đột Biến theo chiêu (chỉ hiện khi mèo đang cầm chiêu đó):**
9. **Mưa Phi Tiêu (`dart`):** Ném 3 phi tiêu hình quạt thay vì 1 (mỗi tia 60% sát thương).
10. **Húc Xuyên Phá (`dash`):** Húc trúng làm choáng đối thủ 0,45 s và giảm 30% hồi chiêu.
11. **Gầm Chấn Động (`roar`):** Tầm gầm +35%, đẩy đập tường gây thêm 90 sát thương.
12. **Kịch Độc (`poison`):** Độc cộng dồn tối đa 3 tầng và làm chậm đối thủ 20%.
13. **Đạn Len Nảy Điên (`yarn`):** Cuộn len nảy tối đa 6 lần, mỗi lần nảy tăng +20% sát thương.
14. **Vồ Liên Hoàn (`pounce`):** Vồ trúng sẽ hồi ngay 50% thời gian chờ cú vồ kế tiếp.
15. **Biển Bẫy Cá (`mine`):** Tối đa 5 bẫy cá, tầm nổ +30%, thả thêm 1 cá khi bị đánh trúng.
16. **Liên Hoàn Quá Tải (`combo`):** Chỉ cần 2 va chạm (thay vì 3) để nổ đòn 220%.
17. **Giáp Gai Độc (`thorns`):** Phản sát thương tăng lên 50% và gắn hiệu ứng Độc 2 s.
18. **Chín Mạng Tiến Hoá (`lives`):** Sống lại với 45% máu, +30% tốc độ và sát thương trong 5 s.

---

### 3.3. Hợp Thể Chiêu (`Skill Fusion` / `Synergy`) & Sổ Tay Công Thức (`???`)

Dựa trực tiếp trên 2 ô chiêu `SLOTS.atk` (10 chiêu) + `SLOTS.def` (7 chiêu). Khi người chơi lắp đúng cặp trong Odyssey (hoặc kích hoạt khi nhặt thẻ **Hợp Thể** ở ải Mini-Boss 4/7), hai chiêu kết hợp thành **Kỹ Năng Hợp Thể** có tên riêng, hiệu ứng nổi bật, và được ghi sáng vào **Sổ Tay Công Thức** (`10` công thức đợt đầu):

| # | Ô Tấn công (`atk`) | Ô Hộ thân (`def`) | Tên Hợp Thể | Hiệu ứng trong Odyssey |
|---|---|---|---|---|
| 1 | `dart` (Phi tiêu) | `ghost` (Tàng hình) | **Ám Sát Bóng Ma** | Phi tiêu ném khi đang tàng hình bay nhanh x1,5 và sát thương x1,8 |
| 2 | `poison` (Độc) | `thorns` (Gai) | **Mèo Nhím Độc** | Kẻ địch chạm vào vừa bị dội sát thương vừa trúng 2 tầng Độc |
| 3 | `dash` (Húc) | `shield` (Khiên) | **Xe Tăng Bất Hoại** | Khi đang lao Húc giảm 75% sát thương nhận vào và hất văng gấp đôi |
| 4 | `claw` (Cào) | `rage` (Liều mạng) | **Cuồng Trảo** | Dưới 50% máu, mỗi cú Cào hồi lại 8% máu đã mất |
| 5 | `pounce` (Vồ) | `dodge` (Nhanh nhẹn) | **Báo Đốm Né Đòn** | Mỗi lần né thành công sẽ lập tức hồi xong chiêu Vồ |
| 6 | `mine` (Bẫy cá) | `nap` (Ngủ hồi máu) | **Mồi Câu Mèo Lười** | Bẫy cá nổ hồi ngay cho bạn 60 máu |
| 7 | `hairball` (Búi lông) | `shield` (Khiên) | **Pháo Đài Keo Dính** | Đứng trong vũng dính của mình được tăng thêm 25% giáp |
| 8 | `yarn` (Cuộn len) | `dodge` (Nhanh nhẹn) | **Điệu Nhảy Cuộn Len** | Cuộn len nảy tường tăng +10% tỷ lệ né trong 2 s (cộng dồn) |
| 9 | `combo` (Liên hoàn) | `lives` (Chín mạng) | **Phượng Hoàng Liên Kích** | Sau khi kích hoạt Chín mạng, mọi đòn va chạm kế tiếp trong 4 s đều là đòn Liên hoàn |
| 10 | `roar` (Gầm) | `rage` (Liều mạng) | **Sư Tử Hống** | Khi đang Liều mạng, cú Gầm đẩy toàn sân và gây thêm 140 sát thương |

> Trong **Xưởng mèo**, Sổ Tay hiển thị 10 ô công thức: ô chưa mở hiện `???` kèm gợi ý mơ hồ (vd: *"Tốc biến + Ám khí"*), người chơi tự mày mò lắp thử để mở khoá — đúng cảm giác mò công thức của PvZ Fusion.

---

### 3.4. Lời Nguyền Luyện Ngục (`Purgatory Curses`)

Từ ải 4 trở đi (hoặc bật chế độ **Luyện Ngục** sau khi qua Odyssey thường lần đầu), trước mỗi ải Boss người chơi **phải chọn 1 trong 3 Lời Nguyền** cộng dồn tới hết Run. Mỗi Lời Nguyền tăng hệ số điểm & thưởng Xu (+25% đến +40%):

1. **Giáp Sắt:** Địch nhận ít hơn 20% sát thương.
2. **Cuồng Tốc:** Địch chạy nhanh hơn 20%, hồi chiêu nhanh hơn 15%.
3. **Khổng Lồ Hoá:** Địch +30% máu tối đa và to hơn 12%.
4. **Sân Trơn Siêu Nảy:** Lực hất văng của cả hai bên x1,8; đập tường mất 40 máu.
5. **Thiên Thạch Rơi:** Cứ 4 s rơi một vùng nổ ngẫu nhiên trên sân (ai đứng trúng mất 120 máu).
6. **Cấm Hồi Máu:** Hiệu ứng hồi máu bị giảm 70%.
7. **Bắt Đầu Khó Khăn:** Mèo bạn vào trận với 80% máu.
8. **Địch Khởi Đầu Có Khiên:** Mọi đối thủ vào trận với giáp ảo 200 máu.

---

### 3.5. Hợp Thể Mèo giữa trận (`Cat Fusion` — học từ *Cassette Beasts*)

Kết hợp điểm mạnh của *Cassette Beasts* (làm bằng Godot) với đặc thù ảnh mèo của người chơi và biểu tượng **`Giga Cheems`** của kênh:

1. **Cách mở & chọn Con Phụ (`Partner`):**
   - **Con Chính (Primary):** Mèo tự tạo của người chơi (giữ đúng ảnh chụp / tranh vẽ mèo nhà họ).
   - **Con Phụ (Secondary):** Trong `Cat Odyssey`, mỗi khi hạ một mèo gốc trên kênh (hoặc nhặt Thẻ Hợp Thể ở Mini-Boss), người chơi có thể gắn con đó làm **Mèo Hợp Thể** cho phần còn lại của Run (và mở khoá trong Sổ Tay Hợp Thể để dùng ở Sandbox / Tải thẻ khoe).
2. **Thanh Hợp Thể (`Fusion Meter`) ngay trong trận:**
   - Thanh `0 → 100%` tích dần khi gây sát thương, nhận sát thương hoặc tung chiêu.
   - Khi chạm `100%`: **dừng hình điện ảnh `0,45 s` + chớp sáng + đổi tên ghép** trên thanh máu, mèo phình to `+15%`, khoác bộ nhận diện của Con Phụ, và **tung được 1 Chiêu Chữ Ký (Fusion Signature)** của Con Phụ (tái sử dụng thẳng logic đã có trong `SIM`, cân giảm hệ số cho vừa tầm Odyssey).
3. **Ghép hình tự động Con Chính + Con Phụ (không cần vẽ hàng nghìn sprite):**
   - Dùng cơ chế lớp mô-đun (giống `acc` + `aura` + `rim` hiện có): ảnh mèo người chơi nằm lớp chính; Con Phụ phủ lên **1 phụ kiện đặc trưng + 1 hào quang/tông màu + tên ghép tự động (`<Tiền tố> <Tên mèo>`)**.
   - **11 dạng Hợp Thể mẫu với dàn mèo gốc (`ORIG`):**

| Con Phụ (`ORIG`) | Tên ghép mẫu | Lớp hình ghép (mô-đun) | Chiêu Chữ Ký khi đầy Thanh Hợp Thể |
|---|---|---|---|
| `sam` (Samurai Cheems) | **Samurai `<Tên>`** | Nón lá + kiếm + hào quang lửa | Chém 1 lần **Quạt Kiếm / Tam Ảnh** |
| `larry` (Evil Larry) | **Evil `<Tên>`** | Viền tím tối + bộ xương bay quanh | Gọi 1 đợt **Bone Rush** 2 bộ xương |
| `mew` (Mewing Cat) | **Mewing `<Tên>`** | Mắt sáng + tia sét aura | Quét ngắn **Aura Gaze** laser 0,8 s |
| `giga` (Giga Cat) | **Giga `<Tên>`** | Viền bạch kim + bóng to dần | Tăng kích thước + 1 cú **Quật Siêu Nảy** |
| `ban` (Banana Cat) | **Banana `<Tên>`** | Vỏ chuối + vũng nước mắt | Tung 1 đợt **Cry Flood** sóng nước mắt |
| `huh` (Huh Cat) | **Alien `<Tên>`** | Đĩa bay UFO lơ lửng trên đầu | Bắn 1 tia **Alien Laser** khoá hướng |
| `clap` (Clap Cat) | **Clap `<Tên>`** | Bàn tay vỗ + hào quang vàng | Gồng nhanh 1 cú **Vỗ Hất Văng** |
| `pop` (Pop Cat) | **Pop `<Tên>`** | Viền bong bóng + hiệu ứng pop | Thổi **Bong Bóng Khổng Lồ** nổ văng |
| `nin` (Ninja Cat) | **Ninja `<Tên>`** | Băng đô ninja + khói thế thân | Ném **Phi Tiêu Độc + Lao Trảm** |
| `oiia` (OIIA Cat) | **OIIA `<Tên>`** | Vòng gạch xoay quanh thân | Tạo **2 Bản Sao Xoay** quét vòng |
| `gch` (Giga Cheems) | **Giga Samurai `<Tên>`** | Kiếm lửa + hào quang đen trắng | Chém **Đoạn Không** rút gọn kèm chớp đen trắng |

4. **Sổ Tay Hợp Thể (`Fusion Bestiary`) & Tải thẻ khoe:**
   - Mỗi lần hợp thể thành công với một Con Phụ mới → mở sáng trong **Sổ Tay Hợp Thể (`11` ô)** và cho bấm **Tải ảnh thẻ Hợp Thể** (vd: ảnh thẻ *Samurai Miu* hay *Evil Miu*) để người chơi chia sẻ lên mạng xã hội / Discord / YouTube.
   - *(Mở rộng về sau: cho phép hợp thể 2 mèo tự tạo của chính người chơi — lấy ô Tấn công của con A + ô Hộ thân của con B + ghép tên A+B.)*

---

## 4. Tóm tắt 4 chế độ còn lại

### 4.1. Sàn Kèo Tự Do (`Sandbox X vs Y`)
- Hai ô chọn Đấu sĩ Trái vs Đấu sĩ Phải: chọn bất kỳ con nào trong **11 mèo gốc**, **mèo của mình**, hoặc **nhập mã `CAT-...` của bạn bè**.
- Điều khiển: `Đấu 1 trận`, `Tua x2`, `Đấu 10 trận (xem tỷ lệ thắng)` (chạy nền bằng Web Worker có sẵn của `settle()`).
- Có nút chia sẻ nhanh link kèo: `?vs=sam,gch` (mở lên xem ngay Samurai Cheems vs Giga Cheems!).

### 4.2. Leo Chuỗi Online (`Arena Streak` — 3 Tim)
- Yêu cầu mèo tự tạo **đã được duyệt** (giữ nguyên luật duyệt từ `CLAUDE.md`).
- Mỗi Run có **3 Tim**, mục tiêu đạt **10 Thắng** (hoặc đánh vô tận sau mốc 10 để phá kỷ lục).
- Ghép cặp từ D1 theo số trận thắng gần nhau (`wins ≈ 0..2`, `3..5`, `6+`).
- Giữa các trận (khi mất tim), được phép vào Xưởng chỉnh chỉ số/chiêu (không đổi ảnh/tên nên không mất duyệt).
- Lưu `best_streak` lên D1 để hiện **Bảng Xếp Hạng Tuần** (Top 20 kèm ảnh mèo + phụ kiện + hào quang + câu gáy).

### 4.3. Giải Đấu 8 Mèo (`8-Cat Tournament`)
- Nhánh loại trực tiếp 8 con: mèo của bạn + 7 đối thủ (trộn mèo online đã duyệt + mèo gốc ngang tầm).
- Màn hình hiển thị **Sơ đồ nhánh 8 con**: các trận không có bạn chạy mô phỏng nhanh ra kết quả (có nút bấm "Xem lại trận này" nếu tò mò).
- Sau Tứ kết và Bán kết: chọn **1 trong 3 thẻ Buff nhẹ** cho giải. Vô địch 3 trận nhận Cúp vàng + cộng `trophies` trên Thẻ mèo.

### 4.4. Vực Sâu Tuần (`Weekly Abyss` — Săn Vé Lên Video)
- Cấu hình 1 object JSON nhỏ từ server (hoặc file tĩnh cập nhật mỗi tuần): `weekId`, `title`, `ruleMod` (luật dị của tuần: *Siêu Nảy*, *Máu Giấy x3 sát thương*, *2v1 Boss*, *Cấm 3 chiêu*), `targetBoss`.
- Người chơi dùng mèo đã duyệt tham gia, server D1 ghi **Top thời gian hạ Boss nhanh nhất / điểm cao nhất tuần**.
- Cuối tuần chủ dự án bốc Top 1–3 từ trang `/admin` để quay thành Short mới trên `@CatMemeArena`.

---

## 5. Lộ trình triển khai từng bước

> Quy ước: hoàn thành bước nào thì cập nhật cột **Trạng thái**, chạy `python tools/smoke_test.py` (desktop + `--mobile`), xem ảnh chụp kiểm tra rồi mới sang bước kế tiếp.

| Bước | Tên bước | Nội dung cụ thể | File chính | Lệnh `CMDS` mới | Xong khi | Trạng thái |
|---|---|---|---|---|---|---|
| **M0** | **Chuẩn hoá lớp `runMods` trong `SIM` + Song ngữ EN/VI nền** | Thêm tham số tùy chọn `mods` (buff/curse/fusion) vào `SIM` mà **không đổi kết quả** khi `mods = null`; tạo khung từ điển EN/VI (mặc định EN cho khách quốc tế, nút đổi VI) | `src/run_mods.js`, `src/i18n.js`, `index.html` | `set_lang` | `smoke_test.py` PASS 100%, trận kiểm tra chuẩn `CAT-4MN-5W0G` và `Pop vs Clap` ra **đúng y nguyên** kết quả cũ; chuyển EN/VI sạch mọi màn chính | `[x]` Xong 2026-12-02 |
| **M1** | **Sàn Kèo Tự Do (`Sandbox X vs Y`) + Link `?vs=a,b`** | Màn chọn 2 đấu sĩ bất kỳ (11 mèo gốc + mèo mình + mã), nút Tua x2, nút Đấu 10 trận hiện % thắng, hỗ trợ link `?vs=sam,gch` mở thẳng kèo; ưu tiên **Samurai Cheems** đầu danh sách | `src/sandbox.js`, `src/i18n.js`, `index.html` | `open_sandbox`, `sandbox_pick`, `sandbox_fight`, `sandbox_sim10`, `sandbox_link` | Chọn Samurai Cheems vs Giga Cheems đấu mượt cả 3D và `?gl=0`; `?vs=sam,gch` mở là đấu trong 1 chạm; smoke test PASS | `[x]` Xong 2026-12-02 |
| **M2** | **Lõi `Cat Odyssey` (10 ải + 2 Tim + Shop 18 Thẻ Đột Biến + Reroll)** | Xây vòng lặp Run 10 ải (và chế độ nhanh 5 ải), lưu trạng thái Run ở `localStorage`, Shop chọn 1/3 thẻ + Reroll, áp `runMods` vào `SIM`, hiện thẻ đang có trong trận, thưởng Xu + Huy hiệu diệt Boss | `src/odyssey.js`, `src/run_mods.js`, `index.html` | `ody_open`, `ody_start`, `ody_fight`, `ody_pick_card`, `ody_reroll`, `ody_abandon`, `ody_state` | Chơi được trọn luồng bằng `CMDS`: qua ải, nhặt thẻ, reroll, kiểm tra thẻ đột biến thật sự đổi chỉ số/chiêu trong trận, không ảnh hưởng trận thường | `[x]` Xong 2026-12-02 |
| **E1** | **Kinh tế mở khoá dần, siết xu & Gift Code (`docs/ECONOMY.md`)** | Khoá 8 mèo sao kênh (`120–900 xu`, giảm ~40% khi hạ trong Odyssey; Giga Cheems mở miễn phí khi phá đảo 10 ải), khoá 9 chiêu nâng cao (`80–200 xu`, tự bật trên domain public / `?econ=strict`), trần `80 xu/ngày` đấu thường (`12/5 xu`), chống farm Odyssey, phí tạo mèo mới `40 xu` sau lượt miễn phí ngày, ô nhập Gift Code trong Shop | `src/progression.js`, `docs/ECONOMY.md`, `index.html`, `src/odyssey.js`, `src/sandbox.js` | `unlock_cat`, `unlock_skill`, `redeem_code`, `set_econ_mode`, `econ_state` | Test tự động xác minh khoá 8 mèo, đổi Gift Code 1 lần, trần `80 xu/ngày`, chế độ khoá chiêu nâng cao, `smoke_test.py` PASS 100% | `[x]` Xong 2026-12-03 |
| **M3a** | **Hợp Thể Chiêu (`10 Synergy`) + Sổ Tay Công Thức (`???`)** | Cài 10 công thức Hợp Thể (`atk + def`) kích hoạt trong Odyssey, thêm VFX nhận diện ở `stage3d.js` và bản 2D, màn Sổ Tay hiện `???` và mở sáng khi khám phá | `index.html`, `src/stage3d.js` | `open_codex` | Test tự động xác minh ít nhất 3 công thức Hợp Thể kích hoạt đúng hiệu ứng trong `SIM` và mở khoá trong Sổ Tay | `[ ]` Chưa làm |
| **M3b** | **Hợp Thể Mèo giữa trận (`Cat Fusion` kiểu *Cassette Beasts*)** | Thanh Hợp Thể `0..100%` trong trận Odyssey, dừng hình biến hình `0,45 s`, ghép lớp hình mô-đun Con Chính + Con Phụ (11 dạng `ORIG`), tự ghép tên, tung Chiêu Chữ Ký, Sổ Tay Hợp Thể + tải ảnh thẻ Hợp Thể | `index.html`, `src/stage3d.js`, `assets/acc/` | `ody_pick_partner`, `open_fusion_dex`, `export_fusion_card` | Test tự động xác minh thanh Fusion đầy kích hoạt biến hình + Chiêu Chữ Ký trong `SIM`, mở ô Sổ Tay Hợp Thể và xuất được PNG thẻ ghép không lỗi ở cả 3D và `?gl=0` | `[ ]` Chưa làm |
| **M4** | **Lời Nguyền Luyện Ngục (`8 Curses`) + Buff Mở Màn + Chọn Buff Sandbox** | Thêm chế độ **Luyện Ngục (Purgatory)** chọn 1/3 Lời Nguyền (nhân hệ số xu tới x2,5), chọn Buff mở màn ngay trước Ải 1 ở Odyssey, bộ chọn Buff & Luật sân tự do trong Sandbox, vẽ vòng cảnh báo Thiên Thạch & Khiên ảo trên lớp phủ 3D/2D | `src/run_mods.js`, `src/odyssey.js`, `src/sandbox.js`, `index.html` | `ody_pick_curse`, `sandbox_buffs` | Chọn buff mở màn + lời nguyền áp đúng vào `SIM`, hệ số thưởng nhân chuẩn, hiệu ứng Thiên thạch & Khiên ảo hiển thị rõ trên sân 3D/2D, `smoke_test.py` PASS 100% | `[x]` Xong 2026-12-03 |
| **M5** | **Leo Chuỗi Online (`Arena Streak` 3 Tim) + Bảng Xếp Hạng D1** | Mở rộng API `functions/` và bảng D1 lưu Run 3 Tim, `best_streak`, điểm Odyssey cao nhất tuần, Bảng Xếp Hạng Top 20 hiển thị đủ ảnh + phụ kiện + hào quang + câu gáy | `functions/`, `index.html`, `tools/serve.py` | `streak_start`, `streak_fight`, `open_leaderboard` | Test tự động trên `wrangler pages dev` + `serve.py`: chỉ mèo đã duyệt mới vào Streak, thua 3 tim kết thúc Run, BXH hiển thị đúng Top và không lộ ảnh chưa duyệt | `[ ]` Chưa làm |
| **M6** | **Giải Đấu 8 Mèo (`8-Cat Tournament`) & Vực Sâu Tuần (`Weekly Abyss`)** | Màn sơ đồ nhánh 8 con (chạy nhanh nhánh khác + xem lại), chế độ Sự kiện tuần đọc cấu hình luật dị + lọc Top lên video trong `/admin` | `index.html`, `functions/`, `tools/admin.html` | `tourney_start`, `tourney_next`, `open_weekly` | Hoàn thành trọn 1 giải 8 con trong smoke test; sự kiện tuần ghi nhận thành tích vào D1 và xem được trong `/admin` | `[ ]` Chưa làm |

---

## 6. Thứ tự thực chiến khuyên dùng (gắn với kéo user từ `@CatMemeArena`)

- **Cột mốc ra mắt sớm (kéo đợt traffic đầu tiên từ Shorts):** Xong **M0 + M1 + M2** (Song ngữ EN/VI + Sandbox X vs Y + Cat Odyssey 10 ải có Thẻ Đột Biến) + gắn đo lường cơ bản → **Deploy lên Cloudflare Pages và thả link trên `@CatMemeArena` ngay** để đo chỉ số D1 và tỷ lệ từ Shorts → Web.
- **Cột mốc tăng nghiện & tạo viral tuần 2:** Đẩy tiếp **M3a + M3b + M4** (Hợp Thể Chiêu + **Hợp Thể Mèo kiểu Cassette Beasts** + Luyện Ngục) → tạo ngay cớ đăng Short siêu hút view (*"Fuse YOUR Cat with Samurai Cheems! New Fusion & Purgatory Mode!"*).
- **Cột mốc cộng đồng & kiếm tiền:** Đẩy **M5 + M6** (Leo Chuỗi Online + BXH + Giải 8 Mèo + Vực Sâu Tuần) → lúc này đã có bảng xếp hạng và vòng lặp lên video, mở thêm ô lưu mèo & gói tiện ích/ủng hộ sẽ có động lực chi trả rõ ràng.
- **Món bán chạy rút từ đối thủ Ball Fight (Roblox — *Ball VS Ball*, *Untitled Ball Game*, *Blade Ball*):** bổ sung nhóm **Hiệu ứng Nổ K.O. (`K.O. Explosions`)** vẽ bằng `src/stage3d.js` vào Cửa hàng (sướng mắt hơn viền sticker vì cả hai bên đều thấy lúc kết liễu) + gói **VIP / Supporter** (x2 Xu, thêm ô lưu mèo, hiệu ứng K.O. riêng, khung tên trên BXH) — giữ nguyên nguyên tắc không Pay-to-Win.

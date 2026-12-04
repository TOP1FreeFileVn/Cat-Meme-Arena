# Hệ thống chiêu và nội tại (thiết kế 2026-12-04; đợt 1 đã làm cùng ngày)

Chủ dự án 2026-12-04: "cái mình aim 70% phải là hệ thống custom skill lẫn nội tại phải làm thật sự hay bạn nên đi học các skill hay ở thể loại
này kết hợp với gemini". Giữ chân người chơi bằng hai chế độ đã có: Kèo tự do (`src/sandbox.js`) và Hành trình (`src/odyssey.js`).

Trạng thái: chủ dự án 2026-12-04 "làm đợt 1 nội tại đi nhớ chỉnh chu mọi thứ hiệu ứng sfx thì eleven lab có rồi". Đợt 1 (Mài vuốt, Bật tường, Ép góc,
Lột xác) đã có trong game; chi tiết ở mục 7. Đợt 2 (Nhử mồi, Dồn nén, Vợt bóng, Đánh dấu) chưa làm.

## 1. Bộ chiêu hiện tại yếu ở đâu

17 chiêu (10 Tấn công, 7 Hộ thân) đều chạy theo đồng hồ cố định. Bốn điểm yếu:

1. Trong trận không có gì thay đổi: không lớn dần, không đổi giai đoạn.
2. Hai ô không liên quan gì đến nhau.
3. Nhiều chiêu Hộ thân chỉ là con số (giảm 30%, hồi 14 máu, né 22%). Vì mọi mèo bị ép về cùng lực chiến, con số bị trừ ngược vào chỉ số
   nên người xem không thấy gì.
4. Không chiêu nào phản ứng với sân: nảy tường, đối thủ ra chiêu, tường ép.

Luật của 17 chiêu này không đổi (chủ dự án 2026-11-30). Phần mới nằm ở ô thứ ba.

## 2. Học được gì

| Nguồn | Điều học | Độ chắc |
|---|---|---|
| Earclacks, Weapon Ball Battles | Mỗi lần trúng là mạnh lên, thấy ngay trên vũ khí: kiếm +1 sát thương mỗi nhát và đỏ dần, cung thêm 1 mũi tên, lưỡi hái cộng dồn độc. Vũ khí chạm vũ khí là đỡ đòn: cả hai bật ra, và đòn bị đỡ không được cộng điểm. | Đã đọc wiki (4 trang vũ khí) |
| Brawl Stars, star power | Nội tại hay là nội tại đổi cách chơi, không phải cộng chỉ số. | Bài tổng hợp, không đọc được bảng số |
| Backpack Battles, Super Auto Pets | Ô này gom điểm, ô kia xả điểm. Thua thiệt (mất máu, hụt đòn) cũng phải thành nguyên liệu. | Từ Gemini và hiểu biết chung, chưa đọc nguồn |
| CATS | Đẩy, lật, ép vào tường: địa hình là vũ khí. | Từ Gemini, chưa đọc nguồn |
| Vampire Survivors | Giữa trận biến hình một lần, người xem thấy rõ "hiệp hai". | Hiểu biết chung |

Gemini neon xhigh phản biện 12 nội tại tôi nháp: bỏ 8, sửa 4. Lý do bỏ nhiều nhất: "chỉ là con số nên bị cân lực chiến xoá mất" (hút máu,
+30% khi tường ép, +50% tốc 5 giây đầu) và "chết với 7 trên 10 chiêu Tấn công" (kéo dài bẫy trên sân). Một lỗi nặng nó bắt được: "đòn bị
Khiên chặn thì đòn sau x2" sẽ thành x2 vĩnh viễn vì Khiên luôn bật.

## 3. Nguyên tắc cho nội tại

- Một nội tại = một sự kiện vật lý của trận (nảy tường, va chạm, hụt đòn, mất máu) kích một hiệu ứng nhìn thấy được.
- Không cộng chỉ số trơn. Phải đổi cách con mèo di chuyển hoặc ra đòn.
- Giữ quy tắc của `../catmeme/docs/skill_design.md`: không tự trúng; đòn nhắm phải gồng và báo hiệu né được; hụt phải trả giá thấy được;
  đòn lớn đi đủ gồng → báo hiệu → ra đòn → dư âm.
- Dùng được với mọi chiêu Tấn công, không chỉ vài chiêu.
- Không cần cân tay: `settle()` đo trận thật rồi trừ vào chỉ số. Chỉ cần tránh cặp đấu 0% / 100%.

## 4. Ô thứ ba: Nội tại (chọn một, hoặc bỏ trống)

| # | Tên | Kích hoạt → hiệu ứng | Hụt thì | Người xem thấy |
|---|---|---|---|---|
| 1 | Mài vuốt | Mỗi va chạm trúng +6% sát thương, tối đa +60%. Bị choáng hoặc bị hất vào tường thì mất nửa. | (không có đòn nhắm) | Vạch trên viền mèo dày dần |
| 2 | Bật tường | Nảy tường 3 lần liền mà chưa chạm ai → thu mình 0,4 giây, lao tới chỗ đối thủ đang đứng: x2,2 và hất văng. | Đâm tường, choáng 0,6 giây | 3 vạch viền, đường ngắm, cú đâm hoặc quay mòng mòng |
| 3 | Nhử mồi | Đối thủ đánh hụt (bị né, bị tàng hình, chiêu trượt) → 2,5 giây Săn: nhanh hơn 35%, va chạm kế x1,8 và hất văng. | Hết Săn mà chưa chạm: chậm 25% trong 1,5 giây | Cụp tai lao nhanh, hoặc thở dốc |
| 4 | Ép góc | Chạy 2,2 giây không dính đòn → va chạm kế hất rất mạnh; đối thủ đập tường mất 9% máu tối đa, đập tường gai mất gấp đôi. | Bị đánh trúng lúc đang gồng: tự bật lùi | Vệt tốc độ sau lưng, cú đập tường |
| 5 | Lột xác | Một lần, khi còn dưới 50% máu: thu mình 0,5 giây, toả sóng đẩy lùi, rồi sang dạng hai: nhỏ hơn 15%, nhanh hơn 25%, chiêu hồi nhanh hơn 25%, nhưng nhận thêm 20% sát thương. | (cái giá nằm trong dạng hai) | Con mèo nhỏ lại và nhanh hẳn |
| 6 | Dồn nén | Cứ mỗi 35% máu tối đa bị mất, được hồi, được chặn hay né → vẽ một hình quạt báo trước 0,5 giây rồi nổ hất văng. | Nổ trượt: choáng 0,6 giây | Thanh viền đầy dần, hình quạt trên sân |
| 7 | Vợt bóng | Mỗi lần nảy tường thứ 3 → 1 giây Đỡ: đánh bật phi tiêu, cuộn len, búi lông về phía người ném (x1,5); kẻ húc hay vồ vào thì bị bật ra. | Đỡ hụt: chậm 20% trong 1,5 giây | Viền dày lên, tiếng "ping", vật bay ngược lại |
| 8 | Đánh dấu | Chiêu Tấn công trúng (chiêu va chạm thì mỗi 2 lần) → đối thủ bị đánh dấu 3,5 giây; va chạm kế làm nổ dấu: x1,75, hất văng, chiêu hồi nhanh 1,5 giây. | Dấu hết hạn: đối thủ hồi 6% máu | Dấu X và vòng co dần trên đối thủ |

Dự bị: Quá nhiệt (đánh liên tục cộng 4 nấc tốc độ, nấc 4 x2 rồi kiệt sức 0,8 giây).

Nguồn gốc: 1 từ kiếm của Earclacks; 7 từ luật đỡ đòn của Earclacks; 2, 3, 4, 5, 6, 8 do Gemini đề xuất, tôi giữ vì khớp nguyên tắc ở mục 3.

Bộ ba đáng thử (Gemini): Búi lông + Ngủ hồi máu + Dồn nén (hồi máu nạp đạn, vũng dính giữ chân); Húc + Tàng hình + Ép góc (tàng hình che
lúc gồng, húc ra là đập tường gai); Vồ + Nhanh nhẹn + Nhử mồi (né là kích Săn, vồ làm choáng để kịp chạm).

## 5. Hiển thị trên con mèo 70 px (không quầng sáng)

- Chiêu Tấn công vẽ trên mặt sân. Chiêu Hộ thân đổi thân mèo. Nội tại giữ riêng phần viền và dáng.
- Điểm cộng dồn là 2 đến 4 vạch đậm trên viền, không dùng số (số nhoè khi mèo chạy nhanh).
- Báo hiệu bằng dáng (co người, cụp tai, nhỏ lại), không bằng độ sáng.
- Lúc nội tại ra đòn: đứng hình 40 ms.

## 6. Việc phải làm khi được duyệt

1. Luật trong khối SIM, cùng với hook đã có của `src/run_mods.js` (`preHurt`, `postHurt`, `onCast`, `onSkillHit`, sự kiện `wall`, `whiff`).
2. Lệnh `set_passive` trong `CMDS`; ô thứ ba ở xưởng và ô thứ năm ở gara Sảnh.
3. Mã chia sẻ: thêm một ký tự cho nội tại (mã hiện đã dùng hết 30 bit); mã cũ vẫn đọc được.
4. Lực chiến: thêm nội tại vào `tools/fit_cat_power.py`, rồi `fit_pset.py`, `fit_league.py`. Đối thủ leo giải từ giải 2 có nội tại.
5. Hình: hiệu ứng ở cả three.js và lớp 2D, đo chói bằng `tools/glare_probe.py`; 8 icon phong cách C.
6. Giá xu: 3 nội tại miễn phí, 5 mở bằng xu (không đổi lực chiến vì đã cân).
7. Bài thử: mỗi nội tại kích được, hụt thì trả giá, mọi bộ ba nằm trong 950 đến 1050, không cặp đấu nào 0% / 100%.

Đề xuất làm theo đợt: đợt 1 gồm Mài vuốt, Bật tường, Ép góc, Lột xác (dễ thấy nhất, hợp tường ép); đợt 2 gồm bốn cái còn lại.

Để sau, cần chủ dự án quyết riêng: biến thể cho chiêu Tấn công (10 "đột biến" của Hành trình đã có sẵn luật trong SIM, ví dụ Mưa phi tiêu,
Len nảy 6 lần). Nếu cho mèo tự làm lắp tự do thì phần thưởng của Hành trình mất giá.

## 7. Đợt 1 đã làm (2026-12-04)

| Nội tại | Mã | Luật đã cài (hằng số `PAS` trong `index.html`) | Người xem thấy | Giá |
|---|---|---|---|---|
| Mài vuốt | `whet` | Va chạm trúng +1 nấc (6% sát thương mỗi nấc, tối đa 10). Bị choáng hoặc bị hất vào tường: còn một nửa. | 5 móng dưới thanh máu vàng dần, tay to dần, tay xoa vào nhau mỗi lần lên nấc | Miễn phí |
| Bật tường | `rico` | 3 lần nảy tường liền mà chưa chạm đối thủ → thu mình 0,4 s (0,25 s đầu ngắm theo, 0,15 s cuối khoá hướng) → lao 640 px/s. Trúng: x2,2 và hất văng. Trượt: đâm tường, choáng 0,6 s. | 3 chấm đếm, đường ngắm nét đứt rồi nét liền đỏ, tay chống đất rồi chĩa ra trước; trượt thì sao quay trên đầu, tay ôm đầu, tường nứt | Miễn phí |
| Ép góc | `corner` | 2,2 s không dính đòn → va chạm kế hất 620 px/s; trong 1,3 s nếu đập tường thì mất 9% máu tối đa (tường gai: 18%). Dính đòn là gồng lại từ đầu; đã gồng xong mà dính đòn từ xa thì tự bật lùi. | Thanh gồng dưới thanh máu, đầy thì đỏ; hai nắm tay chĩa ra, ba vệt gió sau lưng; tường nứt, vụn gạch | 140 xu |
| Lột xác | `molt` | Một lần, dưới 50% máu: thu mình 0,5 s, sóng đẩy lùi (không sát thương), rồi nhỏ 15%, nhanh 25%, chiêu hồi nhanh 25%, nhận thêm 20% sát thương. | Nấc 50% trên thanh máu, vết nứt lan trên thân, vỏ xám tách đôi, con mèo nhỏ lại hẳn | 180 xu |

Số đo ở cùng chỉ số (30/30/30), 96 trận mỗi nội tại, trước khi hệ lực chiến trừ chỉ số: không nội tại thắng 55%; Mài vuốt 73%; Bật tường 87%
(lao 2,9 lần mỗi trận, trúng 55%); Ép góc 76% (ra đòn 2,2 lần, 86% lần đập được tường); Lột xác 52%. Hệ số lực chiến: x1,20 / x1,54 / x1,30 / x1,05
(`tools/fit_passive_power.py`), sau đó `settle()` đo trận thật như mọi chiêu.

Cách làm để không đụng luật cũ: nội tại nằm trong `cfg.skills` như một chiêu thuộc ô `pas`; luật gói trong `pasTick`, `pasSlam`, `pasContact` và vài dòng có ghi chú
trong `hurt` / `step`; không dùng bộ số ngẫu nhiên. `tools/sim_digest.py` so 204 trận của mèo không có nội tại với bản chụp trước khi sửa: phải giống hệt.

Khác bản thiết kế ở mục 4: (1) Bật tường ngắm theo đối thủ 0,25 s đầu rồi mới khoá hướng (khoá ngay từ đầu thì gần như luôn trượt); (2) nấc Mài vuốt hiện bằng 5 móng dưới
thanh máu thay vì vạch trên viền (viền sticker trắng, vạch khó thấy); (3) giá: 2 miễn phí, 2 bằng xu.

Chưa làm: đối thủ Hành trình và Kèo tự do chưa dùng nội tại; nội tại chưa có trong 8 "kiểu chọn nhanh" theo ý tưởng; chưa đo chói bằng `glare_probe.py` (công cụ đó chỉ chạy mèo có sẵn).

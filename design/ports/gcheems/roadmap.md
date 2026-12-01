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

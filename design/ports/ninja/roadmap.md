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

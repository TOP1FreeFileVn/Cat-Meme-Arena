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

- 2026-12-01: **OIIA Cat** mang từ game Godot sang (`fighters/oiia_cat.tres`, `scripts/skills/oiia.gd`, hình vẽ theo `scripts/oiia_replay_fx.gd`).
  Số chép nguyên: máu 1000, tốc độ 430, bán kính 100 (x1,15 x KS). Chiêu tự chọn theo đúng thứ tự gốc: Lây xoay (có bản sao ≥ 0,8 s tuổi và địch
  cách nó < 260) > Xoay gần (địch < 340) > Phân thân. Xoay gần: vòng 230, gồng 0,7 s, xoay 0,32 s, 132 (x1,2 = 158,4). Phân thân: xoay 0,45 s,
  3 bản sao cách 500, lệch 0,8 rad, trong sân thu vào 103 px, không gây sát thương, nghỉ 3 s. Lây xoay: vòng 230 ở bản sao, gồng 0,95 s, xoay 0,38 s,
  274 (x1,2 = 328,8), chính OIIA xoay theo (vòng 230). Mỗi lần xoay, mọi bản sao đủ tuổi xoay theo dưới vòng đỏ 160; mỗi chiêu chỉ trúng một lần.
  Nghỉ giữa chiêu 0,355 s; khoá từng chiêu 0,533 s (Lây xoay x5/3); bắt đầu trận chờ 0,45 s. Bản sao vĩnh viễn, tối đa 4 (echo_limit 4 của bản gốc,
  câu giới thiệu gốc ghi "không giới hạn" là cũ). Xoay gần xong để lại một bản sao ở chỗ đứng. Hụt không tự choáng (Arena.MISS_STUN tắt ở bản gốc).
  Địch thấy vòng đỏ thì lách ra như Telegraph.escape gốc (64 điểm quanh vòng, độ bẻ lái 3/s).
  Lực chiến đo: **1130** (luồng nền = trên trang). Thắng 0-3/10 trước Pop, Clap, Giga, Samurai và một mèo tự tạo trong `design/ports/oiia/check.py`.
  Khác bản gốc: (1) không có tiếng: bài OIIA (`assets/cats/oiia_cat.ogg`, đoạn 0,39 s và 3,2 s) không có hồ sơ nguồn nên không chép; chỉ dùng
  `charge` và `wall_tap` đã có; (2) hất văng khi trúng dùng kiểu chung của bản web (kb 0,4 s, hướng ra xa mèo OIIA) thay cho Fighter.knock;
  (3) đường thoát khi không có điểm thoát quanh vòng (bản gốc dò viền sân) bị bỏ; (4) phần nhìn: ảnh bản sao nhuộm màu bằng canvas, vòng gạch,
  cung vàng xoay, chấm đầu cung, vệt bay ra, ba bóng quay quanh địch khi Lây xoay trúng: vẽ bằng three.js (`GL.oiiaDraw`, `OIIA_FX`) và bản 2D
  (`oiiaPaint`) từ cùng một danh sách `oiiaLook`; vòng toả 0,3 s khi xoay (`GL.oiiaRing`). Mèo chạy vòng 24 khung cast, nhanh dần tới x4 khi gồng.
  Rủi ro bản quyền: medium. Kiểm tra: `python design/ports/oiia/check.py`, ảnh `design/ports/oiia/shots.py`.

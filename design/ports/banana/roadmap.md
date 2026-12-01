- **Banana Cat** (xong): máu 1000, tốc độ 440, bán kính 72 (x1,15 x 0,4). Chép `scripts/skills/tears.gd` và `cry_wave.gd`: cứ 0,35 s để lại
  một vũng nước mắt (bán kính 90, +0,3 mỗi lần trúng, tối đa 110; sống 4 s; tối đa 10 vũng); đối thủ đứng trong vũng (tâm cách vũng ≤ bán kính
  vũng + nửa bán kính mèo) chậm 30% và mất 10 máu mỗi 0,25 s (cả hai tắt lúc Banana gồng sóng). CRY FLOOD mở ở 3 s rồi cứ 6 s: gồng 0,5 s
  (đứng yên), ngắm chỗ đối thủ sắp tới (vị trí + vận tốc x (0,5 + thời gian bay) x 0,65), tung bức sóng rộng 350, dài 180, 950 px/s, sống
  1,35 s, 225 máu, trúng một lần, đẩy 75 dọc hướng sóng; tung xong gom hết vũng. NỖI BUỒN 0..100: +0,25 mỗi máu mất, +20 mỗi lần sóng trượt;
  buồn hơn thì vũng to hơn (tới +40%) và rơi dày hơn (tới 43%). Đầy thì BAWLING: hai làn đỏ 0,9 s (rộng 64 + 30) rồi hai tia nước mắt từ hai
  mắt quét ngược chiều nhau 45°/s trong 4,5 s, bắt đầu lệch ±0,45 rad quanh hướng đối thủ, dài tới tường; mỗi 0,2 s tia chạm thì 40 máu và đẩy
  45 dọc tia, tia làm ướt sàn chỗ nó rơi (330 px từ mắt); trong lúc khóc Banana chỉ nhận nửa sát thương. Khóc xong: nỗi buồn về 0 và tung ngay
  một CRY FLOOD x2 sát thương, rộng hơn 30%. Bị choáng thì huỷ sóng đang gồng và dừng khóc. Mọi sát thương x1,2 (12 / 270 / 540 / 48). Lực chiến
  đo được 1656 (cao nhất trong các mèo có sẵn; số chép đúng bản gốc, không chỉnh).
  Khác bản gốc: KHÔNG chép tiếng khóc (`assets/cats/banana_cat.ogg`, không rõ nguồn); 3 tiếng nước CC0 (rubberduck, OpenGameArt) chép nguyên.
  Vệt nước nối các vũng (`cry_trail_visual.gd`) và ảnh sóng biển thật (`cry_wave_visual.gd`) không mang sang: vũng, sóng và tia vẽ bằng shader
  three.js (bản 2D `?gl=0` vẽ bằng canvas, vũng nằm dưới mèo). Lực đẩy chung của bản gốc khi trúng đòn to (Arena.knock) làm giống Evil Larry
  (đối thủ chạy nhanh 0,4 s theo hướng bị đẩy). Đối thủ thấy làn đỏ thì lách ra (bản gốc: AI tránh vùng cảnh báo).

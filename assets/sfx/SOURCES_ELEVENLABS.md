# Âm thanh tạo bằng ElevenLabs

Chủ dự án 2026-12-04: "sfx thì eleven lab có rồi". Tạo bằng ElevenLabs Sound Effects API qua `tools/gen_sfx.py` (khoá của chủ dự án, đọc từ biến môi trường).
Quyền dùng thương mại phụ thuộc gói của tài khoản ElevenLabs (gói trả phí được dùng thương mại; gói miễn phí thì không và phải ghi công). Chủ dự án xác nhận 2026-12-04: gói của tài khoản có quyền dùng thương mại.
Xử lý sau: cắt lặng hai đầu, chuẩn đỉnh, mono 44,1 kHz, nén Ogg Vorbis. Bản gốc và lời nhắc ở `design/sfx/<tên>/`.

| File | Ngày | Lời nhắc | Dài (giây) | SHA-256 bản gốc (16 ký tự đầu) |
|---|---|---|---|---|
| `pas_corner_break.ogg` | 2026-12-04 | Short deflating fizzle and a power-down blip, cartoon game sound effect, dry, no reverb | 0.47 | 4df24579d0cbe947… |
| `pas_corner_hit.ogg` | 2026-12-04 | Huge cartoon punch impact with a deep bass thump and a whoosh, sending something flying, dry, no reverb | 0.53 | 839c09375dd45e65… |
| `pas_corner_ready.ogg` | 2026-12-04 | Short power-up click with a low rumble, a fist clenching and knuckles cracking, cartoon game sound effect, dry, no reverb | 0.38 | 1b8e20ea18d88754… |
| `pas_corner_slam.ogg` | 2026-12-04 | Body smashing into a brick wall, bricks cracking and small rubble falling, cartoon game sound effect, dry, no reverb | 0.88 | b66339c98806ec99… |
| `pas_molt_burst.ogg` | 2026-12-04 | Shell bursting open with a pop and a quick airy whoosh, light and bouncy, cartoon game sound effect, dry, no reverb | 0.8 | 50b7bbd839ea8b0e… |
| `pas_molt_start.ogg` | 2026-12-04 | Stretching and crackling, an eggshell slowly cracking with rising tension, cartoon game sound effect, dry, no reverb | 0.41 | 67a2c57520f39397… |
| `pas_rico_charge.ogg` | 2026-12-04 | Spring being compressed and wound up with rising pitch and a tension creak, cartoon game sound effect, dry, no reverb | 0.6 | e742d8754508cd2e… |
| `pas_rico_go.ogg` | 2026-12-04 | Fast cartoon whoosh launch, something small shooting off like a slingshot, dry, no reverb | 0.48 | 3aa68ab74c92640b… |
| `pas_rico_hit.ogg` | 2026-12-04 | Heavy cartoon body slam impact, punchy thud with a short comedic bonk, dry, no reverb | 0.6 | 7df1ca2f4a593791… |
| `pas_rico_miss.ogg` | 2026-12-04 | Cartoon crash face-first into a wall followed by a short dizzy wobble, comedic bonk, dry, no reverb | 0.88 | 1c01239673aadb7a… |
| `pas_rico_tick.ogg` | 2026-12-04 | One short clean rubber ball bounce, a single boing, loud and close, cartoon game sound effect, dry, no reverb | 0.48 | ad0e0c7641529bba… |
| `pas_whet_lose.ogg` | 2026-12-04 | Dull metal clank and crumble, a blade chipping and breaking apart, short cartoon game sound effect, dry, no reverb | 0.37 | 1fc391df0d002492… |
| `pas_whet_up.ogg` | 2026-12-04 | Short metallic blade sharpening scrape on a whetstone, one quick bright shing, cartoon game sound effect, dry, no reverb | 0.38 | 61c868087028a6a5… |

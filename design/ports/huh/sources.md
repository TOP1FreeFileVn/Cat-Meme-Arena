
## Huh Cat (`huh_*.wav`), chép 2026-12-01

11 file, đúng các tiếng `scripts/skills/huh.gd` của bản gốc phát, đổi tên thêm tiền tố `huh_`. Tất cả do **chính code của dự án gốc tạo ra**
(không phải bản ghi, không có tiếng của bên thứ ba); chép để giữ đúng tiếng của bản gốc, cùng ngoại lệ như các tiếng mèo có sẵn khác, không phải tiếng mới.

| File ở đây | File gốc | Tạo bằng (trong `../catmeme`) | Phát khi nào |
|---|---|---|---|
| `huh_flap.wav` | `sfx/kimono_flap.wav` | `tools/make_kimono_sfx.py` | Bò có cánh bay ra (−4 dB), thả đối thủ (−2 dB) |
| `huh_laser.wav` | `sfx/laser.wav` | `tools/make_sfx.py` | UFO tới (−6), bắt cóc (−2), vào phòng đĩa bay (0), Mèo Ngoài Hành Tinh bắn laser (0), ZEEP hiện ra (−6) |
| `huh_hum.wav` | `sfx/alien_ufo_hum.wav` | `tools/make_alien_sfx.py` | Tiếng đĩa bay (−9 dB), phát một lần khi UFO tới |
| `huh_charge.wav` | `sfx/void_charge.wav` | `tools/build_remaining_cats.py` (`sfx/void_charge.SOURCES.md`) | Gồng laser (−6 dB) |
| `huh_gnarp.wav`, `huh_zeep.wav`, `huh_glorp.wav`, `huh_zeepglorp.wav` | `sfx/alien_gnarp.wav`, `alien_zeep.wav`, `alien_glorp.wav`, `alien_zeep_glorp.wav` | `tools/make_alien_sfx.py` | Gồng laser, ZEEP, GLORP nổ, hoá Mèo Ngoài Hành Tinh |
| `huh_boing.wav`, `huh_trombone.wav` | `sfx/boing.wav`, `sfx/sad_trombone.wav` | `tools/make_sfx_funny.py` | Bò bổ nhào hụt; UFO bắt nhầm Huh |
| `huh_tick.wav` | `sfx/tick.wav` | `tools/make_sfx.py` | Laser khoá đường |

KHÔNG chép: tiếng "huh?" (`../catmeme/assets/cats/huh_cat.ogg`, chưa có hồ sơ nguồn) và `sfx/alien_room_loop.wav` (tiếng nền 8 giây trong
phòng đĩa bay; web chưa có trình phát lặp).

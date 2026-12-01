# assets/sfx/: âm thanh chép từ dự án quay Shorts

Chép nguyên từng byte từ `../catmeme` ngày 2026-11-30 bằng `tools/build_cat_frames.py` (danh sách, đường dẫn gốc, SHA-256 và dung lượng
ở `copied.json`). Chủ dự án yêu cầu mèo có sẵn phải có âm thanh như dự án gốc. Game phát đúng file và mức to nhỏ (dB) mà bản gốc dùng.
Hồ sơ nguồn gốc đầy đủ nằm ở dự án gốc; bảng dưới chỉ đường tới đó. Trước khi dùng cho mục đích khác, đọc lại hồ sơ gốc của đúng file.

| File ở đây | File gốc | Nguồn theo hồ sơ của dự án gốc | Phát khi nào |
|---|---|---|---|
| `pop.wav` | `sfx/pop.wav` | Tự tạo bằng code, `tools/make_sfx.py` (`sfx/CREDITS.md`) | Pop Cat bơm bóng (−7 dB) và bóng nổ (0 dB) |
| `boom.wav` | `sfx/boom.wav` | Tự tạo bằng code, `tools/make_sfx.py` | Bóng của Pop Cat to hơn 160 px thì nổ kèm tiếng này (−6 dB) |
| `bump.wav` | `sfx/bump.wav` | Tự tạo bằng code, `tools/make_sfx.py` | Hai con mèo va vào nhau |
| `hit.wav` | `sfx/hit.wav` | Tự tạo bằng code, `tools/make_sfx.py` (`sfx/CREDITS.md`) | Mèo mất máu (xem ghi chú bên dưới) |
| `ko.wav` | `sfx/ko.wav` | Tự tạo bằng code, `tools/make_sfx.py` | Hết giờ |
| `wall_tap.wav`, `wall_slam.wav` | `sfx/wall_tap.wav`, `sfx/wall_slam.wav` | Tự tạo bằng code, `tools/make_impact_sfx.py` | Chạm tường (−5 dB); bị hất vào tường |
| `impact_mid.wav`, `impact_heavy.wav` | `sfx/impact_mid.wav`, `sfx/impact_heavy.wav` | Tự tạo bằng code, `tools/make_impact_sfx.py` | Giga Cat quật (cấp 1 và 2; cấp 3 và 4) |
| `giga_meow2.wav`, `giga_meow3.wav`, `giga_meow4.wav` | `sfx/giga_meow2..4.wav` | Tạo bằng Bark (Suno, giấy phép MIT), `sfx/giga_meow.txt` | Giga Cat tiến hoá lên cấp 2, 3, 4 |
| `clap_cat_smack.wav`, `clap_cat_whiff.wav`, `clap_cat_clap4.wav`, `voice_clap.ogg` | `sfx/clap_cat_*.wav`, `assets/cats/clap_cat.ogg` | Cắt từ video meme gốc trên YouTube (`assets/cats/clap_cat/SOURCES.md`): âm thanh của bên thứ ba, chủ dự án chấp nhận rủi ro bị gỡ | Vỗ trúng, vỗ hụt, tiếng vỗ chậm khi đắc ý, đoạn vỗ mỉa |
| `cat_disappear.wav` | `sfx/cat_disappear.wav` | Tải từ bên ngoài (`sfx/CREDITS.md`, `sfx/cat_disappear.txt`, bản gốc ở `raw/cat_disappear/source.mp3`) | Mèo bị hạ |

Khác bản gốc: khi mèo mất máu, bản gốc phát tiếng "hurt" của Minecraft (tài sản của Mojang). Các file đó KHÔNG được chép sang đây; game
dùng `hit.wav` thay thế cho tới khi chủ dự án quyết định.

## Samurai Cheems (`sam_*.wav`), chép 2026-12-01

18 file từ `../catmeme/sfx/samurai_cheems/` (đúng các tiếng mà `samurai_cheems_audio.gd` của bản gốc phát). Là bản ghi thật, giấy phép
**CC0** trên Freesound, theo `../catmeme/sfx/samurai_cheems/CREDITS.md`:
Scottrex05 "Katana unsheathing.wav" (593484) và "Katana sheath.wav" (593485), PorkMuncher "swoosh.wav" (263595),
khenshom "Cotton clothes rustling" (481075). Không có tiếng tổng hợp bằng code.

## Evil Larry, chép 2026-12-01 (theo `../catmeme/sfx/larry_sfx_sources.md`)

- `larry_rattle.wav`, `larry_bone.wav`: "Gs006 rattlebones howard rd.ogg", Wikimedia Commons, **public domain**.
- `larry_growl.wav`: "Gruñido gato (Chacha).ogg", Wikimedia Commons, **CC BY-SA 4.0**: phải ghi công người đăng (trang file:
  https://commons.wikimedia.org/wiki/File:Gru%C3%B1ido_gato_(Chacha).ogg ) và đoạn tiếng đã sửa này giữ cùng giấy phép.
- `kimono_wind.wav`: tiếng do chính dự án gốc tạo bằng code (`../catmeme/tools/make_kimono_sfx.py`), chép để giữ đúng tiếng của bản gốc
  (cùng ngoại lệ như các tiếng mèo có sẵn khác); không phải tiếng mới.

## Ninja Cat (`nin_*.wav`), chép 2026-12-01 (theo `../catmeme/sfx/ninja_dart/CREDITS.md`)

13 file từ `../catmeme/sfx/ninja_dart/`, đúng các tiếng `scripts/skills/ninja_dart.gd` phát và đúng mức dB của bản gốc. Tất cả là **bản thu
CC0 1.0**, cắt và chuẩn hoá bởi `../catmeme/tools/build_ninja_dart_sfx.py`; gói gốc giữ ở `../catmeme/sfx/ninja_dart/raw/`:

| File ở đây | Ghép từ | Gói, tác giả | Phát khi nào |
|---|---|---|---|
| `nin_aim.wav` | `drawKnife3.ogg` | RPG Audio, Kenney (kenney.nl) | thủ thế, hiện làn báo hướng (−7 dB) |
| `nin_throw_1.wav`, `nin_throw_2.wav` | `swish-13.wav`, `swish-10.wav` | Swishes Sound Pack, artisticdude (OpenGameArt) | phóng phi tiêu, xen kẽ (−5 dB) |
| `nin_dart_hit.wav` | `knifeSlice.ogg` + `impactPunch_medium_000.ogg` | RPG Audio + Impact Sounds, Kenney | phi tiêu trúng (−4 dB) |
| `nin_dart_wall.wav` | `impactMetal_light_001.ogg` | Impact Sounds, Kenney | phi tiêu cắm tường (−8 dB) |
| `nin_dash.wav` | `swish-9.wav` + `cloth3.ogg` | artisticdude, Kenney | bắt đầu lao (−6 dB) |
| `nin_swing.wav` | `swish-3.wav` | artisticdude | nhát chém vung ra (−5 dB) |
| `nin_slash_hit.wav` | `knifeSlice2.ogg` + `impactPunch_heavy_000.ogg` | Kenney | chém trúng (−3 dB) |
| `nin_substitute.wav` | `impactWood_heavy_000.ogg` + `impactSoft_heavy_000.ogg` + `cloth1.ogg` | Kenney | thế thân (−4 dB) |
| `nin_reveal.wav` | `cloth2.ogg` | RPG Audio, Kenney | hiện hình (−8 dB) |
| `nin_poison.wav` | `bubble_02.ogg` | 40 CC0 water / splash / slime SFX, rubberduck (OpenGameArt) | dính độc (−8 dB) |
| `nin_erupt.wav` | `slime_15.ogg` + `bubble_01.ogg` | rubberduck | phát độc (−6 dB) |
| `nin_erupt_tick.wav` | `slime_16.ogg` | rubberduck | mỗi nhịp độc −30 (−9 dB) |

Trang tải: https://kenney.nl/assets/rpg-audio , https://kenney.nl/assets/impact-sounds , https://opengameart.org/content/swishes-sound-pack ,
https://opengameart.org/content/40-cc0-water-splash-slime-sfx . Bản gốc ghi: chọn theo tên file và phổ, **chưa có ai nghe duyệt**.

KHÔNG chép: `smoke_poof.wav`, `poison_seep.wav`, `poison_end.wav` (tạo bằng ElevenLabs, quyền dùng thương mại theo gói tài khoản **chưa
kiểm tra**) và tiếng mèo `assets/voices/ninja_cat.ogg` (không có hồ sơ nguồn). Bom khói và độc tan không có tiếng riêng.

## Giga Cheems (`gch_charge_a.wav`), chép 2026-12-01

Giga Cheems phát đúng các tiếng mà `../catmeme/scripts/giga_cheems_view.gd` phát, tất cả nằm trong `../catmeme/sfx/samurai_cheems/`. Các
tiếng đã chép cho Samurai Cheems (`sam_charge_b/c/d`, `sam_release_fire_01..03`, `sam_contact_01..03`, `sam_finish_hit`, `sam_sheath`,
`sam_tier_2/3`, `sam_miss`) được dùng chung; chỉ thêm `gch_charge_a.wav` (= `sfx/samurai_cheems/charge_a.wav`, tiếng rút kiếm của thế A).
Cùng nguồn **CC0** trên Freesound theo `../catmeme/sfx/samurai_cheems/CREDITS.md` (Scottrex05 "Katana unsheathing.wav" 593484, khenshom
"Cotton clothes rustling" 481075). Không có tiếng tổng hợp bằng code, không bỏ tiếng nào.

## Banana Cat, chép 2026-12-01 (theo `../catmeme/assets/cry_items/audio_sources/README.md`)

- `cry_gather.wav`, `cry_wave.wav`, `cry_splash.wav`: cắt và trộn từ gói "40 CC0 water / splash / slime SFX" của **rubberduck** trên
  OpenGameArt (https://opengameart.org/content/40-cc0-water-splash-slime-sfx), giấy phép **CC0 1.0**; dự án gốc dựng lại bằng
  `../catmeme/tools/make_cry_sfx.py` (đoạn ngắn, đảo ngược, lọc, fade). Phát khi: gồng CRY FLOOD và bắt đầu BAWLING (gather, −5 dB),
  sóng tung ra và hai tia nước bắt đầu phun (wave, −5 dB), sóng trúng đối thủ (splash, −4 dB).
- KHÔNG chép tiếng khóc của mèo (`../catmeme/assets/cats/banana_cat.ogg`, giọng `voice` trong `fighters/banana_cat.tres`): không có hồ sơ
  nguồn, nhiều khả năng cắt từ video meme.

(Hồ sơ hình: `assets/cats/banana_cat/SOURCES.md`.)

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

- OIIA Cat (2026-12-01): không chép `../catmeme/assets/cats/oiia_cat.ogg` (bài OIIA mà bản gốc phát từng đoạn khi xoay):
  không có hồ sơ nguồn hay giấy phép trong dự án gốc (sfx/CREDITS.md, sfx/MEME_AUDIO_CREDITS.md không nhắc tới).

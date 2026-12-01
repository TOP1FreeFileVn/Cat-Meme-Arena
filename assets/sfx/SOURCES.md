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

> Bản sao trong dự án web (2026-11-29): chỉ dùng `000.png`, chép nguyên từ `../catmeme/assets/cats/clap_cat/idle/000.png`. Phần dưới là hồ sơ nguồn gốc của dự án catmeme, giữ nguyên văn; các file khác nhắc trong đó nằm ở `../catmeme`.
> `frames.webp` + `frames.json` (2026-11-30): 45 khung (idle/000 và cast/000..043, cả đoạn phim meme) ghép lại và vẽ sẵn viền sticker bằng `tools/build_cat_frames.py`.

# Clap Cat (Black Cat Clapping): source record (reconstructed 2026-11-24)

| Files | Source | Creator / permission | Date | Processing |
|---|---|---|---|---|
| `assets/cats/clap_cat/idle/*.png`, `cast/*.png`, `form2/*`, `assets/cats/clap_cat.ogg`, `sfx/clap_cat_*.wav` | YouTube "Aleks Laughs & Claps With His Cat Original Meme Green Screen", https://www.youtube.com/watch?v=n7JuDd8ArbE | The cat is an AI-made meme character (black cat with AI human hands and teeth); original AI creator and the green-screen uploader are not verified; no licence. Owner asked for the meme's own picture and sound ("âm thanh trực tiếp từ meme"), 2026-10-31. | 2026-10-31 (made), record 2026-11-24 | `tools/make_clap_cat.py` downloads the clip with yt-dlp, keys the green screen, neutralises the purple tint on dark fur, cuts idle/cast frames and the clap sounds. |

Notes: pure AI output generally has no copyright in the US, which lowers the risk; the green-screen video edit and the
sound may still belong to someone. Reconstructed from the docstring of tools/make_clap_cat.py and the project memory.

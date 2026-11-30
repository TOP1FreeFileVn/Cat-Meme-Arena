> Bản sao trong dự án web (2026-11-29): chỉ dùng `000.png`, chép nguyên từ `../catmeme/assets/cats/pop_cat/idle/000.png`. Phần dưới là hồ sơ nguồn gốc của dự án catmeme, giữ nguyên văn; các file khác nhắc trong đó nằm ở `../catmeme`.
> `frames.webp` + `frames.json` (2026-11-30): 7 khung (idle/000 và cast/000..005) ghép lại và vẽ sẵn viền sticker bằng `tools/build_cat_frames.py`.

# Pop Cat — reconstructed source record, 2026-11-15

| Files | Retained source / URL | Creator / permission | Date | Processing / evidence |
|---|---|---|---|---|
| `assets/cats/pop_cat/idle/000.png` and all PNGs under `assets/cats/pop_cat/idle/`; all PNGs under `assets/cats/pop_cat/cast/` including `000.png`–`036.png` | Existing local `raw/lSytizU_nnA/clips/02.mp4`, frames `raw/lSytizU_nnA/clips/02/`; compilation https://www.youtube.com/watch?v=lSytizU_nnA . `clips/index.csv` identifies clip 02 as compilation seconds 1.100–7.369. | Original Pop Cat meme/editor and compilation uploader unverified here; no open redistribution licence established. Existing project fighter reused for the owner's requested Ricardo balancing and demonstration. No new third-party download. | 2026-11-15 | Source reconstructed by visual comparison with retained clip 02. Transparent crop/resize and idle/cast separation are consistent with `tools/make_fighter.py` and `tools/split_pose.py`; historical exact crop arguments were not retained. Original source RGB/photo meme, not new generated art. |

This records the retained source honestly; it does not establish copyright ownership or a redistribution licence. The original local footage and extracted frames remain in `raw/lSytizU_nnA/clips/`.

> Bản sao trong dự án web: `000.png` (cấp 1, chép 2026-11-29 từ `../catmeme/assets/cats/giga_cat/lv1/000.png`) và `lv2.png`, `lv3.png`, `lv4.png` (cấp 2 đến 4, chép 2026-11-30 từ `lv2/000.png`, `lv3/000.png`, `lv4/000.png` cùng thư mục, để Giga Cat tiến hoá như bản gốc). Phần dưới là hồ sơ nguồn gốc của dự án catmeme, giữ nguyên văn; các file khác nhắc trong đó nằm ở `../catmeme`.

# Source record: assets/cats/giga_cat/ (reconstructed 2026-11-24)

Files: every picture in this folder (idle/, cast/ and frames). Reconstructed from retained evidence by tools/write_missing_sources.py; see docs/copyright_audit.md and docs/copyright_audit_gemini.md.

## Fighter `giga_cat`

- **Verified:** Project memory (giga-cat, 2026-11-03): the four level pictures are AI 'gigachad cat' images the owner picked on Pinterest (lv1 tuxedo cat with human face, lv2 white cat with human face, lv3 buff white cat in tank top, lv4 tabby head on bodybuilder). Retained in raw/gigacat/: pin.jpg, pin2.jpg, pin3.jpg, pin4.jpg, a saved pin page pin.html (pin https://www.pinterest.com/pin/1122311169738622350 , 'Cat with mouth open'), the cut-outs gigacat*_cut.png, and five YouTube downloads Qaj6bd1gMnk, _UO8yos5D04, cRyycJgNa0c, mxgRiUpR-S4, o-qVI_ObUyA (.mp4, with contact sheets; used for reference/sound, exact use not recorded).
- **Not verified:** Which pin each level came from (except pin.html) and the pins' original creators are not recorded. The pictures are AI-made, which lowers the copyright risk (no copyright for pure AI output in the US).
- Gemini hint (UNVERIFIED, high confidence; Gemini gave different account names on different runs, so check every name with a real link): meme "Giga Cat / Chad Cat (Mewing Cat)"; origin "Unknown internet creator (viral Photoshop or Chad filter edit of a tuxedo cat)"; Shorts risk low, game risk medium.
- No licence is established by this record. Before disputing a claim, open the original link and re-check.

## rig_lv4/ (finisher arms, 2026-11-27)

`body.png`, `arm_<l|r>_<upper|fore|hand>.png`, `rig.json`, `_rig_preview.png`: cut by `python tools/build_giga_lv4_rig.py`
from this cat's own `lv4/000.png` (same source and permission as lv4 above). No new picture: only the existing one is cut
into parts and the arm gaps are filled from its own pixels. Used by `scripts/giga_finisher_view.gd`.

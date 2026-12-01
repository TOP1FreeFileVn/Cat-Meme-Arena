# vendor/: thư viện của bên thứ ba

Chép vào dự án ngày 2026-11-30 để game không phụ thuộc CDN. Chủ dự án đã đồng ý dùng mã mở cho phần cắt nền
(2026-11-29: "tập hợp các mã mở làm phần mềm chỉnh sửa ảnh cắt background"). Không sửa nội dung file nào.

## transformers/ (Transformers.js 3.8.1)

| Mục | Giá trị |
|---|---|
| Nguồn | Gói npm `@huggingface/transformers` bản 3.8.1, https://www.npmjs.com/package/@huggingface/transformers |
| Tải từ | `https://cdn.jsdelivr.net/npm/@huggingface/transformers@3.8.1/` (thư mục `dist/`, cùng `LICENSE` và `package.json`) |
| Tác giả | Hugging Face |
| Giấy phép | Apache-2.0 (file `transformers/LICENSE`) |
| Dùng để | Chạy model cắt nền trong trình duyệt (`index.html`, hàm `loadSam`) |

`ort-wasm-simd-threaded.jsep.mjs` và `.wasm` là ONNX Runtime Web (Microsoft, giấy phép MIT,
https://github.com/microsoft/onnxruntime), bản `1.22.0-dev.20250409-89f8206ba4` theo `package.json`, được phát hành kèm
trong thư mục `dist/` của gói trên.

| File | SHA-256 |
|---|---|
| `transformers.min.js` | `aa5002b70e789798da263f5f99c62bd3e8fcd0c119258a493c40c180648365fa` |
| `ort-wasm-simd-threaded.jsep.mjs` | `08fb86ec433c78bfb032c5d84a68b8e8e5a8d81268fa39e24314179a5767a5b9` |
| `ort-wasm-simd-threaded.jsep.wasm` | `c46655e8a94afc45338d4cb2b840475f88e5012d524509916e505079c00bfa39` |
| `LICENSE` | `cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30` |
| `package.json` | `00c02ca357bf03c801f33c9a431c0169b99c1de1e14f2134cabc902cce53d4f3` |

## three/ (three.js 0.186.1)

Chép ngày 2026-11-30. Chủ dự án yêu cầu: "vfx làm lại bằng three js cho đẹp". Không sửa nội dung file nào.

| Mục | Giá trị |
|---|---|
| Nguồn | Gói npm `three` bản 0.186.1 (phát hành 2026-09-24), https://www.npmjs.com/package/three , https://github.com/mrdoob/three.js |
| Tải từ | `https://cdn.jsdelivr.net/npm/three@0.186.1/` : `build/three.module.js`, `build/three.core.js`, `LICENSE`, `package.json`; thư mục `addons/` lấy từ `examples/jsm/` của cùng gói |
| Tác giả | three.js authors |
| Giấy phép | MIT (file `three/LICENSE`) |
| Dùng để | Vẽ sân đấu, mèo, hiệu ứng và các khung trưng bày (`src/stage3d.js`); `addons/` là phần toả sáng (bloom) |

Dùng bản chưa nén của gói (jsDelivr có tự tạo bản `.min.js` nhưng đó không phải file gốc của gói). Trang nạp qua `importmap`
trong `index.html` (`three` và `three/addons/`).

| File | SHA-256 |
|---|---|
| `three.module.js` | `9052042d676cb0fdc1ddfefe193053f34b7ac0513a616fdac4535d49987812ea` |
| `three.core.js` | `9edde002b066a9a05676a6127f67735b62baf399bdea529f2f7e31657da769e6` |
| `LICENSE` | `8b378ebe60e2fe500158cb0ac71cb5e8b7d92953c2abcc63a0eb90499653b5bc` |
| `package.json` | `f9c474a27c920b9435353a6235968f4453436bee0444fac7e5fd289c8fa463de` |
| `addons/postprocessing/EffectComposer.js` | `4e079a5886152d7e529a59aef644e968ab4d32c6a33ce016b36bf29b2eac26f7` |
| `addons/postprocessing/MaskPass.js` | `7cd08eee9d5d6f5578beaddbdcbe9c384f6873810af27f22ab7db3ceeb127aa3` |
| `addons/postprocessing/OutputPass.js` | `02e4a261af34de71338185e9e87f0cbe5cba9115608d984363e1269dec1d2272` |
| `addons/postprocessing/Pass.js` | `444b409c235ead986893c472e720da1b779a56985c7d10b279c7944b52bd61c5` |
| `addons/postprocessing/RenderPass.js` | `817f6c3cdcd0fd41515d112359ea0532568eefb5aabd3b33903957ebca1b8a6a` |
| `addons/postprocessing/ShaderPass.js` | `e2500a5913b26bbf5148ceaae644c6edcff06a18b01494ee37bf856353d2ab9d` |
| `addons/postprocessing/UnrealBloomPass.js` | `ba8f2fcadfa6588384c9473498f974d81d120f02f0e63a0e59c265202a006b5a` |
| `addons/shaders/CopyShader.js` | `a33057d5ac91c43304c186ac0e8816e62bb2ed471d3a00ff3018dfd5c0389718` |
| `addons/shaders/LuminosityHighPassShader.js` | `5044f780b6e6cf863947f64c36fe1587132f7fbe395ada863cd1e5f0388dcf1e` |
| `addons/shaders/OutputShader.js` | `353479f77a8d7e2629d49ccac9fc2f5dbfdda5442e0adf867b00377a2fcb0cb2` |

## atrament/ (Atrament 5.1.0)

Chép ngày 2026-12-01. Chủ dự án đồng ý: "ok dùng atrament làm đi" (tính năng vẽ mèo cho người không có ảnh mèo). Không sửa nội dung file nào.

| | |
|---|---|
| Nguồn | Gói npm `atrament` bản 5.1.0, https://www.npmjs.com/package/atrament , https://github.com/jakubfiala/atrament |
| Tải từ | `https://registry.npmjs.org/atrament/-/atrament-5.1.0.tgz`: `dist/esm/index.js` (đổi tên thành `atrament.js`), `LICENSE.md` |
| Tác giả | Jakub Fiala |
| Giấy phép | MIT (file `atrament/LICENSE.md`) |

Không gọi ra mạng. Chỉ dùng phần bút và tẩy; bộ tô màu `fill.js` của Atrament đã bỏ (2026-12-01) vì nó lấy vị trí bấm theo khung hiển thị
nên tô lệch chỗ trên điện thoại; game tự viết tô màu loang (`drawFill` trong `index.html`).

| File | SHA-256 |
|---|---|
| `atrament.js` | `108605534714fefd09d3d065fe446057eae57df7bebdec5326181a12d9282d8d` |

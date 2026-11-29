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

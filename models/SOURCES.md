# models/: model AI của bên thứ ba

Chép vào dự án ngày 2026-11-30. Không sửa nội dung file nào. Hai model chia việc: U²-Netp tự cắt (nhanh), SlimSAM sửa theo
điểm chạm (chậm, chỉ tải khi người chơi chạm vào ảnh hoặc khi ảnh quá khó).

## Xenova/slimsam-77-uniform (SlimSAM, bản ONNX)

| Mục | Giá trị |
|---|---|
| Nguồn | https://huggingface.co/Xenova/slimsam-77-uniform , commit `5850ab45f587c112167512ffef949107115e26a0` |
| Tác giả | Bản ONNX: Xenova (Hugging Face). Model gốc SlimSAM: https://github.com/czg1225/SlimSAM |
| Giấy phép | Apache-2.0 (ghi trong `README.md` của model, đã lưu cạnh đây) |
| Dùng để | Sửa bản cắt theo điểm chạm của người chơi; cắt thay U²-Netp khi ảnh quá khó |
| Chỉ lấy | Bản lượng tử hoá 8-bit (nhẹ nhất, chạy được bằng WASM); các bản fp16 và fp32 không chép |

| File | SHA-256 |
|---|---|
| `config.json` | `6339884f168658d3ca6473b486973913fb33e84e625e06ae2dd7b4a808187419` |
| `preprocessor_config.json` | `225545a743c654e3c495ec6f545a0eaba57c8ba3fbbd8483b3cb1c0fc58db517` |
| `onnx/vision_encoder_quantized.onnx` (8,9 MB) | `cce23c7b2e5d4f330932738fb67ba518e04b0d99ccdd1cccd22a7da4e01f2971` |
| `onnx/prompt_encoder_mask_decoder_quantized.onnx` (4,9 MB) | `cb90b279f549d2cab7fd6e20c38522438c65d84bdcca3d2a764cff7d857fdce2` |

## BritishWerewolf/U-2-Netp (U²-Net bản nhỏ, ONNX)

| Mục | Giá trị |
|---|---|
| Nguồn | https://huggingface.co/BritishWerewolf/U-2-Netp , commit `7112208dbac3a3642496c8d54e2f0f9bb3dc1dc8` |
| Tác giả | Đóng gói cho Transformers.js: BritishWerewolf. File ONNX: dự án rembg (https://github.com/danielgatis/rembg). Model gốc U²-Net: Xuebin Qin và cộng sự, https://github.com/xuebinqin/U-2-Net |
| Giấy phép | Apache-2.0 (ghi trong `README.md` của model, đã lưu cạnh đây) |
| Dùng để | Tự cắt mèo khỏi nền ngay khi người chơi chọn ảnh (ảnh thu về 320×320, khoảng 1 giây trên máy tính) |
| Vì sao chọn | Đo 2026-11-30 trên 7 ảnh mèo thật: SlimSAM với một điểm giữa ảnh hay chỉ lấy cái mũi hoặc bàn tay và mất 6 đến 14 giây; U²-Netp lấy được cả con mèo trong khoảng 1 giây |

| File | SHA-256 |
|---|---|
| `config.json` | `863f4c818e573a77b0bedea8ecacc6c449ec24e8c179e2f8b1f4067ba8d0dea6` |
| `preprocessor_config.json` | `5c3d708ff6895b1e1a21df70c3a4fceb82ddb595d3ffba7b3a15927d59f7479a` |
| `onnx/model.onnx` (4,6 MB) | `309c8469258dda742793dce0ebea8e6dd393174f89934733ecc8b14c76f4ddd8` |

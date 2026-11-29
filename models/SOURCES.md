# models/: model AI của bên thứ ba

Chép vào dự án ngày 2026-11-30. Không sửa nội dung file nào.

## Xenova/slimsam-77-uniform (SlimSAM, bản ONNX)

| Mục | Giá trị |
|---|---|
| Nguồn | https://huggingface.co/Xenova/slimsam-77-uniform , commit `5850ab45f587c112167512ffef949107115e26a0` |
| Tác giả | Bản ONNX: Xenova (Hugging Face). Model gốc SlimSAM: https://github.com/czg1225/SlimSAM |
| Giấy phép | Apache-2.0 (ghi trong `README.md` của model, đã lưu cạnh đây) |
| Dùng để | Cắt mèo khỏi nền theo điểm chạm của người chơi |
| Chỉ lấy | Bản lượng tử hoá 8-bit (nhẹ nhất, chạy được bằng WASM); các bản fp16 và fp32 không chép |

| File | SHA-256 |
|---|---|
| `config.json` | `6339884f168658d3ca6473b486973913fb33e84e625e06ae2dd7b4a808187419` |
| `preprocessor_config.json` | `225545a743c654e3c495ec6f545a0eaba57c8ba3fbbd8483b3cb1c0fc58db517` |
| `onnx/vision_encoder_quantized.onnx` (8,9 MB) | `cce23c7b2e5d4f330932738fb67ba518e04b0d99ccdd1cccd22a7da4e01f2971` |
| `onnx/prompt_encoder_mask_decoder_quantized.onnx` (4,9 MB) | `cb90b279f549d2cab7fd6e20c38522438c65d84bdcca3d2a764cff7d857fdce2` |

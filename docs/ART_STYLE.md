> **2026-11-30, sau cùng:** chủ dự án thấy hình AI phối màu "hơi AI" và nét không đều, chọn "vẽ icon bằng vector". Icon giờ là
> vector tự viết trong `tools/make_icons.py` (luật ở đầu file đó). File này giữ lại cho trường hợp cần vẽ bằng AI.

# Phong cách hình: "Sticker sân xanh" (bản 2: không viền trắng, không vệt bóng)

Một phong cách duy nhất cho mọi hình vẽ của game (biểu tượng, phụ kiện, huy hiệu, nút, màn chờ). Dựa trên thứ game đã có: sân
xanh biển, bảng kem viền mực, nút vàng, mèo là sticker cắt nền có viền trắng. Hình do AI vẽ (GPT Image qua 9router, `tools/gen_image.py`)
phải dùng đúng đoạn mô tả phong cách ở cuối file này; không tự viết lại mỗi lần.

## Năm luật

1. **Viền mực**: mỗi vật có một nét viền mực dày bao ngoài. Không có viền trắng bên ngoài (chủ dự án bỏ ngày 2026-11-30).
2. **Phẳng có khối nhẹ**: tô màu phẳng và một mảng tối (cel shading hai tông). Không vệt bóng trắng (chủ dự án bỏ ngày 2026-11-30),
   không gradient mịn, không ảnh thật, không 3D bóng bẩy.
3. **Mập, tròn, dễ đọc ở cỡ nhỏ**: hình khối to, góc bo, ít chi tiết. Nhìn ở 32 px vẫn nhận ra.
4. **Chỉ dùng bảng màu dưới đây**. Màu chính của vật lấy từ bảng; thêm màu khác phải ghi lý do.
5. **Không chữ, không logo, không nhân vật có bản quyền** trong hình.

## Bảng màu (trùng với CSS của game)

| Tên | Mã | Dùng cho |
|---|---|---|
| Mực | `#14202b` | nét viền, mảng tối nhất |
| Kem | `#f6ecd2` | nền bảng, mảng sáng |
| Vàng | `#ffc93c` | vàng kim, nút chính, vương miện, xu |
| Xanh sân | `#2f7fa6` | nền, vật xanh |
| San hô | `#ff6f59` | đỏ, nguy hiểm, sừng quỷ |
| Bạc hà | `#5fd6a0` | xanh lá, độc, hồi máu |
| Xám xanh | `#5b6b78` | chi tiết phụ |
| Trắng | `#ffffff` | viền sticker, vệt sáng |

## Hai kiểu hình

- **Biểu tượng giao diện** (thanh điều hướng, chiêu, nút): nhìn thẳng, đặt giữa khung vuông, nền trong suốt. Trong game có thể đổi
  sang một màu (tô bằng CSS) nên hình khối phải rõ kể cả khi chỉ còn bóng.
- **Phụ kiện đeo lên mèo** (kính, nơ, sừng, vòng thánh, vương miện...): nhìn thẳng hơi từ trên xuống (khoảng 15 độ), nền trong suốt,
  đặt giữa khung, không có mèo hay đầu người trong hình, đối xứng trái phải khi vật đối xứng.

## Đoạn mô tả phong cách (dán nguyên vào mọi lệnh vẽ)

```
STYLE: chunky cartoon game icon. One bold dark ink outline (#14202b) around the object and its parts, drawn as a UNIFORM MONOLINE vector stroke: exactly the same line thickness everywhere (outer contour and inner details alike), no tapering, no brush pressure, no thick-thin variation, clean geometric curves like an SVG icon with a fixed stroke width. NO white border or white
sticker rim around the outside: the ink outline is the outermost edge. Flat colours with simple two-tone cel shading (base colour +
one darker shade). NO glossy highlights, NO white shine marks or reflection streaks. Rounded, chunky, readable at
32 px, few details. Palette only: ink #14202b, cream #f6ecd2, gold #ffc93c, court blue #2f7fa6, coral #ff6f59, mint #5fd6a0,
slate #5b6b78, white. No text, no letters, no logos, no gradients, no photo realism, no 3D render look. Single object centred,
plain transparent background, nothing else in the picture.
```

## Nguồn và giấy phép

Hình AI vẽ ghi vào `SOURCES.md` cạnh file: công cụ, tên mô hình 9router trả về, lời nhắc, ngày, mã SHA-256. Hình gốc lưu ở
`design/gen/<tên>/` (lời nhắc + nhật ký), bản dùng trong game ở `assets/`.

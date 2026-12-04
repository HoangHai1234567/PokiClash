# Hình công trình Nhà theo cấp (gói gửi GPT)

Mỗi loại công trình có tối đa 4 bậc hình: bậc 1 là ảnh đang có, bậc 2–4 vẽ mới (Nhà chính 10 cấp: cấp 1–3, 4–6, 7–9, 10;
công trình 7 cấp: 1–2, 3–4, 5–6, 7; 3 cấp và 2 cấp: mỗi cấp một hình). Mỗi lượt là một file prompt, GPT tự mở ảnh mẫu và tự lưu.

## main
- File prompt: `C:\Atomik\PokiWar\ArtGen\Home\levels\luot_main.txt`
- Ảnh mẫu 1: `C:\Atomik\PokiWar\ArtGen\Islands\refs\world_style.png`: tranh bản đồ vẽ tay (nét mực nâu rung, chì màu, sáp màu), dùng làm nét vẽ.
- Ảnh mẫu 2: `C:\Atomik\PokiWar\ArtGen\Home\levels\refs\main_lv1.png`: hình bậc 1 đang có trong game (689 x 715 px, đặt trên nền trắng, lề 40 px).
- Ảnh mẫu 3: `C:\Atomik\PokiWar\ArtGen\Home\levels\refs\frame_tiers.png`: khung 1536 x 1024 nền trắng, 3 thoi xanh đánh số 2, 3, 4 (chân công trình), khung xám là chỗ được vẽ cao lên.
- Lưu: `C:\Atomik\PokiWar\ArtGen\Home\levels\tai_ve\main_tiers.png` (trùng tên thì thêm _2, _3).
- Kiểm: mỗi bản đứng đúng thoi của nó, chân phủ kín thoi; nhận ra là cùng công trình với bậc 1; bậc sau to và sang hơn bậc trước,
  dáng khác hẳn; nền trắng phẳng, không bóng đổ, không chữ, không số.
- Câu sửa nhanh: "keep the base exactly on its diamond", "make each upgrade clearly bigger and more different",
  "no shadow on the ground", "same colours as image 2".

## field
- File prompt: `C:\Atomik\PokiWar\ArtGen\Home\levels\luot_field.txt`
- Ảnh mẫu 1: `C:\Atomik\PokiWar\ArtGen\Islands\refs\world_style.png`: tranh bản đồ vẽ tay (nét mực nâu rung, chì màu, sáp màu), dùng làm nét vẽ.
- Ảnh mẫu 2: `C:\Atomik\PokiWar\ArtGen\Home\levels\refs\field_lv1.png`: hình bậc 1 đang có trong game (397 x 310 px, đặt trên nền trắng, lề 40 px).
- Ảnh mẫu 3: `C:\Atomik\PokiWar\ArtGen\Home\levels\refs\frame_tiers.png`: khung 1536 x 1024 nền trắng, 3 thoi xanh đánh số 2, 3, 4 (chân công trình), khung xám là chỗ được vẽ cao lên.
- Lưu: `C:\Atomik\PokiWar\ArtGen\Home\levels\tai_ve\field_tiers.png` (trùng tên thì thêm _2, _3).
- Kiểm: mỗi bản đứng đúng thoi của nó, chân phủ kín thoi; nhận ra là cùng công trình với bậc 1; bậc sau to và sang hơn bậc trước,
  dáng khác hẳn; nền trắng phẳng, không bóng đổ, không chữ, không số.
- Câu sửa nhanh: "keep the base exactly on its diamond", "make each upgrade clearly bigger and more different",
  "no shadow on the ground", "same colours as image 2".

## orchard
- File prompt: `C:\Atomik\PokiWar\ArtGen\Home\levels\luot_orchard.txt`
- Ảnh mẫu 1: `C:\Atomik\PokiWar\ArtGen\Islands\refs\world_style.png`: tranh bản đồ vẽ tay (nét mực nâu rung, chì màu, sáp màu), dùng làm nét vẽ.
- Ảnh mẫu 2: `C:\Atomik\PokiWar\ArtGen\Home\levels\refs\orchard_lv1.png`: hình bậc 1 đang có trong game (397 x 351 px, đặt trên nền trắng, lề 40 px).
- Ảnh mẫu 3: `C:\Atomik\PokiWar\ArtGen\Home\levels\refs\frame_tiers.png`: khung 1536 x 1024 nền trắng, 3 thoi xanh đánh số 2, 3, 4 (chân công trình), khung xám là chỗ được vẽ cao lên.
- Lưu: `C:\Atomik\PokiWar\ArtGen\Home\levels\tai_ve\orchard_tiers.png` (trùng tên thì thêm _2, _3).
- Kiểm: mỗi bản đứng đúng thoi của nó, chân phủ kín thoi; nhận ra là cùng công trình với bậc 1; bậc sau to và sang hơn bậc trước,
  dáng khác hẳn; nền trắng phẳng, không bóng đổ, không chữ, không số.
- Câu sửa nhanh: "keep the base exactly on its diamond", "make each upgrade clearly bigger and more different",
  "no shadow on the ground", "same colours as image 2".

## sawmill
- File prompt: `C:\Atomik\PokiWar\ArtGen\Home\levels\luot_sawmill.txt`
- Ảnh mẫu 1: `C:\Atomik\PokiWar\ArtGen\Islands\refs\world_style.png`: tranh bản đồ vẽ tay (nét mực nâu rung, chì màu, sáp màu), dùng làm nét vẽ.
- Ảnh mẫu 2: `C:\Atomik\PokiWar\ArtGen\Home\levels\refs\sawmill_lv1.png`: hình bậc 1 đang có trong game (397 x 369 px, đặt trên nền trắng, lề 40 px).
- Ảnh mẫu 3: `C:\Atomik\PokiWar\ArtGen\Home\levels\refs\frame_tiers.png`: khung 1536 x 1024 nền trắng, 3 thoi xanh đánh số 2, 3, 4 (chân công trình), khung xám là chỗ được vẽ cao lên.
- Lưu: `C:\Atomik\PokiWar\ArtGen\Home\levels\tai_ve\sawmill_tiers.png` (trùng tên thì thêm _2, _3).
- Kiểm: mỗi bản đứng đúng thoi của nó, chân phủ kín thoi; nhận ra là cùng công trình với bậc 1; bậc sau to và sang hơn bậc trước,
  dáng khác hẳn; nền trắng phẳng, không bóng đổ, không chữ, không số.
- Câu sửa nhanh: "keep the base exactly on its diamond", "make each upgrade clearly bigger and more different",
  "no shadow on the ground", "same colours as image 2".

## pond
- File prompt: `C:\Atomik\PokiWar\ArtGen\Home\levels\luot_pond.txt`
- Ảnh mẫu 1: `C:\Atomik\PokiWar\ArtGen\Islands\refs\world_style.png`: tranh bản đồ vẽ tay (nét mực nâu rung, chì màu, sáp màu), dùng làm nét vẽ.
- Ảnh mẫu 2: `C:\Atomik\PokiWar\ArtGen\Home\levels\refs\pond_lv1.png`: hình bậc 1 đang có trong game (407 x 328 px, đặt trên nền trắng, lề 40 px).
- Ảnh mẫu 3: `C:\Atomik\PokiWar\ArtGen\Home\levels\refs\frame_tiers.png`: khung 1536 x 1024 nền trắng, 3 thoi xanh đánh số 2, 3, 4 (chân công trình), khung xám là chỗ được vẽ cao lên.
- Lưu: `C:\Atomik\PokiWar\ArtGen\Home\levels\tai_ve\pond_tiers.png` (trùng tên thì thêm _2, _3).
- Kiểm: mỗi bản đứng đúng thoi của nó, chân phủ kín thoi; nhận ra là cùng công trình với bậc 1; bậc sau to và sang hơn bậc trước,
  dáng khác hẳn; nền trắng phẳng, không bóng đổ, không chữ, không số.
- Câu sửa nhanh: "keep the base exactly on its diamond", "make each upgrade clearly bigger and more different",
  "no shadow on the ground", "same colours as image 2".

## mine
- File prompt: `C:\Atomik\PokiWar\ArtGen\Home\levels\luot_mine.txt`
- Ảnh mẫu 1: `C:\Atomik\PokiWar\ArtGen\Islands\refs\world_style.png`: tranh bản đồ vẽ tay (nét mực nâu rung, chì màu, sáp màu), dùng làm nét vẽ.
- Ảnh mẫu 2: `C:\Atomik\PokiWar\ArtGen\Home\levels\refs\mine_lv1.png`: hình bậc 1 đang có trong game (901 x 809 px, đặt trên nền trắng, lề 40 px).
- Ảnh mẫu 3: `C:\Atomik\PokiWar\ArtGen\Home\levels\refs\frame_tiers.png`: khung 1536 x 1024 nền trắng, 3 thoi xanh đánh số 2, 3, 4 (chân công trình), khung xám là chỗ được vẽ cao lên.
- Lưu: `C:\Atomik\PokiWar\ArtGen\Home\levels\tai_ve\mine_tiers.png` (trùng tên thì thêm _2, _3).
- Kiểm: mỗi bản đứng đúng thoi của nó, chân phủ kín thoi; nhận ra là cùng công trình với bậc 1; bậc sau to và sang hơn bậc trước,
  dáng khác hẳn; nền trắng phẳng, không bóng đổ, không chữ, không số.
- Câu sửa nhanh: "keep the base exactly on its diamond", "make each upgrade clearly bigger and more different",
  "no shadow on the ground", "same colours as image 2".

## forge
- File prompt: `C:\Atomik\PokiWar\ArtGen\Home\levels\luot_forge.txt`
- Ảnh mẫu 1: `C:\Atomik\PokiWar\ArtGen\Islands\refs\world_style.png`: tranh bản đồ vẽ tay (nét mực nâu rung, chì màu, sáp màu), dùng làm nét vẽ.
- Ảnh mẫu 2: `C:\Atomik\PokiWar\ArtGen\Home\levels\refs\forge_lv1.png`: hình bậc 1 đang có trong game (405 x 439 px, đặt trên nền trắng, lề 40 px).
- Ảnh mẫu 3: `C:\Atomik\PokiWar\ArtGen\Home\levels\refs\frame_tiers.png`: khung 1536 x 1024 nền trắng, 3 thoi xanh đánh số 2, 3, 4 (chân công trình), khung xám là chỗ được vẽ cao lên.
- Lưu: `C:\Atomik\PokiWar\ArtGen\Home\levels\tai_ve\forge_tiers.png` (trùng tên thì thêm _2, _3).
- Kiểm: mỗi bản đứng đúng thoi của nó, chân phủ kín thoi; nhận ra là cùng công trình với bậc 1; bậc sau to và sang hơn bậc trước,
  dáng khác hẳn; nền trắng phẳng, không bóng đổ, không chữ, không số.
- Câu sửa nhanh: "keep the base exactly on its diamond", "make each upgrade clearly bigger and more different",
  "no shadow on the ground", "same colours as image 2".

## kitchen
- File prompt: `C:\Atomik\PokiWar\ArtGen\Home\levels\luot_kitchen.txt`
- Ảnh mẫu 1: `C:\Atomik\PokiWar\ArtGen\Islands\refs\world_style.png`: tranh bản đồ vẽ tay (nét mực nâu rung, chì màu, sáp màu), dùng làm nét vẽ.
- Ảnh mẫu 2: `C:\Atomik\PokiWar\ArtGen\Home\levels\refs\kitchen_lv1.png`: hình bậc 1 đang có trong game (411 x 445 px, đặt trên nền trắng, lề 40 px).
- Ảnh mẫu 3: `C:\Atomik\PokiWar\ArtGen\Home\levels\refs\frame_tiers.png`: khung 1536 x 1024 nền trắng, 3 thoi xanh đánh số 2, 3, 4 (chân công trình), khung xám là chỗ được vẽ cao lên.
- Lưu: `C:\Atomik\PokiWar\ArtGen\Home\levels\tai_ve\kitchen_tiers.png` (trùng tên thì thêm _2, _3).
- Kiểm: mỗi bản đứng đúng thoi của nó, chân phủ kín thoi; nhận ra là cùng công trình với bậc 1; bậc sau to và sang hơn bậc trước,
  dáng khác hẳn; nền trắng phẳng, không bóng đổ, không chữ, không số.
- Câu sửa nhanh: "keep the base exactly on its diamond", "make each upgrade clearly bigger and more different",
  "no shadow on the ground", "same colours as image 2".

## storage
- File prompt: `C:\Atomik\PokiWar\ArtGen\Home\levels\luot_storage.txt`
- Ảnh mẫu 1: `C:\Atomik\PokiWar\ArtGen\Islands\refs\world_style.png`: tranh bản đồ vẽ tay (nét mực nâu rung, chì màu, sáp màu), dùng làm nét vẽ.
- Ảnh mẫu 2: `C:\Atomik\PokiWar\ArtGen\Home\levels\refs\storage_lv1.png`: hình bậc 1 đang có trong game (401 x 374 px, đặt trên nền trắng, lề 40 px).
- Ảnh mẫu 3: `C:\Atomik\PokiWar\ArtGen\Home\levels\refs\frame_tiers.png`: khung 1536 x 1024 nền trắng, 3 thoi xanh đánh số 2, 3, 4 (chân công trình), khung xám là chỗ được vẽ cao lên.
- Lưu: `C:\Atomik\PokiWar\ArtGen\Home\levels\tai_ve\storage_tiers.png` (trùng tên thì thêm _2, _3).
- Kiểm: mỗi bản đứng đúng thoi của nó, chân phủ kín thoi; nhận ra là cùng công trình với bậc 1; bậc sau to và sang hơn bậc trước,
  dáng khác hẳn; nền trắng phẳng, không bóng đổ, không chữ, không số.
- Câu sửa nhanh: "keep the base exactly on its diamond", "make each upgrade clearly bigger and more different",
  "no shadow on the ground", "same colours as image 2".

## well
- File prompt: `C:\Atomik\PokiWar\ArtGen\Home\levels\luot_well.txt`
- Ảnh mẫu 1: `C:\Atomik\PokiWar\ArtGen\Islands\refs\world_style.png`: tranh bản đồ vẽ tay (nét mực nâu rung, chì màu, sáp màu), dùng làm nét vẽ.
- Ảnh mẫu 2: `C:\Atomik\PokiWar\ArtGen\Home\levels\refs\well_lv1.png`: hình bậc 1 đang có trong game (254 x 303 px, đặt trên nền trắng, lề 40 px).
- Ảnh mẫu 3: `C:\Atomik\PokiWar\ArtGen\Home\levels\refs\frame_tiers2.png`: khung 1536 x 1024 nền trắng, 2 thoi xanh đánh số 2, 3 (chân công trình), khung xám là chỗ được vẽ cao lên.
- Lưu: `C:\Atomik\PokiWar\ArtGen\Home\levels\tai_ve\well_tiers.png` (trùng tên thì thêm _2, _3).
- Kiểm: mỗi bản đứng đúng thoi của nó, chân phủ kín thoi; nhận ra là cùng công trình với bậc 1; bậc sau to và sang hơn bậc trước,
  dáng khác hẳn; nền trắng phẳng, không bóng đổ, không chữ, không số.
- Câu sửa nhanh: "keep the base exactly on its diamond", "make each upgrade clearly bigger and more different",
  "no shadow on the ground", "same colours as image 2".

## waterwheel
- File prompt: `C:\Atomik\PokiWar\ArtGen\Home\levels\luot_waterwheel.txt`
- Ảnh mẫu 1: `C:\Atomik\PokiWar\ArtGen\Islands\refs\world_style.png`: tranh bản đồ vẽ tay (nét mực nâu rung, chì màu, sáp màu), dùng làm nét vẽ.
- Ảnh mẫu 2: `C:\Atomik\PokiWar\ArtGen\Home\levels\refs\waterwheel_lv1.png`: hình bậc 1 đang có trong game (424 x 446 px, đặt trên nền trắng, lề 40 px).
- Ảnh mẫu 3: `C:\Atomik\PokiWar\ArtGen\Home\levels\refs\frame_tiers2.png`: khung 1536 x 1024 nền trắng, 2 thoi xanh đánh số 2, 3 (chân công trình), khung xám là chỗ được vẽ cao lên.
- Lưu: `C:\Atomik\PokiWar\ArtGen\Home\levels\tai_ve\waterwheel_tiers.png` (trùng tên thì thêm _2, _3).
- Kiểm: mỗi bản đứng đúng thoi của nó, chân phủ kín thoi; nhận ra là cùng công trình với bậc 1; bậc sau to và sang hơn bậc trước,
  dáng khác hẳn; nền trắng phẳng, không bóng đổ, không chữ, không số.
- Câu sửa nhanh: "keep the base exactly on its diamond", "make each upgrade clearly bigger and more different",
  "no shadow on the ground", "same colours as image 2".

## hotspring
- File prompt: `C:\Atomik\PokiWar\ArtGen\Home\levels\luot_hotspring.txt`
- Ảnh mẫu 1: `C:\Atomik\PokiWar\ArtGen\Islands\refs\world_style.png`: tranh bản đồ vẽ tay (nét mực nâu rung, chì màu, sáp màu), dùng làm nét vẽ.
- Ảnh mẫu 2: `C:\Atomik\PokiWar\ArtGen\Home\levels\refs\hotspring_lv1.png`: hình bậc 1 đang có trong game (413 x 346 px, đặt trên nền trắng, lề 40 px).
- Ảnh mẫu 3: `C:\Atomik\PokiWar\ArtGen\Home\levels\refs\frame_tiers1.png`: khung 1536 x 1024 nền trắng, 1 thoi xanh đánh số 2 (chân công trình), khung xám là chỗ được vẽ cao lên.
- Lưu: `C:\Atomik\PokiWar\ArtGen\Home\levels\tai_ve\hotspring_tiers.png` (trùng tên thì thêm _2, _3).
- Kiểm: mỗi bản đứng đúng thoi của nó, chân phủ kín thoi; nhận ra là cùng công trình với bậc 1; bậc sau to và sang hơn bậc trước,
  dáng khác hẳn; nền trắng phẳng, không bóng đổ, không chữ, không số.
- Câu sửa nhanh: "keep the base exactly on its diamond", "make each upgrade clearly bigger and more different",
  "no shadow on the ground", "same colours as image 2".

# Gen nền lều Hội Máy Quả bản 2 (một màu trơn)

Người dùng dặn 2026-12-04: vẫn nét cũ nhưng tường lều một màu trơn, mờ nhẹ để nổi bật máy quả và Lão Mực.

## Lượt 1: `luot_1_nen.txt`

Đường dẫn file prompt: `C:\Atomik\PokiWar\ArtGen\Casino\may_qua\leu\nen_v2\luot_1_nen.txt`

Ảnh mẫu:
1. `C:\Atomik\PokiWar\ArtGen\Casino\may_qua\leu\nen_leu_qua_1k.png`: nền lều hiện tại, 752 x 1344, sọc vàng tím, bục thảm đỏ giữa dưới, quầy gỗ mặt nỉ xanh bên phải, thùng bi bên trái.
2. `C:\Atomik\PokiWar\ArtGen\Islands\refs\world_style.png`: ảnh mốc nét vẽ của game (bút mực nâu, chì màu, sáp).

Lưu: `C:\Atomik\PokiWar\ArtGen\Casino\may_qua\leu\nen_v2\tai_ve\nen_leu_tron.png` (trùng tên thì `_2`, `_3`).

Cách kiểm: tường lều một màu tím mận, không sọc; bục, quầy, thùng, đèn lồng, cờ đúng chỗ như ảnh 1; mép trên quầy thẳng ngang ở ~59 %
chiều cao; không có nhân vật, không chữ, không bóng đổ.

Câu sửa nhanh: "Keep the layout of image 1 exactly; only repaint the striped wall as one plain muted plum purple."

Sau khi duyệt: `py -3 -I lam_mo.py` (phóng 2k, đo mép quầy, làm mờ nhẹ, chép vào Unity).

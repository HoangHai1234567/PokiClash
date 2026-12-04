# -*- coding: utf-8 -*-
# Gói gen nền lều Hội Máy Quả bản 2 (người dùng 2026-12-04: "gen lại background slotmachine vẫn style đó nhưng chọn 1 màu trơn thôi
# và mờ nhẹ 1 chút để nổi bật 2 nhân vật chính"). Sinh luot_1_nen.txt (tiếng Anh, cho GPT) + HUONG_DAN.md, đường dẫn tuyệt đối tính
# từ chỗ đặt script. Mờ nhẹ làm bằng mã ở lam_mo.py (không bắt GPT vẽ mờ).
# Chạy: py -3 -I build.py
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ARTGEN = os.path.normpath(os.path.join(HERE, "..", "..", "..", ".."))
OLD = os.path.normpath(os.path.join(HERE, "..", "nen_leu_qua_1k.png"))
STYLE = os.path.join(ARTGEN, "Islands", "refs", "world_style.png")
SAVE_DIR = os.path.join(HERE, "tai_ve")
os.makedirs(SAVE_DIR, exist_ok=True)
SAVE = os.path.join(SAVE_DIR, "nen_leu_tron.png")

PROMPT = f"""REFERENCE IMAGES (in this order):
image 1 = {OLD}: the current background of this scene (inside a circus-like tent, portrait 752 x 1344): yellow and purple vertical stripes on the tent wall, a scalloped valance with gold fringe, four round paper lanterns, bunting with five element flags, a round wooden stage with a red carpet in the lower middle, a wooden counter with green felt top and two poker-chip discs on the right, a barrel with a sack of marbles and a brass rope post on the left, wooden floor planks at the bottom.
image 2 = {STYLE}: the game's drawing style reference (hand-drawn map: slightly wobbly dark brown ink lines, colored pencil and wax crayon fill).

SAVE: save it as a PNG to {SAVE} (if the name exists, add _2, _3 ...). Do not edit, move or delete any other file.

Redraw image 1 as the same vertical full-screen mobile game background (portrait, same 9:16 framing), keeping EXACTLY the same layout:
- the round wooden stage with the red carpet stays at the same place and size (lower middle, slightly left of center);
- the wooden counter on the right keeps its place and size; its top edge (green felt) stays one perfectly straight horizontal line at the same height (about 59% of the image height from the top);
- the barrel with the sack of marbles and the brass rope post stay on the left; the floor planks stay at the bottom;
- the valance, the four lanterns and the bunting with the five element flags stay at the top, same places.

The ONE change: the tent wall is no longer striped. Paint the whole tent wall (everything behind the stage and counter, from the valance down to the floor) in ONE single plain color: a muted plum purple (like the purple stripes of image 1, a little lighter and less saturated). No stripes, no pattern, no folds drawn as dark lines, no spots, no decorations on the wall: just the plain plum color with soft colored-pencil grain. The valance is the same plum purple with its gold fringe. Everything else keeps its own colors from image 1.

Drawing technique exactly like image 2: hand-drawn on paper with a slightly wobbly dark brown ink outline, filled with colored pencil and wax crayon texture, one flat color per area (the pencil strokes are only texture), clean and pretty, not scribbly, not glossy digital painting.

No people, no characters, no animals, no faces, no slot machine. No text, no letters, no numbers, no logos, no UI. No cast shadows, no drop shadows, no dark gradients or vignette, no glowing halos or bloom around the lanterns (lanterns are simply flat bright yellow). Do not blur anything (the game blurs it later).
"""

GUIDE = f"""# Gen nền lều Hội Máy Quả bản 2 (một màu trơn)

Người dùng dặn 2026-12-04: vẫn nét cũ nhưng tường lều một màu trơn, mờ nhẹ để nổi bật máy quả và Lão Mực.

## Lượt 1: `luot_1_nen.txt`

Đường dẫn file prompt: `{os.path.join(HERE, "luot_1_nen.txt")}`

Ảnh mẫu:
1. `{OLD}`: nền lều hiện tại, 752 x 1344, sọc vàng tím, bục thảm đỏ giữa dưới, quầy gỗ mặt nỉ xanh bên phải, thùng bi bên trái.
2. `{STYLE}`: ảnh mốc nét vẽ của game (bút mực nâu, chì màu, sáp).

Lưu: `{SAVE}` (trùng tên thì `_2`, `_3`).

Cách kiểm: tường lều một màu tím mận, không sọc; bục, quầy, thùng, đèn lồng, cờ đúng chỗ như ảnh 1; mép trên quầy thẳng ngang ở ~59 %
chiều cao; không có nhân vật, không chữ, không bóng đổ.

Câu sửa nhanh: "Keep the layout of image 1 exactly; only repaint the striped wall as one plain muted plum purple."

Sau khi duyệt: `py -3 -I lam_mo.py` (phóng 2k, đo mép quầy, làm mờ nhẹ, chép vào Unity).
"""

open(os.path.join(HERE, "luot_1_nen.txt"), "w", encoding="utf-8").write(PROMPT)
open(os.path.join(HERE, "HUONG_DAN.md"), "w", encoding="utf-8").write(GUIDE)
print(os.path.join(HERE, "luot_1_nen.txt"))

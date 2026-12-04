# Tờ bố cục cho nền Chợ đen bản sân khấu (người dùng 2026-12-04 "chợ đen nhìn vẫn xấu, sáng tạo lên"): khung 9:16 (864 x 1536), các ô màu
# chỉ chỗ cho GPT (không chữ): đỏ = đầu + thân lão Quạ, tím = hai vạt áo mở (lót áo), xanh lam = 6 túi trống (game cắm hàng vào),
# cam = vali hàng đêm, xanh lá = vùng để trống cho bóng thoại / nút (game vẽ).
# v1 (bo_cuc.png): GPT vẽ túi nhỏ, hàng sát nhau (cách 9 % chiều cao) → không đủ chỗ cho món + thẻ giá. v2 (bo_cuc_v2.png): túi to,
# hàng cách 14 %, áo dài tới mắt cá; dải 7–17 % trống cho bóng thoại rộng, đáy 88–100 % trống cho hàng nút.
# Chiều ngang: màn 1080 x 2340 cắt mỗi bên 8,8 % ảnh, nên mọi thứ cần thấy nằm trong 9–91 %.
# Chạy: py -3 -I bo_cuc.py → bo_cuc.png (v1) + bo_cuc_v2.png (v2)
import os
from PIL import Image, ImageDraw

W, H = 864, 1536
HERE = os.path.dirname(os.path.abspath(__file__))
GREEN, RED, PURPLE, BLUE, ORANGE = (150, 210, 150), (220, 90, 80), (120, 90, 170), (90, 150, 230), (240, 160, 70)


def make(name, boxes):
    im = Image.new("RGB", (W, H), (200, 200, 205))
    d = ImageDraw.Draw(im)
    for x0, y0, x1, y1, col in boxes:  # theo phần trăm
        d.rectangle([x0 * W / 100, y0 * H / 100, x1 * W / 100, y1 * H / 100], fill=col, outline=(40, 40, 40), width=3)
    im.save(os.path.join(HERE, name))


def pockets(cxs, cys, hw, hh):
    return [(cx - hw, cy - hh, cx + hw, cy + hh, BLUE) for cx in cxs for cy in cys]


# v1
make("bo_cuc.png", [
    (0, 0, 100, 8, GREEN), (6, 9.5, 38, 21, GREEN),
    (38, 8, 62, 24, RED), (36, 24, 64, 66, RED),
    (10, 23, 36, 64, PURPLE), (64, 23, 90, 64, PURPLE),
    *pockets((23, 77), (31, 44, 57), 9, 4.2),
    (30, 66, 70, 79, ORANGE),
    (0, 86, 100, 100, GREEN),
])

# v2: túi tâm x 23,5 % / 76,5 %, y 40 / 54 / 68 %, cỡ 22 % x 9,2 %
make("bo_cuc_v2.png", [
    (8, 7, 92, 17, GREEN),
    (38, 16, 62, 31, RED), (38, 31, 62, 76, RED),
    (9, 30, 38, 77, PURPLE), (62, 30, 91, 77, PURPLE),
    *pockets((23.5, 76.5), (40, 54, 68), 11, 4.6),
    (33, 76, 67, 87, ORANGE),
    (0, 88, 100, 100, GREEN),
])
print("ok")

# Cắt icon tài nguyên Nhà (gỗ, quặng, bánh) từ tờ GPT 2.6 (Magnific, 2026-11-28; to_tai_nguyen.png: lưới 2 x 2 ô 512, ô dưới phải trống;
# ảnh mẫu nét là ../thuong_v1/to_a.png, to_b.png) ra Assets/03 Art/Icons/icon_<tên>.png vuông 384 như cat_icon.py của thuong_v1.
# py -3 -I cat_icon.py [thư mục ra]   (mặc định Assets/03 Art/Icons)
import os, sys
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
DST = sys.argv[1] if len(sys.argv) > 1 else os.path.normpath(os.path.join(HERE, "..", "..", "..", "Assets", "03 Art", "Icons"))
SIZE, MARGIN = 384, 0.03
PICK = [("wood", 0, 0), ("ore", 1, 0), ("bread", 0, 1)]

os.makedirs(DST, exist_ok=True)
im0 = np.array(Image.open(os.path.join(HERE, "to_tai_nguyen.png")).convert("RGBA"))
for name, cx, cy in PICK:
    cell = im0[cy * 512:(cy + 1) * 512, cx * 512:(cx + 1) * 512].copy()
    a = cell[..., 3]
    a[a < 10] = 0  # bỏ hạt mờ lác đác quanh hình
    ys, xs = np.nonzero(a > 0)
    piece = Image.fromarray(cell[ys.min():ys.max() + 1, xs.min():xs.max() + 1])
    inner = int(SIZE * (1 - 2 * MARGIN))
    s = inner / max(piece.size)
    piece = piece.resize((max(1, round(piece.width * s)), max(1, round(piece.height * s))), Image.LANCZOS)
    out = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    out.alpha_composite(piece, ((SIZE - piece.width) // 2, (SIZE - piece.height) // 2))
    out.save(os.path.join(DST, f"icon_{name}.png"))
    print(name, piece.size, "->", os.path.join(DST, f"icon_{name}.png"))

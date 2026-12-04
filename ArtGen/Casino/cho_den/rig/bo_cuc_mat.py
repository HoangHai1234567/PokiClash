# Ảnh mẫu cho tờ mắt / miệng lão Quạ (Chợ Đen bản rig): dau_to.png = đầu cắt từ tai_ve/goc_rig.png phóng x2 (ảnh mẫu 1),
# bo_cuc_mat.png = lưới 4 x 4 ô trên nền xanh lơ (2 hàng trên vàng: mắt + mày, 2 hàng dưới đỏ: miệng), chỉ chỉ chỗ.
# Chạy: py -3 -I bo_cuc_mat.py
import os
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
src = Image.open(os.path.join(HERE, "tai_ve", "goc_rig.png")).convert("RGB")
src.crop((290, 30, 730, 380)).resize((880, 700), Image.LANCZOS).save(os.path.join(HERE, "dau_to.png"))
W, H = 1024, 1536
im = Image.new("RGB", (W, H), (58, 208, 255))
d = ImageDraw.Draw(im)
cw, ch = W // 4, H // 4
for r in range(4):
    for c in range(4):
        col = (250, 210, 60) if r < 2 else (230, 70, 70)
        x0, y0 = c * cw, r * ch
        if r < 2:
            d.rounded_rectangle([x0 + 22, y0 + 120, x0 + cw - 22, y0 + ch - 120], 30, fill=col)
        else:
            d.rounded_rectangle([x0 + 40, y0 + 140, x0 + cw - 40, y0 + ch - 140], 30, fill=col)
im.save(os.path.join(HERE, "bo_cuc_mat.png"))
print("ok")

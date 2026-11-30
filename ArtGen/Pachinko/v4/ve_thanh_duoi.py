# Hàng thanh dưới tủ hải trình (người dùng 2026-11-30: "thanh fill hồng đang lỗi bị stretch không match"; "số bóng bên phải to quá,
# làm thanh to lên căn giữa"; "phần thưởng nhìn không rõ"). Vẽ hai mảnh cho MachineV2Menu (bố cục bản 2, nhánh hải trình):
# - pk_lap_thanh.png: phần tô của thanh (túi bi, mốc quà): viên thuốc trắng nét chì để code tô màu, hai đầu tròn; viền 9 mảnh 32 (nửa cao)
#   để kéo dài không méo, code đặt pixelsPerUnitMultiplier = cao ảnh / cao lúc hiện cho đầu tròn đúng nửa cao.
# - pk_v2_dem_bi.png: chỉ vòng lỗ bi của pk_v2_dem (cùng cỡ ảnh, phần còn lại trong suốt), đặt đè đúng chỗ khung đếm, trên phần tô:
#   phần tô chui dưới vành lỗ như chảy ra từ lỗ bi.
# Chạy: py -3 -I ArtGen/Pachinko/v4/ve_thanh_duoi.py [--assets]  → ArtGen/Pachinko/v4/out/ hoặc Assets/03 Art/Pachinko/.
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.environ.get("POKI_PROJ") or os.path.normpath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(PROJ, "ArtGen", "Shop", "v3"))
from PIL import Image, ImageChops  # noqa: E402

import ve_ui as v  # noqa: E402

ART = os.path.join(PROJ, "Assets", "03 Art", "Pachinko")
OUT = ART if "--assets" in sys.argv else os.path.join(HERE, "out")

# vòng lỗ bi trong pk_v2_dem (492×146): tâm, bán kính tới mép ngoài nét mực (đo: trái 6, trên 5, dưới 139, mép phải vành ở x≈137)
PORT_C, PORT_R = (71.5, 72.0), 66.5


def save(im, name):
    os.makedirs(OUT, exist_ok=True)
    im.save(os.path.join(OUT, name + ".png"))
    print(name, im.size)


def fill_pill(w=192, h=64, line=3.0):
    S = v.SS
    r = h / 2
    path = v.rr_path(line / 2 + 1, line / 2 + 1, w - line / 2 - 1, h - line / 2 - 1, r - line / 2 - 1)
    ring, shape = v.hand_stroke(w, h, path, line, 511, wob=0.5, var=0.15, double=False)
    lum = v.tex_fill(w, h, 513, level=255, spacing=6, drop=(10, 22), grain_amp=5)
    # mép tối hơn chút (nhân màu thành mép đậm của chính màu đó), không bóng
    edge = ring.point(lambda a: 255 - a * 70 // 255)
    lum = ImageChops.multiply(lum, edge)
    im = Image.merge("RGBA", (lum, lum, lum, shape))
    im = im.resize((w, h), Image.LANCZOS)
    save(im, "pk_lap_thanh")


def porthole():
    src = Image.open(os.path.join(ART, "pk_v2_dem.png")).convert("RGBA")
    w, h = src.size
    S = 4
    mask = Image.new("L", (w * S, h * S), 0)
    from PIL import ImageDraw
    cx, cy = PORT_C
    ImageDraw.Draw(mask).ellipse([(cx - PORT_R) * S, (cy - PORT_R) * S, (cx + PORT_R) * S, (cy + PORT_R) * S], fill=255)
    mask = mask.resize((w, h), Image.LANCZOS)
    a = ImageChops.multiply(src.getchannel("A"), mask)
    out = src.copy()
    out.putalpha(a)
    save(out, "pk_v2_dem_bi")


if __name__ == "__main__":
    fill_pill()
    porthole()

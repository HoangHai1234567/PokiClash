# Đưa lão Quạ có xương vào Unity (người dùng 2026-12-04: "có thể rig xương vào làm animation cho nó thì sao?"):
#  - nền mới không có lão Quạ, không có vali: ảnh nền trống tai_ve/nen_trong.png (gen sửa từ nen_quay_v2, khớp lệch < 0,2 px) phóng
#    lên khung 1144 x 2044 và làm nét cho bằng nền cũ, chỉ dán vào vùng con quạ + vali cũ (ngoài vùng đó giữ nguyên nền cũ phóng x2)
#    -> Assets/03 Art/Casino/Cho/cho_nen_quay.jpg (đè bản cũ; bản cũ sao lưu ở soi/cho_nen_quay_cu.jpg lần chạy đầu);
#  - vali đóng cắt riêng từ nền cũ (vẽ TRƯỚC chân lão): q_vali_dong.png + khung đặt (điểm ảnh nền 1144) in ra;
#  - rig: atom/export/lao_qua_nen.atomik (atlas bảng 256 màu, nen_atlas.py) -> Assets/03 Art/Casino/Cho/lao_qua.bytes.
# Chạy: py -3 -I dua_vao_unity.py [--assets]  (ra rig/ra_unity/ hoặc thẳng Assets; sau chuan_bi.py, dung_rig.py, hoat_anh.py, atom export, nen_atlas.py)
import json
import os
import shutil
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
CHO = os.path.dirname(HERE)
ROOT = os.path.abspath(os.path.join(CHO, "..", "..", ".."))
ASSETS = os.path.join(ROOT, "Assets", "03 Art", "Casino", "Cho")
# Unity đang cho phiên khác mượn thì ghi ra thư mục chờ (mặc định), --assets ghi thẳng vào Assets
OUT = ASSETS if "--assets" in sys.argv else os.path.join(HERE, "ra_unity")
os.makedirs(OUT, exist_ok=True)
SOI = os.path.join(HERE, "soi")
W, H = 1144, 2044
K752 = W / 752.0

old_x2 = Image.open(os.path.join(CHO, "v2", "tai_ve", "nen_quay_v2_x2.jpg")).convert("RGB").resize((W, H), Image.LANCZOS)
old_s = Image.open(os.path.join(CHO, "v2", "tai_ve", "nen_quay_v2.png")).convert("RGB")
plate_s = Image.open(os.path.join(HERE, "tai_ve", "nen_trong.png")).convert("RGB")
assert old_s.size == plate_s.size == (752, 1344)

# ---- vùng con quạ + vali cũ (so ở cỡ 752 rồi phóng) ----
a = np.asarray(old_s).astype(int)
b = np.asarray(plate_s).astype(int)
d = (np.abs(a - b).sum(2) > 60).astype(np.uint8)
d = cv2.morphologyEx(d, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
n, lab, st, _ = cv2.connectedComponentsWithStats(d)
big = 1 + int(np.argmax(st[1:, 4]))
zone = (lab == big).astype(np.uint8)
zone = cv2.morphologyEx(zone, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
zone = cv2.dilate(zone, np.ones((9, 9), np.uint8))
zone = cv2.resize(zone * 255, (W, H), interpolation=cv2.INTER_LINEAR).astype(np.float32) / 255
zone = cv2.GaussianBlur(zone, (0, 0), 5)
zone = np.clip(zone * 1.6, 0, 1)[..., None]

# ---- nền trống phóng lên 1144 + làm nét cho bằng nền cũ (đo độ nét ở dải tường trái, vùng không đổi) ----
plate = np.asarray(plate_s.resize((W, H), Image.LANCZOS)).astype(np.float32)
oldv = np.asarray(old_x2).astype(np.float32)


def sharp(img, amt):
    bl = cv2.GaussianBlur(img, (0, 0), 1.2)
    return np.clip(img + (img - bl) * amt, 0, 255)


def lapv(img, box):
    x0, y0, x1, y1 = box
    g = cv2.cvtColor(img[y0:y1, x0:x1].astype(np.uint8), cv2.COLOR_RGB2GRAY)
    return cv2.Laplacian(g, cv2.CV_64F).var()


REF = (10, 260, 160, 1600)
want = lapv(oldv, REF)
best = min((abs(lapv(sharp(plate, t), REF) - want), t) for t in np.arange(0, 3.01, 0.1))[1]
print(f"độ nét nền cũ {want:.0f}, nền trống {lapv(plate, REF):.0f} -> làm nét {best:.1f} ({lapv(sharp(plate, best), REF):.0f})")
plate = sharp(plate, best)
new = oldv * (1 - zone) + plate * zone
dst_bg = os.path.join(OUT, "cho_nen_quay.jpg")
bak = os.path.join(SOI, "cho_nen_quay_cu.jpg")
if not os.path.exists(bak) and os.path.exists(os.path.join(ASSETS, "cho_nen_quay.jpg")):
    shutil.copy2(os.path.join(ASSETS, "cho_nen_quay.jpg"), bak)
Image.fromarray(new.astype(np.uint8)).save(dst_bg, quality=92)

# ---- vali đóng: khác nền trống, từ thân vali (y >= 1541) trở xuống; quai (vòm) cắt theo đa giác, lòng quai trong suốt ----
BOX = (300, 1480, 830, 1840)
x0, y0, x1, y1 = BOX
dv = np.abs(oldv - plate).sum(2)
dv = cv2.GaussianBlur(dv, (0, 0), 0.8)
m = (dv > 70).astype(np.uint8)
yy, xx = np.mgrid[0:H, 0:W]
TOP = 1541
arch = Image.new("L", (W, H), 0)
ImageDraw.Draw(arch).polygon([(482, 1552), (483, 1520), (493, 1504), (511, 1494), (540, 1490), (590, 1490), (619, 1494), (637, 1504),
                              (647, 1520), (649, 1552)], fill=255)
arch = np.asarray(arch) > 0
hole = Image.new("L", (W, H), 0)
ImageDraw.Draw(hole).polygon([(519, 1546), (521, 1538), (531, 1533), (548, 1531), (584, 1531), (601, 1533), (610, 1538), (612, 1546)], fill=255)
hole = np.asarray(hole) > 0
px = oldv
R, G, B = px[..., 0], px[..., 1], px[..., 2]
# màu vali: nâu, cam, vàng đồng, miếng vá kem (R > B nhiều, G không dưới B); giày lão (đỏ mận, G < B) và vạt áo, đá lát (tím) loại
colorok = (R > B + 25) & (G > B - 2)
ink = np.maximum(np.maximum(R, G), B) < 95
keep = np.zeros((H, W), bool)
keep[y0:y1, x0:x1] = True
region = keep & (m > 0) & ((yy >= TOP - 12) | arch)
core = (region & colorok).astype(np.uint8)
core = cv2.morphologyEx(core, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
n, lab, st, _ = cv2.connectedComponentsWithStats(core)
main = 1 + int(np.argmax(st[1:, 4]))
core = (lab == main).astype(np.uint8)


def fill_holes(msk, ymin):
    inv = 1 - msk
    n, lab, st, _ = cv2.connectedComponentsWithStats(inv)
    for i in range(1, n):
        if st[i, 4] < 6000 and st[i, 1] >= ymin:
            msk[lab == i] = 1
    return msk


core = fill_holes(core, TOP - 2)
# nét mực viền vali: mực sát lõi màu (trong 7 px), không lấy mực trong lòng quai
rim = cv2.dilate(core, np.ones((15, 15), np.uint8)) > 0
case = (core > 0) | (rim & ink & region & ~hole)
case = cv2.morphologyEx(case.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
case[hole & ~colorok] = 0
n, lab, st, _ = cv2.connectedComponentsWithStats(case)
case = (lab == 1 + int(np.argmax(st[1:, 4]))).astype(np.uint8)
case = fill_holes(case, TOP - 2)
alpha = cv2.GaussianBlur(case.astype(np.float32), (0, 0), 0.7)
ys_, xs_ = np.where(case > 0)
cx0, cy0, cx1, cy1 = xs_.min() - 2, ys_.min() - 2, xs_.max() + 3, ys_.max() + 3
rgba = np.dstack([oldv, alpha * 255]).astype(np.uint8)[cy0:cy1, cx0:cx1]
Image.fromarray(rgba, "RGBA").save(os.path.join(OUT, "q_vali_dong.png"))
print("vali đóng: khung", [int(cx0), int(cy0), int(cx1 - cx0), int(cy1 - cy0)])
soi = Image.new("RGBA", (cx1 - cx0, cy1 - cy0), (255, 0, 255, 255))
soi.alpha_composite(Image.fromarray(rgba, "RGBA"))
soi.convert("RGB").save(os.path.join(SOI, "vali_dong.png"))

# ---- rig ----
src = os.path.join(HERE, "atom", "export", "lao_qua_nen.atomik")
shutil.copy2(src, os.path.join(OUT, "lao_qua.bytes"))
print("rig:", os.path.getsize(src) // 1024, "KB -> lao_qua.bytes")

# ảnh soi: nền mới + vali
prev = Image.fromarray(new.astype(np.uint8)).convert("RGBA")
prev.alpha_composite(Image.fromarray(rgba, "RGBA"), (int(cx0), int(cy0)))
prev.convert("RGB").resize((W // 2, H // 2), Image.LANCZOS).save(os.path.join(SOI, "nen_moi.png"))
json.dump({"vali_dong": [int(cx0), int(cy0), int(cx1 - cx0), int(cy1 - cy0)]}, open(os.path.join(HERE, "dua_vao.json"), "w"), indent=1)

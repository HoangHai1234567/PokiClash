# Chợ đen bản sân khấu (người dùng 2026-12-04 "chợ đen nhìn vẫn xấu, sáng tạo lên"): lão Quạ buôn lậu mở áo khoác, hàng cắm trong 6 túi
# lót áo, vali dưới chân (đêm mở ra, 2 ô hàng đêm). Ảnh gen trên Magnific (luot_2_nen_v2.txt, luot_3_vat_pham.txt), nền phóng ×2.
# Script này:
#  - nền tai_ve/nen_quay_v2_x2.jpg → Assets/03 Art/Casino/Cho/cho_nen_quay.jpg (1144 x 2044, cỡ nền phủ màn như lều);
#  - cắt MẶT TRƯỚC 6 túi (vải túi từ vành trước xuống, gồm nét viền) thành q_tui_<i>.png để game vẽ: nền → món → mặt trước túi
#    (món cắm trong túi, kiểu "lỗ hai lớp"); toạ độ túi in ra + ghi cho_quay.json (đơn vị điểm ảnh nền 1144 x 2044);
#  - tờ vật phẩm tai_ve/vat_pham.png: vali mở (q_vali_mo + q_vali_mo_truoc: thành trước từ vành ngăn xuống, vẽ đè lên món trong ngăn),
#    thẻ giá kraft ghim băng (q_the_gia), khung dấu mộc đỏ (q_dau_moc), giỏ cá (q_gio_ca), đuôi bóng thoại (q_duoi_thoai);
#  - đo khung vali đóng trên nền (chỗ đặt vali mở ban đêm).
# Chạy: py -3 -I dua_vao_unity.py   (rồi trong Unity: menu dựng Chợ đen; CasinoMarketMenu đọc số đã chép vào hằng)
import json
import os
import sys

import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
OUT = os.environ.get("CHO_OUT") or os.path.join(PROJ, "Assets", "03 Art", "Casino", "Cho")  # CHO_OUT: thư mục thử
TV = os.path.join(HERE, "tai_ve")
W, H = 1144, 2044

nen = Image.open(os.path.join(TV, "nen_quay_v2_x2.jpg")).convert("RGB").resize((W, H), Image.LANCZOS)
nen.save(os.path.join(OUT, "cho_nen_quay.jpg"), quality=92)
info = {"nen": [W, H], "tui": [], "vali": None}

# ---- 6 túi: vải túi xanh xám (R ≈ G, B cao) trên lót áo chàm tối (R > G) ----
sm = np.asarray(nen.filter(ImageFilter.MedianFilter(7))).astype(int)
R, G, B = sm[..., 0], sm[..., 1], sm[..., 2]
m = (G > 62) & (B > 118) & (np.abs(R - G) < 28) & (B - R > 30)
m[: int(H * 0.30)] = False
m[int(H * 0.76):] = False
m = ndimage.binary_opening(m, iterations=3)
lab, n = ndimage.label(m)
sizes = ndimage.sum(m, lab, range(1, n + 1))
keep = [i + 1 for i in np.argsort(sizes)[::-1][:6]]
boxes = []
yy, xx = np.mgrid[-5:6, -5:6]
disk5 = (xx * xx + yy * yy) <= 25
for k in keep:
    # lấp vết chỉ khâu vàng (vệt mảnh) nhưng không lấp lòng túi tối (cao ~35 px): đóng bán kính 5, không fill_holes
    reg = ndimage.binary_closing(lab == k, structure=disk5)
    ys, xs = np.nonzero(reg)
    bx0, bx1 = xs.min(), xs.max()
    # mặt trước túi: mỗi cột lấy dải vải LIỀN từ đáy túi đi lên (bỏ vành sau + lòng túi phía trên vành trước)
    tops = {}
    for x in range(bx0, bx1 + 1):
        col = np.nonzero(reg[:, x])[0]
        if len(col) == 0:
            continue
        y = col.max()
        gap = 0
        top = y
        while y > col.min() - 1 and gap <= 3:
            if reg[y, x]:
                top = y
                gap = 0
            else:
                gap += 1
            y -= 1
        tops[x] = (top, col.max())
    # cột sát mép trái / phải: góc túi nối vành sau với mặt trước, dải liền chạy lên tận vành sau; ghìm không cao hơn
    # vành trước ở phần giữa quá 10 px
    mid = [tops[x][0] for x in tops if bx0 + 0.1 * (bx1 - bx0) <= x <= bx1 - 0.1 * (bx1 - bx0)]
    lim = min(mid) - 10
    front = np.zeros_like(reg)
    for x, (t, b) in tops.items():
        front[max(t, lim): b + 1, x] = True
    ys, xs = np.nonzero(front)
    boxes.append((xs.min(), ys.min(), xs.max(), ys.max(), front))
# thứ tự: cột trái trên → dưới, rồi cột phải trên → dưới (khớp ô 0..5 của game)
boxes.sort(key=lambda b: (b[0] > W / 2, b[1]))
yy, xx = np.mgrid[-6:7, -6:7]
disk = (xx * xx + yy * yy) <= 36
src = np.asarray(nen)
for i, (x0, y0, x1, y1, reg) in enumerate(boxes):
    # nới 6 px gồm nét viền mực + vành trước của miệng túi
    reg = ndimage.binary_dilation(reg, structure=disk)
    ys, xs = np.nonzero(reg)
    x0, y0, x1, y1 = xs.min() - 2, ys.min() - 2, xs.max() + 3, ys.max() + 3
    a = (reg[y0:y1, x0:x1] * 255).astype(np.uint8)
    a = np.asarray(Image.fromarray(a).filter(ImageFilter.GaussianBlur(0.8)))
    rgba = np.dstack([src[y0:y1, x0:x1], a])
    Image.fromarray(rgba, "RGBA").save(os.path.join(OUT, f"q_tui_{i}.png"))
    # vành trước ở giữa túi (món cắm từ đây xuống bị mặt trước che)
    cx = (x0 + x1) // 2
    rim = int(np.nonzero(reg[:, cx])[0].min())
    info["tui"].append([int(x0), int(y0), int(x1 - x0), int(y1 - y0), rim])
    print(f"túi {i}: x {x0} y {y0} w {x1 - x0} h {y1 - y0} vành giữa {rim}  (tâm {100 * (x0 + x1) / 2 / W:.1f} %, {100 * (y0 + y1) / 2 / H:.1f} %)")

# ---- vali đóng trên nền (đo bằng mắt trên ảnh 752 x 1344: x 212–528, y 985–1198 gồm quai; dò màu da lẫn miếng vá) ----
k = W / 752
info["vali"] = [round(212 * k), round(985 * k), round(316 * k), round(213 * k)]
print("vali đóng:", info["vali"])

# ---- tờ vật phẩm ----
vp = Image.open(os.path.join(TV, "vat_pham.png")).convert("RGBA")
A = np.asarray(vp)[..., 3] > 10
lab, n = ndimage.label(ndimage.binary_closing(A, iterations=4))
objs = ndimage.find_objects(lab)
parts = []
for i, sl in enumerate(objs):
    ys, xs = sl
    area = (lab[sl] == i + 1).sum()
    if area < 1500:
        continue
    parts.append((xs.start, ys.start, xs.stop, ys.stop, i + 1))
VW, VH = vp.size


def save_part(p, name, crop_y=None):
    x0, y0, x1, y1, k = p
    pad = 4
    x0, y0, x1, y1 = max(0, x0 - pad), max(0, y0 - pad), min(VW, x1 + pad), min(VH, y1 + pad)
    arr = np.asarray(vp).copy()
    arr[..., 3] = np.where(lab == k, arr[..., 3], 0)
    im = Image.fromarray(arr[y0:y1, x0:x1], "RGBA")
    im.save(os.path.join(OUT, name + ".png"))
    info[name] = [int(x0), int(y0), int(x1 - x0), int(y1 - y0)]
    print(name, info[name])
    return im, (x0, y0)


left = [p for p in parts if p[0] < VW * 0.45]
right = [p for p in parts if p[0] >= VW * 0.45]
vali = max(left, key=lambda p: (p[2] - p[0]) * (p[3] - p[1]))
vim, (vx0, vy0) = save_part(vali, "q_vali_mo")
# nắp vali mở dựng đứng cao gần bằng thân: đặt đè vali đóng trên nền thì nắp che hai túi hàng dưới. Ép nắp (trên bản lề, y 340 trên tờ)
# còn 40 % như nắp ngả hẳn ra sau
HINGE, SQ = 340 - vy0, 0.4
lid = vim.crop((0, 0, vim.width, HINGE))
lid = lid.resize((vim.width, round(HINGE * SQ)), Image.LANCZOS)
body = vim.crop((0, HINGE, vim.width, vim.height))
vim2 = Image.new("RGBA", (vim.width, lid.height + body.height), (0, 0, 0, 0))
vim2.paste(lid, (0, 0))
vim2.paste(body, (0, lid.height))
vim2.save(os.path.join(OUT, "q_vali_mo.png"))
shift = HINGE - lid.height
info["q_vali_mo"] = [vim2.width, vim2.height]
# thành trước vali mở: từ vành trên của thành trước (y 508 trên tờ, đo bằng mắt ở vali_crop) xuống
CUT = 508 - vy0 - shift
arr = np.asarray(vim2).copy()
arr[:CUT, :, 3] = 0
Image.fromarray(arr, "RGBA").save(os.path.join(OUT, "q_vali_mo_truoc.png"))
info["vali_mo_cat"] = CUT
# ngăn trong vali mở (đơn vị điểm ảnh tờ q_vali_mo đã ép nắp): trái, phải
info["vali_mo_ngan"] = [[140 - vx0, 360 - vy0 - shift, 225, 155], [380 - vx0, 360 - vy0 - shift, 230, 155]]
print("vali mở", info["q_vali_mo"], ": cắt thành trước ở", info["vali_mo_cat"], "ngăn", info["vali_mo_ngan"])

right.sort(key=lambda p: (p[1] > VH / 2, p[0]))
names = ["q_the_gia", "q_dau_moc", "q_gio_ca", "q_duoi_thoai"]
for p, nm in zip(right, names):
    save_part(p, nm)

with open(os.path.join(HERE, "cho_quay.json"), "w", encoding="utf-8") as f:
    json.dump(info, f, ensure_ascii=False, indent=1)
print("xong:", OUT)

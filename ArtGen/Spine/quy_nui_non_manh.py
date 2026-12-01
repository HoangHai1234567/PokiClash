# -*- coding: utf-8 -*-
"""Sơn Viên NHI (dạng 1 mới của `phu_van`, mã làm việc quy_nui_non, rig monster_3421; ghi chú inbox/quy_nui_non_ghichu.md): MẢNH.

Concept duyệt (tai_ve/L1_duyet.png = hướng A, người dùng chọn 2026-12-01) đã vẽ trên ảnh con gốc khung 0 idle (mau/goc_ca_con.png, cùng
khung 1536 × 1024, 1,16 px / đơn vị rig): mỗi khối đá của concept nằm đúng chỗ một nhóm part của họ. Con gốc là golem MẢNH CỨNG (mỗi part
bám một xương), nên mảnh của mình cũng là mảnh cứng một xương, đặt đúng chỗ concept (như tượng đá / monster_3423, skill mục 25).

Hai cách lấy mảnh:
- CẮT THẲNG từ concept (khối lộ trọn trên concept, viền kín): vai hai bên (+ mầm pha lê), nắm đấm hai bên, đùi hai bên, đầu, hàm dưới
  (môi dưới + hai nanh), mắt nhắm (dựng bằng mã). Vùng = các mảng kín giữa nét mực (bảng VUNG, số mảng của `vung`), nét mực chung giữ cho
  cả hai mảnh. Dưới hàm trong mảnh đầu tô lòng miệng tối (lộ ra khi há); chỗ hai nanh trong mảnh đầu tô da môi trên.
- GEN "ĐÚNG CHỖ, ĐÚNG CỠ" (khối có phần khuất): thân, hai cẳng chân + bàn chân, hai bắp tay, khố, hai cẳng tay, hông (tờ T1..T3).

    quy_nui_non_manh.py prompt       ba tờ mảnh → gui_gpt/quy_nui_non/luot_2_T1..T3.txt (+ HUONG_DAN.md mục Lượt 2)
    quy_nui_non_manh.py vung         bản đồ mảng kín của concept (số mảng) → mau/_vung.png
    quy_nui_non_manh.py cat_concept  cắt mảnh từ concept → manh/<tên>.png + manh/dat.json
    quy_nui_non_manh.py cat [tờ]     cắt tờ gen (tai_ve/M_<tờ>.png) → manh/<tên>.png
    quy_nui_non_manh.py ghep         ghép mọi mảnh theo thứ tự vẽ cạnh concept → manh/_ghep.png + IoU
Ảnh con gốc là của game tham khảo: chỉ dùng trong máy làm mẫu, không đăng công khai."""
import json
import os
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(HERE, "inbox", "quy_nui_non")
TAI = os.path.join(BASE, "tai_ve")
MAU = os.path.join(BASE, "mau")
MANH = os.path.join(BASE, "manh")
GUI = os.path.join(HERE, "gui_gpt", "quy_nui_non")
DUYET = os.path.join(TAI, "L1_duyet.png")
W, H = 1536, 1024
MUC = (60, 40, 24)                     # màu nét mực của concept (trung vị điểm lum < 60)


def Wp(p):
    return os.path.normpath(p)


def ghi(p, lines):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")


def luu(ten):
    out = os.path.join(TAI, ten + ".png")
    return out, [f"SAVE: save it as a PNG to {Wp(out)}",
                 f"If a file with that name already exists, save as {ten}_2.png, {ten}_3.png ... in the same folder. Do not edit, move or "
                 "delete any other file."]


# ================================================================ tờ gen
# tâm dự kiến (px concept) để gán cụm cắt ra đúng tên
TAM = {"than": (772, 470), "ban_g": (632, 830), "ban_x": (876, 830), "tren_g": (440, 545), "tren_x": (1062, 540), "kho": (767, 740),
       "canh_g": (430, 670), "canh_x": (1078, 665), "hong": (765, 690)}
NHOM = {
    "T1": [("than", "the BODY: the big round beige-brown stone BOULDER in the middle, under the head: about x 540 to x 1000, its round "
            "bottom edge at about y 700; keep its block lines exactly (the curved line under the chin across the upper chest, the curved line "
            "of the darker lower band, the darker left face), the thin diagonal AMBER crystal vein made of two diamond segments (about "
            "(700, 640)-(830, 555) and (840, 545)-(945, 490)), and the two dark brown joint patches beside the face (about x 625-680, "
            "y 306-400 left of the face and x 947-972, y 352-430 right of the face), which are part of the body",
            "draw it WITHOUT the head, WITHOUT the crown, WITHOUT the two shoulder boulders, WITHOUT the arms, WITHOUT the loincloth and "
            "WITHOUT the legs: where the head, the crown and the lower lip cover it, continue the boulder as plain beige-brown stone up to "
            "its ROUND TOP edge at about y 210 (a smooth round outline like the top of a big ball, centred at about x 772); where the "
            "two shoulder boulders cover it, continue its round left edge (about x 540 at y 400) and its round right edge (about x 1002 at "
            "y 400); at the bottom close it with its round bottom edge at about y 700; ONE closed round shape with the ink outline all the "
            "way round"),
           ("ban_g", "the LEFT FOOT: the dark brown ankle cuff (about x 600-686, y 779-836) and the beige foot with its two toes under it "
            "(about x 568-693, y 834-894)",
            "the top of the dark ankle cuff, hidden behind the thigh in image 1, continues up as a rounded dark brown cuff reaching about "
            "y 745 (the thigh is not drawn)"),
           ("ban_x", "the RIGHT FOOT: the dark brown ankle cuff (about x 833-918, y 780-837) and the beige foot with its two toes under it "
            "(about x 816-939, y 838-894)",
            "the top of the dark ankle cuff, hidden behind the thigh in image 1, continues up as a rounded dark brown cuff reaching about "
            "y 745 (the thigh is not drawn)")],
    "T2": [("tren_g", "the LEFT UPPER ARM block: the beige rounded stone block at about x 356-468, y 496-607 together with the dark brown "
            "inner face beside it (about x 470-537, y 515-589)",
            "its top, hidden behind the left shoulder boulder, continues UP as a rounded block end reaching about y 445; its bottom, hidden "
            "behind the forearm block, continues DOWN to a rounded end at about y 640 (the shoulder and the forearm are not drawn)"),
           ("tren_x", "the RIGHT UPPER ARM block: the beige stone block at about x 1061-1142, y 501-588 together with the dark brown face "
            "left of it (about x 979-1065, y 517-582)",
            "it is mostly hidden in image 1: draw it as one whole rounded stone block about x 975-1150, y 445-630 (its top continues up "
            "behind the right shoulder boulder, its bottom continues down behind the forearm block, its left end continues behind the "
            "body), keeping the visible parts exactly as in image 1"),
           ("kho", "the LOINCLOTH: the hanging flap of orange-brown hide at about x 711-824, y 703-823 with its torn pointed bottom edge",
            "its top, hidden behind the body in image 1, continues up to a straight top edge at about y 655 (as if tied round the waist)")],
    "T3": [("canh_g", "the LEFT FOREARM block: the big beige stone block with its darker left face at about x 342-522, y 584-747",
            "its lower part, hidden behind the left fist in image 1, continues down to a rounded bottom edge at about y 765 (the fist is "
            "not drawn)"),
           ("canh_x", "the RIGHT FOREARM block: the big beige stone block with its darker right face at about x 985-1167, y 572-733",
            "its lower part, hidden behind the right fist in image 1, continues down to a rounded bottom edge at about y 765 (the fist is "
            "not drawn)"),
           ("hong", "the HIPS: a very dark brown (#3C2414, almost the colour of the ink) rounded hip stone under the body, from about x 630 "
            "to x 900 and from about y 645 to y 740 (in image 1 only small dark bits of it show between the body, the thighs and the "
            "loincloth)",
            "draw it as ONE simple closed rounded dark shape, a wide rounded pelvis stone, whole, as if the body, the thighs and the "
            "loincloth were removed; flat dark brown with a faint crayon texture")],
}
ANH1 = ("the APPROVED picture of our character, 1536x1024, white background: a young stone gorilla seen from the front, built from big "
        "rounded beige-brown rock blocks: a gorilla face with amber eyes and two small tusks, a crown of three blunt stone spikes, two "
        "round shoulder boulders with amber crystal buds, two arms of stone blocks ending in big fists, a big round boulder body with a "
        "thin diagonal amber crystal vein, a small orange-brown hide loincloth, two short legs with dark ankle cuffs and round feet. "
        "Hand-drawn: wobbly dark-brown ink line, crayon hatching, flat colours.")
STYLE = ("Same wobbly dark-brown ink line (about 8 px), same colours, same crayon hatching, same completely flat colouring as image 1 (no "
         "shading, no highlights, no glow, no shadows).")


def prompt_manh():
    hd = os.path.join(GUI, "HUONG_DAN.md")
    cu = open(hd, encoding="utf-8").read().split("\n## Lượt 2")[0].rstrip("\n")
    gd = ["", "## Lượt 2: mảnh đúng chỗ, đúng cỡ trên concept duyệt (2026-12-01, agent dạng 1)", "",
          f"Ảnh mẫu duy nhất (ảnh 1) = `{Wp(DUYET)}`: concept duyệt (1536 × 1024, nền trắng: vượn đá non nhìn thẳng). Mỗi tờ vài khối đá "
          "không chạm nhau, đúng chỗ, đúng cỡ, vẽ đủ phần bị che. Các khối lộ trọn trên concept (vai, nắm đấm, đùi, đầu, hàm) Claude cắt thẳng "
          "từ concept, không gen. Gen: `py -3 -I ArtGen/Spine/gen_magnific.py <file>` (95 credit / tờ) hoặc `gen.py` (Codex).", ""]
    for nh, ds in NHOM.items():
        out, save = luu(f"M_{nh}")
        p = os.path.join(GUI, f"luot_2_{nh}.txt")
        t = ["IMAGES (attached in this order; open each from its path):", f"image 1 = {Wp(DUYET)}: {ANH1}", ""] + save + ["",
             "TASK: redraw image 1 with ONLY the parts listed under KEEP, each in exactly the SAME POSITION and at exactly the SAME SIZE as in "
             "image 1 (if the new picture were laid over image 1, every kept part must coincide with image 1). REMOVE everything else (leave "
             "pure white there). " + STYLE + " Do not move, resize, rotate or redesign anything. Each kept part is ONE CLOSED SHAPE with the "
             "dark-brown ink outline all the way round; where it is hidden behind another part in image 1, draw the hidden portion as it "
             "would continue (same colours, same flat crayon colouring). Keep a clear white gap (at least 20 px) between the kept parts.",
             "", "KEEP:"]
        t += [f"{i}. {mt}: {kh}." for i, (_, mt, kh) in enumerate(ds, 1)]
        t += ["", "CANVAS: landscape 1536x1024, plain pure-white background (#FFFFFF), no labels, no shadows, no sparkles."]
        ghi(p, t)
        gd += [f"- **{nh}** ({', '.join(x for x, _, _ in ds)}): chỉ gửi đường dẫn `{Wp(p)}`; ảnh lưu vào `{Wp(out)}`."]
        print(p)
    gd += ["", "Từng ảnh về trông thế nào: nền trắng 1536 × 1024, chỉ còn vài khối đá nâu be (T1: thân tròn to giữa + hai bàn chân dưới; T2: hai "
           "bắp tay + khố; T3: hai cẳng tay + khối hông tối), mỗi khối nằm đúng chỗ của nó trên concept.", "",
           "Kiểm: từng khối trùng chỗ, cỡ với concept (`quy_nui_non_manh.py ghep`); phần bị che vẽ đủ, viền kín; không thừa khối khác; nền "
           "trắng tinh. Câu sửa nhanh: \"keep every part exactly where it is in image 1, same size; draw the hidden part completely\"."]
    ghi(hd, (cu + "\n" + "\n".join(gd)).split("\n"))


# ================================================================ chung
def el(r):
    r = max(1, int(round(r)))
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))


def nen(A):
    trang = (A.min(2) > 236).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(trang, 4)
    bg = np.zeros(trang.shape, bool)
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if x == 0 or y == 0 or x + w == A.shape[1] or y + h == A.shape[0]:
            bg |= lab == i
    return bg


def nap_dat():
    pd = os.path.join(MANH, "dat.json")
    return json.load(open(pd, encoding="utf-8")) if os.path.exists(pd) else {}


def ghi_dat(DATJ):
    os.makedirs(MANH, exist_ok=True)
    json.dump(DATJ, open(os.path.join(MANH, "dat.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)


def luu_rgba(rgba, ten, DATJ, x0, y0, nguon):
    """ghi mảnh RGBA (đã cắt sát) + hộp đặt (px concept)."""
    al = rgba[..., 3] > 0
    ys, xs = np.nonzero(al)
    a0, b0, a1, b1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
    rgba = rgba[b0:b1, a0:a1]
    os.makedirs(MANH, exist_ok=True)
    Image.fromarray(rgba.astype(np.uint8), "RGBA").save(os.path.join(MANH, ten + ".png"))
    DATJ[ten] = dict(hop=[int(x0 + a0), int(y0 + b0), int(x0 + a1), int(y0 + b1)], nguon=nguon)
    return DATJ[ten]["hop"]


def luu_manh(A, m, ten, DATJ, nguon, mem=0.8):
    """mảnh = điểm ảnh A trong mặt nạ m (px concept), mép alpha mờ nhẹ; nét viền ngoài giữ nguyên màu mực."""
    ys, xs = np.nonzero(m)
    x0, y0, x1, y1 = max(0, xs.min() - 3), max(0, ys.min() - 3), min(W, xs.max() + 4), min(H, ys.max() + 4)
    rgb = A[y0:y1, x0:x1].astype(np.uint8).copy()
    mm = m[y0:y1, x0:x1]
    al = cv2.GaussianBlur(mm.astype(np.float32), (0, 0), mem) if mem > 0 else mm.astype(np.float32)
    al = np.where(mm, np.maximum(al, 0.5), al)
    # điểm mép (nửa trong) lấy màu mực: khỏi viền giấy trắng khi alpha < 1
    vien = cv2.dilate(mm.astype(np.uint8), el(2)).astype(bool) & ~cv2.erode(mm.astype(np.uint8), el(2)).astype(bool)
    rgb[vien & (rgb.astype(np.int32).mean(2) > 200)] = MUC           # chỉ điểm giấy trắng ở mép (không tô sẫm mép giáp mảnh khác)
    rgba = np.dstack([rgb, (np.clip(al, 0, 1) * 255).astype(np.uint8)])
    return luu_rgba(rgba, ten, DATJ, x0, y0, nguon)


# ================================================================ cắt thẳng từ concept
def nap_concept():
    return np.asarray(Image.open(DUYET).convert("RGB").resize((W, H), Image.LANCZOS)).astype(np.int32)


def ban_do(A):
    """mảng kín giữa nét mực (lum < 70), 4-liền; nền trắng nối mép không tính."""
    L = A.mean(2)
    muc = L < 70
    bg = nen(A)
    n, lab, st, cen = cv2.connectedComponentsWithStats(((~muc) & (~bg)).astype(np.uint8), 4)
    return lab, st, cen, muc, bg


def tim_mang(lab, st, diem):
    """số mảng chứa điểm (x, y) px concept (chống lệch: nếu điểm rơi vào mực thì lấy mảng to nhất trong ô 9 × 9)."""
    x, y = diem
    k = int(lab[y, x])
    if k:
        return k
    o = lab[y - 4:y + 5, x - 4:x + 5].ravel()
    o = o[o > 0]
    return int(np.bincount(o).argmax()) if len(o) else 0


def vung():
    A = nap_concept()
    lab, st, cen, muc, bg = ban_do(A)
    n = lab.max() + 1
    rng = np.random.RandomState(3)
    col = rng.randint(60, 255, (n, 3))
    ov = A.astype(np.uint8).copy()
    m = lab > 0
    ov[m] = (0.45 * ov[m] + 0.55 * col[lab[m]]).astype(np.uint8)
    im = Image.fromarray(ov).resize((W * 2, H * 2), Image.NEAREST)
    d = ImageDraw.Draw(im)
    for i in range(1, n):
        if st[i, 4] < 150:
            continue
        x, y = cen[i]
        d.text((x * 2 - 10, y * 2 - 10), str(i), fill=(0, 0, 0), stroke_width=2, stroke_fill=(255, 255, 255))
    os.makedirs(MAU, exist_ok=True)
    im.crop((600, 200, 2440, 1860)).save(os.path.join(MAU, "_vung.png"))
    print(os.path.join(MAU, "_vung.png"))


# điểm hạt (px concept) chọn mảng kín cho từng mảnh cắt thẳng (không dùng số mảng: số đổi khi ngưỡng đổi)
VUNG = {
    "vai_g": [(510, 413), (500, 270), (433, 325)],                         # tảng vai trái + hai mầm pha lê
    "vai_x": [(1042, 412), (1035, 277), (1095, 322)],                      # tảng vai phải + hai mầm pha lê
    "dam_g": [(463, 747), (544, 761)],                                     # nắm đấm trái (lòng nắm + ngón)
    "dam_x": [(1041, 749)],                                                # nắm đấm phải
    "dui_g": [(655, 747)],                                                 # đùi trái (đáy khuất sau cổ chân: lấp bằng bao lồi)
    "dui_x": [(868, 750)],                                                 # đùi phải
    "ban_g": [(642, 808), (631, 865)],                                     # cổ chân tối + bàn chân trái (nằm TRƯỚC đùi như concept)
    "ban_x": [(880, 810), (874, 867)],                                     # cổ chân tối + bàn chân phải
    "dau": [(774, 352), (817, 276), (736, 208), (816, 194), (885, 209), (928, 298), (778, 322), (877, 321)],   # mặt, mày, ba gai, tai, mắt
    "ham": [(830, 433), (762, 386), (907, 384)],                           # môi dưới + hai nanh
}
NANH = [(762, 386), (907, 384)]
MAT = [(778, 322), (877, 321)]
# khối lộ gần trọn nhưng một mép khuất sau mảnh khác trên concept: lấp phần khuất bằng BAO LỒI của khối (chỉ khối đá, không tính mầm pha lê),
# tô bằng vân chép từ trong khối, kẻ mực dọc mép mới: vai phải (mép trái khuất sau tai / đầu), hai đùi (đáy khuất sau cổ chân)
KIN = {"vai_x": [(1042, 412)], "dui_g": [(655, 747)], "dui_x": [(868, 750)]}


def lam_kin(A, m, nen_c=None):
    """khối m (mặt nạ px concept, gồm viền) → bao lồi; phần mới tô vân chép từ trong khối (sâu thêm 12 px theo hướng vào trong), nét mực
    cũ nằm lọt trong bao xoá, kẻ mực ~8 px dọc mép mới. Trả (ảnh, mặt nạ mới)."""
    from scipy import ndimage
    ys, xs = np.nonzero(m)
    hull = cv2.convexHull(np.stack([xs, ys], 1).astype(np.int32))
    Hm = np.zeros(m.shape, np.uint8)
    cv2.fillPoly(Hm, [hull], 1)
    Hm = Hm.astype(bool) | m
    if nen_c is not None:
        Hm &= ~nen_c
        Hm = cv2.morphologyEx(Hm.astype(np.uint8), cv2.MORPH_OPEN, el(3)).astype(bool) | m
    moi = Hm & ~m
    if moi.sum() < 30:
        return A, m
    L = A.mean(2)
    dm = cv2.distanceTransform(m.astype(np.uint8), cv2.DIST_L2, 5)
    dH = cv2.distanceTransform(Hm.astype(np.uint8), cv2.DIST_L2, 5)
    gan_moi = cv2.dilate(moi.astype(np.uint8), el(12)).astype(bool)
    xoa = m & (L < 125) & gan_moi & (dH > 9)
    xoa = cv2.dilate(xoa.astype(np.uint8), el(3)).astype(bool) & m & (dH > 9)      # cả dải khử răng cưa sáng hai bên nét cũ
    to = moi | xoa
    src = m & (L >= 80) & (dm > 9) & ~xoa
    _, (iy, ix) = ndimage.distance_transform_edt(~src, return_indices=True)
    yy, xx = np.mgrid[0:m.shape[0], 0:m.shape[1]]
    vy, vx = (iy - yy).astype(np.float32), (ix - xx).astype(np.float32)
    nn = np.maximum(np.hypot(vy, vx), 1e-3)
    sy = np.clip(np.round(iy + 12.0 * vy / nn).astype(int), 0, m.shape[0] - 1)
    sx = np.clip(np.round(ix + 12.0 * vx / nn).astype(int), 0, m.shape[1] - 1)
    ok = src[sy, sx]
    sy, sx = np.where(ok, sy, iy), np.where(ok, sx, ix)
    A2 = A.copy()
    A2[to] = A[sy[to], sx[to]]
    vien = Hm & (dH <= 8.0) & cv2.dilate(moi.astype(np.uint8), el(4)).astype(bool)
    A2[vien] = MUC
    return A2, Hm


def mat_na(lab, st, muc, diems, noi=10):
    """hợp các mảng kín chứa các điểm + nét mực bao quanh (nới qua mực tối đa `noi` px)."""
    m = np.zeros(lab.shape, bool)
    for p in diems:
        k = tim_mang(lab, st, p)
        if k:
            m |= lab == k
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, el(3)).astype(bool)
    viền = cv2.dilate(m.astype(np.uint8), el(noi)).astype(bool) & muc
    m2 = m | viền
    # lỗ kín nhỏ (con ngươi, lỗ mũi: mực) trong mảnh: lấp
    inv = (~m2).astype(np.uint8)
    n, l2, s2, _ = cv2.connectedComponentsWithStats(inv, 4)
    for i in range(1, n):
        x, y, w, h, a = s2[i]
        if x > 0 and y > 0 and x + w < lab.shape[1] and y + h < lab.shape[0] and a < 4000:
            m2 |= l2 == i
    return m2


def o_van(A, msk, co=26):
    """ô vuông vân sáp sạch lớn nhất nằm trọn trong msk (để lát tô chỗ khuất)."""
    d = cv2.distanceTransform(msk.astype(np.uint8), cv2.DIST_L2, 5)
    y, x = np.unravel_index(np.argmax(d), d.shape)
    r = int(min(co, d[y, x] / 1.5))
    return A[y - r:y + r, x - r:x + r].astype(np.uint8)


def lat_kin(o, h, w):
    return np.tile(o, (h // o.shape[0] + 1, w // o.shape[1] + 1, 1))[:h, :w]


def cat_concept():
    A = nap_concept()
    lab, st, cen, muc, bg = ban_do(A)
    DATJ = nap_dat()
    M = {k: mat_na(lab, st, muc, v) for k, v in VUNG.items()}
    for k in ("vai_g", "vai_x", "dam_g", "dam_x", "dui_g", "dui_x", "ban_g", "ban_x", "ham"):
        Ak, mk, ng = A, M[k], "L1_duyet.png (cắt thẳng)"
        if k in KIN:
            khoi = mat_na(lab, st, muc, KIN[k])
            # chỉ lấp chỗ trên concept bị MẢNH VẼ TRƯỚC nó che (đầu, thân, cổ chân...), không lấp nét viền giáp nền
            F = np.zeros(lab.shape, bool)
            for k2 in THU_TU[THU_TU.index(k) + 1:]:
                if LO.get(k2):
                    F |= _vung_lo(lab, st, LO[k2])
            F = cv2.dilate(F.astype(np.uint8), el(6)).astype(bool)
            Ak, kin = lam_kin(A, khoi, ~F)
            mk = mk | kin
            ng += f"; lấp phần khuất bằng bao lồi (+{int((kin & ~khoi).sum())} px)"
        print(k, luu_manh(Ak, mk, k, DATJ, ng))
    # ĐẦU: mặt nạ đầu + vùng hàm (dưới hàm: lòng miệng tối lộ ra khi há; chỗ nanh: da môi trên)
    ham = M["ham"]
    nanh = np.zeros(lab.shape, bool)
    for p in NANH:
        nanh |= lab == tim_mang(lab, st, p)
    nanh_v = cv2.dilate(nanh.astype(np.uint8), el(7)).astype(bool)
    moi = ham & ~nanh_v                                              # môi dưới (không nanh) + viền
    dau = M["dau"] | moi | nanh_v
    dau = cv2.morphologyEx(dau.astype(np.uint8), cv2.MORPH_CLOSE, el(4)).astype(bool)
    rgb = A.astype(np.uint8).copy()
    # da môi trên: vân lát từ vùng mõm sạch quanh mũi (mảng mặt 53, dưới mắt)
    mat_ = lab == tim_mang(lab, st, (774, 352))
    o = o_van(A, mat_ & (np.arange(H)[:, None] > 340) & (np.arange(H)[:, None] < 380))
    lat = lat_kin(o, H, W)
    # đường miệng = mép trên môi dưới: điểm mực của viền môi trên phần trên (y < tâm môi) giữ lại trong đầu
    ys, xs = np.nonzero(moi)
    yc = ys.mean()
    duong_mieng = cv2.dilate((lab == tim_mang(lab, st, (830, 433))).astype(np.uint8), el(9)).astype(bool) & muc & (np.arange(H)[:, None] < yc)
    # chỗ nanh (trên đường miệng): tô da, bỏ viền nanh; giữ đường miệng
    to_da = nanh_v & ~duong_mieng & (np.arange(H)[:, None] < yc + 6)
    rgb[to_da] = lat[to_da]
    # dưới đường miệng (vùng môi dưới + nanh dưới đường miệng): lòng miệng tối (nâu đất #4E3B2C), sát đường miệng giữ mực
    long_mieng = (moi | nanh_v) & ~duong_mieng & ~to_da
    tam_toi = np.array([78, 56, 40], np.uint8)
    rgb[long_mieng] = (tam_toi.astype(np.int32) + (lat[long_mieng].astype(np.int32) - lat[long_mieng].astype(np.int32).mean(0)) * 0.25
                       ).clip(0, 255).astype(np.uint8)
    print("dau", luu_manh(rgb.astype(np.int32), dau, "dau", DATJ, "L1_duyet.png (cắt thẳng; dưới hàm tô lòng miệng, chỗ nanh tô da)"))
    # MẮT NHẮM: phủ kín vùng mắt (mảng hổ phách + hốc mắt tối quanh) bằng da mặt + nét mí cong
    for i, p in enumerate(MAT):
        k = tim_mang(lab, st, p)
        m = lab == k
        m = cv2.dilate(m.astype(np.uint8), el(12)).astype(bool)         # hốc mắt tối (mực) quanh tròng, phủ dư cả nét hốc
        ys, xs = np.nonzero(m)
        x0, y0, x1, y1 = xs.min() - 6, ys.min() - 6, xs.max() + 7, ys.max() + 7
        sub = np.zeros((y1 - y0, x1 - x0, 4), np.uint8)
        mm = cv2.dilate(m[y0:y1, x0:x1].astype(np.uint8), el(3)).astype(bool)
        sub[..., :3] = lat[y0:y1, x0:x1]
        sub[..., 3] = (np.maximum(cv2.GaussianBlur(mm.astype(np.float32), (0, 0), 0.8), mm * 1.0) * 255).clip(0, 255).astype(np.uint8)
        can = Image.fromarray(sub, "RGBA")
        d = ImageDraw.Draw(can)
        w_, h_ = x1 - x0, y1 - y0
        # mí khép: cung võng xuống, hơi xếch vào trong (mặt cau)
        trong = 1 if p[0] < 830 else -1
        pts = [(6 + (w_ - 12) * u, h_ * (0.48 + 0.10 * np.sin(np.pi * u)) - (0.10 * h_ * (u if trong > 0 else 1 - u)))
               for u in np.linspace(0, 1, 14)]
        d.line(pts, fill=MUC + (255,), width=7, joint="curve")
        ten = f"mat_nham_{'g' if p[0] < 830 else 'x'}"
        arr = np.asarray(can)
        print(ten, luu_rgba(arr, ten, DATJ, x0, y0, "dựng từ mặt nạ mắt (da mặt lát + mí)"))
    ghi_dat(DATJ)


# ================================================================ cắt tờ gen
def moi_nhat(ten):
    fs = sorted([f for f in os.listdir(TAI) if (f == ten + ".png" or f.startswith(ten + "_")) and f.endswith(".png")],
                key=lambda f: os.path.getmtime(os.path.join(TAI, f)))
    return os.path.join(TAI, fs[-1]) if fs else None


CAT_CONCEPT = ("ban_g", "ban_x")


def cat(chi=None):
    DATJ = nap_dat()
    for nh, ds in NHOM.items():
        if chi and nh not in chi:
            continue
        src = moi_nhat(f"M_{nh}")
        if not src:
            print(f"{nh}: chưa gen")
            continue
        slots = [x for x, _, _ in ds]
        A = np.asarray(Image.open(src).convert("RGB").resize((W, H), Image.LANCZOS)).astype(np.int32)
        fg = ~nen(A)
        # lỗ giấy trắng kín lớn trong mảnh (không có ở con này) giữ nguyên; mảng trắng kín nhỏ (khử răng cưa) lấp
        n, lab, st, cen = cv2.connectedComponentsWithStats(fg.astype(np.uint8), 8)
        cum = [i for i in range(1, n) if st[i, 4] > 30]
        gan = {x: [] for x in slots}
        for i in cum:
            c = cen[i]
            best = min(slots, key=lambda x: np.hypot(c[0] - TAM[x][0], c[1] - TAM[x][1]))
            d = np.hypot(c[0] - TAM[best][0], c[1] - TAM[best][1])
            if d < 260 or st[i, 4] > 20000:
                gan[best].append(i)
            else:
                print(f"  {nh}: bỏ cụm ở ({c[0]:.0f}, {c[1]:.0f}), {st[i, 4]} px")
        print(f"{nh} ({os.path.basename(src)}):")
        for x, ids in gan.items():
            if not ids:
                print(f"  {x:10s} KHÔNG THẤY MẢNH")
                continue
            ten = x + "_gpt" if x in CAT_CONCEPT else x          # bàn chân lấy cắt thẳng từ concept (cổ chân nằm TRƯỚC đùi)
            b = luu_manh(A, np.isin(lab, ids), ten, DATJ, os.path.basename(src))
            big = max(ids, key=lambda i: st[i, 4])
            print(f"  {x:10s} hộp {b}, {len(ids)} cụm (to nhất {st[big, 4]} px, tâm {cen[big][0]:.0f},{cen[big][1]:.0f})")
    ghi_dat(DATJ)


# thứ tự vẽ (sau → trước): tay xa sau thân như con gốc; trong một tay theo concept (bắp → cẳng → nắm đấm), vai xa trên cùng của tay xa
THU_TU = ["tren_x", "canh_x", "dam_x", "vai_x", "hong", "dui_x", "ban_x", "dui_g", "ban_g", "kho", "than", "dau", "ham",
          "mat_nham_g", "mat_nham_x", "tren_g", "vai_g", "canh_g", "dam_g"]
AN_SAN = ("mat_nham_g", "mat_nham_x")


def ghep(an=AN_SAN):
    DATJ = nap_dat()
    can = Image.new("RGBA", (W, H), (255, 255, 255, 255))
    thieu = []
    for x in THU_TU:
        if x in an:
            continue
        if x not in DATJ:
            thieu.append(x)
            continue
        x0, y0, _, _ = DATJ[x]["hop"]
        can.alpha_composite(Image.open(os.path.join(MANH, x + ".png")).convert("RGBA"), (x0, y0))
    C = nap_concept()
    Gp = np.asarray(can.convert("RGB")).astype(np.int32)
    a, b = ~nen(C), ~nen(Gp)
    iou = (a & b).sum() / max(1, (a | b).sum())
    so = np.full((H, W, 3), 255, np.uint8)
    so[a & b] = (175, 175, 175)
    so[a & ~b] = (230, 60, 60)
    so[b & ~a] = (60, 180, 60)
    out = Image.new("RGB", (W * 3 // 2, H // 2), (255, 255, 255))
    for i, im in enumerate([Image.fromarray(C.astype(np.uint8)), can.convert("RGB"), Image.fromarray(so)]):
        out.paste(im.resize((W // 2, H // 2), Image.LANCZOS), (i * W // 2, 0))
    pp = os.path.join(MANH, "_ghep.png")
    out.save(pp)
    can.convert("RGB").save(os.path.join(MANH, "_ghep_to.png"))
    # khác màu từng điểm (chỉ trong hình bóng chung): đo độ lệch trung bình
    d = np.abs(C - Gp).mean(2)[a & b]
    print(pp, f"IoU hình bóng {iou:.3f}; lệch màu trung bình {d.mean():.1f}", ("thiếu: " + ", ".join(thieu)) if thieu else "")


# ================================================================ sửa mảnh gen (chạy sau cat; luôn đọc bản cắt gốc <tên>_goc.png)
def _goc(ten, DATJ):
    g = f"{ten}_goc"
    if g not in DATJ:
        Image.open(os.path.join(MANH, ten + ".png")).save(os.path.join(MANH, g + ".png"))
        DATJ[g] = dict(DATJ[ten])
    return np.asarray(Image.open(os.path.join(MANH, g + ".png")).convert("RGBA")).copy(), DATJ[g]["hop"]


def _toan(im, hop):
    """mảnh → khung concept đầy đủ (RGBA H × W)."""
    T = np.zeros((H, W, 4), np.uint8)
    x0, y0 = hop[:2]
    h, w = im.shape[:2]
    T[y0:y0 + h, x0:x0 + w] = im
    return T


# điểm hạt các mảng kín LỘ RA trên concept của từng mảnh (cho cách lai: chỗ lộ lấy đúng concept, chỗ khuất lấy bản gen)
LO = dict(VUNG)
LO.update({
    "than": [(636, 269), (650, 354), (961, 398), (714, 508), (616, 607), (843, 621), (766, 594), (889, 526)],
    "tren_g": [(414, 547), (497, 551)], "tren_x": [(1104, 543), (1022, 547)], "canh_g": [(422, 649)], "canh_x": [(1082, 637)],
    "kho": [(766, 755)], "hong": [],
})
GEN = ("than", "tren_g", "tren_x", "canh_g", "canh_x", "kho", "hong")


def _vung_lo(lab, st, diems):
    m = np.zeros(lab.shape, bool)
    for p in diems:
        k = tim_mang(lab, st, p)
        if k:
            m |= lab == k
    return m


def lai(ten, DATJ, A, lab, st, muc, bg):
    """CÁCH LAI: mảnh gen (bản cắt gốc) → chỗ mảnh LỘ RA trên concept (các mảng kín của nó + nét mực bao, trừ nét giáp mảnh vẽ trước nó)
    lấy đúng điểm ảnh concept; chỗ khuất giữ bản gen. Bản gen chỉ được vẽ ở chỗ concept không phải nền (khỏi phình hình bóng lúc nghỉ)."""
    im, hop = _goc(ten, DATJ)
    R = _vung_lo(lab, st, LO[ten])
    # khớp bản gen vào chỗ lộ trên concept: dời (dx, dy) ≤ 20 px cho bản gen phủ nhiều chỗ lộ nhất, ít lấn ra nền sát đó nhất
    if R.any():
        nen_gan = bg & cv2.dilate(R.astype(np.uint8), el(30)).astype(bool)
        a0 = im[..., 3] > 128
        best = (-1e9, 0, 0)
        for dy in range(-20, 21, 2):
            for dx in range(-20, 21, 2):
                T_ = np.zeros(lab.shape, bool)
                x0, y0 = hop[0] + dx, hop[1] + dy
                T_[y0:y0 + a0.shape[0], x0:x0 + a0.shape[1]] = a0
                sc = float((T_ & R).sum()) - 2.0 * float((T_ & nen_gan).sum())
                if sc > best[0]:
                    best = (sc, dx, dy)
        if best[1] or best[2]:
            print(f"{ten}: dời bản gen ({best[1]}, {best[2]}) px cho khớp chỗ lộ")
        hop = [hop[0] + best[1], hop[1] + best[2]] + list(hop[2:])
    T = _toan(im, hop)
    sau = THU_TU[THU_TU.index(ten) + 1:]
    F = np.zeros(lab.shape, bool)
    for k in sau:
        if k in LO and LO[k]:
            F |= _vung_lo(lab, st, LO[k])
    dung = R | (cv2.dilate(R.astype(np.uint8), el(7)).astype(bool) & muc & ~cv2.dilate(F.astype(np.uint8), el(13)).astype(bool))
    dung = cv2.morphologyEx(dung.astype(np.uint8), cv2.MORPH_CLOSE, el(2)).astype(bool) & ~bg
    # mẩu mực vụn (nét concept bị cắt ngắn ở chỗ giáp mảnh vẽ trước): bỏ, kẻo thành vạch lẻ khi mảnh trước dời đi
    nm = (dung & muc & ~R).astype(np.uint8)
    n_, l_, s_, _ = cv2.connectedComponentsWithStats(nm, 8)
    for i in range(1, n_):
        if s_[i, 4] < 160:
            dung &= l_ != i
    cho = ~cv2.dilate(bg.astype(np.uint8), el(1)).astype(bool) | dung
    a = T[..., 3].astype(np.float32) / 255.0
    a = np.where(cho, a, 0.0)
    rgb = T[..., :3].copy()
    rgb[dung] = A[dung].astype(np.uint8)
    a = np.where(dung, 1.0, a)
    T = np.dstack([rgb, (np.clip(a, 0, 1) * 255).astype(np.uint8)])
    print(f"{ten}: lộ (lấy concept) {int(dung.sum())} px, khuất (bản gen) {int(((a > 0.5) & ~dung).sum())} px")
    return T


def sua():
    """mảnh gen → cách lai (`lai`), rồi:
    1) THÂN: tay xa (vai, bắp, cẳng, nắm đấm bên phải) vẽ SAU thân như con gốc, nhưng trên concept chúng đè lên thân: bỏ phần thân nằm
    trong khối tay xa (trừ dải viền 7 px), kẻ mực dải đó → lúc nghỉ trùng concept, mép thân là đúng nét viền khối tay.
    2) KHỐ: nối dài đỉnh khố lên 55 px (khuất sau thân) bằng vân của chính khố. 3) HÔNG: đáy bo tròn (dưới y ~748 concept là nền)."""
    A = nap_concept()
    lab, st, cen, muc, bg = ban_do(A)
    DATJ = nap_dat()
    T_ = {k: lai(k, DATJ, A, lab, st, muc, bg) for k in GEN}
    xa = np.zeros((H, W), bool)
    for k in ("vai_x", "dam_x"):
        xa |= mat_na(lab, st, muc, VUNG[k])
    for p in LO["tren_x"] + LO["canh_x"]:
        xa |= mat_na(lab, st, muc, [p])
    xa = cv2.morphologyEx(xa.astype(np.uint8), cv2.MORPH_CLOSE, el(5)).astype(bool)
    cat_ = cv2.erode(xa.astype(np.uint8), el(7)).astype(bool)
    T = T_["than"]
    # thân lai = mảng concept (mảng 29 nhô cao hơn vòng tròn bản gen) + bản gen: làm tròn lại bằng bao lồi (khối đá tròn), chỗ mới tô vân,
    # kẻ mực dọc mép mới (lúc nghỉ khuất sau đầu / vai; lộ ra khi đầu, vai rời ra ở die)
    m0 = T[..., 3] > 128
    A_ = T[..., :3].astype(np.int32)
    A_[~m0] = 255
    A2, Hm = lam_kin(A_, m0)
    moi_ = Hm & ~m0
    T[moi_, :3] = A2[moi_].astype(np.uint8)
    T[moi_, 3] = 255
    vien_ = Hm & cv2.dilate(moi_.astype(np.uint8), el(4)).astype(bool) & (A2.mean(2) < 75)
    T[vien_, :3] = A2[vien_].astype(np.uint8)
    T[vien_, 3] = 255
    print("than: làm tròn bao lồi +", int(moi_.sum()), "px")
    co = T[..., 3] > 0
    T[cat_, 3] = 0
    dai = co & xa & ~cat_
    T[dai, :3] = A[dai].astype(np.uint8)          # dải viền: đúng nét concept (mực của khối tay xa)
    T[dai, 3] = 255
    print("than: bỏ", int((co & cat_).sum()), "px dưới tay xa, viền", int(dai.sum()), "px")
    luu_rgba(T, "than", DATJ, 0, 0, DATJ["than_goc"]["nguon"] + " (lai concept; bỏ phần dưới tay xa)")
    # khố: đỉnh nối dài (khuất sau thân)
    T = T_["kho"]
    a = T[..., 3] > 128
    ys, xs = np.nonzero(a)
    y_top = ys.min()
    hang = np.flatnonzero(a[y_top + 14])
    x0_, x1_ = hang.min(), hang.max()
    L_ = T[..., :3].astype(np.int32).mean(2)
    Y = np.arange(H)[:, None]
    sach = a & (L_ > 80) & (Y > y_top + 20) & (Y < y_top + 70)
    o = o_van(T[..., :3].astype(np.int32), sach, 18)
    lat = np.dstack([lat_kin(o, H, W), np.full((H, W), 255, np.uint8)])
    noi = np.zeros((H, W), bool)
    noi[y_top - 55:y_top + 16, x0_:x1_ + 1] = True
    to = noi & ~(a & (L_ > 80) & (Y > y_top + 15))
    T[to] = lat[to]
    vien = noi & ((np.arange(W)[None, :] < x0_ + 7) | (np.arange(W)[None, :] > x1_ - 7))
    T[vien, :3] = MUC
    print("kho: nối đỉnh từ y", y_top, "lên", y_top - 55)
    luu_rgba(T, "kho", DATJ, 0, 0, DATJ["kho_goc"]["nguon"] + " (lai concept; nối đỉnh 55 px)")
    # hông: đáy bo tròn
    T = T_["hong"]
    yy, xx = np.mgrid[0:H, 0:W]
    giu = (yy < 690) | (((xx - 765) / 150.0) ** 2 + ((yy - 690) / 58.0) ** 2 <= 1.0)
    T[~giu, 3] = 0
    luu_rgba(T, "hong", DATJ, 0, 0, DATJ["hong_goc"]["nguon"] + " (đáy bo tròn)")
    for k in ("tren_g", "tren_x", "canh_g", "canh_x"):
        luu_rgba(T_[k], k, DATJ, 0, 0, DATJ[k + "_goc"]["nguon"] + " (lai concept)")
    ghi_dat(DATJ)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "prompt":
        prompt_manh()
    elif cmd == "vung":
        vung()
    elif cmd == "cat_concept":
        cat_concept()
    elif cmd == "cat":
        cat(sys.argv[2:] or None)
    elif cmd == "sua":
        sua()
    elif cmd == "ghep":
        ghep()
    else:
        print(__doc__)

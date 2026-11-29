# Cắt tranh thanh tải "Tí Tách lướt sóng" (người dùng 2026-11-30 chọn dải khung chính bản B) thành sprite cho Unity.
# Nguồn (Magnific, project PokiWar, GPT 2.6 1k high):
#   khung_chinh/strip_B.png  dải 5 khung chính (khung 5: thanh đầy -> viền, lòng, nước)
#   gen/song_B.png           6 khung ngọn sóng lặp (có đoạn thanh để căn)
#   gen/vuong_mien.png       6 khung vương miện nước ở đầu phải thanh đầy
#   gen/dang.png             6 ô dáng Tí Tách (ngồi, cúi, lướt, bật nhảy, ngồi vui, ván riêng)
# Thang chung "master": thanh dày T = 96 px (game dựng thanh dày 76 đơn vị UI -> 1 px master = 76/96 đơn vị).
# Căn mọi khung theo viền thanh (như repo sakuga-vfx căn khung công tắc theo vỏ).
# Ra: Assets/03 Art/Baked/Sakuga/LuotSong/*.png + song_meta.json (cạnh script, editor đọc khi gắn prefab), xem/*.png để soi.
# Chạy: py -3 -I cat_song.py
import json
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(ROOT, "Assets", "03 Art", "Baked", "Sakuga", "LuotSong")
XEM = os.path.join(HERE, "xem")
T = 96  # bề dày ngoài của thanh trong thang master
OV = 4  # phần trên của sóng ăn xuống lòng thanh bao nhiêu hàng (ảnh gốc)
CREAM = (251, 245, 230)

sys.stdout.reconfigure(encoding="utf-8")


def load(p):
    return np.array(Image.open(os.path.join(HERE, p)).convert("RGBA")).astype(np.float32)


def save(a, name, folder=OUT):
    os.makedirs(folder, exist_ok=True)
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA").save(os.path.join(folder, name))


def scale(a, s):
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
    w, h = max(1, round(im.width * s)), max(1, round(im.height * s))
    # phóng to: bilinear (LANCZOS tạo quầng sáng ở mép trong suốt); thu nhỏ: LANCZOS cho nét sắc
    return np.array(im.resize((w, h), Image.BILINEAR if s > 1 else Image.LANCZOS)).astype(np.float32)


def ink_brown(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    return ((r + g + b) < 360) & (b <= r + 25) & (a[..., 3] > 100)


def cream(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    return (r > 205) & (g > 195) & (b > 165) & (r - b < 70) & (a[..., 3] > 100)


def bands(mask_rows_frac, thr):
    rows = np.where(mask_rows_frac > thr)[0]
    out = []
    for y in rows:
        if out and y - out[-1][1] <= 1:
            out[-1][1] = y
        else:
            out.append([y, y])
    return out


# ---------------- 1) thanh: khung 5 của dải B ----------------
def cut_bar():
    S = load("khung_chinh/strip_B.png")
    C = S[1365:1505, 55:965].copy()  # khung 5 (toạ độ dải: y 1365.., x 55..)
    # vá chỗ cái ván đè viền trên (x dải 745..910): chép cột từ đoạn sạch bên trái 200 px, mép hoà 12 px
    x0, x1, sh = 745 - 55, 910 - 55, 200
    y0, y1 = 0, 70
    src = C[y0:y1, x0 - sh:x1 - sh].copy()
    w = x1 - x0
    ramp = np.ones(w, np.float32)
    f = 12
    ramp[:f] = np.linspace(0, 1, f)
    ramp[-f:] = np.linspace(1, 0, f)
    C[y0:y1, x0:x1] = C[y0:y1, x0:x1] * (1 - ramp[None, :, None]) + src * ramp[None, :, None]
    C[..., 3] = 255
    ink = ink_brown(C)
    ink = ndi.binary_closing(ink, iterations=1)
    # nền: vùng không phải mực nối với mép ảnh
    lab, n = ndi.label(~ink)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    bg = np.isin(lab, list(border))
    # lòng: thành phần không-mực lớn nhất không chạm mép
    sizes = ndi.sum(np.ones_like(lab), lab, index=np.arange(1, n + 1))
    order = np.argsort(-sizes)
    interior = None
    for i in order:
        if (i + 1) not in border:
            interior = lab == (i + 1)
            break
    interior = ndi.binary_fill_holes(interior)
    capsule = ~bg
    capsule = ndi.binary_fill_holes(capsule)
    ys, xs = np.where(capsule)
    bx0, bx1, by0, by1 = xs.min(), xs.max(), ys.min(), ys.max()
    pad = 4
    sl = (slice(max(0, by0 - pad), by1 + pad + 1), slice(max(0, bx0 - pad), bx1 + pad + 1))
    C, capsule, interior = C[sl], capsule[sl], interior[sl]
    s = T / (by1 - by0 + 1)
    ring = capsule & ~interior
    # viền: màu gốc, alpha theo vùng viền (mép ngoài hoà mềm khi thu)
    vien = C.copy()
    vien[..., 3] = ring * 255.0
    # lòng giãn 3 px xuống dưới viền cho khỏi hở
    under = ndi.binary_dilation(interior, iterations=3) & capsule
    nen = np.zeros_like(C)
    nen[..., :3] = CREAM
    nen[..., 3] = under * 255.0
    # nước: lấy lòng gốc, phần giãn dưới viền tô bằng màu lòng gần nhất
    idx = ndi.distance_transform_edt(~interior, return_distances=False, return_indices=True)
    nuoc = C[idx[0], idx[1]].copy()
    nuoc[..., 3] = under * 255.0
    long_ = np.zeros_like(C)
    long_[..., :3] = 255
    long_[..., 3] = ndi.binary_dilation(interior, iterations=1) * 255.0
    out = {k: scale(v, s) for k, v in {"vien": vien, "nen": nen, "nuoc": nuoc, "long": long_}.items()}
    H, W = out["vien"].shape[:2]
    # số đo trong canvas master: mép ngoài, mép lòng (hàng giữa)
    ii = scale(np.dstack([interior * 255.0] * 4), s)[..., 3] > 127
    cc = scale(np.dstack([capsule * 255.0] * 4), s)[..., 3] > 127
    iy, ix = np.where(ii)
    cy, cx = np.where(cc)
    mid = (iy.min() + iy.max()) // 2
    row = np.where(ii[mid])[0]
    m = dict(w=W, h=H, outerL=int(cx.min()), outerR=int(cx.max()), outerT=int(cy.min()), outerB=int(cy.max()),
             innerL=int(row.min()), innerR=int(row.max()), innerT=int(iy.min()), innerB=int(iy.max()))
    for k, v in out.items():
        save(v, f"thanh_{k}.png")
    return m, out


# ---------------- 2) khung có đoạn thanh: dò viền, cắt phần trên / trong ----------------
def bar_rows(a, x0, x1):
    """các dải hàng có mực nâu trải dài (viền trên, viền dưới của thanh) trong cột x0..x1"""
    ink = ink_brown(a[:, x0:x1])
    return bands(ink.mean(1), 0.33)


def frames_with_bar(a, ncol=2):
    """chia tờ theo vị trí các thanh dò được (không theo lưới đều): mỗi khung = (x0, x1, top, bot)"""
    H, W = a.shape[:2]
    fr = []
    for c in range(ncol):
        x0, x1 = c * W // ncol, (c + 1) * W // ncol
        bs = bar_rows(a, x0 + 8, x1 - 8)
        # ghép cặp viền trên / dưới (cách nhau 50..110 px)
        i = 0
        prev_bottom = 0
        while i + 1 < len(bs):
            t, b = bs[i], bs[i + 1]
            if 45 < b[0] - t[1] < 120:
                fr.append(dict(x0=x0, x1=x1, t0=t[0], t1=t[1], b0=b[0], b1=b[1], ylo=prev_bottom))
                prev_bottom = b[1] + 2
                i += 2
            else:
                i += 1
    # theo thứ tự đọc: hàng trước, cột sau
    fr.sort(key=lambda f: (f["t0"] // 150, f["x0"]))
    return fr


def strip_bare_line(top, t0, t1):
    """phần trên: xoá viền trên trơn (cột không có sóng ngay phía trên) để viền của khung thanh lộ ra"""
    a = top
    H = a.shape[0]
    # chỉ tính là "có sóng" khi phần phía trên dải viền thuộc khối nối xuống dải viền (giọt rời không tính)
    op = a[..., 3] > 60
    lab, _ = ndi.label(op)
    base = list(set(np.unique(lab[max(0, t0 - 4):max(1, t0 - 2)])) - {0})
    if base:  # khối lớn chạm dải viền (thân sóng, lòng kem dưới môi, vương miện); giọt nhỏ chạm viền không tính
        sz = ndi.sum(op, lab, index=base)
        tot = max(1.0, float(op.sum()))
        base = [b for b, z in zip(base, sz) if z >= 0.03 * tot] or [base[int(np.argmax(sz))]]
    wave = np.isin(lab, base)
    above = wave[max(0, t0 - 9):max(1, t0 - 3)].any(0) if t0 > 3 else np.zeros(a.shape[1], bool)
    bare = ~above
    a[max(0, t0 - 3):H, bare, 3] = 0
    return a


def keep_main(a, base_y, keep_fill_ratio=0.25):
    """bỏ mảnh rời toàn mực (vạch tốc độ); giữ sóng (chạm đáy) và giọt (có ruột màu)"""
    op = a[..., 3] > 60
    lab, n = ndi.label(op)
    keep = np.zeros(n + 1, bool)
    ink = ink_brown(a) | ((a[..., :3].sum(2) < 300) & op)
    for i in range(1, n + 1):
        m = lab == i
        ys, xs = np.where(m)
        if ys.max() >= base_y - 2:
            keep[i] = True
            continue
        fill = 1 - (ink & m).sum() / max(1, m.sum())
        keep[i] = fill > keep_fill_ratio and m.sum() > 25
    a[..., 3] *= keep[lab]
    return a


def cut_crest():
    A = load("gen/song_B.png")
    frs = frames_with_bar(A)
    print("ngọn sóng:", len(frs), "khung")
    tops, ins, metas = [], [], []
    for f in frs:
        F = A[f["ylo"]:f["b1"] + 2, f["x0"]:f["x1"]].copy()
        t0, t1, b0, b1 = f["t0"] - f["ylo"], f["t1"] - f["ylo"], f["b0"] - f["ylo"], f["b1"] - f["ylo"]
        s = T / (b1 - t0 + 1)
        ys = t1 + 3  # chừa mép mềm của viền trên
        # mặt sóng trong thanh: vùng kem nối mép phải (mép ô có vài cột trong suốt: lấy 20 cột phải nhất còn màu)
        inside = F[ys + 1:b0 - 2]
        cr = cream(inside)
        lab, n = ndi.label(cr)
        opq = np.where(inside[..., 3].max(0) > 100)[0]
        rx = opq.max() if len(opq) else inside.shape[1] - 1
        right = set(np.unique(lab[:, max(0, rx - 20):rx + 1])) - {0}
        empty = np.isin(lab, list(right))
        face = np.array([np.where(r)[0].min() if r.any() else inside.shape[1] for r in empty])
        # phần trong = nét mặt sóng (dải 7 px bên trái mặt) + mảng kem phẳng bên phải tới quá mép phải nhất của mặt;
        # thân nước của game chạy liền tới mép phải nhất nên dải bọt không bị chồng
        src = inside.copy()
        inside = np.zeros_like(src)
        fmax = int(face.max())
        for y in range(src.shape[0]):
            f0 = max(0, face[y] - 7)
            inside[y, f0:face[y]] = src[y, f0:face[y]]
            inside[y, face[y]:fmax + 6, :3] = CREAM
            inside[y, face[y]:fmax + 6, 3] = 255
        top = F[:ys + OV].copy()  # ăn xuống lòng OV hàng: che hàng mép mềm tối của viền khung thanh dưới chân sóng
        top = strip_bare_line(top, t0, t1)
        top = keep_main(top, base_y=t1)
        anchor_x = int(face[-1])  # mặt sóng chạm đáy lòng
        face_min = int(face.min())
        tops.append((scale(top, s), anchor_x * s))
        ins.append((scale(inside, s), anchor_x * s))
        # đỉnh sóng (bỏ giọt rời): hàng cao nhất của thành phần chạm đáy
        op = top[..., 3] > 60
        lab2, _ = ndi.label(op)
        base_ids = set(np.unique(lab2[-3:])) - {0}
        main = np.isin(lab2, list(base_ids))
        yy, xx = np.where(main)
        lip_y = yy.min()
        lip_x = int(np.median(xx[yy <= lip_y + 3]))
        # chỗ ván đứng: trên sườn, lùi sau đỉnh môi 0,35 T (thang master) -> mép trên của sóng tại cột đó
        rx = int(round(lip_x - 0.35 * T / s))
        col = np.where(main[:, max(0, min(main.shape[1] - 1, rx))])[0]
        ride_y = col.min() if len(col) else lip_y
        metas.append(dict(anchor=anchor_x * s, faceMin=face_min * s, faceMax=fmax * s, lipX=lip_x * s, lipY=(lip_y - ys) * s,
                          rideX=rx * s, rideY=(ride_y - ys) * s,
                          main=main, s=s, ys=ys))
    # canvas chung: neo (mặt sóng chạm đáy) ở cùng một điểm mọi khung
    def common(parts, height_fix=None):
        L = max(p[1] for p in parts)
        R = max(p[0].shape[1] - p[1] for p in parts)
        Hh = height_fix or max(p[0].shape[0] for p in parts)
        out = []
        for img, ax in parts:
            c = np.zeros((Hh, int(np.ceil(L + R)), 4), np.float32)
            ox = int(round(L - ax))
            h = min(Hh, img.shape[0])
            if height_fix:  # phần trong: kéo về đúng chiều cao lòng
                im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGBA").resize((img.shape[1], Hh), Image.LANCZOS)
                img = np.array(im).astype(np.float32)
                h = Hh
                c[:h, ox:ox + img.shape[1]] = img[:h]
            else:  # phần trên: đáy canvas = đường chia (mép lòng trên)
                c[Hh - h:, ox:ox + img.shape[1]] = img[img.shape[0] - h:]
            out.append(c)
        return out, L
    return tops, ins, metas, common


def feather(canvases, crest_ov):
    """hàng ăn xuống lòng thanh: giữ đặc 2 hàng đầu (che mép mềm tối của viền) rồi mờ dần về 0 (khỏi lộ đường nối với thân nước)"""
    ov = int(round(crest_ov))
    for c in canvases:
        H = c.shape[0]
        ramp = np.ones(H, np.float32)
        k = max(1, ov - 2)
        ramp[H - k:] = np.linspace(1, 0, k + 1)[1:]
        c[..., 3] *= ramp[:, None]


def cut_splash(inner_h):
    A = load("gen/vuong_mien.png")
    frs = frames_with_bar(A)
    print("vương miện:", len(frs), "khung")
    parts = []
    for f in frs:
        F = A[f["ylo"]:f["b1"] + 2, f["x0"]:f["x1"]].copy()
        t0, t1, b0, b1 = f["t0"] - f["ylo"], f["t1"] - f["ylo"], f["b0"] - f["ylo"], f["b1"] - f["ylo"]
        s = T / (b1 - t0 + 1)
        ys = t1 + 3
        ink = ink_brown(F[t0:b1 + 1])
        cols = np.where(ink.any(0))[0]
        right = int(cols.max())  # mép ngoài đầu tròn bên phải
        top = F[:ys + OV].copy()
        top = strip_bare_line(top, t0, t1)
        top = keep_main(top, base_y=t1)
        parts.append((scale(top, s), right * s))
    L = max(p[1] for p in parts)
    R = max(p[0].shape[1] - p[1] for p in parts)
    Hh = max(p[0].shape[0] for p in parts)
    out = []
    for img, ax in parts:
        c = np.zeros((Hh, int(np.ceil(L + R)), 4), np.float32)
        ox = int(round(L - ax))
        c[Hh - img.shape[0]:, ox:ox + img.shape[1]] = img
        out.append(c)
    op = np.zeros(out[0].shape[:2], bool)
    for c in out:
        op |= c[..., 3] > 8
    yy, xx = np.where(op)
    if len(yy):
        cx0, cx1, cy0 = max(0, xx.min() - 2), xx.max() + 3, max(0, yy.min() - 2)
        out = [c[cy0:, cx0:cx1] for c in out]
        L -= cx0
    feather(out, OV * T / (frs[0]["b1"] - frs[0]["t0"] + 1))
    for i, c in enumerate(out):
        save(c, f"vuong_mien_{i}.png")
    return dict(n=len(out), w=out[0].shape[1], h=out[0].shape[0], anchorX=L, overlap=OV * T / (frs[0]["b1"] - frs[0]["t0"] + 1))


POSES = ["ngoi", "cui", "luot", "nhay", "vui", "van"]


def cut_poses():
    A = load("gen/dang.png")
    H, W = A.shape[:2]
    cells = []
    for r in range(2):
        for c in range(3):
            cells.append(A[r * H // 2:(r + 1) * H // 2, c * W // 3:(c + 1) * W // 3].copy())
    res = []
    for i, C in enumerate(cells):
        op = C[..., 3] > 60
        lab, n = ndi.label(op)
        sizes = ndi.sum(op, lab, index=np.arange(1, n + 1))
        body = int(np.argmax(sizes)) + 1
        by, bx = np.where(lab == body)
        bx0, bx1, by0, by1 = bx.min(), bx.max(), by.min(), by.max()
        keep = np.zeros(n + 1, bool)
        keep[body] = True
        for j in range(1, n + 1):
            if j == body or sizes[j - 1] < 30:
                continue
            yy, xx = np.where(lab == j)
            cxm = xx.mean()
            # bong bóng trên đầu: nằm trên phần thân, giữa bề ngang thân; giọt và vạch tốc độ hai bên: bỏ
            elong = (xx.max() - xx.min() + 1) / (yy.max() - yy.min() + 1)  # vạch tốc độ: dài, dẹt
            if yy.max() < by0 + 0.3 * (by1 - by0) and bx0 - 10 <= cxm <= bx1 + 10 and elong < 2.5:
                keep[j] = True
        C[..., 3] *= keep[lab]
        ys_, xs_ = np.where(C[..., 3] > 60)
        bottom = ys_.max()
        low = xs_[ys_ >= bottom - 12]
        res.append(dict(img=C, ax=float((low.min() + low.max()) / 2), ay=float(bottom), w=float(bx1 - bx0)))
    s = 1.58 * T / res[5]["w"]  # ván dài 1,58 bề dày thanh (như dải khung chính)
    L = max(r["ax"] for r in res) * s
    R = max(r["img"].shape[1] - r["ax"] for r in res) * s
    U = max(r["ay"] for r in res) * s
    D = max(r["img"].shape[0] - r["ay"] for r in res) * s
    Wc, Hc = int(np.ceil(L + R)), int(np.ceil(U + D))
    outs = []
    for r in res:
        im = scale(r["img"], s)
        c = np.zeros((Hc, Wc, 4), np.float32)
        ox, oy = int(round(L - r["ax"] * s)), int(round(U - r["ay"] * s))
        h, w = min(im.shape[0], Hc - oy), min(im.shape[1], Wc - ox)
        c[oy:oy + h, ox:ox + w] = im[:h, :w]
        outs.append(c)
    op = np.zeros((Hc, Wc), bool)
    for c in outs:
        op |= c[..., 3] > 8
    yy, xx = np.where(op)
    cx0, cx1, cy0, cy1 = max(0, xx.min() - 2), xx.max() + 3, max(0, yy.min() - 2), yy.max() + 3
    outs = [c[cy0:cy1, cx0:cx1] for c in outs]
    for name, c in zip(POSES, outs):
        save(c, f"tt_{name}.png")
    vy = np.where(outs[5][..., 3].max(1) > 60)[0]  # ván riêng: tâm dọc (để xoay quanh tâm)
    return dict(names=POSES, w=outs[0].shape[1], h=outs[0].shape[0], anchorX=L - cx0, anchorY=U - cy0,
                boardCY=float((vy.min() + vy.max()) / 2))


def main():
    os.makedirs(XEM, exist_ok=True)
    bar, barimg = cut_bar()
    inner_h = bar["innerB"] - bar["innerT"] + 1
    print("thanh:", bar)

    tops, ins, metas, common = cut_crest()
    top_c, top_L = common(tops)
    # cắt khoảng trống thừa của phần trên (chung mọi khung, giữ đáy = đường chia)
    op = np.zeros(top_c[0].shape[:2], bool)
    for c in top_c:
        op |= c[..., 3] > 8
    yy, xx = np.where(op)
    cx0, cx1, cy0 = max(0, xx.min() - 2), xx.max() + 3, max(0, yy.min() - 2)
    top_c = [c[cy0:, cx0:cx1] for c in top_c]
    top_L -= cx0
    in_c, in_L = common(ins, height_fix=inner_h)
    # phai lề trái phần trong (hoà vào thân nước): 0 -> 1 trên nửa trái
    # phần trong chỉ còn quanh mặt sóng: cắt bớt chiều ngang
    op = np.zeros(in_c[0].shape[:2], bool)
    for c in in_c:
        op |= c[..., 3] > 8
    xx = np.where(op.any(0))[0]
    ix0, ix1 = max(0, xx.min() - 2), xx.max() + 3
    in_c = [c[:, ix0:ix1] for c in in_c]
    in_L -= ix0
    feather(top_c, crest_ov=OV * metas[0]["s"])
    for i, c in enumerate(top_c):
        save(c, f"song_tren_{i}.png")
    for i, c in enumerate(in_c):
        save(c, f"song_trong_{i}.png")
    crest = dict(n=len(top_c), top=dict(w=top_c[0].shape[1], h=top_c[0].shape[0], anchorX=top_L),
                 inside=dict(w=in_c[0].shape[1], h=in_c[0].shape[0], anchorX=in_L),
                 faceMin=[m["faceMin"] - m["anchor"] for m in metas],
                 faceMax=[m["faceMax"] - m["anchor"] for m in metas],
                 lip=[[m["lipX"] - m["anchor"], -m["lipY"]] for m in metas],
                 ride=[[m["rideX"] - m["anchor"], -m["rideY"]] for m in metas],
                 overlap=OV * metas[0]["s"])
    print("ngọn sóng:", crest["top"], crest["inside"])
    splash = cut_splash(inner_h)
    poses = cut_poses()
    print("vương miện:", splash)
    print("dáng:", poses)
    meta = dict(T=T, bar=bar, crest=crest, splash=splash, poses=poses)
    with open(os.path.join(HERE, "song_meta.json"), "w", encoding="utf-8") as fp:
        json.dump(meta, fp, ensure_ascii=False, indent=1)
    # tờ soi nhanh: thanh + khung sóng 0 ở 60 %
    bg = np.zeros((bar["h"] + 260, bar["w"] + 40, 4), np.float32)
    bg[..., :3] = (236, 226, 205)
    bg[..., 3] = 255

    def over(dst, src, x, y):
        h, w = src.shape[:2]
        x, y = int(round(x)), int(round(y))
        xa, ya = max(0, x), max(0, y)
        xb, yb = min(dst.shape[1], x + w), min(dst.shape[0], y + h)
        if xb <= xa or yb <= ya:
            return
        s = src[ya - y:yb - y, xa - x:xb - x]
        al = s[..., 3:4] / 255
        dst[ya:yb, xa:xb, :3] = dst[ya:yb, xa:xb, :3] * (1 - al) + s[..., :3] * al

    oy, ox = 230, 20
    p = 0.6
    fx = bar["innerL"] + p * (bar["innerR"] - bar["innerL"])
    over(bg, barimg["nen"], ox, oy)
    nu = barimg["nuoc"].copy()
    edge = int(fx + crest["faceMax"][0])
    nu[:, edge:, 3] = 0
    over(bg, nu, ox, oy)
    over(bg, in_c[0], ox + fx - in_L, oy + bar["innerT"])
    over(bg, barimg["vien"], ox, oy)
    over(bg, top_c[0], ox + fx - top_L, oy + bar["innerT"] + crest["overlap"] - top_c[0].shape[0])
    rd = crest["ride"][0]  # (dx so với neo, cao hơn mép lòng trên), y lên trên
    tt = np.array(Image.open(os.path.join(OUT, "tt_luot.png")).convert("RGBA")).astype(np.float32)
    rx = ox + fx + rd[0]
    ry = oy + bar["innerT"] - rd[1] + 0.06 * T
    over(bg, tt, rx - poses["anchorX"], ry - poses["anchorY"])
    save(bg, "ghep_thu.png", XEM)
    print("xong; tờ soi:", os.path.join(XEM, "ghep_thu.png"))


if __name__ == "__main__":
    main()

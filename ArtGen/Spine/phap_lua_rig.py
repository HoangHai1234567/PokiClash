# -*- coding: utf-8 -*-
"""Pháp sư lửa (phap_lua, tướng thứ 6 đảo Hỏa): RESKIN trên rig con gốc monster_3481 (pháp sư bóng ma cầm trượng mắt).

- Xương: đủ mọi xương của họ, dáng gốc = khung 0 idle_01 (biến đổi riêng `l`, lấy mẫu bằng runtime Spine thật; rig FK thuần).
- Hình: MỖI hình của họ một hình của mình, NGUYÊN lưới của họ (đỉnh, tam giác, uv, trọng số; điểm gắn theo ma trận dáng gốc trong att_goc.json).
- Thứ tự vẽ: của họ. Họ đưa trượng + bốn ngón tay trượng ra TRƯỚC tay vuốt (skill_02 từ 0,80 s; skill_03, die: bản trượng thả rời `wuqi2`)
  → các slot đó có thêm bản `_t` ở trên cùng, bật theo thứ tự vẽ từng khung của họ.
- TRƯỢNG tách lớp (con gốc: một ảnh liền con mắt): khói → lưỡi lửa (lưới + chuỗi 3 xương, uốn lượn liên tục) → cầu lửa → tim lửa → khung
  trượng. Nhóm cầu lửa nằm trên `cau_goc` (con của `fly_cau`, con của root): mỗi khung đặt vào đúng đầu trượng nhưng KHÔNG xoay theo
  trượng (lửa luôn bốc lên trời, ngả ngược chiều bay). Lửa uốn + khói bốc chạy trong clip lặp `aura` (liền qua mọi clip).
- Bàn tay thứ 2 của họ (hiện ra chỗ đối thủ, clip skill_01_1) bám xương `far`: game dời `far` tới đối thủ.
- Clip: idle, walk = của họ + sửa khác chút; hit = của họ; attack = skill_01 + skill_01_1; cast = skill_02; skill = skill_03 kéo dài (cầu lửa
  tách khỏi trượng bay lên, hút lửa lớn dần; mốc `ban_cau` thì biến mất: đoạn bay tới đối thủ do CODE làm, người dùng dặn 2026-11-13);
  appear = bay vào; die = die_01 + cầu lửa tắt.
- Kim lửa, lửa bị hút về, vệt cầu lửa, nổ: VFX của game (rig chỉ đặt sự kiện).

    phap_lua_rig.py                          dựng, xuất inbox/phap_lua_1/rig/
    phap_lua_rig.py soi <clip> <giây,..> [tỉ lệ]   khung lớn nền xám → rig/soi_<clip>.png
    phap_lua_rig.py kiem                     góc nhảy lớn nhất giữa hai khung của từng clip
  PL_MANH=<thư mục mảnh> (mặc định manh/; thử bằng da gốc: manh_goc/), PL_RA=<thư mục ra>.
Xương, lưới, chuyển động gốc là của nhà phát hành game tham khảo: dùng nội bộ, không đăng công khai."""
import json
import math
import os
import sys

import numpy as np
from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from quai import anh, hoat, xuat, soi  # noqa: E402
from quai.khung import Sk, mat, goc_mat, Pose, Dat  # noqa: E402
from quai.hoat import Clip, LoXo  # noqa: E402
from quai.luoi import Luoi, luoi_vung  # noqa: E402
import phap_lua as G  # noqa: E402
import phap_lua_da as DA  # noqa: E402

# PL_NON=1: DẠNG 1 (pháp sư lửa con "Viêm Đồng", phap_lua_non.py, 2026-11-14): cùng xương, cùng clip; mảnh và các khoá riêng đọc từ
# inbox/phap_lua_non/manh/dat_moi.json (khoá bắt đầu bằng "_": _xuong chỉnh dáng gốc từng xương, _an slot bỏ, _truong trượng ngắn là ảnh
# cứng của mình + tâm / bán kính cầu, _top chỗ cầu lửa bay lên ở chiêu cuối). Không đặt PL_NON thì mọi thứ như cũ.
NON = os.environ.get("PL_NON") == "1"
BASE_NON = os.path.join(HERE, "inbox", "phap_lua_non")
TEN = os.environ.get("PL_TEN") or ("phap_lua_non" if NON else "phap_lua_1")
MANH = os.environ.get("PL_MANH") or (os.path.join(BASE_NON, "manh") if NON else os.path.join(G.BASE, "manh"))
RA = os.environ.get("PL_RA") or (os.path.join(BASE_NON, "rig_d1") if NON else os.path.join(G.BASE, "rig"))
SCAN = G.scan()
I = json.load(open(os.path.join(SCAN, "info.json"), encoding="utf-8"))
AG = json.load(open(os.path.join(SCAN, "att_goc.json"), encoding="utf-8"))
S = json.load(open(os.path.join(SCAN, "sample.json"), encoding="utf-8"))
NB = [b["name"] for b in I["bones"]]
SL = [s["name"] for s in I["slots"]]
FPS = 30.0
WG = {b["name"]: np.array([[b["a"], b["b"], b["x"]], [b["c"], b["d"], b["y"]], [0, 0, 1.0]]) for b in AG["bones"]}
L0 = S["idle_01"]["frames"][0]["l"]
B0 = S["idle_01"]["frames"][0]["b"]
ZERO5 = np.array([0, 0, 0, 1, 1.0])

TAY_R = ("shouzhiR_04", "shouzhiR_03", "shouzhiR_02", "shouzhiR_01")       # bốn ngón tay trượng (theo thứ tự vẽ)
DOI = ("wuqi",) + TAY_R                                                     # slot có bản _t (trượng ra trước tay vuốt)
TAY2 = ["bone103", "bone104"] + [f"bone{i}" for i in range(72, 87)]         # chuỗi bàn tay thứ 2 (hiện ra chỗ đối thủ)
N_LUA, N_KHOI = 4, 5
PX_CAU = 1.35                  # px atlas cho mỗi đơn vị của nhóm cầu lửa (chiêu cuối phóng to 2,4 lần)
# lưỡi lửa: (gốc x, y theo bán kính cầu tính từ tâm; cao theo bán kính; ngả độ, dương = sang trái)
LUA = [(0.15, 0.10, 3.3, 6.0), (-0.55, 0.0, 2.5, 16.0), (0.50, -0.05, 1.9, -9.0), (0.20, 0.25, 1.4, -2.0)]
KEM, BO = {}, set()            # dung() điền: slot mới → slot của họ mà nó theo độ đậm; slot của họ không dựng (đã thay bằng mảnh của mình)
LOP = {"pifeng_03": [("lua_ao", "lua_ao"), ("pifeng_03", "ao")], "pifeng_02": [("pifeng_02", "vai_trai")], "pifeng_01": [("pifeng_01", "vai_phai")],
       "maofa_01": [("maofa_01", "toc")]}
# áo của mình hình chuông, không có cái đuôi nhọn chìa sang phải của áo gốc: phần lưới rơi vào tam giác của đuôi đó không theo hai đốt đuôi
GOP = {"pifeng_03": {"bone49": "bone36", "bone41": "bone36"}, "lua_ao": {"bone49": "bone36", "bone41": "bone36"}}
XUONG_AO = ("bone25", "bone26", "bone27", "bone28", "bone31", "bone36", "bone32", "bone33", "bone34", "bone35", "bone37", "bone38", "bone39", "bone40")
DAU = ("tou_05", "tou_04", "tou_03", "tou_02", "tou_01")       # năm mảnh đầu của họ (cùng xương bone6) → một mảnh đầu mũ trùm của mình
NHOM = [f"khoi_{i}" for i in range(N_KHOI)] + [f"lua_{k}" for k in (1, 2, 0, 3)] + ["cau", "tim"]     # sau → trước


# ---------------------------------------------------------------- chuyển động của họ (mẫu khung)
def _cd():
    out = {}
    i_w, i_w2, i_tay = SL.index("wuqi"), SL.index("wuqi2"), SL.index("shouzhangL_01")
    for clip, v in S.items():
        fr = v["frames"]
        res = {}
        for i, b0 in enumerate(I["bones"]):
            if b0["name"] == "root":
                continue
            z = L0[i]
            Am = np.array([[F["l"][i][2] - z[2], F["l"][i][0] - z[0], F["l"][i][1] - z[1],
                            F["l"][i][3] / (z[3] or 1.0), F["l"][i][4] / (z[4] or 1.0)] for F in fr])
            Am[:, 0] = np.degrees(np.unwrap(np.radians(Am[:, 0])))
            Am[:, 0] -= 360.0 * round(Am[0, 0] / 360.0)
            if np.abs(Am - ZERO5).max() > 1e-4:
                res[b0["name"]] = Am
        tren, truong = [], []
        for F in fr:
            k = i_w2 if F["n"][i_w2] else i_w
            tren.append(F["o"].index(k) > F["o"].index(i_tay))
            truong.append("bone102" if F["n"][i_w2] else "bone56")
        hien = [[(F["n"][k] is not None) * float(F["a"][k]) for k in range(len(SL))] for F in fr]
        out[clip] = (float(v["dur"]), res, tren, hien, truong)
    return out


CD = _cd()


def mau(clip, t, lap=False, chi=None, tru=()):
    dur, R = CD[clip][0], CD[clip][1]
    x = ((t % dur) if lap else min(max(t, 0.0), dur)) * FPS
    out = {}
    for b, arr in R.items():
        if (chi is not None and b not in chi) or b in tru:
            continue
        n = len(arr)
        i0 = min(int(x), n - 1)
        i1 = min(i0 + 1, n - 1)
        w = x - i0
        out[b] = arr[i0] * (1 - w) + arr[i1] * w
    return out


def khung_ho(clip, t, lap=False):
    dur = CD[clip][0]
    x = ((t % dur) if lap else min(max(t, 0.0), dur)) * FPS
    return min(len(CD[clip][2]) - 1, int(round(x)))


def pha(a, b, w):
    out = {}
    for k in set(a) | set(b):
        out[k] = a.get(k, ZERO5) * (1 - w) + b.get(k, ZERO5) * w
    return out


def dat(P, d):
    for b, v in d.items():
        if abs(v[0]) > 1e-5:
            P.rot(b, float(v[0]))
        if abs(v[1]) > 1e-5 or abs(v[2]) > 1e-5:
            P.move(b, float(v[1]), float(v[2]))
        if abs(v[3] - 1) > 1e-6 or abs(v[4] - 1) > 1e-6:
            P.scale(b, float(v[3]), float(v[4]))


def em(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def u_(t, a, b):
    return em((t - a) / (b - a))


def bump(t, a, b, c, d):
    """0 → 1 (a..b) giữ → 0 (c..d)."""
    return em((t - a) / (b - a)) * (1 - em((t - c) / (d - c)))


def tq(t, bang):
    for (a_, x), (b_, y) in zip(bang, bang[1:]):
        if t <= b_:
            return x + (y - x) * (t - a_) / (b_ - a_)
    return bang[-1][1]


def hien_theo_ho(P, clip, t, lap=False, chi=None, tru=(), ep_goc=False):
    """độ đậm mọi slot theo khung của họ; trượng + bốn ngón tay trượng bật bản gốc hay bản _t theo thứ tự vẽ của họ ở khung đó. Trả
    (xương trượng đang hiện, trượng ở trên cùng?)."""
    i = khung_ho(clip, t, lap)
    _, _, tren, hien, truong = CD[clip]
    tr = tren[i] and not ep_goc          # ep_goc: 0,2 s cuối clip (đoạn hoà về idle) dùng sẵn bản gốc, kẻo hai bản cùng mờ nửa chừng
    for k, sl in enumerate(SL):
        if sl == "shadow" or (chi is not None and sl not in chi) or sl in tru:
            continue
        a = hien[i][k]
        if sl in DOI:
            P.alpha[sl] = 0.0 if tr else a
            P.alpha[sl + "_t"] = a if tr else 0.0
        else:
            P.alpha[sl] = a
    for moi_, nguon in KEM.items():                  # slot của mình đi kèm một slot của họ (khối lửa dưới áo, đầu mũ trùm)
        if nguon in P.alpha:
            P.alpha[moi_] = P.alpha[nguon]
    for sl in BO:
        P.alpha.pop(sl, None)
    return truong[i], tr


# ---------------------------------------------------------------- dựng
def truc_lua(im):
    """trục một lưỡi lửa trên ảnh (px): gốc (giữa đáy), hai điểm giữa, ngọn (điểm cao nhất, lùi vào 8%)."""
    a = np.asarray(im)[..., 3] > 100
    ys, xs = np.nonzero(a)
    Pp = np.stack([xs, ys], 1).astype(float)
    y1 = ys.max()
    day = Pp[ys > y1 - 0.12 * (y1 - ys.min())]
    g = np.array([day[:, 0].mean(), y1 - 0.06 * (y1 - ys.min())])
    tip = Pp[np.argmin(ys)]
    ax = tip - g
    L = np.hypot(*ax)
    u = (Pp - g) @ ax / (L * L)
    pts = [g]
    for f in (1 / 3, 2 / 3):
        sel = np.abs(u - f) < 0.06
        pts.append(Pp[sel].mean(0) if sel.sum() > 5 else g + ax * f)
    pts.append(g + (tip - g) * 0.92)
    return np.array(pts)


def trong_so_lua(Vpx, J, goc, chuoi):
    """trọng số đỉnh lưới lửa theo vị trí dọc đường gấp khúc J (gốc → ngọn): sát gốc bám xương gốc, còn lại chia mượt cho 3 đốt."""
    seg = [(J[k], J[k + 1]) for k in range(len(J) - 1)]
    lens = [np.hypot(*(q - p)) for p, q in seg]
    Ltot = sum(lens)
    out = []
    for v in Vpx:
        best, sbest, acc = 1e18, 0.0, 0.0
        for (p, q), Lk in zip(seg, lens):
            d = q - p
            u = float(np.clip(np.dot(v - p, d) / np.dot(d, d), 0, 1))
            dd = float(np.hypot(*(p + d * u - v)))
            if dd < best:
                best, sbest = dd, (acc + u * Lk) / Ltot
            acc += Lk
        s = sbest
        w = {goc: 1 - em(s / 0.14)}
        rest = 1 - w[goc]
        c = [(k + 0.5) / 3 for k in range(3)]
        h = [max(0.0, 1 - abs(s - ck) * 2.4) for ck in c]
        if s < c[0]:
            h[0] = 1.0
        if s > c[2]:
            h[2] = 1.0
        hs = sum(h) or 1.0
        for k, nm in enumerate(chuoi):
            if h[k] > 0:
                w[nm] = rest * h[k] / hs
        w = {k: x for k, x in w.items() if x > 1e-3}
        s_ = sum(w.values())
        out.append({k: x / s_ for k, x in w.items()})
    return out


def chinh_xuong(sk, CH):
    """dạng khác trên cùng rig: chỉnh DÁNG GỐC từng xương. CH = {xương: {"s": tỉ lệ nhân, "dx", "dy": dời theo THẾ GIỚI, "goc": xoay thêm}},
    ghi theo thứ tự cha trước con. Khoá của clip là độ lệch so với dáng gốc nên mọi clip chạy như cũ quanh dáng mới."""
    for nm, c in CH.items():
        b = sk.bones[sk.bi[nm]]
        d = np.array([float(c.get("dx", 0.0)), float(c.get("dy", 0.0))])
        if np.abs(d).max() > 0:
            lp = np.linalg.solve(sk.W0[b["parent"]][:2, :2], d)
            b["x"] += float(lp[0])
            b["y"] += float(lp[1])
        b["sx"] *= float(c.get("s", 1.0))
        b["sy"] *= float(c.get("s", 1.0))
        b["rot"] += float(c.get("goc", 0.0))
        for q in sk.bones:
            sk.W0[q["name"]] = sk._world(q, mat(q["x"], q["y"], q["rot"], q["sx"], q["sy"]), sk.W0[q["parent"]] if q["parent"] else None)


def dung():
    sk = Sk(TEN)
    sk.xuong("root")
    sk.xuong("move", "root")
    by = {a["slot"]: a for a in AG["atts"]}
    cao = float(np.array(by["tou_01"]["xy"]).reshape(-1, 2)[:, 1].max()) - 20.0          # đỉnh nhánh sừng (bỏ chóp nhọn)
    pm = os.path.join(MANH, "dat_moi.json")
    MOI = json.load(open(pm, encoding="utf-8")) if os.path.exists(pm) else {}
    if "dau" in MOI:
        cao = float(MOI["dau"]["goc"][1]) - 12.0                                         # đỉnh mũ trùm (bỏ chóp nhọn)
    sk.xuong("far", "root", 0.9 * cao + 140.0, 0.45 * cao)
    for i, b in enumerate(I["bones"]):
        if b["name"] == "root":
            continue
        cha = NB[b["parent"]]
        z = L0[i]
        if b["name"] == "bone103":          # gốc bàn tay thứ 2: toạ độ của họ tính từ chỗ ĐỐI THỦ (gốc toạ độ của skill_01_1) → con của far
            w0 = B0[i]
            sk.xuong("bone103", "far", w0[0], w0[1], goc=w0[2], dai=b["len"])
            continue
        sk.xuong(b["name"], "move" if cha == "root" else cha, z[0], z[1], goc=z[2], dai=b["len"], sx=z[3], sy=z[4])
    if MOI.get("_xuong"):
        chinh_xuong(sk, MOI["_xuong"])
    Wi = sk.the_gioi()                        # dáng gốc của mình = khung 0 idle của họ (+ chỉnh của dạng khác)
    G._C.pop("att", None)
    _, imgs_ho, _ = G.nap("att_goc.json")
    hien0 = {SL[k]: v > 0.5 for k, v in enumerate(CD["idle_01"][3][0])}
    IM = {}

    def anh_cua(r, ti=None):
        if r not in IM:
            g = Image.open(os.path.join(MANH, r + ".png")).convert("RGBA")
            if ti:
                g = g.convert("RGBa").resize((max(2, round(g.width * ti)), max(2, round(g.height * ti))), Image.LANCZOS).convert("RGBA")
            IM[r] = anh.loang_mau(g)
            sk.anh(r, IM[r])
        return IM[r]

    def hang(a, xy):
        ws = a.get("w")
        rows, V0 = [], []
        for i, p in enumerate(xy):
            lst = [(NB[b], w) for b, w in ws[i] if w > 0] if ws else [(a["bone"], 1.0)]
            tong = sum(w for _, w in lst)
            row, v0 = [], np.zeros(2)
            for bn, w in lst:
                bn2 = "move" if bn == "root" else bn
                lp = np.linalg.solve(WG[bn], np.array([p[0], p[1], 1.0]))
                row.append((bn2, float(lp[0]), float(lp[1]), float(w / tong)))
                v0 += w / tong * (Wi[bn2] @ np.array([lp[0], lp[1], 1.0]))[:2]
            rows.append(row)
            V0.append(v0)
        return rows, np.array(V0)

    def gan(slot_ten, a, an):
        r = a["region"]
        im = anh_cua(r)
        wr, hr = imgs_ho[r].size
        uv_px, tris = G.luoi(a)
        xy = np.array(a["xy"], float).reshape(-1, 2)
        uv = uv_px / np.array([wr, hr], float)
        rows, V0 = hang(a, xy)
        sk.slot(slot_ten, rows[0][0][0], r, an=an)
        sk.atts[slot_ten][r] = {"type": "mesh", "path": r, "uv": uv, "tris": np.asarray(tris, int).reshape(-1, 3), "hull": len(uv),
                                "V": V0, "verts": rows, "width": im.width, "height": im.height}
        sk.luoi[(slot_ten, r)] = Luoi(uv * np.array([im.width, im.height], float), np.asarray(tris, int).reshape(-1, 3), len(uv), len(uv),
                                      im.width, im.height, ten=slot_ten)
        return V0

    # ---- mảnh ĐỔI HÌNH BÓNG so với con gốc (áo, khăn vai của mình): ảnh gen "đúng chỗ, đúng cỡ" từ concept, lưới dày của mình, mỗi đỉnh
    # biến dạng ĐÚNG như điểm tương ứng trên lưới thưa của họ. dat_moi.json: {slot: {"goc": [x, y thế giới của góc trên trái ảnh], "ti": đơn vị / px}}
    def gan_goc(slot_ten, a, an, d):
        """vị trí = Σ_k β_k Σ_b w_b(k) M_b l_kb = Σ_b M_b [Σ_k β_k w_b(k) l_kb]: mỗi đỉnh của mình bám xương b với W_b = Σ β_k w_b(k) và
        điểm gắn riêng q_b = Σ β_k w_b(k) l_kb / W_b (l_kb: điểm gắn của đỉnh k của họ trong hệ xương b). Đỉnh nằm ngoài lưới của họ: bám như
        điểm gần nhất trên lưới, cộng nguyên khoảng lệch (ở dáng gốc của mình) vào điểm gắn từng xương."""
        g = Image.open(os.path.join(MANH, d.get("anh", slot_ten) + ".png")).convert("RGBA")
        ti = float(d["ti"])
        k_px = min(1.0, float(d.get("px", 1.0)))          # px atlas cho mỗi đơn vị (1,0 là đủ: dung lượng .atomik có trần 0,5 MB)
        im = anh.loang_mau(g.convert("RGBa").resize((max(2, round(g.width * ti * k_px)), max(2, round(g.height * ti * k_px))), Image.LANCZOS).convert("RGBA"))
        ten_anh = slot_ten + "_moi"
        sk.anh(ten_anh, im)
        L = luoi_vung(im, buoc_vien=17.0 * k_px, buoc_trong=25.0 * k_px, ten=slot_ten, in_tk=False)
        V = np.array([[d["goc"][0] + q[0] / k_px, d["goc"][1] - q[1] / k_px] for q in np.asarray(L.pts, float)])
        rows_ho, Q = hang(a, np.array(a["xy"], float).reshape(-1, 2))
        _, tr = G.luoi(a)
        tr = np.asarray(tr, int).reshape(-1, 3)
        A, B_, C = Q[tr[:, 0]], Q[tr[:, 1]], Q[tr[:, 2]]
        v0, v1 = B_ - A, C - A
        den = v0[:, 0] * v1[:, 1] - v0[:, 1] * v1[:, 0]
        den = np.where(np.abs(den) < 1e-9, 1e-9, den)

        def gan_canh(p, pa, pb):
            dd = pb - pa
            t = np.clip(((p - pa) * dd).sum(axis=1) / np.maximum((dd * dd).sum(axis=1), 1e-12), 0, 1)
            return np.hypot(*(p - (pa + t[:, None] * dd)).T), t

        rows, ngoai, xa = [], 0, 0.0
        for p in V:
            v2 = p - A
            b1 = (v2[:, 0] * v1[:, 1] - v2[:, 1] * v1[:, 0]) / den
            b2 = (v0[:, 0] * v2[:, 1] - v0[:, 1] * v2[:, 0]) / den
            b0 = 1 - b1 - b2
            ok = np.flatnonzero((b0 >= -1e-4) & (b1 >= -1e-4) & (b2 >= -1e-4))
            lech = np.zeros(2)
            if len(ok):
                i = int(ok[0])
                be = (float(b0[i]), float(b1[i]), float(b2[i]))
            else:
                ngoai += 1
                best = None
                for (pa, pb, ia, ib) in ((A, B_, 0, 1), (B_, C, 1, 2), (C, A, 2, 0)):
                    dist, t = gan_canh(p, pa, pb)
                    j = int(np.argmin(dist))
                    if best is None or dist[j] < best[0]:
                        w3 = [0.0, 0.0, 0.0]
                        w3[ia], w3[ib] = 1 - float(t[j]), float(t[j])
                        best = (float(dist[j]), j, tuple(w3), pa[j] + t[j] * (pb[j] - pa[j]))
                dmin, i, be, c = best
                lech = p - c
                xa = max(xa, dmin)
            acc = {}
            for vi, bw in zip(tr[i], be):
                for (bn, lx, ly, w) in rows_ho[vi]:
                    e = acc.setdefault(bn, [0.0, np.zeros(2)])
                    e[0] += bw * w
                    e[1] += bw * w * np.array([lx, ly])
            row = []
            gop = d.get("gop") or GOP.get(slot_ten, {})
            for bn, (w, q) in acc.items():
                if w < 1e-4:
                    continue
                q = q / w + np.linalg.solve(Wi[bn][:2, :2], lech)
                if bn in gop:                       # xương đuôi quật quá mạnh so với hình của mình: dồn trọng số về xương gốc chuỗi (giữ chỗ ở dáng gốc)
                    q = np.linalg.solve(Wi[gop[bn]], Wi[bn] @ np.array([q[0], q[1], 1.0]))[:2]
                    bn = gop[bn]
                row.append((bn, float(q[0]), float(q[1]), float(w)))
            tong = sum(r_[3] for r_ in row)
            rows.append([(bn, x, y, w / tong) for bn, x, y, w in row])
        V0 = np.array([sum(w * (Wi[bn] @ np.array([x, y, 1.0]))[:2] for bn, x, y, w in row) for row in rows])
        sk.slot(slot_ten, rows[0][0][0], ten_anh, an=an)
        sk.atts[slot_ten][ten_anh] = {"type": "mesh", "path": ten_anh, "uv": np.asarray(L.pts, float) / np.array([im.width, im.height], float),
                                      "tris": np.asarray(L.tris, int), "hull": L.nh, "V": V0, "verts": rows, "width": im.width, "height": im.height}
        sk.luoi[(slot_ten, ten_anh)] = L
        print(f"  {slot_ten}: lưới của mình {L.n} đỉnh, {ngoai} đỉnh ngoài lưới gốc (xa nhất {xa:.0f}), lệch dáng gốc {np.abs(V0 - V).max():.2f}")

    def gan_xuong(slot_ten, d, xuongs, sigma, an):
        """áo vải / khối lửa của mình (hình chuông, khác hẳn áo rách nhiều đuôi của họ): KHÔNG nội suy theo tam giác lưới của họ (chỗ đuôi
        áo phải của họ lưới gập, hình mình bị xé, lòi vệt); tự chia trọng số trơn theo khoảng cách tới các đốt xương đuôi áo của họ
        (w = exp(−(d / sigma)²), giữ 4 xương nặng nhất). Xương vẫn chạy bằng clip của họ nên áo, lửa vẫn bay theo đúng nhịp."""
        g = Image.open(os.path.join(MANH, d.get("anh", slot_ten) + ".png")).convert("RGBA")
        ti = float(d["ti"])
        im = anh.loang_mau(g.convert("RGBa").resize((max(2, round(g.width * ti)), max(2, round(g.height * ti))), Image.LANCZOS).convert("RGBA"))
        ten_anh = slot_ten + "_moi"
        sk.anh(ten_anh, im)
        L = luoi_vung(im, buoc_vien=17.0, buoc_trong=25.0, ten=slot_ten, in_tk=False)
        V = np.array([[d["goc"][0] + q[0], d["goc"][1] - q[1]] for q in np.asarray(L.pts, float)])
        segs = [(b_, Wi[b_][:2, 2], (Wi[b_] @ np.array([sk.bones[sk.bi[b_]]["length"], 0.0, 1.0]))[:2], np.linalg.inv(Wi[b_])) for b_ in xuongs]
        rows = []
        for p in V:
            ws = []
            for b_, p0, p1, inv in segs:
                dd = p1 - p0
                t = float(np.clip(np.dot(p - p0, dd) / max(1e-9, np.dot(dd, dd)), 0, 1))
                ws.append(math.exp(-(float(np.hypot(*(p - (p0 + t * dd)))) / sigma) ** 2))
            idx = np.argsort(ws)[::-1][:4]
            tong = sum(ws[i] for i in idx) or 1.0
            row = []
            for i in idx:
                if ws[i] / tong < 0.01:
                    continue
                lp = segs[i][3] @ np.array([p[0], p[1], 1.0])
                row.append((segs[i][0], float(lp[0]), float(lp[1]), ws[i] / tong))
            t2 = sum(r_[3] for r_ in row)
            rows.append([(b_, x, y, w / t2) for b_, x, y, w in row])
        sk.slot(slot_ten, rows[0][0][0], ten_anh, an=an)
        sk.atts[slot_ten][ten_anh] = {"type": "mesh", "path": ten_anh, "uv": np.asarray(L.pts, float) / np.array([im.width, im.height], float),
                                      "tris": np.asarray(L.tris, int), "hull": L.nh, "V": V, "verts": rows, "width": im.width, "height": im.height}
        sk.luoi[(slot_ten, ten_anh)] = L
        print(f"  {slot_ten}: lưới của mình {L.n} đỉnh, trọng số theo {len(xuongs)} đốt xương đuôi áo")

    # ---- tâm, bán kính quả cầu trong đầu trượng (trong hệ xương trượng bone56 và xương trượng thả rời bone102)
    cx, cy, Rpx, _ = DA.cau_trong_truong(DA.vung()["wuqi"][1])
    G._C.pop("att", None)
    G.nap("att_goc.json")
    c_loc, A_tr = {}, {}
    for sl, bn in (("wuqi", "bone56"), ("wuqi2", "bone102")):
        a = by[sl]
        uv_px, _ = G.luoi(a)
        M, *_ = np.linalg.lstsq(np.c_[uv_px, np.ones(len(uv_px))], np.array(a["xy"], float).reshape(-1, 2), rcond=None)
        c_loc[bn] = np.linalg.solve(WG[bn], np.array([*(np.array([cx, cy, 1.0]) @ M), 1.0]))
        Rw = float(Rpx * math.sqrt(abs(np.linalg.det(M[:2]))))
        # px ảnh trượng của họ → thế giới dáng gốc của mình, khi trượng bám xương bn
        A_tr[bn] = Wi[bn] @ np.linalg.inv(WG[bn]) @ np.array([[M[0, 0], M[1, 0], M[2, 0]], [M[0, 1], M[1, 1], M[2, 1]], [0, 0, 1.0]])
    TR = MOI.get("_truong")                   # dạng khác: trượng là ẢNH CỨNG của mình đặt đúng chỗ concept (bám bone56); bản thả rời bám bone102
    if TR:                                    # giữ đúng quan hệ trượng ↔ xương của họ: T102 = A_tr[bone102] · A_tr[bone56]⁻¹ (thế giới → thế giới)
        T102 = A_tr["bone102"] @ np.linalg.inv(A_tr["bone56"])
        tam_tg = np.array([TR["goc"][0] + TR["tam"][0] * TR["ti"], TR["goc"][1] - TR["tam"][1] * TR["ti"], 1.0])
        c_loc["bone56"] = np.linalg.solve(Wi["bone56"], tam_tg)
        c_loc["bone102"] = np.linalg.solve(Wi["bone102"], T102 @ tam_tg)
        Rw = float(TR["R"])
    C0 = (Wi["bone56"] @ c_loc["bone56"])[:2]

    # ---- xương nhóm cầu lửa
    sk.xuong("fly_cau", "root", 0.0, 0.0)
    sk.xuong("cau_goc", "fly_cau", float(C0[0]), float(C0[1]))
    sk.xuong("cau", "cau_goc", 0.0, 0.0)
    sk.xuong("tim", "cau", 0.0, 0.0)
    sk.xuong("mieng", "cau_goc", 0.0, 0.0)
    lua_x = {}
    for k, (gx, gy, cao_l, nga) in enumerate(LUA):
        g = Image.open(os.path.join(MANH, f"lua_{k}.png")).convert("RGBA")
        s_ = cao_l * Rw / g.height                                   # đơn vị cho mỗi px ảnh nguồn
        im = anh_cua(f"lua_{k}", ti=s_ * PX_CAU)
        Jpx = truc_lua(g)
        goc_tg = C0 + np.array([gx, gy]) * Rw
        c_, sn = math.cos(math.radians(nga)), math.sin(math.radians(nga))
        Rm = np.array([[c_, -sn], [sn, c_]])
        tg = lambda p, goc_tg=goc_tg, Rm=Rm, s_=s_, g0=Jpx[0]: goc_tg + Rm @ (np.array([p[0] - g0[0], -(p[1] - g0[1])]) * s_)   # noqa: E731
        sk.xuong(f"lua_{k}_g", "cau_goc", float(goc_tg[0] - C0[0]), float(goc_tg[1] - C0[1]))
        names = [f"lua_{k}_{j}" for j in range(3)]
        sk.chuoi(f"lua_{k}_", f"lua_{k}_g", [tg(p) for p in Jpx], ten_rieng=names)
        L = luoi_vung(im, buoc_vien=11.0, buoc_trong=15.0, ten=f"lua_{k}", in_tk=False)
        kk = g.width / im.width
        Vpx = np.asarray(L.pts, float) * kk
        lua_x[k] = dict(names=names, L=L, V=np.array([tg(p) for p in Vpx]), W=trong_so_lua(Vpx, Jpx, f"lua_{k}_g", names))
    for i in range(N_KHOI):
        sk.xuong(f"khoi_{i}", "cau_goc", 0.0, 0.9 * Rw)
    im_cau = anh_cua("cau", ti=2.06 * Rw * PX_CAU / Image.open(os.path.join(MANH, "cau.png")).width)
    im_tim = anh_cua("tim", ti=1.12 * Rw * PX_CAU / Image.open(os.path.join(MANH, "tim.png")).width)
    tat = np.asarray(im_cau).astype(np.float32).copy()               # cầu tắt (die): than nguội, đổi màu bằng mã
    xam = tat[..., :3].mean(-1, keepdims=True)
    tat[..., :3] = np.clip(xam * 0.34 + np.array([34, 28, 30]), 0, 255)
    sk.anh("cau_tat", Image.fromarray(tat.astype(np.uint8), "RGBA"))
    khoi_im = []
    for j in range(3):
        g = Image.open(os.path.join(MANH, f"khoi_{j}.png"))
        khoi_im.append(anh_cua(f"khoi_{j}", ti=1.25 * Rw * 1.0 / g.width))

    def nhom_cau(hau=""):
        for nm in NHOM:
            sl = nm + hau
            if nm.startswith("khoi"):
                sk.slot(sl, nm, "khoi_0")
                for j in range(3):
                    sk.manh(sl, f"khoi_{j}", Dat(C0[0], C0[1] + 0.9 * Rw, ti=1.25 * Rw / khoi_im[j].width), ten=f"khoi_{j}")
            elif nm.startswith("lua"):
                k = int(nm[-1])
                sk.slot(sl, f"lua_{k}_g", f"lua_{k}")
                sk.luoi_gan(sl, f"lua_{k}", lua_x[k]["L"], lua_x[k]["W"], the_gioi=lua_x[k]["V"], ten=f"lua_{k}")
            elif nm == "cau":
                sk.slot(sl, "cau", "cau")
                sk.manh(sl, "cau", Dat(C0[0], C0[1], ti=2.06 * Rw / im_cau.width), ten="cau")
                sk.manh(sl, "cau_tat", Dat(C0[0], C0[1], ti=2.06 * Rw / im_cau.width), ten="cau_tat")
            else:
                sk.slot(sl, "tim", "tim")
                sk.manh(sl, "tim", Dat(C0[0], C0[1], ti=1.12 * Rw / im_tim.width), ten="tim")
            if hau:
                sk._slot(sl)["alpha"] = 0.0

    def truong_cua_minh(slot_ten, bn, an):
        """trượng của mình (ảnh cứng). bone56: đặt đúng chỗ concept; bone102 (trượng thả rời): cùng chỗ đó đưa qua T102."""
        from quai.luoi import luoi_o
        g = Image.open(os.path.join(MANH, TR.get("anh", "truong") + ".png")).convert("RGBA")
        if "truong" not in sk.images:
            kp = 1.2
            sk.anh("truong", anh.loang_mau(g.convert("RGBa").resize((max(2, round(g.width * TR["ti"] * kp)), max(2, round(g.height * TR["ti"] * kp))),
                                                                     Image.LANCZOS).convert("RGBA")))
        im = sk.images["truong"]
        L = luoi_o(im.width, im.height, 2, 2)
        k_ = TR["ti"] * g.width / im.width           # đơn vị / px ảnh atlas
        V = np.array([[TR["goc"][0] + q[0] * k_, TR["goc"][1] - q[1] * k_] for q in np.asarray(L.pts, float)])
        if bn == "bone102":
            V = np.array([(T102 @ np.array([v[0], v[1], 1.0]))[:2] for v in V])
        sk.slot(slot_ten, bn, "truong", an=an)
        sk.luoi_gan(slot_ten, "truong", L, [{bn: 1.0}] * L.n, the_gioi=V, ten="truong")

    LOPN = MOI.get("_lop")
    DUNG_DUA = []
    AN = set(MOI.get("_an") or [])            # slot của họ mà dạng này không dùng (dây bện, gai sao: đã vẽ liền vào áo / không có)
    # ---- slot theo thứ tự vẽ của họ (sau → trước)
    for a in sorted(AG["atts"], key=lambda q: q["order"]):
        s_ = a["slot"]
        if s_ == "wuqi2":
            continue
        if LOPN is not None and s_ in LOPN:      # dạng khác: các mảnh của mình thế chỗ slot này (theo thứ tự ghi, sau → trước)
            for khoa in LOPN[s_]:
                d = MOI[khoa]
                if d.get("kieu") == "cung":      # mảnh cứng trên một xương MỚI (con của d["cha"], gốc ở d["truc"] thế giới) + đung đưa nhẹ trong aura
                    g = Image.open(os.path.join(MANH, d.get("anh", khoa) + ".png")).convert("RGBA")
                    kp = 1.1
                    sk.anh(khoa, anh.loang_mau(g.convert("RGBa").resize((max(2, round(g.width * d["ti"] * kp)), max(2, round(g.height * d["ti"] * kp))),
                                                                        Image.LANCZOS).convert("RGBA")))
                    sk.xuong(d["xuong"], d.get("cha", "bone6"), float(d["truc"][0]), float(d["truc"][1]), 0.0, the_gioi=True)
                    sk.slot(khoa, d["xuong"], khoa, an=not hien0[s_])
                    sk.manh(khoa, khoa, Dat(d["goc"][0], d["goc"][1], ti=1.0 / kp, neo=(0.0, 0.0)), ten=khoa)
                    DUNG_DUA.append((d["xuong"], float(d.get("lac", 4.0)), float(d.get("chu_ky", 2.0)), float(d.get("pha", 0.0))))
                elif d.get("kieu") == "xuong":
                    gan_xuong(khoa, d, XUONG_AO, float(d.get("sigma", 58.0)), not hien0[s_])
                else:
                    gan_goc(khoa, by[d["theo"]], not hien0[s_], d)
                KEM[khoa] = s_
            BO.add(s_)
            continue
        if s_ in AN:
            BO.add(s_)
            continue
        if s_ == "wuqi":
            nhom_cau()
            if TR:
                truong_cua_minh("wuqi", "bone56", not hien0[s_])
                continue
        if s_ in LOP and all(k in MOI for _, k in LOP[s_]):
            for sl_moi, khoa in LOP[s_]:
                if s_ == "pifeng_03":
                    gan_xuong(sl_moi, MOI[khoa], XUONG_AO, 62.0 if khoa == "ao" else 54.0, not hien0[s_])
                else:
                    gan_goc(sl_moi, a, not hien0[s_], MOI[khoa])
                if sl_moi != s_:
                    KEM[sl_moi] = s_
        elif s_ in DAU and "dau" in MOI:
            BO.add(s_)
            if s_ == "tou_01":                    # đầu mũ trùm: một mảnh cứng trên xương đầu, ở chỗ mảnh đầu trên cùng của họ
                d = MOI["dau"]
                g = Image.open(os.path.join(MANH, "dau.png")).convert("RGBA")
                kp = 1.2
                im = anh.loang_mau(g.convert("RGBa").resize((max(2, round(g.width * d["ti"] * kp)), max(2, round(g.height * d["ti"] * kp))), Image.LANCZOS).convert("RGBA"))
                sk.anh("dau", im)
                sk.slot("dau", "bone6", "dau")
                sk.manh("dau", "dau", Dat(d["goc"][0], d["goc"][1], ti=1.0 / kp, neo=(0.0, 0.0)), ten="dau")
                KEM["dau"] = "tou_02"
        else:
            gan(s_, a, an=not hien0[s_])
    # ---- trên cùng: nhóm cầu lửa bản _t, trượng bản _t, trượng thả rời, bốn ngón tay trượng bản _t
    nhom_cau("_t")
    if TR:
        truong_cua_minh("wuqi_t", "bone56", True)
        truong_cua_minh("wuqi2", "bone102", True)
    else:
        gan("wuqi_t", by["wuqi"], an=True)
        gan("wuqi2", by["wuqi2"], an=True)
    for s_ in TAY_R:
        gan(s_ + "_t", by[s_], an=True)

    for e, m in (("trung", "khung đòn trúng"), ("tay_tan", "bàn tay vuốt tan đi"), ("tay_hien", "bàn tay vuốt hiện ra chỗ đối thủ"),
                 ("goi_kim", "giơ trượng: kim lửa hiện ra quanh đầu trượng"), ("ban_kim", "vụt trượng: kim lửa phóng đi"),
                 ("tha_truong", "buông trượng, trượng lơ lửng"), ("tach_cau", "cầu lửa rời đầu trượng"), ("hut", "bắt đầu hút lửa, cầu lớn dần"),
                 ("ban_cau", "bắn cầu lửa lớn: cầu của rig biến mất, code sinh cầu lửa bay từ xương mieng (cỡ = 2,4 bán kính cầu thường)"), ("nhen", "cầu lửa mới nhen trong đầu trượng"), ("tat", "cầu lửa tắt"), ("nga", "ngã xuống")):
        sk.su_kien(e, m)
    tk = sk.tom_tat()
    print(f"{tk['xuong']} xương, {tk['slot']} slot, {tk['dinh']} đỉnh; chiều cao game {cao:.0f}; cầu lửa tâm {C0.round(1)} bán kính {Rw:.1f}")
    return sk, dict(cao=cao, C0=C0, Rw=Rw, c_loc=c_loc, lua={k: v["names"] for k, v in lua_x.items()}, top=MOI.get("_top"),
                    tr_lech=MOI.get("_tr_lech"), dung_dua=DUNG_DUA, die_nang=MOI.get("_die_nang"))


# ---------------------------------------------------------------- tiện ích dáng
def dich_tg(sk, P, b, d, W=None):
    """dời xương b một véc-tơ THẾ GIỚI d (đổi về hệ xương cha)."""
    W = W if W is not None else sk.the_gioi(P)
    cha = sk.bones[sk.bi[b]]["parent"]
    lp = np.linalg.solve(W[cha][:2, :2], np.asarray(d, float))
    P.move(b, float(lp[0]), float(lp[1]))


def cho_cau(sk, info, P, xuong, W=None):
    """tâm quả cầu trong đầu trượng (thế giới) ở tư thế P."""
    W = W if W is not None else sk.the_gioi(P)
    return (W[xuong] @ info["c_loc"][xuong])[:2]


def dat_cau(info, P, pos, fly=(0.0, 0.0), tren=False, co=1.0, hien=1.0):
    """đặt nhóm cầu lửa: tâm ở pos (thế giới), fly = độ dời của fly_cau; tren: vẽ bản trên cùng; co: cỡ; hien: độ đậm."""
    C0 = info["C0"]
    P.t.pop("cau_goc", None)
    P.t.pop("fly_cau", None)
    if abs(fly[0]) > 1e-6 or abs(fly[1]) > 1e-6:
        P.move("fly_cau", float(fly[0]), float(fly[1]))
    P.move("cau_goc", float(pos[0] - fly[0] - C0[0]), float(pos[1] - fly[1] - C0[1]))
    if abs(co - 1) > 1e-6:
        P.scale("cau_goc", co)
    for nm in NHOM:
        P.alpha[nm] = 0.0 if tren else hien
        P.alpha[nm + "_t"] = hien if tren else 0.0
    P.att.setdefault("cau", "cau")
    P.att.setdefault("cau_t", "cau")


def lua_co(P, k_dai=1.0, k_rong=None, nga=0.0, chi=None):
    """lưỡi lửa dài / ngắn, ngả (độ, dương = ngọn sang trái)."""
    for k in range(N_LUA):
        if chi is not None and k not in chi:
            continue
        if abs(k_dai - 1) > 1e-6 or k_rong is not None:
            P.scale(f"lua_{k}_g", k_rong if k_rong is not None else 1.0 + (k_dai - 1) * 0.3, k_dai)
        if abs(nga) > 1e-6:
            P.rot(f"lua_{k}_g", nga * 0.7)
            for j in range(3):
                P.rot(f"lua_{k}_{j}", nga * 0.14)


class LuaNga:
    """hậu kỳ (chạy như phần mềm của clip): lưỡi lửa ngả NGƯỢC chiều bay của quả cầu, đo vận tốc trên khung đã nướng, làm mượt theo thời
    gian (không lật gắt khi vận tốc đổi dấu); cầu nhảy chỗ (nhen lại trong đầu trượng) thì coi như đứng yên."""

    def __init__(self, info, tinh=0.0):
        self.C0, self.tinh = info["C0"], tinh

    def chay(self, sk, frames, ts, loop, fps):
        n = len(frames)

        def vt(P):
            a, b = P.t.get("cau_goc", (0, 0)), P.t.get("fly_cau", (0, 0))
            return np.array([a[0] + b[0], a[1] + b[1]])
        pos = [vt(P) for P in frames]
        ang, dai = [0.0] * n, [1.0] * n
        for i in range(n):
            j = i - 1 if i > 0 else (n - 2 if loop else 0)
            v = (pos[i] - pos[j]) * fps
            sp = float(np.hypot(*v))
            if sp > 7000.0 or sp < 1e-6:
                continue
            d = np.array([-v[0], max(300.0, 700.0 - 0.3 * v[1])])
            a = math.degrees(math.atan2(d[1], d[0])) - 90.0
            ang[i] = max(-55.0, min(55.0, a)) * min(1.0, sp / 300.0)
            dai[i] = 1.0 + min(0.4, abs(v[0]) / 2600.0) - max(-0.28, min(0.28, v[1] / 3600.0))
        for vong in range(2 if loop else 1):
            a_, d_ = (ang[-1], dai[-1]) if (loop and vong) else (0.0, 1.0)
            for i in range(n):
                a_ += (ang[i] - a_) * 0.3
                d_ += (dai[i] - d_) * 0.3
                if vong or not loop:
                    ang[i], dai[i] = a_, d_
            if loop and not vong:
                continue
        for i, P in enumerate(frames):
            if loop and i == n - 1:
                ang[i], dai[i] = ang[0], dai[0]
            if abs(ang[i]) > 0.05 or abs(dai[i] - 1) > 0.002:
                lua_co(P, k_dai=dai[i], nga=ang[i])


def boc(sk, info, fn):
    return fn


# ---------------------------------------------------------------- tiện ích clip thắng / thua (2026-12-04)
def kf(t, keys):
    """đường cong qua các khoá (giây, giá trị[, "p"]): Hermite, tiếp tuyến theo hai khoá kề (Catmull-Rom), hai đầu và khoá "p" phẳng
    (dừng hẳn ở khoá đó). Giá trị là số hoặc véc-tơ."""
    if t <= keys[0][0]:
        return np.asarray(keys[0][1], float)
    if t >= keys[-1][0]:
        return np.asarray(keys[-1][1], float)
    i = max(j for j in range(len(keys) - 1) if keys[j][0] <= t)
    (t0, v0), (t1, v1) = keys[i][:2], keys[i + 1][:2]
    v0, v1 = np.asarray(v0, float), np.asarray(v1, float)

    def tan(j):
        if j == 0 or j == len(keys) - 1 or (len(keys[j]) > 2 and keys[j][2] == "p"):
            return 0.0 * v0
        return (np.asarray(keys[j + 1][1], float) - np.asarray(keys[j - 1][1], float)) / (keys[j + 1][0] - keys[j - 1][0])
    m0, m1 = tan(i) * (t1 - t0), tan(i + 1) * (t1 - t0)
    s = (t - t0) / (t1 - t0)
    return ((2 * s ** 3 - 3 * s ** 2 + 1) * v0 + (s ** 3 - 2 * s ** 2 + s) * m0 + (-2 * s ** 3 + 3 * s ** 2) * v1 + (s ** 3 - s ** 2) * m1)


def day_truong(sk):
    """đáy trượng (điểm đục thấp nhất của hình trượng ở dáng gốc), trong hệ xương bone56."""
    a = sk.atts["wuqi"][sk._slot("wuqi")["att"]]
    al = np.asarray(sk.images[a["path"]])[..., 3]
    w, h = al.shape[1], al.shape[0]
    ys, xs = np.nonzero(al[::2, ::2] > 128)
    pts = np.c_[xs * 2 + 1.0, ys * 2 + 1.0]
    uv = np.asarray(a["uv"], float) * np.array([w, h], float)
    V = np.asarray(a["V"], float)
    best = None
    for t in np.asarray(a["tris"], int).reshape(-1, 3):
        p0, p1, p2 = uv[t]
        M = np.array([[p1[0] - p0[0], p2[0] - p0[0]], [p1[1] - p0[1], p2[1] - p0[1]]])
        if abs(np.linalg.det(M)) < 1e-9:
            continue
        lam = np.linalg.solve(M, (pts - p0).T).T
        ok = (lam[:, 0] >= -1e-6) & (lam[:, 1] >= -1e-6) & (lam.sum(1) <= 1 + 1e-6)
        if not ok.any():
            continue
        q = V[t[0]] + lam[ok][:, :1] * (V[t[1]] - V[t[0]]) + lam[ok][:, 1:2] * (V[t[2]] - V[t[0]])
        k = int(np.argmin(q[:, 1]))
        if best is None or q[k, 1] < best[1]:
            best = q[k]
    return np.linalg.solve(sk.W0["bone56"], np.array([best[0], best[1], 1.0]))[:2]


class KhopDau:
    """hoà `giay` đầu clip về tư thế khung 0 idle (đã nướng: phần mềm lò xo lưỡi lửa, lửa ngả) để khung đầu clip TRÙNG khung 0 idle;
    góc đặt cùng vòng với khung đang có (trượng xoay đủ vòng không quay ngược)."""

    def __init__(self, lay, giay=0.25):
        self.lay, self.giay = lay, giay

    def chay(self, sk, frames, ts, loop, fps):
        d = self.lay()
        m = max(1, int(round(self.giay * fps)))
        for j in range(min(m, len(frames))):
            P = frames[j]
            w = 1.0 - hoat.ease(j / m)
            for b in set(P.t) | set(d.t):
                pa, pb = P._g(b), list(d.t.get(b, ZERO5))
                pb[2] += 360.0 * round((pa[2] - pb[2]) / 360.0)
                for q in range(5):
                    pa[q] = pa[q] * (1 - w) + pb[q] * w
            if j == 0:
                P.alpha.update(d.alpha)
                P.att.update(d.att)


# ---------------------------------------------------------------- clip
def lam_clip(sk, info):
    out = []
    cao, Rw = info["cao"], info["Rw"]
    far = sk.W0["far"][:2, 2].copy()
    lua = info["lua"]
    NGON_L = [f"bone{i}" for i in range(11, 21)]        # mười đốt vuốt của tay vuốt

    def ho(P, clip, u, lap=False, d=None, tru_x=(), cau=True, ep_goc=False):
        """dáng + độ đậm theo clip của họ ở giây u; đặt nhóm cầu lửa vào đầu trượng. d: dáng đã pha sẵn (thay mau)."""
        dat(P, d if d is not None else mau(clip, u, lap, tru=tru_x))
        xg, tr = hien_theo_ho(P, clip, u, lap, ep_goc=ep_goc)
        return xg, tr

    def cau_o_truong(P, xg, tr, co=1.0, hien=1.0):
        dat_cau(info, P, cho_cau(sk, info, P, xg), tren=tr, co=co, hien=hien)

    # ---- dạng khác (thân thấp, đầu to): trượng THẢ RỜI (bone102) dời thêm một quãng thế giới trong lúc rời tay, vào ra êm 0,3 s quanh lúc
    # buông / chụp lại (dáng gốc của bone102 đã khớp chỗ bàn tay nên lúc đổi xương trượng không nhảy). _tr_lech = {"skill": [dx, dy], "die": [..]}
    TRL = info.get("tr_lech") or {}
    _KR = {}

    def lech_truong(P, ten, clip_ho, t, u_fn, D, xg):
        if ten not in TRL or xg != "bone102":
            return
        if ten not in _KR:
            ts = [i / 60.0 for i in range(int(D * 60) + 1)]
            roi = [CD[clip_ho][4][khung_ho(clip_ho, u_fn(x))] == "bone102" for x in ts]
            i0, i1 = roi.index(True), len(roi) - 1 - roi[::-1].index(True)
            _KR[ten] = (ts[i0], ts[i1] if i1 < len(roi) - 1 else None)
        a, b = _KR[ten]
        w = em((t - a) / 0.3) * (1.0 if b is None else 1.0 - em((t - (b - 0.3)) / 0.3))
        if w > 0:
            dich_tg(sk, P, "bone102", np.array(TRL[ten], float) * w)

    # ---- AURA: lửa uốn lượn + tim lửa đập + khói bốc sau cầu lửa (lặp, phủ lên mọi clip)
    D_AU, DOI_KHOI = 4.0, 2.0

    def aura(t, P):
        om = 2 * math.pi / 1.0
        for k, names in lua.items():
            ph = k * 1.9
            for j, nm in enumerate(names):
                a = (2.8 + 2.6 * j) * math.sin(om * t + ph - 0.95 * j) + 1.3 * math.sin(2 * om * t + ph * 1.3 - 0.7 * j)
                P.rot(nm, a)
            sc = 1.0 + 0.07 * math.sin(2 * om * t + ph * 0.7) + 0.04 * math.sin(3 * om * t + ph)
            P.scale(f"lua_{k}_g", 1.0 + (sc - 1) * 0.35, sc)
        if "lua_ao" in sk.si:                      # khối lửa dưới áo: sóng chạy xuống các đốt cuối của ba chuỗi đuôi áo (xương chỉ áo dùng)
            for nm, ph, bd in (("bone34", 0.0, 3.2), ("bone35", 0.9, 5.5), ("bone39", 2.1, 3.2), ("bone40", 3.0, 5.5)):
                P.rot(nm, bd * math.sin(om * t * 0.75 + ph) + 0.35 * bd * math.sin(2 * om * t * 0.75 + 1.7 * ph))
        for b_, bd, ck, ph in info.get("dung_dua") or []:      # dạng khác: mảnh cứng trên xương mới (búi tóc trên mũ) đung đưa nhẹ
            P.rot(b_, bd * math.sin(2 * math.pi * t / ck + ph))
        P.scale("tim", 1.0 + 0.07 * math.sin(2 * om * t), 1.0 + 0.07 * math.sin(2 * om * t + 1.3))
        P.rot("tim", 9.0 * math.sin(om * t * 0.5))
        P.scale("cau", 1.0 + 0.015 * math.sin(2 * om * t + 0.6))
        for i in range(N_KHOI):
            q = ((t + i * DOI_KHOI / N_KHOI) % DOI_KHOI) / DOI_KHOI            # tuổi 0..1
            lech = (-1) ** i * (0.18 + 0.07 * (i % 3))
            x = Rw * (lech * 0.6 + (-0.55 + lech) * q ** 1.3 + 0.16 * math.sin(2 * math.pi * (q * 1.5 + i * 0.37)))
            y = Rw * (0.2 + 3.6 * q ** 1.25)                                    # càng về cuối bay lên càng nhanh
            P.move(f"khoi_{i}", x, y)
            P.rot(f"khoi_{i}", (-1) ** i * (70.0 * q + 25.0 * i))
            s = (0.42 + 0.68 * em(q / 0.42)) * (1.0 - 0.72 * em((q - 0.55) / 0.45))
            P.scale(f"khoi_{i}", s)
            a = em(q / 0.10) * (1.0 - em((q - 0.70) / 0.30))
            hinh = "khoi_0" if q < 0.36 else ("khoi_1" if q < 0.66 else "khoi_2")
            for hau in ("", "_t"):
                P.alpha[f"khoi_{i}{hau}"] = a
                P.att[f"khoi_{i}{hau}"] = hinh
    out.append(Clip("aura", D_AU, aura, loop=True))

    # ---- IDLE: của họ + sửa: nhấp nhô chậm thêm, một lần mỗi vòng nâng trượng ngắm cầu lửa (lửa bùng), vuốt gõ nhịp
    def idle(t, P):
        xg, tr = ho(P, "idle_01", t, True)
        P.move("bone", 0.0, 7.0 * math.sin(2 * math.pi * t / 2.0))
        w = bump(t, 2.15, 2.6, 3.05, 3.55)
        if w > 0:
            dich_tg(sk, P, "bone45", (10.0 * w, 26.0 * w))
            P.rot("bone6", 6.0 * w)
            lua_co(P, k_dai=1.0 + 0.38 * w)
            P.scale("tim", 1.0 + 0.22 * w)
        g = bump(t, 0.55, 0.8, 1.5, 1.8)
        if g > 0:
            for i, b in enumerate(NGON_L):
                P.rot(b, 9.0 * g * math.sin(2 * math.pi * (t - 0.55) / 0.42 - 0.55 * (i // 2)))
        cau_o_truong(P, xg, tr)
    out.append(Clip("idle", CD["idle_01"][0], boc(sk, info, idle), loop=True))

    # ---- WALK: của họ + nhún mạnh hơn, lửa ngả về sau
    D_W = CD["run_01"][0]

    def walk(t, P):
        xg, tr = ho(P, "run_01", t, True)
        P.move("bone", 0.0, 8.0 * (math.sin(2 * math.pi * 2 * t / D_W) - 0.0) * 0.5)
        P.rot("bone6", 3.0 * math.sin(2 * math.pi * t / D_W + 0.8) - 3.0 * math.sin(0.8))
        lua_co(P, k_dai=1.15, nga=24.0)
        cau_o_truong(P, xg, tr)
    out.append(Clip("walk", D_W, walk, loop=True))

    def hit(t, P):
        xg, tr = ho(P, "hit_01", t)
        cau_o_truong(P, xg, tr)
    out.append(Clip("hit", CD["hit_01"][0], boc(sk, info, hit)))

    # ---- ATTACK: skill_01 của họ (giơ tay vuốt, tay tan) + bàn tay thứ 2 hiện ra chỗ đối thủ cào (skill_01_1, trên xương far)
    K_AT = 1.2 / CD["skill_01"][0]
    D_AT = 1.2
    SL2 = [s for s in SL if any(F[SL.index(s)] > 0 for F in CD["skill_01_1"][3])]

    def attack(t, P):
        u = t / K_AT
        xg, tr = ho(P, "skill_01", u, tru_x=TAY2)
        dat(P, mau("skill_01_1", u, chi=TAY2))
        hien_theo_ho(P, "skill_01_1", u, chi=SL2)
        cau_o_truong(P, xg, tr)
    out.append(Clip("attack", D_AT, boc(sk, info, attack),
                    ev=[(0.33 * K_AT, "tay_tan", ""), (0.47 * K_AT, "tay_hien", ""), (0.56 * K_AT, "trung", "")], trung=0.56 * K_AT))

    # ---- CAST: skill_02 của họ: giơ trượng (kim lửa hiện ra), giữ, vụt trượng (kim phóng đi)
    TC = [(0.0, 0.0), (0.16, 0.14), (0.95, 0.70), (1.05, 0.80), (1.75, 1.5)]
    T_GOI, T_BAN = 0.16, 1.05

    def cast(t, P):
        u = tq(t, TC)
        xg, tr = ho(P, "skill_02", u, ep_goc=t > 1.75 - 0.23)
        g = bump(t, 0.16, 0.4, 0.9, 1.0)
        P.rot("bone4", 1.3 * g * math.sin(2 * math.pi * 10 * t))            # gồng run lúc giữ trượng trên cao
        lua_co(P, k_dai=1.0 + 0.55 * g)
        P.scale("tim", 1.0 + 0.25 * g)
        cau_o_truong(P, xg, tr)
    out.append(Clip("cast", 1.75, boc(sk, info, cast), ev=[(T_GOI, "goi_kim", ""), (T_BAN, "ban_kim", ""), (T_BAN + 0.14, "trung", "")],
                    trung=T_BAN + 0.14))

    # ---- SKILL: skill_03 của họ kéo dài. Tung trượng, dang hai tay, trượng lơ lửng trước ngực → cầu lửa RỜI đầu trượng bay lên cao →
    # hút lửa, lớn dần → hai tay vung tới, cầu lửa bắn sang đối thủ → chụp lại trượng, cầu lửa mới nhen trong đầu trượng
    T_TACH, T_LEN, T_HUT, T_DAY, T_NEM, BAY, T_VE, D_SK = 0.66, 1.05, 1.05, 2.05, 2.25, 0.2, 2.75, 3.4
    U_GIU0, U_GIU1, U_VE = 0.62, 1.36, 1.36
    TOP = np.array(info.get("top") or [64.0, 1000.0])    # khung sticker của game: 2,72 chiều cao trên chân (≈ 1570): cầu to + lửa phải nằm dưới đó
    CO_TO = 2.2

    def u_sk(t):
        if t < 0.62:
            return t
        if t < T_VE:
            return U_GIU0 + (U_GIU1 - U_GIU0) * ((t - 0.62) / (T_VE - 0.62))
        return U_VE + (t - T_VE) * (CD["skill_03"][0] - U_VE) / (D_SK - T_VE)

    def cau_sk(t, c_tr):
        """(tâm, fly, cỡ, độ đậm) của cầu lửa trong chiêu cuối; c_tr = tâm đầu trượng ở khung này."""
        if t < T_TACH:
            return c_tr, (0, 0), 1.0, 1.0
        if t < T_NEM:
            q = em((t - T_TACH) / (T_LEN - T_TACH))
            p = c_tr + (TOP - c_tr) * q
            lon = em((t - T_HUT) / (T_DAY - T_HUT))
            co = 1.0 + (CO_TO - 1.0) * lon
            co *= 1.0 + 0.05 * lon * math.sin(2 * math.pi * 6.5 * t)                    # phập phồng lúc hút lửa
            p = p + np.array([0.0, 10.0 * lon * math.sin(2 * math.pi * 1.4 * t)])
            lui = em((t - T_DAY) / (T_NEM - T_DAY))                                      # lấy đà: lùi về sau, lên chút
            p = p + np.array([-70.0, 34.0]) * lui
            co *= 1.0 + 0.10 * lui
            return p, (0, 0), co, 1.0
        if t < T_VE + 0.1:
            # người dùng 2026-11-13: "bạn chỉ cần làm cầu lửa bay lên phình to, còn bay đi đâu do code làm" → đúng mốc ban_cau cầu lửa của
            # rig biến mất tại chỗ (giữ nguyên chỗ, cỡ cuối để code hiệu ứng sinh cầu lửa bay từ xương `mieng`), KHÔNG nướng đường bay
            return TOP + np.array([-70.0, 34.0]), (0, 0), CO_TO * 1.1, 0.0
        # sau khi nổ: cầu lửa mới nhen dần trong đầu trượng
        nh = em((t - (T_VE + 0.12)) / 0.42)
        return c_tr, (0, 0), max(0.02, nh), 1.0 if nh > 0.001 else 0.0

    def skill(t, P):
        u = u_sk(t)
        xg, tr = ho(P, "skill_03", u)
        lech_truong(P, "skill", "skill_03", t, u_sk, D_SK, xg)
        hut = bump(t, T_HUT, T_HUT + 0.3, T_DAY, T_NEM)
        nem = bump(t, T_NEM - 0.04, T_NEM + 0.08, T_NEM + 0.35, T_VE)
        lay_da = bump(t, T_DAY, T_NEM - 0.02, T_NEM, T_NEM + 0.06)
        # thân: ngửa nhìn lên quả cầu lúc hút, run; lấy đà ngả sau; ném thì chúi tới
        P.rot("bone6", 9.0 * hut + 6.0 * lay_da - 12.0 * nem)
        P.rot("bone4", 2.0 * hut * math.sin(2 * math.pi * 9 * t) * (0.4 + 0.8 * u_(t, T_HUT, T_DAY)) + 5.0 * lay_da - 9.0 * nem)
        P.move("bone", -14.0 * lay_da + 30.0 * nem, 10.0 * hut + 8.0 * lay_da - 16.0 * nem)
        W = sk.the_gioi(P)
        # hai tay: lúc hút nâng dần lên và dang rộng; lấy đà giơ cao ra sau; ném thì vung tới trước - xuống
        for b, ben in (("bone10", 1.0), ("bone87", -1.0)):
            d = np.array([ben * 26.0, 150.0]) * hut * (0.55 + 0.45 * u_(t, T_HUT, T_DAY))
            d += np.array([-60.0 + ben * 20.0, 120.0]) * lay_da
            d += np.array([230.0 - ben * 90.0, 40.0 + ben * 30.0]) * nem
            if b == "bone87" and P.alpha.get("shouzhangL_03", 0) < 0.5:
                continue
            dich_tg(sk, P, b, d, W)
        c_tr = cho_cau(sk, info, P, xg)
        p, fly, co, a = cau_sk(t, c_tr)
        roi = T_TACH <= t < T_VE + 0.1
        dat_cau(info, P, p, fly=fly, tren=True if roi else tr, co=co, hien=a)
        lon = em((t - T_HUT) / (T_DAY - T_HUT)) if t < T_NEM else 0.0
        lua_co(P, k_dai=(1.0 + 0.45 * hut) * (1.0 - 0.5 * lon))          # cầu càng to lưỡi lửa càng ngắn so với cầu (khỏi vọt khỏi khung)
        P.scale("tim", 1.0 + 0.2 * hut)
    out.append(Clip("skill", D_SK, boc(sk, info, skill),
                    ev=[(0.17, "tha_truong", ""), (T_TACH, "tach_cau", ""), (T_HUT, "hut", ""), (T_NEM, "ban_cau", ""),
                        (T_NEM + BAY, "trung", ""), (T_VE + 0.12, "nhen", "")], trung=T_NEM + BAY))

    # ---- APPEAR: bay từ ngoài - trên bên trái vào (dáng lướt của run_01, áo tóc kéo ngược), hãm lại quá đà chút rồi về thế
    T_TOI, D_AP = 0.62, 1.3
    BD = np.array([-0.95 * cao, 0.40 * cao])

    def appear(t, P):
        w = 1.0 - em((t - 0.42) / 0.5)
        d = pha(mau("idle_01", 0.0), mau("run_01", t * 1.1, True), w)
        dat(P, d)
        xg, tr = hien_theo_ho(P, "idle_01", 0.0)
        q = min(1.0, t / T_TOI)
        e = 1.0 - (1.0 - q) ** 2.4
        x = BD[0] * (1.0 - e)
        y = BD[1] * (1.0 - e) - 0.16 * cao * math.sin(math.pi * q) * (1.0 - q * 0.5)
        if t > T_TOI:
            s = t - T_TOI
            x += 36.0 * math.exp(-s / 0.16) * math.sin(math.pi * min(1.0, s / 0.22))
            y += 14.0 * math.exp(-s / 0.2) * math.sin(2 * math.pi * s / 0.5)
        P.move("move", x, y)
        P.rot("bone2", -9.0 * (1.0 - e) + 5.0 * bump(t, T_TOI - 0.05, T_TOI + 0.08, T_TOI + 0.15, T_TOI + 0.5))
        cau_o_truong(P, xg, tr)
        a_ = min(1.0, t / 0.09)
        if a_ < 1.0:
            for sl in sk.slots:
                P.alpha[sl["name"]] = a_ * P.alpha.get(sl["name"], sl["alpha"])
    out.append(Clip("appear", D_AP, boc(sk, info, appear)))

    # ---- DIE: die_01 của họ + cầu lửa tắt dần (lửa lụi, cầu thành than), khói lịm, mờ dần
    D_DIE = CD["die_01"][0] + 0.45

    def die(t, P):
        u = min(t, CD["die_01"][0])
        xg, tr = ho(P, "die_01", u)
        lech_truong(P, "die", "die_01", t, lambda x: min(x, CD["die_01"][0]), D_DIE, xg)
        if info.get("die_nang"):                           # dạng khác (thân đã hạ thấp, đầu to): dáng nằm của họ chìm dưới đất → nâng dần lúc rơi
            dich_tg(sk, P, "bone2", (0.0, float(info["die_nang"]) * em((t - 0.35) / 0.4)))
        cau_o_truong(P, xg, tr)
        lui = em((t - 0.25) / 0.6)
        lua_co(P, k_dai=max(0.03, 1.0 - lui), k_rong=max(0.03, 1.0 - 0.8 * lui))
        P.scale("tim", max(0.02, 1.0 - em((t - 0.45) / 0.45)))
        if t > 0.8:
            P.att["cau"] = P.att["cau_t"] = "cau_tat"
            P.alpha["tim"] = P.alpha["tim_t"] = 0.0
            for k in range(N_LUA):
                P.alpha[f"lua_{k}"] = P.alpha[f"lua_{k}_t"] = 0.0
        if "lua_ao" in sk.si:                              # lửa dưới áo cũng lụi dần lúc nằm xuống
            P.alpha["lua_ao"] = P.alpha.get("lua_ao", 1.0) * (1.0 - em((t - 0.75) / 0.5))
        kh = 1.0 - em((t - 0.9) / 0.4)
        for i in range(N_KHOI):
            for hau in ("", "_t"):
                P.alpha[f"khoi_{i}{hau}"] = P.alpha.get(f"khoi_{i}{hau}", 1.0) * kh
        fa = 1.0 - em((t - (D_DIE - 0.3)) / 0.3)
        if fa < 1.0:
            for sl in sk.slots:
                P.alpha[sl["name"]] = fa * P.alpha.get(sl["name"], sl["alpha"])
    out.append(Clip("die", D_DIE, die, ev=[(0.8, "tat", ""), (0.75, "nga", "")]))

    # ---- WIN / LOSE (2026-12-04, thang_thua/DAC_TA.md). Thân lơ lửng (váy lửa thay chân), hai bàn tay khói rời thân. Trượng + bốn ngón
    # cầm cùng bám xương tay bone45 nên mọi xoay / dời trượng đi qua bone45 (ngón và trượng luôn thẳng hàng như idle); cầu lửa đặt lại
    # vào đầu trượng mỗi khung (lửa luôn bốc lên trời). Chuyển động phụ (áo, khăn, tóc, ngón) = idle của họ dồn nhịp cho vừa clip.
    DI = CD["idle_01"][0]
    AN_ID = tuple(TAY2) + tuple(f"bone{i}" for i in range(87, 102))     # bàn tay ẩn suốt idle (tay thứ 2 ở far, tay vuốt trái): bỏ khoá thừa
    H45 = sk.W0["bone45"][:2, 2].copy()
    DAY = day_truong(sk)

    def day_tg(P, W=None):
        W = W if W is not None else sk.the_gioi(P)
        return (W["bone56"] @ np.array([DAY[0], DAY[1], 1.0]))[:2]
    DAY0 = day_tg(None, sk.W0)
    Y_DAT = min(float(DAY0[1]), 0.0) - 3.0           # đáy trượng chạm đất (dạng 2 vốn sát đất, dạng 1 lơ lửng cao hơn đất)

    def cam_truong(P, diem, w=1.0):
        """dời tay trượng (bone45) theo thế giới cho đáy trượng tới `diem` (w: 0 = để nguyên, 1 = cắm đúng chỗ)."""
        if w <= 0:
            return
        W = sk.the_gioi(P)
        dich_tg(sk, P, "bone45", (np.asarray(diem, float) - day_tg(P, W)) * w, W)

    def ngon_vuot(P, cuon):
        """mười đốt vuốt của tay vuốt: cuon > 0 nắm lại, < 0 xoè ra (độ ở đốt gốc; đốt ngọn gấp thêm)."""
        for i, b in enumerate(NGON_L):
            P.rot(b, cuon * (1.0 if i % 2 == 0 else 1.25))

    AO_TRAI = ("bone26", "bone27", "bone28", "bone29", "bone30")      # đuôi áo / khăn trái (chĩa trái - xuống)
    AO_PHAI = ("bone31", "bone36", "bone41", "bone49")               # đuôi áo phải
    AO_GIUA_T = ("bone32", "bone33", "bone34", "bone35")             # vạt giữa trái (lửa váy)
    AO_GIUA_P = ("bone37", "bone38", "bone39", "bone40")             # vạt giữa phải (lửa váy)

    def ao_bay(P, t, bung, tre=0.05):
        """vạt áo, lửa váy bung ra hai bên (bung > 0) / cụp vào (< 0), ngọn trễ và lớn dần."""
        for chuoi, dau_ in ((AO_TRAI, -1.0), (AO_PHAI, 1.0), (AO_GIUA_T, -0.6), (AO_GIUA_P, 0.6)):
            for j, b in enumerate(chuoi):
                v = bung(t - tre * j) if callable(bung) else bung
                P.rot(b, dau_ * v * (0.55 + 0.3 * j))

    TOC = ((("bone61", "bone62", "bone63", "bone64", "bone65"), 1.0), (("bone66", "bone67", "bone68", "bone69"), 1.0),
           (("bone57", "bone58", "bone59", "bone60"), -1.0), (("bone70", "bone71"), -1.0))

    def toc_ru(P, k):
        """tóc khói (dạng 2) / hai búi tóc (dạng 1), khăn vai rũ xuống (k > 0) hay bốc lên (k < 0)."""
        for chuoi, s_ in TOC:
            for j, b in enumerate(chuoi):
                P.rot(b, s_ * k * (9.0 if j == 0 else 5.0))
        if "toc_tren_x" in sk.bi:
            P.rot("toc_tren_x", 10.0 * k)
            P.rot("toc_phai_x", -12.0 * k)
        for b in ("bone50", "bone51", "bone52"):
            P.rot(b, 4.0 * k)
        for b in ("bone53", "bone54", "bone55"):
            P.rot(b, -4.0 * k)

    def lua_vay(P, k):
        """lửa dưới váy dài / ngắn: kéo dài các đốt cuối của hai vạt giữa (dọc xương)."""
        if abs(k - 1) < 1e-4:
            return
        for b in ("bone34", "bone35", "bone39", "bone40"):
            P.scale(b, k, 1.0 + (k - 1) * 0.8)

    # WIN 2,4 s: nén lấy đà → bật bay lên, trượng XOAY một vòng quanh bàn tay, tay vuốt hất lên → giơ trượng thẳng lên trời, cầu lửa và
    # lửa váy BÙNG to (gam) → nhấc lấy đà rồi chống trượng xuống đất (cham_dat, thân dội) → chống trượng, ngả người ngẩng mặt kiêu, tay
    # vuốt đưa lên cằm rồi phẩy ra → về idle khung 0. Trượng xoay +360° nên clip không lặp kiểu "loop" của bộ nướng (khép vòng sẽ nội suy
    # 360 → 0): đầu clip hoà về khung 0 idle (KhopDau), cuối clip do xuat khớp về idle (khop_idle, góc cùng vòng). Game vẫn phát lặp.
    D_WIN, T_GAM, T_CHAM, T_LAY = 2.4, 0.86, 1.4, 1.28        # T_CHAM, T_LAY: đúng khung 30 / giây
    K_THAN_Y = [(0.0, 0.0), (0.26, -22.0, "p"), (0.50, 30.0), (0.62, 44.0), (0.86, 36.0), (1.18, 40.0, "p"), (T_LAY, 48.0), (T_CHAM, -12.0),
                (1.52, -17.0, "p"), (1.78, 13.0), (2.02, 14.0, "p"), (2.40, 0.0)]
    K_THAN_X = [(0.0, 0.0), (0.26, 6.0, "p"), (0.62, -8.0), (1.18, -6.0, "p"), (T_LAY, -10.0), (T_CHAM, 8.0), (1.80, -14.0, "p"), (2.40, 0.0)]
    K_NGUC = [(0.0, 0.0), (0.26, -5.0, "p"), (0.55, 6.0), (0.86, 8.0), (1.18, 7.0, "p"), (T_LAY, 9.0), (T_CHAM, -6.0), (1.55, -4.0),
              (1.82, 10.0), (2.02, 9.0, "p"), (2.40, 0.0)]
    K_DAU = [(0.0, 0.0), (0.26, -7.0, "p"), (0.55, 4.0), (0.86, 12.0), (1.18, 10.0, "p"), (T_LAY, 12.0), (T_CHAM, -8.0), (1.55, -5.0),
             (1.84, 17.0), (1.92, 13.0), (2.02, 15.0, "p"), (2.40, 0.0)]
    # tay trượng: dời thế giới so với idle (trước lúc cắm) + xoay (độ); cắm trượng từ 1,30 (tăng tốc tới lúc chạm, rồi giữ đáy cố định)
    K_TAY_T = [(0.0, (0.0, 0.0)), (0.26, (16.0, -30.0), "p"), (0.55, (-60.0, 160.0)), (0.82, (-40.0, 222.0)), (0.92, (-36.0, 232.0)),
               (1.18, (-40.0, 228.0), "p"), (T_LAY, (-44.0, 262.0), "p"), (2.40, (-44.0, 262.0))]
    K_TAY_R = [(0.0, 0.0), (0.26, 8.0, "p"), (0.55, 175.0), (0.82, 340.0), (0.92, 333.0), (1.18, 337.0, "p"), (T_LAY, 341.0),
               (T_CHAM, 360.0), (1.66, 355.0), (2.02, 355.0, "p"), (2.40, 360.0)]
    K_VUOT = [(0.0, (0.0, 0.0)), (0.26, (-45.0, -40.0), "p"), (0.56, (62.0, 140.0)), (T_GAM, (56.0, 152.0)), (1.18, (54.0, 148.0), "p"),
              (T_CHAM, (12.0, 8.0)), (1.64, (-100.0, -45.0), "p"), (1.80, (-92.0, -40.0)), (1.88, (36.0, 34.0)), (2.02, (40.0, 30.0), "p"),
              (2.40, (0.0, 0.0))]
    if NON:     # dạng 1: tay vuốt sát cái mũ trùm to (dạng 2 vươn ra cạnh bờm tóc khói thì ở dạng 1 thành bay lạc khỏi người)
        K_VUOT = [(0.0, (0.0, 0.0)), (0.26, (-30.0, -20.0), "p"), (0.56, (24.0, 215.0)), (T_GAM, (20.0, 232.0)), (1.18, (18.0, 226.0), "p"),
                  (T_CHAM, (6.0, 10.0)), (1.64, (-82.0, 34.0), "p"), (1.80, (-76.0, 38.0)), (1.88, (26.0, 62.0)), (2.02, (28.0, 58.0), "p"),
                  (2.40, (0.0, 0.0))]
    K_VUOT_R = [(0.0, 0.0), (0.26, 12.0, "p"), (0.56, -16.0), (1.18, -14.0, "p"), (T_CHAM, 0.0), (1.64, 18.0, "p"), (1.80, 22.0),
                (1.88, -28.0), (2.02, -26.0, "p"), (2.40, 0.0)]
    K_CUON = [(0.0, 0.0), (0.26, 14.0, "p"), (0.56, -12.0), (1.18, -10.0, "p"), (T_CHAM, 4.0), (1.64, 10.0, "p"), (1.80, 12.0),
              (1.90, -16.0), (2.02, -14.0, "p"), (2.40, 0.0)]
    # lửa: cầu (cỡ cả nhóm cầu lửa), lưỡi lửa (dài), lửa váy (dài)
    K_CAU = [(0.0, 1.0), (0.26, 0.86, "p"), (0.62, 1.05), (T_GAM - 0.04, 1.12), (T_GAM + 0.06, 1.32), (1.18, 1.25, "p"), (T_CHAM, 1.16),
             (1.60, 1.12, "p"), (2.40, 1.0)]
    K_LUA = [(0.0, 1.0), (0.26, 0.72, "p"), (0.62, 1.1), (T_GAM - 0.04, 1.2), (T_GAM + 0.07, 1.6), (1.18, 1.45, "p"), (T_CHAM, 1.36),
             (1.60, 1.3, "p"), (2.40, 1.0)]
    K_VAY = [(0.0, 1.0), (0.26, 0.88, "p"), (0.62, 1.0), (T_GAM - 0.04, 1.04), (T_GAM + 0.08, 1.16), (1.18, 1.12, "p"), (T_CHAM, 1.08),
             (1.60, 1.06, "p"), (2.40, 1.0)]

    def win(t, P):
        dat(P, mau("idle_01", DI * t / D_WIN, lap=True, tru=AN_ID))
        xg, tr = hien_theo_ho(P, "idle_01", 0.0)
        P.move("bone", float(kf(t, K_THAN_X)), float(kf(t, K_THAN_Y)))
        g = bump(t, T_GAM, T_GAM + 0.06, 1.12, 1.2)                              # gồng run lúc giơ trượng
        P.rot("bone4", float(kf(t, K_NGUC)) + 1.2 * g * math.sin(2 * math.pi * 11 * t))
        P.rot("bone6", float(kf(t, K_DAU)))
        dong = bump(t, T_CHAM - 0.01, T_CHAM + 0.02, T_CHAM + 0.06, T_CHAM + 0.28)   # thân / áo dội lúc trượng chạm đất
        P.scale("bone25", 1.0 + 0.05 * dong, 1.0 - 0.07 * dong)
        # vạt áo bung khi xoay trượng, cụp lúc nén, rung lúc dội
        ao_bay(P, t, lambda x: 9.0 * bump(x, 0.30, 0.62, 0.95, 1.35) - 5.0 * bump(x, 0.0, 0.24, 0.30, 0.45)
               + 6.0 * bump(x, T_CHAM, T_CHAM + 0.05, T_CHAM + 0.1, T_CHAM + 0.4))
        toc_ru(P, -0.9 * bump(t - 0.06, 0.30, 0.62, 0.95, 1.35) + 0.5 * bump(t, 0.0, 0.24, 0.30, 0.45) + 0.6 * dong)
        # tay vuốt
        dich_tg(sk, P, "bone10", kf(t, K_VUOT))
        P.rot("bone10", float(kf(t, K_VUOT_R)))
        ngon_vuot(P, float(kf(t, K_CUON)) + 3.0 * g * math.sin(2 * math.pi * 9 * t))
        # tay trượng: xoay + dời, rồi cắm đáy trượng xuống đất (tăng tốc tới lúc chạm), giữ đáy cố định tới lúc nhấc lên về idle
        P.rot("bone45", float(kf(t, K_TAY_R)))
        dich_tg(sk, P, "bone45", kf(t, K_TAY_T))
        if t > T_LAY:
            vao = min(1.0, (t - T_LAY) / (T_CHAM - T_LAY)) ** 2
            ra = em((t - 2.02) / 0.38)
            dich = np.array([DAY0[0] + 4.0, Y_DAT])
            if ra > 0:                                       # nhấc trượng: đáy trượng trượt êm về đúng chỗ của idle (tay về 0 theo thân)
                dich = dich * (1.0 - ra) + day_tg(Pose_ve_idle(P)) * ra
            cam_truong(P, dich, vao)
        cau_o_truong(P, xg, tr, co=float(kf(t, K_CAU)))
        lua_co(P, k_dai=float(kf(t, K_LUA)))
        lua_vay(P, float(kf(t, K_VAY)))
        P.scale("tim", 1.0 + 0.6 * (float(kf(t, K_CAU)) - 1.0))

    def Pose_ve_idle(P):
        """bản sao P, tay trượng bỏ hết dời / xoay riêng của clip (chỉ còn theo thân): chỗ tay trượng về lúc nhấc trượng."""
        Q = P.copy()
        g = Q.t.get("bone45")
        if g is not None:
            g[0] = g[1] = 0.0
            g[2] = 360.0 * round(g[2] / 360.0)
        return Q

    def idle0():
        if "idle0" not in _KR:
            _KR["idle0"] = hoat.nuong(sk, [c for c in out if c.ten == "idle"][0])[0]
        return _KR["idle0"]
    out.append(Clip("win", D_WIN, win, ev=[(T_GAM, "gam", "cầu lửa + lửa váy bùng to"), (T_CHAM, "cham_dat", "đáy trượng chống xuống đất")]))

    # LOSE 2,8 s, lặp, cả vòng ở dáng xìu: thân sụt thấp, gù, cúi đầu, tóc khói / vạt áo rũ, tay vuốt buông thõng, trượng chống đất xiêu
    # ra ngoài (tay chỉ còn hờ), cầu lửa co nhỏ lụi, lửa váy ngắn lại. Thở dài (hít lên 0,45 → 1,0, xẹp sâu tới 1,6, lửa phụt tắt bớt),
    # rồi tay vuốt phủi tro trên áo hai cái (1,9 → 2,5), lửa lụp bụp.
    D_LOSE = 2.8
    K_THO = [(0.0, 0.0), (0.45, 0.0, "p"), (1.0, 1.0), (1.62, -1.0), (2.15, 0.0, "p"), (D_LOSE, 0.0)]
    K_PHUI = [(0.0, (0.0, 0.0)), (1.82, (0.0, 0.0), "p"), (2.08, (-168.0, 52.0), "p"), (2.20, (-178.0, -20.0)), (2.30, (-166.0, 46.0)),
              (2.42, (-176.0, -24.0)), (2.55, (-150.0, 10.0)), (2.80, (0.0, 0.0))]
    K_PHUI_R = [(0.0, 0.0), (1.82, 0.0, "p"), (2.08, 34.0, "p"), (2.20, 46.0), (2.30, 34.0), (2.42, 46.0), (2.55, 30.0), (2.80, 0.0)]
    LUN = -30.0 if NON else -44.0                  # thân sụt (dạng 1 váy lửa ngắn, sát đất hơn)

    def lose(t, P):
        d = mau("idle_01", DI * t / D_LOSE, lap=True, tru=AN_ID)
        dat(P, {k: ZERO5 + (v - ZERO5) * 0.5 for k, v in d.items()})        # idle của họ nửa biên độ: còn sống mà không hăng
        xg, tr = hien_theo_ho(P, "idle_01", 0.0)
        th = float(kf(t, K_THO))
        hit, xep = max(th, 0.0), max(-th, 0.0)
        phui = bump(t, 1.82, 2.08, 2.5, 2.78)
        rung = 1.5 * math.sin(2 * math.pi * t / D_LOSE * 2)                  # lửng lơ chậm
        P.move("bone", -10.0, LUN + 18.0 * hit - 20.0 * xep + rung)
        P.rot("bone4", -10.0 + 5.0 * hit - 4.0 * xep - 2.0 * phui)
        P.rot("bone6", -17.0 + 8.0 * hit - 7.0 * xep - 5.0 * phui)
        toc_ru(P, 1.6 - 0.8 * hit + 0.5 * xep)
        P.scale("bone25", 1.0 + 0.03 * xep, 1.0 - 0.04 * xep + 0.02 * hit)
        ao_bay(P, t, lambda x: -4.0 - 2.0 * max(-float(kf(x, K_THO)), 0.0), tre=0.08)
        # tay vuốt buông thõng; phủi tro: đưa vào trước áo, quệt xuống hai cái
        if NON:
            # dạng 1 thấp: tay vuốt treo cao hơn, khói cổ tay cuộn ra sau (không thõng xuống dưới đất)
            dich_tg(sk, P, "bone10", np.array([-20.0, -34.0 + 8.0 * hit]) + kf(t, K_PHUI) * np.array([1.0, 0.6]))
            for i, b in enumerate(("bone21", "bone22", "bone23")):
                P.rot(b, (10.0 + 4.0 * i) * (1.0 + 0.8 * phui))
        else:
            dich_tg(sk, P, "bone10", np.array([-44.0, -168.0 + 10.0 * hit]) + kf(t, K_PHUI))
        P.rot("bone10", -26.0 + float(kf(t, K_PHUI_R)) + (36.0 * phui if NON else 0.0))
        ngon_vuot(P, 9.0 - 14.0 * phui)
        # trượng: chống đất, xiêu ra ngoài; thân lên xuống thì tay hờ trượt theo (trượng nghiêng quanh đáy)
        P.rot("bone45", 11.0 - 3.0 * hit + 2.0 * xep)
        dich_tg(sk, P, "bone45", (22.0, -30.0))
        cam_truong(P, (DAY0[0] + 34.0, Y_DAT))
        sp = 0.06 * math.sin(2 * math.pi * 4.0 * t) * bump(t, 0.1, 0.25, 0.45, 0.65) \
            + 0.07 * math.sin(2 * math.pi * 4.0 * t) * bump(t, 1.45, 1.6, 1.85, 2.05)    # lửa lụp bụp
        cau_o_truong(P, xg, tr, co=0.8 + 0.06 * hit - 0.06 * xep)
        lua_co(P, k_dai=max(0.2, 0.46 + 0.22 * hit - 0.18 * xep + sp), k_rong=0.78)
        lua_vay(P, 0.8 + 0.05 * hit - 0.06 * xep)
        P.scale("tim", 0.62 + 0.1 * hit - 0.1 * xep)
    out.append(Clip("lose", D_LOSE, lose, loop=True))

    for c in out:
        if c.ten in ("idle", "hit", "attack", "cast", "skill", "appear", "win", "lose"):
            c.mem = [LuaNga(info)] + [LoXo(n, k=(170, 120, 85), damp=0.5, maxang=16.0) for n in lua.values()]
        if c.ten in ("win", "lose"):          # lò xo lưỡi lửa cứng hơn: trượng xoay nhanh, lửa co giãn mạnh (lò xo mềm lật dấu, giật)
            c.mem = [LuaNga(info)] + [LoXo(n, k=(420, 320, 240), damp=0.75, maxang=10.0) for n in lua.values()]
        if c.ten == "win":
            c.mem.append(KhopDau(idle0, 0.25))
    return out


def main(a):
    sk, info = dung()
    clips = lam_clip(sk, info)
    if a and a[0] == "kiem":
        for c in clips:
            fr = hoat.nuong(sk, c)
            xau = {}
            for p, q in zip(fr, fr[1:]):
                for bn in set(p.t) | set(q.t):
                    d = abs(q.t.get(bn, [0, 0, 0, 1, 1])[2] - p.t.get(bn, [0, 0, 0, 1, 1])[2])
                    xau[bn] = max(xau.get(bn, 0), d)
            lon = sorted(((v, k) for k, v in xau.items() if v > 40), reverse=True)[:6]
            print(f"{c.ten:7s} bước xoay lớn nhất mỗi khung: " + (", ".join(f"{k} {v:.0f}°" for v, k in lon) or "không xương nào quá 40°"))
        return
    if a and a[0] == "so":           # khung 0 idle (không khói) đặt cạnh concept đã duyệt, cùng khung nhìn → rig/so_concept.png + IoU hình bóng
        tg, ti = DA.tg_concept()
        x0, y1 = tg(0, 0)
        x1, y0 = tg(DA.W, DA.H)
        c = [x for x in clips if x.ten == "idle"][0]
        P = hoat.nuong(sk, c)[0]
        for i in range(N_KHOI):
            P.alpha[f"khoi_{i}"] = P.alpha[f"khoi_{i}_t"] = 0.0
        im = soi.Ve(sk).ve(P, (x0, y0, x1, y1), 1.0 / ti, bg=(255, 255, 255), ss=2).convert("RGB").resize((DA.W, DA.H), Image.LANCZOS)
        cc = Image.open(DA.CONCEPT).convert("RGB").resize((DA.W, DA.H), Image.LANCZOS)
        ma, mb = np.asarray(im).min(2) < 225, np.asarray(cc).min(2) < 225
        vis = np.full((DA.H, DA.W, 3), 255, np.uint8)
        vis[ma & mb] = (170, 170, 170)
        vis[mb & ~ma] = (230, 60, 60)
        vis[ma & ~mb] = (60, 190, 60)
        out = Image.new("RGB", (DA.W * 3, DA.H), (255, 255, 255))
        out.paste(cc, (0, 0))
        out.paste(im, (DA.W, 0))
        out.paste(Image.fromarray(vis), (DA.W * 2, 0))
        os.makedirs(RA, exist_ok=True)
        pth = os.path.join(RA, "so_concept.png")
        out.save(pth)
        print(pth, f"IoU hình bóng {float((ma & mb).sum()) / max(1, (ma | mb).sum()):.3f} (đỏ: concept có mà rig thiếu; xanh: rig thừa)")
        return
    if a and a[0] == "soi":
        c = [x for x in clips if x.ten == a[1]][0]
        fr = hoat.nuong(sk, c)
        au = hoat.nuong(sk, [x for x in clips if x.ten == "aura"][0])
        if c.ten != "aura":
            fr = hoat.phu_aura(fr, au, sk)
        ts = [float(x) for x in a[2].split(",")]
        ve = soi.Ve(sk)
        Ps = [fr[min(len(fr) - 1, int(round(t * 30)))] for t in ts]
        Bx = soi._union([ve.bao(P) for P in Ps], 0.04)
        sc = float(a[3]) if len(a) > 3 else 0.5
        ims = [ve.ve(P, Bx, sc, bg=(150, 150, 150), ss=2).convert("RGB") for P in Ps]
        cot = min(len(ims), 6)
        hang_ = (len(ims) + cot - 1) // cot
        out = Image.new("RGB", (ims[0].width * cot, ims[0].height * hang_), (150, 150, 150))
        for i, im in enumerate(ims):
            out.paste(im, ((i % cot) * im.width, (i // cot) * im.height))
        os.makedirs(RA, exist_ok=True)
        pth = os.path.join(RA, f"soi_{a[1]}.png")
        out.save(pth)
        print(pth, out.size)
        return
    # chiều cao KHAI cho game: con bè ngang (trượng bên trái, tay vuốt bên phải: khung 0 idle rộng ~1,33 lần chiều cao tới đỉnh mũ) nên trong trận
    # (2026-11-14, tour Viêm Sư ở sao cuối) thân tràn mép phải màn hình. Khai chiều cao ≥ bề ngang / 1,16 như rùa golem lửa: game co tướng theo
    # chiều cao khai. Các clip vẫn tính theo info["cao"] (đỉnh mũ trùm).
    bx = soi.Ve(sk).bao(hoat.nuong(sk, [x for x in clips if x.ten == "idle"][0])[0])
    cao_khai = max(info["cao"], (bx[2] - bx[0]) / 1.16)
    print(f"chiều cao khai cho game {cao_khai:.0f} (đỉnh mũ {info['cao']:.0f}, bề ngang idle {bx[2] - bx[0]:.0f})")
    xuat.xuat_het(sk, clips, RA, TEN, "Pháp sư lửa dạng 1, Viêm Đồng (phap_lua_non)" if NON else "Pháp sư lửa (phap_lua_1)", dang=1,
                  so_dang=2 if NON else 1, dung_yen=("attack", "cast", "skill"), lao=(),
                  far=("attack",), cao=cao_khai, ma_goc=None, tol={"rotate": 0.05, "translate": 0.12, "scale": 0.001},
                  khop_idle=0.2, impact={"attack": (0.05, 0.25, 0.07), "skill": (0.22, 1.0, 0.18, "#ffb04066")})
    if not NON:
        # chân dung dạng 2 (2026-11-14): bản của xuat_het bỏ mọi slot mà clip aura đụng tới nên mất cầu lửa, lưỡi lửa, lửa dưới áo. Vẽ lại ở
        # khung 0 idle, chỉ bỏ khói (dạng 1 có phap_lua_non.py chan_dung)
        P0 = hoat.nuong(sk, [c for c in clips if c.ten == "idle"][0])[0]
        for k_ in list(P0.alpha):
            if k_.startswith("khoi_"):
                P0.alpha[k_] = 0.0
        soi.chan_dung(soi.Ve(sk), P0, os.path.join(RA, "chan_dung.png"))


if __name__ == "__main__":
    main(sys.argv[1:])

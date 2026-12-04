# -*- coding: utf-8 -*-
"""Sọ Thạch dạng 1 (so_thach_1; tướng khởi đầu mới đảo Thổ, suất ải 1, id game `thach_nhan`): hình của mình chạy trên ĐÚNG rig con gốc
Sword x Staff `monster_3353` (bám con gốc theo khung part, cách của hoa_ho_rig.py). Ghi chú: inbox/so_thach_ghichu.md.
- XƯƠNG: đủ 36 xương của họ (đúng cha – con, biến đổi riêng ở dáng gốc; bỏ ràng buộc IK / transform: mẫu `l` đã áp sẵn), thêm `move`
  (cha mọi thứ) và `mieng` (mũi sừng tinh thể lớn jiao_01: chỗ nhả chiêu mana).
- MẢNH: mỗi slot của họ một ảnh lắp vào NGUYÊN lưới của họ (đỉnh, tam giác, uv, trọng số); ảnh = inbox/so_thach_1/manh/part/<vùng>.png
  (so_thach_manh.py, lấy ngược từ concept). `bu` (miếng vá chân sau lúc chạy) và `jiao_07` (bóng mờ sừng của skill_02) bật theo mẫu.
- CHUYỂN ĐỘNG: mẫu khung của họ (scan/sample.json, 30 khung/giây) → lệch so với dáng gốc; clip của mình:
    idle = idle_01, walk = run_01, hit = hit_01, die = die_01 + mờ dần;
    attack = skill_01 (lùi lấy đà, húc mai tới), nén nhịp hồi;
    cast   = skill_02 (thu người, đâm sừng tới, sừng loé bóng mờ): nhả ở cú đâm, đứng yên;
    skill  = floating_01 làm cú NHẢY DẬP: nhún (trộn từ idle), bật cao, giữ đỉnh, dập xuống đất (trúng), nảy, về; mắt giữ mở (mẫu gốc
             nhắm mắt lúc bay = bị hất tung);
    appear = nửa sau floating_01: rơi từ trên xuống, dập đất, nảy, đứng.
Xương, lưới và chuyển động gốc là của nhà phát hành game tham khảo; hình là của mình. Dùng nội bộ, không đăng công khai.

    py -3 -I ArtGen/Spine/quai/khoa.py nang -- py -3 -I ArtGen/Spine/so_thach_rig.py          → inbox/so_thach_1/rig/
    py -3 -I ArtGen/Spine/so_thach_rig.py soi <clip> <giây,giây,...|n=12|t0:t1:n> [tỉ lệ]       → rig/soi_<clip>.png
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "mo_xe"))
from quai import anh, luoi, trongso, khung, hoat, xuat, soi  # noqa: E402
from quai.hoat import Clip  # noqa: E402
import tho5  # noqa: E402

tho5.CON["so_thach"] = ("monster_3353", 1, 1)
G = tho5.dat("so_thach")
TEN_RIG = "so_thach_1"
D_PX = float(os.environ.get("SO_DPX", "1.6"))          # pixel atlas cho mỗi đơn vị rig (con cao ~370 đơn vị → ~600 px)
MANH = os.path.join(G.BASE, "manh", "part")
TI = os.path.join(G.BASE, "manh", "ti_le.json")
BO_SLOT = ("shadow",)
AN = ("bu", "jiao_07")                                  # ẩn ở dáng gốc, bật theo mẫu
MAT = "yanjing_01"
FPS = 30.0
TAN = 0.45
IMPACT = {"attack": (0.07, 0.4, 0.1), "cast": (0.10, 0.6, 0.14), "skill": (0.16, 0.9, 0.18)}   # không chớp màn: lớp be phủ che cụm tinh thể của FX (2026-11-30)


def nap_goc():
    scan = G.scan()
    D = json.load(open(os.path.join(scan, "att_goc.json"), encoding="utf-8"))
    I = json.load(open(os.path.join(scan, "info.json"), encoding="utf-8"))
    return D, I, scan


def _goc(M):
    return math.degrees(math.atan2(M[1, 0], M[0, 0]))


def att_luoi(a, imgs):
    """chuẩn hoá attachment cho gan_nguyen: region của họ → lưới 4 đỉnh (BL, UL, UR, BR) đúng uv trong khung vùng."""
    if "uv" in a:
        return a
    uv, T = G.luoi(a)
    im = imgs[a["region"]]
    return dict(a, uv=(uv / np.array([im.width, im.height], float)).ravel().tolist(), tris=T.ravel().tolist(), hull=4)


def anh_part(r, ti):
    v = ti["vung"][r]
    g = Image.open(os.path.join(MANH, r + ".png")).convert("RGBA")
    w0, h0 = v["goc"]
    k = D_PX / v["a_tl"]
    g = g.convert("RGBa").resize((max(2, round(w0 * k)), max(2, round(h0 * k))), Image.LANCZOS).convert("RGBA")
    return anh.loang_mau(g)


def gan_nguyen(sk, slot, anh_ten, att, ten, Wc):
    im = sk.images[anh_ten]
    L = luoi.Luoi(np.array(att["uv"], float).reshape(-1, 2) * np.array([im.width, im.height]), np.array(att["tris"]).reshape(-1, 3),
                  att["hull"], att["hull"], im.width, im.height, ten=slot)
    V = np.array(att["xy"], float).reshape(-1, 2)
    sk.luoi_gan(slot, anh_ten, L, trongso.cung(L.n, "move"), the_gioi=V)
    if att.get("w"):
        rows = []
        for p, ws in zip(V, att["w"]):
            row = [(ten[k], *[float(v) for v in (np.linalg.inv(Wc[ten[k]]) @ np.array([p[0], p[1], 1.0]))[:2]], float(w)) for k, w in ws if w > 0.002]
            tot = sum(r[3] for r in row) or 1.0
            rows.append([(n, x, y, w / tot) for n, x, y, w in row])
    else:
        b = ten[att["bone"]] if isinstance(att["bone"], int) else att["bone"]
        rows = [[(b, *[float(v) for v in (np.linalg.inv(Wc[b]) @ np.array([p[0], p[1], 1.0]))[:2]], 1.0)] for p in V]
    sk.atts[slot][anh_ten]["verts"] = rows
    return L


def dung():
    D, I, scan = nap_goc()
    ti = json.load(open(TI, encoding="utf-8"))
    _, imgs, _ = G.nap("att_goc.json")
    IB = I["bones"]
    ten = [b["name"] for b in IB]
    assert ten == [b["name"] for b in D["bones"]]
    sk = khung.Sk(TEN_RIG)
    sk.xuong("root")
    sk.xuong("move", "root")
    Wc = {b["name"]: np.array([[b["a"], b["b"], b["x"]], [b["c"], b["d"], b["y"]], [0.0, 0.0, 1.0]]) for b in D["bones"]}
    goc0 = {}
    for b in IB:
        if b["name"] == "root":
            continue
        cha = ten[b["parent"]]
        g = [b["x"], b["y"], b["rot"], b["sx"], b["sy"]]
        if b["inherit"]:
            g[2] = _goc(Wc[b["name"]]) - _goc(Wc[cha])
        goc0[b["name"]] = g
        if b["name"] == MAT:
            # MẮT bám MAI (tougu_01) thay vì st_03: mai nhấc / ngẩng thì hốc mắt, mày và mắt đi cùng nhau, vẻ mặt dữ giữ nguyên mọi khung
            Lm = np.linalg.inv(Wc["tougu_01"]) @ Wc[MAT]
            sxm = math.hypot(Lm[0, 0], Lm[1, 0])
            sym = np.linalg.det(Lm[:2, :2]) / sxm
            sk.xuong(MAT, "tougu_01", float(Lm[0, 2]), float(Lm[1, 2]), goc=_goc(Lm), dai=b["len"], sx=sxm, sy=sym)
            continue
        sk.xuong(b["name"], "move" if cha == "root" else cha, g[0], g[1], goc=g[2], dai=b["len"], sx=g[3], sy=g[4])
    by = {a["slot"]: a for a in D["atts"]}
    slots = [s["name"] for s in I["slots"] if s["name"] not in BO_SLOT and s["name"] in by and by[s["name"]].get("region")]
    tong = [0, 0]
    for s in slots:
        a = att_luoi(by[s], imgs)
        r = a["region"]
        sk.slot(s, "move", r, an=(s in AN))
        if r not in sk.images:
            sk.anh(r, anh_part(r, ti))
        L = gan_nguyen(sk, s, r, a, ten, Wc)
        tong[0] += L.n
        tong[1] += len(L.tris)

    # mày riêng (so_thach_manh.py: mày / thành hốc kem trong lỗ mai): lưới 4 đỉnh bám st_03 (cha của mắt), vẽ ngay dưới mai
    mm = ti.get("may_mat")
    if mm:
        D0 = json.load(open(os.path.join(scan, "att_idle0.json"), encoding="utf-8"))
        a0 = [x for x in D0["atts"] if x.get("xy")]
        xs = np.concatenate([np.array(x["xy"][0::2]) for x in a0])
        ys = np.concatenate([np.array(x["xy"][1::2]) for x in a0])
        x0_, x1_, y0_, y1_ = xs.min(), xs.max(), ys.min(), ys.max()
        sc = min((1536 - 300) / (x1_ - x0_), (1024 - 220) / (y1_ - y0_))
        ox = (1536 - (x1_ - x0_) * sc) / 2 - x0_ * sc
        oy = (1024 - (y1_ - y0_) * sc) / 2 + y1_ * sc
        xm = mm.get("xuong", "tougu_01")
        b0 = {b["name"]: b for b in D0["bones"]}[xm]
        W0 = np.array([[b0["a"], b0["b"], b0["x"]], [b0["c"], b0["d"], b0["y"]], [0, 0, 1.0]])
        X0, Y0, X1, Y1 = mm["hop"]
        goc_px = [(X0, Y1), (X0, Y0), (X1, Y0), (X1, Y1)]                  # BL, UL, UR, BR
        V = []
        for X, Y in goc_px:
            pw = np.array([(X - ox) / sc, -(Y - oy) / sc, 1.0])               # thế giới khung 0 idle
            V.append((Wc[xm] @ np.linalg.solve(W0, pw))[:2])               # → dáng gốc theo xương mày
        g = Image.open(os.path.join(MANH, "may_mat.png")).convert("RGBA")
        k = D_PX / sc
        g = anh.loang_mau(g.convert("RGBa").resize((max(2, round(g.width * k)), max(2, round(g.height * k))), Image.LANCZOS).convert("RGBA"))
        sk.slot("may_mat", "move", "may_mat", truoc=mm.get("truoc", "tougu_01"))
        sk.anh("may_mat", g)
        w, h = g.width, g.height
        # lưới 5 × 5 đỉnh; trọng số mỗi đỉnh = nội suy trọng số lưới MAI tại chỗ đó (mày biến dạng y như mép lỗ mai, không hở khe)
        L = luoi.luoi_o(w, h, 5, 5, ten="may_mat")
        BL, UL, UR, BR = [np.array(v) for v in V]
        Vg = []
        for px, py in L.pts:
            u, v = px / w, py / h
            Vg.append((1 - v) * ((1 - u) * UL + u * UR) + v * ((1 - u) * BL + u * BR))
        am = by["tougu_01"]
        MV = np.array(am["xy"], float).reshape(-1, 2)
        MT = np.array(am["tris"]).reshape(-1, 3)
        ts = []
        for q in Vg:
            best = None
            for tri in MT:
                A, B, Cc = MV[tri]
                M2 = np.array([B - A, Cc - A]).T
                if abs(np.linalg.det(M2)) < 1e-9:
                    continue
                l1, l2 = np.linalg.solve(M2, q - A)
                bc = np.array([1 - l1 - l2, l1, l2])
                xau = -bc.min()
                if best is None or xau < best[0]:
                    best = (xau, tri, bc)
            _, tri, bc = best
            bc = np.clip(bc, 0, None)
            bc /= bc.sum()
            d = {}
            for vi, bw in zip(tri, bc):
                for kb, ww in am["w"][vi]:
                    d[ten[kb]] = d.get(ten[kb], 0.0) + bw * ww
            tot = sum(d.values())
            ts.append({k2: v2 / tot for k2, v2 in d.items() if v2 / tot > 0.01})
        sk.luoi_gan("may_mat", "may_mat", L, ts, the_gioi=np.array(Vg))
    # gai lưng: góc thế giới trục gốc → ngọn (dáng gốc) để dựng / xoè
    gai = {}
    for sl in ("jiao_03", "jiao_04", "jiao_05", "jiao_06"):
        a = by[sl]
        b = a["bone"] if isinstance(a["bone"], str) else ten[a["bone"]]
        V = np.array(a["xy"], float).reshape(-1, 2)
        o = Wc[b][:2, 2]
        tip = V[np.argmax(np.linalg.norm(V - o, axis=1))]
        cha = ten[IB[ten.index(b)]["parent"]]
        dau = 1.0 if np.linalg.det(Wc[cha][:2, :2]) > 0 else -1.0
        gai[b] = (math.degrees(math.atan2(tip[1] - o[1], tip[0] - o[0])), dau)

    def xuong_nang(slot):
        nang = {}
        for ws in by[slot].get("w") or []:
            for k, w in ws:
                nang[ten[k]] = nang.get(ten[k], 0.0) + w
        return max(nang, key=nang.get) if nang else (ten[by[slot]["bone"]] if isinstance(by[slot]["bone"], int) else by[slot]["bone"])

    # mieng = mũi sừng lớn (đỉnh xa nhất phía trước của jiao_01)
    Vj = np.array(by["jiao_01"]["xy"], float).reshape(-1, 2)
    mui = Vj[np.argmax(Vj[:, 0] + 0.3 * Vj[:, 1])]
    xg = xuong_nang("jiao_01")
    lp = np.linalg.solve(Wc[xg], np.array([mui[0], mui[1], 1.0]))
    sk.xuong("mieng", xg, float(lp[0]), float(lp[1]), goc=-_goc(Wc[xg]))
    dat_y = min(np.array(by[s]["xy"], float).reshape(-1, 2)[:, 1].min() for s in slots if "jiao_0" not in s and s != "bu" and "jiao" in s)
    for e, m in (("trung", "khung trúng"), ("huc", "attack: mai húc tới"), ("tu", "cast: thu người"), ("dam", "cast: đâm sừng (nhả)"),
                 ("thu", "skill: thu mình lấy đà"), ("phinh", "skill: phình, gai dựng, rung lách cách"), ("bat", "skill: rời đất"),
                 ("dinh", "skill: đỉnh nhảy, gai xoè, mai ngẩng"), ("dap", "skill: dập xuống đất"), ("nay", "skill: nảy"),
                 ("loe", "skill: gai lưng loé phình"), ("dap_dat", "appear: rơi chạm đất"), ("sup", "die: sụp xuống"),
                 ("rung_gai", "die: tinh thể lún vào thân")):
        sk.su_kien(e, m)
    info = dict(scan=scan, IB=IB, ten=ten, goc0=goc0, slots=[s["name"] for s in I["slots"]], dat_y=dat_y, gai=gai,
                lech_mat=math.radians(_goc(Wc["tougu_01"]) - _goc(Wc["st_03"])))
    print(f"{len(sk.bones)} xương, {len(sk.slots)} slot, {tong[0]} đỉnh, {tong[1]} tam giác (lưới của họ); mặt đất y = {dat_y:.1f}; "
          f"miệng (mũi sừng) trên {xg}; D_PX {D_PX}")
    return sk, info


# ---------------------------------------------------------------- chuyển động
def chuyen_dong(sk, info):
    S = json.load(open(os.path.join(info["scan"], "sample.json"), encoding="utf-8"))
    IB, ten, goc0 = info["IB"], info["ten"], info["goc0"]
    ids = [i for i, n in enumerate(ten) if n in sk.bi and n != "root"]
    si = {n: i for i, n in enumerate(info["slots"])}
    out = {}
    ref = None
    for clip in ["idle_01"] + [c for c in S if c != "idle_01"]:
        fr = S[clip]["frames"]
        L = np.array([F["l"] for F in fr], float)
        Wm = np.array([F["m"] for F in fr], float)
        res = {}
        for i in ids:
            g = goc0[ten[i]]
            rot = L[:, i, 2]
            if IB[i]["inherit"]:
                p = IB[i]["parent"]
                rot = np.degrees(np.arctan2(Wm[:, i, 2], Wm[:, i, 0]) - np.arctan2(Wm[:, p, 2], Wm[:, p, 0]))
            A = np.stack([rot - g[2], L[:, i, 0] - g[0], L[:, i, 1] - g[1], L[:, i, 3] / (g[3] or 1.0), L[:, i, 4] / (g[4] or 1.0)], 1)
            A[:, 0] = np.degrees(np.unwrap(np.radians(A[:, 0])))
            moc = ref[ten[i]][0, 0] if ref is not None and ten[i] in ref else 0.0
            A[:, 0] -= 360.0 * round((A[0, 0] - moc) / 360.0)
            res[ten[i]] = A
        if ref is None:
            ref = res
        vis = {s: np.array([(F["a"][si[s]] if F["n"][si[s]] else 0.0) for F in fr], float) for s in AN}
        out[clip] = (float(S[clip]["dur"]), res, vis)
    return out


def ease(u, k="io"):
    u = min(1.0, max(0.0, u))
    if k == "io":
        return u * u * (3 - 2 * u)
    if k == "out":
        return 1 - (1 - u) ** 2
    if k == "in":
        return u * u
    return u


def tmap(t, moc):
    """ánh xạ giờ từng đoạn: moc = [(t, tau[, kiểu])...]; kiểu áp cho đoạn KẾT THÚC ở mốc đó."""
    if t <= moc[0][0]:
        return moc[0][1]
    for a, b in zip(moc, moc[1:]):
        if t <= b[0]:
            u = (t - a[0]) / max(1e-9, b[0] - a[0])
            return a[1] + (b[1] - a[1]) * ease(u, b[2] if len(b) > 2 else "lin")
    return moc[-1][1]


# giờ của mình → giờ clip nguồn
M_ATTACK = [(0.0, 0.0), (0.50, 0.567, "lin"), (0.58, 0.667, "lin"), (0.76, 0.867, "lin"), (1.20, 1.5, "io")]
T_HUC = 0.58
A_XA = 0.5                                         # attack: move lao tới 0,5 × chiều cao lúc húc (game khai lunge: kéo đỉnh lao tới 72 % quãng)
MOV_A = [(0.0, 0.0), (0.45, -0.05, "io"), (T_HUC, A_XA, "in"), (T_HUC + 0.16, A_XA, "lin"), (1.16, 0.0, "io")]
T_DAM = 0.93                                       # cast: skill_02 khung 28 (sừng đâm tới hết)
# skill: nhảy dập
T_PHINH, T_ROI, T_DINH0, T_DINH1, T_DAP = 0.20, 0.50, 0.86, 0.98, 1.10
T_NAY1, T_NAY2 = 1.32, 1.62                        # chạm đất lại sau nảy 1 (tự thêm) và nảy 2 (cú nảy của floating_01)
D_SKILL = 2.0
M_SKILL = [(T_ROI, 0.0), (T_DINH0, 0.40, "out"), (T_DINH1, 0.50, "lin"), (T_DAP, 0.667, "in"), (T_NAY2, 1.37, "lin"), (1.85, 1.5, "io")]
D_DIE = 1.45
APP0 = 0.50                                        # appear: bắt đầu từ giây này của floating_01 (đỉnh bay)
T_DAT_APP = 0.667 - APP0


def tron(A, B, w):
    """trộn hai tư thế (lệch xương, độ đậm) theo w (0 = A, 1 = B)."""
    P = khung.Pose()
    I0 = [0.0, 0.0, 0.0, 1.0, 1.0]
    for b in set(A.t) | set(B.t):
        a, c = A.t.get(b, I0), B.t.get(b, I0)
        P.t[b] = [a[q] + (c[q] - a[q]) * w for q in range(5)]
    for s in set(A.alpha) | set(B.alpha):
        P.alpha[s] = A.alpha.get(s, 0.0) + (B.alpha.get(s, 0.0) - A.alpha.get(s, 0.0)) * w
    return P


def lam_clip(sk, info, cao=370.0):
    CD = chuyen_dong(sk, info)
    LM = info["lech_mat"]

    def dat(P, goc, tau, lap=False, mat_mo=False):
        dur, R, vis = CD[goc]
        n = len(next(iter(vis.values())))
        tq = tau % dur if lap else min(max(tau, 0.0), dur)
        x = tq * FPS
        i0 = min(int(x), n - 1)
        i1 = min(i0 + 1, n - 1)
        w = x - i0
        for b, A in R.items():
            if mat_mo and b == MAT:
                continue
            v = A[i0] * (1 - w) + A[i1] * w
            if abs(v[0]) > 1e-4:
                P.rot(b, float(v[0]))
            if abs(v[1]) > 1e-4 or abs(v[2]) > 1e-4:
                if b == MAT:                                          # dời của mẫu tính trong hệ st_03 → đổi sang hệ mai
                    c_, s_ = math.cos(-LM), math.sin(-LM)
                    v = v.copy()
                    v[1], v[2] = c_ * v[1] - s_ * v[2], s_ * v[1] + c_ * v[2]
                P.move(b, float(v[1]), float(v[2]))
            if abs(v[3] - 1) > 1e-5 or abs(v[4] - 1) > 1e-5:
                P.scale(b, float(v[3]), float(v[4]))
        k = i0 if w < 0.5 else i1
        for s, a in vis.items():
            P.alpha[s] = float(a[k])

    def dat_moi(goc, tau, **kw):
        P = khung.Pose()
        dat(P, goc, tau, **kw)
        return P

    def gan(P, Q):
        P.t.clear()
        P.t.update(Q.t)
        P.alpha.update(Q.alpha)

    def dam(P, a):
        if a < 0.999:
            for sl in sk.slots:
                P.alpha[sl["name"]] = a * P.alpha.get(sl["name"], sl["alpha"])

    def rung(t, t0, t1, bien):
        if t0 <= t <= t1:
            k = int((t - t0) * FPS) // 2
            return bien * (1 if k % 2 == 0 else -1) * min(1.0, (t1 - t) / 0.12)
        return 0.0

    def f_idle(t, P):
        dat(P, "idle_01", t, True)

    def f_walk(t, P):
        dat(P, "run_01", t, True)

    def f_hit(t, P):
        dat(P, "hit_01", t)

    GAI = info["gai"]
    TB = float(np.mean([g for g, _ in GAI.values()]))
    NGOC = ("jiao_06", "jiao_05", "jiao_04", "jiao_03", "jiao_02", "jiao_01")

    def gai_dung(P, k):
        """k > 0: gai lưng dựng về phía thẳng đứng (0,4 × lệch); k < 0: xoè ra (0,35 × lệch so với góc trung bình)."""
        for b, (g, dau) in GAI.items():
            if k >= 0:
                d = ((90.0 - g + 180.0) % 360.0) - 180.0
                P.rot(b, dau * 0.4 * d * k)
            else:
                P.rot(b, dau * 0.35 * (g - TB) * (-k))

    def gai_co(P, k):
        for b in GAI:
            P.scale(b, k, k)

    def lach_cach(P, t, bien):
        """rung lách cách: mỗi gai giật ±bien độ, đổi chiều mỗi 2 khung, lệch pha từng gai."""
        if bien <= 1e-3:
            return
        f = int(t * FPS) // 2
        for i, b in enumerate(GAI):
            P.rot(b, bien * (1 if (f + i) % 2 == 0 else -1))

    def f_die(t, P):
        # sụp như die_01, rồi tinh thể lún vào thân lần lượt (phình một nhịp rồi co mất), thân bẹp xuống đất; chỉ mờ nhanh 0,12 s cuối
        dat(P, "die_01", min(t, 1.0))
        for i, b in enumerate(NGOC):
            t0 = 0.58 + 0.06 * i
            if t > t0:
                u = (t - t0) / 0.22
                k = 1 + 0.15 * math.sin(math.pi * min(1.0, u / 0.3)) if u < 0.3 else max(0.0, 1 - ease((u - 0.3) / 0.7, "in"))
                P.scale(b, k, k)
        u = ease((t - 1.0) / 0.4, "in") if t > 1.0 else 0.0
        P.scale("move", 1 + 0.12 * u, 1 - 0.62 * u)
        dam(P, float(np.clip(1.0 - (t - (D_DIE - 0.12)) / 0.12, 0.0, 1.0)))

    def f_attack(t, P):
        dat(P, "skill_01", tmap(t, M_ATTACK), mat_mo=True)
        P.move("move", tmap(t, MOV_A) * cao, 0.0)                 # lùi nhẹ lấy đà rồi LAO tới (game kéo đỉnh lao tới đối thủ)
        k = math.exp(-((t - T_HUC - 0.02) / 0.05) ** 2)          # dộng cả con lúc mai húc trúng
        P.scale("move", 1 + 0.035 * k, 1 - 0.03 * k)

    def f_cast(t, P):
        dat(P, "skill_02", t, mat_mo=True)
        k = math.exp(-((t - T_DAM - 0.02) / 0.06) ** 2)
        P.scale("move", 1 + 0.03 * k, 1 - 0.025 * k)
        P.move("move", rung(t, T_DAM + 0.05, T_DAM + 0.45, 2.5), 0.0)

    def f_skill(t, P):
        g = lambda tc, w: math.exp(-((t - tc) / w) ** 2)
        if t < T_ROI:
            # LẤY ĐÀ: thu mình (bẹp, bè) → phình 1,16 + gai dựng + rung lách cách → duỗi bật; cuối đoạn trộn sang dáng bay floating khung 0
            Q = dat_moi("idle_01", 0.0)
            if t > T_ROI - 0.10:
                w = ease((t - (T_ROI - 0.10)) / 0.10)
                Q = tron(Q, dat_moi("floating_01", 0.0, mat_mo=True), w)
                Q.move("move", 0.0, -37.0 * w)                    # dáng bay khung 0 lơ lửng 37 đv: giữ chân trên đất tới lúc rời
            gan(P, Q)
            if t < T_PHINH:
                u = ease(t / T_PHINH)
                sx, sy = 1 + 0.10 * u, 1 - 0.14 * u
                dung = -0.0
            else:
                u = ease((t - T_PHINH) / (T_ROI - 0.06 - T_PHINH))
                v = ease((t - (T_ROI - 0.06)) / 0.06) if t > T_ROI - 0.06 else 0.0
                sx = (1.10 + 0.06 * u) + (0.92 - 1.16) * v
                sy = (0.86 + 0.30 * u) + (1.15 - 1.16) * v
                dung = u
                lach_cach(P, t, 4.0 * (1 - v))
                P.move("move", rung(t, T_PHINH, T_ROI - 0.06, 2.5), 0.0)
            gai_dung(P, dung)
            gai_co(P, 1 + 0.15 * dung)
            P.scale("move", sx, sy)
            return
        dat(P, "floating_01", tmap(t, M_SKILL), mat_mo=True)
        # bay cao hơn mẫu: cộng thêm 0,7 × chiều cao, giữ ở đỉnh, rơi nhanh (ease in) tới lúc dập
        if t < T_DAP:
            if t < T_DINH0:
                h = ease((t - T_ROI) / (T_DINH0 - T_ROI), "out")
            elif t < T_DINH1:
                h = 1.0
            else:
                h = 1 - ease((t - T_DINH1) / (T_DAP - T_DINH1), "in")
            P.move("move", 0.0, 0.7 * cao * h - 37.0 * (1 - ease((t - T_ROI) / 0.10, "out")))
            # duỗi dài lúc rời đất (nối liền dáng cuối lấy đà), gai dựng hạ dần; xoè gai + mai ngẩng ở đỉnh, chúi mai xuống lúc rơi
            e = math.exp(-((t - T_ROI) / 0.08) ** 2)
            P.scale("move", 1 - 0.08 * e, 1 + 0.15 * e)
            xoe = ease((t - (T_DINH0 - 0.12)) / 0.12) if t < T_DINH1 else 1 - ease((t - T_DINH1) / (T_DAP - T_DINH1))
            xoe = max(0.0, min(1.0, xoe))
            con = max(0.0, 1 - ease((t - T_ROI) / 0.24))
            if xoe > 0:
                gai_dung(P, -xoe)
            else:
                gai_dung(P, con)
            gai_co(P, 1 + 0.12 * xoe + 0.15 * con)
            P.rot("tougu_01", 12.0 * xoe - 10.0 * (ease((t - T_DINH1) / (T_DAP - T_DINH1), "in") if t > T_DINH1 else 0.0))
            return
        # DẬP: nén mạnh, mai húc đất, rung; NẢY 1 (tự thêm) rồi nảy 2 (của mẫu); gai loé phình một nhịp
        nay1 = (t - T_DAP) / (T_NAY1 - T_DAP)
        if 0 <= nay1 <= 1:
            P.move("move", 0.0, 0.16 * cao * math.sin(math.pi * nay1) * (1 - 0.25 * nay1))
        ep = g(T_DAP + 0.025, 0.045)
        ep1 = g(T_NAY1 + 0.02, 0.035)
        ep2 = g(T_NAY2 + 0.02, 0.035)
        P.scale("move", 1 + 0.24 * ep + 0.07 * ep1 + 0.05 * ep2, 1 - 0.30 * ep - 0.08 * ep1 - 0.06 * ep2)
        P.rot("tougu_01", -10.0 * g(T_DAP + 0.02, 0.07))
        P.move("move", rung(t, T_DAP, T_DAP + 0.40, 5.0), 0.0)
        loe = g(T_DAP + 0.13, 0.06)
        gai_co(P, 1 + 0.28 * loe)
        gai_dung(P, 0.5 * loe)

    def f_appear(t, P):
        dat(P, "floating_01", APP0 + t, mat_mo=True)
        u = ease(t / T_DAT_APP, "in")
        P.move("move", 0.0, 0.9 * cao * (1 - u))                 # rơi từ cao xuống
        dam(P, min(1.0, t * FPS / 2.0))
        k = math.exp(-((t - T_DAT_APP - 0.03) / 0.06) ** 2)
        P.scale("move", 1 + 0.07 * k, 1 - 0.07 * k)

    # ---------------------------------------------------------------- WIN / LOSE (2026-12-04, hộp kết quả trận + sân: WinLoseMotion.cs)
    # Dựng thẳng bằng xương trên dáng idle khung 0 (không mẫu nào của họ hợp): thân / đầu / gai xoay riêng, bàn chân giữ chỗ bằng IK hai
    # đoạn (chân con gốc là IK đã nướng: xương bàn chân là con của `bone`, đùi + cẳng con của thân). Không có hàm há được (zui_01 chỉ kéo
    # giãn cằm, không lộ lòng miệng) nên dạng 1 KHÔNG gầm; mừng bằng nảy bật, hất mai khoe sừng, dậm chân.
    P0 = dat_moi("idle_01", 0.0)
    W0 = sk.the_gioi(P0)
    CHAN = (("qianjiao_l_01", "qianjiao_l_02", "qianjiao_l_03"), ("qianjiao_r_01", "qianjiao_r_02", "qianjiao_r_03"),
            ("houjiao_l_01", "houjiao_l_02", "houjiao_l_03"), ("st_07", "st_08", "st_09"))

    def _ngon(W, cang):
        L = sk.bones[sk.bi[cang]]["length"] or 10.0
        return (W[cang] @ np.array([L, 0.0, 1.0]))[:2]

    BAM, UON = {}, {}
    for dui, cang, ban in CHAN:
        BAM[ban] = np.linalg.solve(W0[ban], np.array([*_ngon(W0, cang), 1.0]))[:2]       # ngọn cẳng theo hệ xương bàn chân
        A_, B_, C_ = W0[dui][:2, 2], W0[cang][:2, 2], _ngon(W0, cang)
        UON[dui] = 1.0 if (C_ - A_)[0] * (B_ - A_)[1] - (C_ - A_)[1] * (B_ - A_)[0] >= 0 else -1.0

    def bam_chan(P):
        """gọi CUỐI: đùi + cẳng mỗi chân xoay cho ngọn cẳng chạm lại chỗ của nó trên xương bàn chân (bàn chân đứng yên / nhấc theo khoá)."""
        for dui, cang, ban in CHAN:
            W = sk.the_gioi(P)
            dich = (W[ban] @ np.array([BAM[ban][0], BAM[ban][1], 1.0]))[:2]
            hoat.ik_hai_doan(sk, P, dui, cang, dich, uon=UON[dui])

    def dich_tg(P, b, dx, dy):
        """dời xương b một đoạn tính theo THẾ GIỚI (dáng idle 0)."""
        M = W0[sk.bones[sk.bi[b]]["parent"]][:2, :2]
        lp = np.linalg.solve(M, np.array([dx, dy], float))
        P.move(b, float(lp[0]), float(lp[1]))

    def gai_ru(P, k):
        """gai lưng ngả RA SAU, xa phương thẳng đứng (rũ); k < 0 thì dựng lên."""
        for b, (g, dau) in GAI.items():
            d = ((90.0 - g + 180.0) % 360.0) - 180.0
            P.rot(b, -dau * 0.3 * d * k)

    def cv(t, keys):
        return hoat.cv(t, keys)

    def bay(t, t0, t1, h):
        if t0 < t < t1:
            u = (t - t0) / (t1 - t0)
            return h * 4.0 * u * (1.0 - u)
        return 0.0

    # WIN 2,4 s: nén → NẢY 1 (đáp 0,60) → nén sâu → NẢY 2 cao, hất mai khoe sừng lên trời, gai xoè (đỉnh 1,08) → ĐÁP nặng 1,30 → ưỡn ngực,
    # mai ngẩng, gai rung lách cách; DẬM chân trước gần 1,62 rồi chân trước xa 1,84 → về idle 0 lúc 2,4 (khung đầu = khung cuối = idle 0)
    D_WIN = 2.4
    W_C1, W_L1, W_C2, W_L2 = 0.24, 0.60, 0.86, 1.30
    W_D1, W_D2 = 1.62, 1.84
    K_SY = [(0, 1), (0.22, 0.86), (0.27, 1.12, "out"), (0.40, 1.0), (0.58, 1.0), (0.63, 0.83, "out"), (0.72, 0.9), (0.83, 0.84),
            (0.89, 1.15, "out"), (1.04, 1.0), (1.28, 1.0), (1.33, 0.78, "out"), (1.46, 1.05), (1.56, 1.0), (W_D1 - 0.01, 1.0),
            (W_D1 + 0.03, 0.95, "out"), (W_D1 + 0.12, 1.0), (W_D2 - 0.01, 1.0), (W_D2 + 0.03, 0.95, "out"), (W_D2 + 0.12, 1.0), (D_WIN, 1.0)]
    K_MAI = [(0, 0), (0.22, -8), (0.40, 10, "out"), (0.58, 2), (0.64, -6, "out"), (0.83, -10), (1.06, 16, "out"), (1.20, 13),
             (1.30, 2, "in"), (1.35, -8, "out"), (1.52, 9), (1.92, 8), (2.20, 0), (D_WIN, 0)]
    K_NGUC = [(0, 0), (1.35, 0), (1.52, 5), (1.95, 4), (2.30, 0), (D_WIN, 0)]          # ưỡn ngực (st_02) lúc khoe
    K_NGHIENG = [(0, 0), (0.24, 0), (0.42, 5, "out"), (0.60, 0, "in"), (0.86, 0), (1.08, 10, "out"), (1.30, 0, "in"), (D_WIN, 0)]
    K_XOE = [(0, 0), (0.30, 0), (0.42, 0.6, "out"), (0.58, 0), (0.92, 0), (1.06, 1.0, "out"), (1.22, 0.7), (1.30, 0, "in"), (D_WIN, 0)]
    K_LOE = [(0, 0), (1.30, 0), (1.36, 1.0, "out"), (1.55, 0.25), (1.95, 0.2), (2.25, 0), (D_WIN, 0)]   # gai phình sau cú đáp nặng
    K_RUNG = [(0, 0), (1.36, 0), (1.42, 1.0), (1.95, 0.8), (2.15, 0), (D_WIN, 0)]       # biên rung lách cách
    K_CG_Y = [(0, 0), (W_D1 - 0.16, 0), (W_D1 - 0.05, 0.08, "out"), (W_D1, 0, "in"), (W_D2 - 0.15, 0), (W_D2 - 0.05, 0.07, "out"),
              (W_D2, 0, "in"), (D_WIN, 0)]
    K_GAT = [(0, 0), (W_D1 - 0.01, 0), (W_D1 + 0.04, 1.0, "out"), (W_D1 + 0.16, 0), (W_D2 - 0.01, 0), (W_D2 + 0.04, 1.0, "out"),
             (W_D2 + 0.16, 0), (D_WIN, 0)]                                     # mai gật xuống theo mỗi cú dậm

    def f_win(t, P):
        dat(P, "idle_01", 0.0)
        y = bay(t, W_C1, W_L1, 0.20 * cao) + bay(t, W_C2, W_L2, 0.36 * cao)
        sy = cv(t, K_SY)
        P.scale("move", sy ** -0.6, sy)
        P.move("move", 0.0, y)
        P.rot("bone", cv(t, K_NGHIENG))                                   # chỉ khác 0 lúc trên không: cả con ngửa mũi lên
        mai = cv(t, K_MAI) - 6.0 * cv(t, K_GAT)
        P.rot("tougu_01", mai)
        P.rot("st_03", 0.35 * cv(t - 0.04, K_MAI))                       # đầu dẫn, cổ theo trễ
        P.rot("st_02", 0.2 * cv(t - 0.08, K_MAI) + cv(t, K_NGUC))
        for i, b in enumerate(("st_04", "st_05", "st_06")):              # đuôi trễ dần, ngược chiều mai
            P.rot(b, -0.25 * (i + 1) * cv(t - 0.06 * (i + 1), K_MAI))
        xoe = cv(t, K_XOE)
        if xoe > 1e-3:
            gai_dung(P, -xoe)
        loe = cv(t, K_LOE)
        gai_co(P, 1 + 0.06 * xoe + 0.16 * loe)
        if loe > 1e-3:
            gai_dung(P, 0.35 * loe)
        lach_cach(P, t, 3.0 * cv(t, K_RUNG))
        # chân: trên không co bàn chân lên một chút; dậm: nhấc chân trước gần rồi chân trước xa, nện xuống
        kh = (y / (0.36 * cao)) if y > 0 else 0.0
        for _, _, ban in CHAN:
            dich_tg(P, ban, 0.0, 0.05 * cao * kh)
        dg = cv(t, K_CG_Y)
        if dg > 1e-4:
            ban = "qianjiao_r_03" if t < (W_D1 + W_D2) / 2 else "qianjiao_l_03"
            dich_tg(P, ban, 0.04 * dg * cao, dg * cao)
            P.rot(ban, 120.0 * dg)
            P.rot("st_01", 45.0 * dg)                                     # dồn trọng tâm ra sau khi nhấc chân trước
        bam_chan(P)

    # LOSE 2,8 s: cả vòng ở dáng XÌU (mai cúi, cổ gục, thân lún, gai + đuôi rũ, mắt lim dim nhìn đất). Thở dài: hít lên (0,3 → 1,0, mai nhích
    # lên, ngực phồng, mắt hé) → xẹp sâu (1,15 → 1,75, nhắm mắt) → lún về dáng xìu; đá hòn sỏi bằng chân trước gần (2,05 → 2,6), mai cúi nhìn
    D_LOSE = 2.8
    K_THO = [(0, 0), (0.30, 0), (1.00, 1.0), (1.15, 1.0), (1.75, -0.5, "io"), (2.30, 0), (D_LOSE, 0)]
    K_MAT = [(0, 0.62), (0.40, 0.62), (1.00, 0.78), (1.18, 0.78), (1.30, 0.12, "in"), (1.80, 0.12), (1.97, 0.62, "out"), (D_LOSE, 0.62)]
    K_SOI_X = [(0, 0), (2.05, 0), (2.25, -0.035), (2.33, 0.06, "out"), (2.42, 0.055), (2.62, 0), (D_LOSE, 0)]
    K_SOI_Y = [(0, 0), (2.25, 0), (2.31, 0.03, "out"), (2.42, 0.012), (2.55, 0), (D_LOSE, 0)]
    K_NHIN = [(0, 0), (2.0, 0), (2.18, 1.0), (2.5, 1.0), (2.72, 0), (D_LOSE, 0)]

    def f_lose(t, P):
        dat(P, "idle_01", 0.0)
        b = cv(t, K_THO)
        bd = b if b > 0 else 0.15 * b                                    # thở ra: thân xẹp (scale) nhưng mai không cắm xuống đất
        nhin = cv(t, K_NHIN)
        lac = math.sin(2 * math.pi * t / D_LOSE)
        P.rot("tougu_01", -21.0 + 7.0 * bd - 4.0 * nhin + 1.2 * lac)
        P.rot("st_03", -8.0 + 3.0 * bd)
        P.rot("st_02", -7.0 + 3.0 * bd)
        P.rot("st_01", -3.0 + 2.0 * bd)
        dich_tg(P, "st_01", 0.0, (-0.020 + 0.010 * bd) * cao)
        P.scale("move", 1.04 - 0.025 * b, 0.955 + 0.05 * b)
        for i, x in enumerate(("st_04", "st_05", "st_06")):
            P.rot(x, (5.0 + i) - 3.0 * b + 1.5 * math.sin(2 * math.pi * t / D_LOSE - 0.5 * (i + 1)))
        gai_ru(P, 1.0 - 0.7 * b)
        dich_tg(P, MAT, -3.0, -9.0)
        P.scale(MAT, 1.0, cv(t, K_MAT))
        sx, sy_ = cv(t, K_SOI_X), cv(t, K_SOI_Y)
        if abs(sx) > 1e-5 or sy_ > 1e-5:
            dich_tg(P, "qianjiao_r_03", sx * cao, sy_ * cao)
            P.rot("qianjiao_r_03", 400.0 * sy_)
        bam_chan(P)

    clips = [
        Clip("appear", 1.5 - APP0, f_appear, ev=[(round(T_DAT_APP, 3), "dap_dat", "")]),
        Clip("idle", CD["idle_01"][0], f_idle, loop=True),
        Clip("walk", CD["run_01"][0], f_walk, loop=True),
        Clip("attack", M_ATTACK[-1][0], f_attack, ev=[(T_HUC, "huc", ""), (T_HUC, "trung", "")]),
        Clip("cast", CD["skill_02"][0], f_cast, ev=[(0.10, "tu", ""), (T_DAM, "dam", ""), (T_DAM, "trung", "")]),
        Clip("skill", D_SKILL, f_skill, ev=[(0.0, "thu", ""), (T_PHINH, "phinh", ""), (T_ROI, "bat", ""), (round((T_DINH0 + T_DINH1) / 2, 3), "dinh", ""),
                                            (T_DAP, "dap", ""), (T_DAP, "trung", ""), (round(T_DAP + 0.11, 3), "nay", "1"), (T_NAY1, "nay", "cham1"),
                                            (round(T_DAP + 0.13, 3), "loe", ""), (T_NAY2, "nay", "cham2")], trung=T_DAP),
        Clip("hit", CD["hit_01"][0], f_hit),
        Clip("die", D_DIE, f_die, ev=[(0.53, "sup", ""), (0.58, "rung_gai", "")]),
        Clip("win", D_WIN, f_win, loop=True, ev=[(W_L1, "cham_dat", "nay1"), (W_L2, "cham_dat", "nay2"), (W_D1, "cham_dat", "dam_gan"),
                                                 (W_D2, "cham_dat", "dam_xa")]),
        Clip("lose", D_LOSE, f_lose, loop=True, ev=[(1.15, "tho_dai", ""), (2.33, "da_soi", "")]),
    ]
    return clips


def main(a):
    sk, info = dung()
    ve0 = soi.Ve(sk)
    clips = lam_clip(sk, info)
    idle0 = hoat.nuong(sk, clips[1])[0]
    top = soi.chieu_cao(ve0, idle0)
    cao = top - info["dat_y"]
    clips = lam_clip(sk, info, cao)
    print(f"chiều cao dáng đứng {cao:.0f} (đỉnh y {top:.0f}, đất {info['dat_y']:.0f}); skill dài {D_SKILL:.2f} s, dập {T_DAP:.2f}")
    ra = os.environ.get("SO_RA") or os.path.join(G.BASE, "rig")
    if a and a[0] == "soi":
        c = [x for x in clips if x.ten == a[1]][0]
        fr = hoat.nuong(sk, c)
        if ":" in a[2]:
            t0, t1, n = a[2].split(":")
            ts = list(np.linspace(float(t0), float(t1), int(n)))
        elif a[2].startswith("n="):
            ts = list(np.linspace(0, c.dur, int(a[2][2:])))
        else:
            ts = [float(x) for x in a[2].split(",")]
        Ps = [fr[min(len(fr) - 1, int(round(t * 30)))] for t in ts]
        Bx = soi._union([ve0.bao(P) for P in Ps], 0.04)
        sc = float(a[3]) if len(a) > 3 else 0.6
        ims = [ve0.ve(P, Bx, sc, bg=(150, 150, 150), ss=2).convert("RGB") for P in Ps]
        from PIL import ImageDraw
        cot = min(len(ims), 6)
        hang = (len(ims) + cot - 1) // cot
        out = Image.new("RGB", (ims[0].width * cot, ims[0].height * hang), (150, 150, 150))
        for i, im in enumerate(ims):
            ImageDraw.Draw(im).text((6, 4), f"{ts[i]:.2f}", fill=(255, 255, 255))
            out.paste(im, ((i % cot) * im.width, (i // cot) * im.height))
        os.makedirs(ra, exist_ok=True)
        pth = os.path.join(ra, f"soi_{a[1]}.png")
        out.save(pth)
        print(pth, out.size)
        return
    frames = {c.ten: hoat.nuong(sk, c) for c in clips}
    xuat.xuat_het(sk, clips, ra, TEN_RIG, "Sọ Thạch (so_thach): tướng khởi đầu đảo Thổ — dạng 1", frames=frames, dang=1, so_dang=2,
                  dung_yen=("cast", "skill"), lao=("attack",), ma_goc=None, khop_idle=0.2, cao=top, noi_them={}, impact=IMPACT,
                  tol={"rotate": 0.08, "translate": 0.15, "scale": 0.0015}, dich_mb=0.6, tran_mb=1.0)


if __name__ == "__main__":
    main(sys.argv[1:])

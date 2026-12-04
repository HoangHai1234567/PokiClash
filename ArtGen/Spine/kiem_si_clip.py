# -*- coding: utf-8 -*-
"""Kiếm sĩ rừng (kiem_si): clip. Nền là chuyển động lấy mẫu của con gốc monster_3620 (thân, tay, kiếm, hai chân dùng lại), phần riêng viết
thêm: gió trên lá / tua / áo tơi / đuôi, trò riêng lúc đứng (bật chuôi kiếm), nhịp hai chân lúc chạy, cú lao của đòn và chiêu, ảo ảnh.

Người dùng 2026-11-12:
  attack  như skill_1 của họ: quật cả thanh kiếm còn trong vỏ (báng kiếm) vào đối thủ
  cast    như skill_2: cúi xuống GIỮ THẾ (trong lúc giữ lướt tới đối thủ), rút kiếm chém, tra kiếm
  skill   skill_4 + skill_4_1..4: rút hai kiếm → biến mất cực nhanh → ảo ảnh chém đối thủ từ nhiều góc → về chỗ cũ → tra kiếm;
          lúc tra kiếm "cạch" thì đối thủ bị chém liên tục từ các vết trước (sự kiện `vet`, việc của lớp VFX).
          2026-12-01 (người dùng: "đoạn chém liên tục phải nhanh hơn"): TÁM lượt nhanh dần (bốn ảnh, mỗi ảnh hai lượt, lượt hai lật ngang)
          thay bốn lượt cách 0,24 s; giờ chuôi chạm vỏ (khung trúng 2,64 s) và giờ biến mất / hiện lại giữ nguyên.
  idle, run, appear, die: tự làm
"""
import math
import os

import numpy as np
from PIL import Image

from quai import anh, hoat, khung, soi
from quai.khung import Dat, goc_mat
from quai.hoat import Clip
import kiem_si_rig as R

KG, S, IB, TENX, BO, B0, SLOT_HO = R.KG, R.S, R.IB, R.TENX, R.BO, R.B0, R.SLOT_HO
ZERO5 = (0.0, 0.0, 0.0, 1.0, 1.0)


def chuyen_dong():
    """{clip: (dài, {xương: mảng (số khung, 5) = lệch xoay độ, dời x, y (đơn vị rig mình), tỉ lệ x, y nhân})} so với dáng gốc của mình."""
    out = {}
    for clip, v in S.items():
        fr = v["frames"]
        res = {}
        for i, b in enumerate(IB):
            if b["name"] in BO:
                continue
            x0, y0, r0, sx0, sy0 = B0[i]
            Am = np.array([[F["l"][i][2] - r0, (F["l"][i][0] - x0) * KG, (F["l"][i][1] - y0) * KG, F["l"][i][3] / (sx0 or 1.0),
                            F["l"][i][4] / (sy0 or 1.0)] for F in fr])
            Am[:, 0] = np.degrees(np.unwrap(np.radians(Am[:, 0])))
            Am[:, 0] -= 360.0 * round(Am[0, 0] / 360.0)
            if np.abs(Am - np.array([0, 0, 0, 1, 1])).max() > 1e-4:
                res[b["name"]] = Am
        out[clip] = (float(v["dur"]), res)
    return out


def em(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def ra(x, k=2.2):
    x = min(1.0, max(0.0, x))
    return 1 - (1 - x) ** k


def vao(x, k=2.2):
    x = min(1.0, max(0.0, x))
    return x ** k


def moc(t, ks):
    """đường khoá: ks = [(t, v[, kiểu])]; kiểu của khoá áp cho đoạn KẾT THÚC ở khoá đó: em (mặc định), ra, vao, thang."""
    if t <= ks[0][0]:
        return float(ks[0][1])
    for a, b in zip(ks, ks[1:]):
        if t <= b[0]:
            u = (t - a[0]) / max(1e-9, b[0] - a[0])
            kieu = b[2] if len(b) > 2 else "em"
            u = {"em": em, "ra": ra, "vao": vao, "thang": lambda q: q}[kieu](u)
            return float(a[1] + (b[1] - a[1]) * u)
    return float(ks[-1][1])


def rung(t, t0, t1, hz=11.0):
    if t < t0 or t > t1:
        return 0.0
    return math.sin(2 * math.pi * hz * (t - t0)) * min(1.0, (t - t0) / 0.12) * min(1.0, (t1 - t) / 0.12)


def lam_clip(sk, info):
    CD = chuyen_dong()
    cao = info["cao"]
    kiem = info["kiem"]                                                   # [(slot của mình, slot của họ)]
    duoi, ao, vay = info["duoi"], info["ao"], info["vay"]
    mem = info["mem"]
    ds_than = list(info["thu_tu"])                                        # mọi slot thân (cả kiếm)
    CHAN = R.CHAN
    FRONT = (CHAN["t"],)
    la_mem = list(R.MEM)

    def nen(P, goc, tau, lap=False, w=1.0, bo=(), chi_lay=None):
        """dáng nền lấy từ clip của họ ở giây tau, trọng số w. bo: xương không lấy; chi_lay: chỉ lấy các xương này."""
        dur, Rr = CD[goc]
        x = (tau % dur if lap else min(max(tau, 0.0), dur)) * 30.0
        for b, arr in Rr.items():
            if b in bo or (chi_lay is not None and b not in chi_lay):
                continue
            n = len(arr)
            i0 = min(int(x), n - 1)
            i1 = min(i0 + 1, n - 1)
            f = x - i0
            v = arr[i0] * (1 - f) + arr[i1] * f
            if abs(v[0]) > 1e-4:
                P.rot(b, float(v[0]) * w)
            if abs(v[1]) > 1e-4 or abs(v[2]) > 1e-4:
                P.move(b, float(v[1]) * w, float(v[2]) * w)
            if abs(v[3] - 1) > 1e-5 or abs(v[4] - 1) > 1e-5:
                P.scale(b, 1 + (float(v[3]) - 1) * w, 1 + (float(v[4]) - 1) * w)

    def kiem_hien(P, goc=None, tau=0.0):
        """bật tắt các slot kiếm theo đúng mẫu khung của họ (goc None: trạng thái nghỉ: cả hai kiếm trong vỏ)."""
        if goc is None:
            F = None
        else:
            fr = S[goc]["frames"]
            F = fr[min(len(fr) - 1, max(0, int(round(tau * 30.0))))]
        for t, sl in kiem:
            i = SLOT_HO.index(sl)
            if F is None:
                P.alpha[t] = 1.0 if R.I["slots"][i]["att"] else 0.0
            else:
                P.alpha[t] = 1.0 if F["n"][i] else 0.0

    def chan(P):
        """bàn chân bám cứng xương đích của họ (đã nằm trong dáng nền); đùi là lưới giãn nên không phải giải gì thêm."""
        return

    def gio(P, t, manh=1.0, chu_ky=2.4):
        """gió: lá mào, tua, áo tơi, đuôi, váy đung đưa lệch pha (lò xo chạy sau làm trễ thêm)."""
        for k, tn in enumerate(la_mem):
            n = R.MEM[tn][1]
            bien = (6.0 if tn.startswith("tua") else 3.5) * manh
            ph = k * 1.7
            for q in range(n):
                P.rot(f"x_{tn}_{q}", bien * (0.6 + 0.5 * q) * math.sin(2 * math.pi * t / chu_ky + ph - 0.7 * q))
        for q, b in enumerate(duoi):                                      # đuôi: sóng chậm lan từ gốc ra ngọn
            P.rot(b, manh * (1.2 + 0.9 * q) * math.sin(2 * math.pi * t / (chu_ky * 1.25) - 0.75 * q))
        for q, b in enumerate(ao):
            P.rot(b, manh * (1.6 + 1.2 * q) * math.sin(2 * math.pi * t / chu_ky + 0.9 - 0.8 * q))
        for q, b in enumerate(vay):
            P.rot(b, manh * (1.5 + 1.5 * q) * math.sin(2 * math.pi * t / chu_ky + 2.1 - 0.8 * q))

    TREO = [(f"x_{tn}_0", 1.0) for tn in la_mem if tn.startswith("tua")]
    REF = {b: goc_mat(sk.W0[b]) for b, _ in TREO}

    def sau(P, giu=1.0):
        """sau khi đặt dáng: áo tơi lá và bốn tua TREO theo trọng lực: gốc của chúng giữ hướng thế giới của dáng gốc (cộng phần đung đưa
        gio() đã đặt), không quay cứng theo ngực / tấm vai (không thì lúc thân ngửa ra áo tơi lật ra trước bụng, tua chĩa ngang)."""
        if giu <= 0:
            return
        for b, k in TREO:
            lac = P.t[b][2] if b in P.t else 0.0
            if b in P.t:
                P.t[b][2] = 0.0
            cur = goc_mat(sk.the_gioi(P)[b])
            d = ((REF[b] - cur + 180.0) % 360.0) - 180.0
            P.rot(b, d * k * giu + lac)

    def mo_het(P, a, bo=()):
        for sl in ds_than:
            if sl not in bo:
                P.alpha[sl] = a * P.alpha.get(sl, 1.0)

    # trục kiếm dài trong hệ xương bone47 (vỏ): hướng rút = từ mũi vỏ về miệng vỏ
    q0, q1, _, _ = R.truc_kiem("W_daoA_1")
    v_tg = (q1 - q0) / np.hypot(*(q1 - q0))
    Wv = sk.W0["bone47"][:2, :2]
    v_loc = np.linalg.solve(Wv, v_tg)
    v_loc = v_loc / np.hypot(*v_loc)                                       # hướng rút trong hệ bone47 (cha của bone51)

    def he_kiem(P, d):
        """bật chuôi: lưỡi + chuôi kiếm dài trượt ra khỏi vỏ một đoạn d (đơn vị rig mình), tay xa (đang nắm chuôi) đi theo."""
        if abs(d) < 1e-3:
            return
        W = sk.the_gioi(P)
        co = W["bone20"][:2, 2].copy()
        huong = W["bone47"][:2, :2] @ v_loc
        huong = huong / np.hypot(*huong)
        P.move("bone51", float(v_loc[0] * d), float(v_loc[1] * d))
        hoat.ik_hai_doan(sk, P, "bone18", "bone19", co + huong * d,
                         ngon=tuple(float(v) for v in np.linalg.solve(sk.W0["bone19"], np.r_[sk.W0["bone20"][:2, 2], 1.0])[:2]))

    # ---------------------------------------------------------------- idle: thế thủ của họ + gió + trò riêng: bật chuôi kiếm "cạch"
    I_DUR = CD["idle_01"][0]

    def idle(t, P):
        nen(P, "idle_01", t, True)
        gio(P, t, 1.0, 2.0)
        # 2,2–3,3 s: liếc sang đối thủ, ngón cái bật chuôi (lưỡi ló ra), giữ, rồi ấn vào "cạch"; đuôi quất một nhịp
        g = moc(t, [(2.15, 0), (2.4, 1, "ra"), (3.0, 1), (3.12, 0, "vao")])
        P.rot("bone7", 5.0 * g)
        P.rot("bone6", 2.0 * g)
        P.rot("bone5", -1.5 * g)
        he_kiem(P, 0.085 * cao * g)
        q_ = moc(t, [(3.08, 0), (3.2, 1, "ra"), (3.5, 0)])
        for i_, b in enumerate(duoi):
            P.rot(b, (2.0 + 1.5 * i_) * q_)
        sau(P)
        kiem_hien(P)

    # ---------------------------------------------------------------- walk: run_01 của họ, hai chân so le nửa nhịp
    W_GOC = CD["run_01"][0]
    W_DUR = 0.60

    def walk(t, P):
        tau = t / W_DUR * W_GOC
        nen(P, "run_01", tau, True, bo=FRONT)
        nen(P, "run_01", tau - W_GOC * 7.0 / 20.0, True, chi_lay=FRONT)   # chân trước trễ thêm cho so le nửa nhịp với chân sau
        gio(P, t, 0.8, W_DUR)
        P.rot("bone5", -3.0)
        sau(P)
        kiem_hien(P)

    def hit(t, P):
        nen(P, "hit_01", t)
        sau(P)
        kiem_hien(P)

    # ---------------------------------------------------------------- attack: skill_1 của họ (quật cả kiếm còn trong vỏ) + lao tới
    A_MOC = [(0.0, 0.0), (0.40, 0.60, "thang"), (0.50, 0.72, "thang"), (0.74, 1.05, "thang"), (1.20, CD["skill_1"][0], "thang")]
    A_DUR = A_MOC[-1][0]
    A_TRUNG = 0.50
    A_XA = 0.55 * cao

    def attack(t, P):
        nen(P, "skill_1", moc(t, A_MOC))
        x = moc(t, [(0.0, 0), (0.30, -0.06 * cao), (A_TRUNG, A_XA, "vao"), (A_TRUNG + 0.24, A_XA), (A_DUR - 0.06, 0)])
        P.move("move", x, 0.0)
        gio(P, t, 0.6, 1.2)
        sau(P)
        kiem_hien(P, "skill_1", moc(t, A_MOC))

    # ---------------------------------------------------------------- cast: skill_2 của họ: cúi GIỮ THẾ (lướt tới), rút chém, bổ xuống, tra kiếm
    C_CUI, C_GIU, C_GOC_GIU = 0.30, 0.86, 0.63                            # cúi xong; hết giữ thế (giờ của mình); giờ hết giữ trong clip của họ
    C_MOC = [(0.0, 0.0), (C_CUI, 0.42, "thang"), (C_GIU, C_GOC_GIU, "thang"), (C_GIU + CD["skill_2"][0] - C_GOC_GIU, CD["skill_2"][0], "thang")]
    C_DUR = C_MOC[-1][0]
    C_TRUNG = C_GIU + (0.80 - C_GOC_GIU)                                   # nhát rút kiếm chém vọt lên
    C_CHEM2 = C_GIU + (1.53 - C_GOC_GIU)                                   # nhát bổ xuống
    C_XA = 0.62 * cao

    def cast(t, P):
        tau = moc(t, C_MOC)
        nen(P, "skill_2", tau)
        x = moc(t, [(C_CUI - 0.06, 0), (C_GIU, C_XA, "vao"), (C_CHEM2 + 0.22, C_XA), (C_DUR - 0.10, 0)])
        P.move("move", x, 0.0)
        r = rung(t, C_CUI, C_GIU, 14.0) * moc(t, [(C_CUI, 0.3), (C_GIU, 1.0, "thang")])     # gồng lúc giữ thế
        P.rot("bone5", 0.7 * r)
        P.rot("bone7", -0.9 * r)
        gio(P, t, 0.6 + 1.2 * moc(t, [(C_CUI, 0), (C_GIU, 1), (C_TRUNG + 0.1, 1.6), (C_DUR - 0.3, 0.3)]), 0.9)
        sau(P)
        if t >= C_DUR - 0.04:
            kiem_hien(P)
        else:
            kiem_hien(P, "skill_2", tau)

    # ---------------------------------------------------------------- skill: rút hai kiếm → biến mất → bốn ảo ảnh chém → về chỗ → tra kiếm
    K_RUT, K_BIEN, K_HIEN = 0.90, 1.04, 2.14                              # rút xong hai kiếm; biến mất hẳn; hiện lại
    G_RUT, G_HIEN = 1.06, 2.20                                            # giờ tương ứng trong skill_4 của họ
    K_MOC = [(0.0, 0.0), (K_RUT, G_RUT, "thang"), (K_BIEN, 1.30, "thang"), (K_HIEN - 0.001, 1.30, "thang"), (K_HIEN, G_HIEN, "thang"),
             (K_HIEN + CD["skill_4"][0] - G_HIEN, CD["skill_4"][0], "thang")]
    K_DUR = K_MOC[-1][0]
    K_DONG = K_HIEN + (2.70 - G_HIEN)                                      # "cạch": chuôi chạm miệng vỏ (thân họ nhún ở 2,70 s)
    # bốn ẢNH ảo ảnh (dáng chém của skill_4_1..4); dau / cuoi: đường lướt gốc của ảnh (cho hướng xương vet_<k>)
    AO = [dict(ten="a", goc="skill_4_1", khung=9, dau=(-1.25, 0.0), cuoi=(1.25, 0.0)),            # lướt ngang từ trái sang phải
          dict(ten="b", goc="skill_4_3", khung=14, dau=(-0.85, 1.05), cuoi=(0.85, -0.55)),        # chéo từ trên trái xuống
          dict(ten="c", goc="skill_4_2", khung=9, dau=(0.05, 1.35), cuoi=(0.05, -0.45)),          # bổ thẳng từ trên xuống
          dict(ten="d", goc="skill_4_4", khung=14, dau=(-0.95, -0.55), cuoi=(0.95, 1.05))]        # chéo từ dưới trái lên
    # TÁM LƯỢT CHÉM (người dùng 2026-12-01: "đoạn chém liên tục phải nhanh hơn, các nhát ảo ảnh chém dồn dập hơn"; bản trước: bốn lượt, t0 1,10 /
    # 1,34 / 1,58 / 1,80, mỗi lượt 0,26 s): mỗi ảnh lướt HAI lượt, lượt thứ hai LẬT NGANG (lat) chém từ phía bên kia; lượt cách nhau 0,13 → 0,085 s
    # (nhanh dần), mỗi lượt 0,20 s; cùng ảnh không bao giờ hiện chồng giờ (kiểm dưới). Nhát chém (sự kiện chem, VFX vệt chém) ở t0 + AO_CHEM.
    # Thứ tự, hướng khớp HatKiem.AoHuong / AoGio (giây trước lead của nhát chém = K_DONG − t0 − AO_CHEM).
    LUOT = [dict(ao="a", lat=False, t0=1.10, dau=(-1.25, 0.0), cuoi=(1.25, 0.0)),     # ngang →
            dict(ao="b", lat=True, t0=1.23, dau=(0.85, 1.05), cuoi=(-0.85, -0.55)),   # chéo từ trên phải xuống trái
            dict(ao="d", lat=False, t0=1.35, dau=(-0.95, -0.55), cuoi=(0.95, 1.05)),  # chéo từ dưới trái lên
            dict(ao="c", lat=False, t0=1.46, dau=(0.05, 1.35), cuoi=(0.05, -0.45)),   # bổ thẳng xuống
            dict(ao="a", lat=True, t0=1.56, dau=(1.25, 0.1), cuoi=(-1.25, 0.1)),      # ngang ←
            dict(ao="b", lat=False, t0=1.655, dau=(-0.85, 1.05), cuoi=(0.85, -0.55)), # chéo từ trên trái xuống phải
            dict(ao="d", lat=True, t0=1.745, dau=(0.95, -0.55), cuoi=(-0.95, 1.05)),  # chéo từ dưới phải lên trái
            dict(ao="c", lat=True, t0=1.83, dau=(0.3, 1.35), cuoi=(-0.3, -0.45))]     # bổ xuống nghiêng
    AO_DAI = 0.20                                                          # mỗi lượt ảo ảnh hiện chừng này giây
    AO_CHEM = 0.08                                                         # nhát chém của lượt (u ≈ 0,4 đường lướt)
    for g in LUOT:
        g["huong"] = math.degrees(math.atan2(g["cuoi"][1] - g["dau"][1], g["cuoi"][0] - g["dau"][0]))
    for i, g in enumerate(LUOT):
        for h in LUOT[i + 1:]:
            assert g["ao"] != h["ao"] or h["t0"] >= g["t0"] + AO_DAI + 0.03, ("ảo ảnh hiện chồng giờ", g, h)
    assert LUOT[-1]["t0"] + AO_DAI < K_HIEN - 0.05

    def dang_ao(g):
        """dáng của mình ở khung chém của clip ảo ảnh (thân đứng tại chỗ)."""
        P = khung.Pose()
        nen(P, g["goc"], g["khung"] / 30.0, bo=("bone3",))
        dur, Rr = CD[g["goc"]]
        if "bone3" in Rr:
            P.rot("bone3", float(Rr["bone3"][g["khung"]][0]))
        sau(P)
        kiem_hien(P, g["goc"], g["khung"] / 30.0)
        return P

    # ảnh ảo ảnh: chụp chính rig ở dáng chém, nhuộm lục, thu nhỏ; đặt trên xương ao_<k> (con của far)
    ve = soi.Ve(sk)
    far = sk.W0["far"][:2, 2].copy()
    TI_AO = 0.50                                                           # px ảnh ảo ảnh cho mỗi đơn vị rig
    for g in AO:
        P = dang_ao(g)
        Bx = ve.bao(P)
        im = ve.ve(P, Bx, TI_AO, bg=None, ss=2).convert("RGBA")
        a_ = np.asarray(im).astype(np.float32)
        L = a_[..., :3] @ np.array([0.30, 0.59, 0.11], np.float32)
        nhuom = np.stack([L * 0.30 + 20.0, L * 0.62 + 96.0, L * 0.46 + 62.0], -1)          # lục ngọc, giữ nét đậm nhạt
        out = np.dstack([np.clip(nhuom, 0, 255), a_[..., 3]]).astype(np.uint8)
        im = anh.loang_mau(Image.fromarray(out, "RGBA"))
        ten = "ao_" + g["ten"]
        sk.anh(ten, im)
        sk.xuong(ten, "far", far[0], far[1], the_gioi=True)
        sk.slot(ten, ten, ten, an=True)
        tam = np.array([(Bx[0] + Bx[2]) / 2, (Bx[1] + Bx[3]) / 2])        # tâm khung bao dáng chém
        g["lech"] = tam - np.array([0.0, 0.42 * cao])                      # so với tâm thân lúc đứng
        sk.manh(ten, ten, Dat(far[0], far[1], neo=(0.5, 0.5), ti=1.0 / TI_AO))
        g["huong"] = math.degrees(math.atan2(g["cuoi"][1] - g["dau"][1], g["cuoi"][0] - g["dau"][0]))
        sk.xuong("vet_" + g["ten"], "far", far[0], far[1], g["huong"], the_gioi=True)      # chỗ và hướng vết chém (VFX bám)
    AO_SLOT = tuple("ao_" + g["ten"] for g in AO)

    def an_ao(P):
        for sl in AO_SLOT:
            P.alpha[sl] = 0.0

    def skill(t, P):
        tau = moc(t, K_MOC)
        nen(P, "skill_4", tau)
        gio(P, t, 0.7, 1.0)
        sau(P)
        if t >= K_DUR - 0.04:
            kiem_hien(P)
        elif t < K_BIEN or t >= K_HIEN:
            kiem_hien(P, "skill_4", tau)
        else:
            kiem_hien(P, "skill_4", 1.30)
        # biến mất: kéo vệt về phía trước rồi tan; hiện lại: từ phía trước rút về, đậm dần
        # hiện lại trễ 0,03 s sau K_HIEN: dáng nền nhảy cóc ở K_HIEN (skill_4 1,30 → 2,20 s), hiện ngay thì khung 60/giây giữa hai khoá lộ dáng lưng chừng
        a = moc(t, [(K_RUT + 0.04, 1), (K_BIEN, 0, "vao"), (K_HIEN + 0.03, 0), (K_HIEN + 0.13, 1, "ra")])
        keo = moc(t, [(K_RUT, 0), (K_BIEN, 1, "vao")]) if t < K_BIEN + 0.01 else moc(t, [(K_HIEN, 1), (K_HIEN + 0.12, 0, "ra")])
        if K_RUT <= t <= K_HIEN + 0.13:
            P.move("move", 0.55 * cao * keo, 0.0)
            P.scale("move", 1 + 0.55 * keo, 1 - 0.16 * keo)
        mo_het(P, a)
        # tám lượt ảo ảnh: mỗi lượt lướt xuyên qua đối thủ theo một hướng, nhanh dần, nhạt dần; lượt lật thì ảnh lật ngang (chém từ phía kia)
        for sl in AO_SLOT:
            P.alpha[sl] = 0.0
        # ảnh đang ẩn: vừa hết lượt (≤ 0,05 s) thì đứng lại ở điểm cuối lượt đó, không thì đứng sẵn ở điểm xuất phát (và chiều lật) của lượt kế;
        # không thì khung 60/giây ở đầu / cuối lượt (alpha đang lên / xuống) lộ bóng mờ trượt giữa hai chỗ
        dang = {g["ao"] for g in LUOT if 0 <= (t - g["t0"]) / AO_DAI <= 1}
        for g in reversed(LUOT):
            het = g["t0"] + AO_DAI
            if g["ao"] in dang or not (het <= t < het + 0.05):
                continue
            dang.add(g["ao"])
            p = np.array(g["cuoi"]) * cao
            c, s2 = math.cos(math.radians(g["huong"])), math.sin(math.radians(g["huong"]))
            P.move("ao_" + g["ao"], float(p[0]), float(p[1]))
            P.scale("ao_" + g["ao"], (-1.0 if g["lat"] else 1.0) * (1 + 0.35 * abs(c)), 1 + 0.35 * abs(s2))
        for g in LUOT:
            if g["ao"] in dang or g["t0"] < t:
                continue
            dang.add(g["ao"])
            p = np.array(g["dau"]) * cao
            P.move("ao_" + g["ao"], float(p[0]), float(p[1]))
            if g["lat"]:
                P.scale("ao_" + g["ao"], -1.0, 1.0)
        for g in LUOT:
            u = (t - g["t0"]) / AO_DAI
            if u < 0 or u > 1:
                continue
            sl = "ao_" + g["ao"]
            s_ = vao(u, 1.7)
            d0, d1 = np.array(g["dau"]) * cao, np.array(g["cuoi"]) * cao
            p = d0 + (d1 - d0) * s_
            P.move(sl, float(p[0]), float(p[1]))
            P.alpha[sl] = 0.78 * moc(u, [(0, 0), (0.12, 1), (0.55, 1), (1.0, 0, "thang")])
            c, s2 = math.cos(math.radians(g["huong"])), math.sin(math.radians(g["huong"]))
            k = 1 + 0.35 * s_                                              # kéo dài theo hướng lướt
            P.scale(sl, (-1.0 if g["lat"] else 1.0) * (1 + (k - 1) * abs(c)), 1 + (k - 1) * abs(s2))

    # sự kiện (game chưa đọc, ghi cho VFX): chem kèm ảnh + "_lat" nếu lật; tám vết nổ lại theo HatKiem.AoNo (giây sau lúc tra kiếm)
    AO_NO = (0.05, 0.13, 0.19, 0.245, 0.30, 0.355, 0.405, 0.50)
    K_EV = ([(0.42, "rut", ""), (K_RUT + 0.04, "bien", "")] + [(g["t0"] + AO_CHEM, "chem", g["ao"] + ("_lat" if g["lat"] else "")) for g in LUOT]
            + [(K_HIEN, "hien", ""), (K_DONG, "trung", "dong_kiem")]
            + [(min(K_DONG + AO_NO[i], K_DUR - 0.01), "vet", g["ao"] + ("_lat" if g["lat"] else "")) for i, g in enumerate(LUOT)])  # vết cuối (+0,50) quá cuối clip: ghi ở cuối clip

    # ---------------------------------------------------------------- appear: rơi từ tán cây xuống, đáp thụp, đứng dậy vào thế, bật chuôi "cạch"
    P_DUR = 1.75
    P_DAP = 0.34                                                           # chạm đất

    def appear(t, P):
        nen(P, "idle_01", 0.0, True)
        y = moc(t, [(0, 0.85 * cao), (P_DAP, 0.0, "vao")])
        P.move("move", -0.10 * cao * (1 - vao(min(1.0, t / P_DAP), 1.3)), y)
        thup = moc(t, [(P_DAP - 0.02, 0), (P_DAP + 0.07, 1, "ra"), (0.78, 0.86), (1.12, 0)])      # thụp sâu khi chạm đất, giữ thấp, rồi đứng dậy
        co = moc(t, [(0, 0.55), (P_DAP - 0.04, 0.35), (P_DAP + 0.05, 0)])                          # lúc rơi: co người
        P.move("bone3", 0.0, -(0.16 * thup + 0.05 * co) * cao)
        P.rot("bone3", -6.0 * thup + 5.0 * co)
        P.rot("bone5", -9.0 * thup - 4.0 * co)
        P.rot("bone7", 9.0 * thup + 8.0 * co)
        P.rot("bone6", 3.0 * thup)
        for q, b in enumerate(duoi):                                       # đuôi và áo tơi bị hất lên lúc rơi, quật xuống lúc đáp
            P.rot(b, (5.0 + 3.0 * q) * co - (3.0 + 2.5 * q) * moc(t, [(P_DAP, 0), (P_DAP + 0.12, 1, "ra"), (0.9, 0)]))
        for q, b in enumerate(ao):
            P.rot(b, -(10.0 + 8.0 * q) * co + (4.0 + 3.0 * q) * moc(t, [(P_DAP, 0), (P_DAP + 0.14, 1, "ra"), (0.95, 0)]))
        g = moc(t, [(1.14, 0), (1.3, 1, "ra"), (1.46, 1), (1.56, 0, "vao")])                       # vào thế: bật chuôi rồi ấn "cạch"
        he_kiem(P, 0.085 * cao * g)
        P.rot("bone7", 4.0 * g)
        gio(P, t, 1.0 + 1.5 * moc(t, [(0, 1), (P_DAP + 0.1, 1), (1.0, 0)]), 0.7)
        sau(P)
        kiem_hien(P)
        mo_het(P, moc(t, [(0, 0), (0.07, 1)]))
        an_ao(P)

    # ---------------------------------------------------------------- die: ngã của họ rồi mờ dần
    D_DUR = CD["die_01"][0]
    TAN = 0.55

    def die(t, P):
        nen(P, "die_01", t)
        sau(P, 1.0 - moc(t, [(0.0, 0), (0.25, 1)]))
        kiem_hien(P, "die_01", min(t, D_DUR))
        mo_het(P, float(np.clip(1.0 - (t - D_DUR - 0.15) / (TAN - 0.2), 0.0, 1.0)))
        an_ao(P)

    def boc(fn):
        def f(t, P):
            fn(t, P)
            an_ao(P)
        return f

    clips_tt, REF_TT = lam_thang_thua(sk, info, dict(nen=nen, gio=gio, sau=sau, kiem_hien=kiem_hien, he_kiem=he_kiem, an_ao=an_ao))
    for e, m in (("trung", "khung đòn trúng (kiếm quật tới / nhát rút kiếm / chuôi chạm miệng vỏ ở chiêu cuối)"),
                 ("chem2", "nhát bổ xuống thứ hai của chiêu mana"), ("rut", "rút hai kiếm"), ("bien", "biến mất (VFX vệt lá, bụi)"),
                 ("chem", "một ảo ảnh lướt qua chém (chuỗi kèm: a / b / c / d; chỗ và hướng: xương vet_<k>)"),
                 ("hien", "hiện lại ở chỗ cũ"), ("vet", "một vết chém cũ nổ lại trên đối thủ sau khi tra kiếm (chuỗi kèm: vết nào)"),
                 ("cham_dat", "chạm đất lúc ra sân (VFX bụi, lá; sân đấu rung màn ở sự kiện tên này)"), ("cach", "bật / ấn chuôi kiếm"), ("nga", "đổ sụp")):
        sk.su_kien(e, m)
    clips = [Clip("appear", P_DUR, appear, ev=[(P_DAP, "cham_dat", ""), (1.56, "cach", "")], mem=mem),
             Clip("idle", I_DUR, boc(idle), loop=True, ev=[(3.12, "cach", "")], mem=mem),
             Clip("walk", W_DUR, boc(walk), loop=True, mem=mem),
             Clip("attack", A_DUR, boc(attack), ev=[(A_TRUNG, "trung", "")], trung=A_TRUNG, mem=mem),
             Clip("cast", C_DUR, boc(cast), ev=[(C_TRUNG, "trung", ""), (C_CHEM2, "chem2", "")], trung=C_TRUNG, mem=mem),
             Clip("skill", K_DUR, skill, ev=K_EV, trung=K_DONG, mem=mem),
             Clip("hit", CD["hit_01"][0], boc(hit), mem=mem),
             Clip("die", D_DUR + TAN, die, ev=[(0.55, "nga", "")], mem=mem)]
    REF_TT["idle"] = clips[1]                     # khung 0 idle (sau lò xo, cả bản bọc của dạng 1) cho win nối vòng
    return clips + clips_tt, {}


# ==================================================================================== thắng / thua
# Clip "win" / "lose" (2026-12-04, đặc tả ArtGen/Spine/thang_thua/DAC_TA.md; dựng, ghép, kiểm: ArtGen/Spine/kiem_si_tt.py). Hộp kết quả
# trận và sân lúc kết trận phát lặp: "win" khung đầu = khung cuối = khung 0 idle; "lose" cả vòng ở dáng xìu (vẫn đứng).
# Thanh kiếm dài luôn là MỘT vật cứng: vỏ k_A_1 trên bone47 (con của bàn tay gần bone24), chuôi + lưỡi k_A_2, k_A_4 trên bone51 (con của
# bone47, chỉ trượt dọc trục lúc "cạch"). Clip chỉ đặt ma trận thế giới của bone47: lúc cầm, kiếm theo đúng bàn tay (bàn tay giải IK tới chỗ
# nắm); lúc bay, kiếm theo đường ném; vỏ và chuôi không bao giờ lệch trục nhau.
def herm(t, ks):
    """đường Hermite bậc ba qua các nút (t, điểm, vận tốc | None = đứng yên); trước nút đầu / sau nút cuối giữ nguyên."""
    def p_(v):
        return np.atleast_1d(np.asarray(v, float))
    if t <= ks[0][0]:
        return p_(ks[0][1])
    for (t0, p0, v0), (t1, p1, v1) in zip(ks, ks[1:]):
        if t <= t1:
            h = max(1e-9, t1 - t0)
            s = (t - t0) / h
            p0, p1 = p_(p0), p_(p1)
            m0 = (p_(v0) if v0 is not None else 0.0 * p0) * h
            m1 = (p_(v1) if v1 is not None else 0.0 * p0) * h
            return ((2 * s ** 3 - 3 * s ** 2 + 1) * p0 + (s ** 3 - 2 * s ** 2 + s) * m0 + (-2 * s ** 3 + 3 * s ** 2) * p1
                    + (s ** 3 - s ** 2) * m1)
    return p_(ks[-1][1])


def lam_thang_thua(sk, info, H):
    """clip "win", "lose" cho cả hai dạng (dạng 1 = rig co của kiem_si_non.py, info có "cao_lon"). H: hàm dùng chung của lam_clip.
    Trả (clips, REF): lam_clip gán REF["idle"] = clip idle (khung 0 idle sau lò xo để win nối vòng)."""
    nen, gio, sau, kiem_hien, he_kiem, an_ao = (H[k] for k in ("nen", "gio", "sau", "kiem_hien", "he_kiem", "an_ao"))
    mem, duoi, cao = info["mem"], info["duoi"], info["cao"]
    NON = "cao_lon" in info
    W0 = sk.W0
    BD = {b["name"]: b for b in sk.bones}
    NHO, REF = {}, {}

    def nho_lai(khoa, t):
        """nướng tuần tự: giờ lùi lại là lượt nướng mới, xoá trí nhớ góc."""
        if t < NHO.get((khoa, "_t"), -1.0):
            for k in [k for k in NHO if k[0] == khoa]:
                del NHO[k]
        NHO[(khoa, "_t")] = t

    def lien(P, khoa, ten):
        """góc riêng các xương chọn bản ±360° gần khung trước nhất (IK, đặt thế giới trả góc trong một vòng: quá ±180° là quay ngược)."""
        for b in ten:
            g = P.t.get(b)
            if g is None:
                continue
            k = (khoa, b)
            if k in NHO:
                g[2] += 360.0 * round((NHO[k] - g[2]) / 360.0)
            NHO[k] = g[2]

    def quay(a):
        return (a + 180.0) % 360.0 - 180.0

    def R2(a):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        return np.array([[c, -s], [s, c]])

    def dat_tg(P, b, Wt):
        """đặt xương b cho ma trận thế giới đúng Wt (cha đã đặt xong trong P)."""
        W = sk.the_gioi(P)
        bd = BD[b]
        L = np.linalg.solve(W[bd["parent"]], Wt)
        sx = math.hypot(L[0, 0], L[1, 0])
        sy = (L[0, 0] * L[1, 1] - L[0, 1] * L[1, 0]) / sx
        P.t[b] = [float(L[0, 2] - bd["x"]), float(L[1, 2] - bd["y"]), quay(math.degrees(math.atan2(L[1, 0], L[0, 0])) - bd["rot"]),
                  sx / bd["sx"], sy / bd["sy"]]

    # ---- thanh kiếm dài ở dáng gốc
    b47 = BD["bone47"]
    L47 = khung.mat(b47["x"], b47["y"], b47["rot"], b47["sx"], b47["sy"])
    L47i = np.linalg.inv(L47)
    K0 = W0["bone47"]
    PHI0 = goc_mat(K0)
    G_TAY = b47["rot"]                                                    # góc kiếm − góc bàn tay gần (nắm chặt)
    REL_X = np.linalg.solve(K0, W0["bone20"])                             # bàn tay xa (nắm chuôi) trong hệ thanh kiếm
    items, _ = soi.Ve(sk).skin(khung.Pose())
    Vk = np.vstack([x[2] for x in items if x[0] in ("k_A_1", "k_A_2")])
    u0 = K0[:2, 0] / np.hypot(*K0[:2, 0])
    pr = (Vk - K0[:2, 2]) @ u0
    M_LOC = np.linalg.solve(K0, np.r_[K0[:2, 2] + u0 * (pr.min() + pr.max()) / 2, 1.0])[:2]      # tâm thanh kiếm (hệ bone47)
    V_LOC = np.linalg.solve(K0, np.c_[Vk, np.ones(len(Vk))].T).T[:, :2]                           # đỉnh hình kiếm (hệ bone47)
    G0 = W0["bone24"][:2, 2].copy()
    S_G = W0["bone22"][:2, 2].copy()
    LT = float(np.hypot(*(W0["bone23"][:2, 2] - S_G)) + np.hypot(*(G0 - W0["bone23"][:2, 2])))     # dài tay gần (thế giới)

    def kiem_tay(Hp, a):
        """ma trận thế giới bone47 khi bàn tay gần ở Hp và kiếm nghiêng a (độ thế giới, liền)."""
        W24 = np.eye(3)
        W24[:2, :2] = R2(a - PHI0) @ W0["bone24"][:2, :2]
        W24[:2, 2] = Hp
        return W24 @ L47

    def kiem_tam(c, a):
        K = np.eye(3)
        K[:2, :2] = R2(a - PHI0) @ K0[:2, :2]
        K[:2, 2] = np.asarray(c, float) - K[:2, :2] @ M_LOC
        return K

    def tam(K):
        return (K @ np.r_[M_LOC, 1.0])[:2]

    def nam_cua(K):
        """chỗ bàn tay gần (gốc bone24) khi cầm thanh kiếm K."""
        return (K @ L47i)[:2, 2]

    def day_kiem(K):
        return float((V_LOC @ K[:2, :2].T + K[:2, 2])[:, 1].min())

    # ---- tay
    N24 = (BD["bone24"]["x"], BD["bone24"]["y"])
    N20 = (BD["bone20"]["x"], BD["bone20"]["y"])

    def uon(dui, cang, ngon):
        A, B = W0[dui][:2, 2], W0[cang][:2, 2]
        C = (W0[cang] @ np.array([ngon[0], ngon[1], 1.0]))[:2]
        return 1.0 if (C - A)[0] * (B - A)[1] - (C - A)[1] * (B - A)[0] >= 0 else -1.0
    U_G, U_X = uon("bone22", "bone23", N24), uon("bone18", "bone19", N20)

    def tay_gan(P, Hp, a_kiem):
        """bàn tay gần tới Hp (IK hai đoạn, khuỷu gập như dáng gốc), xoay cổ tay cho kiếm (nếu cầm) nghiêng a_kiem."""
        hoat.ik_hai_doan(sk, P, "bone22", "bone23", Hp, ngon=N24, uon=U_G)
        W = sk.the_gioi(P)
        P.rot("bone24", quay(a_kiem - G_TAY - goc_mat(W["bone24"])))

    def tay_xa(P, Hp, g_tay):
        hoat.ik_hai_doan(sk, P, "bone18", "bone19", Hp, ngon=N20, uon=U_X)
        W = sk.the_gioi(P)
        P.rot("bone20", quay(g_tay - goc_mat(W["bone20"])))

    def gio_vong(P, t, D, manh=1.0, ck=2.0, hoa=0.5):
        """gió nối vòng: gió(t) hoà sang gió(t − D) ở `hoa` giây cuối, khung đầu và cuối = gió(0) như khung 0 idle."""
        e = em((t - (D - hoa)) / hoa)
        if manh * (1 - e) > 1e-6:
            gio(P, t, manh * (1 - e), ck)
        if manh * e > 1e-6:
            gio(P, t - D, manh * e, ck)

    SPR = [b for m in mem for b in getattr(m, "bones", [])]

    def idle0():
        if "i0" not in REF:
            REF["i0"] = hoat.nuong(sk, REF["idle"])[0]
        return REF["i0"]

    def hoa_ve(P, I0, ten, w):
        for b in ten:
            pa, pb = P._g(b), list(I0.t.get(b, ZERO5))
            pb[2] += 360.0 * round((pa[2] - pb[2]) / 360.0)
            for q in range(5):
                pa[q] = pa[q] * (1 - w) + pb[q] * w

    # ================================================================ WIN: bật nảy, vác kiếm lên vai + giơ nắm đấm hô → hất kiếm lên xoay một
    # vòng → bắt → hạ về thế iai, dậm chân → "cạch" bật chuôi → về idle
    TH = ("bone3", "bone4", "bone5", "bone6", "bone7", "bone16")     # thân (không chân, không áo tơi / giáp lưng, không kiếm B ở hông)
    TX = ("bone17", "bone18", "bone19", "bone20", "bone44", "bone45")
    S_GOC, S_TAU = "skill_2", 0.95                                        # dáng hô: thân thẳng, tay xa giơ cao (lúc giơ kiếm của họ)
    if NON:
        T = dict(D=2.5, nen=0.20, bat=0.28, dinh=0.38, dap=0.50, gam=0.58, het_gam=0.92, a=0.98, r=1.14, c=1.58, s=1.80, nam=1.92,
                 cach0=1.98, cach1=2.06, cach2=2.18)
        V = dict(tri=(0.11, 0.33), dip=(-25.0, 0.38), r=(172.0, 0.37), ha=(215.0, 0.34), c=(168.0, 0.37), sau=(232.0, 0.30), s=(-0.02, 0.0), len=0.10, ar=105.0,
                 beta=70.0,
                 wind=-30.0, atri=12.0, athu=-8.0, mid=(110.0, 0.22))
    else:
        T = dict(D=2.6, nen=0.22, bat=0.30, dinh=0.40, dap=0.52, gam=0.60, het_gam=0.95, a=1.00, r=1.16, c=1.62, s=1.86, nam=1.98,
                 cach0=2.06, cach1=2.14, cach2=2.26)
        V = dict(tri=(0.11, 0.33), dip=(-25.0, 0.36), r=(168.0, 0.44), ha=(215.0, 0.40), c=(162.0, 0.44), sau=(232.0, 0.30), s=(-0.02, 0.0), len=0.16, ar=108.0,
                 beta=63.0,
                 wind=28.0, atri=18.0, athu=-4.0, mid=None)
    WD = T["D"]
    A_TRI = PHI0 - V["atri"]                                                  # vác kiếm: vỏ chếch lên sau vai
    A_R = V["ar"]                                                         # lúc thả: vỏ chếch lên trái (xoay NGƯỢC kim một vòng)
    A_C = A_R + 360.0                                                     # lúc bắt: lại chếch lên trái
    BETA = math.radians(V["beta"])                                            # mặt phẳng xoay nghiêng 3/4 so mặt màn: kiếm ngắn lại khi
    CB = math.cos(BETA)                                                   # quay ngang trục A_R (đọc như xoay trong không gian, bề ngang gọn)
    A_END = PHI0 + 360.0                                                  # về dáng gốc sau đúng một vòng (góc riêng bone47 +360°)
    LIEN_W = ("bone17", "bone18", "bone19", "bone20", "bone21", "bone22", "bone23", "bone24", "bone47")
    W5_0 = W0["bone5"]
    A31_0 = goc_mat(W0["bone31"])
    SAN = min(0.0, day_kiem(K0))                                          # đáy kiếm thấp nhất cho phép (idle dạng non chạm đất sẵn)
    G_LOC = np.linalg.solve(W5_0, np.r_[G0, 1.0])[:2]
    TRI_LOC = np.linalg.solve(W5_0, np.r_[G0 + np.array(V["tri"]) * cao, 1.0])[:2]

    def win_nen(t, P):
        """dáng nền (chưa giải tay, chưa đặt kiếm): khung 0 idle + dáng hô trộn theo nhịp + thân của mình."""
        nen(P, "idle_01", 0.0, True)
        wS = moc(t, [(T["nen"], 0), (T["dap"] - 0.04, 1, "ra"), (T["a"], 1), (T["c"], 0.75), (T["s"], 0.0)])
        wX = moc(t, [(T["nen"], 0), (T["dap"] - 0.06, 1, "ra"), (T["het_gam"] + 0.05, 1), (T["r"] + 0.06, 0.0)])
        nen(P, S_GOC, S_TAU, w=wS, chi_lay=TH)
        nen(P, S_GOC, S_TAU, w=wX, chi_lay=TX)
        # nhún (+ lên / − xuống) trên hông, bật nảy cả con (gồm hai bàn chân) trên `bone`
        y = moc(t, [(0, 0), (T["nen"], -0.05), (T["bat"], 0.02, "ra"), (T["dap"], -0.01), (T["dap"] + 0.08, -0.045, "ra"), (T["gam"] + 0.06, 0.0),
                    (T["het_gam"], 0.0), (T["a"] + 0.05, -0.03), (T["r"], 0.01, "ra"), (T["c"], 0.0), (T["s"], -0.055, "vao"), (T["s"] + 0.08, -0.045),
                    (T["cach2"], -0.04), (WD, 0.0)])
        P.move("bone2", 0.0, y * cao)
        hop = moc(t, [(T["bat"] - 0.03, 0), (T["dinh"], 0.07, "ra"), (T["dap"], 0.0, "vao")])
        P.move("bone", 0.0, hop * cao)
        # dậm chân trước (Lq) khi hạ thế iai: nhấc lên rồi nện xuống đúng sự kiện cham_dat thứ hai
        nhac = moc(t, [(T["c"] + 0.04, 0), (T["s"] - 0.08, 1, "ra"), (T["s"], 0, "vao")])
        if nhac > 1e-4:
            P.move("Lq", 0.015 * nhac * cao, 0.06 * nhac * cao)
        # lưng (− chúi tới), đầu (+ ngửa)
        ln = moc(t, [(0, 0), (T["nen"], -4.0), (T["bat"], 3.0, "ra"), (T["gam"], 5.0), (T["het_gam"], 3.0), (T["a"], 0.0), (T["r"], 3.0),
                     (T["c"], 2.0), (T["s"], -4.0, "vao"), (T["cach2"], -3.0), (WD, 0.0)])
        dau = moc(t, [(0, 0), (T["nen"], -6.0), (T["bat"], 4.0, "ra"), (T["gam"], 22.0, "ra"), (T["het_gam"], 16.0), (T["a"], 6.0),
                      (T["r"] + 0.1, 14.0), (T["c"] - 0.1, 10.0), (T["s"], -7.0, "vao"), (T["cach0"], -5.0), (T["cach1"], -1.0), (T["cach2"], -4.0),
                      (WD, 0.0)])
        gong = rung(t, T["gam"], T["het_gam"], 13.0)
        P.rot("bone5", ln + 0.8 * gong)
        P.rot("bone6", 0.45 * dau)
        P.rot("bone7", 0.55 * dau - 1.0 * gong)
        # áo tơi (bone31, đuôi bám theo): thân dựng thẳng theo dáng hô thì áo tơi thõng xuống đất; giữ hướng áo tơi như khung 0 idle
        W = sk.the_gioi(P)
        P.rot("bone31", wS * quay(A31_0 - goc_mat(W["bone31"])))
        # đuôi: dựng cao, nới cong lúc hô (cuộn chặt hơn idle thì lưới chóp đuôi gập); quất nhẹ lúc bật và lúc dậm
        cu = moc(t, [(0, 0), (T["nen"], 0.2), (T["bat"], -0.25, "ra"), (T["gam"], 1.0, "ra"), (T["het_gam"], 1.0), (T["c"], 0.5), (T["s"], -0.25, "ra"),
                     (T["s"] + 0.2, 0.4), (T["cach2"], 0.2), (WD, 0.0)])
        for q, b in enumerate(duoi):
            P.rot(b, cu * (-12.0 if q == 0 else 4.0 + 2.0 * q))
        gio_vong(P, t, WD, 1.0 + 1.2 * moc(t, [(T["bat"], 0), (T["dap"], 1), (T["het_gam"], 1), (T["s"], 0.4), (WD - 0.3, 0)]), 1.3)

    # ---- đường kiếm: vác lên vai (cầm) → lấy đà, hất (cầm) → bay (thả) → bắt → hạ về thế iai (cầm) → về dáng gốc
    TT_A = {}

    def ke_hoach():
        if TT_A:
            return TT_A
        def vai(t_):                                                      # gốc tay gần (bone22) theo dáng thân lúc t_
            P_ = khung.Pose()
            win_nen(t_, P_)
            return sk.the_gioi(P_)
        Wa = vai(T["a"])
        Ha = (Wa["bone5"] @ np.r_[TRI_LOC, 1.0])[:2]
        Sa, Sr, Sc, Ss = Wa["bone22"][:2, 2], vai(T["r"])["bone22"][:2, 2], vai(T["c"])["bone22"][:2, 2], vai(T["s"])["bone22"][:2, 2]
        Hr = Sr + diem_cuc(V["r"])
        Hc = Sc + diem_cuc(V["c"])
        Hs = G0 + np.array(V["s"]) * cao
        F = T["c"] - T["r"]
        om = (A_C - A_R) / F                                              # tốc độ xoay trong mặt phẳng nghiêng
        cr, cc = tam(kiem_tay(Hr, A_R)), tam(kiem_tay(Hc, A_C))
        y_ap = max(cr[1], cc[1]) + V["len"] * cao                            # tâm kiếm bay lên thêm `len` chiều cao
        lo, hi = 50.0, 40000.0                                            # trọng lực cho đỉnh bay ở y_ap (đỉnh càng cao khi g càng lớn)
        for _ in range(60):
            g = 0.5 * (lo + hi)
            vy = (cc[1] - cr[1]) / F + 0.5 * g * F
            y_top = cr[1] + vy * vy / (2 * g)
            lo, hi = (lo, g) if y_top > y_ap else (g, hi)
        vr = np.array([(cc[0] - cr[0]) / F, (cc[1] - cr[1]) / F + 0.5 * g * F])
        vc = np.array([vr[0], vr[1] - g * F])
        w_ = math.radians(om * CB)                                        # tốc độ góc trên màn lúc thả / bắt (kiếm đang dài đủ)
        rr, rc = cr - Hr, cc - Hc
        vHr = vr - w_ * np.array([-rr[1], rr[0]])                         # bàn tay lúc thả / bắt: vận tốc tâm − phần do quay
        vHc = vc - w_ * np.array([-rc[1], rc[0]])
        if os.environ.get("KS_TT_IN"):
            print(f"win kế hoạch: Ha {Ha.round(1)}, Hr {Hr.round(1)}, Hc {Hc.round(1)}, tâm thả {cr.round(1)}, tâm bắt {cc.round(1)}, g {g:.0f}, "
                  f"vr {vr.round(0)}, vHr {vHr.round(0)}, om {om:.0f}°/s")
        TT_A.update(Ha=Ha, Hr=Hr, Hc=Hc, Hs=Hs, om=om, oms=om * CB, cr=cr, vr=vr, g=g, vHr=vHr, vHc=vHc,
                    cuc_a=cuc_cua(Ha - Sa), cuc_r=cuc_cua(Hr - Sr), cuc_c=cuc_cua(Hc - Sc), cuc_s=cuc_cua(Hs - Ss), cuc_0=cuc_cua(G0 - S_G),
                    tdo_r=tdo_cuc(Hr - Sr, vHr), tdo_c=tdo_cuc(Hc - Sc, vHc))
        return TT_A

    def diem_cuc(pd):
        """(góc độ, dài × LT) quanh vai → véc tơ."""
        return pd[1] * LT * np.array([math.cos(math.radians(pd[0])), math.sin(math.radians(pd[0]))])

    def cuc_cua(v):
        return np.array([math.degrees(math.atan2(v[1], v[0])), math.hypot(*v) / LT])

    def tdo_cuc(v, vel):
        """vận tốc Descartes ở điểm v (quanh vai) → (độ/giây, LT/giây)."""
        r2 = float(v @ v)
        return np.array([math.degrees((v[0] * vel[1] - v[1] * vel[0]) / r2), float(v @ vel) / math.sqrt(r2) / LT])

    def goc_bay(t):
        """góc kiếm trên màn (liền) + tỉ lệ dài khi bay: xoay đều trong mặt phẳng nghiêng BETA quanh trục A_R."""
        k = ke_hoach()
        d = k["om"] * (t - T["r"])
        dr = math.radians(d)
        ph = A_R + d + quay(math.degrees(math.atan2(math.sin(dr) * CB, math.cos(dr))) - d)
        return ph, math.hypot(math.cos(dr), math.sin(dr) * CB)

    def kiem_bay(t):
        k = ke_hoach()
        u = t - T["r"]
        ph, sl = goc_bay(t)
        K = kiem_tam(k["cr"] + k["vr"] * u + np.array([0.0, -0.5 * k["g"]]) * u * u, ph)
        K[:2, :2] = K[:2, :2] @ np.diag([sl, 1.0])                         # ngắn lại dọc trục kiếm (chuôi theo, cùng xương con)
        c = k["cr"] + k["vr"] * u + np.array([0.0, -0.5 * k["g"]]) * u * u
        K[:2, 2] = c - K[:2, :2] @ M_LOC
        return K

    def cuc_lien(q, g_gan):
        """(góc, dài) với góc dời ±360° về gần g_gan (đường quay ngắn nhất)."""
        q = np.array(q, float)
        q[0] += 360.0 * round((g_gan - q[0]) / 360.0)
        return q

    def cuc(P, t, ks):
        """bàn tay gần theo đường Hermite trong toạ độ cực quanh vai (bone22) của dáng thân hiện tại."""
        v = herm(t, ks)
        return sk.the_gioi(P)["bone22"][:2, 2] + diem_cuc(v)

    def win(t, P):
        nho_lai("win", t)
        win_nen(t, P)
        k = ke_hoach()
        # tay xa lúc giơ / hạ nắm đấm: trộn góc khớp làm cả tay quét ngang ra ngoài; co khuỷu kéo bàn tay về phía vai ở giữa đường
        wX = moc(t, [(T["nen"], 0), (T["dap"] - 0.06, 1, "ra"), (T["het_gam"] + 0.05, 1), (T["r"] + 0.06, 0.0)])
        if 1e-4 < wX < 1 - 1e-4:
            W = sk.the_gioi(P)
            H, S_ = W["bone20"][:2, 2], W["bone18"][:2, 2]
            tay_xa(P, H + 1.4 * wX * (1 - wX) * (S_ - H), goc_mat(W["bone20"]))
        a, r, c, s = T["a"], T["r"], T["c"], T["s"]
        cam_gan = True
        ch = moc(t, [(T["cach0"], 0), (T["cach1"], 1, "ra"), (T["cach2"] - 0.03, 1), (T["cach2"], 0, "vao")])

        def tren_san(Hp, ag):
            """kiếm cầm tay không cắm xuống dưới mặt đất (thấp nhất như idle): nâng bàn tay lên vừa đủ."""
            K = kiem_tay(Hp, ag)
            lo = day_kiem(K) - 0.085 * cao * ch * abs(math.sin(math.radians(ag)))
            return Hp + np.array([0.0, max(0.0, SAN - lo)])
        if t < a:                                                         # vác kiếm lên vai (đích theo ngực: bám thân lúc nhảy)
            L_ = herm(t, [(0, G_LOC, None), (T["nen"], G_LOC + np.array([0.0, -0.03]) * cao, None), (T["dap"] - 0.04, TRI_LOC, None),
                          (a, TRI_LOC, None)])
            Hp = (sk.the_gioi(P)["bone5"] @ np.r_[L_, 1.0])[:2]
            ag = float(herm(t, [(0, PHI0, None), (T["nen"], PHI0 - 6.0, None), (T["dap"] - 0.04, A_TRI, None), (a, A_TRI, None)])[0])
            tay_gan(P, tren_san(Hp, ag), ag)
        elif t <= r:                                                      # lấy đà rồi hất lên (đường tay tính quanh vai: không gập qua vai)
            q_d = cuc_lien(V["dip"], k["cuc_a"][0])
            ks_ = [(a, k["cuc_a"], None), (a + 0.05, q_d, None)]
            if V["mid"] is not None:                                      # dạng non: qua đỉnh vai sát vai (kiếm dài, đừng vọt quá cao)
                ks_.append((0.5 * (a + 0.05 + r), cuc_lien(V["mid"], q_d[0]), None))
            q_r = cuc_lien(k["cuc_r"], ks_[-1][1][0] + 180.0)               # hất NGƯỢC kim qua đỉnh vai (vòng dưới vai thì tay gập qua vai)
            Hp = cuc(P, t, ks_ + [(r, q_r, k["tdo_r"])])
            ag = float(herm(t, [(a, A_TRI, None), (a + 0.05, A_R - V["wind"], None), (r, A_R, k["oms"])])[0])   # lấy đà xuôi kim, hất ngược kim
            tay_gan(P, tren_san(Hp, ag), ag)
        elif t < c:                                                       # kiếm bay; tay gần duỗi theo đà rồi đón
            cam_gan = False
            # tay buông xuống phía ngoài vai nhường chỗ cho kiếm bay (tay vẽ trước kiếm), rồi vươn lên đón
            Hf = cuc(P, t, [(r, k["cuc_r"], k["tdo_r"]), (r + 0.06, k["cuc_r"] + np.array([10.0, 0.02]), None),
                            (r + 0.24, cuc_lien(V["ha"], k["cuc_r"][0]), None), (c, cuc_lien(k["cuc_c"], V["ha"][0]), k["tdo_c"])])
            Kf = kiem_bay(t)
            w = em((t - (c - 0.09)) / 0.09)
            a_tu = float(herm(t, [(r, A_R, k["oms"]), (r + 0.14, A_R + 22.0, None), (c - 0.09, A_R + 10.0, None)])[0]) if t < c - 0.09 else A_R + 10.0
            tay_gan(P, Hf * (1 - w) + nam_cua(Kf) * w, a_tu + w * quay(goc_bay(t)[0] - a_tu))
            P.t["bone47"] = [0.0, 0.0, 0.0, 1.0, 1.0]
            dat_tg(P, "bone47", Kf)
        else:                                                             # bắt, hạ về thế iai, về dáng gốc
            q_c = k["cuc_c"]                                                # vung xuống phía ngoài vai (ngược kim, khuỷu luôn ở ngoài, không che
            q_m = cuc_lien(V["sau"], q_c[0])                                 # mặt), qua dưới vai ra trước thành thế iai, rồi về dáng gốc
            q_s = cuc_lien(k["cuc_s"], q_m[0])
            q_0 = cuc_lien(k["cuc_0"], q_s[0])
            Hp = cuc(P, t, [(c, q_c, 0.5 * k["tdo_c"]), (c + 0.10, q_m, None), (s, q_s, None), (T["cach2"], q_s + np.array([1.5, 0.0]), None),
                            (WD, q_0, None)])
            ag = float(herm(t, [(c, A_C, k["oms"] * 0.3), (c + 0.10, A_C + 0.25 * (A_END + V["athu"] - A_C), None), (s, A_END + V["athu"], None), (T["cach2"], A_END + V["athu"], None), (WD, A_END, None)])[0])
            tay_gan(P, tren_san(Hp, ag), ag)
        if cam_gan:                                                       # cầm: kiếm theo đúng bàn tay (trí nhớ góc giữ +360° sau vòng xoay)
            P.t["bone47"] = [0.0, 0.0, 0.0, 1.0, 1.0]
            dat_tg(P, "bone47", sk.the_gioi(P)["bone24"] @ L47)
        # tay xa: buông chuôi khi vác kiếm, giơ nắm đấm (dáng hô), nắm lại chuôi sau khi dậm
        wx = moc(t, [(0, 1), (T["nen"] - 0.04, 1), (T["nen"] + 0.08, 0, "ra"), (s - 0.04, 0), (T["nam"], 1)])
        if wx > 1e-4:
            W = sk.the_gioi(P)
            Wn = W["bone47"] @ REL_X
            H0, g0 = W["bone20"][:2, 2], goc_mat(W["bone20"])
            tay_xa(P, H0 * (1 - wx) + Wn[:2, 2] * wx, g0 + quay(goc_mat(Wn) - g0) * wx)
        # "cạch": ngón cái bật chuôi, lưỡi ló ra, giữ, ấn vào
        if ch > 1e-4:
            he_kiem(P, 0.085 * cao * ch)
        lien(P, "win", LIEN_W)
        sau(P)
        kiem_hien(P)
        an_ao(P)

    def post_win(t, P):
        """lò xo hai đầu clip hoà về khung 0 idle (nối vòng khít; giữa clip lò xo chạy tự do)."""
        w = max(1.0 - em(t / 0.3), em((t - (WD - 0.3)) / 0.3))
        if w > 1e-4:
            hoa_ve(P, idle0(), SPR, w)

    ev_w = [(T["dap"], "cham_dat", ""), (T["gam"], "gam", ""), (T["s"], "cham_dat", ""), (T["cach2"], "cach", "")]

    # ================================================================ LOSE: đứng xìu, vai rũ, đầu cúi, kiếm chúc mũi vỏ xuống đất (tay gần
    # vẫn nắm miệng vỏ, tay xa buông chuôi thõng xuống); hít một hơi rồi thở dài xẹp sâu, run nhẹ; lấy mũi vỏ di di xuống đất; sụt sịt hai cái
    LD = 2.8 if NON else 3.0
    kL = LD / 3.0
    TL = {k: v * kL for k, v in dict(hit0=0.45, hit1=1.05, giu=1.25, tho=1.95, lang=2.30, ve0=2.02, ve1=2.56, sut1=2.62, sut2=2.78).items()}
    V_DAU = V_LOC[:, 0] > V_LOC[:, 0].max() - 6.0                         # đỉnh hình ở đầu mút vỏ kiếm (phía +x của bone47)
    S22_0 = W0["bone22"][:2, 2].copy()
    S18_0 = W0["bone18"][:2, 2].copy()
    H20_0 = W0["bone20"][:2, 2].copy()
    G20_0 = goc_mat(W0["bone20"])

    DUOI_L = (128.0, 14.0)                                                # đuôi thõng xuống sau lưng (gốc xoay ~ 130°, nới cuộn)
    LA_L = ({"x_la_to_0": -50.0, "x_la_to_1": -30.0, "x_la_nho_0": -45.0, "x_la_nho_1": -28.0} if not NON else
            {"x_la_to_0": 62.0, "x_la_to_1": 30.0, "x_la_nho_0": 62.0, "x_la_nho_1": 30.0})
    K_LUNG, K_DAU, X_HONG = (0.4, 0.42, -0.045) if NON else (1.0, 1.0, 0.0)
    H_LOSE = np.array([0.05, 0.16] if NON else [-0.01, 0.10])             # tay gần nắm hờ ngang hông (so dáng gốc, theo vai)                    # dạng non đầu to: còng / gục ít hơn (không chồm quá bề ngang)

    def mui_y(K):
        return float((V_LOC[V_DAU] @ K[:2, :2].T + K[:2, 2])[:, 1].min())

    def goc_cham(Hp, y_dich):
        """góc kiếm (độ thế giới) cho mũi vỏ chạm y_dich khi bàn tay gần ở Hp (chúc dần mũi xuống: góc tăng)."""
        lo, hi = PHI0 - 25.0, PHI0 + 75.0
        if mui_y(kiem_tay(Hp, lo)) <= y_dich:
            return lo
        for _ in range(40):
            m = 0.5 * (lo + hi)
            lo, hi = (m, hi) if mui_y(kiem_tay(Hp, m)) > y_dich else (lo, m)
        return 0.5 * (lo + hi)

    def tho(t):
        """hơi thở: +1 hít căng, −1 xẹp sâu nhất, 0 dáng xìu thường."""
        return moc(t, [(0, 0), (TL["hit0"], 0.0), (TL["hit1"], 1.0), (TL["giu"], 0.92, "thang"), (TL["tho"], -1.0, "ra"), (TL["lang"], -0.35),
                       (LD - 0.3, 0.0), (LD, 0.0)])

    def lose(t, P):
        nho_lai("lose", t)
        nen(P, "idle_01", 0.0, True)
        h = tho(t)
        hp, hn = max(h, 0.0), max(-h, 0.0)
        sut = (math.exp(-((t - TL["sut1"]) / 0.045) ** 2) + 0.8 * math.exp(-((t - TL["sut2"]) / 0.045) ** 2))    # sụt sịt: giật đầu lên
        run = rung(t, TL["giu"] + 0.12, TL["tho"] - 0.05, 9.0) * 0.6
        ve = moc(t, [(TL["ve0"] - 0.12, 0), (TL["ve0"], 1), (TL["ve1"] - 0.08, 1), (TL["ve1"] + 0.1, 0)])
        nhin = moc(t, [(TL["ve0"] - 0.2, 0), (TL["ve0"] + 0.05, 1), (TL["ve1"], 1), (TL["sut1"] - 0.03, 0)])   # cúi nhìn mũi vỏ
        # thân: hông hạ, lưng còng, đầu gục; hít thì dựng lên một chút, thở ra thì xẹp sâu hơn
        P.move("bone2", X_HONG * cao, (-0.035 + 0.022 * hp - 0.022 * hn) * cao)
        P.rot("bone5", K_LUNG * (-9.0 + 5.0 * hp - 4.5 * hn) + 0.4 * run + 1.2 * sut)
        dau = K_DAU * (-16.0 + 10.0 * hp - 6.0 * hn - 4.0 * nhin) + 5.0 * sut
        P.rot("bone6", 0.45 * dau)
        P.rot("bone7", 0.55 * dau + 0.8 * run)
        # vai rũ (hai tấm vai, gốc hai tay), hít thì nhún vai lên
        P.rot("bone21", 8.0 - 6.0 * hp + 5.0 * hn - 2.0 * sut)
        P.rot("bone17", -8.0 + 6.0 * hp - 5.0 * hn + 2.0 * sut)
        # áo tơi: giữ hướng như idle (lưng còng làm áo tơi chúi theo)
        W = sk.the_gioi(P)
        P.rot("bone31", 0.6 * quay(A31_0 - goc_mat(W["bone31"])))
        # đuôi cụp xuống, nới cuộn; xẹp hơi thì cụp thêm
        kd = 1.0 - 0.06 * hp + 0.05 * hn
        for q, b in enumerate(duoi):
            P.rot(b, kd * (DUOI_L[0] if q == 0 else DUOI_L[1]))
        # lá trên mũ (dạng 1: hai đuôi băng trán) héo rũ xuống; hít vào thì vểnh lên một chút
        kl = 1.0 - 0.3 * hp + 0.12 * hn
        for b, g in LA_L.items():
            P.rot(b, kl * g)
        gio_vong(P, t, LD, 0.55, LD / 2.0)
        # tay gần: thõng theo vai, nắm miệng vỏ, mũi vỏ chạm đất (di di sang hai bên lúc ngồi buồn vẽ đất)
        W = sk.the_gioi(P)
        Hp = W["bone22"][:2, 2] + (G0 - S22_0) + (H_LOSE + np.array([0.0, 0.03 * hn])) * cao   # nắm hờ ngang hông: kiếm chéo xuống đất rõ
        s_ve = math.sin(2 * math.pi * 1.6 * (t - TL["ve0"]))
        if NON:                    # gậy dạng 1 dài: tay di sang phải thì đầu chuôi ló ra cạnh mặt như cái sừng; chỉ di sang trái
            s_ve = 0.5 * (s_ve - 1.0)
        Hp = Hp + np.array([0.04 * s_ve * ve, 0.008 * math.sin(2 * math.pi * 3.2 * (t - TL["ve0"])) * ve]) * cao
        ag = goc_cham(Hp, 1.0 + 3.0 * ve * max(0.0, math.sin(2 * math.pi * 3.2 * (t - TL["ve0"]) + 1.2)))
        tay_gan(P, Hp, ag)
        P.t["bone47"] = [0.0, 0.0, 0.0, 1.0, 1.0]
        dat_tg(P, "bone47", sk.the_gioi(P)["bone24"] @ L47)
        # tay xa: buông chuôi, thõng thẳng dưới vai, đung đưa trễ theo thân
        W = sk.the_gioi(P)
        dd = 0.012 * math.sin(2 * math.pi * (t - 0.35) / (LD / 2.0)) + 0.01 * hn
        Hx = W["bone18"][:2, 2] + (H20_0 - S18_0) + np.array([0.02 + dd, 0.0]) * cao
        Hx[1] = max(Hx[1], H20_0[1] + 0.012 * cao)                      # nắm tay thõng không thấp hơn idle (idle đã sát đất)
        tay_xa(P, Hx, G20_0 - 8.0)
        lien(P, "lose", LIEN_W)
        sau(P)
        kiem_hien(P)
        an_ao(P)

    # tua giáp vai XA trong win: bỏ lò xo, chỉ treo theo trọng lực (sau) + gió. Tay xa giơ / hạ nắm đấm làm tấm vai (gốc tua) quét
    # ~175° quanh vai trong 0,2 s: ngọn tua lò xo bị bỏ lại phía sau quá nửa vòng, góc lệch chặn ±34° đổi dấu nên tua giật 68° trong
    # một khung (cứng lò xo gấp 4 vẫn giật).
    mem_w = [m for m in mem if not (isinstance(m, hoat.LoXo) and m.bones[0].startswith("x_tua_x"))]
    clips = [Clip("win", WD, win, ev=ev_w, trung=T["gam"], mem=mem_w, post=post_win),
             Clip("lose", LD, lose, loop=True, mem=mem)]
    sk.su_kien("gam", "hô / gầm mừng thắng (code thêm rung, tiếng)")
    return clips, REF

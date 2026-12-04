# -*- coding: utf-8 -*-
"""Tiểu quỷ lava (quy_lava_1, quy_lava_2): GIÁO CẦM CHẶT Ở BÀN TAY, VẼ TRÊN TAY.

Người dùng 2026-12-04: "Phần giáo của tiểu quỷ phải nằm ở tay của tướng, chỗ bàn tay và layer phải nằm trên ở cả 3 dạng" (ba dạng: quy_lava_1,
quy_lava_2 và bản n_* của dạng 2 trong rig gộp tiến hóa quy_lava_1).

1. Thứ tự lớp: giao, giao_mui vẽ ngay SAU mọi slot của tay cầm giáo (SLOT_TAY); n_giao, n_giao_mui cũng vậy với các slot n_*.
2. Dạng 2: trục cán đi sát mép trên găng (tâm găng cách trục 27,8 đv; dạng 1 chỉ 1,6) → dời gốc xương giáo xem_12 trong hệ găng DOI_GIAO[2]:
   trục cán qua tâm găng, kèm lùi 25 đv dọc cán cho mũi giáo lúc đứng không chọc xuống dưới mặt đất. Hình giáo, mũi giáo (xương mieng, con
   của xem_12) đi theo xương; lưới, ảnh không đổi.
3. Mọi clip: xương giáo xem_12 KHÔNG xoay, KHÔNG trượt riêng (đứng yên trong găng như dáng gốc; khoá tỉ lệ giữ, kèm dời bù bu_ti_le:
   giáo phập phồng quanh chỗ nắm). Thân co
   giãn không đều (xem_0, xem_17) làm cả tay bị xô (hai trục ma trận không vuông: giáo lệch găng tới 9°) → vai gần xem_36 xoay + co giãn riêng
   cho ma trận thế giới của nó là phép ĐỒNG DẠNG (dong_dang); bắp tay chĩa tới khuỷu, găng giữ góc thế giới. Kiểu theo clip (CHE_DO):
     "tay"  giáo theo găng: găng giữ y chuyển động cũ.
     "nam"  clip có giáo xoay trong tay (chiêu cuối 2026-11-29: giơ giáo dựng cạnh đầu, bổ qua đầu): giữ GÓC giáo của clip; găng quay theo
            giáo (góc giáo − góc găng như dáng gốc); chỗ nắm càng gần chỗ tâm găng của clip càng tốt: chọn khuỷu trên lưới (góc quanh vai ×
            độ dài bắp tay, co giãn trong GIAN) cân giữa trượt dọc cán, lệch ngang, bắp tay co giãn (CAN), liền khung trước. Trộn với lời giải
            "tay" theo độ giáo xoay trong tay (đủ ở XOAY_TRON): đầu / cuối clip (giáo chưa xoay) găng y clip cũ, nối liền idle.
     "giao" như "nam" nhưng đích chuyển dần (cùng tỉ lệ trộn) sang chỗ giáo của clip: die (giáo đổ nằm đất giữ gần chỗ nằm).
     "dam"  như "tay"; riêng cú đâm của chiêu mana (giáo trượt tới trong tay quá mức giữ) thành găng + giáo cùng đâm tới (bắp tay giãn).
   quy_lava_clip.py gắn GiuGiao làm hậu kỳ (Clip.post) cho mọi clip; file game có clip làm ngoài script nguồn (chiêu mana, chiêu cuối,
   AtomSpine 2026-11-29) nên sửa thẳng file (lệnh sua): lấy mẫu 120 hình/giây (cặp khoá quay vòng 360° trong chớp mắt thì thành khoá
   bước), khoá thẳng, bỏ khoá thừa (sai ≤ DUNG_SAI).

    py -3 -I quy_lava_giao.py sua <vào.atomik> <ra.atomik> <dạng 1|2>     sửa file game (rig gộp dạng 1 có n_*: sửa cả bản n_ trong evolve)
"""
import math
import sys

import numpy as np

SLOT_TAY = ("tay_x2", "nam_x2", "bap_g", "gang", "dot_g", "vai_g")      # mọi slot của tay cầm giáo (và bản sao tay xa nắm cán lúc hai tay)
CHUOI = ("xem_36", "xem_7", "xem_8", "xem_12")                         # vai gần, bắp tay, găng (cẳng tay), giáo
CHA_VAI = "xem_18"
DOI_GIAO = {1: (0.0, 0.0), 2: (18.62, -32.43)}                          # dời gốc xương giáo trong hệ găng xem_8 (đv rig)
CHE_DO = {"skill": "nam", "die": "giao", "cast": "dam"}                  # còn lại: "tay"
DIEM_NAM = {1: (11.23, 4.41), 2: (66.91, -35.64)}                       # tâm găng chiếu lên trục cán (hệ xem_8, sau khi dời xương giáo)
TRUC_GIAO = {1: -3.18, 2: -1.26}                                        # góc trục cán (hình giáo) trong hệ xương giáo
GIAN = (-14.0, 90.0)                                                    # bắp tay co / giãn thêm tối đa khi găng theo giáo (đv)
XOAY_TRON = 20.0                                                        # "nam"/"giao": giáo xoay trong tay ≥ chừng này (độ) mới theo hẳn góc giáo
CAN = dict(truot=45.0, ngang=30.0, gian_free=8.0, gian=15.0, co_free=4.0, co=6.0, lien=30.0)   # thang cân khi chọn chỗ găng (đv)
DUNG_SAI = {0: 0.03, 1: 0.03, 2: 0.0003}                                # xoay (độ), dời (đv), tỉ lệ


def thu_tu_slot(ten):
    """thứ tự slot mới (danh sách tên): giao, giao_mui (và bản n_) ngay sau slot cuối cùng của tay cầm giáo."""
    out = list(ten)
    for p in ("", "n_"):
        if p + "giao" not in out:
            continue
        gi = [p + "giao", p + "giao_mui"]
        for g in gi:
            out.remove(g)
        cuoi = max(out.index(p + s) for s in SLOT_TAY if p + s in out)
        out[cuoi + 1:cuoi + 1] = gi
    return out


def R(d):
    r = math.radians(d)
    return np.array([[math.cos(r), -math.sin(r)], [math.sin(r), math.cos(r)]])


def goc(M):
    return math.degrees(math.atan2(M[1, 0], M[0, 0]))


def em(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def dong_dang(Mp, M36, phi_truoc=None):
    """local (xoay, sx, sy) của vai sao cho Mp @ R(xoay) @ diag(sx, sy) = k R(phi): ma trận thế giới đồng dạng (không xô). Cần R(phi) trùng
    trục riêng của (Mp⁻¹)ᵀMp⁻¹ (bốn hướng cách 90°): chọn hướng gần góc của khung trước (liền theo thời gian), không có thì gần góc thế giới
    đang có; cha không co giãn lệch (mọi hướng đều được) thì giữ góc đang có. k giữ diện tích."""
    A = np.linalg.inv(Mp)
    w, V = np.linalg.eigh(A.T @ A)
    phi0 = goc(M36)
    if w[1] - w[0] < 1e-7 * w[1]:
        phi = phi0
    else:
        goc0 = math.degrees(math.atan2(V[1, 0], V[0, 0]))
        ref = phi0 if phi_truoc is None else phi_truoc
        phi = min((goc0 + 90.0 * n for n in range(-6, 7)), key=lambda p: abs(((p - ref + 180.0) % 360.0) - 180.0))
        phi = ref + ((phi - ref + 180.0) % 360.0) - 180.0
    k = math.sqrt(abs(float(np.linalg.det(M36))))
    L = k * A @ R(phi)
    sx = math.hypot(L[0, 0], L[1, 0])
    return goc(L), sx, float(np.linalg.det(L)) / sx, phi, k


def giai(Mp, p36, M36, p7, s7, p8, M8, x8, y8, s8, x8_0, dich=None, gian=GIAN, phi_truoc=None, o_truoc=None):
    """bộ giải một khung (toạ độ thế giới rig, y lên). Vào: Mp ma trận 2×2 thế giới của cha vai (xem_18); p36, M36 vai; p7 gốc bắp tay; s7, s8
    tỉ lệ riêng bắp tay, găng; p8, M8 găng đang có; x8, y8 vị trí riêng găng (khuỷu) trong hệ bắp tay; x8_0 bản dáng gốc.
    dich None: găng giữ y như đang có (giáo theo găng). ("diem", p, q, góc): găng ở góc thế giới `góc`, điểm q (hệ găng) tới p (thế giới).
    ("vung", P0, u, q, góc): găng ở góc `góc`, điểm nắm q (hệ găng) càng gần P0 càng tốt: chọn khuỷu trên lưới (góc quanh vai × độ dài bắp
    tay) cân giữa trượt dọc trục cán u, lệch ngang khỏi trục, bắp tay co giãn, và liền với khung trước (o_truoc: độ lệch nắm − P0 khung trước).
    Ra: dict local mới vai (r36, sx36, sy36), bắp tay (x7, y7, r7), găng (x8, r8; y8 giữ), lech (đv chỗ nắm lệch khỏi P0, hoặc găng lệch khỏi
    đích vì bắp tay hết co giãn), gian (bắp tay dài thêm so với dáng gốc), s (trượt dọc trục), o (độ lệch nắm − P0), phi."""
    r36, sx36, sy36, phi, k = dong_dang(Mp, M36, phi_truoc)
    M36n = k * R(phi)
    x7, y7 = np.linalg.solve(M36n, np.asarray(p7, float) - p36)
    k7 = k * math.sqrt(abs(s7[0] * s7[1]))
    k8 = k7 * math.sqrt(abs(s8[0] * s8[1]))
    s, o, lech0 = 0.0, np.zeros(2), None
    if dich is None:
        p8t, th8t = np.asarray(p8, float), goc(M8)
    elif dich[0] == "diem":
        th8t = dich[3]
        p8t = np.asarray(dich[1], float) - k8 * R(th8t) @ np.asarray(dich[2], float)
    else:
        _, P0, u, q, th8t = dich
        P0, u = np.asarray(P0, float), np.asarray(u, float)
        nv = np.array([-u[1], u[0]])
        off = k8 * R(th8t) @ np.asarray(q, float)                      # khuỷu → chỗ nắm
        al = np.radians(np.arange(0.0, 360.0, 0.5))
        st = np.arange(gian[0], gian[1] + 1e-6, 1.0)
        rr = k7 * np.hypot(x8_0 + st, y8)
        E = np.asarray(p7, float)[None, None, :] + rr[None, :, None] * np.stack([np.cos(al), np.sin(al)], 1)[:, None, :]
        dG = E + off - P0
        ss, dd = dG @ u, dG @ nv
        cost = (ss / CAN["truot"]) ** 2 + (dd / CAN["ngang"]) ** 2             + (np.maximum(0.0, st - CAN["gian_free"]) / CAN["gian"])[None, :] ** 2             + (np.maximum(0.0, -st - CAN["co_free"]) / CAN["co"])[None, :] ** 2
        if o_truoc is not None:
            cost = cost + ((dG[..., 0] - o_truoc[0]) ** 2 + (dG[..., 1] - o_truoc[1]) ** 2) / CAN["lien"] ** 2
        i, j = np.unravel_index(int(np.argmin(cost)), cost.shape)
        p8t, s, o = E[i, j], float(ss[i, j]), dG[i, j]
        lech0 = float(np.hypot(*o))
    D = p8t - p7
    dist = float(np.hypot(*D)) / k7
    xn = math.sqrt(max(dist * dist - y8 * y8, 1e-6))
    lo, hi = min(x8_0 + gian[0], x8), max(x8_0 + gian[1], x8)
    xc = min(max(xn, lo), hi)
    th7 = math.degrees(math.atan2(D[1], D[0]) - math.atan2(y8, xc))
    p8n = p7 + k7 * R(th7) @ np.array([xc, y8])
    lech = float(np.hypot(*(p8n - p8t))) if lech0 is None else lech0
    return dict(r36=r36, sx36=sx36, sy36=sy36, x7=float(x7), y7=float(y7), r7=th7 - phi, x8=xc, r8=th8t - th7,
                lech=lech, gian=xc - x8_0, s=s, o=o, phi=phi)


def tron(g0, g1, w):
    """trộn hai lời giải (cùng vai): w = 0 → g0, 1 → g1; góc theo đường ngắn."""
    if w <= 0.0:
        return g0
    if w >= 1.0:
        return g1
    g = dict(g1)
    for kk in ("r7", "r8"):
        g[kk] = g0[kk] + w * ((((g1[kk] - g0[kk]) + 180.0) % 360.0) - 180.0)
    for kk in ("x8", "gian", "s", "lech"):
        g[kk] = g0[kk] + w * (g1[kk] - g0[kk])
    return g


def bu_ti_le(l12, r12, dang, sx, sy):
    """xương giáo co giãn (sx, sy) quanh gốc xương, mà gốc nằm cách trục cán (dạng 2: 34 đv): dời bù (hệ găng) cho chỗ nắm trên trục cán
    đứng yên = co giãn quanh chỗ nắm."""
    c = R(-r12) @ (np.asarray(DIEM_NAM[dang], float) - np.asarray(l12, float))
    return R(r12) @ np.array([(1.0 - sx) * c[0], (1.0 - sy) * c[1]])


def dich_clip(che_do, M8, p8, M12, p12, l12, r12, dang, dam=None):
    """đích của găng ở một khung clip theo kiểu che_do (xem đầu tệp) → (dich, w). M8, p8, M12, p12: găng, giáo của clip (ma trận 2×2, vị trí
    thế giới); l12, r12: vị trí, góc riêng của xương giáo trong hệ găng (dáng gốc mới); dam: phần giáo trượt quá mức giữ (hệ găng) của chiêu
    mana. w: tỉ lệ trộn lời giải theo đích với lời giải "tay" (giáo xoay trong tay càng nhiều càng theo đích; 0 thì găng giữ y clip)."""
    if che_do in ("nam", "giao"):
        th12 = goc(M12)
        q = np.asarray(DIEM_NAM[dang], float)
        u = R(th12) @ np.array([math.cos(math.radians(TRUC_GIAO[dang])), math.sin(math.radians(TRUC_GIAO[dang]))])
        P0 = p8 + M8 @ q                                                # chỗ tâm găng của clip
        xoay = abs(((th12 - goc(M8) - r12) + 180.0) % 360.0 - 180.0)
        w = em(xoay / XOAY_TRON)
        if che_do == "giao":
            qs = R(-r12) @ (q - np.asarray(l12, float))                # cùng điểm trên trục cán, trong hệ xương giáo
            P0 = P0 + w * ((p12 + M12 @ qs) - P0)
        return ("vung", P0, u, q, th12 - r12), w
    if che_do == "dam" and dam is not None and np.hypot(*dam) > 1e-6:
        return ("diem", p8 + M8 @ np.asarray(dam, float), (0.0, 0.0), goc(M8)), 1.0
    return None, 0.0


# ---------------------------------------------------------------- hậu kỳ trong script nguồn (khung.Pose của quai)
class GiuGiao:
    """hậu kỳ clip của quy_lava_clip.py: gọi (t, P) sau khi clip đặt dáng (Clip.post). Nhớ phi, s của khung trước (nướng tuần tự)."""

    def __init__(self, sk, che_do, dang):
        self.sk, self.che_do, self.dang = sk, che_do, dang
        self.t, self.phi, self.o = -1.0, None, None
        self.so = dict(gian=[], lech=[], s=[])

    def __call__(self, t, P):
        from quai.khung import goc_mat  # noqa: F401
        if t < self.t:
            self.phi = self.o = None
        self.t = t
        sk = self.sk
        W = sk.the_gioi(P)
        b = {n: sk.bones[sk.bi[n]] for n in CHUOI}
        tt = {n: list(P.t.get(n, [0.0, 0.0, 0.0, 1.0, 1.0])) for n in CHUOI}
        l12 = (b["xem_12"]["x"], b["xem_12"]["y"])
        d, w = dich_clip(self.che_do, W["xem_8"][:2, :2], W["xem_8"][:2, 2], W["xem_12"][:2, :2], W["xem_12"][:2, 2], l12,
                         b["xem_12"]["rot"], self.dang)
        x8 = b["xem_8"]["x"] + tt["xem_8"][0]
        y8 = b["xem_8"]["y"] + tt["xem_8"][1]
        s7 = (b["xem_7"]["sx"] * tt["xem_7"][3], b["xem_7"]["sy"] * tt["xem_7"][4])
        s8 = (b["xem_8"]["sx"] * tt["xem_8"][3], b["xem_8"]["sy"] * tt["xem_8"][4])
        vao = (W[CHA_VAI][:2, :2], W["xem_36"][:2, 2], W["xem_36"][:2, :2], W["xem_7"][:2, 2], s7, W["xem_8"][:2, 2], W["xem_8"][:2, :2],
               x8, y8, s8, b["xem_8"]["x"])
        g = giai(*vao, phi_truoc=self.phi)
        if d is not None:
            g1 = giai(*vao, d, phi_truoc=self.phi, o_truoc=self.o)
            self.o = g1["o"]
            g = tron(g, g1, w)
        self.phi = g["phi"]
        for k_ in self.so:
            self.so[k_].append(g[k_])

        def dat(n, rot, sx=None, sy=None, x=None, y=None):
            q = tt[n]
            q[2] = q[2] + ((rot - (b[n]["rot"] + q[2]) + 180.0) % 360.0) - 180.0      # giữ vòng gần góc cũ
            if sx is not None:
                q[3], q[4] = sx / b[n]["sx"], sy / b[n]["sy"]
            if x is not None:
                q[0], q[1] = x - b[n]["x"], y - b[n]["y"]
            P.t[n] = q
        dat("xem_36", g["r36"], g["sx36"], g["sy36"])
        dat("xem_7", g["r7"], x=g["x7"], y=g["y7"])
        dat("xem_8", g["r8"], x=g["x8"], y=y8)
        sx12, sy12 = tt["xem_12"][3], tt["xem_12"][4]                         # tỉ lệ giữ (giáo phập phồng) nhưng quanh chỗ nắm
        d12 = bu_ti_le(l12, b["xem_12"]["rot"], self.dang, sx12, sy12)
        P.t["xem_12"] = [float(d12[0]), float(d12[1]), 0.0, sx12, sy12]


# ---------------------------------------------------------------- sửa thẳng file .atomik
def _ad():
    import os
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "mo_xe"))
    import atomik_dang as AD
    return AD


def doi_thu_tu(J):
    """đổi thứ tự slot (và att theo slot) của J tại chỗ; trả bảng slot cũ → mới (None nếu không đổi)."""
    ten = [s["name"] for s in J["slots"]]
    moi = thu_tu_slot(ten)
    if moi == ten:
        return None
    ms = {ten.index(n): i for i, n in enumerate(moi)}
    assert all(a["slot"] == i for i, a in enumerate(J["atts"])), "att không theo thứ tự slot"
    slots = [None] * len(ten)
    atts = [None] * len(J["atts"])
    for o, n in ms.items():
        s = dict(J["slots"][o])
        if s.get("att", -1) >= 0:
            s["att"] = ms[s["att"]]                                     # att i thuộc slot i
        slots[n] = s
        a = dict(J["atts"][o])
        a["slot"] = n
        atts[n] = a
    J["slots"], J["atts"] = slots, atts
    for an in J["anims"]:
        for k in an.get("sa") or []:
            k["slot"] = ms[k["slot"]]
        for k in an.get("sk") or []:
            k["slot"] = ms[k["slot"]]
            k["atts"] = [ms[a] if a >= 0 else a for a in k["atts"]]
    return ms


def _rut(ts, V, tol):
    """bỏ khoá thừa: giữ khoá nếu nội suy thẳng giữa hai khoá giữ kề không bám được mẫu trong khoảng (sai > tol). V: (n, c)."""
    n = len(ts)
    giu = [0]
    i = 0
    while i < n - 1:
        j = i + 1
        while j + 1 < n:
            u = (ts[i + 1:j + 2] - ts[i]) / (ts[j + 1] - ts[i])
            Lp = V[i] + (V[j + 1] - V[i]) * u[:, None]
            if np.abs(Lp - V[i + 1:j + 2]).max() > tol:
                break
            j += 1
        giu.append(j)
        i = j
    return giu


def _khoa(ts, V, loai, buoc=()):
    """khoá .atomik nội suy thẳng; buoc: chỉ số mẫu đứng ngay trước một bước nhảy 360° → khoá giữ giá trị (kiểu 1)."""
    giu = sorted(set(_rut(ts, V, DUNG_SAI[loai])) | set(buoc) | {b + 1 for b in buoc})
    out = []
    for i in giu:
        kieu = 1 if i in buoc else 0
        if loai == 0:
            out += [round(float(ts[i]), 5), round(float(V[i, 0]), 4), kieu, 0, 0, 0, 0]
        else:
            out += [round(float(ts[i]), 5), round(float(V[i, 0]), 5), round(float(V[i, 1]), 5), kieu, 0, 0, 0, 0, 0, 0, 0, 0]
    return out


def _gan_vong(v, goc_cu):
    return v + 360.0 * round((goc_cu - v) / 360.0)


def _m(w):
    return np.array([[w[0], w[1]], [w[2], w[3]]]), np.array([w[4], w[5]])


def sua_clip(AD, J0, J, ci, pre, che_do, dang, fps=120):
    """viết lại khoá xoay / dời / tỉ lệ của chuỗi tay cầm giáo (tiền tố pre) trong clip ci. J0: rig gốc (lấy mẫu chuyển động cũ), J: rig mới
    (xương giáo đã dời). Trả số liệu bắp tay giãn, găng lệch khỏi đích, trượt dọc trục."""
    an = J["anims"][ci]
    bi = {b["name"]: i for i, b in enumerate(J["bones"])}
    ix = {n: bi[pre + n] for n in CHUOI + (CHA_VAI,)}
    B = {n: J["bones"][ix[n]] for n in CHUOI}
    l12 = (B["xem_12"]["x"], B["xem_12"]["y"])
    r12 = B["xem_12"]["rot"]
    dur = an["dur"]
    ts = np.unique(np.r_[np.arange(0.0, dur, 1.0 / fps), dur])
    # clip gốc có cặp khoá xoay vòng ~360° trong chớp mắt (chiêu cuối: bắp tay −296° → 64° trong 0,01 s, cả tay quét một vòng giữa hai khoá):
    # lấy mẫu đúng giờ khoá, bỏ mẫu lọt giữa cặp đó → bản mới nhảy bước (khoá giữ) thay vì quét vòng
    tren, b_ = [], ix["xem_12"]
    while b_ is not None and b_ >= 0:
        tren.append(b_)
        b_ = J0["bones"][b_].get("parent", -1)
    cam_t, mau_t = [], []
    for x in J0["anims"][ci]["tls"]:
        if x["bone"] in tren and x["type"] == 0:
            K = x["keys"]
            for i in range(0, len(K) - 7, 7):
                mau_t += [K[i], K[i + 7]]
                if abs(K[i + 8] - K[i + 1]) >= 180.0 and K[i + 7] - K[i] <= 0.05:
                    cam_t.append((K[i], K[i + 7]))
    if cam_t:
        ts = np.unique(np.r_[ts, [t for t in mau_t if 0.0 <= t <= dur]])
        ts = np.array([t for t in ts if not any(a + 1e-6 < t < b - 1e-6 for a, b in cam_t)])
    P = AD.Pose(J0)
    dam_l = [None] * len(ts)
    if che_do == "dam":                                                 # phần giáo trượt tới quá MỨC GIỮ (trung vị độ trượt khác 0)
        tl = [x for x in an["tls"] if x["bone"] == ix["xem_12"] and x["type"] == 1]
        if tl:
            S = np.array([AD.s2(tl[0]["keys"], t) for t in ts])
            L = np.hypot(*S.T)
            muc = float(np.median(L[L > 0.05 * L.max()])) if L.max() > 1e-3 else 0.0
            dam_l = [S[i] * max(0.0, L[i] - muc) / L[i] if L[i] > 1e-6 else None for i in range(len(ts))]
    rows = {n: [] for n in ("xem_36", "xem_7", "xem_8")}
    so = dict(gian=[], lech=[], s=[])
    phi = o_ = None
    for k, t in enumerate(ts):
        P.at(ci, t)
        M, p = {}, {}
        for n in ix:
            M[n], p[n] = _m(P.w[ix[n]])
        l = {n: P.l[ix[n]].copy() for n in CHUOI}
        d, w = dich_clip(che_do, M["xem_8"], p["xem_8"], M["xem_12"], p["xem_12"], l12, r12, dang, dam_l[k])
        vao = (M[CHA_VAI], p["xem_36"], M["xem_36"], p["xem_7"], (l["xem_7"][3], l["xem_7"][4]), p["xem_8"], M["xem_8"], l["xem_8"][0],
               l["xem_8"][1], (l["xem_8"][3], l["xem_8"][4]), B["xem_8"]["x"])
        g = giai(*vao, phi_truoc=phi)
        if d is not None and d[0] == "vung":
            g1 = giai(*vao, d, phi_truoc=phi, o_truoc=o_)
            o_ = g1["o"]
            g = tron(g, g1, w)
        elif d is not None:
            g = giai(*vao, d, phi_truoc=phi)
        phi = g["phi"]
        for k_ in so:
            so[k_].append(g[k_])
        rows["xem_36"].append((_gan_vong(g["r36"], l["xem_36"][2]), l["xem_36"][0], l["xem_36"][1], g["sx36"], g["sy36"]))
        rows["xem_7"].append((_gan_vong(g["r7"], l["xem_7"][2]), g["x7"], g["y7"], l["xem_7"][3], l["xem_7"][4]))
        rows["xem_8"].append((_gan_vong(g["r8"], l["xem_8"][2]), g["x8"], l["xem_8"][1], l["xem_8"][3], l["xem_8"][4]))
    bo = {ix[n] for n in CHUOI}
    # bỏ khoá cũ của chuỗi tay; xương giáo chỉ bỏ xoay + dời (tỉ lệ giữ: trò idle giáo phập phồng co / phình quanh chỗ nắm, không rời tay)
    an["tls"] = [x for x in an["tls"] if x["bone"] not in bo or (x["bone"] == ix["xem_12"] and x["type"] == 2)]
    for n, r in rows.items():
        A = np.array(r)
        b = B[n]
        rot = A[:, 0] - b["rot"]
        buoc = [i for i in range(len(rot) - 1) if abs(rot[i + 1] - rot[i]) > 180.0]
        mv = np.c_[A[:, 1] - b["x"], A[:, 2] - b["y"]]
        sc = np.c_[A[:, 3] / b["sx"], A[:, 4] / b["sy"]]
        if np.abs(rot).max() > 1e-4:
            an["tls"].append({"bone": ix[n], "type": 0, "keys": _khoa(ts, rot[:, None], 0, buoc)})
        if np.abs(mv).max() > 1e-4:
            an["tls"].append({"bone": ix[n], "type": 1, "keys": _khoa(ts, mv, 1)})
        if np.abs(sc - 1.0).max() > 1e-5:
            an["tls"].append({"bone": ix[n], "type": 2, "keys": _khoa(ts, sc, 2)})
    for x in [x for x in an["tls"] if x["bone"] == ix["xem_12"] and x["type"] == 2]:     # tỉ lệ giáo giữ: dời bù cho co giãn quanh chỗ nắm
        K, kd = x["keys"], []
        for i in range(0, len(K), 12):
            d12 = bu_ti_le(l12, r12, dang, K[i + 1], K[i + 2])
            kd += [K[i], round(float(d12[0]), 5), round(float(d12[1]), 5), int(K[i + 3]) if int(K[i + 3]) in (0, 1) else 0] + [0] * 8
        an["tls"].append({"bone": ix["xem_12"], "type": 1, "keys": kd})
    out = {k_: (min(v), max(v)) for k_, v in so.items()}
    out["_chuoi"] = (ts, so)
    return out


def sua_file(vao, ra, dang):
    import copy
    import gzip
    import json
    import struct
    AD = _ad()
    J0, img, ver = AD.load(vao)
    J = copy.deepcopy(J0)
    bi = {b["name"]: i for i, b in enumerate(J["bones"])}
    doi_thu_tu(J)                                                       # 1. thứ tự lớp
    print("thứ tự slot mới:", ", ".join(s["name"] for s in J["slots"]))
    dx, dy = DOI_GIAO[2]                                                # 2. dời xương giáo dạng 2 (và bản n_ trong rig gộp dạng 1)
    for p in (("",) if dang == 2 else ()) + (("n_",) if "n_xem_12" in bi else ()):
        b = J["bones"][bi[p + "xem_12"]]
        print(f"dời {p}xem_12 ({b['x']:.3f}, {b['y']:.3f}) → ({b['x'] + dx:.3f}, {b['y'] + dy:.3f})")
        b["x"], b["y"] = b["x"] + dx, b["y"] + dy
    for ci, an in enumerate(J["anims"]):                                # 3. clip
        for p in [""] + (["n_"] if an["name"] == "evolve" and "n_xem_12" in bi else []):
            cd = CHE_DO.get(an["name"], "tay")
            so = sua_clip(AD, J0, J, ci, p, cd, 2 if (p == "n_" or dang == 2) else 1)
            print(f"  {an['name']:7s} {p or '-':2s} {cd:4s} bắp tay dài thêm {so['gian'][0]:+6.1f}..{so['gian'][1]:+6.1f} | trượt dọc cán "
                  f"{so['s'][0]:+6.1f}..{so['s'][1]:+6.1f} | găng lệch khỏi đích {so['lech'][1]:.1f} đv")
    g = J.get("game") or {}                                             # 4. chỗ bắn tia: xương mieng ở khung nhả của cast
    if "cast" in (g.get("hitClips") or []) and "mieng" in bi:
        tc = g["hitTimes"][g["hitClips"].index("cast")]
        ci = next(i for i, a in enumerate(J["anims"]) if a["name"] == "cast")
        q = AD.Pose(J).at(ci, tc).bone_pt(bi["mieng"])
        cu = list(g.get("muzzle") or [])
        g["muzzle"] = [round(float(q[0]), 2), round(float(q[1]), 2)]
        print(f"muzzle (cast {tc} s): {cu} → {g['muzzle']}")
    b = open(vao, "rb").read()                                          # ảnh giữ nguyên từng byte
    raw = gzip.decompress(b[6:])
    n = struct.unpack("<i", raw[:4])[0]
    m = struct.unpack("<i", raw[4 + n:8 + n])[0]
    png = raw[8 + n:8 + n + m]
    jb = json.dumps(J, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    body = struct.pack("<i", len(jb)) + jb + struct.pack("<i", len(png)) + png
    open(ra, "wb").write(b"ATMK" + struct.pack("<H", ver) + gzip.compress(body, 9))
    print("ghi", ra, len(b), "→", len(open(ra, "rb").read()), "byte")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    a = sys.argv[1:]
    if a and a[0] == "sua":
        sua_file(a[1], a[2], int(a[3]))
    else:
        print(__doc__)

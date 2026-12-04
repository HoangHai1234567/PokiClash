# -*- coding: utf-8 -*-
"""Rồng vây: clip RIÊNG của mình, dựng ở TẦNG ĐIỀU KHIỂN của rig gốc (người dùng 2026-11-12: appear uốn lượn bay vào rồi gầm; đánh
thường quật đuôi mạnh; chiêu mana ngả người lấy đà cánh rồi quạt một phát mạnh; chiêu cuối biến tấu từ bản đang có).

Rig gốc (`monster_3458`) điều khiển thân sau bằng 5 điểm của một đường cong (xương `quxian*`, 8 đốt `H_shenti*` chạy trên đó bằng
path constraint), đuôi là chuỗi FK `weiba*`, cánh là các chuỗi `*chibang*`. Clip mới KHÔNG viết khoá cho từng đốt đã nướng (thân sẽ
gãy), mà ghép / co giãn thời gian / pha trộn / cộng thêm trên GIÁ TRỊ ĐIỀU KHIỂN của các clip của họ (trường `u`, `p` của
`mo_xe/chay.py sample`), rồi đưa lại cho runtime Spine thật nướng (extra.json) → lấy mẫu `l` → `rong_vay_rig.py` dùng như clip của họ.

    rong_vay_clip.py dung                 ghép, ghi <scan>/lam_clip/rv_extra.json
    rong_vay_clip.py xem [clip,..] [n]    tờ khung trên rig gốc bằng runtime thật → <scan>/lam_clip/khung/<clip>.jpg (xem nhịp, dáng)
    rong_vay_clip.py mau                  lấy mẫu 30 khung/giây → <scan>/sample_moi.json (rong_vay_rig.py đọc)
Chạy qua quai/khoa.py chrome (xem, mau mở Chrome ngầm)."""
import json
import math
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rong_vay_bo_cuc as BC  # noqa: E402

FPS = 30.0
SCAN = os.path.join(BC.sxs(), "scan", BC.MON)
LAM = os.path.join(SCAN, "lam_clip")           # bản chép rig gốc (skel, atlas, png) + rv_extra.json
I = json.load(open(os.path.join(SCAN, "info.json"), encoding="utf-8"))
TEN = [b["name"] for b in I["bones"]]
B0 = np.array([[b["x"], b["y"], b["rot"], b["sx"], b["sy"]] for b in I["bones"]], float)
PATHS = [p["name"] for p in I["path"]]
_S = None


def nhom(*dk):
    """mặt nạ xương theo điều kiện tên: chuỗi con hoặc hàm."""
    m = np.zeros(len(TEN), bool)
    for d in dk:
        m |= np.array([(d(n) if callable(d) else d in n) for n in TEN])
    return m


CANH = nhom("chibang")                                                     # mọi xương cánh (màng, sống, dải cạnh)
DUOI = nhom("weiba", lambda n: n in ("bone30", "bone31", "bone32", "bone33", "bone34"))
MO = nhom(lambda n: n in ("bone10", "bone11"))                             # mỏ trên, mỏ dưới
DC = nhom("quxian")                                                        # điểm điều khiển đường cong thân sau
ix = TEN.index


class Dang:
    """một dáng ở tầng điều khiển: u (số xương, 5) = x, y, xoay, tỉ lệ x, y CHƯA áp ràng buộc; p (8) vị trí trên đường cong."""

    def __init__(self, u, p):
        self.u, self.p = u, p

    def chep(self):
        return Dang(self.u.copy(), self.p.copy())

    def tron(self, B, w, mat_na=None):
        """pha về dáng B: w vô hướng; mat_na chọn xương (đường cong p chỉ pha khi không có mặt nạ hoặc mặt nạ gồm điểm điều khiển)."""
        ww = np.full(len(TEN), float(w)) if mat_na is None else np.where(mat_na, float(w), 0.0)
        u = self.u + (B.u - self.u) * ww[:, None]
        p = self.p + (B.p - self.p) * (float(w) if (mat_na is None or mat_na[DC].any()) else 0.0)
        return Dang(u, p)

    def xoay(self, ten, do):
        self.u[ix(ten), 2] += do
        return self

    def doi(self, ten, dx, dy):
        self.u[ix(ten), 0] += dx
        self.u[ix(ten), 1] += dy
        return self


def nap():
    global _S
    if _S is None:
        S = json.load(open(os.path.join(SCAN, "sample_dk.json"), encoding="utf-8"))
        _S = {c: (float(v["dur"]), np.array([f["u"] for f in v["frames"]], float), np.array([f["p"] for f in v["frames"]], float))
              for c, v in S.items()}
    return _S


def dk(clip, t, lap=False):
    """dáng điều khiển của clip gốc ở giây t (nội suy thẳng giữa hai khung 30/giây)."""
    dur, U, P = nap()[clip]
    x = ((t % dur) if lap else min(max(t, 0.0), dur)) * FPS
    i0 = min(int(x), len(U) - 1)
    i1 = min(i0 + 1, len(U) - 1)
    w = x - i0
    return Dang(U[i0] * (1 - w) + U[i1] * w, P[i0] * (1 - w) + P[i1] * w)


def nghi():
    return dk("idle_01", 0.0)


def em(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def ra(x, k=2.0):                      # nhanh rồi chậm
    x = min(1.0, max(0.0, x))
    return 1 - (1 - x) ** k


def vao(x, k=2.0):                     # chậm rồi nhanh
    x = min(1.0, max(0.0, x))
    return x ** k


def cung(t, t0, t1, t2, t3):
    """0 → 1 (t0..t1) giữ → 0 (t2..t3), mép êm."""
    if t <= t0 or t >= t3:
        return 0.0
    if t < t1:
        return em((t - t0) / (t1 - t0))
    if t <= t2:
        return 1.0
    return 1.0 - em((t - t2) / (t3 - t2))


def cong(moc, t, kieu=None):
    """đường thời gian từng đoạn: moc = [(giây ra, giây nguồn), ...]; kieu[i] = hàm dịu của đoạn i (mặc định thẳng)."""
    if t <= moc[0][0]:
        return moc[0][1]
    for i in range(len(moc) - 1):
        (a, x), (b, y) = moc[i], moc[i + 1]
        if t <= b:
            w = (t - a) / (b - a)
            if kieu and kieu[i]:
                w = kieu[i](w)
            return x + (y - x) * w
    return moc[-1][1]


def ha_mo(D, w):
    """há mỏ w (0..1): như họ làm ở skill_02 (mỏ dưới xoay tới −36°, mỏ trên +3°); cộng lên dáng đang có nhưng không vượt mức đó."""
    D.u[ix("bone11"), 2] = min(D.u[ix("bone11"), 2], B0[ix("bone11"), 2] - 9.6) - 26.0 * w
    D.u[ix("bone10"), 2] += 3.0 * w
    return D


# ---------------------------------------------------------------- 4 clip
def cast(t):
    """CHIÊU MANA 1,60 s: ngả người lấy đà, cánh GIƠ CAO XOÈ HẲN MẶT (0,14 → 0,46, giữ tới 0,60), quạt một phát mạnh xuống – ra trước
    (0,60 → 0,76, sự kiện phun 0,72), dư lực, cánh êm về.
    Nguồn: skill_01 của họ ("giơ cánh chém": cánh giơ xoè ở 0,39 s, đập xuống ở 0,59 s, lướt ra trước ở 0,78 s). Bản đầu dựng trên
    skill_02 bị người dùng trả ("chiêu bắn chưa thấy quạt cánh"): ở skill_02 cánh "giơ" là lật nghiêng mỏng như vạch rồi đập về
    gần dáng nghỉ, mắt không thấy cung quạt. Thêm: ngả lưng +8° lúc lấy đà, chúi −7° lúc quạt, há mỏ lúc quạt, đuôi giảm còn 60%,
    bỏ nhịp thu cánh phụ ở cuối clip nguồn ("quạt MỘT phát")."""
    R = nghi()
    moc = [(0.0, 0.0), (0.14, 0.17), (0.46, 0.39), (0.62, 0.47), (0.76, 0.62), (0.98, 0.80), (1.60, 1.3667)]
    kieu = [em, em, None, None, lambda w: ra(w, 1.8), em]     # cú quạt chạy đúng tốc độ của clip nguồn (cánh họ đập trong ~0,1 s)
    tau = cong(moc, t, kieu)
    S = dk("skill_01", tau)
    D = S.chep()
    D.u[DUOI] = R.tron(S, 0.60).u[DUOI]
    # cú nhún chúi đầu mở màn của skill_01 (0 → 0,2 s) giảm còn 45%: người dùng tả "hơi ngả người lại", không cúi trước
    k0 = 1.0 - 0.55 * cung(t, 0.0, 0.10, 0.16, 0.34)
    if k0 < 1.0:
        D = R.tron(D, k0)
    if t > 0.90:        # sau cú quạt cánh giữ dáng vừa lướt ra trước rồi êm về dáng nghỉ (bỏ nhịp thu cánh lật mỏng của clip nguồn)
        Q = dk("skill_01", cong(moc, 0.90, kieu))
        D.u[CANH] = Q.tron(R, em((t - 0.98) / 0.50), CANH).u[CANH]
    nga = 8.0 * cung(t, 0.16, 0.46, 0.60, 0.68) - 7.0 * cung(t, 0.62, 0.74, 0.90, 1.30)
    D.xoay("zhixin", nga)
    D.doi("zhixin", -40.0 * cung(t, 0.16, 0.46, 0.60, 0.68) + 55.0 * cung(t, 0.62, 0.74, 0.92, 1.35), 0.0)
    ha_mo(D, 0.8 * cung(t, 0.58, 0.68, 0.92, 1.12))
    return D


def attack(t):
    """ĐÒN THƯỜNG 1,05 s: quật đuôi. Lấy đà 0 → 0,32 (thu người, đuôi vung lên quá lưng), quật 0,32 → 0,44 (đuôi bổ xuống phía
    trước, sự kiện trung 0,44), dư lực tới 0,62, về. Nguồn: phần đuôi + thân của skill_02 (đuôi của họ vung lên ở 0,37 rồi bổ xuống
    ở 0,57); cánh chỉ lấy 30% (giữ thăng bằng), để mắt người xem dồn vào đuôi; lúc quật thân chúi tới."""
    R = nghi()
    tau = cong([(0.0, 0.0), (0.32, 0.37), (0.44, 0.57), (0.62, 0.73), (1.05, 1.667)], t,
               [em, lambda w: vao(w, 1.5), lambda w: ra(w, 1.6), em])
    S = dk("skill_02", tau)
    D = S.chep()
    Dc = R.tron(S, 0.30)
    D.u[CANH] = Dc.u[CANH]
    k = cung(t, 0.34, 0.44, 0.60, 0.95)
    D.xoay("zhixin", -7.0 * k)
    D.doi("zhixin", 60.0 * k, -25.0 * k)
    # ngọn đuôi vút thêm lúc quật (trễ pha ra ngọn), rồi nảy lại
    for j, (b, a) in enumerate((("weiba3", 10.0), ("weiba4", 16.0), ("weiba5", 22.0))):
        D.xoay(b, -a * cung(t, 0.36 + 0.02 * j, 0.45 + 0.02 * j, 0.50 + 0.02 * j, 0.70 + 0.03 * j)
               + 0.45 * a * cung(t, 0.56 + 0.02 * j, 0.68 + 0.02 * j, 0.72 + 0.02 * j, 0.92))
    # khung quật: đuôi vươn dài thêm dọc xương (vệt nhoè chuyển động), co lại ngay sau khung trúng
    kd = cung(t, 0.37, 0.42, 0.46, 0.56)
    for b, a in (("weiba2", 0.10), ("weiba3", 0.18), ("weiba4", 0.24), ("weiba5", 0.24)):
        D.u[ix(b), 3] *= 1.0 + a * kd
    return D


def skill(t):
    """CHIÊU CUỐI 2,33 s (biến tấu skill_03 của họ: dựng thẳng người, xoè cánh, giữ, hạ): thêm HÁ MỎ GẦM suốt lúc giữ (họ ngậm
    mỏ), đầu rung, và cánh VỖ HAI NHỊP lúc giữ (lấy nhịp đập của skill_02 pha 55% lên dáng cánh đang xoè). Sự kiện gam 0,70,
    het_gam 1,50 giữ nguyên."""
    S = dk("skill_03", t)
    D = S.chep()
    g = cung(t, 0.55, 0.72, 1.48, 1.72)
    ha_mo(D, g)
    D.xoay("tou", g * 2.6 * math.sin(2 * math.pi * 11.0 * t))
    D.xoay("Q_shenti5", g * 1.6 * math.sin(2 * math.pi * 11.0 * t + 1.1))
    # hai nhịp vỗ: 0,74 → 1,12 và 1,12 → 1,50; mỗi nhịp chạy đoạn 0,40 → 0,92 của skill_02 (giơ, đập, dư lực)
    for a, b in ((0.74, 1.12), (1.12, 1.50)):
        if a <= t <= b:
            x = (t - a) / (b - a)
            V = dk("skill_02", 0.40 + 0.52 * x)
            D = D.tron(V, 0.55 * math.sin(math.pi * x) ** 0.8, CANH)
    return D


BAY = 1.05          # appear: bay vào tới giây này
GAM0, GAM1 = 1.38, 1.92


def appear(t):
    """APPEAR 2,45 s: uốn lượn bay vào (0 → 1,05: dáng bay run_01 của họ, cả con dời từ sau – trên vào chỗ theo đường lượn sóng,
    thân nghiêng theo dốc đường bay), hãm lại thu về dáng nghỉ, rồi GẦM (1,2 → 2,0: vươn người giơ cánh như dáng 0,40 s của
    skill_01, há mỏ, đầu rung), về dáng nghỉ."""
    R = nghi()
    F = dk("run_01", t * 1.0, lap=True)
    w_bay = 1.0 - em((t - (BAY - 0.30)) / 0.42)             # 1 = dáng bay, 0 = dáng nghỉ
    D = R.tron(F, w_bay)
    e = ra(t / BAY, 2.4)
    con = (1.0 - e)
    dx = -900.0 * con
    song = math.sin(2 * math.pi * 1.25 * t + 0.4)
    dy = 300.0 * con + 150.0 * song * con ** 0.6
    doc = (150.0 * 2 * math.pi * 1.25 * math.cos(2 * math.pi * 1.25 * t + 0.4) * con ** 0.6) / 900.0   # dốc tương đối của đường bay
    D.doi("all", dx, dy)
    D.xoay("zhixin", 16.0 * doc * con ** 0.3)
    # gầm
    # thân vươn theo dáng 0,40 s của skill_01 (pha 78%); CÁNH lấy trọn dáng xoè 0,42 s của skill_03: pha cánh nửa chừng giữa hai
    # mặt thì màng bị ép mỏng thành vạch (đã thử pha 62% cả con theo skill_03: cánh mỏng, đuôi cuộn tự đè)
    g = cung(t, 1.14, GAM0, GAM1, 2.40)
    D = D.tron(dk("skill_01", 0.40), 0.78 * g, ~CANH)
    D = D.tron(dk("skill_03", 0.42), g, CANH)
    gm = cung(t, GAM0 - 0.10, GAM0 + 0.04, GAM1, GAM1 + 0.20)
    ha_mo(D, gm)
    D.xoay("tou", gm * (-7.0 + 2.8 * math.sin(2 * math.pi * 12.0 * t)))
    D.xoay("Q_shenti5", gm * 1.7 * math.sin(2 * math.pi * 12.0 * t + 1.0))
    for n in (n for n, m in zip(TEN, CANH) if m and n in ("R_chibang11", "R_chibang15", "R_chibang18", "L_chibang", "L_chibang4", "L_chibang7")):
        D.xoay(n, gm * 2.2 * math.sin(2 * math.pi * 9.0 * t + 0.7))
    return D


# ================================================ WIN / LOSE (2026-12-04, thang_thua/DAC_TA.md): hộp kết quả trận + sân lúc kết trận,
# phát LẶP. Rồng vây bay lơ lửng (không chân): đứng tại chỗ = lượn tại chỗ, không lao. win: khung đầu = khung cuối = khung 0 idle (nền
# là idle chạy đúng 2 vòng trong clip, mọi lớp cộng thêm về 0 ở hai đầu); lose: cả vòng ở dáng XÌU (khung đầu = khung cuối).
VAY_LUNG = ("bone71", "bone73", "bone75", "bone76", "bone78", "bone79", "bone80", "bone83", "bone86", "bone89", "bone91", "bone92")
CO = ("Q_shenti2", "Q_shenti3", "Q_shenti4", "Q_shenti5")          # cổ, gốc → đầu
DUOI_X = ("weiba2", "weiba3", "weiba4", "weiba5")                    # đuôi, gốc → ngọn (gốc weiba giữ chỗ nối vòng cuộn)
MAT = {}                                                            # clip → hàm(t) mắt nhắm (slot P_yanjing02 của con gốc)
D_WIN, D_LOSE = 2.5, 3.0
W_CAP = ((0.64, 0.74, 0.77, 0.82), (0.92, 1.02, 1.05, 1.10))       # hai phát "cạp": bắt đầu há, há to nhất, bắt đầu sập, sập kín
W_QUAT = 1.46                                                      # NỆN: thân sau (đáy vòng cuộn) dập xuống chạm đất, đuôi quật cùng lúc
L_THO = 1.62                                                       # thở dài: xẹp sâu nhất (phì hơi)


def ha_em(D, w):
    """há mỏ w (0..1.15) LIỀN mạch (w = 0 trả đúng dáng đang có; ha_mo ở trên kẹp mỏ dưới ngay cả khi w = 0): mỏ dưới tới mức
    của họ ở skill_02 (−36° so với dáng gốc) × w, mỏ trên +3° × w. Mỏ dưới quay quanh gốc xương bone11 (bản lề) nên vẫn dính đầu."""
    if w <= 0:
        return D
    cur = D.u[ix("bone11"), 2]
    dich = min(cur, B0[ix("bone11"), 2] - 9.6) - 26.0
    D.u[ix("bone11"), 2] = cur + (dich - cur) * w
    D.u[ix("bone10"), 2] += 3.0 * w
    return D


def xung(t, a, b, c, d, k=2.2):
    """xung 0 → 1 → 0: lên nhanh (a..b, ra), giữ (b..c), sập rất nhanh (c..d, vào)."""
    if t <= a or t >= d:
        return 0.0
    if t < b:
        return ra((t - a) / (b - a), k)
    if t <= c:
        return 1.0
    return 1.0 - vao((t - c) / (d - c), 1.6)


VONG = DC | DUOI      # vòng cuộn thân sau (điểm điều khiển đường cong) + cả chuỗi đuôi, vây đuôi: lấy từ idle (đuôi của skill_03 trên
                      # gốc đuôi của idle bẻ gập ở khớp weiba → weiba2, lộ mép cắt)
DUOI_VUNG = (40.0, 35.0, 60.0, 85.0, 110.0)      # góc THẾ GIỚI weiba..weiba5 lúc vung đuôi lên (cong lên bên phải ngực, vây chổng cao)
DUOI_QUAT = (-20.0, -30.0, -36.0, -38.0, -34.0)  # lúc quật: duỗi chéo xuống phải, vây đập đất
NEN_SAU = 175.0                                    # nện: thân hạ (đơn vị tầng điều khiển, ~0,44 px rig) cho đáy vòng cuộn chạm đất


def roi_nen(t):
    """độ rơi của cú nện (0..1): rơi nhanh dần 1,30 → W_QUAT, giữ 0,06 s, bật về (nhanh rồi chậm) tới W_QUAT + 0,40. Dạng non bay
    cao hơn so với thân: rong_vay_rig.py hạ thêm zhixin theo đúng đường này để đáy vòng cuộn của nó cũng chạm đất."""
    if t < 1.30:
        return 0.0
    if t < W_QUAT:
        return vao((t - 1.30) / (W_QUAT - 1.30), 2.0)
    if t < W_QUAT + 0.06:
        return 1.0
    return 1.0 - ra((t - W_QUAT - 0.06) / 0.34, 2.2)


def dat_duoi(D, goc, w):
    """xoay chuỗi đuôi weiba..weiba5 về góc THẾ GIỚI goc (độ) với trọng số w[j] từng đốt; góc thế giới = xoay zhixin + cộng dồn
    xoay cục bộ các đốt (cha của weiba là zhixin). Đi đường ngắn nhất quanh góc đang có."""
    acc = D.u[ix("zhixin"), 2]
    for b, g, wj in zip(("weiba",) + DUOI_X, goc, w):
        cur = D.u[ix(b), 2]
        loc = cur + ((g - acc - cur + 180.0) % 360.0 - 180.0)
        D.u[ix(b), 2] = cur + (loc - cur) * wj
        acc += D.u[ix(b), 2]
    return D


def win(t):
    """WIN 2,50 s (cá sấu băng / rồng vây lì lợm, nặng). Thân trước, đầu, cánh theo skill_03 của họ (dựng người, xoè cánh); VÒNG CUỘN
    thân sau (đường cong) và cả chuỗi đuôi giữ theo idle đang chạy: skill_03 xoắn vòng cuộn lại trong 0,14 → 0,30 s, dạng 1 thân ngắn rách
    lưới giữa vòng xoắn (chiêu cuối sẵn có cũng vậy ở 0,22 s); đã thử dựng trên skill_01 (giơ cánh chém) thì cánh gần che mất mỏ.
    NÉN (0 → 0,28: khung nhún 0,14 s của skill_03: cúi đầu, cánh xếp, thân hạ) → NHỔM thân trước, ƯỠN ngực, cánh xoè giơ cao
    (0,28 → 0,60: dáng nửa dựng 0,30 s, cánh trọn dáng xoè 0,42 s) → hai phát "CẠP" há thật to rồi sập mỏ, đầu thúc tới mỗi phát
    (sự kiện gam 0,74 và 1,02), vây gai trên lưng rung → NỆN: nhổm cao, cánh giơ, đuôi vung cong lên (1,08 → 1,30) rồi cả thân sau
    DẬP xuống chạm đất, đuôi quật chéo xuống đập vây vào đất (sóng gốc → ngọn), thân nén (cham_dat 1,46) → cánh đập một nhịp mạnh
    đẩy thân bật về chỗ cũ, nảy quá một chút (1,50 → 1,90) → hếch cằm nhắm mắt tự đắc (1,78 → 2,04) → hạ về (1,90 → 2,42: đi ngược
    skill_03 0,34 → 0,14 → 0) → khung 0 idle."""
    di = nap()["idle_01"][0]
    R = dk("idle_01", t * (2.0 * di / D_WIN), lap=True)              # idle chạy 2 vòng: hai đầu clip trùng khung 0 idle
    tau = cong([(0.0, 0.0), (0.28, 0.14), (0.60, 0.30), (1.90, 0.34), (2.24, 0.14), (2.42, 0.0), (D_WIN, 0.0)], t,
               [em, lambda w: ra(w, 1.7), None, em, em, None])
    S = dk("skill_03", tau)                                          # skill_03 khung 0 = idle khung 0
    w = 1.0 if t < 2.26 else 1.0 - em((t - 2.26) / 0.20)
    D = R.tron(S, w, ~CANH & ~VONG)
    D.p = R.p.copy()
    # cánh: đi đúng nhịp mở của skill_03 tới dáng xoè 0,42 s rồi giữ (pha cánh nửa chừng hai mặt thì màng mỏng thành vạch: lên nhanh);
    # lúc hạ về pha sang idle đang ở đoạn cánh giơ ra sau (pha idle 0,6 → 1,1) rồi idle tự quạt xuống khung 0
    tau_w = cong([(0.0, 0.0), (0.28, 0.14), (0.58, 0.42)], t, [em, lambda w: ra(w, 1.7)])
    wc = cung(t, 0.06, 0.40, 1.92, 2.30)
    D = D.tron(dk("skill_03", tau_w), wc, CANH)
    # lúc giữ cánh xoè không đứng im: gốc sáu chuỗi cánh lắc chậm lệch pha (trước cú nện)
    gw = cung(t, 0.50, 0.62, 1.04, 1.18)
    for k, n in enumerate(("R_chibang11", "R_chibang15", "R_chibang18", "L_chibang", "L_chibang4", "L_chibang7")):
        D.xoay(n, gw * 3.0 * math.sin(2 * math.pi * 2.2 * t + 0.6 * k))
    # nện: cánh giơ cao lúc lấy đà và lúc rơi (đoạn giơ 0,40 của skill_02), chạm đất thì đập xuống một nhịp mạnh, nhanh (0,40 → 0,92
    # trong 0,16 s: lúc màng cánh quay nghiêng thành vạch chỉ qua 1–2 khung) rồi nhả về dáng xoè, đẩy thân bật lên lại
    wl = 0.6 * cung(t, 1.10, 1.30, 1.60, 1.86)
    if wl > 0:
        D = D.tron(dk("skill_02", 0.40 + 0.52 * ra(min(1.0, max(0.0, (t - W_QUAT) / 0.16)), 1.6)), wl, CANH)
    # nén lấy đà rồi bật (cả con): hạ thấp, chúi; bật lên quá đà nhẹ
    nen = cung(t, 0.04, 0.24, 0.28, 0.42)
    bat = cung(t, 0.40, 0.56, 0.60, 0.84)
    # nện: nhổm lên lấy đà (1,08 → 1,28) → rơi nhanh dần (1,30 → W_QUAT) chạm đất, nén, giữ 0,06 s → cánh đập đẩy bật lên (ra nhanh
    # rồi chậm), nảy quá một chút rồi đậu lại ở dáng nhổm
    vung = cung(t, 1.08, 1.26, 1.28, 1.40)
    roi = roi_nen(t)
    qua = math.sin(math.pi * min(1.0, max(0.0, (t - 1.70) / 0.30))) ** 2
    D.doi("zhixin", -8.0 * nen, -25.0 * nen + 22.0 * bat + 20.0 * vung - NEN_SAU * roi + 14.0 * qua)
    D.xoay("zhixin", -3.0 * nen + 2.0 * bat + 2.0 * vung)
    # nén lúc chạm: co dọc giãn ngang quanh gốc xy (sát đất, trục thẳng đứng), giữ thể tích
    ep = cung(t, W_QUAT - 0.02, W_QUAT + 0.01, W_QUAT + 0.05, W_QUAT + 0.22)
    D.u[ix("xy"), 3] *= 1.0 + 0.05 * ep
    D.u[ix("xy"), 4] *= 1.0 - 0.06 * ep
    # đầu theo quán tính: rơi thì hếch nhẹ, chạm đất thì gục theo đà (cổ gốc trước, đầu sau) rồi ngóc lại
    gat = cung(t, W_QUAT, W_QUAT + 0.04, W_QUAT + 0.07, W_QUAT + 0.26)
    D.xoay("tou", 4.0 * cung(t, 1.30, 1.42, 1.44, 1.50) - 7.0 * cung(t, W_QUAT + 0.02, W_QUAT + 0.06, W_QUAT + 0.09, W_QUAT + 0.30))
    for b, a in zip(CO, (-2.0, -3.0, -3.0, -2.0)):
        D.xoay(b, a * gat)
    # ưỡn ngực: cổ ngửa ra sau dần từ gốc (gốc cổ +, đầu cúi lại một chút để mắt vẫn nhìn tới)
    un = cung(t, 0.32, 0.60, 1.86, 2.24)
    for b, a in zip(CO, (4.0, 5.0, 4.0, 2.0)):
        D.xoay(b, a * un)
    D.xoay("tou", -4.0 * un - 6.0 * nen)
    # hai phát cạp: há (đầu ngửa nhẹ) → sập (đầu thúc tới, cổ trễ một nhịp, dư lực rồi về)
    hm = 0.0
    for k, (a, b, c, d) in enumerate(W_CAP):
        m = xung(t, a, b, c, d) * (1.25 if k == 0 else 1.40)          # há quá mức họ (−36°) tới −45° / −50°: há thật to
        hm = max(hm, m)
        thuc = cung(t, c, d, d + 0.03, d + 0.16)
        D.xoay("tou", 6.0 * m - (9.0 + 3.0 * k) * thuc)
        D.xoay("Q_shenti5", 2.0 * m - 4.0 * cung(t, c + 0.02, d + 0.02, d + 0.05, d + 0.20))
        D.xoay("Q_shenti4", -3.0 * cung(t, c + 0.04, d + 0.04, d + 0.07, d + 0.24))
        D.doi("zhixin", 10.0 * thuc, 0.0)
    ha_em(D, hm)
    # vây gai trên lưng xù rồi rung theo hai phát cạp (lệch pha từng vây)
    g = cung(t, 0.60, 0.70, 1.16, 1.40)
    for k, b in enumerate(VAY_LUNG):
        D.xoay(b, g * (3.0 + 5.0 * math.sin(2 * math.pi * 12.0 * t + 0.9 * k)))
    # đuôi (nền idle): vung cong lên bên phải ngực (1,06 → 1,28) rồi QUẬT chéo xuống phải, vây đập đất đúng lúc thân chạm (sóng gốc →
    # ngọn, mỗi đốt trễ 0,02 s, rơi nhanh dần), nảy lại nhẹ, rồi buông về idle (1,56 → 1,96). Đặt bằng góc thế giới (đuôi idle lắc nhiều)
    goc, wt = [], []
    for j in range(5):
        dl = 0.02 * j
        a = em((t - 1.06 - dl) / 0.22)
        b = vao(min(1.0, max(0.0, (t - 1.30 - dl) / (W_QUAT - 1.30 - 0.02))), 1.8)
        c = em((t - 1.56 - dl) / 0.40)
        nay_ = 0.12 * math.sin(math.pi * min(1.0, max(0.0, (t - W_QUAT - dl) / 0.18)))
        goc.append(DUOI_VUNG[j] + (DUOI_QUAT[j] - DUOI_VUNG[j]) * (b - nay_ * (j / 4.0)))
        wt.append(a * (1.0 - c))
    dat_duoi(D, goc, wt)
    # hếch cằm tự đắc, nhắm mắt (1,78 → 2,04), vẫn ở dáng nhổm, rồi mới hạ về
    dac = cung(t, 1.72, 1.84, 1.98, 2.16)
    D.xoay("tou", 7.0 * dac)
    D.xoay("Q_shenti5", 2.0 * dac)
    return D


MAT["rv_win"] = lambda t: 1.78 <= t < 2.04


def lose(t):
    """LOSE 3,00 s, cả vòng ở dáng XÌU (vẫn lơ lửng, không nằm): dáng gục của khung 0 die_01 của họ pha 80% (thân hạ thấp dài ra, cổ
    cong tới, đầu gục mỏ chĩa xuống, cánh buông rũ, đuôi thõng), mỏ trễ hé, mắt nhắm; cánh vẫn phẩy yếu (khung buông 0,04 → 0,28 s
    của idle đưa qua lại hai nhịp chậm dưới lớp pha). Thở dài: hít lên (0,90 → 1,36: ngực phồng, cổ nhấc, nhích người lên, dáng gục
    còn 58%) rồi xẹp sâu (→ 1,62: phì hơi, mỏ hé to, gục quá dáng, sự kiện tho_dai), từ từ về. Hé mắt nhìn xuống một lúc
    (0,34 → 0,86) rồi nhắm lại; cuối vòng đuôi quẫy nhẹ một cái (2,16 → 2,80)."""
    ph = 2 * math.pi * t / D_LOSE
    # thở dài: +1 hít đầy (1,36), −1 xẹp sâu (L_THO), về 0 chậm (2,50)
    if t < 0.90:
        sg = 0.0
    elif t < 1.36:
        sg = em((t - 0.90) / 0.46)
    elif t < L_THO:
        sg = 1.0 - 2.0 * ra((t - 1.36) / (L_THO - 1.36), 1.6)
    elif t < 2.50:
        sg = -1.0 + em((t - L_THO) / (2.50 - L_THO))
    else:
        sg = 0.0
    hit, xep = max(sg, 0.0), max(-sg, 0.0)
    th = math.sin(2 * ph)                                              # hơi thở thường: 2 nhịp / vòng
    R = dk("idle_01", 0.16 - 0.12 * math.cos(2 * ph) + 0.10 * hit)    # cánh phẩy yếu: khung buông của idle
    w = 0.80 - 0.22 * hit + 0.10 * xep
    D = R.tron(dk("die_01", 0.0), w)
    D.doi("zhixin", 3.0 * hit, -5.0 * th + 16.0 * hit - 12.0 * xep)
    D.xoay("zhixin", 1.5 * hit - 2.0 * xep)
    for k, b in enumerate(CO):
        D.xoay(b, (2.0 + 0.5 * k) * hit - (1.5 + 0.5 * k) * xep + 0.7 * math.sin(2 * ph - 0.4 * k))
    D.xoay("tou", 3.0 * hit - 5.0 * xep + 1.0 * math.sin(2 * ph - 1.8))
    for b in ("Q_shenti", "Q_shenti2"):                               # ngực phồng lúc hít
        D.u[ix(b), 3] *= 1.0 + 0.035 * hit
        D.u[ix(b), 4] *= 1.0 + 0.035 * hit
    ha_em(D, 0.14 + 0.03 * th + 0.32 * cung(t, 1.40, L_THO, 1.72, 2.05))
    # vây lưng cụp, đuôi thõng (đung đưa chậm lệch pha ra ngọn), cuối vòng quẫy nhẹ một cái (sóng gốc → ngọn)
    for k, b in enumerate(VAY_LUNG):
        D.xoay(b, -4.0 + 1.0 * math.sin(2 * ph - 0.5 * k))
    for j, b in enumerate(DUOI_X):
        q = 6.0 * cung(t, 2.16 + 0.05 * j, 2.30 + 0.05 * j, 2.32 + 0.05 * j, 2.52 + 0.05 * j)             - 4.5 * cung(t, 2.40 + 0.05 * j, 2.54 + 0.05 * j, 2.56 + 0.05 * j, 2.80 + 0.05 * j)
        D.xoay(b, -(2.0 + 1.5 * j) + 1.5 * math.sin(ph - 0.6 * j) + q * (1.0 + 0.4 * j))
    return D


MAT["rv_lose"] = lambda t: not (0.34 <= t < 0.86)

CLIP = {"rv_appear": (2.45, appear), "rv_attack": (1.05, attack), "rv_cast": (1.60, cast), "rv_skill": (2.3333, skill),
        "rv_win": (D_WIN, win), "rv_lose": (D_LOSE, lose)}
# sự kiện (rong_vay_rig.py đọc): giây của khung trúng / nhả / gầm
SU_KIEN = {"rv_attack": [(0.44, "trung", "")], "rv_cast": [(0.72, "phun", ""), (1.24, "het_phun", "")],
           "rv_skill": [(0.70, "gam", ""), (1.50, "het_gam", "")], "rv_appear": [],
           "rv_win": [(W_CAP[0][1], "gam", ""), (W_CAP[1][1], "gam", ""), (W_QUAT, "cham_dat", "")],
           "rv_lose": [(L_THO, "tho_dai", "")]}


def dung():
    out = []
    for ten, (dur, fn) in CLIP.items():
        n = int(round(dur * FPS)) + 1
        ts = [min(dur, i / FPS) for i in range(n)]
        Ds = [fn(t) for t in ts]
        U = np.array([d.u for d in Ds])
        P = np.array([d.p for d in Ds])
        bones = {}
        for i, nm in enumerate(TEN):
            d = U[:, i] - B0[i]
            o = {}
            if np.abs(d[:, 2]).max() > 1e-3:
                o["rotate"] = [[round(t, 4), round(float(v), 3)] for t, v in zip(ts, d[:, 2])]
            if np.abs(d[:, :2]).max() > 1e-3:
                o["translate"] = [[round(t, 4), round(float(x), 3), round(float(y), 3)] for t, (x, y) in zip(ts, d[:, :2])]
            sc = U[:, i, 3:] / np.where(np.abs(B0[i, 3:]) < 1e-6, 1.0, B0[i, 3:])
            if np.abs(sc - 1).max() > 1e-4:
                o["scale"] = [[round(t, 4), round(float(x), 4), round(float(y), 4)] for t, (x, y) in zip(ts, sc)]
            if o:
                bones[nm] = o
        paths = {pn: {"position": [[round(t, 4), round(float(v), 5)] for t, v in zip(ts, P[:, k])]} for k, pn in enumerate(PATHS)}
        A = {"name": ten, "dur": dur, "bones": bones, "paths": paths}
        if ten in MAT:          # mắt nhắm: hình P_yanjing02 của con gốc (rong_vay_rig.py đọc thành alpha slot mat_nham)
            A["slots"] = {"P_yanjing02": {"attachment": [[round(t, 4), "P_yanjing02" if MAT[ten](t) else None] for t in ts]}}
        out.append(A)
        print(f"  {ten}: {dur:.2f} s, {n} khung, {len(bones)} xương có khoá")
    os.makedirs(LAM, exist_ok=True)
    json.dump(out, open(os.path.join(LAM, "rv_extra.json"), "w", encoding="utf-8"))
    print(os.path.join(LAM, "rv_extra.json"))


def _chay(*a):
    r = subprocess.run([sys.executable, "-I", os.path.join(HERE, "mo_xe", "chay.py"), *a], capture_output=True)
    sys.stdout.write(r.stdout.decode("utf-8", "replace")[-600:])
    if r.returncode:
        sys.stdout.write(r.stderr.decode("utf-8", "replace")[-1500:])
        sys.exit(1)


def main(a):
    sys.stdout.reconfigure(encoding="utf-8")
    lenh = a[0] if a else "dung"
    if lenh == "dung":
        dung()
    elif lenh == "xem":
        dung()
        cl = a[1] if len(a) > 1 else ",".join(CLIP)
        n = a[2] if len(a) > 2 else "12"
        view = f"&view={a[3]}" if len(a) > 3 else ""
        _chay("sheet", LAM, BC.MON, os.path.join(LAM, "khung"), f"anims={cl}&extra=rv_extra.json&n={n}&tw=520&th=460&cols=6{view}")
    elif lenh == "mau":
        dung()
        _chay("sample", LAM, BC.MON, os.path.join(SCAN, "sample_moi.json"), ",".join(CLIP), "30", "rv_extra.json")


if __name__ == "__main__":
    main(sys.argv[1:])

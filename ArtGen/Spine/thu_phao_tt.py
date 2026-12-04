# -*- coding: utf-8 -*-
"""(Pháo Giáp / ung_thep, 2026-12-04) Clip thắng / thua "win", "lose" cho hai dạng thu_phao_1 (rig gộp tiến hoá, có n_*), thu_phao_2
(đặc tả: thang_thua/DAC_TA.md).

Vì sao viết thẳng trên rig trong Assets: script nguồn thu_phao_rig.py cần dữ liệu quét con gốc <SXS>/scan/monster_3629 (info.json,
att_goc.json, sample_goc.json), máy này không có (chỉ có ở máy ổ D). Theo đặc tả, clip viết bằng mã riêng TRÊN rig trong Assets: đọc
xương từ file game, dáng = khung 0 idle + lệch của từng xương, chân giải IK hai đốt (bone9/10 → SR1, bone13/14 → SL1, bone17/18 → R1,
bone21/22 → L1, như IK của con gốc: đốt cuối chĩa đúng vào đích, độ dài lấy ở khung 0 idle) để bàn chân (con của bone2) đứng yên khi thân
nhún, ngửa; dậm chân = dời đích bàn chân (SR2 / SL2). Chỉ THÊM hai clip, mọi thứ khác giữ nguyên (ghép qua thang_thua/ghep_clip.py).
Dựng lại rig từ thu_phao_rig.py thì chạy lại script này trên file mới (chỉ cần tên xương).

    py -3 -I ArtGen/Spine/thu_phao_tt.py lam [1|2] [--nop]
        viết win + lose lên bản game → thang_thua/dung/thu_phao_<d>/thu_phao_<d>_tt.atomik, rồi ghép CHỈ hai clip vào bản game bằng
        ghep_clip.py → dung/thu_phao_<d>_ghep.atomik (--nop: thang_thua/ra/thu_phao_<d>.atomik, bản nộp)
    py -3 -I ArtGen/Spine/thu_phao_tt.py kiem [1|2] [--nop] [--chi-so]
        trên file đã ghép (tư thế bằng mo_xe/atomik_dang.py = chép AtomikPose.cs): nối vòng, góc nhảy 60 khung/giây (khoá + thế giới),
        bước dời, bề ngang, đáy điểm đục lúc cham_dat, IK chân (tầm với, bàn chân trượt), khớp mảnh cứng pháo; GIF tốc độ thật + tờ 12
        khung → dung/xem_thu_phao (--nop: thang_thua/xem/<dạng>_win|lose.gif|png)
    py -3 -I ArtGen/Spine/thu_phao_tt.py soi <1|2> <win|lose> <giây,giây,...> [tỉ lệ] [x0,y0,x1,y1]
        khung lớn (soi cận) → dung/xem_thu_phao/soi_<dạng>_<clip>.png
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
TT = os.path.join(HERE, "thang_thua")
DUNG = os.path.join(TT, "dung")
PROJ = os.path.normpath(os.path.join(HERE, "..", ".."))
FORMS = os.path.join(PROJ, "Assets", "03 Art", "Heroes", "Forms")
sys.path.insert(0, os.path.join(HERE, "mo_xe"))
sys.path.insert(0, TT)
import atomik_dang as A  # noqa: E402

BG = (214, 214, 214)
FONT = "C:/Windows/Fonts/arial.ttf"
FPS = 60                          # nướng 60 khung/giây (cú nện nhanh: khớp gối – bàn chân không hở giữa hai khoá)
LEGS = [("bone9", "bone10", "SR1"), ("bone13", "bone14", "SL1"), ("bone17", "bone18", "R1"), ("bone21", "bone22", "L1")]
# tấm bắp chân sau gần (P_y_houtui07 trên bone45, con của ống chân bone18, nằm sau ống chân): gối gập thêm thì ống chân xoay quanh mắt
# cá và tấm này quét xuống dưới đất → xoay ngược tấm 60 % góc đó quanh mắt cá (idle của con gốc cũng cho tấm này chạy riêng ±3°, dời 6)
GOT = {"bone45": ("bone18", 0.6, "R1")}
DAT_DAU = -4.0                    # mũ thấp nhất (đất: đáy bàn chân ở idle -2,4)
TAM = ["bone65", "bone66", "bone67", "bone68", "bone69", "bone70", "bone71", "bone72"]      # tấm giáp mai (mỗi tấm một xương)
# độ dài clip theo dạng (dạng 2 to nặng hơn: chậm hơn)
DUR = {1: {"win": 2.4, "lose": 2.8}, 2: {"win": 2.6, "lose": 3.0}}
TAI_RU = 22.0                     # tai giáp rũ ra sau (độ; + = ngả về sau)


def ten(d):
    return f"thu_phao_{d}"


def file_game(d):
    return os.path.join(FORMS, ten(d), ten(d) + ".atomik")


# ---------------------------------------------------------------- đường cong
def em(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def _de(u, kind):
    u = min(1.0, max(0.0, u))
    if kind == "o":                      # ra nhanh, vào chậm (bật)
        return 1 - (1 - u) ** 3
    if kind == "i":                      # ra chậm, vào nhanh (rơi, nện)
        return u ** 3
    if kind == "o2":                     # ra nhanh vừa (bậc hai)
        return 1 - (1 - u) ** 2
    if kind == "l":
        return u
    return u * u * (3 - 2 * u)           # "io": dáng → dáng, đứng ở hai đầu


def ke(t, keys):
    """keys [(giờ, giá trị[, kiểu đoạn tới khoá này])]: nội suy dáng → dáng."""
    if t <= keys[0][0]:
        return keys[0][1]
    for a, b in zip(keys, keys[1:]):
        if t <= b[0]:
            kind = b[2] if len(b) > 2 else "io"
            return a[1] + (b[1] - a[1]) * _de((t - a[0]) / max(1e-9, b[0] - a[0]), kind)
    return keys[-1][1]


def song(t, t0, t1, tan, pha=0.0):
    """dao động sin trong [t0, t1], bao hình sin² (0 ở hai đầu, vận tốc 0)."""
    if t <= t0 or t >= t1:
        return 0.0
    u = (t - t0) / (t1 - t0)
    return math.sin(math.pi * u) ** 2 * math.sin(2 * math.pi * (tan * (t - t0) + pha))


def giat(t, t0, sau=0.035, ve=0.2):
    """0 → 1 trong `sau` giây rồi về 0 chậm dần trong `ve` giây."""
    if t < t0:
        return 0.0
    s = t - t0
    if s < sau:
        return em(s / sau)
    return max(0.0, 1.0 - em((s - sau) / ve))


def tat(t, t0, bien, tan, giam):
    """rung tắt dần sau t0."""
    if t < t0:
        return 0.0
    s = t - t0
    return bien * math.exp(-s / giam) * math.sin(2 * math.pi * tan * s)


# ---------------------------------------------------------------- dáng
class Dang:
    """lệch của từng xương so với khung 0 idle: xoay (độ, cộng), dời (cộng, hệ xương cha), tỉ lệ (nhân)."""

    def __init__(self):
        self.d = {}

    def _v(self, b):
        return self.d.setdefault(b, [0.0, 0.0, 0.0, 1.0, 1.0])

    def rot(self, b, v):
        self._v(b)[0] += v

    def mv(self, b, x=0.0, y=0.0):
        v = self._v(b)
        v[1] += x
        v[2] += y

    def sc(self, b, sx=1.0, sy=1.0):
        v = self._v(b)
        v[3] *= sx
        v[4] *= sy

    def quanh_cam(self, goc):
        """cúi / ngóc đầu (bone28) quanh CẰM (điểm thấp nhất của mũ ở khung 0 idle, Rig tính theo dạng): cằm đứng yên, mũ không cắm
        xuống đất."""
        self.cam = getattr(self, "cam", 0.0) + goc

    def xoay_quanh(self, b, goc, p, o):
        """xoay xương b (cha không xoay, như "bone" trong bone2) quanh điểm p thay vì gốc o của nó (cùng hệ toạ độ cha)."""
        r = math.radians(goc)
        q = np.array(p, float) - np.array(o, float)
        Rq = np.array([math.cos(r) * q[0] - math.sin(r) * q[1], math.sin(r) * q[0] + math.cos(r) * q[1]])
        self.rot(b, goc)
        self.mv(b, *(q - Rq))


# "bone" (gốc thân, con của bone2 ở (0, -150)) có gốc ở (0, 75) trong hệ bone2. Ngửa thân quanh điểm giữa – trước (hông chân trước xa
# ở idle đã duỗi ~0,97 tầm với nên thân trước không được nhấc cao; chúi quanh hông chân sau (chân sau không bị kéo duỗi)
GOC_BONE = (0.0, 75.0)
TRUC_TRUOC = (50.0, 400.0)
TRUC_SAU = (-300.0, 400.0)
# số theo dạng. Dạng 1 đầu to ×1,45, cằm ở idle chỉ cách đất 12 (dạng 2: 106) → nhún / chúi / gập cổ ít hơn, cúi bằng xoay đầu (bone28,
# trục gần tâm mũ) thay vì gập cả cổ, để mũ không cắm xuống đất.
CFG = {1: dict(nen=9, chui=0.4, rut=0.2, ngua=1.2, xiu_y=-8, xiu_chui=-0.4, co_xiu=2.0, cui=-20, tho_y=8, tho_dau=0.7),
       2: dict(nen=16, chui=1.5, rut=1.0, ngua=1.2, xiu_y=-16, xiu_chui=-1.7, co_xiu=-4.0, cui=-18, tho_y=11, tho_dau=1.0)}


# ---- WIN: "pháo chào mừng". Nén lấy đà (pháo chúc nhẹ, đầu rụt), ngẩng ngực + nòng ngóc lên trời (vượt nhẹ), BẮN CHÀO (gam): nòng
# thụt mạnh vào vỏ, pháo hất, thân giật lùi, giáp rung; dậm chân trước gần (cham_dat) rồi chân trước xa (cham_dat); lắc giáp khoe (thân
# lắc ngang, tấm giáp rung lệch pha, đuôi vẫy, tai giáp vẫy) với nòng vẫn chĩa trời; hạ nòng khoá cạch (vượt nhẹ) về đúng khung 0 idle.
def win(t, D, dang):
    C = CFG[dang]
    k = D / 2.6                                  # thang giờ (dạng 1 nhanh hơn chút)
    T = lambda x: x * k                          # noqa: E731
    g = Dang()
    t_gam, t_c1, t_c2 = T(0.74), T(1.24), T(1.50)
    # thân (xương "bone": gốc thân; bàn chân ở bone2 nên đứng yên, IK chân lo)
    y = ke(t, [(0, 0), (T(0.28), -C["nen"]), (T(0.58), -6, "o"), (T(0.70), -7), (T(0.90), -8), (T(1.10), -7), (T(1.24), -15, "i"),
               (T(1.36), -8), (T(1.50), -14, "i"), (T(1.66), -8), (T(2.05), -7), (T(2.30), -9), (D - T(0.08), 0)])
    y += -6 * giat(t, t_gam, 0.035, T(0.24)) - 6 * giat(t, t_c1, 0.03, T(0.16)) - 7 * giat(t, t_c2, 0.03, T(0.16))
    x = ke(t, [(0, 0), (T(0.28), 8), (T(0.58), 0, "o"), (T(2.05), 0), (D - T(0.08), 0)]) - 3 * giat(t, t_gam, 0.035, T(0.30))
    x += 9 * song(t, T(1.62), T(2.12), 3.0 / k)                                      # lắc ngang khoe giáp
    n_ = C["ngua"]
    ngua = ke(t, [(0, 0), (T(0.28), -C["chui"]), (T(0.58), n_, "o"), (T(0.95), 0.85 * n_), (T(1.12), 1.1 * n_), (T(1.24), 0.6 * n_, "i"),
                  (T(1.50), 0.5 * n_), (T(2.05), 0.7 * n_), (T(2.34), 0.0), (D - T(0.08), 0)])
    ngua += 0.5 * giat(t, t_gam, 0.04, T(0.25)) + 1.2 * song(t, T(1.62), T(2.12), 3.0 / k, 0.25)
    g.mv("bone", x, y)
    g.xoay_quanh("bone", ngua, TRUC_TRUOC if ngua > 0 else TRUC_SAU, GOC_BONE)
    # đầu, cổ: rụt lúc lấy đà, ngẩng kiêu hãnh, gật theo cú bắn và cú dậm (đốt ngoài trễ hơn)
    DAU = [(0, 0), (T(0.28), -7 * C["rut"]), (T(0.60), 9, "o"), (T(1.10), 8), (T(1.24), 4, "i"), (T(1.40), 9), (T(2.10), 9),
           (T(2.34), -2), (D - T(0.14), 0)]
    for b, w, lag in (("bone6", 0.25, 0.0), ("bone7", 0.45, 0.03), ("bone27", 0.6, 0.06), ("bone28", 0.6, 0.09)):
        tt = max(0.0, t - T(lag))
        g.rot(b, w * (ke(tt, DAU) + 4.0 * giat(tt, t_gam, 0.05, T(0.25)) - 3.5 * giat(tt, t_c1, 0.04, T(0.18))
                      - 3.5 * giat(tt, t_c2, 0.04, T(0.18))))
    g.rot("bone28", 3.0 * song(t, T(1.62), T(2.12), 3.0 / k, 0.5))
    # tai giáp: hất ra sau lúc ngẩng, vẫy khi lắc giáp
    for b, pha in (("bone36", 0.0), ("bone37", 0.3)):
        g.rot(b, ke(t, [(0, 0), (T(0.30), 5), (T(0.66), -10, "o"), (T(1.20), -6), (T(2.15), -8), (T(2.40), 2), (D - T(0.06), 0)])
              + 8 * song(t, T(1.60), T(2.16), 3.0 / k, pha) + tat(t, t_gam + 0.03, 7, 7, 0.12))
    # pháo: chúc nhẹ lấy đà, ngóc trời (vượt rồi đứng), bắn chào: nòng thụt + pháo hất; hạ nòng vượt nhẹ khoá cạch
    ng = ke(t, [(0, 0), (T(0.28), -6), (T(0.54), 50, "o2"), (T(0.66), 45), (T(1.10), 46), (T(1.30), 44), (T(1.95), 46),
                (T(2.30), -4, "i"), (T(2.42), 1.5), (D - T(0.06), 0)])
    ng += 8 * giat(t, t_gam, 0.04, T(0.30)) + 2.5 * song(t, T(1.66), T(2.16), 3.0 / k, 0.6) + tat(t, T(2.30), 2.0, 9, 0.06)
    ng += tat(t, t_c1, 1.6, 8, 0.08) + tat(t, t_c2, 1.2, 8, 0.08)
    g.rot("bone30", ng)
    g.mv("bone97", -82 * giat(t, t_gam, 0.035, T(0.34)))
    # cánh vàng (bone98): vẫy theo pháo
    g.rot("bone98", ke(t, [(0, 0), (T(0.30), 4), (T(0.62), -14, "o"), (T(1.20), -10), (T(2.10), -10), (T(2.40), 3), (D - T(0.06), 0)])
          + tat(t, t_gam, 10, 6, 0.14) + 6 * song(t, T(1.62), T(2.14), 3.0 / k, 0.15))
    # tấm giáp mai: rung theo cú bắn / cú dậm, lắc lệch pha khi khoe
    for i, b in enumerate(TAM):
        ph = 0.13 * i
        g.rot(b, tat(t, t_gam + 0.02 * i, 3.0, 9, 0.10) + tat(t, t_c1 + 0.015 * i, 2.0, 10, 0.08)
              + tat(t, t_c2 + 0.015 * i, 1.6, 10, 0.08) + 4.0 * song(t, T(1.62), T(2.14), 6.0 / k, ph))
        g.mv(b, 0, 4.0 * song(t, T(1.62), T(2.14), 6.0 / k, ph + 0.25) + 3.0 * giat(t, t_gam, 0.04, T(0.2)))
    # đuôi (bone24 → 25 → 26 + vảy): cong lại lúc lấy đà, hất lúc bắn, vẫy hai nhịp khi khoe (ngọn trễ)
    for j, b in enumerate(("bone24", "bone25", "bone26")):
        lag = T(0.05) * j
        tt = t - lag
        w = (1.0, 1.4, 1.8)[j]
        g.rot(b, w * (ke(max(0.0, tt), [(0, 0), (T(0.28), 3), (T(0.60), -4, "o"), (T(2.10), -3), (T(2.36), 0.8), (D - T(0.14), 0)])
                      - 4.0 * giat(tt, t_gam, 0.05, T(0.28)) + 6.0 * song(tt, T(1.55), T(2.20), 2.4 / k)))
    for j, b in enumerate(("bone38", "bone35", "bone32", "bone31")):
        g.rot(b, tat(t, t_gam + 0.03 * j, 4.0, 7, 0.12) + 3.0 * song(t - 0.04 * j, T(1.55), T(2.20), 2.4 / k, 0.2))
    # DẬM: chân trước gần (SR2) nhấc cao, gối co, bàn chúc mũi, ngón quắp; nện ở t_c1. Rồi chân trước xa (SL2, dưới đầu, thấy rõ ở mép
    # phải) nhấc cao hơn, nện mạnh ở t_c2
    up1 = ke(t, [(0, 0), (T(0.92), 0), (T(1.10), 1, "o"), (T(1.16), 1), (t_c1, 0, "i"), (D, 0)])
    g.mv("SR2", 28 * up1, 92 * up1)
    g.rot("SR2", -8 * up1)
    for b, w in (("bone52", 1.0), ("bone54", 1.2), ("bone56", 1.3)):
        g.rot(b, -12 * w * up1)
    up2 = ke(t, [(0, 0), (T(1.27), 0), (T(1.41), 1, "o"), (T(1.44), 1), (t_c2, 0, "i"), (D, 0)])
    g.mv("SL2", 26 * up2, 78 * up2)
    g.rot("SL2", -10 * up2)
    for b, w in (("bone85", 1.0), ("bone87", 1.2), ("bone89", 1.3)):
        g.rot(b, -12 * w * up2)
    ev = [(round(t_gam, 3), "gam"), (round(t_c1, 3), "cham_dat"), (round(t_c2, 3), "cham_dat")]
    return g, ev


# ---- LOSE: ủ rũ, cả vòng ở dáng xìu: thân bẹp, đầu cúi gằm, tai giáp rũ, nòng pháo chúc xuống, đuôi rũ, cánh cụp. Thở dài (hít: thân,
# tấm giáp, pháo nhô lên; thở: sụp sâu hơn dáng xìu rồi về), một cú "khục" ở nòng như tịt ngòi (nòng thò nhẹ rồi thụt, pháo giật lên
# rồi rơi lại), đầu lắc buồn nhẹ.
def lose(t, D, dang):
    C = CFG[dang]
    k = D / 3.0
    T = lambda x: x * k                          # noqa: E731
    g = Dang()
    t_tho, t_khuc = T(1.22), T(2.30)
    THO = [(0, 0), (T(0.45), 0), (T(1.15), 1, "io"), (T(1.30), 1), (T(2.05), -1, "io"), (T(2.25), -1), (D, 0, "io")]

    def tho_(tt):                                # hít (+1) → thở dài (−1) → về
        return ke(tt % D, THO)
    tho = tho_(t)
    hit, xep = max(0.0, tho), min(0.0, tho)
    # thân bẹp, chúi về trước; hít thì phồng lên, thở thì sụp sâu hơn
    y = C["xiu_y"] + C["tho_y"] * hit + 0.6 * C["tho_y"] * xep - 4 * giat(t, t_khuc, 0.03, T(0.14))
    y += 1.5 * math.sin(2 * math.pi * t / D * 3)        # thở nhỏ
    g.mv("bone", -6, y)
    g.xoay_quanh("bone", C["xiu_chui"] + 0.8 * hit + 0.5 * xep, TRUC_SAU, GOC_BONE)
    # cổ (bone6/7/27) gập ít, đầu (bone28) cúi gằm; hít thì ngóc lên một chút, thở thì gục thêm; lắc đầu buồn
    for b, w, lag in (("bone6", 0.3, 0.0), ("bone7", 0.35, 0.04), ("bone27", 0.35, 0.08)):
        th = tho_(t - T(lag))
        g.rot(b, w * (C["co_xiu"] + 5 * max(0.0, th) + 4 * C["tho_dau"] * min(0.0, th)))
    th = tho_(t - T(0.12))
    g.quanh_cam(C["cui"] + 4 * max(0.0, th) + 4 * C["tho_dau"] * min(0.0, th) + 3.0 * song(t, T(2.45), T(2.95), 2.0 / k)
                + 2.0 * giat(t, t_khuc + 0.04, 0.05, T(0.25)))
    # tai giáp rũ ra sau
    for b, pha in (("bone36", 0.0), ("bone37", 0.15)):
        th = tho_(t - T(0.1))
        g.rot(b, TAI_RU * (1.0 - 0.3 * max(0.0, th) - 0.25 * min(0.0, th)) + 2 * math.sin(2 * math.pi * (t / D * 2 + pha)))
    # pháo chúc xuống; hít thì nhô, thở thì rơi sâu; khục: nòng thò rồi thụt, pháo giật lên rồi rơi lại
    ng = -20 + 7 * hit + 5 * xep
    ng += 4.5 * giat(t, t_khuc, 0.04, T(0.30)) + tat(t, t_khuc + 0.12, 1.2, 7, 0.08)
    g.rot("bone30", ng)
    g.mv("bone97", -24 + 26 * giat(t, t_khuc, 0.05, T(0.16)) - 10 * giat(t, t_khuc + T(0.16), 0.05, T(0.30)))
    g.rot("bone98", 32 - 6 * hit - 3 * xep + tat(t, t_khuc, 5, 6, 0.12))
    # tấm giáp: hít nhô lên, thở sụp
    for i, b in enumerate(TAM):
        th = tho_(t - 0.03 * i)
        g.mv(b, 0, -3 + 7 * max(0.0, th) + 4 * min(0.0, th))
        g.rot(b, tat(t, t_khuc + 0.02 * i, 1.2, 9, 0.08))
    # đuôi rũ, đung đưa chậm
    for j, b in enumerate(("bone24", "bone25", "bone26")):
        w = (1.0, 1.3, 1.6)[j]
        g.rot(b, w * (6 + 1.5 * math.sin(2 * math.pi * (t / D - 0.06 * j))))
    ev = [(round(t_tho, 3), "tho_dai"), (round(t_khuc, 3), "tit_ngoi")]
    return g, ev


# ---------------------------------------------------------------- rig + IK
class Rig:
    def __init__(self, J, img):
        self.J = J
        self.B = A.bi(J)
        self.names = [b["name"] for b in J["bones"]]
        self.setup = A.Pose(J).sample(-1, 0).l.copy()
        P0 = A.Pose(J).at(A.clip(J, "idle"), 0.0)
        self.L0 = P0.l.copy()
        self.legs = []
        for a, b, tg in LEGS:
            ia, ib, it = self.B[a], self.B[b], self.B[tg]
            hip, knee, T0 = P0.bone_pt(ia), P0.bone_pt(ib), P0.bone_pt(it)
            l1 = float(np.hypot(*(knee - hip)))
            l2 = float(np.hypot(*(T0 - knee)))
            base = math.atan2(*(T0 - hip)[::-1])
            off = (math.atan2(*(knee - hip)[::-1]) - base + math.pi) % (2 * math.pi) - math.pi
            kl = self.J["bones"][ib]
            self.legs.append(dict(a=ia, b=ib, t=it, l1=l1, l2=l2, s=1.0 if off > 0 else -1.0,
                                  ko=math.atan2(kl["y"], kl["x"])))
        self.ik0 = None
        self.ik0 = self.ik(P0, dry=True)
        self.w0 = np.degrees(np.arctan2(P0.w[:, 2], P0.w[:, 0]))
        self.legs_l2 = {self.names[L["t"]]: L["l2"] for L in self.legs}
        # cằm: điểm thấp nhất của mũ (P_tou00) ở khung 0 idle, toạ độ riêng của bone28 (chưa nhân tỉ lệ xương)
        si = A.si(J)
        a_ = P0.att[si["P_tou00"]]
        tris, ti_, bc = diem_duc(J, img, a_)
        V = (P0.verts(a_)[tris[ti_]] * bc[:, :, None]).sum(1)          # điểm ĐỤC của mũ (lưới là ô 4 đỉnh, góc ô không phải cằm)
        lo = V[np.argmin(V[:, 1])]
        j28 = self.B["bone28"]
        a0, b0, c0, d0, x0, y0 = P0.w[j28]
        loc = np.linalg.solve(np.array([[a0, b0], [c0, d0]]), lo - np.array([x0, y0]))
        self.cam_q = loc                                                  # hệ riêng chưa nhân tỉ lệ của bone28 (cha bone27 không co giãn)
        self.dau_slot = [si[n] for n in ("P_tou00", "P_tou02")]
        self.dau_diem = {s_: diem_duc(J, img, P0.att[s_]) for s_ in self.dau_slot}

    def thap_dau(self, P):
        y = 1e9
        for s_ in self.dau_slot:
            a_ = P.att[s_]
            if a_ < 0:
                continue
            tris, ti_, bc = self.dau_diem[s_]
            y = min(y, float((P.verts(a_)[tris[ti_]] * bc[:, :, None]).sum(1)[:, 1].min()))
        return y

    def ik(self, P, dry=False):
        """giải IK hai đốt mọi chân trên tư thế P (đã có world); trả {xương: góc riêng} và tầm với lớn nhất."""
        out, reach = {}, {}
        for L in self.legs:
            hip, T = P.bone_pt(L["a"]), P.bone_pt(L["t"])
            v = T - hip
            d = float(np.hypot(*v))
            reach[self.names[L["t"]]] = d / (L["l1"] + L["l2"])
            d = min(max(d, abs(L["l1"] - L["l2"]) + 1e-3), (L["l1"] + L["l2"]) * 0.9995)
            base = math.atan2(v[1], v[0])
            ca = (L["l1"] ** 2 + d * d - L["l2"] ** 2) / (2 * L["l1"] * d)
            a1 = base + L["s"] * math.acos(min(1.0, max(-1.0, ca)))
            knee = hip + L["l1"] * np.array([math.cos(a1), math.sin(a1)])
            a2 = math.atan2(*(T - knee)[::-1])
            par = self.J["bones"][L["a"]]["parent"]
            pr = math.degrees(math.atan2(P.w[par][2], P.w[par][0]))
            r1 = math.degrees(a1 - L["ko"]) - pr                      # trục x bone9 lệch hướng gối ko
            r2 = math.degrees(a2 - (a1 - L["ko"]))
            out[L["a"]] = r1
            out[L["b"]] = r2
        return out, reach

    def frames(self, fn, D, loop):
        """nướng clip ở FPS: [(locals nb×5)], sự kiện, tầm với lớn nhất."""
        n = int(round(D * FPS))
        res, reach_max, ev = [], {}, []
        ik0 = self.ik0[0]
        for i in range(n + 1):
            t = min(D, i / FPS)
            if loop and i == n:
                t = 0.0
            g, ev = fn(t, D)
            if not loop and i == n:                     # win: khung cuối = khung 0 idle đúng từng số (lệch còn lại phải ~0)
                du = max([abs(v[0]) + abs(v[1]) + abs(v[2]) + abs(v[3] - 1) + abs(v[4] - 1) for v in g.d.values()] or [0.0])
                if du > 0.05:
                    raise SystemExit(f"khung cuối win còn lệch {du:.3f}: sửa khoá cho về 0 trước D")
                g = Dang()
            l = self.L0.copy()
            for b, (r, x, y, sx, sy) in g.d.items():
                j = self.B[b]
                l[j, 0] += x
                l[j, 1] += y
                l[j, 2] += r
                l[j, 3] *= sx
                l[j, 4] *= sy
            dc = getattr(g, "cam", 0.0)
            if abs(dc) > 1e-9:                          # xoay bone28 thêm dc quanh cằm: gốc xương dời bù trong hệ bone27
                j = self.B["bone28"]
                q = self.cam_q * l[j, 3:5]
                r0, r1 = math.radians(l[j, 2]), math.radians(l[j, 2] + dc)
                p0 = np.array([math.cos(r0) * q[0] - math.sin(r0) * q[1], math.sin(r0) * q[0] + math.cos(r0) * q[1]])
                p1 = np.array([math.cos(r1) * q[0] - math.sin(r1) * q[1], math.sin(r1) * q[0] + math.cos(r1) * q[1]])
                l[j, 0:2] += p0 - p1
                l[j, 2] += dc
            P = A.Pose(self.J).sample(-1, 0.0)            # hình / độ đậm theo dáng gốc (thap_dau cần hình đang bật)
            P.l[:] = l
            P.world()
            # mũ không cắm xuống đất: điểm đục thấp nhất của mũ dưới DAT_DAU thì ngóc cổ (bone6) lên vừa đủ (đầu tì trên đất)
            if self.thap_dau(P) < DAT_DAU:
                j6 = self.B["bone6"]
                r6 = l[j6, 2]
                lo_, hi_ = 0.0, 30.0
                for _ in range(14):
                    mid = 0.5 * (lo_ + hi_)
                    P.l[j6, 2] = r6 + mid
                    P.world()
                    if self.thap_dau(P) < DAT_DAU:
                        lo_ = mid
                    else:
                        hi_ = mid
                l[j6, 2] = r6 + hi_
                P.l[:] = l
                P.world()
            sol, reach = self.ik(P)
            for kq, v in reach.items():
                if v > reach_max.get(kq, (0.0, 0.0))[0]:
                    reach_max[kq] = (v, t)
            for j, r in sol.items():
                d_ = (r - ik0[j] + 180.0) % 360.0 - 180.0
                l[j, 2] = self.L0[j, 2] + d_
            # tấm gót giữ gần thẳng đứng khi gối gập thêm (không quét xuống dưới đất)
            if GOT:
                P.l[:] = l
                P.world()
                for gb, (sb, kq, tip) in GOT.items():
                    jg, js = self.B[gb], self.B[sb]
                    dw = (math.degrees(math.atan2(P.w[js][2], P.w[js][0])) - self.w0[js] + 180.0) % 360.0 - 180.0
                    r = math.radians(-kq * dw)                        # xoay ngược quanh mắt cá (đầu ống chân, đứng yên trên đất)
                    a_ = np.array([self.legs_l2[tip], 0.0])
                    q = l[jg, :2] - a_
                    l[jg, 0:2] = a_ + np.array([math.cos(r) * q[0] - math.sin(r) * q[1], math.sin(r) * q[0] + math.cos(r) * q[1]])
                    l[jg, 2] -= kq * dw
            res.append(l)
        return res, ev, reach_max


def keys_tu(vals, ts, tol, S):
    """bỏ khoá thừa (nội suy thẳng đủ sát trong tol) — vals: (n, k)."""
    n = len(ts)
    keep = [0]
    i = 0
    while i < n - 1:
        j = i + 1
        while j + 1 < n:
            ok = True
            for q in range(i + 1, j + 2):
                u = (ts[q] - ts[i]) / (ts[j + 1] - ts[i])
                if np.abs(vals[i] + (vals[j + 1] - vals[i]) * u - vals[q]).max() > tol:
                    ok = False
                    break
            if not ok:
                break
            j += 1
        keep.append(j)
        i = j
    out = []
    for q in keep:
        if S == 7:
            out += [round(float(ts[q]), 4), round(float(vals[q][0]), 3), 0, 0, 0, 0, 0]
        else:
            out += [round(float(ts[q]), 4), round(float(vals[q][0]), 4), round(float(vals[q][1]), 4), 0, 0, 0, 0, 0, 0, 0, 0, 0]
    return out


def lam_clip(R, ten_clip, fn, D, loop):
    fr, ev, reach = R.frames(fn, D, loop)
    ts = np.array([min(D, i / FPS) for i in range(len(fr))])
    L = np.array(fr)                                                   # (n, nb, 5)
    S = R.setup
    tls = []
    for j in range(len(R.names)):
        dr = L[:, j, 2] - S[j, 2]
        if np.abs(dr).max() > 1e-3:
            tls.append({"bone": j, "type": 0, "keys": keys_tu(dr[:, None], ts, 0.04, 7)})
        dxy = L[:, j, :2] - S[j, :2]
        if np.abs(dxy).max() > 1e-3:
            tls.append({"bone": j, "type": 1, "keys": keys_tu(dxy, ts, 0.1, 12)})
        ds = L[:, j, 3:5] / np.where(np.abs(S[j, 3:5]) > 1e-9, S[j, 3:5], 1.0)
        if np.abs(ds - 1).max() > 1e-4:
            tls.append({"bone": j, "type": 2, "keys": keys_tu(ds, ts, 0.001, 12)})
    an = {"name": ten_clip, "dur": float(D), "tls": tls, "sk": [], "sa": [], "ev": [{"t": float(t), "name": n, "s": ""} for t, n in ev]}
    return an, reach


def lam(d, nop):
    import ghep_clip
    J, img, ver = A.load(file_game(d))
    R = Rig(J, img)
    J["anims"] = [a for a in J["anims"] if a["name"] not in ("win", "lose")]
    for c, fn, loop in (("win", win, False), ("lose", lose, True)):
        D = DUR[d][c]
        an, reach = lam_clip(R, c, lambda t, D_, fn=fn: fn(t, D_, d), D, loop)
        J["anims"].append(an)
        print(f"{ten(d)} {c}: {D:.2f} s, {len(an['tls'])} timeline, {sum(len(x['keys']) // (7 if x['type'] == 0 else 12) for x in an['tls'])} khoá, "
              f"sự kiện {[(e['t'], e['name']) for e in an['ev']]}; tầm với chân lớn nhất (/ duỗi hết): "
              + ", ".join(f"{kq} {v:.3f} @ {tq:.2f}s" for kq, (v, tq) in reach.items()))
    od = os.path.join(DUNG, ten(d))
    os.makedirs(od, exist_ok=True)
    moi = os.path.join(od, ten(d) + "_tt.atomik")
    # ghi JSON mới + ẢNH GỐC từng byte (không lượng tử lại): ghep_clip chỉ lấy clip, nhưng giữ cho file tạm cũng sạch
    vg, jg, pg = ghep_clip.doc(file_game(d))
    jg["anims"] = J["anims"]
    ghep_clip.ghi(moi, vg, jg, pg)
    ra = os.path.join(TT, "ra", ten(d) + ".atomik") if nop else os.path.join(DUNG, ten(d) + "_ghep.atomik")
    ghep_clip.main([file_game(d), moi, ra, "win", "lose"])
    return ra


# ---------------------------------------------------------------- đo
_DIEM = {}


def diem_duc(J, img, ai, buoc=3):
    if ai in _DIEM:
        return _DIEM[ai]
    uv = A.uv_px(J, img, ai)
    tris = np.array(J["atts"][ai]["tris"]).reshape(-1, 3)
    x0, y0 = np.floor(uv.min(0)).astype(int)
    x1, y1 = np.ceil(uv.max(0)).astype(int)
    al = img[max(0, y0):y1, max(0, x0):x1, 3]
    ys, xs = np.nonzero(al[::buoc, ::buoc] > 128)
    pts = np.c_[xs * buoc + max(0, x0) + 0.5, ys * buoc + max(0, y0) + 0.5]
    ti_, bc = [], []
    for i, t in enumerate(tris):
        a, b, c = uv[t]
        M = np.array([[b[0] - a[0], c[0] - a[0]], [b[1] - a[1], c[1] - a[1]]])
        if abs(np.linalg.det(M)) < 1e-9 or not len(pts):
            continue
        lam_ = np.linalg.solve(M, (pts - a).T).T
        ok = (lam_[:, 0] >= -1e-6) & (lam_[:, 1] >= -1e-6) & (lam_.sum(1) <= 1 + 1e-6)
        for q in lam_[ok]:
            ti_.append(i)
            bc.append((1 - q[0] - q[1], q[0], q[1]))
        pts = pts[~ok]
    _DIEM[ai] = (tris, np.array(ti_, int), np.array(bc, float).reshape(-1, 3))
    return _DIEM[ai]


def duc_tg(J, img, P):
    res = []
    for s, a, V, al in P.items():
        if al <= 0.05:
            continue
        tris, ti_, bc = diem_duc(J, img, a)
        if len(ti_):
            res.append((V[tris[ti_]] * bc[:, :, None]).sum(1))
    return np.vstack(res) if res else np.zeros((0, 2))


def lech(Pa, Pb):
    da = {(s, a): V for s, a, V, al in Pa.items() if al > 0.05}
    db = {(s, a): V for s, a, V, al in Pb.items() if al > 0.05}
    if set(da) != set(db):
        return float("inf")
    return max([float(np.hypot(*(da[q] - db[q]).T).max()) for q in da] or [0.0])


def do(J, img, clip, fps=60):
    ci = A.clip(J, clip)
    c = J["anims"][ci]
    D = c["dur"]
    ts = [i / fps for i in range(int(round(D * fps)) + 1)]
    Ps = [A.Pose(J).at(ci, t) for t in ts]
    B = A.bi(J)
    names = [b["name"] for b in J["bones"]]
    o = {"dur": D, "ev": [(e["t"], e["name"]) for e in c.get("ev", [])]}
    Lr = np.array([P.l[:, 2] for P in Ps])
    dl = np.abs(np.diff(Lr, axis=0))
    i, j = np.unravel_index(int(np.argmax(dl)), dl.shape)
    o["goc_khoa"] = (float(dl.max()), names[j], ts[i])
    Wr = np.array([np.degrees(np.arctan2(P.w[:, 2], P.w[:, 0])) for P in Ps])
    dw = np.abs((np.diff(Wr, axis=0) + 180.0) % 360.0 - 180.0)
    i, j = np.unravel_index(int(np.argmax(dw)), dw.shape)
    o["goc_tg"] = (float(dw.max()), names[j], ts[i])
    best = (0.0, "", 0.0)
    for q in range(len(Ps) - 1):
        a_ = {(s, a): V for s, a, V, al in Ps[q].items() if al > 0.05}
        b_ = {(s, a): V for s, a, V, al in Ps[q + 1].items() if al > 0.05}
        for kq in set(a_) & set(b_):
            dd = float(np.hypot(*(a_[kq] - b_[kq]).T).max())
            if dd > best[0]:
                best = (dd, J["slots"][kq[0]]["name"], ts[q])
    o["buoc"] = best
    o["dau_cuoi"] = lech(Ps[0], Ps[-1])
    o["dau_idle0"] = lech(Ps[0], A.Pose(J).at(A.clip(J, "idle"), 0.0))
    # IK: đốt cuối có chĩa đúng đích bàn chân, đúng độ dài không (hở chỗ gối – bàn chân)
    P0 = A.Pose(J).at(A.clip(J, "idle"), 0.0)
    hở = 0.0
    for a, b, tg in LEGS:
        l2 = float(np.hypot(*(P0.bone_pt(B[tg]) - P0.bone_pt(B[b]))))
        for P in Ps:
            kb = P.bone_pt(B[b])
            ax = P.w[B[b]][[0, 2]] / max(1e-9, np.hypot(*P.w[B[b]][[0, 2]]))
            tip = kb + ax * l2
            hở = max(hở, float(np.hypot(*(tip - P.bone_pt(B[tg])))))
    o["ik_ho"] = hở
    # pháo: các mảnh cứng trên bone30 / bone97 / bone118 … giữ đúng góc với nhau (không lệch trục: chỉ bone97 dời dọc trục)
    lg = 0.0
    for P in Ps:
        r30 = math.degrees(math.atan2(P.w[B["bone30"]][2], P.w[B["bone30"]][0]))
        for nb in ("bone97", "bone118", "bone122", "bone123", "bone119", "bone120", "bone121"):
            r = math.degrees(math.atan2(P.w[B[nb]][2], P.w[B[nb]][0]))
            r0 = math.degrees(math.atan2(P0.w[B[nb]][2], P0.w[B[nb]][0])) - math.degrees(math.atan2(P0.w[B["bone30"]][2], P0.w[B["bone30"]][0]))
            lg = max(lg, abs((r - r30 - r0 + 180) % 360 - 180))
    o["phao_lech"] = lg
    xs0, xs1, ys0, ys1 = [], [], [], []
    for P in Ps:
        V = duc_tg(J, img, P)
        xs0.append(V[:, 0].min())
        xs1.append(V[:, 0].max())
        ys0.append(V[:, 1].min())
        ys1.append(V[:, 1].max())
    Wd = np.array(xs1) - np.array(xs0)
    o["ngang"] = (float(Wd.max()), ts[int(np.argmax(Wd))])
    o["cao"] = (float(max(ys1)), ts[int(np.argmax(ys1))])
    o["thap"] = (float(min(ys0)), ts[int(np.argmin(ys0))])
    o["cham"] = [(t, float(ys0[int(round(t * fps))])) for t, n in o["ev"] if n == "cham_dat"]
    return o


# ---------------------------------------------------------------- GIF + tờ khung
def khung_bao(J, img, ci, D, h):
    ts = [i / 30 for i in range(int(round(D * 30)) + 1)]
    bs = np.array([[V[:, 0].min(), V[:, 1].min(), V[:, 0].max(), V[:, 1].max()]
                   for V in (duc_tg(J, img, A.Pose(J).at(ci, t)) for t in ts)])
    pad = 0.07 * h
    return (bs[:, 0].min() - pad, min(bs[:, 1].min(), -0.05 * h) - pad, bs[:, 2].max() + pad, bs[:, 3].max() + pad)


def ve(J, img, clip, dang, ra_dir, cao_px=250, box=None):
    ci = A.clip(J, clip)
    c = J["anims"][ci]
    D = c["dur"]
    fps = 30
    n = int(round(D * fps))
    ts = [i / fps for i in range(n + 1)]
    h = J["game"]["height"]
    box = box or khung_bao(J, img, ci, D, h)
    sc = cao_px / h
    ev = [(e["t"], e["name"]) for e in c.get("ev", [])]
    f15 = ImageFont.truetype(FONT, 15)
    frames = []
    gy = box[3] * sc
    for t in ts:
        im = A.render(J, img, A.Pose(J).at(ci, t), box, sc, bg=BG, ss=2).convert("RGB")
        d = ImageDraw.Draw(im)
        d.line([(0, gy), (im.width, gy)], fill=(168, 168, 168), width=2)
        txt = f"{dang} {clip} {t:.2f}s"
        for te, nm in ev:
            if te - 0.5 / fps <= t < te + 3.5 / fps:
                txt += f"  [{nm}]"
        d.text((8, 6), txt, fill=(70, 70, 70), font=f15)
        frames.append(im)
    os.makedirs(ra_dir, exist_ok=True)
    gif = os.path.join(ra_dir, f"{dang}_{clip}.gif")
    seq = frames[:-1]
    seq[0].save(gif, save_all=True, append_images=seq[1:], duration=int(round(1000 / fps)), loop=0, optimize=False)
    # tờ 12 khung đều trên [0, D); mỗi sự kiện một khung riêng đúng giờ; giờ + sự kiện ghi dưới khung (như mẫu Tí Tách)
    sel = [i * D / 12 for i in range(12)]
    evs = {}
    for te, nm in ev:
        same = [q for q in evs if abs(sel[q] - te) < 1e-6]
        if same:
            evs[same[0]].append(nm)
            continue
        q = min((q for q in range(1, 12) if q not in evs), key=lambda q: abs(sel[q] - te))
        sel[q] = te
        evs[q] = [nm]
    order = sorted(range(12), key=lambda q: sel[q])
    sel = [sel[q] for q in order]
    evs = {order.index(q): v for q, v in evs.items()}
    tw, th0 = frames[0].size
    kk = min(1.0, 215.0 / tw)
    tw2, th2 = int(tw * kk), int(th0 * kk)
    lab = 40
    cot = 6
    sheet = Image.new("RGB", (tw2 * cot, (th2 + lab) * 2), BG)
    d = ImageDraw.Draw(sheet)
    f13 = ImageFont.truetype(FONT, 13)
    for q, t in enumerate(sel):
        im = A.render(J, img, A.Pose(J).at(ci, t), box, sc, bg=BG, ss=2).convert("RGB")
        ImageDraw.Draw(im).line([(0, gy), (im.width, gy)], fill=(176, 176, 176), width=2)
        ox, oy = (q % cot) * tw2, (q // cot) * (th2 + lab)
        sheet.paste(im.resize((tw2, th2), Image.LANCZOS), (ox, oy))
        d.text((ox + 4, oy + th2 + 3), f"{clip} {t:.2f}s", fill=(30, 30, 30), font=f13)
        if q in evs:
            d.text((ox + 4, oy + th2 + 19), " ".join(evs[q]), fill=(170, 20, 20), font=f13)
    for q in range(1, cot):
        d.line([(q * tw2, 0), (q * tw2, sheet.height)], fill=(150, 150, 150))
    png = os.path.join(ra_dir, f"{dang}_{clip}.png")
    sheet.save(png)
    return gif, png, n


def kiem(d, path, nop, chi_so):
    _DIEM.clear()
    J, img, _ = A.load(path)
    h = J["game"]["height"]
    print(f"{path}: chiều cao game {h:.0f}; clip {[c['name'] for c in J['anims']]}")
    di = do(J, img, "idle")
    print(f"  idle: bước dời lớn nhất {di['buoc'][0]:.2f}; ngang {di['ngang'][0]:.0f} = {di['ngang'][0] / h:.2f} × cao; đáy y {di['thap'][0]:.1f}")
    for c in ("win", "lose"):
        o = do(J, img, c)
        print(f"  {c}: {o['dur']:.2f} s, sự kiện {[(round(t, 3), n) for t, n in o['ev']]}")
        print(f"    nối vòng: đầu ↔ cuối lệch {o['dau_cuoi']:.3f}" + (f"; đầu ↔ khung 0 idle lệch {o['dau_idle0']:.3f}" if c == "win" else ""))
        print(f"    góc nhảy 60 khung/giây: khoá {o['goc_khoa'][0]:.1f}° ({o['goc_khoa'][1]} @ {o['goc_khoa'][2]:.3f}s), thế giới "
              f"{o['goc_tg'][0]:.1f}° ({o['goc_tg'][1]} @ {o['goc_tg'][2]:.3f}s)")
        print(f"    bước dời lớn nhất {o['buoc'][0]:.1f} ({o['buoc'][1]} @ {o['buoc'][2]:.3f}s) = {o['buoc'][0] / h:.3f} × cao")
        print(f"    IK chân: hở gối – bàn chân lớn nhất {o['ik_ho']:.2f}; pháo: mảnh cứng lệch góc với thân pháo lớn nhất {o['phao_lech']:.2f}°")
        print(f"    ngang lớn nhất {o['ngang'][0]:.0f} = {o['ngang'][0] / h:.2f} × cao (@ {o['ngang'][1]:.2f}s); cao nhất y {o['cao'][0]:.0f} "
              f"(@ {o['cao'][1]:.2f}s); thấp nhất y {o['thap'][0]:.1f} (@ {o['thap'][1]:.2f}s); lúc cham_dat: "
              f"{[(round(t, 2), round(y, 1)) for t, y in o['cham']]}")
        if not chi_so:
            gif, png, nf = ve(J, img, c, ten(d), os.path.join(TT, "xem") if nop else os.path.join(DUNG, "xem_thu_phao"))
            print(f"    {gif} ({nf} khung) | {png}")


def soi(d, clip, ts, sc, box, nop):
    path = os.path.join(TT, "ra", ten(d) + ".atomik") if nop else os.path.join(DUNG, ten(d) + "_ghep.atomik")
    J, img, _ = A.load(path)
    ci = A.clip(J, clip)
    h = J["game"]["height"]
    if box is None:
        box = khung_bao(J, img, ci, J["anims"][ci]["dur"], h)
    f = ImageFont.truetype(FONT, 16)
    ims = []
    for t in ts:
        im = A.render(J, img, A.Pose(J).at(ci, t), box, sc, bg=BG, ss=2).convert("RGB")
        ImageDraw.Draw(im).text((6, 4), f"{ten(d)} {clip} {t:.2f}s", fill=(40, 40, 40), font=f)
        ims.append(im)
    cot = min(4, len(ims))
    o = Image.new("RGB", (ims[0].width * cot, ims[0].height * ((len(ims) + cot - 1) // cot)), BG)
    for i, im in enumerate(ims):
        o.paste(im, ((i % cot) * im.width, (i // cot) * im.height))
    od = os.path.join(DUNG, "xem_thu_phao")
    os.makedirs(od, exist_ok=True)
    p = os.path.join(od, f"soi_{ten(d)}_{clip}.png")
    o.save(p)
    print(p, o.size)


def main(a):
    nop = "--nop" in a
    chi_so = "--chi-so" in a
    a = [x for x in a if not x.startswith("--")]
    cmd = a[0] if a else ""
    if cmd == "soi":
        d = int(a[1])
        box = tuple(float(x) for x in a[5].split(",")) if len(a) > 5 else None
        soi(d, a[2], [float(x) for x in a[3].split(",")], float(a[4]) if len(a) > 4 else 0.5, box, nop)
        return
    ds = [int(a[1])] if len(a) > 1 and a[1] in ("1", "2") else [1, 2]
    if cmd == "lam":
        for d in ds:
            lam(d, nop)
    elif cmd == "kiem":
        for d in ds:
            p = os.path.join(TT, "ra", ten(d) + ".atomik") if nop else os.path.join(DUNG, ten(d) + "_ghep.atomik")
            kiem(d, p, nop, chi_so)
    else:
        print(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])

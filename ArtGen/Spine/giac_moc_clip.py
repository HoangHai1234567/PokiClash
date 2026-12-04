# -*- coding: utf-8 -*-
"""Thú một sừng đảo Mộc (giac_moc): clip theo ý người dùng (2026-11-13), dựng ở TẦNG ĐIỀU KHIỂN của rig gốc monster_3804 rồi để runtime
Spine thật nướng (43 ràng buộc đường cong, 8 IK, 8 physics của họ vẫn chạy; skill pokiclash-spine-rig mục 00 "CLIP MỚI trên rig gốc").

Người dùng:
- appear: "làm nó nhảy vào thôi".           - idle: giống họ (idle_01).       - run, die: giống họ (run_01, die_01).
- đánh thường: giống skill 1, dậm chân mạnh tạo vết nứt tới đối thủ (fx làm riêng) → skill_01_3 (co chân trước gần rồi dậm).
- chiêu mana: giống skill_02, ngẩng lên tụ cầu năng lượng trên đỉnh sừng rồi cúi xuống phóng tia từ cầu.
- chiêu cuối: open_01 mở phần bụng, open_02 giữ lúc mở; quả tim trong bụng phát sáng cực mạnh rồi bắn một tia chết chóc vào đối thủ.

Rig gốc (con nhìn sang PHẢI): root > bone (dời cả con; bốn đích IK chân là con của nó) > bone4 > bone2 (thân, không gồm bàn chân) >
bone5 (ngực) > bone25 > bone24 > bone65 (đầu) > bone66 (sừng, không bao giờ cử động so với đầu).

Kênh riêng (ghi <scan>/kenh_rieng.json, giac_moc_rig.py đọc): bay = (x, y) dời xương move (appear nhảy từ ngoài vào); cau = 0..1+ cỡ quả
cầu ở đỉnh sừng (chiêu mana); tim = tỉ lệ quả tim (chiêu cuối: đập, phình); hien = 0..1 độ đậm cả con (appear hiện dần).

    giac_moc_clip.py dung                 ghép, ghi <scan>/lam_clip/gm_extra.json + kenh_rieng.json
    giac_moc_clip.py xem [clip,..|het] [n] [view|het] [t0] [t1]   tờ khung trên rig gốc → <scan>/lam_clip/khung/<clip>.jpg
    giac_moc_clip.py mau                  lấy mẫu 30 khung/giây → <scan>/sample_moi.json
Chạy qua quai/khoa.py chrome (xem, mau mở Chrome ngầm)."""
import json
import math
import os
import shutil
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
MON = "monster_3804"
FPS = 30.0


def sxs():
    for p in [os.environ.get("SXS"), r"D:\Ripper\SwordxStaff", r"D:\RefAnimation\SwordxStaff", r"E:\Ripper\SwordxStaff"]:
        if p and os.path.isdir(p):
            return p
    raise SystemExit("không thấy thư mục SwordxStaff (đặt biến môi trường SXS)")


SCAN = os.path.join(sxs(), "scan", MON)
RIG = os.path.join(sxs(), "web", "assets", "Monster", MON)
LAM = os.path.join(SCAN, "lam_clip")
I = json.load(open(os.path.join(SCAN, "info.json"), encoding="utf-8"))
TEN = [b["name"] for b in I["bones"]]
PA = [b["parent"] for b in I["bones"]]
B0 = np.array([[b["x"], b["y"], b["rot"], b["sx"], b["sy"]] for b in I["bones"]], float)
IKS = [k["name"] for k in I["ik"]]
ix = TEN.index
_S = None


class Dang:
    """một dáng ở tầng điều khiển: u (số xương, 5) = x, y, xoay, tỉ lệ x, y CHƯA áp ràng buộc; k độ trộn IK; ex = kênh riêng."""

    def __init__(self, u, k, ex=None):
        self.u, self.k = u, k
        self.ex = ex or dict(cau=0.0, tim=1.0, hien=1.0)

    def tron(self, B, w):
        return Dang(self.u + (B.u - self.u) * float(w), self.k + (B.k - self.k) * float(w), dict(self.ex))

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
        _S = {}
        for c, v in S.items():
            U = np.array([f["u"] for f in v["frames"]], float)
            U[:, :, 2] = np.degrees(np.unwrap(np.radians(U[:, :, 2]), axis=0))
            U[:, :, 2] += 360.0 * np.round((B0[None, :, 2] - U[:1, :, 2]) / 360.0)
            _S[c] = (float(v["dur"]), U, np.array([[q[0] for q in f["k"]] for f in v["frames"]], float))
    return _S


def dk(clip, t, lap=False):
    dur, U, Kk = nap()[clip]
    x = ((t % dur) if lap else min(max(t, 0.0), dur)) * FPS
    i0 = min(int(x), len(U) - 1)
    i1 = min(i0 + 1, len(U) - 1)
    w = x - i0
    return Dang(U[i0] * (1 - w) + U[i1] * w, Kk[i0] * (1 - w) + Kk[i1] * w)


def nghi():
    return dk("idle_01", 0.0)


def em(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def ra(x, k=2.0):
    x = min(1.0, max(0.0, x))
    return 1 - (1 - x) ** k


def vao(x, k=2.0):
    x = min(1.0, max(0.0, x))
    return x ** k


def cung(t, t0, t1, t2, t3):
    if t <= t0 or t >= t3:
        return 0.0
    if t < t1:
        return em((t - t0) / (t1 - t0))
    if t <= t2:
        return 1.0
    return 1.0 - em((t - t2) / (t3 - t2))


def cong(moc, t, kieu=None):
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


def rung(t, t0, bien, tan=6.0, hz=5.0, pha=0.0):
    r = t - t0
    return bien * math.exp(-r * tan) * math.sin(2 * math.pi * hz * r + pha) if r > 0 else 0.0


def giat(t, bien, hz=19.0, pha=0.0):
    return bien * (math.sin(2 * math.pi * hz * t + pha) * 0.6 + math.sin(2 * math.pi * hz * 1.73 * t + 1.3 + pha) * 0.4)


# ---------------------------------------------------------------- idle, walk, hit, die: nguyên của họ
def idle(t):
    return dk("idle_01", t, True)


def walk(t):
    return dk("run_01", t, True)


def hit(t):
    return dk("hit_01", t)


def die(t):
    return dk("die_01", t)


# ---------------------------------------------------------------- attack: co chân trước gần, DẬM mạnh (vết nứt chạy tới đối thủ là VFX)
A_DAM, A_TRUNG, A_DUR = 0.74, 0.92, 1.40


def attack(t):
    """ĐÒN THƯỜNG 1,40 s, đứng tại chỗ (skill_01_3 của họ): rướn người, co chân trước gần lên trước ngực 0,30 → 0,60 (giữ đỉnh một nhịp);
    DẬM xuống 0,74 (sự kiện dam: bụi, đất nứt); cả thân dộng theo, rung tắt dần; vết nứt chạy tới đối thủ (sự kiện trung 0,92); về nghỉ."""
    tau = cong([(0.0, 0.0), (0.60, 0.58), (0.66, 0.61), (A_DAM, 0.74), (1.33, 1.3333)], t, [None, None, lambda w: vao(w, 1.8), None])
    D = dk("skill_01_3", tau)
    D.doi("bone2", rung(t, A_DAM, 9.0, 8.0, 7.0), -rung(t, A_DAM, 16.0, 7.0, 6.0, 1.4))
    D.xoay("bone24", rung(t, A_DAM, 3.0, 7.0, 6.0, 0.6))
    return D.tron(nghi(), em((t - 1.26) / 0.14)) if t > 1.26 else D


# ---------------------------------------------------------------- cast: ngẩng lên tụ cầu ở đỉnh sừng, cúi xuống phóng tia từ cầu
C_TU, C_PHUN, C_HET, C_DUR = 0.40, 1.36, 2.30, 2.70


def cast(t):
    """CHIÊU MANA 2,70 s, đứng tại chỗ (skill_02 của họ, kéo dài đoạn giữ). Ngẩng cao dần 0 → 1,10, ngực hé mở cho năng lượng từ tim
    chảy lên; cầu năng lượng tụ ở ĐỈNH SỪNG từ 0,40 (lớn dần, đầu rung nhẹ mạnh dần); 1,11 → 1,33 CÚI gập đầu chĩa sừng về trước;
    1,36 PHÓNG tia từ quả cầu (sự kiện phun): thân giật lùi một nhịp, ghìm giữ tia tới 2,30 (rung nhỏ; tia của game chảy 0,88 s);
    cầu tắt, ngẩng lên về nghỉ."""
    tau = cong([(0.0, 0.0), (1.33, 1.33), (C_HET + 0.03, 1.78), (C_DUR - 0.08, 2.0)], t)
    D = dk("skill_02", tau)
    tu = cung(t, C_TU, 1.10, 1.10, 1.30)
    giu = cung(t, C_PHUN, C_PHUN + 0.05, C_HET - 0.08, C_HET + 0.05)
    D.xoay("bone24", giat(t, 0.9, 16.0) * (0.25 + 0.75 * tu) * (tu > 0) + giat(t, 0.7, 23.0, 0.8) * giu)
    lui = -34.0 * cung(t, C_PHUN - 0.01, C_PHUN + 0.05, C_PHUN + 0.12, C_PHUN + 0.55) - 10.0 * giu
    D.doi("bone2", lui + giat(t, 1.8, 21.0, 2.0) * giu, giat(t, 1.4, 19.0, 0.4) * giu)
    D.ex["cau"] = max(0.0, cong([(C_TU - 0.02, 0.0), (1.10, 0.95), (C_PHUN - 0.04, 1.0), (C_PHUN, 1.25), (C_PHUN + 0.10, 0.80), (C_HET - 0.06, 0.70),
                                 (C_HET + 0.06, 0.0)], t, [lambda w: ra(w, 1.5), None, None, None, None, em])
                      + 0.05 * giat(t, 1.0, 13.0) * (tu > 0 or giu > 0))
    return D.tron(nghi(), em((t - (C_DUR - 0.14)) / 0.14)) if t > C_DUR - 0.14 else D


# ---------------------------------------------------------------- skill: mở ngực (open_01), giữ (open_02), tim rực sáng, bắn tia lớn
S_MO, S_TU, S_PHUN, S_HET, S_DONG, S_DUR = 0.95, 1.00, 2.05, 3.05, 3.55, 3.75
CK2 = 1.0667                                       # chu kỳ open_02


def skill(t):
    """CHIÊU CUỐI 3,75 s, đứng tại chỗ. 0 → 0,95 rướn cao, cổ dựng thẳng, các tấm vỏ ngực trượt MỞ (open_01), lộ quả tim; 1,00 → 2,05
    giữ dáng mở (open_02): tim đập nhanh dần, phình to, rực sáng (VFX), cả người rung mạnh dần; 2,05 BẮN tia lớn từ tim (sự kiện phun,
    trung 2,13): thân giật lùi mạnh, ghìm tia tới 3,05; tim xẹp, 3,05 → 3,55 hạ người, vỏ ngực ĐÓNG lại (open_01 chạy ngược); về nghỉ."""
    if t < S_HET:
        A = dk("open_01", min(t, 2.1667))
        Bo = dk("open_02", t - S_MO, True)
        D = A.tron(Bo, em((t - (S_MO - 0.10)) / 0.30))
    else:
        tau = cong([(S_HET, 0.62), (S_DONG, 0.0)], t, [em])
        D = dk("open_02", S_HET - S_MO, True).tron(dk("open_01", tau), em((t - S_HET) / 0.16))
        D = D.tron(nghi(), em((t - (S_DONG - 0.06)) / (S_DUR - S_DONG + 0.06)))
    tu = cung(t, S_TU, S_PHUN - 0.05, S_PHUN - 0.05, S_PHUN)
    giu = cung(t, S_PHUN, S_PHUN + 0.05, S_HET - 0.10, S_HET + 0.05)
    lac = 0.2 + 0.8 * vao(tu, 1.6)
    D.doi("bone2", (giat(t, 2.4, 15.0, 2.0) * lac * (tu > 0)) + giat(t, 3.0, 22.0, 1.0) * giu
          - 52.0 * cung(t, S_PHUN - 0.01, S_PHUN + 0.05, S_PHUN + 0.14, S_PHUN + 0.7) - 14.0 * giu
          + 16.0 * cung(t, S_PHUN - 0.22, S_PHUN - 0.04, S_PHUN - 0.04, S_PHUN),             # rướn tới lấy đà trước khi bắn
          giat(t, 2.0, 18.0, 0.5) * lac * (tu > 0) + giat(t, 2.2, 20.0, 0.2) * giu)
    D.xoay("bone24", giat(t, 1.0, 14.0, 1.0) * lac * (tu > 0) + giat(t, 0.9, 21.0, 0.3) * giu + 4.0 * cung(t, S_PHUN - 0.02, S_PHUN + 0.06, S_PHUN + 0.2, S_PHUN + 0.6))
    # quả tim: đập nhanh dần lúc tụ (1,6 → 5 nhịp / giây), phình tới 1,35; lúc bắn bung 1,5 rồi giữ 1,2 rung; hết tia xẹp về 1
    f = 1.6 + 3.4 * vao(tu, 1.5)
    dap = 0.06 * (0.5 + 0.5 * math.sin(2 * math.pi * f * (t - S_TU))) ** 3 * (tu > 0)
    D.ex["tim"] = (1.0 + 0.30 * vao(tu, 1.3) * (t < S_PHUN) + dap
                   + cong([(S_PHUN - 0.02, 0.0), (S_PHUN + 0.05, 0.50), (S_PHUN + 0.20, 0.22), (S_HET - 0.05, 0.18), (S_HET + 0.12, 0.0)], t,
                          [None, em, None, em]) * (t >= S_PHUN - 0.02)
                   + 0.03 * giat(t, 1.0, 17.0) * giu)
    return D


# ---------------------------------------------------------------- appear: nhảy từ ngoài vào, đáp thụp, đứng dậy
P_ROI, P_DAP, P_DUR = 0.20, 0.56, 1.75
P_XA = 1050.0                                      # bắt đầu ở sau lưng chừng này (ngoài khung), bay vào theo cung


def appear_bay(t):
    w = cong([(0.0, 0.0), (P_DAP, 1.0)], t, [lambda w: ra(w, 1.25)])
    return -P_XA * (1.0 - w), 0.0


def appear(t):
    """APPEAR 1,75 s (generate_01 của họ, bỏ đoạn gầm): cả con đang co người trên không (lấy từ 0,24 s của họ), bay vào từ phía sau
    theo cung, hiện dần 0,2 s đầu; ĐÁP thụp sâu 0,56 (sự kiện dap_dat: bụi, lá), bốn chân choãi, đầu chúi; đứng dậy 0,9 → 1,4; về nghỉ."""
    tau = cong([(0.0, 0.26), (P_DAP, 0.62), (0.95, 0.95), (1.45, 1.30)], t, [None, None, em])
    D = dk("generate_01", tau)
    D.doi("bone2", rung(t, P_DAP, 8.0, 7.0, 6.0), -rung(t, P_DAP, 14.0, 6.0, 5.0, 1.2))
    D = D.tron(nghi(), em((t - 1.15) / 0.50)) if t > 1.15 else D
    D.ex["hien"] = em(t / 0.18)
    return D


# ---------------------------------------------------------------- thắng / thua (2026-12-04; ArtGen/Spine/thang_thua/DAC_TA.md)
# Thú cổ thụ hiền mà oai, NẶNG: không bật nhảy, lấy đà dài, mọi cú dộng đi qua thân rồi tới tán lá trễ.
# win  2,60 s lặp, khung đầu = khung cuối = khung 0 idle. Nén lùi, NHỔM nửa thân trước co chân trước gần lên ngực (skill_05 của họ),
#      DẬM xuống (cham_dat): thân dộng, tán lá quật trễ; cúi đầu lấy đà rồi HẤT sừng lên trời, rống (gam), gồng rung; hạ đầu về ngang
#      tầm, LẮC ĐẦU khoe sừng hai nhịp, tán lá xào xạc lệch pha; về nghỉ.
# lose 3,20 s lặp, cả vòng ở dáng xìu (đứng): thân sụp và ngả lùi, hông hạ ngang ngực (lưng gù, không dốc về đầu như sắp húc), vai
#      hạ, cổ rụt + gục nên đầu xuống thấp sát ngực, nhưng đầu chỉ cúi VỪA (xoay −18° … −34° so với idle, mặt / mắt / sừng vẫn đọc
#      được), gai vai thõng, tán lá và mào rũ; hít một hơi (ngực nhô, cổ nhổm, đầu ngẩng nhẹ, lá nhấc) rồi THỞ DÀI xẹp sâu (run nhẹ);
#      chân trước gần cào đất hai lần, đầu cúi nhìn theo.
#      (2026-12-05: bản đầu lấy cả góc đầu của stun_01 + cúi thêm nên đầu xoay ~100–110°, mặt úp, sừng chĩa đất: người dùng chê "xoay
#      đầu nhìn dị tật". Giờ chỉ lấy DỜI cổ của stun_01, góc đầu tự đặt: L_DAU.)
import re  # noqa: E402

# chuỗi lá / dây trên lưng và hai túm lá sau đầu (gốc là con của xương sống lưng chạy trên đường cong lujin_bozi_3)
_LA = [i for i, n in enumerate(TEN) if re.match(r"(timao|baimao|toumao)", n)]
CHUOI_LA = []
for _g in _LA:
    if TEN[PA[_g]].startswith(("timao", "baimao", "toumao")):
        continue
    _c = [_g]
    while True:
        _k = [i for i in _LA if PA[i] == _c[-1]]
        if not _k:
            break
        _c.append(_k[0])
    CHUOI_LA.append([TEN[i] for i in _c])
THAN = ("bone3", "bone5", "bone25", "bone24", "bone52")            # khối thân / cổ / đầu / vai gần (tầng điều khiển của họ)


def _nhom(D, ten_xuong, B, w):
    """cộng w × (B − khung 0 idle) cho một nhóm xương (B: dáng của clip nguồn)."""
    N = nghi()
    for n in ten_xuong:
        D.u[ix(n)] += (B.u[ix(n)] - N.u[ix(n)]) * w
    return D


_CUM = {}


def cum_la():
    """chuỗi lá CHUNG một lưới (vd. tàu lá B_beimao_11 bám ba chuỗi timao_07/08/09) phải động gần như cùng nhau, lệch pha giữa chúng là
    xé / giãn lưới. Gom chuỗi theo lưới bám chung (att_goc.json); mỗi cụm một pha và một độ trễ theo chỗ đứng dọc sống lưng (đầu → đuôi:
    sóng chạy về sau, cụm kề nhau pha gần nhau). Trả (cụm của từng chuỗi, pha từng cụm, trễ từng cụm)."""
    if not _CUM:
        thuoc = {ix(b): i for i, ch in enumerate(CHUOI_LA) for b in ch}
        cha = list(range(len(CHUOI_LA)))

        def goc(i):
            while cha[i] != i:
                i = cha[i]
            return i
        for a in json.load(open(os.path.join(SCAN, "att_goc.json"), encoding="utf-8"))["atts"]:
            ds = {thuoc[b] for v in (a.get("w") or []) for b, w in v if w > 0.05 and b in thuoc}
            ds = sorted(ds)
            for x in ds[1:]:
                cha[goc(x)] = goc(ds[0])
        cum = [goc(i) for i in range(len(CHUOI_LA))]
        B = json.load(open(os.path.join(SCAN, "sample_dk.json"), encoding="utf-8"))["idle_01"]["frames"][0]["b"]
        x = np.array([B[ix(ch[0])][0] for ch in CHUOI_LA], float)
        xc = {c: float(x[[i for i in range(len(cum)) if cum[i] == c]].mean()) for c in set(cum)}
        x1, x0 = max(xc.values()), min(xc.values())
        _CUM.update(cum=cum, pha={c: 2.4 * (x1 - v) / (x1 - x0) for c, v in xc.items()},
                    tre={c: 0.09 * (x1 - v) / (x1 - x0) for c, v in xc.items()})
    return _CUM["cum"], _CUM["pha"], _CUM["tre"]


def la_quat(D, t, nguon, tre=0.035, het=1.0):
    """tán lá trễ: mỗi chuỗi lá cộng góc rung tắt dần của các cú dộng (nguon = [(giây, biên độ, tắt, hz)]), đốt sau trễ hơn và lớn dần
    ra ngọn; sóng chạy từ đầu ra đuôi theo cụm (cum_la)."""
    cum, pha, tr = cum_la()
    for i, ch in enumerate(CHUOI_LA):
        c = cum[i]
        for j, b in enumerate(ch):
            g = 0.0
            for t0, bien, tan, hz in nguon:
                g += rung(t, t0 + tre * j + tr[c], bien * (0.55 + 0.18 * j), tan, hz, pha[c])
            D.xoay(b, g * het)


def la_xao(D, t, bao, bien=3.0, hz=4.6):
    """lá xào xạc: sóng nhỏ chạy từ gốc ra ngọn, lệch pha theo cụm (bao: độ mạnh 0..1)."""
    if bao <= 0:
        return
    cum, pha, _ = cum_la()
    for i, ch in enumerate(CHUOI_LA):
        for j, b in enumerate(ch):
            D.xoay(b, bao * bien * (0.6 + 0.15 * j) * math.sin(2 * math.pi * hz * t - 0.75 * j + 1.5 * pha[cum[i]]))


W_D, W_DAM, W_GAM = 2.6, 0.74, 1.20
W_NHOM = 0.6         # lấy 60 % độ nhổm của skill_05: nhổm trọn thì chân trước gần kéo lên ~580 và đường cong thân cuộn hẳn, lộ mép cắt
                     # đầu trên mảnh đùi TQ_tuiR_2 và mép bụng P_shenti_01 (soi win 0,45–0,62)


def win_het(t):
    """1 → 0 ở 0,34 s cuối: tắt hẳn mọi rung để khung cuối trùng khung 0 idle."""
    return 1.0 - em((t - (W_D - 0.34)) / 0.34)


def win(t):
    """WIN 2,60 s lặp (đứng tại chỗ, không rời đất). 0 → 0,24 nén lùi; 0,24 → 0,50 NHỔM nửa thân trước, co chân trước gần lên ngực;
    treo tới 0,64; 0,74 DẬM (cham_dat): ngực dộng thấp, rung tắt dần, tán lá quật trễ; tới 0,98 cúi đầu lấy đà; 0,98 → 1,20 HẤT sừng lên
    trời, rống (gam), gồng rung tới 1,60; 1,65 → 2,25 hạ đầu, lắc khoe sừng hai nhịp, lá xào xạc; 2,25 → 2,60 về khung 0 idle."""
    D = dk("idle_01", 4.0 * t / W_D, True)        # idle chạy trọn một vòng: lá vẫn phất, khung cuối = khung 0 idle
    tau5 = cong([(0.0, 0.0), (0.24, 0.37), (0.48, 0.64), (0.60, 0.95), (W_DAM, 1.10), (0.98, 1.34)], t,
                [em, lambda w: ra(w, 1.6), None, lambda w: vao(w, 1.5), lambda w: ra(w, 1.4)])
    w5 = 1.0 - em((t - 0.90) / 0.34)
    if w5 > 0:                                     # cộng phần chuyển động của skill_05 (so với khung 0 của nó): khung đầu đúng idle
        D.u += (dk("skill_05", tau5).u - dk("skill_05", 0.0).u) * (w5 * W_NHOM)
    i_ = ix("TQR_2")
    D.u[i_, 1] = max(D.u[i_, 1], B0[i_, 1])        # skill_05 đẩy đích chân xuống dưới đất lúc dậm (chân lún): chặn ở mặt đất
    # hất sừng: lấy dáng ngẩng của skill_05 (0,98 s) cho thân / cổ / đầu, chân trước giữ trên đất
    hat = cong([(0.98, 0.0), (W_GAM, 1.0), (1.60, 1.0), (1.86, 0.30), (2.30, 0.0)], t, [lambda w: ra(w, 2.2), None, em, em])
    if hat > 0:
        _nhom(D, ("bone3", "bone25", "bone24"), dk("skill_05", 0.98), hat)
        D.doi("bone5", -30.0 * hat, 46.0 * hat).xoay("bone5", -9.0 * hat)
        D.xoay("bone24", 17.0 * hat).xoay("bone25", 5.0 * hat)         # ngửa mõm lên trời mà rống
    gong = cung(t, W_GAM, W_GAM + 0.04, 1.52, 1.62)
    D.xoay("bone24", giat(t, 1.1, 17.0) * gong)
    D.doi("bone2", giat(t, 1.6, 21.0, 0.6) * gong, giat(t, 1.2, 19.0, 1.1) * gong)
    # dậm: thân dộng (rung tắt dần), không lún chân xuống đất
    D.doi("bone2", rung(t, W_DAM, 7.0, 7.5, 6.5), -rung(t, W_DAM, 13.0, 7.0, 5.5, 1.3))
    D.xoay("bone24", rung(t, W_DAM, 2.5, 7.0, 6.0, 0.5))
    # lắc đầu khoe sừng hai nhịp (sừng quét một cung), cổ đánh ngược nhẹ
    lac = cung(t, 1.62, 1.74, 2.06, 2.26)
    s_ = math.sin(2 * math.pi * 2.3 * (t - 1.66))
    D.xoay("bone24", 13.0 * s_ * lac)
    D.xoay("bone25", -3.0 * s_ * lac)
    D.doi("bone24", 12.0 * s_ * lac, 0.0)
    het = win_het(t)
    la_quat(D, t, [(W_DAM, 9.0, 4.2, 3.2), (W_GAM - 0.06, 7.0, 4.0, 3.0)], het=het)
    la_xao(D, t, cung(t, 1.55, 1.75, 2.10, 2.40), 3.2, 4.6)
    return D


L_D = 3.2


def l_tho(t):
    """hơi thở: 0 dáng xìu, +1 hít căng, −1 xẹp sâu (lặp đúng L_D, nối vòng êm)."""
    return cong([(0.0, 0.0), (0.20, 0.0), (1.00, 1.0), (1.16, 1.0), (1.56, -1.0), (1.90, -1.05), (2.60, -0.25), (L_D, 0.0)], t % L_D,
                [None, em, None, lambda w: ra(w, 1.6), em, em, em])


def l_cao(t):
    """chân trước gần cào đất hai lần: (dời x, nhấc y) của đích TQR_2."""
    tq = t % L_D
    if not 1.95 <= tq <= 2.95:
        return 0.0, 0.0
    x = cong([(1.95, 0.0), (2.13, 26.0), (2.33, -34.0), (2.50, 18.0), (2.68, -24.0), (2.95, 0.0)], tq, [em, None, em, None, em])
    y = cong([(1.95, 0.0), (2.13, 22.0), (2.23, 3.0), (2.33, 0.0), (2.50, 16.0), (2.60, 2.0), (2.68, 0.0), (2.95, 0.0)], tq,
             [em, vao, None, em, vao, None, None])
    return x, y


L_DAU = -27.0        # góc thế giới của đầu (bone65) so với khung 0 idle ở dáng xìu (chuỗi đầu bone5 > bone25 > bone24 > bone65 không
                     # có ràng buộc: góc đầu = tổng góc riêng); thở dài + gật nhẹ của idle + nhìn theo chân cộng thêm tới ~ −34°
L_NGUC, L_CO = -10.0, -40.0      # ngực chúi, cổ gục (góc riêng thêm so với idle); đầu ngửa bù lại cho tổng = L_DAU. Cổ đã rụt theo dời
                                 # của stun_01 nên gục càng nhiều đầu càng xuống thấp và lùi về sát ngực (−16 → −40: đầu thấp thêm ~65,
                                 # lùi ~35 đơn vị); cổ gục ít thì đầu cao, chìa tới, sừng chĩa trước như sắp húc
L_GAI = -75.0                    # gai vai gần (bone48) rũ thêm so với dáng stun_01: thõng dọc vai
L_LUI = -24.0                    # thân ngả lùi (chân giữ trên đất): co rúm, không dồn tới
L_HONG = (-55.0, 4.0)            # hông hạ (dời y) + chúi đuôi xuống (xoay): mông sụp ngang ngực, lưng không dốc xuống phía đầu
                                 # như con sắp húc


def _xiu():
    """dáng xìu gốc (không thở): thân sụp, vai hạ; cổ rụt xuống + gục ra trước (DỜI của khung 0 stun_01 của họ cho bone5 / bone25 /
    bone24, vai gần bone52 lấy cả góc) nên đầu xuống thấp, hình bóng đổi rõ; góc tự đặt: ngực L_NGUC, cổ L_CO, đầu ngửa bù để đầu chỉ
    cúi L_DAU (mõm chúc xuống, mắt và sừng vẫn đúng hướng, không úp mặt)."""
    D = nghi()
    S = dk("stun_01", 0.0)
    for n in ("bone52", "bone48"):           # vai gần rũ; bone48 (gai vai P_tuijiao_R01) bù góc như stun_01, thiếu thì gai quay
        D.u[ix(n)] = S.u[ix(n)]             # theo vai, chọc ngang má
    D.xoay("bone48", L_GAI)                  # gai vai rũ xuống dọc vai (đầu hạ thấp ngay sau vai gần: gai chĩa tới là đâm ngang mặt)
    for n in ("bone5", "bone25", "bone24"):
        D.u[ix(n), :2] = S.u[ix(n), :2]
    D.doi("bone2", L_LUI, -34.0)
    D.doi("bone3", 0.0, L_HONG[0]).xoay("bone3", L_HONG[1])
    D.doi("bone5", 0.0, -12.0).xoay("bone5", L_NGUC)        # vai sụp, ngực chúi
    D.xoay("bone25", L_CO)                                   # cổ gục ra trước (xoay quanh gốc cổ: không kéo dài cổ)
    D.xoay("bone24", L_DAU - L_NGUC - L_CO)                  # đầu ngửa bù: chỉ cúi L_DAU so với idle
    return D


def lose(t):
    """LOSE 3,20 s lặp, đứng, cả vòng ở dáng xìu (_xiu: đầu rụt thấp, chỉ cúi L_DAU): hít lên 0,2 → 1,0 (ngực nhô, cổ nhổm, đầu
    ngẩng nhẹ, lá nhấc), THỞ DÀI 1,16 → 1,56 xẹp sâu (run nhẹ), lắng; 1,95 → 2,95 chân trước gần cào đất hai lần, đầu cúi nhìn theo;
    tán lá rũ cả vòng. Góc đầu so với idle trong cả vòng: −18° … −34°."""
    tq = t % L_D
    D = dk("idle_01", 4.0 * tq / L_D, True)       # giữ lá phất chậm của idle làm nền rồi đè dáng xìu
    X = _xiu()
    _nhom(D, THAN + ("bone2", "bone48"), X, 1.0)
    b = l_tho(tq)
    # hít: ngực nhô, cổ nhổm, đầu ngẩng nhẹ (đầu +11°); thở dài: ngực, thân xẹp sâu kéo đầu xuống thấp, đầu chỉ cúi thêm ~2,5°
    D.doi("bone5", 0.0, (22.0 if b > 0 else 18.0) * b).xoay("bone5", (3.0 if b > 0 else 1.0) * b)
    D.doi("bone2", 0.0, (10.0 if b > 0 else 14.0) * b)
    D.xoay("bone25", (6.0 if b > 0 else 1.5) * b)
    D.xoay("bone24", (2.0 if b > 0 else 0.0) * b)
    r = cung(tq, 1.50, 1.58, 1.80, 1.98)
    D.xoay("bone24", giat(tq, 0.8, 14.0) * r)
    D.doi("bone2", giat(tq, 1.2, 16.0, 0.7) * r, 0.0)
    cx, cy = l_cao(tq)
    D.doi("TQR_2", cx, cy)
    D.xoay("TQR_2", 0.25 * cy)
    nhin = cung(tq, 1.95, 2.15, 2.75, 2.95)
    D.xoay("bone24", -2.5 * nhin)
    # tán lá rũ: đốt gốc chúc về phía sau-dưới, đốt sau cong thêm; hít vào lá nhấc, thở ra lá rũ thêm (trễ dần ra ngọn)
    ru = ru_la()
    cum, _, tr = cum_la()
    for i, ch in enumerate(CHUOI_LA):
        c = cum[i]
        g = float(np.mean([ru[CHUOI_LA[k][0]] for k in range(len(CHUOI_LA)) if cum[k] == c]))   # cụm chung lưới rũ cùng góc
        for j, bn in enumerate(ch):
            bt = l_tho(tq - 0.05 * j - tr[c])
            D.xoay(bn, (g if j == 0 else 0.25 * g) * (1.0 - 0.22 * bt) + (2.5 if j else 0.0) * max(0.0, -bt))
    # mào lá sau đầu (bốn phiến cứng P_toufa2..5): cúi đầu thì chúng dựng ngược lên như đang giận → ép xẹp ra sau dọc gáy (như tai cụp)
    for k, (bn, g) in enumerate(ru_mao().items()):
        D.xoay(bn, g - 8.0 * l_tho(tq - 0.06 - 0.03 * k))
    return D


MAO = ("bone26f4", "bone26f5", "bone26f6", "bone26f7")
MAO_LECH = -15.8


def ru_mao():
    """góc ép mào: đưa 85 % về hướng thế giới 160° (nằm dọc gáy, chĩa ra sau). Hướng ở dáng xìu ≈ hướng ở khung 0 stun_01 + MAO_LECH
    (mào chạy trên đường cong cổ nên lệch đổi theo dáng cổ; đo lại trên sample_moi.json mỗi khi đổi _xiu: bản 12-04 cúi đầu ~100°
    là −19°, dáng xìu 12-05 (L_CO −40, hông hạ) là −15,8°)."""
    if "mao" not in _RU:
        S = json.load(open(os.path.join(SCAN, "sample_dk.json"), encoding="utf-8"))["stun_01"]["frames"][0]["b"]
        _RU["mao"] = {bn: 0.85 * (160.0 - (S[ix(bn)][2] + MAO_LECH)) for bn in MAO}
    return _RU["mao"]


_RU = {}


def ru_la():
    """góc rũ đốt gốc từng chuỗi lá ở dáng xìu: quay một phần về hướng thế giới 205° (chúc ra sau, xuống), đọc hướng thế giới đã áp
    ràng buộc của khung 0 stun_01 (sample_dk.json, đầu cúi gần như dáng xìu). Lá dựng ngược lên khi cúi đầu thì rũ nhiều, lá đã thõng thì
    rũ ít."""
    if CHUOI_LA[0][0] not in _RU:
        S = json.load(open(os.path.join(SCAN, "sample_dk.json"), encoding="utf-8"))["stun_01"]["frames"][0]["b"]
        for ch in CHUOI_LA:
            a = S[ix(ch[0])][2]
            _RU[ch[0]] = float(np.clip(0.55 * ((205.0 - a + 180.0) % 360.0 - 180.0), -6.0, 62.0))
    return _RU


CLIP = {"gm_idle": (4.0, idle), "gm_walk": (1.6667, walk), "gm_attack": (A_DUR, attack), "gm_cast": (C_DUR, cast),
        "gm_skill": (S_DUR, skill), "gm_appear": (P_DUR, appear), "gm_hit": (0.5, hit), "gm_die": (1.0, die),
        "gm_win": (W_D, win), "gm_lose": (L_D, lose)}
LAP = {"gm_idle", "gm_walk", "gm_win", "gm_lose"}
BAY = {"gm_appear": appear_bay}
SU_KIEN = {"gm_attack": [(A_DAM, "dam", ""), (A_TRUNG, "trung", "")],
           "gm_cast": [(C_TU, "tu", ""), (C_PHUN, "phun", ""), (C_HET, "het_phun", "")],
           "gm_skill": [(0.15, "mo", ""), (S_TU, "tu", ""), (S_PHUN, "phun", ""), (S_PHUN + 0.08, "trung", ""), (S_HET, "het_phun", ""),
                        (S_HET + 0.10, "dong", "")],
           "gm_appear": [(P_DAP, "dap_dat", "")],
           "gm_win": [(W_DAM, "cham_dat", ""), (W_GAM, "gam", "")]}


def dung(xem=False):
    out = []
    rieng = {}
    for ten, (dur, fn) in CLIP.items():
        n = int(round(dur * FPS)) + 1
        ts = [min(dur, i / FPS) for i in range(n)]
        Ds = [fn(t) for t in ts]
        U = np.array([d.u for d in Ds])
        Kk = np.array([d.k for d in Ds])
        bay = [list(BAY[ten](t)) if ten in BAY else [0.0, 0.0] for t in ts]
        if xem and ten in BAY:                     # giả lập ngay trên rig gốc phần xương move của rig mình lo
            U[:, ix("bone"), :2] += np.array(bay)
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
        iks = {kn: [[round(t, 4), round(float(v), 4), int(I["ik"][j]["bend"])] for t, v in zip(ts, Kk[:, j])] for j, kn in enumerate(IKS)
               if np.abs(Kk[:, j] - 1).max() > 1e-4}
        out.append({"name": ten, "dur": dur, "bones": bones, "iks": iks, "slots": {}})
        rieng[ten] = {"dur": dur, "cau": [float(d.ex["cau"]) for d in Ds], "tim": [float(d.ex["tim"]) for d in Ds],
                      "hien": [float(d.ex["hien"]) for d in Ds], "bay": bay, "su_kien": SU_KIEN.get(ten, []), "lap": ten in LAP}
        print(f"  {ten}: {dur:.2f} s, {n} khung, {len(bones)} xương có khoá, IK {list(iks)}")
    os.makedirs(LAM, exist_ok=True)
    for f in (MON + ".skel", MON + ".atlas", MON + ".png"):
        if not os.path.exists(os.path.join(LAM, f)):
            shutil.copy(os.path.join(RIG, f), os.path.join(LAM, f))
    json.dump(out, open(os.path.join(LAM, "gm_extra.json"), "w", encoding="utf-8"))
    if not xem:
        json.dump(rieng, open(os.path.join(SCAN, "kenh_rieng.json"), "w", encoding="utf-8"))
    print(os.path.join(LAM, "gm_extra.json"))
    return rieng


def _chay(*a):
    r = subprocess.run([sys.executable, "-I", os.path.join(HERE, "mo_xe", "chay.py"), *a], capture_output=True)
    sys.stdout.write(r.stdout.decode("utf-8", "replace")[-900:])
    if r.returncode:
        sys.stdout.write(r.stderr.decode("utf-8", "replace")[-1500:])
        sys.exit(1)


VIEW = "0,760,2300,2000"
VIEW_RIENG = {"gm_appear": "-400,760,3000,2000", "gm_skill": "0,860,2300,2200", "gm_cast": "0,860,2300,2200"}


def main(a):
    sys.stdout.reconfigure(encoding="utf-8")
    lenh = a[0] if a else "dung"
    if lenh == "dung":
        dung()
    elif lenh == "xem":
        dung(xem=True)
        cl = a[1] if len(a) > 1 and a[1] not in ("", "het") else ",".join(CLIP)
        n = a[2] if len(a) > 2 else "16"
        tt = (f"&t0={a[4]}" if len(a) > 4 else "") + (f"&t1={a[5]}" if len(a) > 5 else "")
        for c in cl.split(","):
            view = a[3] if len(a) > 3 and a[3] not in ("", "het") else VIEW_RIENG.get(c, VIEW)
            vw, vh = [float(x) for x in view.split(",")[2:]]
            _chay("sheet", LAM, MON, os.path.join(LAM, "khung"), f"anims={c}&extra=gm_extra.json&n={n}&tw=300&th={int(round(300 * vh / vw))}&cols=8&view={view}{tt}")
        dung()
    elif lenh == "mau":
        dung()
        _chay("sample", LAM, MON, os.path.join(SCAN, "sample_moi.json"), ",".join(CLIP), "30", "gm_extra.json")


if __name__ == "__main__":
    main(sys.argv[1:])

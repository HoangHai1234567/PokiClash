# -*- coding: utf-8 -*-
"""Quỷ lửa cầm đao lớn (quy_dao, tướng thứ 7 đảo Hỏa): RESKIN trên rig con gốc monster_3655 (quỷ lửa lưng gù vác kiếm khổng lồ).

- Xương: đủ mọi xương của họ, dáng gốc = khung 0 idle_01 (biến đổi riêng ĐÃ ÁP ràng buộc `l`, lấy mẫu bằng runtime Spine thật: IK hai
  chân, IK tay gần bám điểm trên vũ khí, vũ khí bám bàn tay xa (transform constraint) đều đã nướng thành FK).
- Hình: MỖI hình của họ một hình của mình, NGUYÊN lưới của họ (đỉnh, tam giác, uv, trọng số; điểm gắn theo ma trận dáng gốc att_goc.json).
  Mảnh đổi dáng (đao, sừng, mặt nạ, giáp vai, bờm lửa...) khai trong manh/dat_moi.json: ảnh của mình đặt "đúng chỗ, đúng cỡ", lưới dày của
  mình, mỗi đỉnh biến dạng như điểm tương ứng trên lưới của họ.
- Thứ tự vẽ: của họ. Họ đổi thứ tự vẽ trong clip (vũ khí + bàn tay xa ra trước chân / bờm / mặt / cả thân): slot "di động" được nhân bản ở
  từng chỗ chèn (tên `<slot>@<chỗ>`), mỗi khung bật đúng bản theo thứ tự vẽ của họ.
- Clip (người dùng dặn 2026-11-13):
    idle    KHÁC con gốc: thở chậm nặng (nhịp idle_01 kéo giãn), mỗi vòng một lần xốc đao trên vai rồi thả mũi đao xuống đất, bấu vuốt,
            lửa bờm bùng theo
    walk    KHÁC con gốc: VÁC ĐAO NGANG VAI mà bước (thân trên lấy dáng vác của skill_02, chân + hông của run_01)
    attack  vung đao chém NẶNG NỀ, impact lớn (skill_02: xốc đao lên vai chậm, gồng, bổ xuống nhanh, đao cắm đất, lôi về) + lao
    cast    giống skill_01, đổi nhẹ: giơ đao hai tay quá đầu, GỒNG tụ lửa (bờm bùng) rồi bổ cắm xuống đất
    skill   giống skill_04_1: LAO TỚI rồi liên hoàn chém như animation gốc, nhảy lên bổ xuống, lùi về
    appear  (tự làm) từ trên trời bổ đao xuống đất (đoạn rơi của skill_04), đứng dậy, dang tay gầm (dáng skill_03)
    die     (tự làm) die_01 của họ (bật ngửa, đao cắm đất, đổ sấp) + lửa bờm lụi dần, mờ dần
    hit     hit_01
    aura    lửa bờm + râu uốn lượn liên tục (lặp, phủ lên mọi clip)
    win, lose  (2026-12-04, thang_thua/DAC_TA.md; hàm thang_thua) mừng thắng / ủ rũ thua, lặp liền. Dựng cùng mọi clip, chỉ ghép HAI clip
            này vào file trong Assets (ArtGen/Spine/quy_dao_tt.py → thang_thua/ra/). Đao = MỘT mảnh cứng gắn tay xa như idle ở mọi khung.
- Vệt chém, lửa, bụi, nổ: VFX của game (rig chỉ đặt sự kiện + xương `mui_dao`, `than_dao`, `mieng`).

    quy_dao_rig.py                              dựng, xuất inbox/quy_dao_1/rig/
    quy_dao_rig.py soi <clip> <giây,..> [tỉ lệ]   khung lớn nền xám → rig/soi_<clip>.png
    quy_dao_rig.py kiem                         góc nhảy lớn nhất giữa hai khung của từng clip
  QD_GOC=1: dựng thử bằng DA GỐC (ảnh part của họ) vào rig_goc/ (kiểm rig trùng con gốc, làm clip trước khi có da).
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
from quai.khung import Sk, goc_mat, mat  # noqa: E402
from quai.hoat import Clip  # noqa: E402
from quai.luoi import Luoi, luoi_vung  # noqa: E402
import quy_dao as G  # noqa: E402

GOC = os.environ.get("QD_GOC") == "1"
# QD_NON=1: DẠNG 1 (quỷ con chibi, quy_dao_non.py): cùng xương, cùng clip; đầu quả cầu to, sừng mầm, ba búi lửa, không râu, đao bè hơn. Dáng gốc
# của vài xương + slot ẩn + số riêng đọc từ inbox/quy_dao_non/mau/dang.json; mảnh thiếu trong inbox/quy_dao_non/manh thì lấy da dạng 2.
NON = os.environ.get("QD_NON") == "1" and not GOC
BASE_NON = os.path.join(HERE, "inbox", "quy_dao_non")
DANG = json.load(open(os.path.join(BASE_NON, "mau", "dang.json"), encoding="utf-8")) if NON else {}
TEN = os.environ.get("QD_TEN") or ("quy_dao_non" if NON else "quy_dao_1")
MANH = os.environ.get("QD_MANH") or (os.path.join(BASE_NON, "manh") if NON else os.path.join(G.BASE, "manh"))
MANH2 = os.path.join(G.BASE, "manh")                 # da dạng 2 (dạng non dùng lại thân, tay, chân, khố)
RA = os.environ.get("QD_RA") or (os.path.join(BASE_NON, "rig") if NON else os.path.join(G.BASE, "rig_goc" if GOC else "rig"))
SCAN = G.scan()
I = json.load(open(os.path.join(SCAN, "info.json"), encoding="utf-8"))
AG = json.load(open(os.path.join(SCAN, "att_goc.json"), encoding="utf-8"))
S = json.load(open(os.path.join(SCAN, "sample.json"), encoding="utf-8"))
NB = [b["name"] for b in I["bones"]]
SL = [s["name"] for s in I["slots"]]
FPS = 30.0
WG = {b["name"]: np.array([[b["a"], b["b"], b["x"]], [b["c"], b["d"], b["y"]], [0, 0, 1.0]]) for b in AG["bones"]}
L0 = S["idle_01"]["frames"][0]["l"]
ZERO5 = np.array([0, 0, 0, 1, 1.0])
USE = ["idle_01", "run_01", "skill_01_1", "skill_02_1", "skill_03", "skill_04_1", "hit_01", "die_01"]
BO_SLOT = {"shadow", "root"} | (set() if GOC else {"jiao_01", "jiao_02", "jiao_03", "jiao_04"})   # mào liền vào mặt nạ của mình
BO_SLOT |= set(DANG.get("an", []))                   # dạng non: râu lửa, hai búi bờm trên thân
BOM = [["toufa_07", "toufa_08", "toufa_09"], ["toufa_03", "toufa_04", "toufa_05", "toufa_06"], ["toufa_02", "toufa_010", "toufa_011"],
       ["toufa_01", "toufa_012", "toufa_013", "toufa_017"], ["toufa_014", "toufa_015", "toufa_016"], ["huzi", "huzi2"]]
BOM_X = [b for ch in BOM for b in ch]
CAO = float(DANG.get("cao", 760.0))
# VỆT CHÉM dọc lưỡi đao (người dùng 2026-11-13: "thêm trail dọc lưỡi đao, trail cam mờ mờ thôi, kiểu thể hiện nhát chém splash")
VET_K, VET_DT = 10, 1.0 / 120.0          # số cột quá khứ, khoảng cách thời gian giữa hai cột (vệt dài ~0,08 s)
VET_V0, VET_V1 = 4500.0, 9500.0          # tốc độ mũi đao (đơn vị / giây) bắt đầu hiện / hiện đủ (idle, walk không tới ngưỡng)
VET_A = 0.42                             # độ đậm lớn nhất (cam mờ)
VET_HANG = ((0.40, -0.058), (0.60, -0.110), (0.80, -0.148), (0.93, -0.130), (1.0, -0.062))   # điểm dọc LƯỠI SẮC (u từ chuôi, v ngang; theo chiều dài đao)
if DANG.get("vet_hang"):
    VET_HANG = tuple(tuple(x) for x in DANG["vet_hang"])            # đao dạng non bè hơn: lưỡi sắc nằm xa trục hơn


# ---------------------------------------------------------------- thứ tự vẽ của họ: slot đứng yên + slot di động
def _thu_tu():
    base = list(S["idle_01"]["frames"][0]["o"])
    pos0 = {s: i for i, s in enumerate(base)}
    orders = []
    for c in USE:
        for F in S[c]["frames"]:
            o = tuple(F["o"])
            if o not in orders:
                orders.append(o)
    static = set(base)
    while True:
        cnt = {}
        for o in orders:
            seq = [s for s in o if s in static]
            for i in range(len(seq)):
                for j in range(i + 1, len(seq)):
                    if pos0[seq[i]] > pos0[seq[j]]:
                        cnt[seq[i]] = cnt.get(seq[i], 0) + 1
                        cnt[seq[j]] = cnt.get(seq[j], 0) + 1
        if not cnt:
            break
        static.discard(max(cnt, key=lambda k: (cnt[k], -pos0[k])))
    stat = [s for s in base if s in static]
    return stat, [s for s in base if s not in static]


STAT, DONG = _thu_tu()
STAT_I = {s: i for i, s in enumerate(STAT)}


def neo(o, m):
    """chỗ chèn của slot di động m trong thứ tự vẽ o: số slot đứng yên được vẽ trước nó."""
    n = 0
    for s in o:
        if s == m:
            return n
        if s in STAT_I:
            n += 1
    return n


NEO0 = {m: neo(S["idle_01"]["frames"][0]["o"], m) for m in DONG}


def ten_ban(m, k):
    return SL[m] if k == NEO0[m] else f"{SL[m]}@{k}"


# ---------------------------------------------------------------- chuyển động của họ (mẫu khung)
def _cd():
    out = {}
    for clip in USE:
        v = S[clip]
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
        hinh = [[(F["n"][k], float(F["a"][k])) for k in range(len(SL))] for F in fr]
        cho = [{m: neo(F["o"], m) for m in DONG} for F in fr]
        out[clip] = (float(v["dur"]), res, hinh, cho)
    return out


CD = _cd()
BAN = {m: sorted({c[m] for clip in USE for c, h in zip(CD[clip][3], CD[clip][2]) if h[m][0] is not None} | {NEO0[m]}) for m in DONG}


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


def pha_gan(a, b, w):
    """như pha, nhưng góc của b quy về cùng vòng với a (góc đã nướng của clip họ cộng dồn nhiều vòng: pha thẳng thì tay quay tít)."""
    out = {}
    for k in set(a) | set(b):
        x, y = a.get(k, ZERO5), np.array(b.get(k, ZERO5), float)
        y[0] += 360.0 * round((x[0] - y[0]) / 360.0)
        out[k] = x * (1 - w) + y * w
    return out


TAY_XA = ("yao", "yao2", "shenti", "dabi_l", "xiaobi_l", "shou_l")      # chuỗi mang bàn tay xa (và đao bám theo nó)


def pha_tay(a, b, w):
    """pha_gan, thêm: nếu TỔNG góc quay của chuỗi tay xa (= góc đao quay trong thế giới) vượt nửa vòng thì cho bắp / cẳng tay quay chiều kia.
    Từng xương đi đường ngắn nhất nhưng cộng lại đao quay gần trọn vòng (288° trong 0,2 s lúc thu đao về): đổi chiều một xương thì đao gần
    như giữ hướng, cánh tay vòng qua phía trước đưa chuôi lên."""
    bb = {}
    for k in set(a) | set(b):
        y = np.array(b.get(k, ZERO5), float)
        y[0] += 360.0 * round((a.get(k, ZERO5)[0] - y[0]) / 360.0)
        bb[k] = y
    tong = sum(bb[k][0] - a.get(k, ZERO5)[0] for k in TAY_XA if k in bb)
    if abs(tong) > 180.0:
        dau = 1.0 if tong > 0 else -1.0
        k = max(("dabi_l", "xiaobi_l"), key=lambda q: dau * (bb.get(q, ZERO5)[0] - a.get(q, ZERO5)[0]))
        bb[k] = bb[k].copy()
        bb[k][0] -= dau * 360.0
    return {k: a.get(k, ZERO5) * (1 - w) + bb[k] * w for k in bb}


def cong(a, b, w=1.0, chi=None):
    """a + w · (b − dáng gốc): cộng thêm độ lệch của b (xoay, dời cộng; tỉ lệ nhân)."""
    out = dict(a)
    for k, v in b.items():
        if chi is not None and k not in chi:
            continue
        z = out.get(k, ZERO5)
        out[k] = np.array([z[0] + w * v[0], z[1] + w * v[1], z[2] + w * v[2], z[3] * (1 + w * (v[3] - 1)), z[4] * (1 + w * (v[4] - 1))])
    return out


WALK_NGA = float(DANG.get("walk_nga", 1.0))          # dạng non: phần độ gập ngực của run_01 giữ lại trong walk
DAO_PHONG = float(DANG.get("dao_phong", 1.0))        # dạng non: giữ lại chừng này độ PHÓNG phối cảnh của đao trong các nhát chém của họ (× 1,5)


def dat(P, d):
    for b, v in d.items():
        if DAO_PHONG != 1.0 and b == "wuqi_03":      # con nhỏ mà đao phóng 1,5 lần thì đao to gấp ba thân
            v = np.array([v[0], v[1], v[2], 1.0 + (v[3] - 1.0) * DAO_PHONG if v[3] > 1.0 else v[3],       # chỉ bớt độ PHÓNG; đoạn họ co đao
                          1.0 + (v[4] - 1.0) * DAO_PHONG if v[4] > 1.0 else v[4]])                      # (đao chĩa vào trong) giữ nguyên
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
    return em((t - a) / (b - a)) * (1 - em((t - c) / (d - c)))


def tq(t, bang):
    for (a_, x), (b_, y) in zip(bang, bang[1:]):
        if t <= b_:
            return x + (y - x) * (t - a_) / max(1e-9, b_ - a_)
    return bang[-1][1]


def tat_dan(t, t0, bien, tan, giam):
    """rung tắt dần sau t0."""
    if t < t0:
        return 0.0
    s = t - t0
    return bien * math.exp(-s / giam) * math.sin(2 * math.pi * tan * s)


def hien_theo_ho(sk, P, clip, t, lap=False):
    """độ đậm + hình của mọi slot theo khung của họ; slot di động bật đúng bản theo chỗ chèn (thứ tự vẽ) của họ ở khung đó."""
    i = khung_ho(clip, t, lap)
    hinh, cho = CD[clip][2][i], CD[clip][3][i]
    for k, sl in enumerate(SL):
        if sl in BO_SLOT or sl not in sk.si:
            continue
        n, a = hinh[k]
        if k in NEO0:
            for kk in BAN[k]:
                nm = ten_ban(k, kk)
                P.alpha[nm] = a if (n is not None and kk == cho[k]) else 0.0
                if n is not None and len(sk.atts[nm]) > 1:
                    P.att[nm] = n
        else:
            P.alpha[sl] = a if n is not None else 0.0
            if n is not None and len(sk.atts[sl]) > 1:
                P.att[sl] = n


# ---------------------------------------------------------------- dựng
def _gan_rieng(sk, Wi, V, d):
    """trọng số cho mảnh đổi dáng KHÔNG theo lưới của họ (dạng non: mảnh của mình khác hẳn chỗ, cỡ mảnh gốc).
    "cung": "<xương>"  cả mảnh bám cứng một xương.
    "chuoi": [x0, x1, ...]  dải mềm theo chuỗi xương (búi lửa): chiếu đỉnh lên đường gấp khúc nối gốc các đốt (đốt cuối kéo dài theo trục x
    của nó tới điểm xa nhất của mảnh); trước gốc x0 và nửa đầu đốt 0 bám x0; quanh mỗi khớp pha trơn hai đốt kề (vùng pha = 45 % mỗi bên)."""
    if "cung" in d:
        b = d["cung"]
        Wb = np.linalg.inv(Wi[b])
        out = []
        for p in V:
            q = Wb @ np.array([p[0], p[1], 1.0])
            out.append([(b, float(q[0]), float(q[1]), 1.0)])
        return out
    ch = d["chuoi"]
    O = [Wi[b][:2, 2] for b in ch]
    ax = Wi[ch[-1]][:2, 0] / max(1e-9, np.linalg.norm(Wi[ch[-1]][:2, 0]))
    O.append(O[-1] + ax * max(30.0, float(max((p - O[-1]) @ ax for p in V))))
    O = np.array(O)
    seg = np.linalg.norm(np.diff(O, axis=0), axis=1)
    cum = np.concatenate([[0.0], np.cumsum(seg)])
    inv = {b: np.linalg.inv(Wi[b]) for b in ch}
    rows = []
    for p in V:
        best = None
        for i in range(len(ch)):
            dd = O[i + 1] - O[i]
            t = float(np.clip((p - O[i]) @ dd / max(1e-9, dd @ dd), 0, 1))
            dist = float(np.linalg.norm(p - (O[i] + t * dd)))
            if best is None or dist < best[0]:
                best = (dist, cum[i] + t * seg[i])
        s_ = best[1]
        w = np.zeros(len(ch))
        for i in range(len(ch)):
            a_, b_ = cum[i], cum[i + 1]
            vao = 1.0 if i == 0 else em((s_ - (a_ - 0.45 * seg[i - 1])) / max(1e-6, 0.45 * (seg[i - 1] + seg[i])))
            ra = 1.0 if i == len(ch) - 1 else 1.0 - em((s_ - (b_ - 0.45 * seg[i])) / max(1e-6, 0.45 * (seg[i] + seg[i + 1])))
            w[i] = max(0.0, min(vao, ra))
        w[w < 0.02] = 0.0
        w /= w.sum()
        ph = np.array([p[0], p[1], 1.0])
        rows.append([(ch[i], float((inv[ch[i]] @ ph)[0]), float((inv[ch[i]] @ ph)[1]), float(w[i])) for i in range(len(ch)) if w[i] > 0])
    return rows


def dung():
    sk = Sk(TEN)
    sk.xuong("root")
    sk.xuong("move", "root")
    sk.xuong("far", "root", 0.9 * CAO + 140.0, 0.45 * CAO)
    for i, b in enumerate(I["bones"]):
        if b["name"] == "root":
            continue
        cha = NB[b["parent"]]
        z = L0[i]
        cha = "move" if cha == "root" else cha
        dx = DANG.get("xuong", {}).get(b["name"])
        if dx:                                      # dạng non: {"s": nhân tỉ lệ, "tg": [x, y] gốc xương ở thế giới, "huong": góc thế giới của trục x}
            s_ = float(dx.get("s", 1.0))
            if "lua" in dx:                          # gốc chuỗi xương của một búi lửa: {"lua": [gốc búi, mũi búi]} (thế giới). Dời gốc chuỗi tới gốc
                ch = next(c for c in BOM if c[0] == b["name"])        # búi, xoay + co cả chuỗi cho dây cung gốc → đốt cuối nằm dọc búi, dài 62 % búi
                Mc = np.eye(3)
                for bn in ch[1:]:
                    zc = L0[NB.index(bn)]
                    Mc = Mc @ mat(zc[0], zc[1], zc[2], zc[3], zc[4])
                W_cu = sk.W0[cha] @ mat(z[0], z[1], z[2], z[3], z[4])
                day_cu = W_cu[:2, :2] @ Mc[:2, 2]
                B_, T_ = np.array(dx["lua"][0], float), np.array(dx["lua"][1], float)
                day = 0.62 * (T_ - B_)
                xoay = math.degrees(math.atan2(day[1], day[0]) - math.atan2(day_cu[1], day_cu[0]))
                s_ = float(np.linalg.norm(day) / max(1e-6, np.linalg.norm(day_cu)))
                sk.xuong(b["name"], cha, float(B_[0]), float(B_[1]), goc=goc_mat(W_cu) + xoay, dai=b["len"], sx=z[3] * s_, sy=z[4] * s_,
                         the_gioi=True)
            elif "tg" in dx:
                W_cu = sk.W0[cha] @ np.array([[math.cos(math.radians(z[2])), -math.sin(math.radians(z[2])), z[0]],
                                              [math.sin(math.radians(z[2])), math.cos(math.radians(z[2])), z[1]], [0, 0, 1.0]])
                sk.xuong(b["name"], cha, dx["tg"][0], dx["tg"][1], goc=float(dx.get("huong", goc_mat(W_cu))), dai=b["len"],
                         sx=z[3] * s_, sy=z[4] * s_, the_gioi=True)
            else:
                sk.xuong(b["name"], cha, z[0], z[1], goc=z[2] + float(dx.get("xoay", 0.0)), dai=b["len"], sx=z[3] * s_, sy=z[4] * s_)
            continue
        sk.xuong(b["name"], cha, z[0], z[1], goc=z[2], dai=b["len"], sx=z[3], sy=z[4])
    Wi = sk.the_gioi()
    G._C.pop("att", None)
    _, imgs_ho, _ = G.nap("att_goc.json")
    hinh0 = CD["idle_01"][2][0]
    IM = {}

    def anh_cua(a):
        r = a["region"]
        if r not in IM:
            p = os.path.join(MANH, r + ".png")
            if NON and not os.path.exists(p):
                p = os.path.join(MANH2, r + ".png")
            if os.path.exists(p) and not GOC:
                g = Image.open(p).convert("RGBA")
                k = float(os.environ.get("QD_PX") or 0.72) / 2.0             # ảnh mảnh = ảnh vùng × 2 (1 px / đơn vị) → 0,72 px / đơn vị
                g = g.convert("RGBa").resize((max(2, round(g.width * k)), max(2, round(g.height * k))), Image.LANCZOS).convert("RGBA")
            elif GOC or os.environ.get("QD_THIEU") == "1":                   # QD_THIEU=1: mảnh chưa có thì tạm lấy da gốc (chỉ để thử)
                g = G.part_goc(a)
            else:
                raise SystemExit(f"thiếu mảnh {p}")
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

    def gan(slot_ten, a):
        """NGUYÊN lưới của họ với ảnh cùng khung ảnh vùng."""
        r = a["region"]
        im = anh_cua(a)
        wr, hr = imgs_ho[r].size
        uv_px, tris = G.luoi(a)
        xy = np.array(a["xy"], float).reshape(-1, 2)
        uv = uv_px / np.array([wr, hr], float)
        rows, V0 = hang(a, xy)
        tris = np.asarray(tris, int).reshape(-1, 3)
        sk.atts[slot_ten][a["att"]] = {"type": "mesh", "path": r, "uv": uv, "tris": tris, "hull": len(uv), "V": V0, "verts": rows,
                                       "width": im.width, "height": im.height}
        sk.luoi[(slot_ten, a["att"])] = Luoi(uv * np.array([im.width, im.height], float), tris, len(uv), len(uv), im.width, im.height,
                                             ten=slot_ten)

    pm = os.path.join(MANH, "dat_moi.json")
    MOI = json.load(open(pm, encoding="utf-8")) if (os.path.exists(pm) and not GOC) else {}
    if NON:                                          # mảnh đổi dáng chưa có bản non: tạm theo dạng 2 (để thử); slot ẩn thì khỏi cần
        MOI = {**json.load(open(os.path.join(MANH2, "dat_moi.json"), encoding="utf-8")), **MOI}
    DAY = {}

    def gan_goc(slot_ten, a):
        """mảnh ĐỔI DÁNG: ảnh của mình đặt theo dat_moi.json {slot: {"anh", "goc": [x, y thế giới của góc trên trái ảnh], "ti": đơn vị / px
        ảnh nguồn, "px": px atlas / đơn vị, "buoc": bước lưới}}, lưới dày của mình; mỗi đỉnh bám xương b với W_b = Σ β_k w_b(k) và điểm gắn
        riêng q_b = Σ β_k w_b(k) l_kb / W_b (β: toạ độ trọng tâm trong tam giác của họ chứa đỉnh; nằm ngoài lưới của họ: bám như điểm gần
        nhất trên lưới, cộng nguyên khoảng lệch)."""
        d = MOI[a["slot"]]
        key = d.get("anh", a["slot"])
        if key not in DAY:
            pk = os.path.join(MANH, key + ".png")
            g = Image.open(pk if os.path.exists(pk) or not NON else os.path.join(MANH2, key + ".png")).convert("RGBA")
            k_px = float(d.get("px", 0.55))
            if "M" in d:                                          # phép đồng dạng ảnh nguồn (px, y xuống) → thế giới rig
                Mm = np.array(d["M"], float)
            else:
                ti = float(d["ti"])
                Mm = np.array([[ti, 0.0, d["goc"][0]], [0.0, -ti, d["goc"][1]]])
            ti = float(np.sqrt(abs(np.linalg.det(Mm[:, :2]))))    # đơn vị / px ảnh nguồn
            im = anh.loang_mau(g.convert("RGBa").resize((max(2, round(g.width * ti * k_px)), max(2, round(g.height * ti * k_px))),
                                                         Image.LANCZOS).convert("RGBA"))
            sk.anh(key + "_moi", im)
            b_ = float(d.get("buoc", 26.0))
            L = luoi_vung(im, buoc_vien=b_ * k_px, buoc_trong=b_ * 1.5 * k_px, ten=key, in_tk=False)
            kx, ky = g.width / im.width, g.height / im.height
            V = np.array([Mm @ np.array([q[0] * kx, q[1] * ky, 1.0]) for q in np.asarray(L.pts, float)])
            if "cung" in d or "chuoi" in d:
                rows = _gan_rieng(sk, Wi, V, d)
                V0 = np.array([sum(w * (Wi[bn] @ np.array([x, y, 1.0]))[:2] for bn, x, y, w in row) for row in rows])
                DAY[key] = (im, L, rows, V0)
                print(f"  {key}: lưới của mình {L.n} đỉnh, " + (f"cứng trên {d['cung']}" if "cung" in d else "chuỗi " + " → ".join(d["chuoi"])))
        if key not in DAY:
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

            # trọng số từng đỉnh: trong lưới của họ = nội suy trọng tâm; ngoài lưới (lưỡi lửa thò ra, viền nới) = của điểm gần nhất rồi LÀM TRƠN
            # theo cạnh lưới mình (đỉnh kề nhau rơi vào tam giác khác nhau của họ thì lưỡi lửa bị xé). Điểm gắn = một điểm chung (LBS thường).
            ten_x = sorted({bn for row in rows_ho for bn, _, _, _ in row})
            ix = {bn: i for i, bn in enumerate(ten_x)}
            Wt = np.zeros((len(V), len(ten_x)))
            la_ngoai = np.zeros(len(V), bool)
            ngoai, xa = 0, 0.0
            for vi_, p in enumerate(V):
                v2 = p - A
                b1 = (v2[:, 0] * v1[:, 1] - v2[:, 1] * v1[:, 0]) / den
                b2 = (v0[:, 0] * v2[:, 1] - v0[:, 1] * v2[:, 0]) / den
                b0 = 1 - b1 - b2
                ok = np.flatnonzero((b0 >= -1e-4) & (b1 >= -1e-4) & (b2 >= -1e-4))
                if len(ok):
                    i = int(ok[0])
                    be = (float(b0[i]), float(b1[i]), float(b2[i]))
                else:
                    ngoai += 1
                    la_ngoai[vi_] = True
                    best = None
                    for (pa, pb, ia, ib) in ((A, B_, 0, 1), (B_, C, 1, 2), (C, A, 2, 0)):
                        dist, t = gan_canh(p, pa, pb)
                        j = int(np.argmin(dist))
                        if best is None or dist[j] < best[0]:
                            w3 = [0.0, 0.0, 0.0]
                            w3[ia], w3[ib] = 1 - float(t[j]), float(t[j])
                            best = (float(dist[j]), j, tuple(w3))
                    dmin, i, be = best
                    xa = max(xa, dmin)
                for vk, bw in zip(tr[i], be):
                    for (bn, lx, ly, w) in rows_ho[vk]:
                        Wt[vi_, ix[bn]] += bw * w
            if la_ngoai.any() and len(ten_x) > 1:
                ke = [set() for _ in V]
                for t3 in np.asarray(L.tris, int):
                    for q in range(3):
                        ke[t3[q]].update((int(t3[(q + 1) % 3]), int(t3[(q + 2) % 3])))
                for _ in range(40):
                    Wn = Wt.copy()
                    for vi_ in np.flatnonzero(la_ngoai):
                        if ke[vi_]:
                            Wn[vi_] = 0.5 * Wt[vi_] + 0.5 * Wt[list(ke[vi_])].mean(0)
                    Wt = Wn
            rows = []
            for vi_, p in enumerate(V):
                w = Wt[vi_].copy()
                w[w < 0.02] = 0.0
                keep = np.argsort(-w)[:4]
                tong = w[keep].sum()
                row = []
                for k in keep:
                    if w[k] <= 0:
                        continue
                    lp = np.linalg.solve(Wi[ten_x[k]], np.array([p[0], p[1], 1.0]))
                    row.append((ten_x[k], float(lp[0]), float(lp[1]), float(w[k] / tong)))
                rows.append(row)
            V0 = np.array([sum(w * (Wi[bn] @ np.array([x, y, 1.0]))[:2] for bn, x, y, w in row) for row in rows])
            DAY[key] = (im, L, rows, V0)
            print(f"  {key}: lưới của mình {L.n} đỉnh, {ngoai} đỉnh ngoài lưới gốc (xa nhất {xa:.0f}), lệch dáng gốc {np.abs(V0 - V).max():.2f}")
        im, L, rows, V0 = DAY[key]
        sk.atts[slot_ten][a["att"]] = {"type": "mesh", "path": key + "_moi", "uv": np.asarray(L.pts, float) / np.array([im.width, im.height], float),
                                       "tris": np.asarray(L.tris, int), "hull": L.nh, "V": V0, "verts": rows, "width": im.width, "height": im.height}
        sk.luoi[(slot_ten, a["att"])] = L

    by_slot = {}
    for a in AG["atts"]:
        if a["att"] == "lian_02":                 # bản lưới mặt thứ hai của họ: không clip nào dùng
            continue
        by_slot.setdefault(a["slot"], []).append(a)

    def them(slot_goc, ten, hien):
        ats = by_slot.get(slot_goc)
        if not ats:
            return
        mac = next((a for a in ats if a["cur"]), ats[0])
        sk.slot(ten, "move", mac["att"], an=not hien)
        for a in ats:
            (gan_goc if a["slot"] in MOI else gan)(ten, a)
        sk._slot(ten)["bone"] = sk.atts[ten][mac["att"]]["verts"][0][0][0]

    cho_chen = {}                                    # chỗ chèn -> [(thứ hạng trung bình, slot di động)]
    for m in DONG:
        for kk in BAN[m]:
            hang_ = [list(F["o"]).index(m) for c in USE for F in S[c]["frames"] if neo(F["o"], m) == kk]
            cho_chen.setdefault(kk, []).append((float(np.mean(hang_)) if hang_ else 0.0, m))
    for k in range(len(STAT) + 1):
        for _, m in sorted(cho_chen.get(k, [])):
            if SL[m] in BO_SLOT:
                continue
            them(SL[m], ten_ban(m, k), hien=(hinh0[m][0] is not None and k == NEO0[m]))
        if k < len(STAT):
            s_ = STAT[k]
            if SL[s_] in BO_SLOT:
                continue
            them(SL[s_], SL[s_], hien=hinh0[s_][0] is not None)

    # ---- xương cho VFX: mũi đao, giữa bản đao (con của xương vũ khí wuqi_03: trục x = chuôi → mũi), miệng (chỗ nhả của chiêu mana = mũi đao)
    Vd = np.array(next(a for a in AG["atts"] if a["slot"] == "wuqi_02")["xy"], float).reshape(-1, 2)
    mui = np.linalg.solve(WG["wuqi_03"], np.array([*((Vd[0] + Vd[3]) / 2), 1.0]))[:2]
    sk.xuong("mui_dao", "wuqi_03", float(mui[0]) * 0.97, float(mui[1]))
    sk.xuong("than_dao", "wuqi_03", float(mui[0]) * 0.62, float(mui[1]))
    sk.xuong("mieng", "move", 430.0, 40.0)                       # chỗ đao bổ xuống đất trước mặt (cast): lửa trào từ đây
    chuoi_g, mui_g = (Vd[1] + Vd[2]) / 2, (Vd[0] + Vd[3]) / 2
    Ld = float(np.linalg.norm(mui_g - chuoi_g))
    ax_g = (mui_g - chuoi_g) / Ld
    song_g = np.array([-ax_g[1], ax_g[0]])
    hang_loc = [np.linalg.solve(WG["wuqi_03"], np.array([*(chuoi_g + ax_g * (u * Ld) + song_g * (v * Ld)), 1.0])) for u, v in VET_HANG]
    Ww = Wi["wuqi_03"]
    x0, y0, r0 = float(Ww[0, 2]), float(Ww[1, 2]), goc_mat(Ww)
    sx0, sy0 = float(np.hypot(Ww[0, 0], Ww[1, 0])), float(np.hypot(Ww[0, 1], Ww[1, 1]))
    for k in range(1, VET_K + 1):
        sk.xuong(f"vet_{k}", "root", x0, y0, goc=r0, sx=sx0, sy=sy0)
    if not GOC:
        nr, nc = len(VET_HANG), VET_K + 1
        tw, th = 96, 64                                              # ảnh vệt: ngang = thời gian (trái: sát lưỡi đao → phải: đuôi), dọc = dọc lưỡi (trên: gần chắn tay → dưới: mũi)
        uu, vv = np.meshgrid(np.linspace(0, 1, tw), np.linspace(0, 1, th))
        al = (1.0 - uu) ** 1.25 * np.clip(vv / 0.22, 0, 1) ** 0.8 * np.clip((1.0 - vv) / 0.04, 0, 1)
        rgb = np.zeros((th, tw, 3), np.float32)
        rgb[...] = (247, 144, 42)
        sang = np.exp(-((vv - 0.86) / 0.07) ** 2) * (1.0 - uu) ** 0.6       # một vạch sáng hơn theo cung mũi đao
        rgb = rgb * (1 - sang[..., None]) + np.array([255, 208, 96], np.float32) * sang[..., None]
        al = np.clip(al * (1.0 + 0.5 * sang), 0, 1)
        sk.anh("vet", Image.fromarray(np.dstack([rgb, al * 255]).astype(np.uint8), "RGBA"))
        pts, V, W_ = [], [], []
        for c in range(nc):
            for r_ in range(nr):
                pts.append([1.0 + (tw - 2.0) * c / (nc - 1), 1.0 + (th - 2.0) * r_ / (nr - 1)])
                V.append((Ww @ hang_loc[r_])[:2])
                W_.append({("wuqi_03" if c == 0 else f"vet_{c}"): 1.0})
        tris = []
        for c in range(nc - 1):
            for r_ in range(nr - 1):
                a_, b_, c_, d_ = c * nr + r_, (c + 1) * nr + r_, (c + 1) * nr + r_ + 1, c * nr + r_ + 1
                tris += [[a_, b_, c_], [a_, c_, d_]]
        sk.slot("vet", "root", "vet", an=True)
        sk.luoi_gan("vet", "vet", Luoi(np.array(pts), np.array(tris), len(pts), len(pts), tw, th, ten="vet"), W_, the_gioi=np.array(V), ten="vet")
    for e, m in (("trung", "khung đòn trúng"), ("chem", "một nhát chém (vệt chém theo mui_dao / than_dao)"), ("nen", "đao bổ cắm xuống đất"),
                 ("tu", "gồng tụ lửa, bờm bùng"), ("lao", "bắt đầu lao tới"), ("nhay", "bật nhảy lên cao"), ("gam", "gầm"),
                 ("xoc", "xốc đao"), ("tat", "lửa bờm tắt"), ("nga", "đổ xuống đất"), ("buoc", "chân giậm đất"),
                 ("cham_dat", "clip win: đao bổ / đặt xuống chạm đất (bụi, rung)")):
        sk.su_kien(e, m)
    tk = sk.tom_tat()
    off = np.linalg.inv(Wi["shou_l"]) @ Wi["wuqi_02"]
    print(f"{tk['xuong']} xương, {tk['slot']} slot, {tk['dinh']} đỉnh; chiều cao game {CAO:.0f}; slot di động: "
          + ", ".join(f"{SL[m]} {BAN[m]}" for m in DONG))
    return sk, dict(cao=CAO, off=off, vet=dict(mui=np.array([hang_loc[-1][0], hang_loc[-1][1], 1.0]), goc=(x0, y0, r0, sx0, sy0)))


# ---------------------------------------------------------------- tiện ích dáng
def dao_theo_tay(sk, info, P):
    """vũ khí bám CỨNG bàn tay xa (ràng buộc `wuq` của họ, mix 1): sau khi sửa thân / pha dáng thì tính lại biến đổi riêng của wuqi_02."""
    W = sk.the_gioi(P)
    Lm = np.linalg.inv(W["bone"]) @ (W["shou_l"] @ info["off"])
    b = sk.bones[sk.bi["wuqi_02"]]
    cu = P.t.get("wuqi_02", [0, 0, 0, 1, 1])[2]
    d = goc_mat(Lm) - b["rot"]
    d += 360.0 * round((cu - d) / 360.0)
    P.t["wuqi_02"] = [float(Lm[0, 2] - b["x"]), float(Lm[1, 2] - b["y"]), float(d), 1.0, 1.0]


def lua_bung(P, k, rung=0.0, t=0.0):
    """bờm lửa to lên k lần (đốt gốc mỗi búi), rung nhanh."""
    for i, ch in enumerate(BOM):
        s = 1.0 + (k - 1.0) * (0.6 if ch[0] == "huzi" else 1.0)
        P.scale(ch[0], s, s)
        if rung:
            for j, b in enumerate(ch):
                P.rot(b, rung * math.sin(2 * math.pi * 11.0 * t + 1.7 * i + 0.9 * j))


def mo_dan(sk, P, a):
    if a < 1.0:
        for sl in sk.slots:
            P.alpha[sl["name"]] = a * P.alpha.get(sl["name"], sl["alpha"])


class VetDao:
    """hậu kỳ: VỆT CHÉM. Cột k của dải lưới bám xương vet_k = biến đổi thế giới của xương vũ khí ở k · VET_DT giây TRƯỚC (tính lại dáng bằng
    hàm của clip, kể cả phần lao của xương move: vệt nằm lại chỗ đao vừa đi qua). Đao đứng yên thì các cột trùng nhau (dải không có diện tích).
    Độ đậm theo tốc độ mũi đao lớn nhất trong cửa sổ vệt: chỉ hiện ở nhát chém nhanh, tự tan khi các cột dồn về lưỡi đao đã dừng."""

    def __init__(self, clip, info, khoang=None):
        self.clip, self.v, self.khoang = clip, info["vet"], khoang      # khoang (t0, t1): chỉ hiện vệt trong đoạn này (nhát chém), ngoài ra tắt
        self.trung = clip.gio_trung()                                   # game GIỮ dáng ở khung trúng (~0,3 s + khựng): vệt phải tắt hẳn ở đúng khung đó

    def chay(self, sk, frames, ts, loop, fps):
        from quai.khung import Pose as _P
        if "vet" not in sk.si:
            return
        c, dur = self.clip, self.clip.dur
        nho = {}

        def W(t):
            t = (t % dur) if loop else min(max(t, 0.0), dur)
            k = int(round(t * 240))
            if k not in nho:
                P = _P()
                c.fn(k / 240.0, P)
                nho[k] = sk.the_gioi(P)["wuqi_03"]
            return nho[k]

        x0, y0, r0, sx0, sy0 = self.v["goc"]
        mui = self.v["mui"]
        am = []
        for t in ts:
            tips = [(W(t - k * VET_DT) @ mui)[:2] for k in range(VET_K + 2)]
            vmax = max(float(np.hypot(*(tips[k] - tips[k + 1]))) / VET_DT for k in range(VET_K + 1))
            a_ = VET_A * em((vmax - VET_V0) / (VET_V1 - VET_V0))
            if self.khoang:
                a_ *= bump(t, self.khoang[0] - 0.05, self.khoang[0], self.khoang[1], self.khoang[1] + 0.08)
            if self.trung is not None:
                a_ *= 1.0 - bump(t, self.trung - 0.05, self.trung - 0.001, self.trung + 0.22, self.trung + 0.30)
            am.append(a_)
        n = len(frames)
        for i, (t, P) in enumerate(zip(ts, frames)):
            gan_ = max(am[max(0, i - 1):min(n, i + 2)])               # đặt xương sớm / muộn một khung quanh lúc vệt hiện (khỏi vệt bay từ dáng gốc tới)
            P.alpha["vet"] = am[i]
            if gan_ <= 0.0:
                continue
            for k in range(1, VET_K + 1):
                M = W(t - k * VET_DT)
                P.t[f"vet_{k}"] = [float(M[0, 2] - x0), float(M[1, 2] - y0), goc_mat(M) - r0,
                                   float(np.hypot(M[0, 0], M[1, 0]) / sx0), float(np.hypot(M[0, 1], M[1, 1]) / sy0)]


class GoVong:
    """hậu kỳ: góc đã nướng của clip họ cộng dồn nhiều vòng (tay quay tròn trong liên hoàn chém); chỗ mình nối sang dáng khác thì lệch đúng
    bội 360° trong MỘT khung (runtime sẽ quay tít một vòng) → dời cả phần sau về cùng vòng."""

    def chay(self, sk, frames, ts, loop, fps):
        lech = {}
        for p, q in zip(frames, frames[1:]):
            for b in set(q.t) | set(lech):
                v = q._g(b)
                v[2] += lech.get(b, 0.0)
                d = v[2] - p.t.get(b, [0, 0, 0, 1, 1])[2]
                if abs(d) > 180.0:
                    k = -360.0 * round(d / 360.0)
                    v[2] += k
                    lech[b] = lech.get(b, 0.0) + k


# ---------------------------------------------------------------- clip
def lam_clip(sk, info):
    out = []
    cao = info["cao"]
    i_yao, i_b2 = NB.index("yao"), NB.index("bone2")

    def ho(P, clip, u, lap=False, d=None):
        dat(P, d if d is not None else mau(clip, u, lap))
        hien_theo_ho(sk, P, clip, u, lap)

    def nang_ho(clip, u):
        """độ nhấc thân (hông) của họ so với dáng đứng ở giây u, và độ trôi ngang của bone2."""
        fr = S[clip]["frames"]
        x = min(max(u, 0.0), CD[clip][0]) * FPS
        i0 = min(int(x), len(fr) - 1)
        i1 = min(i0 + 1, len(fr) - 1)
        w = x - i0
        y = fr[i0]["b"][i_yao][1] * (1 - w) + fr[i1]["b"][i_yao][1] * w
        bx = fr[i0]["b"][i_b2][0] * (1 - w) + fr[i1]["b"][i_b2][0] * w
        return y - S["idle_01"]["frames"][0]["b"][i_yao][1], bx

    # ---- AURA: lửa bờm + râu uốn lượn liên tục (sóng chạy gốc → ngọn, lệch pha giữa các búi, phập phồng nhẹ)
    D_AU = 4.0

    def aura(t, P):
        om = 2 * math.pi / 1.0
        for i, ch in enumerate(BOM):
            ph = i * 1.37
            rau = ch[0] == "huzi"
            for j, b in enumerate(ch):
                a = (1.6 + 1.5 * j) * math.sin(om * t + ph - 0.9 * j) + (0.7 + 0.5 * j) * math.sin(2 * om * t + 1.3 * ph - 0.7 * j)
                P.rot(b, a * (0.7 if rau else 1.0))
            s = 1.0 + 0.035 * math.sin(2 * om * t + 0.7 * ph) + 0.02 * math.sin(3 * om * t + ph)
            P.scale(ch[-1], s, 1.0 + (s - 1.0) * 0.4)
    out.append(Clip("aura", D_AU, aura, loop=True))

    # ---- IDLE (khác con gốc): thở chậm nặng: nhịp idle_01 kéo giãn 1,5 lần, biên độ × 1,25; mỗi vòng một lần XỐC ĐAO trên vai (mũi đao nhấc
    # khỏi đất rồi thả xuống), bấu vuốt tay gần, đầu gườm; lửa bờm bùng theo cú xốc
    D_ID = 4.0
    X0, X1, X2, X3 = 1.95, 2.30, 2.62, 2.80
    xoc_dang = mau("skill_02_1", 0.15)
    NGON = ["shouzhi_02", "shouzhi_03", "shouzhi_04", "shouzhi_05", "shouzhi_06", "shouzhi_07", "shouzhi_08", "shouzhi_09", "shouzhi_010"]

    def idle(t, P):
        d = pha({}, mau("idle_01", t * (2 * CD["idle_01"][0] / D_ID), True), 1.25)
        w = 0.62 * (em((t - X0) / (X1 - X0)) - em((t - X2) / (X3 - X2))) if t < X3 else 0.0
        w += tat_dan(t, X3, -0.10, 3.2, 0.16)                    # thả đao: nảy tắt dần
        d = pha(d, xoc_dang, w)
        dat(P, d)
        hien_theo_ho(sk, P, "idle_01", 0.0)
        g = bump(t, 0.45, 0.75, 1.25, 1.6)                        # bấu vuốt
        for i, b in enumerate(NGON):
            P.rot(b, -13.0 * g * (0.6 + 0.4 * math.sin(2 * math.pi * (t - 0.45) / 0.5 - 0.5 * (i // 2))))
        P.rot("lian_01", 5.0 * bump(t, 2.9, 3.2, 3.5, 3.85) - 3.0 * w)
        lua_bung(P, 1.0 + 0.16 * bump(t, X0 + 0.1, X1, X2, X3 + 0.3))
        dao_theo_tay(sk, info, P)
    out.append(Clip("idle", D_ID, idle, loop=True, ev=[(X0, "xoc", "")]))

    # ---- WALK (khác con gốc): XỐC ĐAO LÊN VAI mà bước nặng. Chân, hông, thân: run_01 của họ; tay xa nâng cao cho bản đao rời đất, nằm
    # gần ngang sau đầu (họ kéo đao thấp sau lưng), đao nảy theo từng bước giậm; tay gần đánh mạnh, ngực ưỡn hơn; đao tính lại theo bàn tay xa
    D_W = CD["run_01"][0]
    BUOC = (0.02, 0.76)                                           # hai lần bàn chân giậm đất trong một vòng run_01

    def walk(t, P):
        dat(P, mau("run_01", t, True))
        hien_theo_ho(sk, P, "run_01", t, True)
        if NON:                                     # run_01 gập ngực chúi tới 30°: đầu quả cầu to của con non tụt sát đất, tay gần + giáp vai vắt ngang che
            v = P._g("shenti")                      # hết mặt nửa vòng bước → chỉ giữ một phần độ gập của ngực, các xương con của ngực giữ nguyên
            bu = v[2] * (1.0 - WALK_NGA)            # hướng thế giới (tay xa vẫn vác đao như cũ)
            v[2] -= bu
            for b_ in ("lian_01", "dabi_r", "dabi_l", "toufa_02", "toufa_01", "s"):
                P.rot(b_, bu)
            cui = sum(P.t.get(b_, [0, 0, 0, 1, 1])[2] for b_ in ("yao", "yao2", "shenti", "lian_01"))
            P.rot("lian_01", -0.7 * cui)            # đầu của họ chúi theo bước tới 27°: mặt quả cầu úp xuống nấp sau tay → giữ 30 %
            P.rot("dabi_r", -14.0)                  # tay gần buông thấp hơn, đi dưới cằm
        ph = 2 * math.pi * t / D_W
        nay = sum(math.exp(-((t - b0) % D_W) / 0.10) for b0 in BUOC)          # nảy sau mỗi bước giậm
        P.rot("dabi_l", 27.0 + 4.0 * math.sin(2 * ph + 0.4) - 3.5 * nay)       # xốc đao lên vai, nảy theo bước
        P.rot("xiaobi_l", 6.0)
        P.rot("shenti", -4.0 + 1.6 * math.sin(2 * ph + 1.2))
        P.rot("lian_01", 3.0 - 2.0 * nay)
        P.rot("dabi_r", 9.0 * math.sin(ph + 0.6))                 # tay gần đánh theo bước
        P.rot("xiaobi_r", 7.0 * math.sin(ph + 0.1))
        P.move("move", 0.0, -5.0 * nay)
        lua_bung(P, 1.0 + 0.05 * nay)
        dao_theo_tay(sk, info, P)
    out.append(Clip("walk", D_W, walk, loop=True, ev=[(b0, "buoc", "") for b0 in BUOC]))

    def hit(t, P):
        ho(P, "hit_01", t)
    out.append(Clip("hit", CD["hit_01"][0], hit))

    # ---- ATTACK: chém NẶNG NỀ, impact lớn. Bản đầu dựng trên skill_02 (xốc đao lên vai rồi bổ): bản đao nằm khuất sau thân suốt cú bổ, không
    # thấy "vung". Đổi sang nhát bổ CỐI XAY của skill_04 (u 0,58 → 1,0): giơ đao dựng đứng lên cao → quay một vòng nặng nề ra sau lưng → bổ qua
    # đầu xuống trước mặt (bản đao lộ trọn, quét từ sau ra trước) → đao ghì sát đất, khựng → lôi về. Vào / ra dáng bằng pha từ / về idle.
    UA0, UA1, UA2, UA3, UA4 = 0.585, 0.67, 25 / 30, 26 / 30, 1.0      # cú bổ của họ là MỘT khung nhảy bậc (25 → 26): giãn đúng đoạn đó ra 0,08 s
    TA0, TA1, TA2, A_TR, TA4, TA5, D_AT = 0.34, 0.52, 0.84, 0.92, 1.22, 1.50, 1.90
    UV0 = 0.90                                                    # thu về: pha sang dáng đao ghì trước mặt của skill_02 rồi chạy đoạn thu về của nó
    X_AT = 0.50 * cao

    def attack(t, P):
        clip, lap_u = "skill_04_1", None
        if t < TA0:
            u, w = UA0, em(t / TA0)
            d = pha_gan({}, mau("skill_04_1", UA0), w)
        elif t < TA4:
            u, w = tq(t, [(TA0, UA0), (TA1, UA1), (TA2, UA2), (A_TR, UA3), (TA4, UA4)]), 1.0
            d = mau("skill_04_1", u)
        elif t < TA5:
            w2 = em((t - TA4) / (TA5 - TA4))
            u, w = UA4, 1.0
            d = pha_tay(mau("skill_04_1", UA4), mau("skill_02_1", UV0), w2)
            if w2 > 0.5:
                clip, u = "skill_02_1", UV0
        else:
            clip, w = "skill_02_1", 1.0
            u = tq(t, [(TA5, UV0), (D_AT, CD["skill_02_1"][0])])
            d = mau("skill_02_1", u)
        # GIỮ độ trôi bone2 của họ (194–237 đơn vị): ở dáng này thân ngả về sau đúng chừng đó so với chân, xoá đi thì cả thân lùi khỏi bệ (lộ ra
        # khi chạy trong trận)
        dat(P, d)
        hien_theo_ho(sk, P, clip if w > 0.5 else "idle_01", u if w > 0.5 else 0.0)
        dao_theo_tay(sk, info, P)
        gong = bump(t, TA0 - 0.06, TA0 + 0.08, TA2 - 0.04, TA2 + 0.04)
        x = X_AT * (0.25 * u_(t, TA0, TA2) + 0.75 * u_(t, TA2 - 0.06, A_TR)) * (1.0 - u_(t, TA5, D_AT - 0.06))
        P.move("move", x + 2.2 * gong * math.sin(2 * math.pi * 13 * t) + tat_dan(t, A_TR, 11.0, 15.0, 0.11), tat_dan(t, A_TR, -9.0, 13.0, 0.10))
        nen = math.exp(-max(0.0, t - A_TR) / 0.08) if t >= A_TR else 0.0
        P.scale("move", 1.0 + 0.06 * nen, 1.0 - 0.08 * nen)
        lua_bung(P, 1.0 + 0.16 * gong + 0.26 * nen, rung=2.2 * gong, t=t)
    out.append(Clip("attack", D_AT, attack, ev=[(TA0, "xoc", ""), (TA2, "chem", ""), (A_TR, "nen", ""), (A_TR, "trung", "")], trung=A_TR))

    # ---- CAST (giống skill_01, đổi nhẹ): xốc đao, nắm hai tay, giơ quá đầu → GỒNG tụ lửa 0,4 s (run, bờm bùng) → bổ cắm xuống đất → giữ
    # (lửa trào theo đất: VFX) → rút đao về
    TCa = [(0.0, 0.0), (0.50, 0.62), (0.64, 0.79), (1.04, 0.81), (1.14, 0.93), (1.60, 1.26), (2.15, CD["skill_01_1"][0])]
    C_TU, C_TR, D_CA = 0.60, 1.14, 2.15

    def cast(t, P):
        u = tq(t, TCa)
        ho(P, "skill_01_1", u)
        if NON:                                     # lúc giơ đao gồng họ ngửa cả người + đầu ra sau: mặt quả cầu to của con non ngửa lên nấp sau
            cui = sum(P.t.get(b_, [0, 0, 0, 1, 1])[2] for b_ in ("yao", "yao2", "shenti", "lian_01"))      # cánh tay gần → đầu giữ 35 % độ ngửa
            P.rot("lian_01", -0.65 * cui)
            ha = bump(t, 0.22, 0.44, 1.03, 1.12)      # và tay gần KHÔNG đưa lên đỡ đao lúc gồng (vắt ngang che hết mặt): giơ đao một tay, tay gần
            for b_ in ("dabi_r", "xiaobi_r", "shou_r"):   # nắm lại bên dưới; tới cú bổ thì theo họ (bàn tay đè lên sống đao)
                v = P._g(b_)
                v[2] *= 1.0 - 0.85 * ha
            P.rot("dabi_r", -18.0 * ha)
        tu = bump(t, C_TU, 0.76, 1.00, 1.08)
        nen = math.exp(-max(0.0, t - C_TR) / 0.08) if t >= C_TR else 0.0
        P.move("move", 2.6 * tu * math.sin(2 * math.pi * 14 * t) + tat_dan(t, C_TR, 10.0, 14.0, 0.12), tat_dan(t, C_TR, -9.0, 12.0, 0.10))
        P.scale("move", 1.0 + 0.06 * nen - 0.012 * tu, 1.0 - 0.08 * nen + 0.02 * tu)
        lua_bung(P, 1.0 + 0.30 * tu * (0.5 + 0.5 * u_(t, C_TU, 1.0)) + 0.25 * nen, rung=3.0 * tu, t=t)
    out.append(Clip("cast", D_CA, cast, ev=[(C_TU, "tu", ""), (1.04, "chem", ""), (C_TR, "nen", ""), (C_TR, "trung", "")], trung=C_TR))

    # ---- SKILL (giống skill_04_1): thu người → LAO TỚI → liên hoàn chém của họ → đâm → bật nhảy cao → bổ xuống (đòn kết) → lùi về
    U_NEN = 1.87
    U_VE0 = 2.12
    D_SK = U_VE0 + 0.55
    X_SK = 0.62 * cao
    CHEM = (0.30, 0.42, 0.60, 0.74, 0.86, 0.98, 1.24)
    NEN_CAO = 0.50                                                # giữ lại chừng này độ cao cú nhảy của họ (họ nhảy vọt khỏi khung)

    def u_sk(t):
        return t if t < U_VE0 else U_VE0 + (t - U_VE0) * (CD["skill_04_1"][0] - U_VE0) / (D_SK - U_VE0)

    def skill(t, P):
        u = u_sk(t)
        ho(P, "skill_04_1", u)
        nang, bx = nang_ho("skill_04_1", u)
        x = X_SK * u_(t, 0.10, 0.28) * (1.0 - u_(t, U_VE0 + 0.05, D_SK - 0.08))
        nen = math.exp(-max(0.0, t - U_NEN) / 0.09) if t >= U_NEN else 0.0
        P.move("move", x + tat_dan(t, U_NEN, 13.0, 13.0, 0.13), tat_dan(t, U_NEN, -11.0, 11.0, 0.11))
        P.scale("move", 1.0 + 0.07 * nen, 1.0 - 0.09 * nen)
        P.move("bone", -0.6 * bx, -(1.0 - NEN_CAO) * max(0.0, nang - 120.0))
        lua_bung(P, 1.0 + 0.16 * bump(t, 0.0, 0.12, 1.3, 1.5) + 0.30 * nen)
    out.append(Clip("skill", D_SK, skill, ev=[(0.10, "lao", "")] + [(c, "chem", "") for c in CHEM] + [(1.38, "nhay", ""), (U_NEN, "nen", ""),
                                                                                                  (U_NEN, "trung", "")], trung=U_NEN))

    # ---- APPEAR (tự làm): từ trên trời BỔ ĐAO xuống đất (đoạn rơi + cắm đao của skill_04), đứng dậy, dang tay GẦM (dáng skill_03), về thế
    U_A0 = 1.755
    T_NEN = 0.27                                                  # rơi 0,27 s (họ rơi 0,115 s: nhanh quá, chưa kịp thấy), nhanh dần
    T_DAY0, T_DAY1 = 0.62, 1.04                                   # rút đao đứng dậy (u 2,12 → 2,43)
    T_G0, T_G1, T_G2, D_AP = 1.24, 1.74, 1.84, 2.32               # dang tay gầm; về thế (skill_03 u 2,02 → 2,47)
    gam_dang = mau("skill_03", 1.0)

    def appear(t, P):
        if t < T_DAY1:
            if t < T_NEN:
                u = U_A0 + (U_NEN - U_A0) * (t / T_NEN) ** 1.7
            else:
                u = tq(t, [(T_NEN, U_NEN), (T_NEN + 0.05, U_NEN + 0.05), (T_DAY0, U_VE0), (T_DAY1, CD["skill_04_1"][0])])
            ho(P, "skill_04_1", u)
            nang, _ = nang_ho("skill_04_1", u)
            P.move("bone", 0.0, -0.42 * max(0.0, nang - 120.0))
        elif t < T_G2:
            w = u_(t, T_DAY1, T_G0)
            d = pha({}, gam_dang, w)
            dat(P, d)
            hien_theo_ho(sk, P, "skill_03" if w > 0.5 else "idle_01", 1.0 if w > 0.5 else 0.0)
            dao_theo_tay(sk, info, P)
        else:
            ho(P, "skill_03", tq(t, [(T_G2, 2.02), (D_AP, CD["skill_03"][0])]))
        nen = math.exp(-max(0.0, t - T_NEN) / 0.09) if t >= T_NEN else 0.0
        gam = bump(t, T_G0 - 0.05, T_G0 + 0.08, T_G1, T_G2)
        P.move("move", tat_dan(t, T_NEN, 14.0, 13.0, 0.13) + 2.4 * gam * math.sin(2 * math.pi * 15 * t), tat_dan(t, T_NEN, -12.0, 11.0, 0.11))
        P.scale("move", 1.0 + 0.07 * nen, 1.0 - 0.09 * nen)
        lua_bung(P, 1.0 + 0.3 * nen + 0.32 * gam, rung=3.0 * gam, t=t)
        P.rot("lian_01", 7.0 * gam)
        mo_dan(sk, P, min(1.0, t / 0.08))
    out.append(Clip("appear", D_AP, appear, ev=[(T_NEN, "nen", ""), (T_G0, "gam", "")]))

    # ---- DIE (tự làm): die_01 của họ (bật ngửa, đao cắm đất, đổ sấp) + lửa bờm lụi dần, tắt; mờ dần
    T_BAT = 0.10                                                  # khung đầu của họ bật ngửa tức thì (300 đơn vị trong một khung): giãn ra 0,10 s
    D_DIE = CD["die_01"][0] + 0.75 + (T_BAT - 1 / FPS)

    def die(t, P):
        u = (1 / FPS) * em(t / T_BAT) ** 0.8 if t < T_BAT else t - (T_BAT - 1 / FPS)
        ho(P, "die_01", min(u, CD["die_01"][0]))
        lui = em((t - 0.50) / 0.75)
        lua_bung(P, 1.0 - 0.72 * lui)
        for ch in BOM:
            P.scale(ch[-1], 1.0 - 0.5 * lui, 1.0 - 0.5 * lui)
        mo_dan(sk, P, 1.0 - em((t - (D_DIE - 0.35)) / 0.35))
    out.append(Clip("die", D_DIE, die, ev=[(0.69, "nga", ""), (1.20, "tat", "")]))
    out += thang_thua(sk, info, idle)
    for c in out:
        kh = {"attack": (0.60, 1.15), "cast": (0.95, 1.45), "skill": None, "appear": (0.0, 0.50)}      # vệt chỉ ở nhát chém, không ở lúc xốc / thu đao
        c.mem = list(c.mem) + ([VetDao(c, info, kh[c.ten])] if c.ten in kh else []) + [GoVong()]
    return out


# ---------------------------------------------------------------- THẮNG / THUA (2026-12-04, thang_thua/DAC_TA.md)
def thang_thua(sk, info, idle):
    """hai clip lặp cho hộp kết quả trận + sân lúc kết trận (game trộn 0,4 s từ dáng đang đứng rồi phát lặp).
    win: khung đầu = khung cuối = khung 0 idle; lose: cả vòng ở dáng ủ rũ (khung đầu = khung cuối). Khoá theo khung thiết kế 30/giây.
    ĐAO = MỘT mảnh cứng (lưới bám mỗi wuqi_03) gắn CỨNG bàn tay xa đúng như idle (dao_theo_tay; không phóng, không xoay trong tay như
    clip của họ): tay xa giải hai khúc (dabi_l → xiaobi_l → shou_l) cho CHỖ NẮM (gốc wuqi_02) tới đích + đao đúng góc thế giới, nên
    tay luôn thật sự cầm cán. Khuỷu tay xa đổi phía chỉ ở khung tay duỗi thẳng (không giật). Bàn chân (con của bone2) đứng yên, đùi +
    ống giải IK. Hai dạng cùng bộ xương: chung khoá, dạng 1 (nhỏ, lanh) nhanh hơn chút."""
    from quai.khung import Pose as KP
    cv, ease = hoat.cv, hoat.ease
    F = FPS
    P0 = KP()
    idle(0.0, P0)
    W0 = sk.the_gioi(P0)
    TH0 = goc_mat(W0["wuqi_02"])                     # góc thế giới của đao lúc đứng (≈ −60°: mũi chúc xuống đất trước mặt)
    A_OFF = goc_mat(info["off"])                     # đao lệch bàn tay xa (độ)
    OFF_T = info["off"][:2, 2]                       # chỗ nắm (gốc wuqi_02) theo bàn tay xa
    G0 = W0["wuqi_02"][:2, 2].copy()

    def dai(a, b, W=W0):
        return float(np.hypot(*(W[b][:2, 2] - W[a][:2, 2])))
    R_GAN = dai("dabi_r", "xiaobi_r") + dai("xiaobi_r", "shou_r")
    NAM_GAN = np.linalg.solve(W0["wuqi_02"], np.array([*W0["shou_r"][:2, 2], 1.0]))[:2]   # tay gần bấu trên bản đao lúc đứng
    GOC_GAN = goc_mat(W0["shou_r"]) - TH0
    BE_GAN = goc_mat(W0["shou_r"]) - goc_mat(W0["xiaobi_r"])                             # độ gập cổ tay gần lúc đứng
    CHAN = (("datui_r", "xiaotui_r", "xiaotui_r2"), ("datui_l", "xiaotui_l", "xiaotui_l2"))
    NGON_CHAN = {ca: tuple(np.linalg.solve(W0[ca], W0[ban][:, 2])[:2]) for _, ca, ban in CHAN}
    NGON = ["shouzhi_02", "shouzhi_03", "shouzhi_04", "shouzhi_05", "shouzhi_06", "shouzhi_07", "shouzhi_08", "shouzhi_09", "shouzhi_010"]
    a_dao = next(iter(sk.atts["wuqi_02"].values()))
    V_DAO = np.array([[x, y] for row in a_dao["verts"] for b_, x, y, w in row if w > 0.5])     # lưới đao (toạ độ riêng wuqi_03)

    def sgn(W, b):
        p = sk.bones[sk.bi[b]]["parent"]
        return 1.0 if p is None or np.linalg.det(W[p][:2, :2]) > 0 else -1.0

    def wrap(a):
        return (a + 180.0) % 360.0 - 180.0

    def huong(a):
        return np.array([math.cos(math.radians(a)), math.sin(math.radians(a))])

    def ik_tay(P, b1, b2, b3, H, uon, goc3=None):
        """xoay b1 (vai), b2 (khuỷu) cho gốc b3 tới H (thế giới); khuỷu về phía uon (+1: bên ngược kim của đường vai → đích);
        goc3: góc thế giới của b3 (None: giữ nguyên)."""
        W = sk.the_gioi(P)
        S, E, Hc = (W[b][:2, 2] for b in (b1, b2, b3))
        L1, L2 = float(np.hypot(*(E - S))), float(np.hypot(*(Hc - E)))
        D = np.asarray(H, float) - S
        d = min(L1 + L2 - 1e-3, max(abs(L1 - L2) + 1e-3, float(np.hypot(*D))))
        a = math.atan2(D[1], D[0])
        al = math.acos(max(-1.0, min(1.0, (L1 * L1 + d * d - L2 * L2) / (2 * L1 * d))))
        P.rot(b1, sgn(W, b1) * wrap(math.degrees(a + uon * al - math.atan2(*(E - S)[::-1]))))
        sk.cap_nhat(W, [b1, b2, b3], P)
        E, Hc = W[b2][:2, 2], W[b3][:2, 2]
        Tc = S + d * huong(math.degrees(a))
        P.rot(b2, sgn(W, b2) * wrap(math.degrees(math.atan2(*(Tc - E)[::-1]) - math.atan2(*(Hc - E)[::-1]))))
        sk.cap_nhat(W, [b2, b3], P)
        if goc3 is not None:
            P.rot(b3, sgn(W, b3) * wrap(goc3 - goc_mat(W[b3])))
        return W

    def tay_xa(P, G, th, uon):
        """chỗ nắm (gốc wuqi_02) tới G, đao góc thế giới th; đao gắn cứng bàn tay như idle."""
        gh = th - A_OFF
        c, s = math.cos(math.radians(gh)), math.sin(math.radians(gh))
        H = np.asarray(G, float) - np.array([c * OFF_T[0] - s * OFF_T[1], s * OFF_T[0] + c * OFF_T[1]])
        ik_tay(P, "dabi_l", "xiaobi_l", "shou_l", H, uon, gh)
        dao_theo_tay(sk, info, P)

    def chan(P):
        """bàn chân đứng yên (con của bone2), đùi + ống giải hai khúc, gối gập về trước."""
        for du, ca, ban in CHAN:
            W = sk.the_gioi(P)
            hoat.ik_hai_doan(sk, P, du, ca, W[ban][:2, 2], ngon=NGON_CHAN[ca], uon=1.0)

    def day_dao(W):
        """y thấp nhất của lưới đao ở tư thế W."""
        M = W["wuqi_03"]
        return float((M[1, 0] * V_DAO[:, 0] + M[1, 1] * V_DAO[:, 1] + M[1, 2]).min())
    Y_DAO0 = day_dao(W0)                             # đáy đao lúc đứng (mũi tựa đất)
    V_DAO2 = (np.linalg.solve(W0["wuqi_02"], W0["wuqi_03"]) @ np.c_[V_DAO, np.ones(len(V_DAO))].T)[:2].T    # lưới đao theo wuqi_02

    def day_tai(G, th):
        """y thấp nhất của lưới đao khi chỗ nắm ở G, đao góc th."""
        c, s_ = math.cos(math.radians(th)), math.sin(math.radians(th))
        return float(G[1] + (s_ * V_DAO2[:, 0] + c * V_DAO2[:, 1]).min())

    def diem(k, S):
        if k[1] == "p":                              # quanh vai: (góc, bán kính)
            return S + k[3] * huong(k[2])
        return np.array([k[2], k[3]], float)         # thế giới

    def theo_khoa(f, keys, S):
        """(điểm, góc) theo khoá [(khung, "p" | "w", a, b, góc[, kiểu êm tới khoá])]; hai khoá "p" liền nhau: đi CUNG quanh vai."""
        if f <= keys[0][0]:
            return diem(keys[0], S), keys[0][4]
        for k0, k1 in zip(keys, keys[1:]):
            if f <= k1[0]:
                u = ease((f - k0[0]) / max(1e-9, k1[0] - k0[0]), k1[5] if len(k1) > 5 else "io")
                if k0[1] == "p" and k1[1] == "p":
                    p = S + (k0[3] + (k1[3] - k0[3]) * u) * huong(k0[2] + (k1[2] - k0[2]) * u)
                else:
                    p = diem(k0, S) * (1 - u) + diem(k1, S) * u
                return p, k0[4] + (k1[4] - k0[4]) * u
        return diem(keys[-1], S), keys[-1][4]

    # ================= WIN: "quỷ lửa khoái chí": nén → giơ thẳng đao quá đầu → gập tay trên đỉnh đầu, đao buông chéo sau lưng (lấy đà),
    # tay gần nắm chặt kéo xuống hông → QUẬT qua đầu, BỔ cắm xuống đất trước mặt (cham_dat), hai tay ghì đao → đứng dậy NGỬA ĐẦU GẦM, tay
    # gần giơ nắm đấm lên cao, lửa bờm bùng to (gam) → nhổ đao vung NGƯỢC ra sau rồi VÁC LÊN VAI (lưỡi chĩa sau lưng), chống nạnh ưỡn ngực,
    # gật đầu tự đắc → dỡ đao vung xuống ra trước, mũi chạm đất (cham_dat) → dáng đứng. Đao chỉ nằm ngang chĩa tới trước ở khung quét
    # nhanh (giơ lên, nhát bổ): dáng giữ đều trong ~1,6 lần chiều cao (đao nằm ngang chĩa ra sau thì đè lên bóng thân).
    CH = 0.92 if NON else 1.0
    D_W = int(round(78 * CH))
    THP = TH0 - 3.0                                  # đao cắm đất: xa hơn lúc đứng (thân chồm tới vẫn thấy đao), mũi lún 14 dưới đáy lúc đứng
    GP = G0 + np.array([70.0, 0.0])
    GP[1] += (Y_DAO0 - 14.0) - day_tai(GP, THP)
    STR = 600.0                                      # bán kính "với quá tầm": tay duỗi thẳng
    DAO_W = [(0, "w", G0[0], G0[1], TH0), (7, "w", G0[0] - 12, G0[1] - 28, TH0 + 16), (14, "p", 97, STR, 95, "out"),
             (17, "p", 74, 400, 150), (19, "p", 62, 350, 185), (22, "p", 72, 300, 228), (25, "p", 76, 290, 234),
             (26, "p", 75, 310, 228, "lin"), (27, "p", 73, 350, 214, "lin"), (28, "p", 72, 400, 190, "lin"), (29, "p", 74, 450, 158, "lin"),
             (30, "p", 78, STR, 118, "lin"), (31, "p", 80, STR, 68, "lin"), (32, "p", 80, 470, 6, "lin"), (33, "w", GP[0], GP[1], THP, "lin"),
             (44, "w", GP[0], GP[1], THP), (54, "w", GP[0], GP[1], THP),
             (57, "p", 62, 330, THP - 40, "in"), (59, "p", 58, 350, -175), (61, "p", 40, 230, -222, "out"), (64, "p", 40, 232, -225),
             (65, "p", 44, 250, -220, "lin"), (66, "p", 50, 290, -208, "lin"), (67, "p", 56, 330, -186, "lin"), (68, "p", 60, 350, -150, "lin"),
             (69, "w", G0[0] + 90, G0[1] + 96, -105, "lin"), (70, "w", G0[0] + 4, G0[1] - 8, TH0 - 2.5, "lin"), (74, "w", G0[0], G0[1] + 3, TH0 + 0.8, "out"), (78, "w", G0[0], G0[1], TH0)]
    Y_SAN = Y_DAO0 - 14.0                            # đáy đao không thấp hơn chỗ mũi cắm lúc bổ (đao vung sát đất thì nhấc chỗ nắm)
    F_DOI0, F_DOI1 = 14, 30                          # khuỷu tay xa đổi phía (lúc tay duỗi thẳng)
    GAN_W = [(0, "dao"), (4, "dao"), (10, "p", -28, 0.8), (18, "p", -22, 0.78), (25, "p", -22, 0.78), (30, "p", -10, 0.8), (33, "p", -14, 0.8),
             (36, "dao", -150, "out"), (40, "dao", -150), (42, "p", -90, 0.5), (45, "p", -128, 0.6, "out"), (54, "p", -124, 0.58), (57, "p", -80, 0.52),
             (60, "p", -30, 0.85), (68, "p", -28, 0.86),
             (73, "dao"), (78, "dao")]                       # tay gần chỉ bấu lại bản đao khi đao đã nằm yên (sau cú chạm đất)
    EV_W = [(33, "cham_dat"), (44, "gam"), (70, "cham_dat")]

    def gan_khoa(f, W, th_dao, Wd):
        """đích tay gần (thế giới) + góc bàn tay (None: giữ độ gập cổ tay như lúc đứng) theo GAN_W."""
        SN = W["dabi_r"][:2, 2]

        def mot(k):
            if k[1] == "dao":                        # bấu bản đao (k[2]: trượt dọc đao về phía chuôi khi đao ở xa)
                tr = k[2] if len(k) > 2 and not isinstance(k[2], str) else 0.0
                return (Wd @ np.array([NAM_GAN[0] + tr, NAM_GAN[1], 1.0]))[:2], GOC_GAN + th_dao
            if k[1] == "hong":
                return W["yao"][:2, 2] + np.array([k[2], k[3]]), None
            return SN + k[3] * R_GAN * huong(k[2]), None
        if f <= GAN_W[0][0]:
            return mot(GAN_W[0])
        for k0, k1 in zip(GAN_W, GAN_W[1:]):
            if f <= k1[0]:
                kieu = k1[-1] if isinstance(k1[-1], str) and k1[-1] in ("in", "out", "io") else "io"
                u = ease((f - k0[0]) / max(1e-9, k1[0] - k0[0]), kieu)
                (p0, g0), (p1, g1) = mot(k0), mot(k1)
                if k0[1] == "p" and k1[1] == "p":
                    p = SN + R_GAN * (k0[3] + (k1[3] - k0[3]) * u) * huong(k0[2] + (k1[2] - k0[2]) * u)
                else:
                    p = p0 * (1 - u) + p1 * u
                return p, (g0, g1, u)
        return mot(GAN_W[-1])

    def tay_gan(P, f, th_dao):
        W = sk.the_gioi(P)
        H, g = gan_khoa(f, W, th_dao, W["wuqi_02"])
        W = ik_tay(P, "dabi_r", "xiaobi_r", "shou_r", H, -1.0)
        fa = goc_mat(W["xiaobi_r"])
        if isinstance(g, tuple):
            g0, g1, u = g
            g0 = fa + BE_GAN if g0 is None else g0
            g1 = fa + BE_GAN if g1 is None else g1
            goc = g0 + wrap(g1 - g0) * u
        else:
            goc = fa + BE_GAN if g is None else g
        P.rot("shou_r", sgn(W, "shou_r") * wrap(goc - goc_mat(W["shou_r"])))

    def win(t, P):
        f = t * F / CH
        idle(0.0, P)
        T33 = 33 * CH / F
        hy = cv(f, [(0, 0), (7, -42, "io"), (14, -2, "out"), (22, -12), (25, -10), (29, -4), (33, -66, "in"), (36, -60), (40, -54),
                    (46, -6, "out"), (54, -8), (60, -4), (64, -5), (70, -18, "in"), (73, -9, "out"), (78, 0)])
        lean = cv(f, [(0, 0), (7, -7), (14, 6, "out"), (22, 14), (25, 15), (29, 8), (33, -10, "in"), (36, -9), (40, -8), (46, 5, "out"),
                      (54, 5), (60, 7), (64, 6), (70, -3, "in"), (74, 1), (78, 0)])
        nguc = cv(f, [(0, 0), (7, -4), (14, 3), (22, 8), (29, 2), (33, -8, "in"), (40, -6), (46, 7, "out"), (54, 6), (60, 8), (64, 7),
                      (70, -2), (78, 0)])
        dau = cv(f, [(0, 0), (7, -6), (14, 8, "out"), (22, 10), (29, 6), (33, -6, "in"), (40, -5), (46, 20, "out"), (54, 19), (59, 5),
                     (62, 11, "out"), (65, 4), (68, 8), (71, -3), (78, 0)])
        uon_ = cv(f, [(0, 0), (14, 0.4), (29, 0.4), (33, -0.5), (40, -0.4), (46, 1.0, "out"), (54, 1.0), (60, 1.0), (65, 1.0), (70, 0.0),
                      (78, 0)])                                                  # +1 ưỡn ngực (thở căng), −1 nén
        b = tat_dan(t, T33, 1.0, 4.0, 0.10)                                        # bổ: bẹp rồi nảy tắt dần
        r = hoat.rung(t, 44 * CH / F, 54 * CH / F) * hoat.bao(t, 43 * CH / F, 55 * CH / F, 0.05, 0.08)    # gầm: rung hai dáng
        gam = hoat.bao(f, 43, 60, 3.0, 6.0)                                        # độ "đang gầm" (0 → 1 → 0)
        P.move("yao", 55.0 * gam, hy)
        P.rot("yao2", lean + 1.2 * r)
        P.rot("shenti", nguc + 1.4 * r)
        P.rot("lian_01", dau * (0.8 if NON else 1.0) - 1.6 * r)
        P.scale("yao2", 1 - 0.055 * b, 1 + 0.045 * b)                              # trục x của yao2 chĩa lên: bẹp = x ngắn lại
        P.scale("shenti", 1 + 0.02 * uon_, 1 + 0.035 * uon_)
        P.move("move", tat_dan(t, T33, 10.0, 14.0, 0.11) + 2.0 * r, tat_dan(t, T33, -8.0, 12.0, 0.10))
        chan(P)
        W = sk.the_gioi(P)
        G, th = theo_khoa(f, DAO_W, W["dabi_l"][:2, 2])
        G = G + np.array([0.0, max(0.0, Y_SAN - day_tai(G, th))])
        tay_xa(P, G, th, -1.0 if F_DOI0 <= f < F_DOI1 else 1.0)
        tay_gan(P, f, th)
        nam = cv(f, [(0, 0), (4, 0), (9, 1), (31, 1), (33, -0.3), (36, 0.6), (41, 0.6), (45, 1.2), (54, 1.2), (59, 0.8), (66, 0.8), (70, 0),
                     (78, 0)])
        for i, bn in enumerate(NGON):                                              # nắm tay (dương) / bấu vuốt
            P.rot(bn, -17.0 * nam - 13.0 * hoat.bao(f, 33, 40, 1.0, 2.0) * (0.6 + 0.4 * (i % 2)))
        lua = cv(f, [(0, 1.0), (7, 0.95), (14, 1.06), (29, 1.08), (33, 1.2, "out"), (40, 1.06), (43, 1.08), (46, 1.2, "out"), (54, 1.18),
                     (60, 1.1), (66, 1.05), (78, 1.0)])
        lua_bung(P, lua, rung=3.0 * hoat.bao(f, 44, 55, 2.0, 3.0), t=t)
        P.rot("toufa_01", -18.0 * gam)                                               # bờm sau gáy bùng VỌT LÊN (lửa bốc), không xoè ngang

    # ================= LOSE: CHỐNG ĐAO thở dài. Đao cắm chúc mũi xuống đất trước mặt (dáng cuối nhát bổ skill_01 của họ: tay xa nắm đỉnh
    # cán, tay gần bấu bản đao), dựa cả người vào đao: hông sụp, lưng còng, ngực xẹp, đầu gục, lửa bờm co nhỏ rũ ra sau. Mũi đao đứng yên
    # trên đất (điểm tựa); thân sụp thì đao NGẢ quanh mũi theo vai (tay xa giữ nguyên độ duỗi), tay gần bấu trượt nhẹ dọc bản. Hít một hơi
    # (thân nhấc, đầu ngóc, lửa nhích lên) → THỞ DÀI xẹp sâu, run nhẹ → sụt sịt hai cái → lả dần về dáng đầu vòng.
    CHL = 0.94 if NON else 1.0
    D_L = int(round(90 * CHL))
    U_L = 1.75
    BASE = mau("skill_01_1", U_L)
    BASE.pop("wuqi_03", None)
    QL = [(0, 1.0), (24, 1.0), (36, 0.5, "io"), (41, 0.46), (51, 1.42, "out"), (62, 1.3), (76, 1.1), (90, 1.0, "io")]     # độ xìu

    def nen_lose(P):
        dat(P, BASE)
        hien_theo_ho(sk, P, "skill_01_1", U_L)
        dao_theo_tay(sk, info, P)
    Pb = KP()
    nen_lose(Pb)
    Wb = sk.the_gioi(Pb)
    GL, THL = Wb["wuqi_02"][:2, 2].copy(), goc_mat(Wb["wuqi_02"])
    L_DAY = float(np.linalg.norm(GL - Wb["wuqi_02"][:2, :2] @ np.zeros(2)))          # (chỉ để rõ: chỗ nắm theo thế giới)
    MUI_L = np.array([GL[0], GL[1]])                                                # mũi tựa: điểm thấp nhất của đao ở dáng nền
    c_, s_ = math.cos(math.radians(THL)), math.sin(math.radians(THL))
    vv = np.c_[c_ * V_DAO2[:, 0] - s_ * V_DAO2[:, 1], s_ * V_DAO2[:, 0] + c_ * V_DAO2[:, 1]]
    k_ = int(np.argmin(vv[:, 1]))
    V_MUI = V_DAO2[k_]                                                              # đỉnh lưới đao làm mũi tựa (toạ độ wuqi_02)
    MUI_L = GL + vv[k_]
    MUI_L[1] += Y_DAO0 - MUI_L[1]                                                   # mũi tựa đúng mặt đất như lúc đứng
    D_VAI = float(np.hypot(*(Wb["shou_l"][:2, 2] - Wb["dabi_l"][:2, 2])))          # độ duỗi tay xa ở dáng nền

    def phia(W, b1, b2, b3):
        S, E, H = (W[b][:2, 2] for b in (b1, b2, b3))
        return 1.0 if (H - S)[0] * (E - S)[1] - (H - S)[1] * (E - S)[0] < 0 else -1.0
    UON_XA_L = phia(Wb, "dabi_l", "xiaobi_l", "shou_l")
    UON_GAN_L = phia(Wb, "dabi_r", "xiaobi_r", "shou_r")
    NAM_GAN_L = np.linalg.solve(Wb["wuqi_02"], np.array([*Wb["shou_r"][:2, 2], 1.0]))[:2]
    GOC_GAN_L = goc_mat(Wb["shou_r"]) - THL

    def dao_nga(S):
        """chỗ nắm + góc đao xoay quanh mũi tựa MUI_L sao cho bàn tay xa cách vai đúng D_VAI (tay không bị kéo duỗi khi thân sụp)."""
        def tai(th):
            c, s = math.cos(math.radians(th)), math.sin(math.radians(th))
            G = MUI_L - np.array([c * V_MUI[0] - s * V_MUI[1], s * V_MUI[0] + c * V_MUI[1]])
            gh = th - A_OFF
            ch, sh = math.cos(math.radians(gh)), math.sin(math.radians(gh))
            H = G - np.array([ch * OFF_T[0] - sh * OFF_T[1], sh * OFF_T[0] + ch * OFF_T[1]])
            return G, float(np.hypot(*(H - S)))
        lo, hi = THL - 25.0, THL + 25.0
        th = THL
        best = None
        for th_ in np.linspace(lo, hi, 101):
            e = abs(tai(th_)[1] - D_VAI)
            if best is None or e < best[0]:
                best = (e, th_)
        th = best[1]
        a, b = th - 0.5, th + 0.5
        for _ in range(20):
            m1, m2 = a + (b - a) / 3, b - (b - a) / 3
            if abs(tai(m1)[1] - D_VAI) < abs(tai(m2)[1] - D_VAI):
                b = m2
            else:
                a = m1
        th = 0.5 * (a + b)
        return tai(th)[0], th

    def lose(t, P):
        f = t * F / CHL
        nen_lose(P)
        q = cv(f, QL)
        q1 = cv(f - 3, QL)                                                         # đầu trễ thân 0,1 s
        q2 = cv(f - 5, QL)                                                         # lửa trễ hơn
        lu = math.sin(2 * math.pi * f / 90.0)                                       # lắc lư rất nhẹ (khép vòng)
        r = hoat.rung(t, 51 * CHL / F, 60 * CHL / F) * hoat.bao(f, 50, 61, 1.0, 3.0)  # run nhẹ sau tiếng thở dài
        sut = cv(f, [(0, 0), (64, 0), (65.5, 1, "out"), (68, 0), (70, 0), (71.5, 0.8, "out"), (74.5, 0), (90, 0)])   # sụt sịt
        P.move("yao", -4.0 * q, -28.0 * q + 3.0 * sut)
        P.rot("yao2", -4.0 * q + 0.8 * lu)
        P.rot("shenti", -6.0 * q + 2.0 * sut + 0.7 * r)
        P.scale("shenti", 1.0 - 0.02 * q, 1.0 - 0.05 * q)
        P.rot("lian_01", (-10.0 * q1 + 4.0 * sut + 0.6 * r) * (1.6 if NON else 1.3) - 1.0 * lu)
        chan(P)
        W = sk.the_gioi(P)
        G, th = dao_nga(W["dabi_l"][:2, 2])
        tay_xa(P, G, th, UON_XA_L)
        W = sk.the_gioi(P)
        SN = W["dabi_r"][:2, 2]
        H = SN + 0.56 * R_GAN * huong(-72.0 + 5.0 * (q2 - 1.0) + 2.5 * lu)            # tay gần buông thõng khỏi bản đao, đung đưa
        W = ik_tay(P, "dabi_r", "xiaobi_r", "shou_r", H, -1.0)
        P.rot("shou_r", sgn(W, "shou_r") * wrap(goc_mat(W["xiaobi_r"]) - 8.0 - goc_mat(W["shou_r"])))   # cổ tay rủ
        for bn in NGON:                                                            # vuốt duỗi lả
            P.rot(bn, 9.0 - 2.0 * q2)
        lua_bung(P, 0.74 - 0.14 * (q2 - 1.0))
        for ch in BOM:                                                             # búi lửa rũ ra sau
            P.rot(ch[0], (8.0 + 5.0 * (q2 - 1.0)) * (0.4 if ch[0] == "huzi" else 1.0))

    # sự kiện đặt ĐÚNG khung nướng (30/giây) đầu tiên đã chạm đất / đang gầm (dạng 1 giãn giờ CH: khung thiết kế lọt giữa hai khung nướng)
    return [Clip("win", D_W / F, win, loop=True, ev=[(math.ceil(a * CH - 1e-6) / F, b, "") for a, b in EV_W]),
            Clip("lose", D_L / F, lose, loop=True)]


# Khung vẽ khai cho game (2026-11-14): nhát bổ và liên hoàn chém vươn tới 2,3-2,9 lần chiều cao khai quanh chân, đao quật xuống dưới chân
# 1,1 lần, cú rơi của appear cao 3,1 lần; khung mặc định của game (3,4 = ±1,7 ngang, 0,68 dưới chân) cắt dọc bản đao lúc lao.
SPAN = 6.0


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
        sc = float(a[3]) if len(a) > 3 else 0.3
        ims = [ve.ve(P, Bx, sc, bg=(150, 150, 150), ss=2).convert("RGB") for P in Ps]
        cot = min(len(ims), 6)
        hang_ = (len(ims) + cot - 1) // cot
        o = Image.new("RGB", (ims[0].width * cot, ims[0].height * hang_), (150, 150, 150))
        for i, im in enumerate(ims):
            o.paste(im, ((i % cot) * im.width, (i // cot) * im.height))
        os.makedirs(RA, exist_ok=True)
        pth = os.path.join(RA, f"soi_{a[1]}.png")
        o.save(pth)
        print(pth, o.size)
        return
    if NON:                                          # dạng 1: con nhỏ, impact nhẹ hơn dạng 2
        xuat.xuat_het(sk, clips, RA, TEN, "Quỷ lửa con vác đao, dạng 1 (quy_dao_non)", dang=1, so_dang=2,
                      dung_yen=("cast",), lao=("attack", "skill"), far=(), cao=info["cao"], ma_goc=None,
                      tol={"rotate": 0.05, "translate": 0.12, "scale": 0.001}, khop_idle=0.2,
                      impact={"attack": (0.08, 0.42, 0.11), "skill": (0.18, 0.8, 0.16, "#ffb04055")},
                      plain=["vet"] if "vet" in sk.si else None, span=SPAN)
        # chân dung: xuat_het bỏ mọi slot có xương chạy trong `aura` (đồ bay) → mất cả ba búi lửa. Vẽ lại đủ cả con ở khung 0 idle.
        fr0 = hoat.phu_aura(hoat.nuong(sk, [c for c in clips if c.ten == "idle"][0]), hoat.nuong(sk, [c for c in clips if c.ten == "aura"][0]), sk)[0]
        soi.chan_dung(soi.Ve(sk), fr0, os.path.join(RA, "chan_dung.png"))
        return
    xuat.xuat_het(sk, clips, RA, TEN, "Quỷ lửa cầm đao (quy_dao_1)" + (" · DA GỐC (thử rig)" if GOC else ""), dang=1, so_dang=1,
                  dung_yen=("cast",), lao=("attack", "skill"), far=(), cao=info["cao"], ma_goc=None,
                  tol={"rotate": 0.05, "translate": 0.12, "scale": 0.001}, khop_idle=0.2,
                  impact={"attack": (0.10, 0.55, 0.14), "skill": (0.22, 1.0, 0.20, "#ffb04066")},
                  plain=["vet"] if "vet" in sk.si else None, span=SPAN)
    # chân dung dạng 2 cũng mất bờm và râu lửa vì cùng lý do (2026-11-14): vẽ lại đủ cả con ở khung 0 idle có phủ aura
    fr0 = hoat.phu_aura(hoat.nuong(sk, [c for c in clips if c.ten == "idle"][0]), hoat.nuong(sk, [c for c in clips if c.ten == "aura"][0]), sk)[0]
    soi.chan_dung(soi.Ve(sk), fr0, os.path.join(RA, "chan_dung.png"))


if __name__ == "__main__":
    main(sys.argv[1:])

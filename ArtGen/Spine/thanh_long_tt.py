# -*- coding: utf-8 -*-
"""(thanh_long / Thanh Long, 2026-12-04) Clip thắng / thua ("win", "lose") cho ba dạng của Thanh Long (đặc tả
ArtGen/Spine/thang_thua/DAC_TA.md): moc_vuong_d1 (Thanh Long Con), moc_vuong_d2 (Thanh Long), moc_vuong_1 (Lôi Thanh Long).

Vì sao viết clip thẳng trên rig trong game: dạng 3 dựng bằng moc_vuong_rig.py từ dữ liệu quét con gốc monster_3709 (scan/sample_dk.json),
máy này không có; dạng 1 / 2 (thanh_long_non.py) dựng thẳng trên .atomik dạng 3 (đổi tỉ lệ xương, ảnh cắt từ concept, gộp tiến hoá).
Ba dạng chung MỘT bộ xương (512 xương; dạng 1 / 2 thêm 512 xương n_* của dạng sau), clip cũ là mẫu nướng 30 khung/giây đã giải IK. Script
này đọc file game, dựng hai clip mới cùng định dạng (khoá xoay / dời / tỉ lệ cộng trên dáng gốc) và chỉ thêm hai clip đó:
  - nền: idle của chính file đó kéo giãn đúng một vòng trên độ dài clip (cánh, bờm, đuôi vẫn sống như idle; khung 0 = khung cuối = idle 0);
  - lớp diễn cộng thêm: thân / ngực / cổ / đầu / hàm / đuôi theo khoá dáng (dạng 3 là gốc nhịp, dạng 1 / 2 đổi nhịp, biên độ);
  - cánh: dáng "bốn cánh dựng" lấy từ skill 1,17 s, dáng "cánh khép rủ" lấy từ skill 1,36 s (của chính file), cộng theo trọng số;
  - phần phụ trễ (bờm, đuôi dải, lông cánh, lưỡi): mỗi xương trễ theo độ xoay thêm của xương cha (chuỗi dài: ngọn trễ nhiều hơn gốc);
  - IK bốn chân như rig gốc ([all41, all42] → all43, [all44, all45] → all46, [all19, all20] → target rồi all21 → target2,
    [all30, all31] → target3 rồi all32 → target4), giữ đúng quan hệ đầu chi – bàn chân của nền idle ở từng khung (dạng 1 / 2 hạ thân
    25 / 10 đơn vị nên chân vốn không chạm đúng đích: giữ nguyên lệch đó);
  - dạng 1 / 2: hàm há quá 12° thì slot đầu đổi sang ảnh đầu há `tou_01_ha` (như thanh_long_non.doi_dau_ha); lose nhắm mắt (`biyan`).

    py -3 -I ArtGen/Spine/thanh_long_tt.py dung [d1|d2|3 ...]        → thang_thua/dung/<dạng>/<dạng>.atomik (file game + win, lose; ảnh
                                                                       atlas giữ nguyên từng byte)
    py -3 -I ArtGen/Spine/thanh_long_tt.py ghep [d1|d2|3 ...]        → thang_thua/ra/<dạng>.atomik (thang_thua/ghep_clip.py, chỉ win + lose)
    py -3 -I ArtGen/Spine/thanh_long_tt.py kiem [d1|d2|3 ...] [--nop] [--file <atomik>]
        nối vòng, khung đầu win ↔ idle 0 của FILE GAME, góc nhảy 360° mọi xương ở 60 khung/giây, IK chạm đích, độ giãn cổ / hàm, khung bao;
        GIF tốc độ thật + tờ 12 khung (giờ + sự kiện) → thang_thua/dung/xem/ (--nop: thang_thua/xem/<dạng>_win|lose.gif|png)
    Không đối số dạng = cả ba. Gọi từ script khác: them_clip(J, dang) thêm / thay win + lose trong J (dict .atomik đã đọc).
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.normpath(os.path.join(HERE, "..", ".."))
FORMS = os.path.join(PROJ, "Assets", "03 Art", "Heroes", "Forms")
TT = os.path.join(HERE, "thang_thua")
for _p in (os.path.join(HERE, "mo_xe"), TT, HERE):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import atomik_dang as A  # noqa: E402
import ghep_clip as G  # noqa: E402
from quai.hoat import rdp  # noqa: E402

FPS = 30
DANG = {"d1": "moc_vuong_d1", "d2": "moc_vuong_d2", "3": "moc_vuong_1"}
# win / lose: độ dài; k: biên độ lớp diễn; ham: độ há (âm = há); nhay: dạng 1 nhảy bật cả con; sam: dạng 3 gồng giật kiểu sấm
CFG = {
    "d1": dict(win=2.2, lose=2.8, k=1.0, ham=-30.0, nhay=True, sam=False, chan=0.0),
    "d2": dict(win=2.4, lose=2.8, k=0.92, ham=-30.0, nhay=False, sam=False, chan=0.85),
    "3": dict(win=2.6, lose=3.0, k=1.0, ham=-40.0, nhay=False, sam=True, chan=1.0),
}
CANH = ("all63", "all127", "all38", "all155")                   # bốn gốc cánh (q_r, q_l vàng trước; h_r, h_l xanh sau)
DANG_CANH = {"dung": ("skill", 1.17), "khep": ("skill", 1.36)}  # dáng cánh mượn từ clip của chính file
CHAN2 = [("all41", "all42", "all43"), ("all44", "all45", "all46"), ("all19", "all20", "target"), ("all30", "all31", "target3")]
CHAN1 = [("all21", "target2"), ("all32", "target4")]
BAN_TRUOC = ("all43", "all46")                                  # hai bàn chân trước (con của all, đứng trên đất)
TOL = {"rot": 0.12, "xy": 0.12, "sc": 0.0015}
HA_DO = 12.0                                                    # như thanh_long_non.HA_DO


# ---------------------------------------------------------------- đường cong
def _cl(u):
    return min(1.0, max(0.0, u))


def ease(u, kind="io"):
    u = _cl(u)
    if kind == "io":
        return u * u * (3 - 2 * u)
    if kind == "out":
        return 1 - (1 - u) ** 2
    if kind == "out3":
        return 1 - (1 - u) ** 3
    if kind == "in":
        return u * u
    if kind == "in3":
        return u ** 3
    if kind == "back":                                          # vượt ~8 % rồi về
        s = 1.70158
        v = u - 1
        return 1 + v * v * ((s + 1) * v + s)
    return u


def kv(keys, t):
    """khoá [(giờ, giá trị, kiểu vào khoá này)] → giá trị ở giờ t (trước khoá đầu / sau khoá cuối: giữ)."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, v0, *_), (t1, v1, *k) in zip(keys, keys[1:]):
        if t <= t1:
            return v0 + (v1 - v0) * ease((t - t0) / max(1e-9, t1 - t0), k[0] if k else "io")
    return keys[-1][1]


def zk(keys, z, k=1.0):
    """đổi nhịp (nhân giờ z) và biên độ (nhân k) một dãy khoá."""
    return [(t * z, v * k, *r) for t, v, *r in keys]


def wrap(a):
    return (a + 180.0) % 360.0 - 180.0


# ---------------------------------------------------------------- rig
class Rig:
    def __init__(self, J):
        self.J = J
        self.B = A.bi(J)
        self.nb = len(J["bones"])
        self.own = np.array([i for i, b in enumerate(J["bones"]) if not b["name"].startswith("n_")])
        self.setup = np.array([[b["x"], b["y"], b["rot"], b["sx"], b["sy"]] for b in J["bones"]], float)
        self.par = np.array([b["parent"] for b in J["bones"]])
        self.kids = {}
        for i, p in enumerate(self.par):
            self.kids.setdefault(int(p), []).append(i)
        self.ci_idle = A.clip(J, "idle")
        self.Di = J["anims"][self.ci_idle]["dur"]
        self.P = A.Pose(J)
        self.L0 = self.mau("idle", 0.0)
        self.W0 = self.world(self.L0)
        # dáng cánh mượn: hiệu (xoay, dời) và tỉ lệ (nhân) so với idle 0, chỉ trên cây cánh
        self.canh = sorted({j for r in CANH for j in self.desc(r)})
        # phần "sống" giữ chuyển động idle (kéo giãn) làm nền: bờm, cây cánh, hai đuôi dải, lưỡi. Thân / cổ / đầu / chân đứng ở idle 0
        # (idle có nhịp gật đầu riêng, chồng lên lớp diễn thì đầu ngóc / gục bị triệt)
        bom = [i for i, b in enumerate(J["bones"]) if b["name"].startswith("maofa")]
        self.song = np.array(sorted(set(bom) | set(self.canh) | set(self.desc("all9")) | set(self.desc("all16")) | set(self.desc("all14"))))
        self.d_canh = {}
        for ten, (c, t) in DANG_CANH.items():
            Ls = self.khu_phan_chieu(self.mau(c, t), self.canh)
            d = np.zeros((self.nb, 5))
            d[:, 3:] = 1.0
            d[self.canh, :3] = Ls[self.canh, :3] - self.L0[self.canh, :3]
            d[self.canh, 2] = wrap(d[self.canh, 2])
            # gỡ cuộn: mỗi xương tự wrap ±180° nhưng cả chuỗi cộng dồn tới 440° (dáng skill quấn lông cánh hơn một vòng) → trộn từ idle
            # thì lá cánh xoáy tròn. Chọn bội 360° sao cho tổng xoay dồn từ gốc cây tới từng xương nằm trong ±180° (đường ngắn nhất;
            # dáng cuối y hệt). Mọi tỉ lệ ở idle và dáng đã khử lật đều dương nên xoay cha cộng thẳng vào con.
            S = {}
            for j in sorted(self.canh):
                p = int(self.par[j])
                if p in S:
                    d[j, 2] = wrap(S[p] + d[j, 2]) - S[p]
                S[j] = S.get(p, 0.0) + d[j, 2]
            d[self.canh, 3:] = Ls[self.canh, 3:] / np.where(np.abs(self.L0[self.canh, 3:]) < 1e-9, 1.0, self.L0[self.canh, 3:])
            self.d_canh[ten] = d
        sl = {s["name"]: i for i, s in enumerate(J["slots"])}
        at = J["atts"]
        self.biyan = (sl["biyan"], next(i for i, a in enumerate(at) if a["name"] == "biyan" and at[i]["slot"] == sl["biyan"]))
        # đầu há (dạng 1 / 2): slot tou_01 đang hiện ở idle → att tou_01_ha của slot đó
        self.dau_ha = {}
        for i, s in enumerate(J["slots"]):
            if s["name"].split("~")[0] == "tou_01" and s.get("att", -1) >= 0:
                h = [k for k, a in enumerate(at) if a["slot"] == i and a["name"] == "tou_01_ha"]
                if h:
                    self.dau_ha[i] = (s["att"], h[0])
        self.g_ham0 = self.goc_ham(self.W0)

    def khu_phan_chieu(self, Ls, cay):
        """dáng cánh của rig gốc có xương lật tỉ lệ âm (sy = -1, ví dụ all65, all129 ở skill 1,17): trộn từ idle sang đó thì tỉ lệ đi qua 0,
        lông cánh bẹp thành vệt kẻ ngang. Dựng dáng tương đương KHÔNG lật: giữ gốc và hướng trục x thế giới của từng xương, trục y luôn
        thuận chiều (mỗi lá cánh chỉ bị lật quanh gân giữa, nhìn như cũ). Trả mảng dáng riêng mới."""
        Ws = self.world(Ls)
        Wn = Ws.copy()
        L = Ls.copy()
        for j in sorted(cay):                                      # cha luôn đứng trước con trong danh sách xương
            p = int(self.par[j])
            a, b, c, d, x, y = Ws[j]
            sxw, syw = math.hypot(a, c), math.hypot(b, d)
            u = np.array([a, c]) / max(sxw, 1e-9)
            Lin = np.column_stack([u * sxw, np.array([-u[1], u[0]]) * syw])
            Mp = np.array([[Wn[p][0], Wn[p][1]], [Wn[p][2], Wn[p][3]]])
            loc = np.linalg.solve(Mp, np.array([x - Wn[p][4], y - Wn[p][5]]))
            Ll = np.linalg.solve(Mp, Lin)
            r = math.degrees(math.atan2(Ll[1, 0], Ll[0, 0]))
            sx = math.hypot(Ll[0, 0], Ll[1, 0])
            L[j] = (loc[0], loc[1], Ls[j, 2] + wrap(r - Ls[j, 2]), sx, np.linalg.det(Ll) / max(sx, 1e-9))
            Wn[j] = (Lin[0, 0], Lin[0, 1], Lin[1, 0], Lin[1, 1], x, y)
        return L

    def desc(self, n):
        out, st = [], [self.B[n]]
        while st:
            i = st.pop()
            out.append(i)
            st += self.kids.get(i, [])
        return out

    def mau(self, clip, t):
        ci = clip if isinstance(clip, int) else A.clip(self.J, clip)
        self.P.sample(ci, t)
        return self.P.l.copy()

    def world(self, L):
        self.P.l = np.array(L, float)                              # bản sao: sample() ghi đè P.l tại chỗ
        self.P.world()
        return self.P.w.copy()

    def goc_ham(self, W):
        a8, a13 = W[self.B["all8"]], W[self.B["all13"]]
        return math.degrees(math.atan2(a13[2], a13[0]) - math.atan2(a8[2], a8[0]))


def goc_w(W):
    return np.degrees(np.arctan2(W[:, 2], W[:, 0]))


class Dang:
    """thao tác cộng trên mảng dáng riêng L (xương × x, y, xoay, sx, sy)."""

    def __init__(self, rig, L):
        self.r, self.L = rig, L

    def rot(self, n, d):
        self.L[self.r.B[n], 2] += d
        if n in ("all2", "all3", "all4"):                                  # gốc cánh của rig gốc không thừa hưởng xoay của thân (inherit 2):
            for c in CANH:                                         # ngực ngóc / gục thì cánh giữ hướng
                self.L[self.r.B[c], 2] -= d

    def move(self, n, dx, dy):
        self.L[self.r.B[n], 0] += dx
        self.L[self.r.B[n], 1] += dy

    def canh(self, ten, w):
        if abs(w) < 1e-6:
            return
        d, ix = self.r.d_canh[ten], self.r.canh
        self.L[ix, :3] += w * d[ix, :3]
        self.L[ix, 3:] *= 1.0 + w * (d[ix, 3:] - 1.0)

    def ru(self, ix, k, Wref, chan=18.0):
        """rủ theo trọng lực: xoay mỗi xương một phần k góc từ hướng thế giới (ở dáng Wref) tới hướng thẳng xuống, chặn `chan` độ."""
        g = goc_w(Wref[ix])
        self.L[ix, 2] += np.clip(k * wrap(-90.0 - g), -chan, chan)


# ---------------------------------------------------------------- phần phụ trễ
def nhom_tre(rig):
    """[(chỉ số xương, trễ giây, hệ số, chặn độ)]: xương trễ theo độ xoay thêm của xương CHA."""
    B = rig.B
    out = []
    bom = [i for i, b in enumerate(rig.J["bones"]) if b["name"].startswith("maofa")]
    out.append((bom, 0.05, 0.55, 14.0))
    duoi = [j for r in ("all9", "all16") for j in rig.desc(r)]
    out.append((duoi, 0.06, 0.5, 12.0))
    goc = {B[r] for r in CANH}
    long_canh = [j for j in rig.canh if j not in goc]
    out.append((long_canh, 0.045, 0.2, 6.0))
    out.append((rig.desc("all14"), 0.04, 0.5, 10.0))
    return out


def ap_tre(rig, ts, D, Wb, W1, L1, nhom, lap=True, dau_cuoi=0.0):
    """cộng độ trễ vào L1 (mỗi khung). Góc thêm của cha = góc thế giới dáng diễn − góc thế giới nền idle (chỉ phần do lớp diễn)."""
    n = len(ts)
    add = np.array([wrap(goc_w(W1[i]) - goc_w(Wb[i])) for i in range(n)])          # (khung, xương)
    add = np.degrees(np.unwrap(np.radians(add), axis=0))

    def lay(t, j):
        if lap:
            t = t % D
        x = min(max(t, 0.0), D) * FPS
        i0 = min(int(x), n - 1)
        i1 = min(i0 + 1, n - 1)
        w = x - i0
        return add[i0, j] * (1 - w) + add[i1, j] * w

    for ix, tau, g, cap in nhom:
        for j in ix:
            p = int(rig.par[j])
            for i, t in enumerate(ts):
                d = g * (lay(t - tau, p) - add[i, p])
                if dau_cuoi > 0:                                   # win: ép về 0 sát hai đầu clip (nối khít idle)
                    d *= min(1.0, t / dau_cuoi, (D - t) / dau_cuoi)
                L1[i][j, 2] += max(-cap, min(cap, d))


# ---------------------------------------------------------------- IK bốn chân
def _ang(v):
    return math.atan2(v[1], v[0])


def ik_chan(rig, L, Wb, bao=None):
    """giải IK bốn chân trên L (sửa tại chỗ). Điểm đầu chi = đích trong hệ xương cẳng của NỀN idle cùng khung (giữ đúng quan hệ cũ)."""
    B = rig.B
    W = rig.world(L)
    for th, sh, tg in CHAN2:
        a, b, c = B[th], B[sh], B[tg]
        Mb = np.array([[Wb[b][0], Wb[b][1], Wb[b][4]], [Wb[b][2], Wb[b][3], Wb[b][5]], [0, 0, 1.0]])
        p = (np.linalg.inv(Mb) @ np.array([Wb[c][4], Wb[c][5], 1.0]))[:2]       # điểm đầu chi trong hệ xương cẳng
        Hb, Kb, Tb = Wb[a][4:6], Wb[b][4:6], Wb[c][4:6]
        u, v = Kb - Hb, Tb - Hb
        s = 1.0 if u[0] * v[1] - u[1] * v[0] > 0 else -1.0
        H, K, T = W[a][4:6], W[b][4:6], W[c][4:6]
        lin = np.array([[W[b][0], W[b][1]], [W[b][2], W[b][3]]])
        tip = K + lin @ p
        L1, L2 = float(np.hypot(*(K - H))), float(np.hypot(*(tip - K)))
        d0 = float(np.hypot(*(T - H)))
        d = min(max(d0, abs(L1 - L2) + 1e-3), L1 + L2 - 1e-3)
        if bao is not None and abs(d - d0) > 0.05 and abs(d - d0) > bao.get(th, (0.0,))[0]:
            bao[th] = (round(abs(d - d0), 2), bao.get("_t"))
        ca = (L1 * L1 + d * d - L2 * L2) / (2 * L1 * d)
        aK = _ang(T - H) - s * math.acos(min(1.0, max(-1.0, ca)))
        d1 = math.degrees(aK - _ang(K - H))
        L[a, 2] += wrap(d1)
        r = math.radians(d1)
        R = np.array([[math.cos(r), -math.sin(r)], [math.sin(r), math.cos(r)]])
        K2 = H + R @ (K - H)
        tip2 = K2 + R @ (tip - K)
        d2 = math.degrees(_ang(T - K2) - _ang(tip2 - K2))
        L[b, 2] += wrap(d2)
    W = rig.world(L)
    for bn, _tg in CHAN1:
        # bàn chân sau: giữ HƯỚNG THẾ GIỚI của nền (bàn chân bám đất). Không ngắm đích như rig gốc: đích chỉ cách gốc xương ~12 đơn vị
        # nên thân lún / bật vài đơn vị là hướng ngắm lật 90–180° (bàn chân gãy ngược).
        b = B[bn]
        p = J_par(rig, b)
        sg = 1.0 if p < 0 or (W[p][0] * W[p][3] - W[p][1] * W[p][2]) >= 0 else -1.0
        L[b, 2] += sg * wrap(float(np.degrees(math.atan2(Wb[b][2], Wb[b][0]) - math.atan2(W[b][2], W[b][0]))))
    return L


def J_par(rig, j):
    return rig.J["bones"][j]["parent"]


# ---------------------------------------------------------------- WIN
def win_dien(rig, Pd, t, D, cfg):
    """lớp diễn của win (cộng lên nền idle). Nhịp gốc của dạng 3 (2,6 s): NÉN 0–0,38 (hạ thân, rụt cổ, cánh khép) → CHỒM DỰNG 0,38–0,72
    (ngực ngóc, hai chân trước nhấc cào, bốn cánh bung dựng) → GẦM 0,80–1,30 (ngửa đầu, há hàm, gồng rung; dạng 3 giật kiểu sấm) →
    NỆN 1,30–1,48 (hai chân trước dậm xuống, cánh quạt sập, đầu chúi nhìn đối thủ) → nảy, ưỡn ngực, gật đầu tự hào → về idle 0."""
    k = cfg["k"]
    z = D / 2.6
    T = lambda keys, kk=k: kv(zk(keys, z, kk), t)  # noqa: E731
    nhay = cfg["nhay"]
    # ---- thân
    Pd.move("all2", T([(0, 0), (0.38, -5), (0.70, -3), (1.48, 2, "in"), (2.6, 0)]),
            T([(0, 0), (0.38, -9), (0.70, 16 if not nhay else 4, "out"), (1.30, 14 if not nhay else 3), (1.48, -5, "in"), (1.62, -1.5, "out"),
               (1.95, 1), (2.6, 0)]))
    Pd.rot("all3", T([(0, 0), (0.38, -5), (0.72, 12 if not nhay else 7, "out"), (1.30, 11 if not nhay else 7), (1.48, -3, "in"),
                      (1.64, 2, "out"), (2.0, 0.5), (2.6, 0)]))
    if nhay:                                                       # dạng 1: bật nhảy cả con (bàn chân theo), đáp nện
        hk = [(0, 0), (0.40, 0), (0.62, 32, "out"), (0.74, 27, "io"), (0.92, 0, "in"), (2.6, 0)]
        H = T(hk)
        Pd.move("all", 0.0, H)
        # trên không: chân duỗi thõng (bàn chân rời đất sau thân lúc bật, với xuống trước thân lúc đáp), chạm đất đúng lúc đáp
        dH = abs(T(hk, k) - kv(zk(hk, z, k), t - 1.0 / FPS)) * FPS
        thong = min(6.0, 0.05 * dH, 0.6 * H)
        for b in ("target2", "target4"):                           # đích chân sau (target / target3 là con của chúng)
            Pd.move(b, 0.0, -thong)
        for b in BAN_TRUOC:                                        # chân trước ngắn: thõng ít hơn
            Pd.move(b, 0.0, -0.5 * thong)
        Pd.move("all2", 0.0, T([(0.92, 0), (0.98, -7, "out"), (1.15, 0, "io")]))    # đáp: thân lún rồi nảy
    # ---- hai chân trước nhấc lên cào rồi dậm (dạng 2, 3)
    if cfg["chan"] > 0:
        for i, b in enumerate(BAN_TRUOC):
            q = cfg["chan"] * (1.0 if i == 0 else 0.92)
            tr = 0.04 * i
            Pd.move(b, T([(0.38 + tr, 0), (0.70 + tr, -8 * q, "out"), (1.30, -6 * q), (1.47, 0, "in")]),
                    T([(0.38 + tr, 0), (0.70 + tr, 40 * q, "out"), (1.02, 34 * q, "io"), (1.30, 38 * q, "io"), (1.47, 0, "in3")]))
            Pd.rot(b, T([(0.38 + tr, 0), (0.70 + tr, 26 * q, "out"), (1.30, 20 * q), (1.47, 0, "in")]))
    # ---- cổ, đầu: đầu mút dẫn khi ngửa (đầu đạt cực trị trước, gốc cổ trễ), về thì gốc dẫn
    Pd.rot("all4", T([(0, 0), (0.40, -2), (0.80, -3, "out"), (1.30, -3), (1.52, -1, "in"), (2.6, 0)]))
    Pd.rot("all5", T([(0, 0), (0.38, -6), (0.82, -5, "out"), (1.30, -5), (1.50, -3, "in"), (1.72, 1), (2.6, 0)]))
    Pd.rot("all6", T([(0, 0), (0.38, -3), (0.80, 3, "out"), (1.30, 3), (1.52, -2, "in"), (2.6, 0)]))
    Pd.rot("all7", T([(0, 0), (0.40, 6), (0.78, 6, "out"), (1.30, 6), (1.53, -3, "in"), (1.75, 2, "out"), (2.6, 0)]))
    Pd.rot("all8", T([(0, 0), (0.40, -8), (0.76, 12, "out"), (1.30, 11), (1.55, -5, "in"), (1.80, 4, "out"), (2.05, 5), (2.6, 0)]))
    Pd.rot("all13", kv(zk([(0, 0), (0.72, 0), (0.86, cfg["ham"], "out"), (1.30, cfg["ham"] * 0.9), (1.45, 0, "in"), (2.6, 0)], z), t))
    # gồng lúc gầm: hai dáng lệch 1,5° đổi nhau mỗi 2 khung (rẻ và rõ hơn nhiễu)
    g0, g1 = 0.86 * z, 1.30 * z
    if g0 < t < g1:
        e = min(1.0, (t - g0) / 0.1, (g1 - t) / 0.1)
        sg = 1.0 if int(round(t * FPS)) // 2 % 2 == 0 else -1.0
        Pd.rot("all8", 1.5 * e * sg)
        Pd.rot("all7", -1.0 * e * sg)
        if cfg["sam"]:                                             # Lôi Thanh Long: cả thân giật như có sấm chạy qua
            Pd.rot("all3", 0.9 * e * sg)
            Pd.move("all2", 0.0, 1.2 * e * sg)
    # ---- cánh: khép lúc nén → bung dựng (vượt rồi về) → rung giữ → quạt sập lúc nện → về
    w_dung = kv(zk([(0, 0), (0.40, 0), (0.74, 1.08, "out"), (0.88, 1.0), (1.24, 1.0), (1.50, 0.12, "io"), (1.66, 0.2, "out"), (2.0, 0), (2.6, 0)], z), t)
    if g0 < t < g1:
        w_dung += 0.05 * math.sin(2 * math.pi * (t - g0) / 0.18) * min(1.0, (t - g0) / 0.1, (g1 - t) / 0.1)
    if nhay:                                                       # dạng 1: cánh nhỏ vỗ nhanh lúc bật
        a0, a1 = 0.40 * z, 0.92 * z
        if a0 < t < a1:
            w_dung += 0.12 * math.sin(2 * math.pi * (t - a0) / 0.16) * min(1.0, (t - a0) / 0.06, (a1 - t) / 0.06)
    w_khep = kv(zk([(0, 0), (0.38, 0.35), (0.66, 0), (1.24, 0), (1.50, 0.4, "io"), (1.74, 0, "io"), (2.6, 0)], z), t)
    Pd.canh("dung", w_dung)
    Pd.canh("khep", w_khep)
    # ---- đuôi dải: cuộn lúc nén, hất lúc dựng, quật xuống lúc nện, phẩy về
    Pd.rot("all9", T([(0, 0), (0.38, 2), (0.75, -8, "out"), (1.30, -6), (1.50, 1.5, "in"), (1.76, -3), (2.1, 1), (2.6, 0)]))
    Pd.rot("all16", T([(0, 0), (0.42, 4), (0.80, -7, "out"), (1.30, -5), (1.54, 8, "in"), (1.80, -3), (2.15, 1), (2.6, 0)]))


def win_su_kien(cfg, D):
    z = D / 2.6
    ev = [(0.80 * z, "gam", "")]
    if cfg["nhay"]:
        ev.append((0.92 * z, "cham_dat", "dap"))
    if cfg["chan"] > 0:
        ev.append((1.47 * z, "cham_dat", "dam"))
    return sorted(ev)


# ---------------------------------------------------------------- LOSE
def lose_dien(rig, Pd, t, D, cfg):
    """lớp diễn của lose (cả vòng ở dáng xìu). Nhịp gốc 3,0 s: sụt sịt hai cái (0,15 / 0,30) → HÍT vào 0,45–1,15 (ngực nhô, đầu ngóc,
    cánh nhích lên) → THỞ DÀI 1,25–2,0 (xẹp sâu hơn dáng xìu, hàm hé phì hơi) → về dáng xìu → lắc đầu chán 2,25–2,85. Đuôi ve vẩy
    hai nhịp mỗi vòng, mắt nhắm."""
    k = cfg["k"]
    z = D / 3.0
    # dáng xìu (hằng)
    Pd.move("all2", -4 * k, -5 * k)
    Pd.rot("all3", -6 * k)
    for n, v in (("all4", -2), ("all5", -8), ("all6", -4), ("all7", -10), ("all8", -10)):
        Pd.rot(n, v * k)
    # thở dài: s > 0 hít, s < 0 xẹp
    s = kv(zk([(0, 0), (0.45, 0), (1.15, 1.0), (1.25, 1.0), (1.55, -0.6, "out"), (2.0, -0.8), (2.6, 0), (3.0, 0)], z), t)
    Pd.move("all2", 0.0, (6.0 if s > 0 else 5.0) * s * k)
    Pd.rot("all3", 5.0 * s * k)
    Pd.rot("all5", 2.0 * s * k)
    Pd.rot("all7", 3.0 * s * k)
    Pd.rot("all8", 6.0 * s * k)
    Pd.rot("all13", kv(zk([(0, 0), (1.28, 0), (1.40, -7, "out"), (1.70, -5), (1.95, 0), (3.0, 0)], z), t))
    # sụt sịt: hai cú giật đầu nhỏ
    for t0 in (0.15 * z, 0.30 * z):
        u = (t - t0) / 0.1
        if 0 < u < 1:
            Pd.rot("all8", 3.0 * k * math.sin(math.pi * u) * (1 - u))
    # lắc đầu chán
    a0, a1 = 2.25 * z, 2.85 * z
    if a0 < t < a1:
        e = math.sin(math.pi * (t - a0) / (a1 - a0))
        w = math.sin(2 * math.pi * (t - a0) / ((a1 - a0) / 2))
        Pd.rot("all8", 4.0 * k * e * w)
        Pd.rot("all7", -1.5 * k * e * w)
    # cánh khép rủ, nhích theo hơi thở
    Pd.canh("khep", 0.6 - 0.08 * s)
    # đuôi rủ + ve vẩy hai nhịp mỗi vòng
    ph = 2 * math.pi * t / (D / 2)
    Pd.rot("all9", -7 * k + 1.5 * math.sin(ph))                   # (all9 âm = nhấc gốc đuôi; all12, all185, all18 dương = nhấc ngọn)
    Pd.rot("all12", 4.0 + 2.5 * math.sin(ph - 0.7))
    Pd.rot("all185", 10.0 + 5.0 * math.sin(ph - 1.4))
    Pd.rot("all16", 1.5 * math.sin(ph + 1.0))
    Pd.rot("all18", 3.0 + 5.0 * math.sin(ph + 0.3))


def lose_su_kien(cfg, D):
    z = D / 3.0
    return [(1.28 * z, "tho_dai", "")]


# ---------------------------------------------------------------- nướng → clip .atomik
def nuong(rig, ten, cfg, bao=None):
    """trả (clip dict, danh sách L từng khung)."""
    D = cfg[ten]
    n = int(round(D * FPS))
    ts = np.arange(n + 1) / FPS
    ts[-1] = D
    Lb = []
    for i, t in enumerate(ts):
        L = rig.L0.copy()
        L[rig.song] = rig.mau(rig.ci_idle, (t * rig.Di / D) % rig.Di if i < n else 0.0)[rig.song]
        Lb.append(L)
    Wb = [rig.world(L) for L in Lb]
    fn = win_dien if ten == "win" else lose_dien
    L1 = []
    for i, t in enumerate(ts):
        L = Lb[i].copy()
        fn(rig, Dang(rig, L), float(t), D, cfg)
        L1.append(L)
    if ten == "lose":                                              # bờm rủ theo trọng lực (dáng nền idle 0)
        # chặn 7°: rủ 18° thì gốc mảnh bờm cạnh sừng xoay lòi khỏi chỗ bị sừng / đầu che, lộ mép cắt thẳng (soi cận dạng 1, 2)
        bom = [i for i, b in enumerate(rig.J["bones"]) if b["name"].startswith("maofa")]
        for L in L1:
            Dang(rig, L).ru(bom, 0.10 * cfg["k"], rig.W0, chan=7.0)
    W1 = [rig.world(L) for L in L1]
    ap_tre(rig, ts, D, Wb, W1, L1, nhom_tre(rig), lap=True, dau_cuoi=(0.12 if ten == "win" else 0.0))
    for i in range(len(ts)):
        if bao is not None:
            bao["_t"] = f"{ten} {ts[i]:.2f}"
        ik_chan(rig, L1[i], Wb[i], bao)
    if ten == "win":                                               # khung cuối = khung đầu (= idle 0)
        L1[-1] = L1[0].copy()
    else:
        L1[-1] = L1[0].copy()
    return lam_clip(rig, ten, ts, L1, cfg), L1


def lam_clip(rig, ten, ts, Ls, cfg):
    D = float(ts[-1])
    Ls = np.array(Ls)                                              # (khung, xương, 5)
    tls = []
    for j in rig.own:
        s = rig.setup[j]
        rot = np.degrees(np.unwrap(np.radians(Ls[:, j, 2] - s[2])))
        xy = Ls[:, j, 0:2] - s[0:2]
        sc = Ls[:, j, 3:5] / np.where(np.abs(s[3:5]) < 1e-9, 1.0, s[3:5])
        if np.abs(rot).max() > 0.01:
            idx = rdp(ts, rot, TOL["rot"])
            tls.append({"bone": int(j), "type": 0, "keys": A.rot_keys([(ts[i], rot[i]) for i in idx])})
        if np.abs(xy).max() > 0.01:
            idx = rdp(ts, xy, TOL["xy"])
            tls.append({"bone": int(j), "type": 1, "keys": A.xy_keys([(ts[i], xy[i, 0], xy[i, 1]) for i in idx])})
        if np.abs(sc - 1).max() > 0.0005:
            idx = rdp(ts, sc, TOL["sc"])
            tls.append({"bone": int(j), "type": 2, "keys": A.xy_keys([(ts[i], sc[i, 0], sc[i, 1]) for i in idx])})
    sk, sa = [], []
    # đầu há (dạng 1 / 2)
    if rig.dau_ha:
        mo = []
        for L in Ls:
            W = rig.world(L)
            mo.append(wrap(rig.goc_ham(W) - rig.g_ham0) < -HA_DO)
        for s_, (a_ng, a_ha) in rig.dau_ha.items():
            times, atts = [], []
            for t, m in zip(ts, mo):
                a = a_ha if m else a_ng
                if not atts or a != atts[-1]:
                    times.append(round(float(t), 4))
                    atts.append(int(a))
            if len(atts) > 1:
                sk.append({"slot": int(s_), "times": times, "atts": atts})
    # mắt nhắm (lose)
    if ten == "lose":
        s_, a_ = rig.biyan
        sk.append({"slot": int(s_), "times": [0.0], "atts": [int(a_)]})
        sa.append({"slot": int(s_), "keys": A.rot_keys([(0.0, 1.0), (D, 1.0)])})
    ev = [{"t": round(float(t), 3), "name": e, "s": s} for t, e, s in (win_su_kien(cfg, D) if ten == "win" else lose_su_kien(cfg, D))]
    return {"name": ten, "dur": round(D, 4), "tls": tls, "sk": sk, "sa": sa, "ev": ev}


def them_clip(J, dang, bao=None):
    """thêm / thay win + lose trong J (dict .atomik). dang: "d1" | "d2" | "3"."""
    cfg = CFG[dang]
    J["anims"] = [a for a in J["anims"] if a["name"] not in ("win", "lose")]
    rig = Rig(J)
    out = []
    for ten in ("win", "lose"):
        c, _ = nuong(rig, ten, cfg, bao)
        out.append(c)
    J["anims"] += out
    return J


# ---------------------------------------------------------------- lệnh
def file_game(dang):
    return os.path.join(FORMS, DANG[dang], DANG[dang] + ".atomik")


def file_dung(dang):
    return os.path.join(TT, "dung", DANG[dang], DANG[dang] + ".atomik")


def dung(dang):
    ver, js, png = G.doc(file_game(dang))
    bao = {}
    them_clip(js, dang, bao)
    p = file_dung(dang)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    G.ghi(p, ver, js, png)
    for c in js["anims"][-2:]:
        nk = sum(len(tl["keys"]) // (7 if tl["type"] == 0 else 12) for tl in c["tls"])
        print(f"  {DANG[dang]} {c['name']}: {c['dur']:.2f} s, {len(c['tls'])} kênh, {nk} khoá, sự kiện {[(e['t'], e['name']) for e in c['ev']]}")
    if bao:
        print("  IK không với tới đích (đơn vị lớn nhất, lúc):", {k: v for k, v in bao.items() if k != "_t"})
    print(f"  → {p} ({os.path.getsize(p) // 1024} KB; file game {os.path.getsize(file_game(dang)) // 1024} KB)")


def ghep(dang):
    import subprocess
    ra = os.path.join(TT, "ra", DANG[dang] + ".atomik")
    r = subprocess.run([sys.executable, "-I", os.path.join(TT, "ghep_clip.py"), file_game(dang), file_dung(dang), ra, "win", "lose"])
    if r.returncode:
        raise SystemExit("ghép lỗi")


# ---------------------------------------------------------------- kiểm + GIF + tờ khung
BG_GIF = (214, 214, 214)
BG_TO = (204, 204, 204)
FONT = "C:/Windows/Fonts/arial.ttf"


def _cat_chung(ims, bg, le):
    x0 = y0 = 10 ** 9
    x1 = y1 = -1
    for im in ims:
        a = np.abs(np.asarray(im, np.int16) - np.array(bg, np.int16)).sum(2) > 12
        ys, xs = np.nonzero(a)
        if len(xs):
            x0, x1, y0, y1 = min(x0, xs.min()), max(x1, xs.max()), min(y0, ys.min()), max(y1, ys.max())
    W, H = ims[0].size
    b = (max(0, x0 - le), max(0, y0 - le), min(W, x1 + le + 1), min(H, y1 + le + 1))
    return [im.crop(b) for im in ims]


def ve(J, img, ten, dang, xem, cao_gif=300, cao_to=230):
    """GIF tốc độ thật (25 khung/giây, nền xám nhạt) + tờ 12 khung t = i·D/12, giờ dưới khung, sự kiện (đỏ, kèm giờ thật) dưới khung gần nhất."""
    ci = A.clip(J, ten)
    c = J["anims"][ci]
    D = c["dur"]
    an = {i for i, s in enumerate(J["slots"]) if s.get("fade", 0) >= 1}
    only = [i for i in range(len(J["slots"])) if i not in an]
    fps = 25
    n = int(round(D * fps))
    ts = [i / fps for i in range(n)]
    t12 = [i * D / 12 for i in range(12)]
    Ps = {t: A.Pose(J).at(ci, t) for t in ts + t12}
    bs = []
    for P in Ps.values():
        V = np.vstack([V for s, a, V, al in P.items() if al > 0.05 and s not in an])
        bs.append((V[:, 0].min(), V[:, 1].min(), V[:, 0].max(), V[:, 1].max()))
    bs = np.array(bs)
    h = J["game"]["height"]
    pad = 0.04 * h
    box = (bs[:, 0].min() - pad, bs[:, 1].min() - pad, bs[:, 2].max() + pad, bs[:, 3].max() + pad)
    frames = [A.render(J, img, Ps[t], box, cao_gif / h, bg=BG_GIF, ss=2, only=only).convert("RGB") for t in ts]
    frames = _cat_chung(frames, BG_GIF, 10)
    os.makedirs(xem, exist_ok=True)
    gif = os.path.join(xem, f"{DANG[dang]}_{ten}.gif")
    frames[0].save(gif, save_all=True, append_images=frames[1:], duration=1000 // fps, loop=0, optimize=False, disposal=1)
    ev = [(e["t"], e["name"]) for e in c.get("ev", [])]
    cells = [A.render(J, img, Ps[t], box, cao_to / h, bg=BG_TO, ss=2, only=only).convert("RGB") for t in t12]
    cells = _cat_chung(cells, BG_TO, 8)
    cw, chh = cells[0].size
    lab = 44
    font = ImageFont.truetype(FONT, 13)
    sheet = Image.new("RGB", (cw * 6, (chh + lab) * 2), BG_TO)
    d = ImageDraw.Draw(sheet)
    gan = {}
    for te, e in ev:
        q = min(range(12), key=lambda i: abs(t12[i] - te))
        gan.setdefault(q, []).append(f"{e} {te:.2f}s")
    for q, (t, im) in enumerate(zip(t12, cells)):
        x, y = (q % 6) * cw, (q // 6) * (chh + lab)
        sheet.paste(im, (x, y))
        d.text((x + 4, y + chh + 4), f"{ten} {t:.2f}s", fill=(20, 20, 20), font=font)
        if q in gan:
            d.text((x + 4, y + chh + 21), ", ".join(gan[q]), fill=(170, 0, 0), font=font)
    for q in range(1, 6):
        d.line([(q * cw, 0), (q * cw, sheet.height)], fill=(150, 150, 150))
    png = os.path.join(xem, f"{DANG[dang]}_{ten}.png")
    sheet.save(png)
    return gif, png, len(frames)


def day_thay(J, img, P, an):
    """điểm thấp nhất THẤY ĐƯỢC (lấy mẫu 7 điểm mỗi tam giác, alpha atlas > 128) và slot của nó."""
    H, W = img.shape[:2]
    best = (1e9, "")
    ws = np.array([(1 / 3, 1 / 3, 1 / 3), (0.7, 0.15, 0.15), (0.15, 0.7, 0.15), (0.15, 0.15, 0.7), (0.45, 0.45, 0.1), (0.45, 0.1, 0.45),
                   (0.1, 0.45, 0.45)])
    for s, a, V, al in P.items():
        if s in an or al < 0.3:
            continue
        uv = A.uv_px(J, img, a)
        tr = np.array(J["atts"][a]["tris"]).reshape(-1, 3)
        U = np.einsum("kj,tjd->tkd", ws, uv[tr]).reshape(-1, 2)
        Q = np.einsum("kj,tjd->tkd", ws, V[tr]).reshape(-1, 2)
        ok = img[np.clip(U[:, 1].astype(int), 0, H - 1), np.clip(U[:, 0].astype(int), 0, W - 1), 3] > 128
        if ok.any():
            m = float(Q[ok, 1].min())
            if m < best[0]:
                best = (m, J["slots"][s]["name"])
    return best


def _dinh(P, an):
    return {s: V for s, a, V, al in P.items() if s not in an}


def kiem(dang, path, xem, chi_so=False):
    J, img, _ = A.load(path)
    Jg, _, _ = A.load(file_game(dang))
    B = A.bi(J)
    an = {i for i, s in enumerate(J["slots"]) if s.get("fade", 0) >= 1}
    own = [i for i, b in enumerate(J["bones"]) if not b["name"].startswith("n_")]
    h = J["game"]["height"]
    print(f"== {DANG[dang]} (cao {h})")
    Pg = A.Pose(Jg).at(A.clip(Jg, "idle"), 0.0)
    Vg = _dinh(Pg, an)
    rig = Rig(J)
    for ten in ("win", "lose"):
        ci = A.clip(J, ten)
        D = J["anims"][ci]["dur"]
        P0, P1 = A.Pose(J).at(ci, 0.0), A.Pose(J).at(ci, D)
        V0, V1 = _dinh(P0, an), _dinh(P1, an)
        noi = max(float(np.abs(V0[s] - V1[s]).max()) for s in V0 if s in V1)
        msg = f"  {ten} {D:.2f} s: nối vòng đầu↔cuối lệch {noi:.3f} đơn vị"
        if ten == "win":
            dg = max(float(np.abs(V0[s] - Vg[s]).max()) for s in V0 if s in Vg)
            msg += f"; khung 0 ↔ idle 0 file game lệch {dg:.3f}"
        print(msg)
        # góc nhảy 60 khung/giây + IK + giãn cổ + bao
        ts = np.arange(0, D + 1e-6, 1 / 60)
        prev = None
        nhay = (0.0, "", 0.0)
        ik_lech = {}
        co = [B[n] for n in ("all3", "all4", "all5", "all6", "all7", "all8")]
        P = A.Pose(J)
        P.at(rig.ci_idle, 0.0)
        co0 = np.hypot(*(np.diff(np.array([P.w[i][4:6] for i in co]), axis=0).T))
        gian = 0.0
        bx = [1e9, 1e9, -1e9, -1e9]
        ham = []
        bay = 0.0
        for t in ts:
            P.at(ci, float(t))
            g = goc_w(P.w[own])
            if prev is not None:
                d = np.abs(wrap(g - prev))
                j = int(d.argmax())
                if d[j] > nhay[0]:
                    nhay = (float(d[j]), J["bones"][own[j]]["name"], float(t))
            prev = g
            for th, sh, tg in CHAN2:
                Mb = np.array([[P.w[B[sh]][0], P.w[B[sh]][1], P.w[B[sh]][4]], [P.w[B[sh]][2], P.w[B[sh]][3], P.w[B[sh]][5]], [0, 0, 1.0]])
                p = (np.linalg.inv(Mb) @ np.array([P.w[B[tg]][4], P.w[B[tg]][5], 1.0]))[:2]
                ik_lech.setdefault(tg, []).append(p)
            cc = np.hypot(*(np.diff(np.array([P.w[i][4:6] for i in co]), axis=0).T))
            gian = max(gian, float(np.max(np.abs(cc / np.maximum(co0, 1e-6) - 1))))
            V = np.vstack([V for s, a, V, al in P.items() if al > 0.05 and s not in an])
            bx = [min(bx[0], V[:, 0].min()), min(bx[1], V[:, 1].min()), max(bx[2], V[:, 0].max()), max(bx[3], V[:, 1].max())]
            ham.append(wrap(rig.goc_ham(P.w) - rig.g_ham0))
            # bàn chân sau bám đất (đứng tại chỗ): dời lớn nhất của target2 / target4
            bay = max(bay, float(np.hypot(*(P.w[B["target2"]][4:6] - Pg.w[B["target2"]][4:6]))))
        lech = {k: float(np.ptp(np.array(v), axis=0).max()) for k, v in ik_lech.items()}
        d0 = day_thay(J, img, Pg, an)
        dd = min((day_thay(J, img, A.Pose(J).at(ci, float(t)), an) + (float(t),) for t in np.arange(0, D, D / 24)), key=lambda x: x[0])
        print(f"    đáy THẤY ĐƯỢC thấp nhất {dd[0]:.1f} ({dd[1]} ở {dd[2]:.2f} s); idle 0: {d0[0]:.1f} ({d0[1]})")
        print(f"    góc nhảy lớn nhất giữa hai khung 60/s: {nhay[0]:.1f}° ({nhay[1]} ở {nhay[2]:.2f} s)")
        print(f"    đích IK trong hệ xương cẳng dao động (đơn vị): " + ", ".join(f"{k} {v:.1f}" for k, v in lech.items()))
        print(f"    đoạn cổ (all3→all8) giãn / co lớn nhất so với idle: {gian * 100:.1f} %; hàm há lớn nhất {min(ham):.0f}° (âm = há)")
        print(f"    khung bao: rộng {bx[2] - bx[0]:.0f}, cao {bx[3] - bx[1]:.0f} (rộng / chiều cao game {(bx[2] - bx[0]) / h:.2f}); "
              f"đáy thấp nhất {bx[1]:.1f} (idle 0: {min(V[:, 1].min() for V in Vg.values()):.1f}); chân sau dời {bay:.2f}")
        if not chi_so:
            gif, png, nf = ve(J, img, ten, dang, xem)
            print(f"    {gif} ({nf} khung) | {png}")


def main(a):
    sys.stdout.reconfigure(encoding="utf-8")
    lenh = a[0] if a else "dung"
    nop = "--nop" in a
    chi_so = "--chi-so" in a
    f = a[a.index("--file") + 1] if "--file" in a else None
    ds = [x for x in a[1:] if x in DANG] or list(DANG)
    for d in ds:
        if lenh == "dung":
            dung(d)
        elif lenh == "ghep":
            ghep(d)
        elif lenh == "kiem":
            path = f or (os.path.join(TT, "ra", DANG[d] + ".atomik") if nop else file_dung(d))
            xem = os.path.join(TT, "xem") if nop else os.path.join(TT, "dung", "xem")
            kiem(d, path, xem, chi_so)
        else:
            raise SystemExit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])

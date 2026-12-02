# -*- coding: utf-8 -*-
"""Animation banner "Cầu Gai cưỡi bọ" (cuoi_bo, 30 khung/giây): intro (bọ lao vào, đáp đất, không lặp) + loop (lặp khít).
Chép khung từ ../../atom/hoat_anh.py (bản mẫu Tí Tách).

Cách làm: mỗi kênh là một hàm theo giờ; loop tuần hoàn chu kỳ L = NC x LB; intro(t) = loop(t - D) + lệch_vào(t), lệch_vào về 0
hẳn trước 1,9 s nên cuối intro trùng đầu loop. Lấy mẫu mỗi 1/15 s (cánh rung, đoạn đáp đất mỗi 1/30 s); anim.reduce bỏ khoá thừa.

Nhịp: bọ phi chu kỳ PG = 0,6 s (nhún, chồm chúi, chân cào luân phiên); cánh màng rung 0,1 s; thòng lọng quay 0,7 s; cánh hoa phấp
phới 0,35 s; cỏ gợn 1,4 s. Mỗi chu kỳ LB = 4,2 s có một điểm phá nhịp ở 2,45–3,4 s: chu kỳ 0 và 2 bọ chồm lên rồi dậm xuống
(bụi + lá bùng, tướng bị hất lên, gầm, sự kiện `dam`); chu kỳ 1 bọ hất sừng khịt mũi (sự kiện `khit`); chu kỳ 3 yên (đoạn này
nằm dưới intro). Loop = 4 chu kỳ (16,8 s) cho mây trôi chậm đi hết đường trong một vòng.

Hạt (lá thu bay ngang, cánh hoa rụng từ vương miện, bụi chân bọ, bụi / lá bùng lúc dậm): lịch phát của loop chia đều M lần / chu kỳ,
slot = j mod N (đời < N.dt), hạt vắt qua mốc L nối sang đầu vòng; intro dùng đúng lịch đó dời theo D.

    py -3 -I ArtGen/Hud/sanh_v4/banner_tien_la/atom/hoat_anh.py
"""
import json
import math
import os
import random
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rig  # noqa: E402

LB = 4.2
NC = 4
L = LB * NC
D = 2.4
TC = 0.62  # bọ đáp đất ở intro
FPS = 30
TSX = [os.path.join(rig.ATOM_DIR, "node_modules", "tsx", "dist", "cli.mjs")]
TAU = 2 * math.pi
PG = 0.6
W_G = TAU / PG
W_BUZZ = TAU / 0.1
W_LASSO = TAU / 0.7
W_F = TAU / 0.35
W_CO = TAU / 1.4

BUCK = [1.0, 0.0, 0.8, 0.0]   # sức chồm-dậm từng chu kỳ
SNORT = [0.0, 1.0, 0.0, 0.0]  # hất sừng khịt mũi
T_SLAM = 3.0                  # giờ dậm trong chu kỳ
CLOSE, OPEN = 12.0, 8.0       # răng trượt vào (khép, tới đây thì lật sang ảnh miệng ngậm) / ra (há thêm), px rig
STRETCH_H = 89.0              # nửa chiều cao thân tướng (px rig): tâm giãn
M_NGAM = 0.8                  # độ khép từ đây trở lên: hiện ảnh miệng ngậm (răng cắn khít)
CHOMPS = {0: [0.95, 1.27], 1: [0.7, 1.9], 2: [1.45, 1.75], 3: [0.85]}
BLINKS = {0: [1.55], 1: [0.5, 0.82], 2: [3.75], 3: [1.25]}


def world(anim, ts, bones):
    ts = sorted(set(round(t, 4) for t in ts))
    out = {}
    for i in range(0, len(ts), 200):
        part = ts[i:i + 200]
        r = subprocess.run([rig.NODE] + TSX + ["cong_cu.mts", "world", anim, ",".join(f"{t:.4f}" for t in part), ",".join(bones)],
                           cwd=HERE, capture_output=True, text=True, encoding="utf-8", env=rig.ENV)
        if r.returncode:
            print(r.stderr)
            raise SystemExit("world lỗi")
        for k, v in json.loads(r.stdout).items():
            out[round(float(k), 4)] = v
    return out


# ---------------------------------------------------------------- hàm tiện
def bump(t, c, w):
    return math.exp(-((t - c) / w) ** 2)


def smooth(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def ease_out(x, p=3):
    x = min(1.0, max(0.0, x))
    return 1 - (1 - x) ** p


def keys_lerp(t, pts):
    if t <= pts[0][0]:
        return pts[0][1]
    for (t0, v0), (t1, v1) in zip(pts, pts[1:]):
        if t <= t1:
            return v0 + (v1 - v0) * smooth((t - t0) / (t1 - t0))
    return pts[-1][1]


def lerp(a, b, u):
    return a + (b - a) * u


def cyc_of(t):
    t = t % L
    return int(t // LB) % NC, t % LB


# ---------------------------------------------------------------- kênh của loop (tuần hoàn L)
def buck_y(tb):
    return 9 * bump(tb, 2.76, 0.13) - 10 * bump(tb, T_SLAM, 0.055) + 1.5 * bump(tb, 3.16, 0.08)


def bo_y(t):
    c, tb = cyc_of(t)
    return 3 * math.sin(W_G * t) + BUCK[c] * buck_y(tb) + SNORT[c] * (4 * bump(tb, 2.7, 0.12) - 3 * bump(tb, 2.95, 0.07))


def hero_y(t):
    """nảy riêng của tướng trên lưng bọ (trễ sau nhịp bọ + bị hất lên khi dậm)"""
    c, tb = cyc_of(t)
    pop = keys_lerp(tb, [(2.9, 0), (T_SLAM + 0.02, -5), (3.16, 3), (3.32, 0.5), (3.44, -2), (3.62, 0)])
    # bọ chồm lên thì tướng thụp người ghì xuống (bù độ nhấc, ngọn vương miện không chạm viền trên khung)
    crouch = -8.5 * bump(tb, 2.76, 0.14)
    return 2.5 * math.sin(W_G * (t - 0.09)) + BUCK[c] * (pop + crouch) + SNORT[c] * (0.35 * pop - 3.5 * bump(tb, 2.7, 0.12))


def seat_y(t):
    return bo_y(t) + hero_y(t)


def seat_ay(t, h=1 / 60):
    return (seat_y(t + h) - 2 * seat_y(t) + seat_y(t - h)) / (h * h)


AY_MAX = max(abs(seat_ay(k / 120)) for k in range(int(L * 120)))


def mouth(t):
    """độ khép miệng: + khép (răng trượt vào), - há thêm; tướng vẽ sẵn đang há to"""
    c, tb = cyc_of(t)
    m = 0.16 * math.sin(W_G * t - 2.0)
    for ct in CHOMPS[c]:
        m += 1.05 * bump(tb, ct, 0.065)
    if BUCK[c]:
        m += BUCK[c] * (1.0 * bump(tb, T_SLAM - 0.01, 0.05) - 1.15 * keys_lerp(tb, [(3.05, 0), (3.16, 1), (3.55, 1), (3.8, 0)]))
    if SNORT[c]:
        m += 0.8 * bump(tb, 2.62, 0.06) - 0.6 * keys_lerp(tb, [(2.7, 0), (2.8, 1), (3.1, 1), (3.3, 0)])
    return max(-1.2, min(1.05, m))


def teeth(m):
    d = m * (CLOSE if m > 0 else OPEN)
    return (0.0, -d), (0.0, d)


def loop_ch(t):
    c, tb = cyc_of(t)
    B, S = BUCK[c], SNORT[c]
    ch = {}
    g = W_G * t
    # bọ: nhún theo nhịp phi, trôi tới lùi chậm; chồm lên (mũi ngóc) rồi dậm chúi xuống
    ch["bo.translate"] = (5 * math.sin(TAU * t / LB) + B * 8 * bump(tb, 3.05, 0.15), bo_y(t))
    rear = keys_lerp(tb, [(2.42, 0), (2.76, 8), (2.88, 7.5), (T_SLAM, -3.5), (3.13, 1.4), (3.36, 0)])
    ch["bo_than.rotate"] = 2.0 * math.sin(g + 1.3) + B * rear + S * 0.25 * rear
    toss = keys_lerp(tb, [(2.4, 0), (2.6, -6), (2.78, 15), (2.95, -5), (3.14, 2.5), (3.36, 0)])
    nod = keys_lerp(tb, [(2.5, 0), (2.8, -7), (T_SLAM, 9), (3.16, -3.5), (3.42, 0)])
    ch["bo_dau.rotate"] = 3.2 * math.sin(g - 0.7) + B * nod + S * toss
    flail = keys_lerp(tb, [(2.45, 0), (2.7, 28), (2.9, 18), (T_SLAM, -14), (3.2, 4), (3.42, 0)])
    ch["chan_gan.rotate"] = 21 * math.sin(g) + B * flail
    ch["chan_xa.rotate"] = 21 * math.sin(g + math.pi) + B * 0.8 * flail
    ch["canh.rotate"] = 6.5 * math.sin(W_BUZZ * t) + B * 14 * bump(tb, 2.8, 0.18) - 4 * math.sin(g)
    ch["canh.scale"] = (1 + 0.07 * math.sin(W_BUZZ * t + 1.4), 1.0)
    # tướng: nảy trễ, nghiêng chống lại cú chồm, nén giãn theo gia tốc (giữ thể tích)
    ch["tuong.rotate"] = 1.8 * math.sin(g - 1.4) - B * 0.75 * rear - S * 0.2 * rear + B * 4 * bump(tb, 3.2, 0.1)
    a = seat_ay(t - 0.05) / AY_MAX
    # nén khi chỗ ngồi ở đáy nhịp phi (gia tốc hướng lên), giãn ở đỉnh; cộng gia tốc thật (cú hất / dậm)
    sx = min(1.05, max(0.9, 1 + 0.03 * math.sin(g - 0.55) - 0.07 * a + 0.008 * math.sin(W_F * t)))
    ch["than.scale"] = (sx, 1 / sx ** 0.9)
    # giãn thì giãn quanh giữa thân (chân lún nhẹ vào mai, đỉnh vương miện không vọt lên viền trên); nén thì chân vẫn bám mai
    # cú hất sau dậm: tướng bị xóc chúi tới rồi bật ngược (theo ngang nhiều hơn theo dọc)
    jolt = B * (9 * bump(tb, 3.06, 0.06) - 7 * bump(tb, 3.22, 0.09))
    ch["tuong.translate"] = (-2.5 * B * bump(tb, 2.8, 0.14) + jolt, hero_y(t) - max(0.0, sx - 1) * STRETCH_H)
    ch["than.rotate"] = 1.4 * math.sin(g - 1.7) + B * 3 * bump(tb, 3.2, 0.1)
    # miệng
    up, lo = teeth(mouth(t))
    ch["rang_tren.translate"] = up
    ch["rang_duoi.translate"] = lo
    # vương miện cánh hoa: phấp phới trong gió (thổi sang trái), ngọn trễ, gió giật lúc dậm
    gust = B * 12 * bump(tb, 3.12, 0.13) + S * 6 * bump(tb, 2.85, 0.12)
    ch["hoa_goc.rotate"] = 1.5 * math.sin(W_F * t) + 2.5 * a
    ch["hoa_l.rotate"] = 6.5 * math.sin(W_F * (t - 0.05)) + gust + 2 * a
    ch["hoa_t.rotate"] = 5 * math.sin(W_F * (t - 0.1) + 0.6) - 1.5 + gust * 0.35 + 1 * a
    ch["hoa_r.rotate"] = 4 * math.sin(W_F * (t - 0.15) + 1.3) - 1 + gust * 0.3 + 0.8 * a
    # tay giơ quay thòng lọng; thòng lọng xoay + co dãn giả vòng quay; tay nắm cương giật theo đầu bọ
    swing = keys_lerp(tb, [(2.5, 0), (2.8, -14), (3.06, 18), (3.3, -5), (3.5, 0)])
    ch["vai_trai.rotate"] = 8 * math.sin(W_LASSO * t) + B * swing
    ch["thong_long.rotate"] = 11 * math.sin(W_LASSO * t - 1.0) + B * 0.8 * swing
    ch["thong_long.scale"] = (1 + 0.08 * math.sin(W_LASSO * t - 0.4), 1 - 0.07 * math.sin(W_LASSO * t - 0.4))
    tug = keys_lerp(tb, [(2.55, 0), (2.8, -11), (3.02, 7), (3.3, 0)])
    ch["vai_phai.rotate"] = 3.5 * math.sin(g - 0.8) + B * tug + S * 0.6 * tug
    # cỏ gợn: sóng gió chạy sang trái
    for k in range(len(rig.CO_X)):
        ch[f"co{k + 1}.rotate"] = 3.5 * math.sin(W_CO * t + k * 0.8)
    return ch


# ---------------------------------------------------------------- lệch vào của intro
def intro_off(t):
    o = {}
    if t < TC:
        u = t / TC
        x = -1050 + 1080 * ease_out(u, 2.0)
        y = -32 * u * u + 20 * u + 12
    else:
        x = keys_lerp(t, [(TC, 30), (TC + 0.25, -10), (TC + 0.5, 4), (TC + 0.75, 0)])
        y = keys_lerp(t, [(TC, 0), (TC + 0.06, -17), (TC + 0.2, 3), (TC + 0.38, -2), (TC + 0.55, 0)])
    o["bo.translate"] = (x, y)
    o["bo_than.rotate"] = keys_lerp(t, [(0, 12), (TC - 0.12, 8), (TC, -2), (TC + 0.06, -7), (TC + 0.22, 4), (TC + 0.42, -1.5), (TC + 0.62, 0)])
    o["bo_dau.rotate"] = keys_lerp(t, [(0, 9), (TC - 0.05, 5), (TC + 0.04, -6), (TC + 0.16, 11), (TC + 0.34, -3), (TC + 0.6, 0)])
    o["chan_gan.rotate"] = keys_lerp(t, [(0, 32), (TC - 0.08, 24), (TC + 0.02, -18), (TC + 0.2, 8), (TC + 0.45, 0)])
    o["chan_xa.rotate"] = keys_lerp(t, [(0, 22), (TC - 0.06, 30), (TC + 0.03, -12), (TC + 0.24, 6), (TC + 0.5, 0)])
    o["canh.rotate"] = keys_lerp(t, [(0, 22), (TC - 0.05, 18), (TC + 0.1, -8), (TC + 0.35, 3), (TC + 0.6, 0)])
    # tướng: bay thì ghì người (thấp, giãn), đáp thì nén mạnh, bị hất bật lên, đáp lần hai, êm
    o["tuong.translate"] = (keys_lerp(t, [(0, -6), (TC, -6), (TC + 0.2, 4), (TC + 0.5, 0)]),
                            keys_lerp(t, [(0, -6), (TC, -6), (TC + 0.04, -15), (TC + 0.24, 5), (TC + 0.44, -6), (TC + 0.62, 2), (TC + 0.82, 0)]))
    o["tuong.rotate"] = keys_lerp(t, [(0, 9), (TC - 0.05, 6), (TC + 0.05, -9), (TC + 0.26, 5), (TC + 0.5, -2), (TC + 0.72, 0)])
    sx = keys_lerp(t, [(0, 1.06), (TC - 0.02, 1.06), (TC + 0.05, 0.8), (TC + 0.2, 1.01), (TC + 0.42, 0.9), (TC + 0.6, 1.03), (TC + 0.8, 1.0)])
    o["than.scale"] = (sx, 1 / sx ** 0.9)
    tx_, ty_ = o["tuong.translate"]
    o["tuong.translate"] = (tx_, ty_ - max(0.0, sx - 1) * STRETCH_H)
    m = keys_lerp(t, [(0, -0.9), (TC - 0.06, -0.9), (TC, 1.0), (TC + 0.12, 1.0), (TC + 0.24, -1.2), (TC + 0.95, -1.2), (TC + 1.25, 0)])
    o["mieng"] = m
    o["hoa_l.rotate"] = keys_lerp(t, [(0, 18), (TC, 16), (TC + 0.08, -10), (TC + 0.3, 14), (TC + 0.55, -4), (TC + 0.85, 0)])
    o["hoa_t.rotate"] = keys_lerp(t, [(0, 4), (TC + 0.03, 3), (TC + 0.12, -9), (TC + 0.34, 4), (TC + 0.6, -3), (TC + 0.9, 0)])
    o["hoa_r.rotate"] = keys_lerp(t, [(0, 10), (TC + 0.06, 9), (TC + 0.16, -6), (TC + 0.38, 7), (TC + 0.65, -2), (TC + 0.95, 0)])
    o["vai_trai.rotate"] = keys_lerp(t, [(0, 12), (TC, 10), (TC + 0.08, -16), (TC + 0.3, 20), (TC + 0.55, -6), (TC + 0.85, 0)])
    o["thong_long.rotate"] = keys_lerp(t, [(0, 16), (TC + 0.04, 14), (TC + 0.14, -18), (TC + 0.36, 16), (TC + 0.62, -5), (TC + 0.9, 0)])
    o["vai_phai.rotate"] = keys_lerp(t, [(0, -8), (TC, -8), (TC + 0.08, 8), (TC + 0.3, -5), (TC + 0.6, 0)])
    return o


def combine(ch, a, b):
    if b is None:
        return a
    prop = ch.split(".")[1]
    if prop == "scale":
        return (a[0] * b[0], a[1] * b[1])
    if isinstance(a, tuple):
        return (a[0] + b[0], a[1] + b[1])
    return a + b


def fmt(v):
    if isinstance(v, tuple):
        return f"{v[0]:.3f},{v[1]:.3f}"
    return f"{v:.3f}"


def ft(t):
    return f"{t:.4f}".rstrip("0").rstrip(".") or "0"


def intro_val(ch, t):
    """giá trị kênh ở intro: loop(t - D) + lệch; miệng tính lại từ độ khép tổng"""
    if ch in ("rang_tren.translate", "rang_duoi.translate"):
        m = mouth(t - D) + intro_off(t).get("mieng", 0.0)
        m = max(-1.25, min(1.05, m))
        up, lo = teeth(m)
        return up if ch.startswith("rang_tren") else lo
    lv = loop_ch(t - D).get(ch)
    ov = intro_off(t).get(ch)
    if lv is None:
        lv = (1.0, 1.0) if ch.endswith("scale") else ((0.0, 0.0) if ch.endswith("translate") else 0.0)
    return combine(ch, lv, ov)


# ---------------------------------------------------------------- khoá xương
FAST = ("canh.rotate", "canh.scale")


def bone_ops():
    out = [f"anim.add intro dur={D} loop=false", f"anim.add loop dur={L} loop=true"]
    for e in ("cham", "gam", "dam", "khit"):
        out.append(f"event.add {e}")
    out.append(f"event intro {TC} cham")
    out.append(f"event intro {ft(TC + 0.24)} gam")
    for k in range(NC):
        if BUCK[k]:
            out.append(f"event loop {ft(k * LB + T_SLAM)} dam")
            out.append(f"event loop {ft(k * LB + 3.14)} gam")
        if SNORT[k]:
            out.append(f"event loop {ft(k * LB + 2.78)} khit")
    chs = list(loop_ch(0).keys())
    for ch in chs:
        step = 30 if ch in FAST else 15
        tl = [k / step for k in range(int(round(L * step)) + 1)]
        out.append(f"key loop {ch} " + " ".join(f"{ft(t)}:{fmt(loop_ch(t)[ch])}" for t in tl))
    ich = list(dict.fromkeys(chs + [k for k in intro_off(0) if k != "mieng"]))
    for ch in ich:
        step = 30 if ch in FAST else 15
        ti = sorted(set([round(k / step, 4) for k in range(int(round(D * step)) + 1)] + [round(k / 30, 4) for k in range(12, 52)] + [TC]))
        out.append(f"key intro {ch} " + " ".join(f"{ft(t)}:{fmt(intro_val(ch, t))}" for t in ti))
    return out


# ---------------------------------------------------------------- hạt
class Track:
    """khoá của một slot hạt trong một clip; mỗi đời một hàm state(tau) -> (x, y, rot, sx, sy, alpha) và một attachment"""

    def __init__(self, bone):
        self.bone = bone
        self.tr, self.rot, self.sc, self.al, self.at = [], [], [], [], []

    def add_life(self, p, t0, clip_dur, wrap):
        life = p["life"]
        n = max(3, int(math.ceil(life / p.get("dt", 0.1))))
        taus = sorted(set([life * k / n for k in range(n + 1)] + [min(0.05, life / 4)]))
        if t0 < 0:  # đời bắt đầu trước đầu clip (lá đang bay sẵn lúc intro mở): cắt ở 0
            taus = sorted(set([-t0] + [q for q in taus if q > -t0]))
        samples = []
        prev = None
        for tau in taus:
            x, y, r, sx, sy, a = p["fn"](tau)
            if prev is not None:
                while r - prev > 180:
                    r -= 360
                while r - prev < -180:
                    r += 360
            prev = r
            samples.append((t0 + tau, (x, y), r, (sx, sy), a))
        segs = [samples]
        if t0 + life > clip_dur + 1e-6:
            tau_c = clip_dur - t0
            x, y, r, sx, sy, a = p["fn"](tau_c)
            before = [s for s in samples if s[0] < clip_dur - 1e-6]
            after = [s for s in samples if s[0] > clip_dur + 1e-6]
            if before:
                pr = before[-1][2]
                while r - pr > 180:
                    r -= 360
                while r - pr < -180:
                    r += 360
            cut = (clip_dur, (x, y), r, (sx, sy), a)
            segs = [before + [cut]]
            if wrap:
                segs.append([(0.0, cut[1], cut[2], cut[3], cut[4])] + [(s[0] - clip_dur, s[1], s[2], s[3], s[4]) for s in after])
        for sg in segs:
            for (t, xy, r, s, a) in sg:
                self.tr.append((t, xy))
                self.rot.append((t, r))
                self.sc.append((t, s))
                self.al.append((t, a))
            ts, te = sg[0][0], sg[-1][0]
            self.at.append((ts, p["att"]))
            if te < clip_dur - 1e-6:
                self.at.append((te, None))
            elif wrap:
                self.at.append((clip_dur, p["att"]))

    def ops(self, anim, clip_dur):
        out = []
        if not self.at:
            return out
        for lst in (self.tr, self.rot, self.sc, self.al, self.at):
            lst.sort(key=lambda q: q[0])

        def dedup(lst):
            res = []
            for q in lst:
                if res and abs(res[-1][0] - q[0]) < 1e-4:
                    res[-1] = q
                else:
                    res.append(q)
            return res

        tr, rot, sc, al, at = map(dedup, (self.tr, self.rot, self.sc, self.al, self.at))
        if at[0][0] > 1e-4:
            at.insert(0, (0.0, None))
            al.insert(0, (0.0, 0.0))
        b = self.bone
        out.append(f"key {anim} {b}.translate " + " ".join(f"{ft(t)}:{v[0]:.1f},{v[1]:.1f}" for t, v in tr))
        out.append(f"key {anim} {b}.rotate " + " ".join(f"{ft(t)}:{v:.1f}" for t, v in rot))
        out.append(f"key {anim} {b}.scale " + " ".join(f"{ft(t)}:{v[0]:.3f},{v[1]:.3f}" for t, v in sc))
        out.append(f"key {anim} {b}.alpha " + " ".join(f"{ft(t)}:{v:.3f}" for t, v in al))
        out.append(f"key {anim} {b}.attachment " + " ".join(f"{ft(t)}:{v or '-'}" for t, v in at))
        return out


def schedule(M, N, life_max, seed, jitter=0.18):
    rng = random.Random(seed)
    dt = LB / M
    assert life_max < N * dt - 0.02, (life_max, N * dt)
    assert (NC * M) % N == 0, (M, N)
    base = [{"t": j * dt + rng.uniform(-jitter, jitter) * dt, **{f"r{k}": rng.random() for k in range(1, 9)}} for j in range(M)]
    out = []
    for k in range(NC):
        for j, e in enumerate(base):
            g = j + k * M
            out.append(dict(e, j=g, slot=g % N, t=(e["t"] + k * LB) % L))
    return out


def fade(tau, life, fin=0.06, fout=0.6, pw=1.4):
    if tau < fin:
        return tau / fin
    f0 = life * fout
    if tau < f0:
        return 1.0
    return max(0.0, 1 - (tau - f0) / (life - f0)) ** pw


def leaf_p(e):
    """lá thu bay ngang từ ngoài mép phải sang trái, chao lượn, lật"""
    x0 = 1190 + 70 * e["r1"]
    if e["j"] % rig.N_LA >= rig.N_LA // 2:
        # lá bay trước tướng: chỉ ở dải dưới / dải trên, không cắt ngang mặt tướng
        y0 = lerp(10, 70, e["r2"] * 2) if e["r2"] < 0.5 else lerp(268, 330, e["r2"] * 2 - 1)
    else:
        y0 = lerp(40, 320, e["r2"])
    vx = -lerp(360, 600, e["r3"])
    life = (x0 + 90) / -vx
    A = lerp(14, 36, e["r4"])
    fq = lerp(0.7, 1.5, e["r5"])
    ph = e["r6"] * TAU
    spin = lerp(-280, -70, e["r7"])
    s = lerp(0.5, 1.0, e["r8"] ** 0.8)
    rot0 = e["r6"] * 360

    def fn(tau):
        x = x0 + vx * tau
        y = y0 + A * math.sin(TAU * fq * tau + ph) - 18 * tau
        flip = math.cos(math.pi * fq * tau + ph)
        sx = s * (0.25 + 0.75 * abs(flip))
        return x, y, rot0 + spin * tau, sx, s, 1.0 if tau > 0.05 else tau / 0.05

    return {"life": life, "fn": fn, "att": rig.LA_IMG[e["j"] % 4], "dt": 0.12}


def petal_p(e, origin):
    """cánh hoa rụng từ vương miện: bay ngược gió sang trái, rơi chậm, chao, mờ dần"""
    ox, oy = origin[0] + lerp(-8, 8, e["r1"]), origin[1] + lerp(-6, 6, e["r2"])
    vx = -lerp(150, 320, e["r3"])
    vy = lerp(20, 110, e["r4"])
    life = lerp(1.5, 2.1, e["r5"])
    s = lerp(0.6, 0.95, e["r6"])
    spin = lerp(-240, 120, e["r7"])
    ph = e["r8"] * TAU

    def fn(tau):
        x = ox + vx * tau
        y = oy + vy * tau - 45 * tau * tau + 9 * math.sin(TAU * 1.3 * tau + ph)
        flip = math.cos(TAU * 0.9 * tau + ph)
        return x, y, e["r1"] * 360 + spin * tau, s * (0.3 + 0.7 * abs(flip)), s, fade(tau, life, 0.05, 0.55)

    return {"life": life, "fn": fn, "att": rig.CV_IMG[e["j"] % 4], "dt": 0.12}


def dust_p(e, origin):
    """bụi chân bọ: phồng lên, bay ngược sang trái, nở to, mờ dần"""
    ox, oy = origin
    vx = -lerp(130, 260, e["r3"])
    vy = lerp(45, 105, e["r4"])
    life = lerp(1.0, 1.4, e["r5"])
    s0 = lerp(0.32, 0.5, e["r6"])
    s1 = s0 * lerp(2.0, 2.6, e["r7"])
    spin = lerp(-40, 40, e["r8"])

    def fn(tau):
        u = tau / life
        x = ox + vx * tau * (1 - 0.25 * u)
        y = oy + vy * tau + 14 * tau * tau
        s = lerp(s0, s1, ease_out(u, 2))
        return x, y, e["r2"] * 30 + spin * tau, s, s * 0.92, 0.95 * fade(tau, life, 0.12, 0.45, 1.2)

    return {"life": life, "fn": fn, "att": rig.BU_IMG[e["j"] % 4], "dt": 0.1}


def burst_dust_p(k, n, origin, rng, power=1.0):
    """bụi bùng lúc dậm: toả ra hai bên + lên, hãm dần (cản không khí), nở to, mờ dần"""
    side = -1 if k % 2 == 0 else 1
    ang = math.radians(lerp(165, 100, (k // 2) / max(1, n // 2 - 1)) if side < 0 else lerp(15, 80, (k // 2) / max(1, n // 2 - 1)))
    sp = lerp(170, 330, rng.random()) * power
    vx, vy = math.cos(ang) * sp, math.sin(ang) * sp * 0.75
    life = lerp(0.9, 1.3, rng.random())
    s0 = lerp(0.4, 0.6, rng.random())
    s1 = s0 * lerp(1.9, 2.5, rng.random())
    ox, oy = origin[0] + lerp(-30, 30, rng.random()), origin[1] + lerp(-6, 10, rng.random())
    kd = 3.2
    img = rig.BU_IMG[k % 4]
    rot0 = rng.uniform(-20, 20)

    def fn(tau):
        q = (1 - math.exp(-kd * tau)) / kd
        x = ox + vx * q
        y = oy + vy * q + 10 * tau
        s = lerp(s0, s1, ease_out(tau / life, 2))
        return x, y, rot0, s, s * 0.9, fade(tau, life, 0.04, 0.35, 1.3)

    return {"life": life, "fn": fn, "att": img, "dt": 0.08}


def burst_bit_p(k, origin, rng, att, up=True):
    """lá / cánh hoa bị hất tung lúc dậm (parabol), xoay, mờ dần"""
    ang = math.radians(lerp(60, 150, rng.random()))
    sp = lerp(260, 430, rng.random())
    vx, vy = math.cos(ang) * sp - 60, math.sin(ang) * sp
    life = lerp(1.0, 1.35, rng.random())
    s = lerp(0.55, 0.85, rng.random())
    spin = rng.uniform(-420, 420)
    ox, oy = origin[0] + rng.uniform(-25, 25), origin[1] + rng.uniform(-8, 8)
    ph = rng.random() * TAU

    def fn(tau):
        x = ox + vx * tau
        y = oy + vy * tau - 0.5 * 700 * tau * tau
        flip = math.cos(TAU * 1.1 * tau + ph)
        return x, y, spin * tau, s * (0.3 + 0.7 * abs(flip)), s, fade(tau, life, 0.04, 0.6)

    return {"life": life, "fn": fn, "att": att, "dt": 0.08}


M_LA, M_CV, M_BU = 10, 3, 14
LIFE_MAX = {"la": 3.8, "cv": 2.1, "bu": 1.4}
HOA_L_LEN = math.hypot(rig.HOA[1][0] - rig.HOA[0][0], rig.HOA[1][1] - rig.HOA[0][1])


def particle_ops():
    out = []
    sched = {"la": schedule(M_LA, rig.N_LA, LIFE_MAX["la"], 31), "cv": schedule(M_CV, rig.N_CV, LIFE_MAX["cv"], 32, 0.3),
             "bu": schedule(M_BU, rig.N_BU, LIFE_MAX["bu"], 33, 0.1)}
    tmin = {"la": -3.9, "cv": TC + 0.1, "bu": TC + 0.04}

    def intro_times(lst, t0):
        res = []
        for e in lst:
            for k in (-1, 0, 1):
                tau = e["t"] + D - L + k * L
                if t0 <= tau < D:
                    res.append((tau, e))
        return res

    intro = {k: intro_times(v, tmin[k]) for k, v in sched.items()}
    # chỗ phát cánh hoa: ngọn xương hoa_l (theo runtime)
    need_loop = sorted(set(round(e["t"], 4) for e in sched["cv"]) |
                       set(round((tau - D) % L, 4) for tau, _ in intro["cv"]))
    need_intro = sorted(set(round(tau, 4) for tau, _ in intro["cv"]))
    wl = world("loop", need_loop, ["hoa_l", "bo"]) if need_loop else {}
    wi = world("intro", need_intro, ["hoa_l", "bo"]) if need_intro else {}

    def crown(wd, t):
        x, y, r = wd[round(t, 4)]["hoa_l"]
        return (x + math.cos(math.radians(r)) * HOA_L_LEN * 0.8, y + math.sin(math.radians(r)) * HOA_L_LEN * 0.8)

    def dust_origin(t, e, anim):
        """bụi bốc lên từ chân bọ (dưới mép cửa sổ), xen kẽ chân sau / chân giữa / chân trước"""
        if anim == "intro":
            bx = intro_val("bo.translate", t)
        else:
            bx = loop_ch(t)["bo.translate"]
        k = e["j"] % 3
        x = [lerp(170, 330, e["r1"]), lerp(380, 520, e["r1"]), lerp(600, 760, e["r1"])][k]
        return (x + bx[0], -lerp(18, 45, e["r2"]) + 0.5 * bx[1])

    for kind in ("la", "cv", "bu"):
        n = {"la": rig.N_LA, "cv": rig.N_CV, "bu": rig.N_BU}[kind]
        # loop
        tracks = [Track(f"{kind}{i}") for i in range(n)]
        for e in sched[kind]:
            t0 = e["t"]
            if kind == "la":
                p = leaf_p(e)
            elif kind == "cv":
                p = petal_p(e, crown(wl, t0))
            else:
                p = dust_p(e, dust_origin(t0, e, "loop"))
            tracks[e["slot"]].add_life(p, t0, L, True)
        for tr in tracks:
            out += tr.ops("loop", L)
        # intro (hạt còn bay tới cuối intro lấy chỗ phát theo loop để khớp đầu loop từng điểm ảnh)
        tracks = [Track(f"{kind}{i}") for i in range(n)]
        for tau, e in intro[kind]:
            tl = (tau - D) % L
            late = tau >= D - LIFE_MAX[kind] - 0.05
            if kind == "la":
                p = leaf_p(e)
            elif kind == "cv":
                p = petal_p(e, crown(wl, tl) if late else crown(wi, tau))
            else:
                p = dust_p(e, dust_origin(tl, e, "loop") if late else dust_origin(tau, e, "intro"))
            tracks[e["slot"]].add_life(p, tau, D, False)
        for tr in tracks:
            out += tr.ops("intro", D)

    # ---- bùng lúc dậm (loop) và lúc đáp (intro): bụi nb, lá / cánh hoa nl
    def bursts(anim, events):
        tr_nb = [Track(f"nb{i}") for i in range(rig.N_NB)]
        tr_nl = [Track(f"nl{i}") for i in range(rig.N_NL)]
        for (t0, power, origin_front, origin_rear, crown_pt, petals, seed) in events:
            rng = random.Random(seed)
            for k in range(rig.N_NB):
                org = origin_front if k < rig.N_NB * 5 // 8 else origin_rear
                p = burst_dust_p(k, rig.N_NB, org, rng, power)
                tr_nb[k].add_life(p, t0 + rng.uniform(0, 0.04), L if anim == "loop" else D, anim == "loop")
            for k in range(rig.N_NL):
                if petals:
                    p = burst_bit_p(k, crown_pt, rng, rig.CV_IMG[k % 4])
                else:
                    p = burst_bit_p(k, origin_front, rng, rig.LA_IMG[k % 4])
                tr_nl[k].add_life(p, t0 + 0.02 + rng.uniform(0, 0.06), L if anim == "loop" else D, anim == "loop")
        res = []
        for tr in tr_nb + tr_nl:
            res += tr.ops(anim, L if anim == "loop" else D)
        return res

    ev = []
    for k in range(NC):
        if BUCK[k]:
            t0 = k * LB + T_SLAM
            bx = loop_ch(t0)["bo.translate"]
            ev.append((t0, BUCK[k], (770 + bx[0], -14 + bx[1]), (250 + bx[0], -22 + bx[1]), None, False, 50 + k))
    out += bursts("loop", ev)
    wt = world("intro", [TC + 0.05], ["hoa_l"])
    cp = crown(wt, TC + 0.05)
    bx = intro_val("bo.translate", TC)
    out += bursts("intro", [(TC, 1.25, (770 + bx[0], -14 + bx[1]), (250 + bx[0], -22 + bx[1]), cp, True, 77)])
    return out


# ---------------------------------------------------------------- mây, chớp mắt bọ
CLOUDS = [("may1", 0.0, 2.0, 0.0), ("may2", L / 2, 1.5, 2.1)]  # (xương, giờ nhảy về, biên độ nhấp nhô, pha)
CLOUD_DX = -1500  # đi hết đường trong một vòng loop: x 1250 -> -250 (khuất hai đầu)


def loop_time(anim, t):
    return (t + L - D) % L if anim == "intro" else t


def blink_keys(t0, closed_hold=2.5 / 30):
    f_ = 1 / 30
    return [(t0, 1), (t0 + f_, 2), (t0 + 2 * f_, 3), (t0 + 2 * f_ + closed_hold, 2), (t0 + 3 * f_ + closed_hold, 1),
            (t0 + 4 * f_ + closed_hold, None)]


def extra_ops():
    out = []
    # mây: trôi ngang sang trái, nhảy về lúc khuất ngoài mép
    for bone, tj, amp, ph in CLOUDS:
        for anim, cd in (("loop", L), ("intro", D)):
            ts = set(round(k * 0.3, 4) for k in range(int(cd / 0.3) + 1)) | {cd}
            jumps = []
            for kk in range(-1, 3):
                tjc = tj + kk * L - ((L - D) if anim == "intro" else 0)
                if 0 < tjc <= cd + 1e-6:  # cả mốc cuối clip: ngay trước mốc ở cuối đường, đúng mốc về chỗ xuất phát
                    jumps.append(tjc)
            for tjc in jumps:
                ts |= {round(tjc - 0.001, 4), round(tjc, 4)}
            pts = []
            for t in sorted(ts):
                if t < 0 or t > cd + 1e-6:
                    continue
                tl = loop_time(anim, t)
                u = ((tl - tj) % L) / L
                if any(abs(t - (tjc - 0.001)) < 1e-6 for tjc in jumps):
                    u = 1.0
                elif any(abs(t - tjc) < 1e-6 for tjc in jumps):
                    u = 0.0
                y = amp * math.sin(TAU * tl / LB + ph)
                pts.append(f"{ft(t)}:{CLOUD_DX * u:.1f},{y:.2f}")
            out.append(f"key {anim} {bone}.translate " + " ".join(pts))
    # chớp mắt bọ (mí lật 3 khung); dậm thì nheo chặt; intro nheo lúc đáp
    keys = [(0.0, None)]
    for c in range(NC):
        for tb in BLINKS[c]:
            keys += blink_keys(c * LB + tb)
        if BUCK[c]:
            keys += blink_keys(c * LB + T_SLAM - 0.04, closed_hold=0.14)
        if SNORT[c]:
            keys += blink_keys(c * LB + 2.7, closed_hold=0.1)
    keys.sort(key=lambda q: q[0])
    out.append("key loop mi_bo.attachment " + " ".join(f"{ft(t)}:{('mi_bo_' + str(v)) if v else '-'}" for t, v in keys))
    keys = [(0.0, None)] + blink_keys(TC - 0.03, closed_hold=0.17)
    out.append("key intro mi_bo.attachment " + " ".join(f"{ft(t)}:{('mi_bo_' + str(v)) if v else '-'}" for t, v in keys))
    # miệng ngậm: lật ảnh răng cắn khít trong những khung độ khép >= M_NGAM (2–3 khung ở mỗi cú đớp, dài hơn lúc nghiến)
    if rig.INFO.get("co_ngam"):
        for anim, cd in (("loop", L), ("intro", D)):
            keys, last = [], "x"
            for k in range(int(round(cd * 30)) + 1):
                t = k / 30
                if anim == "loop":
                    m = mouth(t)
                else:
                    m = mouth(t - D) + intro_off(t).get("mieng", 0.0)
                on = "mieng_ngam" if m >= M_NGAM and t < cd - 1e-6 else None
                if on != last:
                    keys.append(f"{ft(t)}:{on or '-'}")
                    last = on
            out.append(f"key {anim} mieng_ngam.attachment " + " ".join(keys))
    return out


def main():
    os.makedirs(rig.OPS, exist_ok=True)
    p = rig.build()
    rig.reset_project()
    print(rig.atom("do", "-f", p).strip())
    b = bone_ops() + extra_ops()
    p10 = os.path.join(rig.OPS, "10_anim.ops")
    open(p10, "w", encoding="utf-8").write("\n".join(b) + "\n")
    print(rig.atom("do", "-f", p10).strip())
    h = particle_ops()
    p20 = os.path.join(rig.OPS, "20_hat.ops")
    open(p20, "w", encoding="utf-8").write("\n".join(h) + "\n")
    print(rig.atom("do", "-f", p20).strip())
    print(rig.atom("do", "anim.reduce loop tol=0.04; anim.reduce intro tol=0.04").strip())
    print(rig.atom("lint", check=False).strip())
    print(rig.atom("q", "anims").strip())


if __name__ == "__main__":
    main()

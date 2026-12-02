# -*- coding: utf-8 -*-
"""Animation banner "Thiết Tinh trộm ngọc" (30 khung/giây): intro (mở đầu, không lặp) + loop (lặp khít). Chép cách làm từ
../../atom/hoat_anh.py (bản mẫu Lướt sóng).

Mỗi kênh là một hàm theo giờ; loop tuần hoàn chu kỳ L = 3 x 4,2 s; intro(t) = loop(t - D) + lệch_vào(t), lệch về 0 hẳn trước 1,7 s.
Ba chu kỳ của loop:
  0. khoe: tướng nhún lấy đà, nhón lên giơ ngọc, tinh thể xoè, ngọc loé (sự kiện `khoe`), xu lăn xuống;
  1. suýt tỉnh (điểm phá nhịp): rồng hé rồi mở nửa mắt trái nhìn sang (sự kiện `mo_mat`), ngẩng đầu, đuôi giật, dơi bay vụt đi; tướng
     giật mình nén lại rồi đứng im run, tinh thể dựng lên, giọt mồ hôi lăn; rồng nhắm lại, thở phì ba cụm khói; tướng thở phào, chớp đúp;
  2. yên: nhún, chớp, xu lăn (intro nối vào đúng đoạn này).
Rồng thở mỗi chu kỳ (hít 2,4 s, thở ra 1,8 s, phì khói ngáy, sự kiện `ngay`). Intro: tướng trồi vọt khỏi đống vàng giơ ngọc (sự kiện `bung`),
xu + mảnh tinh thể bắn tung, rơi xuống đứng (sự kiện `dap`), ngọc loé (sự kiện `loe`); rồng giật mí, đuôi giật rồi ngủ tiếp.

Hạt (khói, xu lăn, xu bắn, mảnh, lấp lánh) bay parabol / trôi, mờ dần; slot cấp theo lịch không chồng (kể cả chỗ nối vòng).

    py -3 -I ArtGen/Hud/sanh_v4/banner_bo_cap/atom/hoat_anh.py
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
NC = 3
L = LB * NC  # 12,6 s
D = 2.4
FPS = 30
TSX = [os.path.join(rig.ATOM_DIR, "node_modules", "tsx", "dist", "cli.mjs")]
TAU = 2 * math.pi
C_KHOE, C_TINH, C_YEN = 0, 1, 2  # chu kỳ: khoe, suýt tỉnh, yên


def world(anim, ts, bones):
    ts = sorted(set(round(t, 4) for t in ts))
    out = {}
    for i in range(0, len(ts), 200):
        part = ts[i:i + 200]
        r = subprocess.run([rig.NODE] + TSX + ["cong_cu.mts", "world", anim, ",".join(f"{t:.4f}" for t in part), ",".join(bones)],
                           cwd=HERE, capture_output=True, text=True, encoding="utf-8")
        if r.returncode:
            print(r.stderr)
            raise SystemExit("world lỗi")
        for k, v in json.loads(r.stdout).items():
            out[round(float(k), 4)] = v
    return out


# ---------------------------------------------------------------- hàm tiện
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
            u = smooth((t - t0) / (t1 - t0))
            return v0 + (v1 - v0) * u
    return pts[-1][1]


def cdist(t, c, P=L):
    return ((t - c + P / 2) % P) - P / 2


def bumpL(t, c, w):
    """quả chuông Gauss quanh c (giờ trong loop), tuần hoàn chu kỳ L"""
    return math.exp(-(cdist(t, c) / w) ** 2)


def plateau(t, a, b, ri, ro):
    """lên 0 -> 1 quanh a (dài ri), giữ, xuống về 0 quanh b (dài ro); giờ trong loop, a < b, không vắt qua mốc L"""
    return smooth((t - a) / ri) * (1 - smooth((t - b) / ro))


def decay_osc(t, t0, amp, tau, freq, span=1.6):
    d = t - t0
    if d < 0 or d > span:
        return 0.0
    return amp * math.exp(-d / tau) * math.sin(TAU * freq * d)


W_B = TAU / 1.4  # nhịp nhún tướng: 3 nhịp / chu kỳ


def T(c, tb):
    return c * LB + tb


# điểm thời gian của các trò (giờ loop)
K_PEAK = T(C_KHOE, 1.95)
M_OPEN = T(C_TINH, 1.05)  # rồng mở nửa mắt
F_A, F_B = T(C_TINH, 1.1), T(C_TINH, 2.15)  # tướng sợ, đứng im
R_SIGH = T(C_TINH, 2.32)


def breath(t):
    """hơi thở rồng 0..1: hít 0..0,58 chu kỳ, thở ra 0,58..1"""
    u = (t % LB) / LB
    if u < 0.58:
        return smooth(u / 0.58)
    return 1 - smooth((u - 0.58) / 0.42)


def freeze(t):
    return 1 - 0.92 * plateau(t, F_A - 0.04, F_B, 0.06, 0.3)


def fear(t):
    return plateau(t, F_A, F_B, 0.08, 0.25)


def khoe(t):
    return bumpL(t, K_PEAK, 0.22)


# ---------------------------------------------------------------- kênh của loop (tuần hoàn L)
def loop_ch(t):
    t = t % L
    c = {}
    Fz = freeze(t)
    fr = fear(t)
    kh = khoe(t)
    antic = bumpL(t, K_PEAK - 0.27, 0.1)
    flinch = bumpL(t, F_A + 0.02, 0.06)
    sigh = bumpL(t, R_SIGH, 0.09)
    rebound = bumpL(t, R_SIGH + 0.18, 0.1)
    tremble = fr * math.sin(TAU * 15 * t)
    B = math.sin(W_B * t)
    # thân tướng: nhún (thở đắc chí), khoe nhón lên, giật mình nén, đứng run, thở phào
    v = 1 + 0.018 * B * Fz * (1 - kh) + 0.03 * kh - 0.045 * antic - 0.1 * flinch - 0.045 * fr - 0.05 * sigh + 0.03 * rebound         + 0.006 * tremble
    c["than.scale"] = (v, 1 / v ** 0.9)
    c["tinh.translate"] = (1.2 * tremble, 2 * bumpL(t, K_PEAK + 0.02, 0.13) + 3 * flinch)
    settle = decay_osc(t, F_B + 0.05, 5, 0.22, 2.6)  # tinh thể / đầu lắc tắt dần sau khi thở phào
    c["dinh.rotate"] = 1.4 * math.sin(W_B * (t - 0.12)) * Fz - 2.5 * kh + 3.2 * fr + 0.4 * settle
    # mắt trợn khi giật mình (vùng mắt bám cứng xương mat: phóng nhẹ cả mắt lẫn mí)
    em = 1 + 0.1 * fr + 0.08 * flinch
    c["mat.scale"] = (em, em)
    # vương miện: mỗi tinh thể rung trễ riêng (ngọn trễ hơn), khoe xoè ra, sợ dựng đứng xoè rộng
    for i, (A, lag, ph, flare, bris) in enumerate([(2.2, 0.18, 0.0, 4, 4), (1.6, 0.24, 1.1, 0, 0), (2.2, 0.2, 2.3, -4, -4)]):
        c[f"v{i + 1}.rotate"] = A * math.sin(W_B * (t - lag) + ph) * Fz + flare * kh + bris * fr + (1.2 - 0.6 * i) * settle
        c[f"v{i + 1}.translate"] = (0, 2.0 * math.sin(W_B * (t - lag - 0.05)) * Fz - 2 * kh + 1.5 * fr)
    # cánh tinh thể: vỗ khẽ đối xứng (trái hướng trái: lên = âm), khoe vểnh, sợ dựng
    X = 4 * math.sin(W_B * (t - 0.15)) * Fz + 10 * kh + 12 * fr + 0.8 * settle
    c["c_trai.rotate"] = -X
    c["c_phai.rotate"] = X
    Y = 5 * math.sin(W_B * (t - 0.24) + 0.5) * Fz + 6 * kh + 8 * fr
    c["x_trai.rotate"] = -Y
    c["x_phai.rotate"] = Y
    c["duoi_t.rotate"] = 3 * math.sin(W_B * (t - 0.3)) * Fz
    # hồng ngọc: lắc quanh chỗ tay cầm, khoe nghiêng rồi về, sợ kéo sát người
    c["ngoc.rotate"] = 2.2 * math.sin(W_B * (t - 0.12)) * Fz + 6 * bumpL(t, K_PEAK + 0.14, 0.18) - 3 * bumpL(t, K_PEAK - 0.25, 0.1) \
        + 8 * fr + 0.6 * settle
    # rồng: thân phồng xẹp theo hơi thở (gốc dưới bụng), đầu ngẩng / hạ theo, cánh nhỏ khẽ nâng, đuôi đung đưa
    b = breath(t)
    look = plateau(t, M_OPEN - 0.13, T(C_TINH, 2.1), 0.25, 0.3)
    c["than_rong.scale"] = (1 + 0.012 * b, 1 + 0.045 * b)
    c["dau_rong.rotate"] = -1.2 * b - 2.6 * look
    c["dau_rong.translate"] = (0, 2.5 * b)
    c["canh_rong.rotate"] = 3 * b + decay_osc(t, M_OPEN, 8, 0.3, 7, 1.2) + 4 * look
    for i, A in enumerate([0.5, 0.9, 1.5, 2.3, 3.2]):
        flick = 0
        if i >= 3:
            flick = (9 if i == 4 else 6) * bumpL(t, M_OPEN + 0.2, 0.12) - (5 if i == 4 else 3) * bumpL(t, M_OPEN + 0.45, 0.12)
        c[f"duoi_r{i + 1}.rotate"] = A * math.sin(TAU * t / LB - 0.55 * i) + flick
    # giọt mồ hôi: hiện ở chu kỳ suýt tỉnh, lăn xuống má
    u = smooth((t - (F_A + 0.1)) / 1.0) * (1 - smooth((t - (F_A + 1.5)) / 0.2))
    c["mo_hoi.translate"] = (-2 * u, -24 * u)
    return c


# ---------------------------------------------------------------- lệch vào của intro
TB = 0.46  # tướng bắt đầu trồi
TAPEX = 0.78
TLAND = 0.98


def intro_off(t):
    o = {}
    if t < TB:
        y = -370.0
    elif t < TAPEX:
        y = -370 + (8 + 370) * ease_out((t - TB) / (TAPEX - TB), 2.6)
    elif t < TLAND:
        u = (t - TAPEX) / (TLAND - TAPEX)
        y = 8 * (1 - u * u)
    else:
        y = keys_lerp(t, [(TLAND, 0), (1.05, -5), (1.2, 1.5), (1.35, 0)])
    o["tinh.translate"] = (0.0, y)
    v = keys_lerp(t, [(0, 1), (TB, 1), (TB + 0.06, 1.24), (0.68, 1.12), (TAPEX, 0.97), (0.9, 1.07), (TLAND, 0.8), (1.1, 1.1),
                      (1.24, 0.96), (1.38, 1.02), (1.55, 1.0)])
    o["than.scale"] = (v, 1 / v ** 0.9)
    o["dinh.rotate"] = keys_lerp(t, [(0, 0), (TB, 0), (0.55, -4), (0.8, 3), (1.0, -3), (1.2, 2), (1.45, 0)])
    # tinh thể: thu sát người khi chui lên, bung xoè ở đỉnh (vượt rồi về)
    cs = keys_lerp(t, [(0, 0.7), (0.55, 0.7), (0.84, 1.08), (1.0, 0.96), (1.15, 1.02), (1.35, 1.0)])
    trail = keys_lerp(t, [(0, 0), (TB, 0), (0.6, 1), (TAPEX, 0.2), (0.92, -0.5), (1.1, 0.2), (1.3, 0)])  # +: tụt lại sau (xuống)
    for i, s_in in enumerate((1, 0, -1)):
        o[f"v{i + 1}.scale"] = (cs, cs)
        o[f"v{i + 1}.rotate"] = -8 * s_in * (1 - cs) * 3 + 5 * s_in * trail
        o[f"v{i + 1}.translate"] = (0, -16 * (1 - min(cs, 1.0)) / 0.3 - 6 * trail)
    for nm, sg in (("c_trai", -1), ("c_phai", 1), ("x_trai", -1), ("x_phai", 1)):
        o[f"{nm}.scale"] = (cs, cs)
        o[f"{nm}.rotate"] = sg * (-14 * trail - 10 * (1 - min(cs, 1.0)) / 0.3)
    o["ngoc.rotate"] = keys_lerp(t, [(0, -12), (TB, -12), (0.7, -10), (0.86, 8), (1.05, -4), (1.3, 0)])
    sc = keys_lerp(t, [(0, 0.9), (TB, 0.9), (0.84, 1.12), (1.02, 0.97), (1.2, 1.0)])
    o["ngoc.scale"] = (sc, sc)
    # rồng: giật mình nhẹ lúc xu bắn (đầu khẽ giật, đuôi giật, cánh run) rồi ngủ tiếp
    o["dau_rong.rotate"] = -1.6 * math.exp(-((t - 0.66) / 0.09) ** 2)
    o["canh_rong.rotate"] = decay_osc(t, 0.6, 7, 0.25, 7, 1.0)
    o["duoi_r4.rotate"] = 6 * math.exp(-((t - 0.7) / 0.1) ** 2) - 3 * math.exp(-((t - 0.92) / 0.1) ** 2)
    o["duoi_r5.rotate"] = 9 * math.exp(-((t - 0.74) / 0.1) ** 2) - 5 * math.exp(-((t - 0.96) / 0.1) ** 2)
    return o


def combine(ch, a, b):
    prop = ch.split(".")[1]
    if b is None:
        return a
    if prop == "scale":
        return (a[0] * b[0], a[1] * b[1])
    if isinstance(a, tuple):
        return (a[0] + b[0], a[1] + b[1])
    return a + b


def fmt(v):
    if isinstance(v, tuple):
        return f"{v[0]:.3f},{v[1]:.3f}".replace(".000", "")
    return f"{v:.3f}"


def ft(t):
    return f"{t:.4f}".rstrip("0").rstrip(".") or "0"


def default(ch):
    return (1.0, 1.0) if ch.endswith("scale") else ((0.0, 0.0) if ch.endswith("translate") else 0.0)


def bone_ops():
    out = [f"anim.add intro dur={D} loop=false", f"anim.add loop dur={L} loop=true"]
    for e in ("bung", "dap", "loe", "khoe", "mo_mat", "ngay"):
        out.append(f"event.add {e}")
    out += [f"event intro {TB + 0.04} bung", f"event intro {TLAND} dap", f"event intro 1.3 loe", f"event loop {ft(K_PEAK)} khoe",
            f"event loop {ft(M_OPEN)} mo_mat"]
    for k, tb in ((0, 2.62), (1, 2.4), (2, 2.62)):
        out.append(f"event loop {ft(T(k, tb))} ngay")
    tl = [k / 15 for k in range(int(round(L * 15)) + 1)]
    # đoạn giật mình / run cần mẫu dày hơn
    tl = sorted(set([round(x, 4) for x in tl] + [round(T(C_TINH, 1.0) + k / 30, 4) for k in range(0, 50)]))
    chs = list(loop_ch(0).keys())
    for ch in chs:
        pts = " ".join(f"{ft(t)}:{fmt(loop_ch(t)[ch])}" for t in tl)
        out.append(f"key loop {ch} {pts}")
    ti = sorted(set([round(k / 15, 4) for k in range(int(round(D * 15)) + 1)] + [round(k / 30, 4) for k in range(12, 48)]))
    ich = list(dict.fromkeys(chs + list(intro_off(0).keys())))
    for ch in ich:
        vals = []
        for t in ti:
            lv = loop_ch(t - D).get(ch, default(ch))
            ov = intro_off(t).get(ch)
            vals.append(f"{ft(t)}:{fmt(combine(ch, lv, ov))}")
        out.append(f"key intro {ch} {' '.join(vals)}")
    return out


# ---------------------------------------------------------------- hạt
def lerp(a, b, u):
    return a + (b - a) * u


def pos_at(p, tau):
    wob = p.get("wob", 0) * math.sin(TAU * p.get("wf", 1.2) * tau + p.get("wph", 0))
    return p["ox"] + p["vx"] * tau + wob, p["oy"] + p["vy"] * tau - 0.5 * p["g"] * tau * tau


def alpha_at(p, tau):
    life = p["life"]
    fi = p.get("fade_in", 0.04)
    if tau < fi:
        return tau / fi
    f0 = life * p.get("hold", 0.62)
    if tau < f0:
        return 1.0
    return max(0.0, 1 - (tau - f0) / (life - f0)) ** 1.4


def scale_at(p, tau):
    if "skeys" in p:
        return keys_lerp(tau / p["life"], p["skeys"])
    return lerp(p["s0"], p["s1"], tau / p["life"])


def rot_at(p, tau):
    return p.get("r0", 0) + p.get("spin", 0) * tau


def att_at(p, tau):
    """xu lật: đổi mặt / nghiêng theo nhịp lật"""
    if "flip" in p:
        return p["atts"][int(tau / p["flip"]) % len(p["atts"])]
    return p["atts"][0]


class Track:
    """khoá của một slot hạt trong một clip"""

    def __init__(self, bone, slot):
        self.bone, self.slot = bone, slot
        self.tr, self.rot, self.sc, self.al, self.at = [], [], [], [], []

    def add_life(self, p, t0, clip_dur, wrap):
        life = p["life"]
        step = p.get("step", 0.1)
        n = max(2, int(math.ceil(life / step)))
        taus = sorted(set([life * k / n for k in range(n + 1)] + [p.get("fade_in", 0.04), life * p.get("hold", 0.62)]))
        if "flip" in p:
            k = 1
            while k * p["flip"] < life:
                taus.append(k * p["flip"])
                k += 1
            taus = sorted(set(round(x, 5) for x in taus))
        samples = []
        for tau in taus:
            x, y = pos_at(p, tau)
            samples.append((t0 + tau, (x, y), rot_at(p, tau), scale_at(p, tau), alpha_at(p, tau), att_at(p, tau)))
        end = t0 + life
        segs = [samples]
        if end > clip_dur + 1e-6:
            tau_c = clip_dur - t0
            x, y = pos_at(p, tau_c)
            cut = (clip_dur, (x, y), rot_at(p, tau_c), scale_at(p, tau_c), alpha_at(p, tau_c), att_at(p, tau_c))
            before = [s for s in samples if s[0] < clip_dur - 1e-6]
            after = [s for s in samples if s[0] > clip_dur + 1e-6]
            segs = [before + [cut]]
            if wrap:
                segs.append([(0.0,) + cut[1:]] + [(s[0] - clip_dur,) + s[1:] for s in after])
        for sg in segs:
            for (t, xy, r, s, a, at) in sg:
                self.tr.append((t, xy))
                self.rot.append((t, r))
                self.sc.append((t, s))
                self.al.append((t, a))
                self.at.append((t, at))
            te = sg[-1][0]
            if te < clip_dur - 1e-6:
                self.at.append((te + 1e-3, None))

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
        # attachment: chỉ ghi khi đổi
        at2 = []
        for q in at:
            if not at2 or at2[-1][1] != q[1]:
                at2.append(q)
        if at2[0][0] > 1e-4:
            at2.insert(0, (0.0, None))
            al.insert(0, (0.0, 0.0))
        out.append(f"key {anim} {self.bone}.translate " + " ".join(f"{ft(t)}:{v[0]:.1f},{v[1]:.1f}" for t, v in tr))
        out.append(f"key {anim} {self.bone}.rotate " + " ".join(f"{ft(t)}:{v:.1f}" for t, v in rot))
        out.append(f"key {anim} {self.bone}.scale " + " ".join(f"{ft(t)}:{v:.3f},{v:.3f}" for t, v in sc))
        out.append(f"key {anim} {self.slot}.alpha " + " ".join(f"{ft(t)}:{v:.3f}" for t, v in al))
        out.append(f"key {anim} {self.slot}.attachment " + " ".join(f"{ft(t)}:{v or '-'}" for t, v in at2))
        return out


def allocate(events, N, period, wrap=True):
    """cấp slot cho các đời hạt (t0, life) trong một vòng tuần hoàn: slot rảnh = không giao (vòng tròn) với mọi đời đã cấp"""
    occ = [[] for _ in range(N)]

    def clash(a0, a1, b0, b1):
        for k in ((-1, 0, 1) if wrap else (0,)):
            if a0 < b1 + k * period + 0.03 and b0 + k * period < a1 + 0.03:
                return True
        return False

    out = []
    for t0, life in events:
        for s in range(N):
            if not any(clash(t0, t0 + life, b0, b1) for b0, b1 in occ[s]):
                occ[s].append((t0, t0 + life))
                out.append(s)
                break
        else:
            raise SystemExit(f"hết slot: {t0:.2f}")
    return out


# lịch khói ngáy (giờ loop) + cỡ
PUFFS = [(T(0, 2.62), 1.0), (T(0, 2.92), 0.85), (T(1, 2.4), 1.15), (T(1, 2.64), 1.05), (T(1, 2.88), 0.9), (T(2, 2.62), 1.0),
         (T(2, 2.92), 0.85)]
# xu lăn: (giờ loop, điểm xuất phát, hướng)
COINS = [(T(0, 2.25), (205, 102), -1), (T(0, 2.4), (548, 66), 1), (T(1, 2.6), (590, 74), 1), (T(2, 3.35), (165, 112), -1)]


def mui_world(row):
    """lỗ mũi (thế giới) từ xương dau_rong [x, y, góc] (bỏ qua co giãn 3 % của hơi thở)"""
    x, y, r = row
    ax, ay = rig.DAU
    # góc dựng của dau_rong = hướng gốc cằm -> tâm đầu
    r0 = math.degrees(math.atan2(rig.DAU_TAM[1] - ay, rig.DAU_TAM[0] - ax))
    dx, dy = rig.MUI[0] - ax, rig.MUI[1] - ay
    dr = math.radians(r - r0)
    c, s_ = math.cos(dr), math.sin(dr)
    return x + c * dx - s_ * dy, y + s_ * dx + c * dy


def puff_traj(seed, origin, size):
    rng = random.Random(seed)
    return {"ox": origin[0], "oy": origin[1] + 4, "vx": 4 + 12 * rng.random(), "vy": 52 + 16 * rng.random(), "g": -6,
            "life": 1.9, "skeys": [(0, 0.3 * size), (0.18, 0.85 * size), (0.6, 1.05 * size), (1, 1.2 * size)],
            "r0": rng.uniform(-8, 8), "spin": rng.uniform(-10, 10), "wob": 5, "wf": 1.1, "wph": rng.uniform(0, 6),
            "fade_in": 0.12, "hold": 0.5, "atts": ["khoi"], "step": 0.12}


def coin_traj(seed, origin, dirn):
    rng = random.Random(seed)
    return {"ox": origin[0], "oy": origin[1], "vx": dirn * (70 + 50 * rng.random()), "vy": 70 + 40 * rng.random(), "g": 700,
            "life": 1.05 + 0.15 * rng.random(), "s0": 0.85, "s1": 0.85, "r0": rng.uniform(-20, 20), "spin": dirn * -260,
            "flip": 0.07, "atts": ["xu", "xu_nghieng"], "fade_in": 0.06, "hold": 0.7, "step": 0.07}


def particle_ops():
    out = []
    # ---- khói ngáy ----
    p_loop = [t for t, _ in PUFFS]
    in_intro = [(t - (L - D), sz, t) for t, sz in PUFFS if t >= L - D]
    wl = world("loop", p_loop, ["dau_rong"])
    wi = world("intro", [a for a, _, _ in in_intro], ["dau_rong"]) if in_intro else {}
    slots = allocate([(t, 1.9) for t, _ in PUFFS], rig.N_KHOI, L)
    tracks = [Track(f"k{i}", f"k{i}") for i in range(rig.N_KHOI)]
    for j, ((t, sz), s) in enumerate(zip(PUFFS, slots)):
        tracks[s].add_life(puff_traj(100 + j, mui_world(wl[round(t, 4)]["dau_rong"]), sz), t, L, True)
    out += sum((tr.ops("loop", L) for tr in tracks), [])
    tracks = [Track(f"k{i}", f"k{i}") for i in range(rig.N_KHOI)]
    for (ti_, sz, tl), j in zip(in_intro, [PUFFS.index((tl, sz)) for _, sz, tl in in_intro]):
        s = slots[j]
        # đời đang bay tới cuối intro: chỗ phát theo loop để khớp đầu loop
        org = mui_world(wl[round(tl, 4)]["dau_rong"])
        tracks[s].add_life(puff_traj(100 + j, org, sz), ti_, D, False)
    out += sum((tr.ops("intro", D) for tr in tracks), [])
    # ---- xu lăn ----
    slots = allocate([(t, 1.25) for t, _, _ in COINS], rig.N_XU, L)
    tracks = [Track(f"s{i}", f"s{i}") for i in range(rig.N_XU)]
    for j, ((t, org, dn), s) in enumerate(zip(COINS, slots)):
        tracks[s].add_life(coin_traj(200 + j, org, dn), t, L, True)
    out += sum((tr.ops("loop", L) for tr in tracks), [])
    tracks = [Track(f"s{i}", f"s{i}") for i in range(rig.N_XU)]
    for j, ((t, org, dn), s) in enumerate(zip(COINS, slots)):
        if t >= L - D:
            tracks[s].add_life(coin_traj(200 + j, org, dn), t - (L - D), D, False)
    out += sum((tr.ops("intro", D) for tr in tracks), [])
    # ---- intro: xu nhảy run trước khi bùng (n0..2), bùng xu (n0..9), mảnh tinh thể + vụn ngọc (mm0..3) ----
    rng = random.Random(31)
    base_x, base_y = rig.FEET[0], 34.0
    tracks = [Track(f"n{i}", f"n{i}") for i in range(rig.N_NO)]
    for i, (dx, t0) in enumerate([(-50, 0.1), (38, 0.18), (-8, 0.25)]):
        tracks[i].add_life({"ox": base_x + dx, "oy": base_y + 4, "vx": rng.uniform(-30, 30), "vy": 150, "g": 1400, "life": 0.21,
                            "s0": 0.8, "s1": 0.8, "r0": rng.uniform(-30, 30), "spin": 200, "flip": 0.07, "atts": ["xu", "xu_nghieng"],
                            "fade_in": 0.03, "hold": 0.8, "step": 0.05}, t0, D, False)
    for i in range(rig.N_NO):
        u = i / (rig.N_NO - 1)
        side = -1 if i % 2 == 0 else 1
        ox = base_x + side * lerp(60, 140, (i // 2) / max(1, rig.N_NO // 2 - 1)) + rng.uniform(-10, 10)
        p = {"ox": ox, "oy": base_y + rng.uniform(0, 14), "vx": side * rng.uniform(160, 330),
             "vy": rng.uniform(560, 800), "g": 1500, "life": rng.uniform(0.95, 1.3), "s0": rng.uniform(0.85, 1.25), "s1": 0.0,
             "r0": rng.uniform(-40, 40), "spin": rng.uniform(-420, 420), "flip": rng.uniform(0.05, 0.08),
             "atts": ["xu", "xu_nghieng"] if i % 2 else ["xu_nghieng", "xu"], "fade_in": 0.03, "hold": 0.68, "step": 0.05}
        p["s1"] = p["s0"]
        tracks[i].add_life(p, TB + 0.03 + rng.uniform(0, 0.06), D, False)
    out += sum((tr.ops("intro", D) for tr in tracks), [])
    tracks = [Track(f"mm{i}", f"mm{i}") for i in range(rig.N_MANH)]
    for i in range(rig.N_MANH):
        ang = math.radians((rng.uniform(118, 140) if i % 2 == 0 else rng.uniform(40, 62)))
        sp = rng.uniform(420, 600)
        p = {"ox": base_x + (-90 if i % 2 == 0 else 90), "oy": 50, "vx": math.cos(ang) * sp, "vy": math.sin(ang) * sp, "g": 1300,
             "life": rng.uniform(0.8, 1.05), "s0": rng.uniform(0.8, 1.1), "s1": 0.7, "r0": rng.uniform(0, 360),
             "spin": rng.uniform(-500, 500), "atts": ["manh"] if i % 2 == 0 else ["ngoc_vun"], "fade_in": 0.03, "hold": 0.6,
             "step": 0.05}
        tracks[i].add_life(p, TB + 0.1 + rng.uniform(0, 0.05), D, False)
    out += sum((tr.ops("intro", D) for tr in tracks), [])
    return out


# chớp mắt tướng (giờ loop): một lần / chớp đúp
BLINKS = [T(0, 0.85), T(0, 2.35), T(1, 3.15), T(1, 3.5), T(2, 0.55), T(2, 3.05)]
# lấp lánh: chỗ (x, y) theo slot; lịch (slot, giờ loop, dài, cỡ)
LL_POS = [(95, 58), (290, 34), (575, 44), (160, 300), (610, 318), (1010, 296)]
TWINKLES = [(0, T(0, 0.5), 0.55, 1.1), (4, T(0, 1.2), 0.6, 0.8), (2, T(0, 2.7), 0.5, 1.0), (5, T(0, 3.55), 0.55, 0.75),
            (1, T(1, 0.4), 0.5, 1.0), (3, T(1, 2.9), 0.6, 0.8), (0, T(1, 3.6), 0.5, 0.9),
            (2, T(2, 0.3), 0.5, 1.0), (5, T(2, 1.4), 0.55, 0.8), (1, T(2, 2.5), 0.5, 1.1), (4, T(2, 3.3), 0.6, 0.75)]
GLINTS = [(T(0, 2.0), 0.6, 1.5), (T(2, 1.0), 0.45, 0.9)]


def blink_keys(t0, closed_hold=2.5 / 30):
    f = 1 / 30
    return [(t0, 1), (t0 + f, 2), (t0 + 2 * f, 3), (t0 + 2 * f + closed_hold, 2), (t0 + 3 * f + closed_hold, 1),
            (t0 + 4 * f + closed_hold, None)]


def loop_time(anim, t):
    return (t + L - D) % L if anim == "intro" else t


def extra_ops():
    out = []
    # ---- chớp mắt tướng ----
    for nm in ("mi_trai", "mi_phai"):
        keys = [(0.0, None)]
        for tb in BLINKS:
            keys += blink_keys(tb)
        out.append(f"key loop {nm}.attachment " + " ".join(f"{ft(t)}:{(nm + '_' + str(v)) if v else '-'}" for t, v in keys))
        # intro: nhắm tịt lúc trồi lên, mở ở đỉnh; chớp của loop rơi vào intro (giờ loop >= L - D)
        keys = [(0.0, None)] + blink_keys(TB - 0.03, closed_hold=0.2)
        for tb in BLINKS:
            ti_ = tb - (L - D)
            if 0 <= ti_ and ti_ + 0.3 < D:
                keys += blink_keys(ti_)
        out.append(f"key intro {nm}.attachment " + " ".join(f"{ft(t)}:{(nm + '_' + str(v)) if v else '-'}" for t, v in keys))
    # ---- mắt rồng: hé, mở nửa (chu kỳ suýt tỉnh), giật mí (chu kỳ khoe), intro giật mí lúc xu bắn ----
    eye = [(0.0, None), (T(0, 3.5), "mat_ti"), (T(0, 3.62), None),
           (M_OPEN - 0.1, "mat_ti"), (M_OPEN, "mat_nua"), (T(1, 2.0), "mat_ti"), (T(1, 2.1), None)]
    out.append("key loop mat_rong.attachment " + " ".join(f"{ft(t)}:{v or '-'}" for t, v in eye))
    out.append("key intro mat_rong.attachment 0:- 0.62:mat_ti 0.76:-")
    # ---- giọt mồ hôi ----
    t0 = F_A + 0.1
    out.append(f"key loop mo_hoi.attachment 0:- {ft(t0)}:mo_hoi {ft(t0 + 1.25)}:-")
    out.append(f"key loop mo_hoi.alpha 0:0 {ft(t0)}:0 {ft(t0 + 0.08)}:1 {ft(t0 + 0.9)}:1 {ft(t0 + 1.2)}:0")
    out.append(f"key loop mo_hoi.scale 0:0.4,0.4 {ft(t0)}:0.4,0.4:easeOut {ft(t0 + 0.12)}:1,1 {ft(t0 + 1.2)}:0.85,0.85")
    out.append("key intro mo_hoi.attachment 0:-")
    # ---- lấp lánh trên vàng / bụi lấp lánh / ngọc loé ----
    for anim, cd in (("loop", L), ("intro", D)):
        for k, (x, y) in enumerate(LL_POS):
            sc, ro, at = ["0:0,0"], ["0:0"], ["0:-"]
            for (slot, tl0, dur, smax) in TWINKLES:
                if slot != k:
                    continue
                t0_ = tl0 if anim == "loop" else tl0 - (L - D)
                if t0_ < 0 or t0_ + dur > cd:
                    continue
                sc += [f"{ft(t0_)}:0.1,0.1:easeOut", f"{ft(t0_ + dur * 0.35)}:{smax:.2f},{smax:.2f}", f"{ft(t0_ + dur)}:0,0:easeIn"]
                ro += [f"{ft(t0_)}:0", f"{ft(t0_ + dur)}:50"]
                at += [f"{ft(t0_)}:lap_lanh", f"{ft(t0_ + dur)}:-"]
            out.append(f"key {anim} ll{k}.translate 0:{x},{y}")
            out.append(f"key {anim} ll{k}.scale " + " ".join(sc))
            out.append(f"key {anim} ll{k}.rotate " + " ".join(ro))
            out.append(f"key {anim} ll{k}.attachment " + " ".join(at))
        sc, ro, at = ["0:0,0"], ["0:0"], ["0:-"]
        gl = [(tl0 if anim == "loop" else tl0 - (L - D), dur, smax) for tl0, dur, smax in GLINTS]
        if anim == "intro":
            gl.append((1.3, 0.6, 1.6))
        for t0_, dur, smax in gl:
            if t0_ < 0 or t0_ + dur > cd:
                continue
            sc += [f"{ft(t0_)}:0.1,0.1:easeOut", f"{ft(t0_ + dur * 0.35)}:{smax:.2f},{smax:.2f}", f"{ft(t0_ + dur)}:0,0:easeIn"]
            ro += [f"{ft(t0_)}:0", f"{ft(t0_ + dur)}:60"]
            at += [f"{ft(t0_)}:lap_lanh", f"{ft(t0_ + dur)}:-"]
        out.append(f"key {anim} ll_ngoc.scale " + " ".join(sc))
        out.append(f"key {anim} ll_ngoc.rotate " + " ".join(ro))
        out.append(f"key {anim} ll_ngoc.attachment " + " ".join(at))
    # ---- dơi: chu kỳ khoe bay ngang chậm (phải -> trái, trên cao); chu kỳ suýt tỉnh bay vụt đi lúc rồng mở mắt ----
    def bat(tl):
        tb = tl % LB
        cyc = int(tl // LB) % NC
        if cyc == C_KHOE and 0.4 <= tb < 3.3:
            u = (tb - 0.4) / 2.9
            x = lerp(1190, -90, u)
            y = 296 + 10 * math.sin(TAU * tb / 1.3) + 14 * u
            return x, y, -6 + 4 * math.sin(TAU * tb / 0.6), ("doi_1" if int(tb / 0.13) % 2 == 0 else "doi_2"), 0.85
        if cyc == C_TINH and 1.12 <= tb < 2.25:
            u = (tb - 1.12) / 1.13
            x = lerp(990, -100, ease_out(u, 1.4) * 0.3 + u * 0.7)
            y = 262 + 85 * u + 8 * math.sin(TAU * tb / 0.5)
            return x, y, -14, ("doi_1" if int(tb / 0.07) % 2 == 0 else "doi_2"), 1.0
        return None

    for anim, cd in (("loop", L), ("intro", D)):
        tr, ro, sc, at = [], [], [], []
        last = "x"
        held = (0, 300, 0, 1)
        for k in range(int(round(cd * 30)) + 1):
            t = k / 30
            tl = loop_time(anim, t) - (1e-6 if anim == "loop" and k == int(round(cd * 30)) else 0)
            b = bat(tl)
            if b:
                held = b[:3] + (b[4],)
                a = b[3]
            else:
                a = None
            x, y, r, s = held
            tr.append(f"{ft(t)}:{x:.1f},{y:.1f}")
            ro.append(f"{ft(t)}:{r:.1f}")
            sc.append(f"{ft(t)}:{s:.2f},{s:.2f}")
            if a != last:
                at.append(f"{ft(t)}:{a or '-'}")
                last = a
        out += [f"key {anim} doi.translate " + " ".join(tr), f"key {anim} doi.rotate " + " ".join(ro),
                f"key {anim} doi.scale " + " ".join(sc), f"key {anim} doi.attachment " + " ".join(at)]
    return out


def main():
    os.makedirs(rig.OPS, exist_ok=True)
    p = rig.build()
    rig.reset_project()
    print(rig.atom("do", "-f", p).strip())
    rig.post()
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

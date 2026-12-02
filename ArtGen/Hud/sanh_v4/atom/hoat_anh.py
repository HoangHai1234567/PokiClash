# -*- coding: utf-8 -*-
"""Animation banner "Lướt sóng" (30 khung/giây): intro (mở đầu, không lặp) + loop (lặp khít).

Cách làm: mỗi kênh (xoay / dời / co giãn của một xương) là một hàm theo giờ; loop là hàm tuần hoàn chu kỳ L; intro(t) =
loop(t - D) + lệch_vào(t), lệch_vào về 0 hẳn trước 1,6 s nên cuối intro trùng đầu loop (nối không giật). Lấy mẫu mỗi 1/15 s
(đoạn va chạm của intro mỗi 1/30 s), nội suy thẳng; anim.reduce bỏ khoá thừa.

Hạt (giọt / bọt bắn sau đuôi ván, bọt rơi từ môi sóng): lịch phát của loop chia đều M lần / vòng, slot = j mod N (đời hạt < N.L/M
nên slot rảnh trước lần dùng lại); hạt vắt qua mốc L thì nối sang đầu vòng. Intro dùng đúng lịch đó dời theo D (chỉ phát sau lúc
ván chạm sóng) nên hạt đang bay ở cuối intro trùng hạt ở đầu loop. Chỗ phát lấy bằng runtime (cong_cu.mts world).

    py -3 -I ArtGen/Hud/sanh_v4/atom/hoat_anh.py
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

LB = 4.2  # chu kỳ nhịp: nhún / sóng / hạt / phá nhịp lặp mỗi 4,2 s
NC = 3  # loop = 3 chu kỳ nhịp (12,6 s) cho mây trôi chậm đi hết đường trong một vòng
L = LB * NC  # loop
D = 2.4  # intro
TC = 0.64  # ván chạm mặt sóng
FPS = 30
TSX = [os.path.join(rig.ATOM_DIR, "node_modules", "tsx", "dist", "cli.mjs")]
TAU = 2 * math.pi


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
def bump(t, c, w):
    """quả chuông Gauss quanh c, bề rộng w (giây)"""
    return math.exp(-((t - c) / w) ** 2)


def pbump(t, c, w, P=LB):
    """bump tuần hoàn chu kỳ P"""
    d = ((t - c + P / 2) % P) - P / 2
    return math.exp(-(d / w) ** 2)


def smooth(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def ease_out(x, p=3):
    x = min(1.0, max(0.0, x))
    return 1 - (1 - x) ** p


def keys_lerp(t, pts):
    """nội suy giữa các mốc (t, v) bằng smoothstep (đường cong êm, không tuyến tính)"""
    if t <= pts[0][0]:
        return pts[0][1]
    for (t0, v0), (t1, v1) in zip(pts, pts[1:]):
        if t <= t1:
            u = smooth((t - t0) / (t1 - t0))
            return v0 + (v1 - v0) * u
    return pts[-1][1]


W_B = TAU / 1.4  # nhịp nhún ván: 3 nhịp / vòng
W_W = TAU / 2.1  # nhịp sóng: 2 nhịp / vòng
W_F = TAU / 0.7  # nhịp phấp phới: 6 nhịp / vòng


# ---------------------------------------------------------------- kênh của loop (tuần hoàn L)
def pump_y(t):
    """điểm phá nhịp 62–72 %: nhún sâu lấy đà (2,55) rồi bật (2,88)"""
    return -10 * pbump(t, 2.52, 0.13) + 16 * pbump(t, 2.9, 0.15)


def board_y(t):
    return 8 * math.cos(W_B * t) + pump_y(t)


def board_vy(t, h=1 / 120):
    return (board_y(t + h) - board_y(t - h)) / (2 * h)


def board_ay(t, h=1 / 60):
    return (board_y(t + h) - 2 * board_y(t) + board_y(t - h)) / (h * h)


AY_MAX = max(abs(board_ay(k / 120)) for k in range(int(LB * 120)))


def loop_ch(t):
    t = t % LB
    c = {}
    # ván: nhún 3 nhịp + phá nhịp, trôi tới lùi nhẹ, nghiêng theo vận tốc nhún (mũi ngóc khi lên)
    c["luot.translate"] = (10 * math.sin(TAU * t / LB) + 14 * pbump(t, 2.95, 0.22), board_y(t))
    c["luot.rotate"] = -3.4 * math.sin(W_B * t) - 3 * pbump(t, 2.52, 0.12) + 6 * pbump(t, 2.88, 0.13)
    # thân thạch: nén giãn theo gia tốc ván, trễ 0,07 s (giữ thể tích)
    a = board_ay(t - 0.07) / AY_MAX  # +: ván đẩy lên -> nén
    sx = 1 - 0.085 * a - 0.05 * pbump(t, 2.56, 0.08) + 0.04 * pbump(t, 2.95, 0.07) + 0.018 * math.sin(W_F * (t - 0.05))
    c["than.scale"] = (sx, 1 / sx ** 0.9)
    c["than.rotate"] = 1.8 * math.sin(W_B * (t - 0.12)) - 5 * pbump(t, 2.6, 0.13) + 3 * pbump(t, 2.98, 0.12)
    c["dinh.rotate"] = 2.6 * math.sin(W_B * (t - 0.22)) - 4 * pbump(t, 2.68, 0.14) + 4 * pbump(t, 3.08, 0.14)
    c["dinh.scale"] = (1 - 0.03 * board_ay(t - 0.13) / AY_MAX, 1 + 0.025 * board_ay(t - 0.13) / AY_MAX)
    # dải thạch: phấp phới (gió lướt) + đuổi theo nhịp nhún, ngọn trễ hơn và lắc rộng hơn
    for i, (A, B, lag) in enumerate([(3.5, 4, 0.0), (5.5, 6, 0.07), (8.5, 9, 0.14)]):
        c[f"dai{i + 1}.rotate"] = A * math.sin(W_F * (t - lag)) + B * board_ay(t - 0.08 - lag) / AY_MAX
    c["dai_tren.rotate"] = 6 * math.sin(W_F * (t - 0.1) + 1.1) + 7 * board_ay(t - 0.15) / AY_MAX
    # bong bóng: nhún trễ sau đỉnh vòm, lệch pha nhau
    c["bong1.translate"] = (2.0 * math.sin(W_B * t + 0.6), -4 * math.cos(W_B * (t - 0.2)) + 5 * pbump(t, 3.02, 0.16))
    c["bong2.translate"] = (2.5 * math.sin(W_B * t + 2.0), -5 * math.cos(W_B * (t - 0.3)) + 6 * pbump(t, 3.1, 0.16))
    c["bong1.scale"] = (1 + 0.04 * math.sin(W_F * t), 1 - 0.04 * math.sin(W_F * t))
    c["bong2.scale"] = (1 + 0.05 * math.sin(W_F * t + 2), 1 - 0.05 * math.sin(W_F * t + 2))
    c["giot_roi.translate"] = (4 * math.sin(W_F * t + 0.5), 3 * math.cos(W_F * t + 0.5) - 4 * board_ay(t - 0.2) / AY_MAX)
    # quạt toé: theo nhịp nhún của ván (không theo x), dài ra khi ván lao (sx >= 1,02 để mép cắt trái luôn ngoài cửa sổ)
    c["toe_goc.translate"] = (0, board_y(t) * 0.8)
    c["toe_goc.scale"] = (1.06 + 0.04 * math.sin(W_B * t + 1.0) + 0.06 * pbump(t, 2.98, 0.18), 1 + 0.05 * math.sin(W_B * t + 1.0) + 0.08 * pbump(t, 2.98, 0.18))
    for i, (A, lag) in enumerate([(1.2, 0.0), (1.8, 0.08), (1.6, 0.16)]):
        c[f"toe{i + 1}.rotate"] = A * math.sin(W_F * (t - lag))
    # sóng: dâng phập phồng (phồng ra ngoài: gốc ở mép phải / đáy), môi cuộn tới rồi lùi, ngọn trễ hơn gốc
    c["song_goc.scale"] = (1.0, 1.0 + 0.016 * (1 + math.sin(W_W * t)))
    for i, (A, lag) in enumerate([(0.6, 0.0), (1.4, 0.1), (2.8, 0.2), (4.6, 0.3), (6.5, 0.4)]):
        c[f"s{i + 1}.rotate"] = A * math.sin(W_W * (t - lag))
    c["chan1.translate"] = (3 * math.sin(W_F * t), 2 * math.cos(W_F * t))
    c["chan2.translate"] = (3 * math.sin(W_F * (t - 0.12)), 2.5 * math.cos(W_F * (t - 0.12)))
    c["bot_moi.translate"] = (2.5 * math.sin(W_F * t + 1), 2.5 * math.cos(W_F * t + 1) - 3 * (1 + math.sin(W_W * (t - 0.45))) / 2)
    return c


# ---------------------------------------------------------------- lệch vào của intro
def intro_off(t):
    o = {}
    # lao vào từ ngoài mép trái: bay vào (cao hơn, mũi ngóc), chạm sóng ở TC, quá đà sang phải rồi về
    x = keys_lerp(t, [(0.0, -760), (0.28, -720), (TC, 34), (0.95, -12), (1.2, 4), (1.45, 0)])
    if 0.28 < t < TC:  # lướt nhanh: ease-out mạnh (vào vèo, hãm dần)
        u = (t - 0.28) / (TC - 0.28)
        x = -720 + (34 + 720) * ease_out(u, 2.2)
    y = keys_lerp(t, [(0.0, 64), (0.28, 64), (TC, 0), (1.45, 0)])
    if 0.28 < t < TC:  # vòng cung rơi xuống mặt sóng
        u = (t - 0.28) / (TC - 0.28)
        y = 64 * (1 - u * u) + 18 * math.sin(math.pi * u) * (1 - u)
    dip = keys_lerp(t, [(0, 0), (TC - 0.01, 0), (TC + 0.05, -11), (0.86, 4), (1.05, -1.5), (1.25, 0)])
    o["luot.translate"] = (x, y + dip)
    o["luot.rotate"] = keys_lerp(t, [(0, 10), (0.3, 10), (0.55, 6), (TC + 0.02, -4), (0.84, 2.5), (1.04, -1), (1.25, 0)])
    # thân: kéo giãn ngang khi bay vèo, nén mạnh lúc chạm rồi bật giãn, rung tắt dần
    sx = keys_lerp(t, [(0, 0.9), (0.3, 0.9), (0.56, 0.93), (TC + 0.02, 0.83), (0.79, 1.12), (0.93, 0.95), (1.07, 1.03), (1.22, 0.99), (1.4, 1.0)])
    o["than.scale"] = (sx, 1 / sx ** 0.85)
    o["than.rotate"] = keys_lerp(t, [(0, 8), (0.3, 8), (0.58, 5), (TC + 0.03, -4), (0.82, 3.5), (1.0, -1.2), (1.2, 0)])
    o["dinh.rotate"] = keys_lerp(t, [(0, 6), (0.32, 6), (0.62, 5), (TC + 0.08, -6), (0.88, 5), (1.06, -2), (1.28, 0)])
    o["dinh.scale"] = (keys_lerp(t, [(0, 1), (TC, 1), (TC + 0.04, 0.9), (0.84, 1.07), (1.0, 0.98), (1.2, 1)]), 1.0)
    # dải thạch: bay thì duỗi về sau (ngọn ngóc), chạm thì quất xuống, rồi phấp phới tắt dần (ngọn trễ hơn)
    for i, (f, lag) in enumerate([(0.6, 0.0), (0.85, 0.04), (1.1, 0.08)]):
        o[f"dai{i + 1}.rotate"] = f * keys_lerp(t - lag, [(0, -14), (0.3, -14), (0.6, -18), (TC + 0.06, 20), (0.86, -11), (1.02, 6), (1.18, -2.5), (1.36, 0)])
    o["dai_tren.rotate"] = keys_lerp(t - 0.05, [(0, -12), (0.3, -12), (0.6, -14), (TC + 0.06, 16), (0.88, -9), (1.04, 4), (1.22, 0)])
    # bong bóng, giọt rời: tụt lại phía sau khi bay, đuổi kịp và vượt rồi về
    o["bong1.translate"] = (keys_lerp(t, [(0, -26), (0.3, -26), (0.62, -14), (0.76, 8), (0.95, -3), (1.15, 0)]),
                            keys_lerp(t, [(0, 6), (0.3, 6), (TC + 0.04, 10), (0.8, -8), (1.0, 3), (1.2, 0)]))
    o["bong2.translate"] = (keys_lerp(t, [(0, -34), (0.3, -34), (0.66, -16), (0.8, 10), (1.0, -3), (1.2, 0)]),
                            keys_lerp(t, [(0, 8), (0.3, 8), (TC + 0.06, 13), (0.84, -9), (1.04, 3), (1.25, 0)]))
    o["giot_roi.translate"] = (keys_lerp(t, [(0, -30), (0.3, -30), (0.66, -18), (0.84, 9), (1.04, -3), (1.25, 0)]),
                               keys_lerp(t, [(0, 4), (TC, 4), (0.78, -10), (0.98, 4), (1.2, 0)]))
    # quạt toé: chỉ hiện sau lúc chạm (khoá alpha / attachment riêng), bung dài ra
    # (mọc từ dưới nước lên: chỉ dời dọc + giãn dọc, mép cắt trái của ảnh luôn nằm ở x <= 0)
    o["toe_goc.scale"] = (keys_lerp(t, [(0, 1.0), (TC, 1.0), (TC + 0.16, 1.1), (0.95, 0.99), (1.15, 1.0)]),
                          keys_lerp(t, [(0, 0.3), (TC, 0.3), (TC + 0.16, 1.3), (0.95, 0.95), (1.15, 1.0)]))
    o["toe_goc.translate"] = (0, keys_lerp(t, [(0, -70), (TC, -70), (TC + 0.14, 6), (0.95, -2), (1.15, 0)]))
    # sóng: dâng từ thấp lên, môi đang dựng (chưa cuộn) rồi cuộn trùm qua (quá đà) và về
    rise = 1 - ease_out(t / 0.95, 3)
    o["song_goc.translate"] = (0, -90 * rise)
    o["song_goc.scale"] = (1 - 0.06 * rise, 1 - 0.2 * rise)
    for i, f in enumerate([0.15, 0.3, 0.55, 0.8, 1.0]):
        o[f"s{i + 1}.rotate"] = f * keys_lerp(t - i * 0.04, [(0, 0), (0.3, 0), (0.85, 8), (1.15, -1.5), (1.45, 0)])
    return o


def combine(ch, a, b):
    """giá trị intro = loop + lệch (dời / xoay cộng, co giãn nhân)"""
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


# ---------------------------------------------------------------- bone keys
def bone_ops():
    out = []
    out.append(f"anim.add intro dur={D} loop=false")
    out.append(f"anim.add loop dur={L} loop=true")
    out.append("event.add cham")
    out.append("event.add bat")
    out.append(f"event intro {TC} cham")
    for k in range(NC):
        out.append(f"event loop {ft(2.88 + k * LB)} bat")
    # loop
    tl = [k / 15 for k in range(int(round(L * 15)) + 1)]
    chs = list(loop_ch(0).keys())
    for ch in chs:
        pts = " ".join(f"{ft(t)}:{fmt(loop_ch(t)[ch])}" for t in tl)
        out.append(f"key loop {ch} {pts}")
    # intro
    ti = sorted(set([round(k / 15, 4) for k in range(int(round(D * 15)) + 1)] + [round(k / 30, 4) for k in range(7, 46)] + [TC]))
    ich = list(dict.fromkeys(chs + list(intro_off(0).keys())))
    for ch in ich:
        vals = []
        for t in ti:
            lv = loop_ch(t - D).get(ch)
            ov = intro_off(t).get(ch)
            if lv is None:
                lv = (1.0, 1.0) if ch.endswith("scale") else ((0.0, 0.0) if ch.endswith("translate") else 0.0)
            vals.append(f"{ft(t)}:{fmt(combine(ch, lv, ov))}")
        out.append(f"key intro {ch} {' '.join(vals)}")
    return out


# ---------------------------------------------------------------- hạt
RNG = random.Random(7)

G_M = 60  # giọt / chu kỳ nhịp
B_M = 32  # bọt / vòng
M_M = 12  # bọt rơi từ môi / vòng


def schedule(M, N, life_max, seed):
    """M lần phát mỗi chu kỳ nhịp LB, lặp y hệt NC chu kỳ; slot = số thứ tự toàn vòng mod N (cách đều N.dt, kể cả lúc
    nối cuối vòng sang đầu vòng: cần NC.M chia hết cho N)"""
    rng = random.Random(seed)
    dt = LB / M
    assert life_max < N * dt - 0.02, (life_max, N * dt)
    assert (NC * M) % N == 0, (M, N)
    base = []
    for j in range(M):
        base.append({"t": j * dt + rng.uniform(-0.18, 0.18) * dt, "r": rng.random(), "r2": rng.random(),
                     "r3": rng.random(), "r4": rng.random(), "r5": rng.random(), "r6": rng.random()})
    out = []
    for k in range(NC):
        for j, e in enumerate(base):
            g = j + k * M
            out.append(dict(e, j=g, slot=g % N, t=e["t"] + k * LB))
    return out


def lerp(a, b, u):
    return a + (b - a) * u


def giot_traj(e, origin, boost):
    """giọt: bay ra sau + lên rồi rơi (parabol), chĩa đuôi ngược hướng bay"""
    vx = lerp(-130, -430, e["r"]) * (1 + 0.15 * boost)
    vy = lerp(300, 770, e["r2"] ** 0.8) * (1 + 0.2 * boost)
    g = 1250
    life = lerp(0.75, 1.12, e["r3"])
    s = lerp(0.65, 1.45, e["r4"] ** 1.3)
    ox, oy = origin[0] + lerp(-10, 10, e["r5"]), origin[1] + lerp(-6, 4, e["r6"])
    return {"vx": vx, "vy": vy, "g": g, "life": life, "s0": s, "s1": s * 0.8, "ox": ox, "oy": oy, "spin": None}


def bot_traj(e, origin, boost):
    vx = lerp(-90, -270, e["r"]) * (1 + 0.1 * boost)
    vy = lerp(110, 300, e["r2"]) * (1 + 0.25 * boost)
    life = lerp(0.5, 0.78, e["r3"])
    s = lerp(0.6, 1.3, e["r4"])
    ox, oy = origin[0] + lerp(-14, 12, e["r5"]), origin[1] + lerp(-10, 2, e["r6"])
    return {"vx": vx, "vy": vy, "g": 700, "life": life, "s0": s * 0.8, "s1": s * 1.35, "ox": ox, "oy": oy,
            "spin": lerp(-70, 70, e["r6"])}


def moi_traj(e, origin, boost):
    """bọt rơi từ môi sóng xuống lòng ống"""
    vx = lerp(-90, 40, e["r"])
    vy = lerp(-30, 40, e["r2"])
    life = lerp(0.9, 1.25, e["r3"])
    s = lerp(1.15, 1.7, e["r4"])
    ox, oy = origin[0] + lerp(-30, 30, e["r5"]), origin[1] + lerp(-8, 8, e["r6"])
    return {"vx": vx, "vy": vy, "g": 430, "life": life, "s0": s, "s1": s * 0.7, "ox": ox, "oy": oy, "spin": lerp(-90, 90, e["r6"])}


def pos_at(p, tau):
    return p["ox"] + p["vx"] * tau, p["oy"] + p["vy"] * tau - 0.5 * p["g"] * tau * tau


def rot_at(p, tau, base):
    if p["spin"] is None:  # giọt: đuôi (đỉnh ảnh) chĩa ngược vận tốc
        vx, vy = p["vx"], p["vy"] - p["g"] * tau
        return math.degrees(math.atan2(vx, -vy))
    return base + p["spin"] * tau / p["life"]


def alpha_at(p, tau):
    life = p["life"]
    if tau < 0.04:
        return tau / 0.04
    f0 = life * 0.62
    if tau < f0:
        return 1.0
    return max(0.0, 1 - (tau - f0) / (life - f0)) ** 1.4


class Track:
    """khoá của một slot hạt trong một clip"""

    def __init__(self, bone, slot, att):
        self.bone, self.slot, self.att = bone, slot, att
        self.tr, self.rot, self.sc, self.al, self.at = [], [], [], [], []

    def add_life(self, p, t0, clip_dur, wrap, base_rot):
        """thêm một đời hạt bắt đầu ở t0 (giờ clip); wrap = nối phần vượt quá cuối clip sang đầu clip (loop)"""
        life = p["life"]
        n = max(2, int(math.ceil(life / 0.1)))
        taus = [life * k / n for k in range(n + 1)]
        taus = sorted(set(taus + [0.04, life * 0.62]))
        prev_rot = None
        samples = []
        for tau in taus:
            x, y = pos_at(p, tau)
            r = rot_at(p, tau, base_rot)
            if prev_rot is not None:
                while r - prev_rot > 180:
                    r -= 360
                while r - prev_rot < -180:
                    r += 360
            prev_rot = r
            s = lerp(p["s0"], p["s1"], tau / life)
            samples.append((t0 + tau, (x, y), r, s, alpha_at(p, tau)))
        segs = [samples]
        end = t0 + life
        if end > clip_dur + 1e-6:
            # cắt ở clip_dur: chèn mẫu đúng mốc
            tau_c = clip_dur - t0
            x, y = pos_at(p, tau_c)
            r = rot_at(p, tau_c, base_rot)
            # giữ góc liên tục với mẫu trước mốc
            before = [s for s in samples if s[0] < clip_dur - 1e-6]
            after = [s for s in samples if s[0] > clip_dur + 1e-6]
            if before:
                pr = before[-1][2]
                while r - pr > 180:
                    r -= 360
                while r - pr < -180:
                    r += 360
            cut = (clip_dur, (x, y), r, lerp(p["s0"], p["s1"], tau_c / life), alpha_at(p, tau_c))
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
            self.at.append((ts, self.att))
            if te < clip_dur - 1e-6:
                self.at.append((te, None))
            elif wrap:
                self.at.append((clip_dur, self.att))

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
        out.append(f"key {anim} {self.bone}.translate " + " ".join(f"{ft(t)}:{v[0]:.1f},{v[1]:.1f}" for t, v in tr))
        out.append(f"key {anim} {self.bone}.rotate " + " ".join(f"{ft(t)}:{v:.1f}" for t, v in rot))
        out.append(f"key {anim} {self.bone}.scale " + " ".join(f"{ft(t)}:{v:.3f},{v:.3f}" for t, v in sc))
        out.append(f"key {anim} {self.slot}.alpha " + " ".join(f"{ft(t)}:{v:.3f}" for t, v in al))
        out.append(f"key {anim} {self.slot}.attachment " + " ".join(f"{ft(t)}:{v or '-'}" for t, v in at))
        return out


def tail(lw):
    """đuôi ván (thế giới) từ xương luot [x, y, góc]: ván cứng gắn luot"""
    x, y, r = lw
    dx, dy = rig.TAIL[0] - rig.LUOT[0], rig.TAIL[1] - rig.LUOT[1]
    c, s_ = math.cos(math.radians(r)), math.sin(math.radians(r))
    return x + c * dx - s_ * dy, y + s_ * dx + c * dy


def boost_at(tl):
    """tăng lực phụt lúc ván bật (phá nhịp) theo giờ loop"""
    return pbump(tl, 2.92, 0.2)


def particle_ops():
    out = []
    gs = schedule(G_M, rig.N_GIOT, 1.12, 11)
    bs = schedule(B_M, rig.N_BOT, 0.78, 12)
    ms = schedule(M_M, rig.N_MOI, 1.25, 13)
    # giờ phát trong mỗi clip
    loop_t = {"g": [e["t"] % L for e in gs], "b": [e["t"] % L for e in bs], "m": [e["t"] % L for e in ms]}

    def intro_times(sched, tmin):
        res = []
        for e in sched:
            for k in (-1, 0, 1):
                tau = e["t"] + D - L + k * L
                if tmin <= tau < D:
                    res.append((tau, e))
        return res

    ig = intro_times(gs, TC + 0.03)
    ib = intro_times(bs, TC + 0.05)
    im = intro_times(ms, 0.0)
    # hạt intro còn bay tới cuối intro: lấy chỗ phát theo loop (cùng giờ loop) để khớp hạt ở đầu loop từng điểm ảnh
    LIFE_MAX = {"g": 1.12, "b": 0.78, "m": 1.25}
    tail_l = {k: [(tau - D) % L for tau, _ in lst if tau >= D - LIFE_MAX[k] - 0.05] for k, lst in (("g", ig), ("b", ib), ("m", im))}
    need_loop = sorted(set(round(t, 4) for t in loop_t["g"] + loop_t["b"] + loop_t["m"] + sum(tail_l.values(), [])))
    need_intro = sorted(set(round(t, 4) for t, _ in ig + ib + im))
    wl = world("loop", need_loop, ["luot", "s5"])
    wi = world("intro", need_intro, ["luot", "s5"])
    s5_len = math.hypot(rig.WAVE_CHAIN[5][0] - rig.WAVE_CHAIN[4][0], rig.WAVE_CHAIN[5][1] - rig.WAVE_CHAIN[4][1])

    def origin(wd, t, kind):
        row = wd[round(t, 4)]
        if kind == "m":
            x, y, r = row["s5"]
            # điểm trên môi: 55..100 % dọc xương s5
            return (x + math.cos(math.radians(r)) * s5_len * 0.8, y + math.sin(math.radians(r)) * s5_len * 0.8 - 6)
        x, y = tail(row["luot"])
        return (x - 12, y - 16)  # dưới mép cửa sổ một chút: hạt hiện ra đã đang bay

    traj = {"g": giot_traj, "b": bot_traj, "m": moi_traj}
    att = {"g": "giot", "b": "bot", "m": "bot"}
    N = {"g": rig.N_GIOT, "b": rig.N_BOT, "m": rig.N_MOI}
    sched = {"g": gs, "b": bs, "m": ms}
    intro_list = {"g": ig, "b": ib, "m": im}
    for kind in ("g", "b", "m"):
        # loop
        tracks = [Track(f"{kind}{i}", f"{kind}{i}", att[kind]) for i in range(N[kind])]
        for e in sched[kind]:
            t0 = e["t"] % L
            p = traj[kind](e, origin(wl, t0, kind), boost_at(t0))
            tracks[e["slot"]].add_life(p, t0, L, True, e["r5"] * 360)
        for tr in tracks:
            out += tr.ops("loop", L)
        # intro
        tracks = [Track(f"{kind}{i}", f"{kind}{i}", att[kind]) for i in range(N[kind])]
        for tau, e in intro_list[kind]:
            tl = (tau - D) % L
            o_ = origin(wl, tl, kind) if tau >= D - LIFE_MAX[kind] - 0.05 else origin(wi, tau, kind)
            p = traj[kind](e, o_, boost_at(tl))
            tracks[e["slot"]].add_life(p, tau, D, False, e["r5"] * 360)
        for tr in tracks:
            out += tr.ops("intro", D)
    # ---- chùm giọt bùng lúc chạm (intro) ----
    wt = world("intro", [TC], ["luot"])[round(TC, 4)]
    tx, ty = tail(wt["luot"])
    lx, ly, _ = wt["luot"]
    rng = random.Random(21)
    for i in range(rig.N_NO):
        u = i / (rig.N_NO - 1)
        ang = math.radians(lerp(160, 84, u) + rng.uniform(-6, 6))
        sp = lerp(380, 720, rng.random())
        ox = lerp(tx - 10, lx + 60, u ** 1.4) + rng.uniform(-10, 10)
        oy = ty + 4 + (ly - ty) * 0.3 * u
        p = {"vx": math.cos(ang) * sp, "vy": math.sin(ang) * sp, "g": 1250, "life": lerp(0.62, 0.95, rng.random()),
             "s0": lerp(0.7, 1.3, rng.random()), "s1": 0.8, "ox": ox, "oy": oy, "spin": None}
        p["s1"] = p["s0"] * 0.75
        tr = Track(f"n{i}", f"n{i}", "giot")
        tr.add_life(p, TC + rng.uniform(0, 0.05), D, False, 0)
        out += tr.ops("intro", D)
    # ---- vương miện nước lúc chạm ----
    for k, (cx, cy, t0, s_end, life) in enumerate([(tx + 8, ty - 26, TC, 1.25, 0.62), (lx + 70, ly - 44, TC + 0.05, 0.85, 0.5)]):
        b, s = f"vm{k + 1}", f"vm{k + 1}"
        t1 = t0 + life
        out.append(f"key intro {b}.translate {ft(t0)}:{cx:.1f},{cy:.1f} {ft(t0 + 0.14)}:{cx - 4:.1f},{cy + 6:.1f} {ft(t1)}:{cx - 12:.1f},{cy - 4:.1f}")
        out.append(f"key intro {b}.scale {ft(t0)}:{0.35 * s_end:.3f},{0.2 * s_end:.3f}:easeOut {ft(t0 + 0.14)}:{s_end * 1.05:.3f},{s_end:.3f} "
                   f"{ft(t0 + life * 0.6)}:{s_end * 1.12:.3f},{s_end * 0.92:.3f} {ft(t1)}:{s_end * 1.18:.3f},{s_end * 0.6:.3f}")
        out.append(f"key intro {s}.alpha 0:0 {ft(t0)}:1 {ft(t0 + life * 0.5)}:1 {ft(t1)}:0:easeIn")
        out.append(f"key intro {s}.attachment 0:- {ft(t0)}:toe {ft(t1)}:-")
    return out


GULL_CYCLES = (0, 2)  # hải âu bay qua ở chu kỳ nhịp 0 và 2 (chu kỳ 1 trời vắng, đỡ lặp)
# chớp mắt theo chu kỳ nhịp (giờ trong chu kỳ): 0 chớp một lần, 1 chớp đúp, 2 chớp một lần
BLINKS = {0: [1.52], 1: [1.36, 1.7], 2: [1.52]}
# mây: (xương, x xuất phát (khuất sau thân sóng), x kết thúc (khuất ngoài mép trái), giờ nhảy về trong loop, pha nhấp nhô)
CLOUDS = [("may1", 905, -125, 0.0, 0.0), ("may2", 880, -100, 6.3, 1.7), ("may3", 860, -80, 3.2, 3.1)]


def blink_keys(t0, closed_hold=2.5 / 30):
    """mí lật 3 khung: khép dần (1, 2), khép hẳn (3) giữ, mở dần (2, 1), hết"""
    f = 1 / 30
    return [(t0, 1), (t0 + f, 2), (t0 + 2 * f, 3), (t0 + 2 * f + closed_hold, 2), (t0 + 3 * f + closed_hold, 1),
            (t0 + 4 * f + closed_hold, None)]


def cloud_x(c, tl):
    _, x0, x1, tj, _ = c
    u = ((tl - tj) % L) / L
    return x0 + (x1 - x0) * u


def extra_ops():
    """quạt toé (hiện sau chạm), hải âu, chớp mắt, lấp lánh, mây"""
    out = []
    # quạt toé: intro hiện ở TC; loop luôn hiện
    out.append(f"key intro toe_quat.alpha 0:0 {ft(TC - 0.01)}:0 {ft(TC + 0.08)}:1")
    out.append(f"key intro toe_quat.attachment 0:- {ft(TC - 0.01)}:toe_quat")
    out.append("key loop toe_quat.attachment 0:toe_quat")
    # hải âu: bay ngang từ ngoài trái, qua sau môi sóng, lọt sau thân sóng
    g0, g1 = 0.2, 3.9
    x0, x1 = -110, 790

    def gull(tb):
        u = (tb - g0) / (g1 - g0)
        x = lerp(x0, x1, u)
        # bay cao qua trên bong bóng, khuất sau bọt môi sóng, lộ ra trong lòng ống rồi lọt sau thân sóng
        y = keys_lerp(x, [(-110, 320), (430, 314), (580, 286), (790, 252)]) + 5 * math.sin(TAU * tb / 1.05)
        r = 3 * math.cos(TAU * tb / 1.05) - 2
        return x, y, r

    def gull_att(tl):
        cyc, tb = int(tl // LB) % NC, tl % LB
        if cyc not in GULL_CYCLES or tb < g0 or tb >= g1:
            return None
        # vỗ cánh từng đợt, xen lượn
        if 1.35 <= tb < 2.0 or tb >= 2.95:
            return "hai_au_2"
        return "hai_au_1" if int((tb - g0) / 0.14) % 2 == 0 else "hai_au_2"

    def loop_time(anim, t):
        return (t + L - D) % L if anim == "intro" else t

    def gull_keys(anim, dur):
        tr, ro, at = [], [], []
        last = "x"
        for k in range(int(round(dur * 15)) + 1):
            t = k / 15
            tb = loop_time(anim, t) % LB
            x, y, r = gull(min(max(tb, g0), g1))
            tr.append(f"{ft(t)}:{x - (-120):.1f},{y - rig.GULL_Y:.1f}")
            ro.append(f"{ft(t)}:{r:.2f}")
        for k in range(int(round(dur * 30)) + 1):  # attachment: đổi theo bước 1/30 s
            t = k / 30
            a = gull_att(loop_time(anim, t) - (1e-6 if anim == "loop" and k == int(round(dur * 30)) else 0))
            if a != last:
                at.append(f"{ft(t)}:{a or '-'}")
                last = a
        return [f"key {anim} hai_au.translate " + " ".join(tr), f"key {anim} hai_au.rotate " + " ".join(ro),
                f"key {anim} hai_au.attachment " + " ".join(at)]

    out += gull_keys("loop", L)
    out += gull_keys("intro", D)
    # chớp mắt (mí lật 3 khung): loop theo BLINKS; intro nhắm tịt lúc ván đập xuống mặt sóng rồi mở
    for nm in ("mi_trai", "mi_phai"):
        keys = [(0.0, None)]
        for cyc, ts in BLINKS.items():
            for tb in ts:
                keys += blink_keys(cyc * LB + tb)
        out.append(f"key loop {nm}.attachment " + " ".join(f"{ft(t)}:{(nm + '_' + str(v)) if v else '-'}" for t, v in keys))
        keys = [(0.0, None)] + blink_keys(TC - 0.04, closed_hold=0.16)
        out.append(f"key intro {nm}.attachment " + " ".join(f"{ft(t)}:{(nm + '_' + str(v)) if v else '-'}" for t, v in keys))
    # lấp lánh trên thân sóng: chớp nở, xoay, tắt (mỗi chu kỳ nhịp)
    sparks = [(0.55, 0.5, 1.2), (1.95, 0.45, 1.0), (3.25, 0.5, 1.1)]
    for k, (ts, dur, smax) in enumerate(sparks):
        b = f"ll{k + 1}"
        for anim, cd in (("loop", L), ("intro", D)):
            sc, ro, at = ["0:0,0"], ["0:0"], ["0:-"]
            for cyc in range(NC):
                tl0 = ts + cyc * LB
                t0 = tl0 if anim == "loop" else tl0 - (L - D)
                if t0 < 0 or t0 + dur > cd:
                    continue
                sc += [f"{ft(t0)}:0.1,0.1:easeOut", f"{ft(t0 + dur * 0.35)}:{smax:.2f},{smax:.2f}", f"{ft(t0 + dur)}:0,0:easeIn"]
                ro += [f"{ft(t0)}:0", f"{ft(t0 + dur)}:50"]
                at += [f"{ft(t0)}:lap_lanh", f"{ft(t0 + dur)}:-"]
            if len(at) > 1:
                out.append(f"key {anim} {b}.scale " + " ".join(sc))
                out.append(f"key {anim} {b}.rotate " + " ".join(ro))
                out.append(f"key {anim} {b}.attachment " + " ".join(at))
    # mây: trôi ngang chậm sang trái (đi hết đường trong một vòng loop), nhấp nhô 2 px; nhảy về lúc khuất
    for c in CLOUDS:
        bone, xs, xe, tj, ph = c
        for anim, cd in (("loop", L), ("intro", D)):
            ts = set(round(k * 0.3, 4) for k in range(int(cd / 0.3) + 1)) | {cd}
            jumps = []
            for kk in range(-1, 3):  # giờ nhảy (trong clip) của mây này
                tjc = tj + kk * L - ((L - D) if anim == "intro" else 0)
                if 0 < tjc <= cd + 1e-6:
                    jumps.append(tjc)
            for tjc in jumps:
                ts |= {round(tjc - 0.001, 4), round(tjc, 4)}
            pts = []
            for t in sorted(ts):
                if t < 0 or t > cd + 1e-6:
                    continue
                tl = loop_time(anim, t)
                x = cloud_x(c, tl)
                if any(abs(t - (tjc - 0.001)) < 1e-6 for tjc in jumps):
                    x = xe  # ngay trước lúc nhảy: ở cuối đường
                if any(abs(t - tjc) < 1e-6 for tjc in jumps):
                    x = xs if t < cd - 1e-6 or anim == "loop" else xs
                y = 2.0 * math.sin(TAU * tl / LB + ph)
                pts.append(f"{ft(t)}:{x - xs:.1f},{y:.2f}")
            out.append(f"key {anim} {bone}.translate " + " ".join(pts))
    return out


def main():
    os.makedirs(rig.OPS, exist_ok=True)
    # dựng lại rig (không anim) rồi thêm anim: chạy lại được nhiều lần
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

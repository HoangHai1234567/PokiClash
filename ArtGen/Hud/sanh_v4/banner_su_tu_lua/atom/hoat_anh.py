# -*- coding: utf-8 -*-
"""Animation banner "Tiểu Quỷ múa rồng" (mua_rong, 30 khung/giây): intro (2,4 s, không lặp) + loop (12 s, lặp khít).
Cách làm theo bản mẫu sanh_v4/atom/hoat_anh.py: mỗi kênh là một hàm theo giờ; loop tuần hoàn chu kỳ L (= 3 chu kỳ nhịp LB, mỗi
chu kỳ có biến thể riêng: chớp mắt, pháo hoa, độ trêu); intro(t) = loop(t - D) + lệch_vào(t), lệch về 0 hẳn trước 1,9 s.

Trò: Tiểu Quỷ múa gậy quả cầu lửa trêu rồng lồng đèn. Mỗi chu kỳ nhịp (4 s): trêu (hạ quả cầu sát miệng rồng) -> rồng lấy đà,
lao tới NGOẠM (sự kiện `ngoam`) -> Tiểu Quỷ giật gậy lên kịp, bật nhảy, quả cầu bùng to, tia lửa phụt -> rồng hụt, lắc đầu, phì khói
-> Tiểu Quỷ nhún nhảy múa gậy (điểm phá nhịp là cú ngoạm). Intro: Tiểu Quỷ thu người, quả cầu chỉ là đốm lửa nhỏ, rồng nấp sau sàn
-> vung gậy, quả cầu BỐC CHÁY (sự kiện `bung`, chùm tia bùng, khói) -> rồng vọt lên đuổi theo, há miệng. Pháo hoa nở (sự kiện `phao`).

Hạt: tia lửa (parabol, đuôi chĩa ngược hướng bay), cánh lửa (xoáy quanh quả cầu rồi bay lên), than hồng (bốc từ tóc), khói. Lịch phát
M lần / chu kỳ nhịp, slot = j mod N (đời < N.LB/M); hạt vắt qua mốc L nối sang đầu vòng; intro dùng cùng lịch dời D.

    py -3 -I ArtGen/Hud/sanh_v4/banner_su_tu_lua/atom/hoat_anh.py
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

LB = 4.0  # chu kỳ nhịp
NC = 3
L = LB * NC  # 12 s: đèn trời bay hết đường trong một vòng
D = 2.4
TC = 0.72  # quả cầu bốc cháy (intro)
TAU = 2 * math.pi
TS = 0.92  # giờ ngoạm trong chu kỳ nhịp
P = rig.P


def world(anim, ts, bones):
    ts = sorted(set(round(t, 4) for t in ts))
    out = {}
    for i in range(0, len(ts), 200):
        part = ts[i:i + 200]
        r = subprocess.run(rig.TSX + ["world", anim, ",".join(f"{t:.4f}" for t in part), ",".join(bones)],
                           cwd=HERE, capture_output=True, text=True, encoding="utf-8", env=rig.ENV)
        if r.returncode:
            print(r.stderr)
            raise SystemExit("world lỗi")
        for k, v in json.loads(r.stdout).items():
            out[round(float(k), 4)] = v
    return out


# ---------------------------------------------------------------- hàm tiện
def pbump(t, c, w, Pd=LB):
    d = ((t - c + Pd / 2) % Pd) - Pd / 2
    return math.exp(-(d / w) ** 2)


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


def pkeys(t, pts, Pd=LB):
    """keys_lerp tuần hoàn: pts trong [0, Pd), giá trị đầu = cuối"""
    t = t % Pd
    ext = [(pts[-1][0] - Pd, pts[-1][1])] + pts + [(pts[0][0] + Pd, pts[0][1])]
    return keys_lerp(t, ext)


def lerp(a, b, u):
    return a + (b - a) * u


W1 = TAU / 1.0
W2 = TAU / 2.0
WF = TAU / (2 / 3)  # lửa phấp phới: 6 nhịp / chu kỳ
WFF = TAU / 0.4  # lửa quả cầu: 10 nhịp / chu kỳ

# độ trêu theo chu kỳ (biến thể): chu kỳ 2 trêu sát hơn, rồng lao mạnh hơn
TEASE = [1.0, 0.8, 1.25]


def cyc_of(t):
    return int((t % L) // LB) % NC


# ---------------------------------------------------------------- Tiểu Quỷ
def hop_y(tb, k=1.0):
    """nhún: thu người trước cú giật (0,78), bật lên khi giật (0,98), đáp (1,2); 2 nhịp nhảy múa (2,1 / 3,1)"""
    return (-5 * k * pbump(tb, 0.74, 0.07) + 7 * k * pbump(tb, 1.0, 0.11) - 4 * pbump(tb, 1.24, 0.06)
            + 7 * pbump(tb, 2.1, 0.13) - 2.5 * pbump(tb, 2.36, 0.05) + 7 * pbump(tb, 3.1, 0.13) - 2.5 * pbump(tb, 3.36, 0.05))


def quy_y(t):
    return hop_y(t % LB, TEASE[cyc_of(t)])


def acc(fn, t, h=1 / 60):
    return (fn(t + h) - 2 * fn(t) + fn(t - h)) / (h * h)


AY_MAX = max(abs(acc(quy_y, k / 120)) for k in range(int(L * 120)))


def tay_rot(t):
    """gậy: múa 2 nhịp + vòng nhỏ; trêu (hạ quả cầu về phía rồng) rồi GIẬT lên lúc rồng ngoạm, về dần"""
    tb, k = t % LB, TEASE[cyc_of(t)]
    base = 5 * math.sin(W2 * t + 0.4) + 2.5 * math.sin(W1 * t + 1.1)
    tease = -8 * k * pbump(tb, 0.55, 0.22)
    return base + tease + 3 * yank_of(tb, k)


def yank_of(tb, k=1.0):
    """giật gậy: 0 -> 1 (0,74 -> 0,86), giữ, về dần tới 2,0"""
    return min(k, 1.1) * pkeys(tb, [(0.0, 0), (0.74, 0), (0.86, 1.0), (1.05, 1.0), (1.55, 0.15), (2.0, 0)])


def tay_vel(t, h=1 / 60):
    return (tay_rot(t + h) - tay_rot(t - h)) / (2 * h)


def loop_ch(t):
    t = t % L
    tb = t % LB
    cyc = cyc_of(t)
    k = TEASE[cyc]
    c = {}
    y = quy_y(t)
    c["quy.translate"] = (3 * math.sin(W2 * t + 0.3) + 6 * k * pbump(tb, 0.6, 0.25) - 7 * pbump(tb, 1.02, 0.18), y)
    a = acc(quy_y, t - 0.05) / AY_MAX  # +: đẩy lên -> nén
    sx = 1 + 0.07 * a + 0.015 * math.sin(W1 * t * 2)
    c["than.scale"] = (1 / sx ** 0.9, sx)  # xương than hướng lên: sx là dọc
    c["than.rotate"] = (2.2 * math.sin(W2 * t - 0.4) - 4 * k * pbump(tb, 0.58, 0.22) + 3 * pbump(tb, 1.0, 0.13)
                        - 2.5 * pbump(tb, 1.3, 0.12))
    a2 = acc(quy_y, t - 0.11) / AY_MAX
    c["dau.rotate"] = (2.8 * math.sin(W2 * t - 1.0) - 3 * k * pbump(tb, 0.62, 0.2) + 6 * pbump(tb, 1.05, 0.14)
                       - 4 * pbump(tb, 1.42, 0.16) - 1.5 * math.sin(W1 * (t - 0.1)))
    c["dau.scale"] = (1 - 0.04 * a2, 1 + 0.035 * a2)
    # tóc lửa: phấp phới (sóng chạy lên ngọn) + trễ theo nhún / ngả
    for i, (A, lag) in enumerate([(3.0, 0.0), (5.0, 0.06), (8.0, 0.12)]):
        c[f"toc{i + 1}.rotate"] = (A * math.sin(WF * (t - lag)) - (2 + 3 * i) * acc(quy_y, t - 0.09 - lag) / AY_MAX
                                   + (1.5 + i) * math.sin(W2 * (t - 0.25 - lag) - 0.4))
        c[f"toc{i + 1}.scale"] = (1 + 0.04 * (i + 1) * math.sin(WF * (t - lag) + 1.2), 1.0)
    c["toc_p.rotate"] = 7 * math.sin(WF * t + 1.7) - 5 * acc(quy_y, t - 0.12) / AY_MAX
    # gậy + quả cầu
    c["tay.rotate"] = tay_rot(t)
    c["tay.translate"] = (4 * math.sin(W1 * t) - 36 * yank_of(tb, k), 3 * math.cos(W1 * t) - 6 * yank_of(tb, k))
    flare = pbump(tb, 0.98, 0.14)
    c["ngoc.rotate"] = 5 * math.sin(WFF * t) + 3 * math.sin(W1 * t + 0.7)
    c["ngoc.scale"] = (1 + 0.04 * math.sin(WFF * t + 0.5) + 0.13 * flare, 1 + 0.05 * math.sin(WFF * t + 2.1) + 0.16 * flare)
    v = max(-1.5, min(1.5, tay_vel(t - 0.06) / 60))  # quất gậy -> lửa ngả ngược chiều
    c["lua1.rotate"] = 9 * math.sin(WFF * t - 0.7) - 10 * v
    c["lua2.rotate"] = 15 * math.sin(WFF * t - 1.6) - 16 * v
    c["lua1.scale"] = (1 + 0.08 * math.sin(WFF * t + 0.3) + 0.15 * flare, 1)
    # ---- rồng
    lunge = pkeys(tb, [(0.0, 0), (0.56, 0), (0.78, -0.35), (0.9, 1.0), (1.02, 1.0), (1.4, 0.15), (1.9, 0)])  # -: lấy đà lùi
    shake = pkeys(tb, [(0.0, 0), (1.05, 0), (1.2, 1), (1.36, -1), (1.52, 0.7), (1.7, -0.3), (1.9, 0)])
    for i in range(5):
        A, ph = BODY_WAVE[i]
        c[f"r{i + 1}.rotate"] = A * math.sin(W2 * t - ph) + BODY_LUNGE[i] * lunge * k
    c["dau_r.translate"] = (-34 * k * lunge, 4 * math.sin(W2 * t - 2.4) + 10 * k * lunge)
    c["dau_r.rotate"] = 2.2 * math.sin(W2 * t - 3.0) - 7 * k * lunge + 6 * shake
    jaw = pkeys(tb, [(0.0, 0), (0.5, 0), (0.78, 7), (SNAP0, 7), (SNAP1, 4), (1.45, 0)])
    c["ham.rotate"] = jaw + 1.5 * math.sin(W1 * t + 0.4)
    for i, (A, lag) in enumerate([(5.0, 0.0), (8.0, 0.08)]):
        c[f"rt{i + 1}.rotate"] = A * math.sin(W1 * (t - lag) + 0.5) + 10 * shake_lag(tb, 0.05 + lag) - 8 * lunge_lag(tb, 0.06 + lag, k)
    for i, (A, lag) in enumerate([(3.0, 0.0), (5.0, 0.07), (8.0, 0.14)]):
        c[f"rd{i + 1}.rotate"] = A * math.sin(W1 * (t - lag) + 2.0) - 9 * shake_lag(tb, 0.06 + lag) + 7 * lunge_lag(tb, 0.08 + lag, k)
    for i, (A, lag) in enumerate([(4.0, 0.05), (5.0, 0.1)]):
        c[f"bom{i + 1}.rotate"] = A * math.sin(W2 * (t - lag) - 2.6) + 6 * lunge_lag(tb, 0.1 + lag, k) - 4 * shake_lag(tb, 0.08 + lag)
    # ---- dây đèn lồng: đung đưa nhẹ, gió giật sau cú ngoạm
    gust = pbump(tb, 1.3, 0.45)
    for i in range(len(P["dl"])):
        ph = i * 0.9
        c[f"dl{i + 1}.rotate"] = 2.0 * math.sin(W2 * t - ph) + 3.5 * gust * math.sin(TAU * (tb - 0.95) / 0.8 - ph * 0.5)
        c[f"dl{i + 1}.translate"] = (3.0 * math.sin(W2 * t - ph + 0.8) + 4 * gust * math.sin(TAU * (tb - 0.95) / 0.8 - ph * 0.5 + 0.6),
                                     1.2 * math.sin(W1 * t - ph))
    return c


def lunge_lag(tb, lag, k):
    return k * pkeys(tb - lag, [(0.0, 0), (0.56, 0), (0.78, -0.35), (0.9, 1.0), (1.02, 1.0), (1.4, 0.15), (1.9, 0)])


def shake_lag(tb, lag):
    return pkeys(tb - lag, [(0.0, 0), (1.05, 0), (1.2, 1), (1.36, -1), (1.52, 0.7), (1.7, -0.3), (1.9, 0)])


# ---------------------------------------------------------------- lệch vào của intro
def intro_off(t):
    o = {}
    # Tiểu Quỷ: thu người (gậy hạ, quả cầu chỉ là đốm lửa), vung bật lên ở TC, đáp, về
    o["quy.translate"] = (keys_lerp(t, [(0, -6), (0.5, -8), (TC, 4), (1.0, 0)]),
                          keys_lerp(t, [(0, -4), (0.5, -9), (0.66, -10), (TC + 0.1, 9), (1.02, -4), (1.2, 1), (1.45, 0)]))
    sq = keys_lerp(t, [(0, 0.92), (0.5, 0.86), (0.64, 0.84), (TC + 0.05, 1.16), (0.98, 0.92), (1.14, 1.04), (1.32, 0.99), (1.5, 1.0)])
    o["than.scale"] = (sq, 1 / sq ** 0.9)  # xương than hướng lên: thành phần đầu là dọc
    o["than.rotate"] = keys_lerp(t, [(0, 8), (0.55, 10), (TC + 0.04, -7), (1.0, 3), (1.25, -1), (1.5, 0)])
    o["dau.rotate"] = keys_lerp(t, [(0, 6), (0.58, 8), (TC + 0.1, -8), (1.05, 4), (1.3, -1.5), (1.55, 0)])
    o["tay.rotate"] = keys_lerp(t, [(0, -26), (0.5, -30), (0.62, -32), (TC + 0.06, 3), (1.0, -5), (1.25, 1.5), (1.5, 0)])
    s = keys_lerp(t, [(0, 0.22), (0.62, 0.22), (TC, 0.3), (TC + 0.08, 1.24), (0.98, 0.9), (1.16, 1.05), (1.36, 1.0)])
    if t < TC:
        s *= 1 + 0.18 * math.sin(TAU * t / 0.16)  # đốm lửa chập chờn
    o["ngoc.scale"] = (s, s)
    for i, f in enumerate([0.6, 0.85, 1.1]):
        o[f"toc{i + 1}.rotate"] = f * keys_lerp(t - i * 0.04, [(0, 5), (0.6, 8), (TC + 0.08, -14), (1.02, 8), (1.22, -3), (1.45, 0)])
    # rồng: nấp thấp sau sàn (thân cúi xuống từ gốc), vọt lên đuổi quả cầu, quá đà rồi về
    up = keys_lerp(t, [(0, 1.0), (0.8, 1.0), (1.08, -0.12), (1.3, 0.05), (1.55, 0)])
    for i in range(5):
        o[f"r{i + 1}.rotate"] = BODY_SLEEP[i] * up
    o["dau_r.rotate"] = keys_lerp(t, [(0, 14), (0.4, 12), (0.8, 16), (1.0, -12), (1.22, 4), (1.45, 0)])
    o["dau_r.translate"] = (keys_lerp(t, [(0, 22), (0.8, 22), (1.02, -14), (1.25, 3), (1.45, 0)]),
                            keys_lerp(t, [(0, -52), (0.3, -48), (0.62, -55), (0.8, -52), (1.02, 12), (1.25, -3), (1.45, 0)]))
    o["ham.rotate"] = keys_lerp(t, [(0, 0), (WAKE, 0), (WAKE + 0.12, 10), (1.3, 6), (1.6, 0)])
    for i, f in enumerate([1.0, 1.4]):
        o[f"rt{i + 1}.rotate"] = f * keys_lerp(t - 0.05 * i, [(0, 6), (0.8, 6), (1.02, -18), (1.22, 10), (1.42, -4), (1.65, 0)])
    for i, f in enumerate([0.8, 1.2, 1.6]):
        o[f"rd{i + 1}.rotate"] = f * keys_lerp(t - 0.05 * i, [(0, -8), (0.8, -8), (1.04, 16), (1.26, -8), (1.46, 3), (1.7, 0)])
    for i in range(2):
        o[f"bom{i + 1}.rotate"] = keys_lerp(t - 0.06 * i, [(0, -6), (0.8, -6), (1.05, 12), (1.3, -5), (1.55, 0)])
    # đèn lồng giật lúc bốc cháy
    for i in range(len(P["dl"])):
        o[f"dl{i + 1}.rotate"] = 4 * math.exp(-max(0, t - TC) / 0.35) * math.sin(TAU * max(0, t - TC) / 0.7 - i * 0.5) if t > TC else 0.0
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


# ---------------------------------------------------------------- bone keys
def bone_ops():
    out = [f"anim.add intro dur={D} loop=false", f"anim.add loop dur={L} loop=true"]
    for ev in ("bung", "ngoam", "phao"):
        out.append(f"event.add {ev}")
    out.append(f"event intro {TC} bung")
    for k in range(NC):
        out.append(f"event loop {ft(TS - 0.02 + k * LB)} ngoam")
    tl = [k / 15 for k in range(int(round(L * 15)) + 1)]  # 15 mẫu / giây, nội suy thẳng (file gọn)
    chs = list(loop_ch(0).keys())
    LC = {t: loop_ch(t) for t in tl}
    for ch in chs:
        out.append(f"key loop {ch} " + " ".join(f"{ft(t)}:{fmt(LC[t][ch])}" for t in tl))
    ti = [round(k / 30, 4) for k in range(int(round(D * 30)) + 1)]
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
def schedule(M, N, life_max, seed, jitter=0.18):
    rng = random.Random(seed)
    dt = LB / M
    assert life_max < N * dt - 0.02, (life_max, N * dt)
    assert (NC * M) % N == 0, (M, N)
    base = [{"t": j * dt + rng.uniform(-jitter, jitter) * dt, **{f"r{q}": rng.random() for q in range(1, 8)}} for j in range(M)]
    out = []
    for k in range(NC):
        for j, e in enumerate(base):
            g = j + k * M
            out.append(dict(e, j=g, slot=g % N, t=e["t"] + k * LB))
    return out


def tia_traj(e, origin, boost):
    """tia lửa: bắn ra (thiên lên trên), rơi parabol, đuôi chĩa ngược hướng bay"""
    # quả cầu sát mép trên khung: 30 % bắn lên, còn lại bắn ngang hai bên (thiên xuống) cho thấy đường parabol
    if e["r7"] < 0.3:
        ang = math.radians(lerp(65, 115, e["r1"]))
    elif e["r7"] < 0.65:
        ang = math.radians(lerp(-40, 50, e["r1"]))
    else:
        ang = math.radians(lerp(130, 220, e["r1"]))
    sp = lerp(110, 290, e["r2"] ** 0.8) * (1 + 0.7 * boost)
    life = lerp(0.5, 0.82, e["r3"])
    s = lerp(0.6, 1.15, e["r4"] ** 1.2) * (1 + 0.25 * boost)
    rr = lerp(10, 34, e["r5"])
    a0 = TAU * e["r6"]
    return {"vx": math.cos(ang) * sp, "vy": math.sin(ang) * sp, "g": 420, "life": life, "s0": s, "s1": s * 0.45,
            "ox": origin[0] + rr * math.cos(a0), "oy": origin[1] + rr * math.sin(a0), "spin": None, "kind": "line"}


def canh_traj(e, origin, boost):
    """cánh lửa: xoáy quanh quả cầu (bán kính nở dần) rồi bay lên"""
    return {"kind": "spiral", "cx": origin[0], "cy": origin[1], "a0": TAU * e["r1"], "w": (1 if e["r2"] > 0.35 else -1) * lerp(2.6, 4.2, e["r3"]),
            "r0": lerp(46, 62, e["r4"]), "r1": lerp(74, 98, e["r5"]) * (1 + 0.25 * boost), "up": lerp(6, 22, e["r6"]),
            "life": lerp(0.9, 1.3, e["r7"]), "s0": lerp(0.75, 1.05, e["r4"]), "s1": 0.35}


def than_traj(e, origin, boost):
    """than hồng: bốc lên từ ngọn tóc, lắc ngang, nhỏ dần"""
    # bốc từ mép phải tóc lửa, trôi sang phải vào khoảng trời giữa tóc và gậy (phía trên là viền khung)
    return {"kind": "rise", "ox": origin[0] + lerp(-24, 8, e["r1"]), "oy": origin[1] + lerp(-30, 12, e["r2"]),
            "vy": lerp(20, 44, e["r3"]), "vx": lerp(10, 34, e["r4"]), "sw": lerp(5, 11, e["r5"]), "ph": TAU * e["r6"],
            "life": lerp(1.05, 1.5, e["r7"]), "s0": lerp(0.7, 1.15, e["r5"]), "s1": 0.3}


def pos_at(p, tau):
    k = p["kind"]
    if k == "line":
        return p["ox"] + p["vx"] * tau, p["oy"] + p["vy"] * tau - 0.5 * p["g"] * tau * tau
    if k == "spiral":
        u = tau / p["life"]
        r = lerp(p["r0"], p["r1"], ease_out(u, 2))
        a = p["a0"] + p["w"] * tau
        return p["cx"] + r * math.cos(a), p["cy"] + r * math.sin(a) * 0.7 + p["up"] * tau
    return p["ox"] + p["vx"] * tau + p["sw"] * math.sin(TAU * tau / 0.9 + p["ph"]), p["oy"] + p["vy"] * tau


def rot_at(p, tau, base):
    k = p["kind"]
    if k == "line":
        vx, vy = p["vx"], p["vy"] - p["g"] * tau
        return math.degrees(math.atan2(vx, -vy))
    if k == "spiral":
        # mũi cánh lửa chĩa theo tiếp tuyến (ảnh mũi hướng lên: góc = hướng bay - 90)
        h = 1 / 60
        x0, y0 = pos_at(p, max(0, tau - h))
        x1, y1 = pos_at(p, tau + h)
        return math.degrees(math.atan2(y1 - y0, x1 - x0)) - 90 + 180
    return base + 25 * math.sin(TAU * tau / 1.1)


def alpha_at(p, tau):
    life = p["life"]
    if tau < 0.05:
        return tau / 0.05
    f0 = life * 0.55
    if tau < f0:
        return 1.0
    return max(0.0, 1 - (tau - f0) / (life - f0)) ** 1.3


class Track:
    def __init__(self, bone, slot, att):
        self.bone, self.slot, self.att = bone, slot, att
        self.tr, self.rot, self.sc, self.al, self.at = [], [], [], [], []

    def add_life(self, p, t0, clip_dur, wrap, base_rot, scale_fn=None, alpha_fn=None, step=0.1):
        life = p["life"]
        n = max(2, int(math.ceil(life / step)))
        taus = sorted(set([life * k / n for k in range(n + 1)] + [0.05, life * 0.55]))
        prev = None
        samples = []
        for tau in taus:
            x, y = pos_at(p, tau)
            r = rot_at(p, tau, base_rot)
            if prev is not None:
                while r - prev > 180:
                    r -= 360
                while r - prev < -180:
                    r += 360
            prev = r
            s = scale_fn(p, tau) if scale_fn else lerp(p["s0"], p["s1"], tau / life)
            al = alpha_fn(p, tau) if alpha_fn else alpha_at(p, tau)
            samples.append((t0 + tau, (x, y), r, s, al))
        segs = [samples]
        iv = [(t0, min(t0 + life, clip_dur))] + ([(0.0, t0 + life - clip_dur)] if wrap and t0 + life > clip_dur else [])
        for a0, a1 in iv:
            for b0, b1 in getattr(self, "iv", []):
                if a0 < b1 - 1e-3 and b0 < a1 - 1e-3:
                    raise SystemExit(f"slot {self.slot} dùng chồng: {a0:.2f}-{a1:.2f} giao {b0:.2f}-{b1:.2f}")
        self.iv = getattr(self, "iv", []) + iv
        if t0 + life > clip_dur + 1e-6:
            tau_c = clip_dur - t0
            x, y = pos_at(p, tau_c)
            r = rot_at(p, tau_c, base_rot)
            before = [s for s in samples if s[0] < clip_dur - 1e-6]
            after = [s for s in samples if s[0] > clip_dur + 1e-6]
            if before:
                pr = before[-1][2]
                while r - pr > 180:
                    r -= 360
                while r - pr < -180:
                    r += 360
            sc = scale_fn(p, tau_c) if scale_fn else lerp(p["s0"], p["s1"], tau_c / life)
            al = alpha_fn(p, tau_c) if alpha_fn else alpha_at(p, tau_c)
            cut = (clip_dur, (x, y), r, sc, al)
            segs = [before + [cut]]
            if wrap:
                segs.append([(0.0, cut[1], cut[2], cut[3], cut[4])] + [(s[0] - clip_dur, *s[1:]) for s in after])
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
        sx = [(t, v if isinstance(v, tuple) else (v, v)) for t, v in sc]
        out.append(f"key {anim} {self.bone}.scale " + " ".join(f"{ft(t)}:{v[0]:.3f},{v[1]:.3f}" for t, v in sx))
        out.append(f"key {anim} {self.slot}.alpha " + " ".join(f"{ft(t)}:{v:.3f}" for t, v in al))
        out.append(f"key {anim} {self.slot}.attachment " + " ".join(f"{ft(t)}:{v or '-'}" for t, v in at))
        return out


TL_M, CL_M, TH_M = 20, 12, 10
TL_LIFE, CL_LIFE, TH_LIFE = 0.82, 1.3, 1.5


def boost_at(tl):
    return pbump(tl % LB, 0.97, 0.12)


def particle_ops():
    out = []
    sched = {"tl": schedule(TL_M, rig.N_TL, TL_LIFE, 31), "cl": schedule(CL_M, rig.N_CL, CL_LIFE, 32),
             "th": schedule(TH_M, rig.N_TH, TH_LIFE, 33)}
    LIFE = {"tl": TL_LIFE, "cl": CL_LIFE, "th": TH_LIFE}
    N = {"tl": rig.N_TL, "cl": rig.N_CL, "th": rig.N_TH}
    att = {"tl": "tia", "cl": "canh", "th": "than_hong"}
    traj = {"tl": tia_traj, "cl": canh_traj, "th": than_traj}
    tmin = {"tl": TC + 0.02, "cl": TC + 0.04, "th": 0.0}

    def intro_times(s, t_min):
        res = []
        for e in s:
            for kk in (-1, 0, 1):
                tau = e["t"] + D - L + kk * L
                if t_min <= tau < D:
                    res.append((tau, e))
        return res

    intro = {k: intro_times(sched[k], tmin[k]) for k in sched}
    need_loop = sorted(set(round(e["t"] % L, 4) for k in sched for e in sched[k]) |
                       set(round((tau - D) % L, 4) for k in intro for tau, _ in intro[k]))
    need_intro = sorted(set(round(tau, 4) for k in intro for tau, _ in intro[k]))
    bones = ["ngoc", "toc_p"]
    wl = world("loop", need_loop, bones)
    wi = world("intro", need_intro, bones)

    def origin(wd, t, kind):
        row = wd[round(t, 4)]
        if kind == "th":
            x, y, r = row["toc_p"]  # ngọn lưỡi lửa phải
            ln = math.hypot(P["toc_p"][1][0] - P["toc_p"][0][0], P["toc_p"][1][1] - P["toc_p"][0][1])
            return x + math.cos(math.radians(r)) * ln * 0.8, y + math.sin(math.radians(r)) * ln * 0.8
        x, y, _ = row["ngoc"]
        return x, y

    def sc_fn(p, tau):
        return lerp(p["s0"], p["s1"], (tau / p["life"]) ** 1.2)

    for kind in ("tl", "cl", "th"):
        tracks = [Track(f"{kind}{i}", f"{kind}{i}", att[kind]) for i in range(N[kind])]
        for e in sched[kind]:
            t0 = e["t"] % L
            p = traj[kind](e, origin(wl, t0, kind), boost_at(t0))
            tracks[e["slot"]].add_life(p, t0, L, True, e["r5"] * 360, sc_fn, step=0.1)
        for tr in tracks:
            out += tr.ops("loop", L)
        tracks = [Track(f"{kind}{i}", f"{kind}{i}", att[kind]) for i in range(N[kind])]
        for tau, e in intro[kind]:
            tl = (tau - D) % L
            o_ = origin(wl, tl, kind) if tau >= D - LIFE[kind] - 0.05 else origin(wi, tau, kind)
            p = traj[kind](e, o_, boost_at(tl))
            tracks[e["slot"]].add_life(p, tau, D, False, e["r5"] * 360, sc_fn, step=0.1)
        for tr in tracks:
            out += tr.ops("intro", D)

    # ---- chùm tia bùng lúc quả cầu bốc cháy (intro)
    wt = world("intro", [TC + 0.03], ["ngoc"])[round(TC + 0.03, 4)]
    cx, cy, _ = wt["ngoc"]
    rng = random.Random(41)
    for i in range(rig.N_NO):
        ang = TAU * (i + rng.uniform(-0.3, 0.3)) / rig.N_NO
        sp = lerp(280, 470, rng.random())
        p = {"kind": "line", "vx": math.cos(ang) * sp, "vy": math.sin(ang) * sp + 60, "g": 520, "life": lerp(0.6, 0.85, rng.random()),
             "s0": lerp(0.6, 0.9, rng.random()), "s1": 0.35, "ox": cx + 38 * math.cos(ang), "oy": cy + 38 * math.sin(ang), "spin": None}
        tr = Track(f"n{i}", f"n{i}", "tia")
        tr.add_life(p, TC + rng.uniform(0, 0.04), D, False, 0, step=0.05)
        out += tr.ops("intro", D)

    # ---- khói: kh0 phì từ miệng rồng sau cú ngoạm, kh1 bùng ở quả cầu lúc giật (loop, mỗi chu kỳ); kh2 lúc bốc cháy (intro)
    def puff(slot, anim, t0, x, y, life, s0, s1, dx, dy):
        tr = Track(slot, slot, "khoi")
        p = {"kind": "line", "vx": dx / life, "vy": dy / life, "g": 0, "life": life, "s0": s0, "s1": s1, "ox": x, "oy": y}

        def al(pp, tau):
            if tau < 0.06:
                return tau / 0.06 * 0.95
            return 0.95 * max(0.0, 1 - (tau - 0.06) / (life - 0.06)) ** 1.6

        def sc(pp, tau):
            return lerp(s0, s1, ease_out(tau / life, 2.5))

        p["life"] = life
        return tr, p, al, sc

    loop_ts = [TS + 0.06 + k * LB for k in range(NC)]
    need = sorted(set(round(t, 4) for t in loop_ts + [TS + 0.06 + k * LB - 0.0 for k in range(NC)]))
    wm = world("loop", need + [round(TS + 0.08 + k * LB, 4) for k in range(NC)], ["ham", "ngoc"])
    ham_len = math.hypot(P["ham"][1][0] - P["ham"][0][0], P["ham"][1][1] - P["ham"][0][1])
    for slot, bone, dx, dy, life, s0, s1, toff in (("kh0", "ham", -46, 30, 1.0, 0.25, 0.85, 0.06), ("kh1", "ngoc", -34, -14, 0.75, 0.22, 0.7, 0.08)):
        for anim, cd in (("loop", L), ("intro", D)):
            tr = Track(slot, slot, "khoi")
            for k in range(NC):
                tl0 = TS + toff + k * LB
                row = wm[round(tl0, 4)][bone]
                if slot == "kh0":  # trước chóp hàm (ngoài mõm)
                    x = row[0] + math.cos(math.radians(row[2])) * ham_len - 26
                    y = row[1] + math.sin(math.radians(row[2])) * ham_len + 26
                else:  # dưới trái quả cầu
                    x, y = row[0] - 40, row[1] - 30
                if anim == "intro":
                    t0 = tl0 - (L - D)
                    if t0 < 0 or t0 >= D:
                        continue
                else:
                    t0 = tl0
                _, p, al, sc = puff(slot, anim, t0, x, y, life, s0, s1, dx, dy)
                tr.add_life(p, t0, cd, anim == "loop", 0, sc, al, step=0.1)
            out += tr.ops(anim, cd)
    tr = Track("kh2", "kh2", "khoi")
    _, p, al, sc = puff("kh2", "intro", TC, cx - 10, cy + 6, 1.1, 0.5, 1.7, -30, 60)
    tr.add_life(p, TC + 0.02, D, False, 0, sc, al, step=0.1)
    out += tr.ops("intro", D)
    return out


# ---------------------------------------------------------------- nền: pháo hoa, đèn trời, sao, chớp mắt
# pháo hoa: (giờ trong loop, slot, x, y, cỡ)
FIREWORKS = [(0.25, 0, 452, 262, 0.8), (2.6, 1, 698, 268, 1.0), (4.9, 2, 590, 150, 0.75), (6.7, 0, 446, 258, 0.95),
             (8.55, 1, 690, 262, 0.9), (10.85, 2, 600, 146, 0.85)]
FW_LIFE = 1.35
INTRO_FW = (0.95, 1, 688, 262, 1.15)  # pháo hoa lớn riêng của intro, ngay sau lúc bốc cháy
DEN_X = [118, 468, 680, 905]
DEN_Y0, DEN_Y1 = -60, 400
BLINKS = {0: [2.55], 1: [2.3, 2.62], 2: [3.55]}
STARS = [(0.7, 1, 400, 300, 0.9), (2.9, 2, 990, 210, 1.0), (4.6, 1, 612, 318, 0.8), (6.3, 2, 958, 175, 0.9), (8.2, 1, 388, 296, 1.0),
         (10.1, 2, 640, 316, 0.85)]


def blink_keys(t0, hold=2.5 / 30):
    f = 1 / 30
    return [(t0, 1), (t0 + f, 2), (t0 + 2 * f, 3), (t0 + 2 * f + hold, 2), (t0 + 3 * f + hold, 1), (t0 + 4 * f + hold, None)]


def fw_track(slot, events, anim, cd):
    tr = Track(slot, slot, "phao")
    for (t0, x, y, s) in events:
        p = {"kind": "line", "vx": 0, "vy": -10 / FW_LIFE, "g": 0, "life": FW_LIFE, "s0": s, "s1": s, "ox": x, "oy": y}

        def sc(pp, tau, s=s):
            u = tau / FW_LIFE
            return s * (0.15 + 0.9 * ease_out(min(1, u / 0.3), 3) + 0.15 * max(0, u - 0.3))

        def al(pp, tau):
            u = tau / FW_LIFE
            if u < 0.04:
                return u / 0.04
            if u < 0.45:
                return 1.0
            return max(0.0, 1 - (u - 0.45) / 0.55) ** 1.5

        tr.add_life(p, t0, cd, anim == "loop", 0, sc, al, step=0.06)
    return tr


def extra_ops():
    out = []
    # pháo hoa
    for anim, cd in (("loop", L), ("intro", D)):
        for slot in range(rig.N_PH):
            ev = []
            for (tl, s_, x, y, sc) in FIREWORKS:
                if s_ != slot:
                    continue
                t0 = tl if anim == "loop" else tl - (L - D)
                if anim == "intro" and (t0 + FW_LIFE <= 0 or t0 >= D):
                    continue
                if anim == "intro" and t0 < 0:
                    continue  # pháo nở trước lúc intro bắt đầu: bỏ (intro mở màn trời sạch)
                ev.append((t0, x, y, sc))
            if anim == "intro" and slot == INTRO_FW[1]:
                ev.append((INTRO_FW[0], INTRO_FW[2], INTRO_FW[3], INTRO_FW[4]))
            if not ev:
                continue
            tr = fw_track(f"phao{slot}", ev, anim, cd)
            out += tr.ops(anim, cd)
        evs = [tl if anim == "loop" else tl - (L - D) for (tl, *_r) in FIREWORKS]
        evs = [t for t in evs if 0 <= t < cd] + ([INTRO_FW[0]] if anim == "intro" else [])
        for t in sorted(evs):
            out.append(f"event {anim} {ft(t + 0.02)} phao")
    # đèn trời: bay lên chậm, lắc nhẹ, đi hết đường trong một vòng (nhảy về lúc khuất dưới mép)
    for k in range(rig.N_DEN):
        ph = (k + 0.5) / rig.N_DEN  # không chiếc nào nhảy về đúng mốc nối vòng
        for anim, cd in (("loop", L), ("intro", D)):
            tr_, ro_, at_ = [], [], []
            ts = [round(q * 0.2, 4) for q in range(int(cd / 0.2) + 1)]
            if ts[-1] < cd:
                ts.append(cd)
            jumps = []
            for kk in range(-1, 3):
                tj = (1 - ph) * L + kk * L - ((L - D) if anim == "intro" else 0)
                if 0 < tj < cd:
                    jumps.append(tj)
            ts = sorted(set(ts + [round(j - 0.001, 4) for j in jumps] + [round(j, 4) for j in jumps]))
            for t in ts:
                tl = (t + (L - D)) % L if anim == "intro" else t % L
                u = (tl / L + ph) % 1.0
                if any(abs(t - (j - 0.001)) < 1e-6 for j in jumps):
                    u = 1.0
                y = lerp(DEN_Y0, DEN_Y1, u)
                x = DEN_X[k] + 7 * math.sin(TAU * tl / 4.0 + k * 1.3)
                tr_.append(f"{ft(t)}:{x:.1f},{y:.1f}")
                ro_.append(f"{ft(t)}:{4 * math.sin(TAU * tl / 4.0 + k * 1.3 + 0.8):.2f}")
            at_ = ["0:den"]
            out.append(f"key {anim} den{k}.translate " + " ".join(tr_))
            out.append(f"key {anim} den{k}.rotate " + " ".join(ro_))
            out.append(f"key {anim} den{k}.attachment " + " ".join(at_))
    # sao lấp lánh
    for anim, cd in (("loop", L), ("intro", D)):
        for slot in (1, 2):
            sc, ro, at, tr = ["0:0,0"], ["0:0"], ["0:-"], []
            for (tl, s_, x, y, smax) in STARS:
                if s_ != slot:
                    continue
                t0 = tl if anim == "loop" else tl - (L - D)
                dur = 0.7
                if t0 < 0 or t0 + dur > cd:
                    continue
                tr += [f"{ft(max(0, t0 - 0.01))}:{x},{y}", f"{ft(t0 + dur)}:{x},{y}"]
                sc += [f"{ft(t0)}:0.1,0.1:easeOut", f"{ft(t0 + dur * 0.35)}:{smax:.2f},{smax:.2f}", f"{ft(t0 + dur)}:0,0:easeIn"]
                ro += [f"{ft(t0)}:0", f"{ft(t0 + dur)}:60"]
                at += [f"{ft(t0)}:sao", f"{ft(t0 + dur)}:-"]
            if len(at) > 1:
                out.append(f"key {anim} sao{slot}.translate " + " ".join(tr))
                out.append(f"key {anim} sao{slot}.scale " + " ".join(sc))
                out.append(f"key {anim} sao{slot}.rotate " + " ".join(ro))
                out.append(f"key {anim} sao{slot}.attachment " + " ".join(at))
    # chớp mắt
    for nm in ("mi_trai", "mi_phai"):
        keys = [(0.0, None)]
        for cyc, ts in BLINKS.items():
            for tb in ts:
                keys += blink_keys(cyc * LB + tb)
        out.append(f"key loop {nm}.attachment " + " ".join(f"{ft(t)}:{(nm + '_' + str(v)) if v else '-'}" for t, v in keys))
        # intro: nheo mắt lúc thu người lấy đà, nhắm tịt lúc quả cầu bùng, mở to
        keys = [(0.0, None), (0.36, 1), (0.42, 2), (TC - 0.02, 3), (TC + 0.12, 2), (TC + 0.16, 1), (TC + 0.2, None)]
        out.append(f"key intro {nm}.attachment " + " ".join(f"{ft(t)}:{(nm + '_' + str(v)) if v else '-'}" for t, v in keys))
    # mí rồng: chớp khác nhịp Tiểu Quỷ; nhắm tịt lúc ngoạm (0,86 - 1,02) rồi mở; intro: chói mắt lúc quả cầu bùng
    for nm in ("mr_trai", "mr_phai"):
        keys = [(0.0, None)]
        for cyc in range(NC):
            b0 = cyc * LB
            for tb in DRAGON_BLINKS[cyc]:
                keys += blink_keys(b0 + tb)
        keys.sort(key=lambda q: q[0])
        out.append(f"key loop {nm}.attachment " + " ".join(f"{ft(t)}:{(nm + '_' + str(v)) if v else '-'}" for t, v in keys))
        keys = [(0.0, None)] + blink_keys(1.62)  # tỉnh dậy rồi chớp một cái
        out.append(f"key intro {nm}.attachment " + " ".join(f"{ft(t)}:{(nm + '_' + str(v)) if v else '-'}" for t, v in keys))
    # khung đầu khép (ngoạm) + ẩn hàm dưới: loop mỗi chu kỳ [SNAP0, SNAP1); intro: ngủ khép miệng nhắm mắt tới lúc tỉnh (WAKE)
    for anim, cd in (("loop", L), ("intro", D)):
        hk, jk = [(0.0, "rong_dau")], [(0.0, "rong_ham")]
        if anim == "loop":
            for cyc in range(NC):
                b0 = cyc * LB
                hk += [(b0 + SNAP0, "rong_dau_khep"), (b0 + SNAP1, "rong_dau")]
                jk += [(b0 + SNAP0, None), (b0 + SNAP1, "rong_ham")]
        else:
            hk = [(0.0, "rong_dau_khep"), (WAKE, "rong_dau")]
            jk = [(0.0, None), (WAKE, "rong_ham")]
        out.append(f"key {anim} rong_dau.attachment " + " ".join(f"{ft(t)}:{v}" for t, v in hk))
        out.append(f"key {anim} rong_ham.attachment " + " ".join(f"{ft(t)}:{v or '-'}" for t, v in jk))
    return out


DRAGON_BLINKS = {0: [3.1], 1: [2.05, 2.37], 2: [1.75]}
SNAP0, SNAP1 = 0.86, 1.06  # khung ngoạm (đầu khép) trong mỗi chu kỳ
WAKE = 0.84  # intro: rồng tỉnh, há miệng
# sóng thân rồng (r1 ở mép cắt trên .. r5 ở cổ): (biên độ độ, pha); khúc giữa (lộ trong khung) uốn rõ, cổ gần như đứng để đầu cổ
# luôn nằm sau bờm; BODY_LUNGE: thân nhoài theo cú lao; BODY_SLEEP: thân rũ thấp lúc ngủ đầu intro
BODY_WAVE = [(1.5, 0.0), (3.2, 0.8), (4.2, 1.6), (-3.0, 2.4), (-2.2, 3.2)]
BODY_LUNGE = [0.0, 1.2, 2.0, -1.6, -1.6]
BODY_SLEEP = [2.0, 3.0, 3.0, -2.0, -3.0]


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
    print(rig.atom("do", "anim.reduce loop tol=0.06; anim.reduce intro tol=0.05").strip())
    print(rig.atom("lint", check=False).strip())
    print(rig.atom("q", "anims").strip())


if __name__ == "__main__":
    main()

# -*- coding: utf-8 -*-
"""Animation banner "Sọ Thạch phi nước đại" (mã phi_bui, 30 khung/giây): intro (không lặp) + loop (lặp khít). Chép cách làm từ
sanh_v4/atom/hoat_anh.py (bản mẫu Tí Tách).

- Mỗi kênh là một hàm theo giờ; loop tuần hoàn L = NC x LB (nhịp LB = 4 s: 10 bước phi 0,4 s + một cú nhảy vọt phá nhịp ở 0,6..1,1 s);
  intro(t) = loop(t - D) + lệch_vào(t), lệch về 0 trước ~1,7 s (cuối intro trùng đầu loop).
- Phi nước đại: 4 chân luân phiên (sau xa, sau gần, trước xa, trước gần; chống 40 % bước rồi vung), hông và ngực nảy lệch pha, sọ trễ
  và nén giãn khi đáp; chân chống bám mặt tảng đá (tính FK: co / duỗi chân cho bàn chân chạm đúng mặt đá), vung thì co lên.
- Tảng đá lăn đều (3 vòng / loop), nảy lên khi nhảy; khăn đỏ là chuỗi xương ngọn trễ, phấp phới theo gió + theo nhún.
- Bụi lở: chuỗi mép trước cuộn tới / lùi, phồng; cụm bụi tím tách ra rồi tan; đá lăn trong bụi.
- Nền: 3 núi trôi parallax (đi hết đường trong một vòng loop, nhảy về lúc khuất sau khối bụi), 2 mây trôi; kền kền bay qua chu kỳ
  0 và 2; chớp mắt 3 khung mí (chớp đơn / đúp khác nhau mỗi chu kỳ), nheo mắt lúc đáp.
- Hạt (lịch M lần / chu kỳ nhịp, slot = j mod N, đời < N.LB/M; hạt vắt qua mốc L nối sang đầu vòng; intro dùng cùng lịch dời D):
  sỏi / mảnh tinh thể văng từ chân, bụi kem bốc sau đá, bụi tím tan từ mép khối bụi; intro thêm chùm nổ lúc đáp (sự kiện cham).

    py -3 -I ArtGen/Hud/sanh_v4/banner_thach_nhan/atom/hoat_anh.py
"""
import math
import os
import random
import sys

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rig  # noqa: E402

TS = 0.4  # một bước phi
LB = 4.0  # chu kỳ nhịp
NC = 3
L = LB * NC  # 12 s
D = 2.4  # intro
TC = 0.8  # intro: đáp xuống đỉnh đá
T_UP, T_DN = 0.6, 1.1  # nhảy vọt trong mỗi chu kỳ nhịp (cất / đáp)
FPS = 30
TAU = 2 * math.pi
ROT_L = -1080.0  # đá xoay 3 vòng (cùng chiều kim đồng hồ: lăn sang phải) mỗi loop


# ---------------------------------------------------------------- hàm tiện
def smooth(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def ease_out(x, p=3):
    x = min(1.0, max(0.0, x))
    return 1 - (1 - x) ** p


def bump(t, c, w):
    return math.exp(-((t - c) / w) ** 2)


def pbump(t, c, w, P=LB):
    d = ((t - c + P / 2) % P) - P / 2
    return math.exp(-(d / w) ** 2)


def keys_lerp(t, pts):
    if t <= pts[0][0]:
        return pts[0][1]
    for (t0, v0), (t1, v1) in zip(pts, pts[1:]):
        if t <= t1:
            return v0 + (v1 - v0) * smooth((t - t0) / (t1 - t0))
    return pts[-1][1]


def lerp(a, b, u):
    return a + (b - a) * u


# ---------------------------------------------------------------- nhảy vọt (theo giờ trong chu kỳ nhịp tb)
def leap_w(tb):
    """trọng số dáng bay của chân: lên từ 0,46 (lấy đà) tới 0,6, giữ tới 1,1, về hết ở 1,3"""
    return smooth((tb - 0.46) / 0.14) * (1 - smooth((tb - T_DN) / 0.2))


def leap_y(tb):
    """độ cao tướng so với đỉnh đá: nhún lấy đà, vòng cung bay, nén lúc đáp"""
    y = -7 * bump(tb, 0.53, 0.06)
    if T_UP <= tb <= T_DN:
        u = (tb - T_UP) / (T_DN - T_UP)
        y += 7 * 4 * u * (1 - u)
    y += -8 * bump(tb, T_DN + 0.05, 0.06) + 2.5 * bump(tb, T_DN + 0.2, 0.07)
    return y


def leap_vy(tb, h=1 / 120):
    return (leap_y(tb + h) - leap_y(tb - h)) / (2 * h)


def rock_hop(tb):
    """tảng đá lăn qua gờ: hẫng xuống dưới chân khi tướng bật lên (hở chân ~40 px), nảy lại đón tướng lúc đáp"""
    y = 0.0
    if T_UP + 0.02 <= tb <= T_DN - 0.02:
        u = (tb - T_UP - 0.02) / (T_DN - T_UP - 0.04)
        y -= 34 * math.sin(math.pi * u) ** 1.2
    return y - 4 * bump(tb, T_DN + 0.04, 0.05)


# ---------------------------------------------------------------- kênh thân / bụi của loop (tl trong [0, L))
def loop_body(tl):
    tb = tl % LB
    s = (tl / TS) % 1.0
    w = leap_w(tb)
    g = 1 - w  # phần phi
    c = {}
    # cụm đá + tướng: nảy theo mặt đường gồ ghề (chu kỳ 0,8 s) + nảy khi nhảy
    c["lan.translate"] = (1.5 * math.sin(TAU * tl / 2.0), 1.6 * math.sin(TAU * tl / 0.8))
    c["da.translate"] = (0.0, rock_hop(tb))
    c["da.rotate"] = ROT_L * tl / L
    # nhún phi: cao nhất ở pha bay (s 0,55), thấp nhất lúc chân trước đáp; nhảy vọt cộng thêm
    by = 6.0 * math.cos(TAU * (s - 0.55))
    c["chay.translate"] = (2.5 * math.sin(TAU * (s - 0.1)) * g + 14 * bump(tb, 0.86, 0.2), by * g + leap_y(tb))
    # hông / ngực nảy lệch pha (thân bập bênh), sọ trễ
    pitch = 4.5 * math.sin(TAU * (s - 0.15))
    c["than.rotate"] = pitch * g + 8 * bump(tb, 0.68, 0.1) - 7 * bump(tb, 1.0, 0.09) - 3 * bump(tb, T_DN + 0.06, 0.06)
    land = math.exp(-((((s - 0.08) + 0.5) % 1 - 0.5) / 0.09) ** 2)  # nhịp đáp chân trước trong mỗi bước
    sx = 1 + 0.04 * math.cos(TAU * (s - 0.55)) * g
    sx *= 1 + 0.06 * bump(tb, 0.63, 0.05) - 0.04 * bump(tb, 0.53, 0.05) + 0.1 * bump(tb, T_DN + 0.04, 0.05) - 0.03 * bump(tb, T_DN + 0.18, 0.06)
    c["bung.scale"] = (sx, 1 / sx ** 0.9)
    c["nguc.rotate"] = -2.0 * math.sin(TAU * (s - 0.25)) * g - 3 * bump(tb, 0.7, 0.1) + 4 * bump(tb, 1.04, 0.09)
    c["duoi.rotate"] = 10 * math.sin(TAU * (s - 0.35)) * g + 14 * bump(tb, 0.8, 0.15)
    c["so.rotate"] = -2.5 * math.sin(TAU * (s - 0.3)) * g - 9 * bump(tb, 0.72, 0.1) + 7 * bump(tb, 1.08, 0.08) - 2 * bump(tb, 1.3, 0.1)
    sq = 0.035 * land * g + 0.11 * bump(tb, T_DN + 0.05, 0.05) - 0.05 * bump(tb, T_DN + 0.2, 0.06) - 0.05 * bump(tb, 0.65, 0.06)
    c["so.scale"] = (1 + sq, 1 / (1 + sq) ** 1.1)
    # khăn: phấp phới (sóng chạy từ nút ra ngọn) + quất theo vận tốc nhảy (ngọn trễ)
    vy = [leap_vy(tb - 0.05 * (i + 1)) / 600 for i in range(3)]
    for i, (A, B, C) in enumerate([(2.5, 1.8, 4), (4.0, 2.6, 6.5), (6.0, 3.8, 9)]):
        c[f"ka{i + 1}.rotate"] = A * math.sin(TAU * (tl / TS) - 1.1 * i) + B * math.sin(TAU * tl / 2.0 - 0.5 * i) - C * vy[i] \
            + 2.5 * math.cos(TAU * (s - 0.55 - 0.12 * i)) * g
    for i, (A, B, C) in enumerate([(3.2, 2.2, 5), (5.5, 3.2, 8)]):
        c[f"kb{i + 1}.rotate"] = A * math.sin(TAU * (tl / TS) - 1.1 * i - 1.7) + B * math.sin(TAU * tl / 2.0 - 0.5 * i + 1.0) - C * vy[i + 1] \
            + 2.0 * math.cos(TAU * (s - 0.6 - 0.12 * i)) * g
    c["khan.rotate"] = 2 * math.sin(TAU * (s - 0.3)) * g
    # bụi lở: mỗi cụm mép trước cuộn vòng (tới / lên / lùi / xuống), pha chạy từ dưới lên vòm; phồng ra (>= 1); sau cú đáp bụi trào tới
    for i, A in enumerate([7.0, 9.0, 11.0, 13.0, 13.0, 14.0, 12.0]):
        ph = TAU * tl / 2.0 - 0.6 * i
        surge = 14 * pbump(tb, T_DN + 0.25 + 0.06 * i, 0.22)
        c[f"b{i + 1}.translate"] = (A * math.sin(ph) + surge, 0.65 * A * math.cos(ph))
        sc = 1 + 0.06 * (1 + math.sin(ph - 0.8)) / 2 + 0.035 * pbump(tb, T_DN + 0.3 + 0.06 * i, 0.25)
        c[f"b{i + 1}.scale"] = (sc, sc)
    for k in range(1, rig.INFO["n_bui_le"] + 1):
        c[f"bl{k}.translate"] = (3 * math.sin(TAU * tl / 2.0 + 1.3 * k), 4 * math.cos(TAU * tl / 2.0 + 1.3 * k))
        sc = 1 + 0.06 * math.sin(TAU * tl / 2.0 + 2 * k)
        c[f"bl{k}.scale"] = (sc, sc)
    return c


# ---------------------------------------------------------------- lệch vào của intro
def intro_off(t):
    o = {}
    # phóng ra khỏi đám bụi từ ngoài mép trái, vòng cung, đáp đỉnh đá ở TC, quá đà rồi về
    x = keys_lerp(t, [(0.0, -720), (TC, 26), (1.0, -9), (1.2, 3), (1.45, 0)])
    if t < TC:
        x = -720 + (720 + 26) * ease_out(t / TC, 2.0)
    y = 0.0
    if t < TC:
        u = t / TC
        y = 10 * (1 - u) + 16 * math.sin(math.pi * u) * (1 - u)
    y += keys_lerp(t, [(0, 0), (TC - 0.01, 0), (TC + 0.05, -13), (0.98, 5), (1.15, -1.5), (1.32, 0)])
    o["lan.translate"] = (x, y)
    o["da.rotate"] = 260 * (1 - min(1.0, t / TC)) ** 2  # quay nhanh hơn khi bay, về nhịp lăn lúc đáp
    o["chay.translate"] = (0.0, keys_lerp(t, [(0, 3), (TC - 0.06, 3), (TC + 0.03, -9), (1.02, 3), (1.2, -1), (1.4, 0)]))
    sx = keys_lerp(t, [(0, 1.09), (TC - 0.06, 1.09), (TC + 0.03, 0.86 ** -1), (TC + 0.16, 0.95), (TC + 0.3, 1.03), (TC + 0.48, 1.0)])
    o["bung.scale"] = (sx, 1 / sx ** 0.9)
    o["than.rotate"] = keys_lerp(t, [(0, -6), (TC - 0.1, -6), (TC + 0.04, -9), (1.0, 4), (1.2, -1), (1.4, 0)])
    o["nguc.rotate"] = keys_lerp(t, [(0, 4), (TC - 0.1, 4), (TC + 0.05, 5), (1.02, -3), (1.25, 0)])
    o["so.rotate"] = keys_lerp(t, [(0, -6), (TC - 0.08, -6), (TC + 0.06, 9), (1.05, -4), (1.25, 1.5), (1.45, 0)])
    sq = keys_lerp(t, [(0, 0), (TC - 0.01, 0), (TC + 0.04, 0.14), (TC + 0.17, -0.06), (TC + 0.3, 0.025), (TC + 0.48, 0)])
    o["so.scale"] = (1 + sq, 1 / (1 + sq) ** 1.1)
    o["duoi.rotate"] = keys_lerp(t, [(0, 18), (TC - 0.05, 18), (TC + 0.08, -12), (1.1, 5), (1.35, 0)])
    # khăn: bay thì duỗi thẳng ra sau (ngọn ngóc), đáp thì quất xuống, phấp phới tắt dần (ngọn trễ hơn)
    for i, f in enumerate([0.6, 0.85, 1.1]):
        o[f"ka{i + 1}.rotate"] = f * keys_lerp(t - 0.04 * i, [(0, -8), (TC - 0.05, -8), (TC + 0.07, 16), (0.98, -9), (1.14, 4), (1.32, 0)])
    for i, f in enumerate([0.7, 1.0]):
        o[f"kb{i + 1}.rotate"] = f * keys_lerp(t - 0.04 * i, [(0, -6), (TC - 0.05, -6), (TC + 0.07, 14), (1.0, -8), (1.16, 3), (1.34, 0)])
    # bụi: lúc đầu co về (đang cuộn tới), trào ra sau khi tướng phóng qua, quá đà rồi về
    for i in range(7):
        dx = keys_lerp(t - 0.05 * i, [(0, -34), (0.12, -34), (0.55, 20), (0.95, -5), (1.3, 0)])
        o[f"b{i + 1}.translate"] = (dx, 0.3 * dx)
        sc = keys_lerp(t - 0.05 * i, [(0, 0.97), (0.15, 0.97), (0.55, 1.07), (0.95, 0.995), (1.3, 1.0)])
        o[f"b{i + 1}.scale"] = (sc, sc)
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


def neutral(ch):
    return (1.0, 1.0) if ch.endswith("scale") else ((0.0, 0.0) if ch.endswith("translate") else 0.0)


def body(anim, t):
    if anim == "loop":
        return loop_body(t % L)
    lv = loop_body((t - D) % L)
    off = intro_off(t)
    out = {}
    for ch in dict.fromkeys(list(lv) + list(off)):
        out[ch] = combine(ch, lv.get(ch, neutral(ch)), off.get(ch))
    return out


# ---------------------------------------------------------------- chân (FK, bám mặt đá)
LEG_PHASE = {"s2": 0.0, "s1": 0.08, "t2": 0.45, "t1": 0.53}
LEG_RANGE = {"s1": (-72, -145), "s2": (-75, -140), "t1": (-24, -106), "t2": (-30, -108)}  # (vung tới, đạp lui) góc thế giới
LEG_FLY = {"s1": -150, "s2": -142, "t1": -26, "t2": -34}  # dáng bay
STANCE = 0.4


def rotp(p, o, ang):
    c, s_ = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    dx, dy = p[0] - o[0], p[1] - o[1]
    return o[0] + c * dx - s_ * dy, o[1] + s_ * dx + c * dy


def legs(anim, t, st):
    tl = t % L if anim == "loop" else (t - D) % L
    tb = tl % LB
    s = (tl / TS) % 1.0
    w = leap_w(tb)
    if anim == "intro":
        w = max(w, 1 - smooth((t - (TC - 0.04)) / 0.3))
    lx, ly = st["lan.translate"]
    cx, cy = st["chay.translate"]
    a_than = st["than.rotate"]
    a_nguc = st["nguc.rotate"]
    # vị trí thế giới (trong hệ của đá: trừ lan) các gốc xương
    o_than = (rig.THAN[0][0] + cx, rig.THAN[0][1] + cy)
    o_nguc = rotp((rig.THAN[1][0] + cx, rig.THAN[1][1] + cy), o_than, a_than)
    out = {}
    da = rig.DA
    for k, (piv, foot) in rig.LEGS.items():
        L0 = math.hypot(foot[0] - piv[0], foot[1] - piv[1])
        a_setup = math.degrees(math.atan2(foot[1] - piv[1], foot[0] - piv[0]))
        if k.startswith("s"):
            pw = rotp((piv[0] + cx, piv[1] + cy), o_than, a_than)
            par = a_than
        else:
            p1 = rotp((piv[0] + cx, piv[1] + cy), o_than, a_than)
            pw = rotp(p1, o_nguc, a_nguc)
            par = a_than + a_nguc
        u = (s - LEG_PHASE[k]) % 1.0
        fwd, back = LEG_RANGE[k]
        if u < STANCE:
            ang = fwd + (back - fwd) * (u / STANCE)
            f = 1.0
        else:
            v = (u - STANCE) / (1 - STANCE)
            ang = back + (fwd - back) * smooth(v)
            f = 1 - 0.24 * math.sin(math.pi * v)
        ang = lerp(ang, LEG_FLY[k], w)
        f = lerp(f, 0.92, w)
        # bám mặt đá (hệ đá, tâm da): chống thì co / duỗi cho chạm mặt; vung thì không cắm xuống đá
        def foot_y_err(ff):
            fx = pw[0] + L0 * ff * math.cos(math.radians(ang))
            fy = pw[1] + L0 * ff * math.sin(math.radians(ang))
            dx = fx - da[0]
            surf = da[1] + math.sqrt(max(0.0, rig.DA_R ** 2 - dx * dx)) - rig.DA_OFF if abs(dx) < rig.DA_R else -1e9
            return fy - surf
        if w < 0.5:
            if u < STANCE:
                lo, hi = 0.55, 1.18
                if foot_y_err(hi) > 0:
                    f = hi  # không với tới: duỗi hết cỡ cho phép
                elif foot_y_err(lo) < 0:
                    f = lo
                else:
                    for _ in range(30):
                        mid = (lo + hi) / 2
                        if foot_y_err(mid) > 0:
                            lo = mid
                        else:
                            hi = mid
                    f = (lo + hi) / 2
            else:
                if foot_y_err(f) < 3:
                    lo, hi = 0.5, f
                    for _ in range(25):
                        mid = (lo + hi) / 2
                        if foot_y_err(mid) < 3:
                            hi = mid
                        else:
                            lo = mid
                    f = lo
        out[f"chan_{k}.rotate"] = ang - a_setup - par
        out[f"chan_{k}.scale"] = (f, 1 / math.sqrt(f))
    return out


def channels(anim, t):
    st = body(anim, t)
    st.update(legs(anim, t, st))
    return st


# ---------------------------------------------------------------- định dạng
def fmt(v):
    if isinstance(v, tuple):
        return f"{v[0]:.3f},{v[1]:.3f}".replace(".000", "")
    return f"{v:.3f}"


def ft(t):
    return f"{t:.4f}".rstrip("0").rstrip(".") or "0"


def bone_ops():
    out = [f"anim.add intro dur={D} loop=false", f"anim.add loop dur={L} loop=true",
           "event.add cham", "event.add bat", "event.add dap", f"event intro {TC} cham"]
    for k in range(NC):
        out.append(f"event loop {ft(T_UP + k * LB)} bat")
        out.append(f"event loop {ft(T_DN + k * LB)} dap")
    # loop: lấy mẫu 1/30 s (bước phi 0,4 s cần đủ khoá), anim.reduce bỏ khoá thừa
    tl = [k / 30 for k in range(int(round(L * 30)) + 1)]
    samples = [channels("loop", t) for t in tl]
    for ch in samples[0]:
        out.append(f"key loop {ch} " + " ".join(f"{ft(t)}:{fmt(sm[ch])}" for t, sm in zip(tl, samples)))
    ti = [k / 30 for k in range(int(round(D * 30)) + 1)]
    samples = [channels("intro", t) for t in ti]
    for ch in samples[0]:
        out.append(f"key intro {ch} " + " ".join(f"{ft(t)}:{fmt(sm[ch])}" for t, sm in zip(ti, samples)))
    return out


# ---------------------------------------------------------------- hạt
def schedule(M, N, life_max, seed, skip=None):
    rng = random.Random(seed)
    dt = LB / M
    assert life_max < N * dt - 0.02, (life_max, N * dt)
    assert (NC * M) % N == 0, (M, N)
    base = []
    for j in range(M):
        e = {"t": j * dt + rng.uniform(-0.18, 0.18) * dt}
        for q in range(8):
            e[f"r{q}"] = rng.random()
        base.append(e)
    out = []
    for k in range(NC):
        for j, e in enumerate(base):
            g = j + k * M
            tb = e["t"] % LB
            out.append(dict(e, j=g, slot=g % N, t=e["t"] + k * LB, skip=bool(skip and skip(tb))))
    return out


def pos_at(p, tau):
    return p["ox"] + p["vx"] * tau, p["oy"] + p["vy"] * tau - 0.5 * p["g"] * tau * tau


def alpha_at(p, tau):
    life = p["life"]
    fin = p.get("fin", 0.05)
    if tau < fin:
        return tau / fin
    f0 = life * p.get("hold", 0.6)
    if tau < f0:
        return 1.0
    return max(0.0, 1 - (tau - f0) / (life - f0)) ** 1.3


def size_at(p, tau):
    u = tau / p["life"]
    if not p.get("grow"):
        return lerp(p["s0"], p["s1"], u)
    if u < 0.6:  # bụi nở nhanh rồi chậm
        return lerp(p["s0"], p["s1"], ease_out(u / 0.6, 2))
    return p["s1"] * (1 - 0.45 * smooth((u - 0.6) / 0.4))  # tan: co lại (cùng lúc mờ ở 20 % cuối đời)


class Track:
    """khoá của một slot hạt trong một clip (mỗi đời một ảnh)"""

    def __init__(self, bone, slot):
        self.bone, self.slot = bone, slot
        self.tr, self.rot, self.sc, self.al, self.at = [], [], [], [], []
        self.lives = []

    def check(self, clip_dur, wrap):
        """không hai đời nào chồng nhau trong slot (loop: tính cả đời vắt qua mốc nối vòng)"""
        iv = sorted(self.lives)
        for (a0, a1), (b0, b1) in zip(iv, iv[1:]):
            assert b0 >= a1 - 1e-6, (self.slot, a0, a1, b0, b1)
        if wrap and len(iv) > 1:
            a0, a1 = iv[-1]
            b0 = iv[0][0] + clip_dur
            assert b0 >= a1 - 1e-6, ("nối vòng", self.slot, a0, a1, iv[0])

    def add_life(self, p, t0, clip_dur, wrap, att):
        life = p["life"]
        self.lives.append((t0, t0 + life))
        n = max(2, int(math.ceil(life / 0.1)))
        taus = sorted(set([life * k / n for k in range(n + 1)] + [p.get("fin", 0.05), life * p.get("hold", 0.6)]))
        samples = []
        for tau in taus:
            x, y = pos_at(p, tau)
            r = p["r0"] + p["spin"] * tau
            s = size_at(p, tau)
            samples.append((t0 + tau, (x, y), r, s, alpha_at(p, tau)))
        segs = [samples]
        if t0 + life > clip_dur + 1e-6:
            tau_c = clip_dur - t0
            x, y = pos_at(p, tau_c)
            r = p["r0"] + p["spin"] * tau_c
            s = size_at(p, tau_c)
            cut = (clip_dur, (x, y), r, s, alpha_at(p, tau_c))
            before = [q for q in samples if q[0] < clip_dur - 1e-6]
            after = [q for q in samples if q[0] > clip_dur + 1e-6]
            segs = [before + [cut]]
            if wrap:
                segs.append([(0.0,) + cut[1:]] + [(q[0] - clip_dur,) + q[1:] for q in after])
        for sg in segs:
            for (t, xy, r, s, a) in sg:
                self.tr.append((t, xy))
                self.rot.append((t, r))
                self.sc.append((t, s))
                self.al.append((t, a))
            ts, te = sg[0][0], sg[-1][0]
            self.at.append((ts, att))
            if te < clip_dur - 1e-6:
                self.at.append((te, None))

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


M_K, M_P, M_T = 36, 12, 8
LIFE = {"k": 1.15, "p": 1.9, "t": 1.85}


def lan_at(anim, t):
    return body(anim, t)["lan.translate"]


def k_traj(e, anim, t0, boost):
    """sỏi / mảnh tinh thể: văng ra sau từ mặt đá dưới chân sau (hệ đá + lan), parabol, xoay, mờ dần"""
    lx, ly = lan_at(anim, t0)
    ang = math.radians(lerp(106, 132, e["r0"]))
    ox = rig.DA[0] + rig.DA_R * math.cos(ang) + lx
    oy = rig.DA[1] + rig.DA_R * math.sin(ang) + ly + 4
    kind = e["r1"]
    att = "soi" if kind < 0.4 else ("dat" if kind < 0.62 else ("tt_1" if kind < 0.82 else "tt_2"))
    s = lerp(0.7, 1.15, e["r2"])
    return {"vx": lerp(-150, -470, e["r3"]) * (1 + 0.25 * boost), "vy": lerp(120, 430, e["r4"] ** 0.8) * (1 + 0.35 * boost),
            "g": 1150, "life": lerp(0.55, 1.1, e["r5"]), "s0": s, "s1": s * 0.85, "ox": ox, "oy": oy,
            "r0": e["r6"] * 360, "spin": lerp(-620, 620, e["r7"]), "fin": 0.03, "hold": 0.6}, att


def p_traj(e, anim, t0, boost):
    """bụi kem bốc lên từ chỗ đá lăn chạm đất (sau đá, dưới mép cửa sổ): bay ngược ra sau, nở, mờ"""
    lx, ly = lan_at(anim, t0)
    s = lerp(0.3, 0.42, e["r2"])
    return {"vx": lerp(-80, -210, e["r3"]) * (1 + 0.3 * boost), "vy": lerp(35, 95, e["r4"]) * (1 + 0.6 * boost), "g": -12,
            "life": lerp(1.25, 1.85, e["r5"]), "s0": s, "s1": s * lerp(1.7, 2.0, e["r1"]), "grow": True,
            "ox": lerp(385, 465, e["r0"]) + lx, "oy": lerp(-18, 6, e["r6"]) + ly, "r0": e["r7"] * 360, "spin": lerp(-45, 45, e["r1"]),
            "fin": 0.12, "hold": 0.8}, "bui_kem"


EDGE = [(-60, 360), (-30, 299), (0, 286), (30, 285), (60, 270), (90, 264), (120, 248), (150, 205), (180, 192), (210, 179),
        (240, 199), (270, 234), (300, 266), (330, 291)]


def edge_x(y):
    for (y0, x0), (y1, x1) in zip(EDGE, EDGE[1:]):
        if y <= y1:
            return x0 + (x1 - x0) * (y - y0) / (y1 - y0)
    return EDGE[-1][1]


def t_traj(e, anim, t0, boost):
    """cụm bụi tím tách khỏi mép trước khối bụi rồi tan: trôi nhẹ lên / ra, nở, mờ dần"""
    y = lerp(40, 310, e["r0"])
    s = lerp(0.32, 0.45, e["r2"])
    return {"vx": lerp(-10, 45, e["r3"]), "vy": lerp(8, 40, e["r4"]), "g": 0, "life": lerp(1.25, 1.8, e["r5"]),
            "s0": s, "s1": s * lerp(1.45, 1.7, e["r1"]), "grow": True, "ox": edge_x(y) - 22, "oy": y,
            "r0": e["r6"] * 360, "spin": lerp(-30, 30, e["r7"]), "fin": 0.2, "hold": 0.8}, "bui_tim"


def leap_boost(tb):
    return pbump(tb, T_DN + 0.06, 0.12)


def particle_ops():
    out = []
    airborne = lambda tb: T_UP + 0.03 < tb < T_DN - 0.02  # noqa: E731  đang bay: chân không đạp sỏi
    sch = {"k": schedule(M_K, rig.N_K, LIFE["k"], 11, airborne), "p": schedule(M_P, rig.N_P, LIFE["p"], 12, airborne),
           "t": schedule(M_T, rig.N_T, LIFE["t"], 13)}
    traj = {"k": k_traj, "p": p_traj, "t": t_traj}
    N = {"k": rig.N_K, "p": rig.N_P, "t": rig.N_T}
    tmin = {"k": TC + 0.02, "p": TC + 0.04, "t": 0.0}
    for kind in ("k", "p", "t"):
        tracks = [Track(f"{kind}{i}", f"{kind}{i}") for i in range(N[kind])]
        for e in sch[kind]:
            if e["skip"]:
                continue
            t0 = e["t"] % L
            p, att = traj[kind](e, "loop", t0, leap_boost(t0 % LB))
            tracks[e["slot"]].add_life(p, t0, L, True, att)
        for tr in tracks:
            tr.check(L, True)
            out += tr.ops("loop", L)
        # intro: cùng lịch dời D; hạt còn bay tới cuối intro lấy chỗ phát theo giờ loop (trùng hạt đầu loop)
        tracks = [Track(f"{kind}{i}", f"{kind}{i}") for i in range(N[kind])]
        for e in sch[kind]:
            if e["skip"]:
                continue
            for kk in (-1, 0, 1):
                tau = e["t"] + D - L + kk * L
                if tmin[kind] <= tau < D:
                    tl = (tau - D) % L
                    late = tau >= D - LIFE[kind] - 0.05
                    p, att = traj[kind](e, "loop" if late else "intro", tl if late else tau, leap_boost(tl % LB))
                    tracks[e["slot"]].add_life(p, tau, D, False, att)
        for tr in tracks:
            tr.check(D, False)
            out += tr.ops("intro", D)
    # ---- chùm nổ lúc đáp (intro): sỏi, mảnh tinh thể bắn toả lên + 2 cụm bụi kem hai bên ----
    lx, ly = lan_at("intro", TC)
    cx0, cy0 = rig.CHAY[0] + lx, rig.CHAY[1] + ly
    rng = random.Random(21)
    for i in range(rig.N_N):
        tr = Track(f"n{i}", f"n{i}")
        if i < 2:
            side = -1 if i == 0 else 1
            s = 0.55
            p = {"vx": side * 150, "vy": 60, "g": -10, "life": 0.95, "s0": s * 0.5, "s1": s * 1.15, "grow": True,
                 "ox": cx0 + side * 70, "oy": cy0 - 12, "r0": rng.uniform(0, 360), "spin": side * 40, "fin": 0.06, "hold": 0.8}
            tr.add_life(p, TC + 0.01, D, False, "bui_kem")
        else:
            u = (i - 2) / (rig.N_N - 3)
            ang = math.radians(lerp(155, 25, u) + rng.uniform(-8, 8))
            sp = lerp(380, 640, rng.random())
            s = lerp(0.85, 1.25, rng.random())
            p = {"vx": math.cos(ang) * sp, "vy": math.sin(ang) * sp, "g": 1200, "life": lerp(0.6, 0.95, rng.random()),
                 "s0": s, "s1": s * 0.85, "ox": cx0 + lerp(-60, 60, u), "oy": cy0 - 4, "r0": rng.uniform(0, 360),
                 "spin": rng.uniform(-700, 700), "fin": 0.02, "hold": 0.6}
            tr.add_life(p, TC + rng.uniform(0, 0.04), D, False, ["soi", "tt_1", "dat", "tt_2", "soi", "tt_1"][(i - 2) % 6])
        out += tr.ops("intro", D)
    return out


# ---------------------------------------------------------------- đá lăn trong bụi, nền, kền kền, chớp mắt
ROCKS = [(0.2, "da_1", 0.92, 1.0), (LB / 3 + 0.2, "da_2", 0.85, -1.0), (2 * LB / 3 + 0.2, "da_1", 0.7, 1.0)]  # không đời nào bắt đầu đúng mốc 0  # (lệch giờ, ảnh, cỡ, chiều xoay)
ROCK_LIFE = 3.3


def rock_state(k, tl):
    """đá k lăn dọc mép trước khối bụi từ trên vòm xuống đáy trong mỗi chu kỳ nhịp; None khi chưa hiện"""
    off, im_, sc, sp = ROCKS[k]
    tau = (tl - off) % LB
    if tau > ROCK_LIFE:
        return None
    u = tau / ROCK_LIFE
    y = lerp(352, -40, u ** 1.15) + 18 * math.sin(math.pi * u * 2)
    x = edge_x(max(-60, min(330, y))) - 30 + 22 * math.sin(TAU * u * 1.5 + k)
    a = min(1.0, tau / 0.3) * (1 - smooth((tau - (ROCK_LIFE - 0.35)) / 0.35))
    return x, y, sp * -260 * u, sc * (1 + 0.06 * math.sin(TAU * u * 2)), a, im_


GULL_CYCLES = (0, 2)
G0, G1 = 0.4, 3.6  # giờ bay trong chu kỳ của kền kền
BLINKS = {0: [2.3], 1: [2.0, 2.35], 2: [3.3]}
# mặt nạ khung game (mat_xien): mép phải xiên từ (1072, 302) xuống (787, 37) trong hệ rig; phần bên phải luôn bị cắt ở mọi chỗ hiện
# banner -> mây / núi vào từ ngay sau mép xiên (đường đi ngắn: trôi ~70-90 px/giây), ra sau khối bụi bên trái, nhảy về lúc khuất


def mask_x(y):
    return 787 + (y - 37) * (1072 - 787) / (302 - 37)


MAY = {"may1": (mask_x(214) + 12 + rig.INFO["may_1"]["w"] / 2, 80, 0.0),  # x tâm xuất phát, x tâm kết thúc, giờ nhảy
       "may2": (mask_x(185) + 12 + rig.INFO["may_2"]["w"] / 2, 70, 6.0)}
NUI_W = {k: rig.INFO[im_]["w"] * rig.NUI_S for k, (im_, _) in rig.NUI.items()}
NUI = {"nui1": (880, 190 - NUI_W["nui1"], 0.0), "nui2": (880, 190 - NUI_W["nui2"], L / 3), "nui3": (880, 190 - NUI_W["nui3"], 2 * L / 3)}


def drift_keys(anim, cd, bone, xs, xe, tj, x_setup, y_fn):
    """vật trôi ngang đều, đi hết đường trong một vòng loop, nhảy về lúc khuất"""
    def loop_time(t):
        return (t + L - D) % L if anim == "intro" else t
    ts = set(round(k * 0.25, 4) for k in range(int(cd / 0.25) + 1)) | {cd}
    jumps = []
    for kk in range(-1, 3):
        tjc = tj + kk * L - ((L - D) if anim == "intro" else 0)
        if 0 < tjc <= cd + 1e-6:
            jumps.append(tjc)
    for tjc in jumps:
        ts |= {round(tjc - 0.001, 4), round(tjc, 4)}
    pts = []
    for t in sorted(ts):
        if t < 0 or t > cd + 1e-6:
            continue
        tl = loop_time(t)
        u = ((tl - tj) % L) / L
        x = xs + (xe - xs) * u
        if any(abs(t - (tjc - 0.001)) < 1e-6 for tjc in jumps):
            x = xe
        if any(abs(t - tjc) < 1e-6 for tjc in jumps):
            x = xs
        pts.append(f"{ft(t)}:{x - x_setup:.1f},{y_fn(tl):.2f}")
    return f"key {anim} {bone}.translate " + " ".join(pts)


def blink_keys(t0, closed_hold=2.5 / 30):
    f = 1 / 30
    return [(t0, 1), (t0 + f, 2), (t0 + 2 * f, 3), (t0 + 2 * f + closed_hold, 2), (t0 + 3 * f + closed_hold, 1),
            (t0 + 4 * f + closed_hold, None)]


def extra_ops():
    out = []

    def loop_time(anim, t):
        return (t + L - D) % L if anim == "intro" else t

    # đá lăn trong bụi
    for k in range(rig.N_D):
        for anim, cd in (("loop", L), ("intro", D)):
            tr, ro, sc, al, at = [], [], [], [], []
            last = "x"
            for q in range(int(round(cd * 15)) + 1):
                t = q / 15
                st = rock_state(k, loop_time(anim, t) - (1e-6 if anim == "loop" and q == int(round(cd * 15)) else 0))
                if st is None:
                    a_ = None
                    x, y, r, s, a = 0, 0, 0, 1, 0
                else:
                    x, y, r, s, a, a_ = st
                tr.append(f"{ft(t)}:{x:.1f},{y:.1f}")
                ro.append(f"{ft(t)}:{r:.1f}")
                sc.append(f"{ft(t)}:{s:.3f},{s:.3f}")
                al.append(f"{ft(t)}:{a:.3f}")
                if a_ != last:
                    at.append(f"{ft(t)}:{a_ or '-'}")
                    last = a_
            out += [f"key {anim} d{k}.translate " + " ".join(tr), f"key {anim} d{k}.rotate " + " ".join(ro),
                    f"key {anim} d{k}.scale " + " ".join(sc), f"key {anim} d{k}.alpha " + " ".join(al),
                    f"key {anim} d{k}.attachment " + " ".join(at)]
    # mây, núi
    for anim, cd in (("loop", L), ("intro", D)):
        for bone, (xs, xe, tj) in MAY.items():
            x_setup = rig.MAY[bone][1][0]
            ph = 1.7 if bone == "may2" else 0.0
            out.append(drift_keys(anim, cd, bone, xs, xe, tj, x_setup, lambda tl, ph=ph: 2.0 * math.sin(TAU * tl / LB + ph)))
        for bone, (xs, xe, tj) in NUI.items():
            out.append(drift_keys(anim, cd, bone, xs, xe, tj, rig.NUI[bone][1][0], lambda tl: 0.0))

    # kền kền: vào từ mép phải (sau đường xiên của khung), lướt chậm hơn cụm tướng nên trôi lùi sang trái, rồi đập cánh mạnh
    # vượt lên, ra lại mép phải (chỉ ở nửa phải trời, không đè tướng)
    UB = 0.6

    def gull(tg):
        u = (tg - G0) / (G1 - G0)
        if u < UB:
            v = u / UB
            x = lerp(1215, 790, ease_out(v, 1.6))
            y = lerp(232, 262, smooth(v)) + 5 * math.sin(TAU * tg / 1.3)
            r = -2 + 3 * math.cos(TAU * tg / 1.3)
        else:
            v = (u - UB) / (1 - UB)
            x = lerp(790, 1225, v ** 1.6)
            y = lerp(262, 302, smooth(v)) + 3 * math.sin(TAU * tg / 0.6)
            r = keys_lerp(v, [(0, -1), (0.3, 7), (1, 5)])
        return x, y, r

    def gull_t(tl):
        """giờ bay (tính từ đầu chu kỳ của kền kền) hoặc None"""
        for cyc in GULL_CYCLES:
            tg = (tl - cyc * LB) % L
            if G0 <= tg < G1:
                return tg
        return None

    def gull_att(tg):
        if tg is None:
            return None
        u = (tg - G0) / (G1 - G0)
        if u >= UB - 0.04:  # đập cánh mạnh khi vượt lên
            return ["db1", "db2", "db3", "db2"][int((tg - G0) / 0.07) % 4]
        if 0.25 < u < 0.37:  # một đợt vỗ nhẹ giữa lúc lướt
            return ["db1", "db2", "db3", "db2"][int((tg - G0) / 0.1) % 4]
        return "db2"

    for anim, cd in (("loop", L), ("intro", D)):
        tr, ro, at = [], [], []
        last = "x"
        for q in range(int(round(cd * 15)) + 1):
            t = q / 15
            tg = gull_t(loop_time(anim, t))
            x, y, r = gull(tg if tg is not None else G0)
            tr.append(f"{ft(t)}:{x - rig.DAI_BANG[0]:.1f},{y - rig.DAI_BANG[1]:.1f}")
            ro.append(f"{ft(t)}:{r:.2f}")
        for q in range(int(round(cd * 30)) + 1):
            t = q / 30
            a = gull_att(gull_t(loop_time(anim, t) - (1e-6 if anim == "loop" and q == int(round(cd * 30)) else 0)))
            if a != last:
                at.append(f"{ft(t)}:{a or '-'}")
                last = a
        out += [f"key {anim} dai_bang.translate " + " ".join(tr), f"key {anim} dai_bang.rotate " + " ".join(ro),
                f"key {anim} dai_bang.attachment " + " ".join(at)]
    # chớp mắt (mí lật 3 khung) + nheo lúc đáp sau nhảy; intro nhắm tịt lúc đáp đỉnh đá
    keys = [(0.0, None)]
    events = []
    for cyc in range(NC):
        for tb in BLINKS[cyc]:
            events.append((cyc * LB + tb, "blink"))
        events.append((cyc * LB + T_DN + 0.01, "squint"))
    for t0, kind in sorted(events):
        if kind == "blink":
            keys += blink_keys(t0)
        else:
            f = 1 / 30
            keys += [(t0, 1), (t0 + f, 2), (t0 + 3 * f, 2), (t0 + 4 * f, 1), (t0 + 5 * f, None)]
    out.append("key loop mi.attachment " + " ".join(f"{ft(t)}:{('mi_' + str(v)) if v else '-'}" for t, v in keys))
    keys = [(0.0, None)] + blink_keys(TC - 0.03, closed_hold=0.17)
    for cyc in range(NC):  # chớp của loop rơi vào intro (dời D)
        for tb in BLINKS[cyc]:
            ti = cyc * LB + tb - (L - D)
            if TC + 0.4 < ti < D - 0.2:
                keys += blink_keys(ti)
    out.append("key intro mi.attachment " + " ".join(f"{ft(t)}:{('mi_' + str(v)) if v else '-'}" for t, v in keys))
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

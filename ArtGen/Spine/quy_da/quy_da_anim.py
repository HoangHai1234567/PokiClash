# -*- coding: utf-8 -*-
"""QUỶ ĐÁ: sinh lệnh AtomSpine cho các clip → quy_da_<dạng>/anim.ops. Hai dạng chung khuôn, dạng 2 nặng hơn, dữ hơn.

    py -3 -I ArtGen/Spine/quy_da/quy_da_anim.py 1     # rồi: atom do -f anim.ops -p ArtGen/Spine/quy_da/quy_da_1
    py -3 -I ArtGen/Spine/quy_da/quy_da_anim.py 2

Tinh linh đá NẶNG (skill animation-petclash), lơ lửng, tay chân bay rời. Tay chân là con của move (nắm đấm gần `fly_nam` con của root) nên
dời khoá theo trục thế giới (px, y lên); thân `than` và đầu `dau` chĩa lên: xoay dương = ngả ra sau, scale (dọc, ngang). Toạ độ đích suy từ
parts.json (cùng công thức quy_da_rig.py), biên độ nhân K (cỡ đầu so với dạng 1) và AMP (độ dữ của dạng).
- idle (2,4 / 2,8 s lặp): thân nhấp nhô, nắm đấm và chân trôi lệch pha, đá vụn quay vòng; phá nhịp: dạng 1 nắm đấm gần nhấc lên siết lại
  khoe; dạng 2 nắm đấm gần nện xuống một cú (rung), nắm đấm xa nối theo, đầu gầm.
- walk (1,0 / 1,2 s lặp): bàn chân bước vồng trong không, thân dậm mỗi bước, nắm đấm đánh ngược chân.
- attack (trúng 0,5): rút nắm đấm gần lấy đà, giữ run, PHÓNG nắm đấm như tên lửa tới xương far, nảy, bay về; thân đẩy tới theo.
- cast (trúng 0,8): hai nắm đấm giơ cao hai bên, giữ dồn, nện đất trước mặt (FX gọi đá do lớp hạt trên sân vẽ).
- skill (trúng 1,3): nắm đấm quay một vòng quanh thân dồn lực, giơ cao chập trên đầu (đi vòng ngoài, không quét qua mặt), run, búa đôi vồng
  ra trước nện đất; đứng tại chỗ.
- hit, die (mảnh rơi nảy, chân trượt ra hai bên để đầu không đè chân, tan), appear (mảnh bay tới ghép).
- evolve_a (chỉ dạng 1, 3,0 s): phần dạng 1 của clip tiến hóa: run dần, nứt sáng hiện dần (slot nut_*), vỡ vỏ lúc 1,05–1,35 (các mảnh
  văng ra); quy_da_game.py gộp với dạng 2 (atomik_dang.gop_tien_hoa) thành clip `evolve`.
"""
import json
import math
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
FORM = sys.argv[1] if len(sys.argv) > 1 else "1"
D = os.path.join(HERE, f"quy_da_{FORM}")
OUT = os.path.join(D, "anim.ops")
P = json.load(open(os.path.join(D, "parts.json"), encoding="utf-8"))
OX, OY = P["origin"]
PT = {p["name"]: p for p in P["parts"]}
VAI = [n for n in PT if n.startswith("vai")]
SLOTS = [p["name"] for p in P["parts"]]
NUT = ["nut_dau", "nut_than", "nut_nam_gan", "nut_nam_xa"] if FORM == "1" else []


def w(n):
    c = PT[n]["c"]
    return (c[0] - OX, OY - c[1])


HB = PT["dau"]["bbox"]
HW = HB[2] - HB[0]
TOP = OY - HB[1]                       # đỉnh đầu (thế giới)
HL, HR = HB[0] - OX, HB[2] - OX
K = HW / 646.0                         # cỡ so với dạng 1
NG0, NX0 = w("nam_gan"), w("nam_xa")
FHN, FHX = PT["nam_gan"]["size"][1], PT["nam_xa"]["size"][1]
TC = w("than")
BH = PT["than"]["size"][1]
FAR = 0.98 * TOP - NG0[0]              # quãng nắm đấm gần bay tới far
CFG = {"1": dict(amp=1.0, idle=2.4, walk=1.0, atk=1.0, cast=1.4, skill=2.0, hit=0.5, die=1.6, appear=0.9),
       "2": dict(amp=1.2, idle=2.8, walk=1.2, atk=1.1, cast=1.5, skill=2.2, hit=0.55, die=1.8, appear=1.0)}[FORM]
AMP = CFG["amp"]
HEAVY = FORM == "2"
L = []


def ops(*lines):
    L.extend(lines)


def fmt(v):
    return f"{v[0]:.2f},{v[1]:.2f}" if isinstance(v, tuple) else f"{v:.2f}"


def key(anim, target, *pairs):
    ops(f"key {anim} {target} " + " ".join(f"{p[0]:.3f}:{fmt(p[1])}" + (f":{p[2]}" if len(p) > 2 else "") for p in pairs))


def dense(anim, target, f, dur, fps=30):
    n = max(1, round(dur * fps))
    key(anim, target, *[(dur * i / n, f(dur * i / n)) for i in range(n + 1)])


def bump(t, t0, up, hold, down, amp):
    if t < t0 or t > t0 + up + hold + down:
        return 0.0
    if t < t0 + up:
        return amp * math.sin(0.5 * math.pi * (t - t0) / up)
    if t < t0 + up + hold:
        return amp
    return amp * math.cos(0.5 * math.pi * (t - t0 - up - hold) / down)


def tw(t, period, phase=0.0):
    return math.sin(2 * math.pi * (t / period - phase))


def sstep(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def path(pts, t, ease=None):
    """nội suy từng đoạn [(t, v)], v số hoặc (x, y); ease: tập chỉ số đoạn làm mềm (None = mọi đoạn)"""
    for k, ((a0, v0), (a1, v1)) in enumerate(zip(pts, pts[1:])):
        if a0 <= t <= a1:
            u = (t - a0) / (a1 - a0) if a1 > a0 else 1
            if ease is None or k in ease:
                u = sstep(u)
            if isinstance(v0, tuple):
                return (v0[0] + (v1[0] - v0[0]) * u, v0[1] + (v1[1] - v0[1]) * u)
            return v0 + (v1 - v0) * u
    return pts[-1][1]


def jit(t, t0, t1, s):
    return (s if int(t * 60) % 2 else -s) if t0 <= t <= t1 else 0.0


def sc(v):
    """dời theo cỡ dạng"""
    return (v[0] * K, v[1] * K)


def chips(anim, d, speed=1.0, r=7.0):
    """đá vụn trôi vòng nhỏ lệch pha + xoay chậm (lặp liền: chu kỳ chia hết d)"""
    ds = sorted(n for n in PT if (n.startswith("da") and n[2:].isdigit()))
    for i, b in enumerate(ds):
        ph, rr = i / len(ds), r * (0.8 + 0.15 * i)
        per = d / max(1, round(speed * d / 1.2))
        dense(anim, f"{b}.translate", lambda t, ph=ph, rr=rr, per=per: (rr * math.cos(2 * math.pi * (t / per + ph)),
                                                                        rr * math.sin(2 * math.pi * (t / per + ph))), d)
        dense(anim, f"{b}.rotate", lambda t, ph=ph, per=per: 12 * tw(t, per, ph), d)


def vai_loop(anim, d, amp):
    for i, b in enumerate(VAI):
        ops(f"anim.wave {anim} bones={b} prop=rotate amp={amp:.1f} period={d / 2:.3f} phase={0.15 + 0.3 * i:.2f}")


def vai_spring(anim):
    for b in VAI:
        ops(f"anim.spring {anim} bones={b} stiffness=0.22 damping=0.5")


def vfx_art():
    ops("vfx.art da kind=shard palette=earth size=80 seed=3",
        "vfx.art bui kind=puff palette=earth size=150 seed=5",
        "vfx.art cham kind=impact palette=earth size=220 seed=4")


# ---------------------------------------------------------------- clip
def idle():
    a, d = "idle", CFG["idle"]
    ops(f"anim.add {a} dur={d} loop=true")
    if not HEAVY:
        def flex(t):                  # nắm đấm gần nhấc lên siết lại khoe
            return bump(t, 1.4, 0.16, 0.22, 0.26, 1.0)
        dense(a, "fly_nam.translate", lambda t: (5 * tw(t, d, 0.6) - 30 * flex(t), 16 * tw(t, d / 2, 0.38) + 62 * flex(t)), d)
        dense(a, "fly_nam.rotate", lambda t: 6 * tw(t, d, 0.5) + 28 * flex(t) - 9 * bump(t, 1.74, 0.05, 0.04, 0.14, 1.0), d)
        dense(a, "fly_nam.scale", lambda t: (1 + 0.12 * bump(t, 1.7, 0.05, 0.05, 0.16, 1.0),) * 2, d)
        dense(a, "nam_xa.translate", lambda t: (5 * tw(t, d, 0.1), 15 * tw(t, d / 2, 0.22) + 14 * bump(t, 1.5, 0.12, 0.2, 0.25, 1.0)), d)
        dense(a, "nam_xa.rotate", lambda t: 7 * tw(t, d, 0.3), d)
        dense(a, "dau.rotate", lambda t: 2.5 * tw(t, d / 2, 0.18) + 4 * bump(t, 1.4, 0.12, 0.08, 0.2, 1.0)
              - 7 * bump(t, 1.66, 0.08, 0.08, 0.28, 1.0), d)
        dense(a, "than.translate", lambda t: (0.0, 12 * tw(t, d / 2, 0.0)), d)
    else:
        def lift(t):                  # nắm đấm gần nhấc cao rồi NỆN xuống một cú (1,55), nắm đấm xa nối 0,18 s sau
            return bump(t, 1.2, 0.22, 0.12, 0.0001, 1.0) if t < 1.55 else 0.0
        def slam(t, t0):
            return -bump(t, t0, 0.05, 0.08, 0.3, 1.0)
        dense(a, "fly_nam.translate", lambda t: (6 * tw(t, d, 0.6) - 20 * lift(t), 18 * tw(t, d / 2, 0.38) + 90 * lift(t)
                                                 + 46 * slam(t, 1.55)), d)
        dense(a, "fly_nam.rotate", lambda t: 6 * tw(t, d, 0.5) + 30 * lift(t) - 18 * slam(t, 1.55) * -1, d)
        dense(a, "nam_xa.translate", lambda t: (6 * tw(t, d, 0.1), 17 * tw(t, d / 2, 0.22) + 70 * bump(t, 1.38, 0.2, 0.1, 0.0001, 1.0)
                                                * (1 if t < 1.73 else 0) + 40 * slam(t, 1.73)), d)
        dense(a, "nam_xa.rotate", lambda t: 7 * tw(t, d, 0.3), d)
        dense(a, "dau.rotate", lambda t: 2.5 * tw(t, d / 2, 0.18) + 6 * bump(t, 1.25, 0.2, 0.1, 0.15, 1.0)
              - 8 * bump(t, 1.55, 0.05, 0.15, 0.4, 1.0), d)
        dense(a, "dau.scale", lambda t: (1 + 0.05 * bump(t, 1.58, 0.05, 0.12, 0.3, 1.0), 1 + 0.03 * bump(t, 1.58, 0.05, 0.12, 0.3, 1.0)), d)
        dense(a, "than.translate", lambda t: (0.0, 14 * tw(t, d / 2, 0.0) - 8 * bump(t, 1.55, 0.04, 0.06, 0.3, 1.0)), d)
        ops(f"vfx.shake {a} bone=move t=1.55 dur=0.16 amp=4", f"vfx.shake {a} bone=move t=1.73 dur=0.12 amp=3 seed=2")
    dense(a, "than.scale", lambda t: (1 + 0.02 * tw(t, d / 2, 0.1), 1 - 0.015 * tw(t, d / 2, 0.1)), d)
    dense(a, "chan_xa.translate", lambda t: (0.0, 7 * tw(t, d / 2, 0.06)), d)
    dense(a, "chan_gan.translate", lambda t: (0.0, 7 * tw(t, d / 2, 0.56)), d)
    chips(a, d, r=10)
    vai_loop(a, d, 5)
    ops(f"anim.loopfix {a}", f"anim.reduce {a} tol=0.15")


def foot(p, stride, lift, duty=0.55):
    p %= 1.0
    if p < duty:
        return (stride / 2 - stride * p / duty, 0.0)
    u = (p - duty) / (1 - duty)
    return (-stride / 2 + stride * sstep(u), lift * math.sin(math.pi * u))


def walk():
    a, d = "walk", CFG["walk"]
    ops(f"anim.add {a} dur={d} loop=true")
    st, lf = 84 * K * AMP, 42 * AMP
    dense(a, "chan_gan.translate", lambda t: foot(t / d, st, lf), d)
    dense(a, "chan_xa.translate", lambda t: foot(t / d + 0.5, st, lf), d)
    dense(a, "chan_gan.rotate", lambda t: 12 * tw(t, d, 0.2), d)
    dense(a, "chan_xa.rotate", lambda t: 12 * tw(t, d, 0.7), d)
    # thân dậm mỗi bước (lún nhanh lúc chân chạm, nhô chậm)
    dip = lambda t: abs(math.sin(2 * math.pi * t / d)) ** (2.2 if HEAVY else 1.5)  # noqa: E731
    dense(a, "than.translate", lambda t: (3 * tw(t, d / 2, 0.15), 14 * AMP * (1 - dip(t)) - 4), d)
    dense(a, "than.rotate", lambda t: -4 * AMP + 3 * tw(t, d, 0.25), d)
    dense(a, "dau.rotate", lambda t: 3.5 * tw(t, d / 2, 0.4), d)
    dense(a, "fly_nam.translate", lambda t: (-34 * K * AMP * tw(t, d, 0.0), 10 * tw(t, d / 2, 0.3) + 6), d)
    dense(a, "nam_xa.translate", lambda t: (34 * K * AMP * tw(t, d, 0.0), 10 * tw(t, d / 2, 0.55) + 6), d)
    dense(a, "fly_nam.rotate", lambda t: 9 * tw(t, d, 0.1), d)
    dense(a, "nam_xa.rotate", lambda t: -9 * tw(t, d, 0.1), d)
    chips(a, d, speed=1.0, r=12)
    vai_loop(a, d, 6)
    ops(f"anim.loopfix {a}", f"anim.reduce {a} tol=0.2")


def attack():
    a, d, th = "attack", CFG["atk"], 0.5
    ops(f"anim.add {a} dur={d}")
    back = 95 * K * AMP
    hold1 = 0.38

    def ng(t):
        if t <= 0.3:
            u = sstep(t / 0.3)
            return (-back * u, 14 * u)
        if t <= hold1:
            return (-back + jit(t, 0.3, hold1, 2.5 * AMP), 14)
        if t <= th:
            u = (t - hold1) / (th - hold1)
            u = u * u                                      # nhanh dần như tên lửa
            return (-back + (FAR + back) * u, 14 - 22 * u)
        if t <= 0.58:
            return (FAR - 26 * math.sin(math.pi * (t - th) / 0.16), -8)
        r0, r1 = 0.62, d - 0.12
        if t <= r0:
            return (FAR - 14, -8)
        if t <= r1:
            u = sstep((t - r0) / (r1 - r0))
            return ((FAR - 14) * (1 - u) - 14 * u, -8 * (1 - u))
        u = sstep((t - r1) / (d - r1))
        return (-14 * (1 - u), 0.0)

    dense(a, "fly_nam.translate", ng, d)
    key(a, "fly_nam.rotate", (0, 0), (0.3, 16 * AMP, "easeOut"), (hold1, 16 * AMP), (0.46, -8, "easeIn"), (th, -4), (0.6, -4),
        (0.75, 10), (0.9, -3, "easeOut"), (d, 0, "easeInOut"))
    s1 = 1.12 + 0.05 * HEAVY
    key(a, "fly_nam.scale", (0, (1, 1)), (hold1, (1, 1)), (0.47, (s1, 2 - s1)), (th, (2 - s1, s1)), (0.58, (1, 1), "easeOut"), (d, (1, 1)))
    key(a, "than.translate", (0, (0, 0)), (0.3, (-18 * AMP, 6), "easeOut"), (hold1, (-19 * AMP, 6), "snap"), (th, (24 * AMP, -6)),
        (0.62, (19 * AMP, -5)), (d, (0, 0), "easeInOut"))
    key(a, "than.rotate", (0, 0), (0.3, 8 * AMP, "easeOut"), (hold1, 9 * AMP, "snap"), (th, -9 * AMP), (0.62, -7 * AMP), (d, 0, "easeInOut"))
    key(a, "than.scale", (0, (1, 1)), (hold1, (0.97, 1.03)), (th, (1.04, 0.97)), (0.65, (1, 1), "easeOut"), (d, (1, 1)))
    key(a, "dau.rotate", (0, 0), (0.32, 7 * AMP, "easeOut"), (hold1, 8 * AMP, "snap"), (0.46, -10 * AMP), (0.56, -8 * AMP), (d, 0, "easeInOut"))
    key(a, "nam_xa.translate", (0, (0, 0)), (0.3, sc((38, 24)), "easeOut"), (hold1, sc((40, 24)), "snap"), (th, sc((-14, 12))),
        (0.66, sc((-8, 8))), (d, (0, 0), "easeInOut"))
    key(a, "nam_xa.rotate", (0, 0), (0.3, -12, "easeOut"), (th, 10), (d, 0, "easeInOut"))
    for b, dl in (("chan_gan", 0.03), ("chan_xa", 0.0)):
        key(a, f"{b}.translate", (0, (0, 0)), (0.3 + dl, (-10, 4), "easeOut"), (th + dl, (12, -3)), (d, (0, 0), "easeInOut"))
    chips(a, d, speed=1.0, r=10)
    vai_spring(a)
    ops(f"event {a} {th} hit",
        f"vfx.ring {a} image=cham slot={a}_cham bone=vo t={th:.3f} dur=0.2 from=0.3 to={0.9 + 0.2 * HEAVY:.2f} fade=0.14",
        f"vfx.burst {a} image=da prefix={a}_d bone=vo count={6 + 2 * HEAVY} t={th:.3f} dur=0.42 speed=430 spread=150 gravity=1300 "
        f"spin=420 fade=0.35 scale=1.0 scaleEnd=0.7 seed=7",
        f"vfx.burst {a} image=bui prefix={a}_b bone=vo count=2 t={th + 0.01:.3f} dur=0.42 speed=140 spread=200 gravity=-40 fade=0.5 "
        f"scale=0.6 scaleEnd=1.0 seed=11")
    if HEAVY:
        ops(f"vfx.shake {a} bone=move t={th} dur=0.15 amp=4")


def cast():
    a, d, th = "cast", CFG["cast"], 0.8
    ops(f"anim.add {a} dur={d}")
    gy_n, gy_x = 0.24 * FHN - NG0[1], 0.33 * FHX - NX0[1]          # nện: tâm nắm đấm xuống sát đất
    r1 = d - 0.4
    ng = [(0, (0, 0)), (0.42, sc((40, 330 * AMP))), (0.62, sc((34, 352 * AMP))), (th, (110 * K, gy_n)), (0.86, (104 * K, gy_n + 24)),
          (r1, (100 * K, gy_n + 12)), (d, (0, 0))]
    nx = [(0, (0, 0)), (0.42, sc((-60, 330 * AMP))), (0.62, sc((-64, 354 * AMP))), (th, (120 * K, gy_x)), (0.86, (116 * K, gy_x + 24)),
          (r1, (112 * K, gy_x + 12)), (d, (0, 0))]
    ez = {0, 1, 4, 5}

    def accel(pts):
        def f(t):
            if pts[2][0] <= t <= pts[3][0]:           # đoạn nện nhanh dần
                u = (t - pts[2][0]) / (pts[3][0] - pts[2][0])
                u = u * u
                (x0, y0), (x1, y1) = pts[2][1], pts[3][1]
                return (x0 + (x1 - x0) * u, y0 + (y1 - y0) * u)
            return path(pts, t, ez)
        return f

    fng, fnx = accel(ng), accel(nx)
    dense(a, "fly_nam.translate", lambda t: (fng(t)[0] + jit(t, 0.5, 0.62, 2.5 * AMP), fng(t)[1]), d)
    dense(a, "nam_xa.translate", lambda t: (fnx(t)[0] - jit(t, 0.5, 0.62, 2.5 * AMP), fnx(t)[1]), d)
    key(a, "fly_nam.rotate", (0, 0), (0.42, 40, "easeOut"), (0.62, 44), (th, -30, "easeIn"), (0.9, -22), (r1, -26), (d, 0, "easeInOut"))
    key(a, "nam_xa.rotate", (0, 0), (0.42, 36, "easeOut"), (0.62, 40), (th, -26, "easeIn"), (0.9, -18), (r1, -22), (d, 0, "easeInOut"))
    for b in ("fly_nam", "nam_xa"):
        key(a, f"{b}.scale", (0, (1, 1)), (0.7, (1, 1)), (0.76, (1.1, 0.92)), (th, (0.86, 1.14)), (0.9, (1, 1), "easeOut"), (d, (1, 1)))
    key(a, "than.translate", (0, (0, 0)), (0.42, (-8 * AMP, 18 * AMP), "easeOut"), (0.62, (-8 * AMP, 22 * AMP)),
        (th, (12 * AMP, -16 * AMP), "snap"), (0.9, (10 * AMP, -10 * AMP)), (d, (0, 0), "easeInOut"))
    key(a, "than.rotate", (0, 0), (0.42, 7 * AMP, "easeOut"), (0.62, 8 * AMP), (th, -8 * AMP, "snap"), (0.95, -5 * AMP), (d, 0, "easeInOut"))
    key(a, "than.scale", (0, (1, 1)), (0.62, (1.04, 0.97)), (th, (0.9, 1.08)), (0.92, (1.02, 0.99), "easeOut"), (d, (1, 1)))
    key(a, "dau.rotate", (0, 0), (0.44, 9 * AMP, "easeOut"), (0.62, 10 * AMP), (th + 0.03, -10 * AMP, "snap"), (0.95, -7), (d, 0, "easeInOut"))
    for b, v in (("chan_gan", (6, -4)), ("chan_xa", (4, -4))):
        key(a, f"{b}.translate", (0, (0, 0)), (0.6, (0, 4)), (th, v), (0.95, (0, 0), "easeOut"), (d, (0, 0)))
    chips(a, d, speed=1.5, r=12)
    vai_spring(a)
    ops(f"event {a} {th} hit")
    if HEAVY:
        ops(f"vfx.shake {a} bone=move t={th} dur=0.18 amp=5")


def skill():
    a, d, th = "skill", CFG["skill"], 1.3
    ops(f"anim.add {a} dur={d}")
    # đích (thế giới) suy từ hộp đầu: trên đầu, điểm uốn đi vòng ngoài mép đầu, điểm điều khiển búa vồng ra trước, đích nện đất
    NGT, NXT = (HL + 0.75 * HW, TOP + 0.45 * FHN), (HL + 0.53 * HW, TOP + 0.68 * FHX)
    NGU, NXU = (HR + 0.17 * HW, TOP + 9), (HL - 0.12 * HW, TOP + 9)
    NGC, NXC = (HR + 0.57 * HW, TOP + 49), (HR + 0.26 * HW, TOP + 109)
    NGD, NXD = (NG0[0] + 0.29 * HW, 0.24 * FHN), (NG0[0] - 0.08 * HW, 0.48 * FHX)
    r2 = d - 0.45

    def bez(p, c, q, u):
        return ((1 - u) ** 2 * p[0] + 2 * u * (1 - u) * c[0] + u * u * q[0], (1 - u) ** 2 * p[1] + 2 * u * (1 - u) * c[1] + u * u * q[1])

    def fist(t, p0, top, dn, r, ph, up, ctl):
        if t <= 0.5:
            u = sstep(t / 0.5)
            ang = ph + 2 * math.pi * u
            return (r * (math.cos(ang) - math.cos(ph)), r * 0.6 * (math.sin(ang) - math.sin(ph)))
        rel = lambda q: (q[0] - p0[0], q[1] - p0[1])  # noqa: E731
        A0, B0 = rel(top), rel(dn)
        if t <= 0.85:
            return bez((0, 0), rel(up), A0, sstep((t - 0.5) / 0.35))
        if t <= 1.08:
            j = jit(t, 0.85, 1.08, 3 * AMP) * min(1, (t - 0.85) / 0.1)
            return (A0[0] + j, A0[1] + 10 * (t - 0.85) / 0.23)
        if t <= th:
            u = (t - 1.08) / (th - 1.08)
            return bez((A0[0], A0[1] + 10), rel(ctl), B0, u * u)
        if t <= r2:
            k = t - th
            return (B0[0], B0[1] + (26 * AMP * math.sin(math.pi * k / 0.18) if k < 0.18 else 0))
        u = sstep((t - r2) / (d - r2))
        return (B0[0] * (1 - u), B0[1] * (1 - u))

    dense(a, "fly_nam.translate", lambda t: fist(t, NG0, NGT, NGD, 70 * K, -0.5 * math.pi, NGU, NGC), d)
    dense(a, "nam_xa.translate", lambda t: fist(t, NX0, NXT, NXD, 70 * K, 0.5 * math.pi, NXU, NXC), d)
    key(a, "fly_nam.rotate", (0, 0), (0.5, 20), (0.85, 70, "easeOut"), (1.08, 74), (th, -40, "easeIn"), (1.45, -34), (r2, -36),
        (d, 0, "easeInOut"))
    key(a, "nam_xa.rotate", (0, 0), (0.5, -10), (0.85, 60, "easeOut"), (1.08, 64), (th, -36, "easeIn"), (1.45, -30), (r2, -32),
        (d, 0, "easeInOut"))
    for b in ("fly_nam", "nam_xa"):
        key(a, f"{b}.scale", (0, (1, 1)), (0.85, (1.08, 1.08)), (1.08, (1.1, 1.1)), (1.22, (1.18, 0.9)), (th, (0.84, 1.18)),
            (1.42, (1.04, 1.04), "easeOut"), (d, (1, 1), "easeInOut"))
    tx = [(0, 0), (0.5, -4), (0.85, -14), (1.08, -16), (th, 22 * AMP), (r2, 18 * AMP), (d, 0)]
    ty = [(0, 0), (0.5, 36 * AMP), (0.85, 48 * AMP), (1.08, 52 * AMP), (th, -24 * AMP), (1.4, -12), (r2, -16), (d, 0)]
    dense(a, "than.translate", lambda t: (path(tx, t, {0, 1, 5}) + jit(t, 0.85, 1.08, 2.0 * AMP), path(ty, t, {0, 1, 4, 6})), d)
    bend = -9 - 2 * HEAVY            # gập thân lúc nện (bản cũ -14 + đầu -14 = gập 28°, gập quá)
    key(a, "than.rotate", (0, 0), (0.5, 3), (0.85, 10, "easeOut"), (1.08, 11), (th, bend, "snap"), (r2, bend + 3), (d, 0, "easeInOut"))
    key(a, "than.scale", (0, (1, 1)), (0.85, (1.05, 0.97)), (1.08, (1.06, 0.96)), (th, (0.86, 1.12)), (1.42, (1.03, 0.98), "easeOut"),
        (d, (1, 1), "easeInOut"))
    key(a, "dau.rotate", (0, 0), (0.5, -3), (0.85, 12, "easeOut"), (1.08, 13), (th + 0.03, -7, "snap"), (r2, -5), (d, 0, "easeInOut"))
    for b, v in (("chan_gan", (10, -6)), ("chan_xa", (6, -6))):
        key(a, f"{b}.translate", (0, (0, 0)), (0.5, (0, 16)), (1.08, (0, 22)), (th, v, "snap"), (1.5, (0, 0), "easeOut"), (d, (0, 0)))
    chips(a, d, speed=2.0, r=15)
    vai_spring(a)
    # chiêu mana / tuyệt kỹ: KHÔNG nướng hiệu ứng vào clip (lớp hạt trên sân vẽ, skill vfx-petclash mục 1), chỉ sự kiện
    ops(f"event {a} {th} hit")
    if HEAVY:
        ops(f"vfx.shake {a} bone=move t={th} dur=0.22 amp=6")


def hit():
    a, d = "hit", CFG["hit"]
    ops(f"anim.add {a} dur={d}")
    key(a, "than.translate", (0, (0, 0)), (0.07, (-40, 8), "easeOut"), (0.22, (-18, 3)), (d, (0, 0), "easeInOut"))
    key(a, "than.rotate", (0, 0), (0.07, 12, "easeOut"), (0.25, 4), (d, 0, "easeInOut"))
    key(a, "dau.rotate", (0, 0), (0.09, 16, "easeOut"), (0.25, 4), (d, 0, "easeInOut"))
    key(a, "fly_nam.translate", (0, (0, 0)), (0.08, sc((-60, 26)), "easeOut"), (0.28, sc((-18, 6))), (d, (0, 0), "easeInOut"))
    key(a, "nam_xa.translate", (0, (0, 0)), (0.1, sc((-48, 28)), "easeOut"), (0.3, sc((-14, 6))), (d, (0, 0), "easeInOut"))
    key(a, "fly_nam.rotate", (0, 0), (0.08, 18, "easeOut"), (0.3, -4), (d, 0, "easeInOut"))
    key(a, "nam_xa.rotate", (0, 0), (0.1, 14, "easeOut"), (0.3, -3), (d, 0, "easeInOut"))
    for b, v in (("chan_gan", (-12, 8)), ("chan_xa", (-8, 6))):
        key(a, f"{b}.translate", (0, (0, 0)), (0.09, v, "easeOut"), (d, (0, 0), "easeInOut"))
    for i, b in enumerate(sorted(n for n in PT if (n.startswith("da") and n[2:].isdigit()))):
        key(a, f"{b}.translate", (0, (0, 0)), (0.1, (-30 + 4 * i, 16 - 12 * (i % 2)), "easeOut"), (d, (0, 0), "easeInOut"))
    vai_spring(a)
    ops(f"vfx.shake {a} bone=than t=0.0 dur=0.16 amp=4 freq=30")


def die():
    a, d = "die", CFG["die"]
    ops(f"anim.add {a} dur={d}")
    k = d / 1.6

    # giật 0,08 -> lả -> mất phép: các mảnh rơi xuống đất (nặng, nảy nhỏ) -> nằm -> tan
    def drop(t, y_end, t0, t1, x_end=0.0):
        t0, t1 = t0 * k, t1 * k
        if t < t0:
            return (0.0, 0.0)
        if t <= t1:
            u = (t - t0) / (t1 - t0)
            return (x_end * u, y_end * u * u)
        q = t - t1
        bounce = 0.12 * abs(y_end) * math.exp(-q * 9) * abs(math.sin(q * 18)) if q < 0.4 else 0
        return (x_end, y_end + bounce)

    body_drop = -(TC[1] - 0.42 * BH)

    def than_t(t):
        if t < 0.38 * k:
            return (-14 * min(1, t / 0.08) + 6 * sstep((t - 0.08) / 0.3), 0.0)
        p = drop(t, body_drop, 0.38, 0.72)
        return (p[0] - 8, p[1])

    key(a, "than.rotate", (0, 0), (0.08, 8, "easeOut"), (0.35 * k, 2), (0.8 * k, -8, "easeIn"), (d, -8))
    dense(a, "than.translate", than_t, d)
    dense(a, "dau.rotate", lambda t: (12 * math.sin(math.pi * min(t, 0.12) / 0.12) if t < 0.12 else
                                      -3 + 3 * math.sin(2 * math.pi * (t - 0.12) / 0.3) if t < 0.62 * k else
                                      -3 - 8 * sstep((t - 0.62 * k) / 0.2)), d)
    dense(a, "fly_nam.translate", lambda t: drop(t, -(NG0[1] - 0.42 * FHN), 0.35, 0.62, 60 * K), d)
    dense(a, "nam_xa.translate", lambda t: drop(t, -(NX0[1] - 0.42 * FHX), 0.4, 0.72, -50 * K), d)
    key(a, "fly_nam.rotate", (0, 0), (0.35 * k, 6), (0.62 * k, -30, "easeIn"), (d, -30))
    key(a, "nam_xa.rotate", (0, 0), (0.4 * k, -4), (0.72 * k, 34, "easeIn"), (d, 34))
    # chân trượt ra hai bên lúc thân đổ (đầu rơi vào giữa, không đè chân)
    key(a, "chan_gan.translate", (0, (0, 0)), (0.4 * k, (0, 0)), (0.7 * k, (110 * K, -6), "easeOut"), (d, (110 * K, -6)))
    key(a, "chan_xa.translate", (0, (0, 0)), (0.4 * k, (0, 0)), (0.7 * k, (-100 * K, -6), "easeOut"), (d, (-100 * K, -6)))
    key(a, "chan_gan.rotate", (0, 0), (0.45 * k, 0), (0.7 * k, -18, "easeIn"), (d, -18))
    key(a, "chan_xa.rotate", (0, 0), (0.45 * k, 0), (0.7 * k, 16, "easeIn"), (d, 16))
    for i, b in enumerate(sorted(n for n in PT if (n.startswith("da") and n[2:].isdigit()))):
        y0 = w(b)[1]
        dense(a, f"{b}.translate", lambda t, y0=y0, i=i: drop(t, -(y0 - 15), 0.3 + 0.02 * i, 0.72 + 0.02 * i), d)
    # giáp vai (con của thân, trục thân chĩa lên: dời x = lên, y = sang trái) rơi xuống đất hai bên thân
    for b in VAI:
        up0 = w(b)[1] - TC[1]
        need = 0.4 * PT[b]["size"][1] - (TC[1] + body_drop) - up0
        side = (70 if b == "vai_xa" else -70) * K
        dense(a, f"{b}.translate", lambda t, need=need, side=side: (lambda p: (p[1], p[0]))(drop(t, need, 0.36, 0.7, side)), d)
        rz = 40 if b == "vai_xa" else -40
        key(a, f"{b}.rotate", (0, 0), (0.36 * k, 0), (0.7 * k, rz, "easeIn"), (d, rz))
    for sl in SLOTS:
        key(a, f"{sl}.alpha", (0, 1), (1.05 * k, 1), (d, 0))


def appear():
    a, d = "appear", CFG["appear"]
    ops(f"anim.add {a} dur={d}")
    k = d / 0.9
    for s in SLOTS:
        key(a, f"{s}.alpha", (0, 0), (0.05, 1))
    ds = sorted(n for n in PT if (n.startswith("da") and n[2:].isdigit()))
    off = {"than": ((0, -180), 0.4), "fly_nam": ((300, 220), 0.44), "nam_xa": ((-300, 240), 0.46), "chan_gan": ((160, -120), 0.38),
           "chan_xa": ((-160, -120), 0.36)}
    for i, b in enumerate(ds):
        off[b] = (((-200, 200), (220, -100), (240, 220))[i % 3], 0.5 + 0.02 * i)
    for b, (v, t1) in off.items():
        v = sc(v)
        over = (-0.08 * v[0], -0.08 * v[1])
        key(a, f"{b}.translate", (0, v), (t1 * k, over, "easeOut"), (t1 * k + 0.12, (0, 0), "easeInOut"), (d, (0, 0)))
    for b, r in [("fly_nam", -60), ("nam_xa", 60)] + [(b, (120, -140, 160)[i % 3]) for i, b in enumerate(ds)]:
        key(a, f"{b}.rotate", (0, r), (0.45 * k, 0, "easeOut"), (d, 0))
    key(a, "than.scale", (0, (1, 1)), (0.4 * k, (1, 1)), (0.46 * k, (0.9, 1.08)), (0.6 * k, (1.03, 0.98), "easeOut"), (0.72 * k, (1, 1)),
        (d, (1, 1)))
    key(a, "dau.rotate", (0, 10), (0.42 * k, 10), (0.5 * k, -8), (0.64 * k, 6, "easeOut"), (0.76 * k, -1), (d, 0, "easeInOut"))
    vai_spring(a)
    ops(f"vfx.burst {a} image=bui prefix={a}_b bone=move count=5 t={0.4 * k:.3f} dur=0.45 speed=200 spread=160 gravity=-30 fade=0.45 "
        f"scale=0.8 scaleEnd=1.2 seed=5")


def evolve_a():
    """phần dạng 1 của clip tiến hóa (3,0 s, dạng 2 hiện lúc 1,1): run dần, nứt sáng, vỡ vỏ văng mảnh"""
    a, d, tb = "evolve_a", 3.0, 1.1
    ops(f"anim.add {a} dur={d}")

    def amp(t):
        return 0.0 if t < 0.25 else min(1.0, (t - 0.25) / 0.7)

    def shake(t, s):
        return s * amp(t) * math.sin(2 * math.pi * 13 * t) if t < tb - 0.05 else 0.0

    def burst(t, v, t0=tb - 0.05, t1=tb + 0.3):
        if t < t0:
            return (0.0, 0.0)
        u = 1 - (1 - min(1.0, (t - t0) / (t1 - t0))) ** 2
        return (v[0] * u, v[1] * u)

    def gather(t, v):                 # tay chân co về thân trong lúc dồn
        u = sstep((t - 0.25) / 0.7)
        return (v[0] * u, v[1] * u)

    dense(a, "than.translate", lambda t: (shake(t, 5) + burst(t, (0, -70))[0], 10 * sstep((t - 0.25) / 0.7) * (t < tb) + burst(t, (0, -70))[1]), d)
    dense(a, "than.rotate", lambda t: shake(t, 3) + burst(t, (-25, 0))[0], d)
    dense(a, "than.scale", lambda t: (1 + 0.06 * amp(t), 1 + 0.07 * amp(t)) if t < tb else (1.06, 1.07), d)
    dense(a, "dau.rotate", lambda t: shake(t, 2.5) + burst(t, (35, 0))[0], d)
    dense(a, "dau.translate", lambda t: burst(t, (160, 30)), d)          # dau: trục cha (thân chĩa lên) → x = lên
    dense(a, "fly_nam.translate", lambda t: (lambda g, b: (g[0] + b[0] + shake(t, 4), g[1] + b[1]))(
        gather(t, sc((-60, 24))) if t < tb else sc((-60, 24)), burst(t, sc((260, 90)))), d)
    dense(a, "nam_xa.translate", lambda t: (lambda g, b: (g[0] + b[0] - shake(t, 4), g[1] + b[1]))(
        gather(t, sc((50, 24))) if t < tb else sc((50, 24)), burst(t, sc((-260, 90)))), d)
    dense(a, "fly_nam.rotate", lambda t: shake(t, 4) + burst(t, (-70, 0))[0], d)
    dense(a, "nam_xa.rotate", lambda t: shake(t, 4) + burst(t, (70, 0))[0], d)
    dense(a, "chan_gan.translate", lambda t: (shake(t, 3) + burst(t, sc((150, -40)))[0], burst(t, sc((150, -40)))[1]), d)
    dense(a, "chan_xa.translate", lambda t: (shake(t, 3) + burst(t, sc((-150, -40)))[0], burst(t, sc((-150, -40)))[1]), d)
    for i, b in enumerate(sorted(n for n in PT if (n.startswith("da") and n[2:].isdigit()))):
        v = ((-260, 200), (260, -60), (280, 220))[i % 3]
        dense(a, f"{b}.translate", lambda t, v=v: burst(t, sc(v)), d)
    # nứt sáng hiện dần: đầu trước, thân, rồi hai nắm đấm; tắt cùng mảnh lúc vỡ (alpha mảnh do gop_tien_hoa khoá)
    for s, t0 in zip(NUT, (0.35, 0.5, 0.6, 0.66)):
        key(a, f"{s}.alpha", (0, 0), (t0, 0), (t0 + 0.2, 1), (tb - 0.05, 1), (tb + 0.25, 0), (d, 0))
        ops(f"key {a} {s}.attachment {t0:.3f}:{s} {tb + 0.25:.3f}:-")
    ops(f"vfx.burst {a} image=da prefix={a}_d bone=than count=12 t={tb - 0.05:.3f} dur=0.6 speed=700 spread=360 gravity=1200 spin=420 "
        f"fade=0.4 scale=1.3 scaleEnd=0.8 seed=9")


def main():
    ops(f"# clip quỷ đá dạng {FORM} — sinh bởi ArtGen/Spine/quy_da/quy_da_anim.py")
    vfx_art()
    for f in (idle, walk, attack, cast, skill, hit, die, appear):
        f()
    if FORM == "1":
        evolve_a()
    open(OUT, "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n")
    print(f"{len(L)} dòng -> {OUT}")


if __name__ == "__main__":
    main()

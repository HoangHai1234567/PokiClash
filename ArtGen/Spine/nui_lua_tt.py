# -*- coding: utf-8 -*-
"""(lan_hoa, 2026-12-04) Clip thắng / thua ("win", "lose") của Hỏa Sơn Long (lan_hoa: nui_lua_non → nui_lua_2 → nui_lua_1), theo
ArtGen/Spine/thang_thua/DAC_TA.md.

Vì sao không viết trong nui_lua_rig.py: cả ba dạng dựng từ dữ liệu quét con gốc `<SXS>/scan/monster_3654` (att_goc.json, info.json,
sample.json); máy này KHÔNG có thư mục đó (D:\\Ripper\\SwordxStaff\\scan chỉ có monster_3655...), nên script nguồn không dựng lại được.
Theo DAC_TA mục 3: hai clip viết bằng mã riêng THẲNG trên rig trong Assets: đọc xương + dáng khung 0 idle của file game, đặt dáng từng khung
(30 khung/giây), giải IK chân tại chỗ, sinh timeline cùng định dạng (khoá thẳng, lược RDP). Chỉ THÊM hai clip; xương, slot, ảnh, clip cũ y
nguyên (ghép bằng thang_thua/ghep_clip.py). Dựng lại rig sau này thì chạy lại `dung` + `ghep` trên file mới.

    py -3 -I ArtGen/Spine/nui_lua_tt.py dung [dạng ...]          → thang_thua/dung/<dạng>/<dạng>_tt.atomik (file game + win + lose)
    py -3 -I ArtGen/Spine/nui_lua_tt.py ghep [dạng ...] [--nop]   CHỈ win + lose vào file game → dung/<dạng>_ghep.atomik (--nop: thang_thua/ra/)
    py -3 -I ArtGen/Spine/nui_lua_tt.py kiem [dạng ...] [--nop] [--chi-so]
        nối vòng (đầu ↔ cuối; win còn so khung 0 idle của FILE GAME), góc nhảy 360° mọi xương 60 khung/giây, bước dời, ngang / cao, đáy lúc
        cham_dat, bàn chân trượt, hàm dính bản lề; GIF tốc độ thật + tờ 12 khung (giờ + sự kiện) → dung/xem/ (--nop: thang_thua/xem/)
    py -3 -I ArtGen/Spine/nui_lua_tt.py soi <dạng> <clip> <t,t,...> [x0,y0,x1,y1] [tỉ lệ] [file]   tờ soi cận (khung nhìn đơn vị rig)
dạng: nui_lua_non | nui_lua_2 | nui_lua_1 (mặc định cả ba). GIF / tờ khung vẽ cả clip "aura" phủ lên (khói), như game.
Xương, lưới, chuyển động gốc của rig là của nhà phát hành game tham khảo: dùng nội bộ.
"""
import math
import os
import sys

import cv2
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

DANG = ["nui_lua_non", "nui_lua_2", "nui_lua_1"]
FPS = 30
TOL = {0: 0.04, 1: 0.12, 2: 0.0008}                     # dung sai lược khoá: xoay (độ), dời (đơn vị), tỉ lệ
BG = (214, 214, 214)
FONT = "C:/Windows/Fonts/arial.ttf"


def file_game(d):
    return os.path.join(FORMS, d, d + ".atomik")


# ---------------------------------------------------------------- đường cong
def c01(x):
    return min(1.0, max(0.0, x))


def ez(x, k="io"):
    x = c01(x)
    if k == "l":
        return x
    if k == "i":
        return x * x
    if k == "o":
        return 1 - (1 - x) * (1 - x)
    if k == "i3":
        return x * x * x
    if k == "o3":
        return 1 - (1 - x) ** 3
    return x * x * (3 - 2 * x)


def K(t, pts):
    """đường khoá: pts = [(t0, v0), (t1, v1, kiểu), ...]; kiểu nội suy của đoạn ghi ở khoá cuối đoạn (io / i / o / l / i3 / o3)."""
    if t <= pts[0][0]:
        return pts[0][1]
    for a, b in zip(pts, pts[1:]):
        if t <= b[0]:
            k = b[2] if len(b) > 2 else "io"
            return a[1] + (b[1] - a[1]) * ez((t - a[0]) / max(1e-6, b[0] - a[0]), k)
    return pts[-1][1]


def bump(t, t0, t1, t2, t3):
    """0 → 1 (t0..t1, êm) giữ (t1..t2) → 0 (t2..t3)."""
    if t <= t0 or t >= t3:
        return 0.0
    if t < t1:
        return ez((t - t0) / (t1 - t0))
    if t <= t2:
        return 1.0
    return 1.0 - ez((t - t2) / (t3 - t2))


def gauss(t, t0, w):
    return math.exp(-((t - t0) / w) ** 2)


def lac2(t, t0, t1, bien, ra=0.12, vao=0.08):
    """hai dáng lệch ±bien đổi nhau mỗi 2 khung (giữ chiêu / gồng), vào ra êm."""
    if not t0 <= t <= t1:
        return 0.0
    k = int(round((t - t0) * FPS)) // 2
    return bien * (1 if k % 2 == 0 else -1) * min(1.0, (t1 - t) / ra, (t - t0) / vao + 0.25)


def wrap(g):
    return (g + 180.0) % 360.0 - 180.0


def goc(v):
    return math.degrees(math.atan2(v[1], v[0]))


# ---------------------------------------------------------------- rig
class Rig:
    def __init__(self, d, path=None):
        self.d = d
        self.path = path or file_game(d)
        self.J, self.img, self.ver = A.load(self.path)
        J = self.J
        self.B = A.bi(J)
        self.SL = A.si(J)
        self.nb = len(J["bones"])
        self.S = np.array([[b["x"], b["y"], b["rot"], b["sx"], b["sy"]] for b in J["bones"]], float)
        self.P0 = A.Pose(J).at(A.clip(J, "idle"), 0.0)
        self.L0 = self.P0.l.copy()
        self.W0 = self.P0.w.copy()
        self.cao = float(J["game"]["height"])
        self.chibi = "c_chan1_p" in self.B
        con = {}
        for i, b in enumerate(J["bones"]):
            con.setdefault(b["parent"], []).append(i)
        self.con = con
        # miệng núi lửa / miệng ống có khói (xương ong_* mang khoi_*)
        self.khoi_moc = [J["bones"][i]["name"] for i in range(self.nb) if J["bones"][i]["name"].startswith("ong_") and
                         any(J["bones"][k]["name"].startswith("khoi_") for k in con.get(i, []))]
        self.khoi_slot = [s["name"] for s in J["slots"] if s["name"].startswith("khoi_")]
        # ống núi lửa (xương mang ảnh ống), trục dọc ống: chibi = ong_p_* (trục y cục bộ), dạng lớn = xương ống của họ (trục x)
        mang = self.mang_slot()
        if self.chibi:
            self.ong = [(n, "y") for n in sorted(self.B) if n.startswith("ong_p_")]
        else:
            self.ong = [(n, "x") for n in ("bone30", "bone31", "bone33", "bone34", "bone38", "bone39", "bone40", "bone41", "bone42",
                                           "bone43", "bone44") if n in mang]
        self.nui = "bone28"
        nx = self.W0[self.B[self.nui]][4]
        self.ong_info = {}
        for n, ax in self.ong:
            w = self.W0[self.B[n]]
            g = goc((w[0], w[2])) if ax == "x" else goc((w[1], w[3]))
            dau = 1.0 if (g > 92 or (abs(g - 90) <= 2 and w[4] < nx)) else -1.0     # ngả ra ngoài: ống nghiêng trái thì +, nghiêng phải thì −
            dai = 1.0
            vs = self.dinh_slot_cua(n)
            if len(vs):
                dai = float(np.ptp(vs, axis=0).max())
            self.ong_info[n] = dict(ax=ax, g=g, dau=dau, dai=dai, xy=w[4:6].copy())
        # chân
        if self.chibi:
            self.tru = {}
            for slot, cha in (("c_chan1", "bone3"), ("c_chan2", "bone3"), ("c_chan3", "bone5"), ("c_chan4", "bone5")):
                b = slot + "_p"
                V = self.P0.verts(self.J["slots"][self.SL[slot]]["att"])
                x0, y0 = V.min(0)
                x1, y1 = V.max(0)
                Hb = np.array([(x0 + x1) / 2, y1 - 0.2 * (y1 - y0)])
                Wc = self.mat(self.W0[self.B[cha]])
                hip = np.linalg.solve(Wc, np.array([Hb[0], Hb[1], 1.0]))[:2]
                self.tru[slot] = dict(b=b, cha=cha, hip=hip, Hb=Hb, Ab=self.W0[self.B[b]][4:6].copy(), rb=self.L0[self.B[b], 2],
                                      syb=self.L0[self.B[b], 4], day=y0)
            self.truoc = ("c_chan3", "c_chan4")
            self.pivot = (self.tru["c_chan1"]["Hb"] + self.tru["c_chan2"]["Hb"]) / 2
            # gốc trụ ở dáng idle0 = (cục bộ trụ) trong hệ `move` → phần bù để đặt đáy trụ đúng chỗ thế giới
            self.cha_p = {s: self.W0[self.B[c["b"]]][4:6] - self.L0[self.B[c["b"]], :2] for s, c in self.tru.items()}
        else:
            self.chan = {}
            for k, (u, l, e) in {"sau_gan": ("bone11", "bone12", "bone13"), "sau_xa": ("bone23", "bone24", "bone25"),
                                 "truoc_gan": ("bone15", "bone16", "bone17"), "truoc_xa": ("bone19", "bone20", "bone21")}.items():
                pu, pl, pe = (self.W0[self.B[x]][4:6] for x in (u, l, e))
                s = 1.0 if wrap(goc(pl - pu) - goc(pe - pu)) > 0 else -1.0
                self.chan[k] = dict(u=u, l=l, e=e, T0=pe.copy(), ge=goc((self.W0[self.B[e]][0], self.W0[self.B[e]][2])), s=s)
            self.truoc = ("truoc_gan", "truoc_xa")
            self.pivot = 0.15 * self.W0[self.B["bone11"]][4:6] + 0.85 * self.W0[self.B["bone23"]][4:6]
        # gốc của bone3 trong hệ trước `move` (cha bone2 → bone chỉ dời)
        self.cha3 = self.W0[self.B["bone"]][4:6].copy()

    @staticmethod
    def mat(w):
        return np.array([[w[0], w[1], w[4]], [w[2], w[3], w[5]], [0, 0, 1.0]])

    def mang_slot(self):
        """tên xương mang (trọng số lớn nhất) của từng slot đang có hình."""
        out = set()
        for sl in self.J["slots"]:
            a = sl.get("att", -1)
            if a < 0:
                continue
            w = self.J["atts"][a]["wInfo"]
            acc, k = {}, 0
            while k < len(w):
                n = int(w[k])
                k += 1
                for _ in range(n):
                    acc[int(w[k])] = acc.get(int(w[k]), 0.0) + w[k + 3]
                    k += 4
            out.add(self.J["bones"][max(acc, key=acc.get)]["name"])
        return out

    def dinh_slot_cua(self, bone):
        bi = self.B[bone]
        res = []
        for sl in self.J["slots"]:
            a = sl.get("att", -1)
            if a < 0:
                continue
            w = self.J["atts"][a]["wInfo"]
            if int(w[0]) == 1 and int(w[1]) == bi:
                res.append(self.P0.verts(a))
        return np.vstack(res) if res else np.zeros((0, 2))

    def the_gioi(self, L):
        P = A.Pose(self.J)
        P.l[:] = L
        P.world()
        return P


class Q:
    """dáng một khung: bắt đầu từ khung 0 idle của file game; xoay / dời cộng, tỉ lệ nhân (như runtime)."""

    def __init__(self, rig):
        self.r = rig
        self.L = rig.L0.copy()
        self.al = {}
        self.nhac = {}                                    # chân nhấc: tên chân → (dx, dy, xoay thêm, theo thân 0..1)

    def rot(self, b, g):
        self.L[self.r.B[b], 2] += g

    def move(self, b, x, y):
        i = self.r.B[b]
        self.L[i, 0] += x
        self.L[i, 1] += y

    def scale(self, b, sx, sy):
        i = self.r.B[b]
        self.L[i, 3] *= sx
        self.L[i, 4] *= sy

    def pitch(self, g, dy=0.0, dx=0.0):
        """xoay cả thân (bone3) quanh điểm tựa giữa hai hông sau, rồi dời; chân sau do IK giữ bám đất."""
        i = self.r.B["bone3"]
        o = self.L[i, :2] + self.r.cha3
        p = self.r.pivot
        c, s = math.cos(math.radians(g)), math.sin(math.radians(g))
        v = o - p
        o2 = p + np.array([c * v[0] - s * v[1], s * v[0] + c * v[1]]) + np.array([dx, dy])
        self.L[i, :2] = o2 - self.r.cha3
        self.L[i, 2] += g

    def chot(self):
        """đặt chân sau khi thân đã đặt: chibi = trụ đá cứng (như nui_lua_chibi.ik), dạng lớn = IK hai đốt, bàn chân giữ góc."""
        r = self.r
        if r.chibi:
            P = r.the_gioi(self.L)
            mv = r.mat(P.w[r.B["move"]])
            for slot, c in r.tru.items():
                dx, dy, gx, theo = self.nhac.get(slot, (0.0, 0.0, 0.0, 0.0))
                Hh = (r.mat(P.w[r.B[c["cha"]]]) @ np.array([c["hip"][0], c["hip"][1], 1.0]))[:2]
                T = c["Ab"] + theo * (Hh - c["Hb"]) + np.array([dx, dy])                 # đáy trụ trong thế giới (đứng yên khi không nhấc)
                d1, d0 = Hh - T, c["Hb"] - c["Ab"]
                lech = wrap(goc(d1) - goc(d0))
                i = r.B[c["b"]]
                Tm = np.linalg.solve(mv, np.array([T[0], T[1], 1.0]))[:2]                # về hệ của `move` (nén giãn không làm đáy trượt)
                pm = r.cha_p[slot]
                self.L[i, 0] = Tm[0] - pm[0]
                self.L[i, 1] = Tm[1] - pm[1]
                self.L[i, 2] = c["rb"] + float(np.clip(0.6 * lech, -14.0, 14.0)) + gx
                k = float(np.hypot(*d1) / max(1e-6, np.hypot(*d0)))
                self.L[i, 4] = c["syb"] * min(1.15, max(1.0, k))
            return
        for lan in range(3):
            for k, c in r.chan.items():
                dx, dy, gx, _ = self.nhac.get(k, (0.0, 0.0, 0.0, 0.0))
                T = c["T0"] + np.array([dx, dy])
                iu, il, ie = r.B[c["u"]], r.B[c["l"]], r.B[c["e"]]
                P = r.the_gioi(self.L)
                pu, pl, pe = P.w[iu][4:6], P.w[il][4:6], P.w[ie][4:6]
                L1, L2 = float(np.hypot(*(pl - pu))), float(np.hypot(*(pe - pl)))
                d = T - pu
                dist = float(np.clip(np.hypot(*d), abs(L1 - L2) + 1e-3, L1 + L2 - 1e-3))
                ca = (L1 * L1 + dist * dist - L2 * L2) / (2 * L1 * dist)
                a = goc(d) + c["s"] * math.degrees(math.acos(max(-1.0, min(1.0, ca))))
                Kn = pu + L1 * np.array([math.cos(math.radians(a)), math.sin(math.radians(a))])
                self.L[iu, 2] += wrap(goc(Kn - pu) - goc(pl - pu))
                P = r.the_gioi(self.L)
                pl, pe = P.w[il][4:6], P.w[ie][4:6]
                Tc = Kn + L2 * (T - Kn) / max(1e-6, np.hypot(*(T - Kn)))
                self.L[il, 2] += wrap(goc(Tc - pl) - goc(pe - pl))
                P = r.the_gioi(self.L)
                we = P.w[ie]
                self.L[ie, 2] += wrap(c["ge"] + gx - goc((we[0], we[2])))


# ---------------------------------------------------------------- lò xo phụ kiện (ống núi lửa trễ theo thân)
def lo_xo(sig, dt, f, z, lap=False):
    """bám theo tín hiệu sig (mảng) bằng lò xo tần số f (Hz), tắt dần z. lap: chạy ba vòng lấy vòng cuối (clip lặp)."""
    w = 2 * math.pi * f
    n = len(sig)
    x, v = sig[0], 0.0
    vong = 3 if lap else 1
    out = np.zeros(n)
    for _ in range(vong):
        for i in range(n):
            a = w * w * (sig[i] - x) - 2 * z * w * v
            v += a * dt
            x += v * dt
            out[i] = x
    return out


# ---------------------------------------------------------------- biên đạo
# Mỗi dạng: số đo theo chiều cao game (cao), giờ theo giây. Dạng sau nặng hơn: lấy đà dài hơn, vòng dài hơn, biên độ thân ít hơn.
CFG = {
    "nui_lua_non": dict(
        D_win=2.4, D_lose=2.6, kieu="le",
        # dậm chân trước luân phiên: (chân, nhấc từ, đỉnh, chạm đất)
        dam=[("c_chan3", 0.2333, 0.40, 0.50), ("c_chan4", 0.60, 0.7667, 0.8667)], nhac=0.07, nghieng=5.0, ngua=4.0,
        gam=1.10, giu=1.62, hat=(1.72, 1.86, 1.98), ngang=(7.0, 12.0), ha=(18.0, -16.0, -17.0), tron=0.42,
        no=0.6, no_cach=0.07, lun=(0.016, -2.5, -7.0, -11.0), ru=9.0),
    "nui_lua_2": dict(
        D_win=2.5, D_lose=2.8, kieu="song",
        nhom=(0.0, 0.30, 0.6667, 0.7667, 0.90), nghieng=(-2.5, 13.0), ngua=4.0, nang=(-0.012, 0.010), nhac=0.045,
        gam=1.1333, giu=1.6667, hat=(1.80, 1.94, 2.06), ngang=(9.0, 17.0), ha=(19.0, -17.0, -16.0), tron=0.44,
        no=0.6, no_cach=0.06, lun=(0.016, -2.0, -3.0, -7.0), ru=9.0),
    "nui_lua_1": dict(
        D_win=2.6, D_lose=3.0, kieu="song",
        nhom=(0.0, 0.40, 0.80, 0.9667, 1.10), nghieng=(-2.5, 14.0), ngua=4.5, nang=(-0.014, 0.010), nhac=(0.100, 0.070),
        gam=1.3667, giu=1.90, hat=(2.02, 2.15, 2.27), ngang=(12.0, 22.0), ha=(18.0, -16.0, 0.0), tron=0.46,
        no=0.55, no_cach=0.045, lun=(0.022, -2.0, -1.0, -11.0), ru=8.0),
}


def thu_tu_no(r):
    """thứ tự ống bùng: núi lửa chính trước, rồi lan ra theo khoảng cách tới miệng núi lửa chính."""
    c = r.W0[r.B["ong_cc"]][4:6]
    return sorted(r.ong_info, key=lambda n: np.hypot(*(r.ong_info[n]["xy"] - c)))


def xung_ong(u):
    """co dọc ống rồi bật dài (bùng), tắt dần; u = giây sau lúc ống đó bùng."""
    if u <= 0:
        return 0.0
    if u < 0.06:
        return -0.07 * ez(u / 0.06)
    if u < 0.16:
        return -0.07 + 0.165 * ez((u - 0.06) / 0.10, "o")
    q = u - 0.16
    return 0.095 * math.exp(-q / 0.12) * math.cos(2 * math.pi * q / 0.34)


def ap_ong(q, n, ax, k):
    if ax == "x":
        q.scale(n, 1 + k, 1 - 0.4 * k)
    else:
        q.scale(n, 1 - 0.4 * k, 1 + k)


def bien_dao(r, clip):
    """→ (dur, hàm đặt dáng f(t) → Q, sự kiện [(t, tên)])."""
    c = CFG[r.d]
    cao = r.cao
    ong_no = thu_tu_no(r)
    D = c["D_win"] if clip == "win" else c["D_lose"]
    dt = 1.0 / 240
    tt = np.arange(0.0, D + 1e-9, dt)

    # ------------------------------------------------ WIN
    if clip == "win":
        ev = []
        if c["kieu"] == "song":
            t0, t1, t2, t3, ts = c["nhom"]
            g0, g1 = c["nghieng"]
            n0, n1 = c["nang"]

            def nghieng(t):
                v = K(t, [(t0, 0.0), (t1, g0), (t2, g1, "o"), (t3, g1 + 0.6, "l"), (ts, -1.2, "i"), (ts + 0.22, 0.4, "o"),
                          (c["gam"] + 0.04, c["ngua"], "io"), (c["giu"], c["ngua"] + 0.4, "l"), (c["hat"][0], 0.6 * c["ngua"]), (c["hat"][1], c["ngua"], "o"),
                          (D - 0.05, 0.0, "io")])
                return v

            def nang(t):
                return cao * K(t, [(t0, 0.0), (t1, n0), (t2, n1, "o"), (t3, n1 + 0.002, "l"), (ts, -0.004, "i"),
                                   (ts + 0.07, -0.016, "o"), (ts + 0.30, 0.004, "io"), (c["giu"], 0.006, "l"), (D - 0.05, 0.0, "io")])

            ev.append((ts, "cham_dat"))
        else:
            def nghieng(t):
                v = 0.0
                for ch, a, b, e in c["dam"]:
                    v += c["nghieng"] * (ez((t - a) / (b - a), "o") if t < b else 1 - ez((t - b) / (e - b), "i3")) if a <= t <= e else 0.0
                    v += -0.8 * gauss(t, e + 0.05, 0.05)
                v += K(t, [(0.95, 0.0), (c["gam"] + 0.04, c["ngua"], "io"), (c["giu"], c["ngua"] + 0.4, "l"), (c["hat"][0], 0.6 * c["ngua"]), (c["hat"][1], c["ngua"], "o"),
                           (D - 0.05, 0.0, "io")])
                return v

            def nang(t):
                v = K(t, [(0.0, 0.0), (0.20, -0.010), (0.30, 0.0, "o"), (D, 0.0)])
                for ch, a, b, e in c["dam"]:
                    v += -0.014 * gauss(t, e + 0.06, 0.06)
                v += K(t, [(0.95, 0.0), (c["gam"], 0.008, "io"), (c["giu"], 0.010, "l"), (D - 0.05, 0.0, "io")])
                return cao * v

            for ch, a, b, e in c["dam"]:
                ev.append((e, "cham_dat"))
        ev.append((c["gam"], "gam"))
        tg_ham = c["gam"] - 0.10                               # bắt đầu há, mở hết ở giờ gầm

        def dau_len(t):
            """ngẩng đầu (cổ, đầu) 0..1 quanh nhịp gầm; cúi gằm nhẹ lúc lấy đà / hạ chân."""
            return K(t, [(0.0, 0.0), (c["gam"] - 0.30, 0.0), (c["gam"] + 0.02, 1.0, "o"), (c["giu"], 1.08, "l"),
                         (c["hat"][0], 0.35, "io"), (D, 0.0)])

        def hat(t):
            """hất sừng: hạ đầu lấy đà rồi hất mạnh lên, về."""
            h0, h1, h2 = c["hat"]
            return K(t, [(0.0, 0.0), (h0 - 0.10, 0.0), (h1, -1.0, "io"), (h2, 1.25, "o"), (h2 + 0.28, 0.0, "io"), (D, 0.0)])

        # thân: tín hiệu cho lò xo ống (độ nghiêng + nâng hạ)
        sg_g = np.array([nghieng(t) for t in tt])
        sg_y = np.array([nang(t) for t in tt]) / cao * 100.0
        no_t = {n: c["gam"] - 0.06 + (i + 1) * c["no_cach"] for i, n in enumerate(ong_no)}
        no_cc = c["gam"] - 0.08

        def khoi_to(t, t_no):
            return c["no"] * K(t, [(0.0, 0.0), (t_no - 0.02, 0.0), (t_no + 0.22, 1.0, "o"), (c["giu"] + 0.12, 0.9, "l"),
                                   (D - 0.18, 0.0, "io")])
    # ------------------------------------------------ LOSE
    else:
        dy0, g_lun, g_co, g_dau = c["lun"]
        ev = []

        def tho(t):
            """một tiếng thở dài: hít lên (+1) rồi xẹp sâu (−0,9), về dáng xìu; 0 ở đầu và cuối vòng."""
            return K(t, [(0.0, 0.0), (0.12 * D, 0.0), (0.38 * D, 1.0, "io"), (0.44 * D, 1.05, "l"), (0.62 * D, -0.9, "o"),
                         (0.72 * D, -1.0, "l"), (0.92 * D, 0.0, "io"), (D, 0.0)])

        def nghieng(t):
            return g_lun + 1.2 * tho(t)

        def nang(t):
            b = tho(t)
            return cao * (-dy0 + (0.010 if b > 0 else 0.009) * b)

        sg_g = np.array([nghieng(t) for t in tt])
        sg_y = np.array([nang(t) for t in tt]) / cao * 100.0

    # lò xo từng ống (ống dài lắc chậm hơn)
    dmax = max(v["dai"] for v in r.ong_info.values()) if r.ong_info else 1.0
    lx = {}
    for n, v in r.ong_info.items():
        f = 2.9 - 1.0 * v["dai"] / dmax
        lx[n] = (lo_xo(sg_g, dt, f, 0.32, lap=clip == "lose"), lo_xo(sg_y, dt, f * 0.9, 0.28, lap=clip == "lose"))
    lx_nui = (lo_xo(sg_g, dt, 2.0, 0.4, lap=clip == "lose"), lo_xo(sg_y, dt, 1.8, 0.35, lap=clip == "lose"))

    def tre(n, t):
        i = min(len(tt) - 1, int(round(t / dt)))
        a, b = lx[n] if n in lx else lx_nui
        k = 1.0 - ez((t - (D - 0.40)) / 0.36) if clip == "win" else 1.0        # win: hoà phần lò xo về 0 trước khung cuối (= idle0)
        return k * (sg_g[i] - a[i]), k * (sg_y[i] - b[i])

    def f(t):
        q = Q(r)
        if clip == "win":
            g = nghieng(t)
            q.pitch(g, nang(t))
            # nén giãn lúc chân chạm đất (bám đất: chân do IK / trụ đặt lại)
            e = 0.0
            for te, nm in ev:
                if nm == "cham_dat":
                    e = max(e, gauss(t, te + 0.025, 0.05) * (1.0 if c["kieu"] == "song" else 0.6))
            q.scale("move", 1 + 0.032 * e, 1 - 0.042 * e)
            # rung nhẹ cả thân lúc gầm
            q.move("move", lac2(t, c["gam"] + 0.02, c["giu"], 1.2), 0.0)
            # chân trước nhấc
            if c["kieu"] == "song":
                t0, t1, t2, t3, ts = c["nhom"]
                nh = K(t, [(0.0, 0.0), (t1 - 0.05, 0.0), (t2, 1.0, "o"), (t3, 1.04, "l"), (ts, 0.0, "i"), (D, 0.0)])
                for k_, ch in enumerate(r.truoc):
                    if r.chibi:
                        q.nhac[ch] = (0.012 * cao * nh, c["nhac"] * cao * nh, 5.0 * nh, nh)
                    else:
                        q.nhac[ch] = (0.010 * cao * nh, c["nhac"][k_] * cao * nh, -12.0 * nh, nh)
            else:
                for ch, a, b, e2 in c["dam"]:
                    if a <= t <= e2:
                        nh = ez((t - a) / (b - a), "o") if t < b else 1 - ez((t - b) / (e2 - b), "i3")
                        q.nhac[ch] = (0.014 * cao * nh, c["nhac"] * cao * nh, 7.0 * nh, nh)
            # cổ, đầu: ngẩng gầm + hất sừng (cổ trễ đầu ~0,05 s, biên độ nửa)
            u = dau_len(t)
            h, h_tre = hat(t), hat(t - 0.05)
            n0, n1 = c["ngang"]
            giat = 0.0                                           # đầu giật xuống theo cú dậm
            if c["kieu"] == "song":                              # cúi gằm lúc lấy đà, ngẩng lên khi nhổm
                t0, t1, t2, t3, ts = c["nhom"]
                lay = K(t, [(t0, 0.0), (t0 + 0.7 * (t1 - t0), -1.0), (t1, -1.0, "l"), (t2, 1.0, "o"), (t3, 1.1, "l"), (ts, -0.2, "i"),
                            (ts + 0.25, 0.0), (D, 0.0)])
                giat = gauss(t, ts + 0.05, 0.05)
            else:
                lay = 0.0
                for ch, a_, b_, e_ in c["dam"]:
                    giat += 0.6 * gauss(t, e_ + 0.04, 0.045)
            q.rot("bone6b", n0 * u + 3.0 * h_tre + 3.5 * lay - 2.0 * giat + 0.4 * lac2(t, c["gam"] + 0.02, c["giu"], 1.0))
            q.rot("bone7", n1 * u + 9.0 * h + 5.0 * lay - 5.0 * giat + lac2(t, c["gam"] + 0.04, c["giu"], 1.3))
            # há mồm: hàm dính bản lề (chỉ xoay quanh khớp hàm), mở hết ở giờ gầm, ngậm dần sau giữ
            m = K(t, [(0.0, 0.0), (tg_ham, 0.0), (c["gam"], 1.0, "o"), (c["giu"] - 0.05, 0.92, "l"), (c["hat"][0] + 0.02, 0.0, "io"),
                      (D, 0.0)])
            m += lac2(t, c["gam"] + 0.03, c["giu"] - 0.05, 0.05)
            hu, hd, hp = c["ha"]
            if r.chibi:
                q.rot("ham_p", hp * m)
            else:
                q.rot("bone9", hu * m)
                q.rot("bone8", hd * m)
            # núi lửa bùng: ống co rồi bật dài lần lượt từ miệng chính lan ra, khói phình to (ảnh khói sẵn có, không vẽ thêm)
            ap_ong(q, r.nui, "x", 0.55 * xung_ong(t - no_cc))
            for n in ong_no:
                ap_ong(q, n, r.ong_info[n]["ax"], xung_ong(t - no_t[n]))
            for mo in r.khoi_moc:
                cha = r.J["bones"][r.J["bones"][r.B[mo]]["parent"]]["name"]
                tno = no_cc if mo == "ong_cc" else no_t.get(cha, no_cc + 0.1)
                s = 1.0 + khoi_to(t, tno) * (1.3 if mo == "ong_cc" else 1.0)
                q.scale(mo, s, s)
        else:
            b = tho(t)
            q.pitch(nghieng(t), nang(t))
            q.rot("bone6b", g_co + 2.0 * max(b, 0.0) + 1.0 * min(b, 0.0) + 0.5 * math.sin(2 * math.pi * 7.0 * t) * bump(t, 0.70 * D, 0.74 * D, 0.86 * D, 0.9 * D))
            # sụt sịt: hai lần giật đầu nhỏ sau thở dài
            sut = gauss(t, 0.80 * D, 0.025) + 0.8 * gauss(t, 0.87 * D, 0.025)
            q.rot("bone7", g_dau + 3.0 * max(b, 0.0) + 1.5 * min(b, 0.0) + 2.2 * sut)
            phi = bump(t, 0.44 * D, 0.50 * D, 0.58 * D, 0.68 * D)        # phì hơi: hé mồm lúc xẹp
            if r.chibi:
                q.rot("ham_p", -4.5 * phi)
            else:
                q.rot("bone8", -5.0 * phi - 1.5)
                q.rot("bone9", 2.0 * phi)
            # ống rũ ra ngoài, hít vào thì dựng lại một ít; núi lửa ngả theo
            for n, v in r.ong_info.items():
                q.rot(n, v["dau"] * c["ru"] * (1.0 - 0.35 * max(0.0, b) + 0.25 * max(0.0, -b)))
            q.rot(r.nui, 2.0 - 1.0 * max(0.0, b))
            # lửa lụi: khói nhỏ, mờ; thở dài thì miệng chính phì một cụm khói yếu
            for mo in r.khoi_moc:
                s = 0.42 + (0.38 * bump(t, 0.47 * D, 0.55 * D, 0.62 * D, 0.80 * D) if mo == "ong_cc" else 0.0)
                q.scale(mo, s, s)
            for sl in r.khoi_slot:
                q.al[sl] = 0.8
        # ống trễ theo thân (lò xo), núi lửa chính cũng nhún nhẹ
        for n, v in r.ong_info.items():
            dg, dy = tre(n, t)
            q.rot(n, -0.6 * dg + v["dau"] * 0.35 * dy)
        dg, dy = tre(None, t)
        q.rot(r.nui, -0.3 * dg + 0.15 * dy)
        q.chot()
        return q

    return D, f, sorted(ev)


# ---------------------------------------------------------------- khung → khoá
def rdp(ts, Y, tol):
    Y = np.asarray(Y, float).reshape(len(ts), -1)
    keep = {0, len(ts) - 1}

    def rec(i, j):
        if j <= i + 1:
            return
        t0, t1 = ts[i], ts[j]
        u = (ts[i + 1:j] - t0) / (t1 - t0)
        L = Y[i] + (Y[j] - Y[i]) * u[:, None]
        e = np.abs(Y[i + 1:j] - L).max(1)
        k = int(np.argmax(e))
        if e[k] > tol:
            m = i + 1 + k
            keep.add(m)
            rec(i, m)
            rec(m, j)

    rec(0, len(ts) - 1)
    return sorted(keep)


def lam_clip(r, ten):
    D, f, ev = bien_dao(r, ten)
    n = int(round(D * FPS))
    ts = np.array([i / FPS for i in range(n + 1)])
    ts[-1] = D
    Qs = [f(t) for t in ts]
    Ls = np.array([q.L for q in Qs])
    tls = []
    for i in range(r.nb):
        if r.J["bones"][i]["name"] in ("root",):
            continue
        rot = np.degrees(np.unwrap(np.radians(Ls[:, i, 2] - r.S[i, 2])))
        tr = Ls[:, i, 0:2] - r.S[i, 0:2]
        sc = Ls[:, i, 3:5] / np.where(np.abs(r.S[i, 3:5]) > 1e-9, r.S[i, 3:5], 1.0)
        if np.abs(rot).max() > 1e-4:
            idx = rdp(ts, rot, TOL[0])
            ks = []
            for k in idx:
                ks += [round(float(ts[k]), 4), round(float(rot[k]), 4), 0, 0, 0, 0, 0]
            tls.append({"bone": i, "type": 0, "keys": ks})
        if np.abs(tr).max() > 1e-4:
            idx = rdp(ts, tr, TOL[1])
            ks = []
            for k in idx:
                ks += [round(float(ts[k]), 4), round(float(tr[k, 0]), 4), round(float(tr[k, 1]), 4)] + [0] * 9
            tls.append({"bone": i, "type": 1, "keys": ks})
        if np.abs(sc - 1).max() > 1e-5:
            idx = rdp(ts, sc, TOL[2])
            ks = []
            for k in idx:
                ks += [round(float(ts[k]), 4), round(float(sc[k, 0]), 5), round(float(sc[k, 1]), 5)] + [0] * 9
            tls.append({"bone": i, "type": 2, "keys": ks})
    sa = []
    for sl in sorted({s for q in Qs for s in q.al}):
        v = np.array([q.al.get(sl, 1.0) for q in Qs])
        idx = rdp(ts, v, 0.004)
        ks = []
        for k in idx:
            ks += [round(float(ts[k]), 4), round(float(v[k]), 4), 0, 0, 0, 0, 0]
        sa.append({"slot": r.SL[sl], "keys": ks})
    return {"name": ten, "dur": round(D, 4), "tls": tls, "sk": [], "sa": sa,
            "ev": [{"t": round(float(t), 4), "name": nm, "s": ""} for t, nm in ev]}


def dung(d):
    import ghep_clip
    r = Rig(d)
    clips = [lam_clip(r, c) for c in ("win", "lose")]
    ra = os.path.join(DUNG, d)
    os.makedirs(ra, exist_ok=True)
    out = os.path.join(ra, d + "_tt.atomik")
    ver, js, png = ghep_clip.doc(r.path)
    js["anims"] = [c for c in js["anims"] if c["name"] not in ("win", "lose")] + clips
    ghep_clip.ghi(out, ver, js, png)
    for c in clips:
        print(f"  {d} {c['name']}: {c['dur']} s, {len(c['tls'])} timeline, {sum(len(t['keys']) for t in c['tls'])} số khoá, sự kiện "
              f"{[(e['t'], e['name']) for e in c['ev']]}")
    print("  →", out)
    return out


def ghep(d, nop):
    import ghep_clip
    moi = os.path.join(DUNG, d, d + "_tt.atomik")
    ra = os.path.join(TT, "ra", d + ".atomik") if nop else os.path.join(DUNG, d + "_ghep.atomik")
    ghep_clip.main([file_game(d), moi, ra, "win", "lose"])
    return ra


# ---------------------------------------------------------------- vẽ (chép rua_lua_thang_thua.render, thêm phủ "aura" như AtomikPose.Overlay)
def phu_aura(J, P, t):
    """phủ clip lặp aura ở giây t lên tư thế vừa lấy mẫu (xoay, dời cộng; tỉ lệ nhân; độ đậm nhân), rồi tính lại thế giới."""
    try:
        ci = A.clip(J, "aura")
    except StopIteration:
        return P
    c = J["anims"][ci]
    t = t % c["dur"]
    for tl in c.get("tls") or []:
        i = tl["bone"]
        if tl["type"] == 0:
            P.l[i, 2] += A.s1(tl["keys"], t)
        else:
            vx, vy = A.s2(tl["keys"], t)
            if tl["type"] == 1:
                P.l[i, 0] += vx
                P.l[i, 1] += vy
            else:
                P.l[i, 3] *= vx
                P.l[i, 4] *= vy
    for k in c.get("sa") or []:
        P.alpha[k["slot"]] *= min(1.0, max(0.0, A.s1(k["keys"], t)))
    return P.world()


def tu_the(J, ci, t, aura=True, t_aura=None):
    P = A.Pose(J).sample(ci, t)
    if aura:
        return phu_aura(J, P, t if t_aura is None else t_aura)
    return P.world()


def render(J, img, P, box, scale, bg=None, ss=2, bo=()):
    x0, y0, x1, y1 = box
    k = scale * ss
    Wc, Hc = int(round((x1 - x0) * k)), int(round((y1 - y0) * k))
    acc = np.zeros((Hc, Wc, 4), np.float32)
    tex = img.astype(np.float32) / 255.0
    tex[..., :3] *= tex[..., 3:4]
    for s, a, V, al in P.items():
        if s in bo:
            continue
        uv = A.uv_px(J, img, a)
        dst = np.c_[(V[:, 0] - x0) * k, (y1 - V[:, 1]) * k]
        tris = np.array(J["atts"][a]["tris"]).reshape(-1, 3)
        for t in tris:
            src_t, dst_t = uv[t].astype(np.float32), dst[t].astype(np.float32)
            rr = cv2.boundingRect(dst_t)
            if rr[2] <= 0 or rr[3] <= 0:
                continue
            rx, ry, rw, rh = rr
            rx0, ry0, rx1, ry1 = max(rx, 0), max(ry, 0), min(rx + rw, Wc), min(ry + rh, Hc)
            if rx1 <= rx0 or ry1 <= ry0:
                continue
            M = cv2.getAffineTransform(src_t, dst_t - np.float32([rx, ry]))
            patch = cv2.warpAffine(tex, M, (rw, rh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
            mask = np.zeros((rh, rw), np.float32)
            cv2.fillConvexPoly(mask, np.round((dst_t - np.float32([rx, ry])) * 16).astype(np.int32), 1.0, cv2.LINE_AA, 4)
            pm = patch * (mask[..., None] * al)
            pp = pm[ry0 - ry:ry1 - ry, rx0 - rx:rx1 - rx]
            sub = acc[ry0:ry1, rx0:rx1]
            sub[:] = pp + sub * (1 - pp[..., 3:4])
    if bg is not None:
        acc = acc + (np.array(list(bg) + [255], np.float32) / 255.0) * (1 - acc[..., 3:4])
        acc[..., 3] = 1.0
    a = np.clip(acc[..., 3:4], 1e-6, 1)
    out = acc.copy()
    out[..., :3] = np.where(acc[..., 3:4] > 0, acc[..., :3] / a, 0)
    im = Image.fromarray(np.clip(out * 255 + 0.5, 0, 255).astype(np.uint8), "RGBA")
    return im.resize((Wc // ss, Hc // ss), Image.LANCZOS) if ss > 1 else im


_DIEM = {}


def diem_duc(J, img, ai, buoc=3):
    """điểm ảnh đục của hình ai, lấy thưa: (tam giác, toạ độ trọng tâm)."""
    key = (id(J), ai)
    if key in _DIEM:
        return _DIEM[key]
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
        lam = np.linalg.solve(M, (pts - a).T).T
        ok = (lam[:, 0] >= -1e-6) & (lam[:, 1] >= -1e-6) & (lam.sum(1) <= 1 + 1e-6)
        for l_ in lam[ok]:
            ti_.append(i)
            bc.append((1 - l_[0] - l_[1], l_[0], l_[1]))
        pts = pts[~ok]
    _DIEM[key] = (tris, np.array(ti_, int), np.array(bc, float).reshape(-1, 3))
    return _DIEM[key]


def duc_tg(J, img, P, bo=()):
    res = []
    for s, a, V, al in P.items():
        if al <= 0.05 or s in bo:
            continue
        tris, ti_, bc = diem_duc(J, img, a)
        if len(ti_):
            res.append((V[tris[ti_]] * bc[:, :, None]).sum(1))
    return np.vstack(res) if res else np.zeros((0, 2))


# ---------------------------------------------------------------- đo
def do(J, img, clip, fps=60):
    ci = A.clip(J, clip)
    c = J["anims"][ci]
    D = c["dur"]
    ts = [min(D, i / fps) for i in range(int(round(D * fps)) + 1)]
    Ps = [A.Pose(J).at(ci, t) for t in ts]
    names = [b["name"] for b in J["bones"]]
    khoi = {i for i, s in enumerate(J["slots"]) if s["name"].startswith("khoi_")}
    o = {"dur": D, "ev": [(e["t"], e["name"]) for e in c.get("ev", [])]}
    L = np.array([P.l[:, 2] for P in Ps])
    dl = np.abs(np.diff(L, axis=0))
    i, j = np.unravel_index(int(np.argmax(dl)), dl.shape)
    o["goc_khoa"] = (float(dl.max()), names[j], ts[i])
    Wr = np.array([np.degrees(np.arctan2(P.w[:, 2], P.w[:, 0])) for P in Ps])
    dw = np.abs((np.diff(Wr, axis=0) + 180.0) % 360.0 - 180.0)
    i, j = np.unravel_index(int(np.argmax(dw)), dw.shape)
    o["goc_tg"] = (float(dw.max()), names[j], ts[i])
    best = (0.0, "", 0.0)
    for k in range(len(Ps) - 1):
        a_ = {(s, a): V for s, a, V, al in Ps[k].items() if al > 0.05 and s not in khoi}
        b_ = {(s, a): V for s, a, V, al in Ps[k + 1].items() if al > 0.05 and s not in khoi}
        for q in set(a_) & set(b_):
            dd = float(np.hypot(*(a_[q] - b_[q]).T).max())
            if dd > best[0]:
                best = (dd, J["slots"][q[0]]["name"], ts[k])
    o["buoc"] = best

    def lech(Pa, Pb):
        da = {(s, a): V for s, a, V, al in Pa.items() if al > 0.05}
        db = {(s, a): V for s, a, V, al in Pb.items() if al > 0.05}
        if set(da) != set(db):
            return float("inf")
        return max([float(np.hypot(*(da[q] - db[q]).T).max()) for q in da] or [0.0])

    o["dau_cuoi"] = lech(Ps[0], Ps[-1])
    o["dau_idle0"] = lech(Ps[0], A.Pose(J).at(A.clip(J, "idle"), 0.0))
    xs0, xs1, ys0, ys1 = [], [], [], []
    for P in Ps[::2]:
        V = duc_tg(J, img, P, khoi)
        xs0.append(V[:, 0].min())
        xs1.append(V[:, 0].max())
        ys0.append(V[:, 1].min())
        ys1.append(V[:, 1].max())
    Wd = np.array(xs1) - np.array(xs0)
    t2 = ts[::2]
    o["ngang"] = (float(Wd.max()), t2[int(np.argmax(Wd))])
    o["cao"] = (float(max(ys1)), t2[int(np.argmax(ys1))])
    o["thap"] = (float(min(ys0)), t2[int(np.argmin(ys0))])
    P0 = A.Pose(J).at(A.clip(J, "idle"), 0.0)
    o["thap_idle"] = float(duc_tg(J, img, P0, khoi)[:, 1].min())
    o["cham"] = []
    for t, n in o["ev"]:
        if n == "cham_dat":
            P = A.Pose(J).at(ci, t)
            o["cham"].append((t, float(duc_tg(J, img, P, khoi)[:, 1].min())))
    return o, Ps, ts


def chan_truot(J, Ps, ts, ten_ban):
    """bàn chân (gốc xương bàn) lệch bao xa so với khung 0 idle; trả [(tên, lệch lớn nhất, giờ)] (chân nhấc có chủ ý vẫn hiện ra)."""
    B = A.bi(J)
    P0 = A.Pose(J).at(A.clip(J, "idle"), 0.0)
    out = []
    for b in ten_ban:
        p0 = P0.w[B[b]][4:6]
        d = [float(np.hypot(*(P.w[B[b]][4:6] - p0))) for P in Ps]
        k = int(np.argmax(d))
        out.append((b, d[k], ts[k]))
    return out


def ham_ban_le(J, Ps, ts, chibi):
    """hàm dính bản lề: khoảng cách khớp hàm (gốc xương hàm) tới điểm bám cùng chỗ trên xương đầu, lớn nhất trong clip (≈ 0 là dính)."""
    B = A.bi(J)
    h, cha = ("ham_p", "bone7") if chibi else ("bone8", "bone7")
    P0 = A.Pose(J).at(A.clip(J, "idle"), 0.0)
    w = P0.w[B[cha]]
    M = np.array([[w[0], w[1], w[4]], [w[2], w[3], w[5]], [0, 0, 1.0]])
    lp = np.linalg.solve(M, np.array([P0.w[B[h]][4], P0.w[B[h]][5], 1.0]))
    m = 0.0
    for P in Ps:
        w = P.w[B[cha]]
        q = np.array([w[0] * lp[0] + w[1] * lp[1] + w[4], w[2] * lp[0] + w[3] * lp[1] + w[5]])
        m = max(m, float(np.hypot(*(P.w[B[h]][4:6] - q))))
    return m


# ---------------------------------------------------------------- GIF + tờ khung
def ve(J, img, clip, dang, ra_dir, cao_px=250):
    ci = A.clip(J, clip)
    c = J["anims"][ci]
    D = c["dur"]
    fps = 30
    n = int(round(D * fps))
    ts = [min(D, i / fps) for i in range(n + 1)]
    Ps = [tu_the(J, ci, t) for t in ts]
    bs = np.array([[V[:, 0].min(), V[:, 1].min(), V[:, 0].max(), V[:, 1].max()] for V in (duc_tg(J, img, P) for P in Ps)])
    h = J["game"]["height"]
    pad = 0.07 * h
    box = (bs[:, 0].min() - pad, min(bs[:, 1].min(), -0.05 * h) - pad, bs[:, 2].max() + pad, bs[:, 3].max() + pad)
    sc = cao_px / h
    ev = [(e["t"], e["name"]) for e in c.get("ev", [])]
    f15 = ImageFont.truetype(FONT, 15)
    frames = []
    for t, P in zip(ts, Ps):
        im = render(J, img, P, box, sc, bg=BG, ss=2).convert("RGB")
        d = ImageDraw.Draw(im)
        gy = box[3] * sc
        d.line([(0, gy), (im.width, gy)], fill=(168, 168, 168), width=2)
        txt = f"{dang} {clip} {t:.2f}s"
        for te, nm in ev:
            if te - 0.5 / fps <= t < te + 3.5 / fps:
                txt += f"  [{nm}]"
        d.text((8, 6), txt, fill=(70, 70, 70), font=f15)
        frames.append(im)
    os.makedirs(ra_dir, exist_ok=True)
    gif = os.path.join(ra_dir, f"{dang}_{clip}.gif")
    seq = frames[:-1]                       # khung cuối = khung đầu: bỏ cho vòng lặp đều
    seq[0].save(gif, save_all=True, append_images=seq[1:], duration=int(round(1000 / fps)), loop=0, optimize=False)
    sel = [i * n / 12.0 for i in range(12)]
    for te, _ in ev:
        k = int(np.argmin([abs(x - te * fps) for x in sel]))
        sel[k] = te * fps
    sel = sorted(sel)
    tw = frames[0].width
    th0 = frames[0].height
    k = min(1.0, 215.0 / tw)
    tw2, th2 = int(tw * k), int(th0 * k)
    lab = 40
    cot = 6
    sheet = Image.new("RGB", (tw2 * cot, (th2 + lab) * 2), BG)
    d = ImageDraw.Draw(sheet)
    f13 = ImageFont.truetype(FONT, 13)
    for q, x in enumerate(sel):
        t = x / fps
        P = tu_the(J, ci, t)
        im = render(J, img, P, box, sc, bg=BG, ss=2).convert("RGB")
        dd = ImageDraw.Draw(im)
        gy = box[3] * sc
        dd.line([(0, gy), (im.width, gy)], fill=(176, 176, 176), width=2)
        ox, oy = (q % cot) * tw2, (q // cot) * (th2 + lab)
        sheet.paste(im.resize((tw2, th2), Image.LANCZOS), (ox, oy))
        d.text((ox + 4, oy + th2 + 3), f"{clip} {t:.2f}s", fill=(30, 30, 30), font=f13)
        evs = [nm for te, nm in ev if abs(te - t) < 0.5 / fps]
        if evs:
            d.text((ox + 4, oy + th2 + 19), " ".join(evs), fill=(170, 20, 20), font=f13)
    for q in range(1, cot):
        d.line([(q * tw2, 0), (q * tw2, sheet.height)], fill=(150, 150, 150))
    png = os.path.join(ra_dir, f"{dang}_{clip}.png")
    sheet.save(png)
    return gif, png, n


def kiem(d, path, nop, chi_so):
    _DIEM.clear()
    J, img, _ = A.load(path)
    h = J["game"]["height"]
    chibi = "c_chan1_p" in A.bi(J)
    print(f"{path}: chiều cao game {h:.0f}; clip {[c['name'] for c in J['anims']]}")
    di, _, _ = do(J, img, "idle")
    print(f"  idle: ngang {di['ngang'][0]:.0f} = {di['ngang'][0] / h:.2f} × cao; đáy điểm đục khung 0 idle y {di['thap_idle']:.1f}")
    ban = ["c_chan1_p", "c_chan2_p", "c_chan3_p", "c_chan4_p"] if chibi else ["bone13", "bone25", "bone17", "bone21"]
    for c in ("win", "lose"):
        o, Ps, ts = do(J, img, c)
        print(f"  {c}: {o['dur']:.2f} s, sự kiện {[(round(t, 3), n) for t, n in o['ev']]}")
        print(f"    nối vòng: đầu ↔ cuối lệch {o['dau_cuoi']:.3f}" + (f"; đầu ↔ khung 0 idle lệch {o['dau_idle0']:.3f}" if c == "win" else ""))
        print(f"    góc nhảy 60 khung/giây: khoá {o['goc_khoa'][0]:.2f}° ({o['goc_khoa'][1]} @ {o['goc_khoa'][2]:.3f}s), thế giới "
              f"{o['goc_tg'][0]:.2f}° ({o['goc_tg'][1]} @ {o['goc_tg'][2]:.3f}s)")
        print(f"    bước dời lớn nhất (trừ khói) {o['buoc'][0]:.1f} ({o['buoc'][1]} @ {o['buoc'][2]:.3f}s)")
        print(f"    ngang lớn nhất {o['ngang'][0]:.0f} = {o['ngang'][0] / h:.2f} × cao (@ {o['ngang'][1]:.2f}s); cao nhất y {o['cao'][0]:.0f} "
              f"(@ {o['cao'][1]:.2f}s); thấp nhất y {o['thap'][0]:.1f} (@ {o['thap'][1]:.2f}s; idle0 {o['thap_idle']:.1f}); lúc cham_dat: "
              f"{[(round(t, 2), round(y, 1)) for t, y in o['cham']]}")
        print("    bàn chân lệch khỏi chỗ đứng: " + ", ".join(f"{b} {v:.1f} @{t:.2f}" for b, v, t in chan_truot(J, Ps, ts, ban)))
        print(f"    khớp hàm lệch khỏi điểm bám trên đầu: {ham_ban_le(J, Ps, ts, chibi):.3f}")
        if not chi_so:
            gif, png, nf = ve(J, img, c, d, os.path.join(TT, "xem") if nop else os.path.join(DUNG, "xem"))
            print(f"    {gif} ({nf} khung) | {png}")


def soi(d, clip, ts, view=None, sc=0.5, path=None):
    """tờ soi cận nhiều khung (không vẽ aura nếu clip là idle0)."""
    J, img, _ = A.load(path or os.path.join(DUNG, d, d + "_tt.atomik"))
    ci = A.clip(J, clip)
    Ps = [tu_the(J, ci, t) for t in ts]
    if view is None:
        bs = np.array([A.bounds(P) for P in Ps])
        view = (bs[:, 0].min() - 30, min(bs[:, 1].min(), -40) - 30, bs[:, 2].max() + 30, bs[:, 3].max() + 30)
    ims = []
    f13 = ImageFont.truetype(FONT, 14)
    for t, P in zip(ts, Ps):
        im = render(J, img, P, view, sc, bg=BG, ss=2).convert("RGB")
        dr = ImageDraw.Draw(im)
        gy = view[3] * sc
        dr.line([(0, gy), (im.width, gy)], fill=(150, 150, 150))
        dr.text((5, 5), f"{d} {clip} {t:.2f}", fill=(0, 0, 0), font=f13)
        ims.append(im)
    cot = min(len(ims), 4)
    hang = (len(ims) + cot - 1) // cot
    out = Image.new("RGB", (ims[0].width * cot, ims[0].height * hang), BG)
    for i, im in enumerate(ims):
        out.paste(im, ((i % cot) * im.width, (i // cot) * im.height))
    ra = os.path.join(DUNG, "xem")
    os.makedirs(ra, exist_ok=True)
    p = os.path.join(ra, f"soi_{d}_{clip}.png")
    out.save(p)
    print(p, out.size)


def main(a):
    nop = "--nop" in a
    chi_so = "--chi-so" in a
    a = [x for x in a if not x.startswith("--")]
    cmd = a[0] if a else ""
    if cmd == "soi":
        d, clip = a[1], a[2]
        ts = [float(x) for x in a[3].split(",")]
        view = tuple(float(x) for x in a[4].split(",")) if len(a) > 4 and a[4] != "-" else None
        sc = float(a[5]) if len(a) > 5 else 0.5
        soi(d, clip, ts, view, sc, a[6] if len(a) > 6 else None)
        return
    ds = [x for x in a[1:] if x in DANG] or DANG
    if cmd == "dung":
        for d in ds:
            dung(d)
    elif cmd == "ghep":
        for d in ds:
            ghep(d, nop)
    elif cmd == "kiem":
        for d in ds:
            p = os.path.join(TT, "ra", d + ".atomik") if nop else os.path.join(DUNG, d + "_ghep.atomik")
            kiem(d, p, nop, chi_so)
    else:
        print(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])

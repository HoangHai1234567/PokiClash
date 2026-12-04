# -*- coding: utf-8 -*-
"""Sọ Thạch DẠNG 2 (so_thach_2; tướng khởi đầu đảo Thổ, suất ải 1 id `thach_nhan`): RESKIN trên rig con gốc Sword x Staff monster_3666
(khủng long bốn chân thấp, lưng phủ cụm gai lớn, đầu thấp húc tới). Concept người dùng chọn: inbox/so_thach_2/tai_ve/L2_B.png (2026-11-29,
"B, làm tiếp rig dạng 2"). Ghi chú: inbox/so_thach_ghichu.md. Khuôn: thu_phao_rig.py (mỗi hình của họ một hình của mình, NGUYÊN lưới).

- Xương: đủ mọi xương của họ + `move` (sân nắn quãng lao), `mieng` (con của bone7, ở hàm: chỗ VFX gầm / phun). Dáng gốc = khung 0 idle_01
  (biến đổi riêng lấy mẫu bằng runtime Spine thật). 5 xương kế thừa "noRotationOrReflection" của họ (bone32/36/40/44/50): bộ dựng .atomik
  chỉ có kế thừa thường → góc riêng = góc thế giới − góc thế giới của cha (như tinh_hach_rig.rieng), ở mọi khung.
- Hình: mảnh lấy ngược từ concept (so_thach2_manh.py → inbox/so_thach_2/manh/part/<vùng>.png), gắn nguyên lưới + trọng số của họ.
  Mí mắt P_yanpi (chớp ở idle / hit / die) dời + phóng tới đúng con mắt concept (MAT_PX), vì mắt concept không trùng chỗ mắt con gốc.
- Thứ tự vẽ của họ không đổi ở clip nào (đã soi sample_goc): không cần slot di động, không khoá draw-order (.atomik bản 3).
- Clip (Claude chọn theo clip gốc, FX trên sân làm sau):
    idle   = chu kỳ 2 s của idle_01 (idle_01 dài 6 s = ba lần chu kỳ 2 s); walk = run_01; hit = hit_01; die = die_01 + giữ + mờ;
    attack = HÚC LAO: skill_01 (cúi đầu thu mình, hất húc) + `move` lao tới (sân nắn tới 72 % quãng), trúng lúc đầu hất;
    cast   = GẦM: skill_04 (thu mình, ngóc đầu há miệng gầm, giữ, run) — gai đá / sóng đất trồi ở đối thủ là VFX, đứng tại chỗ;
    skill  = ĐỘNG ĐẤT: skill_03 kéo dài (thu mình, chồm đứng hai chân sau, GIỮ run gồng, NỆN hai chân trước xuống, dội) — đứng tại chỗ;
    appear = rơi từ trên xuống, đáp nhún (dáng thu mình của skill_04), ngóc đầu gầm ngắn, về idle.

    py -3 -I ArtGen/Spine/quai/khoa.py nang -- py -3 -I ArtGen/Spine/so_thach2_rig.py      → inbox/so_thach_2/rig/ (so_thach_2.atomik ...)
    py -3 -I ArtGen/Spine/so_thach2_rig.py soi <clip> <giây,...> [tỉ lệ]                    → rig/soi_<clip>.png
    py -3 -I ArtGen/Spine/so_thach2_rig.py kiem                                              bước xoay lớn nhất giữa hai khung từng clip
    SO2_DAU=1.0 ...                                                                          tỉ lệ đầu (bone7); mặc định 1,15 vì mai sọ concept B to hơn đầu gốc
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
sys.path.insert(0, os.path.join(HERE, "mo_xe"))
from quai import anh, hoat, xuat, soi  # noqa: E402
from quai.khung import Sk, Pose  # noqa: E402
from quai.hoat import Clip  # noqa: E402
from quai.luoi import Luoi  # noqa: E402
import tho5  # noqa: E402
import hoa_ho as G  # noqa: E402

G.CODE, G.MON = "so_thach_2", "monster_3666"
G.BASE = os.path.join(HERE, "inbox", "so_thach_2")
G.MAU, G.TAI = os.path.join(G.BASE, "mau"), os.path.join(G.BASE, "tai_ve")
G.NHOM = []
G._C.clear()
G.luoi = tho5.luoi_sua

TEN = "so_thach_2"
RA = os.environ.get("SO2_RA") or os.path.join(G.BASE, "rig")
MANH = os.environ.get("SO2_MANH") or os.path.join(G.BASE, "manh", "part")
PX = float(os.environ.get("SO2_PX") or 1.0)          # ảnh mảnh ~0,69 px / đơn vị (cỡ concept) × PX
TI_LE = {"bone7": float(os.environ.get("SO2_DAU") or 1.15)}   # mai sọ concept B to hơn đầu gốc: phóng đầu 1,15 (soi so_concept.jpg)
SCAN = G.scan()
I = json.load(open(os.path.join(SCAN, "info.json"), encoding="utf-8"))
AG = json.load(open(os.path.join(SCAN, "att_goc.json"), encoding="utf-8"))
A0 = json.load(open(os.path.join(SCAN, "att_idle0.json"), encoding="utf-8"))
S = json.load(open(os.path.join(SCAN, "sample_goc.json"), encoding="utf-8"))
NB = [b["name"] for b in I["bones"]]
SL = [s["name"] for s in I["slots"]]
FPS = 30.0
WG = {b["name"]: np.array([[b["a"], b["b"], b["x"]], [b["c"], b["d"], b["y"]], [0, 0, 1.0]]) for b in AG["bones"]}
ZERO5 = np.array([0, 0, 0, 1, 1.0])
USE = ["idle_01", "run_01", "skill_01", "skill_03", "skill_04", "die_01", "hit_01", "stun_01"]   # stun_01: nền clip lose (2026-12-04)
BO_SLOT = {"shadow", "lujing_A", "lujing_B"}
W_C, H_C = 1536, 1024
MAT_PX = (943.0, 689.0)          # tâm tròng mắt trên concept L2_B (khối tối 63 × 51 px)
MAT_RONG = 70.0                  # bề ngang mí phải che (px concept): tròng 63 px + mép
MIENG_PX = (1000.0, 778.0)       # giữa hàm răng trên concept (chỗ VFX gầm ra)


def rieng(F):
    """biến đổi riêng (x, y, góc, sx, sy) mọi xương ở một khung mẫu, đổi về kế thừa THƯỜNG."""
    L = np.array(F["l"], float)[:, :5].copy()
    M = np.array(F["m"], float)
    gw = np.degrees(np.arctan2(M[:, 2], M[:, 0]))
    for i, b in enumerate(I["bones"]):
        if b["inherit"] == 2 and b["parent"] >= 0:
            L[i, 2] = gw[i] - gw[b["parent"]]
    return L


L0 = rieng(S["idle_01"]["frames"][0])


def concept_ve_the_gioi(px, py):
    """điểm ảnh concept (sơ đồ so_thach2_bo_cuc.py) → toạ độ thế giới khung 0 idle của họ."""
    atts = [a for a in A0["atts"] if a.get("xy")]
    xs = np.concatenate([a["xy"][0::2] for a in atts])
    ys = np.concatenate([a["xy"][1::2] for a in atts])
    s = min((W_C - 300) / (xs.max() - xs.min()), (H_C - 220) / (ys.max() - ys.min()))
    ox = (W_C - (xs.max() - xs.min()) * s) / 2 - xs.min() * s
    oy = (H_C - (ys.max() - ys.min()) * s) / 2 + ys.max() * s
    return np.array([(px - ox) / s, -(py - oy) / s]), s


# ---------------------------------------------------------------- chuyển động của họ (mẫu khung, kế thừa thường)
def _cd():
    out = {}
    for clip in USE:
        v = S[clip]
        fr = v["frames"]
        Ls = np.array([rieng(F) for F in fr])
        res = {}
        for i, b0 in enumerate(I["bones"]):
            if b0["name"] == "root":
                continue
            z = L0[i]
            Am = np.stack([Ls[:, i, 2] - z[2], Ls[:, i, 0] - z[0], Ls[:, i, 1] - z[1], Ls[:, i, 3] / (z[3] or 1.0), Ls[:, i, 4] / (z[4] or 1.0)], 1)
            Am[:, 0] = np.degrees(np.unwrap(np.radians(Am[:, 0])))
            Am[:, 0] -= 360.0 * round(Am[0, 0] / 360.0)
            if np.abs(Am - ZERO5).max() > 1e-4:
                res[b0["name"]] = Am
        hinh = [[(F["n"][k], float(F["a"][k])) for k in range(len(SL))] for F in fr]
        out[clip] = (float(v["dur"]), res, hinh, (len(fr) - 1) / max(1e-6, float(v["dur"])))
    return out


CD = _cd()


def mau(clip, t, lap=False):
    dur, R, fps = CD[clip][0], CD[clip][1], CD[clip][3]
    x = ((t % dur) if lap else min(max(t, 0.0), dur)) * fps
    out = {}
    for b, arr in R.items():
        n = len(arr)
        i0 = min(int(x), n - 1)
        i1 = min(i0 + 1, n - 1)
        w = x - i0
        out[b] = arr[i0] * (1 - w) + arr[i1] * w
    return out


def khung_ho(clip, t, lap=False):
    dur, fps = CD[clip][0], CD[clip][3]
    x = ((t % dur) if lap else min(max(t, 0.0), dur)) * fps
    return min(len(CD[clip][2]) - 1, int(round(x)))


def pha_gan(a, b, w):
    out = {}
    for k in set(a) | set(b):
        x, y = a.get(k, ZERO5), np.array(b.get(k, ZERO5), float)
        y[0] += 360.0 * round((x[0] - y[0]) / 360.0)
        out[k] = x * (1 - w) + y * w
    return out


def cong(d, bone, rot=0.0, x=0.0, y=0.0):
    v = np.array(d.get(bone, ZERO5), float)
    v[0] += rot
    v[1] += x
    v[2] += y
    d[bone] = v


def dat(P, d):
    for b, v in d.items():
        if abs(v[0]) > 1e-5:
            P.rot(b, float(v[0]))
        if abs(v[1]) > 1e-5 or abs(v[2]) > 1e-5:
            P.move(b, float(v[1]), float(v[2]))
        if abs(v[3] - 1) > 1e-6 or abs(v[4] - 1) > 1e-6:
            P.scale(b, float(v[3]), float(v[4]))


def em(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def tq(t, bang):
    for (a_, x), (b_, y) in zip(bang, bang[1:]):
        if t <= b_:
            return x + (y - x) * (t - a_) / max(1e-9, b_ - a_)
    return bang[-1][1]


def tat_dan(t, t0, bien, tan, giam):
    if t < t0:
        return 0.0
    s = t - t0
    return bien * math.exp(-s / giam) * math.sin(2 * math.pi * tan * s)


def giat(t, t0, sau=0.035, ve=0.16):
    if t < t0:
        return 0.0
    s = t - t0
    if s < sau:
        return em(s / sau)
    return max(0.0, 1.0 - em((s - sau) / ve))


def hien_theo_ho(sk, P, clip, t, lap=False):
    """độ đậm + hình của mọi slot theo khung của họ (mí mắt chớp)."""
    hinh = CD[clip][2][khung_ho(clip, t, lap)]
    for k, sl in enumerate(SL):
        if sl in BO_SLOT or sl not in sk.si:
            continue
        n, a = hinh[k]
        P.alpha[sl] = a if n is not None else 0.0
        if n is not None and n in sk.atts.get(sl, {}) and len(sk.atts[sl]) > 1:
            P.att[sl] = n


# ---------------------------------------------------------------- dựng
def dung():
    sk = Sk(TEN)
    sk.xuong("root")
    sk.xuong("move", "root")
    for i, b in enumerate(I["bones"]):
        if b["name"] == "root":
            continue
        cha = NB[b["parent"]]
        z = L0[i]
        k_ = TI_LE.get(b["name"], 1.0)
        sk.xuong(b["name"], "move" if cha == "root" else cha, z[0], z[1], goc=z[2], dai=b["len"], sx=z[3] * k_, sy=z[4] * k_)
    Wi = sk.the_gioi()
    # thế giới KHÔNG phóng đầu (= toạ độ concept): mí mắt, mieng đặt theo concept ở hệ này rồi đi theo xương đã phóng
    sk_c = Sk("_c")
    sk_c.xuong("root")
    sk_c.xuong("move", "root")
    for i, b in enumerate(I["bones"]):
        if b["name"] != "root":
            z = L0[i]
            sk_c.xuong(b["name"], "move" if NB[b["parent"]] == "root" else NB[b["parent"]], z[0], z[1], goc=z[2], dai=b["len"], sx=z[3], sy=z[4])
    Wc = sk_c.the_gioi()
    G._C.pop("att", None)
    _, imgs_ho, _ = G.nap("att_goc.json")
    IM = {}

    def anh_cua(r):
        if r not in IM:
            p = os.path.join(MANH, r + ".png")
            if not os.path.exists(p):
                raise SystemExit(f"thiếu mảnh {p}")
            g = Image.open(p).convert("RGBA")
            if PX != 1.0 and min(g.size) * PX >= 4:
                g = g.convert("RGBa").resize((max(2, round(g.width * PX)), max(2, round(g.height * PX))), Image.LANCZOS).convert("RGBA")
            IM[r] = anh.loang_mau(g)
            sk.anh(r, IM[r])
        return IM[r]

    # mí mắt: dời + phóng (thế giới khung 0 idle) tới tròng mắt concept
    mat_w, s_c = concept_ve_the_gioi(*MAT_PX)

    def doi_mi(a, V0):
        """V0: đỉnh mí ở thế giới KHÔNG phóng (Wc). Trả đỉnh mới cùng hệ."""
        if a["slot"] != "P_yanpi":
            return V0
        c = V0.mean(0)
        k = (MAT_RONG / s_c) / max(1e-6, float(V0[:, 0].max() - V0[:, 0].min()))
        # tâm mí của họ nằm hơi trên tâm mắt (mí sụp từ trên): đặt tâm mí lên trên tâm tròng ~15 % bề cao tròng
        dich = mat_w + np.array([0.0, 0.15 * 51.0 / s_c])
        return dich + (V0 - c) * k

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
        V0 = np.array(V0)
        if a["slot"] == "P_yanpi":                         # mảnh một xương: đặt theo concept ở hệ Wc, điểm riêng đi theo xương
            Vc = np.array([(Wc[r_[0][0]] @ np.array([r_[0][1], r_[0][2], 1.0]))[:2] for r_ in rows])
            V1 = doi_mi(a, Vc)
            for i_, (row, v) in enumerate(zip(rows, V1)):
                assert len(row) == 1
                bn2 = row[0][0]
                lp = np.linalg.solve(Wc[bn2], np.array([v[0], v[1], 1.0]))
                row[0] = (bn2, float(lp[0]), float(lp[1]), 1.0)
                V0[i_] = (Wi[bn2] @ np.array([lp[0], lp[1], 1.0]))[:2]
        return rows, V0

    def gan(slot_ten, a):
        r = a["region"]
        im = anh_cua(r)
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

    by_slot = {}
    for a in AG["atts"]:
        if a.get("region") in imgs_ho:
            by_slot.setdefault(a["slot"], []).append(a)
    hinh0 = CD["idle_01"][2][0]
    for k in S["idle_01"]["frames"][0]["o"]:
        sl = SL[k]
        if sl in BO_SLOT or sl not in by_slot:
            continue
        ats = by_slot[sl]
        mac = next((a for a in ats if a["cur"]), ats[0])
        sk.slot(sl, "move", mac["att"], an=hinh0[k][0] is None)
        for a in ats:
            gan(sl, a)
        sk._slot(sl)["bone"] = sk.atts[sl][mac["att"]]["verts"][0][0][0]
    # điểm VFX ở hàm
    mw, _ = concept_ve_the_gioi(*MIENG_PX)
    lm = np.linalg.solve(Wc["bone7"], np.array([mw[0], mw[1], 1.0]))[:2]
    sk.xuong("mieng", "bone7", float(lm[0]), float(lm[1]))
    for e, m in (("trung", "khung đòn trúng"), ("lao", "attack: bắt đầu lao tới"), ("huc", "attack: đầu hất húc (va chạm)"),
                 ("gam", "cast / appear: ngóc đầu há miệng gầm (sóng âm, đá vụn ở mieng)"),
                 ("gong", "skill: chồm đứng, gồng (đất rung, đá vụn bay lên quanh chân)"),
                 ("dam_dat", "skill: nện hai chân trước xuống đất (động đất, nứt đất, sóng đá tới đối thủ)"),
                 ("cham_dat", "appear: đáp xuống đất (bụi, nứt)"), ("nga", "die: đổ sụp xuống đất")):
        sk.su_kien(e, m)
    hien0 = {s["name"] for s in sk.slots if s.get("alpha", 1) > 0 and not s.get("an")}
    cao = float(max(sp["V"][:, 1].max() for sn, sl in sk.atts.items() if sn in hien0 for sp in sl.values() if "V" in sp))
    tk = sk.tom_tat()
    print(f"{tk['xuong']} xương, {tk['slot']} slot, {tk['dinh']} đỉnh; chiều cao {cao:.0f}; mắt {mat_w.round(1)}, miệng {mw.round(1)}")
    return sk, dict(cao=cao)


# ---------------------------------------------------------------- clip
def lam_clip(sk, info):
    out = []
    cao = info["cao"]
    D_ID = 2.0

    def idle(t, P):
        u = t % D_ID if t < D_ID - 1e-6 else 0.0
        d_ = mau("idle_01", u)
        if u > D_ID - 0.25:
            d_ = pha_gan(d_, mau("idle_01", 0.0), em((u - (D_ID - 0.25)) / 0.25))
        dat(P, d_)
        hien_theo_ho(sk, P, "idle_01", u if u < D_ID - 0.05 else 0.0)
    out.append(Clip("idle", D_ID, idle, loop=True))

    def walk(t, P):
        u = t if t < CD["run_01"][0] - 1e-6 else 0.0
        dat(P, mau("run_01", u))
        hien_theo_ho(sk, P, "run_01", u)
    out.append(Clip("walk", CD["run_01"][0], walk, loop=True))

    def hit(t, P):
        dat(P, mau("hit_01", t))
        hien_theo_ho(sk, P, "hit_01", t)
    out.append(Clip("hit", CD["hit_01"][0], hit))

    D_DIE = CD["die_01"][0] + 0.55

    def die(t, P):
        dat(P, mau("die_01", t))
        hien_theo_ho(sk, P, "die_01", t)
        fa = 1.0 - em((t - (D_DIE - 0.32)) / 0.32)
        if fa < 1.0:
            for sl in sk.slots:
                P.alpha[sl["name"]] = fa * P.alpha.get(sl["name"], sl["alpha"])
    out.append(Clip("die", D_DIE, die, ev=[(0.78, "nga", "")]))

    # ---- ĐÁNH THƯỜNG: HÚC LAO. skill_01 của họ: cúi đầu thu mình 0 → 0,40, hất húc 0,40 → 0,53, về 0,53 → 1,13. Của mình: thu mình, GIỮ dáng
    # thu khi lao tới (move), tới nơi hất đầu húc (trúng), dội lùi nhẹ, lùi về chỗ
    U_ATK = [(0.0, 0.0), (0.30, 0.33), (0.50, 0.40), (0.57, 0.53), (1.25, 1.133)]
    D_ATK, T_LAO, T_TRUNG = 1.25, 0.28, 0.55
    DX = 0.38 * cao

    def attack(t, P):
        u = tq(t, U_ATK)
        d_ = mau("skill_01", u)
        if t < T_LAO:
            mx = -0.04 * DX * em(t / T_LAO)                                   # lùi nhẹ lấy đà
        elif t < 0.52:
            q = (t - T_LAO) / (0.52 - T_LAO)
            mx = -0.04 * DX + 1.04 * DX * q * q                               # lao nhanh dần
        elif t < 0.72:
            mx = DX
        else:
            mx = DX * (1 - em((t - 0.72) / (D_ATK - 0.72)))
        cong(d_, "move", x=mx)
        g = giat(t, T_TRUNG, 0.03, 0.2)
        cong(d_, "bone", x=-0.035 * cao * g, y=-0.012 * cao * g)               # dội lại sau cú húc
        dat(P, d_)
        hien_theo_ho(sk, P, "skill_01", u)
    out.append(Clip("attack", D_ATK, attack, ev=[(T_LAO, "lao", ""), (T_TRUNG, "huc", ""), (T_TRUNG, "trung", "")], trung=T_TRUNG))

    # ---- CHIÊU MANA: GẦM. skill_04 của họ: thu mình 0 → 0,53, ngóc đầu bật lên 0,53 → 0,60, giữ gầm 0,60 → 1,27, hạ đầu 1,27 → 1,67.
    # Của mình: như họ, giữ gầm lâu hơn chút + đầu run, thân rung nhẹ; gai đá trồi ở đối thủ (VFX) lúc `trung`
    U_CAST = [(0.0, 0.0), (0.50, 0.53), (0.56, 0.60), (1.40, 1.27), (1.85, 1.667)]
    D_CAST, T_GAM, T_TRUNG_C = 1.85, 0.56, 0.82

    def cast(t, P):
        u = tq(t, U_CAST)
        d_ = mau("skill_04", u)
        if T_GAM < t < 1.40:
            run = em((t - T_GAM) / 0.12) * (1 - em((t - 1.25) / 0.15))
            cong(d_, "bone7", rot=1.6 * run * math.sin(2 * math.pi * 17 * t))
            cong(d_, "bone", x=0.004 * cao * run * math.sin(2 * math.pi * 23 * t + 0.7), y=0.003 * cao * run * math.sin(2 * math.pi * 29 * t))
        g = giat(t, T_GAM, 0.04, 0.25)
        cong(d_, "bone", y=-0.012 * cao * g)
        dat(P, d_)
        hien_theo_ho(sk, P, "skill_04", u)
    out.append(Clip("cast", D_CAST, cast, ev=[(T_GAM, "gam", ""), (T_TRUNG_C, "trung", "")], trung=T_TRUNG_C))

    # ---- CHIÊU CUỐI: ĐỘNG ĐẤT. skill_03 của họ: thu mình 0 → 0,13, chồm đứng 0,13 → 0,67, nện 0,67 → 0,73, dội 0,73 → 1,33. Của mình: chồm
    # chậm hơn, GIỮ trên cao 0,4 s run gồng tăng dần (đất rung, đá bay lên là VFX), NỆN mạnh, dội nảy + rung tắt dần
    T_DUNG, T_GIU, T_NEN, D_SK = 0.78, 1.18, 1.24, 2.0

    def skill(t, P):
        if t < 0.16:
            u = t / 0.16 * 0.13
        elif t < T_DUNG:
            u = 0.13 + (0.67 - 0.13) * em((t - 0.16) / (T_DUNG - 0.16)) ** 0.85
        elif t < T_GIU:
            u = 0.67
        elif t < T_NEN:
            u = 0.67 + 0.06 * ((t - T_GIU) / (T_NEN - T_GIU)) ** 2             # nện: nhanh dần
        else:
            u = 0.73 + (1.333 - 0.73) * em((t - T_NEN) / (D_SK - T_NEN))
        d_ = mau("skill_03", u)
        if T_DUNG - 0.1 < t < T_GIU:
            ga = em((t - (T_DUNG - 0.1)) / (T_GIU - T_DUNG + 0.1))
            cong(d_, "bone2", rot=-2.5 * ga)                                   # chồm cao thêm chút khi gồng
            cong(d_, "bone", x=0.005 * cao * ga * math.sin(2 * math.pi * 21 * t), y=0.004 * cao * ga * math.sin(2 * math.pi * 27 * t + 1.1))
            cong(d_, "bone7", rot=2.0 * ga * math.sin(2 * math.pi * 13 * t))
        if t >= T_NEN:
            g = giat(t, T_NEN, 0.04, 0.4)
            cong(d_, "bone", y=-0.03 * cao * g)
            cong(d_, "move", y=tat_dan(t, T_NEN + 0.04, 0.012 * cao, 11.0, 0.16))
        dat(P, d_)
        hien_theo_ho(sk, P, "skill_03", u)
    out.append(Clip("skill", D_SK, skill, ev=[(T_DUNG, "gong", ""), (T_NEN, "dam_dat", ""), (T_NEN, "trung", "")], trung=T_NEN))

    # ---- APPEAR: rơi từ 0,8 chiều cao xuống, đáp (cham_dat) → nhún sâu theo dáng thu mình của skill_04, ngóc đầu gầm ngắn, hạ về idle
    T_CHAM, D_AP = 0.30, 1.50

    def appear(t, P):
        if t < T_CHAM:
            d_ = mau("idle_01", 0.0)
            q = t / T_CHAM
            cong(d_, "move", y=0.8 * cao * (1 - q * q))
            u = None
        else:
            u = tq(t, [(T_CHAM, 0.20), (0.52, 0.53), (0.58, 0.60), (1.05, 1.0), (1.10, 1.27), (D_AP, 1.667)])
            d_ = mau("skill_04", u)
            cong(d_, "move", x=tat_dan(t, T_CHAM, 0.015 * cao, 14.0, 0.08))
            cong(d_, "bone", y=-0.025 * cao * giat(t, T_CHAM, 0.03, 0.2))
        dat(P, d_)
        hien_theo_ho(sk, P, "idle_01" if u is None else "skill_04", 0.0 if u is None else u)
        a_ = min(1.0, t / 0.08)
        if a_ < 1.0:
            for sl in sk.slots:
                P.alpha[sl["name"]] = a_ * P.alpha.get(sl["name"], sl["alpha"])
    out.append(Clip("appear", D_AP, appear, ev=[(T_CHAM, "cham_dat", ""), (0.58, "gam", "")]))

    # ---- WIN / LOSE (2026-12-04, hộp kết quả trận + sân: WinLoseMotion.cs). Ghép từ mẫu của họ (chân IK, gai lưng trên path đã nướng
    # sẵn trong mẫu: xoay thân bằng tay sẽ làm gai rời thân), thêm nén giãn / rung / nhịp đầu bằng `move`, `bone`, `bone7`.
    I0 = mau("idle_01", 0.0)

    def kep(t, bang):
        return tq(min(max(t, bang[0][0]), bang[-1][0]), bang)

    # WIN 2,6 s: thu mình → CHỒM lên hai chân sau (nhanh, không giữ như chiêu cuối) → NỆN hai chân trước 0,69 (cham_dat) → dội, thu mình
    # → NGÓC ĐẦU GẦM 1,13 (gam), giữ gầm ưỡn ngực, đầu + thân rung → hạ đầu → về idle 0 (khung đầu = khung cuối = idle 0)
    D_WIN, W_NEN, W_GAM = 2.6, 0.69, 1.13
    U3_W = [(0.0, 0.0), (0.18, 0.13), (0.55, 0.60), (0.63, 0.67), (W_NEN, 0.73), (1.10, 1.05)]
    U4_W = [(0.85, 0.30), (1.06, 0.53), (1.15, 0.60), (1.95, 1.27), (2.38, 1.667)]

    def win(t, P):
        u3, u4 = kep(t, U3_W), kep(t, U4_W)
        w_ab = em((t - 0.85) / 0.25)
        d_ = pha_gan(I0, mau("skill_03", u3), em(t / 0.15))
        d_ = pha_gan(d_, mau("skill_04", u4), w_ab)
        d_ = pha_gan(d_, I0, em((t - 2.30) / 0.30))
        g = giat(t, W_NEN, 0.03, 0.22)
        cong(d_, "bone", y=-0.025 * cao * g)                                  # dội xuống sau cú nện
        cong(d_, "move", x=tat_dan(t, W_NEN + 0.01, 0.012 * cao, 12.0, 0.12))
        run = em((t - W_GAM) / 0.10) * (1 - em((t - 1.80) / 0.15))
        if run > 1e-3:
            cong(d_, "bone7", rot=1.8 * run * math.sin(2 * math.pi * 17 * t))
            cong(d_, "bone", x=0.004 * cao * run * math.sin(2 * math.pi * 23 * t + 0.7), y=0.003 * cao * run * math.sin(2 * math.pi * 29 * t))
        dat(P, d_)
        P.scale("move", 1 + 0.045 * g - 0.01 * run, 1 - 0.06 * g + 0.03 * run)   # nện: bè ra; gầm: ưỡn cao lên
        if t < 0.85 + 0.125:
            hien_theo_ho(sk, P, "skill_03" if t > 0.075 else "idle_01", u3 if t > 0.075 else 0.0)
        elif t < 2.45:
            hien_theo_ho(sk, P, "skill_04", u4)
        else:
            hien_theo_ho(sk, P, "idle_01", 0.0)
    out.append(Clip("win", D_WIN, win, loop=True, ev=[(W_NEN, "cham_dat", "nen"), (W_GAM, "gam", "")]))

    # LOSE 2,8 s: cả vòng ở dáng XÌU = stun_01 của họ ở chỗ đầu gục thấp nhất (giây 1,72), mắt mở lừ đừ nhìn đất. Thở dài: hít lên (đầu
    # nhích lên theo stun 1,8 → 0,6, ngực phồng) → xẹp sâu (đầu gục lại, thân bè xuống, nhắm mắt) → lún về dáng xìu, lắc đầu ngán ngẩm
    D_LOSE = 2.8
    D_ST = CD["stun_01"][0]
    TAU_L = [(0.0, 1.72), (0.30, 1.80), (1.10, D_ST + 0.60), (1.25, D_ST + 0.70), (1.95, D_ST + 1.66), (D_LOSE, D_ST + 1.72)]
    K_THO = [(0.0, 0.0), (0.30, 0.0), (1.05, 1.0), (1.25, 1.0), (1.80, -0.7), (2.35, 0.0), (D_LOSE, 0.0)]

    def lose(t, P):
        tau = kep(t, TAU_L)
        d_ = mau("stun_01", tau, lap=True)
        b = hoat.cv(t, K_THO)
        lac = em((t - 2.0) / 0.12) * (1 - em((t - 2.55) / 0.15)) * math.sin(2 * math.pi * (t - 2.0) / 0.32)
        cong(d_, "bone7", rot=-3.0 + 2.0 * b + 3.5 * lac)
        cong(d_, "bone", y=(-0.012 + 0.012 * b) * cao)
        for i, bn in enumerate(("bone32", "bone32b", "bone32c", "bone32d")):     # đuôi rũ, lắc trễ theo nhịp thở
            cong(d_, bn, rot=(3.0 + 1.5 * i) * (1 - 0.6 * b) + 1.2 * math.sin(2 * math.pi * t / D_LOSE - 0.6 * i))
        dat(P, d_)
        P.scale("move", 1.02 - 0.02 * b, 0.97 + 0.04 * b)
        hien_theo_ho(sk, P, "stun_01", tau % D_ST)
        nham = 1.30 <= t < 2.02                                                  # nhắm mắt lúc thở ra, ngoài ra mở lừ đừ
        P.alpha["P_yanpi"] = 1.0 if nham else 0.0
    out.append(Clip("lose", D_LOSE, lose, loop=True, ev=[(1.25, "tho_dai", "")]))
    return out


# ---------------------------------------------------------------- nướng + chạy
def nuong(sk, clip):
    n = int(round(clip.dur * FPS)) + 1
    frames = []
    for i in range(n):
        P = Pose()
        clip.fn(min(clip.dur, i / FPS), P)
        frames.append(P)
    for i in range(1, n):
        for b, g in frames[i].t.items():
            a0 = frames[i - 1].t.get(b, [0, 0, 0, 1, 1])[2]
            g[2] -= 360.0 * round((g[2] - a0) / 360.0)
    return frames


def main(a):
    sk, info = dung()
    clips = lam_clip(sk, info)
    if a and a[0] == "kiem":
        for c in clips:
            fr = nuong(sk, c)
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
        fr = nuong(sk, c)
        ts = [float(x) for x in a[2].split(",")]
        ve = soi.Ve(sk)
        Ps = [fr[min(len(fr) - 1, int(round(t * 30)))] for t in ts]
        Bx = soi._union([ve.bao(P) for P in Ps], 0.04)
        sc = float(a[3]) if len(a) > 3 else 1.0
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
    frames = {c.ten: nuong(sk, c) for c in clips}
    xuat.xuat_het(sk, clips, RA, TEN, "Sọ Thạch dạng 2 (so_thach_2): tướng khởi đầu đảo Thổ", frames=frames, dang=2, so_dang=2,
                  dung_yen=("cast", "skill"), lao=(), far=(), cao=info["cao"], ma_goc=None,
                  tol={"rotate": 0.08, "translate": 0.2, "scale": 0.002}, khop_idle=0.2,
                  impact={"attack": (0.08, 0.45, 0.12), "cast": (0.08, 0.5, 0.1), "skill": (0.16, 1.15, 0.22)})


if __name__ == "__main__":
    main(sys.argv[1:])

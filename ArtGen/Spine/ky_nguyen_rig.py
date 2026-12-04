# -*- coding: utf-8 -*-
"""Kỵ sĩ cổ đại bị nguyền (ky_nguyen, tướng 8 đảo Kim): RESKIN trên rig con gốc monster_3642 (hiệp sĩ giáp rỗng lơ lửng, kiếm).

- Xương: đủ mọi xương của họ + `move`, `mieng` (mũi kiếm: chỗ gọi hồn), `luoi_hon` (gốc lưỡi kiếm hồn ở chỗ gãy, trục x dọc lưỡi).
  Dáng gốc = khung 0 idle_01 (biến đổi riêng `l` lấy mẫu bằng runtime Spine thật).
- Hình: mỗi hình của họ một hình của mình, NGUYÊN lưới của họ. Mảnh cứng (manh/moi.json: mũ, kiếm, giáo / mũi tên thay gai, mảnh khiên thay
  đá, mắt) là ô 4 đỉnh bám một xương. Mắt `P_mat` là slot riêng ngay trên mũ (appear: mắt bật sáng; die: mắt tắt).
- Thứ tự vẽ của họ đổi gần như mọi khung: slot "di động" nhân bản theo CHỖ CHÈN (skill pokiclash-spine-rig mục 28, như quy_dao_rig).
- Clip: idle / walk / hit = của họ; die = die_01 (mắt tắt, giáp đổ sụp) + mờ; appear = die_01 CHẠY NGƯỢC (đống giáp dưới đất → mắt bật sáng →
  lơ lửng ráp lại); attack = skill_01 (vung kiếm qua đầu, bổ) + lao tới; cast = skill_03_2 (giơ kiếm thẳng lên trời, giữ: gọi hồn đồng đội);
  skill = đầu skill_03_1 (dựng kiếm trước mặt, tay kia vuốt lên, giữ lâu: kiếm hút hồn) → lưỡi hồn mọc dài từ chỗ gãy → giơ kiếm qua đầu
  (skill_03_2) → BỔ (khoảnh khắc bổ của skill_01), khựng, rung → thu.
  win = giơ kiếm lên trời, xoay kiếm cắm xuống đất, tì chuôi giơ nắm đấm, rút về idle; lose = chống kiếm (cầm ngược) cúi mũ, thở dài
  (lam_thang_thua; công cụ dựng / ghép / soi: ky_nguyen_thang_thua.py).

    ky_nguyen_rig.py                         dựng, xuất inbox/ky_nguyen_1/rig/
    ky_nguyen_rig.py soi <clip> <giây,..> [tỉ lệ]   khung lớn nền xám → rig/soi_<clip>.png
    ky_nguyen_rig.py kiem                    bước xoay lớn nhất giữa hai khung của từng clip
    KN_GOC=1 ky_nguyen_rig.py ...            dựng bằng DA GỐC ra rig_goc/: chỉ để soi clip trong máy, không đưa vào game
    KN_DANG=non ky_nguyen_rig.py ...         DẠNG 1 (kỵ sĩ non): cùng xương / lưới / clip, đổi tỉ lệ xương (TI_LE), mảnh inbox/ky_nguyen_non/manh
                                             (chưa có thì mượn da dạng 2) → inbox/ky_nguyen_non/rig/ (ky_nguyen_non.atomik)
    ky_nguyen_rig.py bo_cuc <png> [tỉ lệ]    khung 0 idle nền trắng (ảnh mẫu tỉ lệ cho concept dạng khác)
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
from quai.khung import Sk, Pose  # noqa: E402
from quai.hoat import Clip  # noqa: E402
from quai.luoi import Luoi  # noqa: E402
import ky_nguyen as G  # noqa: E402

GOC = os.environ.get("KN_GOC") == "1"
# DẠNG 1 (KN_DANG=non; người dùng 2026-11-16 "làm dạng 1 của tướng này"): đổi tỉ lệ ở xương gốc từng bộ phận (xương con thừa hưởng): đầu to,
# tay ngắn, bàn tay to lại chút, giáp vai / kiếm / áo choàng nhỏ, ngọn lửa trên mũ nhỏ (lửa là con của xương đầu: thu lại sau khi đầu phóng)
NON = os.environ.get("KN_DANG") == "non" and not GOC
BASE = os.path.join(os.path.dirname(G.BASE), "ky_nguyen_non") if NON else G.BASE
TEN = "ky_nguyen_non" if NON else "ky_nguyen"
RA = os.environ.get("KN_RA") or os.path.join(BASE, "rig_goc" if GOC else "rig")
MANH = os.environ.get("KN_MANH") or os.path.join(BASE, "manh_goc" if GOC else "manh")
if NON and not os.path.isdir(MANH):
    MANH = os.path.join(G.BASE, "manh")                  # chưa có da dạng 1: dựng bố cục bằng da dạng 2
DA_NON = NON and os.path.normpath(MANH) == os.path.normpath(os.path.join(BASE, "manh"))


def _f(k, v):
    return float(os.environ.get(k) or v)


TI_LE = {} if not NON else {
    "bone5": _f("KN_DAU", 1.4),                                             # đầu (mũ, mắt, lửa trên mũ)
    **{b: _f("KN_LUA", 0.58) for b in ("bone26", "bone27", "bone28", "bone29", "bone30")},   # gốc năm chuỗi lửa trên mũ (thử 0,46 khi
    # ba chuỗi còn chĩa ra sau; từ khi dời cả năm lên mép mũ, chĩa lên (LUA_NON) thì 0,46 nấp gần hết sau mũ → về 0,58)
    "bone7": _f("KN_TAY", 0.85), "bone43": _f("KN_TAY", 0.85),              # cánh tay trên hai bên (cả cẳng, bàn, kiếm, giáp vai theo)
    "bone9": _f("KN_BAN", 1.1), "bone45": _f("KN_BAN", 1.1),                # bàn tay
    "bone31": _f("KN_VAI", 0.8),                                             # giáp vai (con của cánh tay trên)
    "bone23": _f("KN_KIEM", 0.8),                                            # kiếm (con của bàn tay)
    "bone40": _f("KN_AO", 0.85), "bone67": _f("KN_AO", 0.85),               # vạt trước, áo choàng sau
}
# dạng 1: ba chuỗi lửa 27, 29, 30 của họ mọc ở MẶT SAU mũ, chĩa ra sau (chùm lông vũ vuốt ra sau) → trên mũ thùng của concept C thành mấy lọn
# thò ra bên trái (người dùng 2026-11-17: "phần lửa trên đầu hơi lệch"). Dời gốc lên mép trên mũ (xen giữa 28, 26 đang đúng chỗ), chĩa lên.
# (x, y, góc) thế giới khung 0 idle của rig non, đo trên soi_lua: mép trên mũ từ (10, 1070) tới (300, 1090); gốc ngay trên mép (thấp hơn ~6 thì
# lửa nấp gần hết sau mũ)
LUA_NON = {"bone30": (45.0, 1074.0, 106.0), "bone29": (100.0, 1078.0, 95.0), "bone27": (262.0, 1090.0, 55.0)}
RES = 2
SCAN = G.scan()
I = json.load(open(os.path.join(SCAN, "info.json"), encoding="utf-8"))
AG = json.load(open(os.path.join(SCAN, "att_goc.json"), encoding="utf-8"))
S = json.load(open(os.path.join(SCAN, "sample.json"), encoding="utf-8"))
_S120 = os.path.join(SCAN, "sample_120.json")                 # skill_01 lấy mẫu 120 khung/giây: nhát bổ của họ chỉ chĩa tới trước ở 0,36 s
if os.path.exists(_S120):
    S.update(json.load(open(_S120, encoding="utf-8")))
NB = [b["name"] for b in I["bones"]]
SL = [s["name"] for s in I["slots"]]
FPS = 30.0
WG = {b["name"]: np.array([[b["a"], b["b"], b["x"]], [b["c"], b["d"], b["y"]], [0, 0, 1.0]]) for b in AG["bones"]}
L0 = S["idle_01"]["frames"][0]["l"]
ZERO5 = np.array([0, 0, 0, 1, 1.0])
USE = ["idle_01", "run_01", "skill_01", "skill_03_1", "skill_03_2", "skill_03_3", "die_01", "hit_01"]
BO_SLOT = {"shadow", "wangge", "effect_yanwu", "P_yanwu", "P_yanwu2", "P_yanwu3"}     # khói đen của họ: VFX của mình làm khói hồn
# dạng 1 da riêng (concept C, 2026-11-17): chỉ giữ MỘT mũi tên ở cẳng tay gần (ảnh kt_ci04 đặt vào slot P_ci03: vẽ TRƯỚC cẳng tay, đầu cắm
# vào lỗ vòng xanh); ẩn giáo, mũi giáo xuyên ngực, mũi tên, dằm khác
AN_NON = {f"P_ci{i:02d}" for i in range(13) if i != 3}
if DA_NON:
    BO_SLOT |= AN_NON
CANH_TAY = ("bone2", "bone3", "bone6", "bone7", "bone8", "bone9", "bone23")         # chuỗi thân → tay gần → kiếm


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
        out[clip] = (float(v["dur"]), res, hinh, cho, (len(fr) - 1) / max(1e-6, float(v["dur"])))
    return out


CD = _cd()
BAN = {m: sorted({c[m] for clip in USE for c, h in zip(CD[clip][3], CD[clip][2]) if h[m][0] is not None} | {NEO0[m]}) for m in DONG}


def mau(clip, t, lap=False, chi=None, tru=()):
    dur, R, fps = CD[clip][0], CD[clip][1], CD[clip][4]
    x = ((t % dur) if lap else min(max(t, 0.0), dur)) * fps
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
    dur, fps = CD[clip][0], CD[clip][4]
    x = ((t % dur) if lap else min(max(t, 0.0), dur)) * fps
    return min(len(CD[clip][2]) - 1, int(round(x)))


def pha_gan(a, b, w):
    """trộn hai dáng, góc của b quy về cùng vòng với a."""
    out = {}
    for k in set(a) | set(b):
        x, y = a.get(k, ZERO5), np.array(b.get(k, ZERO5), float)
        y[0] += 360.0 * round((x[0] - y[0]) / 360.0)
        out[k] = x * (1 - w) + y * w
    return out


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


def hien_theo_ho(sk, P, clip, t, lap=False, mat=1.0, hon=0.0, cat=False):
    """độ đậm + hình của mọi slot theo khung của họ; slot di động bật đúng bản theo chỗ chèn; mắt theo mũ × mat; phần vá hồn theo kiếm × hon."""
    i = khung_ho(clip, t, lap)
    hinh, cho = CD[clip][2][i], CD[clip][3][i]
    for k, sl in enumerate(SL):
        if sl in BO_SLOT or sl not in sk.si:
            continue
        n, a = hinh[k]
        ten = [ten_ban(k, kk) for kk in BAN[k]] if k in NEO0 else [sl]
        for nm in ten:
            bat = n is not None and (k not in NEO0 or nm == ten_ban(k, cho[k]))
            P.alpha[nm] = a if bat else 0.0
            if bat and n in sk.atts.get(nm, {}) and len(sk.atts[nm]) > 1:
                P.att[nm] = n
            goc_ = nm.split("@")[0]
            duoi_ = nm[len(goc_):]
            if goc_ == "P_tou" and "P_mat" + duoi_ in sk.si:
                P.alpha["P_mat" + duoi_] = (a if bat else 0.0) * mat
            if goc_ == "P_jian" and "P_jian_hon" + duoi_ in sk.si:
                v_ = (a if bat else 0.0) * float(hon)
                P.alpha["P_jian_hon" + duoi_] = v_
                # mặt nạ cắt bật suốt đoạn chiêu cuối có phần vá (cat), TRƯỚC khi phần vá hiện: khoá đổi hình của mặt nạ có thể trễ một khung
                P.att["P_jian_cat" + duoi_] = "cat" if (cat and bat) else None


# ---------------------------------------------------------------- dựng
def manh_goc():
    G._C.pop("att", None)
    _, imgs, _ = G.nap("att_goc.json")
    os.makedirs(MANH, exist_ok=True)
    tot = {}                                              # vùng dùng chung hai slot (P_jianjia / P_jianjia2): cắt theo lưới lớn nhất
    for a in AG["atts"]:
        if a.get("region") not in imgs:
            continue
        uv, tr = G.luoi(a)
        dt = sum(abs(float((uv[t_[1]][0] - uv[t_[0]][0]) * (uv[t_[2]][1] - uv[t_[0]][1]) - (uv[t_[1]][1] - uv[t_[0]][1]) * (uv[t_[2]][0] - uv[t_[0]][0]))) for t_ in np.asarray(tr).reshape(-1, 3))
        if dt > tot.get(a["region"], (0, None))[0]:
            tot[a["region"]] = (dt, a)
    for r, (_, a) in tot.items():
        p = os.path.join(MANH, r + ".png")
        if not os.path.exists(p):
            im = G.part_goc(a)
            im.resize((im.width * RES, im.height * RES), Image.LANCZOS).save(p)


def dung():
    if GOC:
        manh_goc()
    sk = Sk(TEN)
    sk.xuong("root")
    sk.xuong("move", "root")
    for i, b in enumerate(I["bones"]):
        if b["name"] == "root":
            continue
        cha = NB[b["parent"]]
        z = L0[i]
        k_ = TI_LE.get(b["name"], 1.0)
        if NON and b["name"] in LUA_NON:              # gốc chuỗi lửa dời lên mép trên mũ thùng (toạ độ + góc thế giới khung 0 idle)
            xw, yw, gw = LUA_NON[b["name"]]
            sk.xuong(b["name"], cha, xw, yw, goc=gw, dai=b["len"], sx=z[3] * k_, sy=z[4] * k_, the_gioi=True)
            continue
        sk.xuong(b["name"], "move" if cha == "root" else cha, z[0], z[1], goc=z[2], dai=b["len"], sx=z[3] * k_, sy=z[4] * k_)
    Wi = sk.the_gioi()
    # thế giới dáng gốc KHÔNG đổi tỉ lệ (= dạng 2): mảnh cứng có toạ độ thế giới dạng 2 (da dạng 2, hoặc mảnh dạng 1 ghi "he": "lon") gắn
    # theo hệ này thì co / phóng cùng xương; mảnh vẽ ở dáng dạng 1 thì gắn theo Wi
    if TI_LE:
        sk_c = Sk("_c")
        sk_c.xuong("root")
        sk_c.xuong("move", "root")
        for i, b in enumerate(I["bones"]):
            if b["name"] != "root":
                z = L0[i]
                sk_c.xuong(b["name"], "move" if NB[b["parent"]] == "root" else NB[b["parent"]], z[0], z[1], goc=z[2], dai=b["len"], sx=z[3], sy=z[4])
        Wc = sk_c.the_gioi()
    else:
        Wc = Wi
    HE = {}

    def W_he(bone, ten_anh=None):
        return Wi[bone] if (DA_NON and HE.get(ten_anh) != "lon") else Wc[bone]
    G._C.pop("att", None)
    _, imgs_ho, _ = G.nap("att_goc.json")
    hinh0 = CD["idle_01"][2][0]
    IM = {}

    def anh_cua(r, goc_a=None):
        if r not in IM:
            p = os.path.join(MANH, r + ".png")
            if os.path.exists(p):
                g = Image.open(p).convert("RGBA")
            elif r in ("P_yanse", "P_yanse01"):                    # ô màu sau khe mắt mũ của họ: tô tối
                g = Image.new("RGBA", (8, 8), (31, 35, 33, 255))
            elif goc_a is not None and os.environ.get("KN_THIEU") == "1":   # chưa có mảnh: tạm da gốc (chỉ để thử)
                im_ = G.part_goc(goc_a)
                g = im_.resize((im_.width * RES, im_.height * RES), Image.LANCZOS)
            else:
                raise SystemExit(f"thiếu mảnh {p}")
            k_ = float(os.environ.get("KN_PX") or 0.6)          # ảnh mảnh 1 px / đơn vị → KN_PX px / đơn vị (atlas nhỏ, .atomik dưới trần)
            if k_ != 1.0 and min(g.size) * k_ >= 4:
                g = g.convert("RGBa").resize((max(2, round(g.width * k_)), max(2, round(g.height * k_))), Image.LANCZOS).convert("RGBA")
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
        r = a["region"]
        im = anh_cua(r, a)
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

    def gan_cung(slot_ten, ten_anh, bone, Vw, ten_att=None):
        """mảnh cứng: ô 4 đỉnh (thế giới khung 0 idle) bám trọn một xương."""
        im = anh_cua(ten_anh)
        ten_att = ten_att or ten_anh
        uv = np.array([[0, 0], [1, 0], [1, 1], [0, 1]], float)
        Wb = W_he(bone, ten_anh)
        rows = [[(bone, *map(float, np.linalg.solve(Wb, np.array([v[0], v[1], 1.0]))[:2]), 1.0)] for v in Vw]
        V0 = np.array([(Wi[bone] @ np.array([r_[0][1], r_[0][2], 1.0]))[:2] for r_ in rows])
        tris = np.array([[0, 1, 2], [0, 2, 3]])
        sk.atts[slot_ten][ten_att] = {"type": "mesh", "path": ten_anh, "uv": uv, "tris": tris, "hull": 4, "V": V0, "verts": rows,
                                      "width": im.width, "height": im.height}
        sk.luoi[(slot_ten, ten_att)] = Luoi(uv * np.array([im.width, im.height], float), tris, 4, 4, im.width, im.height, ten=slot_ten)

    # ---- mảnh cứng (moi.json): slot của họ → [(tên ảnh, xương, 4 góc thế giới khung 0 idle)], bản đầu là hình mặc định
    MOI = {}
    pm = os.path.join(MANH, "moi.json")
    if not GOC and os.path.exists(pm):
        for ten, d in json.load(open(pm)).items():
            MOI.setdefault(d["slot"], []).append((ten, d["xuong"], np.array(d["the_gioi"], float)))
            HE[ten] = d.get("he")

    by_slot = {}
    for a in AG["atts"]:
        if a.get("region") in imgs_ho:
            by_slot.setdefault(a["slot"], []).append(a)

    # ---- phần vá hồn: MỘT ảnh bám cứng bone23 (cùng khung với ảnh kiếm gãy: khít từng răng vết gãy) + mặt nạ cắt bám xương hon_dau (con
    # hon_goc ở chỗ gãy, trục x dọc lưỡi về mũi): chỉ lộ phần vá nằm SAU mép hon_dau; clip dời hon_dau theo bàn tay → phần vá hiện dần theo tay
    VA = {}
    if "P_jian_hon" in MOI:
        d0 = next(d for d in json.load(open(pm)).values() if d["slot"] == "P_jian_hon")
        g_, m_ = np.array(d0["gay"], float), np.array(d0["mui"], float)
        Wk = W_he("bone23", MOI["P_jian_hon"][0][0])          # cùng hệ với ảnh vá: đơn vị dọc hon_goc = đơn vị thế giới của hệ đó
        lg = np.linalg.solve(Wk, np.array([*g_, 1.0]))[:2]
        lm = np.linalg.solve(Wk, np.array([*m_, 1.0]))[:2]
        sk.xuong("hon_goc", "bone23", float(lg[0]), float(lg[1]), goc=math.degrees(math.atan2(*(lm - lg)[::-1])))
        sk.xuong("hon_dau", "hon_goc", 0.0, 0.0)
        sk.xuong("mui_hon", "hon_goc", float(np.hypot(*(lm - lg))), 0.0)
        Wi = sk.the_gioi()
        VA = dict(anh=MOI["P_jian_hon"][0][0], Vw=MOI["P_jian_hon"][0][2], a0=float(d0["a0"]), dai=float(np.hypot(*(m_ - g_))))

    def them(slot_goc, ten, hien):
        ats = by_slot.get(slot_goc)
        if not ats:
            return
        if slot_goc in MOI:
            m0 = MOI[slot_goc][0]
            sk.slot(ten, m0[1], m0[0], an=not hien)
            for ten_anh, bn, Vw in MOI[slot_goc]:
                gan_cung(ten, ten_anh, bn, Vw)
        else:
            mac = next((a for a in ats if a["cur"]), ats[0])
            sk.slot(ten, "move", mac["att"], an=not hien)
            for a in ats:
                gan(ten, a)
            sk._slot(ten)["bone"] = sk.atts[ten][mac["att"]]["verts"][0][0][0]
        if slot_goc == "P_jian" and VA:                           # mặt nạ cắt + phần vá ngay trên kiếm, cùng chỗ chèn (chiêu cuối bật)
            tc_ = ten.replace("P_jian", "P_jian_cat", 1)
            th_ = ten.replace("P_jian", "P_jian_hon", 1)
            sk.slot(tc_, "hon_dau")
            sk.slot(th_, "bone23", VA["anh"], an=True)
            gan_cung(th_, VA["anh"], "bone23", VA["Vw"])
            Wd = Wi["hon_dau"]
            sk.cat(tc_, th_, [tuple((Wd @ np.array([x, y, 1.0]))[:2]) for x, y in ((-3000, -500), (0, -500), (0, 500), (-3000, 500))])
            sk._slot(tc_)["att"] = None                           # tắt mặc định: runtime khỏi cắt ở mọi clip khác
        if slot_goc == "P_tou" and "P_mat" in MOI:                # mắt ngay trên mũ, cùng chỗ chèn
            m_ = MOI["P_mat"][0]
            tm = ten.replace("P_tou", "P_mat", 1)
            sk.slot(tm, m_[1], m_[0], an=not hien)
            gan_cung(tm, m_[0], m_[1], m_[2])

    cho_chen = {}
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

    # ---- mũi kiếm (xương mieng, con của bone23): điểm đặc của ảnh kiếm xa gốc xương nhất
    if "P_jian" in MOI:
        ten_k, _, Vw = MOI["P_jian"][0]
        g = np.asarray(IM[ten_k])[..., 3] > 120
        ys, xs = np.nonzero(g)
        u, v = (xs + 0.5) / g.shape[1], (ys + 0.5) / g.shape[0]
        Pw = (Vw[0][None] * ((1 - u) * (1 - v))[:, None] + Vw[1][None] * (u * (1 - v))[:, None] + Vw[2][None] * (u * v)[:, None]
              + Vw[3][None] * ((1 - u) * v)[:, None])
        Wk = W_he("bone23", ten_k)
    else:
        a_ = by_slot["P_jian"][0]
        Pw = np.array(a_["xy"], float).reshape(-1, 2)
        Pw = np.array([(Wi["bone23"] @ np.linalg.solve(WG["bone23"], np.array([p[0], p[1], 1.0])))[:2] for p in Pw])
        Wk = Wi["bone23"]
    loc = np.array([np.linalg.solve(Wk, np.array([p[0], p[1], 1.0]))[:2] for p in Pw])
    d_ = np.hypot(loc[:, 0], loc[:, 1])
    mui = loc[int(np.argmax(d_))]
    sk.xuong("mieng", "bone23", float(mui[0]), float(mui[1]))
    for e, m in (("trung", "khung đòn trúng"), ("lao", "bắt đầu lao tới"), ("chem", "nhát chém (vệt chém theo bone23 → mieng)"),
                 ("goi", "giơ kiếm lên trời: gọi hồn đồng đội (VFX + code cho hồn bay tới đối thủ)"), ("hut", "tay bắt đầu vuốt dọc lưỡi: hồn xanh hút vào chỗ gãy, phần vá hiện dần theo tay (VFX bám xương hon_dau)"),
                 ("hat", "tay hất lên: đoạn vá còn lại phóng tới mũi"), ("hoi_phuc", "kiếm vá xong (chớp xanh dọc lưỡi)"), ("gong", "giơ kiếm qua đầu, aura bùng"),
                 ("tat", "phần vá hồn tan"), ("mat_sang", "mắt bật sáng xanh"), ("bay_len", "các mảnh giáp nhấc lên"), ("rap", "giáp ráp xong"),
                 ("hon_thoat", "hồn xanh thoát khỏi giáp"), ("nga", "giáp đổ sụp xuống đất")):
        sk.su_kien(e, m)
    hien0 = {s["name"] for s in sk.slots if s.get("alpha", 1) > 0 and not s.get("an")}
    cao = float(max(sp["V"][:, 1].max() for sn, sl in sk.atts.items() if sn in hien0 for sp in sl.values() if "V" in sp))
    tk = sk.tom_tat()
    print(f"{tk['xuong']} xương, {tk['slot']} slot, {tk['dinh']} đỉnh; chiều cao {cao:.0f}; slot di động: "
          + ", ".join(f"{SL[m]} {BAN[m]}" for m in DONG))
    return sk, dict(cao=cao, va=VA)


# ---------------------------------------------------------------- clip
def lam_clip(sk, info):
    out = []
    cao = info["cao"]

    # idle_01 của họ dài 10 s = chu kỳ gốc 2,0 s (khung 60 gần trùng khung 0) + một đoạn biến tấu 2–8 s. Lấy chu kỳ 2,0 s (giữ .atomik dưới
    # trần dung lượng), 0,25 s cuối hoà về khung 0 cho khép vòng liền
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

    # ---- DIE: die_01 (hồn thoát, giáp đổ sụp thành đống), mắt tắt dần 0,25–0,70, mờ 0,32 s cuối
    D_DIE0 = CD["die_01"][0]
    D_DIE = D_DIE0 + 0.45

    def die(t, P):
        dat(P, mau("die_01", t))
        hien_theo_ho(sk, P, "die_01", t, mat=1.0 - em((t - 0.25) / 0.45))
        fa = 1.0 - em((t - (D_DIE - 0.32)) / 0.32)
        if fa < 1.0:
            for sl in sk.slots:
                P.alpha[sl["name"]] = fa * P.alpha.get(sl["name"], sl["alpha"])
    out.append(Clip("die", D_DIE, die, ev=[(0.20, "hon_thoat", ""), (1.55, "nga", "")]))

    # ---- APPEAR: die_01 chạy NGƯỢC. Đống giáp nằm đất (khung cuối die), mắt tối → bật sáng xanh (nhấp nháy hai lần) → các mảnh nhấc lên
    # lơ lửng ráp lại (die 2,0 → 0, chậm lúc nhấc, nhanh dần, khựng nhẹ lúc ráp) → về khung 0 idle.
    T_MAT, T_BAY, T_RAP, D_AP = 0.40, 0.75, 2.30, 2.65

    def appear(t, P):
        if t < T_BAY:
            u = D_DIE0
        elif t < T_RAP:
            q = (t - T_BAY) / (T_RAP - T_BAY)
            u = D_DIE0 * (1.0 - (q * q * (3 - 2 * q)) ** 1.15)
        else:
            u = 0.0
        d_ = mau("die_01", u)
        VAT = ("bone40", "bone41", "bone41b", "bone41c", "bone41d")   # vạt trước quất nhanh khi tua ngược: trung bình ±0,08 s
        ls_ = [mau("die_01", min(D_DIE0, max(0.0, u + k * 0.04)), chi=VAT) for k in (-2, -1, 0, 1, 2)]
        for b_ in VAT:
            if b_ in d_:
                d_[b_] = np.mean([l_[b_] for l_ in ls_ if b_ in l_], axis=0)
        if t > T_RAP:                                     # ráp xong: hoà về idle 0, thân nảy nhẹ
            d_ = pha_gan(d_, mau("idle_01", 0.0), em((t - T_RAP) / (D_AP - T_RAP)))
        dat(P, d_)
        nay = 0.04 * cao * math.sin(math.pi * min(1.0, max(0.0, (t - T_RAP) / 0.25))) if t > T_RAP else 0.0
        P.move("move", 0.0, nay)
        mat = 0.0 if t < T_MAT else min(1.0, (t - T_MAT) / 0.05) * (0.35 if T_MAT + 0.10 < t < T_MAT + 0.16 else 1.0)
        hien_theo_ho(sk, P, "die_01", u, mat=mat)
        a_ = min(1.0, t / 0.10)
        if a_ < 1.0:
            for sl in sk.slots:
                P.alpha[sl["name"]] = a_ * P.alpha.get(sl["name"], sl["alpha"])
    out.append(Clip("appear", D_AP, appear, ev=[(T_MAT, "mat_sang", ""), (T_BAY, "bay_len", ""), (T_RAP, "rap", "")]))

    # ---- ĐÁNH THƯỜNG: skill_01 (vung kiếm qua đầu ra sau 0,15–0,30, bổ qua phía trước 0,30–0,40, lao người theo đà 0,40–0,65) + lao tới
    # nhát bổ của họ 0,33 → 0,375 (kiếm chĩa tới trước ở 0,36) giãn ra 0,10 s cho thấy cung chém
    U_ATK = [(0.0, 0.0), (0.36, 0.30), (0.40, 0.33), (0.50, 0.375), (0.56, 0.40), (0.78, 0.65), (1.12, 1.0)]
    D_ATK = 1.12
    T_CHEM = 0.467
    LAO = 0.72 * 1.9 * cao

    def attack(t, P):
        u = tq(t, U_ATK)
        dat(P, mau("skill_01", u))
        hien_theo_ho(sk, P, "skill_01", u)
        lao = LAO * em((t - 0.06) / 0.38) * (1 - em((t - 0.78) / 0.34))
        P.move("move", lao, 0.0)
    out.append(Clip("attack", D_ATK, attack, ev=[(0.06, "lao", ""), (0.40, "chem", ""), (T_CHEM, "trung", "")], trung=T_CHEM))

    # ---- CHIÊU MANA: skill_03_2, đoạn giơ kiếm thẳng lên trời (1,70 → 2,05), GIỮ trên trời lâu (gọi hồn), hạ kiếm về
    U_CAST = [(0.0, 1.70), (0.62, 2.05), (1.40, 2.30), (1.85, 2.73)]
    D_CAST = 1.85
    T_GOI = 0.70

    def cast(t, P):
        u = tq(t, U_CAST)
        d_ = mau("skill_03_2", u)
        if t < 0.30:                                      # vào: từ idle 0 sang dáng 1,70 của họ
            d_ = pha_gan(mau("idle_01", 0.0), d_, em(t / 0.30))
        dat(P, d_)
        run = 0.6 * math.sin(2 * math.pi * 9 * t) * (em((t - 0.62) / 0.1) * (1 - em((t - 1.30) / 0.1)))
        P.rot("bone8", run)
        hien_theo_ho(sk, P, "skill_03_2", u)
    out.append(Clip("cast", D_CAST, cast, ev=[(T_GOI, "goi", ""), (1.05, "trung", "")], trung=1.05))

    # ---- CHIÊU CUỐI (người dùng 2026-11-16: phần kiếm hồn hiện dần THEO TAY khi vuốt lên, ngắn, khít vết gãy như vá kiếm bằng vật liệu khác)
    # dựng kiếm trước mặt (skill_03_1 0 → 0,40), tay kia VUỐT CHẬM lên dọc lưỡi (0,40 → 1,16; cộng góc vai / khuỷu cho tay sát và cao hơn):
    # mép hiện của phần vá chạy dọc lưỡi theo độ cao bàn tay (đi trước tay một chút như tay kéo lưỡi ra); vá xong (hoi_phuc) giữ, giơ qua đầu
    # (skill_03_2 @ 2,0), vung ra sau rồi BỔ (skill_01 0,34 → 0,36), chúc xuống, khựng + rung; phần vá tan trong lúc khựng; thu theo đà.
    T_A0, T_A1, T_B0, T_B1, T_C0, T_C1, T_D0 = 0.50, 1.72, 2.00, 2.30, 2.55, 2.67, 3.15
    T_P, T_Q = 0.80, 1.55                                 # tay lên nhanh dọc lưỡi sắt tới chỗ gãy | vuốt chậm dọc phần vá | hất lên: phần còn lại phóng tới mũi
    U_A0, U_P, U_Q, U_A1 = 0.40, 0.63, 1.18, 1.22
    LEAD = 50.0                                           # mép hiện đi trước lòng bàn tay (đơn vị dọc lưỡi)
    T_TAN = 0.24
    T_TAT = T_D0 - T_TAN
    CHUC = -7.0
    D_SK = 3.75
    U_CHEM0, U_CHEM = 0.34, 0.36
    TAY_VAI, TAY_KHUYU = 22.0, 12.0                       # cộng thêm cho bàn tay xa vuốt sát mép, cao dọc lưỡi

    def dang(t, P):
        """đặt dáng xương của chiêu cuối ở giây t; trả (clip, giây nguồn) cho hien_theo_ho."""
        if t < T_A0:
            u, clip = t / T_A0 * U_A0, "skill_03_1"
            d_ = mau(clip, u)
        elif t < T_P:
            u, clip = U_A0 + (U_P - U_A0) * em((t - T_A0) / (T_P - T_A0)) ** 0.8, "skill_03_1"
            d_ = mau(clip, u)
        elif t < T_Q:
            u, clip = U_P + (U_Q - U_P) * (t - T_P) / (T_Q - T_P), "skill_03_1"
            d_ = mau(clip, u)
        elif t < T_A1:
            q = (t - T_Q) / (T_A1 - T_Q)
            u, clip = U_Q + (U_A1 - U_Q) * (1 - (1 - q) ** 2), "skill_03_1"
            d_ = mau(clip, u)
        elif t < T_B0:
            u, clip = U_A1, "skill_03_1"
            d_ = mau(clip, u)
        elif t < T_B1:
            u, clip = 2.0, "skill_03_2"
            d_ = pha_gan(mau("skill_03_1", 1.24), mau(clip, u), em((t - T_B0) / (T_B1 - T_B0)))
        elif t < T_C0:
            u, clip = 2.0, "skill_03_2"
            d_ = mau(clip, u)
        elif t < T_C1:
            q = (t - T_C0) / (T_C1 - T_C0)
            clip = "skill_01"
            if q < 0.5:
                u = U_CHEM0
                d_ = pha_gan(mau("skill_03_2", 2.0), mau(clip, u), em(q / 0.5))
            else:
                u = U_CHEM0 + (U_CHEM - U_CHEM0) * ((q - 0.5) / 0.5) ** 1.4
                d_ = mau(clip, u)
        elif t < T_D0:
            u, clip = U_CHEM, "skill_01"
            d_ = mau(clip, u)
        else:
            u, clip = U_CHEM + (t - T_D0) / (D_SK - T_D0) * (1.0 - U_CHEM), "skill_01"
            d_ = mau(clip, u)
        dat(P, d_)
        w = em((t - T_A0) / 0.40) * (1 - em((t - T_A1) / 0.30))
        if w > 0:
            P.rot("bone43", TAY_VAI * w)
            P.rot("bone44", TAY_KHUYU * w)
        if T_C0 + 0.06 <= t < T_D0 + 0.15:
            P.rot("bone23", CHUC * em((t - (T_C0 + 0.06)) / 0.06) * (1 - em((t - T_D0) / 0.15)))
        if T_C1 <= t < T_D0:
            P.move("move", tat_dan(t, T_C1, 0.012 * cao, 14.0, 0.10), 0.0)
        return clip, u

    # mép hiện r(t) (đơn vị dọc lưỡi từ chỗ gãy) theo độ cao bàn tay xa chiếu lên trục lưỡi: lấy cực đại dồn (chỉ tiến), ánh xạ đoạn tay đi
    # [P0, cao nhất] → [đầu lát 0, mũi]
    VA = info.get("va") or {}
    L_VA = VA.get("dai", 0.0)
    ts_ = np.arange(T_A0, T_A1 + 1e-6, 1.0 / 120)
    ps_ = []
    if VA:
        for t_ in ts_:
            Q = Pose()
            dang(t_, Q)
            Wq = sk.the_gioi(Q)
            h = 0.5 * (Wq["bone53"][:2, 2] + Wq["bone57"][:2, 2])
            g, ax = Wq["hon_goc"][:2, 2], Wq["hon_goc"][:2, 0]
            ps_.append(float((h - g) @ ax) / float(ax @ ax))          # đơn vị dọc hon_goc (dạng 1: xương kiếm thu, chia lại cho tỉ lệ)
        ps_ = np.maximum.accumulate(np.array(ps_))
        r0 = VA["a0"]
        print(f"  chiêu cuối: bàn tay xa chiếu lên lưỡi {ps_[0]:.0f} → {ps_[-1]:.0f} (chỗ gãy = 0; lúc T_P {np.interp(T_P, ts_, ps_):.0f}, "
              f"T_Q {np.interp(T_Q, ts_, ps_):.0f}), phần vá {r0:.0f} → {L_VA:.0f}")

    def mep(t):
        """mép hiện: bám lòng bàn tay (+LEAD) tới T_Q; T_Q → T_A1 tay hất lên, phần còn lại phóng tới mũi (chậm dần)."""
        if not VA or t < T_A0:
            return -1e9
        if t >= T_A1:
            return 1e9
        if t < T_Q:
            return float(np.interp(t, ts_, ps_)) + LEAD
        rq = float(np.interp(T_Q, ts_, ps_)) + LEAD
        q = (t - T_Q) / (T_A1 - T_Q)
        return rq + (L_VA + 30.0 - rq) * (1 - (1 - q) ** 2.2)

    def skill(t, P):
        clip, u = dang(t, P)
        r = mep(t)
        hon = 1.0 if (VA and r > r0 + 4.0 and t < T_D0 and t >= T_A0 + 0.10) else 0.0
        if t > T_TAT:
            hon *= 1.0 - em((t - T_TAT) / T_TAN)
        if "hon_dau" in sk.bi:
            P.move("hon_dau", float(min(max(r, r0 - 20.0), L_VA + 60.0)), 0.0)
        hien_theo_ho(sk, P, clip, u, hon=hon, cat=bool(VA) and T_A0 - 0.10 <= t < T_D0 + 0.05)
    out.append(Clip("skill", D_SK, skill, ev=[(T_A0, "hut", ""), (T_Q, "hat", ""), (T_A1, "hoi_phuc", ""), (T_B1, "gong", ""), (T_C0 + 0.05, "chem", ""),
                                             (T_C1, "trung", ""), (T_TAT, "tat", "")], trung=T_C1))

    out += lam_thang_thua(sk, info)       # win / lose (2026-12-04)

    # ---- AURA (lặp 2 s, game phủ lên mọi clip theo đồng hồ riêng): LỬA CHÁY PHẬP PHÙNG ở năm chuỗi lửa trên mũ + bảy lửa nhỏ sau gáy (người
    # dùng 2026-11-17: "phần lửa cả 2 dạng đang hơi tĩnh"). Mỗi lưỡi: sóng xoay chạy gốc → ngọn (đốt sau trễ pha, biên độ tăng dần), giật
    # nhanh ở ngọn; dài ngắn phập phùng không đều (ba tần số lệch pha) + thỉnh thoảng bùng vọt; dài ra thì gầy lại. Mọi tần số là bội của 0,5 Hz
    # để vòng 2 s khép kín.
    D_AU = 2.0
    LUA_MU = [[f"bone{n}", f"bone{n}b", f"bone{n}c"] for n in (26, 27, 28, 29, 30)]
    LUA_GAY = [["bone33"], ["bone34", "bone34b"], ["bone35", "bone35b"], ["bone36"], ["bone37", "bone37b"], ["bone38"], ["bone39", "bone39b"]]
    TAU = 2 * math.pi

    def aura(t, P):
        for i, ch in enumerate(LUA_MU + LUA_GAY):
            ph = i * 1.91
            k = 1.0 if i < len(LUA_MU) else 0.7
            for j, b in enumerate(ch):
                a = (3.0 + 3.0 * j) * math.sin(TAU * 1.5 * t + ph - 0.9 * j) + (1.5 + 1.6 * j) * math.sin(TAU * 3.5 * t + 1.7 * ph - 0.8 * j) \
                    + 1.2 * j * math.sin(TAU * 6.5 * t + 2.3 * ph)
                P.rot(b, k * a)
            bung = max(0.0, math.sin(TAU * 1.0 * t + 0.8 * ph)) ** 6
            s = 1.0 + k * (0.09 * math.sin(TAU * 2.5 * t + 0.6 * ph) + 0.05 * math.sin(TAU * 5.0 * t + 1.3 * ph)
                           + 0.03 * math.sin(TAU * 7.5 * t + ph) + 0.13 * bung)
            P.scale(ch[0], s, 1.0 - 0.45 * (s - 1.0))
    out.append(Clip("aura", D_AU, aura, loop=True))
    return out


# ---------------------------------------------------------------- thắng / thua (2026-12-04, thang_thua/DAC_TA.md)
def lam_thang_thua(sk, info):
    """clip "win" / "lose" (2026-12-04, ArtGen/Spine/thang_thua/DAC_TA.md).

    win (lặp, khung đầu = khung cuối = khung 0 idle): nén lấy đà (kiếm hạ ra sau) → giơ kiếm thẳng lên trời (dáng skill_03_2 của họ, thân
        bổng lên, lửa trên mũ bùng: "gam") → giữ rung → vung kiếm xuống, kiếm XOAY MỘT VÒNG RƯỠI trong nắm tay thành cầm ngược → CẮM mũi
        xuống đất trước mặt ("cham_dat", thân nặng xuống, rung, áo choàng tung lên) → tì tay lên chuôi, tay kia giơ nắm đấm, ngẩng mũ, giữ
        oai → rút kiếm, xoay nửa vòng về cầm xuôi, về idle.
    lose (lặp, cả vòng ở dáng xìu): kiếm cầm ngược chống mũi xuống đất trước mặt đỡ người, thân lún thấp nghiêng tới tì lên chuôi, mũ cúi,
        vai rũ, tay kia buông thõng, áo choàng sụp, lửa trên mũ nhỏ lại rũ ra sau, mắt mờ; hít lên (nhô lên, ngẩng chút) rồi THỞ DÀI xẹp sâu
        (mũ gục, lửa lụi, mắt mờ hẳn), run nhẹ; dạng 2 lắc mũ chán nản, dạng 1 sụt sịt hai cái.
    Tay cầm kiếm giải bằng IK hai đoạn (chuôi = gốc bone23 tới đích, kiếm không rời nắm tay, không đổi góc so với bàn tay ngoài vòng xoay)."""
    cao = info["cao"]
    W0 = sk.the_gioi(Pose())
    Z5 = np.array([0, 0, 0, 1, 1.0])

    def goc(M):
        return math.degrees(math.atan2(M[1, 0], M[0, 0]))

    def wrap(a):
        return (a + 180.0) % 360.0 - 180.0

    def Wd(d):
        P = Pose()
        dat(P, d)
        return sk.the_gioi(P)

    def dg(d, b, g, W):
        """xoay xương b tới góc thế giới g (độ)."""
        v = np.array(d.get(b, Z5), float)
        v[0] += wrap(g - goc(W[b]))
        d[b] = v
        return Wd(d)

    def quay(v, g):
        r = math.radians(g)
        return np.array([math.cos(r) * v[0] - math.sin(r) * v[1], math.sin(r) * v[0] + math.cos(r) * v[1]])

    def ik(d, vai, khuyu, ban, T, g_ban, uon):
        """IK hai đoạn: cổ tay (gốc `ban`) tới T, bàn tay hướng g_ban; uon −1 = khuỷu bên phải đường vai → cổ tay (như idle)."""
        W = Wd(d)
        S, E, H = W[vai][:2, 2], W[khuyu][:2, 2], W[ban][:2, 2]
        l1, l2 = float(np.hypot(*(E - S))), float(np.hypot(*(H - E)))
        o1 = math.degrees(math.atan2(*(E - S)[::-1])) - goc(W[vai])
        o2 = math.degrees(math.atan2(*(H - E)[::-1])) - goc(W[khuyu])
        dv = np.asarray(T, float) - S
        L = float(np.clip(np.hypot(*dv), abs(l1 - l2) + 1e-3, l1 + l2 - 1e-3))
        a = math.acos(float(np.clip((l1 * l1 + L * L - l2 * l2) / (2 * l1 * L), -1.0, 1.0)))
        g1 = math.atan2(dv[1], dv[0]) + uon * a
        E2 = S + l1 * np.array([math.cos(g1), math.sin(g1)])
        W = dg(d, vai, math.degrees(g1) - o1, W)
        W = dg(d, khuyu, math.degrees(math.atan2(*(np.asarray(T, float) - E2)[::-1])) - o2, W)
        return dg(d, ban, g_ban, W)

    def tay_kiem(d, G, g9):
        """chuôi (gốc bone23) tới G, bàn tay cầm kiếm hướng g9."""
        W = Wd(d)
        o = quay(W["bone23"][:2, 2] - W["bone9"][:2, 2], g9 - goc(W["bone9"]))
        return ik(d, "bone7", "bone8", "bone9", np.asarray(G, float) - o, g9, -1.0)

    BEND0 = wrap(goc(W0["bone9"]) - goc(W0["bone8"]))

    def tay_gap(d, G, gap, g9_ep=None, w9=0.0):
        """chuôi tới G, cổ tay gập `gap` độ so với idle (bàn tay theo cẳng tay); w9 > 0: hoà hướng bàn tay về g9_ep."""
        W = Wd(d)
        g9 = goc(W["bone8"]) + BEND0 + gap
        for _ in range(16):
            g9t = g9 if w9 <= 0 else g9 + wrap(g9_ep - g9) * w9
            W = tay_kiem(d, G, g9t)
            g9n = goc(W["bone8"]) + BEND0 + gap
            if abs(wrap(g9n - g9)) < 0.005:
                break
            g9 = g9 + wrap(g9n - g9)
        return W

    def tron(a, b, w):
        return pha_gan(a, b, w) if 0.0 < w < 1.0 else (dict(b) if w >= 1.0 else dict(a))

    def cv(t, k):
        return hoat.cv(t, k)

    # ---- số đo của dạng này (dạng 1: kiếm, tay ngắn hơn, đầu to)
    G_IDLE = W0["bone23"][:2, 2].copy()
    G9_IDLE = goc(W0["bone9"])
    REL0 = goc(W0["bone23"]) - goc(W0["bone9"])           # góc kiếm so với bàn tay (cầm xuôi)
    L_MUI = float(np.hypot(*(W0["mieng"][:2, 2] - W0["bone23"][:2, 2])))    # chuôi → mũi
    Y_MUI = -16.0                                          # mũi cắm hơi lún dưới mặt đất
    TAY_GAN = ["bone7", "bone8", "bone9", "bone31", "bone10", "bone11", "bone12", "bone13"] + [f"bone{i}" for i in range(14, 24)]
    TAY_XA = ["bone43", "bone44", "bone45"] + [f"bone{i}" for i in range(46, 62)]
    LUA = ["bone26", "bone27", "bone28", "bone29", "bone30"]
    LUA_GAY = ["bone33", "bone34", "bone35", "bone36", "bone37", "bone38", "bone39"]
    AO_SAU = [["bone68", "bone68b", "bone68c", "bone68d", "bone68e"], ["bone70", "bone70b", "bone70c", "bone70d", "bone70e"],
              ["bone69", "bone69b", "bone69c", "bone69d", "bone69e"]]
    VAT = ["bone40", "bone41", "bone41b", "bone41c", "bone41d"]
    DA = ["bone62", "bone63", "bone64", "bone65", "bone66"]

    def g_cam(g_kiem, rel):
        return g_kiem - rel

    def cham(g_kiem, x):
        """chuôi khi kiếm hướng g_kiem cắm mũi xuống đất ở x chuôi."""
        r = math.radians(g_kiem)
        return np.array([x, Y_MUI - L_MUI * math.sin(r)])

    def giai_cam(d0, x, gap, rel, gk=-90.0):
        """dáng cắm tự nhiên: mũi kiếm chạm đất, chuôi ở x, cổ tay gập `gap` so với idle, kiếm cầm lệch `rel` (bone23); góc kiếm tự tìm
        (lặp). Trả (chuôi, hướng bàn tay, góc kiếm, độ gập đạt được)."""
        for _ in range(40):
            d = dict(d0)
            d["bone23"] = np.array([rel, 0, 0, 1, 1])
            G = cham(gk, x)
            W = tay_gap(d, G, gap)
            gk2 = goc(W["bone23"])
            gk2 = gk + wrap(gk2 - gk)
            if abs(gk2 - gk) < 0.01:
                break
            gk = gk + 0.7 * (gk2 - gk)
        return G, goc(W["bone9"]), gk, wrap(goc(W["bone9"]) - goc(W["bone8"])) - BEND0

    def ao(P, t, f, lag=0.045, A=(3.0, 4.0, 5.0, 6.0, 7.0), k_vat=0.6):
        """áo choàng sau + vạt trước trễ theo đường f(t) (+ = áo bị kéo rủ xuống khi thân vọt lên, − = tung lên khi thân rơi)."""
        for j, ch in enumerate(AO_SAU):
            kj = (1.0, 0.8, 0.6)[j]
            for i, b in enumerate(ch):
                P.rot(b, kj * A[i] * f(t - (i + j * 0.5) * lag))
        for i, b in enumerate(VAT):
            P.rot(b, -k_vat * A[i] * f(t - i * lag))

    def lua(P, s, nga=0.0):
        """lửa trên mũ + sau gáy: dài s lần (gầy lại khi dài), nga độ rũ ra sau."""
        for b in LUA:
            P.scale(b, s, 1.0 - 0.35 * (s - 1.0))
            if nga:
                P.rot(b, nga)
        for b in LUA_GAY:
            P.scale(b, 0.5 + 0.5 * s, 1.0)

    out = []

    # ================================================================ WIN
    if NON:
        D_W = 2.55
        T_A, T_UP, T_SW, T_PRE, T_CHAM, T_F0, T_F1, T_RET = 0.22, 14 / 30, 0.80, 1.20, 39 / 30, 1.42, 1.62, 1.96
        X_CAM, GAP_CAM, Z_CAM = 120.0, 3.0, (0.0, 0.0, -160.0)
    else:
        D_W = 2.6
        T_A, T_UP, T_SW, T_PRE, T_CHAM, T_F0, T_F1, T_RET = 0.24, 15 / 30, 0.86, 1.27, 41 / 30, 1.48, 1.70, 2.02
        X_CAM, GAP_CAM, Z_CAM = 120.0, -3.0, (-4.0, 0.0, -60.0)
    T_END = D_W - 0.10                                     # về tới idle trước cuối clip, đứng yên khoảng cuối (vòng lặp nối êm)
    XOAY = -540.0                                          # kiếm xoay một vòng rưỡi trong nắm tay: xuôi → ngược
    REL_C = REL0 + XOAY
    D_CAM = {"zhixin": np.array([Z_CAM[0], Z_CAM[1], Z_CAM[2], 1, 1.0])}
    D_OAI = dict(D_CAM)
    D_OAI["bone5"] = np.array([9.0, 0, 0, 1, 1])           # ngẩng mũ
    D_OAI["bone3"] = np.array([3.0, 0, 0, 1, 1])
    G_C, G9_C, GK_C, _ = giai_cam(D_OAI, X_CAM, GAP_CAM, XOAY)        # chuôi, bàn tay, góc kiếm lúc cắm
    D_NAM = {b: v for b, v in mau("skill_03_2", 1.0).items() if b in TAY_XA}    # tay xa giơ nắm đấm (dáng của họ)
    # lấy đà: hạ thấp, ngả ra sau, tay kéo kiếm lùi ra sau (mũi vẫn trên đất)
    D_ANT = {"zhixin": np.array([5.0, -18.0, -34.0, 1, 1]), "bone7": np.array([-9.0, 0, 0, 1, 1]), "bone9": np.array([10.0, 0, 0, 1, 1]),
             "bone5": np.array([-6.0, 0, 0, 1, 1]), "bone43": np.array([-12.0, 0, 0, 1, 1])}

    def xoay_deu(q, a=0.2):
        """vòng xoay kiếm: tăng tốc a đầu, quay đều, hãm a cuối (đỉnh tốc chỉ 1/(1−a) lần trung bình: đỡ nhảy góc mỗi khung)."""
        q = min(1.0, max(0.0, q))
        v = 1.0 / (1.0 - a)
        if q < a:
            return v * q * q / (2 * a)
        if q < 1 - a:
            return v * (a / 2 + q - a)
        return 1.0 - v * (1 - q) ** 2 / (2 * a)

    def u_tren(t):
        """giờ nguồn skill_03_2 (dáng giơ kiếm lên trời của họ: 2,05 → 2,28 trôi nhẹ) cho đoạn T_A → T_SW."""
        return 2.05 + 0.23 * min(1.0, max(0.0, (t - T_UP) / (T_SW - T_UP)))

    def thu_tay(d):
        W = Wd(d)
        return W["bone23"][:2, 2].copy(), wrap(goc(W["bone9"]) - goc(W["bone8"])) - BEND0

    G_PRE = G_C + np.array([0.0, 110.0])                   # trên chỗ cắm, ngay trước nhát cắm
    G_SW, GAP_SW = thu_tay(mau("skill_03_2", u_tren(T_SW)))
    _GAP = {}

    def gap_cam():
        """độ gập cổ tay ở dáng cắm oai (đo một lần)."""
        if "c" not in _GAP:
            d = dict(D_OAI)
            d["bone23"] = np.array([XOAY, 0, 0, 1, 1])
            W = tay_kiem(d, G_C, G9_C)
            _GAP["c"] = wrap(goc(W["bone9"]) - goc(W["bone8"])) - BEND0
        return _GAP["c"]

    def f_ao_w(t):
        return cv(t, [(0, 0), (T_A, -0.35, "io"), (T_UP, 1.0, "out"), (T_UP + 0.22, -0.45, "io"), (T_SW, 0.15, "io"), (T_PRE, 0.2, "io"),
                      (T_CHAM, -1.25, "in"), (T_CHAM + 0.16, 0.55, "out"), (T_CHAM + 0.36, -0.25, "io"), (T_CHAM + 0.56, 0.1, "io"),
                      (T_RET, 0.0, "io"), (T_RET + 0.18, 0.35, "io"), (D_W - 0.22, 0.0, "io"), (D_W, 0.0)])

    def win(t, P):
        # ---- thân: idle 0 → lấy đà → dáng giơ kiếm của họ → dáng cắm → oai → idle 0
        if t < T_A:
            d = tron({}, D_ANT, em(t / T_A))
        elif t < T_SW:
            d = tron(D_ANT, mau("skill_03_2", u_tren(t)), hoat.ease((t - T_A) / (T_UP - T_A), "out"))
        else:
            w = em((t - T_SW) / (T_PRE + 0.04 - T_SW))
            base = D_CAM if t < T_F0 else tron(D_CAM, D_OAI, em((t - T_F0) / (T_F1 - T_F0)))
            d = tron(mau("skill_03_2", u_tren(T_SW)), base, w)
            if t >= T_RET:
                d = tron(d, {}, em((t - T_RET) / (T_END - T_RET)))
        dy = cv(t, [(0, 0), (T_PRE, 0), (T_CHAM, -10, "in"), (T_CHAM + 0.07, -30, "out"), (T_CHAM + 0.26, 4, "io"), (T_CHAM + 0.44, 0, "io"),
                    (T_RET, 0), (T_RET + 0.16, 16, "io"), (T_END, 0, "io"), (D_W, 0)])
        # ---- tay xa: giơ nắm đấm sau khi cắm, rung, hạ
        k_nam = cv(t, [(0, 0), (T_F0, 0), (T_F1, 1.0, "out"), (T_RET, 1.0), (T_RET + 0.32, 0.0, "io"), (D_W, 0)])
        if k_nam > 0:
            d.update(pha_gan({b: d.get(b, Z5) for b in TAY_XA}, D_NAM, k_nam))
        v = np.array(d.get("zhixin", Z5), float)
        v[2] += dy
        d["zhixin"] = v
        # ---- tay cầm kiếm (IK) từ lúc vung tới khi về
        if t >= T_SW:
            if t < T_PRE:                                   # vung xuống bên mé gần (tránh che mũ), kiếm xoay trong nắm tay
                q = (t - T_SW) / (T_PRE - T_SW)
                qe = hoat.ease(q, "io")
                mid = 0.5 * (G_SW + G_PRE) + np.array([-210.0, 40.0])
                G = (1 - qe) ** 2 * G_SW + 2 * (1 - qe) * qe * mid + qe * qe * G_PRE
                r = XOAY * xoay_deu(q)
                gap = GAP_SW * (1 - qe)
                w9 = em((q - 0.55) / 0.45)                  # cuối cung: bàn tay về đúng hướng cầm ngược
            elif t < T_RET:
                q = min(1.0, (t - T_PRE) / (T_CHAM - T_PRE))
                G = G_PRE + (G_C - G_PRE) * q ** 2.2
                r, gap, w9 = XOAY, 0.0, 1.0
            else:                                           # rút khỏi đất, xoay nửa vòng về cầm xuôi, về chỗ idle
                q = min(1.0, (t - T_RET) / (T_END - T_RET))
                qe = hoat.ease(q, "io5")
                lift = np.array([20.0, 160.0]) * math.sin(math.pi * min(1.0, q / 0.85)) ** 2
                G = G_C * (1 - qe) + G_IDLE * qe + lift
                r = XOAY - 180.0 * hoat.ease(min(1.0, (t - T_RET) / 0.40), "io")
                gap = gap_cam() * (1 - qe)
                w9 = 0.0
            v = np.array(d.get("bone23", Z5), float)
            v[0] = r
            d["bone23"] = v
            for b in ("bone8", "bone9"):                    # bỏ dời tay của dáng họ (tay kéo dài ảo): IK dùng độ dài thật
                if b in d:
                    v = np.array(d[b], float)
                    v[1:3] *= (1 - em((t - T_SW) / 0.2))
                    d[b] = v
            tay_gap(d, G, gap, G9_C, w9)
        dat(P, d)
        # rung tay lúc giữ trên trời / rung nắm đấm
        rg = hoat.rung(t, T_UP + 0.10, T_SW - 0.06) * hoat.bao(t, T_UP + 0.10, T_SW - 0.06, 0.08, 0.08)
        if rg:
            P.rot("bone8", 0.9 * rg)
        rn = hoat.rung(t, T_F1 + 0.06, T_RET) * hoat.bao(t, T_F1 + 0.06, T_RET, 0.06, 0.1)
        if rn:
            P.rot("bone44", 1.2 * rn)
        if T_CHAM <= t < T_CHAM + 0.4:                      # cắm: rung thân tắt dần
            P.move("zhixin", tat_dan(t, T_CHAM, 0.010 * cao, 13.0, 0.09), 0.0)
        # lửa, áo, đá
        s = cv(t, [(0, 1.0), (T_A, 0.92, "io"), (T_UP, 1.38, "out"), (T_UP + 0.25, 1.18, "io"), (T_SW, 1.12), (T_CHAM, 1.05),
                   (T_CHAM + 0.10, 1.32, "out"), (T_F1, 1.25, "io"), (T_RET, 1.18), (D_W - 0.1, 1.0, "io"), (D_W, 1.0)])
        lua(P, s, cv(t, [(0, 0), (T_A, 0, "io"), (T_UP, 10, "out"), (T_UP + 0.3, 0, "io"), (D_W, 0)]))
        ao(P, t, f_ao_w)
        dda = cv(t, [(0, 0), (T_CHAM, 0), (T_CHAM + 0.08, -26, "out"), (T_CHAM + 0.30, 6, "io"), (T_CHAM + 0.5, 0, "io"), (D_W, 0)])
        for i, b in enumerate(DA):
            P.move(b, 0.0, dda * (0.7 + 0.15 * i))
        # thứ tự vẽ / hình: theo dáng họ trong đoạn giơ kiếm, còn lại theo idle 0
        if T_A <= t < T_SW:
            hien_theo_ho(sk, P, "skill_03_2", u_tren(t))
        else:
            hien_theo_ho(sk, P, "idle_01", 0.0)

    out.append(Clip("win", D_W, win, loop=True, ev=[(T_UP, "gam", ""), (round(T_CHAM, 3), "cham_dat", "")]))

    # ================================================================ LOSE
    D_L = 2.9 if not NON else 2.7
    s_l = D_L / 2.9
    REL_L = REL0 - 180.0                                   # cầm ngược
    if NON:
        X_L, GAP_L, Z_L, AO_L, DA_L = 170.0, 28.0, (-6.0, 20.0, -160.0), 2.0, 20.0     # tay ngắn: hạ thân sâu, kiếm dựng gần thẳng
    else:
        X_L, GAP_L, Z_L, AO_L, DA_L = 240.0, 22.0, (-14.0, 40.0, -90.0), 1.7, -30.0

    def tho(t):
        return cv(t % D_L, [(0, 0), (0.35 * s_l, 0, "io"), (1.15 * s_l, 1.0, "io"), (1.30 * s_l, 1.0, "io"), (1.85 * s_l, -1.0, "out"),
                            (2.20 * s_l, -0.85, "io"), (D_L, 0, "io")])

    def than_l(b=0.0, b1=0.0, b2=0.0, vi=0.0, sut=0.0, lac=0.0, run=0.0):
        """thân dáng xìu (chưa có tay cầm kiếm): b nhịp thở (+ hít, − xẹp), b1, b2 trễ dần."""
        return {"zhixin": np.array([Z_L[0] + 2.5 * b + 0.6 * vi, Z_L[1], Z_L[2] + (28.0 if b > 0 else 22.0) * b + 2.0 * vi + 7.0 * sut, 1, 1]),
                "bone3": np.array([-10.0 + 2.0 * b1, 0, 0, 1, 1]),
                "bone5": np.array([-28.0 + (10.0 if b2 > 0 else 7.0) * b2 + lac + 4.0 * sut + 0.6 * run, 0, 0, 1, 1]),
                "bone6": np.array([5.0 - 3.0 * b1 - 2.0 * sut, 0, 0, 1, 1]),
                "bone42": np.array([-9.0 + 4.0 * b1 + 2.0 * sut, 0, 0, 1, 1])}

    G_L, G9_L, GK_L, _ = giai_cam(than_l(), X_L, GAP_L, REL_L - REL0, -80.0)   # chuôi chống cố định (điểm tựa) suốt clip

    def lose(t, P):
        b, b1, b2 = tho(t), tho(t - 0.10), tho(t - 0.20)
        vi = math.sin(2 * math.pi * 2 * t / D_L)
        run = 0.4 * hoat.bao(t, 1.85 * s_l, 2.35 * s_l, 0.06, 0.12) * hoat.rung(t, 0.0, D_L)
        lac = 0.0
        if not NON:                                         # lắc mũ chán nản sau tiếng thở dài
            u = (t - 2.12 * s_l) / (0.62 * s_l)
            if 0 < u < 1:
                lac = 4.5 * math.sin(2 * math.pi * 2 * u) * math.sin(math.pi * u)
        sut = 0.0
        if NON:                                             # sụt sịt hai cái
            sut = hoat.bao(t, 2.18 * s_l, 2.30 * s_l, 0.04, 0.08) + hoat.bao(t, 2.38 * s_l, 2.50 * s_l, 0.04, 0.08)
        d = than_l(b, b1, b2, vi, sut, lac, run)
        v = np.array([REL_L - REL0, 0, 0, 1, 1])
        d["bone23"] = v
        W = tay_kiem(d, G_L, G9_L)
        # tay xa buông thõng (góc thế giới), lắc theo nhịp thở có trễ
        lac_tay = 3.0 * b2 + 1.5 * math.sin(2 * math.pi * t / D_L + 1.0) + 1.5 * run
        W = dg(d, "bone43", -80.0 + lac_tay, W)
        W = dg(d, "bone44", -93.0 + 1.6 * lac_tay, W)
        W = dg(d, "bone45", -104.0 + 2.2 * lac_tay, W)
        dat(P, d)
        # lửa nhỏ, rũ ra sau; thở dài thì lụi
        lua(P, 0.70 + 0.14 * max(0.0, b) + 0.10 * min(0.0, b), 34.0 - 6.0 * b)
        # áo choàng sụp (rủ thẳng), đung đưa chậm theo thở
        ao(P, t, lambda x: AO_L + 0.3 * tho(x) + 0.08 * math.sin(2 * math.pi * x / D_L), lag=0.06)
        for i, bb in enumerate(DA):
            P.move(bb, 6.0 * i - 10.0, DA_L - 6.0 * i + 5.0 * tho(t - 0.1 * i))
        hien_theo_ho(sk, P, "idle_01", 0.0, mat=0.55 + 0.12 * max(0.0, b2) + 0.22 * min(0.0, b2))

    out.append(Clip("lose", D_L, lose, loop=True))
    print(f"  win: cắm chuôi {G_C.round(1)}, kiếm {GK_C:.1f}°, bàn tay {G9_C:.1f}° | lose: chuôi {G_L.round(1)}, kiếm {GK_L:.1f}°")
    return out


def phu_aura(sk, clips, fr, ten):
    """khung clip ten có phủ aura (như runtime) để soi / vẽ chân dung."""
    if ten == "aura":
        return fr
    au = [c for c in clips if c.ten == "aura"]
    return hoat.phu_aura(fr, nuong(sk, au[0]), sk) if au else fr


# ---------------------------------------------------------------- nướng (góc liền mạch) + chạy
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


SPAN = 6.0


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
    if a and a[0] == "bo_cuc":                # hình bố cục: khung 0 idle nền trắng (ảnh mẫu tỉ lệ cho concept dạng khác)
        fr = nuong(sk, [x for x in clips if x.ten == "idle"][0])
        ve = soi.Ve(sk)
        Bx = soi._union([ve.bao(fr[0])], 0.10)
        sc_ = float(a[2]) if len(a) > 2 else 1.0
        im = ve.ve(fr[0], Bx, sc_, bg=(255, 255, 255), ss=2).convert("RGB")
        os.makedirs(os.path.dirname(a[1]), exist_ok=True)
        im.save(a[1])
        json.dump(dict(box=list(Bx), scale=sc_, ti_le=TI_LE), open(a[1][:-4] + ".json", "w"), indent=1)   # px = ((X − x0)·sc, (y1 − Y)·sc)
        print(a[1], im.size)
        return
    if a and a[0] == "soi":
        c = [x for x in clips if x.ten == a[1]][0]
        fr = phu_aura(sk, clips, nuong(sk, c), c.ten)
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
    xuat.xuat_het(sk, clips, RA, TEN, ("Kỵ sĩ non dạng 1 (ky_nguyen_non)" if NON else "Kỵ sĩ cổ đại bị nguyền (ky_nguyen)") + ": tướng 8 đảo Kim"
                  + (" — DA GỐC, chỉ để soi clip" if GOC else "") + (" — DA TẠM DẠNG 2" if NON and not DA_NON else ""),
                  frames=frames, dang=1, so_dang=1, dung_yen=("cast", "skill"), lao=(), far=(), cao=info["cao"], ma_goc=None,
                  tol={"rotate": 0.08, "translate": 0.2, "scale": 0.002}, khop_idle=0.2, span=SPAN,
                  impact={"attack": (0.05, 0.28, 0.07), "skill": (0.26, 1.2, 0.22, "#b6ff7a30")})
    # chân dung: xuat_het bỏ mọi slot có xương chạy trong `aura` → mất lửa trên mũ + lửa sau gáy. Vẽ lại đủ cả con ở khung 0 idle có phủ aura
    soi.chan_dung(soi.Ve(sk), phu_aura(sk, clips, frames["idle"], "idle")[0], os.path.join(RA, "chan_dung.png"))


if __name__ == "__main__":
    main(sys.argv[1:])

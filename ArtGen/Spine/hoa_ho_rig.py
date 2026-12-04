# -*- coding: utf-8 -*-
"""Hổ lửa đảo Hỏa (hoa_ho; tướng thứ 9 đảo Hỏa, suất hoa_tinh): hình của mình chạy trên ĐÚNG rig của con gốc monster_3645.
Ghi chú: inbox/hoa_ho_ghichu.md. Cách làm như giac_moc_rig.py (skill pokiclash-spine-rig mục 00):
- XƯƠNG: đủ mọi xương của họ, đúng cha – con, đúng biến đổi riêng ở dáng gốc; thêm `move` (cha của mọi thứ), `mieng` (miệng: chỗ
  phát sóng gầm của chiêu mana), `vuot` (bàn chân trước XA, cái chân duỗi về phía đối thủ: chỗ vả của đòn thường).
- MẢNH: mỗi part của họ một ảnh lắp vào NGUYÊN lưới của họ (đỉnh, tam giác, uv, trọng số). BỎ: sừng `P_jiao`, khuyên `P_tiehuan`,
  chuông `P_lingdang` (người dùng dặn bỏ sừng, bỏ chuông). HH_GOC=1: dùng ảnh part GỐC (chỉ để dựng và soi clip trong máy, không
  đưa vào game); không đặt: ảnh của mình ở inbox/hoa_ho_1/manh/part/<vùng>.png.
- CHUYỂN ĐỘNG: mẫu khung của họ (scan/sample.json, trường `l` = biến đổi riêng đã áp IK, 30 khung/giây) → lệch so với dáng gốc; clip
  của mình = co giãn giờ một clip nguồn + kênh riêng (dời `move`, lật, độ đậm):
    idle = idle_01, walk = run_01, hit = hit_01, die = die_01 (như họ);
    attack = skill_01_1 (vả): giơ chân trước, GHÌM một nhịp, vả xuống, khựng, về;
    cast   = skill_03 (gồng, ngửa đầu hét): gồng thấp, ngửa đầu GẦM và giữ rung, về;
    skill  = skill_04: thu người, bật tới và biến mất; 12 lượt lướt qua đối thủ (dáng vồ duỗi dài, đổi chiều mỗi lượt); hiện lại ở chỗ cũ
             bằng đoạn đáp của họ; vụ nổ ở đối thủ lúc đáp xong;
    appear = đoạn đáp của skill_04: nhảy từ sau vào sàn;
    win    = (2026-12-04, thang_thua/DAC_TA.md) skill_02 (chồm, cào, đập: cham_dat) nối skill_03 (cúi lấy đà, ngửa gầm: gam), lửa bùng, đuôi dựng / quất;
    lose   = dáng phục đầu gục của stun_01, mồm ngậm, tai cụp, đuôi rũ, lửa lụi, thở dài (thân lún, chân giải lại IK của họ), sụt sịt.
    Dựng / ghép / kiểm hai clip này: hoa_ho_thang_thua.py.
Xương, lưới và chuyển động gốc là của nhà phát hành game gốc; hình là của mình. Dùng nội bộ, không đăng công khai.

    py -3 -I ArtGen/Spine/quai/khoa.py nang -- py -3 -I ArtGen/Spine/hoa_ho_rig.py        → inbox/hoa_ho_1/rig/ (HH_GOC=1: rig_goc/)
    py -3 -I ArtGen/Spine/hoa_ho_rig.py soi <clip> <giây,giây,...|n=12|t0:t1:n> [tỉ lệ]   → soi_<clip>.png (khung lớn nền xám)
"""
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
from quai import anh, luoi, trongso, khung, hoat, xuat, soi  # noqa: E402
from quai.hoat import Clip  # noqa: E402
import hoa_ho as G  # noqa: E402

GOC = os.environ.get("HH_GOC") == "1"
# HH_DANG=non: DẠNG 1 (hổ con, "Viêm Hổ Nhi"): cùng xương, cùng lưới, cùng clip, cùng da với dạng 2; khác: đầu to (xương đầu bone5 phóng
# K_DAU), mắt tròn to (MAT_NON), không dải mày đè mắt, không nanh dài, không vòng vàng cổ chân, ít cụm mây lửa (BO_NON), lửa non màu cam lõi vàng (doi_lua).
# HH_DANG=chibi: dạng 1 VẼ RIÊNG (hoa_ho_chibi.py; người dùng chê bản `non` ghép từ da dạng 2): xương và clip như `non`, tỉ lệ đầu 2, chân 0,68,
# đuôi 0,6; mảnh là hình cắt từ concept chibi, lắp bằng hoa_ho_chibi.lap.
CHIBI = os.environ.get("HH_DANG") == "chibi" and not GOC
NON = (os.environ.get("HH_DANG") == "non" or CHIBI) and not GOC
TEN_RIG = "hoa_ho_non" if NON else "hoa_ho_1"
K_DAU = float(os.environ.get("HH_KDAU", "2.0" if CHIBI else "1.4"))
# tỉ lệ chibi (thử 2026-11-14 tối, người dùng: "hổ con xấu quá, gen lại chibi hơn"): HH_CHAN = tỉ lệ chân SAU (vd 0,7; chân trước tính theo
# để bốn bàn chân cùng chạm đất, cả con hạ xuống bằng xương `all`), HH_DUOI = tỉ lệ đuôi (xương gốc đuôi bone8). Không đặt: như cũ.
K_CHAN = float(os.environ.get("HH_CHAN", "0.68" if CHIBI else "1"))
K_DUOI = float(os.environ.get("HH_DUOI", "0.6" if CHIBI else "1"))
CHAN_GOC = {"bone33": 388.0, "bone18": 385.0, "bone43": 459.0, "bone26": 527.0}   # xương đùi: độ cao khớp háng / vai trên mặt đất (dáng gốc)
MAT_NON = [float(x) for x in os.environ.get("HH_MAT", "298,765,45").split(",")]   # mắt tròn dạng 1: tâm x, y và bán kính (đơn vị rig, dáng gốc)
MANH_NON = os.path.join(HERE, "inbox", "hoa_ho_non", "manh", "part")
BO_NON = tuple(f"jiaphuan_0{i}" for i in range(1, 7)) + ("liaoya_01", "liaoya_02", "P_meimao_01") + tuple(
    x for x in os.environ.get("HH_BO", "").split(",") if x)
D_PX = float(os.environ.get("HH_DPX", "0.5" if GOC else "0.6"))        # pixel ảnh atlas cho mỗi đơn vị rig (con cao ~1000 đơn vị)
BO_SLOT = ("shadow", "wangge", "P_jiao", "P_tiehuan", "P_lingdang") + (() if GOC else ("P_L_huxu", "P_R_huxu")) + (BO_NON if NON else ())
THIEU = os.environ.get("HH_THIEU") == "1"           # part chưa có ảnh thì dùng hình tô phẳng của tờ hướng dẫn (giữ chỗ)
MAT = ("P_yanjing", "P_biyan")
MANH = os.path.join(G.BASE, "manh", "part")
TAN = 0.45
FPS = 30.0
N_LUOT = 6 if NON else 12                            # số lượt lướt qua đối thủ của chiêu cuối (dạng 1: 6 lượt)
LUOT = 0.1                                           # giây mỗi lượt = 3 khung mẫu: ẩn (đầu quãng) → HIỆN (giữa quãng) → ẩn (cuối quãng)
IMPACT = {"attack": (0.09, 0.5, 0.12), "cast": (0.14, 0.9, 0.2, "#ffd9a055"), "skill": (0.22, 1.0, 0.2, "#fff3c066")}
if NON:                                              # dạng 1: con nhỏ, cú trúng nhẹ hơn dạng 2
    IMPACT = {"attack": (0.07, 0.4, 0.1), "cast": (0.11, 0.7, 0.16, "#ffe2b044"), "skill": (0.18, 0.85, 0.18, "#fff3c055")}
SPAN = 6.0


# ---------------------------------------------------------------- nạp
def nap_goc():
    scan = G.scan()
    D = json.load(open(os.path.join(scan, "att_goc.json"), encoding="utf-8"))
    D0 = json.load(open(os.path.join(scan, "att_idle0.json"), encoding="utf-8"))
    I = json.load(open(os.path.join(scan, "info.json"), encoding="utf-8"))
    return D, D0, I, scan


def ti_le_atlas(D):
    """px ảnh vùng của họ cho mỗi đơn vị rig (đo trên lưới thân)."""
    _, imgs, _ = G.nap("att_goc.json")
    a = next(x for x in D["atts"] if x["slot"] == "P_shenti_01")
    im = imgs[a["region"]]
    U = np.array(a["uv"], float).reshape(-1, 2) * np.array([im.width, im.height])
    V = np.array(a["xy"], float).reshape(-1, 2)
    T = np.array(a["tris"]).reshape(-1, 3)

    def dt(P):
        e1, e2 = P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]
        return np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]).sum() / 2

    return float(math.sqrt(dt(U) / dt(V)))


def doi_lua(g):
    """lửa non: mọi điểm màu lửa (đỏ, cam; đủ đậm màu, không phải mực) xoay sắc +20° (đỏ → cam, cam → vàng), sáng hơn chút."""
    A = np.asarray(g.convert("RGBA")).astype(np.float32)
    hsv = np.asarray(Image.fromarray(A[..., :3].astype(np.uint8), "RGB").convert("HSV")).astype(np.float32)
    h, s, v = hsv[..., 0] * 360 / 255, hsv[..., 1] / 255, hsv[..., 2] / 255
    lua = ((h >= 345) | (h <= 40)) & (s > 0.45) & (v > 0.42)
    h2 = np.where(lua, (h + 20) % 360, h)
    v2 = np.where(lua, np.minimum(1.0, v * 1.06), v)
    out = np.dstack([h2 * 255 / 360, s * 255, v2 * 255]).clip(0, 255).astype(np.uint8)
    rgb = np.asarray(Image.fromarray(out, "HSV").convert("RGB"))
    return Image.fromarray(np.dstack([rgb, A[..., 3].astype(np.uint8)]), "RGBA")


def anh_part(a, a_tl):
    r = a["region"]
    pth = os.path.join(MANH, r + ".png")
    if NON and r in MAT:                              # mắt dạng 1: ảnh vuông vẽ bằng mã (hoa_ho_non.py mat), lưới là ô vuông MAT_NON
        g = Image.open(os.path.join(MANH_NON, r + ".png")).convert("RGBA")
        c = max(8, round(2 * MAT_NON[2] * D_PX * 1.5))
        return anh.loang_mau(g.convert("RGBa").resize((c, c), Image.LANCZOS).convert("RGBA"))
    rieng = NON and os.path.exists(os.path.join(MANH_NON, r + ".png"))     # mảnh vẽ riêng cho dạng 1 (đã đúng màu, không đổi sắc)
    if rieng:
        pth = os.path.join(MANH_NON, r + ".png")
    if GOC:
        g = G.part_goc(a)
        kq = D_PX / a_tl
    elif os.path.exists(pth):
        import hoa_ho_manh as M
        g = Image.open(pth).convert("RGBA")
        kq = D_PX / (a_tl * M.zs()[r])
    elif THIEU:
        import hoa_ho_manh as M
        im_, m = M.thiet_ke(r, 2.0)
        g = Image.fromarray(np.dstack([im_, np.where(m, 255, 0).astype(np.uint8)]), "RGBA")
        kq = D_PX / (a_tl * 2.0)
    else:
        raise SystemExit("thiếu ảnh part " + pth + " (HH_GOC=1: da gốc; HH_THIEU=1: giữ chỗ bằng hình tô phẳng)")
    if NON and not rieng and not r.startswith(("P_zui", "P_ya", "P_yanjing", "P_biyan")):
        g = doi_lua(g)
    g = g.convert("RGBa").resize((max(2, round(g.width * kq)), max(2, round(g.height * kq))), Image.LANCZOS).convert("RGBA")
    return anh.loang_mau(g)


def gan_nguyen(sk, slot, anh_ten, att, ten, Wc):
    im = sk.images[anh_ten]
    L = luoi.Luoi(np.array(att["uv"], float).reshape(-1, 2) * np.array([im.width, im.height]), np.array(att["tris"]).reshape(-1, 3),
                  att["hull"], att["hull"], im.width, im.height, ten=slot)
    V = np.array(att["xy"], float).reshape(-1, 2)
    sk.luoi_gan(slot, anh_ten, L, trongso.cung(L.n, "move"), the_gioi=V)
    if att.get("w"):
        rows = []
        for p, ws in zip(V, att["w"]):
            row = [(ten[k], *[float(v) for v in (np.linalg.inv(Wc[ten[k]]) @ np.array([p[0], p[1], 1.0]))[:2]], float(w)) for k, w in ws if w > 0.002]
            tot = sum(r[3] for r in row) or 1.0
            rows.append([(n, x, y, w / tot) for n, x, y, w in row])
    else:
        b = ten[att["bone"]] if isinstance(att["bone"], int) else att["bone"]
        rows = [[(b, *[float(v) for v in (np.linalg.inv(Wc[b]) @ np.array([p[0], p[1], 1.0]))[:2]], 1.0)] for p in V]
    sk.atts[slot][anh_ten]["verts"] = rows
    return L


def _goc(M):
    return math.degrees(math.atan2(M[1, 0], M[0, 0]))


def dung():
    D, D0, I, scan = nap_goc()
    IB = I["bones"]
    ten = [b["name"] for b in IB]
    assert ten == [b["name"] for b in D["bones"]]
    a_tl = ti_le_atlas(D)
    sk = khung.Sk(TEN_RIG)
    sk.xuong("root")
    sk.xuong("move", "root")
    Wc = {b["name"]: np.array([[b["a"], b["b"], b["x"]], [b["c"], b["d"], b["y"]], [0.0, 0.0, 1.0]]) for b in D["bones"]}
    goc0 = {}
    for b in IB:
        if b["name"] == "root":
            continue
        cha = ten[b["parent"]]
        g = [b["x"], b["y"], b["rot"], b["sx"], b["sy"]]
        if b["inherit"]:                              # không thừa hưởng xoay của cha: góc riêng tính từ ma trận thế giới
            g[2] = _goc(Wc[b["name"]]) - _goc(Wc[cha])
        goc0[b["name"]] = g
        kd = K_DAU if NON and b["name"] == "bone5" else 1.0
        if NON and K_CHAN < 1 and b["name"] in CHAN_GOC:
            kd = 1 - (1 - K_CHAN) * CHAN_GOC["bone33"] / CHAN_GOC[b["name"]]
        if NON and K_CHAN < 1 and b["name"] == "all":
            g[1] -= (1 - K_CHAN) * CHAN_GOC["bone33"]
        if NON and b["name"] == "bone8":
            kd = K_DUOI
        sk.xuong(b["name"], "move" if cha == "root" else cha, g[0], g[1], goc=g[2], dai=b["len"], sx=g[3] * kd, sy=g[4] * kd)
    by = {a["slot"]: a for a in D["atts"]}
    slots = [s["name"] for s in I["slots"] if s["name"] not in BO_SLOT and s["name"] in by and by[s["name"]].get("region")]
    tong = [0, 0]
    for s in ([] if CHIBI else slots):
        a = by[s]
        r = a["region"]
        if NON and s in MAT:                          # mắt tròn to: lưới là một ô vuông bám xương đầu (mắt mở và mắt nhắm cùng ô)
            cx, cy, rr = MAT_NON
            a = dict(a, uv=[0, 0, 1, 0, 1, 1, 0, 1], xy=[cx - rr, cy + rr, cx + rr, cy + rr, cx + rr, cy - rr, cx - rr, cy - rr],
                     tris=[0, 1, 2, 0, 2, 3], hull=4, w=[[[ten.index("bone5"), 1]]] * 4)
        sk.slot(s, "move", r, an=(s == "P_biyan"))
        if r not in sk.images:
            sk.anh(r, anh_part(a, a_tl))
        L = gan_nguyen(sk, s, r, a, ten, Wc)
        tong[0] += L.n
        tong[1] += len(L.tris)

    def xuong_nang(slot):
        nang = {}
        for ws in by[slot].get("w") or []:
            for k, w in ws:
                nang[ten[k]] = nang.get(ten[k], 0.0) + w
        return max(nang, key=nang.get) if nang else ten[by[slot]["bone"]]

    def them(ten_x, slot, cho):
        xg = xuong_nang(slot)
        lp = np.linalg.solve(Wc[xg], np.array([cho[0], cho[1], 1.0]))
        sk.xuong(ten_x, xg, float(lp[0]), float(lp[1]), goc=-_goc(Wc[xg]))
        return xg

    Vz = np.array(by["P_zui"]["xy"], float).reshape(-1, 2)
    xg_m = them("mieng", "P_tou", (Vz[:, 0].max(), Vz[:, 1].mean()))
    Vj = np.array(by["P_L_jiao"]["xy"], float).reshape(-1, 2)
    xg_v = them("vuot", "P_L_jiao", (Vj[:, 0].max(), Vj[:, 1].min()))
    dat_y = min(np.array(by[s]["xy"], float).reshape(-1, 2)[:, 1].min() for s in slots if "jiao" in s)
    for e, m in (("trung", "khung trúng"), ("va", "attack: bàn chân vả xuống"), ("tu", "cast: bắt đầu gồng"), ("gam", "cast: há miệng gầm"),
                 ("het_gam", "cast: hết gầm"), ("bien_mat", "skill: bật tới và biến mất"), ("chem", "skill: một lượt lướt qua đối thủ"),
                 ("hien", "skill: hiện lại ở chỗ cũ"), ("no", "skill: vụ nổ ở đối thủ"), ("dap_dat", "appear: đáp xuống sàn"),
                 ("cham_dat", "win: hai chân trước đập xuống đất")):
        sk.su_kien(e, m)
    info = dict(scan=scan, IB=IB, ten=ten, goc0=goc0, slots=[s["name"] for s in I["slots"]], dat_y=dat_y)
    if CHIBI:
        import hoa_ho_chibi as C
        P0 = hoat.nuong(sk, lam_clip(sk, info)[1])[0]
        tong = C.lap(sk, by, ten, Wc, P0, D_PX, luoi, anh)
    print(f"{len(sk.bones)} xương, {len(sk.slots)} slot, {tong[0]} đỉnh, {tong[1]} tam giác" + ("" if CHIBI else " (lưới của họ)") +
          f"; atlas của họ {a_tl:.3f} px / đơn vị; mặt đất y = {dat_y:.1f}; miệng trên {xg_m}, vuốt trên {xg_v}")
    return sk, info


# ---------------------------------------------------------------- chuyển động
def chuyen_dong(sk, info):
    S = json.load(open(os.path.join(info["scan"], "sample.json"), encoding="utf-8"))
    IB, ten, goc0 = info["IB"], info["ten"], info["goc0"]
    ids = [i for i, n in enumerate(ten) if n in sk.bi and n != "root"]
    si = {n: i for i, n in enumerate(info["slots"])}
    out = {}
    ref = None
    for clip in ["idle_01"] + [c for c in S if c != "idle_01"]:
        fr = S[clip]["frames"]
        L = np.array([F["l"] for F in fr], float)                     # (khung, xương, 7): x, y, xoay, tỉ lệ x, y, xô
        Wm = np.array([F["m"] for F in fr], float)                    # (khung, xương, 4): a, b, c, d thế giới
        res = {}
        for i in ids:
            g = goc0[ten[i]]
            rot = L[:, i, 2]
            if IB[i]["inherit"]:
                p = IB[i]["parent"]
                rot = np.degrees(np.arctan2(Wm[:, i, 2], Wm[:, i, 0]) - np.arctan2(Wm[:, p, 2], Wm[:, p, 0]))
            A = np.stack([rot - g[2], L[:, i, 0] - g[0], L[:, i, 1] - g[1], L[:, i, 3] / (g[3] or 1.0), L[:, i, 4] / (g[4] or 1.0)], 1)
            A[:, 0] = np.degrees(np.unwrap(np.radians(A[:, 0])))
            # khung ĐẦU của mọi clip về cùng vòng với khung đầu idle (pha hai clip không quay thừa một vòng)
            moc = ref[ten[i]][0, 0] if ref is not None and ten[i] in ref else 0.0
            A[:, 0] -= 360.0 * round((A[0, 0] - moc) / 360.0)
            res[ten[i]] = A
        if ref is None:
            ref = res
        hien = np.array([F["a"][si["P_shenti_01"]] for F in fr], float)
        nham = np.array([1.0 if F["n"][si["P_biyan"]] else 0.0 for F in fr])
        out[clip] = (float(S[clip]["dur"]), res, hien, nham)
    return out


def ease(u, k="io"):
    u = min(1.0, max(0.0, u))
    if k == "io":
        return u * u * (3 - 2 * u)
    if k == "out":
        return 1 - (1 - u) ** 2
    if k == "in":
        return u * u
    return u


def tmap(t, moc):
    """ánh xạ giờ từng đoạn: moc = [(t, tau[, kiểu])...]; kiểu áp cho đoạn KẾT THÚC ở mốc đó."""
    if t <= moc[0][0]:
        return moc[0][1]
    for a, b in zip(moc, moc[1:]):
        if t <= b[0]:
            u = (t - a[0]) / max(1e-9, b[0] - a[0])
            return a[1] + (b[1] - a[1]) * ease(u, b[2] if len(b) > 2 else "lin")
    return moc[-1][1]


# giờ của mình → giờ clip nguồn
M_ATTACK = [(0.0, 0.0), (0.30, 0.31, "io"), (0.44, 0.335, "lin"), (0.52, 0.45, "in"), (0.74, 0.62, "out"), (1.20, 1.133, "io")]
M_CAST = [(0.0, 0.0), (0.42, 0.36, "io"), (0.70, 0.73, "in"), (1.45, 1.27, "lin"), (2.10, 2.0, "io")]
T_BIEN = 16 / 30.0                                        # skill: giờ (của mình) biến mất hẳn
T_LUOT0 = 19 / 30.0                                       # lượt lướt đầu
T_HIEN = T_LUOT0 + N_LUOT * LUOT + 5 / 30.0              # hiện lại ở chỗ cũ
M_SKILL_A = [(0.0, 0.0), (0.36, 0.35, "io"), (T_BIEN, 0.53, "in")]
M_SKILL_B = [(T_HIEN, 0.97), (T_HIEN + 0.93, 1.9, "lin")]
D_SKILL = T_HIEN + 0.93
TAU_VO = 1.04                                        # dáng vồ duỗi dài của skill_04 (dùng cho các lượt lướt)
M_APPEAR = [(0.0, 0.97), (0.93, 1.9, "lin")]


def lam_clip(sk, info, cao=1000.0):
    CD = chuyen_dong(sk, info)

    def dat(P, goc, tau, lap=False):
        dur, R, hien, nham = CD[goc]
        n = len(hien)
        tq = tau % dur if lap else min(max(tau, 0.0), dur)
        x = tq * FPS
        i0 = min(int(x), n - 1)
        i1 = min(i0 + 1, n - 1)
        w = x - i0
        for b, A in R.items():
            v = A[i0] * (1 - w) + A[i1] * w
            if abs(v[0]) > 1e-4:
                P.rot(b, float(v[0]))
            if abs(v[1]) > 1e-4 or abs(v[2]) > 1e-4:
                P.move(b, float(v[1]), float(v[2]))
            if abs(v[3] - 1) > 1e-5 or abs(v[4] - 1) > 1e-5:
                P.scale(b, float(v[3]), float(v[4]))
        k = i0 if w < 0.5 else i1
        P.alpha["P_biyan"] = float(nham[k])
        P.alpha["P_yanjing"] = 1.0 - float(nham[k])
        return float(hien[i0] * (1 - w) + hien[i1] * w)

    def dam(P, a):
        if a < 0.999:
            for sl in sk.slots:
                P.alpha[sl["name"]] = a * P.alpha.get(sl["name"], sl["alpha"])

    def rung(t, t0, t1, bien):
        if t0 <= t <= t1:
            k = int((t - t0) * FPS) // 2
            return bien * (1 if k % 2 == 0 else -1) * min(1.0, (t1 - t) / 0.12)
        return 0.0

    def f_idle(t, P):
        dat(P, "idle_01", t, True)

    # xương của bốn chân (đùi và mọi xương con): bản chibi cho chân bước NGẮN hơn ở clip chạy
    cha = {b["name"]: info["ten"][b["parent"]] for b in info["IB"] if b["name"] != "root"}
    chan_x = set()
    for b in cha:
        x = b
        while x in cha:
            if x in CHAN_GOC:
                chan_x.add(b)
                break
            x = cha[x]
    K_BUOC = float(os.environ.get("HH_BUOC", "0.5"))

    nho_walk = {}

    def f_walk(t, P):
        dat(P, "run_01", t, True)
        if CHIBI:
            # bản chibi: thân nhún quanh DÁNG ĐỨNG idle (khung 0) với K_BUOC lần dao động của run_01 (lệch so với dáng trung bình của vòng
            # chạy); chân do IK lo (hoa_ho_chibi.ik: bước tự viết, bàn chân bám đất). Dịu về dáng gốc của rig (bản trước) thì cả thân hạ
            # thấp hơn dáng đứng, chân có độ dài cố định phải gập gục xuống.
            if not nho_walk:
                dur = CD["run_01"][0]
                n = int(round(dur * FPS))
                tong = {}
                for k in range(n):
                    Q = khung.Pose()
                    dat(Q, "run_01", k / FPS, True)
                    for b, g in Q.t.items():
                        s = tong.setdefault(b, [0.0] * 5)
                        for q in range(5):
                            s[q] += g[q] / n
                    for b in tong:
                        if b not in Q.t:
                            tong[b][3] += 1.0 / n
                            tong[b][4] += 1.0 / n
                Q0 = khung.Pose()
                dat(Q0, "idle_01", 0.0, True)
                nho_walk["tb"], nho_walk["idle"] = tong, Q0.t
            tb, i0 = nho_walk["tb"], nho_walk["idle"]
            moi = {}
            for b in set(P.t) | set(tb) | set(i0):
                if b == "move":
                    continue
                g = P.t.get(b, [0.0, 0.0, 0.0, 1.0, 1.0])
                m = tb.get(b, [0.0, 0.0, 0.0, 1.0, 1.0])
                z = i0.get(b, [0.0, 0.0, 0.0, 1.0, 1.0])
                moi[b] = [z[0] + K_BUOC * (g[0] - m[0]), z[1] + K_BUOC * (g[1] - m[1]), z[2] + K_BUOC * (g[2] - m[2]),
                          z[3] * (1 + K_BUOC * (g[3] / (m[3] or 1.0) - 1)), z[4] * (1 + K_BUOC * (g[4] / (m[4] or 1.0) - 1))]
            mv = P.t.get("move")
            P.t.clear()
            P.t.update(moi)
            if mv:
                P.t["move"] = mv

    def f_hit(t, P):
        dat(P, "hit_01", t)

    def f_die(t, P):
        d = CD["die_01"][0]
        dat(P, "die_01", t)
        dam(P, float(np.clip(1.0 - (t - d) / (TAN - 0.1), 0.0, 1.0)))

    def f_attack(t, P):
        dat(P, "skill_01_1", tmap(t, M_ATTACK))
        # dộng nhẹ cả thân lúc bàn chân vả xuống
        k = math.exp(-((t - 0.54) / 0.05) ** 2)
        P.scale("move", 1 + 0.03 * k, 1 - 0.035 * k)
        P.move("move", rung(t, 0.52, 0.70, 5.0), 0.0)

    def f_cast(t, P):
        dat(P, "skill_03", tmap(t, M_CAST))
        g = hoat.bao(t, 0.70, 1.45, 0.06, 0.15) if hasattr(hoat, "bao") else 0.0
        P.move("move", rung(t, 0.70, 1.45, 6.0), 0.0)
        P.scale("move", 1 + 0.025 * g, 1 + 0.035 * g)

    def f_skill(t, P):
        # Mọi lần ẩn / hiện rơi đúng khung mẫu (30 khung/giây): runtime nội suy thẳng giữa hai khoá nên lật ngang (tỉ lệ x đổi dấu) chỉ được
        # xảy ra giữa HAI khung ẩn, không thì lộ một vạch mỏng lúc tỉ lệ đi qua 0 (soi runtime thật 2026-11-14).
        i = int(round(t * FPS))
        i_b, i_l, i_h = int(round(T_BIEN * FPS)), int(round(T_LUOT0 * FPS)), int(round(T_HIEN * FPS))
        if i < i_h and i >= i_b - 0:
            j = i - i_l
            if 0 <= j < 3 * N_LUOT:
                k, ph = divmod(j, 3)
                dat(P, "skill_04", TAU_VO)
                # lượt chẵn lướt sang phải (xuyên qua đối thủ), lượt lẻ lật lại lướt ngược về; lệch cao thấp, nghiêng mỗi lượt
                sg = 1.0 if k % 2 == 0 else -1.0
                x = (1.55 + sg * (ph / 2.0 - 0.5) * 1.7) * cao
                y = (0.10 + 0.16 * math.sin(k * 2.1)) * cao
                P.move("move", x, y)
                P.rot("move", sg * 9.0 * math.sin(k * 1.3 + 0.5))
                P.scale("move", sg * 1.12, 0.92)
                dam(P, 1.0 if ph == 1 else 0.0)
            elif j < 0:                                               # vừa tan: giữ dáng và chỗ cuối cú bật
                dat(P, "skill_04", 0.53)
                P.move("move", 0.55 * cao, 0.0)
                dam(P, 0.0)
            else:                                                     # hết lượt: chờ ở chỗ cũ, ẩn
                dat(P, "skill_04", M_SKILL_B[0][1])
                dam(P, 0.0)
        elif i < i_b:
            dat(P, "skill_04", tmap(t, M_SKILL_A))
            u = ease((t - 0.36) / (T_BIEN - 0.36), "in") if t > 0.36 else 0.0
            P.move("move", 0.55 * cao * u, 0.0)                       # bật tới trước khi tan
            dam(P, 1.0 if i < i_b - 1 else 0.5)
        else:
            dat(P, "skill_04", tmap(t, M_SKILL_B))
            dam(P, min(1.0, (i - i_h + 1) / 2.0))

    def f_appear(t, P):
        i = int(round(t * FPS))
        dat(P, "skill_04", tmap(t, M_APPEAR))
        u = ease(t / 0.30, "out")
        P.move("move", -0.85 * cao * (1 - u), 0.30 * cao * math.sin(math.pi * min(1.0, t / 0.30)) * (1 - u * 0.5))
        dam(P, min(1.0, i / 2.0))

    # ------------------------------------------------------------ thắng / thua (2026-12-04, ArtGen/Spine/thang_thua/DAC_TA.md)
    # win  (lặp 2,5 s): nén lấy đà → chồm đứng hai chân sau, hai vuốt trước cào không khí (skill_02 của họ, chậm lại ở dáng chồm) → đập
    #      hai chân trước xuống (cham_dat) → cúi đầu lấy đà rồi ngửa cổ GẦM (skill_03, gam), lửa bùng to, đuôi quất → về dáng đứng.
    #      Đuôi lúc chồm lấy của idle (đuôi skill_02 quét ngang quá xa: hình vượt 1,6 lần chiều cao).
    # lose (lặp 2,8 s): dáng phục thấp đầu gục của stun_01, mắt nhắm, mồm ngậm, tai cụp, đuôi cụp quặp xuống giữa chân, lửa lụi nhỏ; thở
    #      dài một hơi (hít: ngực, đầu nhấc lên, lửa nhích lên; xẹp: thân lún sâu, chân gập theo IK, lửa lụi), sụt sịt hai cái.
    # Thân dời thì chân của họ (IK) và các cụm lửa gắn thẳng `all` (ràng buộc theo vị trí / khoá tay theo thân) phải tính lại: giu_chan, theo.
    Z5 = [0.0, 0.0, 0.0, 1.0, 1.0]
    TT_DUOI = [f"bone{i}" for i in range(8, 18)]
    cha_x = {b["name"]: b["parent"] for b in sk.bones}

    def to_tien(b):
        while b:
            yield b
            b = cha_x[b]

    loi = set()
    for b in ("bone5", "bone57", "bone17", "bone25", "bone36", "bone32", "bone68"):
        loi.update(to_tien(b))
    lua = set()
    for sl, d in sk.atts.items():
        if sl.startswith("P_maofa") or sl == "c_bom":
            for spec in d.values():
                for row in spec.get("verts") or []:
                    for q in row if isinstance(row, (list, tuple)) and row and isinstance(row[0], (list, tuple)) else []:
                        if q[3] > 0.05:
                            lua.add(q[0])
    lua -= loi
    LUA_GOC = sorted(b for b in lua if cha_x[b] not in lua)          # gốc các cụm lửa: phóng / co cả cụm quanh chỗ nó mọc
    IK_CHAN = [("bone43", "bone44", "L2"), ("bone45", "bone68", "L1"), ("bone33", "bone34", "L4"), ("bone35", "bone36", "L3"),
               ("bone26", "bone27", "R2"), ("bone28", None, "R1"), ("bone18", "bone19", "R4"), ("bone20", "bone21", "R3")]   # thứ tự như rig họ
    RB = (("bone119", "bone2", (82.92485, -31.60858)), ("bone92", "bone14", (30.34619, -41.41058)))   # ràng buộc vị trí của họ, mix 0,9
    W0r = sk.W0

    def gan_nhat(r):
        p = W0r[r][:2, 2]
        best = (1e18, None)
        for b in loi - {"root", "move", "all", "all2"}:
            A = W0r[b][:2, 2]
            L = sk.bones[sk.bi[b]]["length"]
            B = (W0r[b] @ np.array([L, 0.0, 1.0]))[:2]
            u = float(np.clip(np.dot(p - A, B - A) / max(1e-9, np.dot(B - A, B - A)), 0, 1))
            dd = float(np.hypot(*(A + u * (B - A) - p)))
            if dd < best[0]:
                best = (dd, b)
        return best[1]

    BAM = {r: gan_nhat(r) for r in ("bone120", "bone97", "bone184") if r in sk.bi}      # cụm lửa họ khoá tay theo thân

    def lay(goc, tau, lap=False):
        Q = khung.Pose()
        dat(Q, goc, tau, lap)
        return Q

    def tron(Pa, Pb, w):
        if w <= 0.0:
            return Pa.copy()
        if w >= 1.0:
            return Pb.copy()
        Q = khung.Pose()
        for b in set(Pa.t) | set(Pb.t):
            a, c = Pa.t.get(b, Z5), Pb.t.get(b, Z5)
            Q.t[b] = [a[q] + (c[q] - a[q]) * w for q in range(5)]
        Q.alpha = dict((Pb if w >= 0.5 else Pa).alpha)
        return Q

    def chep_xuong(Q, Src, ds, w=1.0):
        for b in ds:
            a, c = Q.t.get(b, Z5), Src.t.get(b, Z5)
            Q.t[b] = [a[q] + (c[q] - a[q]) * w for q in range(5)]

    def dui_cua(b):
        for x in to_tien(b):
            if x in CHAN_GOC:
                return x
        return None

    def k_dui(d):                                     # bản chân ngắn (chibi): cả chân co đều quanh khớp háng với hệ số này (như dung())
        return 1 - (1 - K_CHAN) * CHAN_GOC["bone33"] / CHAN_GOC[d] if NON and K_CHAN < 1 and d else 1.0

    DUI_IK = {a_: dui_cua(a_) for a_, b_, tg in IK_CHAN}

    def giu_chan(Q):
        """chân của họ: giải lại IK hai đoạn / một đoạn tới đích của họ (đích là con của `all`, không theo thân). Bản chân ngắn (chibi):
        đích của họ ứng với chân dài; ngang co về phía khớp háng cùng hệ số với chân, dọc chỉ nâng một khoảng cố định (lấy ở idle khung 0)
        → khung 0 ra đúng góc như idle, còn lúc thân hạ / nhổm thì bàn chân vẫn ở mặt đất của chibi (co quanh háng cả dọc thì chân lún
        xuống đất khi thân hạ)."""
        if NON and K_CHAN < 1 and "nang_y" not in nho_tt:
            W0_ = sk.the_gioi(nho_tt.get("i0") or lay("idle_01", 0.0, True))
            nho_tt["nang_y"] = {a_: (1 - k_dui(DUI_IK[a_])) * float(W0_[DUI_IK[a_]][1, 2] - W0_[tg][1, 2]) for a_, b_, tg in IK_CHAN}
        for a_, b_, tg in IK_CHAN:
            W = sk.the_gioi(Q)
            T = W[tg][:2, 2]
            d_ = DUI_IK[a_]
            kd = k_dui(d_)
            if kd != 1.0:
                H = W[d_][:2, 2]
                T = np.array([H[0] + kd * (T[0] - H[0]), T[1] + nho_tt["nang_y"][a_]])
            if b_:
                hoat.ik_hai_doan(sk, Q, a_, b_, T)
            else:
                d = T - W[a_][:2, 2]
                Q.rot(a_, ((math.degrees(math.atan2(d[1], d[0])) - khung.goc_mat(W[a_]) + 180.0) % 360.0) - 180.0)

    def theo(Q, Q0):
        """cụm lửa gắn `all`: dời theo chỗ thân / đuôi mới (ràng buộc vị trí 0,9 của họ; khoá tay: bám cứng xương gần nhất)."""
        W, W0 = sk.the_gioi(Q), sk.the_gioi(Q0)
        for con, dich, off in RB:
            if con not in sk.bi:
                continue
            o = np.array([off[0], off[1], 1.0])
            d = 0.9 * ((W[dich] @ o)[:2] - (W0[dich] @ o)[:2])
            dl = np.linalg.solve(W[cha_x[con]][:2, :2], d)
            Q.move(con, float(dl[0]), float(dl[1]))
        for con, f in BAM.items():
            M = W[f] @ np.linalg.inv(W0[f])
            p0 = W0[con][:2, 2]
            d = (M @ np.array([p0[0], p0[1], 1.0]))[:2] - p0
            dl = np.linalg.solve(W[cha_x[con]][:2, :2], d)
            Q.move(con, float(dl[0]), float(dl[1]))
            Q.rot(con, khung.goc_mat(M))

    def bum(t, t0, vao, ra_):
        """nhô 0 → 1 (lên trong `vao` giây tới đỉnh t0) → 0 (xuống trong `ra_` giây)."""
        if t <= t0 - vao or t >= t0 + ra_:
            return 0.0
        return ease((t - (t0 - vao)) / vao) if t < t0 else 1.0 - ease((t - t0) / ra_)

    def vao_p(P, Q):
        P.t.update({b: list(v) for b, v in Q.t.items()})
        P.alpha.update(Q.alpha)

    D_WIN = 2.5
    M_WIN_A = [(0.0, 0.0), (0.25, 0.20, "io"), (0.58, 0.50, "out"), (0.96, 0.70, "lin"), (1.10, 0.77, "lin"), (1.30, 0.97, "out")]
    M_WIN_B = [(1.12, 0.44), (1.40, 0.66, "out"), (1.95, 1.45, "lin"), (2.50, 2.0, "io")]
    T_CHAM, T_GAM = 1.10, 1.26
    DUOI_ALL = [b for b in sk.bi if any(x in TT_DUOI for x in to_tien(b))]
    nho_tt = {}

    DUOI_KIEU = [141.0, 117.0, 90.0, 70.0, 61.0, 80.0, 88.0, 80.0, 60.0, 41.0]       # góc thế giới đuôi dựng của block_01 @ 0,25 s

    def duoi_goc(Q, goc, w=1.0, san=None):
        """đặt đuôi theo góc THẾ GIỚI từng đốt (pha w với góc đang có); san: kẹp trên mặt đất (đốt chạm đất nằm dọc mặt đất)."""
        W = sk.the_gioi(Q)
        for i, b in enumerate(TT_DUOI):
            g = khung.goc_mat(W[b])
            a = goc[i]
            if san is not None:
                L = sk.bones[sk.bi[b]]["length"] * float(np.hypot(W[b][0, 0], W[b][1, 0]))
                y0 = float(W[b][1, 2])
                if y0 + L * math.sin(math.radians(a)) < san:
                    v = math.degrees(math.asin(float(np.clip((san - y0) / max(L, 1e-6), -1.0, 1.0))))
                    a = min((v, 180.0 - v), key=lambda x: abs(((x - a + 180.0) % 360.0) - 180.0))
            Q.rot(b, w * (((a - g + 180.0) % 360.0) - 180.0))
            sk.cap_nhat(W, TT_DUOI[i:], Q)

    def f_win(t, P):
        if "i0" not in nho_tt:
            nho_tt["i0"] = lay("idle_01", 0.0, True)
            W_ = sk.the_gioi(nho_tt["i0"])
            nho_tt["d0"] = [khung.goc_mat(W_[b]) for b in TT_DUOI]
        I0, DUOI_I0 = nho_tt["i0"], nho_tt["d0"]
        A = tron(I0, lay("skill_02", tmap(t, M_WIN_A)), ease(t / 0.12))
        if t > 1.12:
            Q0 = tron(A, lay("skill_03", tmap(t, M_WIN_B)), ease((t - 1.12) / 0.18))
        else:
            Q0 = A
        Q = Q0.copy()
        if CHIBI:                                                 # chibi chân ngắn: cú đập hạ thân sâu như con dài thì bụng bẹp sát đất (như nằm)
            nang = 75.0 * bum(t, T_CHAM + 0.02, 0.18, 0.30)
            if nang > 0:
                Q.move("bone", 0.0, nang)
        giu_chan(Q)                                               # lúc hoà hai clip nguồn: bàn chân vẫn đúng đích (không lún, không trượt)
        # đuôi lúc chồm: dựng đứng (góc THẾ GIỚI như block_01: thân chồm ngửa thì đuôi vẫn đứng, gọn, kiêu), trả dần về đuôi skill_03
        wd = ease(t / 0.30) * (1.0 - ease((t - 1.10) / 0.30))
        if wd > 0:
            duoi_goc(Q, [g + (4.0 + 6.0 * i / 9.0) * math.sin(2 * math.pi * (t / 0.62 - 0.06 * i)) for i, g in enumerate(DUOI_KIEU)], wd)
        wv = ease((t - 1.75) / 0.40)                              # cuối clip: đuôi về dáng idle khung 0 (đuôi skill_03 lúc thu quét ngang xa)
        if wv > 0:
            duoi_goc(Q, DUOI_I0, wv)
        # đuôi quất: sóng chạy từ gốc ra ngọn, mạnh sau cú đập và lúc gầm
        env = bum(t, 1.24, 0.12, 0.55)
        if env > 0:
            hoat.chuoi_song(Q, TT_DUOI, t, 0.46, np.linspace(4.0, 12.0, len(TT_DUOI)) * env, tre=0.045, ngon_dan=False)
        # hai vuốt trước cào không khí lúc chồm: vuốt xa rồi vuốt gần (bổ xuống – tới trước)
        Q.rot("bone43", -28.0 * bum(t, 0.70, 0.07, 0.16))
        Q.rot("bone44", -14.0 * bum(t, 0.71, 0.07, 0.16))
        Q.rot("bone26", -24.0 * bum(t, 0.86, 0.07, 0.14))
        Q.rot("bone27", -12.0 * bum(t, 0.87, 0.07, 0.14))
        # gầm: đầu rung nhẹ, lửa bùng to (và nhích lên một chút lúc đập)
        g = hoat.bao(t, 1.38, 1.95, 0.06, 0.15)
        Q.rot("bone5", rung(t, 1.38, 1.95, 1.4))
        kl = 1.0 + 0.10 * bum(t, 1.12, 0.05, 0.25) + 0.26 * hoat.bao(t, T_GAM, 2.05, 0.14, 0.35) + 0.035 * g * math.sin(2 * math.pi * 9.0 * t)
        for b in LUA_GOC:
            Q.scale(b, kl)
        theo(Q, Q0)
        # thân: vươn lúc bật lên, nén lúc đập xuống, rung lúc gầm
        ks = math.exp(-((t - 0.48) / 0.08) ** 2)
        kk = math.exp(-((t - T_CHAM - 0.02) / 0.055) ** 2)
        Q.scale("move", (1 - 0.02 * ks) * (1 + 0.05 * kk), (1 + 0.03 * ks) * (1 - 0.07 * kk))
        Q.move("move", rung(t, 1.38, 1.95, 4.0), 0.0)
        Q = tron(Q, I0, ease((t - (D_WIN - 0.16)) / 0.16))      # khép vòng: khung cuối = khung 0 idle
        vao_p(P, Q)

    D_LOSE = 2.8
    T_STUN = float(os.environ.get("HH_TT_STUN", "0.0"))
    K_GUC = 0.55 if NON else 1.0                                   # dạng 1 đầu to: gục thêm ít (cằm đã sát đất)
    # góc thế giới từng đốt đuôi: rũ thõng xuống sau mông, chạm đất thì nằm bẹp ra sau (kẹp trên mặt đất), ngọn cong móc lên
    # chibi: lưới đuôi chỉ bám bone8–bone11 (ngọn là đoạn dài theo bone11): rũ dốc sau mông, ngọn chếch ra sau, chỏm lửa chạm mặt đất
    DUOI_CUP = [float(x) for x in os.environ.get("HH_TT_DUOI", "-125,-125,-150,-175,-175,-175,-175,-175,-175,-175" if CHIBI else
                                                 "-150,-125,-105,-95,-95,-95,90,55,25,10").split(",")]
    N_DUOI = 3.0 if CHIBI else 9.0
    # mặt đất cho đuôi rũ: bản chibi đứng cao hơn (đáy bàn chân idle ở y ≈ 75 so với −25 của dạng 2: chân riêng đặt theo cổ chân của họ)
    Y_SAN = info["dat_y"] + 42.0 + (100.0 if CHIBI else 0.0)
    T_NHAM = (0.6, 2.5) if CHIBI else (1.0, 2.3)                  # nhắm mắt; mắt mở của chibi vẽ mày chau (nhìn như cáu), nên nhắm lâu hơn
    K_SUP = 0.5 if CHIBI else 1.0                                  # chibi chân ngắn: khuỵu nửa độ sâu của stun_01 (khuỵu hết thì bụng chạm đất, nhìn như nằm)

    def f_lose(t, P):
        if "i0" not in nho_tt:
            nho_tt["i0"] = lay("idle_01", 0.0, True)
        I0 = nho_tt["i0"]
        Q0 = tron(I0, lay("stun_01", T_STUN), K_SUP)
        Q = Q0.copy()
        chep_xuong(Q, I0, ("bone57", "bone79", "bone80", "bone81"))      # mồm ngậm
        S = tmap(t, [(0.0, 0.0), (0.45, 0.0), (1.10, 1.0, "io"), (1.70, -1.0, "io"), (1.95, -1.0), (2.65, 0.0, "io")])
        up, dn = max(S, 0.0), max(-S, 0.0)
        so = 2.5 * (bum(t, 2.20, 0.05, 0.10) + bum(t, 2.42, 0.05, 0.12))      # sụt sịt: hai cái hếch mũi nhanh
        Q.move("bone", 0.0, 14.0 * up - 26.0 * dn + 1.5 * so)
        Q.rot("bone3", 3.0 * up - 3.5 * dn)
        Q.rot("bone4", K_GUC * (-11.0 + 8.0 * up - 6.0 * dn))
        Q.rot("bone5", K_GUC * (-7.0 + 6.0 * up - 4.0 * dn) + so)
        # tai cụp ra sau
        for b, a in (("bone69", 34.0), ("bone70", 14.0), ("bone71", 10.0), ("bone75", 34.0), ("bone76", 14.0), ("bone77", 10.0)):
            Q.rot(b, a + 2.0 * math.sin(2 * math.pi * t / D_LOSE))
        # đuôi cụp, ngọn ve vẩy chậm
        duoi_goc(Q, [g + min(1.0, i / N_DUOI) * 4.0 * math.sin(2 * math.pi * (2 * t / D_LOSE - 0.04 * i)) for i, g in enumerate(DUOI_CUP)],
                 san=Y_SAN)
        # lửa lụi nhỏ, phập phồng theo hơi thở
        kl = 0.72 + 0.06 * up - 0.07 * dn + 0.015 * math.sin(2 * math.pi * 4 * t / D_LOSE)
        for b in LUA_GOC:
            Q.scale(b, kl)
        giu_chan(Q)
        theo(Q, Q0)
        Q.scale("move", 1.0 - 0.01 * up + 0.02 * dn, 1.0 + 0.025 * up - 0.035 * dn)
        nham_ = 1.0 if T_NHAM[0] <= t < T_NHAM[1] else 0.0
        Q.alpha["P_biyan"] = nham_
        Q.alpha["P_yanjing"] = 1.0 - nham_
        vao_p(P, Q)

    ev_skill = [(0.36, "bien_mat", "")] + [(round(T_LUOT0 + k * LUOT + 1 / 30.0, 3), "chem", str(k)) for k in range(N_LUOT)] + \
               [(round(T_HIEN, 3), "hien", ""), (round(T_HIEN + 0.30, 3), "no", ""), (round(T_HIEN + 0.30, 3), "trung", "")]
    clips = [
        Clip("appear", 0.93, f_appear, ev=[(0.27, "dap_dat", "")]),
        Clip("idle", CD["idle_01"][0], f_idle, loop=True),
        Clip("walk", CD["run_01"][0], f_walk, loop=True),
        Clip("attack", M_ATTACK[-1][0], f_attack, ev=[(0.50, "va", ""), (0.50, "trung", "")]),
        Clip("cast", M_CAST[-1][0], f_cast, ev=[(0.20, "tu", ""), (0.70, "gam", ""), (0.74, "trung", ""), (1.45, "het_gam", "")]),
        Clip("skill", D_SKILL, f_skill, ev=ev_skill, trung=T_HIEN + 0.30),
        Clip("hit", CD["hit_01"][0], f_hit),
        Clip("die", CD["die_01"][0] + TAN, f_die),
        Clip("win", D_WIN, f_win, loop=True, ev=[(T_CHAM, "cham_dat", ""), (T_GAM, "gam", "")]),
        Clip("lose", D_LOSE, f_lose, loop=True),
    ]
    if CHIBI and getattr(sk, "chan_chibi", None):     # bản chibi có xương chân riêng: đặt chân bằng IK sau khi hàm clip đã đặt thân
        import hoa_ho_chibi as C

        def boc(f, ten, dur):
            def g(t, P):
                f(t, P)
                C.ik(sk, P, t, ten, dur)
            return g

        for c in clips:
            c.fn = boc(c.fn, c.ten, c.dur)
    return clips


BO_CAO = ("c_duoi", "c_bom", "P_weiba_01", "P_weiba_02", "P_maofa_23", "P_maofa_23_01", "P_maofa_24", "P_maofa_03", "P_maofa_04")


def main(a):
    sk, info = dung()
    ve0 = soi.Ve(sk)
    P0 = khung.Pose() if hasattr(khung, "Pose") else None
    clips = lam_clip(sk, info)
    idle0 = hoat.nuong(sk, clips[1])[0]
    cao = soi.chieu_cao(ve0, idle0, BO_CAO) - info["dat_y"]
    clips = lam_clip(sk, info, cao)
    print(f"chiều cao thân (không tính đuôi, chỏm lửa) {cao:.0f}; skill dài {D_SKILL:.2f} s, hiện lại {T_HIEN:.2f}")
    ra = os.environ.get("HH_RA") or (os.path.join(HERE, "inbox", "hoa_ho_non", "rig_chibi" if CHIBI else "rig") if NON else os.path.join(G.BASE, "rig_goc" if GOC else "rig"))
    if a and a[0] == "soi":
        c = [x for x in clips if x.ten == a[1]][0]
        fr = hoat.nuong(sk, c)
        if ":" in a[2]:
            t0, t1, n = a[2].split(":")
            ts = list(np.linspace(float(t0), float(t1), int(n)))
        elif a[2].startswith("n="):
            ts = list(np.linspace(0, c.dur, int(a[2][2:])))
        else:
            ts = [float(x) for x in a[2].split(",")]
        Ps = [fr[min(len(fr) - 1, int(round(t * 30)))] for t in ts]
        Bx = soi._union([ve0.bao(P) for P in Ps], 0.04)
        sc = float(a[3]) if len(a) > 3 else 0.3
        ims = [ve0.ve(P, Bx, sc, bg=(150, 150, 150), ss=2).convert("RGB") for P in Ps]
        from PIL import ImageDraw
        cot = min(len(ims), 6)
        hang = (len(ims) + cot - 1) // cot
        out = Image.new("RGB", (ims[0].width * cot, ims[0].height * hang), (150, 150, 150))
        for i, im in enumerate(ims):
            ImageDraw.Draw(im).text((6, 4), f"{ts[i]:.2f}", fill=(255, 255, 255))
            out.paste(im, ((i % cot) * im.width, (i // cot) * im.height))
        os.makedirs(ra, exist_ok=True)
        pth = os.path.join(ra, f"soi_{a[1]}.png")
        out.save(pth)
        print(pth, out.size)
        return
    frames = {c.ten: hoat.nuong(sk, c) for c in clips}
    for c in clips:
        if c.ten in ("appear", "attack", "cast", "skill", "hit"):
            frames[c.ten] = [P.copy() for P in frames[c.ten]]
            hoat.khop_cuoi(frames[c.ten], frames["idle"][0], 0.2)
    xuat.xuat_het(sk, clips, ra, TEN_RIG, "Hổ lửa (hoa_ho): tướng thứ 9 đảo Hỏa" + (" — DA GỐC, chỉ để soi clip" if GOC else " — dạng 1 (hổ con)" if NON else ""),
                  frames=frames, dang=1 if NON else 2, so_dang=2, dung_yen=("cast",), lao=("skill",), ma_goc=None, khop_idle=0, cao=cao + info["dat_y"],
                  noi_them={}, impact=IMPACT, tol={"rotate": 0.08, "translate": 0.2, "scale": 0.0015}, dich_mb=0.6, tran_mb=1.0, span=SPAN)


if __name__ == "__main__":
    main(sys.argv[1:])

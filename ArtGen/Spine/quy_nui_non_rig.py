# -*- coding: utf-8 -*-
"""Sơn Viên NHI (dạng 1 mới của `phu_van`, tướng 5 đảo Thổ, ải 20; mã làm việc quy_nui_non; dạng 2 = quy_nui_1 trên rig 3612): hình của mình
chạy trên ĐÚNG rig của con gốc monster_3421 (golem đá sừng, game tham khảo). Ghi chú: inbox/quy_nui_non_ghichu.md.

- XƯƠNG: đủ xương của họ (FK; 4 IK chân đã được runtime nướng vào `l` của mẫu khung sample_goc.json; bỏ 4 đích IK + shadow), cả BỘ XƯƠNG
  RỜI thứ hai của họ (P_ci4 / P_tou2 / P_shoubi*: thân + đầu + vai + bắp tay; P_shouR5, P_shouL4: hai nắm đấm) dùng ở die (rã ra) và appear
  (ráp lại). Thêm `move` (game nắn cú lao), `kho` (khố, con bone3, đung đưa), `ham` (hàm dưới, con bone12), `ham2` (hàm của bộ rời),
  `mieng` (điểm phát VFX, con move; pha 2 lái).
- MẢNH (quy_nui_non_manh.py → inbox/quy_nui_non/manh/): con gốc là golem MẢNH CỨNG (mỗi part bám một xương) nên mảnh của mình cũng là mảnh
  cứng một xương, đặt đúng chỗ concept (concept vẽ trên hình con gốc khung 0 idle) và QUY VỀ DÁNG GỐC qua ma trận khung 0 idle (att_idle0).
  Bàn chân + cổ chân bám mềm như lưới tuiR3 / tuiL3 của họ (cẳng chân + bàn chân IK). Mỗi mảnh có bản sao `<tên>~2` trên xương rời (đặt
  như của họ: lệch tịnh tiến (0, −810,4) / (7,4, 746,9) / (29,7, 763,9) ở dáng gốc), bật / tắt theo đúng khung đổi hình của họ.
- THỨ TỰ VẼ: tay xa (bên phải người xem, tay L của họ) SAU thân như con gốc; trong một tay theo concept; đầu trước thân; tay gần trước hết.
- CHUYỂN ĐỘNG (pha 1): idle MỀM (khung 0 idle_01 + sóng lệch pha + trò ĐẤM NGỰC một tay + khịt), walk = run_01, hit = hit_01 (+ nhắm mắt,
  hé hàm), die = die_01 (rã ra như con gốc) + mờ, appear = die_01 CHẠY NGƯỢC (đống đá ráp lại thành Sơn Viên Nhi) + đấm ngực + gầm.
Xương, lưới và chuyển động gốc là của nhà phát hành game gốc; hình là của mình. Dùng nội bộ, không đăng công khai.

    py -3 -I ArtGen/Spine/quai/khoa.py nang -- py -3 -I ArtGen/Spine/quy_nui_non_rig.py      → inbox/quy_nui_non/rig/
    py -3 -I ArtGen/Spine/quy_nui_non_rig.py soi <clip> <giây,...|n=12|t0:t1:n> [tỉ lệ]       → rig/soi_<clip>.png
    py -3 -I ArtGen/Spine/quy_nui_non_rig.py kiem                                             đo góc nhảy, bước dời (khung nướng)
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "mo_xe"))
from quai import anh, khung, hoat, xuat, soi, luoi, trongso  # noqa: E402
from quai.hoat import Clip  # noqa: E402
from hoa_ho_rig import ease, _goc  # noqa: E402
from rong_cat_non_rig import trong_so_goc, lam_muot  # noqa: E402
import quy_nui_non_manh as QM  # noqa: E402

TEN_RIG = "quy_nui_non"
MON = "monster_3421"


def sxs():
    for p in [os.environ.get("SXS"), r"D:\Ripper\SwordxStaff", r"D:\RefAnimation\SwordxStaff", r"E:\Ripper\SwordxStaff"]:
        if p and os.path.isdir(p):
            return p
    raise SystemExit("không thấy thư mục SwordxStaff (đặt biến môi trường SXS)")


SCAN = os.path.join(sxs(), "scan", MON)
MANH = QM.MANH
RA = os.environ.get("QNN_RA") or os.path.join(QM.BASE, "rig")
D_PX = float(os.environ.get("QNN_DPX", "0.62"))           # pixel ảnh atlas cho mỗi đơn vị rig (con cao ~690 đơn vị)
FPS = 30.0
TAN = 0.45
W_C, H_C = 1536, 1024
BO = ("root", "shadow", "L1", "L2", "R1", "R2")

# slot của mình theo thứ tự vẽ (sau → trước): (tên mảnh, xương bám | ("mem", [slot gốc]), xương rời | None, nhóm đổi bộ | None)
SLOT = [
    ("tren_x", "bone18", "P_shoubiL11", "L_tay"),
    ("canh_x", "bone19", "P_shouL4", "L_nam"),
    ("dam_x", "bone20", "P_shouL4", "L_nam"),
    ("vai_x", "bone22", "P_shoubiL12", "L_tay"),
    ("hong", "bone2", None, None),
    ("dui_x", "bone5", None, None),
    ("ban_x", ("mem", ["P_tuiL3"]), None, None),
    ("dui_g", "bone8", None, None),
    ("ban_g", ("mem", ["P_tuiR3"]), None, None),
    ("kho", "kho", "P_ci4", "than"),
    ("than", "bone4", "P_ci4", "than"),
    ("dau", "bone12", "P_tou2", "than"),
    ("ham", "ham", "ham2", "than"),
    ("mat_nham_g", "bone12", "P_tou2", "than"),
    ("mat_nham_x", "bone12", "P_tou2", "than"),
    ("tren_g", "bone14", "P_shoubiR6", "than"),
    ("vai_g", "bone21", "P_shoubiR7", "than"),
    ("canh_g", "bone15", "P_shouR5", "R_nam"),
    ("dam_g", "bone16", "P_shouR5", "R_nam"),
]
AN_SAN = ("mat_nham_g", "mat_nham_x")
MAT = ("mat_nham_g", "mat_nham_x")
# nhóm đổi bộ (bộ chính → bộ rời) theo một cặp slot đại diện của họ (die_01: thân + đầu + vai + bắp ở khung 11, nắm đấm gần khung 5, xa khung 2)
NHOM_SW = {"than": ("P_shenti1", "P_shenti8"), "L_tay": ("P_shoubiL2", "P_shoubiL7"), "L_nam": ("P_shouL3", "P_shouL6"),
           "R_nam": ("P_shouR3", "P_shouR5")}
DIEM = {"kho": (767.0, 652.0), "ham": (828.0, 395.0)}     # gốc khố (đỉnh, khuất sau thân) / bản lề hàm (giữa đường miệng), px concept


# ---------------------------------------------------------------- nạp
def nap():
    D = json.load(open(os.path.join(SCAN, "att_goc.json"), encoding="utf-8"))
    D0 = json.load(open(os.path.join(SCAN, "att_idle0.json"), encoding="utf-8"))
    I = json.load(open(os.path.join(SCAN, "info.json"), encoding="utf-8"))
    S = json.load(open(os.path.join(SCAN, "sample_goc.json"), encoding="utf-8"))
    return D, D0, I, S


def mats(Dj):
    return {b["name"]: np.array([[b["a"], b["b"], b["x"]], [b["c"], b["d"], b["y"]], [0.0, 0.0, 1.0]]) for b in Dj["bones"]}


def tf():
    j = json.load(open(os.path.join(QM.MAU, "goc_ca_con.json")))
    s, cx, cy = j["s"], j["cx"], j["cy"]
    to_rig = lambda P: np.stack([cx + (P[:, 0] - W_C / 2) / s, cy - (P[:, 1] - H_C / 2) / s], 1)   # noqa: E731
    to_px = lambda V: np.stack([W_C / 2 + (V[:, 0] - cx) * s, H_C / 2 - (V[:, 1] - cy) * s], 1)    # noqa: E731
    return s, to_rig, to_px


def anh_manh(ten):
    DATJ = json.load(open(os.path.join(MANH, "dat.json"), encoding="utf-8"))
    s_px, _, _ = tf()
    g = Image.open(os.path.join(MANH, ten + ".png")).convert("RGBA")
    kq = D_PX / s_px
    g = g.convert("RGBa").resize((max(2, round(g.width * kq)), max(2, round(g.height * kq))), Image.LANCZOS).convert("RGBA")
    return anh.loang_mau(g), DATJ[ten]["hop"], kq


def lech_bo_roi(D):
    """lệch tịnh tiến (dáng gốc) của hình bộ rời so với hình bộ chính cùng tên vùng, theo từng xương rời."""
    out = {}
    by = {}
    for a in D["atts"]:
        by.setdefault(a["region"], []).append(a)
    for reg, L in by.items():
        m = [a for a in L if a.get("w") or a["type"].lower().startswith("mesh")]
        r = [a for a in L if a not in m]
        if not m or not r:
            continue
        A = np.array(m[0]["xy"], float).reshape(-1, 2)
        B = np.array(r[0]["xy"], float).reshape(-1, 2)
        out.setdefault(r[0]["bone"], []).append((B.min(0) + B.max(0)) / 2 - (A.min(0) + A.max(0)) / 2)
    return {k: np.mean(v, 0) for k, v in out.items()}


# ---------------------------------------------------------------- dựng
def dung():
    D, D0, I, S = nap()
    IB = I["bones"]
    ten = [b["name"] for b in IB]
    Wi = mats(D0)
    by0 = {a["slot"]: a for a in D0["atts"]}
    LECH = lech_bo_roi(D)
    sk = khung.Sk(TEN_RIG)
    sk.xuong("root")
    sk.xuong("move", "root")
    goc0 = {}
    for b in IB:
        if b["name"] in BO:
            continue
        cha = ten[b["parent"]]
        g = [b["x"], b["y"], b["rot"], b["sx"], b["sy"]]
        goc0[b["name"]] = g
        sk.xuong(b["name"], "move" if cha == "root" else cha, g[0], g[1], goc=g[2], dai=b["len"], sx=g[3], sy=g[4])
    s_px, to_rig, to_px = tf()
    Wb = dict(Wi)

    def them(ten_x, cha, p_rig, rot_tg=0.0):
        """xương thêm, con của `cha`, đặt ở điểm thế giới khung 0 idle p_rig, trục x nghiêng rot_tg (độ, thế giới) ở khung 0 idle."""
        Ml = np.linalg.solve(Wi[cha], np.array([p_rig[0], p_rig[1], 1.0]))
        sk.xuong(ten_x, cha, float(Ml[0]), float(Ml[1]), goc=-_goc(Wi[cha]) + rot_tg)
        Wb[ten_x] = Wi[cha] @ khung.mat(float(Ml[0]), float(Ml[1]), -_goc(Wi[cha]) + rot_tg)

    them("kho", "bone3", to_rig(np.array([DIEM["kho"]]))[0], -90.0)          # trục x chĩa xuống (khố rủ)
    them("ham", "bone12", to_rig(np.array([DIEM["ham"]]))[0], -90.0)         # trục x chĩa xuống (hạ hàm = dời theo x)
    sk.xuong("mieng", "move", 0.0, 0.0)
    # hàm của bộ rời: dáng gốc = dáng gốc hàm chính tịnh tiến như đầu bộ rời
    off = LECH["P_tou2"]
    Wh = sk.W0["ham"]
    sk.xuong("ham2", "P_tou2", float(Wh[0, 2] + off[0]), float(Wh[1, 2] + off[1]), goc=khung.goc_mat(Wh), the_gioi=True)
    LECH["ham2"] = off
    tong = [0, 0]
    for s, xb, xr, nh in SLOT:
        an = s in AN_SAN
        sk.slot(s, "move", s, an=an)
        im, (x0, y0, x1, y1), kq = anh_manh(s)
        sk.anh(s, im)
        im = sk.images[s]
        if isinstance(xb, tuple):
            L = luoi.luoi_vung(im, buoc_vien=9.0, buoc_trong=14.0, vien=2, ten=s, in_tk=False)
        else:
            L = luoi.luoi_o(im.width, im.height, 2, 2, ten=s)
        PX = np.stack([x0 + L.pts[:, 0] / kq, y0 + L.pts[:, 1] / kq], 1)
        V = to_rig(PX)
        if isinstance(xb, tuple):
            rows = trong_so_goc(V, [by0[x] for x in xb[1]], ten, Wi)
            rows = lam_muot(rows, V, L.tris, Wi, 6)
        else:
            Mi = np.linalg.inv(Wb[xb])
            rows = [[(xb, *[float(q) for q in (Mi @ np.array([p[0], p[1], 1.0]))[:2]], 1.0)] for p in V]
        Vs = np.array([sum(w * (sk.W0[b] @ np.array([x, y, 1.0]))[:2] for b, x, y, w in r) for r in rows])
        sk.luoi_gan(s, s, L, trongso.cung(L.n, "move"), the_gioi=Vs)
        sk.atts[s][s]["verts"] = rows
        tong[0] += L.n
        tong[1] += len(L.tris)
        if xr:
            s2 = s + "~2"
            sk.slot(s2, xr, s, an=True)
            Vd = Vs + LECH[xr]
            Mi2 = np.linalg.inv(sk.W0[xr])
            rows2 = [[(xr, *[float(q) for q in (Mi2 @ np.array([p[0], p[1], 1.0]))[:2]], 1.0)] for p in Vd]
            sk.luoi_gan(s2, s, L, trongso.cung(L.n, "move"), the_gioi=Vd, ten=s)
            sk.atts[s2][s]["verts"] = rows2
    for e, m in (("ghep", "appear: đống đá ráp xong (VFX bụi, đá vụn)"), ("dam_nguc", "appear / idle: nắm đấm gần đập ngực (VFX bụi nhỏ ở ngực)"),
                 ("gam", "appear: gầm (há hàm, rung)"), ("roi", "die: thân + nắm đấm rã ra (VFX đá vụn)"), ("nga", "die: thân rơi chạm đất")):
        sk.su_kien(e, m)
    print(f"{len(sk.bones)} xương, {len(sk.slots)} slot, {tong[0]} đỉnh, {tong[1]} tam giác")
    return sk, dict(IB=IB, ten=ten, goc0=goc0, slots=[x["name"] for x in I["slots"]], S=S, Wi=Wi)


# ---------------------------------------------------------------- chuyển động của họ
def chuyen_dong(info):
    S, ten, goc0 = info["S"], info["ten"], info["goc0"]
    out = {}
    for clip, v in S.items():
        fr = v["frames"]
        L = np.array([F["l"] for F in fr], float)
        res = {}
        for i, n in enumerate(ten):
            if n not in goc0:
                continue
            g = goc0[n]
            A = np.stack([L[:, i, 2] - g[2], L[:, i, 0] - g[0], L[:, i, 1] - g[1], L[:, i, 3] / (g[3] or 1.0), L[:, i, 4] / (g[4] or 1.0)], 1)
            A[:, 0] = np.degrees(np.unwrap(np.radians(A[:, 0])))
            A[:, 0] -= 360.0 * round(A[0, 0] / 360.0)
            if np.abs(A - np.array([0, 0, 0, 1, 1])).max() > 1e-4:
                res[n] = A
        out[clip] = (float(v["dur"]), res, len(fr), [F["n"] for F in fr])
    return out


# ---------------------------------------------------------------- clip
D_IDLE = 4.0
T_DAM0, T_DAM1 = 2.10, 3.45                                    # idle: trò đấm ngực
T_HIEN, T_NGUOC0, T_NGUOC1 = 0.14, 0.26, 0.98                  # appear: hiện đống đá, chạy ngược die_01
TAU0 = 0.62                                                    # chạy ngược từ giây này của die_01 (sau đó họ nằm yên: bỏ)
T_GHEP = None                                                  # tính: lúc bộ thân đổi về bộ chính (die_01 khung 11 chạy ngược)
T_DUNG = 1.24                                                  # appear: hoà về dáng đứng xong
T_D1, T_D2, T_GAM0, T_GAM1, D_APPEAR = 1.42, 1.62, 1.86, 2.36, 2.70
# ---- pha 2: cùng nhịp dạng 2 (quy_nui_rig.py, HatVien.cs / HatTho.VienDam) để dùng chung hiệu ứng
A_BAT, A_DAP = 0.22, 0.50                                      # attack: rời đất, đáp trước mặt đối thủ
A_DAM1, A_DAM2, A_DAM3 = 0.60, 0.86, 1.18                      # ba cú (cú 3 = khung trúng) = HatTho.VienDam
A_VE0, A_VE1, D_ATTACK = 1.40, 1.66, 1.86                      # nhảy về
T_NEN, D_CAST = 0.72, 1.55                                     # cast: nện đất (= HatTho.VienCast)
T_TU0, T_TU1, T_NEN1, T_NEN2 = 0.15, 1.10, 0.50, 0.82          # skill: tảng lớn dần / hai cú nện đất (= HatVien VnTu0, VnTu1, VnNen1, VnNen2)
T_NANG0, T_NANG1, T_GONG1, T_NEM = 1.02, 1.46, 1.66, 1.84      # ôm nâng / ngả lưng / hết gồng, vụt / rời tay (= VnNang0, VnGong0, VnGong1, VnSkill)
T_DAP_TAY, T_QUA1, D_SKILL = 2.04, 2.24, 3.00                  # quá đà nện đất (= VnDapTay), hết quá đà
TO1 = 1.0                                                      # tảng dạng 1: bán kính 0,12 → 0,34 chiều cao (HatVien.NVienTang2, to = 1)
IMPACT = {"attack": (0.10, 0.5, 0.12), "cast": (0.12, 0.65, 0.13), "skill": (0.17, 1.0, 0.16, "#fff3d070")}


def lam_clip(sk, info, cao=690.0):
    CD = chuyen_dong(info)
    SL = info["slots"]

    def dat(P, goc, tau, lap=False, chi=None, bo=None, k=1.0):
        dur, R, n, _ = CD[goc]
        tq = tau % dur if lap else min(max(tau, 0.0), dur)
        x = tq * FPS
        i0 = min(int(x), n - 1)
        i1 = min(i0 + 1, n - 1)
        w = x - i0
        for b, A in R.items():
            if chi is not None and b not in chi:
                continue
            if bo is not None and b in bo:
                continue
            v = A[i0] * (1 - w) + A[i1] * w
            if k != 1.0:
                v = np.array([v[0] * k, v[1] * k, v[2] * k, 1 + (v[3] - 1) * k, 1 + (v[4] - 1) * k])
            if abs(v[0]) > 1e-4:
                P.rot(b, float(v[0]))
            if abs(v[1]) > 1e-4 or abs(v[2]) > 1e-4:
                P.move(b, float(v[1]), float(v[2]))
            if abs(v[3] - 1) > 1e-5 or abs(v[4] - 1) > 1e-5:
                P.scale(b, float(v[3]), float(v[4]))

    def doi_bo(P, goc, tau):
        """bộ chính / bộ rời theo đúng khung đổi hình của họ."""
        dur, _, n, N = CD[goc]
        i = min(n - 1, int(round(min(max(tau, 0.0), dur) * FPS)))
        bat = {}
        for nh, (a, b) in NHOM_SW.items():
            bat[nh] = (1.0 if N[i][SL.index(a)] else 0.0, 1.0 if N[i][SL.index(b)] else 0.0)
        for s, xb, xr, nh in SLOT:
            if not nh:
                continue
            a1, a2 = bat[nh]
            if s in MAT:
                P.alpha[s + "~2"] = a2 * P.alpha.get(s, 0.0)
                P.alpha[s] = a1 * P.alpha.get(s, 0.0)
            else:
                P.alpha[s] = a1
                P.alpha[s + "~2"] = a2
        return bat

    def nham(P, w=1.0):
        for s in MAT:
            P.alpha[s] = w

    def dam(P, a):
        if a < 0.999:
            for sl in sk.slots:
                P.alpha[sl["name"]] = a * P.alpha.get(sl["name"], sl["alpha"])

    def song_(t, chu_ky, tre=0.0):
        return math.sin(2 * math.pi * (t - tre) / chu_ky)

    HA = 26.0                                                    # hạ hàm tối đa (đơn vị rig)

    def ha(P, w, xuong="ham"):
        """há miệng mức w: hàm dưới hạ xuống theo trục đầu (trục x của xương hàm chĩa xuống) + nghiêng nhẹ."""
        if abs(w) > 1e-4:
            Wl = sk.bones[sk.bi[xuong]]
            r = math.radians(Wl["rot"])
            P.move(xuong, HA * w * math.cos(r), HA * w * math.sin(r))

    def tay_song(P, t, k=1.0):
        """tay đung đưa trễ dần từ vai ra nắm đấm, hai bên lệch pha (chu kỳ 4 s)."""
        for j, (b, a, tre) in enumerate((("bone13", 1.2, 0.10), ("bone15", 2.0, 0.28), ("bone16", 1.4, 0.40))):
            P.rot(b, k * a * song_(t, 4.0, tre))
        for j, (b, a, tre) in enumerate((("bone17", 1.2, 0.10), ("bone19", 2.0, 0.28), ("bone20", 1.4, 0.40))):
            P.rot(b, k * a * song_(t, 4.0, tre + 2.0))

    W0i = None

    def co_tay_idle():
        nonlocal W0i
        if W0i is None:
            P0 = khung.Pose()
            dat(P0, "idle_01", 0.0)
            W0i = sk.the_gioi(P0)
        return W0i

    def dam_nguc(P, t, t0, t1, nhip):
        """nắm đấm gần đập ngực: IK hai đoạn (bone14 bắp, bone15 cẳng) cho cổ tay tới các đích trên ngực (theo xương bone4), `nhip` nhịp.
        Trả mức đang đấm (0..1)."""
        if not (t0 < t < t1):
            return 0.0
        W = sk.the_gioi(P)
        Wi0 = co_tay_idle()
        co0 = (W["bone15"] @ np.array([sk.bones[sk.bi["bone15"]]["length"], 0.0, 1.0]))[:2]            # cổ tay ở dáng đang có (thế giới)
        # đích đặt theo px concept ở khung 0 idle (nắm đấm giữ thẳng như lúc nghỉ: tâm nắm đấm thấp hơn cổ tay ~33 px), rồi đi theo ngực
        Tn = W["bone4"] @ np.linalg.inv(Wi0["bone4"])
        _, to_rig, _ = tf()
        nguc = (Tn @ np.array([*to_rig(np.array([[712.0, 548.0]]))[0], 1.0]))[:2]                    # cổ tay khi nắm đấm áp giữa ngực
        ra = (Tn @ np.array([*to_rig(np.array([[600.0, 610.0]]))[0], 1.0]))[:2]                      # rút ra trước ngực, lấy đà
        len_ = hoat.cv(t, [(t0, 0.0), (t0 + 0.22, 1.0, "out"), (t1 - 0.28, 1.0), (t1, 0.0, "io")])
        # nhịp: rút ra → đập (nhanh) → bật lại
        tn = [t0 + 0.22 + i * 0.2 for i in range(nhip)]
        p_ = ra
        for tk in tn:
            if tk - 0.12 <= t < tk + 0.08:
                a = hoat.cv(t, [(tk - 0.12, 0.0), (tk, 1.0, "in"), (tk + 0.08, 0.35, "out")])
                p_ = ra + (nguc - ra) * a
        dich = co0 + (p_ - co0) * len_
        r14, r15 = P._g("bone14")[2], P._g("bone15")[2]
        hoat.ik_hai_doan(sk, P, "bone14", "bone15", dich)
        d14, d15 = P._g("bone14")[2] - r14, P._g("bone15")[2] - r15
        P.rot("bone21", -0.85 * d14)                            # tảng vai gần như đứng yên (không lật nghiêng theo bắp tay)
        P.rot("bone16", -0.85 * (d14 + d15))                    # nắm đấm giữ hướng như lúc nghỉ (mặt đốt ngón ra trước)
        dap = max([math.exp(-max(0.0, t - tk) / 0.06) * (1.0 if t >= tk else 0.0) for tk in tn] + [0.0])
        return dap

    # ------------------------------------------------ idle: mềm + trò đấm ngực
    def f_idle(t, P):
        dat(P, "idle_01", 0.0)
        th = song_(t, 2.0)
        P.move("bone3", 0.0, 2.4 * th)                          # thở: thân trên nhấc / hạ
        P.rot("bone4", 0.6 * song_(t, 2.0, 0.08))
        P.rot("bone12", 1.2 * song_(t, 2.0, 0.18))
        tay_song(P, t)
        P.rot("kho", 3.0 * song_(t, 2.0, 0.30))
        if 0.92 < t < 1.04 or T_DAM1 + 0.15 < t < T_DAM1 + 0.27:
            nham(P)
        if T_DAM0 < t < T_DAM1:
            dap = dam_nguc(P, t, T_DAM0, T_DAM1, 2)
            nen = hoat.cv(t, [(T_DAM0, 0.0), (T_DAM0 + 0.25, 1.0, "out"), (T_DAM1 - 0.25, 1.0), (T_DAM1, 0.0, "io")])
            P.rot("bone4", -2.5 * nen + 2.5 * dap)               # ưỡn ngực, giật theo cú đập
            P.rot("bone12", 4.0 * nen - 2.0 * dap)               # hất cằm
            P.move("bone3", 0.0, 3.0 * nen)
            ha(P, 0.25 * nen + 0.35 * dap)                       # khịt / hừ theo nhịp
            if dap > 0.6:
                nham(P, 1.0)

    CHAN_XA = ("bone5", "bone6", "bone7")

    def f_walk(t, P):
        dur = CD["run_01"][0]
        dat(P, "run_01", t, True, bo=CHAN_XA)
        # chân xa của họ bật tức thì một khung (IK nướng: bàn chân −34° → −99° ở 0,33 → 0,37 s): lọc 5 khung quanh đó
        k = hoat.cv(t, [(0.20, 0.0), (0.28, 1.0, "io"), (0.46, 1.0), (0.54, 0.0, "io")])
        ws = [1.0, 2.0, 3.0, 2.0, 1.0] if k > 0 else [0.0, 0.0, 1.0, 0.0, 0.0]
        acc = {b: np.zeros(5) for b in CHAN_XA}
        for j, w in enumerate(ws):
            if w <= 0:
                continue
            Q = khung.Pose()
            dat(Q, "run_01", t + (j - 2) / FPS * k, True, chi=CHAN_XA)
            for b in CHAN_XA:
                acc[b] += w * np.array(Q.t.get(b, [0.0, 0.0, 0.0, 1.0, 1.0]))
        for b in CHAN_XA:
            P.t[b] = list(acc[b] / sum(ws))
        # thân của họ chúi ~25° khi chạy (khối ngực vẽ nghiêng ba phần tư); mặt mình vẽ thẳng: đầu bù 55 % độ chúi cho mặt bớt nghiêng
        chui = sum(P._g(b)[2] for b in ("bone2", "bone3", "bone4", "bone11"))
        P.rot("bone12", -0.55 * chui)
        P.rot("kho", 6.0 * song_(t, dur / 2.0, 0.05))
        P.rot("bone12", 1.5 * song_(t, dur / 2.0, 0.08))

    P_IDLE0 = khung.Pose()
    dat(P_IDLE0, "idle_01", 0.0)

    def tu_idle(P, t, T):
        """khung 0 = dáng nghỉ: hoà từ khung 0 idle sang dáng clip trong T giây đầu (hit_01 / die_01 của họ bắt đầu ở dáng vặn mình)."""
        w = 1.0 - ease(t / T)
        if w <= 0:
            return
        for b in set(P_IDLE0.t) | set(P.t):
            a_ = P._g(b)
            b_ = P_IDLE0.t.get(b, [0.0, 0.0, 0.0, 1.0, 1.0])
            for q in range(5):
                a_[q] += (b_[q] - a_[q]) * w

    def f_hit(t, P):
        dat(P, "hit_01", t)
        tu_idle(P, t, 0.05)
        chui = sum(P._g(b)[2] for b in ("bone2", "bone3", "bone4", "bone11"))
        P.rot("bone12", -0.4 * chui)                            # mặt bớt nghiêng theo thân (khối ngực của họ vẽ ba phần tư)
        k = math.exp(-max(0.0, t - 0.07) / 0.12) * min(1.0, t / 0.07)
        ha(P, 0.4 * k)
        if 0.03 < t < 0.30:
            nham(P)
        P.rot("kho", -10.0 * k)

    D_DIE = CD["die_01"][0]

    def f_die(t, P):
        dat(P, "die_01", t)
        tu_idle(P, t, 0.06)
        nham(P)
        bat = doi_bo(P, "die_01", t)
        ha(P, hoat.cv(t, [(0.0, 0.0), (0.12, 0.5, "out"), (0.5, 0.35)]), "ham2" if bat["than"][1] > 0.5 else "ham")
        dam(P, float(np.clip(1.0 - (t - D_DIE) / (TAN - 0.1), 0.0, 1.0)))

    # ------------------------------------------------ appear: đống đá ráp lại (die_01 chạy ngược) → đấm ngực → gầm
    # giờ chạy ngược: tau = D_DIE·(1 − u), u từ 0 → 1 trong [T_NGUOC0, T_NGUOC1] (chậm đầu, nhanh cuối: đá bật lên rồi khớp vào)
    def tau_nguoc(t):
        u = (t - T_NGUOC0) / (T_NGUOC1 - T_NGUOC0)
        u = min(1.0, max(0.0, u))
        return TAU0 * (1.0 - (u * u * 0.35 + u * 0.65))

    i_sw = [i for i, N in enumerate(CD["die_01"][3]) if not N[SL.index("P_shenti1")]][0]      # khung bộ thân đổi sang bộ rời
    t_ghep = None
    for tt in np.arange(T_NGUOC0, T_NGUOC1, 1.0 / 120):
        if tau_nguoc(tt) < i_sw / FPS:
            t_ghep = float(tt)
            break
    P_cuoi = khung.Pose()
    dat(P_cuoi, "die_01", 0.0)

    def f_appear(t, P):
        if t < T_NGUOC1:
            tau = tau_nguoc(t)
            dat(P, "die_01", tau)
            bat = doi_bo(P, "die_01", tau)
            for m_ in MAT:                                       # mắt nhắm trên bộ đang hiện
                P.alpha[m_ + "~2"] = bat["than"][1]
                P.alpha[m_] = bat["than"][0]
            dam(P, float(np.clip((t - 0.02) / (T_HIEN - 0.02), 0.0, 1.0)))
            return
        # hoà dáng đầu die_01 → khung 0 idle
        dat(P, "idle_01", 0.0)
        w = 1.0 - ease((t - T_NGUOC1) / (T_DUNG - T_NGUOC1))
        if w > 0:
            for b in set(P_cuoi.t) | set(P.t):
                a_ = P._g(b)
                b_ = P_cuoi.t.get(b, [0.0, 0.0, 0.0, 1.0, 1.0])
                for q in range(5):
                    a_[q] += (b_[q] - a_[q]) * w
        # lắc nhẹ sau khi khớp (đá còn rung)
        if T_NGUOC1 < t < T_DUNG + 0.1:
            r = math.exp(-(t - T_NGUOC1) / 0.08) * math.sin((t - T_NGUOC1) * 2 * math.pi / 0.14)
            P.move("bone3", 0.0, -5.0 * r)
            P.rot("bone12", 3.0 * r)
        if T_NGUOC1 < t < T_NGUOC1 + 0.12:
            nham(P)
        # đấm ngực hai nhịp
        if T_D1 - 0.22 < t < T_D2 + 0.30:
            dap = dam_nguc(P, t, T_D1 - 0.22, T_D2 + 0.30, 2)
            nen = hoat.cv(t, [(T_D1 - 0.22, 0.0), (T_D1 - 0.05, 1.0, "out"), (T_D2 + 0.1, 1.0), (T_D2 + 0.30, 0.0, "io")])
            P.rot("bone4", -3.0 * nen + 3.0 * dap)
            P.rot("bone12", 4.0 * nen - 2.0 * dap)
            ha(P, 0.2 * nen + 0.4 * dap)
        # gầm: ngửa đầu, hai tay dang, há to, rung
        gam = hoat.cv(t, [(T_GAM0 - 0.18, 0.0), (T_GAM0, 1.0, "out"), (T_GAM1, 1.0), (T_GAM1 + 0.25, 0.0, "io")])
        if gam > 1e-3:
            P.rot("bone4", -4.0 * gam)
            P.rot("bone12", 9.0 * gam)
            P.rot("bone13", -10.0 * gam)
            P.rot("bone17", 10.0 * gam)
            P.rot("bone15", -8.0 * gam)
            P.rot("bone19", 8.0 * gam)
            P.move("bone3", 0.0, 6.0 * gam)
            ha(P, 1.0 * gam)
            if T_GAM0 < t < T_GAM1:
                r = hoat.rung(t, T_GAM0, T_GAM1, 2)
                P.rot("bone12", 1.6 * r)
                P.move("bone3", 1.5 * r, 0.0)
            nham(P, 1.0 if T_GAM0 + 0.02 < t < T_GAM1 - 0.02 else 0.0)

    # ================================================================ PHA 2: attack / cast / skill (cùng KIỂU CHIÊU, cùng NHỊP dạng 2 quy_nui_1:
    # hiệu ứng dùng chung HatVien.cs: n_vien_dam, n_vien_chan1, n_vien_tang1). Tay hai đoạn giải IK (bắp + cẳng) tới đích cổ tay đặt theo khoá
    # (px concept ở khung 0 idle, khung "b" = theo ngực bone4, "g" = theo đất / xương move), nắm đấm đi theo cẳng (mặt đốt ngón theo hướng
    # đấm), tảng vai xoay ngược 70 % bắp tay (không lật nghiêng); chân giữ đất bằng IK (bàn chân giữ góc thế giới), trừ lúc bay.
    _, to_rig_, to_px_ = tf()

    def Rg(px, py):
        return to_rig_(np.array([[px, py]], float))[0]

    Pg0 = khung.Pose()
    f_idle(0.0, Pg0)
    W_g0 = sk.the_gioi(Pg0)
    LEN = {b: sk.bones[sk.bi[b]]["length"] for b in ("bone15", "bone19", "bone9", "bone6")}
    TAY = {"g": ("bone14", "bone15", "bone21"), "x": ("bone18", "bone19", "bone22")}
    CHAN = {"g": ("bone8", "bone9", "bone10"), "x": ("bone5", "bone6", "bone7")}

    def co_tay(W, s):
        b = TAY[s][1]
        return (W[b] @ np.array([LEN[b], 0.0, 1.0]))[:2]

    def uon_cua(W, d, c):
        A_, B_ = W[d][:2, 2], W[c][:2, 2]
        C_ = (W[c] @ np.array([LEN[c], 0.0, 1.0]))[:2]
        cr = (C_ - A_)[0] * (B_ - A_)[1] - (C_ - A_)[1] * (B_ - A_)[0]
        return 1.0 if cr >= 0 else -1.0

    UON = {s: uon_cua(W_g0, *TAY[s][:2]) for s in TAY}
    UONC = {s: uon_cua(W_g0, *CHAN[s][:2]) for s in CHAN}
    IG = tuple(to_px_(np.array([co_tay(W_g0, "g")]))[0])
    IX = tuple(to_px_(np.array([co_tay(W_g0, "x")]))[0])
    T_NGUC_INV = np.linalg.inv(W_g0["bone4"])
    T_DAT_INV = np.linalg.inv(W_g0["move"])

    def diem_k(W, p, khung_):
        q = np.array([*Rg(*p), 1.0])
        M = W["bone4"] @ T_NGUC_INV if khung_ == "b" else W["move"] @ T_DAT_INV
        return (M @ q)[:2]

    def dich_k(t, keys, W, s=None):
        """đích (thế giới) theo khoá [(t, (px, py), khung, kiểu êm tới khoá)]. s = tay ("g" / "x"): nội suy theo CUNG quanh vai (góc + bán
        kính), đi VÒNG NGOÀI (tay gần qua phía trái, tay xa qua phía phải) khi phải quay > 120°: đường thẳng giữa hai khoá cắt qua vai thì IK
        hai đoạn lật khuỷu một khung (dạng 2 cũng gặp, `cung_ngoai`)."""
        if t <= keys[0][0]:
            return diem_k(W, keys[0][1], keys[0][2])
        for a_, b_ in zip(keys, keys[1:]):
            if t <= b_[0]:
                u = (t - a_[0]) / max(1e-6, b_[0] - a_[0])
                u = ease(u, b_[3] if len(b_) > 3 else "io")
                pa, pb = diem_k(W, a_[1], a_[2]), diem_k(W, b_[1], b_[2])
                if s is None:
                    return pa * (1 - u) + pb * u
                S = W[TAY[s][0]][:2, 2]
                va, vb = pa - S, pb - S
                ga, gb = math.atan2(va[1], va[0]), math.atan2(vb[1], vb[0])
                d = (gb - ga + math.pi) % (2 * math.pi) - math.pi
                if abs(d) > math.radians(120):
                    giua = ga + d / 2
                    if (s == "g" and math.cos(giua) > 0) or (s == "x" and math.cos(giua) < 0):
                        d -= math.copysign(2 * math.pi, d)
                g = ga + d * u
                rr = float(np.hypot(*va)) * (1 - u) + float(np.hypot(*vb)) * u
                return S + rr * np.array([math.cos(g), math.sin(g)])
        return diem_k(W, keys[-1][1], keys[-1][2])

    VAI_DL = {}
    GIO = [0.0]

    def ik_tay(P, s, dich, k_tay=0.35):
        """IK bắp + cẳng tới đích cổ tay; TẢNG VAI (con của bắp ở rig họ) đặt lại: vị trí và góc thế giới = 35 % theo bắp tay + 65 % theo
        ngực (như đệm vai: giơ tay thì vai chỉ nhích theo, không quay cả vòng với bắp tay, không rời khỏi chỗ bắp nối thân)."""
        d, c, v = TAY[s]
        W = sk.the_gioi(P)
        S = W[d][:2, 2]                                                # đích quá 96 % tầm với thì kéo về: tay duỗi thẳng hẳn làm khuỷu
        L1 = float(np.hypot(*(W[c][:2, 2] - S)))                       # đổi góc rất gắt theo đích (acos sát 1), nhảy vài chục độ một khung
        reach = 0.96 * (L1 + LEN[c])
        v_ = np.asarray(dich, float) - S
        dd = float(np.hypot(*v_))
        if dd > reach:
            dich = S + v_ * (reach / dd)
        hoat.ik_hai_doan(sk, P, d, c, dich, uon=UON[s])
        W = sk.the_gioi(P)
        W_tay = W[v]
        W_nguc = W["bone4"] @ T_NGUC_INV @ W_g0[v]
        pos = (1 - k_tay) * W_nguc[:2, 2] + k_tay * W_tay[:2, 2]
        ga, gb = _goc(W_nguc), _goc(W_tay)
        dl = (gb - ga + 180.0) % 360.0 - 180.0
        # bội 360° liền mạch theo lần tính trước (nướng chạy giờ tăng dần; giờ lùi = clip mới thì chọn khoảng ưa: tay gần (−210, 150],
        # tay xa (−150, 210]): bắp tay quét qua phía đối diện dáng nghỉ thì góc gói ±180° lật, đệm vai nhảy 126° một khung
        t_tr, dl_tr = VAI_DL.get(s, (-1.0, None))
        t_nay = GIO[0]
        if dl_tr is not None and t_nay >= t_tr and t_nay - t_tr < 0.2:
            dl += 360.0 * round((dl_tr - dl) / 360.0)
        else:
            if s == "g" and dl > 150.0:
                dl -= 360.0
            if s == "x" and dl < -150.0:
                dl += 360.0
        VAI_DL[s] = (t_nay, dl)
        g = ga + k_tay * dl
        loc = np.linalg.solve(W[d], np.array([pos[0], pos[1], 1.0]))
        b0 = sk.bones[sk.bi[v]]
        gl = g - _goc(W[d])
        q = P._g(v)
        q[0], q[1] = float(loc[0] - b0["x"]), float(loc[1] - b0["y"])
        q[2] = float(((gl - b0["rot"]) + 180.0) % 360.0 - 180.0)

    def giu_chan(P, Pref, dich=(0.0, 0.0)):
        Wr = sk.the_gioi(Pref)
        for s, (d, c, f) in CHAN.items():
            tgt = (Wr[c] @ np.array([LEN[c], 0.0, 1.0]))[:2] + np.asarray(dich, float)
            hoat.ik_hai_doan(sk, P, d, c, tgt, uon=UONC[s])
            W = sk.the_gioi(P)
            P.rot(f, ((_goc(Wr[f]) - _goc(W[f]) + 180.0) % 360.0) - 180.0)

    def chep(P, Q):
        for b, g in Q.t.items():
            P.t[b] = list(g)
        P.alpha.update(Q.alpha)
        P.att.update(Q.att)

    def than_dong(P, t, LEANK, HIPY, HIPX=None, dau_bu=0.5):
        """ngực / eo nghiêng (bone4, bone3 = 40 %), hông (bone2) hạ / dời, đầu bù một phần độ nghiêng ngực."""
        lean = hoat.cv(t, LEANK)
        P.rot("bone4", lean)
        P.rot("bone3", 0.4 * lean)
        P.move("bone2", hoat.cv(t, HIPX) if HIPX else 0.0, hoat.cv(t, HIPY))
        P.rot("bone12", -dau_bu * 1.4 * lean)
        return lean

    def giat(P, t, moc):
        for tk, s in moc:                                           # giật cả thân đúng khung chạm (ngực ngắn lại theo trục dọc)
            k = math.exp(-((t - tk) / 0.05) ** 2)
            if k > 1e-3:
                P.scale("bone4", 1 - s * k, 1 + 0.6 * s * k)

    def mieng_dat(P):
        """xương mieng ở MẶT ĐẤT, giữa đầu hai nắm đấm (VFX nện đất)."""
        W = sk.the_gioi(P)
        a_, b_ = (W["bone16"] @ np.array([70.0, 0.0, 1.0]))[:2], (W["bone20"] @ np.array([70.0, 0.0, 1.0]))[:2]
        m = (a_ + b_) / 2
        P.move("mieng", float(m[0] - W["move"][0, 2]), 0.0)

    # ------------------------------------------------ attack: nhún → NHẢY tới → đáp → đấm thẳng (tay xa) · móc (tay gần) · ĐẬP hai tay → nhảy về
    LAO, HN, HV = 0.62 * cao, 0.28 * cao, 0.15 * cao              # quãng lao (game nắn lại), độ cao cú nhảy tới / nhảy về (như dạng 2)

    def em_(u):
        return ease(min(1.0, max(0.0, u)))

    def lao_x(t):
        if t < A_BAT:
            return -0.05 * LAO * em_(t / A_BAT)
        if t < A_DAP:
            v = (t - A_BAT) / (A_DAP - A_BAT)
            return LAO * (-0.05 + 0.99 * (0.7 * v + 0.3 * em_(v)))
        if t < A_DAM3:
            return LAO * (0.94 + 0.06 * em_((t - A_DAP) / (A_DAM3 - A_DAP)))
        if t < A_VE0:
            return LAO
        if t < A_VE1:
            v = (t - A_VE0) / (A_VE1 - A_VE0)
            return LAO * (1.0 - (0.7 * v + 0.3 * em_(v)))
        return 0.0

    def nhay_y(t):
        for t0, t1, h in ((A_BAT, A_DAP, HN), (A_VE0, A_VE1, HV)):
            if t0 < t < t1:
                v = (t - t0) / (t1 - t0)
                return h * 4.0 * v * (1.0 - v)
        return 0.0

    KG_ATK = [(0.0, IG, "b"), (0.18, (430, 650), "b"), (0.36, (545, 565), "b"), (A_DAP, (470, 690), "b"), (A_DAM1, (430, 655), "b"),
              (0.75, (370, 600), "b"), (A_DAM2, (935, 565), "b", "in"), (0.93, (965, 605), "b", "out"), (1.04, (650, 240), "b"),
              (A_DAM3, (860, 772), "g", "in"), (1.30, (852, 765), "g", "out"), (A_VE0, IG, "b"), (D_ATTACK, IG, "b")]
    KX_ATK = [(0.0, IX, "b"), (0.18, (960, 650), "b"), (0.36, (1090, 585), "b"), (A_DAP, (1010, 690), "b"), (0.55, (930, 615), "b"),
              (A_DAM1, (1250, 565), "b", "in"), (0.66, (1262, 582), "b", "out"), (0.78, (1000, 650), "b"), (A_DAM2, (985, 670), "b"),
              (1.04, (920, 235), "b"), (A_DAM3, (1130, 782), "g", "in"), (1.30, (1122, 772), "g", "out"), (A_VE0, IX, "b"), (D_ATTACK, IX, "b")]
    LEAN_ATK = [(0.0, 0.0), (0.18, 6.0), (0.36, -8.0), (A_DAP, -3.0), (0.55, 6.0), (A_DAM1, -12.0, "in"), (0.70, -5.0, "out"), (0.78, 8.0),
                (A_DAM2, -15.0, "in"), (0.96, -8.0, "out"), (1.04, 11.0), (A_DAM3, -22.0, "in"), (1.30, -17.0, "out"), (A_VE0, 0.0),
                (D_ATTACK, 0.0)]
    HIPY_ATK = [(0.0, 0.0), (0.17, -45.0), (A_BAT, -40.0), (0.30, 0.0, "out"), (A_DAP, 0.0), (0.56, -22.0, "out"), (A_DAM1 + 0.04, -10.0),
                (A_DAM3 - 0.08, 0.0), (A_DAM3 + 0.02, -72.0, "out"), (1.30, -55.0), (A_VE0, -30.0), (1.48, 0.0, "out"), (A_VE1, 0.0),
                (1.72, -18.0, "out"), (D_ATTACK, 0.0)]
    HIPX_ATK = [(0.0, 0.0), (A_DAM3 - 0.08, 0.0), (A_DAM3, 18.0, "in"), (1.30, 14.0), (A_VE0, 0.0), (D_ATTACK, 0.0)]

    def f_attack(t, P):
        GIO[0] = t                                                # giờ cho ik_tay nắn góc đệm vai liền mạch
        f_idle(0.0, P)
        P.move("move", lao_x(t), 0.0)
        P.move("bone36", 0.0, nhay_y(t))
        Pref = P.copy()                                             # chân chạm đất ở chỗ này (theo move, bone36)
        than_dong(P, t, LEAN_ATK, HIPY_ATK, HIPX_ATK)
        bay = A_BAT < t < A_DAP or A_VE0 < t < A_VE1
        if bay:                                                     # co hai chân trên không, gối ra trước
            t0, t1 = (A_BAT, A_DAP) if t < A_DAP else (A_VE0, A_VE1)
            co = math.sin(math.pi * (t - t0) / (t1 - t0)) * (1.0 if t < A_DAP else 0.6)
            P.rot("bone8", 32.0 * co)
            P.rot("bone9", -45.0 * co)
            P.rot("bone5", 22.0 * co)
            P.rot("bone6", -35.0 * co)
        else:
            giu_chan(P, Pref)
        W = sk.the_gioi(P)
        ik_tay(P, "g", dich_k(t, KG_ATK, W, "g"))
        ik_tay(P, "x", dich_k(t, KX_ATK, W, "x"))
        giat(P, t, ((A_DAM1, 0.05), (A_DAM2, 0.05), (A_DAM3, 0.10)))
        for td, kk in ((A_DAP, 1.0), (A_VE1, 0.55)):                 # đáp: bẹp rồi nảy
            if t > td:
                b = math.exp(-(t - td) / 0.07) * math.cos((t - td) * 2 * math.pi / 0.22)
                P.scale("bone3", 1 - 0.10 * kk * b, 1 + 0.08 * kk * b)
        ha(P, hoat.cv(t, [(0.0, 0.0), (A_DAM1 - 0.06, 0.15), (A_DAM1, 0.45, "out"), (0.74, 0.15), (A_DAM2, 0.5, "out"), (1.0, 0.2),
                          (A_DAM3, 0.9, "out"), (1.32, 0.4), (A_VE0, 0.0, "io")]))
        if A_DAM3 - 0.02 < t < A_DAM3 + 0.14:
            nham(P)
        P.rot("kho", -8.0 * math.sin(math.pi * min(1.0, max(0.0, (t - A_BAT) / (A_DAP - A_BAT)))))

    # ------------------------------------------------ cast (Chấn Địa): giơ hai nắm đấm quá đầu → gồng → NỆN đất (0,72 như dạng 2) → giữ → về
    KG_CAST = [(0.0, IG, "b"), (0.40, (440, 250), "b"), (0.62, (432, 238), "b"), (T_NEN, (780, 772), "g", "in"), (1.05, (780, 768), "g"),
               (1.50, IG, "b"), (D_CAST, IG, "b")]
    KX_CAST = [(0.0, IX, "b"), (0.40, (1010, 255), "b"), (0.62, (1018, 242), "b"), (T_NEN, (1075, 778), "g", "in"), (1.05, (1075, 772), "g"),
               (1.50, IX, "b"), (D_CAST, IX, "b")]
    LEAN_CAST = [(0.0, 0.0), (0.40, 9.0), (0.62, 11.0), (T_NEN, -20.0, "in"), (0.80, -23.0, "out"), (1.05, -18.0), (1.50, 0.0), (D_CAST, 0.0)]
    HIPY_CAST = [(0.0, 0.0), (0.30, 12.0), (0.62, 14.0), (T_NEN, -86.0, "in"), (0.80, -92.0, "out"), (1.05, -78.0), (1.50, 0.0), (D_CAST, 0.0)]

    def f_cast(t, P):
        GIO[0] = t                                                # giờ cho ik_tay nắn góc đệm vai liền mạch
        f_idle(0.0, P)
        Pref = P.copy()
        than_dong(P, t, LEAN_CAST, HIPY_CAST)
        P.rot("bone12", hoat.cv(t, [(0.0, 0.0), (0.40, 9.0), (0.62, 10.0), (T_NEN, -4.0, "in"), (1.05, -2.0), (1.50, 0.0)]))
        if 0.40 < t < 0.64:                                         # gồng: hai dáng lệch nhau đổi mỗi 2 khung
            r = hoat.rung(t, 0.40, 0.64, 2)
            P.rot("bone4", 2.5 * r)
            P.rot("bone12", -2.0 * r)
        if t > T_NEN:                                               # chạm đất: thân dội, rung tắt dần
            r = math.exp(-(t - T_NEN) / 0.10) * math.sin((t - T_NEN) * 2 * math.pi / 0.11)
            P.move("bone3", 0.0, -6.0 * r)
        giu_chan(P, Pref)
        W = sk.the_gioi(P)
        ik_tay(P, "g", dich_k(t, KG_CAST, W, "g"))
        ik_tay(P, "x", dich_k(t, KX_CAST, W, "x"))
        giat(P, t, ((T_NEN + 0.02, 0.08),))
        ha(P, hoat.cv(t, [(0.0, 0.0), (0.40, 0.5, "out"), (0.64, 0.6), (T_NEN, 1.0, "in"), (0.92, 0.6), (1.40, 0.0, "io")]))
        if T_NEN - 0.02 < t < T_NEN + 0.16:
            nham(P)
        mieng_dat(P)

    # ------------------------------------------------ skill (Cự Thạch): tảng (VFX, tâm = xương mieng, tỉ lệ = bán kính / 100) tụ trên vương miện;
    # hai nắm đấm nện đất hai cú (xé đá) → hai tay ÔM vành tảng, nâng, ngả lưng → gồng → VỤT qua đỉnh đầu → rời tay 1,84 → quá đà nện đất → về
    def da_r(t):
        u = min(1.0, max(0.0, (t - T_TU0) / (T_TU1 - T_TU0)))
        return cao * (0.12 + 0.22 * u ** 1.3) * TO1

    LEAN_SK = [(0.0, 0.0), (T_TU0, 0.0), (0.45, -6.0), (T_NEN1, -10.0, "in"), (0.62, -4.0, "out"), (0.76, -6.0), (T_NEN2, -10.0, "in"),
               (0.94, -4.0, "out"), (T_NANG0, 0.0), (T_NANG1, 18.0), (T_GONG1, 22.0, "sin"), (T_NEM, -26.0, "in"), (T_NEM + 0.10, -32.0, "out"),
               (T_QUA1, -26.0), (D_SKILL - 0.22, 0.0), (D_SKILL, 0.0)]
    HIPY_SK = [(0.0, 0.0), (T_TU0, 0.0), (0.45, -15.0), (T_NEN1, -62.0, "in"), (0.62, -30.0, "out"), (T_NEN2, -62.0, "in"), (0.94, -30.0, "out"),
               (T_NANG0, -10.0), (T_NANG1, -22.0), (T_GONG1, -28.0), (T_NEM, -55.0, "in"), (T_DAP_TAY, -82.0, "out"), (T_QUA1, -66.0),
               (D_SKILL - 0.22, 0.0), (D_SKILL, 0.0)]
    HIPX_SK = [(0.0, 0.0), (T_NANG0, 0.0), (T_NANG1, -32.0), (T_GONG1, -38.0, "sin"), (T_NEM, 36.0, "in"), (T_NEM + 0.10, 46.0, "out"),
               (T_QUA1, 38.0), (D_SKILL - 0.22, 0.0), (D_SKILL, 0.0)]
    NGUNG_SK = [(0.0, 0.0), (T_TU0, 0.0), (T_TU0 + 0.35, 7.0), (T_GONG1, 9.0), (T_NEM, 0.0, "in"), (T_QUA1, -3.0), (D_SKILL - 0.22, 0.0)]
    KG_TU = [(0.0, IG, "b"), (T_TU0, IG, "b"), (0.40, (470, 615), "b"), (T_NEN1, (505, 780), "g", "in"), (0.62, (500, 770), "g", "out"),
             (0.74, (470, 605), "b"), (T_NEN2, (505, 780), "g", "in"), (0.94, (500, 770), "g", "out"), (T_NANG0, (498, 768), "g")]
    KX_TU = [(0.0, IX, "b"), (T_TU0, IX, "b"), (0.40, (1040, 615), "b"), (T_NEN1, (1008, 784), "g", "in"), (0.62, (1008, 774), "g", "out"),
             (0.74, (1040, 605), "b"), (T_NEN2, (1008, 784), "g", "in"), (0.94, (1008, 774), "g", "out"), (T_NANG0, (1008, 772), "g")]
    KG_QUA = [(T_NEM, None), (T_DAP_TAY, (880, 780), "g", "in"), (T_QUA1, (872, 772), "g"), (D_SKILL - 0.22, IG, "b"), (D_SKILL, IG, "b")]
    KX_QUA = [(T_NEM, None), (T_DAP_TAY, (1118, 786), "g", "in"), (T_QUA1, (1110, 776), "g"), (D_SKILL - 0.22, IX, "b"), (D_SKILL, IX, "b")]
    DINH_DAU = np.linalg.solve(W_g0["bone12"], np.array([*Rg(812.0, 150.0), 1.0]))       # đỉnh sọ (dưới ngọn gai giữa), theo xương đầu
    REL = np.array([0.40 * cao, 1.20 * cao])                       # chỗ rời tay (thế giới), trước – trên đầu
    TREN = np.array([0.02 * cao, 1.40 * cao])                      # điểm neo bezier lúc vụt qua đỉnh đầu

    def than_skill(t, P, rung=True):
        f_idle(0.0, P)
        Pref = P.copy()
        lean = than_dong(P, t, LEAN_SK, HIPY_SK, HIPX_SK)
        P.rot("bone12", hoat.cv(t, NGUNG_SK))
        if rung and T_NANG1 < t < T_GONG1:                          # gồng giữ trên đỉnh: thân run dưới tảng
            r = hoat.rung(t, T_NANG1, T_GONG1, 2)
            P.rot("bone4", 2.0 * r)
            P.rot("bone12", -1.5 * r)
        for tn in (T_NEN1, T_NEN2):                                 # mỗi cú nện: thân dội (tảng không dội theo: tính trên dáng rung=False)
            if rung and t > tn:
                r = math.exp(-(t - tn) / 0.08) * math.sin((t - tn) * 2 * math.pi / 0.12)
                P.move("bone3", 0.0, -5.0 * r)
        giu_chan(P, Pref)
        return lean

    def tam_da(t):
        """tâm tảng (thế giới) ở giây t, tính trên dáng KHÔNG run (tảng nặng đứng yên, thân run dưới nó)."""
        Q = khung.Pose()
        than_skill(min(t, T_NEM), Q, rung=False)
        W = sk.the_gioi(Q)
        dinh = (W["bone12"] @ DINH_DAU)[:2]
        tren_dau = dinh + np.array([0.0, 0.78 * da_r(t)])          # ngồi trên vương miện (theo đầu)
        if t <= T_NANG0:
            return tren_dau
        giu = (W["bone4"] @ T_NGUC_INV @ np.array([*(Rg(812.0, 150.0) + np.array([0.0, 0.78 * da_r(T_NANG0)])), 1.0]))[:2]  # theo ngực
        if t <= T_GONG1:
            w = em_((t - T_NANG0) / 0.30)
            return tren_dau * (1 - w) + giu * w + np.array([0.0, 0.10 * cao * em_((t - T_NANG0) / (T_NANG1 - T_NANG0))])
        P0 = tam_da(T_GONG1 - 1e-6)
        u = min(1.0, (t - T_GONG1) / (T_NEM - T_GONG1))
        u = u * u * (1.6 - 0.6 * u)                                  # nhanh dần (vụt)
        return (1 - u) ** 2 * P0 + 2 * (1 - u) * u * TREN + u * u * REL

    def tay_om(c, r, lean):
        """hai cổ tay ôm hai bên dưới vành tảng (nghiêng theo ngực), nắm đấm chồm lên vành."""
        a = math.radians(-28.0 - 0.3 * lean)
        out = {}
        for s, sg in (("g", -1.0), ("x", 1.0)):
            v = np.array([sg * math.cos(a), math.sin(a)]) * 0.95 * r
            th = math.radians(lean)
            v = np.array([v[0] * math.cos(th) - v[1] * math.sin(th), v[0] * math.sin(th) + v[1] * math.cos(th)])
            out[s] = c + v
        return out

    TAM_NEM = {}

    def f_skill(t, P):
        GIO[0] = t                                                # giờ cho ik_tay nắn góc đệm vai liền mạch
        lean = than_skill(t, P)
        W = sk.the_gioi(P)
        r = da_r(min(t, T_NEM))
        if t <= T_NEM:
            c = tam_da(t)
            om = tay_om(c, r, lean)
            for s, K in (("g", KG_TU), ("x", KX_TU)):
                d_tu = dich_k(min(t, T_NANG0), K, W, s)
                w = em_((t - T_NANG0) / 0.24)
                if 0 < w < 1:
                    S_ = W[TAY[s][0]][:2, 2]
                    va, vb = d_tu - S_, om[s] - S_
                    ga_, gb_ = math.atan2(va[1], va[0]), math.atan2(vb[1], vb[0])
                    dg = (gb_ - ga_ + math.pi) % (2 * math.pi) - math.pi
                    rr = float(np.hypot(*va)) * (1 - w) + float(np.hypot(*vb)) * w
                    ik_tay(P, s, S_ + rr * np.array([math.cos(ga_ + dg * w), math.sin(ga_ + dg * w)]))
                else:
                    ik_tay(P, s, d_tu if w <= 0 else om[s])
            P.move("mieng", float(c[0]), float(c[1]))
            sc = max(0.02, r / 100.0) if t >= T_TU0 else 0.02
            P.scale("mieng", sc, sc)
        else:
            if "om" not in TAM_NEM:
                TAM_NEM["om"] = tay_om(tam_da(T_NEM), da_r(T_NEM), hoat.cv(T_NEM, LEAN_SK))
            for s, K in (("g", KG_QUA), ("x", KX_QUA)):
                Wn = W
                p0 = TAM_NEM["om"][s]
                kk = [(K[0][0], tuple(to_px_(np.array([p0]))[0]), "g")] + K[1:]
                ik_tay(P, s, dich_k(t, kk, Wn, s))
            P.move("mieng", float(REL[0]), float(REL[1]))
            P.scale("mieng", 0.02, 0.02)
        ha(P, hoat.cv(t, [(0.0, 0.0), (T_NEN1 - 0.05, 0.2), (T_NEN1, 0.6, "out"), (0.70, 0.2), (T_NEN2, 0.6, "out"), (T_NANG0, 0.2),
                          (T_NANG1, 0.7), (T_GONG1, 0.8), (T_NEM, 1.0, "out"), (T_QUA1, 0.5), (D_SKILL - 0.3, 0.0, "io")]))
        if T_NANG1 < t < T_GONG1 or T_NEM - 0.03 < t < T_NEM + 0.12 or T_NEN1 < t < T_NEN1 + 0.08 or T_NEN2 < t < T_NEN2 + 0.08:
            nham(P)
        giat(P, t, ((T_NEN1, 0.06), (T_NEN2, 0.06), (T_DAP_TAY, 0.06)))

    # ================================================================ thắng / thua (Claude 2026-12-04, hộp kết quả trận + sân; ArtGen/Spine/thang_thua/DAC_TA.md)
    # win (lặp 2,5 s, khung đầu = khung cuối = khung 0 idle) "vượn con khoái chí": nhún sâu, hai nắm đấm buông xuống lấy đà → BẬT NHẢY, hai nắm
    #   đấm vung lên chữ V, há miệng, mắt nhắm khoái chí → rơi NỆN hai nắm đấm xuống đất cùng lúc đáp (cham_dat) → tay gần ĐẤM NGỰC ba nhịp,
    #   tay xa giơ nắm đấm nhún theo nhịp, hất cằm → GẦM (gam): ngửa cổ há to, mắt nhắm, hai tay dang ra hai bên gồng, rung → về dáng đứng.
    # lose (lặp 2,8 s, cả vòng ở dáng xìu): hông sụp, đầu thụt gục, hai nắm đấm buông chạm đất; sụt sịt hai cái, hít một hơi rồi THỞ DÀI
    #   (mắt nhắm, phồng má xẹp sâu), run nhẹ; nắm đấm gần DI DI vẽ vòng trên đất hờn dỗi, mắt nhìn theo.
    W_D = 2.5
    W_NHUN, W_BAT, W_DINH, W_DAP = 0.17, 0.22, 0.36, 0.56           # nhún sâu / rời đất / đỉnh / đáp + nện (cham_dat)
    W_DN0, W_DN1 = 0.62, 1.46                                       # tay gần đấm ngực ba nhịp (dam_nguc: 0,84; 1,04; 1,24)
    W_DN = [W_DN0 + 0.22 + 0.2 * i for i in range(3)]
    W_GAM0, W_GAM1, W_VE = 1.52, 2.00, 2.44                         # gầm / hết gầm / về xong
    W_H = 0.14 * cao                                                # độ cao cú nhảy

    def bay_y(t):
        if W_BAT < t < W_DAP:
            v = (t - W_BAT) / (W_DAP - W_BAT)
            return W_H * 4.0 * v * (1.0 - v)
        return 0.0

    LEAN_W = [(0.0, 0.0), (W_NHUN, 7.0, "io"), (W_DINH, -3.0, "out"), (W_DAP, -8.0, "io"), (0.70, 3.0, "io"), (W_DN1 - 0.1, 4.0),
              (W_GAM0, 12.0, "out"), (W_GAM1, 11.0), (W_VE, 0.0, "io"), (W_D, 0.0)]
    HIPY_W = [(0.0, 0.0), (W_NHUN, -48.0, "io"), (W_BAT, -40.0), (0.30, 6.0, "out"), (W_DAP - 0.03, 0.0), (W_DAP + 0.04, -46.0, "out"),
              (0.72, -8.0, "io"), (0.80, 0.0, "io"), (W_DN1 - 0.08, 0.0), (W_GAM0 - 0.06, -22.0, "io"), (W_GAM0 + 0.06, -14.0, "out"),
              (W_GAM1, -16.0), (W_VE, 0.0, "io"), (W_D, 0.0)]
    NGUNG_W = [(0.0, 0.0), (W_NHUN, -5.0, "io"), (W_DINH, 9.0, "out"), (W_DAP, -6.0, "in"), (0.72, 2.0, "io"), (W_DN1 - 0.1, 4.0),
               (W_GAM0 + 0.06, 14.0, "out"), (W_GAM1, 13.0), (W_VE, 0.0, "io"), (W_D, 0.0)]
    KG_W = [(0.0, IG, "b"), (W_NHUN, (528, 745), "g"), (W_BAT, (512, 722), "g", "in"), (W_DINH, (455, 235), "b", "out"),
            (W_DINH + 0.04, (458, 245), "b"), (0.47, (520, 450), "b", "io"), (W_DAP, (560, 792), "g", "in"), (W_DAP + 0.08, (565, 778), "g", "out"), (W_DN0, (540, 720), "b"),
            (W_DN1, (525, 650), "b"), (W_GAM0, (405, 440), "b", "out"), (W_GAM1, (400, 432), "b"), (W_VE, IG, "b"), (W_D, IG, "b")]
    KX_W = [(0.0, IX, "b"), (W_NHUN, (996, 755), "g"), (W_BAT, (1008, 732), "g", "in"), (W_DINH, (1075, 230), "b", "out"),
            (W_DINH + 0.04, (1072, 240), "b"), (0.47, (1010, 450), "b", "io"), (W_DAP, (985, 800), "g", "in"), (W_DAP + 0.08, (982, 774), "g", "out"),
            (W_DN0 + 0.24, (1100, 300), "b"),
            (W_DN1 - 0.06, (1100, 300), "b"), (W_GAM0, (1135, 450), "b", "out"), (W_GAM1, (1140, 442), "b"), (W_VE, IX, "b"), (W_D, IX, "b")]

    def f_win(t, P):
        GIO[0] = t
        f_idle(0.0, P)
        Pref = P.copy()                                             # chân chạm đất ở chỗ này
        P.move("bone36", 0.0, bay_y(t))
        than_dong(P, t, LEAN_W, HIPY_W)
        P.rot("bone12", hoat.cv(t, NGUNG_W))
        # chân: bám đất (IK, bàn chân giữ góc); trên không theo thân lên, co gối thêm
        co = math.sin(math.pi * (t - W_BAT) / (W_DAP - W_BAT)) if W_BAT < t < W_DAP else 0.0
        giu_chan(P, Pref, dich=(0.0, bay_y(t) + 0.35 * W_H * co))
        if t > W_DAP:                                               # đáp: bẹp rồi nảy
            b = math.exp(-(t - W_DAP) / 0.07) * math.cos((t - W_DAP) * 2 * math.pi / 0.22)
            P.scale("bone3", 1 - 0.11 * b, 1 + 0.09 * b)
        if W_GAM0 < t < W_GAM1:                                     # gầm: rung hai dáng
            r = hoat.rung(t, W_GAM0 + 0.04, W_GAM1 - 0.04, 2) * hoat.bao(t, W_GAM0, W_GAM1, 0.06, 0.08)
            P.rot("bone12", 1.8 * r)
            P.move("bone3", 1.6 * r, 0.0)
        W = sk.the_gioi(P)
        for s_, K_ in (("g", KG_W), ("x", KX_W)):
            d_ = dich_k(t, K_, W, s_)
            if W_BAT < t < W_DINH:                                  # vung lên chữ V: thu bán kính giữa cung (khỏi dang quá rộng)
                S_ = W[TAY[s_][0]][:2, 2]
                d_ = S_ + (d_ - S_) * (1.0 - 0.13 * math.sin(math.pi * (t - W_BAT) / (W_DINH - W_BAT)))
            ik_tay(P, s_, d_)
        # tay xa nhún nắm đấm lên theo nhịp đấm ngực (lệch nửa nhịp)
        dap = 0.0
        if W_DN0 < t < W_DN1:
            for tk in W_DN[:2]:
                k = math.exp(-((t - tk - 0.10) / 0.05) ** 2)
                if k > 1e-3:
                    W = sk.the_gioi(P)
                    ik_tay(P, "x", co_tay(W, "x") + np.array([0.0, 40.0 * k]))
            dap = dam_nguc(P, t, W_DN0, W_DN1, 3)
            for tk in W_DN:                                         # ngực nảy, đầu giật theo cú đập
                ky = math.exp(-((t - tk - 0.02) / 0.035) ** 2)
                P.rot("bone4", 2.5 * ky)
                P.rot("bone12", -3.0 * ky)
        giat(P, t, ((W_DAP, 0.06),))
        ha(P, hoat.cv(t, [(0.0, 0.0), (W_BAT, 0.15), (W_DINH, 0.55, "out"), (W_DAP, 0.2, "in"), (0.70, 0.1), (W_DN0 + 0.2, 0.2),
                          (W_GAM0 - 0.08, 0.15), (W_GAM0 + 0.06, 1.0, "out"), (W_GAM1, 0.95), (W_GAM1 + 0.22, 0.0, "io")]) + 0.35 * dap)
        if W_DINH - 0.08 < t < W_DINH + 0.10 or W_DAP - 0.01 < t < W_DAP + 0.09 or W_GAM0 + 0.03 < t < W_GAM1 - 0.02 or dap > 0.6:
            nham(P)
        P.rot("kho", 10.0 * co - 9.0 * (math.exp(-(t - W_DAP) / 0.10) * math.cos((t - W_DAP) * 2 * math.pi / 0.28) if t > W_DAP else 0.0))

    L_D = 2.8
    L_HIT0, L_HIT1, L_THO0, L_THO1 = 0.62, 1.18, 1.30, 1.74          # hít vào / thở dài
    L_SIT = (0.30, 0.44)                                            # sụt sịt hai cái
    L_VE0, L_VE1 = 2.02, 2.62                                       # nắm đấm gần di di vẽ vòng trên đất
    KG_L = (512, 762)                                               # cổ tay khi nắm đấm buông chạm đất (px concept, khung đất)
    KX_L = (1000, 775)

    def tho_l(t):
        return hoat.cv(t, [(0, 0), (L_HIT0, 0.0), (L_HIT1, 1.0, "io"), (L_THO0, 1.0, "io"), (L_THO1, -1.0, "out"), (2.15, -0.85, "io"),
                           (L_D, 0.0, "io")])

    def f_lose(t, P):
        GIO[0] = t
        f_idle(0.0, P)
        Pref = P.copy()
        b, b1 = tho_l(t), tho_l(t - 0.10)
        vi = math.sin(2 * math.pi * t / L_D)
        sit = sum(math.exp(-((t - ts) / 0.035) ** 2) for ts in L_SIT)
        ve = hoat.bao(t, L_VE0, L_VE1, 0.14, 0.16)
        P.rot("bone4", -7.0 + 2.5 * b + 1.0 * vi)
        P.rot("bone3", -1.5 + 1.0 * b)
        P.move("bone2", 0.0, -40.0 + (12.0 if b > 0 else 8.0) * b)
        P.scale("bone4", 1 - 0.02 + 0.03 * b, 1 - 0.03 + 0.04 * b)
        P.move("bone11", -30.0 + 9.0 * b1, 0.0)                        # đầu thụt xuống giữa hai vai
        r = hoat.rung(t, L_THO1 - 0.04, 2.06, 2) * hoat.bao(t, L_THO1 - 0.04, 2.06, 0.06, 0.1)
        P.rot("bone12", -16.0 + 6.0 * b1 + 3.5 * sit - 4.0 * ve + 0.6 * r + 0.8 * vi)
        P.rot("bone4", 0.6 * r)
        P.rot("kho", 2.0 * math.sin(2 * math.pi * (t - 0.3) / L_D))
        giu_chan(P, Pref)
        W = sk.the_gioi(P)
        dg = diem_k(W, KG_L, "g")
        if ve > 1e-3:                                               # hai vòng nhỏ trên mặt đất
            ph = 2 * math.pi * 2 * min(1.0, max(0.0, (t - L_VE0 - 0.10) / (L_VE1 - L_VE0 - 0.24)))
            dg = dg + ve * np.array([48.0 * math.sin(ph), 16.0 * (1 - math.cos(ph)) + 10.0])
        ik_tay(P, "g", dg)
        W = sk.the_gioi(P)
        ik_tay(P, "x", diem_k(W, KX_L, "g") + np.array([0.0, 6.0 * max(0.0, b1)]))
        ha(P, 0.22 * hoat.bao(t, L_THO0, L_THO1 + 0.25, 0.08, 0.2))
        if L_THO0 + 0.06 < t < 2.02 or 0.95 < t < 1.03:
            nham(P)

    clip_p2 = [
        Clip("attack", D_ATTACK, f_attack, ev=[(A_BAT, "bat", ""), (A_DAP, "dap", ""), (A_DAM1, "dam1", ""), (A_DAM2, "dam2", ""),
                                                (A_DAM3, "trung", ""), (A_VE0, "bat_ve", ""), (A_VE1, "ve", "")], trung=A_DAM3),
        Clip("cast", D_CAST, f_cast, ev=[(T_NEN, "nen", ""), (T_NEN, "trung", "")], trung=T_NEN),
        Clip("skill", D_SKILL, f_skill, ev=[(T_TU0, "tu", ""), (T_NEN1, "nen", ""), (T_NEN2, "nen", ""), (T_NANG0, "nang", ""),
                                             (T_GONG1, "vut", ""), (T_NEM, "nem", ""), (T_NEM, "trung", ""), (T_DAP_TAY, "dap_tay", "")],
             trung=T_NEM),
    ]
    info["da_r"] = da_r

    ev_ap = [(t_ghep or T_NGUOC1, "ghep", ""), (T_D1, "dam_nguc", ""), (T_D2, "dam_nguc", ""), (T_GAM0, "gam", "")]
    clips = [
        Clip("appear", D_APPEAR, f_appear, ev=ev_ap),
        Clip("idle", D_IDLE, f_idle, loop=True, ev=[(T_DAM0 + 0.22, "dam_nguc", ""), (T_DAM0 + 0.42, "dam_nguc", "")]),
        Clip("walk", CD["run_01"][0], f_walk, loop=True),
        *clip_p2,
        Clip("hit", CD["hit_01"][0], f_hit),
        Clip("die", D_DIE + TAN, f_die, ev=[(2 / FPS, "roi", ""), (0.45, "nga", "")]),
        Clip("win", W_D, f_win, loop=True, ev=[(W_DAP, "cham_dat", ""), *[(tk, "dam_nguc", "") for tk in W_DN], (W_GAM0 + 0.06, "gam", "")]),
        Clip("lose", L_D, f_lose, loop=True),
    ]
    info["t_ghep"] = t_ghep
    return clips


# ---------------------------------------------------------------- chạy
def go_vong(frames):
    """nắn góc liền mạch giữa các khung đã nướng (IK trả góc trong ±180°: tay quét qua đỉnh đầu thì nhảy 360° một khung)."""
    prev = {}
    for P in frames:
        for b, g in P.t.items():
            if b in prev:
                g[2] += 360.0 * round((prev[b] - g[2]) / 360.0)
            prev[b] = g[2]
    return frames


def nuong_het(sk, clips):
    """clip không lặp (và win / lose: tay IK quét vòng) được nắn góc liền mạch (go_vong)."""
    return {c.ten: (go_vong(hoat.nuong(sk, c)) if not c.loop or c.ten in ("win", "lose") else hoat.nuong(sk, c)) for c in clips}


def dung_het():
    sk, info = dung()
    ve0 = soi.Ve(sk)
    clips = lam_clip(sk, info)
    idle0 = hoat.nuong(sk, clips[1])[0]
    cao = soi.chieu_cao(ve0, idle0)
    clips = lam_clip(sk, info, cao)
    return sk, info, clips, cao


def main(a):
    sk, info, clips, cao = dung_het()
    ve0 = soi.Ve(sk)
    idle0 = hoat.nuong(sk, clips[1])[0]
    print(f"chiều cao {cao:.0f}; appear ráp xong lúc {info['t_ghep']}")
    if a and a[0] == "bang":
        # bảng cho Assets/01 Script/Game/Battle/HatVien.cs (dạng 1): đơn vị chiều cao game, x về phía đối thủ, y lên, gốc ở chân (gốc rig)
        cl = {c.ten: c for c in clips}
        n = int((T_NEM - 0.12) / 0.04 + 1e-9) + 1
        t0 = T_NEM - 0.04 * (n - 1)
        pts = []
        for i in range(n):
            P = khung.Pose()
            cl["skill"].fn(t0 + 0.04 * i, P)
            m = sk.the_gioi(P)["mieng"][:2, 2]
            pts.append(f"new Vector2({m[0] / cao:.3f}f, {m[1] / cao:.3f}f)")
        print(f"// tâm tảng đá dạng 1 (xương mieng) clip skill, {t0:.2f} → {T_NEM:.2f} s bước 0,04 ({n} điểm; điểm cuối = chỗ rời tay)")
        print("static readonly Vector2[] VnTang1 = { " + ", ".join(pts) + " };")

        def dau_nam(P, b):
            p = (sk.the_gioi(P)[b] @ np.array([70.0, 0.0, 1.0]))[:2]
            return f"new Vector2({p[0] / cao:.3f}f, {max(0.0, p[1]) / cao:.3f}f)"
        for nm, c, t in (("skill nện 1 (VnDamR1 gần / VnDamL1 xa)", "skill", T_NEN1), ("skill nện 2", "skill", T_NEN2),
                         ("skill quá đà nện (VnTayR1 / VnTayL1)", "skill", T_DAP_TAY), ("cast nện", "cast", T_NEN), ("attack cú 3", "attack", A_DAM3)):
            P = khung.Pose()
            cl[c].fn(t, P)
            W = sk.the_gioi(P)
            print(f"// {nm} {t:.2f}s: đầu nắm đấm gần {dau_nam(P, 'bone16')}, xa {dau_nam(P, 'bone20')}; mieng ({W['mieng'][0, 2] / cao:.3f}, "
                  f"{W['mieng'][1, 2] / cao:.3f}); move x {W['move'][0, 2] / cao:.3f}")
        for t in (A_DAP, A_DAM1, A_DAM2, A_DAM3):
            P = khung.Pose()
            cl["attack"].fn(t, P)
            print(f"// attack {t:.2f}s: move x {sk.the_gioi(P)['move'][0, 2] / cao:.3f}")
        return
    if a and a[0] == "kiem":
        for c in clips:
            fr = hoat.nuong(sk, c)
            xau = []
            Wl = [sk.the_gioi(P) for P in fr]
            for i in range(1, len(fr)):
                for b in sk.bi:
                    ga, gb = _goc(Wl[i - 1][b]), _goc(Wl[i][b])
                    da = abs((gb - ga + 180.0) % 360.0 - 180.0)
                    if da > 35.0:
                        xau.append(f"{i / 30:.2f}s {b} xoay {da:.0f}°")
            for s, b in (("than", "bone4"), ("dau", "bone12"), ("dam_g", "bone16"), ("dam_x", "bone20"), ("ban_g", "bone10"), ("ban_x", "bone7")):
                for i in range(1, len(fr)):
                    d = float(np.hypot(*(Wl[i][b][:2, 2] - Wl[i - 1][b][:2, 2])))
                    if d > 0.22 * cao:
                        xau.append(f"{i / 30:.2f}s {s} dời {d / cao:.2f} cao/khung")
            print(f"{c.ten}: {len(fr)} khung" + ("" if not xau else " | " + "; ".join(xau[:14]) + (" ..." if len(xau) > 14 else "")))
        return
    if a and a[0] == "tu_soi":
        # TỜ SOI tổng: concept duyệt cạnh khung 0 idle, rồi dáng cực trị mọi clip: phóng to các chỗ nối (bộ chính) / cả con (lúc rã, ráp)
        from PIL import ImageFont
        try:
            fnt = ImageFont.truetype("arial.ttf", 18)
        except Exception:
            fnt = None
        frs = {c.ten: hoat.nuong(sk, c) for c in clips}
        R = 0.16 * cao
        CHO = [("dau-than", "bone12", (0.0, -60.0)), ("khuyu gan", "bone15", (0.0, 0.0)), ("co tay gan", "bone16", (0.0, 0.0)),
               ("vai xa", "bone18", (0.0, 0.0)), ("khuyu xa", "bone19", (0.0, 0.0)), ("goi gan", "bone9", (0.0, 0.0)), ("goi xa", "bone6", (0.0, 0.0)),
               ("kho", "kho", (40.0, 0.0))]
        DANG = [("idle", 0.0), ("idle", 2.32), ("idle", 2.42), ("idle", 2.62), ("walk", 0.10), ("walk", 0.30), ("walk", 0.37), ("walk", 0.50),
                ("hit", 0.07), ("hit", 0.14), ("hit", 0.29), ("appear", 1.43), ("appear", 1.96), ("appear", 0.25), ("appear", 0.74),
                ("appear", 0.98), ("die", 0.13), ("die", 0.40), ("die", 0.66),
                ("attack", 0.36), ("attack", 0.60), ("attack", 0.86), ("attack", 1.04), ("attack", 1.18), ("cast", 0.40), ("cast", 0.72),
                ("skill", 0.50), ("skill", 1.15), ("skill", 1.46), ("skill", 1.78), ("skill", 1.84), ("skill", 2.04)]
        o_w = int(2 * R * 0.9)
        hang = []
        Ccon = Image.open(os.path.join(QM.TAI, "L1_duyet.png")).convert("RGB")
        Bx = soi._union([ve0.bao(idle0)], 0.04)
        im0 = ve0.ve(idle0, Bx, 0.62, bg=(150, 150, 150), ss=2).convert("RGB")
        Cc = Ccon.crop((330, 90, 1210, 930)).resize((im0.width, im0.height))
        h0 = Image.new("RGB", (Cc.width + im0.width + 20, im0.height + 26), (150, 150, 150))
        h0.paste(Cc, (0, 26))
        h0.paste(im0, (Cc.width + 20, 26))
        ImageDraw.Draw(h0).text((6, 4), "concept duyet | khung 0 idle (rig)", fill=(255, 255, 255), font=fnt)
        hang.append(h0)
        for c, t in DANG:
            fr = frs[c]
            P = fr[min(len(fr) - 1, int(round(t * 30)))]
            W = sk.the_gioi(P)
            row = Image.new("RGB", (len(CHO) * (o_w + 6) + 150, o_w), (150, 150, 150))
            ImageDraw.Draw(row).text((6, 6), f"{c} {t:.2f}", fill=(255, 255, 255), font=fnt)
            if c in ("die",) or (c == "appear" and t < 1.1):
                Bx = soi._union([ve0.bao(P)], 0.04)
                im = ve0.ve(P, Bx, 1.0, bg=(150, 150, 150), ss=2).convert("RGB")
                im.thumbnail((len(CHO) * (o_w + 6), o_w))
                row.paste(im, (150, 0))
            else:
                for j, (ten_c, b, o) in enumerate(CHO):
                    p = (W[b] @ np.array([o[0], o[1], 1.0]))[:2]
                    im = ve0.ve(P, (p[0] - R, p[1] - R, p[0] + R, p[1] + R), 1.0, bg=(150, 150, 150), ss=2).convert("RGB")
                    im = im.resize((o_w, o_w))
                    ImageDraw.Draw(im).text((4, 2), ten_c, fill=(255, 255, 0), font=fnt)
                    row.paste(im, (150 + j * (o_w + 6), 0))
            hang.append(row)
        Wt = max(h.width for h in hang)
        out = Image.new("RGB", (Wt, sum(h.height + 6 for h in hang)), (110, 110, 110))
        y = 0
        for h in hang:
            out.paste(h, (0, y))
            y += h.height + 6
        os.makedirs(RA, exist_ok=True)
        pth = os.path.join(RA, "_tu_soi.jpg")
        out.save(pth, quality=86)
        print(pth, out.size)
        return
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
        bxs = [ve0.bao(P) for P in Ps if any(x[5] > 0.02 for x in ve0.skin(P)[0])] or [ve0.bao(idle0)]
        if a[1] == "skill":                                         # khung nhìn gồm cả tảng
            for P in Ps:
                Wm = sk.the_gioi(P)["mieng"]
                r_ = math.hypot(Wm[0, 0], Wm[1, 0]) * 100.0
                bxs.append((Wm[0, 2] - r_, Wm[1, 2] - r_, Wm[0, 2] + r_, Wm[1, 2] + r_))
        Bx = soi._union(bxs, 0.04)
        sc = float(a[3]) if len(a) > 3 else 0.4
        cot = min(len(Ps), 6)
        hang = (len(Ps) + cot - 1) // cot
        out = None
        for i, P in enumerate(Ps):
            im = ve0.ve(P, Bx, sc, bg=(150, 150, 150), ss=2).convert("RGB")
            if a[1] == "skill" and ts[i] < T_NEM + 0.01:            # tảng giả (VFX lớp SAU tướng): vòng tròn ở xương mieng, bán kính = tỉ lệ × 100
                Wm = sk.the_gioi(P)["mieng"]
                r_ = math.hypot(Wm[0, 0], Wm[1, 0]) * 100.0
                cx_, cy_ = (Wm[0, 2] - Bx[0]) * sc, (Bx[3] - Wm[1, 2]) * sc
                lop = Image.new("RGBA", im.size, (150, 150, 150, 255))
                ImageDraw.Draw(lop).ellipse([cx_ - r_ * sc, cy_ - r_ * sc, cx_ + r_ * sc, cy_ + r_ * sc], fill=(120, 95, 70, 255), outline=(40, 30, 20, 255), width=2)
                im = Image.alpha_composite(lop, ve0.ve(P, Bx, sc, bg=None, ss=2).convert("RGBA")).convert("RGB")
            ImageDraw.Draw(im).text((6, 4), f"{ts[i]:.2f}", fill=(255, 255, 255))
            if out is None:
                out = Image.new("RGB", (im.width * cot, im.height * hang), (150, 150, 150))
            out.paste(im, ((i % cot) * im.width, (i // cot) * im.height))
        os.makedirs(RA, exist_ok=True)
        pth = os.path.join(RA, f"soi_{a[1]}.png")
        out.save(pth)
        print(pth, out.size)
        return
    FR = nuong_het(sk, clips)
    xuat.xuat_het(sk, clips, RA, TEN_RIG, tieu_de="Sơn Viên Nhi (quy_nui_non): dạng 1 của Sơn Viên, tướng 5 đảo Thổ", dang=1,
                  so_dang=2, dung_yen=("cast", "skill"), ma_goc=None, khop_idle=0.2, cao=cao, impact=IMPACT, frames=FR,
                  tol={"rotate": 0.08, "translate": 0.15, "scale": 0.0015}, dich_mb=0.3, tran_mb=0.5)


if __name__ == "__main__":
    main(sys.argv[1:])

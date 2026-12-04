# -*- coding: utf-8 -*-
"""Quỷ lửa bắn cung (cung_lua, tướng thứ 3 đảo Hỏa): RESKIN đúng nghĩa trên rig con gốc monster_3357 (hiệp sĩ cung thủ).

Người dùng 2026-11-13: "xem con gốc tách như nào thì mình tách và gen như thế". →
- Xương: đủ mọi xương của họ, dáng gốc = khung 0 idle_01 (biến đổi riêng `l` đã áp ràng buộc, lấy mẫu bằng runtime Spine thật).
- Hình: MỖI hình của họ một hình của mình, NGUYÊN lưới của họ (đỉnh, tam giác, uv, trọng số; điểm gắn tính bằng ma trận dáng gốc đã áp ràng
  buộc trong att_goc.json), ảnh là mảnh reskin vẽ trên đúng khung ảnh vùng (cung_lua_da.py). Riêng vòm sau mũ `to_01` nới khung lên trên
  cho hai sừng (ô cứng trên xương đầu bone3b; lưới gốc bám bone3b 0,98).
- Thứ tự vẽ: của họ. Họ đổi thứ tự lúc giương cung (dây, cung, hai lớp bàn tay xa, mũi tên ra trước thân); .atomik không đổi thứ tự theo
  clip nên năm slot đó có thêm bản `_t` ở chỗ mới, bật theo thứ tự vẽ từng khung của họ.
- Clip: idle, walk, hit = của họ. attack = skill_01 của họ + mũi tên bay. cast, skill, appear, die: theo lời tả của người dùng, dựng trên
  chính bộ xương này (nền là dáng lấy mẫu của skill_01 / idle / hit).
- Mũi tên bay: từ 2026-12-01 do lớp hạt của game lái (HatCung.cs; trước là mảnh rig bay_k trên fly_k). Rig chỉ diễn tới khung buông, để lại
  các xương ngam_* cho game xoay thân trên + cung về phía đối thủ thật (AolaActor.NgamAtomik). Vệt lửa, tụ lửa, nổ: VFX.

    cung_lua_rig.py                          dựng, xuất inbox/cung_lua_1/rig/
    cung_lua_rig.py soi <clip> <giây,..> [tỉ lệ]   khung lớn nền xám → rig/soi_<clip>.png
    cung_lua_rig.py kiem                     góc nhảy lớn nhất giữa hai khung của từng clip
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
from quai.khung import Sk, mat, goc_mat, Pose  # noqa: E402
from quai.hoat import Clip  # noqa: E402
from quai.luoi import Luoi  # noqa: E402
import cung_lua as G  # noqa: E402

DANG = os.environ.get("CL_DANG") or "lon"                # "lon" = dạng 2 (bám con gốc); "non" = dạng 1, cùng xương / lưới / clip, đổi tỉ lệ + da
TEN = os.environ.get("CL_TEN") or ("cung_lua_1" if DANG == "non" else "cung_lua_2")          # dạng 2 (dạng lớn, bám con gốc) của dòng; dạng 1 (non) làm sau trên cùng rig
RA = os.path.join(G.BASE, "non", "rig") if DANG == "non" else os.path.join(G.BASE, "rig")
MANH = os.environ.get("CL_MANH") or (os.path.join(G.BASE, "non", "manh") if DANG == "non" else os.path.join(G.BASE, "manh"))
if DANG == "non" and not os.path.isdir(MANH):
    MANH = os.path.join(G.BASE, "manh")                 # chưa có da dạng non: dựng bố cục bằng da dạng lớn
# DẠNG NON: tỉ lệ đổi ở xương GỐC của chuỗi (xương con thừa hưởng, mảnh co / phóng quanh khớp, gốc vẫn dính). Không đụng tay, chân,
# cung (tay kéo dây treo dưới xương dây cung; chân có điểm chạm đất).
TI_LE = {"bone3": 1.17, "bone4": 0.70} if DANG == "non" else {}     # bone3 = cổ → cả đầu + chùm lửa; bone4 = gốc chùm lửa trên mũ
RA = os.environ.get("CL_RA") or RA
SCAN = G.scan()
I = json.load(open(os.path.join(SCAN, "info.json"), encoding="utf-8"))
AG = json.load(open(os.path.join(SCAN, "att_goc.json"), encoding="utf-8"))
S = json.load(open(os.path.join(SCAN, "sample.json"), encoding="utf-8"))
NB = [b["name"] for b in I["bones"]]
SL = [s["name"] for s in I["slots"]]
FPS = 30.0
SUNG_NOI = 0.62               # như cung_lua_da.py
DOI = ("gongjian_02", "gongjian_01", "youshou_01", "youshou_02", "jian")      # slot có bản _t (thứ tự vẽ lúc giương cung)
XOE = 9.0                     # độ xoè hai mũi tên phụ của chiêu mana
NANG_DAI = 1.45               # mũi tên lửa của chiêu cuối: dài gấp chừng này mũi tên thường (đuôi tì dây → mũi)
NANG_PX = 1.5                 # px atlas cho mỗi đơn vị
GIU_DICH = 0.4                # sau khi tới đích, xương mũi tên bay ở lại đích (đã ẩn) chừng này giây
TRE_TRUNG = 0.012             # khung "trúng" đặt SAU khung mũi tên tắt hẳn chừng này: game GIỮ dáng ở khung trúng (HoldOf ~0,3 s, khựng),
#                               trúng rơi vào giữa hai khoá thì mũi tên hiện mờ lơ lửng trước mặt (thấy trong game 2026-11-13). Vì vậy
#                               giờ buông và quãng bay đều là bội của 1 / FPS: khung tên tới đích trùng một khung mẫu.
N_LUA = 5                     # số cặp lưỡi lửa (trên / dưới) dọc thân mũi tên lửa
# 2026-12-01 (người dùng thử ở màn thử chiêu: "mũi tên bay quá chậm, quá tĩnh, đâm vào địch thì đứng im rồi biến mất", "bắn hướng một chỗ nhưng
# tên bay chếch chéo, sửa bằng animation"): mũi tên KHÔNG bay trong rig nữa. Đúng khung buông, mũi tên trên dây ẩn; lớp hạt của game
# (Assets/01 Script/Game/Battle/HatCung.cs) sinh lại mũi tên ở đúng chỗ đó và lái trọn đường bay (nhanh, vệt lửa, găm, nổ).
# Clip vẫn ngắm NGANG như con gốc; game xoay thân trên + cung về phía đối thủ thật (phe mình bắn chéo lên, phe địch chéo xuống) theo các
# xương "ngam_*" dưới đây (AolaActor.NgamAtomik): ngam_q* xoay quanh eo (ngam_tam) phần NGAM_K của góc, ngam_v* xoay quanh vai (ngam_vai)
# phần còn lại; ngam_w: x = 100 × độ ngắm (0..1), y = 100 × NGAM_K; ngam_ra / ngam_rb: trục mũi tên, ngam_rp / ngam_rv: eo, vai ở khung
# NGAY TRƯỚC lúc buông (thế giới rig) — game tính góc một lần từ dáng mốc này nên lùi đà, giật cung của clip vẫn giữ nguyên.
BAY_TEN = 0.12                # giờ trúng = buông + chừng này (mũi tên thường; game lái bay đúng chừng ấy giây). Giờ trúng phải là bội của
#                               1/25 s: game làm tròn hitTimes theo game.fps 25 (0,5 → khung 12,5 → 12 = 0,48); buông 0,4 / 1,0 → trúng 0,52 / 1,12
BAY_LUA = 4 / FPS             # mũi tên lửa của chiêu cuối (buông 62/30 → trúng 2,2 = 55/25)
NGAM_K = 0.55                 # phần góc ngắm do eo gánh (thân, đầu ngả theo); phần còn lại vai + cung
NGAM_Q = {"bone2b": "ngam_q0", "bone30": "ngam_q1"}                     # xương chèn lên trên (xoay quanh eo)
NGAM_V = {"bone2b2": "ngam_v3", "bone2b3": "ngam_v4", "bone30": "ngam_v1"}  # xương chèn lên trên (xoay quanh vai)
WG ={b["name"]: np.array([[b["a"], b["b"], b["x"]], [b["c"], b["d"], b["y"]], [0, 0, 1.0]]) for b in AG["bones"]}
L0 = S["idle_01"]["frames"][0]["l"]


# ---------------------------------------------------------------- chuyển động của họ (mẫu khung, đã áp ràng buộc)
def _cd():
    out = {}
    ix, ic, ij, iv = SL.index("xiong"), SL.index("gongjian_01"), SL.index("jian"), SL.index("zuojianjia")
    for clip, v in S.items():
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
            if np.abs(Am - np.array([0, 0, 0, 1, 1])).max() > 1e-4:
                res[b0["name"]] = Am
        truoc = [(F["o"].index(ic) > F["o"].index(ix), F["o"].index(ij) > F["o"].index(iv)) for F in fr]     # (cung trước ngực?, tên trước vai gần?)
        hien = [[(F["n"][k] is not None) * float(F["a"][k]) for k in range(len(SL))] for F in fr]
        out[clip] = (float(v["dur"]), res, truoc, hien)
    return out


CD = _cd()


def mau(clip, t, lap=False):
    dur, R, _, _ = CD[clip]
    x = ((t % dur) if lap else min(max(t, 0.0), dur)) * FPS
    out = {}
    for b, arr in R.items():
        n = len(arr)
        i0 = min(int(x), n - 1)
        i1 = min(i0 + 1, n - 1)
        w = x - i0
        out[b] = arr[i0] * (1 - w) + arr[i1] * w
    return out


def khung_ho(clip, t, lap=False):
    dur = CD[clip][0]
    x = ((t % dur) if lap else min(max(t, 0.0), dur)) * FPS
    return min(len(CD[clip][2]) - 1, int(round(x)))


def pha(a, b, w):
    out = {}
    for k in set(a) | set(b):
        va = a.get(k, np.array([0, 0, 0, 1, 1.0]))
        vb = b.get(k, np.array([0, 0, 0, 1, 1.0]))
        out[k] = va * (1 - w) + vb * w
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


def hien_theo_ho(P, clip, t, lap=False):
    """độ đậm mọi slot theo khung của họ; năm slot đổi thứ tự vẽ thì bật bản gốc hay bản _t theo thứ tự vẽ của họ ở khung đó."""
    i = khung_ho(clip, t, lap)
    _, _, truoc, hien = CD[clip]
    tc, tj = truoc[i]
    for k, sl in enumerate(SL):
        if sl == "shadow":
            continue
        a = 1.0 if hien[i][k] > 0.5 else 0.0
        if sl in DOI:
            tr = tj if sl == "jian" else tc
            P.alpha[sl] = 0.0 if tr else a
            P.alpha[sl + "_t"] = a if tr else 0.0
        else:
            P.alpha[sl] = a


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
        cha = "move" if cha == "root" else cha
        x0, y0 = z[0], z[1]
        # xương NGẮM chèn lên trên (2026-12-01): cùng chỗ, không xoay, không tỉ lệ so với cha cũ nên khoá dời / xoay của xương gốc giữ nguyên nghĩa
        for bang in (NGAM_Q, NGAM_V):
            if b["name"] in bang:
                sk.xuong(bang[b["name"]], cha, x0, y0)
                cha, x0, y0 = bang[b["name"]], 0.0, 0.0
        sk.xuong(b["name"], cha, x0, y0, goc=z[2], dai=b["len"], sx=z[3] * k_, sy=z[4] * k_)
    sk.xuong("ngam_tam", "bone2b", 0.0, 0.0)                                 # eo: tâm xoay thân
    v3, v4 = sk.bones[sk.bi["ngam_v3"]], sk.bones[sk.bi["ngam_v4"]]
    sk.xuong("ngam_vai", "bone2b", (v3["x"] + v4["x"]) / 2, (v3["y"] + v4["y"]) / 2)   # giữa hai vai: tâm xoay tay + cung
    for nm in ("ngam_w", "ngam_ra", "ngam_rb", "ngam_rp", "ngam_rv"):
        sk.xuong(nm, "root", 0.0, 0.0)
    Wi = sk.the_gioi()                        # dáng gốc của mình = khung 0 idle của họ
    G._C.pop("att", None)
    _, imgs_ho, _ = G.nap("att_goc.json")
    hien0 = {SL[k]: v > 0.5 for k, v in enumerate(CD["idle_01"][3][0])}
    by = {a["slot"]: a for a in AG["atts"]}
    IM = {}

    def anh_cua(r):
        if r not in IM:
            g = Image.open(os.path.join(MANH, r + ".png")).convert("RGBA")
            IM[r] = anh.loang_mau(g)
            sk.anh(r, IM[r])
        return IM[r]

    def hang(a, xy):
        """[(xương, x, y riêng, trọng số)...] mỗi đỉnh: điểm gắn theo ma trận DÁNG GỐC của họ (att_goc), như lưới gốc."""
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

    def gan(slot_ten, a, an, bien=None, ten_hinh=None):
        """hình của mình trong slot_ten = NGUYÊN lưới của hình a của họ + ảnh reskin cùng vùng. bien(xy) → xy: nắn đỉnh (thế giới dáng gốc)
        cho bản sao (mũi tên xoè, mũi tên nặng)."""
        r = a["region"]
        im = anh_cua(r)
        wr, hr = imgs_ho[r].size
        uv_px, tris = G.luoi(a)
        xy = np.array(a["xy"], float).reshape(-1, 2)
        if r == "to_01":                       # vòm sau mũ + hai sừng: ô cứng cả khung đã nới, bám xương đầu
            noi = int(round(hr * SUNG_NOI))
            M, *_ = np.linalg.lstsq(np.c_[uv_px, np.ones(len(uv_px))], xy, rcond=None)
            uv_px = np.array([[0, -noi], [wr, -noi], [wr, hr], [0, hr]], float)
            xy = np.c_[uv_px, np.ones(4)] @ M
            tris = np.array([[0, 1, 2], [0, 2, 3]])
            a = dict(a, w=None, bone="bone3b")
            uv = (uv_px + np.array([0, noi])) / np.array([wr, hr + noi], float)
        else:
            uv = uv_px / np.array([wr, hr], float)
        if bien is not None:
            xy = bien(xy)
        rows, V0 = hang(a, xy)
        ten_hinh = ten_hinh or r
        sk.slot(slot_ten, rows[0][0][0], ten_hinh, an=an)
        sk.atts[slot_ten][ten_hinh] = {"type": "mesh", "path": r, "uv": uv, "tris": np.asarray(tris, int).reshape(-1, 3), "hull": len(uv),
                                       "V": V0, "verts": rows, "width": im.width, "height": im.height}
        sk.luoi[(slot_ten, ten_hinh)] = Luoi(uv * np.array([im.width, im.height], float), np.asarray(tris, int).reshape(-1, 3), len(uv), len(uv),
                                             im.width, im.height, ten=slot_ten)
        return V0

    # mũi tên đang kéo trên dây (jian4): đuôi tên D4 (thế giới dáng gốc của họ) để xoè hai mũi phụ và phóng to mũi tên nặng
    a4 = by["jian4"]
    uv4, _ = G.luoi(a4)
    xy4 = np.array(a4["xy"], float).reshape(-1, 2)
    M4, *_ = np.linalg.lstsq(np.c_[uv4, np.ones(len(uv4))], xy4, rcond=None)
    al = np.asarray(imgs_ho["jian"].convert("RGBA"))[..., 3] > 100
    ys, xs = np.nonzero(al)
    duoi_px = np.array([xs.min(), ys[xs == xs.min()].mean()], float)
    mui_px = np.array([xs.max(), ys[xs == xs.max()].mean()], float)
    D4 = np.array([*duoi_px, 1.0]) @ M4
    T4 = np.array([*mui_px, 1.0]) @ M4

    info_nang = {}

    def quay_quanh(c, goc, k=1.0):
        c_, s_ = math.cos(math.radians(goc)), math.sin(math.radians(goc))
        Rm = np.array([[c_, -s_], [s_, c_]]) * k
        return lambda xy: (xy - c) @ Rm.T + c

    # ---- slot theo thứ tự vẽ của họ (sau → trước) + bản _t của năm slot đổi thứ tự lúc giương cung
    for a in sorted(AG["atts"], key=lambda q: q["order"]):
        s_ = a["slot"]
        if s_ == "jian4":
            continue                           # jian4 chỉ hiện lúc đã giương cung: đặt luôn ở chỗ mới (sau tấm vai gần)
        gan(s_, a, an=not hien0[s_])
        if s_ == "jian6":
            gan("gongjian_02_t", by["gongjian_02"], an=True)
        elif s_ == "jian3":
            gan("gongjian_01_t", by["gongjian_01"], an=True)
        elif s_ == "zuojianjia":
            lp = np.linalg.solve(WG[a4["bone"]], np.array([*D4, 1.0]))            # đuôi tên trong hệ xương mũi tên đang kéo
            for nm in ("xoe_a", "xoe_b"):
                sk.xuong(nm, a4["bone"], float(lp[0]), float(lp[1]))
                WG[nm] = WG[a4["bone"]] @ mat(float(lp[0]), float(lp[1]), 0.0)
            Wi = sk.the_gioi()
            for nm, g in (("xoe_a", XOE), ("xoe_b", -XOE)):
                gan("jian4" + nm[-1], dict(a4, bone=nm), an=True, bien=quay_quanh(D4, g))
            gan("jian4", a4, an=True)
            # MŨI TÊN LỬA NĂNG LƯỢNG của chiêu cuối (người dùng: "1 mũi tên lửa năng lực rực cháy, khác với mũi tên thường", rồi "nên làm
            # animation cho riêng nó, lửa cháy liên tục"): MỘT lưới 22 × 8 trên xương ten_3 (con của fly_3: lúc trên dây clip đặt nó theo đuôi
            # tên tì dây, lúc bay game lái tới đối thủ). Lõi thân bám cứng ten_3; mỗi lưỡi lửa trên / dưới thân bám một xương riêng gốc ở
            # thân tên (l_t*, l_d*), đuôi lửa bám l_duoi, đầu tên bám l_dau: clip cho các xương đó phập phồng, lay lệch pha → lửa cháy liên tục.
            # 2026-12-01: mũi tên lửa thôi bay trong rig (game lái), xương giữ nó trên dây đổi từ fly_3 thành ngam_q2 → ngam_v2 để game
            # xoay cùng thân + cung lúc ngắm (gốc toạ độ, clip đặt ten_3 theo đuôi tên tì dây như cũ)
            sk.xuong("ngam_q2", "root", 0.0, 0.0)
            sk.xuong("ngam_v2", "ngam_q2", 0.0, 0.0)
            sk.xuong("ten_3", "ngam_v2", 0.0, 0.0)
            mt = json.load(open(os.path.join(MANH, "ten_lua.json")))
            g = Image.open(os.path.join(MANH, "ten_lua.png")).convert("RGBA")
            dai = NANG_DAI * float(np.hypot(*(T4 - D4)))                           # đuôi tì dây → mũi (đơn vị thế giới)
            k = dai / (mt["mui"][0] - mt["nock"][0])                                 # đơn vị cho mỗi px ảnh gen
            iml = anh.loang_mau(g.resize((max(2, round(g.width * k * NANG_PX)), max(2, round(g.height * k * NANG_PX))), Image.LANCZOS))
            sk.anh("ten_lua", iml)
            xt = mt["nock"][0] * k                                                   # bề dài phần đuôi lửa sau chỗ tì dây
            cao_l = g.height * k
            xs_seg = np.linspace(0.10 * dai, 0.70 * dai, N_LUA)
            x_dau = 0.82 * dai
            sk.xuong("l_duoi", "ten_3", 0.0, 0.0)
            for i_, x_ in enumerate(xs_seg):
                sk.xuong(f"l_t{i_}", "ten_3", float(x_), 0.0)
                sk.xuong(f"l_d{i_}", "ten_3", float(x_), 0.0)
            sk.xuong("l_dau", "ten_3", float(x_dau), 0.0)
            from quai.luoi import luoi_o
            Lf = luoi_o(iml.width, iml.height, 22, 8)
            Vf, Wf = [], []
            for q_ in Lf.pts:
                X = (q_[0] / iml.width * g.width - mt["nock"][0]) * k              # hệ riêng của mũi tên: gốc ở đuôi tì dây, +x về mũi, y lên
                Y = -(q_[1] / iml.height * g.height - mt["nock"][1]) * k
                Vf.append((X, Y))
                wc = math.exp(-(abs(Y) / (0.09 * cao_l)) ** 2)                       # lõi thân: cứng
                ph = "l_t" if Y >= 0 else "l_d"
                d = {}
                if X < 0:                                                            # đuôi lửa: cả mảng lay theo l_duoi (lõi cứng dần về chỗ tì dây)
                    f = min(1.0, -X / (0.45 * xt))
                    d["ten_3"] = wc * (1 - f)
                    d["l_duoi"] = 1 - wc * (1 - f)
                else:
                    d["ten_3"] = wc
                    r_ = 1 - wc
                    if X <= xs_seg[0]:
                        f = X / xs_seg[0]
                        d["l_duoi"] = r_ * (1 - f)
                        d[ph + "0"] = r_ * f
                    elif X >= xs_seg[-1]:
                        f = min(1.0, (X - xs_seg[-1]) / (x_dau - xs_seg[-1]))
                        d[f"{ph}{N_LUA - 1}"] = r_ * (1 - f)
                        d["l_dau"] = d.get("l_dau", 0.0) + r_ * f * 0.5              # đầu tên: nửa cứng, nửa phập phồng
                        d["ten_3"] += r_ * f * 0.5
                    else:
                        j_ = int(np.searchsorted(xs_seg, X)) - 1
                        f = (X - xs_seg[j_]) / (xs_seg[j_ + 1] - xs_seg[j_])
                        d[f"{ph}{j_}"] = r_ * (1 - f)
                        d[f"{ph}{j_ + 1}"] = r_ * f
                d = {b_: w_ for b_, w_ in d.items() if w_ > 0.01}
                tong = sum(d.values())
                Wf.append({b_: w_ / tong for b_, w_ in d.items()})
            sk.slot("ten_nang", "ten_3", "ten_lua", an=True)
            sk.luoi_gan("ten_nang", "ten_lua", Lf, Wf, the_gioi=np.array(Vf), ten="ten_lua")
            lp38 = np.linalg.solve(WG[a4["bone"]], np.array([*D4, 1.0]))[:2]          # đuôi tì dây và hướng mũi tên trong hệ xương mũi tên đang kéo
            u38 = np.linalg.solve(WG[a4["bone"]][:2, :2], (T4 - D4) / np.hypot(*(T4 - D4)))
            info_nang.update(dai=dai, lp=lp38, u=u38)
            gan("youshou_02_t", by["youshou_02"], an=True)
            gan("jian_t", by["jian"], an=True)
        elif s_ == "zuoshou_03":
            gan("youshou_01_t", by["youshou_01"], an=True)

    # ---- cung rơi (die): bản sao cây cung trên một xương con của root
    sk.xuong("cung_roi", "root", 0.0, 0.0)
    WG["cung_roi"] = np.linalg.inv(Wi["gongjian_01"]) @ np.eye(3)
    ac = by["gongjian_01"]
    r = "gongjian_01"
    im = anh_cua(r)
    uvc, trc = G.luoi(ac)
    Vc = sk.atts["gongjian_01"][r]["V"]                       # chỗ cây cung ở dáng gốc của mình
    sk.slot("cung_roi", "cung_roi", r, an=True)
    sk.atts["cung_roi"][r] = {"type": "mesh", "path": r, "uv": uvc / np.array(imgs_ho[r].size, float), "tris": np.asarray(trc, int).reshape(-1, 3),
                              "hull": len(uvc), "V": Vc, "verts": [[("cung_roi", float(v[0]), float(v[1]), 1.0)] for v in Vc],
                              "width": im.width, "height": im.height}
    tam_cung = Vc.mean(0)
    dau_cung = (Wi["bone31"][:2, 2].copy(), Wi["bone32"][:2, 2].copy())

    # ---- chiều cao game, far. 2026-12-01: bỏ ba mũi tên bay (fly_k / ten_k / bay_k): game lái mũi tên bằng lớp hạt. Vẫn giữ xương `far`
    # và khai far cho attack / cast / skill để game báo chỗ đối thủ thật (farTarget) cho phần ngắm.
    cao = float(sk.atts["to_02"]["to_02"]["V"][:, 1].max())
    sk.xuong("far", "root", 0.9 * cao + 140.0, 0.45 * cao)
    # mốc đo cho lớp hạt (bảng số trong HatCung.cs): trong hệ xương mũi tên đang kéo (bone38): đuôi tì dây, mũi; hai mũi tên xoè của chiêu
    # mana: mũi (xoay ±XOE quanh đuôi ở dáng gốc, như lưới jian4a / jian4b)
    lp_d = np.linalg.solve(WG[a4["bone"]], np.array([*D4, 1.0]))[:2]
    lp_t = np.linalg.solve(WG[a4["bone"]], np.array([*T4, 1.0]))[:2]
    xoe_t = []
    for g in (XOE, -XOE):
        c_, s_ = math.cos(math.radians(g)), math.sin(math.radians(g))
        T_ = D4 + np.array([[c_, -s_], [s_, c_]]) @ (T4 - D4)
        xoe_t.append(np.linalg.solve(WG[a4["bone"]], np.array([*T_, 1.0]))[:2])
    for e, m in (("ban", "buông một mũi tên"), ("ban3", "buông ba mũi tên cùng lúc"), ("tu", "bắt đầu tụ lửa vào mũi tên nặng"),
                 ("ban_to", "buông mũi tên lửa nặng"), ("trung", "khung trúng"), ("dap_dat", "chạm đất"), ("roi_cung", "cung rơi khỏi tay"),
                 ("nga", "ngã nằm xuống"), ("cham_dat", "thắng: chân / mũi cung chạm đất (bụi, rung)"), ("gam", "thắng: gầm (rung)")):
        sk.su_kien(e, m)
    tk = sk.tom_tat()
    print(f"{tk['xuong']} xương, {tk['slot']} slot, {tk['dinh']} đỉnh; chiều cao game {cao:.0f}")
    return sk, dict(cao=cao, tam_cung=tam_cung, dau_cung=dau_cung, duoi_ten=a4["bone"], nang=info_nang, lp_d=lp_d, lp_t=lp_t, xoe_t=xoe_t)


# ---------------------------------------------------------------- clip
def bao(t, t0, t1, t2, t3):
    """độ ngắm theo giờ: 0 trước t0, lên êm tới 1 ở t1, giữ, xuống êm về 0 ở t3 (bắt đầu từ t2)."""
    return em((t - t0) / max(1e-6, t1 - t0)) * (1.0 - em((t - t2) / max(1e-6, t3 - t2)))


def dat_ngam(P, w, moc):
    """khoá cho phần NGẮM của game (AolaActor.NgamAtomik): độ ngắm w, phần eo NGAM_K, dáng mốc (đuôi tên, mũi tên, eo, vai: thế giới rig)."""
    A, B, Pe, Pv = moc
    P.move("ngam_w", 100.0 * float(w), 100.0 * NGAM_K)
    for nm, p in (("ngam_ra", A), ("ngam_rb", B), ("ngam_rp", Pe), ("ngam_rv", Pv)):
        P.move(nm, float(p[0]), float(p[1]))


def moc_ngam(sk, fn, t, ten_lua=False, info=None):
    """dáng mốc để game tính góc ngắm: tư thế của clip fn ở giây t (khung ngay trước lúc buông, mũi tên còn trên dây): đuôi tì dây và mũi của
    mũi tên đang kéo (mũi tên lửa: xương ten_3), eo (ngam_tam), vai (ngam_vai), thế giới rig."""
    P0 = Pose()
    fn(t, P0)
    W = sk.the_gioi(P0)
    if ten_lua:
        A = W["ten_3"][:2, 2].copy()
        B = (W["ten_3"] @ np.array([info["nang"]["dai"], 0.0, 1.0]))[:2]
    else:
        Wb = W[info["duoi_ten"]]
        A = (Wb @ np.array([*info["lp_d"], 1.0]))[:2]
        B = (Wb @ np.array([*info["lp_t"], 1.0]))[:2]
    return A, B, W["ngam_tam"][:2, 2].copy(), W["ngam_vai"][:2, 2].copy()


def tron_moc(a, b, w):
    return tuple(x * (1 - w) + y * w for x, y in zip(a, b))


def lua_chay(P, t, manh=1.0):
    """lửa của mũi tên lửa cháy liên tục: mỗi lưỡi lửa phập phồng dài ngắn, lay quanh gốc, sóng chạy từ mũi về đuôi; đuôi lửa quẫy; đầu tên đập."""
    w = 2 * math.pi * 4.5
    for i in range(N_LUA):
        for nm, dau, lech in ((f"l_t{i}", 1.0, 0.0), (f"l_d{i}", -1.0, 2.1)):
            ph = w * t + 1.15 * i + lech
            a, b = math.sin(ph), math.sin(1.7 * ph + 0.6)
            P.scale(nm, 1.0 + 0.07 * manh * b, 1.0 + manh * (0.22 * a + 0.09 * b))
            P.rot(nm, dau * manh * 8.0 * math.sin(ph + 1.2))
            P.move(nm, -5.0 * manh * (1.0 + a), 0.0)
    P.rot("l_duoi", 7.0 * manh * math.sin(0.8 * w * t))
    P.scale("l_duoi", 1.0 + 0.16 * manh * math.sin(w * t + 0.5), 1.0 + 0.10 * manh * math.sin(1.6 * w * t))
    P.scale("l_dau", 1.0 + 0.05 * manh * math.sin(1.3 * w * t), 1.0 + 0.08 * manh * math.sin(1.3 * w * t + 1.0))


def lam_clip(sk, info):
    out = []
    cao = info["cao"]

    def idle(t, P):
        dat(P, mau("idle_01", t, True))
        hien_theo_ho(P, "idle_01", t, True)
    out.append(Clip("idle", CD["idle_01"][0], idle, loop=True))

    def walk(t, P):
        dat(P, mau("run_01", t, True))
        hien_theo_ho(P, "run_01", t, True)
    out.append(Clip("walk", CD["run_01"][0], walk, loop=True))

    def hit(t, P):
        dat(P, mau("hit_01", t))
        hien_theo_ho(P, "hit_01", t)
    out.append(Clip("hit", CD["hit_01"][0], hit))

    # ---- đánh thường: skill_01 của họ (rút tên, giương, buông ở khung 12 = 0,40 s). 2026-12-01: mũi tên trên dây ẩn đúng khung buông
    # (như con gốc), game sinh mũi tên bay ở chỗ đó; giờ trúng = buông + BAY_TEN. Thân trên + cung xoay về phía đối thủ (ngắm) từ lúc giương
    # tới hết dư lực rồi trả về.
    T_BAN = 12 / FPS

    def attack0(t, P):
        dat(P, mau("skill_01", t))
        hien_theo_ho(P, "skill_01", t)

    MOC_A = moc_ngam(sk, attack0, T_BAN - 1 / FPS, info=info)

    def attack(t, P):
        attack0(t, P)
        dat_ngam(P, bao(t, 0.02, 0.19, 0.60, 0.84), MOC_A)
    out.append(Clip("attack", CD["skill_01"][0], attack, ev=[(T_BAN, "ban", ""), (T_BAN + BAY_TEN, "trung", "")], trung=T_BAN + BAY_TEN))

    # ---- tiện ích chân: hạ hông, bàn chân giữ chỗ của dáng hiện tại
    def mut(W, b):
        bb = sk.bones[sk.bi[b]]
        return (W[b] @ np.array([bb["length"], 0.0, 1.0]))[:2]

    def ik_chan(P, W, dui, cang, dich):
        bd, bc = sk.bones[sk.bi[dui]], sk.bones[sk.bi[cang]]
        S_ = W[dui][:2, 2]
        L1, L2 = bd["length"], bc["length"]
        d = np.clip(np.hypot(*(dich - S_)), abs(L1 - L2) + 1e-3, L1 + L2 - 1e-3)
        g0 = math.atan2(dich[1] - S_[1], dich[0] - S_[0])
        a1 = g0 + math.acos(np.clip((L1 * L1 + d * d - L2 * L2) / (2 * L1 * d), -1, 1))       # gối gập ra trước như dáng của họ
        E = S_ + L1 * np.array([math.cos(a1), math.sin(a1)])
        a2 = math.atan2(dich[1] - E[1], dich[0] - E[0])
        for b_, gw in ((dui, a1), (cang, a2)):
            bb = sk.bones[sk.bi[b_]]
            cur = bb["rot"] + P._g(b_)[2]
            r = math.degrees(gw) - goc_mat(W[bb["parent"]])
            P._g(b_)[2] = r - 360.0 * round((r - cur) / 360.0) - bb["rot"]
            W = sk.the_gioi(P)
        return W

    def nhun(P, d):
        if abs(d) < 1e-4:
            return
        W = sk.the_gioi(P)
        c13, c15 = mut(W, "bone13"), mut(W, "bone15")
        P.move("bone", 0.0, -d)
        W = sk.the_gioi(P)
        W = ik_chan(P, W, "bone12", "bone13", c13)
        ik_chan(P, W, "bone14", "bone15", c15)

    def dat_mat(P, b, M):
        P.move(b, float(M[0, 2]), float(M[1, 2]))
        P.rot(b, math.degrees(math.atan2(M[1, 0], M[0, 0])))

    # ---- CHIÊU MANA: ba mũi tên xoè, buông cùng lúc, ngắm NGANG (dáng giương của skill_01, giữ dây lâu hơn)
    # 2026-12-01: giữ dây căng đủ (khung 11 của họ = 0,3667) tới SÁT lúc buông rồi bật ngay ở 1,0: trước đây u chạy qua 0,38 nên mũi tên trên
    # dây đã ẩn từ 0,958 (làm tròn khung của họ) trong khi buông ở 1,0 → hở 0,04 s không có mũi tên; lớp hạt đọc mũi tên lúc dây còn căng
    TC = [(0.0, 0.0), (0.30, 0.20), (0.55, 0.30), (0.95, 0.36), (0.998, 11 / FPS), (1.00, 0.40), (1.65, 1.0)]
    T_B3 = 1.0

    def tq(t, bang):
        for (a_, x), (b_, y) in zip(bang, bang[1:]):
            if t <= b_:
                return x + (y - x) * (t - a_) / (b_ - a_)
        return bang[-1][1]

    def cast0(t, P):
        u = tq(t, TC)
        dat(P, mau("skill_01", u))
        hien_theo_ho(P, "skill_01", u)
        g = em((t - 0.30) / 0.25) * (1 - em((t - 0.95) / 0.06))
        P.rot("bone2b", 1.6 * g * math.sin(2 * math.pi * 11 * t))       # gồng run lúc giữ dây
        if P.alpha.get("jian4", 0) > 0.5:
            P.alpha["jian4a"] = P.alpha["jian4b"] = 1.0
        nhun(P, 6.0 * g)

    MOC_C = moc_ngam(sk, cast0, T_B3 - 1 / FPS, info=info)        # dáng giữ dây căng ngay trước lúc buông

    def cast(t, P):
        cast0(t, P)
        dat_ngam(P, bao(t, 0.12, 0.40, 1.20, 1.44), MOC_C)
    # ba mũi tên do game lái (HatCung.cs: mỗi mũi một đường, trúng so le); giờ trúng = buông + BAY_TEN
    out.append(Clip("cast", 1.65, cast, ev=[(T_B3, "ban3", ""), (T_B3 + BAY_TEN, "trung", "")], trung=T_B3 + BAY_TEN))

    # ---- CHIÊU CUỐI: ba phát nhanh → nhún, bật lên kéo mũi tên nặng → GIỮ tụ lửa → bắn, giật lùi → rơi, đáp đất
    SH = [(0.00, 9 / FPS), (9 / FPS, 17 / FPS), (17 / FPS, 25 / FPS)]          # buông đúng khung mẫu (xem TRE_TRUNG)
    T_NHUN, T_BAT, T_DINH, T_BAN2, T_DAT, D_SK = 0.98, 1.12, 1.36, 62 / FPS, 2.48, 3.05
    CAO_N = 0.62 * cao
    NG = info["nang"]

    def cho_ten_lua(W):
        """(đuôi tì dây, góc mũi tên) của mũi tên lửa trên dây ở tư thế W."""
        Wb = W[info["duoi_ten"]]
        d_ = Wb[:2, :2] @ NG["u"]
        return (Wb @ np.array([*NG["lp"], 1.0]))[:2], math.degrees(math.atan2(d_[1], d_[0]))

    T_CUOI = SH[-1][1] + 0.16

    def u_sk(t):
        for i, (a_, b_) in enumerate(SH):
            if t < b_:
                # 2026-12-01: tới khung dây căng đủ (T_BAN − 1 khung) ngay trước lúc buông, bật dây ở b_ (hoà từ dáng vừa buông của phát sau / u_sk
                # sau phát cuối); trước đây u chạy tới T_BAN nên mũi tên trên dây ẩn sớm ~0,04 s, dáng mốc ngắm lấy nhầm lúc dây đã bật một nửa
                u0 = 0.0 if i == 0 else 0.20
                return u0 + (T_BAN - 1 / FPS - u0) * em((t - a_) / (b_ - a_)) ** 0.8, False
        if t < T_CUOI:
            return T_BAN + (t - SH[-1][1]) * 1.25, False
        if t < T_BAT:
            return (T_BAN + 0.2) if t < (T_CUOI + T_BAT) / 2 else 0.20, False
        # 2026-12-01: giữ đúng khung dây căng đủ của họ (khung 11 = 0,3667; trước 0,38 = đã bật dây 40 %) cho dáng giữ tụ lửa căng hơn và lớp hạt
        # đọc mũi tên lửa đúng trục lúc buông
        if t < T_DINH:
            return 0.20 + (11 / FPS - 0.20) * em((t - T_BAT) / (T_DINH - T_BAT)), True
        if t < T_BAN2:
            return 11 / FPS, True
        return T_BAN + (t - T_BAN2) * 0.9, False

    def skill0(t, P):
        u, nang = u_sk(t)
        d_ = mau("skill_01", u)
        for i, (a_, b_) in enumerate(SH):
            if i > 0 and a_ <= t < a_ + 0.08:                    # hoà từ dáng vừa buông sang dáng rút tên mới
                # 2026-12-01: hoà từ đúng khung buông của họ (trước: buông + 0,04): phát trước giữ dây căng tới sát lúc buông nên cú bật dây
                # gói trong một khung như đòn thường (cẳng tay bật 55° / khung 60 Hz thay vì 82°)
                d_ = pha(mau("skill_01", T_BAN), d_, em((t - a_) / 0.08))
        if T_CUOI <= t < T_BAT:                                  # rút mũi tên nặng: hoà thẳng dáng sau buông → dáng rút
            d_ = pha(mau("skill_01", T_BAN + 0.2), mau("skill_01", 0.20), em((t - T_CUOI) / (T_BAT - T_CUOI)))
        dat(P, d_)
        hien_theo_ho(P, "skill_01", u)
        if nang:
            P.alpha["ten_nang"] = P.alpha.get("jian4", 0.0)
            P.alpha["jian4"] = 0.0
        y, d_nhun = 0.0, 0.0
        if T_NHUN <= t < T_BAT:
            d_nhun = 16.0 * math.sin(math.pi * (t - T_NHUN) / (T_BAT - T_NHUN))
        elif T_BAT <= t < T_DINH:
            y = CAO_N * (1 - (1 - (t - T_BAT) / (T_DINH - T_BAT)) ** 2)
        elif T_DINH <= t < T_BAN2:
            y = CAO_N + 6.0 * math.sin(2 * math.pi * (t - T_DINH) / 0.5)
        elif T_BAN2 <= t < T_DAT:
            q = (t - T_BAN2) / (T_DAT - T_BAN2)
            y = CAO_N * (1 - q * q)
        elif t >= T_DAT:
            q = t - T_DAT
            d_nhun = 20.0 * math.sin(math.pi * 0.5 * min(1.0, q / 0.07)) * (1 - em((q - 0.07) / 0.40))
        x = -38.0 * em((t - T_BAN2) / 0.12) * (1 - em((t - T_DAT - 0.1) / 0.4)) if t >= T_BAN2 else 0.0
        P.move("move", x, y)
        if y < 1.0:
            nhun(P, d_nhun)
        bay = em((t - T_BAT) / 0.12) * (1 - em((t - T_DAT + 0.06) / 0.08))          # co chân lúc ở trên không
        P.rot("bone12", -28.0 * bay)
        P.rot("bone13", 42.0 * bay)
        P.rot("bone14", -20.0 * bay)
        P.rot("bone15", 36.0 * bay)
        g = em((t - T_DINH) / 0.2) * (1 - em((t - T_BAN2) / 0.05))                  # gồng, run, chùm lửa bùng to lúc tụ lửa
        P.rot("bone2b", 2.5 * g * math.sin(2 * math.pi * 13 * t) * (0.6 + 0.8 * (t - T_DINH) / (T_BAN2 - T_DINH)))
        P.scale("bone4", 1.0 + 0.28 * g)
        # 2026-12-01: ba mũi tên nhanh và mũi tên lửa không bay trong rig nữa (game lái, HatCung.cs): ẩn đúng khung buông
        # mũi tên lửa trên dây: đặt theo đuôi tên tì dây SAU khi thân đã vào dáng. 2026-12-01: sau lúc buông (đã ẩn, lớp hạt bay thay) vẫn bám dây
        # thêm 0,2 s: không thì xương nhảy về gốc toạ độ ngay khung buông và ở 60 Hz lọt một khung mũi tên trôi giữa đường (nội suy hai khoá)
        if nang or T_BAN2 <= t < T_BAN2 + 0.2:
            vt, gt = cho_ten_lua(sk.the_gioi(P))
            P.move("ten_3", float(vt[0]), float(vt[1]))
            P.rot("ten_3", gt)
            lon = 0.45 + 0.55 * em((t - T_BAT) / (T_DINH - T_BAT + 0.12))                       # nhen lên từ nhỏ
            tu = em((t - T_DINH) / (T_BAN2 - T_DINH))                                           # 0 → 1 suốt lúc giữ
            cuoi = 0.16 * em((t - (T_BAN2 - 0.14)) / 0.14)                                      # phình to ngay trước khi buông
            P.scale("ten_3", lon * (1.0 + 0.10 * tu + cuoi), lon * (1.0 + 0.22 * tu + cuoi))
            lua_chay(P, t, 0.7 + 0.6 * tu)                                                      # lửa cháy mạnh dần lúc tụ

    # ngắm: ba phát nhanh lấy dáng mốc ở mặt đất (khung trước lúc buông phát đầu), mũi tên lửa lấy dáng mốc trên không (khung trước lúc buông);
    # lúc nhảy lên dáng mốc chuyển dần từ cái trước sang cái sau (thân trên xoay tiếp cho kịp đích mới)
    MOC_S1 = moc_ngam(sk, skill0, SH[0][1] - 1 / FPS, info=info)
    MOC_S2 = moc_ngam(sk, skill0, T_BAN2 - 1 / FPS, ten_lua=True, info=info)

    def skill(t, P):
        skill0(t, P)
        dat_ngam(P, bao(t, 0.0, 0.13, 2.26, 2.62), tron_moc(MOC_S1, MOC_S2, em((t - T_CUOI) / (T_DINH - T_CUOI))))
    out.append(Clip("skill", D_SK, skill, ev=[(b_, "ban", "") for _, b_ in SH] + [(T_DINH, "tu", ""), (T_BAN2, "ban_to", ""),
                                                                                (T_BAN2 + BAY_LUA, "trung", ""), (T_DAT, "dap_dat", "")],
                    trung=T_BAN2 + BAY_LUA))

    # ---- APPEAR: nhảy từ trên - sau bên trái vào sàn, co chân, đáp thụp, đứng dậy vào thế
    T_CHAM, D_AP = 0.46, 1.35

    def appear(t, P):
        dat(P, mau("idle_01", 0.0))
        hien_theo_ho(P, "idle_01", 0.0)
        if t < T_CHAM:
            q = t / T_CHAM
            P.move("move", -0.95 * cao * (1 - q), 0.75 * cao * (1 - q * q) + 0.25 * cao * math.sin(math.pi * q) * (1 - q))
            P.rot("bone2", -10.0 * (1 - q))
            P.rot("bone12", -30.0)
            P.rot("bone13", 45.0)
            P.rot("bone14", -24.0)
            P.rot("bone15", 40.0)
            for b_ in ("bone4", "bone5", "bone6"):
                P.rot(b_, 14.0 * (1 - q))                         # chùm lửa bị kéo ngược lại khi lao xuống
        else:
            q = t - T_CHAM
            nhun(P, 24.0 * math.sin(math.pi * 0.5 * min(1.0, q / 0.08)) * (1 - em((q - 0.08) / 0.55)))
            P.rot("bone2b", -8.0 * (1 - em(q / 0.5)))
        a_ = min(1.0, t / 0.07)
        if a_ < 1.0:
            for sl in sk.slots:
                P.alpha[sl["name"]] = a_ * P.alpha.get(sl["name"], sl["alpha"])
    out.append(Clip("appear", D_AP, appear, ev=[(T_CHAM, "dap_dat", "")]))

    # ---- DIE: khựng, RỤNG CUNG (cung rơi nằm ngang trên đất), QUỴ GỐI, đổ sấp nằm xuống, mờ dần
    T_ROI, T_QUY, T_NGA, D_DIE = 0.22, 0.62, 1.12, 1.75
    NGA_X, NGA_NANG = 40.0, 15.0
    tam_c = info["tam_cung"]
    neoD = {}

    def die(t, P):
        th = min(t, 0.22)
        dat(P, mau("hit_01", th))
        hien_theo_ho(P, "hit_01", th)
        q = em((t - 0.18) / (T_QUY - 0.18))
        q3 = em((t - T_QUY) / (T_NGA - T_QUY)) ** 1.5 if t >= T_QUY else 0.0
        P.rot("bone2b", -10.0 * q)
        P.rot("bone3b", -8.0 * q + 6.0 * q3)
        nhun(P, 30.0 * q * (1 - 0.85 * q3))
        W = sk.the_gioi(P)
        if t < T_ROI:
            neoD.clear()
        else:
            if "M" not in neoD:
                neoD["M"] = W["gongjian_01"] @ np.linalg.inv(sk.W0["gongjian_01"])
                v_ = (neoD["M"] @ np.array([*info["dau_cung"][1], 1.0]))[:2] - (neoD["M"] @ np.array([*info["dau_cung"][0], 1.0]))[:2]
                g_ = -math.degrees(math.atan2(v_[1], v_[0]))
                neoD["g"] = g_ - 360.0 * round(g_ / 360.0)
            M = neoD["M"]
            q2 = t - T_ROI
            c0 = (M @ np.array([*tam_c, 1.0]))[:2]
            cao_roi = max(1.0, c0[1] - 30.0)
            tc = math.sqrt(2 * cao_roi / 2600.0)
            qq = min(1.0, q2 / tc)
            nay = 6.0 * math.exp(-(q2 - tc) / 0.06) * math.sin(math.pi * min(1.0, (q2 - tc) / 0.1)) if q2 > tc else 0.0
            R_ = mat(c0[0] + 34.0 * em(qq), c0[1] - cao_roi * qq * qq + nay, neoD["g"] * em(qq)) @ mat(-c0[0], -c0[1], 0.0)
            dat_mat(P, "cung_roi", R_ @ M)
            P.alpha["cung_roi"] = 1.0
            for sl in ("gongjian_01", "gongjian_01_t", "gongjian_02", "gongjian_02_t", "jian", "jian_t", "jian4"):
                P.alpha[sl] = 0.0
        if t >= T_QUY:                                           # đổ sấp: quay quanh mũi chân, nâng dần cho thân nằm sát đất
            nay = 5.0 * math.exp(-(t - T_NGA) / 0.08) * math.sin(math.pi * min(1.0, (t - T_NGA) / 0.12)) if t > T_NGA else 0.0
            dat_mat(P, "move", mat(NGA_X, NGA_NANG * q3 + nay, -84.0 * q3) @ mat(-NGA_X, 0.0, 0.0))
        P.scale("bone4", 1.0 - 0.35 * em((t - 0.5) / 1.1))        # lửa tàn dần
        fa = 1.0 - em((t - (D_DIE - 0.3)) / 0.3)
        if fa < 1.0:
            for sl in sk.slots:
                P.alpha[sl["name"]] = fa * P.alpha.get(sl["name"], sl["alpha"])
    out.append(Clip("die", D_DIE, die, ev=[(T_ROI, "roi_cung", ""), (T_NGA, "nga", "")]))
    out += thang_thua(sk, info, nhun)
    return out


# ---------------------------------------------------------------- THẮNG / THUA (2026-12-04, ArtGen/Spine/thang_thua/DAC_TA.md)
# Hộp kết quả trận + sân lúc kết trận phát lặp (WinLoseMotion.cs). "win": lặp, khung đầu = khung cuối = khung 0 idle; "lose": lặp, cả vòng
# ở dáng xìu (vẫn đứng). Dáng nền: khung 0 idle_01 của họ (dạng 1 lúc giương cung bắn mừng lấy dáng của skill_01), lệch tự viết bằng mã.
# - CUNG BÁM NẮM TAY XA (bone23): con gốc cho cung là con của bone16 rồi ràng buộc theo tay (OFF tay → cung gần như không đổi ở mọi clip),
#   nên mỗi khung đặt lại xương cung SAU khi đã đặt dáng: dời theo nắm tay, xoay quanh nắm tay. Nắm tay xa vẽ đè lên cung (thứ tự vẽ của
#   họ) nên luôn thấy tay đang nắm. Cung chạm đất: tính từ các điểm HIỆN của ảnh cung (không theo khung lưới) để mũi cung chạm đúng mặt đất.
# - Góc riêng của xương đặt bằng IK / ma trận thế giới giữ LIỀN với khung trước (cung múa hơn một vòng), không quy về một vòng.
# - Chân rời đất (nhảy, đá sỏi): xương bàn chân bone17 / bone18 (đích IK của họ, lưới bàn chân bám một phần) đi cứng theo ống chân, không
#   thì bàn chân kéo giãn.
# Dạng 1 (Hỏa Cung Nhi, nhỏ, lanh): nhún, BẬT NHẢY giương cung bắn một phát lên trời ở đỉnh, đáp (cham_dat), giơ cung dựng đứng lên trời,
# ưỡn ngực ngửa mũ gầm (gam), chùm lửa trên mũ bùng to bằng lửa dạng 2. Dạng 2 (Hỏa Cung, nặng, kiêu): lấy đà, MÚA CUNG một vòng trên đầu,
# nện mũi cung cắm xuống đất (cham_dat), chống cung đứng hiên ngang, nắm tay cầm tên giơ lên trời, ngửa mũ gầm (gam), lửa bùng.
# Lose (hai dạng; dạng 2 xìu sâu, chậm hơn): khom, mũ sừng cúi gằm, vai sụp, tay cầm tên buông thõng, cung tì đất, chùm lửa co nhỏ rũ về
# sau → HÍT lên (lửa nhen) → THỞ DÀI xẹp sâu (lửa lụi, run nhẹ) → dạng 1 sụt sịt hai cái; mũi chân trước di di hòn sỏi → dáng xìu.
CHAN = (("bone12", "bone13", "bone17"), ("bone14", "bone15", "bone18"))      # (đùi, ống, xương bàn chân) chân gần, chân xa
TT = ("win", "lose")


def nuong_tt(sk_, c):
    """nướng clip thắng / thua KHÔNG khép vòng bằng hoà tuyến tính (hoat.dong_vong): win múa cung +360° nên khung cuối lệch khung 0 đúng một
    vòng ở xương cung (cùng hình); hoà tuyến tính 6 khung cuối về 0 sẽ quay ngược cả vòng. Hàm dáng của hai clip tự trả khung cuối = khung 0."""
    lp, c.loop = c.loop, False
    try:
        return hoat.nuong(sk_, c)
    finally:
        c.loop = lp
LUA_TT = ("bone5", "bone6", "bone7", "bone8")                                  # chuỗi chùm lửa trên mũ (gốc bone4)


def thang_thua(sk, info, nhun):
    F = FPS
    lien = {}                      # góc riêng (lệch so với dáng gốc) đã đặt ở khung trước: giữ liền
    K_ = hoat.cv

    def goc(M):
        return math.degrees(math.atan2(M[1, 0], M[0, 0]))

    def rot2(v, a):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        return np.array([c * v[0] - s * v[1], s * v[0] + c * v[1]])

    def ang(v):
        return math.degrees(math.atan2(v[1], v[0]))

    def lien_goc(b, r):
        ref = lien.get(b, r)
        r -= 360.0 * round((r - ref) / 360.0)
        lien[b] = r
        return r

    def dat_lien(P, b, Wd, W):
        """đặt xương b cho ma trận thế giới = Wd (cha đã đặt xong); góc riêng liền với khung trước."""
        bb = sk.bones[sk.bi[b]]
        L = np.linalg.solve(W[bb["parent"]], Wd)
        g = P._g(b)
        g[0], g[1] = L[0, 2] - bb["x"], L[1, 2] - bb["y"]
        g[2] = lien_goc(b, math.degrees(math.atan2(L[1, 0], L[0, 0])) - bb["rot"])
        g[3] = math.hypot(L[0, 0], L[1, 0]) / (bb["sx"] or 1.0)
        g[4] = math.hypot(L[0, 1], L[1, 1]) / (bb["sy"] or 1.0)

    def them_goc(P, b, da):
        g = P._g(b)
        g[2] = lien_goc(b, g[2] + da)

    def ik_tay(P, tren, duoi, tay, T, dau, w=1.0):
        """IK hai khúc: khúc trên `tren`, khúc dưới `duoi` (con trực tiếp), gốc xương `tay` (con của duoi) tới T (thế giới). dau = +1: khuỷu
        ở phía ngược kim so với hướng vai → đích, -1: phía thuận kim. w: trộn từ dáng đang có (0) tới lời giải (1). Trả độ hụt tầm."""
        W = sk.the_gioi(P)
        S, E0 = W[tren][:2, 2], W[duoi][:2, 2]
        H0 = (W[tay[0]] @ np.array([tay[1], tay[2], 1.0]))[:2] if isinstance(tay, tuple) else W[tay][:2, 2]   # (xương, x, y): điểm riêng
        L1, L2 = float(np.hypot(*(E0 - S))), float(np.hypot(*(H0 - E0)))
        D = np.asarray(T, float) - S
        dd = float(np.hypot(*D))
        d = min(L1 + L2 - 1e-3, max(abs(L1 - L2) + 1e-3, dd))
        a0 = math.atan2(D[1], D[0])
        al = math.acos(max(-1.0, min(1.0, (L1 * L1 + d * d - L2 * L2) / (2 * L1 * d))))
        E = S + L1 * np.array([math.cos(a0 + dau * al), math.sin(a0 + dau * al)])
        Tc = S + d * np.array([math.cos(a0), math.sin(a0)])
        da1 = (ang(E - S) - ang(E0 - S) + 180.0) % 360.0 - 180.0
        H1 = E + rot2(H0 - E0, da1)
        da2 = (ang(Tc - E) - ang(H1 - E) + 180.0) % 360.0 - 180.0
        them_goc(P, tren, w * da1)
        them_goc(P, duoi, w * da2)
        return dd - d

    def huong(P, b, con, goc_tg, w=1.0):
        """xoay xương b cho trục x của xương `con` (con của b, hoặc chính b) có góc thế giới goc_tg (w phần)."""
        W = sk.the_gioi(P)
        da = (goc_tg - goc(W[con]) + 180.0) % 360.0 - 180.0
        them_goc(P, b, w * da)

    def cung(P, Wb, S=0.0, k=1.0):
        """đặt cung theo nắm tay xa: dáng nền Wb dời theo nắm tay, xoay quanh nắm tay k × (độ xoay của nắm tay so với dáng nền) + S độ."""
        W = sk.the_gioi(P)
        p, pb = W["bone23"][:2, 2], Wb["bone23"][:2, 2]
        dth = (goc(W["bone23"]) - goc(Wb["bone23"]) + 180.0) % 360.0 - 180.0
        dat_lien(P, "gongjian_01", mat(p[0], p[1], S + k * dth) @ mat(-pb[0], -pb[1], 0.0) @ Wb["gongjian_01"], W)

    def ngam(P, a, k=NGAM_K):
        """xoay thân trên + hai tay a độ (dương = ngửa lên): k phần quanh eo (ngam_q0), phần còn lại quanh giữa hai vai (ngam_v3, ngam_v4),
        như phần ngắm của game. Cung đặt lại theo tay sau đó."""
        if abs(a) < 1e-6:
            return
        P.rot("ngam_q0", k * a)
        W = sk.the_gioi(P)
        c = W["ngam_vai"][:2, 2]
        for b in ("ngam_v3", "ngam_v4"):
            dat_lien(P, b, mat(c[0], c[1], (1 - k) * a) @ mat(-c[0], -c[1], 0.0) @ W[b], W)

    def chan_bam(P, Wr):
        """xương bàn chân đi cứng theo ống chân (so với dáng Wr trước khi đổi chân)."""
        W = sk.the_gioi(P)
        for _, ong, ban in CHAN:
            dat_lien(P, ban, W[ong] @ np.linalg.solve(Wr[ong], Wr[ban]), W)

    def lua(P, f, chu_ky, bien, nga=0.0, to=1.0, to_doc=None):
        """chùm lửa trên mũ: sóng lan gốc → ngọn (đốt ngoài trễ, mạnh hơn), nga: ngả cả chùm (dương = rũ xuống sau lưng), to: phóng ở gốc."""
        u = f / chu_ky
        for i, b in enumerate(LUA_TT):
            P.rot(b, bien * (4.0 + 3.5 * i) * math.sin(2 * math.pi * (u - 0.12 * i)) + nga * (0.25 + 0.15 * i))
        P.rot("bone4", nga * 0.5 + bien * 2.5 * math.sin(2 * math.pi * (u + 0.3)))
        P.scale("bone4", to, to if to_doc is None else to_doc)

    P0 = Pose()
    dat(P0, mau("idle_01", 0.0))
    hien_theo_ho(P0, "idle_01", 0.0)
    W0 = sk.the_gioi(P0)
    TAY0 = W0["bone23"][:2, 2].copy()
    TAYN0 = W0["bone25"][:2, 2].copy()
    # điểm HIỆN của ảnh cung (alpha > 128), so với nắm tay xa, ở dáng nền: cung ở tư thế xoay S quanh nắm tay p → p + R(S)·CUNG
    Q_ = P0.copy()
    for s_ in sk.slots:
        Q_.alpha[s_["name"]] = 0.0
    Q_.alpha["gongjian_01"] = 1.0
    bx_ = (-320.0, -200.0, 420.0, 460.0)
    im_ = np.asarray(soi.Ve(sk).ve(Q_, bx_, 0.5))
    ys_, xs_ = np.nonzero(im_[..., 3] > 128)
    CUNG = np.c_[bx_[0] + (xs_ + 0.5) / 0.5, bx_[3] - (ys_ + 0.5) / 0.5] - TAY0

    def day_cung(S):
        """(y thấp nhất, x ở đó) của cung xoay S độ quanh nắm tay, so với nắm tay."""
        q = CUNG @ np.array([[math.cos(math.radians(S)), math.sin(math.radians(S))], [-math.sin(math.radians(S)), math.cos(math.radians(S))]])
        i = int(np.argmin(q[:, 1]))
        return float(q[i, 1]), float(q[i, 0])

    info["tt"] = dict(CUNG=CUNG, day_cung=day_cung)
    out = []
    non = DANG == "non"

    # ================= WIN dạng 2: múa cung, cắm cung, giơ tên gầm
    W2 = 75
    PHI = 85.0                                         # cung dựng đứng (xoay so với dáng nền) lúc cắm xuống đất
    S_CAM = 360.0 + PHI
    F_CAM = 36.0                                       # khung mũi cung chạm đất
    F_GAM2 = 45.0
    y_cam, x_cam = day_cung(PHI)
    CAM = np.array([122.0, -y_cam])                    # nắm tay lúc cắm: mũi cung chạm đúng mặt đất
    GIO = np.array([96.0, 238.0])                      # nắm tay lúc múa cung trên đầu

    def win2(t, P):
        if t <= 1e-9:
            lien.clear()
        f = t * F
        dat(P, mau("idle_01", 0.0))
        hien_theo_ho(P, "idle_01", 0.0)
        Wb = sk.the_gioi(P)
        # thân: lấy đà nhún → nhổm lên múa → nện cắm cung (nhún mạnh) → ưỡn gầm → về
        nh = K_(f, [(0, 0), (9, 12), (15, -3, "out"), (24, -1), (31, 3), (F_CAM, 0, "in"), (38.5, 15, "out"), (42, 6), (46, -4, "out"),
                    (56, -3), (66, 0), (W2, 0)])
        nhun(P, nh)
        P.rot("bone2", K_(f, [(0, 0), (9, -6), (15, 4, "out"), (28, 5), (33, -3), (F_CAM, -7, "in"), (40, -5), (46, 6, "out"), (56, 5),
                              (66, 0), (W2, 0)]))
        P.rot("bone2b", K_(f, [(0, 0), (9, -3), (15, 3), (30, 3), (F_CAM, -4, "in"), (40, -2), (46, 6, "out"), (56, 5), (66, 0), (W2, 0)])
              + 1.4 * hoat.rung(t, (F_GAM2 + 1) / F, 55 / F, moi=1))
        P.rot("bone3", K_(f, [(0, 0), (9, -4), (15, 3), (30, 2), (F_CAM, -5, "in"), (41, 0), (F_GAM2, 9, "out"), (56, 8), (66, 0), (W2, 0)]))
        P.rot("bone3b", K_(f, [(0, 0), (9, -5), (15, 4), (30, 3), (F_CAM, -6, "in"), (41, 0), (F_GAM2, 13, "out"), (56, 11), (66, 0),
                               (W2, 0)]))
        # tay xa: vung cung lên, múa một vòng, nện xuống cắm, chống cung, nhấc về
        if f < 9:
            T = TAY0 + np.array([-10.0, -5.0]) * hoat.ease(f / 9)
        elif f < 15:
            # vung cung lên theo cung tròn quanh vai (tay gần duỗi, qua phía trước): đi thẳng thì đích lướt sát vai, khuỷu gập bật 120°/khung
            Sh = sk.the_gioi(P)["bone21"][:2, 2]
            v0, v1 = TAY0 + np.array([-10.0, -5.0]) - Sh, GIO - Sh
            a0_, a1_ = ang(v0), ang(v1)
            a1_ += 360.0 * round((a0_ - a1_) / 360.0)
            if a1_ < a0_:
                a1_ += 360.0                                                       # quay ngược kim: qua phía trước
            e_ = hoat.ease((f - 9) / 6, "io")
            r_ = float(np.hypot(*v0)) * (1 - e_) + float(np.hypot(*v1)) * e_
            T = Sh + r_ * np.array([math.cos(math.radians(a0_ + (a1_ - a0_) * e_)), math.sin(math.radians(a0_ + (a1_ - a0_) * e_))])
        elif f < 31:
            q = (f - 15) / 16
            T = GIO + 9.0 * np.array([math.sin(2 * math.pi * q), 1 - math.cos(2 * math.pi * q)]) * math.sin(math.pi * q)
        elif f < F_CAM:
            T = GIO * (1 - hoat.ease((f - 31) / (F_CAM - 31), "in")) + CAM * hoat.ease((f - 31) / (F_CAM - 31), "in")
        elif f < 58:
            T = CAM.copy()
        else:
            T = CAM * (1 - hoat.ease((f - 58) / 13)) + TAY0 * hoat.ease((f - 58) / 13)
        S = K_(f, [(0, 0), (9, -25), (33, S_CAM, "io"), (58, S_CAM), (71, 360.0), (W2, 360.0)])
        T = np.array([T[0], max(T[1], -day_cung(S)[0] - 6.0)])       # cung không cắm xuống đất (dáng nền: đáy cung thấp hơn đất 6)
        w_t = K_(f, [(0, 0), (5, 1), (70, 1), (W2, 0)])
        ik_tay(P, "bone21", "bone22", "bone23", T, -1, w_t)
        them_goc(P, "bone23", K_(f, [(0, 0), (9, -10), (15, 8), (22, -14), (28, 10), (33, 20), (F_CAM, 30), (58, 30), (70, 0), (W2, 0)]))
        # tay gần (cẳng tay giáp to, giơ lên là che kín mũ): lúc gầm vung RA SAU, nắm tay cầm tên siết ngang hông sau, ngực ưỡn tới
        g_ = K_(f, [(0, 0), (40, 0), (F_GAM2, 1, "out"), (56, 1), (68, 0), (W2, 0)])
        if g_ > 1e-4:
            W = sk.the_gioi(P)
            Sv = W["bone19"][:2, 2]
            dam = 5.0 * K_(f, [(0, 0), (F_GAM2 - 1, 0), (F_GAM2, 1, "out"), (F_GAM2 + 3, 0), (W2, 0)])
            Tn = Sv + rot2(np.array([1.0, 0.0]), -152.0) * (92.0 + dam)
            ik_tay(P, "bone19", "bone20", "bone25", Tn, -1, g_)
            huong(P, "bone25", "bone27", -120.0, g_)
        lua(P, f, 18.0, K_(f, [(0, 0), (6, 1), (F_GAM2, 1.2), (56, 1.4), (66, 1), (W2 - 6, 1), (W2, 0)]),
            nga=K_(f, [(0, 0), (9, 6), (15, -10), (30, -6), (F_CAM, 12, "in"), (41, 0), (F_GAM2, -14, "out"), (56, -10), (66, 0), (W2, 0)]),
            to=K_(f, [(0, 1), (12, 1), (24, 1.06), (F_CAM, 1.0), (38, 0.92), (F_GAM2, 1.26, "out"), (52, 1.2), (58, 1.22), (68, 1.0), (W2, 1.0)])
            * (1 + 0.04 * hoat.rung(t, (F_GAM2 + 1) / F, 57 / F, moi=2)))
        cung(P, Wb, S, 0.0)
    def s_an_toan(S, y_tay, S0=0.0):
        """góc cung gần S nhất (về phía S0) mà đáy cung không thấp hơn đất quá 6 (như dáng nền) khi nắm tay ở độ cao y_tay."""
        if y_tay + day_cung(S)[0] >= -6.0:
            return S
        lo, hi = S0, S
        for _ in range(14):
            m = (lo + hi) / 2
            if y_tay + day_cung(m)[0] >= -6.0:
                lo = m
            else:
                hi = m
        return lo

    # ================= WIN dạng 1: bật nhảy bắn một phát lên trời, đáp, giơ cung dựng đứng lên trời gầm
    W1 = 66
    F_BUONG = 19.0                                     # buông dây ở đỉnh nhảy
    F_DAT = 28.0                                       # đáp đất
    F_GAM1 = 43.0
    CAO_NHAY = 0.24 * info["cao"]
    GIO1 = np.array([118.0, 228.0])                    # nắm tay giơ cung dựng đứng lên trời
    PHI1 = 82.0

    def win1(t, P):
        if t <= 1e-9:
            lien.clear()
        f = t * F
        # dáng nền: idle 0 → giương cung của họ (skill_01) → về idle 0
        u = K_(f, [(0, 0.0), (5, 0.10), (13, 11 / F), (F_BUONG, 11 / F), (F_BUONG + 1, 12 / F, "lin"), (F_DAT, 0.62, "out"), (34, 0.92),
                   (40, 1.0), (W1, 1.0)])
        ws = K_(f, [(0, 0), (4, 1), (30, 1), (40, 0), (W1, 0)])
        dat(P, pha(mau("idle_01", 0.0), mau("skill_01", u), ws))
        if ws > 0.5:
            hien_theo_ho(P, "skill_01", u)
        else:
            hien_theo_ho(P, "idle_01", 0.0)
        Wb = sk.the_gioi(P)
        # nhảy: nhún lấy đà → bật (co chân) → đỉnh (buông dây) → rơi → đáp nhún sâu
        y = CAO_NHAY * 4 * ((f - 7) / (F_DAT - 7)) * (1 - (f - 7) / (F_DAT - 7)) if 7 < f < F_DAT else 0.0
        P.move("move", -4.0 * K_(f, [(0, 0), (F_BUONG, 0), (F_BUONG + 2, 1, "out"), (F_DAT + 4, 0), (W1, 0)]), y)
        nhun(P, K_(f, [(0, 0), (6, 14), (7.5, 0, "out"), (F_DAT, 0), (F_DAT + 2, 17, "out"), (F_DAT + 6, 6), (F_DAT + 10, -2), (48, -3),
                       (56, 0), (W1, 0)]))
        bay = K_(f, [(0, 0), (8, 0), (12, 1, "out"), (21, 1), (F_DAT - 1, 0.15), (F_DAT, 0), (W1, 0)])
        if bay > 1e-4:
            Wr = sk.the_gioi(P)
            for b, g in (("bone12", -24.0), ("bone13", 38.0), ("bone14", -18.0), ("bone15", 32.0)):
                P.rot(b, g * bay)
            chan_bam(P, Wr)
        P.rot("bone2", K_(f, [(0, 0), (6, -6), (12, 2), (F_BUONG, 3), (F_BUONG + 2, 8, "out"), (26, 3), (F_DAT, -4), (F_DAT + 3, -7),
                              (38, 0), (F_GAM1, 5, "out"), (54, 4), (62, 0), (W1, 0)]))
        P.rot("bone2b", K_(f, [(0, 0), (36, 0), (F_GAM1, 6, "out"), (54, 5), (62, 0), (W1, 0)]) + 1.3 * hoat.rung(t, (F_GAM1 + 1) / F, 54 / F, moi=1))
        P.rot("bone3", K_(f, [(0, 0), (F_DAT, 0), (F_DAT + 3, -5), (38, 0), (F_GAM1, 8, "out"), (54, 7), (62, 0), (W1, 0)]))
        P.rot("bone3b", K_(f, [(0, 0), (F_DAT, 0), (F_DAT + 3, -6), (38, 0), (F_GAM1, 12, "out"), (54, 10), (62, 0), (W1, 0)]))
        # ngắm lên trời (thân trên + hai tay quanh eo / vai), giữ dây run run ở đỉnh, giật lên lúc buông
        # rơi xuống thì thân trên hạ về gần thẳng trước khi đáp (còn ngửa 46° lúc đáp là nắm tay gần ở sau lưng thụt xuống dưới đất)
        ngam(P, K_(f, [(0, 0), (4, 8), (13, 58, "out"), (F_BUONG, 60), (F_BUONG + 1.5, 68, "out"), (23, 60), (F_DAT, 20), (F_DAT + 4, 9),
                       (36, 4), (40, 0), (W1, 0)]) + 1.2 * hoat.rung(t, 13 / F, F_BUONG / F, moi=1), k=0.42)   # eo gánh ít: đầu to khỏi ngửa quá
        # tay xa giơ cung dựng đứng lên trời lúc gầm
        w_t = K_(f, [(0, 0), (34, 0), (F_GAM1, 1, "out"), (54, 1), (63, 0), (W1, 0)])
        if w_t > 1e-4:
            ik_tay(P, "bone21", "bone22", "bone23", GIO1, -1, w_t)
            them_goc(P, "bone23", 25.0 * w_t)
        # tay gần: nắm tay cầm tên vung ra sau siết lại ("yes!")
        g_ = K_(f, [(0, 0), (37, 0), (F_GAM1, 1, "out"), (54, 1), (62, 0), (W1, 0)])
        if g_ > 1e-4:
            W = sk.the_gioi(P)
            ik_tay(P, "bone19", "bone20", "bone25", W["bone19"][:2, 2] + rot2(np.array([1.0, 0.0]), -145.0) * 90.0, -1, g_)
            huong(P, "bone25", "bone27", -115.0, g_)
        # chùm lửa nhỏ của dạng 1 bùng to bằng chùm lửa dạng 2 (1 / tỉ lệ dạng non) lúc gầm
        k_lua = 1.0 / TI_LE.get("bone4", 1.0)
        lua(P, f, 16.0, K_(f, [(0, 0), (5, 1), (F_GAM1, 1.3), (54, 1.4), (60, 1), (W1 - 5, 1), (W1, 0)]),
            nga=K_(f, [(0, 0), (6, 8), (12, -12, "out"), (F_BUONG, -8), (F_DAT, 14, "in"), (F_DAT + 4, 4), (F_GAM1, -14, "out"), (54, -10),
                       (62, 0), (W1, 0)]),
            to=K_(f, [(0, 1), (8, 1.05), (F_DAT, 1.0), (F_DAT + 2, 0.9), (38, 1.0), (F_GAM1, k_lua * 1.02, "out"), (50, k_lua * 0.95),
                      (54, k_lua * 0.98), (63, 1.0), (W1, 1.0)]) * (1 + 0.05 * hoat.rung(t, (F_GAM1 + 1) / F, 55 / F, moi=2)))
        W = sk.the_gioi(P)
        S = K_(f, [(0, 0), (35, 0), (F_GAM1, PHI1, "out"), (54, PHI1), (63, 0), (W1, 0)])
        cung(P, Wb, s_an_toan(S, float(W["bone23"][1, 2])), ws)

    # ================= LOSE (hai dạng): dáng xìu, hít lên, thở dài xẹp sâu, (dạng 1 sụt sịt), mũi chân di di hòn sỏi
    LL = 78 if non else 90                             # dạng 2 chậm hơn
    SAU = 1.0 if non else 1.2                          # dạng 2 xìu sâu hơn
    a27 = sk.atts["jian"]["jian"]["V"]                 # mũi tên trong nắm tay gần: điểm mũi (thấp nhất) theo xương bone27
    MUI = np.linalg.solve(W0["bone27"], np.array([*a27[np.argmin(a27[:, 1] - 0.3 * a27[:, 0])], 1.0]))[:2]
    W13 = W0["bone13"]
    MUT13 = (sk.bones[sk.bi["bone13"]]["length"], 0.0)

    def lose(t, P):
        if t <= 1e-9:
            lien.clear()
        f = t * F * 84.0 / LL                          # khung thiết kế 0..84
        dat(P, mau("idle_01", 0.0))
        hien_theo_ho(P, "idle_01", 0.0)
        Wb = sk.the_gioi(P)
        hi = K_(f, [(0, 0), (8, 0), (26, 1), (31, 1), (38, 0, "in"), (84, 0)])             # hít vào
        xe = K_(f, [(0, 0), (31, 0), (40, 1, "out"), (54, 0.8), (68, 0), (84, 0)])          # thở ra, xẹp sâu
        s = SAU * (1.0 - 0.55 * hi + 0.4 * xe)
        run = hoat.rung(t, 40 * LL / 84 / F, 52 * LL / 84 / F, moi=1) * K_(f, [(0, 0), (40, 1), (52, 0.3), (84, 0)])
        sit = K_(f, [(0, 0), (56, 0), (57.5, 1, "out"), (60, 0), (62, 0), (63.5, 1, "out"), (66, 0), (84, 0)]) if non else 0.0   # sụt sịt
        nhun(P, 10.0 * s)
        P.rot("bone2", -7.0 * s)
        P.rot("bone2b", -5.0 * s + 0.9 * run)
        P.rot("bone3", -9.0 * s - 3.0 * xe + 4.0 * sit)                                 # cúi hẳn: đầu to, cúi ít là ở cỡ nhỏ trông như đứng thường
        P.rot("bone3b", -12.0 * s - 3.0 * xe + 3.0 * sit)
        for b in ("ngam_v3", "ngam_v4"):                                                  # vai sụp, gù tới (hệ ngực: x lên, y sau)
            P.move(b, -4.0 * s, -3.0 * s)
        # tay gần buông thõng, mũi tên chúc xuống (không cắm đất)
        W = sk.the_gioi(P)
        ik_tay(P, "bone19", "bone20", "bone25", W["bone19"][:2, 2] + rot2(np.array([1.0, 0.0]), -97.0 + 3.0 * run) * 99.0, -1, 1.0)
        huong(P, "bone25", "bone27", -62.0 - 4.0 * xe)
        W = sk.the_gioi(P)
        y_mui = (W["bone27"] @ np.array([*MUI, 1.0]))[1]
        if y_mui < 2.0:                                                                    # nâng nhẹ mũi tên cho khỏi cắm đất
            for _ in range(3):
                W = sk.the_gioi(P)
                p = W["bone25"][:2, 2]
                q = (W["bone27"] @ np.array([*MUI, 1.0]))[:2] - p
                if p[1] + q[1] >= 2.0:
                    break
                need = math.degrees(math.asin(max(-1.0, min(1.0, (2.0 - p[1]) / max(1e-6, float(np.hypot(*q)))))) - math.atan2(q[1], q[0]))
                them_goc(P, "bone25", need)
        # tay xa buông, cung tì đất, mũi trước chúc xuống; thở dài thì lê cung lùi một chút rồi đẩy lại
        S = -12.0 - 4.0 * xe + 3.0 * hi
        T = TAY0 + np.array([6.0 - 7.0 * xe + 3.0 * hi, 0.0])
        T[1] = -day_cung(S)[0] - 6.0
        ik_tay(P, "bone21", "bone22", "bone23", T, -1, 1.0)
        them_goc(P, "bone23", -8.0 * s)
        # bàn chân trước di di hòn sỏi hai lần: miết lùi RA SAU trên mặt đất (phía trước bị mũi tên che), nhấc nhẹ đưa về
        di = K_(f, [(0, 0), (64, 0), (67.5, 1), (71, 0.15), (74.5, 1), (78.5, 0), (84, 0)])
        nh = K_(f, [(0, 0), (67.5, 0), (69.3, 1), (71, 0), (74.5, 0), (76.5, 1), (78.5, 0), (84, 0)])
        if di > 1e-4 or nh > 1e-4:
            Wr = sk.the_gioi(P)
            H = (Wr["bone13"] @ np.array([MUT13[0], MUT13[1], 1.0]))[:2]
            ik_tay(P, "bone12", "bone13", ("bone13", MUT13[0], MUT13[1]), H + np.array([-24.0 * di, 9.0 * nh]), 1, 1.0)
            chan_bam(P, Wr)
            P.rot("bone3b", -4.0 * di)                                                     # nhìn theo hòn sỏi
        # chùm lửa co nhỏ, dẹt, ngả thấp về sau (ngả nhiều là lọt hẳn sau mũ), cháy yếu; hít vào nhen lên, thở dài lụi xuống
        lua(P, f, 28.0, 0.45 + 0.3 * hi - 0.15 * xe, nga=7.0 + 6.0 * xe - 9.0 * hi + 2.0 * run,
            to=(0.84 + 0.1 * hi - 0.12 * xe) / (SAU ** 0.3) * (1 + 0.03 * run), to_doc=0.74 + 0.14 * hi - 0.12 * xe)
        cung(P, Wb, S, 0.0)

    if non:
        out.append(Clip("win", W1 / F, win1, loop=True, ev=[(F_DAT / F, "cham_dat", ""), (F_GAM1 / F, "gam", "")]))
    else:
        out.append(Clip("win", W2 / F, win2, loop=True, ev=[(F_CAM / F, "cham_dat", ""), (F_GAM2 / F, "gam", "")]))
    out.append(Clip("lose", LL / F, lose, loop=True))
    return out


def main(a):
    sk, info = dung()
    clips = lam_clip(sk, info)
    if a and a[0] == "kiem":
        for c in clips:
            fr = hoat.nuong(sk, c)
            xau = {}
            for p, q in zip(fr, fr[1:]):
                for bn in set(p.t) | set(q.t):
                    d = abs(q.t.get(bn, [0, 0, 0, 1, 1])[2] - p.t.get(bn, [0, 0, 0, 1, 1])[2])
                    xau[bn] = max(xau.get(bn, 0), d)
            lon = sorted(((v, k) for k, v in xau.items() if v > 40), reverse=True)[:6]
            print(f"{c.ten:7s} bước xoay lớn nhất mỗi khung: " + (", ".join(f"{k} {v:.0f}°" for v, k in lon) or "không xương nào quá 40°"))
        return
    if a and a[0] == "tt":                     # soi nhanh clip thắng / thua: tt [win|lose] [số khung] → RA/tt_<clip>.png (bộ vẽ Python)
        os.makedirs(RA, exist_ok=True)
        ve = soi.Ve(sk)
        for c in clips:
            if c.ten in ("win", "lose") and (len(a) < 2 or c.ten == a[1]):
                print(soi.to_khung(ve, nuong_tt(sk, c), c, os.path.join(RA, f"tt_{c.ten}.png"), n=int(a[2]) if len(a) > 2 else 12, cot=6))
        return
    if a and a[0] == "bo_cuc":                # hình bố cục: dáng nghỉ (khung 0 idle) trên nền trắng, làm ảnh mẫu tỉ lệ cho concept
        fr = hoat.nuong(sk, [x for x in clips if x.ten == "idle"][0])
        ve = soi.Ve(sk)
        Bx = soi._union([ve.bao(fr[0])], 0.10)
        im = ve.ve(fr[0], Bx, float(a[2]) if len(a) > 2 else 2.0, bg=(255, 255, 255), ss=2).convert("RGB")
        os.makedirs(os.path.dirname(a[1]), exist_ok=True)
        im.save(a[1])
        print(a[1], im.size)
        return
    if a and a[0] == "soi":
        c = [x for x in clips if x.ten == a[1]][0]
        fr = nuong_tt(sk, c) if c.ten in TT else hoat.nuong(sk, c)
        ts = [float(x) for x in a[2].split(",")]
        ve = soi.Ve(sk)
        Ps = [fr[min(len(fr) - 1, int(round(t * 30)))] for t in ts]
        Bx = soi._union([ve.bao(P) for P in Ps], 0.04)
        sc = float(a[3]) if len(a) > 3 else 1.0
        ims = [ve.ve(P, Bx, sc, bg=(150, 150, 150), ss=2).convert("RGB") for P in Ps]
        cot = min(len(ims), 6)
        hang_ = (len(ims) + cot - 1) // cot
        out = Image.new("RGB", (ims[0].width * cot, ims[0].height * hang_), (150, 150, 150))
        for i, im in enumerate(ims):
            out.paste(im, ((i % cot) * im.width, (i // cot) * im.height))
        os.makedirs(RA, exist_ok=True)
        pth = os.path.join(RA, f"soi_{a[1]}.png")
        out.save(pth)
        print(pth, out.size)
        return
    if a and a[0] == "nhe":                    # CL_DANG=lon: ghi bản để dạng 1 gộp tiến hóa (rig + khung 0 idle + chiều cao)
        import pickle
        idle_ = [c for c in clips if c.ten == "idle"][0]
        os.makedirs(RA, exist_ok=True)
        pickle.dump((sk, hoat.nuong(sk, idle_)[0], info["cao"]), open(os.path.join(RA, "_nhe.pkl"), "wb"))
        print("bản nhẹ:", os.path.join(RA, "_nhe.pkl"))
        return
    M, noi = sk, {}
    if DANG == "non":
        # TIẾN HÓA nối liền (quai/tienhoa.py): gộp rig dạng 2 (dựng ở tiến trình riêng vì cấu hình theo dạng đọc lúc nạp mô-đun).
        # Ý: quỷ con BẮT LỬA. Dạng 1 thụp xuống gồng, chùm lửa nhỏ trên mũ bùng to dần và giật theo nhịp tới cỡ chùm lửa dạng 2; đổi
        # dạng lúc lửa to nhất; dạng 2 hiện ra, ưỡn ngực gầm, chùm lửa bùng quá cỡ rồi lắng về dáng nghỉ.
        import pickle
        import subprocess
        from quai import tienhoa
        # CL_NHE (2026-12-04, clip thắng / thua): thư mục riêng cho bản nhẹ dạng 2, khỏi đè inbox/cung_lua_1/rig/_nhe.pkl
        nhe_dir = os.environ.get("CL_NHE") or os.path.join(G.BASE, "rig")
        subprocess.run([sys.executable, "-I", os.path.abspath(__file__), "nhe"],
                       env=dict(os.environ, CL_DANG="lon", CL_TEN="", CL_RA=os.environ.get("CL_NHE", ""), CL_MANH=""), check=True)
        sk2, idle2, cao2 = pickle.load(open(os.path.join(nhe_dir, "_nhe.pkl"), "rb"))
        ti = info["cao"] / cao2
        M = tienhoa.gop(sk, sk2)
        # ảnh dạng 2 trùng từng điểm với ảnh dạng 1 (mọi mảnh trừ năm mảnh đổi da) thì dùng chung: atlas khỏi phình gấp đôi
        chung = 0
        for nm in list(sk2.images):
            if nm in sk.images and sk.images[nm].size == sk2.images[nm].size and \
                    np.array_equal(np.asarray(sk.images[nm]), np.asarray(sk2.images[nm])):
                M.images.pop("n_" + nm, None)
                for sl in M.atts.values():
                    for sp in sl.values():
                        if sp.get("path") == "n_" + nm:
                            sp["path"] = nm
                chung += 1
        print(f"  gộp tiến hóa: {chung} / {len(sk2.images)} ảnh dùng chung với dạng 1")
        idle_c = [c for c in clips if c.ten == "idle"][0]
        K_LUA = 1.0 / TI_LE.get("bone4", 1.0)                      # chùm lửa dạng 1 phóng chừng này thì bằng chùm lửa dạng 2

        def gong(t, P):
            idle_c.fn(t % idle_c.dur, P)
            g = hoat.cv(t, [(0, 0), (0.28, -0.6), (0.55, 1, "out"), (1.3, 1.15)])        # thụp lấy hơi rồi gồng
            r = hoat.rung(t, 0.45, 1.35, moi=1)
            P.scale("move", 1 + 0.05 * max(g, 0) - 0.04 * min(g, 0), 1 - 0.07 * max(g, 0) * 0.6 + 0.05 * min(g, 0))
            P.move("move", 2.2 * r, 0.0)
            k = hoat.cv(t, [(0, 0), (0.3, 0.0), (0.7, 0.45, "out"), (0.85, 0.35), (1.25, 1.0, "out"), (1.4, 1.0)])   # lửa bùng hai nhịp
            lon = 1 + (K_LUA * 1.12 - 1) * k
            ph = 2 * math.pi * 9.0 * t
            P.scale("bone4", lon * (1 + 0.05 * k * math.sin(ph)), lon * (1 + 0.09 * k * math.sin(ph + 1.3)))
            P.rot("bone4", 5.0 * k * math.sin(0.6 * ph))
            P.rot("bone3", 3.0 * max(g, 0) * math.sin(2 * math.pi * 14 * t) * 0.4)              # đầu run lúc gồng

        def bung(t, P, fl):
            for b_, v in tienhoa.doi_ten_pose(idle2, "n_").t.items():
                P.t[b_] = list(v)
            ph = 2 * math.pi * 8.0 * t
            P.scale("n_move", 1 + 0.03 * fl, 1 + 0.07 * fl)                                     # ưỡn lên gầm
            P.scale("n_bone4", 1 + 0.26 * fl + 0.05 * fl * math.sin(ph), 1 + 0.34 * fl + 0.08 * fl * math.sin(ph + 1.1))
            P.rot("n_bone4", 6.0 * fl * math.sin(0.5 * ph))
            P.scale("n_bone3", 1 + 0.05 * fl)

        ev = tienhoa.clip_tien_hoa(M, sk, sk2, idle2, tiB=ti, fnA=gong, fnB=bung, mem=[])
        for e_, m_ in (("tu_luc", "tiến hóa: gồng, lửa trên mũ bùng to"), ("doi_dang", "tiến hóa: đổi dạng"), ("gam", "tiến hóa: dạng mới gầm")):
            M.su_kien(e_, m_)
        clips = clips + [ev]
        _, _, s_ev = tienhoa.lech_cuoi(M, hoat.nuong(M, ev), sk2, idle2, ti)
        noi["evolve"] = s_ev + f" (dạng sau co {ti:.3f} trong rig gộp)"
        print("  evolve:", noi["evolve"])
    fr_tt = {c.ten: nuong_tt(M, c) for c in clips if c.ten in TT}          # thắng / thua: khép vòng do hàm dáng, không hoà tuyến tính
    xuat.xuat_het(M, clips, RA, TEN, frames=fr_tt, tieu_de= f"Quỷ lửa bắn cung dạng {1 if DANG == 'non' else 2} ({TEN})", dang=1 if DANG == "non" else 2, so_dang=2, noi_them=noi, dung_yen=("attack", "cast", "skill"), lao=(),
                  far=("attack", "cast", "skill"), cao=info["cao"], ma_goc=None,        # far: để game báo chỗ đối thủ (farTarget) cho phần ngắm
                  tol={"rotate": 0.05, "translate": 0.12, "scale": 0.001}, khop_idle=0.2,
                  # cảm giác trúng: (khựng, rung, bật lùi[, chớp màn]); chiêu cuối "impact mạnh, shake cam" (người dùng)
                  impact={"attack": (0.05, 0.25, 0.07), "skill": (0.22, 1.0, 0.18, "#ffb04066")})


if __name__ == "__main__":
    main(sys.argv[1:])

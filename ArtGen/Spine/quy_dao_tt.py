# -*- coding: utf-8 -*-
"""Viêm Đao (giap_long: quy_dao_non → quy_dao_1): clip thắng / thua ("win", "lose"), 2026-12-04 (đặc tả ArtGen/Spine/thang_thua/DAC_TA.md).
Clip viết trong quy_dao_rig.py (hàm thang_thua, chung hai dạng; dạng 1 = QD_NON=1) như mọi clip khác. Script này chỉ dựng ra thư mục riêng,
gộp tiến hoá (dạng 1), ghép HAI clip mới vào file game (ghi ra thang_thua/ra/) và kiểm. Không ghi vào Assets.

    py -3 -I ArtGen/Spine/quy_dao_tt.py dung <1|2>     dựng rig (qua quai/khoa.py nang) → thang_thua/dung/quy_dao_non | quy_dao_1;
                                                     dạng 1 gộp tiến hoá như quy_dao_non.py th, dạng 2 lấy BẢN TRONG GAME (chỉ đọc)
                                                     → thang_thua/dung/quy_dao_non/quy_dao_non_th.atomik
    py -3 -I ArtGen/Spine/quy_dao_tt.py ghep <1|2>     ghép CHỈ win + lose vào file game → thang_thua/ra/<dạng>.atomik (thang_thua/ghep_clip.py)
    py -3 -I ArtGen/Spine/quy_dao_tt.py kiem <1|2> [file.atomik] [--chi-so]
                                                     kiểm trên file đã ghép (mặc định thang_thua/ra/<dạng>.atomik), tư thế tính bằng
                                                     mo_xe/atomik_dang.py (chép AtomikPose.cs): nối vòng, khung đầu win ↔ khung 0 idle, góc nhảy
                                                     60 khung/giây, bước dời, bề ngang từng khung, đáy lúc cham_dat; ĐAO: lưới đao cứng (méo so với
                                                     idle), đao bám bàn tay xa (lệch chỗ nắm / góc), đáy đao không lún đất; ghi GIF tốc độ thật + tờ
                                                     khung 12 khung (giờ + sự kiện) → thang_thua/xem/<dạng>_win|lose.(gif|png) (TT_XEM: thư mục khác).
                                                     Ảnh có phủ clip "aura" (lửa bờm uốn, game phủ theo đồng hồ riêng) giãn cho tròn số chu kỳ 1 s
                                                     trong độ dài clip (GIF lặp không giật); số đo KHÔNG phủ aura.
Xương, lưới, chuyển động gốc của con rig là của nhà phát hành game tham khảo: dùng nội bộ, không đăng công khai.
"""
import math
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(os.path.dirname(HERE))
TT = os.path.join(HERE, "thang_thua")
XEM = os.environ.get("TT_XEM") or os.path.join(TT, "xem")
BG = (214, 214, 214)
FONT = "C:/Windows/Fonts/arial.ttf"
MOI = ("win", "lose")
DANG = {"1": "quy_dao_non", "2": "quy_dao_1"}


def game_file(ten):
    return os.path.join(PROJ, "Assets", "03 Art", "Heroes", "Forms", ten, ten + ".atomik")


def _A():
    sys.path.insert(0, os.path.join(HERE, "mo_xe"))
    import atomik_dang as A
    return A


def gop(ra):
    """gộp tiến hoá như quy_dao_non.th(): rig dạng 1 vừa dựng + dạng 2 bản nhẹ (BẢN TRONG GAME, chỉ đọc) + clip evolve."""
    A = _A()
    sys.path.insert(0, HERE)
    import quy_dao_non as Q
    src_a = os.path.join(ra, "quy_dao_non.atomik")
    src_b = game_file("quy_dao_1")
    J, img, ver = A.load(src_a)
    JB, imgB, _ = A.load(src_b)
    an_A = {i for i, s in enumerate(J["slots"]) if s.get("fade", 0) >= 1}
    an_B = {i for i, s in enumerate(JB["slots"]) if s.get("fade", 0) >= 1}
    nA_s = len(J["slots"])
    k_B = Q.SIZE_B / Q.SIZE_A * J["game"]["height"] / JB["game"]["height"]
    img = A.gop_tien_hoa(J, img, JB, imgB, k_B, than_A=A.bi(J)["bone"])
    ev = J["anims"][-1]
    for x in ev["sa"]:
        if x["slot"] in an_A or (x["slot"] - nA_s) in an_B:
            x["keys"] = A.rot_keys([(0, 0), (ev["dur"], 0)])
    p = os.path.join(ra, "quy_dao_non_th.atomik")
    print("gộp tiến hoá:", A.save(p, J, img, ver), p)


def dung(k):
    ten = DANG[k]
    ra = os.path.join(TT, "dung", ten)
    os.makedirs(ra, exist_ok=True)
    e = dict(os.environ, PYTHONHASHSEED="0", QD_RA=ra)
    e.pop("QD_NON", None)
    if k == "1":
        e["QD_NON"] = "1"
    py = sys.executable
    rc = subprocess.call([py, "-I", os.path.join(HERE, "quai", "khoa.py"), "nang", "--", py, "-I", os.path.join(HERE, "quy_dao_rig.py")], env=e)
    if rc:
        raise SystemExit(f"dựng lỗi ({rc})")
    if k == "1":
        gop(ra)
    print("xong", ra)


def ghep(k):
    ten = DANG[k]
    moi = os.path.join(TT, "dung", ten, ("quy_dao_non_th" if k == "1" else ten) + ".atomik")
    ra = os.path.join(TT, "ra", ten + ".atomik")
    rc = subprocess.call([sys.executable, "-I", os.path.join(TT, "ghep_clip.py"), game_file(ten), moi, ra, "win", "lose"])
    if rc:
        raise SystemExit(f"ghép lỗi ({rc})")


# ---------------------------------------------------------------- kiểm trên file đã ghép (runtime chép từ AtomikPose.cs)
def an_slot(J):
    """slot của dạng gộp tiến hoá (n_*): bỏ khỏi khung bao / hình vẽ."""
    return {i for i, s in enumerate(J["slots"]) if s["name"].startswith("n_")}


def phu(A, J, P, ci, t):
    """phủ clip lặp ci ở giây t như AtomikPose.Overlay: xoay, dời cộng; tỉ lệ nhân; độ đậm nhân; hình theo khoá."""
    c = J["anims"][ci]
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
    for k in c.get("sk") or []:
        for tt, a in zip(k["times"], k["atts"]):
            if tt <= t + 1e-5:
                P.att[k["slot"]] = a
    for k in c.get("sa") or []:
        P.alpha[k["slot"]] *= min(1.0, max(0.0, A.s1(k["keys"], t)))


def tu_the(A, J, ci, t, aura_t=None):
    P = A.Pose(J).sample(ci, t)
    if aura_t is not None:
        ai = A.clip(J, "aura")
        phu(A, J, P, ai, aura_t % J["anims"][ai]["dur"])
    return P.world()


def dinh(P, an):
    return {(s, a): V for s, a, V, al in P.items() if al > 0.05 and s not in an}


def lech(Pa, Pb, an, chung=False):
    da, db = dinh(Pa, an), dinh(Pb, an)
    if set(da) != set(db) and not chung:
        return float("inf"), "hình khác nhau: " + str(sorted(set(da) ^ set(db))[:4])
    best, where = 0.0, ""
    for q in set(da) & set(db):
        d = float(np.hypot(*(da[q] - db[q]).T).max())
        if d > best:
            best, where = d, q
    return best, where


def ten_slot(J, w):
    return (J["slots"][w[0]]["name"] if isinstance(w, tuple) and w else w)


def M(P, b):
    a, bb, c, d, x, y = P.w[b]
    return np.array([[a, bb, x], [c, d, y], [0, 0, 1.0]])


def do(A, J, ten, fps=60):
    an = an_slot(J)
    B = A.bi(J)
    ci = A.clip(J, ten)
    c = J["anims"][ci]
    D = c["dur"]
    n = int(round(D * fps))
    ts = [i / fps for i in range(n + 1)]
    Ps = [tu_the(A, J, ci, t) for t in ts]
    names = [b["name"] for b in J["bones"]]
    lrot = np.array([P.l[:, 2] for P in Ps])
    wrot = np.array([np.degrees(np.arctan2(P.w[:, 2], P.w[:, 0])) for P in Ps])
    dl = np.abs(np.diff(lrot, axis=0))
    dw = np.abs((np.diff(wrot, axis=0) + 180.0) % 360.0 - 180.0)
    o = {"dur": D, "ev": [(e["t"], e["name"]) for e in c.get("ev", [])]}
    i, j = np.unravel_index(int(np.argmax(dl)), dl.shape)
    o["goc_khoa"] = (float(dl.max()), names[j], ts[i])
    i, j = np.unravel_index(int(np.argmax(dw)), dw.shape)
    o["goc_tg"] = (float(dw.max()), names[j], ts[i])
    best = (0.0, "", 0.0)
    for q in range(len(Ps) - 1):
        d, w = lech(Ps[q], Ps[q + 1], an, chung=True)
        if d > best[0]:
            best = (d, ten_slot(J, w), ts[q])
    o["buoc"] = best
    d, w = lech(Ps[0], Ps[-1], an)
    o["dau_cuoi"] = (d, ten_slot(J, w))
    P0 = tu_the(A, J, A.clip(J, "idle"), 0.0)
    d, w = lech(Ps[0], P0, an)
    o["dau_idle0"] = (d, ten_slot(J, w))
    xs0, xs1, ys0, ys1 = [], [], [], []
    for P in Ps:
        V = np.vstack(list(dinh(P, an).values()))
        xs0.append(V[:, 0].min())
        xs1.append(V[:, 0].max())
        ys0.append(V[:, 1].min())
        ys1.append(V[:, 1].max())
    W = np.array(xs1) - np.array(xs0)
    o["ngang"] = (float(W.max()), ts[int(np.argmax(W))])
    o["cao_nhat"] = (float(max(ys1)), ts[int(np.argmax(ys1))])
    o["thap"] = (float(min(ys0)), ts[int(np.argmin(ys0))])
    h = J["game"]["height"]
    k30 = max(1, int(round(fps / 30)))                                     # mẫu trùng khung nướng 30/giây
    o["rong16"] = [(round(ts[i], 3), round(float(W[i]) / h, 2)) for i in range(0, len(ts), k30) if W[i] > 1.6 * h]
    # ---- ĐAO: lưới đao (mọi bản slot wuqi_02*) cứng như idle; đao bám bàn tay xa; đáy đao
    sdao = [i for i, s in enumerate(J["slots"]) if s["name"].split("@")[0] == "wuqi_02" and i not in an]
    a_dao = J["slots"][sdao[0]]["att"]
    Vi = P0.verts(a_dao)
    Mi = np.linalg.inv(M(P0, B["shou_l"])) @ M(P0, B["wuqi_03"])          # đao theo bàn tay lúc đứng
    meo, lech_goc, hien = 0.0, 0.0, 0
    day, nam = [], []
    for P in Ps:
        V = P.verts(a_dao)
        # méo: đặt khít (xoay + dời) lưới đao lúc này lên lưới lúc đứng, sai số lớn nhất
        ca, cb = V.mean(0), Vi.mean(0)
        U, _, Vt = np.linalg.svd((V - ca).T @ (Vi - cb))
        R = (U @ Vt).T
        meo = max(meo, float(np.hypot(*((V - ca) @ R.T - (Vi - cb)).T).max()))
        Mt = np.linalg.inv(M(P, B["shou_l"])) @ M(P, B["wuqi_03"])
        nam.append(float(np.hypot(*(Mt[:2, 2] - Mi[:2, 2]))))
        lech_goc = max(lech_goc, abs(((math.degrees(math.atan2(Mt[1, 0], Mt[0, 0]) - math.atan2(Mi[1, 0], Mi[0, 0])) + 180) % 360) - 180))
        hien = max(hien, sum(1 for s in sdao if P.alpha[s] > 0.05 and P.att[s] >= 0))
        day.append(float(V[:, 1].min()))
    i_n = int(np.argmax(nam))
    o["dao"] = dict(meo=meo, nam=(nam[i_n], ts[i_n]), nam30=max(nam[::k30]), goc=lech_goc, ban_hien=hien,
                    day_min=(min(day), ts[int(np.argmin(day))]), day30=min(day[::k30]), day0=float(Vi[:, 1].min()))
    o["cham"] = [(t, float(ys0[int(round(t * fps))]), day[int(round(t * fps))]) for t, nm in o["ev"] if nm == "cham_dat"]
    return o


def aura_gian(D):
    """giây aura tương ứng giây t của clip: giãn cho tròn số chu kỳ 1 s (aura của rig lặp mỗi 1 s) → GIF lặp liền."""
    k = max(1, int(round(D)))
    return lambda t: t * k / D


def ve_clip(A, J, img, ten, dang, cao_px=300):
    an = an_slot(J)
    only = [i for i in range(len(J["slots"])) if i not in an]
    ci = A.clip(J, ten)
    D = J["anims"][ci]["dur"]
    au = aura_gian(D)
    fps = 30
    n = int(round(D * fps))
    ts = [i / fps for i in range(n + 1)]
    Ps = [tu_the(A, J, ci, t, au(t)) for t in ts]
    P0 = tu_the(A, J, A.clip(J, "idle"), 0.0, 0.0)
    bs = []
    for P in Ps + [P0]:
        V = np.vstack(list(dinh(P, an).values()))
        bs.append((V[:, 0].min(), V[:, 1].min(), V[:, 0].max(), V[:, 1].max()))
    bs = np.array(bs)
    h = J["game"]["height"]
    pad = 0.06 * h
    box = (bs[:, 0].min() - pad, min(bs[:, 1].min(), 0.0) - pad, bs[:, 2].max() + pad, bs[:, 3].max() + pad)
    sc = cao_px / h
    ev = [(e["t"], e["name"]) for e in J["anims"][ci].get("ev", [])]
    frames = []
    for P in Ps:
        im = A.render(J, img, P, box, sc, bg=BG, ss=2, only=only).convert("RGB")
        d = ImageDraw.Draw(im)
        gy = box[3] * sc
        d.line([(0, gy), (im.width, gy)], fill=(160, 160, 160), width=2)
        frames.append(im)
    os.makedirs(XEM, exist_ok=True)
    gif = os.path.join(XEM, f"{dang}_{ten}.gif")
    # khung cuối trùng khung đầu (clip lặp): GIF bỏ khung cuối để vòng lặp không đứng một nhịp
    # GIF ghi giờ theo phần trăm giây: 33,3 ms làm tròn thành 30 ms (nhanh 10 %) → xen 30 / 40 ms cho tổng đúng độ dài clip
    du = [int(round((i + 1) * 100 / fps) - round(i * 100 / fps)) * 10 for i in range(len(frames) - 1)]
    frames[0].save(gif, save_all=True, append_images=frames[1:-1], duration=du, loop=0, optimize=False)
    sel = [int(round(x)) for x in np.linspace(0, n, 12)]
    for te, nm in ev:                                  # kéo khung về đúng sự kiện chính, giữ khung đầu / cuối
        if nm in ("cham_dat", "gam"):
            q = 1 + int(np.argmin([abs(s / fps - te) for s in sel[1:-1]]))
            sel[q] = int(round(te * fps))
    sel = sorted(sel)
    nhan = {}
    for te, nm in ev:
        q = int(np.argmin([abs(s / fps - te) for s in sel]))
        if abs(sel[q] / fps - te) <= 0.05 and nm not in nhan.get(q, []):
            nhan.setdefault(q, []).append(nm)
    font = ImageFont.truetype(FONT, 17)
    w0, h0 = frames[0].size
    k = min(215.0 / w0, 300.0 / h0)
    tw, th = int(w0 * k), int(h0 * k)
    lab = 44
    cot = 6
    sheet = Image.new("RGB", (tw * cot, (th + lab) * 2), BG)
    d = ImageDraw.Draw(sheet)
    for q, idx in enumerate(sel):
        x0, y0 = (q % cot) * tw, (q // cot) * (th + lab)
        sheet.paste(frames[idx].resize((tw, th), Image.LANCZOS), (x0, y0))
        d.text((x0 + 6, y0 + th + 3), f"{ten} {idx / fps:.2f}s", fill=(30, 30, 30), font=font)
        if q in nhan:
            d.text((x0 + 6, y0 + th + 22), ", ".join(nhan[q]), fill=(170, 20, 20), font=font)
    for q in range(1, cot):
        d.line([(q * tw, 0), (q * tw, sheet.height)], fill=(150, 150, 150))
    png = os.path.join(XEM, f"{dang}_{ten}.png")
    sheet.save(png)
    return gif, png, len(frames) - 1


def kiem(dang, path, ve=True):
    A = _A()
    J, img, _ = A.load(path)
    h = J["game"]["height"]
    print(f"{path}: chiều cao game {h:.0f}; clip {[c['name'] for c in J['anims']]}")
    di = do(A, J, "idle")
    print(f"  idle: bước dời lớn nhất {di['buoc'][0]:.2f}; góc nhảy khoá {di['goc_khoa'][0]:.1f}°; ngang {di['ngang'][0]:.0f} = "
          f"{di['ngang'][0] / h:.2f} × chiều cao; thấp nhất y {di['thap'][0]:.1f}; đáy đao {di['dao']['day_min'][0]:.1f}")
    for ten in MOI:
        o = do(A, J, ten)
        dd = o["dao"]
        print(f"  {ten}: {o['dur']:.2f} s, sự kiện {[(round(t, 3), n) for t, n in o['ev']]}")
        print(f"    nối vòng: khung đầu ↔ cuối lệch {o['dau_cuoi'][0]:.3f}" +
              (f"; khung đầu ↔ khung 0 idle lệch {o['dau_idle0'][0]:.3f} ({o['dau_idle0'][1]})" if ten == "win" else ""))
        print(f"    góc nhảy 60 khung/giây: khoá {o['goc_khoa'][0]:.1f}° ({o['goc_khoa'][1]} @ {o['goc_khoa'][2]:.3f}s), "
              f"thế giới {o['goc_tg'][0]:.1f}° ({o['goc_tg'][1]} @ {o['goc_tg'][2]:.3f}s)")
        print(f"    bước dời lớn nhất {o['buoc'][0]:.2f} ({o['buoc'][1]} @ {o['buoc'][2]:.3f}s)")
        print(f"    ngang lớn nhất {o['ngang'][0]:.0f} = {o['ngang'][0] / h:.2f} × chiều cao (@ {o['ngang'][1]:.2f}s); cao nhất y "
              f"{o['cao_nhat'][0]:.0f} = {o['cao_nhat'][0] / h:.2f} × (@ {o['cao_nhat'][1]:.2f}s); thấp nhất y {o['thap'][0]:.1f} "
              f"(@ {o['thap'][1]:.2f}s); lúc cham_dat (đáy hình, đáy đao): {[(round(t, 2), round(y, 1), round(z, 1)) for t, y, z in o['cham']]}")
        print(f"    khung (30/giây) rộng quá 1,6 × chiều cao: {o['rong16'] or 'không'}")
        print(f"    ĐAO: méo lưới so với idle {dd['meo']:.3f}; lệch góc trong tay {dd['goc']:.3f}°; lệch chỗ nắm theo bàn tay xa: khung nướng "
              f"≤ {dd['nam30']:.2f}, khung chen 60/giây ≤ {dd['nam'][0]:.1f} (@ {dd['nam'][1]:.3f}s); bản slot đao hiện cùng lúc ≤ {dd['ban_hien']}; "
              f"đáy đao thấp nhất: khung nướng {dd['day30']:.1f}, khung chen {dd['day_min'][0]:.1f} (@ {dd['day_min'][1]:.3f}s) (lúc đứng {dd['day0']:.1f})")
        if ve:
            gif, png, nf = ve_clip(A, J, img, ten, dang)
            print(f"    {gif} ({nf} khung) | {png}")


def main(a):
    if not a or a[0] not in ("dung", "ghep", "kiem") or len(a) < 2 or a[1] not in DANG:
        print(__doc__)
        return
    if a[0] == "dung":
        dung(a[1])
    elif a[0] == "ghep":
        ghep(a[1])
    else:
        ten = DANG[a[1]]
        rest = [x for x in a[2:] if not x.startswith("--")]
        kiem(ten, rest[0] if rest else os.path.join(TT, "ra", ten + ".atomik"), "--chi-so" not in a)


if __name__ == "__main__":
    main(sys.argv[1:])

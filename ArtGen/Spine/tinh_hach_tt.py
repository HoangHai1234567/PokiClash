# -*- coding: utf-8 -*-
"""Thiên Thạch Thú (cu_phu: tinh_hach_non → tinh_hach_1): clip thắng / thua ("win", "lose"), 2026-12-04 (đặc tả
ArtGen/Spine/thang_thua/DAC_TA.md). Hai clip viết trong tinh_hach_rig.py (lam_clip, chung cho hai dạng: TH_DANG=non là dạng 1) như mọi
clip khác. Script này chỉ dựng ra thư mục riêng, gộp tiến hoá (dạng 1), ghép hai clip mới vào file game (ghi ra thang_thua/ra/) và kiểm.
Không ghi vào Assets.

    py -3 -I ArtGen/Spine/tinh_hach_tt.py dung <1|2>    dựng rig (qua quai/khoa.py nang) → thang_thua/dung/tinh_hach_non/rig | tinh_hach_1;
                                                      dạng 1 gộp tiến hoá như tinh_hach_non.py th (dạng 2 = bản trong game, Forms/) →
                                                      .../rig/tinh_hach_non_th.atomik. Dạng 2 dựng với TH_HA_IDLE=1: file game dạng 2 (17/11) có
                                                      idle dựng trước lúc sửa chiều hàm, khung đầu win bù cho trùng idle khung 0 của file đó.
    py -3 -I ArtGen/Spine/tinh_hach_tt.py ghep <1|2>    ghép CHỈ win + lose vào file game → thang_thua/ra/<dạng>.atomik (thang_thua/ghep_clip.py)
    py -3 -I ArtGen/Spine/tinh_hach_tt.py kiem <1|2> [file.atomik] [--chi-so]
                                                      kiểm trên file đã ghép (mặc định thang_thua/ra/<dạng>.atomik), tư thế tính bằng
                                                      mo_xe/atomik_dang.py (chép AtomikPose.cs) + phủ clip "aura" như AtomikPose.Overlay:
                                                      nối vòng, khung đầu win ↔ khung 0 idle, góc nhảy 60 khung/giây, bước dời, khung bao, đáy
                                                      (thân không lún đất, vuốt chạm đất lúc cham_dat), độ giãn cạnh lưới từng slot so idle, hàm há
                                                      dính bản lề; ghi GIF tốc độ thật + tờ khung 12 khung (giờ + sự kiện) →
                                                      thang_thua/xem/<dạng>_win|lose.(gif|png) (TT_XEM: thư mục khác)
"""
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
DANG = {"1": ("tinh_hach_non", {"TH_DANG": "non"}), "2": ("tinh_hach_1", {"TH_HA_IDLE": "1"})}
AURA_SLOT = ("cum", "bay_", "bong")                    # slot do aura lái (thiên thạch bay): không tính vào khung bao / đáy thân


def game_file(ten):
    return os.path.join(PROJ, "Assets", "03 Art", "Heroes", "Forms", ten, ten + ".atomik")


def thu_muc(k):
    ten = DANG[k][0]
    base = os.path.join(TT, "dung", ten)
    return base, (os.path.join(base, "rig") if k == "1" else base)


def dung(k):
    ten, env = DANG[k]
    base, ra = thu_muc(k)
    os.makedirs(ra, exist_ok=True)
    e = dict(os.environ, PYTHONHASHSEED="0", TH_RA=ra, **env)
    e.pop("TH_DANG", None) if k == "2" else None
    e.pop("TH_HA_IDLE", None) if k == "1" else None
    py = sys.executable
    rc = subprocess.call([py, "-I", os.path.join(HERE, "quai", "khoa.py"), "nang", "--", py, "-I", os.path.join(HERE, "tinh_hach_rig.py")],
                         env=e)
    if rc:
        raise SystemExit(f"dựng lỗi ({rc})")
    if k == "1":                                       # gộp tiến hoá: rig dạng 1 + bản nhẹ dạng 2 (bản trong game) + clip evolve
        sys.path.insert(0, HERE)
        import tinh_hach_non as THN
        THN.BASE = base
        THN.SRC = game_file("tinh_hach_1")
        THN.th()
    print("xong", ra)


def ghep(k):
    ten = DANG[k][0]
    _, ra_d = thu_muc(k)
    moi = os.path.join(ra_d, ("tinh_hach_non_th" if k == "1" else ten) + ".atomik")
    ra = os.path.join(TT, "ra", ten + ".atomik")
    rc = subprocess.call([sys.executable, "-I", os.path.join(TT, "ghep_clip.py"), game_file(ten), moi, ra, "win", "lose"])
    if rc:
        raise SystemExit(f"ghép lỗi ({rc})")


# ---------------------------------------------------------------- kiểm trên file đã ghép (runtime chép từ AtomikPose.cs)
def _A():
    sys.path.insert(0, os.path.join(HERE, "mo_xe"))
    import atomik_dang as A
    return A


def overlay(A, P, ci, t):
    """như AtomikPose.Overlay: clip lặp ci ở giây t cộng lên tư thế vừa sample (xoay, dời cộng; tỉ lệ nhân; hình đặt; độ đậm nhân)."""
    c = P.J["anims"][ci]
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
    for k in c.get("sk") or []:
        for tt, a in zip(k["times"], k["atts"]):
            if tt <= t + 1e-5:
                P.att[k["slot"]] = a
    for k in c.get("sa") or []:
        P.alpha[k["slot"]] *= min(1.0, max(0.0, A.s1(k["keys"], t)))


def tu_the(A, J, ci, t, aura=True, t_aura=None):
    P = A.Pose(J)
    P.sample(ci, t)
    if aura:
        ai = A.clip(J, "aura")
        if ai is not None and ai >= 0:
            overlay(A, P, ai, t if t_aura is None else t_aura)
    return P.world()


def an_slot(J):
    """slot của dạng gộp tiến hoá (n_*): bỏ khỏi khung bao / hình vẽ."""
    return {i for i, s in enumerate(J["slots"]) if s["name"].startswith("n_")}


def slot_aura(J):
    return {i for i, s in enumerate(J["slots"]) if s["name"].startswith(AURA_SLOT)}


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


def canh(J, ai):
    tr = np.array(J["atts"][ai]["tris"]).reshape(-1, 3)
    e = np.unique(np.sort(np.concatenate([tr[:, [0, 1]], tr[:, [1, 2]], tr[:, [2, 0]]]), axis=1), axis=0)
    return e


def do(A, J, ten, fps=60):
    an = an_slot(J)
    an_au = an | slot_aura(J)
    ci = A.clip(J, ten)
    c = J["anims"][ci]
    D = c["dur"]
    n = int(round(D * fps))
    ts = [i / fps for i in range(n + 1)]
    Ps = [tu_the(A, J, ci, t, aura=False) for t in ts]           # thân (clip chính): nối vòng, góc, bước dời đo không có aura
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
        d, w = lech(Ps[q], Ps[q + 1], an_au, chung=True)
        if d > best[0]:
            best = (d, ten_slot(J, w), ts[q])
    o["buoc"] = best
    d, w = lech(Ps[0], Ps[-1], an)
    o["dau_cuoi"] = (d, ten_slot(J, w))
    P0 = tu_the(A, J, A.clip(J, "idle"), 0.0, aura=False)
    d, w = lech(Ps[0], P0, an)
    o["dau_idle0"] = (d, ten_slot(J, w))
    # khung bao, đáy (thân: bỏ slot aura), thiên thạch thấp nhất (có aura, mọi pha aura 0..8 s lệch 0,5 s)
    xs0, xs1, ys0 = [], [], []
    for P in Ps:
        V = np.vstack(list(dinh(P, an_au).values()))
        xs0.append(V[:, 0].min())
        xs1.append(V[:, 0].max())
        ys0.append(V[:, 1].min())
    W = np.array(xs1) - np.array(xs0)
    o["ngang"] = (float(W.max()), ts[int(np.argmax(W))])
    o["thap"] = (float(min(ys0)), ts[int(np.argmin(ys0))])
    V0 = np.vstack(list(dinh(P0, an_au).values()))
    o["thap_idle"] = float(V0[:, 1].min())
    o["ngang_idle"] = float(V0[:, 0].max() - V0[:, 0].min())
    o["cham"] = []
    sx = [i for i, s in enumerate(J["slots"]) if s["name"] == "tay_xa" or s["name"].startswith("ngon_xa")]
    for t, nm in o["ev"]:
        if nm == "cham_dat":
            P = Ps[int(round(t * fps))]
            yv = min(float(V[:, 1].min()) for (s, a), V in dinh(P, an).items() if s in sx)
            o["cham"].append((t, yv))
    au = slot_aura(J) - an
    ymin_au = (float("inf"), 0.0, 0.0)
    for k in range(16):
        for q in range(0, len(ts), 3):
            P = tu_the(A, J, ci, ts[q], aura=True, t_aura=ts[q] + 0.5 * k)
            for (s, a), V in dinh(P, an).items():
                if s in au and V[:, 1].min() < ymin_au[0]:
                    ymin_au = (float(V[:, 1].min()), ts[q], 0.5 * k)
    o["thien_thach_thap"] = ymin_au
    # giãn / co cạnh lưới từng slot so khung 0 idle (cổ không thành cuống, mảnh không kéo giãn)
    e0 = {}
    for (s, a), V in dinh(P0, an_au).items():
        E = canh(J, a)
        L = np.hypot(*(V[E[:, 0]] - V[E[:, 1]]).T)
        e0[(s, a)] = (E, L)
    gian = {}
    for q, P in enumerate(Ps):
        for (s, a), V in dinh(P, an_au).items():
            if (s, a) not in e0:
                continue
            E, L0 = e0[(s, a)]
            ok = L0 > 6.0
            r = np.hypot(*(V[E[ok, 0]] - V[E[ok, 1]]).T) / L0[ok]
            nm = J["slots"][s]["name"]
            g = gian.setdefault(nm, [1.0, 1.0, 0.0, 0.0])
            if r.max() > g[0]:
                g[0], g[2] = float(r.max()), ts[q]
            if r.min() < g[1]:
                g[1], g[3] = float(r.min()), ts[q]
    o["gian"] = gian
    # hàm: bản lề (gốc xương hàm) so đầu, độ há (góc hàm so đầu, lệch idle)
    bi = {b["name"]: i for i, b in enumerate(J["bones"])}
    if "all10" in bi and "all6" in bi:
        def ham(P):
            Wd, Wh = P.w[bi["all6"]], P.w[bi["all10"]]
            gd = np.degrees(np.arctan2(Wd[2], Wd[0]))
            gh = np.degrees(np.arctan2(Wh[2], Wh[0]))
            Md = np.array([[Wd[0], Wd[1]], [Wd[2], Wd[3]]])
            loc = np.linalg.solve(Md, np.array([Wh[4] - Wd[4], Wh[5] - Wd[5]]))
            return (gh - gd + 180) % 360 - 180, loc
        h0, l0 = ham(P0)
        ha = [((ham(P)[0] - h0), float(np.hypot(*(ham(P)[1] - l0)))) for P in Ps]
        k = int(np.argmin([x[0] for x in ha]))
        o["ham"] = (float(-ha[k][0]), ts[k], max(x[1] for x in ha))
    return o


def ve_clip(A, J, img, ten, dang, cao_px=300):
    an = an_slot(J)
    only = [i for i in range(len(J["slots"])) if i not in an]
    ci = A.clip(J, ten)
    D = J["anims"][ci]["dur"]
    fps = 30
    n = int(round(D * fps))
    ts = [i / fps for i in range(n + 1)]
    Ps = [tu_the(A, J, ci, t) for t in ts]
    P0 = tu_the(A, J, A.clip(J, "idle"), 0.0)
    bs = []
    for P in Ps + [P0]:
        V = np.vstack(list(dinh(P, an).values()))
        bs.append((V[:, 0].min(), V[:, 1].min(), V[:, 0].max(), V[:, 1].max()))
    bs = np.array(bs)
    h = J["game"]["height"]
    pad = 0.06 * h
    box = (bs[:, 0].min() - pad, bs[:, 1].min() - pad, bs[:, 2].max() + pad, bs[:, 3].max() + pad)
    sc = cao_px / h
    ev = [(e["t"], e["name"]) for e in J["anims"][ci].get("ev", [])]
    an_au = an | slot_aura(J)
    y_dat = float(np.vstack(list(dinh(tu_the(A, J, A.clip(J, "idle"), 0.0, aura=False), an_au).values()))[:, 1].min())
    frames = []
    for P in Ps:
        im = A.render(J, img, P, box, sc, bg=BG, ss=2, only=only).convert("RGB")
        d = ImageDraw.Draw(im)
        gy = (box[3] - y_dat) * sc
        d.line([(0, gy), (im.width, gy)], fill=(170, 170, 170), width=1)
        frames.append(im)
    os.makedirs(XEM, exist_ok=True)
    gif = os.path.join(XEM, f"{dang}_{ten}.gif")
    # khung cuối trùng khung đầu (clip lặp): GIF bỏ khung cuối để vòng lặp không đứng một nhịp
    frames[0].save(gif, save_all=True, append_images=frames[1:-1], duration=int(round(1000 / fps)), loop=0, optimize=False)
    sel = [int(round(x)) for x in np.linspace(0, n, 12)]
    for te, nm in ev:                                  # kéo khung về đúng sự kiện chính (cham_dat, gam), giữ khung đầu / cuối
        if nm in ("cham_dat", "gam"):
            q = 1 + int(np.argmin([abs(s / fps - te) for s in sel[1:-1]]))
            sel[q] = int(round(te * fps))
    nhan = {}
    for te, nm in ev:
        q = int(np.argmin([abs(s / fps - te) for s in sel]))
        if abs(sel[q] / fps - te) <= 0.05 and nm not in nhan.get(q, []):
            nhan.setdefault(q, []).append(nm)
    font = ImageFont.truetype(FONT, 17)
    w0, h0 = frames[0].size
    k = min(1.0, 215.0 / w0)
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
          f"{di['ngang'][0] / h:.2f} × chiều cao; thấp nhất y {di['thap'][0]:.1f}; thiên thạch thấp nhất y {di['thien_thach_thap'][0]:.0f}")
    for ten in MOI:
        o = do(A, J, ten)
        print(f"  {ten}: {o['dur']:.2f} s, sự kiện {[(round(t, 3), n) for t, n in o['ev']]}")
        print(f"    nối vòng: khung đầu ↔ cuối lệch {o['dau_cuoi'][0]:.3f}" +
              (f"; khung đầu ↔ khung 0 idle lệch {o['dau_idle0'][0]:.3f} ({o['dau_idle0'][1]})" if ten == "win" else ""))
        print(f"    góc nhảy 60 khung/giây: khoá {o['goc_khoa'][0]:.1f}° ({o['goc_khoa'][1]} @ {o['goc_khoa'][2]:.3f}s), "
              f"thế giới {o['goc_tg'][0]:.1f}° ({o['goc_tg'][1]} @ {o['goc_tg'][2]:.3f}s)")
        print(f"    bước dời lớn nhất {o['buoc'][0]:.2f} ({o['buoc'][1]} @ {o['buoc'][2]:.3f}s)")
        print(f"    ngang lớn nhất (thân) {o['ngang'][0]:.0f} = {o['ngang'][0] / h:.2f} × chiều cao (@ {o['ngang'][1]:.2f}s; idle "
              f"{o['ngang_idle'] / h:.2f}); thấp nhất y {o['thap'][0]:.1f} (@ {o['thap'][1]:.2f}s; idle {o['thap_idle']:.1f}); vuốt trước lúc "
              f"cham_dat: {[(round(t, 2), round(y, 1)) for t, y in o['cham']]}; thiên thạch thấp nhất y {o['thien_thach_thap'][0]:.0f}")
        g = o["gian"]
        top = sorted(g.items(), key=lambda kv: -max(kv[1][0] - 1, 1 - kv[1][1]))[:5]
        print("    giãn / co cạnh lưới so idle (lớn nhất): " + "; ".join(f"{k} ×{v[0]:.3f} @ {v[2]:.2f}s / ×{v[1]:.3f} @ {v[3]:.2f}s"
                                                                           for k, v in top))
        if "ham" in o:
            print(f"    hàm há nhất {o['ham'][0]:.1f}° so idle (@ {o['ham'][1]:.2f}s); bản lề lệch khỏi đầu tối đa {o['ham'][2]:.2f} đv")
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
        ten = DANG[a[1]][0]
        rest = [x for x in a[2:] if not x.startswith("--")]
        kiem(ten, rest[0] if rest else os.path.join(TT, "ra", ten + ".atomik"), "--chi-so" not in a)


if __name__ == "__main__":
    main(sys.argv[1:])

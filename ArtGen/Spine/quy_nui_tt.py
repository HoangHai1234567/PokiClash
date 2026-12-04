# -*- coding: utf-8 -*-
"""Sơn Viên (phu_van: quy_nui_non → quy_nui_1): clip thắng / thua ("win", "lose"), 2026-12-04 (đặc tả ArtGen/Spine/thang_thua/DAC_TA.md).
Clip viết trong quy_nui_non_rig.py (dạng 1) và quy_nui_rig.py (dạng 2) như mọi clip khác. Script này chỉ dựng ra thư mục riêng, gộp tiến hoá,
ghép hai clip mới vào file game (ghi ra thang_thua/ra/) và kiểm. Không ghi vào Assets.

    py -3 -I ArtGen/Spine/quy_nui_tt.py dung <1|2>     dựng rig (qua quai/khoa.py nang) → thang_thua/dung/quy_nui_non | quy_nui_1;
                                                     dạng 1 gộp tiến hoá như quy_nui_non_th.py (dạng 2 = bản trong game) → quy_nui_non_th.atomik
    py -3 -I ArtGen/Spine/quy_nui_tt.py ghep <1|2>     ghép CHỈ win + lose vào file game → thang_thua/ra/<dạng>.atomik (thang_thua/ghep_clip.py)
    py -3 -I ArtGen/Spine/quy_nui_tt.py kiem <1|2> [file.atomik] [--chi-so]
                                                     kiểm trên file đã ghép (mặc định thang_thua/ra/<dạng>.atomik), tư thế tính bằng
                                                     mo_xe/atomik_dang.py (chép Game/Atomik/AtomikPose.cs): nối vòng, khung đầu win ↔ khung 0 idle,
                                                     góc nhảy 60 khung/giây, bước dời, khung bao, đáy lúc cham_dat; ghi GIF tốc độ thật + tờ khung
                                                     12 khung (giờ + sự kiện) → thang_thua/xem/<dạng>_win|lose.(gif|png) (TT_XEM: thư mục khác)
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
DANG = {"1": ("quy_nui_non", "quy_nui_non_rig.py", "QNN_RA"), "2": ("quy_nui_1", "quy_nui_rig.py", "QN_RA")}


def game_file(ten):
    return os.path.join(PROJ, "Assets", "03 Art", "Heroes", "Forms", ten, ten + ".atomik")


def dung(k):
    ten, scr, env = DANG[k]
    ra = os.path.join(TT, "dung", ten)
    os.makedirs(ra, exist_ok=True)
    e = dict(os.environ, PYTHONHASHSEED="0")
    e[env] = ra
    py = sys.executable
    rc = subprocess.call([py, "-I", os.path.join(HERE, "quai", "khoa.py"), "nang", "--", py, "-I", os.path.join(HERE, scr)], env=e)
    if rc:
        raise SystemExit(f"dựng lỗi ({rc})")
    if k == "1":                                       # gộp tiến hoá: rig dạng 1 + bản nhẹ dạng 2 (bản trong game) + clip evolve
        sys.path.insert(0, HERE)
        import quy_nui_non_th as TH
        TH.RIG1 = ra
        TH.th()
    print("xong", ra)


def ghep(k):
    ten = DANG[k][0]
    moi = os.path.join(TT, "dung", ten, ("quy_nui_non_th" if k == "1" else ten) + ".atomik")
    ra = os.path.join(TT, "ra", ten + ".atomik")
    rc = subprocess.call([sys.executable, "-I", os.path.join(TT, "ghep_clip.py"), game_file(ten), moi, ra, "win", "lose"])
    if rc:
        raise SystemExit(f"ghép lỗi ({rc})")


# ---------------------------------------------------------------- kiểm trên file đã ghép (runtime chép từ AtomikPose.cs)
def _A():
    sys.path.insert(0, os.path.join(HERE, "mo_xe"))
    import atomik_dang as A
    return A


def an_slot(J):
    """slot của dạng gộp tiến hoá (n_*): bỏ khỏi khung bao / hình vẽ."""
    return {i for i, s in enumerate(J["slots"]) if s["name"].startswith("n_")}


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


def do(A, J, ten, fps=60):
    an = an_slot(J)
    ci = A.clip(J, ten)
    c = J["anims"][ci]
    D = c["dur"]
    n = int(round(D * fps))
    ts = [i / fps for i in range(n + 1)]
    Ps = []
    for t in ts:
        P = A.Pose(J)
        P.at(ci, t)
        Ps.append(P)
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
    P0 = A.Pose(J)
    P0.at(A.clip(J, "idle"), 0.0)
    d, w = lech(Ps[0], P0, an)
    o["dau_idle0"] = (d, ten_slot(J, w))
    xs0, xs1, ys0 = [], [], []
    for P in Ps:
        V = np.vstack(list(dinh(P, an).values()))
        xs0.append(V[:, 0].min())
        xs1.append(V[:, 0].max())
        ys0.append(V[:, 1].min())
    W = np.array(xs1) - np.array(xs0)
    o["ngang"] = (float(W.max()), ts[int(np.argmax(W))])
    o["thap"] = (float(min(ys0)), ts[int(np.argmin(ys0))])
    o["cham"] = [(t, float(ys0[int(round(t * fps))])) for t, nm in o["ev"] if nm == "cham_dat"]
    return o


def ve_clip(A, J, img, ten, dang, cao_px=300):
    an = an_slot(J)
    only = [i for i in range(len(J["slots"])) if i not in an]
    ci = A.clip(J, ten)
    D = J["anims"][ci]["dur"]
    fps = 30
    n = int(round(D * fps))
    ts = [i / fps for i in range(n + 1)]
    Ps = []
    for t in ts:
        P = A.Pose(J)
        P.at(ci, t)
        Ps.append(P)
    P0 = A.Pose(J)
    P0.at(A.clip(J, "idle"), 0.0)
    bs = []
    for P in Ps + [P0]:
        V = np.vstack(list(dinh(P, an).values()))
        bs.append((V[:, 0].min(), V[:, 1].min(), V[:, 0].max(), V[:, 1].max()))
    bs = np.array(bs)
    h = J["game"]["height"]
    pad = 0.08 * h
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
    frames[0].save(gif, save_all=True, append_images=frames[1:-1], duration=int(round(1000 / fps)), loop=0, optimize=False)
    sel = [int(round(x)) for x in np.linspace(0, n, 12)]
    # chỉ kéo khung về đúng sự kiện chính (cham_dat, gam), giữ khung đầu / cuối; sự kiện phụ (dam_nguc...) chỉ ghi nhãn khi rơi gần khung
    for te, nm in ev:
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
          f"{di['ngang'][0] / h:.2f} × chiều cao; thấp nhất y {di['thap'][0]:.1f}")
    for ten in MOI:
        o = do(A, J, ten)
        print(f"  {ten}: {o['dur']:.2f} s, sự kiện {[(round(t, 3), n) for t, n in o['ev']]}")
        print(f"    nối vòng: khung đầu ↔ cuối lệch {o['dau_cuoi'][0]:.3f}" +
              (f"; khung đầu ↔ khung 0 idle lệch {o['dau_idle0'][0]:.3f} ({o['dau_idle0'][1]})" if ten == "win" else ""))
        print(f"    góc nhảy 60 khung/giây: khoá {o['goc_khoa'][0]:.1f}° ({o['goc_khoa'][1]} @ {o['goc_khoa'][2]:.3f}s), "
              f"thế giới {o['goc_tg'][0]:.1f}° ({o['goc_tg'][1]} @ {o['goc_tg'][2]:.3f}s)")
        print(f"    bước dời lớn nhất {o['buoc'][0]:.2f} ({o['buoc'][1]} @ {o['buoc'][2]:.3f}s)")
        print(f"    ngang lớn nhất {o['ngang'][0]:.0f} = {o['ngang'][0] / h:.2f} × chiều cao (@ {o['ngang'][1]:.2f}s); "
              f"thấp nhất y {o['thap'][0]:.1f} (@ {o['thap'][1]:.2f}s); lúc cham_dat: {[(round(t, 2), round(y, 1)) for t, y in o['cham']]}")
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

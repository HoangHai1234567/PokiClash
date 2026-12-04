# -*- coding: utf-8 -*-
"""Long Vuốt (long_vuot: long_vuot_1 → long_vuot_2, rig người cây nguoi_cay_1 / nguoi_cay_2): clip thắng / thua ("win", "lose"), 2026-12-04
(đặc tả ArtGen/Spine/thang_thua/DAC_TA.md). Hai clip viết trong nguoi_cay_rig.py (lam_clip) như mọi clip khác. Script này chỉ dựng ra thư
mục riêng, ghép hai clip mới vào file game (ghi ra thang_thua/ra/) và kiểm. Không ghi vào Assets, không ghi inbox.

    py -3 -I ArtGen/Spine/nguoi_cay_tt.py dung <1|2>    dựng rig qua quai/khoa.py nang (NC_DANG, NC_RA_GOC = thang_thua/dung) →
                                                      thang_thua/dung/nguoi_cay_<dạng>/. Dạng 1 tự gộp tiến hoá trong script (bản nhẹ dạng 2
                                                      dựng ở thang_thua/dung/nguoi_cay_2/_nhe.pkl) nên file ra đã có xương n_* như file game.
    py -3 -I ArtGen/Spine/nguoi_cay_tt.py ghep <1|2>    ghép CHỈ win + lose vào file game → thang_thua/ra/long_vuot_<dạng>.atomik
    py -3 -I ArtGen/Spine/nguoi_cay_tt.py kiem <1|2> [file.atomik] [--chi-so]
                                                      kiểm trên file đã ghép (mặc định thang_thua/ra/long_vuot_<dạng>.atomik), tư thế tính bằng
                                                      mo_xe/atomik_dang.py (chép Game/Atomik/AtomikPose.cs): nối vòng, khung đầu win ↔ khung 0 idle,
                                                      góc nhảy 60 khung/giây, bước dời, khung bao, đáy điểm đục (lúc cham_dat, thấp nhất), slot chạm
                                                      đất; GIF tốc độ thật + tờ 12 khung → thang_thua/xem/long_vuot_<dạng>_win|lose.(gif|png)
    thêm --thu: ghép / GIF / tờ khung ghi vào thang_thua/dung/_thu/long_vuot (bản thử, không đè bản nộp)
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
DUNG = os.path.join(TT, "dung")
RA = os.path.join(TT, "ra")
XEM = os.path.join(TT, "xem")
BG = (214, 214, 214)
FONT = "C:/Windows/Fonts/arial.ttf"
MOI = ("win", "lose")
DANG = {"1": "long_vuot_1", "2": "long_vuot_2"}
DAT_Y = -3.0                                             # mặt nạ mặt đất của rig (nguoi_cay_rig.DAT_Y): dưới đây bị cắt


def game_file(ten):
    return os.path.join(PROJ, "Assets", "03 Art", "Heroes", "Forms", ten, ten + ".atomik")


def dung(k):
    e = dict(os.environ, PYTHONHASHSEED="0", NC_DANG=k, NC_RA_GOC=DUNG)
    py = sys.executable
    rc = subprocess.call([py, "-I", os.path.join(HERE, "quai", "khoa.py"), "nang", "--", py, "-I", os.path.join(HERE, "nguoi_cay_rig.py")],
                         env=e)
    if rc:
        raise SystemExit(f"dựng lỗi ({rc})")
    print("xong", os.path.join(DUNG, f"nguoi_cay_{k}"))


def ghep(k):
    ten = DANG[k]
    moi = os.path.join(DUNG, f"nguoi_cay_{k}", f"nguoi_cay_{k}.atomik")
    os.makedirs(RA, exist_ok=True)
    rc = subprocess.call([sys.executable, "-I", os.path.join(TT, "ghep_clip.py"), game_file(ten), moi, os.path.join(RA, ten + ".atomik"),
                          *MOI])
    if rc:
        raise SystemExit(f"ghép lỗi ({rc})")


# ---------------------------------------------------------------- kiểm trên file đã ghép (runtime chép từ AtomikPose.cs)
def _A():
    sys.path.insert(0, os.path.join(HERE, "mo_xe"))
    import atomik_dang as A
    return A


def an_slot(J):
    """slot ẩn sẵn (dạng gộp tiến hoá n_*, dây gai, quả cầu, mặt nạ): bỏ khỏi khung bao / hình vẽ."""
    return {i for i, s in enumerate(J["slots"]) if s["name"].startswith("n_") or (s.get("fade", 0) or 0) >= 1}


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
    return J["slots"][w[0]]["name"] if isinstance(w, tuple) and w else w


def pose(A, J, ci, t):
    P = A.Pose(J)
    P.at(ci, t)
    return P


def thap_duc(A, J, img, P, an, only=None):
    """y thế giới thấp nhất của điểm ảnh ĐỤC (alpha > 128) ở tư thế P (vẽ thật, bước 0,5 đơn vị rig): chỗ chạm đất thật, không tính lề
    trong suốt của lưới. only: chỉ các slot đó."""
    only = [i for i in range(len(J["slots"])) if i not in an] if only is None else only
    V = np.vstack([V for s, a, V, al in P.items() if al > 0.05 and s in only])
    box = (V[:, 0].min() - 2, V[:, 1].min() - 2, V[:, 0].max() + 2, V[:, 1].max() + 2)
    sc = 2.0
    im = np.asarray(A.render(J, img, P, box, sc, bg=None, ss=1, only=only))[..., 3]
    rows = np.nonzero((im > 128).any(axis=1))[0]
    return box[3] - (rows.max() + 0.5) / sc if len(rows) else float("inf")


def do(A, J, img, ten, fps=60):
    an = an_slot(J)
    ci = A.clip(J, ten)
    c = J["anims"][ci]
    D = c["dur"]
    n = int(round(D * fps))
    ts = [i / fps for i in range(n + 1)]
    Ps = [pose(A, J, ci, t) for t in ts]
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
    d, w = lech(Ps[0], pose(A, J, A.clip(J, "idle"), 0.0), an)
    o["dau_idle0"] = (d, ten_slot(J, w))
    xs0, xs1 = [], []
    for P in Ps:
        V = np.vstack(list(dinh(P, an).values()))
        xs0.append(V[:, 0].min())
        xs1.append(V[:, 0].max())
    W = np.array(xs1) - np.array(xs0)
    o["ngang"] = (float(W.max()), ts[int(np.argmax(W))])
    # đáy điểm đục: mỗi 1/15 s + đúng lúc cham_dat; slot nào chạm mặt nạ đất (bị cắt) thì ghi tên
    ys = [(t, thap_duc(A, J, img, P, an)) for t, P in list(zip(ts, Ps))[::4]]
    o["duc_thap"] = min(ys, key=lambda q: q[1])
    o["duc_cao"] = max(ys, key=lambda q: q[1])
    o["duc_cham"] = [(t, thap_duc(A, J, img, pose(A, J, ci, t), an)) for t, nm in o["ev"] if nm == "cham_dat"]
    cham = {}
    sl = [s["name"] for s in J["slots"]]
    chi = [i for i, s in enumerate(sl) if i not in an and not s.startswith(("ban_", "cat"))]  # ngoài bàn chân
    for t, P in list(zip(ts, Ps))[::6]:
        for i in chi:
            if any(s == i and al > 0.05 for s, a, V, al in P.items()):
                y = thap_duc(A, J, img, P, an, only=[i])
                if y < DAT_Y + 4.0 and (sl[i] not in cham or y < cham[sl[i]][0]):
                    cham[sl[i]] = (y, t)
    o["cham_dat_slot"] = cham
    return o


def ve_clip(A, J, img, ten, dang, cao_px=300):
    an = an_slot(J)
    only = [i for i in range(len(J["slots"])) if i not in an]
    ci = A.clip(J, ten)
    D = J["anims"][ci]["dur"]
    fps = 30
    n = int(round(D * fps))
    ts = [i / fps for i in range(n + 1)]
    Ps = [pose(A, J, ci, t) for t in ts]
    P0 = pose(A, J, A.clip(J, "idle"), 0.0)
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
    font = ImageFont.truetype(FONT, 15)
    frames = []
    for t, P in zip(ts, Ps):
        im = A.render(J, img, P, box, sc, bg=BG, ss=2, only=only).convert("RGB")
        d = ImageDraw.Draw(im)
        gy = box[3] * sc
        d.line([(0, gy), (im.width, gy)], fill=(160, 160, 160), width=2)
        txt = f"{dang} {ten} {t:.2f}s"
        for te, nm in ev:
            if te - 0.5 / fps <= t < te + 3.5 / fps:
                txt += f"  [{nm}]"
        d.text((8, 6), txt, fill=(70, 70, 70), font=font)
        frames.append(im)
    os.makedirs(XEM, exist_ok=True)
    gif = os.path.join(XEM, f"{dang}_{ten}.gif")
    # khung cuối trùng khung đầu (clip lặp): GIF bỏ khung cuối để vòng lặp không đứng một nhịp
    frames[0].save(gif, save_all=True, append_images=frames[1:-1], duration=int(round(1000 / fps)), loop=0, optimize=False)
    # tờ 12 khung (như mẫu Tí Tách): giờ đều D·i/12, khung gần mỗi sự kiện dời về đúng giờ sự kiện; giờ + sự kiện ghi DƯỚI khung
    sel = [i * D / 12 for i in range(12)]
    evs = {}
    for te, nm in ev:                                    # mỗi sự kiện một khung riêng (khung gần nhất chưa bị sự kiện khác lấy)
        k = min((q for q in range(1, 12) if q not in evs), key=lambda q: abs(sel[q] - te))
        sel[k] = te
        evs.setdefault(k, []).append(nm)
    w0, h0 = frames[0].size
    k_ = min(1.0, 215.0 / w0)
    tw, th = int(w0 * k_), int(h0 * k_)
    lab = 40
    cot = 6
    sheet = Image.new("RGB", (tw * cot, (th + lab) * 2), BG)
    d = ImageDraw.Draw(sheet)
    font2 = ImageFont.truetype(FONT, 15)
    for q, t in enumerate(sel):
        im = A.render(J, img, pose(A, J, ci, t), box, sc, bg=BG, ss=2, only=only).convert("RGB")
        ImageDraw.Draw(im).line([(0, box[3] * sc), (im.width, box[3] * sc)], fill=(160, 160, 160), width=2)
        x0, y0 = (q % cot) * tw, (q // cot) * (th + lab)
        sheet.paste(im.resize((tw, th), Image.LANCZOS), (x0, y0))
        d.text((x0 + 5, y0 + th + 2), f"{ten} {t:.2f}s", fill=(20, 20, 20), font=font2)
        if q in evs:
            d.text((x0 + 5, y0 + th + 20), " ".join(evs[q]), fill=(170, 0, 0), font=font2)
    for q in range(1, cot):
        d.line([(q * tw, 0), (q * tw, sheet.height)], fill=(150, 150, 150))
    png = os.path.join(XEM, f"{dang}_{ten}.png")
    sheet.save(png)
    return gif, png, len(frames) - 1


def kiem(dang, path, ve=True):
    A = _A()
    J, img, _ = A.load(path)
    h = J["game"]["height"]
    an = an_slot(J)
    print(f"{path}: chiều cao game {h:.0f}; clip {[c['name'] for c in J['anims']]}")
    day0 = thap_duc(A, J, img, pose(A, J, A.clip(J, "idle"), 0.0), an)
    print(f"  idle khung 0: đáy điểm đục y = {day0:.1f}")
    for ten in MOI:
        o = do(A, J, img, ten)
        print(f"  {ten}: {o['dur']:.2f} s, sự kiện {[(round(t, 3), n) for t, n in o['ev']]}")
        print(f"    nối vòng: khung đầu ↔ cuối lệch {o['dau_cuoi'][0]:.3f}" +
              (f"; khung đầu ↔ khung 0 idle lệch {o['dau_idle0'][0]:.3f} ({o['dau_idle0'][1]})" if ten == "win" else ""))
        print(f"    góc nhảy 60 khung/giây: khoá {o['goc_khoa'][0]:.1f}° ({o['goc_khoa'][1]} @ {o['goc_khoa'][2]:.3f}s), "
              f"thế giới {o['goc_tg'][0]:.1f}° ({o['goc_tg'][1]} @ {o['goc_tg'][2]:.3f}s)")
        print(f"    bước dời lớn nhất {o['buoc'][0]:.2f} ({o['buoc'][1]} @ {o['buoc'][2]:.3f}s) = {o['buoc'][0] / h:.3f} × cao")
        print(f"    ngang lớn nhất {o['ngang'][0]:.0f} = {o['ngang'][0] / h:.2f} × chiều cao (@ {o['ngang'][1]:.2f}s)")
        print(f"    đáy điểm đục so với idle 0: thấp nhất {o['duc_thap'][1] - day0:+.1f} (@ {o['duc_thap'][0]:.2f}s), cao nhất "
              f"{o['duc_cao'][1] - day0:+.1f} (@ {o['duc_cao'][0]:.2f}s); lúc cham_dat "
              f"{[(round(t, 2), round(y - day0, 1)) for t, y in o['duc_cham']]}")
        print("    slot ngoài bàn chân chạm mặt nạ đất: " +
              (", ".join(f"{s} y={y:.1f} @ {t:.2f}s" for s, (y, t) in o["cham_dat_slot"].items()) or "không"))
        if ve:
            gif, png, nf = ve_clip(A, J, img, ten, dang)
            print(f"    {gif} ({nf} khung) | {png}")


def main(a):
    global RA, XEM
    if "--thu" in a:
        RA = XEM = os.path.join(DUNG, "_thu", "long_vuot")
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
        kiem(ten, rest[0] if rest else os.path.join(RA, ten + ".atomik"), "--chi-so" not in a)


if __name__ == "__main__":
    main(sys.argv[1:])

# -*- coding: utf-8 -*-
"""Viêm Dũng (huyen_viem: dat_nung_non → dat_nung_1): clip thắng / thua ("win", "lose"), 2026-12-04 (đặc tả ArtGen/Spine/thang_thua/DAC_TA.md).
Hai clip viết trong dat_nung_rig.py (clip_thang_thua, chung cho hai dạng) như mọi clip khác. Script này chỉ dựng ra thư mục riêng, gộp tiến
hoá (dạng 1), ghép CHỈ hai clip mới vào file game (ghi ra thang_thua/ra/) và kiểm. Không ghi vào Assets.

    py -3 -I ArtGen/Spine/dat_nung_tt.py quet <thư mục SXS>      dựng lại dữ liệu quét con gốc monster_3625 (info / att_goc / sample) vào
                                                               <SXS>/scan/monster_3625 (chép rig gốc từ D:\\Ripper\\SwordxStaff\\web sang
                                                               <SXS>/web/...): máy thiếu thư mục scan của con này thì đặt SXS=<thư mục> rồi dựng
    py -3 -I ArtGen/Spine/dat_nung_tt.py dung <1|2>              dựng rig (qua quai/khoa.py nang) → thang_thua/dung/dat_nung_non | dat_nung_1;
                                                               dạng 1 gộp tiến hoá như dat_nung_non.py th (dạng 2 = bản trong game) → dat_nung_non_th.atomik
    py -3 -I ArtGen/Spine/dat_nung_tt.py ghep <1|2>              ghép CHỈ win + lose vào file game → thang_thua/ra/<dạng>.atomik (thang_thua/ghep_clip.py)
    py -3 -I ArtGen/Spine/dat_nung_tt.py kiem <1|2> [file] [--chi-so]
                                                               kiểm trên file đã ghép (tư thế tính bằng mo_xe/atomik_dang.py, chép AtomikPose.cs):
                                                               nối vòng, khung đầu win ↔ khung 0 idle, góc nhảy 60 khung/giây, bước dời, khung bao,
                                                               núm chuôi lúc cham_dat, kiếm ↔ nắm tay thẳng hàng, hình TẮT đè khít, kéo giãn; GIF tốc độ
                                                               thật + tờ khung 12 khung → thang_thua/xem/<dạng>_win|lose.(gif|png) (TT_XEM: thư mục khác)
    py -3 -I ArtGen/Spine/dat_nung_tt.py can <1|2> <clip> <giây,...> <cx,cy,rộng,cao> [file]
                                                               soi CẬN một vùng (đơn vị rig) ở các giây → TT_XEM hoặc thang_thua/dung/<dạng>/can_<clip>.png
"""
import math
import os
import shutil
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
DANG = {"1": "dat_nung_non", "2": "dat_nung_1"}
MON = "monster_3625"


def game_file(ten):
    return os.path.join(PROJ, "Assets", "03 Art", "Heroes", "Forms", ten, ten + ".atomik")


def quet(sxs):
    """dữ liệu quét con gốc (như các con khác ở D:\\Ripper\\SwordxStaff\\scan): chạy runtime Spine gốc trong Chrome ngầm (qua khoá chrome)."""
    goc = os.path.join(r"D:\Ripper\SwordxStaff", "web", "assets", "Monster", MON)
    rig = os.path.join(sxs, "web", "assets", "Monster", MON)
    sc = os.path.join(sxs, "scan", MON)
    os.makedirs(rig, exist_ok=True)
    os.makedirs(sc, exist_ok=True)
    for f in os.listdir(goc):
        if not os.path.exists(os.path.join(rig, f)):
            shutil.copy2(os.path.join(goc, f), rig)
    py = sys.executable
    chay = os.path.join(HERE, "mo_xe", "chay.py")
    khoa = [py, "-I", os.path.join(HERE, "quai", "khoa.py"), "chrome", "--"]
    for args in (["info", rig, MON, os.path.join(sc, "info.json")], ["att", rig, MON, os.path.join(sc, "att_goc.json")],
                 ["sample", rig, MON, os.path.join(sc, "sample.json"), "idle_01,run_01,skill_01_1,skill_04_1,hit_01,die_01", "30"]):
        if subprocess.call(khoa + [py, "-I", chay] + args):
            raise SystemExit("quét lỗi")
    print("xong", sc, "→ đặt SXS =", sxs)


def dung(k):
    ten = DANG[k]
    ra = os.path.join(TT, "dung", ten)
    os.makedirs(ra, exist_ok=True)
    e = dict(os.environ, PYTHONHASHSEED="0", DN_RA=ra)
    e.pop("DN_NON", None)
    if k == "1":
        e["DN_NON"] = "1"
    py = sys.executable
    rc = subprocess.call([py, "-I", os.path.join(HERE, "quai", "khoa.py"), "nang", "--", py, "-I", os.path.join(HERE, "dat_nung_rig.py")], env=e)
    if rc:
        raise SystemExit(f"dựng lỗi ({rc})")
    if k == "1":                                       # gộp tiến hoá: rig dạng 1 + bản nhẹ dạng 2 (bản trong game) + clip evolve
        sys.path.insert(0, HERE)
        import dat_nung_non as DN
        DN.RIG = ra
        DN.SRC_B = game_file("dat_nung_1")
        DN.th()
    print("xong", ra)


def ghep(k):
    ten = DANG[k]
    moi = os.path.join(TT, "dung", ten, (ten + "_th" if k == "1" else ten) + ".atomik")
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


def tu_the(A, J, ten, fps):
    ci = A.clip(J, ten)
    D = J["anims"][ci]["dur"]
    n = int(round(D * fps))
    ts = [i / fps for i in range(n + 1)]
    return ts, [A.Pose(J).at(ci, t) for t in ts], J["anims"][ci]


def do(A, J, ten, fps=60):
    an = an_slot(J)
    ts, Ps, c = tu_the(A, J, ten, fps)
    D = c["dur"]
    names = [b["name"] for b in J["bones"]]
    B = A.bi(J)
    S = A.si(J)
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
    P0 = A.Pose(J).at(A.clip(J, "idle"), 0.0)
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
    o["thap"] = (float(min(ys0)), ts[int(np.argmin(ys0))])
    o["cao"] = (float(max(ys1)), ts[int(np.argmax(ys1))])
    # núm chuôi kiếm (đỉnh thấp nhất của slot kiếm) lúc cham_dat
    sk_ = S["P_wuqi"]
    o["cham"] = []
    for t, nm in o["ev"]:
        if nm == "cham_dat":
            P = Ps[int(round(t * fps))]
            o["cham"].append((t, float(P.verts(P.att[sk_])[:, 1].min()), float(ys0[int(round(t * fps))])))
    # kiếm ↔ nắm tay (bàn tay L_shou) ↔ mũi (bone185): góc tương đối và khoảng cách giữ như dáng gốc
    def rel(P):
        a1 = math.degrees(math.atan2(P.w[B["L_shou"], 2], P.w[B["L_shou"], 0]))
        a2 = math.degrees(math.atan2(P.w[B["bone11"], 2], P.w[B["bone11"], 0]))
        d185 = float(np.hypot(*(P.w[B["bone185"], 4:] - P.w[B["bone11"], 4:])))
        d11 = float(np.hypot(*(P.w[B["bone11"], 4:] - P.w[B["L_shou"], 4:])))
        return (a2 - a1 + 180) % 360 - 180, d185, d11
    r0 = rel(P0)
    rr = np.array([rel(P) for P in Ps])
    o["kiem"] = (float(np.abs((rr[:, 0] - r0[0] + 180) % 360 - 180).max()), float(np.abs(rr[:, 1] - r0[1]).max()),
                 float(np.abs(rr[:, 2] - r0[2]).max()))
    # đo trong hệ thế giới bị nén giãn theo "move" (nện) nên lệch chút; đo chắc: clip có khoá nào trên xương kiếm (bone11, bone185) không
    o["khoa_kiem"] = sorted({names[tl["bone"]] for tl in c.get("tls") or [] if names[tl["bone"]] in ("bone11", "bone185")})
    # hình TẮT (~t) đè khít mảnh gốc: lệch đỉnh lớn nhất khi đang hiện
    tat = 0.0
    for s in ("P_huoyan17", "P_tou", "P_huoyan20"):
        if s + "~t" not in S:
            continue
        for P in Ps:
            if P.alpha[S[s + "~t"]] > 0.01 and P.att[S[s]] >= 0:
                tat = max(tat, float(np.abs(P.verts(P.att[S[s + "~t"]]) - P.verts(P.att[S[s]])).max()))
    o["tat"] = tat
    # tỉ lệ xương (kéo giãn mảnh) so với dáng gốc: lớn nhất ngoài lõi (bone27), xương rời r_*, bàn tay xoè bone115
    kmax = (0.0, "")
    for P in Ps:
        for i, b in enumerate(J["bones"]):
            nm = b["name"]
            if nm.startswith(("n_", "r_")) or nm in ("bone27", "bone115"):
                continue
            k = max(abs(P.l[i, 3] / (b["sx"] or 1) - 1), abs(P.l[i, 4] / (b["sy"] or 1) - 1))
            if k > kmax[0]:
                kmax = (float(k), nm)
    o["gian"] = kmax
    return o


def ve_clip(A, J, img, ten, dang, cao_px=300):
    an = an_slot(J)
    only = [i for i in range(len(J["slots"])) if i not in an]
    fps = 30
    ts, Ps, c = tu_the(A, J, ten, fps)
    n = len(ts) - 1
    P0 = A.Pose(J).at(A.clip(J, "idle"), 0.0)
    bs = []
    for P in Ps + [P0]:
        V = np.vstack(list(dinh(P, an).values()))
        bs.append((V[:, 0].min(), V[:, 1].min(), V[:, 0].max(), V[:, 1].max()))
    bs = np.array(bs)
    h = J["game"]["height"]
    pad = 0.08 * h
    box = (bs[:, 0].min() - pad, min(bs[:, 1].min(), 0.0) - pad, bs[:, 2].max() + pad, bs[:, 3].max() + pad)
    sc = cao_px / h
    ev = [(e["t"], e["name"]) for e in c.get("ev", [])]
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
    da_keo = set()
    for te, nm in ev:                                  # kéo khung về đúng sự kiện chính (mỗi sự kiện một ô riêng)
        if nm in ("cham_dat", "gam"):
            q = min((q for q in range(1, len(sel) - 1) if q not in da_keo), key=lambda q: abs(sel[q] / fps - te))
            sel[q] = int(round(te * fps))
            da_keo.add(q)
    sel = sorted(sel)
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
    return gif, png, n


def kiem(dang, path, ve=True):
    A = _A()
    J, img, _ = A.load(path)
    h = J["game"]["height"]
    print(f"{path}: chiều cao game {h:.0f}; clip {[c['name'] for c in J['anims']]}")
    di = do(A, J, "idle")
    print(f"  idle: bước dời lớn nhất {di['buoc'][0]:.2f}; góc nhảy khoá {di['goc_khoa'][0]:.1f}°; ngang {di['ngang'][0]:.0f} = "
          f"{di['ngang'][0] / h:.2f} × chiều cao; thấp nhất y {di['thap'][0]:.1f}; cao nhất y {di['cao'][0]:.0f}")
    for ten in MOI:
        o = do(A, J, ten)
        print(f"  {ten}: {o['dur']:.2f} s, sự kiện {[(round(t, 3), n) for t, n in o['ev']]}")
        print(f"    nối vòng: khung đầu ↔ cuối lệch {o['dau_cuoi'][0]:.3f}" +
              (f"; khung đầu ↔ khung 0 idle lệch {o['dau_idle0'][0]:.3f} ({o['dau_idle0'][1]})" if ten == "win" else ""))
        print(f"    góc nhảy 60 khung/giây: khoá {o['goc_khoa'][0]:.1f}° ({o['goc_khoa'][1]} @ {o['goc_khoa'][2]:.3f}s), "
              f"thế giới {o['goc_tg'][0]:.1f}° ({o['goc_tg'][1]} @ {o['goc_tg'][2]:.3f}s)")
        print(f"    bước dời lớn nhất {o['buoc'][0]:.2f} ({o['buoc'][1]} @ {o['buoc'][2]:.3f}s)")
        print(f"    ngang lớn nhất {o['ngang'][0]:.0f} = {o['ngang'][0] / h:.2f} × chiều cao (@ {o['ngang'][1]:.2f}s); "
              f"thấp nhất y {o['thap'][0]:.1f} (@ {o['thap'][1]:.2f}s); cao nhất y {o['cao'][0]:.0f} (@ {o['cao'][1]:.2f}s)")
        print(f"    cham_dat (giây, núm chuôi y, thấp nhất y): {[(round(t, 2), round(y, 1), round(z, 1)) for t, y, z in o['cham']]}")
        print(f"    kiếm ↔ nắm tay (thế giới, gồm nén giãn move): lệch góc {o['kiem'][0]:.3f}°, lệch dài mũi {o['kiem'][1]:.3f}, lệch chuôi ↔ "
              f"cổ tay {o['kiem'][2]:.3f}; khoá trên xương kiếm: {o['khoa_kiem'] or 'không (kiếm cứng theo bàn tay)'}; "
              f"hình TẮT lệch mảnh gốc {o['tat']:.3f}; giãn xương lớn nhất {100 * o['gian'][0]:.1f}% ({o['gian'][1]})")
        if ve:
            gif, png, nf = ve_clip(A, J, img, ten, dang)
            print(f"    {gif} ({nf} khung) | {png}")


def can(dang, clip, ts, view, path):
    A = _A()
    J, img, _ = A.load(path)
    an = an_slot(J)
    only = [i for i in range(len(J["slots"])) if i not in an]
    cx, cy, w, hh = view
    box = (cx - w / 2, cy - hh / 2, cx + w / 2, cy + hh / 2)
    sc = 520.0 / w
    ci = A.clip(J, clip)
    ims = []
    for t in ts:
        im = A.render(J, img, A.Pose(J).at(ci, t), box, sc, bg=BG, ss=2, only=only).convert("RGB")
        ImageDraw.Draw(im).text((6, 6), f"{clip} {t:.2f}s", fill=(20, 20, 20), font=ImageFont.truetype(FONT, 18))
        ims.append(im)
    cot = min(4, len(ims))
    o = Image.new("RGB", (ims[0].width * cot, ims[0].height * ((len(ims) + cot - 1) // cot)), BG)
    for i, im in enumerate(ims):
        o.paste(im, ((i % cot) * im.width, (i // cot) * im.height))
    ra = os.environ.get("TT_XEM") or os.path.join(TT, "dung", dang)
    p = os.path.join(ra, f"can_{clip}.png")
    o.save(p)
    print(p, o.size)


def main(a):
    if a[:1] == ["quet"] and len(a) > 1:
        quet(a[1])
        return
    if not a or a[0] not in ("dung", "ghep", "kiem", "can") or len(a) < 2 or a[1] not in DANG:
        print(__doc__)
        return
    ten = DANG[a[1]]
    if a[0] == "dung":
        dung(a[1])
    elif a[0] == "ghep":
        ghep(a[1])
    elif a[0] == "can":
        can(ten, a[2], [float(x) for x in a[3].split(",")], [float(x) for x in a[4].split(",")],
            a[5] if len(a) > 5 else os.path.join(TT, "ra", ten + ".atomik"))
    else:
        rest = [x for x in a[2:] if not x.startswith("--")]
        kiem(ten, rest[0] if rest else os.path.join(TT, "ra", ten + ".atomik"), "--chi-so" not in a)


if __name__ == "__main__":
    main(sys.argv[1:])

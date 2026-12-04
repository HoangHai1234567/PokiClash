# -*- coding: utf-8 -*-
"""Nhật Vương (kim_nghe: vua_may_1 → vua_may_2): clip thắng / thua ("win", "lose"), 2026-12-04 (đặc tả ArtGen/Spine/thang_thua/DAC_TA.md).
Hai clip viết trong vua_may_rig.py (hàm thang_thua) như mọi clip khác. Script này dựng ra thư mục riêng, đổi tỉ lệ + gộp tiến hoá cho dạng 1
(y như vua_may_non.py rig + quai/doi_vua_may.py th), ghép CHỈ hai clip mới vào file game (thang_thua/ghep_clip.py) và kiểm. Không ghi Assets.
Phần đo / vẽ chép từ quy_nui_tt.py (tư thế tính bằng mo_xe/atomik_dang.py, chép Game/Atomik/AtomikPose.cs).

    py -3 -I ArtGen/Spine/vua_may_tt.py dung <1|2>
        dạng 2: vua_may_rig.py → thang_thua/dung/vua_may_2/vua_may.atomik
        dạng 1: VM_DANG=non vua_may_rig.py → dung/vua_may_1/lon/ → nhân tỉ lệ xương (inbox/vua_may_non/mau/ti_le.json) + game.height mới
                → tắt nổ ảnh (an_no) → gộp bản nhẹ dạng 2 (FILE GAME vua_may_2, chỉ đọc) + clip evolve → dung/vua_may_1/vua_may_1_th.atomik
    py -3 -I ArtGen/Spine/vua_may_tt.py ghep <1|2> [ra.atomik]      ghép win + lose vào file game → thang_thua/ra/<dạng>.atomik (hoặc ra.atomik)
    py -3 -I ArtGen/Spine/vua_may_tt.py kiem <1|2> [file.atomik] [--chi-so]
        nối vòng (đầu ↔ cuối; win còn so khung 0 idle của FILE), góc nhảy 60 khung/giây, bước dời, bề ngang / chiều cao, đáy trượng lúc
        cham_dat, trượng cứng (tâm Mặt Trời trong hệ cán, cán trong hệ cổ tay), bàn chân bám đất; GIF tốc độ thật + tờ 12 khung (giờ + sự kiện)
        → thang_thua/xem/<dạng>_win|lose.(gif|png) (TT_XEM: thư mục khác)
"""
import json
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
DANG = {"1": "vua_may_1", "2": "vua_may_2"}
TI_LE = os.path.join(HERE, "inbox", "vua_may_non", "mau", "ti_le.json")
CO_1, CO_2, NHE = 0.92, 1.1, 0.5                     # như quai/doi_vua_may.py
NO_ANH = ("fx_no", "fx_no0", "fx_no1", "fx_no2")
CANH = ("cw_", "canh_", "hao_quang", "fx_", "sau_")


def game_file(ten):
    return os.path.join(PROJ, "Assets", "03 Art", "Heroes", "Forms", ten, ten + ".atomik")


def _A():
    sys.path.insert(0, os.path.join(HERE, "mo_xe"))
    import atomik_dang as A
    return A


def an_no(A, J):
    """như quai/doi_vua_may.an_no: vụ nổ ảnh trong rig tắt (lớp hạt HatVua.cs làm nổ)."""
    si = {s["name"]: i for i, s in enumerate(J["slots"])}
    ids = {si[n] for n in NO_ANH if n in si}
    for an in J["anims"]:
        for x in an.get("sa") or []:
            if x["slot"] in ids:
                x["keys"] = A.rot_keys([(0, 0), (an["dur"], 0)])
    for i in ids:
        J["slots"][i]["fade"] = 1.0


def dung(k):
    ten = DANG[k]
    ra = os.path.join(TT, "dung", ten)
    e = dict(os.environ, PYTHONHASHSEED="0")
    e.pop("VM_GOC", None)
    if k == "1":
        e["VM_DANG"] = "non"
        e["VM_RA"] = os.path.join(ra, "lon")
    else:
        e.pop("VM_DANG", None)
        e["VM_RA"] = ra
    os.makedirs(e["VM_RA"], exist_ok=True)
    py = sys.executable
    rc = subprocess.call([py, "-I", os.path.join(HERE, "quai", "khoa.py"), "nang", "--", py, "-I", os.path.join(HERE, "vua_may_rig.py")], env=e,
                         stdin=subprocess.DEVNULL)
    if rc:
        raise SystemExit(f"dựng lỗi ({rc})")
    if k == "2":
        print("xong", os.path.join(ra, "vua_may.atomik"))
        return
    A = _A()
    # (vua_may_non.py rig) nhân tỉ lệ xương dạng 1 + game.height theo khung 0 idle không tính cánh / hào quang / hiệu ứng
    J, img, ver = A.load(os.path.join(ra, "lon", "vua_may_non.atomik"))
    A.scale_bones(J, json.load(open(TI_LE, encoding="utf-8")))
    P = A.Pose(J).at(None, 0.0)
    J["game"]["height"] = round(float(max(V[:, 1].max() for s, a, V, al in P.items() if not J["slots"][s]["name"].startswith(CANH))), 2)
    # (quai/doi_vua_may.py th) tắt nổ ảnh, gộp dạng 2 bản nhẹ (file game) + evolve, slot ẩn sẵn giữ ẩn trong evolve
    an_no(A, J)
    JB, imgB, _ = A.load(game_file("vua_may_2"))
    an_A = {i for i, s in enumerate(J["slots"]) if s.get("fade", 0) >= 1}
    an_B = {i for i, s in enumerate(JB["slots"]) if s.get("fade", 0) >= 1}
    nA_s = len(J["slots"])
    k_B = CO_2 / CO_1 * J["game"]["height"] / JB["game"]["height"]
    img = A.gop_tien_hoa(J, img, JB, imgB, k_B, than_A=A.bi(J)["xiabanshen_02"], nhe=NHE)
    ev = J["anims"][-1]
    for x in ev["sa"]:
        if x["slot"] in an_A or (x["slot"] - nA_s) in an_B:
            x["keys"] = A.rot_keys([(0, 0), (ev["dur"], 0)])
    p = os.path.join(ra, "vua_may_1_th.atomik")
    print(p, A.save(p, J, img, ver), "game.height", J["game"]["height"], "k_B", round(k_B, 4))


def ghep(k, ra=None):
    ten = DANG[k]
    moi = os.path.join(TT, "dung", ten, "vua_may_1_th.atomik" if k == "1" else "vua_may.atomik")
    ra = ra or os.path.join(TT, "ra", ten + ".atomik")
    rc = subprocess.call([sys.executable, "-I", os.path.join(TT, "ghep_clip.py"), game_file(ten), moi, ra, "win", "lose"])
    if rc:
        raise SystemExit(f"ghép lỗi ({rc})")


# ---------------------------------------------------------------- kiểm trên file đã ghép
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


def mat_w(P, b):
    a, bb, c, d, x, y = P.w[b]
    return np.array([[a, bb, x], [c, d, y], [0, 0, 1.0]])


def do(A, J, ten, fps=60):
    an = an_slot(J)
    B = A.bi(J)
    S = A.si(J)
    ci = A.clip(J, ten)
    c = J["anims"][ci]
    D = c["dur"]
    n = int(round(D * fps))
    ts = [i / fps for i in range(n + 1)]
    Ps = [A.Pose(J).at(ci, t) for t in ts]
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
    P0 = A.Pose(J).at(A.clip(J, "idle"), 0.0)
    d, w = lech(Ps[0], P0, an)
    o["dau_idle0"] = (d, ten_slot(J, w))
    xs0, xs1, ys0 = [], [], []
    for P in Ps:
        V = np.vstack(list(dinh(P, an).values()))
        xs0.append(V[:, 0].min())
        xs1.append(V[:, 0].max())
        ys0.append(V[:, 1].min())
    Wd = np.array(xs1) - np.array(xs0)
    o["ngang"] = (float(Wd.max()), ts[int(np.argmax(Wd))])
    V = np.vstack(list(dinh(P0, an).values()))
    o["ngang_idle"] = float(V[:, 0].max() - V[:, 0].min())
    o["thap"] = (float(min(ys0)), ts[int(np.argmin(ys0))])
    # trượng: đáy cán (đỉnh thấp nhất của hình slot fazhang_01), tâm Mặt Trời (xương mieng) trong hệ cán, cán trong hệ cổ tay
    sf = S["fazhang_01"]
    f01, w_, mi = B["fazhang_01"], B["shouwan__r"], B["mieng"]

    def day_truong(P):
        return float(P.verts(P.att[sf])[:, 1].min())
    Ps0 = A.Pose(J).at(None, 0.0)
    sun0 = np.linalg.solve(mat_w(Ps0, f01), np.array([*Ps0.bone_pt(mi), 1.0]))[:2]
    rel0 = np.linalg.inv(mat_w(Ps0, w_)) @ mat_w(Ps0, f01)
    lech_sun, lech_cam, days = 0.0, 0.0, []
    for P in Ps:
        s_ = np.linalg.solve(mat_w(P, f01), np.array([*P.bone_pt(mi), 1.0]))[:2]
        lech_sun = max(lech_sun, float(np.hypot(*(s_ - sun0))))
        rel = np.linalg.inv(mat_w(P, w_)) @ mat_w(P, f01)
        lech_cam = max(lech_cam, float(np.abs(rel[:2, 2] - rel0[:2, 2]).max()), float(abs(math.degrees(
            math.atan2(rel[1, 0], rel[0, 0]) - math.atan2(rel0[1, 0], rel0[0, 0])))))
        days.append(day_truong(P))
    o["sun"] = lech_sun
    # cổ tay cầm trượng gập so với cẳng tay (góc thế giới cổ tay − cẳng tay, so khung 0 idle): trượng xoay theo bàn tay, không xoay trong tay
    xb = B["xiaobi_r_01"]

    def gap(P):
        return float(np.degrees(np.arctan2(P.w[w_, 2], P.w[w_, 0]) - np.arctan2(P.w[xb, 2], P.w[xb, 0])))
    g0 = gap(P0)
    gs = [(gap(P) - g0 + 180.0) % 360.0 - 180.0 for P in Ps]
    o["gap"] = (float(min(gs)), float(max(gs)))
    o["cam"] = lech_cam
    o["day_min"] = (float(min(days)), ts[int(np.argmin(days))])
    o["day_idle"] = day_truong(P0)
    o["cham"] = [(t, days[int(round(t * fps))]) for t, nm in o["ev"] if nm == "cham_dat"]
    # bàn chân: đáy hình hai slot bàn chân so với dáng đứng
    sb = [S[x] for x in ("chan_xa_ban", "chan_gan_ban")]
    ban0 = [float(P0.verts(P0.att[x])[:, 1].min()) for x in sb]
    o["ban"] = max(abs(float(P.verts(P.att[x])[:, 1].min()) - b0) for P in Ps for x, b0 in zip(sb, ban0))
    return o


def ve_clip(A, J, img, ten, dang, cao_px=300):
    an = an_slot(J)
    only = [i for i in range(len(J["slots"])) if i not in an]
    ci = A.clip(J, ten)
    D = J["anims"][ci]["dur"]
    fps = 30
    n = int(round(D * fps))
    ts = [i / fps for i in range(n + 1)]
    Ps = [A.Pose(J).at(ci, t) for t in ts]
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
    for te, nm in ev:                                    # kéo khung về đúng sự kiện chính, giữ khung đầu / cuối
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
    for ten in MOI:
        o = do(A, J, ten)
        print(f"  {ten}: {o['dur']:.2f} s, sự kiện {[(round(t, 3), n) for t, n in o['ev']]}")
        print(f"    nối vòng: khung đầu ↔ cuối lệch {o['dau_cuoi'][0]:.3f}" +
              (f"; khung đầu ↔ khung 0 idle lệch {o['dau_idle0'][0]:.3f} ({o['dau_idle0'][1]})" if ten == "win" else ""))
        print(f"    góc nhảy 60 khung/giây: khoá {o['goc_khoa'][0]:.1f}° ({o['goc_khoa'][1]} @ {o['goc_khoa'][2]:.3f}s), "
              f"thế giới {o['goc_tg'][0]:.1f}° ({o['goc_tg'][1]} @ {o['goc_tg'][2]:.3f}s)")
        print(f"    bước dời lớn nhất {o['buoc'][0]:.2f} ({o['buoc'][1]} @ {o['buoc'][2]:.3f}s)")
        print(f"    ngang lớn nhất {o['ngang'][0]:.0f} = {o['ngang'][0] / h:.2f} × chiều cao (@ {o['ngang'][1]:.2f}s; idle khung 0 "
              f"{o['ngang_idle']:.0f} = {o['ngang_idle'] / h:.2f}); thấp nhất y {o['thap'][0]:.1f} (@ {o['thap'][1]:.2f}s)")
        print(f"    trượng: tâm Mặt Trời lệch khỏi đỉnh cán ≤ {o['sun']:.2f}; cán lệch trong tay ≤ {o['cam']:.3f}; đáy cán thấp nhất "
              f"{o['day_min'][0]:.1f} (@ {o['day_min'][1]:.2f}s; dáng đứng {o['day_idle']:.1f}); lúc cham_dat {[(round(t, 2), round(y, 1)) for t, y in o['cham']]}")
        print(f"    đáy bàn chân lệch dáng đứng ≤ {o['ban']:.2f}; cổ tay cầm trượng gập so với idle {o['gap'][0]:.0f}° … {o['gap'][1]:.0f}°")
        if ve:
            gif, png, nf = ve_clip(A, J, img, ten, dang)
            print(f"    {gif} ({nf} khung) | {png}")


def main(a):
    if not a or a[0] not in ("dung", "ghep", "kiem") or len(a) < 2 or a[1] not in DANG:
        print(__doc__)
        return
    rest = [x for x in a[2:] if not x.startswith("--")]
    if a[0] == "dung":
        dung(a[1])
    elif a[0] == "ghep":
        ghep(a[1], rest[0] if rest else None)
    else:
        ten = DANG[a[1]]
        kiem(ten, rest[0] if rest else os.path.join(TT, "ra", ten + ".atomik"), "--chi-so" not in a)


if __name__ == "__main__":
    main(sys.argv[1:])

# -*- coding: utf-8 -*-
"""(hai_long, 2026-12-04) Kiểm hai clip thắng / thua ("win", "lose") của dòng Hải Long trên file .atomik (bản ghép sẽ vào game).
Tính tư thế bằng mo_xe/atomik_dang.py (chép AtomikPose.cs) và thêm hai thứ rig Hải Long cần mà atomik_dang không có:
  - clip `aura` (nước, vòng thân, đuôi) phủ lên clip chính như AtomikPose.Overlay (xoay, dời cộng; tỉ lệ, độ đậm nhân), đồng hồ riêng;
  - mặt nạ cắt (`masks`): slot trong khoảng [slot, end] chỉ vẽ phần nằm trong đa giác (mặt nước: cắt thân dưới y = 112).
Đo: nối vòng (khung đầu ↔ cuối; win còn so khung 0 idle CỦA FILE GAME), góc nhảy 60 khung/giây (khoá + thế giới), bước dời, khung bao
(ngang / chiều cao game), độ giãn đoạn cổ nổi (chiều dài cổ trên mặt nước so với idle 0), hàm (góc há, khoảng cách bản lề), đáy cổ
có lòi lên mặt nước không. Vẽ: GIF tốc độ thật (30 khung/giây, nền xám nhạt) + tờ 12 khung (giờ + sự kiện) như mẫu Tí Tách → thang_thua/xem.

    py -3 -I ArtGen/Spine/hai_long_tt_kiem.py <hai_long_1|hai_long_2|hai_long_3> [file.atomik] [--chi-so] [--ra <thư mục>]
        [--can <clip>:<t,t,..>] [--clip win,lose]        (mặc định file thang_thua/ra/<dạng>.atomik)
"""
import math
import re
import os
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "mo_xe"))
import atomik_dang as A  # noqa: E402

TT = os.path.join(HERE, "thang_thua")
BG = (214, 214, 214)
FONT = "C:/Windows/Fonts/arial.ttf"
WATER_Y = 112.0      # mép cắt mặt nước (hai_long.CLIPY)


class Pose(A.Pose):
    """tư thế clip chính + aura phủ lên (AtomikPose.Sample rồi Overlay)."""

    def at2(self, ci, t, ai=None, ta=0.0):
        self.sample(ci, t)
        if ai is not None and ai >= 0 and ai != ci:
            c = self.J["anims"][ai]
            for tl in c.get("tls") or []:
                i = tl["bone"]
                if tl["type"] == 0:
                    self.l[i, 2] += A.s1(tl["keys"], ta)
                else:
                    vx, vy = A.s2(tl["keys"], ta)
                    if tl["type"] == 1:
                        self.l[i, 0] += vx
                        self.l[i, 1] += vy
                    else:
                        self.l[i, 3] *= vx
                        self.l[i, 4] *= vy
            for k in c.get("sk") or []:
                for tt, a in zip(k["times"], k["atts"]):
                    if tt <= ta + 1e-5:
                        self.att[k["slot"]] = a
            for k in c.get("sa") or []:
                self.alpha[k["slot"]] *= min(1.0, max(0.0, A.s1(k["keys"], ta)))
        return self.world()


FX_RE = re.compile(r"^(cr|dr|rg)\d+$")


def an_slot(J):
    """slot của dạng sau trong rig gộp tiến hoá (n_*): bỏ khỏi đo và hình vẽ."""
    return {i for i, s in enumerate(J["slots"]) if s["name"].startswith("n_")}


def masked(J):
    """{slot: (bone, verts)} slot bị mặt nạ cắt."""
    out = {}
    for m in J.get("masks") or []:
        for s in range(max(0, m["slot"]), m["end"] + 1):
            out[s] = (m["bone"], m["verts"])
    return out


def render(J, img, P, box, scale, bg=None, ss=2, only=None):
    """như atomik_dang.render, thêm mặt nạ cắt (đa giác lồi bám xương, mọi slot trong khoảng)."""
    x0, y0, x1, y1 = box
    k = scale * ss
    Wc, Hc = int(round((x1 - x0) * k)), int(round((y1 - y0) * k))
    acc = np.zeros((Hc, Wc, 4), np.float32)
    tex = img.astype(np.float32) / 255.0
    tex[..., :3] *= tex[..., 3:4]
    MK = masked(J)
    cmask = {}
    for s, a, V, al in P.items():
        if only is not None and s not in only:
            continue
        clipm = None
        if s in MK:
            b, verts = MK[s]
            key = (b, tuple(verts))
            if key not in cmask:
                pv = np.array(verts, float).reshape(-1, 2)
                W = np.array([P.bone_pt(b, x, y) for x, y in pv])
                d = np.c_[(W[:, 0] - x0) * k, (y1 - W[:, 1]) * k]
                m = np.zeros((Hc, Wc), np.float32)
                cv2.fillConvexPoly(m, np.round(d * 16).astype(np.int32), 1.0, cv2.LINE_AA, 4)
                cmask[key] = m
            clipm = cmask[key]
        uv = A.uv_px(J, img, a)
        dst = np.c_[(V[:, 0] - x0) * k, (y1 - V[:, 1]) * k]
        tris = np.array(J["atts"][a]["tris"]).reshape(-1, 3)
        for t in tris:
            src_t, dst_t = uv[t].astype(np.float32), dst[t].astype(np.float32)
            r = cv2.boundingRect(dst_t)
            if r[2] <= 0 or r[3] <= 0:
                continue
            rx, ry, rw, rh = r
            rx0, ry0, rx1, ry1 = max(rx, 0), max(ry, 0), min(rx + rw, Wc), min(ry + rh, Hc)
            if rx1 <= rx0 or ry1 <= ry0:
                continue
            M = cv2.getAffineTransform(src_t, dst_t - np.float32([rx, ry]))
            patch = cv2.warpAffine(tex, M, (rw, rh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
            mask = np.zeros((rh, rw), np.float32)
            cv2.fillConvexPoly(mask, np.round((dst_t - np.float32([rx, ry])) * 16).astype(np.int32), 1.0, cv2.LINE_AA, 4)
            if clipm is not None:
                cm = np.zeros((rh, rw), np.float32)
                cm[ry0 - ry:ry1 - ry, rx0 - rx:rx1 - rx] = clipm[ry0:ry1, rx0:rx1]
                mask *= cm
            pm = patch * (mask[..., None] * al)
            sub = acc[ry0:ry1, rx0:rx1]
            pp = pm[ry0 - ry:ry1 - ry, rx0 - rx:rx1 - rx]
            sub[:] = pp + sub * (1 - pp[..., 3:4])
    if bg is not None:
        bgc = np.array(list(bg) + [255], np.float32) / 255.0
        acc = acc + bgc * (1 - acc[..., 3:4])
        acc[..., 3] = 1.0
    out = acc.copy()
    a = np.clip(out[..., 3:4], 1e-6, 1)
    out[..., :3] = np.where(out[..., 3:4] > 0, out[..., :3] / a, 0)
    im = Image.fromarray(np.clip(out * 255 + 0.5, 0, 255).astype(np.uint8), "RGBA")
    if ss > 1:
        im = im.resize((Wc // ss, Hc // ss), Image.LANCZOS)
    return im


def vis_bounds(J, P, an):
    """khung bao phần THẤY ĐƯỢC (đỉnh slot bị cắt chỉ tính phần trên mặt nước)."""
    MK = masked(J)
    xs0, ys0, xs1, ys1 = [], [], [], []
    for s, a, V, al in P.items():
        if al <= 0.05 or s in an:
            continue
        if s in MK:
            V = V[V[:, 1] >= WATER_Y - 1]
            if not len(V):
                continue
        xs0.append(V[:, 0].min()); xs1.append(V[:, 0].max()); ys0.append(V[:, 1].min()); ys1.append(V[:, 1].max())
    return min(xs0), min(ys0), max(xs1), max(ys1)


def heads_of(J):
    return sorted({b["name"][1] for b in J["bones"] if len(b["name"]) == 3 and b["name"][0] == "n" and b["name"][2] == "0"
                   and b["name"][1].isalpha()})


def neck_info(J, P, B, hid, NB=14):
    """độ dài phần cổ nổi trên mặt nước (theo chuỗi khớp n<hid>0..13 + gáy) và chỉ số khớp thấp nhất còn dưới mặt nước."""
    js = [P.w[B[f"n{hid}{i}"]][4:6] for i in range(NB)] + [P.w[B["h" + hid]][4:6]]
    L = 0.0
    for a, b in zip(js[:-1], js[1:]):
        if a[1] >= WATER_Y and b[1] >= WATER_Y:
            L += float(np.hypot(*(b - a)))
        elif b[1] > WATER_Y > a[1]:
            u = (WATER_Y - a[1]) / (b[1] - a[1])
            L += float(np.hypot(*(b - a))) * (1 - u)
    return L, float(js[0][1])


def jaw_info(J, P, B, hid):
    """góc hàm so với đầu (độ, âm = há theo quy ước hai_long) và lệch gốc xương hàm so với chỗ bản lề trên đầu (đơn vị rig)."""
    ih, ij = B["h" + hid], B["j" + hid]
    ah = math.degrees(math.atan2(P.w[ih][2], P.w[ih][0]))
    aj = math.degrees(math.atan2(P.w[ij][2], P.w[ij][0]))
    bj = J["bones"][ij]
    hinge = P.bone_pt(ih, bj["x"], bj["y"])
    return ((aj - ah + 180) % 360) - 180, float(np.hypot(*(hinge - P.w[ij][4:6])))


def do(J, ten, fps=60, aura_t0=0.0):
    ci = A.clip(J, ten)
    ai = next((i for i, a in enumerate(J["anims"]) if a["name"] == "aura"), -1)
    Da = J["anims"][ai]["dur"] if ai >= 0 else 1.0
    c = J["anims"][ci]
    D = c["dur"]
    n = int(round(D * fps))
    ts = [i / fps for i in range(n + 1)]
    # aura giữ nguyên giây 0 khi so hình (chỉ đo phần của clip chính); vẽ thì cho chạy
    Ps = [Pose(J).at2(ci, t, ai, aura_t0) for t in ts]
    an = an_slot(J)
    B = A.bi(J)
    out = {"dur": D, "ev": [(e["t"], e["name"], e.get("s", "")) for e in c.get("ev", [])]}
    lrot = np.array([P.l[:, 2] for P in Ps])
    wrot = np.array([np.degrees(np.arctan2(P.w[:, 2], P.w[:, 0])) for P in Ps])
    dl = np.abs(np.diff(lrot, axis=0))
    dw = np.abs((np.diff(wrot, axis=0) + 180.0) % 360.0 - 180.0)
    names = [b["name"] for b in J["bones"]]
    i, j = np.unravel_index(int(np.argmax(dl)), dl.shape)
    out["goc_khoa"] = (float(dl.max()), names[j], ts[i])
    i, j = np.unravel_index(int(np.argmax(dw)), dw.shape)
    out["goc_tg"] = (float(dw.max()), names[j], ts[i])
    # chỉ thân: bỏ xương hiệu ứng nước (giọt dr* xoay theo vận tốc, vương miện cr*, vòng rg*; ẩn khi được tái dùng)
    fxb = np.array([bool(FX_RE.match(nm)) for nm in names])
    dwt = dw.copy(); dwt[:, fxb] = 0.0
    i, j = np.unravel_index(int(np.argmax(dwt)), dwt.shape)
    out["goc_than"] = (float(dwt.max()), names[j], ts[i])

    def dinh(P):
        return {(s, a): V for s, a, V, al in P.items() if al > 0.05 and s not in an}

    def lech(Pa, Pb, chung=False):
        da, db = dinh(Pa), dinh(Pb)
        if set(da) != set(db) and not chung:
            return float("inf"), "hình khác: " + str([J["slots"][s]["name"] for s, _ in sorted(set(da) ^ set(db))][:4])
        best, where = 0.0, ""
        for kk in set(da) & set(db):
            d = float(np.hypot(*(da[kk] - db[kk]).T).max())
            if d > best:
                best, where = d, J["slots"][kk[0]]["name"]
        return best, where

    best = (0.0, "", 0.0)
    for kk in range(len(Ps) - 1):
        d, w = lech(Ps[kk], Ps[kk + 1], chung=True)
        if d > best[0]:
            best = (d, w, ts[kk])
    out["buoc"] = best
    out["dau_cuoi"] = lech(Ps[0], Ps[-1])
    P0 = Pose(J).at2(A.clip(J, "idle"), 0.0, ai, aura_t0)
    out["dau_idle0"] = lech(Ps[0], P0)
    out["cuoi_idle0"] = lech(Ps[-1], P0)
    # mép dưới của mảnh bị mặt nạ cắt (cổ, đuôi, khúc cuộn…): ở idle 0 nằm dưới mặt nước; nhô lên quá mặt nước là lộ mép mảnh
    MK = masked(J)
    def bot(P):
        return {s: float(V[:, 1].min()) for s, a, V, al in P.items() if s in MK and s not in an and al > 0.05 and not FX_RE.match(J["slots"][s]["name"])}
    b0 = {s: y for s, y in bot(P0).items() if y < WATER_Y - 1}
    hi = {}
    for P, t in zip(Ps, ts):
        for s_, y in bot(P).items():
            if s_ in b0 and (s_ not in hi or y > hi[s_][0]):
                hi[s_] = (y, t)
    # đầu xoay so với đốt cổ cuối (lệch so với idle 0): lệch lớn là chỗ nối đầu – cổ lộ mép cắt
    bn = [b["name"] for b in J["bones"]]
    def wang(P, i):
        return math.degrees(math.atan2(P.w[i][2], P.w[i][0]))
    out["dau_co"] = {}
    for h in heads_of(J):
        ih, ic = bn.index("h" + h), bn.index(f"n{h}13")
        r0 = wang(P0, ih) - wang(P0, ic)
        d = np.array([((wang(P, ih) - wang(P, ic) - r0) + 180) % 360 - 180 for P in Ps])
        j = int(np.argmax(np.abs(d)))
        out["dau_co"][h] = (float(d.min()), float(d.max()), ts[j])
    out["mep_duoi"] = sorted(((J["slots"][s_]["name"], b0[s_], y, t) for s_, (y, t) in hi.items()), key=lambda r: -r[2])[:4]
    bs = np.array([vis_bounds(J, P, an) for P in Ps])
    W = bs[:, 2] - bs[:, 0]
    out["ngang"] = (float(W.max()), ts[int(np.argmax(W))])
    fxs = an | {k for k, sl in enumerate(J["slots"]) if FX_RE.match(sl["name"])}
    bt = np.array([vis_bounds(J, P, fxs) for P in Ps])
    Wt = bt[:, 2] - bt[:, 0]
    out["ngang_than"] = (float(Wt.max()), ts[int(np.argmax(Wt))])
    out["cao"] = float((bs[:, 3] - bs[:, 1]).max())
    hs = heads_of(J)
    L0 = {h: neck_info(J, P0, B, h)[0] for h in hs}
    gian, day, ham = {}, {}, {}
    for h in hs:
        rs = [neck_info(J, P, B, h) for P in Ps]
        Ls = np.array([r[0] for r in rs]) / max(1e-6, L0[h])
        gian[h] = (float(Ls.max()), ts[int(np.argmax(Ls))], float(Ls.min()))
        day[h] = (float(max(r[1] for r in rs)), ts[int(np.argmax([r[1] for r in rs]))])
        js = [jaw_info(J, P, B, h) for P in Ps]
        a = np.array([x[0] for x in js])
        ham[h] = (float(a.min()), ts[int(np.argmin(a))], float(a.max()), float(max(x[1] for x in js)))
    out["gian"], out["day"], out["ham"] = gian, day, ham
    out["bs"] = bs
    return out


def frames(J, img, ten, cao_px=300, fps=30, box=None, aura_t0=0.0):
    ci = A.clip(J, ten)
    ai = next((i for i, a in enumerate(J["anims"]) if a["name"] == "aura"), -1)
    Da = J["anims"][ai]["dur"] if ai >= 0 else 1.0
    D = J["anims"][ci]["dur"]
    n = int(round(D * fps))
    ts = [i / fps for i in range(n + 1)]
    an = an_slot(J)
    only = [i for i in range(len(J["slots"])) if i not in an]
    Ps = [Pose(J).at2(ci, t, ai, (aura_t0 + t) % Da) for t in ts]
    h = J["game"]["height"]
    if box is None:
        bs = np.array([vis_bounds(J, P, an) for P in Ps])
        pad = 0.06 * h
        box = (bs[:, 0].min() - pad, min(bs[:, 1].min(), -80.0) - pad, bs[:, 2].max() + pad, bs[:, 3].max() + pad)
    sc = cao_px / h
    ims = [render(J, img, P, box, sc, bg=BG, ss=2, only=only).convert("RGB") for P in Ps]
    return ts, ims, box


def ve_clip(J, img, ten, dang, xem, cao_px=300):
    ts, ims, box = frames(J, img, ten, cao_px)
    ci = A.clip(J, ten)
    n = len(ts) - 1
    os.makedirs(xem, exist_ok=True)
    gif = os.path.join(xem, f"{dang}_{ten}.gif")
    ims[0].save(gif, save_all=True, append_images=ims[1:-1], duration=int(round(1000 / 30)), loop=0, optimize=False, disposal=1)
    ev = [(e["t"], e["name"]) for e in J["anims"][ci].get("ev", [])]
    sel = [int(round(x)) for x in np.linspace(0, n, 13)[:-1]]
    cot = 6
    hang = (len(sel) + cot - 1) // cot
    w0, h0 = ims[0].size
    k = min(1.0, 330.0 / w0)
    tw, th = int(w0 * k), int(h0 * k)
    lab = 44
    font = ImageFont.truetype(FONT, 15)
    sheet = Image.new("RGB", (tw * cot, (th + lab) * hang), BG)
    d = ImageDraw.Draw(sheet)
    gan = {}
    for te, nm in ev:
        q = int(np.argmin([abs(ts[i] - te) for i in sel]))
        gan.setdefault(q, []).append(f"{nm} {te:.2f}s")
    for q, idx in enumerate(sel):
        x, y = (q % cot) * tw, (q // cot) * (th + lab)
        sheet.paste(ims[idx].resize((tw, th), Image.LANCZOS), (x, y))
        d.text((x + 4, y + th + 4), f"{ten} {ts[idx]:.2f}s", fill=(20, 20, 20), font=font)
        if q in gan:
            d.text((x + 4, y + th + 22), ", ".join(gan[q]), fill=(160, 0, 0), font=font)
    for q in range(1, cot):
        d.line([(q * tw, 0), (q * tw, sheet.height)], fill=(150, 150, 150))
    png = os.path.join(xem, f"{dang}_{ten}.png")
    sheet.save(png)
    return gif, png, n


def can(J, img, ten, times, ra, phong=2.4, view=None):
    """ảnh cận các giây của một clip (cùng khung, phóng to); view = (x0, y0, x1, y1) đơn vị rig hoặc None (cả con)."""
    ci = A.clip(J, ten)
    ai = next((i for i, a in enumerate(J["anims"]) if a["name"] == "aura"), -1)
    an = an_slot(J)
    only = [i for i in range(len(J["slots"])) if i not in an]
    Ps = [Pose(J).at2(ci, t, ai, 0.0) for t in times]
    h = J["game"]["height"]
    if view is None:
        bs = np.array([vis_bounds(J, P, an) for P in Ps])
        view = (bs[:, 0].min() - 10, min(bs[:, 1].min(), -60), bs[:, 2].max() + 10, bs[:, 3].max() + 10)
    sc = phong * 300 / h
    ims = [render(J, img, P, view, sc, bg=BG, ss=2, only=only).convert("RGB") for P in Ps]
    font = ImageFont.truetype(FONT, 18)
    out = Image.new("RGB", (ims[0].width * len(ims), ims[0].height), BG)
    for i, (im, t) in enumerate(zip(ims, times)):
        ImageDraw.Draw(im).text((6, 6), f"{ten} {t:.2f}s", fill=(0, 0, 0), font=font)
        out.paste(im, (i * im.width, 0))
    out.save(ra)
    return ra


def main(a):
    dang = a[0]
    rest, i = [], 1
    xem, can_spec, clips = os.path.join(TT, "xem"), [], ["win", "lose"]
    while i < len(a):
        if a[i] == "--ra":
            xem = a[i + 1]; i += 2
        elif a[i] == "--can":
            can_spec.append(a[i + 1]); i += 2
        elif a[i] == "--clip":
            clips = a[i + 1].split(","); i += 2
        elif a[i].startswith("--"):
            i += 1
        else:
            rest.append(a[i]); i += 1
    path = rest[0] if rest else os.path.join(TT, "ra", dang + ".atomik")
    J, img, _ = A.load(path)
    h = J["game"]["height"]
    print(f"{path}: chiều cao game {h:.0f}")
    di = do(J, "idle")
    print(f"  idle: bước dời lớn nhất {di['buoc'][0]:.2f}; ngang {di['ngang'][0]:.0f} = {di['ngang'][0] / h:.2f} × chiều cao")
    for ten in clips:
        if not any(c["name"] == ten for c in J["anims"]):
            continue
        o = do(J, ten)
        print(f"  {ten}: {o['dur']:.2f} s, sự kiện {[(round(t, 3), n, s) for t, n, s in o['ev']]}")
        print(f"    nối vòng: đầu ↔ cuối {o['dau_cuoi'][0]:.3f} ({o['dau_cuoi'][1]}); đầu ↔ idle0 game {o['dau_idle0'][0]:.3f} ({o['dau_idle0'][1]}); "
              f"cuối ↔ idle0 {o['cuoi_idle0'][0]:.3f}")
        print(f"    góc nhảy 60 khung/giây: khoá {o['goc_khoa'][0]:.1f}° ({o['goc_khoa'][1]} @ {o['goc_khoa'][2]:.3f}s), "
              f"thế giới {o['goc_tg'][0]:.1f}° ({o['goc_tg'][1]} @ {o['goc_tg'][2]:.3f}s)")
        print(f"    bước dời lớn nhất {o['buoc'][0]:.2f} ({o['buoc'][1]} @ {o['buoc'][2]:.3f}s)")
        print(f"    góc nhảy chỉ thân (bỏ giọt / vòng nước): {o['goc_than'][0]:.1f}° ({o['goc_than'][1]} @ {o['goc_than'][2]:.3f}s)")
        print(f"    ngang lớn nhất {o['ngang'][0]:.0f} = {o['ngang'][0] / h:.2f} × chiều cao (@ {o['ngang'][1]:.2f}s); chỉ thân {o['ngang_than'][0]:.0f} = "
              f"{o['ngang_than'][0] / h:.2f} (@ {o['ngang_than'][1]:.2f}s); cao lớn nhất {o['cao']:.0f}")
        print("    mép dưới mảnh bị cắt (idle0 → cao nhất, mặt nước %.0f): " % WATER_Y +
              ", ".join(f"{n} {y0:.0f}→{y:.0f} @ {t:.2f}s" for n, y0, y, t in o["mep_duoi"]))
        print("    đầu xoay so với đốt cổ cuối (lệch idle 0): " + ", ".join(f"{h} {a:.0f}…{b:.0f}° (@ {t:.2f}s)" for h, (a, b, t) in sorted(o["dau_co"].items())))
        for hd in sorted(o["gian"]):
            g, dy, hm = o["gian"][hd], o["day"][hd], o["ham"][hd]
            print(f"    đầu {hd}: cổ nổi dài {g[2]:.2f}–{g[0]:.2f} × idle0 (max @ {g[1]:.2f}s); đáy cổ cao nhất y {dy[0]:.0f} (mặt nước {WATER_Y:.0f}); "
                  f"hàm {hm[0]:.1f}°…{hm[2]:.1f}° (há nhất @ {hm[1]:.2f}s), lệch bản lề {hm[3]:.2f}")
        if "--chi-so" not in a:
            gif, png, nf = ve_clip(J, img, ten, dang, xem)
            print(f"    {gif} ({nf} khung) | {png}")
    for sp in can_spec:
        ten, ts = sp.split(":")
        times = [float(x) for x in ts.split(",")]
        p = os.path.join(xem, f"can_{dang}_{ten}.png")
        print("  cận:", can(J, img, ten, times, p))


if __name__ == "__main__":
    main(sys.argv[1:])

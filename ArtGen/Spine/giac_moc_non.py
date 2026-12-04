# -*- coding: utf-8 -*-
"""Giác Mộc NON (suất 9 đảo Mộc, id moc_tinh, dạng 1; người dùng 2026-11-13 duyệt concept A "nụ sừng": inbox/giac_moc_non/tai_ve/L1_nu.png).
Dựng THẲNG trên .atomik dạng lớn (Resources/giac_moc_2/giac_moc_2.atomik: cùng xương, lưới, clip; máy C không có dữ liệu quét con gốc):
- tỉ lệ xương: inbox/giac_moc_non/mau/ti_le.json (như bố cục gửi GPT);
- đầu liền nụ sừng: cắt từ concept, ô cứng trên xương đầu bone65 (thay mảnh `dau`);
- bốn lá mào: cắt từ concept, ô cứng trên bốn xương MỚI `la_1..4` (con của bone65, gốc ở gốc lá), thay mảnh P_toufa5/2/4/3; khoá xoay đung
  đưa tự viết (rig gốc để mào trên chuỗi cổ: lúc cúi đầu gốc lá lệch tới ~200 px so với đầu, lộ mép cắt);
- mọi mảnh khác: tô màu lại theo nhóm (lá lục sẫm → lục non, thân sáng ấm hơn), giữ vân chì sáp;
- xương `mieng` (chỗ tụ cầu, game.muzzle) dời về đỉnh nụ sừng;
- clip `evolve`: gộp dạng lớn bản nhẹ (atlas × 0,5).
Ra inbox/giac_moc_non/rig/ (giac_moc_non.atomik, chan_dung.png, xem.html, khung soi). Xương, lưới, chuyển động gốc là của nhà phát hành
game tham khảo; hình là của mình. Dùng nội bộ.

    py -3 -I ArtGen/Spine/giac_moc_non.py
"""
import json
import math
import os
import shutil
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "mo_xe"))
import atomik_dang as A  # noqa: E402
from cat_concept import cat  # noqa: E402

ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
RES = os.path.join(ROOT, "Assets", "03 Art", "Heroes", "Resources")
BASE = os.path.join(HERE, "inbox", "giac_moc_non")
RA = os.path.join(BASE, "rig")
TEN = "giac_moc_non"
SRC = os.path.join(RES, "giac_moc_2", "giac_moc_2.atomik")
if not os.path.exists(SRC):                      # 2026-12: hình tướng dời sang Forms (gói tải sau)
    SRC = os.path.join(ROOT, "Assets", "03 Art", "Heroes", "Forms", "giac_moc_2", "giac_moc_2.atomik")
# GMN_SRC: dạng lớn dùng làm nguồn (vd. bản game + clip win / lose mới, giac_moc_tt.py); GMN_RA: thư mục ra
SRC = os.environ.get("GMN_SRC") or SRC
RA = os.environ.get("GMN_RA") or RA
CONCEPT = os.path.join(BASE, "tai_ve", "L1_nu.png")
KHUNG = (-560, -60, 900, 1330)                  # khung của bo_cuc.png (atomik_bocuc.py --khung)
SIZE_A, SIZE_B = 0.9, 1.05                       # cỡ dạng 1, 2 trong heroes.json
DPX = 0.85                                       # px atlas / đơn vị rig cho mảnh cắt từ concept

# đa giác khung đầu trên canvas concept (px); các vùng kín nằm >= 70 % trong khung thuộc về đầu
DAU_POLY = np.array([(670, 330), (750, 315), (830, 310), (920, 315), (970, 295), (980, 230), (1020, 200), (1075, 220), (1060, 380),
                     (1055, 480), (1062, 560), (1042, 600), (990, 606), (900, 598), (840, 587), (780, 553), (740, 525), (700, 500), (670, 410)])
NU_SUNG = (1058, 236)                            # đỉnh nụ sừng trên concept: xương mieng
# lá mào: (slot cũ, tâm lá trên concept để chọn thành phần lục, gốc lá trên concept, pha đung đưa)
LA = [("P_toufa5", (693, 269), (742, 335), 0.00),
      ("P_toufa2", (789, 239), (792, 322), 0.27),
      ("P_toufa4", (884, 262), (880, 318), 0.55),
      ("P_toufa3", (783, 310), (786, 336), 0.80)]
# đổi màu theo nhóm slot (màu atlas cũ → màu concept)
NHOM = {
    ("B_beimao", "P_beifa", "P_toufa", "B_tou"): [
        ("#2F793B", "#7CBA44"), ("#348545", "#86C246"), ("#32843B", "#86C246"), ("#2E6930", "#5E9A3A"), ("#449447", "#8CC64C"),
        ("#83B940", "#A6D460"), ("#89C444", "#A8D664"), ("#74A237", "#96C452"), ("#52862F", "#6AA640"), ("#B3D95F", "#C4E57A")],
    ("P_shenti", "TH_", "TQ_", "P_tuimao", "P_tuijiao", "P_bei_", "B_bozi_1", "P_bozi", "P_tou2"): [
        ("#A36C3D", "#B07240"), ("#AC7647", "#B67A47"), ("#AD7545", "#B67A47"), ("#966538", "#A66C3C"), ("#96653A", "#A66C3C"),
        ("#815434", "#6E4224"), ("#805635", "#6E4224"), ("#75A734", "#88BA38"), ("#5A7A2A", "#6A9A34")],
    ("B_bozi_A", "B_bozi_B", "B_bozi_C", "B_bozi_D", "B_bozi_E", "B_bozi_F"): [
        ("#357D3B", "#4B9544"), ("#81A736", "#88BA38"), ("#87BD44", "#8CC64C"), ("#5E9337", "#5E9A3A")],
}


def _em(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def _cong(moc, t):
    """nội suy êm (smoothstep) qua các mốc (t, giá trị)."""
    if t <= moc[0][0]:
        return moc[0][1]
    for (a, x), (b, y) in zip(moc, moc[1:]):
        if t <= b:
            return x + (y - x) * _em((t - a) / (b - a))
    return moc[-1][1]


def _rung(t, t0, bien, tan, hz):
    r = t - t0
    return bien * math.exp(-r * tan) * math.sin(2 * math.pi * hz * r) if r > 0 else 0.0


LA_CUP, LA_CUP_K, LA_CUP_MAX = 165.0, 0.75, 70.0  # lose: lá mào cụp về hướng thế giới LA_CUP (ra sau, hơi xuống), phần quay, tối đa


def la_thang_thua(J, dau, la_tt, fps=30):
    """clip win / lose (2026-12-04, thang_thua/DAC_TA.md, giac_moc_tt.py): bốn lá mào dạng 1 nằm trên đầu nên tự viết lại khoá xoay
    của chúng trong hai clip này (clip khác giữ đung đưa A.sway).
    - lose: đầu chỉ cúi vừa (~−27°, giac_moc_clip.py L_DAU; 2026-12-05 thay bản đầu cúi ~100° bị chê "dị tật"): lá mào CỤP RA SAU dọc
      gáy như tai cụp (quay LA_CUP_K về hướng thế giới LA_CUP, tối đa LA_CUP_MAX), không đổ tới trước che mặt; cụp thêm lúc thở ra,
      dựng lên chút lúc hít (nhịp thở như l_tho của giac_moc_clip.py), đung đưa còn một nửa;
    - win: rung bật tắt dần sau cú dậm (sự kiện cham_dat) và cú hất sừng (trước gam), trễ theo lắc đầu khoe sừng, hết rung trước
      khung cuối (khung đầu, cuối = khung 0 idle)."""
    if not any(an["name"] in ("win", "lose") for an in J["anims"]):
        return
    P = A.Pose(J)

    def goc_dau(ci, t):
        P.at(ci, t)
        a, _, c = P.w[dau][:3]
        return math.degrees(math.atan2(c, a))

    g0 = goc_dau(A.clip(J, "idle"), 0.0)
    for an in J["anims"]:
        if an["name"] not in ("win", "lose"):
            continue
        d = an["dur"]
        ts = np.linspace(0, d, int(round(d * fps)) + 1)
        if an["name"] == "lose":
            dl = goc_dau(A.clip(J, "lose"), 0.0) - g0
            tho = [(0.0, 0.0), (0.20, 0.0), (1.00, 1.0), (1.16, 1.0), (1.56, -1.0), (1.90, -1.05), (2.60, -0.25), (d, 0.0)]
        else:
            ev = {e["name"]: e["t"] for e in an.get("ev", [])}
            t_dam, t_gam = ev.get("cham_dat", 0.74), ev.get("gam", 1.20)
        for k, (bone, pha, huong) in enumerate(la_tt):
            n = max(1, round(d / (1.7 + 0.2 * pha)))
            sw = [4.5 * math.sin(2 * math.pi * (t / (d / n) + pha)) for t in ts]
            if an["name"] == "lose":
                ru = max(0.0, min(LA_CUP_MAX, LA_CUP_K * (((LA_CUP - (huong + dl)) + 180) % 360 - 180)))
                print(f"  lá {k}: hướng idle {huong:.0f}°, đầu lose lệch {dl:.0f}°, cụp ra sau {ru:.0f}° → {huong + dl + ru:.0f}°")
                v = [ru + 7.0 * max(0.0, -_cong(tho, (t - 0.06 - 0.04 * k) % d)) - 3.0 * max(0.0, _cong(tho, (t - 0.06 - 0.04 * k) % d))
                     + 0.5 * s for t, s in zip(ts, sw)]
            else:
                tr = 0.03 * k
                v = []
                for t, s in zip(ts, sw):
                    het = 1.0 - _em((t - (d - 0.40)) / 0.34)
                    lac = _cong([(1.62, 0), (1.74, 1), (2.06, 1), (2.26, 0)], t - tr) if 1.62 <= t - tr <= 2.26 else 0.0
                    f = (_rung(t, t_dam + tr, 13.0, 5.0, 6.5) + _rung(t, t_gam - 0.10 + tr, 16.0, 4.0, 5.0)
                         - 7.0 * lac * math.sin(2 * math.pi * 2.3 * (t - tr - 0.06 - 1.66)))
                    v.append(s + f * het)
            tl = next(x for x in an["tls"] if x["bone"] == bone and x["type"] == 0)
            tl["keys"] = A.rot_keys(list(zip(ts, v)))


CHAN = ("TQ_tuiR", "TQ_tuiL", "TH_tuiR", "TH_tuiL")   # bốn chân (tiền tố slot)


def than_thang_thua(J, fps=30):
    """clip win / lose: chân dạng 1 ngắn (bone6/15/31/52 × 0,8) nên góc chân nướng sẵn cho dạng lớn chỉ bù được một phần độ sụp
    thân; giữ nguyên thì lúc thân sụp (lose) cả bốn chân lún 15–27 đơn vị dưới đất. Nâng cả thân (dời bone2, cả con đi cùng nên
    lưới không méo) từng khung bằng trung bình độ lún của các chân đang chạm đất (chân đang nhấc, lệch > 4 so với khung 0 idle,
    nhẹ dần tới 0 ở 12); khung đầu, cuối win vẫn trùng khung 0 idle (lún 0)."""
    names = [b["name"] for b in J["bones"]]
    by = {an["name"]: an for an in J["anims"]}
    if "win" not in by or "lose" not in by:
        return
    b2 = names.index("bone2")
    par = J["bones"][b2]["parent"]
    sx0, sy0 = J["bones"][b2]["x"], J["bones"][b2]["y"]
    P = A.Pose(J)

    def chan(ci, t):
        P.at(ci, t)
        lo = [1e9] * len(CHAN)
        for s, a, V, al in P.items():
            if al <= 0.05:
                continue
            n = J["slots"][s]["name"]
            for g, pre in enumerate(CHAN):
                if n.startswith(pre):
                    lo[g] = min(lo[g], float(V[:, 1].min()))
        return np.array(lo)

    goc = chan(A.clip(J, "idle"), 0.0)
    for ten in ("win", "lose"):
        an, ci = by[ten], A.clip(J, ten)
        ts = np.linspace(0, an["dur"], int(round(an["dur"] * fps)) + 1)
        keys = []
        for t in ts:
            dev = chan(ci, t) - goc
            w = np.clip((12.0 - dev) / 8.0, 0.0, 1.0)
            c = float(np.clip(-(w * dev).sum() / w.sum(), -6.0, 40.0)) if w.sum() > 1e-3 else 0.0
            pa, pb, pc, pd = P.w[par][:4]            # (0, c) thế giới → hệ của xương cha (P còn ở khung t sau chan())
            det = pa * pd - pb * pc
            lx, ly = (-pb * c) / det, (pa * c) / det
            keys.append((t, P.l[b2][0] - sx0 + lx, P.l[b2][1] - sy0 + ly))
        tl = next((x for x in an["tls"] if x["type"] == 1 and x["bone"] == b2), None)
        if tl is None:
            tl = {"bone": b2, "type": 1}
            an["tls"].append(tl)
        tl["keys"] = A.xy_keys(keys)


def dung():
    J, img, ver = A.load(SRC)
    JB, imgB, _ = A.load(SRC)
    hB = JB["game"]["height"]
    A.scale_bones(J, json.load(open(os.path.join(BASE, "mau", "ti_le.json"), encoding="utf-8")))
    than_thang_thua(J)
    S = J["slots"]
    B = A.bi(J)
    # ---- màu
    for pre, pairs in NHOM.items():
        ais = [i for i, a in enumerate(J["atts"]) if S[a["slot"]]["name"].startswith(pre)]
        img = A.recolor(img, A.att_masks(J, img, ais), pairs)
    # ---- cắt từ concept
    rgb = np.asarray(Image.open(CONCEPT).convert("RGB"))
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
    green = (hsv[..., 0] > 30) & (hsv[..., 0] < 90) & (hsv[..., 1] > 50) & (rgb.min(2) < 238)
    dau, m_dau = cat(rgb, DAU_POLY, ti=0.7, loai=green)
    to_rig, to_px, z = A.canvas_map(KHUNG, rgb.shape[1], rgb.shape[0])
    P = A.Pose(J).at(A.clip(J, "idle"), 0.0)
    ims, quads = [], []                          # (att names, bone, góc theo xương)

    def o_cung(rgba, bone, att_names, bao=None):
        im = Image.fromarray(rgba, "RGBA")
        bb = bao or im.getbbox()
        crop = im.crop(bb)
        w = max(2, round((bb[2] - bb[0]) * z * DPX))
        h = max(2, round((bb[3] - bb[1]) * z * DPX))
        ims.append(crop.resize((w, h), Image.LANCZOS))
        corners = to_rig([(bb[0], bb[1]), (bb[2], bb[1]), (bb[2], bb[3]), (bb[0], bb[3])])
        quads.append((att_names, bone, A.bone_local(P, bone, corners)))

    o_cung(dau, B["bone65"], ["dau"])
    # lá: thành phần lục quanh tâm, + nét mực ôm; phần lấn xuống dưới đầu tô thêm màu lá (không hở khi lá đung đưa)
    n, lab = cv2.connectedComponents(green.astype(np.uint8), connectivity=8)
    ink = rgb.min(2) < 90
    la_tt = []                                   # (xương lá, pha, hướng gốc→tâm lá lúc khung 0 idle, độ)
    for slot, tam, goc, pha in LA:
        comp = lab == lab[tam[1], tam[0]]
        near = cv2.dilate(comp.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (17, 17))).astype(bool)
        m = comp | (near & ink & ~m_dau)
        m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)).astype(bool)
        ext = cv2.dilate(m.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25))).astype(bool) & m_dau & ~m
        col = np.median(rgb[comp], axis=0).astype(np.uint8)
        px = rgb.copy()
        px[ext] = col
        mm = m | ext
        a = cv2.GaussianBlur(mm.astype(np.float32), (0, 0), 1.0)
        rgba = np.dstack([px, (np.clip((a - 0.25) / 0.5, 0, 1) * 255).astype(np.uint8)])
        q = to_rig([goc])[0]
        lp = A.bone_local(P, B["bone65"], [q])[0]
        bnew = A.add_bone(J, f"la_{len(quads)}", B["bone65"], lp[0], lp[1])
        P = A.Pose(J).at(A.clip(J, "idle"), 0.0)
        o_cung(rgba, bnew, [slot])
        A.sway(J, bnew, amp=4.5, chu_ky=1.7 + 0.2 * pha, pha=pha)
        q2 = to_rig([tam])[0]
        la_tt.append((bnew, pha, math.degrees(math.atan2(q2[1] - q[1], q2[0] - q[0]))))
    la_thang_thua(J, B["bone65"], la_tt)
    img, boxes = A.add_regions(J, img, ims)
    H2, W2 = img.shape[:2]
    for (names, bone, loc), box in zip(quads, boxes):
        for ai, a in enumerate(J["atts"]):
            if a["name"] in names:
                A.set_quad(J, H2, W2, ai, box, bone, loc)
    # ---- xương mieng về đỉnh nụ sừng (chỗ tụ cầu của chiêu mana)
    P = A.Pose(J).at(A.clip(J, "idle"), 0.0)
    mi = B["mieng"]
    par = J["bones"][mi]["parent"]
    lp = A.bone_local(P, par, to_rig([NU_SUNG]))[0]
    J["bones"][mi]["x"], J["bones"][mi]["y"] = float(lp[0]), float(lp[1])
    # ---- khối game
    g = dict(J["game"])
    P = A.Pose(J).at(A.clip(J, "idle"), 0.0)
    g["height"] = round(float(A.bounds(P)[3]), 2)
    ci = A.clip(J, "cast")
    tc = g["hitTimes"][g["hitClips"].index("cast")] if "cast" in g["hitClips"] else 0.0
    P.at(ci, tc)
    g["muzzle"] = [round(float(v), 2) for v in P.bone_pt(mi)]
    J["game"] = g
    J["rigName"] = TEN
    # ---- tiến hóa
    k_B = SIZE_B / SIZE_A * g["height"] / hB
    img = A.gop_tien_hoa(J, img, JB, imgB, k_B, than_A=B["bone"])
    print(f"cao dạng 1 {g['height']:.0f} (dạng 2 {hB:.0f}); dạng 2 trong rig gộp × {k_B:.3f}; muzzle {g['muzzle']}")
    return J, img, ver


def main():
    J, img, ver = dung()
    os.makedirs(RA, exist_ok=True)
    p = os.path.join(RA, TEN + ".atomik")
    n, nj, npng = A.save(p, J, img, ver)
    print(f"{p}: {n // 1024} KB (JSON {nj // 1024} KB, PNG {npng // 1024} KB), {len(J['bones'])} xương, {len(J['slots'])} slot, "
          f"atlas {img.shape[1]}x{img.shape[0]}, clip {[a['name'] for a in J['anims']]}")
    # chân dung 512 (khung 0 idle, cả con, nền trong suốt)
    P = A.Pose(J).at(A.clip(J, "idle"), 0.0)
    b = A.bounds(P)
    side = max(b[2] - b[0], b[3] - b[1]) * 1.12
    cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
    im = A.render(J, img, P, (cx - side / 2, cy - side / 2, cx + side / 2, cy + side / 2), 1024 / side, ss=1).resize((512, 512), Image.LANCZOS)
    im.save(os.path.join(RA, "chan_dung.png"))
    # trang xem
    shutil.copyfile(os.path.join(HERE, "mo_xe", "atomik_xem.py"), os.path.join(RA, "_atomik_xem.py")) if False else None
    subprocess.run([sys.executable, "-I", os.path.join(HERE, "mo_xe", "atomik_xem.py"), ROOT, RA, p, "Giác Mộc Non (dạng 1, suất 9 đảo Mộc)"])


if __name__ == "__main__":
    main()

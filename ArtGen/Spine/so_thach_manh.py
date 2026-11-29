# -*- coding: utf-8 -*-
"""Sọ Thạch dạng 1 (so_thach_1, rig Sword x Staff monster_3353): ảnh từng VÙNG ATLAS của họ lấy NGƯỢC từ concept (bám con gốc theo khung part).

Concept vẽ đúng tư thế khung 0 idle_01 trên sơ đồ bố cục (so_thach_bo_cuc.py, 2.155 px / đơn vị) nên mỗi tam giác lưới của họ có chỗ của nó
trên concept: warp affine ngược từng tam giác concept → ảnh vùng (độ phân giải ~ concept). Giữ kênh alpha (hình bóng) của vùng gốc × phủ lưới.
- Điểm HỢP LỆ của một mảnh: mảnh đó là mảnh trên cùng ở điểm ấy (khung 0 idle), không phải nền xanh, cách mép nền / mép mảnh đè 2 px.
- Phần bị che (dưới mai, dưới chân gần, ngoài hốc mắt...) và viền alpha gốc lố ra ngoài hình concept: loang màu liền mạch (inpaint Telea
  trên ảnh thu nhỏ rồi phóng lại, thêm vân hạt lấy từ chính mảnh) — KHÔNG nét mực.
- CHÂN (người dùng 2026-11-29: "viền chân ghép với người đừng để lộ viền đen"): ở dải chân chồng lên thân, điểm tối hơn hẳn màu chân
  (vạch chia khối GPT có thể vẽ theo sơ đồ) được loang lại, và mép chân nằm TRÊN thân mờ dần FEATHER px, nên đầu chân hoà vào thân, không vạch.
- `bu` (miếng vá khe chân sau xa lúc chạy, khung 0 ẩn): tô màu thân, giữ hình gốc. `jiao_07` dùng chung vùng jiao_01 (bóng mờ của skill_02).

    py -3 -I ArtGen/Spine/so_thach_manh.py [concept.png]
        concept mặc định: tai_ve/L2_A.png nếu có (bản vân nhẹ), không thì L1_A.png; hoặc biến môi trường SO_CONCEPT
        → inbox/so_thach_1/manh/part/<vùng>.png + manh/ti_le.json + manh/_ghep.png (ráp lại cạnh concept, IoU) + manh/_manh.png (từng mảnh)
Ảnh con gốc của game tham khảo chỉ dùng trong máy (kênh alpha + lưới), không đăng, không gửi ra ngoài.
"""
import json
import math
import os
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "mo_xe"))
import tho5  # noqa: E402

tho5.CON["so_thach"] = ("monster_3353", 1, 1)
G = tho5.dat("so_thach")
BASE = G.BASE
OUT = os.path.join(BASE, "manh")
PART = os.path.join(OUT, "part")
W, H = 1536, 1024
NEN = np.array([58, 224, 58])
CHAN = ("qianjiao_l_01", "qianjiao_r_01", "houjiao_l_01", "houjiao_r_01")
FEATHER = 5.0          # px concept: mép chân nằm trên thân mờ dần
VIEN_AN = 2            # px: bỏ điểm sát mép nền / mép mảnh đè (điểm pha màu)


def concept_path(a=None):
    p = a or os.environ.get("SO_CONCEPT")
    if p:
        return p
    for n in ("L2_A.png", "L1_A.png"):
        q = os.path.join(BASE, "tai_ve", n)
        if os.path.exists(q):
            return q
    raise SystemExit("không thấy concept trong tai_ve/")


def bien_doi(atts):
    """như so_thach_bo_cuc.py: toạ độ rig (khung 0 idle) → điểm ảnh concept 1536 × 1024."""
    xs = np.concatenate([np.array(a["xy"][0::2]) for a in atts])
    ys = np.concatenate([np.array(a["xy"][1::2]) for a in atts])
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    s = min((W - 2 * 150) / (x1 - x0), (H - 2 * 110) / (y1 - y0))
    ox = (W - (x1 - x0) * s) / 2 - x0 * s
    oy = (H - (y1 - y0) * s) / 2 + y1 * s
    return s, (lambda V: np.stack([V[:, 0] * s + ox, -V[:, 1] * s + oy], 1))


def nen_xanh(rgb):
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
    h, s, v = hsv[..., 0].astype(int) * 2, hsv[..., 1], hsv[..., 2]
    return (h >= 80) & (h <= 160) & (s > 110) & (v > 90)


def dien_tich(P, T):
    e1, e2 = P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]
    return np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]).sum() / 2


def phu_luoi(uv, T, w, h, z=1.0):
    """mặt nạ phủ lưới (0..1) ở cỡ w × h, uv px vùng gốc × z; vẽ 4× rồi thu để mịn mép."""
    m = Image.new("L", (w * 4, h * 4), 0)
    d = ImageDraw.Draw(m)
    for t in T:
        d.polygon([tuple(uv[i] * z * 4) for i in t], fill=255)
    return np.asarray(m.resize((w, h), Image.BOX)).astype(np.float32) / 255


def warp_len(src_img, src, dst, out_shape, inv=False, nearest=False):
    """warp tam giác: src (toạ độ ảnh nguồn) ↔ dst (toạ độ ảnh đích, cỡ out_shape). Trả ảnh cả khung đích."""
    M = cv2.getAffineTransform(dst.astype(np.float32), src.astype(np.float32))
    return cv2.warpAffine(src_img, M, (out_shape[1], out_shape[0]), flags=(cv2.INTER_NEAREST if nearest else cv2.INTER_LINEAR) | cv2.WARP_INVERSE_MAP,
                          borderMode=cv2.BORDER_REPLICATE)


def van(rgb, hop, seed=7, co=None):
    """vân chì sáp tự sinh: nhiễu kéo thành nét chéo (như nét tô của concept), biên độ = độ nhám đo trên điểm hợp lệ (bỏ nét to)."""
    h, w = co or rgb.shape[:2]
    Y = rgb.astype(np.float32) @ np.array([0.299, 0.587, 0.114], np.float32)
    hp = Y - cv2.GaussianBlur(Y, (0, 0), 2.0)
    sd = float(np.clip(np.std(np.clip(hp[hop], -12, 12)) if hop.sum() > 50 else 3.0, 1.5, 8.0))
    rng = np.random.default_rng(seed)
    n = rng.normal(0, 1, (h, w)).astype(np.float32)
    k = np.zeros((11, 11), np.float32)
    cv2.line(k, (1, 9), (9, 1), 1.0, 1)
    n = cv2.filter2D(n, -1, k / k.sum())
    n = n / (n.std() + 1e-6) * sd
    return n


def loang(rgb, hop, alpha, nguon=None):
    """tô điểm alpha > 0 mà chưa hợp lệ bằng màu loang từ điểm NGUỒN (điểm hợp lệ đúng họ màu của mảnh; Telea trên ảnh thu nhỏ cho vùng
    lớn) + vân chì tự sinh. Điểm hợp lệ khác họ (sỏi, nét nứt) giữ nguyên nhưng không loang ra."""
    can = (alpha > 0.01) & ~hop
    hop0 = hop
    hop = hop if nguon is None else nguon
    if not can.any():
        return rgb
    out = rgb.copy()
    if hop.sum() < 30:
        raise ValueError("mảnh không có điểm hợp lệ: cần nguồn thay")
    h, w = rgb.shape[:2]
    k = max(1, int(round(max(h, w) / 260)))
    base = rgb.copy()
    base[~hop] = np.median(rgb[hop], 0).astype(np.uint8)
    if k > 1:
        small = cv2.resize(base, (max(2, w // k), max(2, h // k)), interpolation=cv2.INTER_AREA)
        hs = cv2.resize(hop.astype(np.uint8) * 255, (small.shape[1], small.shape[0]), interpolation=cv2.INTER_AREA) > 250
        fs = cv2.inpaint(small, (~hs).astype(np.uint8) * 255, 4, cv2.INPAINT_TELEA)
        fill = cv2.resize(fs, (w, h), interpolation=cv2.INTER_CUBIC)
        # sát điểm hợp lệ: Telea độ phân giải đầy đủ trên dải 10 px cho liền mép
        dt = cv2.distanceTransform((~hop).astype(np.uint8), cv2.DIST_L2, 3)
        near = cv2.inpaint(base, ((~hop) & (dt < 10)).astype(np.uint8) * 255, 3, cv2.INPAINT_TELEA)
        wgt = np.clip((dt - 4) / 6, 0, 1)[..., None]
        fill = (near.astype(np.float32) * (1 - wgt) + fill.astype(np.float32) * wgt)
    else:
        fill = cv2.inpaint(base, (~hop).astype(np.uint8) * 255, 4, cv2.INPAINT_TELEA).astype(np.float32)
    fill = np.clip(fill + van(rgb, hop)[..., None], 0, 255)
    out[can] = fill[can].astype(np.uint8)
    del hop0
    return out


def main(a):
    cp = concept_path(a[0] if a else None)
    C = np.asarray(Image.open(cp).convert("RGB"))
    if C.shape[:2] != (H, W):
        C = np.asarray(Image.fromarray(C).resize((W, H), Image.LANCZOS))
    bg = nen_xanh(C)
    atlas, imgs, _ = G.nap("att_idle0.json")
    D0 = json.load(open(os.path.join(G.scan(), "att_idle0.json"), encoding="utf-8"))
    DG = json.load(open(os.path.join(G.scan(), "att_goc.json"), encoding="utf-8"))
    by_g = {x["slot"]: x for x in DG["atts"]}
    atts = sorted([x for x in D0["atts"] if x.get("xy")], key=lambda x: x["order"])
    s, scr = bien_doi(atts)
    hien = [x for x in atts if x.get("cur") and x["slot"] not in ("shadow", "jiao_07", "bu")]
    # phủ của từng mảnh trên concept (alpha gốc × lưới, warp từng tam giác)
    phu = {}
    for x in hien:
        im = np.asarray(imgs[x["region"]].convert("RGBA"))
        uv, T = G.luoi(x)
        A = im[..., 3].astype(np.float32) / 255 * phu_luoi(uv, T, im.shape[1], im.shape[0])
        dst = scr(np.array(x["xy"], float).reshape(-1, 2))
        m = np.zeros((H, W), np.float32)
        for t in T:
            m = np.maximum(m, warp_len(A, uv[t], dst[t], (H, W)) * tri_mask(dst[t], (H, W)))
        phu[x["slot"]] = m
    thu_tu = [x["slot"] for x in hien]
    ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * VIEN_AN + 1, 2 * VIEN_AN + 1))
    bg_d = cv2.dilate(bg.astype(np.uint8), ker) > 0
    hop_c = {}
    for i, sl in enumerate(thu_tu):
        tren = np.zeros((H, W), bool)
        for sl2 in thu_tu[i + 1:]:
            if hien[thu_tu.index(sl2)]["region"] != hien[i]["region"]:
                tren |= phu[sl2] > 0.15
        tren = cv2.dilate(tren.astype(np.uint8), ker) > 0
        hop_c[sl] = (phu[sl] > 0.5) & ~tren & ~bg_d
    nhan = loc_chat(C, hop_c, phu, ker)
    # trong hốc mắt mọi điểm concept đều đúng màu cho mảnh nằm dưới lỗ (mắt; thân chỗ mắt không phủ): lấy thẳng, bỏ dải tránh mép mai
    hoc = hoc_mat(phu, 9)
    hop_c["yanjing_01"] |= (phu["yanjing_01"] > 0.5) & hoc & ~bg
    hop_c["st_01"] |= (phu["st_01"] > 0.5) & hoc & (phu["yanjing_01"] < 0.15) & ~bg
    # mày / thành hốc màu kem concept vẽ TRONG lỗ hốc mắt của mai (mắt dữ: mép mai hạ xuống) thành MẢNH MÀY RIÊNG bám MAI (tougu_01;
    # rig cho mắt bám mai luôn): mai nhấc / ngẩng thì mày vẫn chém xuống phía mũi như dáng đứng. Mắt và thân dưới lỗ không giữ màu kem đó.
    ung = (hoc_mat(phu, 1) & (nhan == TEN_HO.index("kem")) & ~bg).astype(np.uint8)
    ung = cv2.morphologyEx(ung, cv2.MORPH_OPEN, ellipse(3))
    mai_d = cv2.dilate((phu["tougu_01"] > 0.5).astype(np.uint8), ellipse(5)) > 0
    n, lc = cv2.connectedComponents(ung)
    may = np.zeros((H, W), bool)
    for k in range(1, n):
        c = lc == k
        if (c & mai_d).any():
            may |= c
    hop_c["yanjing_01"] &= ~may
    hop_c["st_01"] &= ~may
    print(f"  mày trong hốc mắt → mảnh mày riêng: {int(may.sum())} điểm")
    # kem còn sót trong hốc: thân không giữ (nét vòng sáng); mắt chỉ giữ chấm sáng nhỏ ở giữa (cụm kem chạm mép mắt hay to là mày / mai)
    kem = nhan == TEN_HO.index("kem")
    hop_c["st_01"] &= ~(hoc & kem)
    e = hop_c["yanjing_01"]
    n, lc, stc, _ = cv2.connectedComponentsWithStats((kem & e).astype(np.uint8))
    mep_e = cv2.dilate((~e).astype(np.uint8), ellipse(5)) > 0
    for k in range(1, n):
        c = lc == k
        if stc[k, 4] > 400 or (c & mep_e).any():
            e &= ~c
    than = phu["st_01"] > 0.5
    than = cv2.erode(than.astype(np.uint8), ker) > 0
    os.makedirs(PART, exist_ok=True)
    ti_le = {"concept": os.path.relpath(cp, HERE).replace("\\", "/"), "px_dv": round(s, 4), "vung": {}}
    tex = {}
    thieu = {}
    cho = {}
    for x in hien:
        r = x["region"]
        if r in tex:
            continue
        im = np.asarray(imgs[r].convert("RGBA"))
        h0, w0 = im.shape[:2]
        uv, T = G.luoi(x)
        g = by_g.get(x["slot"], x)
        a_tl = float(np.sqrt(dien_tich(uv, T) / max(1e-6, dien_tich(np.array(g["xy"], float).reshape(-1, 2), T))))
        z = max(1.0, s / a_tl)
        w, h = int(round(w0 * z)), int(round(h0 * z))
        alpha = cv2.resize(im[..., 3].astype(np.float32) / 255, (w, h), interpolation=cv2.INTER_CUBIC).clip(0, 1) * phu_luoi(uv, T, w, h, z)
        dst = scr(np.array(x["xy"], float).reshape(-1, 2))
        rgb = np.zeros((h, w, 3), np.uint8)
        hop = np.zeros((h, w), bool)
        tren_than = np.zeros((h, w), bool)
        ho_t = np.zeros((h, w), np.uint8)
        da = np.zeros((h, w), bool)
        for t in T:
            src = uv[t] * z
            tm = tri_mask(src, (h, w)) > 0.5
            tm &= ~da
            if not tm.any():
                continue
            da |= tm
            rgb[tm] = warp_len(C, dst[t], src, (h, w))[tm]
            hop[tm] = (warp_len(hop_c[x["slot"]].astype(np.uint8) * 255, dst[t], src, (h, w), nearest=True) > 127)[tm]
            tren_than[tm] = (warp_len(than.astype(np.uint8) * 255, dst[t], src, (h, w), nearest=True) > 127)[tm]
            ho_t[tm] = warp_len(nhan.astype(np.uint8), dst[t], src, (h, w), nearest=True)[tm]
        hop &= alpha > 0.05
        if r in CHAN:
            # vạch tối ở dải chân chồng lên thân: loang lại; mép chân trên thân mờ dần
            Y = rgb.astype(np.float32) @ np.array([0.299, 0.587, 0.114])
            if hop.sum() > 50:
                med = np.median(Y[hop])
                toi = tren_than & hop & (Y < med - 28)
                toi = cv2.dilate(toi.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))) > 0
                hop &= ~toi
            dt = cv2.distanceTransform((alpha > 0.5).astype(np.uint8), cv2.DIST_L2, 3)
            fz = FEATHER * z / (s / a_tl) if s / a_tl > 0 else FEATHER
            alpha = np.where(tren_than, alpha * np.clip(dt / max(1.0, fz), 0, 1), alpha)
        thieu[r] = round(1 - hop.sum() / max(1, (alpha > 0.5).sum()), 3)
        duoc = DUOC.get(x["slot"])
        nguon = hop & np.isin(ho_t, [TEN_HO.index(q) for q in duoc]) if duoc else hop
        if r in NGUON or hop.sum() < 30:
            cho[r] = (rgb, hop, alpha)
        else:
            rgb = loang(rgb, hop, alpha, nguon if nguon.sum() > 0.3 * hop.sum() else hop)
        tex[r] = (rgb, alpha)
        ti_le["vung"][r] = {"z": round(z, 4), "a_tl": round(a_tl, 4), "co": [w, h], "goc": [w0, h0], "che": thieu[r]}
    # mảnh bị che gần hết: nền lấy từ mảnh cùng loại (chân xa ← chân gần cùng phía, tối hơn chút), rồi chồng điểm hợp lệ của concept
    thu = {"toi": 0, "chan": 1, "tinh": 2}
    for r, (rgb, hop, alpha) in sorted(cho.items(), key=lambda kv: thu.get(NGUON.get(kv[0], ("", 1, "mau"))[2], 3)):
        h, w = alpha.shape
        ns, k, kieu = NGUON.get(r, ("st_01", 1.0, "mau"))
        rn, an = tex[ns]
        if kieu == "toi":
            # hàm: chỗ concept thấy được lẫn kem của mép mai → tô phẳng màu nửa TỐI của điểm hợp lệ (nâu vàng của hàm) + vân
            Y = rgb.astype(np.float32) @ np.array([0.299, 0.587, 0.114], np.float32)
            q = hop & (Y <= np.percentile(Y[hop], 45)) if hop.sum() > 30 else alpha > 0.5
            base = np.ones((h, w, 3), np.float32) * np.median(rgb[q], 0) * k + van(rgb, q, seed=3)[..., None]
            base = soc_nut(base, alpha, *tex["tougu_01"], seed=5)      # sọc sa thạch + vết nứt chì như mai
            tex[r] = (base.clip(0, 255).astype(np.uint8), alpha)
            continue
        if kieu == "tinh":
            don = [tex[d] for d in ("jiao_01", "jiao_02", "jiao_04") if d in tex and d != r and d not in cho]
            tex[r] = (tinh_the(rgb, hop, alpha, don).clip(0, 255).astype(np.uint8), alpha)
            continue
        if kieu == "chan":
            tex[r] = (chan_xa(rgb, hop, alpha, *tex[ns], k=k, seed=len(r)).clip(0, 255).astype(np.uint8), alpha)
            continue
        if kieu == "hop":
            base = theo_hop(rn, an, alpha) * k
        else:
            base = np.ones((h, w, 3), np.float32) * np.median(rn[an > 0.9], 0) * k
            base += van(rn, an > 0.9, seed=len(r), co=(h, w))[..., None]
        base = base.clip(0, 255)
        if hop.sum() >= 30:
            wv = cv2.GaussianBlur(hop.astype(np.float32), (0, 0), 1.5)[..., None]
            out = rgb.astype(np.float32) * wv + base * (1 - wv)
        else:
            out = base
        tex[r] = (out.clip(0, 255).astype(np.uint8), alpha)
    # bu: miếng vá chân sau xa, màu thân (dưới bụng), hình gốc
    xb = next(x for x in DG["atts"] if x["slot"] == "bu")
    im = np.asarray(imgs["bu"].convert("RGBA"))
    uv, T = G.luoi(xb)
    a_tl = float(np.sqrt(dien_tich(uv, T) / dien_tich(np.array(xb["xy"], float).reshape(-1, 2), T)))
    z = max(1.0, s / a_tl)
    w, h = int(round(im.shape[1] * z)), int(round(im.shape[0] * z))
    alpha = cv2.resize(im[..., 3].astype(np.float32) / 255, (w, h), interpolation=cv2.INTER_CUBIC).clip(0, 1) * phu_luoi(uv, T, w, h, z)
    rb, ab = tex["st_01"]
    hh = rb.shape[0]
    mau = np.median(rb[int(hh * 0.6):][ab[int(hh * 0.6):] > 0.9], 0)
    rgb = np.zeros((h, w, 3), np.uint8)
    rgb[:] = mau.astype(np.uint8)
    tex["bu"] = (rgb, alpha)
    ti_le["vung"]["bu"] = {"z": round(z, 4), "a_tl": round(a_tl, 4), "co": [w, h], "goc": list(im.shape[1::-1]), "che": 1.0}
    # mảnh mày riêng: vùng mày + phần nới lên dưới mai (22 px, mai đè lúc đứng yên; mai nhấc thì phủ khe giữa mày và mép lỗ mai)
    ext = cv2.dilate(may.astype(np.uint8), ellipse(2 * 22 + 1)) > 0
    ext &= (phu["tougu_01"] > 0.5) | may
    vm = may | ext
    ys, xs = np.nonzero(vm)
    x0, y0, x1, y1 = max(0, xs.min() - 4), max(0, ys.min() - 4), min(W, xs.max() + 5), min(H, ys.max() + 5)
    am = cv2.GaussianBlur(vm[y0:y1, x0:x1].astype(np.float32), (0, 0), 0.8)
    rm = loang(C[y0:y1, x0:x1].copy(), may[y0:y1, x0:x1], am)
    tex["may_mat"] = (rm, am)
    ti_le["may_mat"] = {"hop": [int(x0), int(y0), int(x1), int(y1)], "xuong": "tougu_01", "truoc": "tougu_01"}
    for r, (rgb, al) in tex.items():
        Image.fromarray(np.dstack([rgb, (al * 255).round().clip(0, 255).astype(np.uint8)]), "RGBA").save(os.path.join(PART, r + ".png"))
    json.dump(ti_le, open(os.path.join(OUT, "ti_le.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    ghep(atts, hien, tex, scr, C, bg, ti_le["may_mat"]["hop"])
    to_manh(tex)
    print("concept", cp)
    for r, v in ti_le["vung"].items():
        print(f"  {r:14s} {v['co'][0]:4d}×{v['co'][1]:<4d} z {v['z']:.2f} bị che / loang {v['che'] * 100:.0f}%")


# mảnh bị che gần hết: (mảnh nguồn, hệ số sáng)
NGUON = {"houjiao_l_01": ("houjiao_r_01", 0.9, "chan"), "qianjiao_l_01": ("qianjiao_r_01", 0.9, "chan"), "zui_02": ("zui_01", 1.04, "mau"),
         "zui_03": ("zui_01", 0.86, "mau"), "zui_01": ("zui_01", 1.0, "toi"),
         "jiao_03": ("jiao_01", 1.0, "tinh"), "jiao_04": ("jiao_01", 1.0, "tinh"), "jiao_05": ("jiao_01", 1.0, "tinh")}
HO = {"nau": ["st_01"] + list(CHAN), "kem": ["tougu_01", "gujiao_01", "zui_01"], "cam": [f"jiao_0{i}" for i in range(1, 7)]}
TEN_HO = list(HO)
DUOC = {sl: {ho} for ho, sls in HO.items() for sl in sls}
DUOC.update({c: {"nau", "cam"} for c in CHAN})          # móng tinh thể ở chân


def ellipse(d):
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (d, d))


def loc_chat(C, hop_c, phu, ker):
    """bỏ phần mảnh khác LẤN sang (concept lệch sơ đồ vài px): mỗi điểm → họ màu gần nhất (nâu thân, kem mai, cam tinh thể; màu chuẩn đo
    ở lõi từng họ); trong một mảnh, cụm màu họ lạ DÀY (còn lõi sau khi mở 7 px) và CHẠM mép vùng hợp lệ = lấn → bỏ. Cụm lọt giữa (sỏi trên
    thân) và nét mảnh (vết nứt, cạnh tinh thể) giữ nguyên."""
    lab = cv2.cvtColor(C, cv2.COLOR_RGB2LAB).astype(np.float32)
    ref = {}
    for ho, sls in HO.items():
        m = np.zeros(C.shape[:2], bool)
        for sl in sls:
            if sl in hop_c:
                m |= hop_c[sl]
        m2 = cv2.erode(m.astype(np.uint8), ellipse(15)) > 0
        ref[ho] = np.median(lab[m2 if m2.sum() > 200 else m], 0)
    nhan = np.argmin(np.stack([np.linalg.norm(lab - ref[n], axis=2) for n in TEN_HO], 0), 0)
    # hốc mắt (lỗ trong mai): thành hốc concept vẽ màu kem / nâu tuỳ ý, thấy qua lỗ ở mọi khung → không lọc
    hoc = hoc_mat(phu)
    for sl, hop in hop_c.items():
        duoc = DUOC.get(sl)
        if not duoc or hop.sum() < 50:
            continue
        la = (~np.isin(nhan, [TEN_HO.index(h) for h in duoc]) & hop).astype(np.uint8)
        mep = cv2.dilate((~hop).astype(np.uint8), ellipse(9)) > 0
        loi = cv2.morphologyEx(la, cv2.MORPH_OPEN, ellipse(7)) > 0
        n, lab_c = cv2.connectedComponents(la)
        bo = np.zeros_like(hop)
        for k in range(1, n):
            c = lab_c == k
            cm = c & mep
            # lấn = chạm mép và (có lõi dày, hoặc nửa cụm nằm sát mép: dải mỏng chạy dọc mép). Nét nứt cắt ngang mép thì giữ
            if (c & hoc).sum() > 0.3 * c.sum():
                continue
            if cm.any() and ((c & loi).any() or cm.sum() >= 0.5 * c.sum()):
                bo |= c
        hop_c[sl] = hop & ~(cv2.dilate(bo.astype(np.uint8), ker) > 0)
        if bo.sum():
            print(f"  lấn: {sl} bỏ {int(bo.sum())} điểm màu họ khác")
    return nhan


def hoc_mat(phu, d=7):
    mai = (phu["tougu_01"] > 0.5).astype(np.uint8)
    cs, _ = cv2.findContours(mai, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    kin = np.zeros_like(mai)
    cv2.drawContours(kin, cs, -1, 1, -1)
    return cv2.dilate(((kin > 0) & (mai == 0)).astype(np.uint8), ellipse(d)) > 0


def theo_hop(rn, an, alpha):
    """ảnh mảnh nguồn co giãn theo hộp bao (alpha) của mảnh đích."""
    def hop_bao(a):
        ys, xs = np.nonzero(a > 0.5)
        return xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
    x0, y0, x1, y1 = hop_bao(an)
    X0, Y0, X1, Y1 = hop_bao(alpha)
    rn = rn.copy()
    rn[an < 0.5] = np.median(rn[an > 0.9], 0)
    src = rn[y0:y1, x0:x1].astype(np.float32)
    out = np.zeros(alpha.shape + (3,), np.float32)
    out[:] = np.median(rn[an > 0.9], 0)
    out[Y0:Y1, X0:X1] = cv2.resize(src, (X1 - X0, Y1 - Y0), interpolation=cv2.INTER_LINEAR)
    return out


def hop_bao(a):
    ys, xs = np.nonzero(a > 0.5)
    return xs.min(), ys.min(), xs.max() + 1, ys.max() + 1


def map_hop(src, sa, da):
    """ảnh src (kênh alpha sa) co giãn hộp bao vào hộp bao của da; ngoài hộp lặp mép."""
    x0, y0, x1, y1 = hop_bao(sa)
    X0, Y0, X1, Y1 = hop_bao(da)
    kx, ky = (x1 - x0) / (X1 - X0), (y1 - y0) / (Y1 - Y0)
    M = np.float32([[kx, 0, x0 - X0 * kx], [0, ky, y0 - Y0 * ky]])
    return cv2.warpAffine(src.astype(np.float32), M, (da.shape[1], da.shape[0]), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP,
                          borderMode=cv2.BORDER_REPLICATE)


def tinh_the(rgb, hop, alpha, donors):
    """phần tinh thể bị mai che: lấy MẶT CẮT, cạnh, vân của tinh thể thấy rõ (jiao_01, jiao_02, jiao_04) co vào hộp mảnh này, lật
    ngang / dọc chọn cách khớp màu nhất với phần thấy được; chồng phần concept thấy được lên trên, mép hoà ~1 px."""
    best = None
    for rn, an in donors:
        rf = loang(rn, an > 0.5, np.ones(an.shape, np.float32)).astype(np.float32)
        for fx in (False, True):
            for fy in (False, True):
                d, da = rf, an
                if fx:
                    d, da = d[:, ::-1], da[:, ::-1]
                if fy:
                    d, da = d[::-1], da[::-1]
                m = map_hop(np.ascontiguousarray(d), np.ascontiguousarray(da), alpha)
                sc = float(np.abs(m[hop] - rgb[hop].astype(np.float32)).mean()) if hop.sum() > 30 else 0.0
                if best is None or sc < best[0]:
                    best = (sc, m)
    wv = cv2.GaussianBlur(hop.astype(np.float32), (0, 0), 1.2)[..., None]
    return rgb.astype(np.float32) * wv + best[1] * (1 - wv)


def soc_nut(base, alpha, mr, ma, seed=5):
    """vẽ hai sọc sa thạch lượn sóng + một vết nứt chì mảnh có nhánh lên mảnh (màu đo trên mai: sọc = dải tối vừa, nứt = tối nhất)."""
    Y = mr.astype(np.float32) @ np.array([0.299, 0.587, 0.114], np.float32)
    m = ma > 0.9
    p = np.percentile(Y[m], [1.5, 6, 16])
    mau_soc = np.median(mr[m & (Y >= p[1]) & (Y <= p[2])], 0).astype(np.float32)
    mau_nut = np.median(mr[m & (Y <= p[0])], 0).astype(np.float32)
    x0, y0, x1, y1 = hop_bao(alpha)
    ww, hh = x1 - x0, y1 - y0
    rng = np.random.default_rng(seed)
    out = base.astype(np.float32)

    def to(out, pts, day, mau, k):
        mk = np.zeros(alpha.shape, np.uint8)
        cv2.polylines(mk, [np.round(np.array(pts) * 4).astype(np.int32)], False, 255, max(1, int(round(day))), cv2.LINE_AA, shift=2)
        a = (mk.astype(np.float32) / 255 * k * (alpha > 0.3))[..., None]
        return out * (1 - a) + mau * a

    day = max(4.0, 0.05 * hh)
    for yc, ph in ((0.36, 0.4), (0.7, 2.1)):
        pts = [(x, y0 + yc * hh + 0.05 * hh * math.sin(2 * math.pi * (x - x0) / (0.85 * ww) + ph)) for x in np.arange(x0 - 8, x1 + 9, 4)]
        out = to(out, pts, day, mau_soc, 0.85)
    pts = [np.array([x0 + 0.58 * ww, y0 + 0.12 * hh])]
    for _ in range(5):
        g = math.radians(rng.uniform(55, 125))
        pts.append(pts[-1] + 0.11 * hh * np.array([math.cos(g), math.sin(g)]))
    out = to(out, pts, max(1.5, 0.014 * hh), mau_nut, 1.0)
    nh = [pts[2]]
    for _ in range(2):
        g = math.radians(rng.uniform(10, 40))
        nh.append(nh[-1] + 0.08 * hh * np.array([math.cos(g), math.sin(g)]))
    return to(out, nh, max(1.2, 0.011 * hh), mau_nut, 1.0)


def chan_xa(rgb, hop, alpha, nr, na, k=0.9, seed=3):
    """chân xa: nền = chân gần cùng phía đã gỡ móng và sỏi, co theo hộp, tối k; móng đặt lại lệch nửa nhịp (cỡ hơi khác), sỏi đặt chỗ
    khác; chồng phần concept thấy được lên trên (móng thấy được của chính chân này giữ nguyên, móng tự đặt tránh chỗ đó)."""
    rng = np.random.default_rng(seed)
    hsv = cv2.cvtColor(nr, cv2.COLOR_RGB2HSV)
    Hh, Ss, Vv = hsv[..., 0].astype(int) * 2, hsv[..., 1] / 255, hsv[..., 2] / 255
    mong = (na > 0.5) & (Hh >= 28) & (Hh <= 60) & (Ss > 0.5) & (Vv > 0.72)      # móng hổ phách sáng (thân chân nâu V ~0,57)
    Y = nr.astype(np.float32) @ np.array([0.299, 0.587, 0.114], np.float32)
    medY = np.median(Y[(na > 0.9) & ~mong])
    soi = (na > 0.5) & ~mong & (Y > medY + 28)
    bo = cv2.dilate((mong | soi).astype(np.uint8), ellipse(5))
    sach = cv2.inpaint(nr, bo * 255, 5, cv2.INPAINT_TELEA)
    base = map_hop(sach, na, alpha) * k
    x0, y0, x1, y1 = hop_bao(na)
    X0, Y0, X1, Y1 = hop_bao(alpha)
    sx, sy = (X1 - X0) / (x1 - x0), (Y1 - Y0) / (y1 - y0)
    n, lab, st, ce = cv2.connectedComponentsWithStats(mong.astype(np.uint8))
    cm = sorted([i for i in range(1, n) if st[i, 4] > 25], key=lambda i: ce[i, 0])
    dat_mong = 0
    if cm:
        i = cm[len(cm) // 2]
        bx, by, bw, bh = st[i, :4]
        spr = nr[by:by + bh, bx:bx + bw].astype(np.float32)
        sm = (lab[by:by + bh, bx:bx + bw] == i).astype(np.float32)
        nx = [(ce[j, 0] - x0) / (x1 - x0) for j in cm]
        buoc = float(np.mean(np.diff(nx))) if len(nx) > 1 else 0.2
        moi = [v - 0.45 * buoc for v in nx]
        moi = [v if v > 0.08 else nx[-1] + 0.55 * buoc for v in moi]
        moi = [v for v in moi if 0.08 < v < 0.94]
        # móng concept thấy được của chính chân này (chân trước xa): không đặt móng chồng lên / sát chúng
        hsv2 = cv2.cvtColor(np.ascontiguousarray(rgb), cv2.COLOR_RGB2HSV)
        m2 = hop & (hsv2[..., 0].astype(int) * 2 >= 28) & (hsv2[..., 0].astype(int) * 2 <= 60) & (hsv2[..., 1] > 127) & (hsv2[..., 2] > 184)
        cot_thay = np.nonzero(m2.any(0))[0]
        da_dat = []
        for v in moi:
            kk = rng.uniform(0.85, 1.05)
            cw, ch = max(3, int(round(bw * sx * kk))), max(3, int(round(bh * sy * kk)))
            sp = cv2.resize(spr, (cw, ch), interpolation=cv2.INTER_AREA) * 0.92
            mk = cv2.resize(sm, (cw, ch), interpolation=cv2.INTER_AREA)
            X = int(round(X0 + v * (X1 - X0)))
            col = np.nonzero(alpha[:, min(alpha.shape[1] - 1, max(0, X))] > 0.5)[0]
            if not len(col):
                continue
            yb = col.max()
            xa, ya = X - cw // 2, yb - ch + 1
            if xa < 0 or ya < 0 or xa + cw > alpha.shape[1] or yb + 1 > alpha.shape[0]:
                continue
            if hop[ya:yb + 1, xa:xa + cw].any():
                continue
            if len(cot_thay) and np.min(np.abs(cot_thay - X)) < 0.9 * cw:
                continue
            if any(abs(X - q) < 0.9 * cw for q in da_dat):
                continue
            da_dat.append(X)
            a = mk[..., None]
            base[ya:yb + 1, xa:xa + cw] = base[ya:yb + 1, xa:xa + cw] * (1 - a) + sp * a
            dat_mong += 1
    dat_soi = 0
    if soi.any():
        mau = np.median(nr[soi], 0).astype(np.float32) * 0.94
        n2, l2, s2, _ = cv2.connectedComponentsWithStats(soi.astype(np.uint8))
        co = float(np.median([max(s2[i, 2], s2[i, 3]) for i in range(1, n2) if s2[i, 4] > 40] or [14])) * 0.5 * (sx + sy) / 2
        for (u, v) in [(0.2 + rng.uniform(-0.05, 0.05), 0.24 + rng.uniform(-0.05, 0.05)), (0.62 + rng.uniform(-0.05, 0.05), 0.4)]:
            cx, cy = X0 + u * (X1 - X0), Y0 + v * (Y1 - Y0)
            g = math.radians(45 + rng.uniform(-15, 15))
            P = np.array([[cx + co * math.cos(g + q * math.pi / 2), cy + co * math.sin(g + q * math.pi / 2)] for q in range(4)])
            mk = np.zeros(alpha.shape, np.uint8)
            cv2.fillConvexPoly(mk, np.round(P * 4).astype(np.int32), 255, cv2.LINE_AA, shift=2)
            a = (mk.astype(np.float32) / 255 * (alpha > 0.9) * ~hop)[..., None]
            base = base * (1 - a) + mau * a
            dat_soi += 1
    print(f"  chân xa: đặt lại {dat_mong} móng, {dat_soi} sỏi")
    wv = cv2.GaussianBlur(hop.astype(np.float32), (0, 0), 1.5)[..., None]
    return rgb.astype(np.float32) * wv + base * (1 - wv)


def tri_mask(P, shape):
    m = np.zeros(shape, np.uint8)
    cv2.fillConvexPoly(m, np.round(P * 4).astype(np.int32), 255, lineType=cv2.LINE_8, shift=2)
    return (m > 0).astype(np.float32)


def ghep(atts, hien, tex, scr, C, bg, hop_may=None):
    """ráp ngược các mảnh vào khung 0 idle (đúng lưới của họ) cạnh concept; IoU hình bóng."""
    can = np.zeros((H, W, 3), np.float32)
    can[:] = (150, 150, 150)
    cov = np.zeros((H, W), np.float32)
    for x in hien:
        if x["slot"] == "tougu_01" and hop_may and "may_mat" in tex:
            rm, am = tex["may_mat"]
            x0, y0, x1, y1 = hop_may
            a = am[..., None]
            can[y0:y1, x0:x1] = can[y0:y1, x0:x1] * (1 - a) + rm.astype(np.float32) * a
        rgb, al = tex[x["region"]]
        z = rgb.shape[1] / imgs_w(x)
        uv, T = G.luoi(x)
        src_all = uv * z
        dst = scr(np.array(x["xy"], float).reshape(-1, 2))
        R = np.dstack([rgb.astype(np.float32), al[..., None] * 255])
        for t in T:
            tm = tri_mask(dst[t], (H, W))
            if not tm.any():
                continue
            p = warp_len(R, src_all[t], dst[t], (H, W))
            a = p[..., 3] / 255 * tm
            can = can * (1 - a[..., None]) + p[..., :3] * a[..., None]
            cov = np.maximum(cov, a)
    iou = ((cov > 0.5) & ~bg).sum() / max(1, ((cov > 0.5) | ~bg).sum())
    out = np.concatenate([C.astype(np.float32), can], 1).clip(0, 255).astype(np.uint8)
    Image.fromarray(out).resize((W, H // 2), Image.LANCZOS).save(os.path.join(OUT, "_ghep.png"))
    Image.fromarray(can.clip(0, 255).astype(np.uint8)).save(os.path.join(OUT, "_ghep_to.png"))
    print(f"IoU hình bóng ráp lại / concept: {iou:.3f}")


_W = {}


def imgs_w(x):
    if not _W:
        atlas, imgs, _ = G.nap("att_idle0.json")
        _W.update({k: v.width for k, v in imgs.items()})
    return _W[x["region"]]


def to_manh(tex):
    """tờ từng mảnh trên nền xám (soi phần loang)."""
    ims = []
    for r, (rgb, al) in tex.items():
        im = Image.fromarray(np.dstack([rgb, (al * 255).astype(np.uint8)]), "RGBA")
        sc = min(1.0, 360 / max(im.size))
        im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.LANCZOS)
        nen = Image.new("RGB", (im.width + 10, im.height + 26), (120, 125, 140))
        nen.paste(im, (5, 21), im)
        ImageDraw.Draw(nen).text((5, 4), r, fill=(255, 255, 255))
        ims.append(nen)
    Wt = 1800
    x = y = hh = 0
    pos = []
    for im in ims:
        if x + im.width > Wt:
            x, y, hh = 0, y + hh + 6, 0
        pos.append((x, y))
        x += im.width + 6
        hh = max(hh, im.height)
    out = Image.new("RGB", (Wt, y + hh), (90, 95, 105))
    for im, p in zip(ims, pos):
        out.paste(im, p)
    out.save(os.path.join(OUT, "_manh.png"))


if __name__ == "__main__":
    main(sys.argv[1:])

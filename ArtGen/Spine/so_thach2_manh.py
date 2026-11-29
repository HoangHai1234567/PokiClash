# -*- coding: utf-8 -*-
"""Sọ Thạch DẠNG 2 (so_thach_2, rig Sword x Staff monster_3666, concept người dùng chọn L2_B 2026-11-29): ảnh từng VÙNG ATLAS của họ lấy
NGƯỢC từ concept (bám con gốc theo khung part), như so_thach_manh.py của dạng 1 (chép sang, đổi con / họ màu / mảnh ẩn).

Concept vẽ đúng tư thế khung 0 idle_01 trên sơ đồ so_thach2_bo_cuc.py (cùng phép đổi toạ độ) nên mỗi tam giác lưới có chỗ của nó trên
concept: warp affine ngược từng tam giác concept → ảnh vùng. Giữ kênh alpha (hình bóng) của vùng gốc × phủ lưới.
- HỌ MÀU theo vai của khối trên sơ đồ (phan_loai của so_thach2_bo_cuc: theo màu gốc từng mảnh): chân / thân → nâu, đầu / bụng → kem,
  gai / móng → cam hổ phách. Lọc phần mảnh khác lấn sang chỉ chạy ở thân + chân (đầu KHÔNG lọc: con mắt nâu nằm trong mai sọ kem).
- Phần bị che: loang màu liền mạch (Telea + vân hạt) — KHÔNG nét mực. Mảnh bị che gần hết: nền lấy từ mảnh cùng loại (chân xa ← chân gần).
- CHÂN GẦN (vẽ trên thân): ở dải chân chồng lên thân, vạch tối được loang lại, mép chân nằm TRÊN thân mờ dần FEATHER px (không vạch đen).
- `P_yanpi` (mí mắt chớp, khung 0 ẩn): màu mai sọ quanh mắt, hình gốc; vị trí do rig dời tới mắt concept (so_thach2_rig.py, MAT_PX).
- Vùng dùng chung hai slot (P_shenti2_A07/A08, P_shouR2_A02/P_shouL2_A01): lấy ảnh theo slot lộ nhiều nhất.

    py -3 -I ArtGen/Spine/so_thach2_manh.py [concept.png]
        concept mặc định: inbox/so_thach_2/tai_ve/L2_B.png (hoặc biến môi trường SO_CONCEPT)
        → inbox/so_thach_2/manh/part/<vùng>.png + manh/ti_le.json + manh/_ghep.png (ráp lại cạnh concept, IoU) + manh/_manh.png (từng mảnh)
Ảnh con gốc của game tham khảo chỉ dùng trong máy (kênh alpha + lưới), không đăng, không gửi ra ngoài.
"""
import json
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

import hoa_ho as G  # noqa: E402
import so_thach2_bo_cuc as BC  # noqa: E402

G.CODE, G.MON = "so_thach_2", "monster_3666"
G.BASE = os.path.join(HERE, "inbox", "so_thach_2")
G.MAU, G.TAI = os.path.join(G.BASE, "mau"), os.path.join(G.BASE, "tai_ve")
G.NHOM = []
G._C.clear()
G.luoi = tho5.luoi_sua
BASE = G.BASE
OUT = os.path.join(BASE, "manh")
PART = os.path.join(OUT, "part")
W, H = 1536, 1024
NEN = np.array([58, 224, 58])
CHAN = tuple(f"P_{a}{b}{c}" for a in ("tui", "shou") for b in "LR" for c in "123")
THAN = ("P_shenti1", "P_shenti2", "P_shenti3")
FEATHER = 5.0          # px concept: mép chân nằm trên thân mờ dần
VAN_K = 0.6           # vân chì tự sinh nhẹ hơn độ nhám đo được (người dùng chê vân vẽ tay nặng)
VIEN_AN = 2            # px: bỏ điểm sát mép nền / mép mảnh đè (điểm pha màu)


def concept_path(a=None):
    p = a or os.environ.get("SO_CONCEPT")
    if p:
        return p
    for n in ("L2_B.png",):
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
    n = n / (n.std() + 1e-6) * sd * VAN_K
    return n


def loang(rgb, hop, alpha, nguon=None, phang=False):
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
    if phang:
        # tinh thể, mai kem: phần che / phần lấn tô PHẲNG một màu (trung vị điểm nguồn) + vân chì — Telea kéo dải mờ giữa các mặt tinh
        # thể, lộ ra thành vệt nhoè ở chỗ hình bóng rig khác concept
        fill = np.ones(rgb.shape, np.float32) * np.median(rgb[hop].astype(np.float32), 0)
        fill = np.clip(fill + van(rgb, hop)[..., None], 0, 255)
        out[can] = fill[can].astype(np.uint8)
        return out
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
    hien = [x for x in atts if x.get("cur") and x["slot"] not in ("shadow",) and x["region"]]
    vai_lop(atts)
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
    for ho, sls in HO.items():
        m = np.zeros((H, W), bool)
        for sl in sls:
            if sl in hop_c:
                m |= hop_c[sl]
        m &= nhan == TEN_HO.index(ho)
        m2 = cv2.erode(m.astype(np.uint8), ellipse(5)) > 0
        MAU_HO[ho] = np.median(C[m2 if m2.sum() > 500 else m].astype(np.float32), 0)
    print("  màu họ:", {k: v.round().astype(int).tolist() for k, v in MAU_HO.items()})
    # trong hốc mắt mọi điểm concept đều đúng màu cho mảnh nằm dưới lỗ (mắt; thân chỗ mắt không phủ): lấy thẳng, bỏ dải tránh mép mai
    # (dạng 1 có hốc mắt thủng; 3666 không có)
    than = np.zeros((H, W), bool)
    for sl in THAN:
        than |= phu[sl] > 0.5
    o_than = max(x["order"] for x in hien if x["slot"] in THAN)
    gan = {x["slot"] for x in hien if x["slot"] in CHAN and x["order"] > o_than}     # chân vẽ TRÊN thân
    than = cv2.erode(than.astype(np.uint8), ker) > 0
    bg_e = (cv2.erode(bg.astype(np.uint8), ellipse(5)) > 0).astype(np.uint8) * 255
    os.makedirs(PART, exist_ok=True)
    ti_le = {"concept": os.path.relpath(cp, HERE).replace("\\", "/"), "px_dv": round(s, 4), "vung": {}}
    tex = {}
    thieu = {}
    cho = {}
    lo = sorted(hien, key=lambda x: -int(hop_c[x["slot"]].sum()))
    chon = {}
    for x in lo:
        chon.setdefault(x["region"], x["slot"])
    for x in hien:
        r = x["region"]
        if r in tex or chon[r] != x["slot"]:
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
        nen_p = np.zeros((h, w), bool)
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
            if x["slot"] in CAT_NEN:
                nen_p[tm] = (warp_len(bg_e, dst[t], src, (h, w), nearest=True) > 127)[tm]
        if x["slot"] in CAT_NEN and nen_p.any():
            # đầu tự do lố ra ngoài hình bóng concept (mỏ hàm dài của con gốc): cắt theo concept, mép mềm 1 px
            alpha = alpha * (1 - cv2.GaussianBlur(nen_p.astype(np.float32), (0, 0), 1.0))
        hop &= alpha > 0.5
        if x["slot"] in gan:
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
        if r in NGUON or hop.sum() < 30 or thieu[r] > 0.93:
            cho[r] = (rgb, hop, alpha)
        else:
            rgb = loang(rgb, hop, alpha, nguon if nguon.sum() > 0.3 * hop.sum() else hop, phang=HO_CUA.get(x["slot"]) in ("cam", "kem"))
        tex[r] = (rgb, alpha)
        ti_le["vung"][r] = {"z": round(z, 4), "a_tl": round(a_tl, 4), "co": [w, h], "goc": [w0, h0], "che": thieu[r]}
    # mảnh bị che gần hết: nền lấy từ mảnh cùng loại (chân xa ← chân gần cùng phía, tối hơn chút), rồi chồng điểm hợp lệ của concept
    xong = set(tex) - set(cho)
    for r, (rgb, hop, alpha) in sorted(cho.items(), key=lambda kv: NGUON.get(kv[0], ("", 0, ""))[0] in cho):
        h, w = alpha.shape
        ns, k, kieu = NGUON.get(r, (None, 1.0, "mau"))
        if kieu == "hop" and ns in xong:
            rn, an = tex[ns]
            base = theo_hop(rn, an, alpha) * k
        else:
            base = np.ones((h, w, 3), np.float32) * MAU_HO[HO_CUA.get(r, "nau")] * (k if kieu == "hop" else 1.0)
            base += van(C, np.ones(C.shape[:2], bool), seed=len(r), co=(h, w))[..., None]
        base = base.clip(0, 255)
        if hop.sum() >= 30:
            wv = cv2.GaussianBlur(hop.astype(np.float32), (0, 0), 1.5)[..., None]
            out = rgb.astype(np.float32) * wv + base * (1 - wv)
        else:
            out = base
        tex[r] = (out.clip(0, 255).astype(np.uint8), alpha)
        xong.add(r)
    # mí mắt P_yanpi (khung 0 ẩn): màu mai sọ (kem) lấy quanh mắt concept, hình gốc
    xb = next(x for x in DG["atts"] if x["slot"] == "P_yanpi")
    im = np.asarray(imgs["P_yanpi"].convert("RGBA"))
    uv, T = G.luoi(xb)
    a_tl = float(np.sqrt(dien_tich(uv, T) / dien_tich(np.array(xb["xy"], float).reshape(-1, 2), T)))
    z = max(1.0, s / a_tl)
    w, h = int(round(im.shape[1] * z)), int(round(im.shape[0] * z))
    alpha = cv2.resize(im[..., 3].astype(np.float32) / 255, (w, h), interpolation=cv2.INTER_CUBIC).clip(0, 1) * phu_luoi(uv, T, w, h, z)
    mx, my = MAT_PX
    vung = C[my - 60:my + 60, mx - 70:mx + 70].reshape(-1, 3).astype(np.float32)
    Y = vung @ np.array([0.299, 0.587, 0.114], np.float32)
    kem = vung[(Y > 190) & (vung[:, 0] > vung[:, 2] + 20)]
    mau = np.median(kem, 0) if len(kem) > 50 else np.array([236, 214, 172], np.float32)
    rgb = np.clip(np.ones((h, w, 3), np.float32) * mau + van(C, np.ones(C.shape[:2], bool), seed=3, co=(h, w))[..., None], 0, 255).astype(np.uint8)
    tex["P_yanpi"] = (rgb, alpha)
    ti_le["vung"]["P_yanpi"] = {"z": round(z, 4), "a_tl": round(a_tl, 4), "co": [w, h], "goc": list(im.shape[1::-1]), "che": 1.0}
    for r, (rgb, al) in tex.items():
        Image.fromarray(np.dstack([rgb, (al * 255).round().clip(0, 255).astype(np.uint8)]), "RGBA").save(os.path.join(PART, r + ".png"))
    json.dump(ti_le, open(os.path.join(OUT, "ti_le.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    ghep(atts, hien, tex, scr, C, bg)
    to_manh(tex)
    print("concept", cp)
    for r, v in ti_le["vung"].items():
        print(f"  {r:14s} {v['co'][0]:4d}×{v['co'][1]:<4d} z {v['z']:.2f} bị che / loang {v['che'] * 100:.0f}%")


# mảnh bị che gần hết: (mảnh nguồn, hệ số sáng, kiểu). Chân xa (L, sau thân) ← chân gần cùng đoạn (R), tối hơn chút
NGUON = {f"P_{a}L{c}": (f"P_{a}R{c}", 0.88, "hop") for a in ("tui", "shou") for c in "123"}
CAT_NEN = {"P_tou_02"}  # đầu tự do cắt theo hình bóng concept
MAT_PX = (943, 689)      # tâm tròng mắt trên concept L2_B (px 1536 × 1024; khối tối 63 × 51 px)
HO = {"nau": [], "kem": [], "cam": []}
HO_CUA = {}
TEN_HO = list(HO)
DUOC = {}
MAC_HO = {}
MAU_HO = {}


def vai_lop(atts):
    """họ màu của từng slot theo vai trên sơ đồ (phan_loai của so_thach2_bo_cuc); DUOC chỉ cho thân + chân (lọc lấn)."""
    reg = BC.doc_atlas(os.path.join(G.rig_goc(), G.MON + ".atlas"))
    at = np.array(Image.open(os.path.join(G.rig_goc(), G.MON + ".png")).convert("RGBA"))
    TH, TW = at.shape[:2]
    ho_v = {"chan": "nau", "than": "nau", "dau": "kem", "bung": "kem", "gai": "cam", "mong": "cam", "sung": "cam"}
    for a in atts:
        src = np.array(BC.uv_mesh(reg[a["region"]], a["uv"], TW, TH)).reshape(-1, 2)
        ho = ho_v[BC.phan_loai(a["slot"], src, a["tris"], at)]
        HO[ho].append(a["slot"])
        HO_CUA[a["slot"]] = ho
        HO_CUA.setdefault(a["region"], ho)
    DUOC.clear()
    for sl, ho in HO_CUA.items():
        if sl.startswith("P_tou"):
            continue                                  # đầu: không lọc (con mắt nâu trong mai kem)
        DUOC[sl] = {"nau", "cam"} if ho == "nau" and sl.startswith(("P_tui", "P_shou")) else {ho}   # mảnh thân / đuôi nâu: chỉ nâu
    for sl in THAN + CHAN:
        DUOC[sl] = {"nau"}                            # thân, chân chính: móng / gai là mảnh riêng
    MAC_HO.update({"nau": "P_shenti2", "kem": "P_tou_2", "cam": "BC_shenti2_B05"})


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
        if not duoc or hop.sum() < 50:     # đầu, gai, móng: không lọc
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
    """3666 không có hốc mắt thủng (dạng 1 có): không vùng nào miễn lọc."""
    return np.zeros(next(iter(phu.values())).shape, bool)


def _hoc_mat_dang1(phu, d=7):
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


def tri_mask(P, shape):
    m = np.zeros(shape, np.uint8)
    cv2.fillConvexPoly(m, np.round(P * 4).astype(np.int32), 255, lineType=cv2.LINE_8, shift=2)
    return (m > 0).astype(np.float32)


def ghep(atts, hien, tex, scr, C, bg):
    """ráp ngược các mảnh vào khung 0 idle (đúng lưới của họ) cạnh concept; IoU hình bóng."""
    can = np.zeros((H, W, 3), np.float32)
    can[:] = (150, 150, 150)
    cov = np.zeros((H, W), np.float32)
    top = np.full((H, W), -1, np.int16)                    # slot trên cùng từng điểm (soi lỗi): manh/_top.npy + _top.json
    for ix, x in enumerate(hien):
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
            top[a > 0.5] = ix
    np.save(os.path.join(OUT, "_top.npy"), top)
    json.dump([x["slot"] for x in hien], open(os.path.join(OUT, "_top.json"), "w"))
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

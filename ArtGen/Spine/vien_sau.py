# -*- coding: utf-8 -*-
"""VẼ VIỀN SAU CÙNG cho rig .atomik dựng từ atlas (người dùng 2026-11-21: gen không viền -> rig + mọi clip -> chốt -> vẽ viền "đúng chỗ
cần thiết thôi"; Sọ Thạch 2026-11-30: "vẽ viền cho 2 dạng"). Viền mực nâu #2B2118 vẽ VÀO TRONG ảnh từng mảnh của atlas, chỉ ở mép thấy được:
  - dựng cả con ở nhiều khung của MỌI clip (bộ đệm mảnh trên cùng + toạ độ atlas của từng điểm, lấy mẫu gần nhất);
  - mép mảnh A sát NỀN = đường bao ngoài -> phiếu viền;
  - mép A đè lên mảnh B vẽ trước nó: màu A, B khác hẳn (ΔE Lab > de) hoặc A màu rực (độ rực Lab > ruc: tinh thể, móng là vật riêng,
    gai chồng gai vẫn viền) -> phiếu viền (mai đè thân, gai đè lưng, hốc mắt đè mắt); màu trầm gần nhau -> phiếu KHỚP (chân cắm vào thân, mảnh thân nối mảnh thân: không viền, người dùng dặn không lộ viền đen ở khớp);
  - mép A nằm dưới mảnh vẽ sau = bị che, không bỏ phiếu.
Phiếu dồn về toạ độ atlas; mỗi điểm trong dải mép (bề dày theo mật độ atlas của mảnh để bề dày trên màn hình đều) lấy tỉ lệ viền / (viền
+ khớp) đã làm mịn: >= 0,62 thì vẽ đậm, 0,4–0,62 thì mờ dần (đầu nét thon), hai đầu nét không cụt. Bề dày rung nhẹ theo nhiễu tần thấp
như nét bút. Không đổi kênh trong suốt, không đổi hình bóng.

    py -3 -I ArtGen/Spine/vien_sau.py <vào.atomik> <ra.atomik> [--w 6] [--de 16] [--ruc 50] [--n 14] [--so <thư mục soi>]
        --w   bề dày viền (px atlas) ở mảnh có mật độ trung vị; --de ngưỡng khác màu; --n số khung lấy mẫu mỗi clip
        ra: <ra.atomik> + <so>/vien_atlas.png (mặt nạ viền trên atlas) + <so>/vien_truoc_sau.png (vài khung trước / sau)
"""
import argparse
import os
import sys

import cv2
import numpy as np
from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "mo_xe"))
import atomik_dang as A  # noqa: E402

INK = np.array([43, 33, 24], np.float32)
DIRS = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)]


def lab(rgb):
    return cv2.cvtColor(rgb.astype(np.uint8)[None], cv2.COLOR_RGB2LAB)[0].astype(np.float32) * [100 / 255, 1, 1] - [0, 128, 128]


def mat_do(J, img, P):
    """mật độ atlas (px atlas / đơn vị rig) từng hình đang hiện ở tư thế P."""
    out = {}
    for s, a, V, al in P.items():
        uv = A.uv_px(J, img, a)
        tris = np.array(J["atts"][a]["tris"]).reshape(-1, 3)
        def dt(Q):
            e1, e2 = Q[tris[:, 1]] - Q[tris[:, 0]], Q[tris[:, 2]] - Q[tris[:, 0]]
            return np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]).sum() / 2
        aw = dt(V)
        if aw > 1e-6:
            out[a] = float(np.sqrt(dt(uv) / aw))
    return out


def raster(J, img, P, box, k, alpha):
    """bộ đệm khung: id (thứ tự vẽ + 1 của mảnh trên cùng, 0 = nền), toạ độ atlas x, y, và chỉ số hình (att) theo id."""
    x0, y0, x1, y1 = box
    Wc, Hc = int(round((x1 - x0) * k)), int(round((y1 - y0) * k))
    ID = np.zeros((Hc, Wc), np.int32)
    AX = np.zeros((Hc, Wc), np.float32)
    AY = np.zeros((Hc, Wc), np.float32)
    H, W = img.shape[:2]
    CX = np.broadcast_to(np.arange(W, dtype=np.float32)[None], (H, W))
    CY = np.broadcast_to(np.arange(H, dtype=np.float32)[:, None], (H, W))
    COD = np.dstack([CX, CY, alpha]).astype(np.float32)
    atts = [0]
    for s, a, V, al in P.items():
        if al < 0.5:
            continue
        atts.append(a)
        idv = len(atts) - 1
        uv = A.uv_px(J, img, a)
        dst = np.c_[(V[:, 0] - x0) * k, (y1 - V[:, 1]) * k]
        tris = np.array(J["atts"][a]["tris"]).reshape(-1, 3)
        for t in tris:
            src_t, dst_t = uv[t].astype(np.float32), dst[t].astype(np.float32)
            rx, ry, rw, rh = cv2.boundingRect(dst_t)
            if rw <= 0 or rh <= 0:
                continue
            rx0, ry0, rx1, ry1 = max(rx, 0), max(ry, 0), min(rx + rw, Wc), min(ry + rh, Hc)
            if rx1 <= rx0 or ry1 <= ry0:
                continue
            M = cv2.getAffineTransform(src_t, dst_t - np.float32([rx, ry]))
            patch = cv2.warpAffine(COD, M, (rw, rh), flags=cv2.INTER_NEAREST, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0))
            m = np.zeros((rh, rw), np.uint8)
            cv2.fillConvexPoly(m, np.round(dst_t - np.float32([rx, ry])).astype(np.int32), 1)
            ok = (m > 0) & (patch[..., 2] > 0.5)
            ok = ok[ry0 - ry:ry1 - ry, rx0 - rx:rx1 - rx]
            pp = patch[ry0 - ry:ry1 - ry, rx0 - rx:rx1 - rx]
            ID[ry0:ry1, rx0:rx1][ok] = idv
            AX[ry0:ry1, rx0:rx1][ok] = pp[..., 0][ok]
            AY[ry0:ry1, rx0:rx1][ok] = pp[..., 1][ok]
    return ID, AX, AY, atts


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("vao")
    ap.add_argument("ra")
    ap.add_argument("--w", type=float, default=6.0)
    ap.add_argument("--de", type=float, default=16.0)
    ap.add_argument("--n", type=int, default=14)
    ap.add_argument("--ruc", type=float, default=50.0)
    ap.add_argument("--so", default=None)
    o = ap.parse_args()
    J, img, ver = A.load(o.vao)
    H, W = img.shape[:2]
    alpha = img[..., 3].astype(np.float32) / 255
    LAB = lab(cv2.GaussianBlur(img[..., :3], (0, 0), 2.0).reshape(-1, 3)).reshape(H, W, 3)
    P = A.Pose(J)
    clips = [c for c in range(len(J["anims"])) if J["anims"][c]["name"] != "evolve"]
    # mật độ, khung bao chung, tỉ lệ dựng (≈ mật độ trung vị: 1 px khung ≈ 1 px atlas)
    dens, bx = {}, []
    for ci in clips:
        dur = J["anims"][ci]["dur"]
        for t in np.linspace(0, dur, 4):
            P.at(ci, t)
            for a, d in mat_do(J, img, P).items():
                dens.setdefault(a, []).append(d)
            if P.items():                       # cuối die: mọi mảnh đã mờ hết
                bx.append(A.bounds(P))
    dens = {a: float(np.median(v)) for a, v in dens.items()}
    k = float(np.median(list(dens.values())))
    bx = np.array(bx)
    box = (bx[:, 0].min() - 10, bx[:, 1].min() - 10, bx[:, 2].max() + 10, bx[:, 3].max() + 10)
    print(f"{len(J['atts'])} hình, {len(clips)} clip × {o.n} khung, tỉ lệ dựng {k:.3f} px/đv, khung {int((box[2]-box[0])*k)}×{int((box[3]-box[1])*k)}")
    vien = np.zeros(H * W, np.float32)
    khop = np.zeros(H * W, np.float32)
    for ci in clips:
        dur = J["anims"][ci]["dur"]
        for t in np.linspace(0, dur, o.n, endpoint=False):
            P.at(ci, t)
            ID, AX, AY, atts = raster(J, img, P, box, k, alpha)
            Hc, Wc = ID.shape
            ax = np.clip(AX.astype(np.int32), 0, W - 1)
            ay = np.clip(AY.astype(np.int32), 0, H - 1)
            for r in (1, 2):
                for dx, dy in DIRS:
                    N = np.zeros_like(ID)
                    ys0, ys1 = max(0, -dy * r), Hc - max(0, dy * r)
                    xs0, xs1 = max(0, -dx * r), Wc - max(0, dx * r)
                    N[ys0:ys1, xs0:xs1] = ID[ys0 + dy * r:ys1 + dy * r, xs0 + dx * r:xs1 + dx * r]
                    NX = np.zeros_like(ax)
                    NY = np.zeros_like(ay)
                    NX[ys0:ys1, xs0:xs1] = ax[ys0 + dy * r:ys1 + dy * r, xs0 + dx * r:xs1 + dx * r]
                    NY[ys0:ys1, xs0:xs1] = ay[ys0 + dy * r:ys1 + dy * r, xs0 + dx * r:xs1 + dx * r]
                    co = ID > 0
                    nen = co & (N == 0)
                    sau = co & (N > 0) & (N < ID)          # hàng xóm là mảnh vẽ TRƯỚC (nằm dưới) A
                    idx = (ay * W + ax)
                    np.add.at(vien, idx[nen], 1.0)
                    if sau.any():
                        la, lb = LAB[ay[sau], ax[sau]], LAB[NY[sau], NX[sau]]
                        dE = np.linalg.norm(la - lb, axis=1)
                        ruc = np.hypot(la[:, 1], la[:, 2]) > o.ruc        # màu rực (tinh thể, móng): vật riêng, cùng màu vẫn viền
                        v = (dE > o.de) | ruc
                        np.add.at(vien, idx[sau][v], 1.0)
                        np.add.at(khop, idx[sau][~v], 1.0)
        print(" ", J["anims"][ci]["name"], "xong")
    vien = vien.reshape(H, W)
    khop = khop.reshape(H, W)
    # dải mép trong từng hình: bề dày theo mật độ (px atlas) để trên màn hình đều; nhiễu tần thấp làm nét rung nhẹ
    trong = (alpha > 0.5).astype(np.uint8)
    dist = cv2.distanceTransform(trong, cv2.DIST_L2, 3)
    wmap = np.full((H, W), o.w, np.float32)
    kmed = k
    for a, d in dens.items():
        uv = A.uv_px(J, img, a)
        tris = np.array(J["atts"][a]["tris"]).reshape(-1, 3)
        m = np.zeros((H, W), np.uint8)
        for t in tris:
            cv2.fillConvexPoly(m, np.round(uv[t]).astype(np.int32), 1)
        wmap[m > 0] = o.w * float(np.clip(d / kmed, 0.6, 1.8))
    rng = np.random.default_rng(3)
    nz = cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 9)
    nz = nz / (nz.std() + 1e-6)
    wmap = wmap * (1 + 0.16 * nz)
    # tỉ lệ phiếu đã làm mịn: lan phiếu từ mép vào dải (phiếu nằm ở điểm sát mép)
    sv = cv2.GaussianBlur(vien, (0, 0), 3.0)
    sk = cv2.GaussianBlur(khop, (0, 0), 3.0)
    tl = sv / np.maximum(sv + sk, 1e-6)
    co_phieu = (sv + sk) > 0.02
    # dải đã có phiếu: dò phiếu gần nhất trong 6 px (giãn) vì điểm phiếu chỉ ở 1–2 px sát mép
    ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13))
    tl_g = cv2.dilate(np.where(co_phieu, tl, 0).astype(np.float32), ker)
    tl_k = cv2.dilate(np.where(co_phieu, 1 - tl, 0).astype(np.float32), ker)
    ty = np.clip((tl_g - tl_k * 0.0 - 0.4) / 0.22, 0, 1)   # 0,4 -> 0, 0,62 -> 1
    ty = np.where(cv2.dilate(co_phieu.astype(np.uint8), ker) > 0, ty, 0)
    band = (trong > 0) & (dist <= wmap)
    canh = np.clip(wmap - dist + 0.5, 0, 1)                 # mép trong của nét mềm 1 px
    a_ink = np.where(band, ty * canh, 0).astype(np.float32)
    out = img.copy().astype(np.float32)
    out[..., :3] = out[..., :3] * (1 - a_ink[..., None]) + INK * a_ink[..., None]
    out = np.clip(out + 0.5, 0, 255).astype(np.uint8)
    print("lưu", o.ra, A.save(o.ra, J, out, ver))
    if o.so:
        os.makedirs(o.so, exist_ok=True)
        mau = np.zeros((H, W, 3), np.uint8)
        mau[..., 0] = np.clip(sv * 60, 0, 255)
        mau[..., 1] = np.clip(sk * 60, 0, 255)
        mau[alpha > 0.5] = np.maximum(mau[alpha > 0.5], 40)
        Image.fromarray(np.concatenate([mau, out[..., :3]], 1)).save(os.path.join(o.so, "vien_atlas.png"))
        ims = []
        for ci in clips[: min(len(clips), 8)]:
            dur = J["anims"][ci]["dur"]
            t = dur * 0.45
            P.at(ci, t)
            sc = 260.0 / max(1.0, box[3] - box[1])
            a_ = A.render(J, img, P, box, sc, bg=(150, 150, 150)).convert("RGB")
            b_ = A.render(J, out, P, box, sc, bg=(150, 150, 150)).convert("RGB")
            ims.append(np.concatenate([np.asarray(a_), np.asarray(b_)], 0))
        Image.fromarray(np.concatenate(ims, 1)).save(os.path.join(o.so, "vien_truoc_sau.png"))
        print("soi", o.so)


if __name__ == "__main__":
    main()

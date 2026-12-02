# -*- coding: utf-8 -*-
"""Lượng tử hoá atlas RGBA về PNG 8 bit bảng màu (256 màu, có tRNS) cho .atomik gọn.

- điểm đặc (alpha >= 230): 231 màu, bảng màu median-cut (+ k-means) trên điểm đặc, ánh xạ có khuếch tán sai số Floyd-Steinberg
  (vân chì sáp giữ được, không ra mảng phẳng);
- điểm mép trong mờ (12 < alpha < 230): 4 bậc alpha x 6 màu (k-means), không khuếch tán;
- điểm trong suốt: một ô bảng màu alpha 0, màu = trung vị điểm mép (thường là mực viền) để lọc song tuyến không loang viền lạ.

    from bang_mau import quantize_rgba ; p_img = quantize_rgba(rgba_img)
"""
import io

import numpy as np
from PIL import Image
from scipy.cluster.vq import kmeans2

ALPHA_LEVELS = (36, 72, 108, 144, 180, 216)
N_EDGE = 5
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], np.float64) / 16.0 - 0.47


def quantize_rgba(im, dither=2.5, seed=3):
    """dither: biên độ dither thứ tự Bayer 4x4 (đơn vị mức màu, 0 = không) cộng vào trước khi chọn màu gần nhất: nhẹ, không
    loang như khuếch tán sai số"""
    a = np.asarray(im.convert("RGBA")).astype(np.int32)
    H, W = a.shape[:2]
    alpha = a[..., 3]
    T = alpha <= 12
    O = alpha >= 230
    P = ~T & ~O
    n_opaque = 256 - 1 - len(ALPHA_LEVELS) * N_EDGE
    # --- điểm đặc ---
    rgb = a[..., :3].astype(np.uint8)
    # điểm không đặc: tô màu điểm đặc gần nhất (theo hàng) để bảng màu / khuếch tán không bị kéo lệch
    fill = rgb.copy()
    if (~O).any() and O.any():
        from scipy import ndimage
        idx = ndimage.distance_transform_edt(~O, return_distances=False, return_indices=True)
        fill = rgb[idx[0], idx[1]]
    src = Image.fromarray(fill, "RGB")
    sample = Image.fromarray(rgb[O].reshape(1, -1, 3), "RGB") if O.sum() > 0 else src
    palimg = sample.quantize(colors=n_opaque, method=Image.Quantize.MEDIANCUT, kmeans=2)
    pal_o = np.array(palimg.getpalette()[: n_opaque * 3]).reshape(-1, 3)
    if pal_o.shape[0] < n_opaque:
        pal_o = np.vstack([pal_o, np.zeros((n_opaque - pal_o.shape[0], 3), int)])
    from scipy.spatial import cKDTree
    tree = cKDTree(pal_o.astype(np.float64))
    off = np.tile(BAYER, (H // 4 + 1, W // 4 + 1))[:H, :W] * 2 * dither
    q = fill.astype(np.float64) + off[..., None]
    _, mapped = tree.query(q.reshape(-1, 3))
    mapped = mapped.reshape(H, W)
    out = np.zeros((H, W), np.uint8)
    base_o = 1 + len(ALPHA_LEVELS) * N_EDGE
    out[O] = mapped[O] + base_o
    # --- mép trong mờ ---
    pal_rgba = [None] * 256
    edge_rgb = a[..., :3][P].astype(np.float64)
    med = np.median(edge_rgb, axis=0) if len(edge_rgb) else np.array([60, 30, 15])
    pal_rgba[0] = (int(med[0]), int(med[1]), int(med[2]), 0)
    lv = np.array(ALPHA_LEVELS)
    if P.any():
        li = np.abs(alpha[P][:, None] - lv[None, :]).argmin(axis=1)
        ys, xs = np.nonzero(P)
        rng = np.random.default_rng(seed)
        for k, lev in enumerate(ALPHA_LEVELS):
            sel = li == k
            base = 1 + k * N_EDGE
            cols = edge_rgb[sel]
            if len(cols) == 0:
                for j in range(N_EDGE):
                    pal_rgba[base + j] = (int(med[0]), int(med[1]), int(med[2]), lev)
                continue
            kk = min(N_EDGE, len(cols))
            pick = cols[rng.choice(len(cols), size=min(len(cols), 4000), replace=False)]
            cent, _ = kmeans2(pick, kk, minit="++", seed=seed + k)
            d = ((cols[:, None, :] - cent[None, :, :]) ** 2).sum(axis=2)
            lab = d.argmin(axis=1)
            out[ys[sel], xs[sel]] = base + lab
            for j in range(N_EDGE):
                c = cent[j] if j < kk else med
                pal_rgba[base + j] = (int(round(c[0])), int(round(c[1])), int(round(c[2])), lev)
    else:
        for k, lev in enumerate(ALPHA_LEVELS):
            for j in range(N_EDGE):
                pal_rgba[1 + k * N_EDGE + j] = (int(med[0]), int(med[1]), int(med[2]), lev)
    for j in range(n_opaque):
        c = pal_o[j]
        pal_rgba[base_o + j] = (int(c[0]), int(c[1]), int(c[2]), 255)
    out[T] = 0
    img = Image.fromarray(out, "P")
    img.putpalette([v for c in pal_rgba for v in c[:3]])
    img.info["transparency"] = bytes(c[3] for c in pal_rgba)
    return img


def png_bytes(p_img):
    bio = io.BytesIO()
    p_img.save(bio, format="PNG", optimize=True, transparency=p_img.info["transparency"])
    return bio.getvalue()

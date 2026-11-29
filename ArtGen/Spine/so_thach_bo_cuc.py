# -*- coding: utf-8 -*-
"""Sơ đồ bố cục của tướng khởi đầu MỚI đảo Thổ (mã làm việc so_thach), suất ải 1 (id `thach_nhan`, giữ id, thẻ, chỉ số). Người dùng
2026-11-29 (đợt 5 tướng khởi đầu, GD_Claude/38): Quỷ Đá tự dựng "lệch với các tướng khác quá và cũng xấu ... nên đổi concept", chọn con gốc
Sword x Staff `monster_3353` (tinh linh băng mai sọ, gai tinh thể) làm DẠNG 1, "gen lại theo hệ đất".

Rig con gốc: `monster_3353` (scan/monster_3353/att_idle0.json quét 2026-11-29 qua quai/khoa.py chrome). Xương, lưới, chuyển động gốc của nhà
phát hành game tham khảo: chỉ dùng nội bộ, không đăng công khai. KHÔNG đính ảnh con gốc cho GPT: sơ đồ chỉ có khối từng part ở khung 0
idle_01, tô phẳng theo màu THIẾT KẾ MÌNH (hệ Đất).

Hình từng khối = kênh trong suốt THẬT của mảnh (khác ho_phach_bo_cuc.py chỉ tô kín lưới): uv của bản quét là uv trong vùng; đổi ra toạ độ
atlas theo đúng runtime spine-ts 4.2 (MeshAttachment.updateRegion: xoay 0/90/180/270, offsets cắt viền; RegionAttachment: góc BL, UL, UR, BR
theo u,v,u2,v2, xoay 90), rồi warp affine từng tam giác. `kiem_mau.png` (ráp màu gốc, chỉ để tự soi khớp; không gửi ra ngoài).

    py -3 -I ArtGen/Spine/so_thach_bo_cuc.py   → inbox/so_thach_1/mau/bo_cuc.png (+ bo_cuc_khung.json khung từng nhóm, kiem_mau.png)
"""
import json
import os
import sys

import cv2
import numpy as np
from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
MA = "monster_3353"
SCAN = rf"D:/RefAnimation/SwordxStaff/scan/{MA}/att_idle0.json"
DIR = rf"D:/RefAnimation/SwordxStaff/web/assets/Monster/{MA}"
OUT = os.path.join(HERE, "inbox", "so_thach_1", "mau")
W, H, S2 = 1536, 1024, 2
NEN = (58, 224, 58)   # nền xanh lá #3AE03A: thiết kế hệ Đất không dùng màu này
MAU = {
    "so": (232, 208, 160),      # mai sọ (tougu_01) -> mai đá sa thạch
    "than": (118, 84, 60),      # thân (st_01) + bốn chân -> đất nâu sẫm
    "gai": (240, 166, 60),      # gai tinh thể (jiao_01..07) -> tinh thể đất / đá nhọn
    "sung": (246, 230, 196),    # sừng xương trên đỉnh (gujiao_01)
    "ham": (206, 176, 128),     # ba mảnh hàm / mõm (zui_01..03)
    "mat": (60, 48, 40),        # mắt (yanjing_01)
}
VAI = {"tougu_01": "so", "st_01": "than", "gujiao_01": "sung", "yanjing_01": "mat",
       "zui_01": "ham", "zui_02": "ham", "zui_03": "ham",
       "qianjiao_l_01": "than", "qianjiao_r_01": "than", "houjiao_l_01": "than", "houjiao_r_01": "than"}
for i in range(1, 8):
    VAI[f"jiao_0{i}"] = "gai"
NHOM = {"mai_so": ["tougu_01"], "than": ["st_01"], "sung": ["gujiao_01"], "mat": ["yanjing_01"], "ham": ["zui_01", "zui_02", "zui_03"],
        "gai": [f"jiao_0{i}" for i in range(1, 8)], "chan_truoc": ["qianjiao_l_01", "qianjiao_r_01"], "chan_sau": ["houjiao_l_01", "houjiao_r_01"]}


def doc_atlas(p):
    reg, cur, page = {}, None, None
    for ln in open(p, encoding="utf-8").read().splitlines():
        if not ln.strip():
            continue
        if ":" not in ln and not ln.startswith(("\t", " ")):
            if page is None:
                page = ln.strip()
            else:
                cur = reg.setdefault(ln.strip(), {"deg": 0, "off": None})
            continue
        k, v = [x.strip() for x in ln.split(":", 1)]
        if cur is None:
            continue
        if k == "bounds":
            cur["b"] = [int(x) for x in v.split(",")]
        elif k == "offsets":
            cur["off"] = [int(x) for x in v.split(",")]
        elif k == "rotate":
            cur["deg"] = 90 if v == "true" else (0 if v == "false" else int(v))
    return reg


def uv_mesh(r, ruv, TW, TH):
    """spine-ts 4.2 MeshAttachment.updateRegion → toạ độ điểm ảnh atlas"""
    x, y, w, h = r["b"]
    ox, oy, ow, oh = r["off"] if r["off"] else (0, 0, w, h)
    deg = r["deg"]
    u, v = x / TW, y / TH
    out = []
    if deg == 90:
        u -= (oh - oy - h) / TW
        v -= (ow - ox - w) / TH
        ww, hh = oh / TW, ow / TH
        for i in range(0, len(ruv), 2):
            out += [u + ruv[i + 1] * ww, v + (1 - ruv[i]) * hh]
    elif deg == 180:
        u -= (ow - ox - w) / TW
        v -= oy / TH
        ww, hh = ow / TW, oh / TH
        for i in range(0, len(ruv), 2):
            out += [u + (1 - ruv[i]) * ww, v + (1 - ruv[i + 1]) * hh]
    elif deg == 270:
        u -= oy / TW
        v -= ox / TH
        ww, hh = oh / TW, ow / TH
        for i in range(0, len(ruv), 2):
            out += [u + (1 - ruv[i + 1]) * ww, v + ruv[i] * hh]
    else:
        u -= ox / TW
        v -= (oh - oy - h) / TH
        ww, hh = ow / TW, oh / TH
        for i in range(0, len(ruv), 2):
            out += [u + ruv[i] * ww, v + ruv[i + 1] * hh]
    return [out[i] * (TW if i % 2 == 0 else TH) for i in range(len(out))]


def uv_region(r, TW, TH):
    """spine-ts RegionAttachment: đỉnh BL, UL, UR, BR"""
    x, y, w, h = r["b"]
    if r["deg"] == 90:
        u, v, u2, v2 = x, y, x + h, y + w
        return [u2, v2, u, v2, u, v, u2, v]
    u, v, u2, v2 = x, y, x + w, y + h
    return [u, v2, u, v, u2, v, u2, v2]


def warp_tam_giac(src_img, src, dst, out, mau=False):
    """warp affine một tam giác src (điểm ảnh atlas) → dst (điểm ảnh khung). mau=False: out (mặt nạ) lấy max alpha; True: chồng màu theo alpha"""
    x0, y0 = np.floor(dst.min(0)).astype(int)
    x1, y1 = np.ceil(dst.max(0)).astype(int) + 1
    x0, y0 = max(x0, 0), max(y0, 0)
    x1, y1 = min(x1, out.shape[1]), min(y1, out.shape[0])
    if x1 <= x0 or y1 <= y0:
        return
    M = cv2.getAffineTransform(src.astype(np.float32), (dst - [x0, y0]).astype(np.float32))
    patch = cv2.warpAffine(src_img, M, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    tri = np.zeros((y1 - y0, x1 - x0), np.uint8)
    cv2.fillConvexPoly(tri, (dst - [x0, y0]).astype(np.int32), 255)
    if not mau:
        sub = out[y0:y1, x0:x1]
        np.maximum(sub, np.where(tri > 0, patch, 0).astype(sub.dtype), out=sub)
    else:
        a = (patch[..., 3:4].astype(np.float32) / 255) * (tri[..., None] > 0)
        sub = out[y0:y1, x0:x1].astype(np.float32)
        out[y0:y1, x0:x1] = (sub * (1 - a) + patch[..., :3].astype(np.float32) * a).astype(np.uint8)


def main():
    d = json.load(open(SCAN, encoding="utf-8"))
    reg = doc_atlas(os.path.join(DIR, MA + ".atlas"))
    atlas = np.array(Image.open(os.path.join(DIR, MA + ".png")).convert("RGBA"))
    TH, TW = atlas.shape[:2]
    alpha = atlas[..., 3].copy()
    atts = sorted([a for a in d["atts"] if a.get("xy")], key=lambda a: a["order"])
    xs = np.concatenate([np.array(a["xy"][0::2]) for a in atts])
    ys = np.concatenate([np.array(a["xy"][1::2]) for a in atts])
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    s = min((W - 2 * 150) / (x1 - x0), (H - 2 * 110) / (y1 - y0))
    ox = (W - (x1 - x0) * s) / 2 - x0 * s
    oy = (H - (y1 - y0) * s) / 2 + y1 * s
    img = np.zeros((H * S2, W * S2, 3), np.uint8)
    img[:] = NEN
    kiem = np.zeros((H * S2, W * S2, 3), np.uint8)
    kiem[:] = (40, 44, 52)
    khung = {}
    for a in atts:
        vai = VAI.get(a["slot"])
        if not vai:
            print("bỏ", a["slot"])
            continue
        r = reg[a["region"]]
        if "uv" in a:
            src = np.array(uv_mesh(r, a["uv"], TW, TH)).reshape(-1, 2)
            tris = a["tris"]
        else:
            src = np.array(uv_region(r, TW, TH), float).reshape(-1, 2)
            tris = [0, 1, 2, 0, 2, 3]
        dst = np.array([[x * s + ox, -y * s + oy] for x, y in zip(a["xy"][0::2], a["xy"][1::2])]) * S2
        m = np.zeros((H * S2, W * S2), np.uint8)
        for i in range(0, len(tris), 3):
            t = list(tris[i:i + 3])
            warp_tam_giac(alpha, src[t], dst[t], m)
            warp_tam_giac(atlas, src[t], dst[t], kiem, mau=True)
        m = np.where(m > 100, 255, 0).astype(np.uint8)
        img[m > 0] = MAU[vai]
        cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        cv2.drawContours(img, cs, -1, (60, 48, 40), 3)   # nét mảnh chia khối cho GPT đọc chỗ chồng (không phải nét viền của hình)
        ys_, xs_ = np.nonzero(m)
        if len(xs_):
            khung[a["slot"]] = [int(xs_.min() / S2), int(ys_.min() / S2), int(xs_.max() / S2), int(ys_.max() / S2)]
    os.makedirs(OUT, exist_ok=True)
    Image.fromarray(img).resize((W, H), Image.LANCZOS).save(os.path.join(OUT, "bo_cuc.png"))
    Image.fromarray(kiem).resize((W // 2, H // 2), Image.LANCZOS).save(os.path.join(OUT, "kiem_mau.png"))
    nhom = {}
    for k, sl in NHOM.items():
        bb = [khung[x] for x in sl if x in khung]
        if bb:
            nhom[k] = [min(b[0] for b in bb), min(b[1] for b in bb), max(b[2] for b in bb), max(b[3] for b in bb)]
    json.dump({"slot": khung, "nhom": nhom, "ti_le_px_tren_don_vi": round(s, 4)}, open(os.path.join(OUT, "bo_cuc_khung.json"), "w",
              encoding="utf-8"), ensure_ascii=False, indent=1)
    print(os.path.join(OUT, "bo_cuc.png"), "tỉ lệ", round(s, 3), "px/đv")
    for k, v in nhom.items():
        print(" ", k, v)


if __name__ == "__main__":
    main()

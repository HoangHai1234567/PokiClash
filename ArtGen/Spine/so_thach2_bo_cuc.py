# -*- coding: utf-8 -*-
"""DẠNG 2 (so_thach_2, rig monster_3666: khủng long bốn chân phủ gai tinh thể, Claude chọn sau khi người dùng chê bản 3354 "nhìn không liên quan
gì đến dạng 1, dạng 1 là kiểu khủng long sừng sang dạng 2 lại thành voi"). Sơ đồ bố cục của tướng khởi đầu MỚI đảo Thổ (mã làm việc so_thach), suất ải 1 (id `thach_nhan`, giữ id, thẻ, chỉ số). Người dùng
2026-11-29 (đợt 5 tướng khởi đầu, GD_Claude/38): Quỷ Đá tự dựng "lệch với các tướng khác quá và cũng xấu ... nên đổi concept", chọn con gốc
Sword x Staff `monster_3353` (tinh linh băng mai sọ, gai tinh thể) làm DẠNG 1, "gen lại theo hệ đất".

Rig con gốc: `monster_3353` (scan/monster_3353/att_idle0.json quét 2026-11-29 qua quai/khoa.py chrome). Xương, lưới, chuyển động gốc của nhà
phát hành game tham khảo: chỉ dùng nội bộ, không đăng công khai. KHÔNG đính ảnh con gốc cho GPT: sơ đồ chỉ có khối từng part ở khung 0
idle_01, tô phẳng theo màu THIẾT KẾ MÌNH (hệ Đất).

Hình từng khối = kênh trong suốt THẬT của mảnh (khác ho_phach_bo_cuc.py chỉ tô kín lưới): uv của bản quét là uv trong vùng; đổi ra toạ độ
atlas theo đúng runtime spine-ts 4.2 (MeshAttachment.updateRegion: xoay 0/90/180/270, offsets cắt viền; RegionAttachment: góc BL, UL, UR, BR
theo u,v,u2,v2, xoay 90), rồi warp affine từng tam giác. `kiem_mau.png` (ráp màu gốc, chỉ để tự soi khớp; không gửi ra ngoài).

    py -3 -I ArtGen/Spine/so_thach2_bo_cuc.py  → inbox/so_thach_2/mau/bo_cuc.png (+ bo_cuc_khung.json khung từng nhóm, kiem_mau.png)
"""
import json
import os
import sys

import cv2
import numpy as np
from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
MA = "monster_3666"
SCAN = rf"D:/RefAnimation/SwordxStaff/scan/{MA}/att_idle0.json"
DIR = rf"D:/RefAnimation/SwordxStaff/web/assets/Monster/{MA}"
OUT = os.path.join(HERE, "inbox", "so_thach_2", "mau")
W, H, S2 = 1536, 1024, 2
NEN = (58, 224, 58)   # nền xanh lá #3AE03A: thiết kế hệ Đất không dùng màu này
MAU = {
    "than": (150, 96, 64),      # thân, đuôi (P_shenti1/2/3, P_weiba_B01) -> đất nung nâu
    "bung": (232, 208, 160),    # mảng bụng / sườn (P_shenti2_C0x) -> sa thạch kem
    "gai": (240, 166, 60),      # cụm gai tinh thể lưng, đuôi, chân (BC_shenti2_B*, P_shenti2_A*, P_shenti2_B05, P_weiba_A*, *_B01, *_A0x lớn)
    "dau": (232, 208, 160),     # đầu (P_tou_1/2/3) -> mai sọ sa thạch như dạng 1
    "sung": (236, 140, 44),     # sừng / tinh thể trên đầu (P_tou_02..06)
    "chan": (110, 74, 52),      # bốn chân (P_tui*, P_shou* chính)
    "mong": (248, 196, 110),    # móng (chùm A0x ở bàn chân)
}
VAI = {}
for k in ("P_shenti1", "P_shenti2", "P_shenti3", "P_weiba_B01"):
    VAI[k] = "than"
for i in range(1, 6):
    VAI[f"P_shenti2_C0{i}"] = "bung"
for i in range(1, 14):
    VAI[f"BC_shenti2_B{i:02d}"] = "gai"
for i in range(1, 9):
    VAI[f"P_shenti2_A0{i}"] = "gai"
VAI["P_shenti2_B05"] = "gai"
for i in range(1, 5):
    VAI[f"P_weiba_A0{i}"] = "gai"
for k in ("P_tou_1", "P_tou_2", "P_tou_3"):
    VAI[k] = "dau"
for i in range(2, 7):
    VAI[f"P_tou_0{i}"] = "sung"
for k in ("P_tuiL1", "P_tuiL2", "P_tuiL3", "P_tuiR1", "P_tuiR2", "P_tuiR3", "P_shouL1", "P_shouL2", "P_shouL3", "P_shouR1", "P_shouR2", "P_shouR3"):
    VAI[k] = "chan"
for k in ("P_tuiL3", "P_tuiR3", "P_shouL3", "P_shouR3"):
    for i in range(1, 7):
        VAI[f"{k}_A0{i}"] = "mong"
for k in ("P_tuiR3_B01", "P_shouL2_A01", "P_shouR2_A01", "P_shouR2_A02", "P_shouR1_A01", "P_shouR1_A02", "P_tuiR1_A01", "P_tuiR1_A02"):
    VAI[k] = "gai"
NHOM = {"than": ["P_shenti1", "P_shenti2", "P_shenti3"], "duoi": ["P_weiba_B01"], "dau": ["P_tou_1", "P_tou_2", "P_tou_3"],
        "sung": [f"P_tou_0{i}" for i in range(2, 7)], "gai_lung": [f"BC_shenti2_B{i:02d}" for i in range(1, 14)] + [f"P_shenti2_A0{i}" for i in range(1, 9)],
        "chan_sau": ["P_tuiL1", "P_tuiL2", "P_tuiL3", "P_tuiR1", "P_tuiR2", "P_tuiR3"], "chan_truoc": ["P_shouL1", "P_shouL2", "P_shouL3", "P_shouR1", "P_shouR2", "P_shouR3"]}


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


def phan_loai(slot, src, tris, atlas):
    """vai của part theo MÀU THẬT của nó trong atlas gốc (vàng = tinh thể, lục = thân, trắng xám = bụng / hàm); chân, móng theo tên"""
    goc = slot.split("_A0")[0].split("_B0")[0]
    if goc in ("P_tuiL1", "P_tuiL2", "P_tuiL3", "P_tuiR1", "P_tuiR2", "P_tuiR3", "P_shouL1", "P_shouL2", "P_shouL3", "P_shouR1", "P_shouR2", "P_shouR3")             and slot == goc:
        return "chan"
    m = np.zeros(atlas.shape[:2], np.uint8)
    for i in range(0, len(tris), 3):
        cv2.fillConvexPoly(m, src[list(tris[i:i + 3])].astype(np.int32), 255)
    sel = (m > 0) & (atlas[..., 3] > 100)
    if not sel.any():
        return VAI.get(slot, "than")
    rr, gg, bb = [float(atlas[..., k][sel].mean()) for k in range(3)]
    sat = max(rr, gg, bb) - min(rr, gg, bb)
    if rr > 170 and gg > 140 and bb < 130 and sat > 60:
        return "mong" if ("_A0" in slot and goc.endswith("3")) else "gai"
    if gg > rr + 8 and gg > bb:
        return "dau" if slot.startswith("P_tou") else "than"
    if (rr + gg + bb) / 3 > 165 and sat < 50:
        return "bung"
    return "dau" if slot.startswith("P_tou") else "than"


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
        r = reg[a["region"]]
        if "uv" in a:
            src = np.array(uv_mesh(r, a["uv"], TW, TH)).reshape(-1, 2)
            tris = a["tris"]
        else:
            src = np.array(uv_region(r, TW, TH), float).reshape(-1, 2)
            tris = [0, 1, 2, 0, 2, 3]
        vai = phan_loai(a["slot"], src, tris, atlas)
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

# Khung bố cục tủ máy bi bản 4 "hải trình" (người dùng 2026-11-28 chọn concept_C.png: tủ gỗ xanh ngọc đai đồng trên cầu tàu).
# Cùng cửa sổ đúng của bàn và cùng vùng vẽ với khung casino (v2/make_casino_refs.py: x [30, 1050], y [110, 1640] px khối máy ->
# ảnh 1024 x 1536), chỉ đổi chất liệu: dải vòm ván xanh ngọc viền đồng có hàng bóng đèn kem (giữ đèn chạy), hai cột ván đai đồng có
# ống đồng, gờ đế đỏ có bóng đèn, dây thừng võng dưới gờ (thay cờ đuôi nheo), bệ ván xanh có bánh lái sau nút thả, mỏ neo góc trái,
# đáy đỏ đinh đồng, chân gỗ.
# Ra v4/refs/khung_than_may_hai_trinh.png (ảnh mẫu cho Magnific), v4/refs/bo_cuc_hai_trinh.json.
# Chạy: py -3 -I ArtGen/Pachinko/v4/make_hai_trinh_refs.py
import importlib.util
import json
import os

import cv2
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
V2 = os.path.join(HERE, "..", "v2")
spec = importlib.util.spec_from_file_location("mpr", os.path.join(V2, "make_parts_refs.py"))
mpr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mpr)

OUT = os.path.join(HERE, "refs")
os.makedirs(OUT, exist_ok=True)
INK = mpr.INK
BOARD, CAB, PUSH, BET = mpr.BOARD, mpr.CAB, mpr.PUSH, mpr.BET
CAN_W, CAN_H = 1024, 1536
REG = [30.0, 110.0, 1050.0, 1640.0]
SC = CAN_W / (REG[2] - REG[0])
TEAL = (64, 150, 146)
TEAL_D = (44, 112, 112)
BRASS = (222, 172, 70)
RED = (204, 58, 48)
CREAM = (255, 236, 170)
ROPE = (214, 172, 112)


def C(x, y):
    return (x - REG[0]) * SC, (y - REG[1]) * SC


def planks(d, box, vertical=False, step=34):
    x0, y0, x1, y1 = box
    if vertical:
        for x in np.arange(x0 + step, x1 - 4, step):
            d.line([(x, y0 + 4), (x, y1 - 4)], fill=TEAL_D, width=3)
    else:
        for y in np.arange(y0 + step, y1 - 4, step):
            d.line([(x0 + 4, y), (x1 - 4, y)], fill=TEAL_D, width=3)


def main():
    win_face = np.array(Image.open(os.path.join(V2, "refs", "cua_so_mat_ban.png"))) > 0
    im = Image.new("RGB", (CAN_W, CAN_H), (235, 232, 226))
    bx0, by0 = C(BOARD[0], BOARD[1])
    bx1, by1 = C(BOARD[2], BOARD[3])
    _, rail0 = C(0, CAB["rail"][0])
    _, rail1 = C(0, CAB["rail"][1])
    _, flags = C(0, CAB["flags"])
    wm = cv2.resize(win_face.astype(np.uint8), (int(round(bx1 - bx0)), int(round(by1 - by0))), interpolation=cv2.INTER_NEAREST)
    exact = np.zeros((CAN_H, CAN_W), np.uint8)
    ox, oy = int(round(bx0)), int(round(by0))
    exact[oy:oy + wm.shape[0], ox:ox + wm.shape[1]] = wm
    exact[int(by1) - 40:int(rail0) + 8, ox:ox + wm.shape[1]] = 1
    disk = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
    x0c, _ = C(CAB["x0"], 0)
    frame_w = int(round(bx0 - x0c))
    outer = cv2.dilate(exact, disk(frame_w))
    outer[int(rail0) + 8:, :] = 0
    trim_o = cv2.dilate(exact, disk(frame_w + 8))
    trim_o[int(rail0) + 8:, :] = 0
    trim_i = cv2.dilate(exact, disk(12))
    shrunk = cv2.erode(exact, disk(10))
    arr = np.array(im)
    arr[trim_o > 0] = BRASS
    arr[outer > 0] = TEAL
    arr[(trim_i > 0) & (outer > 0)] = BRASS
    arr[shrunk > 0] = (255, 255, 255)
    im = Image.fromarray(arr)
    d = ImageDraw.Draw(im)
    for msk in (trim_o, outer, trim_i, shrunk):
        cnts, _ = cv2.findContours(msk, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        for c in cnts:
            d.line([tuple(p[0]) for p in c] + [tuple(c[0][0])], fill=INK, width=3)

    def bulb(x, y, r=10):
        d.ellipse([x - r, y - r, x + r, y + r], fill=CREAM, outline=INK, width=3)

    def rivet(x, y, r=5):
        d.ellipse([x - r, y - r, x + r, y + r], fill=BRASS, outline=INK, width=2)
    # bóng đèn trên đường giữa dải ván vòm (như khung casino: cách 34 px, tới chân vòm)
    mid = cv2.dilate(exact, disk((frame_w + 12) // 2))
    mid[int(rail0) - 6:, :] = 0
    cnts, _ = cv2.findContours(mid, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    c = max(cnts, key=len)[:, 0, :].astype(float)
    seg = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]
    bulbs = []
    for t in np.arange(0, seg[-1], 34.0):
        i = int(np.searchsorted(seg, t))
        x, y = c[min(i, len(c) - 1)]
        if y < rail0 - 24:
            bulbs.append((x, y))
    for x, y in bulbs:
        bulb(x, y)
    # hai cột ván xanh đai đồng (ngoài dải vòm, từ chân vòm xuống gờ đế), mũ đồng có núm; ống đồng chạy dọc mép ngoài, hai khuỷu
    left_edge = np.array([np.argmax(outer[y] > 0) if outer[y].any() else CAN_W for y in range(CAN_H)])
    straight = int(np.argmax(left_edge <= left_edge[int(rail0) - 20] + 2))
    pw = 86
    cols = []
    for side in (0, 1):
        le = int(np.argmax(trim_o[int(rail0) - 20] > 0))
        xa = max(6, le - pw + 6) if side == 0 else CAN_W - max(6, le - pw + 6) - pw
        xb = xa + pw
        top = straight + 40
        cols.append([xa, top, xb, rail0])
        d.rectangle([xa, top + 70, xb, rail0 - 50], fill=TEAL, outline=INK, width=4)
        planks(d, [xa, top + 70, xb, rail0 - 50], vertical=True, step=28)
        for by in np.linspace(top + 150, rail0 - 130, 3):
            d.rectangle([xa - 2, by - 12, xb + 2, by + 12], fill=BRASS, outline=INK, width=3)
            for rx in np.linspace(xa + 14, xb - 14, 4):
                rivet(rx, by)
        d.rounded_rectangle([xa - 12, top + 20, xb + 12, top + 76], 10, fill=BRASS, outline=INK, width=4)
        d.ellipse([(xa + xb) / 2 - 24, top - 30, (xa + xb) / 2 + 24, top + 22], fill=BRASS, outline=INK, width=4)
        d.rounded_rectangle([xa - 12, rail0 - 56, xb + 12, rail0 + 2], 8, fill=BRASS, outline=INK, width=4)
        # ống đồng: chạy dọc phía ngoài cột, khuỷu chui vào cột ở hai chỗ
        px = xa + 8 if side == 0 else xb - 8
        d.line([(px, top + 200), (px, rail0 - 160)], fill=INK, width=26)
        d.line([(px, top + 200), (px, rail0 - 160)], fill=BRASS, width=18)
        for ey in (top + 200, rail0 - 160):
            d.ellipse([px - 18, ey - 18, px + 18, ey + 18], fill=BRASS, outline=INK, width=3)
    # gờ đế đỏ viền đồng có bóng đèn
    lx, rx = max(4, cols[0][0] - 8), min(CAN_W - 4, cols[1][2] + 8)
    _, base_bot = C(0, 1640)
    d.rounded_rectangle([lx + 20, flags - 30, rx - 20, base_bot - 24], 22, fill=TEAL, outline=INK, width=5)
    planks(d, [lx + 20, flags - 30, rx - 20, base_bot - 70], step=36)
    # đáy đỏ đinh đồng + chân gỗ
    d.rounded_rectangle([lx + 10, base_bot - 74, rx - 10, base_bot - 24], 14, fill=RED, outline=INK, width=4)
    for x in np.linspace(lx + 40, rx - 40, 22):
        rivet(x, base_bot - 49, 6)
    for fx in (lx + 40, rx - 140):
        d.rounded_rectangle([fx, base_bot - 30, fx + 100, base_bot - 2], 8, fill=RED, outline=INK, width=4)
    d.rounded_rectangle([lx, rail0 - 6, rx, rail1 + 6], 16, fill=BRASS, outline=INK, width=5)
    d.rounded_rectangle([lx + 12, rail0 + 4, rx - 12, rail1 - 4], 10, fill=RED, outline=INK, width=3)
    for x in np.linspace(lx + 40, rx - 40, 17):
        bulb(x, (rail0 + rail1) / 2, 10)
    # dây thừng võng dưới gờ (thay cờ đuôi nheo), mấu đồng ở mỗi chỗ buộc
    knots = np.linspace(lx + 30, rx - 30, 7)
    for a, b in zip(knots[:-1], knots[1:]):
        pts = [(a + (b - a) * t, rail1 + 10 + 34 * np.sin(np.pi * t)) for t in np.linspace(0, 1, 30)]
        d.line(pts, fill=INK, width=16)
        d.line(pts, fill=ROPE, width=10)
    for x in knots:
        rivet(x, rail1 + 10, 9)
    # bánh lái sau nút thả (tâm dưới đế nút một chút), mỏ neo góc trái dưới viên cược
    pcx, pcy = C((PUSH[0] + PUSH[2]) / 2, PUSH[1] + (PUSH[3] - PUSH[1]) * 0.56)
    R = (PUSH[2] - PUSH[0]) * SC * 0.5
    for k in range(8):
        a = np.radians(22.5 + 45 * k)
        ex, ey = pcx + (R + 26) * np.cos(a), pcy + (R + 26) * np.sin(a)
        d.line([(pcx, pcy), (ex, ey)], fill=INK, width=24)
        d.line([(pcx, pcy), (ex, ey)], fill=(176, 112, 60), width=16)
        d.ellipse([ex - 16, ey - 16, ex + 16, ey + 16], fill=(176, 112, 60), outline=INK, width=3)
    d.ellipse([pcx - R, pcy - R, pcx + R, pcy + R], outline=INK, width=30)
    d.ellipse([pcx - R + 4, pcy - R + 4, pcx + R - 4, pcy + R - 4], outline=(176, 112, 60), width=20)
    ax, ay = C(BET[0] + 30, 1588)
    d.line([(ax, ay - 30), (ax, ay + 26)], fill=BRASS, width=10)
    d.arc([ax - 30, ay - 10, ax + 30, ay + 34], 0, 180, fill=BRASS, width=10)
    d.ellipse([ax - 10, ay - 46, ax + 10, ay - 26], outline=BRASS, width=6)
    d.text(((bx0 + bx1) / 2, (by0 + by1) / 2), "EMPTY WINDOW\n(plain white,\nno content)", fill=(150, 150, 150), font=mpr.font(30), anchor="mm", align="center")
    im.save(os.path.join(OUT, "khung_than_may_hai_trinh.png"))
    to_m = lambda v: [round(v[0] / SC + REG[0], 1), round(v[1] / SC + REG[1], 1), round(v[2] / SC + REG[0], 1), round(v[3] / SC + REG[1], 1)]
    info = {"region": REG, "size": [CAN_W, CAN_H], "columns": [to_m(c) for c in cols], "rail": CAB["rail"], "bulbs_hint": len(bulbs) + 17,
            "wheel": [round(pcx / SC + REG[0], 1), round(pcy / SC + REG[1], 1), round(R / SC, 1)]}
    with open(os.path.join(OUT, "bo_cuc_hai_trinh.json"), "w", encoding="utf-8") as f:
        json.dump(info, f, ensure_ascii=False, indent=1)
    print("ok", info)


if __name__ == "__main__":
    main()

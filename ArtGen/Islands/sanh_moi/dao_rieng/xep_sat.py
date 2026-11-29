# Xếp sát 5 đảo vẽ lại tại chỗ (gen/<hệ>_2.png) về đúng bố cục bản đồ gốc (người dùng 2026-11-29: "giữ layout như ảnh gốc nhưng gen tách
# từng đảo ra rồi đặt chúng sát nhau, thậm chí đè lên nhau không sao, set layer trên dưới cho logic"). Chỉ ghi trong thư mục này, không
# ghi Assets.
# Mỗi đảo: ảnh GPT -> khung ảnh mẫu (mau/mau_<hệ>_v2.png, chỗ đặt ở mau/mau_meta.json) bằng ECC affine trên ảnh xám (mặt nạ = đảo cũ),
# khung mẫu -> ảnh đảo cũ sanh_dao_<hệ>.png (bỏ đệm, chia tỉ lệ thu) -> bản đồ world_map.png 2048 x 3592 (khung "rect" trong
# hub_map.json). Cắt nền biển (khối đất lớn nhất + viền bọt), ra:
#   cat_v2/<hệ>.png   : đảo trong suốt cắt sát, toạ độ bản đồ 2048 x 3592 ở cat_v2/xep.json (x, y góc trên trái, cỡ)
#   xem_xep_sat.jpg   : ghép trên biển theo lớp LAYER (sau -> trước), cạnh bản đồ cũ
#   xem_khop_<hệ>.jpg : soi khớp (đảo cũ | đảo mới đã khớp | chồng nét)
# py -3 -I xep_sat.py [hệ ...]
import json
import os
import sys

import cv2
import numpy as np
from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
ISL = os.path.join(ROOT, "Assets", "03 Art", "Islands")
OUT = os.path.join(HERE, "cat_v2")
MAP_W, MAP_H = 2048, 3592
LAYER = ["hoa", "kim", "tho", "moc", "thuy"]  # vẽ trước -> sau: đảo xa (trên) dưới, đảo gần (dưới màn) đè lên
FOAM = 12  # px bản đồ: bề dày viền bọt trắng + nước ven bờ của ảnh GPT sau khi khớp


def sea_mask(rgb):
    a = rgb.astype(np.int16)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    return (b > 185) & (g > 140) & (r < 150) & ((b - r) > 80)


def land_alpha(rgb):
    k3 = np.ones((3, 3), np.uint8)
    land = cv2.morphologyEx((~sea_mask(rgb)).astype(np.uint8), cv2.MORPH_OPEN, k3, iterations=2)
    n, lab, st, _ = cv2.connectedComponentsWithStats(land, connectivity=8)
    big = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
    cs, _ = cv2.findContours((lab == big).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    m = np.zeros(land.shape, np.uint8)
    cv2.drawContours(m, cs, -1, 255, thickness=cv2.FILLED)
    m = cv2.dilate(m, k3, iterations=1)
    return cv2.GaussianBlur(m, (3, 3), 0)  # mép mềm 1 px


def ecc(dst_gray, src_gray, mask, s=0.5):
    """Ma trận affine 2x3 đưa ảnh src về dst (cỡ thật), tính trên ảnh thu s."""
    d = cv2.resize(dst_gray, None, fx=s, fy=s, interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    r = cv2.resize(src_gray, (d.shape[1], d.shape[0]), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    m = cv2.resize(mask, (d.shape[1], d.shape[0]), interpolation=cv2.INTER_NEAREST)
    d, r = cv2.GaussianBlur(d, (7, 7), 0), cv2.GaussianBlur(r, (7, 7), 0)
    warp = np.eye(2, 3, dtype=np.float32)
    try:
        cc, warp = cv2.findTransformECC(d, r, warp, cv2.MOTION_AFFINE,
                                        (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 300, 1e-6), m, 5)
    except cv2.error as e:
        print("  ECC lỗi, giữ nguyên:", str(e).splitlines()[-1][:80])
        cc = 0.0
    warp[:, 2] /= s
    return warp, cc


def to3(m):
    return np.vstack([m, [0, 0, 1]])


def place(zone, hub, meta):
    gen = np.asarray(Image.open(os.path.join(HERE, "gen", f"{zone}_2.png")).convert("RGB"))
    mm = meta[f"mau_{zone}_v2"]
    FW, FH = mm["frame"]
    mau = np.asarray(Image.open(os.path.join(HERE, "mau", f"mau_{zone}_v2.png")).convert("RGB"))
    old = Image.open(os.path.join(ISL, f"sanh_dao_{zone}.png")).convert("RGBA")
    # mặt nạ đảo cũ trong khung mẫu
    om = np.zeros((FH, FW), np.uint8)
    oa = np.asarray(old.resize(tuple(mm["size"]), Image.LANCZOS))[..., 3]
    x0, y0 = mm["at"]
    om[y0:y0 + oa.shape[0], x0:x0 + oa.shape[1]] = (oa > 128) * 255
    om = cv2.erode(om, np.ones((9, 9), np.uint8))  # bỏ mép cắt, chỉ lấy lòng đảo
    # ảnh GPT cùng khung mẫu: thu về cỡ khung rồi ECC
    f = gen.shape[1] / FW
    g_small = cv2.resize(gen, (FW, FH), interpolation=cv2.INTER_AREA)
    warp, cc = ecc(cv2.cvtColor(mau, cv2.COLOR_RGB2GRAY), cv2.cvtColor(g_small, cv2.COLOR_RGB2GRAY), om)
    # gen (px thật) -> khung mẫu: thu 1/f rồi warp (ECC trả map dst->src: x_src = W x_dst) -> nghịch đảo
    gen2frame = np.linalg.inv(to3(warp)) @ np.diag([1 / f, 1 / f, 1])
    k = mm["scale"]
    rect = next(i["rect"] for i in hub["islands"] if i["zone"] == zone)
    ox, oy = rect[0] * MAP_W, rect[1] * MAP_H
    frame2map = np.array([[1 / k, 0, ox - x0 / k], [0, 1 / k, oy - y0 / k], [0, 0, 1]])
    T = frame2map @ gen2frame
    alpha = land_alpha(gen)
    rgba = np.dstack([gen, alpha])
    warped = cv2.warpAffine(rgba, T[:2], (MAP_W, MAP_H), flags=cv2.INTER_AREA if T[0, 0] < 1 else cv2.INTER_LINEAR,
                            borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    ys, xs = np.where(warped[..., 3] > 0)
    bx = (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1)
    piece = Image.fromarray(warped).crop(bx)
    os.makedirs(OUT, exist_ok=True)
    piece.save(os.path.join(OUT, f"{zone}.png"))
    print(f"{zone}: ECC {cc:.3f}, tỉ lệ {np.sqrt(abs(np.linalg.det(T[:2, :2]))):.3f}, đảo {piece.size} tại {bx[:2]}")
    # soi khớp: đảo cũ, đảo mới, chồng nét
    oldmap = Image.new("RGBA", (MAP_W, MAP_H))
    oldmap.paste(old, (round(ox), round(oy)))
    cx0, cy0, cx1, cy1 = (max(0, round(ox) - 60), max(0, round(oy) - 60),
                          min(MAP_W, round(ox) + old.width + 60), min(MAP_H, round(oy) + old.height + 60))
    a = oldmap.crop((cx0, cy0, cx1, cy1))
    b = Image.fromarray(warped).crop((cx0, cy0, cx1, cy1))
    bg = Image.new("RGBA", a.size, (6, 222, 252, 255))
    A, B = bg.copy(), bg.copy()
    A.alpha_composite(a)
    B.alpha_composite(b)
    C = Image.blend(A, B, 0.5)
    sheet = Image.new("RGB", (a.width * 3 + 20, a.height), (255, 255, 255))
    for i, im in enumerate((A, B, C)):
        sheet.paste(im.convert("RGB"), (i * (a.width + 10), 0))
    sheet.thumbnail((2400, 1200))
    sheet.save(os.path.join(HERE, f"xem_khop_{zone}.jpg"), quality=85)
    return {"x": bx[0], "y": bx[1], "w": piece.width, "h": piece.height, "ecc": round(float(cc), 4)}


def main(zones):
    hub = json.load(open(os.path.join(ISL, "hub_map.json"), encoding="utf-8"))
    meta = json.load(open(os.path.join(HERE, "mau", "mau_meta.json"), encoding="utf-8"))
    jp = os.path.join(OUT, "xep.json")
    xep = json.load(open(jp, encoding="utf-8")) if os.path.exists(jp) else {}
    for z in zones:
        xep[z] = place(z, hub, meta)
    json.dump(xep, open(jp, "w", encoding="utf-8"), indent=1)
    # ghép theo lớp trên biển, cạnh bản đồ cũ
    sea = Image.open(os.path.join(ISL, "sanh_bien.png")).convert("RGBA")
    can = Image.new("RGBA", (MAP_W, MAP_H))
    for y in range(0, MAP_H, sea.height):
        for x in range(0, MAP_W, sea.width):
            can.paste(sea, (x, y))
    # viền bọt trắng của đảo trên chỉ giữ ở chỗ giáp biển: dải mép FOAM px nằm trên đất của đảo dưới thì xén (ra cat_v2/<hệ>_xep.png)
    landcov = np.zeros((MAP_H, MAP_W), np.uint8)
    for z in LAYER:
        if z not in xep:
            continue
        p = xep[z]
        im = np.asarray(Image.open(os.path.join(OUT, f"{z}.png")).convert("RGBA")).copy()
        a = im[..., 3]
        inner = cv2.erode((a > 128).astype(np.uint8), np.ones((2 * FOAM + 1, 2 * FOAM + 1), np.uint8))
        under = landcov[p["y"]:p["y"] + p["h"], p["x"]:p["x"] + p["w"]] > 0
        band = (a > 0) & (inner == 0) & under
        a2 = a.copy()
        a2[band] = 0
        a2 = np.where(under & (inner == 0), cv2.GaussianBlur(a2, (5, 5), 0), a2)  # mép xén mềm
        im[..., 3] = a2
        Image.fromarray(im).save(os.path.join(OUT, f"{z}_xep.png"))
        can.alpha_composite(Image.fromarray(im), (p["x"], p["y"]))
        landcov[p["y"]:p["y"] + p["h"], p["x"]:p["x"] + p["w"]] |= (a > 128).astype(np.uint8)
    can.convert("RGB").save(os.path.join(HERE, "xep_sat_full.jpg"), quality=90)
    old = Image.open(os.path.join(ISL, "world_map.png")).convert("RGB")
    both = Image.new("RGB", (MAP_W * 2 + 40, MAP_H), (255, 255, 255))
    both.paste(old, (0, 0))
    both.paste(can.convert("RGB"), (MAP_W + 40, 0))
    both.thumbnail((2000, 1800))
    both.save(os.path.join(HERE, "xem_xep_sat.jpg"), quality=88)


if __name__ == "__main__":
    main(sys.argv[1:] or LAYER)

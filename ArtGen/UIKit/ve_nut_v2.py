# Vẽ sprite nút bộ UI mới (người dùng duyệt trên web Web/sakuga_kit, 2026-12-02) ra Assets/03 Art/Baked/Sketch2.
# Mã hoá kênh như sprite sk_ cũ (shader UIInkBoil, _Encoded = 1): R = độ sáng phần tô, G = mực, B = vùng gạch sáp (1 vệt sáng, 0 không),
# A = độ phủ. Màu tô lấy từ màu Image nên một sprite dùng cho mọi màu vai trò.
# Quy chuẩn:
#   - viền mực 6 đơn vị với MỌI cỡ (sprite vẽ 1 px = 1 đơn vị, Image đặt pixelsPerUnitMultiplier = 1);
#   - bo góc ~30 % chiều cao, 4 góc lệch nhẹ cho ra nét vẽ tay;
#   - khối BÁM THEO CẠNH CONG: là chính hình mặt dời lên kh, phần lộ ra ở đáy dày nhất giữa đáy rồi mỏng dần theo góc bo; nút tròn thành
#     trăng khuyết; khối tối 22 % (R = 0,78), không vân sáp;
#   - bản "nhan" (đang đè): không khối, mặt phủ kín (chữ tụt xuống kh do SketchButton làm);
#   - nút tròn không vành giấy.
# Ra: sk_Nut2_<cỡ>.png, sk_Nut2_<cỡ>_Nhan.png (9 mảnh, viền ghi trong nut_v2.json), sk_Tron2_<cỡ>.png, sk_Tron2_<cỡ>_Nhan.png.
# Chạy: py -3 -I ve_nut_v2.py  (thêm --xem để ghép tờ xem trước ArtGen/UIKit/out/nut_v2_xem.png)
import json, os, sys
import numpy as np
from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(ROOT, "Assets", "03 Art", "Baked", "Sketch2")
SS = 4          # vẽ gấp 4 rồi thu lại cho mép mịn
VIEN = 6        # viền mực, đơn vị UI
TOI = 0.78      # độ sáng khối (mặt tối 22 %)

# cỡ: cao, bo góc, khối (khớp Web/sakuga_kit/nut/nut.js)
CO = {"To": (128, 38, 12), "Vua": (100, 30, 10), "Nho": (76, 23, 8), "Ti": (60, 18, 6)}
LECH = (1.0, 0.92, 1.0, 1.06)   # bo 4 góc: trên trái, trên phải, dưới phải, dưới trái


def rrect(w, h, x0, y0, x1, y1, radii):
    """mặt nạ (h, w) bool của hình chữ nhật bo góc [x0, x1) × [y0, y1), bán kính từng góc (tl, tr, br, bl), toạ độ tâm điểm ảnh"""
    ys, xs = np.mgrid[0:h, 0:w].astype(np.float32) + 0.5
    m = (xs >= x0) & (xs < x1) & (ys >= y0) & (ys < y1)
    tl, tr, br, bl = radii
    for r, cx, cy, sx, sy in ((tl, x0 + tl, y0 + tl, -1, -1), (tr, x1 - tr, y0 + tr, 1, -1), (br, x1 - br, y1 - br, 1, 1), (bl, x0 + bl, y1 - bl, -1, 1)):
        if r <= 0:
            continue
        vung = ((xs - cx) * sx > 0) & ((ys - cy) * sy > 0)
        m &= ~(vung & ((xs - cx) ** 2 + (ys - cy) ** 2 > r * r))
    return m


def circle(w, h, cx, cy, r):
    ys, xs = np.mgrid[0:h, 0:w].astype(np.float32) + 0.5
    return (xs - cx) ** 2 + (ys - cy) ** 2 <= r * r


def ma_hoa(ngoai, trong, mat, W, H):
    """ngoai: cả nút; trong: lòng trong viền; mat: phần mặt (lòng trừ khối). Trả ảnh RGBA đã thu về cỡ thật."""
    A = ngoai.astype(np.float32)
    G = (ngoai & ~trong).astype(np.float32)                 # mực
    R = np.where(mat, 1.0, np.where(trong, TOI, 1.0)).astype(np.float32)
    img = np.stack([R, G, np.zeros_like(R), A], -1)
    # thu nhỏ: trung bình khối SS × SS (R, G theo trọng số độ phủ để mép không xỉn)
    def thu(a):
        return a.reshape(H, SS, W, SS).mean(axis=(1, 3))
    a = thu(A)
    r = np.where(a > 0, thu(R * A) / np.maximum(a, 1e-6), 1)
    g = np.where(a > 0, thu(G * A) / np.maximum(a, 1e-6), 1)
    b = (thu(mat.astype(np.float32)) > 0.5).astype(np.float32)   # vân sáp chỉ ở mặt (ngưỡng, tránh dải vân tối ở mép khối)
    out = np.stack([r, g, b, a], -1)
    return Image.fromarray((np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA")


def nut_chu_nhat(h, r, kh, nhan):
    radii = [r * k for k in LECH]
    l = max(radii[0], radii[3]) + VIEN
    rt = max(radii[1], radii[2]) + VIEN
    top = max(radii[0], radii[1]) + VIEN
    bot = max(radii[2], radii[3]) + VIEN + kh
    W, H = int(round(l + rt + 4)), int(round(top + bot + 4))
    w, hh = W * SS, H * SS
    ngoai = rrect(w, hh, 0, 0, w, hh, [x * SS for x in radii])
    v = VIEN * SS
    ri = [max(0, x - VIEN) * SS for x in radii]
    trong = rrect(w, hh, v, v, w - v, hh - v, ri)
    mat = trong if nhan else rrect(w, hh, v, v, w - v, hh - v - kh * SS, ri)
    img = ma_hoa(ngoai, trong, mat, W, H)
    vien = {"l": int(np.ceil(l)), "r": int(np.ceil(rt)), "t": int(np.ceil(top)), "b": int(np.ceil(bot))}
    return img, vien


def nut_tron(d, kh, nhan):
    W = H = d
    w = d * SS
    c = w / 2
    ngoai = circle(w, w, c, c, c)
    ri = c - VIEN * SS
    trong = circle(w, w, c, c, ri)
    mat = trong if nhan else trong & circle(w, w, c, c - kh * SS, ri)
    return ma_hoa(ngoai, trong, mat, W, H)


def main():
    os.makedirs(OUT, exist_ok=True)
    meta = {"vien_muc": VIEN, "co": {}}
    for ten, (h, r, kh) in CO.items():
        for nhan in (False, True):
            img, vien = nut_chu_nhat(h, r, kh, nhan)
            img.save(os.path.join(OUT, "sk_Nut2_%s%s.png" % (ten, "_Nhan" if nhan else "")))
            img = nut_tron(h, kh, nhan)
            img.save(os.path.join(OUT, "sk_Tron2_%s%s.png" % (ten, "_Nhan" if nhan else "")))
        meta["co"][ten] = {"cao": h, "bo": r, "khoi": kh, "vien9": vien}
    json.dump(meta, open(os.path.join(OUT, "nut_v2.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("đã vẽ", len(CO) * 4, "sprite vào", OUT)
    print(json.dumps(meta["co"], ensure_ascii=False))
    if "--xem" in sys.argv:
        xem()


def xem():
    """tờ xem trước: giải mã như shader (tô xanh lá có vân sáp, mực nâu) ở đúng cỡ dùng"""
    ink = np.array([0x2b, 0x21, 0x18], np.float32) / 255
    fill = np.array([0x6c, 0xbf, 0x4f], np.float32) / 255
    tiles = []
    for ten, (h, r, kh) in CO.items():
        for f in ("sk_Nut2_%s", "sk_Nut2_%s_Nhan", "sk_Tron2_%s", "sk_Tron2_%s_Nhan"):
            im = np.asarray(Image.open(os.path.join(OUT, (f % ten) + ".png")), np.float32) / 255
            if f.startswith("sk_Nut2"):   # kéo 9 mảnh ra rộng 2,2 lần cao
                vien = json.load(open(os.path.join(OUT, "nut_v2.json"), encoding="utf-8"))["co"][ten]["vien9"]
                W = int(h * 2.2); Hh = im.shape[0]
                left, right = im[:, :vien["l"]], im[:, -vien["r"]:]
                mid = np.repeat(im[:, vien["l"]:vien["l"] + 1], W - vien["l"] - vien["r"], axis=1)
                im = np.concatenate([left, mid, right], 1)
                top, bot = im[:vien["t"]], im[-vien["b"]:]
                midv = np.repeat(im[vien["t"]:vien["t"] + 1], max(0, h - vien["t"] - vien["b"]), axis=0)
                im = np.concatenate([top, midv, bot], 0)
            hh, ww = im.shape[:2]
            ys, xs = np.mgrid[0:hh, 0:ww]
            s = ((xs * 0.574 - ys * 0.819) / 18.0) % 1.0
            light = np.where(im[..., 2] > 0.75, (s < 0.33) * 0.22, 0)[..., None]
            c = fill * im[..., :1]
            c = c * (1 - light) + light
            c = c * (1 - im[..., 1:2]) + ink * im[..., 1:2]
            bg = np.array([1, 0.98, 0.94], np.float32)
            a = im[..., 3:4]
            tiles.append(np.clip(c * a + bg * (1 - a), 0, 1))
    pad = 20
    Wt = sum(t.shape[1] for t in tiles[:4]) + pad * 5
    rows = [tiles[i:i + 4] for i in range(0, len(tiles), 4)]
    Ht = sum(max(t.shape[0] for t in row) for row in rows) + pad * (len(rows) + 1)
    sheet = np.ones((Ht, Wt, 3), np.float32) * np.array([1, 0.98, 0.94], np.float32)
    y = pad
    for row in rows:
        x = pad
        for t in row:
            sheet[y:y + t.shape[0], x:x + t.shape[1]] = t
            x += t.shape[1] + pad
        y += max(t.shape[0] for t in row) + pad
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    p = os.path.join(HERE, "out", "nut_v2_xem.png")
    Image.fromarray((sheet * 255).astype(np.uint8)).resize((Wt * 2, Ht * 2), Image.NEAREST).save(p)
    print("tờ xem:", p)


if __name__ == "__main__":
    main()

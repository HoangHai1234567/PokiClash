# Ô cột nền trơn cho popup nhiều bậc / theo ngày (người dùng 2026-11-27: "làm màu trơn rồi trang trí hoa văn nhẹ nhàng thôi"): như o_nen của
# ve_ui.py (viền mực rung, tô chì) nhưng bỏ caro thoi để màu trơn, hoa văn do lớp hoa_van.png lo. Tấm xám để game tô màu.
# - o_tron_nut.png: có dải mực đáy cho nút giá (viền 9 mảnh 34,104,34,34 như o_nen);
# - o_tron.png: không dải đáy (ô ngày của Quà Nhập Môn; viền 34).
# - vien_o_chuoi.png (2026-11-30, người dùng: "các ô outline chưa đẹp và chưa nổi bật"): khung ô Chuỗi Quà, đặt đè ô chìa ra ngoài 8 px:
#   viền mực tay ngoài + dải giấy trắng dày 14 (code tô màu nhạt theo ô, ô tới lượt vàng) + nét mực mảnh trong; lòng trong suốt;
#   viền 9 mảnh 44 (ô cỡ ~300×300–400 nên gần 1:1).
# Chạy: py -3 -I ArtGen/Shop/v3/ve_o_tron.py [tên…] [--assets]  → out/ hoặc Assets/03 Art/Shop/v3/.
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageChops, ImageDraw  # noqa: E402

import ve_ui as v  # noqa: E402


def plain_tile(name, w=276, h=420, r=24, line=6, strip=0):
    S = v.SS
    path = v.rr_path(line / 2 + 1.5, line / 2 + 1.5, w - line / 2 - 1.5, h - line / 2 - 1.5, r - line / 2)
    ring, shape = v.hand_stroke(w, h, path, line, 61 if strip else 63)
    lum = v.tex_fill(w, h, 23, spacing=8, drop=(5, 12))
    base = v.gray_rgba(lum, shape)
    if strip:
        wob = v.Wobble(67, 2.0)
        pts = [(0, h * S)] + [(x * S, (h - strip + wob(x)) * S) for x in range(0, w + 1, 3)] + [(w * S, h * S)]
        sm = Image.new("L", (w * S, h * S), 0)
        ImageDraw.Draw(sm).polygon(pts, fill=255)
        base.alpha_composite(v.ink_layer(ImageChops.multiply(sm, shape)))
    base.alpha_composite(v.ink_layer(ring))
    v.finish(base, w, h, name)


def chain_frame(name="vien_o_chuoi", w=320, h=400, r=32, line=7, band=14):
    path = v.rr_path(line / 2 + 1.5, line / 2 + 1.5, w - line / 2 - 1.5, h - line / 2 - 1.5, r - line / 2)
    ring, shape = v.hand_stroke(w, h, path, line, 401)
    ins = line + 1.5 + band
    ipath = v.rr_path(ins, ins, w - ins, h - ins, r - band - line * 0.6)
    iring, ishape = v.hand_stroke(w, h, ipath, 3.4, 403, wob=0.7, var=0.18, double=False)
    white = ImageChops.subtract(shape, ishape)
    wl = v.tex_fill(w, h, 405, level=255, spacing=6, drop=(4, 10), grain_amp=4)
    im = Image.merge("RGBA", (wl, wl, wl, white))
    im.alpha_composite(v.ink_layer(iring))
    im.alpha_composite(v.ink_layer(ring))
    v.finish(im, w, h, name)


if __name__ == "__main__":
    only = [a for a in sys.argv[1:] if not a.startswith("--")]
    jobs = {"o_tron_nut": lambda: plain_tile("o_tron_nut", strip=100), "o_tron": lambda: plain_tile("o_tron"), "vien_o_chuoi": chain_frame}
    for k, f in jobs.items():
        if not only or k in only:
            f()

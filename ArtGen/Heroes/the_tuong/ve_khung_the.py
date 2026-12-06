# -*- coding: utf-8 -*-
"""Khung thẻ màn Tướng (HeroTile) nét mực DÀY ĐỀU (người dùng 2026-12-06: "line ngoài hơi mỏng, zoom to thì chỗ dày chỗ mỏng, cần đều
hơn và dày đều nhau"). Thẻ cũ dùng sk_Panel 128 px (nét ~6 px, góc lệch có chỗ phình 14-22 px và chỗ gãy) cho cả khung ngoài lẫn giấy
lót; đường đen quanh ảnh thẻ là nét giấy lót (sk_Panel x1,3) cộng Outline 2,5 px.

Hai sprite màu thường (vật liệu Plain: ảnh nhân màu Image), vẽ bằng khoảng cách tới hình chữ nhật bo góc nên nét dày đúng từng điểm,
không rung: ruột trắng (game nhân màu độ hiếm / màu giấy), mực Theme.Ink #2b2118. KHÔNG dùng sprite mã hoá kênh sk_* (shader UIInkBoil):
mực _PokiInk của bộ Kit hiện ra (114,101,86) nâu xám nhạt (đo trong game 2026-12-06, khớp #2b2118 bị đổi gamma thêm một lần), chính là
nét "mỏng, nhạt" người dùng chê; ảnh thường cho mực sẫm như đường viền quanh ảnh thẻ. Ảnh 2 px / đơn vị UI (PPU 200, 9-slice viền 104).

    py -3 -I ArtGen/Heroes/the_tuong/ve_khung_the.py [--game] [--goc deu|lech] [--net 10] [--xem]
      mặc định ghi vào ArtGen/Heroes/the_tuong/khung/ (nháp); --game ghi vào Assets/03 Art/Baked/Sketch/TheKhung.png, TheGiay.png
      (thư mục ảnh nướng: ArtPostprocessor không ép nén ASTC làm bết mép nét; tên không có sk_ nên Theme.SetSprite chọn vật liệu Plain).
      Chưa có .meta thì chép từ sk_Panel.png.meta (không nén, không mipmap) đổi sang sRGB, guid mới, PPU 200, viền 9-slice 104. HeroTile
      giữ hai sprite trong trường frameArt / paperArt của prefab Items/TheTuong (menu "PokiClash/Prefab/Hộp thoại và màn/Màn Tướng: khung
      thẻ nét đều").
      --xem: dựng tờ so sánh cũ / mới (thẻ Hiếm, ảnh hai_long_2) ở cỡ phóng 2x vào khung/so_sanh.png
"""
import os
import re
import sys
import uuid

import numpy as np
from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
ART = os.path.join(PROJ, "Assets", "03 Art", "HeroCards", "Resources", "HeroCards")   # ảnh thẻ (cho tờ so sánh)
DRAFT = os.path.join(HERE, "khung")
SK = os.path.join(PROJ, "Assets", "03 Art", "Baked", "Sketch")

PX = 2            # px ảnh trên một đơn vị UI
SIZE = 128        # cạnh sprite (đơn vị UI), như sk_Panel
BORDER = 52       # viền 9-slice (đơn vị UI), như sk_Panel
INK = np.array([0x2b, 0x21, 0x18], float)   # Theme.Ink

# khung ngoài: lề trong suốt 4 (như sk_Panel, quầng UIEdgeGlow canh theo), nét NET, góc bo
FRAME = dict(margin=4, radius_deu=22, radius_lech=(30, 16, 30, 16))  # lệch: trên trái, trên phải, dưới phải, dưới trái
# giấy lót: lề 2, nét 5 (đường mực quanh ảnh thẻ), góc bo nhỏ
PAPER = dict(margin=2, ink=5, radius=10)


def sdf_round_rect(n, margin, radii):
    """Khoảng cách có dấu (đơn vị UI, âm = trong hình) tới hình chữ nhật bo góc, lưới n x n px, mỗi px 1/PX đơn vị.
    radii: (trên trái, trên phải, dưới phải, dưới trái), trục y ảnh hướng xuống."""
    c = (np.arange(n) + 0.5) / PX
    x, y = np.meshgrid(c, c)
    lo, hi = margin, SIZE - margin
    cx, cy = (lo + hi) / 2, (lo + hi) / 2
    hw = (hi - lo) / 2
    tl, tr, br, bl = radii
    r = np.where(x < cx, np.where(y < cy, tl, bl), np.where(y < cy, tr, br)).astype(float)
    qx = np.abs(x - cx) - (hw - r)
    qy = np.abs(y - cy) - (hw - r)
    out = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0))
    inside = np.minimum(np.maximum(qx, qy), 0)
    return out + inside - r


def encode(sdf, ink_w):
    """sdf -> RGBA mã hoá kênh; khử răng cưa 1 px ảnh ở cả mép ngoài lẫn mép trong nét."""
    aa = 1.0 / PX
    a = np.clip(0.5 - sdf / aa, 0, 1)                      # độ phủ hình
    g = np.clip(0.5 + (sdf + ink_w) / aa, 0, 1)            # mực: từ mép ngoài vào ink_w
    rgba = np.zeros(sdf.shape + (4,), np.uint8)
    rgba[..., 0] = 255
    rgba[..., 1] = np.round(g * 255)
    rgba[..., 2] = 0
    rgba[..., 3] = np.round(a * 255)
    return rgba


def plain(rgba):
    """ảnh mã hoá kênh -> ảnh màu thường: ruột trắng, mực INK, độ phủ giữ nguyên"""
    a = rgba.astype(float) / 255
    g = a[..., 1:2]
    col = 255 * (1 - g) + INK[None, None, :] * g
    return np.dstack([col, a[..., 3:4] * 255]).round().clip(0, 255).astype(np.uint8)


def make(goc, net):
    n = SIZE * PX
    radii = (FRAME["radius_deu"],) * 4 if goc == "deu" else FRAME["radius_lech"]
    frame = encode(sdf_round_rect(n, FRAME["margin"], radii), net)
    paper = encode(sdf_round_rect(n, PAPER["margin"], (PAPER["radius"],) * 4), PAPER["ink"])
    return Image.fromarray(frame, "RGBA"), Image.fromarray(paper, "RGBA")


# ---------- xem thử: dựng thẻ như HeroTile (9-slice, tô màu như shader UIInkBoil) ----------

def decode(sprite, tint):
    a = np.asarray(sprite).astype(float) / 255
    fill = np.array(tint, float)[None, None, :] * a[..., 0:1]
    col = fill * (1 - a[..., 1:2]) + INK[None, None, :] * a[..., 1:2]
    return np.dstack([col, a[..., 3:4] * 255]).clip(0, 255).astype(np.uint8)


def nine(img, border_src, w, h, border_dst):
    """9-slice: img (RGBA array), viền nguồn border_src px, đích w x h px, viền đích border_dst px."""
    src = Image.fromarray(img, "RGBA")
    sw, sh = src.size
    b, d = border_src, int(round(border_dst))
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    xs = [(0, b, 0, d), (b, sw - b, d, w - d), (sw - b, sw, w - d, w)]
    ys = [(0, b, 0, d), (b, sh - b, d, h - d), (sh - b, sh, h - d, h)]
    for y0, y1, Y0, Y1 in ys:
        for x0, x1, X0, X1 in xs:
            if X1 > X0 and Y1 > Y0:
                out.paste(src.crop((x0, y0, x1, y1)).resize((X1 - X0, Y1 - Y0), Image.LANCZOS), (X0, Y0))
    return out


def card(frame_spr, frame_b, paper_spr, paper_b, frame_edge, art, z=2.0, outline=2.5):
    """Thẻ Hiếm 308 x 412 đơn vị, phóng z px / đơn vị. frame_b, paper_b: (viền 9-slice px ảnh nguồn, viền hiện ra theo đơn vị UI)."""
    W, H = 308, 412
    w, h = int(W * z), int(H * z)
    blue, cream = (0x3d, 0x7b, 0xe0), (0xff, 0xf6, 0xe0)
    out = Image.new("RGBA", (w + 40, h + 40), (236, 228, 214, 255))
    fr = nine(decode(frame_spr, blue), frame_b[0], w, h, frame_b[1] * z)
    out.alpha_composite(fr, (20, 20))
    inset = 10 + frame_edge                         # Theme.RarityInset(Hiếm, 1, edge) = 10 + edge
    pw, ph = int((W - 2 * inset) * z), int((H - 2 * inset) * z)
    pa = nine(decode(paper_spr, cream), paper_b[0], pw, ph, paper_b[1] * z)
    out.alpha_composite(pa, (20 + int(inset * z), 20 + int(inset * z)))
    pad = 7                                          # HeroTile.ArtPad
    ax, ay = 20 + int((inset + pad) * z), 20 + int((inset + pad) * z)
    aw, ah = int((W - 2 * (inset + pad)) * z), int((H - 2 * (inset + pad)) * z)
    if outline:
        o = int(round(outline * z))
        dark = Image.new("RGBA", (aw + 2 * o, ah + 2 * o), tuple(INK.astype(int)) + (255,))
        out.alpha_composite(dark, (ax - o, ay - o))
    src = Image.open(art).convert("RGBA")
    k = max(aw / src.width, ah / src.height)
    s = src.resize((int(src.width * k + 1), int(src.height * k + 1)), Image.LANCZOS)
    top = int((s.height - ah) * (1 - 0.65))
    out.alpha_composite(s.crop((0, top, aw, top + ah)) if s.width >= aw else s, (ax, ay))
    return out


def preview(frames):
    art = os.path.join(ART, "hai_long_2.png")
    old = Image.open(os.path.join(SK, "sk_Panel.png"))
    cols = [("CU: sk_Panel", card(old, (BORDER, BORDER), old, (BORDER, BORDER / 1.3), 7, art))]  # giấy: hệ số 9-slice 1,3
    for name, fr, pa, net in frames:
        edge = FRAME["margin"] + net - PAPER["margin"]     # lề + nét khung - lề giấy
        cols.append((name, card(fr, (BORDER * PX, BORDER), pa, (BORDER * PX, BORDER), edge, art, outline=0)))
    W = sum(c.width for _, c in cols) + 20 * (len(cols) - 1)
    sheet = Image.new("RGBA", (W, cols[0][1].height), (255, 255, 255, 255))
    x = 0
    for _, c in cols:
        sheet.alpha_composite(c, (x, 0))
        x += c.width + 20
    os.makedirs(DRAFT, exist_ok=True)
    p = os.path.join(DRAFT, "so_sanh.png")
    sheet.convert("RGB").save(p)
    # góc trên trái phóng 4x để soi độ đều của nét
    crops = [c.crop((0, 0, 200, 200)).resize((400, 400), Image.NEAREST) for _, c in cols]
    z = Image.new("RGB", (420 * len(crops), 400), (255, 255, 255))
    for i, c in enumerate(crops):
        z.paste(c.convert("RGB"), (i * 420, 0))
    z.save(os.path.join(DRAFT, "so_sanh_goc.png"))
    print("xem:", p, "|", " / ".join(n for n, _ in cols))


def write_meta(png):
    meta = png + ".meta"
    if os.path.exists(meta):
        return
    src = open(os.path.join(SK, "sk_Panel.png.meta"), encoding="utf-8").read()
    src = re.sub(r"guid: [0-9a-f]{32}", "guid: " + uuid.uuid4().hex, src, count=1)
    src = re.sub(r"spriteID: [0-9a-f]{32}", "spriteID: " + uuid.uuid4().hex, src, count=1)
    src = re.sub(r"spritePixelsToUnits: [0-9.]+", f"spritePixelsToUnits: {100 * PX}", src)
    src = src.replace("sRGBTexture: 0", "sRGBTexture: 1")
    b = BORDER * PX
    src = re.sub(r"spriteBorder: \{[^}]*\}", f"spriteBorder: {{x: {b}, y: {b}, z: {b}, w: {b}}}", src)
    open(meta, "w", encoding="utf-8", newline="\n").write(src)


def main(args):
    goc = args[args.index("--goc") + 1] if "--goc" in args else "deu"
    net = float(args[args.index("--net") + 1]) if "--net" in args else 10
    game = "--game" in args
    out = SK if game else DRAFT
    os.makedirs(out, exist_ok=True)
    fr, pa = make(goc, net)
    names = ("TheKhung.png", "TheGiay.png") if game else ("_khung.png", "_khung_giay.png")
    for img, n in zip((fr, pa), names):
        Image.fromarray(plain(np.asarray(img)), "RGBA").save(os.path.join(out, n))
        if game:
            write_meta(os.path.join(out, n))
    print(f"ghi {out}: {names[0]} ({goc}, nét {net}), {names[1]} (nét {PAPER['ink']}), {fr.size[0]} px, PPU {100 * PX}, viền 9-slice {BORDER * PX}")
    if "--xem" in args:
        frames = []
        for g, nt in (("deu", 10), ("lech", 10), ("deu", 8)):
            f, p = make(g, nt)
            frames.append((f"MOI: goc {g}, net {nt:g}", f, p, nt))
        preview(frames)


if __name__ == "__main__":
    main(sys.argv[1:])

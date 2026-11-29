# -*- coding: utf-8 -*-
"""Icon ô lát màn Nhà cho khay Lát ô (người dùng 2026-11-29: "tiện gen thêm icon cho các ô lát đi").

    py -3 -I ArtGen/Home/icons/build_tile_icons.py         dựng ảnh mẫu + file prompt icons_C.txt
    py -3 -I ArtGen/Home/icons/build_tile_icons.py cat     cắt tai_ve/icons_C.png -> Assets/03 Art/Home/icons/icon_home_tile_<mã>.png

Tờ C (3 x 2, 3:2): Cỏ (xoá ô), Đất, Cát, Đường đá, Nước; ô 6 để trống. Mỗi icon là một miếng ô lát hình thoi nhìn 3/4 như trên bản đồ,
cùng nét với icon công trình (tờ A). Sau khi cắt: Unity "PokiClash/Dựng lại danh mục ảnh" -> App.Art.Icon("home_tile_<mã>").
"""
import os
import sys

from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_icons as bi  # noqa: E402  (lưới, tách nền trắng, đường dẫn chung)

C = [
    ("grass", "GRASS tile: a diamond-shaped patch of fresh green lawn with short grass strokes, two tiny white flowers and a small tuft"),
    ("dirt", "DIRT tile: a diamond-shaped patch of packed brown earth path with small darker speckles and two little pebbles"),
    ("sand", "SAND tile: a diamond-shaped patch of pale golden beach sand with fine dots, a tiny seashell and a soft ripple line"),
    ("stone", "STONE PATH tile: a diamond-shaped patch of grey rounded cobblestones fitted together, light grey stones with dark ink outlines"),
    ("water", "WATER tile: a diamond-shaped patch of clear blue water with white ripple curls, a thin brown earth bank along its two front edges"),
]


def build():
    os.makedirs(bi.REFS, exist_ok=True)
    os.makedirs(bi.TAI, exist_ok=True)
    look = os.path.join(bi.REFS, "tiles_look.png")
    src = Image.open(os.path.normpath(os.path.join(HERE, "..", "tiles", "preview_tiles.png"))).convert("RGB")
    src.crop((290, 280, 1210, 800)).save(look)  # bốn loại ô lát trên cỏ, như trong game
    grid = os.path.join(bi.REFS, "grid_3x2.png")
    bi.grid(grid, 3, 2, 1536, 1024)
    icons_a = os.path.join(bi.TAI, "icons_A.png")
    save = os.path.join(bi.TAI, "icons_C.png")
    items = "\n".join(f"{i + 1}. {t}" for i, (_, t) in enumerate(C))
    prompt = f"""image 1 = {bi.STYLE}: drawing style (hand-drawn ink + coloured pencil + crayon)
image 2 = {icons_a}: existing building icons of the same game: match their outline weight, colouring and 3/4 isometric angle exactly
image 3 = {look}: how the floor tiles look on the game map (blue water, brown dirt path, pale sand, grey cobblestones, on green grass)
image 4 = {grid}: numbered 3 x 2 grid, one icon per cell
SAVE: {save} (if the name exists add _2, _3...; do not edit, move or delete any other file)
Magnific: gpt-2-6, 1k, quality high, 3:2

A 1536 x 1024 sheet of 5 game icons for the floor tiles of a cozy island base-building mobile game, laid out exactly on the
3 x 2 grid of image 4 (left to right, top to bottom), one icon per cell; cell 6 stays empty white.
Each icon is ONE small floor-tile swatch: a flat diamond (rhombus) seen from the same 3/4 isometric angle as the icons in image 2,
about twice as wide as it is tall, with a thin earth edge showing on its two front sides so it reads as a little slab, centred in its cell,
filling about 75 % of the cell width, chunky and simple so it reads clearly at 64 px. Colours and materials as in image 3.
Drawn like image 1 and image 2: thick wobbly dark-brown ink outline (#2B2118), flat coloured-pencil and wax-crayon colour (one flat colour
per area, pencil hatching only as texture), cheerful and cozy. No glossy highlights, no glow, no gradients, no 3D render. No text, no
numbers, no letters, no grid lines, no creatures, no people, no buildings. Background: plain flat pure white everywhere around and between the icons.
{bi.NO_SHADOW}

ICONS in grid order:
{items}
"""
    path = os.path.join(HERE, "icons_C.txt")
    open(path, "w", encoding="utf-8").write(prompt)
    print("xong:", path)
    print("ảnh mẫu:", bi.STYLE, icons_a, look, grid, sep="\n  ")


def cat():
    p = os.path.join(bi.TAI, "icons_C.png")
    if not os.path.exists(p):
        print("chưa có", p)
        return
    os.makedirs(bi.OUT, exist_ok=True)
    src = Image.open(p)
    has_a = src.mode == "RGBA" and src.getchannel("A").getextrema()[0] < 250
    src = src.convert("RGBA")
    cols, rows, inset = 3, 2, 12  # chừa mép ô: GPT hay chép cả viền ô xám của lưới mẫu
    cw, ch = src.width // cols, src.height // rows
    n = 0
    for i, (mid, _) in enumerate(C):
        c, r = i % cols, i // cols
        cell = src.crop((c * cw + inset, r * ch + inset, (c + 1) * cw - inset, (r + 1) * ch - inset))
        if not has_a:
            cell = bi.knock_white(cell)
        bb = cell.getchannel("A").point(lambda v: 255 if v > 10 else 0).getbbox()
        if not bb:
            print("ô trống", i + 1, mid)
            continue
        x0, y0, x1, y1 = bb
        cell = cell.crop((max(0, x0 - 4), max(0, y0 - 4), min(cell.width, x1 + 4), min(cell.height, y1 + 4)))
        cell.thumbnail((256, 256), Image.LANCZOS)
        cell.save(os.path.join(bi.OUT, f"icon_home_tile_{mid}.png"))
        n += 1
    print(f"cắt {n} icon -> {bi.OUT}")


if __name__ == "__main__":
    cat() if sys.argv[1:] == ["cat"] else build()

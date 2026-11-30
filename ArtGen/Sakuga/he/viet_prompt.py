# -*- coding: utf-8 -*-
"""Prompt dải 5 khung chính cho thanh tải 4 hệ còn lại (người dùng 2026-11-30: "thanh loading này có thể làm tiếp cho 4 hệ còn lại").
Bản Thủy (Tí Tách lướt sóng, ArtGen/Sakuga/song) là mẫu: cùng thanh, cùng 5 khung, cùng cách chạy trong game (SakugaProgress), chỉ thay
chất liệu lấp thanh và tướng khởi đầu của hệ cưỡi trên mép trước:
  hoa: Tiểu Quỷ Lava cưỡi khiên trên sóng dung nham    moc: Cầu Gai cưỡi lá trên sóng lá
  kim: Thiết Tinh cưỡi phiến tinh thể trên sóng tinh thể   tho: Sọ Thạch cưỡi phiến đá trên sóng cát
Ảnh mẫu (Magnific, project PokiWar): image 1 = song/khung_chinh/strip_B.png, image 2 = chân dung dạng 1 của tướng (nền kem).
    py -3 -I ArtGen/Sakuga/he/viet_prompt.py   -> ArtGen/Sakuga/he/<hệ>/prompt_khung_chinh.txt
"""
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))

HE = {
    "hoa": dict(
        ten="FIRE",
        hero="Assets/03 Art/Heroes/Resources/quy_lava_1/quy_lava_1_portrait.png",
        tuong=("image 2 = the creature that rides this bar: a small round dark-red lava imp with two dark brown curved horns, a tuft of "
               "orange-yellow flames on top of its head, golden-yellow eyes, small fangs, chunky cracked lava fists; it carries a dark "
               "stone shield with orange lava cracks. In the bar draw it as a simple cute chibi version (round body, big eyes, few "
               "details, determined face) at the same size as the blob in image 1. It rides its own SHIELD laid flat like a surfboard. "
               "No sword."),
        xe="its shield",
        chat=("molten LAVA instead of water: bright orange-red lava in crayon, a wavy band of yellow-orange molten lava in the same "
              "place as the white foam band of image 1, a deeper red band along the bottom, and a few small dark brown cooled-crust "
              "flakes floating on the surface"),
        mep=("the front of the lava curls over exactly like the wave of image 1: a rolling lava wave whose curling lip is thick "
             "yellow-orange molten lava with round blobs; small lava blobs and tiny ember sparks fly off it instead of water drops, "
             "with two or three small charcoal-grey smoke puffs behind the lip"),
        no=("the lava erupts at the right end of the bar like a splash crown: tall blobs of yellow-orange lava, ember sparks and a "
            "few small dark rock bits"),
    ),
    "moc": dict(
        ten="WOOD (plant)",
        hero="Assets/03 Art/Heroes/Resources/tien_la_1/tien_la_1_portrait.png",
        tuong=("image 2 = the creature that rides this bar: a round green cactus creature with vertical ribs, small yellow spikes, a "
               "ring of pink flower petals on top of its head, short stubby green legs and a big toothy mouth. In the bar draw it as a "
               "simple cute chibi version (round green body, big eyes, determined face, a small tough grin instead of the huge mouth, "
               "few details) at the same size as the blob in image 1. It rides a BIG GREEN LEAF like a surfboard."),
        xe="its leaf",
        chat=("a rolling mass of fresh LEAVES and GRASS instead of water: leaf-green crayon, a wavy band of light yellow-green young "
              "leaves in the same place as the white foam band of image 1, a deeper green band along the bottom, and a few tiny pink "
              "and white flowers"),
        mep=("the front curls over exactly like the wave of image 1 but made of leaves and vines: its curling lip is a curled fern "
             "frond / vine tendril spiral in light green; small leaves and pink petals fly off it instead of water drops"),
        no="a bloom bursts at the right end of the bar: big pink flowers pop open and leaves and petals fly up like a splash crown",
    ),
    "kim": dict(
        ten="METAL",
        hero="Assets/03 Art/Heroes/Resources/tinh_sat_1/tinh_sat_1_portrait.png",
        tuong=("image 2 = the creature that rides this bar: a small round white fluffy spirit with big orange eyes and a little smirk, "
               "with periwinkle-blue iron crystal shards around it like wings. In the bar draw it as a simple cute chibi version (round "
               "white body, big orange eyes, a few small crystal shards like little wings, determined face, few details) at the same "
               "size as the blob in image 1. It rides a flat periwinkle CRYSTAL SLAB like a surfboard."),
        xe="its crystal slab",
        chat=("a rolling mass of IRON CRYSTALS instead of water: steel-grey and lavender faceted crystals in crayon (flat facets "
              "outlined in brown ink), a wavy band of white-silver crystal chips in the same place as the white foam band of image 1, "
              "a deeper indigo-grey band along the bottom"),
        mep=("the front curls over exactly like the wave of image 1 but built of crystals: its curling lip is a cluster of sharp "
             "periwinkle and white crystal points leaning forward; small crystal chips and tiny four-point sparkles fly off it instead "
             "of water drops"),
        no=("crystals burst up at the right end of the bar like a splash crown: sharp periwinkle and white crystal shards spike up "
            "and scatter, with small four-point sparkles"),
    ),
    "tho": dict(
        ten="EARTH",
        hero="Assets/03 Art/Heroes/Resources/so_thach_1/so_thach_1_portrait.png",
        tuong=("image 2 = the creature that rides this bar: a small dinosaur whose big head is covered by a pale sandstone skull-like "
               "armor with wavy sand stripes, orange crystal horns on the head and back, a brown body and short legs. In the bar draw "
               "it as a simple cute chibi version (big sandstone head, round brown body, short legs, two or three orange horn spikes, "
               "determined face, few details) at the same size as the blob in image 1. It rides a flat grey-brown STONE SLAB like a "
               "sled."),
        xe="its stone slab",
        chat=("a rolling mass of SAND and EARTH instead of water: warm sand-tan and ochre crayon, a wavy band of pale sand in the same "
              "place as the white foam band of image 1, a darker brown earth band along the bottom with a few small pebbles"),
        mep=("the front curls over exactly like the wave of image 1 but made of sand: a rolling sand dune avalanche whose curling lip "
             "is pale sand with round dust puffs; small pebbles and sand grains fly off it instead of water drops"),
        no=("sand bursts up at the right end of the bar like a splash crown: a fountain of sand with round dust puffs and small "
            "pebbles flying up"),
    ),
}

MAU = """IMAGES (attached as references, in this order):
image 1 = {strip}: an existing loading bar design sheet from the same game. Five stacked frames of ONE loading bar (empty, filling, full) where a small water creature surfs on a surfboard on the curling crest of a hand-drawn wave that fills the bar. Copy EXACTLY: the bar (a long rounded capsule with a dark brown ink outline and a cream empty interior), its size and its position in each of the five frames, the drawing style (dark brown ink pen line, slightly wobbly, colored pencil and wax crayon fill), the plain cream paper background and the five-frame story. Replace the water and the creature as described below.
{tuong}

SAVE: save the image to {save}
If a file with that name already exists, add _2, _3 ... to the name. Do not edit, move or delete any other file.

TASK: draw the same five-frame sheet (portrait 2:3, bars at the same places as image 1) for the {ten} version of this loading bar. The bar fills with {chat}.
The moving front: {mep}.
- Frame 1 (top): the bar is almost empty; a small rolling front sits at the far left end; the creature sits calmly on {xe} on top of it, eyes open, ready.
- Frame 2: the fill reaches about one third; the front is bigger and curls over; the creature crouches on {xe}, determined, gathering speed.
- Frame 3: the fill reaches about two thirds; the front is big and fast; the creature rides {xe} on the curling lip, leaning forward, with two or three short speed lines behind it.
- Frame 4: the bar is completely full; {no}; the creature jumps up high above the right end, happy, while {xe} spins in the air under it.
- Frame 5 (bottom): the bar is full and calm; the creature sits happily on {xe} on top of the right end of the bar, eyes closed with joy, one small four-point sparkle next to it.

STYLE RULES: hand-drawn on paper with a dark brown ink pen (slightly wobbly outline), colored pencil and wax crayon texture, flat coloring: each area one even color, the crayon strokes are only texture. Keep the creature cute but with a confident, ready-to-fight face. No drop shadows, no cast shadows, no glow, no halo, no light rays, no glossy digital shading. No text, letters or numbers anywhere. Only the five bars and their creature on plain cream paper.
"""


# ---- lượt 2: ba tờ nền trong (Magnific transparentBackground), mẫu bố cục là tờ cùng loại của bản Thủy (song/gen) ----
LOOP = {
    "hoa": "the molten lip bubbles and drips, small lava blobs and ember sparks pop off and fall",
    "moc": "the fern spiral and the leaves on the lip sway, small leaves and pink petals flutter off",
    "kim": "the crystal points on the lip shimmer and shift, small crystal chips and tiny four-point sparkles pop off",
    "tho": "the sand lip pours and puffs, small pebbles and round dust puffs fall off",
}
NGUOI = {
    "hoa": "the little lava imp", "moc": "the little cactus creature", "kim": "the little crystal spirit", "tho": "the little sandstone dinosaur",
}

TO_SONG = """IMAGES (attached as references, in this order):
image 1 = {ref}: sprite sheet of the WATER version of a loading bar: six animation frames (3 rows x 2 columns) of the bar's moving front. In each cell: a straight segment of the bar (dark brown ink top line and bottom line running across the whole cell, cut off flat at the left and right cell edges, no rounded ends); the left part is filled with water, the wave front curls over at about 60 % of the cell width, the empty bar interior to the right of the front is plain cream. Copy EXACTLY this layout: the cell grid, the bar thickness, the bar position in each cell, the front position and the size of the curl above the bar.
image 2 = {strip}: the approved {ten} version of this loading bar (five frames). Copy its fill, its moving front, colors and drawing style.

SAVE: save the image to {save}
If a file with that name already exists, add _2, _3 ... to the name. Do not edit, move or delete any other file.

TASK: draw the same six-frame sheet as image 1 (square, 3 rows x 2 columns, transparent background outside the bars) for the {ten} version. The bar is filled with {chat}. The moving front: {mep}; same size and position as the wave in image 1 (it rises about one bar thickness above the top line). The six frames make a seamless loop: {loop}. The front's face reaches down to the bottom line of the bar like in image 1; to its right the empty bar interior stays plain cream. No creature, no board, no speed lines.

STYLE RULES: hand-drawn with a dark brown ink pen (slightly wobbly outline), colored pencil and wax crayon texture, flat coloring: each area one even color, the crayon strokes are only texture. No drop shadows, no cast shadows, no glow, no halo, no glossy shading. No text, letters or numbers.
"""

TO_NO = """IMAGES (attached as references, in this order):
image 1 = {ref}: sprite sheet of the WATER version of a loading bar: six animation frames (3 rows x 2 columns) of the right end of the FULL bar (a bar segment from the left cell edge, cut off flat there, to its rounded right end; dark brown ink outline). The water splashes up at the right end like a crown: frame 1 a small start, frame 2 rising, frame 3 the biggest, frame 4 falling, frame 5 small leftovers, frame 6 the calm full bar. Copy EXACTLY this layout: the cell grid, the bar thickness, the bar position in each cell and the size of the burst.
image 2 = {strip}: the approved {ten} version of this loading bar (five frames; frame 4 shows the burst). Copy its fill, its burst, colors and drawing style.

SAVE: save the image to {save}
If a file with that name already exists, add _2, _3 ... to the name. Do not edit, move or delete any other file.

TASK: draw the same six-frame sheet as image 1 (square, 3 rows x 2 columns, transparent background outside the bars) for the {ten} version. The full bar is filled with {chat}. At the right end {no}: frame 1 a small start, frame 2 rising, frame 3 the biggest, frame 4 falling, frame 5 small leftovers, frame 6 the calm full bar. No creature, no board.

STYLE RULES: hand-drawn with a dark brown ink pen (slightly wobbly outline), colored pencil and wax crayon texture, flat coloring: each area one even color, the crayon strokes are only texture. No drop shadows, no cast shadows, no glow, no halo, no glossy shading. No text, letters or numbers.
"""

TO_DANG = """IMAGES (attached as references, in this order):
image 1 = {ref}: sprite sheet of the WATER version of a loading bar rider: six cells (2 rows x 3 columns), side view facing right: 1 sitting calmly on its board, 2 crouching low on its board (determined, gathering speed), 3 riding on its board leaning forward, 4 jumping in the air happy (no board), 5 sitting happily on its board with eyes closed with joy, 6 the board alone. Copy EXACTLY this layout: the cell grid, the creature size, the board size and the side view facing right.
image 2 = {strip}: the approved {ten} version of this loading bar. The rider and {xe} must look exactly like in this sheet.
image 3 = {hero}: the original design of the rider (only for details).

SAVE: save the image to {save}
If a file with that name already exists, add _2, _3 ... to the name. Do not edit, move or delete any other file.

TASK: draw the same six cells as image 1 (3:2, 2 rows x 3 columns, transparent background) for {nguoi} and {xe}: 1 sitting calmly on {xe}, 2 crouching low on {xe} (determined), 3 riding {xe} leaning forward (determined), 4 jumping in the air happy without {xe}, 5 sitting happily on {xe} with eyes closed with joy, 6 {xe} alone, lying flat. Facing right, same size in every cell. Only the creature and {xe}: NO speed lines, NO drops, NO sparkles, NO smoke, NO effects of any kind; every part of the creature touches its body (one connected drawing per cell).

STYLE RULES: hand-drawn with a dark brown ink pen (slightly wobbly outline), colored pencil and wax crayon texture, flat coloring: each area one even color, the crayon strokes are only texture; cute chibi with a confident, ready-to-fight face. No drop shadows, no cast shadows, no glow, no halo, no glossy shading. No text, letters or numbers.
"""


def main():
    strip = os.path.join(ROOT, "ArtGen", "Sakuga", "song", "khung_chinh", "strip_B.png")
    gen_thuy = os.path.join(ROOT, "ArtGen", "Sakuga", "song", "gen")
    for he, d in HE.items():
        out = os.path.join(HERE, he)
        os.makedirs(os.path.join(out, "gen"), exist_ok=True)
        hero = os.path.join(ROOT, *d["hero"].split("/"))
        my = os.path.join(out, "khung_chinh", "strip_1.png")
        common = dict(strip=my, ten=d["ten"], chat=d["chat"], mep=d["mep"], no=d["no"], xe=d["xe"], loop=LOOP[he], nguoi=NGUOI[he], hero=hero)
        for name, tpl, ref in (("song", TO_SONG, "song_B.png"), ("no", TO_NO, "vuong_mien.png"), ("dang", TO_DANG, "dang.png")):
            txt = tpl.format(ref=os.path.join(gen_thuy, ref), save=os.path.join(out, "gen", name + ".png"), **common)
            with open(os.path.join(out, f"prompt_{name}.txt"), "w", encoding="utf-8") as fp:
                fp.write(txt)
        print("ghi", out, "prompt_song / prompt_no / prompt_dang")
    for he, d in HE.items():
        out = os.path.join(HERE, he)
        os.makedirs(os.path.join(out, "khung_chinh"), exist_ok=True)
        hero = os.path.join(ROOT, *d["hero"].split("/"))
        tuong = d["tuong"].replace("image 2 = ", f"image 2 = {hero}: ", 1)
        save = os.path.join(out, "khung_chinh", "strip_1.png")
        txt = MAU.format(strip=strip, tuong=tuong, save=save, **{k: v for k, v in d.items() if k not in ("tuong", "hero")})
        with open(os.path.join(out, "prompt_khung_chinh.txt"), "w", encoding="utf-8") as fp:
            fp.write(txt)
        print("ghi", os.path.join(out, "prompt_khung_chinh.txt"))


if __name__ == "__main__":
    main()

# -*- coding: utf-8 -*-
"""Tách lớp banner động "Thiết Tinh trộm ngọc" (`trom_ngoc`, concept C người dùng chọn 2026-12-02) để rig AtomSpine. Chép cách làm từ
../build_luot_song.py (bản mẫu Tí Tách): mỗi lớp gen lại cùng khung concept (concept làm ảnh mẫu), nền hồng sen #FF00FF; mảnh dính nhau
gen liền, mảnh bị che vẽ đủ. Lớp nhân vật chỉ đính concept (đính chân dung thì GPT chép mặt chân dung, mất thần thái concept); riêng lớp
tinh thể đính thêm ảnh tướng trong game để vẽ đủ cánh phải bị viên ngọc che.

    py -3 -I ArtGen/Hud/sanh_v4/banner_bo_cap/build_lop.py      -> gui_gpt/lop_<mã>.txt
    py -3 -I ArtGen/Hud/sanh_v4/banner_bo_cap/chay.py 5 lop_hang lop_rong ...
"""
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.normpath(os.path.join(HERE, "..", "..", "..", ".."))
GUI = os.path.join(HERE, "gui_gpt")
TAI = os.path.join(HERE, "tai_ve")
CONCEPT = os.path.join(TAI, "concept_bo_cap_c.png")
PORTRAIT = os.path.join(PROJ, "ArtGen", "Heroes", "the_tuong", "mau", "tinh_sat_1_game.png")

COMMON = """STYLE: exactly the style of image 1 (hand-drawn ink outline in dark brown, coloured-pencil and wax-crayon grain, flat colours, no shading, no shadows, no glow, no gradients). NO TEXT.

CANVAS: landscape 1536x1024, EXACTLY the same framing as image 1: every kept element at the SAME position, SAME size and SAME angle as in image 1, so the layers can be stacked back on top of each other and line up perfectly. Do not move, resize, rotate, crop or redraw the composition differently. No frame, no border."""

DRAGON = ("the big jade-green sleeping dragon of image 1, at exactly its place, size and pose: its big round head resting on the gold "
          "with the snout toward the hero, its nostrils, the two cream horns, the small green spikes on the head, the little light-green "
          "wing beside the head, the cream front claws, the long scaly body with its light-green back spikes curling across the back of the "
          "cave, and the tail with its leaf-shaped light-green tip at the upper left")
DRAGON_FULL = ("Draw the dragon COMPLETE: continue its body, tail and chin where the hero, the ruby, the gold coins and the smoke puffs "
               "covered them (the body and chin continue down behind the coin pile, about 60 px below the top line of the coins). Do NOT "
               "draw the smoke puffs, the hero, its crystals, the ruby, the gold coins, the goblet, the crown, the cave, the amber crystals "
               "or the bats: paint all of that as perfectly flat solid MAGENTA (#FF00FF). Never use magenta inside the dragon.")
EYE = {
    "ti": "is CRACKED OPEN just a little: a thin sliver of a yellow eye with a dark vertical slit pupil, peeking sideways toward the hero on the left, under a heavy sleepy upper lid",
    "nua": "is HALF OPEN: a yellow eye with a dark vertical slit pupil looking sideways toward the hero on the left, under a heavy sleepy, suspicious upper lid (the eye shows about half of its height)",
}

LAYERS = {
    "hang": ("THE CAVE BACKGROUND PLATE", """Redraw image 1 with ONLY the empty cave left: the deep plum-purple cave walls with their crayon hatching, the hanging lilac stalactites along the top, the big amber crystal clusters on the left and right sides and behind the dragon on the upper right, the darker purple rock edges, and the few small yellow dots in the dark. REMOVE completely: the dragon (head, body, tail, wing, horns, claws), the hero and its crystals, the red ruby, the whole gold coin pile with the goblet, crown and gems, the smoke puffs, the sparkle stars and the bats. Where they were, simply continue the cave: the back wall in the same plum colour and hatching, and in the lower third a dark plum cave floor with a few rocks. The result is an opaque full picture with no holes and no magenta."""),
    "rong": ("THE SLEEPING DRAGON LAYER", f"""Redraw ONLY {DRAGON}. Both eyes closed in deep sleep (calm curved lines), exactly as in image 1. {DRAGON_FULL}"""),
    "rong_mat_ti": ("THE SLEEPING DRAGON LAYER, EYE VARIANT 1", f"""Redraw ONLY {DRAGON}. Everything EXACTLY as in image 1 (same lines, same colours, same place) EXCEPT ONE THING: the dragon's eye nearer the hero (the LEFT eye on the picture) {EYE['ti']}. The other eye stays closed as a calm curved line. {DRAGON_FULL}"""),
    "rong_mat_nua": ("THE SLEEPING DRAGON LAYER, EYE VARIANT 2", f"""Redraw ONLY {DRAGON}. Everything EXACTLY as in image 1 (same lines, same colours, same place) EXCEPT ONE THING: the dragon's eye nearer the hero (the LEFT eye on the picture) {EYE['nua']}. The other eye stays closed as a calm curved line. {DRAGON_FULL}"""),
    # lop_vang.png (lượt 1) đắp đống vàng cao quá concept, che mõm và vuốt rồng: lượt 2 ghi rõ đường mép trên đo trên concept
    "vang": ("THE GOLD HOARD LAYER", """Redraw ONLY the big mountain of gold coins of image 1, at exactly its place and size: the heaps of round gold coins, the golden goblet with red dots on the left, the little golden crown with gems at the lower right, and the purple, blue and pink gems sticking out of the pile. Complete the pile where the hero, its crystals and the ruby covered it (the hero stands on top of the pile).
IMPORTANT, the TOP EDGE of the pile must follow image 1 exactly; it is LOW, nothing of the pile above this line: on the left it rises from about y=560 at x=190 to about y=605 at x=320; under the hero it is at about y=690 (x=380..640); between the hero and the dragon it is at about y=600 (x=700..780) and y=620 at x=830; in front of the dragon's snout and chin it is only at about y=665 (x=900..1100), so the coins just touch the dragon's chin and the dragon's nostrils, mouth line and chin stay completely free above the coins; it is at about y=705 under the dragon's claws (x=1150..1230) and about y=640 at x=1340..1420.
Do NOT draw the hero's lilac-purple tail shards that lie on the coins below the hero (draw plain coins there), the four-point sparkle stars, the little motion lines, the hero, its crystals, the ruby, the dragon, the smoke puffs, the cave walls or the big amber crystals: paint all of that as perfectly flat solid MAGENTA (#FF00FF). Never use magenta inside the gold."""),
    "tuong": ("THE HERO BODY PART", """Redraw ONLY the hero's soft cream-white body of image 1, at exactly its place, size and angle: the round egg-shaped body with its face EXACTLY as in image 1 (big amber-gold eyes with thick navy rims and one small white dot each, thick slanted navy eyebrows in a sly confident frown, a small navy smirk with ONE tiny white fang), the small pale-blue four-point sparkle star on each cheek, its two tiny stubby cream hands (the left one low at its side, the right one raised beside its head where it holds the ruby: keep that raised hand exactly where it is in image 1, empty) and its two tiny rounded cream feet. Draw the WHOLE body as one closed shape with its full dark-brown outline, also where the crystals and the ruby covered it: the top of the head is a smooth round dome under the crown crystals, the sides are smooth curves under the wing crystals. Do NOT draw any crystal shard, the ruby, the coins, the dragon or anything else: paint all of that as perfectly flat solid MAGENTA (#FF00FF). Never use magenta inside the hero."""),
    "tinh_the": ("THE HERO'S CRYSTALS PART", """Redraw ONLY the hero's floating crystal shards of image 1, at exactly their places, sizes and angles: the three periwinkle-blue crown crystals on top of its head (a big one leaning left, a small one in the middle, a big one on the right), the long pointed periwinkle wing crystal sticking out on the left side, the matching long wing crystal on the RIGHT side (in image 1 it is hidden behind the red ruby: draw it complete, sticking out to the right at the same height, like the right wing in image 2), the two small pale-aqua shards low on both sides of the body, and the lilac-purple tail shards lying on the coins below the hero. Draw every shard COMPLETE with its full outline and facet lines, including the parts hidden behind the body or the ruby. Do NOT draw the hero's body, face, hands or feet, the ruby, the coins, the dragon or anything else: paint all of that as perfectly flat solid MAGENTA (#FF00FF). Never use magenta inside a crystal."""),
    "ngoc": ("THE RUBY PART", """Redraw ONLY the big faceted red ruby that the hero holds up in image 1, at exactly its place, size and angle, COMPLETE with its full outline and facet lines (also its bottom tip, hidden behind the hero's little hand in image 1). Do NOT draw the hero, its hand, its crystals, the coins, the dragon or anything else: paint all of that as perfectly flat solid MAGENTA (#FF00FF). Never use magenta inside the ruby."""),
}

FX = """TASK: draw a SHEET OF NINE small separate EFFECT SPRITES for the animated treasure-cave banner of image 1 (the game moves them over the banner). Simple, bold, readable when small.

LAYOUT: landscape 1536x1024 split into a grid of 3 columns x 3 rows of cells 512 wide and about 341 tall (no grid lines). One sprite per cell, centred, filling about 65 percent of the cell, never touching the cell edges (at least 40 px of background around it).
- cell 1 (top left): a small purple BAT flying, seen from the front, WINGS UP, like the bats in image 1.
- cell 2 (top middle): the same BAT, same size and position, WINGS DOWN.
- cell 3 (top right): one round GOLD COIN seen face-on, like the coins of image 1 (gold with a darker ring inside).
- cell 4 (middle left): the same GOLD COIN tilted, seen at a steep angle (a narrow upright ellipse showing its thickness).
- cell 5 (middle middle): a four-point SPARKLE star, pale cream-yellow, like the sparkles of image 1.
- cell 6 (middle right): one small faceted periwinkle-blue CRYSTAL SHARD like the hero's crystals in image 1.
- cell 7 (bottom left): a round cream SMOKE PUFF cloud (three or four bumps), like the snore puffs coming out of the dragon's nose in image 1.
- cell 8 (bottom middle): one pale-blue SWEAT DROP (a cartoon drop shape).
- cell 9 (bottom right): one small faceted RED GEM chip like a tiny piece of the ruby.

STYLE: exactly like image 1: hand-drawn with an ink pen, a wobbly DARK-BROWN outline (about #3A2A1E), bold on the silhouette (about 12 px at this size); coloured pencil and wax crayon grain; every area ONE even colour. No shading, no shadows, no highlights, no gloss, no glow, no gradients, no text.

BACKGROUND: perfectly flat solid MAGENTA (#FF00FF) everywhere outside the sprites: no texture, no shadow, no gradient. Never use that magenta inside a sprite.

CANVAS: landscape 1536x1024. No frame, no border, no labels."""


def header(code, refs):
    save = os.path.join(TAI, f"lop_{code}.png")
    return f"""IMAGES (attached in this order; open each from its path):
{chr(10).join(refs)}

SAVE: save it as a PNG to {save}
If a file with that name already exists, save as lop_{code}_2.png, lop_{code}_3.png ... in the same folder. Do not edit, move or delete any other file.
"""


REF_CONCEPT = (f"image 1 = {CONCEPT}: the approved key art of our animated banner \"Treasure heist\" (1536x1024; the game shows the "
               f"window y 266..718). This is the exact composition to keep.")
REF_PORTRAIT = (f"image 2 = {PORTRAIT}: the same hero in the game, whole body on white, to see the shape of every crystal shard "
                f"(including the right wing crystal). Do not copy its pose or position.")


def main():
    os.makedirs(GUI, exist_ok=True)
    for code, (title, body) in LAYERS.items():
        refs = [REF_CONCEPT] + ([REF_PORTRAIT] if code == "tinh_the" else [])
        txt = header(code, refs) + f"\nTASK: cut the approved banner art (image 1) into animation layers. This picture is {title}.\n{body}\n\n{COMMON}\n"
        open(os.path.join(GUI, f"lop_{code}.txt"), "w", encoding="utf-8").write(txt)
    fx_ref = (f"image 1 = {CONCEPT}: the treasure-cave banner these little effect sprites will move on top of (hand-drawn, coloured "
              f"pencil). Match its line and colours.")
    open(os.path.join(GUI, "lop_fx.txt"), "w", encoding="utf-8").write(header("fx", [fx_ref]) + "\n" + FX + "\n")
    print(len(LAYERS) + 1, "file prompt")


if __name__ == "__main__":
    main()

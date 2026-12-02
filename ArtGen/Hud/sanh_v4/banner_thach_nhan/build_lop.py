# -*- coding: utf-8 -*-
"""Tách lớp banner động "Sọ Thạch phi nước đại" (mã phi_bui; concept A người dùng chọn 2026-12-02: tai_ve/concept_a.png). Chép ý
từ ArtGen/Hud/sanh_v4/build_luot_song.py (bản mẫu Tí Tách, không sửa file đó).

Mỗi lớp một ảnh 1536x1024, cùng khung concept (concept làm ảnh mẫu 1, không đính chân dung tướng: GPT chép mặt chân dung, mất thần
thái concept), phần không vẽ là hồng sen phẳng #FF00FF:
- troi: trời trơn (đục, không lỗ);  nen_xa: hai núi mặt bàn tím + mây trắng (cắt rời, trôi parallax);
- bui: đám bụi lở cuộn (khối môi trường lớn: phồng cuộn bằng lưới), không có đá lăn trong bụi (đá do hạt);
- da: tảng đá lăn dưới chân, vẽ tròn đủ (để xoay);
- so / than / chan / khan: sọ, thân (+ hàng tinh thể lưng, đuôi), 4 chân, khăn đỏ của tướng, mỗi mảnh vẽ đủ phần bị che;
- dai_bang: tờ 3 dáng kền kền (vỗ cánh); hat: tờ hạt Thổ (đá lăn, sỏi, mảnh tinh thể, bụi).

    py -3 -I ArtGen/Hud/sanh_v4/banner_thach_nhan/build_lop.py
    py -3 -I ArtGen/Hud/sanh_v4/banner_thach_nhan/chay.py 5 lop_troi lop_nen_xa lop_bui lop_da lop_so lop_than lop_chan lop_khan lop_dai_bang lop_hat
"""
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
GUI = os.path.join(HERE, "gui_gpt")
TAI = os.path.join(HERE, "tai_ve")
CONCEPT = os.path.join(TAI, "concept_a.png")

COMMON = """STYLE: exactly the style of image 1 (hand-drawn wobbly dark-brown ink outline, coloured-pencil and wax-crayon grain, flat colours, no shading, no shadows, no glow, no gradients). NO TEXT.

CANVAS: landscape 1536x1024, EXACTLY the same framing as image 1: every kept element at the SAME position, SAME size and SAME angle as in image 1, so the layers can be stacked back on top of each other and line up perfectly. Do not move, resize, rotate, crop or redraw the composition differently. No frame, no border."""

MAG = "paint all of that as perfectly flat solid MAGENTA (#FF00FF), with no texture"
NOT_HERO = "the hero (its skull, body, legs, crystals and red bandana)"

LAYERS = {
    "troi": ("THE SKY BACKGROUND PLATE", f"""Redraw image 1 with ONLY the clear deep-blue sky left: the same blue and the same diagonal crayon hatching over the WHOLE picture. REMOVE completely: the lilac dust avalanche and the rocks in it, {NOT_HERO}, the big grey boulder, the orange slope with its grass and grey rocks, every flying pebble and orange crystal shard, the motion lines, the vulture, the white clouds and the far violet mesas. Where they were, simply continue the plain sky. The result is an opaque full picture of plain sky, no holes, nothing else."""),
    "nen_xa": ("THE FAR SCENERY LAYER", f"""Redraw ONLY the two far-away flat-topped violet mesas (with the pale pink strip of ground at their base) and the white puffy clouds of image 1, at exactly their places and sizes. Draw each mesa complete and closed (its whole base too). Everything else (the sky, the dust avalanche, {NOT_HERO}, the boulder, the slope, the pebbles and shards, the vulture) is NOT drawn: {MAG}. Never use magenta inside the mesas or clouds."""),
    "bui": ("THE DUST AVALANCHE LAYER", f"""Redraw ONLY the huge billowing dust avalanche of image 1, at exactly its place and size: the towering rolling cloud of pale lilac-grey dust built from big round puffs that fills the left part of the picture and arches over the top, with its curling front reaching over the hero, plus the cream-coloured dust puffs along the bottom left behind the boulder. Draw it as ONE continuous mass of dust puffs that touches the left edge and the top edge of the picture and goes down to the bottom-left corner (cover the orange slope at the bottom left with more dust puffs). Do NOT draw the slate rocks tumbling inside the dust: where they were, draw dust puffs instead. Complete the dust naturally where the hero, the bandana and the boulder covered it. Everything else (the sky, {NOT_HERO}, the boulder, the slope, the small flying pebbles and orange crystal shards, the vulture, the clouds, the mesas) is NOT drawn: {MAG}. Never use magenta inside the dust."""),
    "da": ("THE BOULDER LAYER", f"""Redraw ONLY the big round slate-blue boulder that the hero is running on in image 1, at exactly its place and size, COMPLETE as a whole round ball: draw its full round outline and its crack lines all around, including the parts the hero's feet, the dust puffs and the bottom edge of the picture covered (the bottom part may go below the picture edge). No motion lines on it. Everything else (the sky, the dust, {NOT_HERO}, the slope, the pebbles and shards, the vulture, the clouds, the mesas) is NOT drawn: {MAG}. Never use magenta inside the boulder."""),
    "so": ("THE HERO'S SKULL PART", f"""Redraw ONLY the hero's big cream-coloured rock SKULL of image 1, at exactly its place, size and angle: the lumpy skull with its blunt top point, its wavy light-tan sandstone stripes and thin cracks, the amber-orange crystals that grow from the skull itself (the large crystal horn on its front pointing up and forward, the small crystal on top of it, and the big crystal at the back top of the skull), its one big slanted brown eye with the small white dot and the determined flat upper edge, and the rounded light-tan snout below the eye. Keep the eye and expression EXACTLY as in image 1. Draw the skull COMPLETE, with a closed outline along its lower edge where the red bandana covered it. Do NOT draw the body, the row of crystals along the back, the tail, the legs, the red bandana, the boulder or anything else: {MAG}. Never use magenta inside the skull."""),
    "than": ("THE HERO'S BODY PART", f"""Redraw ONLY the hero's dark-brown BODY (torso) of image 1, at exactly its place, size and angle: the stocky brown torso with its small light-tan square speckles, the row of smaller amber-orange crystals along its back and its short stubby tail. Draw the body COMPLETE as one closed shape, including the parts the skull, the red bandana and the legs covered: a full closed outline, with the belly drawn as a smooth rounded bottom edge. Do NOT draw the legs (no legs at all), the skull and the crystals on the skull, the red bandana, the boulder or anything else: {MAG}. Never use magenta inside the body."""),
    "chan": ("THE HERO'S FOUR LEGS PART", f"""Redraw ONLY the hero's FOUR short legs of image 1, at exactly their places, sizes and angles: the near front leg reaching forward to the right, the near back leg pushing back, and the two far legs partly hidden behind them. Draw EACH leg COMPLETE and SEPARATE as a short thick dark-brown leg with a few light-tan speckles and three small yellow claw tips at the foot, with a ROUNDED closed top end (the hip or shoulder end that the body normally covers), so every leg is a whole closed shape with its own outline. Do not join the legs to each other. Do NOT draw the body, the skull, the crystals, the red bandana, the boulder, the motion lines or anything else: {MAG}. Never use magenta inside the legs."""),
    "khan": ("THE RED BANDANA PART", f"""Redraw ONLY the hero's RED BANDANA of image 1, at exactly its place, size and angle: the knot with its round middle at the neck, the triangle front, and the two long red tails streaming back in the wind. Draw it COMPLETE, including the parts the skull or body covered. Do NOT draw the hero, the dust, the boulder or anything else: {MAG}. Never use magenta inside the bandana."""),
}

# lượt 2 riêng hai mảnh (2026-12-02): lop_than ra hàng tinh thể lưng nhỏ hơn concept nhiều; lop_khan mất yếm tam giác dưới nút
# (thành vạt ngang chĩa sang phải, nút lệch phải ~60 px)
LAYERS2 = {
    "than2": ("THE HERO'S BODY PART", f"""Redraw ONLY the hero's dark-brown BODY (torso) of image 1, at exactly its place, size and angle: the stocky dark-brown torso (the same dark brown as image 1) with its small light-tan square speckles, its short stubby tail at the back left, and the ROW OF AMBER-ORANGE CRYSTALS ALONG ITS BACK exactly as BIG as in image 1: right behind the skull a LARGE crystal about 90 px tall leaning back, then a medium one about 65 px, then a smaller one about 45 px, then a small one near the tail, each with flat two-tone facets (deep orange and golden) and a dark-brown outline, overlapping like a row of spikes. Draw the body COMPLETE as one closed shape, including the parts the skull, the red bandana and the legs covered: a full closed outline, with the belly drawn as a smooth rounded bottom edge. Do NOT draw the legs (no legs at all), the skull and the crystals growing on the skull (the big front horn, the small top crystal, the big crystal at the back top of the skull), the red bandana, the boulder or anything else: {MAG}. Never use magenta inside the body."""),
    "khan2": ("THE RED BANDANA PART", f"""Redraw ONLY the hero's RED BANDANA of image 1, at exactly its place, size and angle: (1) the round knot at the front of the neck, just under the back lower edge of the skull (around x=640, y=565 of image 1), with two small rounded loops on either side of the knot; (2) a LARGE TRIANGLE of red cloth hanging DOWN from the knot over the chest, its point at the bottom (down to about y=610), slightly to the right of the knot; (3) the two long wide red tails streaming far back to the left in the wind, like a short cape, exactly as long and wide as in image 1. Draw it COMPLETE, including the parts the skull or body covered. Do NOT draw the hero, the dust, the boulder or anything else: {MAG}. Never use magenta inside the bandana."""),
    # lượt 3 (2026-12-02, người dùng bắt sửa): hai vạt khăn lop_khan2 hẹp hơn concept; vạt phải rộng như áo choàng nhỏ
    "khan3": ("THE RED BANDANA PART", f"""Redraw ONLY the hero's RED BANDANA of image 1, at exactly its place, size and angle, looking EXACTLY like image 1: (1) the round knot at the front of the neck, just under the back lower edge of the skull (around x=695, y=562 of image 1), with two small rounded loops beside it; (2) the LARGE TRIANGLE of red cloth hanging DOWN from the knot over the chest, its point at the bottom, slightly to the right of the knot (down to about y=615); (3) the TWO LONG, WIDE TAILS streaming back to the left like a SMALL CAPE, exactly as WIDE as in image 1: they leave the knot as one broad band about 45 px thick that runs back over the hero's back, then split into two big flame-shaped flaps: the upper flap is the widest (about 60 px at its widest, between y=440 and y=500 of image 1, its pointed tip near x=300, y=480), the lower flap a little narrower (about 45 px, tip near x=320, y=545). Smooth wavy edges, a few soft fold lines, flat red with crayon grain and the dark-brown outline. Draw it COMPLETE, including the parts the skull or body covered. Do NOT draw the hero, the dust, the boulder or anything else: {MAG}. Never use magenta inside the bandana."""),
    # lượt 4: khan3 vẫn mảnh ở đoạn giữa; nhấn mạnh độ dày dải vải (hai bản thử)
    "khan4": ("THE RED BANDANA PART", f"""Redraw ONLY the hero's RED BANDANA of image 1, at exactly its place, size and angle, and copy its SHAPE from image 1 as exactly as you can: it is a BIG, BULKY red scarf, not a thin ribbon. (1) The round knot at the front of the neck (around x=695, y=562), with two small rounded loops beside it, and the large triangle of red cloth hanging down from the knot over the chest (point at the bottom, about y=615). (2) From the knot a BROAD BAND of red cloth runs back over the hero's back to the left: the band is THICK everywhere, about 50 px from its top edge to its bottom edge (look at image 1: between x=450 and x=600 the red band covers from about y=470 down to y=530). (3) Behind the hero the band opens into TWO LARGE, WIDE FLAPS like a small cape blowing in the wind: the upper flap about 65 px wide with its pointed tip near x=300, y=478; the lower flap about 50 px wide with its tip near x=318, y=548; a deep notch between them. Wavy edges, two or three soft fold lines, flat red with crayon grain, dark-brown outline. Draw it COMPLETE, including the parts the skull or body covered. Do NOT draw the hero, the dust, the boulder or anything else: {MAG}. Never use magenta inside the bandana."""),
}

SHEETS = {
    "dai_bang": ("THE VULTURE SPRITE SHEET", f"""Draw the same vulture as in image 1 (brown wings and tail, white neck ruff, bald pink head with a yellow hooked beak), side view flying to the RIGHT, THREE times in one row with equal spacing, each about 380 px wide, centred vertically: left = wings raised high in a V, middle = wings spread level and gliding (like image 1), right = wings pushed down below the body. Same bird, same size and colours in all three, each complete and not touching the others. Background: perfectly flat solid MAGENTA (#FF00FF) everywhere else, with no texture."""),
    # núi xa lượt 1 (lop_nen_xa) dính nhau và núi lớn bị mép ảnh cắt: tờ 3 núi rời, đủ hình, để trôi parallax
    "nui": ("THE FAR MESAS SPRITE SHEET", f"""Draw THREE separate far-away flat-topped mesas in the style and colours of the two mesas in image 1 (violet rock with vertical crack lines, a pale pink flat top, and a pale pink strip of ground along the base), in one row with clear gaps between them, each COMPLETE and closed (both side slopes and the whole base drawn, nothing cut by the picture edges): left = a small mesa about 300 px wide and 130 px tall; middle = a big wide mesa about 480 px wide and 190 px tall; right = a medium mesa about 360 px wide and 150 px tall with a slightly different top. Their bases on the same horizontal line around y=640. Background: perfectly flat solid MAGENTA (#FF00FF) everywhere else, with no texture."""),
    "hat": ("THE EARTH PARTICLES SPRITE SHEET", f"""Draw 8 separate small pieces in the style of image 1, laid out in a grid of 4 columns x 2 rows (each cell 384x512, the piece centred in its cell, at least 60 px from the cell edges, the pieces never touching): top row, left to right: (1) a chunky slate-blue rock about 200 px wide with flat facets and a crack, like the rocks tumbling in the dust in image 1; (2) another slate-blue rock of a different shape, about 170 px; (3) a small slate-blue pebble about 90 px; (4) a small orange-brown earth clod about 90 px. Bottom row: (5) a sharp amber-orange crystal shard about 110 px long with two-tone flat facets like the crystals on the hero; (6) a smaller, different amber-orange crystal shard about 80 px; (7) a round puff of cream-coloured dust made of 3 or 4 round bumps, about 210 px wide, like the dust puffs near the boulder in image 1; (8) a round puff of pale lilac-grey dust, about 210 px wide, like the puffs of the avalanche. Background: perfectly flat solid MAGENTA (#FF00FF) everywhere else, with no texture. No shadows, no motion lines."""),
}


def prompt(code, title, body):
    save = os.path.join(TAI, f"lop_{code}.png")
    return f"""IMAGES (attached in this order; open each from its path):
image 1 = {CONCEPT}: the approved key art of our animated banner "Boulder rush" (1536x1024; the game shows the window y 286..738). This is the exact composition to keep.

SAVE: save it as a PNG to {save}
If a file with that name already exists, save as lop_{code}_2.png, lop_{code}_3.png ... in the same folder. Do not edit, move or delete any other file.

TASK: cut the approved banner art (image 1) into animation layers. This picture is {title}.
{body}

{COMMON}
"""


def sheet(code, title, body):
    save = os.path.join(TAI, f"lop_{code}.png")
    return f"""IMAGES (attached in this order; open each from its path):
image 1 = {CONCEPT}: the approved key art of our animated banner "Boulder rush" (1536x1024). Use it for the look of the pieces and the drawing style.

SAVE: save it as a PNG to {save}
If a file with that name already exists, save as lop_{code}_2.png, lop_{code}_3.png ... in the same folder. Do not edit, move or delete any other file.

TASK: draw {title} for the animation of this banner.
{body}

STYLE: exactly the style of image 1 (hand-drawn wobbly dark-brown ink outline, coloured-pencil and wax-crayon grain, flat colours, no shading, no shadows, no glow, no gradients). NO TEXT. CANVAS: landscape 1536x1024. No frame, no border.
"""


def main():
    os.makedirs(GUI, exist_ok=True)
    for code, (title, body) in list(LAYERS.items()) + list(LAYERS2.items()):
        open(os.path.join(GUI, f"lop_{code}.txt"), "w", encoding="utf-8").write(prompt(code, title, body))
    for code, (title, body) in SHEETS.items():
        open(os.path.join(GUI, f"lop_{code}.txt"), "w", encoding="utf-8").write(sheet(code, title, body))
    print(len(LAYERS) + len(SHEETS), "file prompt")


if __name__ == "__main__":
    main()

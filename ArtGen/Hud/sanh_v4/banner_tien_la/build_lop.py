# -*- coding: utf-8 -*-
"""Tách lớp banner động "Cầu Gai cưỡi bọ" (mã cuoi_bo, concept A lượt 4, người dùng chọn 2026-12-02) để rig AtomSpine.

Chép ý từ ../build_luot_song.py (bản mẫu Tí Tách). Mỗi lớp một ảnh 1536x1024 CÙNG KHUNG concept (tai_ve/concept_a4.png), lớp ngoài trời
nền hồng sen #FF00FF, mỗi mảnh vẽ đủ cả phần bị che (để chuyển động không lộ lỗ):
- troi: trời cam + mặt trời + mây (đục, không cỏ, không nhân vật);
- co: đồi cỏ vàng (cỏ gợn bằng lưới);
- bo_than: thân bọ (mai hai nửa hé, bụng, chân giữa + chân sau), không đầu, không cánh màng, không chân trước;
- bo_dau: đầu bọ + sừng + mắt + hàm; bo_canh: hai cánh màng; bo_chan: hai chân trước (cào);
- tuong_than: thân Cầu Gai (miệng, gân, chấm, gai, chân), không tay, không vương miện cánh hoa;
- tuong_tay: hai tay (khoanh tròn, nắm đấm ba gai); tuong_hoa: vương miện cánh hoa hồng;
- day: thòng lọng dây hoa + dây cương buộc sừng;
- hat: tờ hạt Mộc (lá thu, cánh hoa, bụi) rời nhau trên nền hồng sen (không theo khung concept).

    py -3 -I ArtGen/Hud/sanh_v4/banner_tien_la/build_lop.py      -> gui_gpt/lop_<tên>.txt
    py -3 -I ArtGen/Hud/sanh_v4/banner_tien_la/chay.py 5 lop_troi lop_co ...
"""
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
GUI = os.path.join(HERE, "gui_gpt")
TAI = os.path.join(HERE, "tai_ve")
CONCEPT = os.path.join(TAI, "concept_a4.png")

COMMON = """STYLE: exactly the style of image 1 (hand-drawn wobbly dark-brown ink outline, coloured-pencil and wax-crayon grain, flat colours, no shading, no shadows, no glow, no gradients). NO TEXT.

CANVAS: landscape 1536x1024, EXACTLY the same framing as image 1: every kept element at the SAME position, SAME size and SAME angle as in image 1, so the layers can be stacked back on top of each other and line up perfectly. Do not move, resize, rotate, crop or redraw the composition differently. No frame, no border."""

MAG = "Everything else is NOT drawn: paint it all as perfectly flat solid MAGENTA (#FF00FF), with no texture. Never use magenta inside the kept part."

HERO = ("the little round green cactus monster riding on the beetle (no eyes; a huge open mouth with cream-yellow zigzag teeth bands "
        "and a crimson inside; dark-green rib lines with small cream dots; a few cream cone thorns; ringed green arms with spiky fists; "
        "stumpy legs with cream toe claws; a crown of pink petals on top)")

LAYERS = {
    "troi": ("THE SKY BACKGROUND PLATE", """Redraw image 1 with ONLY the sky left: the flat warm orange sky, the round pale-yellow sun and the puffy cream cloud, at exactly their places and sizes. REMOVE completely: the beetle, the cactus hero, the flower lasso, the vine rein, every flying leaf and petal, the dust cloud, the golden grass and the hills. Where they were, simply continue the same flat orange sky with the same crayon hatching, all the way down to the bottom edge. The result is an opaque full picture with no holes."""),
    "co": ("THE GRASS LAYER", f"""Redraw ONLY the golden grass of image 1: the low rolling golden hills on the horizon and the tall golden grass meadow covering the bottom of the picture, with its grass-blade strokes, at exactly their places. Complete the hills and the grass naturally everywhere the beetle, its legs and the dust cloud covered them (nothing missing). Do NOT draw the sky, the sun, the cloud, the beetle, the hero, the vines, the dust cloud, the leaves or petals. {MAG}"""),
    "bo_than": ("THE BEETLE BODY PART", f"""Redraw ONLY the BODY of the violet rhinoceros beetle of image 1, at exactly its place, size and angle: its two lifted violet shell halves (the wing cases), the lilac belly underneath, the thorax just behind the head, and its middle and back legs. Draw the whole body complete, also the top of the shell under where the hero sits and the parts the dust and grass covered. Do NOT draw: the beetle's HEAD (the front part with the eye, the mandibles and the horn), the two FRONT legs that reach forward, the two thin pale-lilac membrane WINGS, the cactus hero, the vines, the grass, the sky. Where the head joined the body, end the thorax with a smooth rounded front edge (the head will be stacked on top of it). {MAG}"""),
    "bo_dau": ("THE BEETLE HEAD PART", f"""Redraw ONLY the HEAD of the violet rhinoceros beetle of image 1, at exactly its place, size and angle: the rounded violet head with its one determined eye and angry brow, its open mandibles with the little pink mouth, and the thick curved HORN rising from the top of the head with its orange tip. Draw the horn COMPLETE and smooth where the green vine rein is tied around it (do not draw the vine). Also draw a short rounded neck stub at the back of the head, where it joins the body (it will tuck under the body). Do NOT draw the beetle body, its legs, its wings, the hero, the vines, the grass or the sky. {MAG}"""),
    "bo_canh": ("THE BEETLE WINGS PART", f"""Redraw ONLY the two thin pale-lilac membrane WINGS of the beetle of image 1 (the veined wings sticking out to the left behind the shell), at exactly their places, sizes and angles. Draw both wings complete, including their roots where the shell and the hero covered them. Do NOT draw the shell, the beetle body, the head, the legs, the hero, the grass or the sky. {MAG}"""),
    "bo_chan": ("THE BEETLE FRONT LEGS PART", f"""Redraw ONLY the two FRONT LEGS of the beetle of image 1 (the two violet legs reaching forward to the right, under the head, ending in curved claws), at exactly their places, sizes and angles. Draw each leg complete from its root joint (under the head and thorax) to its claw tips, as two separate legs that do not touch each other. Do NOT draw the head, the body, the other legs, the wings, the hero, the grass or the sky. {MAG}"""),
    "tuong_than": ("THE HERO BODY PART", f"""Redraw ONLY the BODY of {HERO} of image 1, at exactly its place, size and angle: its round green cactus body with the huge open toothy mouth, the rib lines, dots and thorns, and its two stumpy legs with cream toe claws. Keep the mouth EXACTLY as in image 1 (thick cream-yellow teeth bands with wavy, slightly drippy zigzag fang edges, crimson inside). Draw the WHOLE body complete and round, also where the two ARMS and the pink PETAL CROWN covered it (the top of the head is a smooth round green dome with ribs and dots). Do NOT draw the two arms, the petal crown, the vines, the beetle, the grass or the sky. {MAG}"""),
    "tuong_tay": ("THE HERO ARMS PART", f"""Redraw ONLY the two ARMS of {HERO} of image 1, at exactly their places, sizes and angles: the raised arm on the left (holding up the lasso) and the arm on the right (reaching forward to the rein). Each arm is three stacked rounded green rings ending in a round green fist with three cream-yellow cone spikes. Draw each arm complete from its rounded shoulder ring (where it joins the body) to the fist; draw each fist closed as if gripping a rope, but do NOT draw any rope or vine. Do NOT draw the body, the petal crown, the vines, the beetle, the grass or the sky. {MAG}"""),
    "tuong_hoa": ("THE HERO PETAL CROWN PART", f"""Redraw ONLY the pink PETAL CROWN on top of the head of {HERO} of image 1, at exactly its place, size and angle: the row of pointed hot-pink petals (each with a darker vein line) blown back by the wind. Draw every petal complete, including its base where it grows from the top of the head. Do NOT draw the green body, the arms, the vines, the beetle, the loose flying petals, the grass or the sky. {MAG}"""),
    "day": ("THE VINES PART", f"""Redraw ONLY the two green vines of image 1, at exactly their places, sizes and angles: (1) the flowering vine LASSO above the hero on the left (the round loop of twisted green vine with small pink flowers and leaves, and the short vine running down from the loop into the hero's raised fist), and (2) the vine REIN: the twisted green vine with a few leaves running from the hero's other fist to the beetle's horn, ending in the vine loop knotted around the horn. Draw both vines complete and continuous, also where the fists and the horn covered them (the rein loop around the horn is drawn whole as a closed ring). Do NOT draw the hero, the beetle, the horn, the leaves flying in the air, the grass or the sky. {MAG}"""),
    # lượt 2 (lop_bo_chan.png: chân xa mọc ra từ sau móng chân gần, hai chân dính nhau -> không tách được để cào riêng)
    "bo_chan2": ("THE BEETLE FRONT LEGS PART", f"""Redraw ONLY the two FRONT LEGS of the violet beetle of image 1, at their places, sizes and angles, as TWO SEPARATE LEGS WITH A CLEAR GAP BETWEEN THEM (they must not touch or overlap anywhere):
(1) the NEAR front leg: it starts with a rounded joint under the back of the beetle's head at about (790, 735), its upper segment goes right to the knee at about (900, 705), then its curved claw hooks down to the tip at about (1000, 800);
(2) the FAR front leg: it starts with a rounded joint under the beetle's jaw at about (950, 690), its upper segment goes up-right to the knee at about (1075, 670), then its curved claw hooks down to the tip at about (1135, 745).
Each leg: violet segments with a dark-brown outline, a rounded joint at its root end, a curved pointed claw at its tip. Do NOT draw the head, the body, the other legs, the wings, the hero, the grass or the sky. {MAG}"""),
}

HAT = """IMAGES (attached in this order; open each from its path):
image 1 = {concept}: our approved banner art. Copy the drawing style of its flying autumn leaves, loose pink petals and tan dust cloud.

SAVE: save it as a PNG to {save}
If a file with that name already exists, save as lop_hat_2.png, lop_hat_3.png ... in the same folder. Do not edit, move or delete any other file.

TASK: draw a SPRITE SHEET of small separate particles for an animated banner, on a perfectly flat solid MAGENTA (#FF00FF) background with no texture. Draw 12 items in a grid of 4 columns x 3 rows (each item centred in its own cell of 384x341 px, about 150 to 220 px big, far apart, never touching each other or the cell edges):
row 1: an ORANGE autumn leaf, a RED autumn leaf, a YELLOW autumn leaf, a small ORANGE autumn leaf seen from the side (thin, curled);
row 2: four loose hot-pink flower PETALS (pointed, each with one darker vein line), in four different turns and slight curls;
row 3: three puffy tan-cream DUST CLOUD puffs (round, bumpy, different shapes) and one small cluster of three little round dust puffs.
Each item: wobbly dark-brown ink outline, coloured-pencil and wax-crayon grain, flat colours; no shading, no shadows, no glow, no gradients. Never use magenta inside an item. NO TEXT.

CANVAS: landscape 1536x1024. No frame, no border, no grid lines.
"""

# miệng ngậm (điều phối 2026-12-02: răng trượt vào lộ lợi kem -> gen ảnh miệng cắn khít, lật 2–3 khung lúc khép hẳn như mí mắt)
NGAM = """IMAGES (attached in this order; open each from its path):
image 1 = {body}: the BODY layer of our cactus hero (no arms, no petal crown) on flat magenta, 1536x1024. This is the exact drawing to keep.
image 2 = {concept}: the approved banner art, for the drawing style only.

SAVE: save it as a PNG to {save}
If a file with that name already exists, save as lop_tuong_ngam_2.png, lop_tuong_ngam_3.png ... in the same folder. Do not edit, move or delete any other file.

TASK: redraw image 1 EXACTLY (same place, same size, same angle, every rib line, dot, thorn, leg and the same outline of the mouth opening), changing ONLY what is inside the mouth: the jaws are now CLOSED in a fierce clenched bite. The upper row and the lower row of cream-yellow pointed fangs bite together and interlock along a zigzag line across the middle of the mouth, so the teeth fill the whole mouth opening; only a few tiny dark-crimson triangles show between the fang tips. Each row is a band of pointed fangs with a dark-brown outline (like the teeth in image 1, but the two rows now meet); no gums, no tongue, no lips. The outline of the mouth opening keeps exactly the same size and shape as in image 1. Everything outside the body stays perfectly flat solid MAGENTA (#FF00FF).

STYLE: exactly the style of image 1 (hand-drawn wobbly dark-brown ink outline, coloured-pencil and wax-crayon grain, flat colours, no shading, no shadows, no glow, no gradients). NO TEXT.

CANVAS: landscape 1536x1024, exactly the same framing as image 1. No frame, no border.
"""


def prompt(code, title, body):
    save = os.path.join(TAI, f"lop_{code}.png")
    return f"""IMAGES (attached in this order; open each from its path):
image 1 = {CONCEPT}: the approved key art of our animated banner "Beetle rodeo" (1536x1024). This is the exact composition to keep.

SAVE: save it as a PNG to {save}
If a file with that name already exists, save as lop_{code}_2.png, lop_{code}_3.png ... in the same folder. Do not edit, move or delete any other file.

TASK: cut the approved banner art (image 1) into animation layers. This picture is {title}.
{body}

{COMMON}
"""


def main():
    os.makedirs(GUI, exist_ok=True)
    for code, (title, body) in LAYERS.items():
        open(os.path.join(GUI, f"lop_{code}.txt"), "w", encoding="utf-8").write(prompt(code, title, body))
    open(os.path.join(GUI, "lop_hat.txt"), "w", encoding="utf-8").write(HAT.format(concept=CONCEPT, save=os.path.join(TAI, "lop_hat.png")))
    open(os.path.join(GUI, "lop_tuong_ngam.txt"), "w", encoding="utf-8").write(
        NGAM.format(body=os.path.join(TAI, "lop_tuong_than.png"), concept=CONCEPT, save=os.path.join(TAI, "lop_tuong_ngam.png")))
    print(len(LAYERS) + 2, "file prompt")


if __name__ == "__main__":
    main()

# -*- coding: utf-8 -*-
"""Tách lớp banner động "Lướt sóng" (concept A, người dùng chọn 2026-12-02) để dựng chuyển động kiểu Clash Royale (cắt mảnh + dời / xoay /
co giãn bằng code): NỀN = trời biển (đứng yên) + CON SÓNG (lớp riêng, cuộn / dâng); TIỀN CẢNH = Tí Tách + ván + vệt nước (lớp riêng,
nhún / nghiêng, phóng vào ở đoạn mở đầu). Ba ảnh cùng bố cục, cùng chỗ, cùng cỡ với concept (tai_ve/concept_dong_a.png).

    py -3 -I ArtGen/Hud/sanh_v4/build_luot_song.py     -> gui_gpt/luot_<bau_troi|song|tuong>.txt
    py -3 -I ArtGen/Hud/sanh_v4/chay.py 3 luot_bau_troi luot_song luot_tuong
    py -3 -I ArtGen/Hud/sanh_v4/cat_luot_song.py       (căn lớp theo concept, tách nền hồng sen, ghi vào game)
"""
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
GUI = os.path.join(HERE, "gui_gpt")
TAI = os.path.join(HERE, "tai_ve")
CONCEPT = os.path.join(TAI, "concept_dong_a.png")
PORTRAIT = os.path.join(PROJ, "ArtGen", "Heroes", "the_tuong", "mau", "ti_tach_1_game.png")

COMMON = """STYLE: exactly the style of image 1 (hand-drawn ink outline in dark brown, coloured-pencil and wax-crayon grain, flat colours, no shading, no shadows, no glow, no gradients). NO TEXT.

CANVAS: landscape 1536x1024, EXACTLY the same framing as image 1: every kept element at the SAME position, SAME size and SAME angle as in image 1, so the layers can be stacked back on top of each other and line up perfectly. Do not move, resize, rotate, crop or redraw the composition differently. No frame, no border."""

LAYERS = {
    "bau_troi": ("THE SKY-AND-SEA BACKGROUND PLATE", """Redraw image 1 with ONLY the background left: the clear blue sky, the round sun, the puffy clouds and the distant sea surface near the bottom. REMOVE completely: the giant curling wave and all its foam, the slime hero, the surfboard, every water splash, droplet and spray, and the seagulls. Where they were, simply continue the sky and the calm sea surface (paint them in naturally, the same colours and hatching). The result is an opaque full picture with no holes."""),
    "song": ("THE GIANT WAVE LAYER", """Redraw ONLY the giant curling turquoise wave of image 1, at exactly its place and size: the whole curl with its white foamy lip arching over, its inner tunnel, the foam at its base, and the foamy water surface running along the bottom of the picture under where the surfboard is. Everything else (sky, sun, clouds, the slime hero, the surfboard, the spray fan behind the board, the seagulls) is NOT drawn: paint it all as perfectly flat solid MAGENTA (#FF00FF). Where the hero and board covered the wave or the water, complete the wave and the water naturally (nothing missing). Never use magenta inside the wave."""),
    "tuong": ("THE HERO LAYER", """Redraw ONLY the slime hero riding its red-and-white striped surfboard, at exactly its place, size and angle in image 1, including its stretched jelly trail flowing back from the speed, its two head bubbles, and the fan of water spray and droplets right behind and under the board. Keep the hero EXACTLY as drawn in image 1, including its EXPRESSION: fierce, determined narrowed eyes (white eye shapes with thick dark rims, their inner top corners slanted down toward the centre like angry brows), the little blue blush strokes under them, the pale spots, the stretched jelly flowing back; no arms, no legs, no mouth. Do not redraw the eyes as plain round ovals. Everything else (sky, sun, clouds, the giant wave, the sea, the seagulls) is NOT drawn: paint it as perfectly flat solid MAGENTA (#FF00FF). Complete the whole surfboard even where the wave foam covered it. Never use magenta inside the hero, board or spray."""),
    # mảnh để rig AtomSpine (người dùng 2026-12-02: "làm bằng atomspine đi xuất ra file atomik"; Tí Tách phải có chuyển động, giọt nước
    # bắn thật): thân Tí Tách, ván, quạt nước toé tách riêng, mỗi mảnh vẽ đủ (phần bị che vẽ liền), cùng chỗ cùng cỡ với lớp luot_tuong
    "than": ("THE SLIME BODY PART", """Redraw ONLY the slime hero's jelly body of image 1, at exactly its place, size and angle: its round jelly dome, its fierce determined narrowed eyes (white eye shapes with thick dark rims slanted down toward the centre), the blue blush strokes, the pale spots, the stretched jelly trail flowing back to the left, and its two small head bubbles above. Draw the WHOLE body bottom too, as a smooth closed jelly edge, even where the surfboard covered it. Do NOT draw the surfboard, the water spray, the wave, the sky or anything else: paint all of that as perfectly flat solid MAGENTA (#FF00FF). Never use magenta inside the slime."""),
    "van": ("THE SURFBOARD PART", """Redraw ONLY the red-and-white striped surfboard of image 1, at exactly its place, size and angle, COMPLETE from tip to tail (draw the whole board, including the parts the slime body and the water spray covered). Do NOT draw the slime, the spray, the wave, the sky or anything else: paint all of that as perfectly flat solid MAGENTA (#FF00FF). Never use magenta inside the board."""),
    "toe": ("THE WATER SPRAY PART", """Redraw ONLY the white-and-cream water spray of image 1 that fans out behind and under the surfboard (the big splash wake and the flying droplets around it), at exactly its place and size, complete (draw it whole where the board or slime covered it). Do NOT draw the slime, the surfboard, the wave, the sky or anything else: paint all of that as perfectly flat solid MAGENTA (#FF00FF). Never use magenta inside the spray."""),
}


def prompt(code, title, body):
    save = os.path.join(TAI, f"luot_{code}.png")
    refs = [f"image 1 = {CONCEPT}: the approved key art of our animated banner \"Surf ride\" (1536x1024; the game shows the window y 286..738). This is the exact composition to keep."]
    # lớp nhân vật: chỉ đính concept (đính thêm chân dung dáng thường thì GPT vẽ lại mắt tròn trơn, mất ánh mắt quả quyết của concept)
    return f"""IMAGES (attached in this order; open each from its path):
{chr(10).join(refs)}

SAVE: save it as a PNG to {save}
If a file with that name already exists, save as luot_{code}_2.png, luot_{code}_3.png ... in the same folder. Do not edit, move or delete any other file.

TASK: cut the approved banner art (image 1) into animation layers. This picture is {title}.
{body}

{COMMON}
"""


def main():
    os.makedirs(GUI, exist_ok=True)
    for code, (title, body) in LAYERS.items():
        open(os.path.join(GUI, f"luot_{code}.txt"), "w", encoding="utf-8").write(prompt(code, title, body))
    print(len(LAYERS), "file prompt")


if __name__ == "__main__":
    main()

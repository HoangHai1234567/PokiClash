# -*- coding: utf-8 -*-
"""Concept BANNER ĐỘNG Tí Tách (người dùng 2026-12-02: "animation của họ rất sáng tạo, riêng hẳn concept mới chứ không bốc tướng có
sẵn cho lên, sáng tạo hơn đi"; học banner động Clash Royale đã mổ, D:\\Ripper\\ClashRoyale\\BAO_CAO.md: mỗi banner là một cảnh có nhân
vật đang làm trò, nền + tiền cảnh, mở đầu bùng nổ rồi lặp nhẹ). Ba hướng cảnh khác hẳn nhau để người dùng chọn; hướng được chọn sẽ tách
lớp (nền, nhân vật, các mảnh chuyển động) rồi dựng chuyển động.

    py -3 -I ArtGen/Hud/sanh_v4/build_concept_dong.py     -> gui_gpt/concept_dong_<a|b|c>.txt
    py -3 -I ArtGen/Hud/sanh_v4/chay.py 3 concept_dong_a concept_dong_b concept_dong_c

Khung banner mới (2026-12-02: dày hơn, dài hơn, bo tròn góc, viền dày; game vẽ viền): ảnh ngang 1536x1024, game lấy cửa sổ y 286..738
(1536 x 452, ~3,4:1). Đường dẫn tính từ chỗ đặt script.
"""
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
GUI = os.path.join(HERE, "gui_gpt")
TAI = os.path.join(HERE, "tai_ve")
STYLE = os.path.join(PROJ, "ArtGen", "Islands", "refs", "world_style.png")
PORTRAIT = os.path.join(PROJ, "ArtGen", "Heroes", "the_tuong", "mau", "ti_tach_1_game.png")
CARD = os.path.join(PROJ, "Assets", "03 Art", "HeroCards", "Resources", "HeroCards", "ti_tach_1.png")
WIN = (286, 738)
LOOK = ("a round cyan-blue WATER SLIME: a soft, slightly lopsided dome of jelly, NO arms, NO legs, NO mouth, white oval eyes with thick "
        "dark-blue rims and no pupils, soft blue blush marks under the eyes, a cluster of pale blue round spots on its lower left side, two "
        "small floating water bubbles above its head")

CONCEPTS = {
    "a": ("Lướt sóng", "SURF RIDE: a giant curling turquoise wave fills the right two thirds of the banner, its white foamy lip arching over "
          "like a tunnel. Our slime rides a small red-and-white striped surfboard down the face of the wave on the left, leaning forward, "
          "eyes narrowed in a fearless grin-like squint (still no mouth), its jelly body stretched back by the speed. A long fan of spray "
          "and droplets trails behind the board; a few seagulls dive along; a bright round sun and two puffy clouds on a clear sky."),
    "b": ("Tiệc bong bóng", "BUBBLE PARTY on a beach at sunset: our slime is the DJ, sitting behind a big pink clam-shell DJ desk with two "
          "pearl turntables, eyes closed happily, its two head bubbles bouncing to the beat. Two speaker towers made of stacked sea "
          "bubbles stand on both sides. In front, a cheerful crowd of little sea creatures (round fish, crabs with raised claws, a "
          "starfish) dance and wave, cut by the bottom edge. Music notes drawn as bubbles float up; string lights of shells across a "
          "warm orange-and-purple sky."),
    "c": ("Rạn san hô", "CORAL REEF DIVE underwater: our slime swims happily through a colourful reef wearing a tiny diving mask, eyes wide "
          "with wonder, a stream of round bubbles rising from it. It has just found an open treasure chest on the sand that spills "
          "pearls and gold coins. Around it: a school of small striped fish curving past, a curious pink octopus peeking from behind "
          "coral, waving seaweed, sea anemones, a sea turtle gliding in the far background, all in clear turquoise water."),
}


def prompt(code, name, scene):
    save = os.path.join(TAI, f"concept_dong_{code}.png")
    y0, y1 = WIN
    return f"""IMAGES (attached in this order; open each from its path):
image 1 = {PORTRAIT}: our HERO, the water slime, exactly as it looks in the game (white background, whole body). Keep this design: {LOOK}.
image 2 = {CARD}: the same hero drawn big in our style on its collectible card. Use it to see how it looks drawn large; do not copy the pose or background.
image 3 = {STYLE}: the game's drawing style (a hand-drawn world map). Use it for the line and colouring style (ink outline, coloured-pencil and crayon hatching) and its cheerful colours; do not copy its layout.

SAVE: save it as a PNG to {save}
If a file with that name already exists, save as concept_dong_{code}_2.png, concept_dong_{code}_3.png ... in the same folder. Do not edit, move or delete any other file.

TASK: draw the KEY ART of an ANIMATED PLAYER BANNER for a mobile monster-battler game: a wide, lively comic scene starring our hero, like the premium animated banners of top mobile games (a whole new illustrated scene with the character doing something fun, not a plain standing pose). The game will later cut this picture into layers and animate them (the wave, spray, crowd, fish, bubbles moving), so make the moving things clear separate shapes. Theme "{name}": {scene}

LAYOUT: landscape 1536x1024, but the game shows only the wide window from y={y0} to y={y1} (the full width, 1536x{y1 - y0}, about 3.4:1). Compose everything for that window. The hero is big and clearly readable even when the banner is shown small (about 640x190 on a phone): the hero about 300 to 380 px tall, placed in the left half. Few big shapes, no tiny busy details. Above y={y0} and below y={y1} just continue the scene (it gets cut off).

KEEP THE HERO DESIGN: same round jelly dome, same face, eyes, blush, spots and head bubbles as image 1; it has no arms, legs or mouth (props may touch or carry it; it does not hold them with hands). Only the pose, expression, camera and props change.

STYLE: hand-drawn on paper with an ink pen: a wobbly DARK-BROWN outline (about #3A2A1E, not pure black), bold on big shapes, thin inside lines; every area coloured with coloured pencil and wax crayon so the crayon grain is clearly visible (like image 3), bright cheerful colours. Flat colouring: every area ONE even colour. No shading, no shadows, no light rays, no highlights, no gloss, no glow, no gradients, no vignette.

NO TEXT AT ALL: no words, letters, numbers, logos or signs.

CANVAS: landscape 1536x1024. No frame, no border, no ribbon, no UI (the game draws a thick frame around the banner).
"""


def main():
    os.makedirs(GUI, exist_ok=True)
    os.makedirs(TAI, exist_ok=True)
    for code, (name, scene) in CONCEPTS.items():
        open(os.path.join(GUI, f"concept_dong_{code}.txt"), "w", encoding="utf-8").write(prompt(code, name, scene))
    print(len(CONCEPTS), "file prompt")


if __name__ == "__main__":
    main()

# -*- coding: utf-8 -*-
"""Concept BANNER ĐỘNG Sọ Thạch Nhi (thach_nhan, dạng so_thach_1, hệ Thổ), tướng khởi đầu: người chơi chọn Sọ Thạch thì được tặng
banner này. Người dùng 2026-12-02: 4 banner cho 4 tướng khởi đầu còn lại, đẹp ngang bản mẫu "Tí Tách lướt sóng", "sáng tạo lên nhé".
Chép và sửa từ ArtGen/Hud/sanh_v4/build_concept_dong.py (bản mẫu, không sửa file đó). Quy trình: skill banner-dong-petclash.

    py -3 -I ArtGen/Hud/sanh_v4/banner_thach_nhan/build_concept.py   -> gui_gpt/concept_<a|b|c>.txt + gui_gpt/HUONG_DAN.md
    py -3 -I ArtGen/Hud/sanh_v4/banner_thach_nhan/chay.py 3 concept_a concept_b concept_c

Ba hướng khác hẳn nhau, mỗi hướng tính sẵn cho các giai đoạn sau: một khối môi trường lớn chuyển động (như con sóng cuộn), nhân vật
làm trò có chỗ nén giãn / chớp mắt / phụ kiện phấp phới, hạt hệ Thổ (đá vụn, bụi, mảnh tinh thể, cát), nền có vật trôi.
Khung: ảnh ngang 1536x1024, game lấy cửa sổ y 286..738 (~3,4:1), khung hình thang (mép trái tràn khỏi màn, mép phải xiên tới ~74 %
bề ngang ở mép dưới). Đường dẫn tính từ chỗ đặt script.
"""
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.normpath(os.path.join(HERE, "..", "..", "..", ".."))
GUI = os.path.join(HERE, "gui_gpt")
TAI = os.path.join(HERE, "tai_ve")
STYLE = os.path.join(PROJ, "ArtGen", "Islands", "refs", "world_style.png")
PORTRAIT = os.path.join(PROJ, "ArtGen", "Heroes", "the_tuong", "mau", "so_thach_1_game.png")
CARD = os.path.join(PROJ, "Assets", "03 Art", "HeroCards", "Resources", "HeroCards", "so_thach_1.png")
WIN = (286, 738)
SLANT_X = 1135  # mép phải khung ở đáy cửa sổ (~0,74 bề ngang)

LOOK = ("a small, stocky FOUR-LEGGED earth beast whose head is hidden inside a HUGE cream-coloured ROCK SKULL (about #FCE0B2): a "
        "lumpy rounded skull with one tall blunt point on top, three or four wavy light-tan sandstone stripes across it and a few thin "
        "crack lines. Faceted AMBER-ORANGE CRYSTALS grow out of it (each crystal has flat facets in two tones, deep orange #F8951A and "
        "golden #FCC036): one LARGE crystal horn on the front of the skull pointing up and forward, one small crystal on top, one big "
        "crystal at the back of the skull, then a row of smaller crystals down its back getting smaller toward its short stubby tail. "
        "ONE big slanted EYE sits in the skull: a light-brown almond with a large dark-brown pupil and a single small white dot, its flat "
        "upper edge slanting down toward the front so it always looks determined. Below the eye a rounded light-tan snout; no visible "
        "mouth, no teeth. Under the skull a short dark-brown body (#7F4F31) with a few small light-tan square speckles, four short thick "
        "legs, each foot with three small yellow claw tips. The skull is about two thirds of its total height. It is seen from the side "
        "(or a slight three-quarter view) facing RIGHT, so only one eye shows")

CONCEPTS = {
    "a": ("Đá Lăn Thần Tốc", "BOULDER RUSH down a mountainside (an extreme-sport stunt): our hero balances on top of a GIANT ROLLING "
          "BOULDER, a round slate-blue-grey stone ball with a few crack lines, about 460 px wide, racing to the RIGHT down a steep slope. "
          "The boulder's top is inside the window and its lower half continues below the window. The hero runs on the spinning boulder "
          "with its four short legs (one front leg reaching forward, one back leg pushing off), leaning forward, eye narrowed and "
          "fearless, and a long RED BANDANA knotted around its neck streams far back in the wind. Behind it, filling the left part of "
          "the picture and the sky above the hero, a huge billowing AVALANCHE: a towering rolling cloud of pale lilac-grey dust built "
          "from big round puffs, with tumbling slate rocks half inside it, its front curling forward over the hero like a breaking wave "
          "of dust. Pebbles, rock chips and a few small orange crystal shards spray off the boulder and fly back; dust puffs burst where "
          "the boulder hits the slope. Right part: the steep slope going down to the right, a deep cobalt-blue sky, two flat-topped "
          "violet mesas far away, two puffy white clouds and one vulture gliding."),
    "b": ("Hội Diều Rồng", "DRAGON-KITE FESTIVAL on a windy hilltop: our hero stands braced on a grassy rocky ridge, all four legs dug "
          "into the ground, leaning back hard against the pull of a HUGE PAPER DRAGON KITE. The kite line is tied around its big crystal "
          "horn (it does not hold it in its mouth) and runs up to the right, pulled tight. The kite fills the right half of the sky: a "
          "big round paper dragon head with painted round eyes and long whiskers, followed by a long chain of 9 round paper segments in "
          "red, turquoise and yellow, each with a little frill, curving in a big S across the sky toward the top right, with long ribbon "
          "streamers trailing from its tail. The hero's eye is determined; a short red-and-yellow festival ribbon tied to the crystal on "
          "its back flaps in the wind. Gusts blow sand, dust and small pebbles off the ridge from under its claws, flying to the right. "
          "Background: a bright aqua-blue sky, puffy white clouds, three small simple kites far away (a diamond, a fish, a bird), a "
          "string of colourful triangle pennant flags swinging across the top left, rolling green hills far below."),
    "c": ("Đảo Đá Bay", "FLOATING SKY ISLANDS at night (a fantasy exploration): our hero is in mid-HOP across a gap high above a sea of "
          "clouds. It has just bounced off a small floating stepping stone (a flat round rock with a tuft of grass, below and behind "
          "the hero, tilting and dropping crumbs of pebbles) and leaps to the right, front legs reaching forward and back legs kicked "
          "back, eye wide and determined, a short TEAL SCARF flapping behind its neck. It is heading for a BIG FLOATING ISLAND that fills "
          "the right part of the picture: a grassy top crowned with a cluster of huge violet AMETHYST crystals, a rocky underside hanging "
          "down like an upside-down cone with dangling roots, and a long ribbon of GOLDEN SAND pouring off its edge and falling into the "
          "clouds below (a sandfall), with puffs of sand dust where it meets the clouds. Small floating rocks and tiny violet and orange "
          "crystal shards drift in the air. Background: one flat deep-indigo night sky with a few small four-point stars, a big pale "
          "yellow crescent moon in the upper middle (not behind the hero's head), two tiny far-away floating islands, and a rolling sea "
          "of soft pale-lavender clouds along the bottom."),
}


def prompt(code, name, scene):
    save = os.path.join(TAI, f"concept_{code}.png")
    y0, y1 = WIN
    return f"""IMAGES (attached in this order; open each from its path):
image 1 = {PORTRAIT}: our HERO, exactly as it looks in the game (white background, whole body, side view facing right). Keep this design: {LOOK}.
image 2 = {CARD}: the same hero drawn big in our style on its collectible card (close-up, purple background). Use it to see how its skull, crystals and eye look drawn large; do not copy the pose or background.
image 3 = {STYLE}: the game's drawing style (a hand-drawn world map). Use it for the line and colouring style (ink outline, coloured-pencil and crayon hatching) and its cheerful colours; do not copy its layout.

SAVE: save it as a PNG to {save}
If a file with that name already exists, save as concept_{code}_2.png, concept_{code}_3.png ... in the same folder. Do not edit, move or delete any other file.

TASK: draw the KEY ART of an ANIMATED PLAYER BANNER for a mobile monster-battler game: a wide, lively comic scene starring our hero, like the premium animated banners of top mobile games (a whole new illustrated scene with the character doing something fun and bold, not a plain standing pose). The game will later cut this picture into layers and animate them (the big moving scenery, the hero, the flying bits, the background things drifting), so draw the moving things as clear separate shapes. Theme "{name}": {scene}

LAYOUT: landscape 1536x1024, but the game shows only the wide window from y={y0} to y={y1} (the full width, 1536x{y1 - y0}, about 3.4:1). Compose everything for that window. The banner frame is a trapezoid: the leftmost 110 px are hidden behind the screen edge, and the lower right corner is cut off along a diagonal from the top-right corner of the window (x=1536, y={y0}) down to (x={SLANT_X}, y={y1}); keep the hero, its face and the key action left of that diagonal and right of x=110. The hero is BIG and clearly readable even when the banner is shown small (about 680x200 on a phone): about 300 to 360 px tall, its whole body between x=170 and x=900. Few big shapes, no tiny busy details. Above y={y0} and below y={y1} just continue the scene (it gets cut off; it is room for the animation).

KEEP THE HERO DESIGN: same rock skull with its stripes, cracks and blunt top point, same amber crystals in the same places, same single slanted eye, same snout, same dark-brown speckled body, four short legs and yellow claw tips as image 1, same colours and proportions (big skull, small body). It has no hands and no visible mouth. Only the pose, expression, camera and props change. Tough, determined and brave, but cute.

STYLE: hand-drawn on paper with an ink pen: a wobbly DARK-BROWN outline (about #3A2A1E, not pure black), bold on big shapes, thin inside lines; every area coloured with coloured pencil and wax crayon so the crayon grain is clearly visible (like image 3), bright cheerful colours. Flat colouring: every area ONE even colour, the crayon strokes are only grain. No shading, no shadows (no cast shadow under the hero or anything), no light rays, no highlights, no gloss, no glow, no gradients, no vignette; only the one small white dot in the eye.

NO TEXT AT ALL: no words, letters, numbers, logos or signs.

CANVAS: landscape 1536x1024. No frame, no border, no ribbon banner, no UI (the game draws a thick frame around the banner).
"""


# Lượt 2 (2026-12-02): lượt 1 đúng tướng, đúng nét nhưng sai cỡ so với khung (viền khung che ~50 px trên / dưới cửa sổ, chỗ nhìn thấy
# chỉ là y 335..688). bo_cuc.py ghép lại chính concept lượt 1 cho đúng cỡ, GPT vẽ lại sạch theo bố cục đó.
BO_CUC = os.path.join(HERE, "bo_cuc")
FIX = {
    "a": ("Image 1 was made by shrinking our first draft and making the boulder bigger, so the hero AND the top of the boulder now fit "
          "the window. The blurred, smeared areas along its edges are only placeholders: continue the scene there (more of the dust "
          "avalanche on the left and top, more sky on the right, the slope at the bottom). Redraw the boulder as one clean big round "
          "rock right under the hero's feet, sitting on the slope, with dust puffs where it touches the ground."),
    "b": ("Image 1 was made by enlarging the hero and its ridge and lifting them, and enlarging the kite. Its pasted patches must "
          "disappear: one continuous grassy ridge ending in a small cliff edge, the green hills beyond it; the kite line is one straight "
          "taut rope from the knot on the hero's horn to the dragon kite's mouth."),
    "c": ("Image 1 was made by shrinking the hero and placing the island, moon and clouds again, so everything fits the window. Redraw "
          "it as one clean scene: the sea of soft pale-lavender clouds fills the bottom of the picture down to the bottom edge, BEHIND "
          "the island; the golden sandfall pours from the island's edge, falls in front of the clouds and disappears into them; the "
          "island's rocky cone and roots hang down in front of the clouds."),
}


def prompt2(code, name, scene):
    save = os.path.join(TAI, f"concept_{code}_v2.png")
    y0, y1 = WIN
    return f"""IMAGES (attached in this order; open each from its path):
image 1 = {os.path.join(BO_CUC, f"bo_cuc_{code}.png")}: the LAYOUT DRAFT of this picture, a rough collage cut from our first draft (1536x1024). Keep its composition exactly: the place, size, pose and direction of the hero and of every big shape. Redraw everything cleanly as one finished illustration: no cut edges, no pasted patches, no smeared or blurred areas.
image 2 = {PORTRAIT}: our HERO, exactly as it looks in the game (white background, whole body, side view facing right). Keep this design: {LOOK}.
image 3 = {CARD}: the same hero drawn big in our style on its collectible card (close-up, purple background). Use it to see how its skull, crystals and eye look drawn large; do not copy the pose or background.
image 4 = {STYLE}: the game's drawing style (a hand-drawn world map). Use it for the line and colouring style (ink outline, coloured-pencil and crayon hatching) and its cheerful colours; do not copy its layout.

SAVE: save it as a PNG to {save}
If a file with that name already exists, save as concept_{code}_v2_2.png, concept_{code}_v2_3.png ... in the same folder. Do not edit, move or delete any other file.

TASK: draw the KEY ART of an ANIMATED PLAYER BANNER for a mobile monster-battler game: a wide, lively comic scene starring our hero, like the premium animated banners of top mobile games. The game will later cut this picture into layers and animate them (the big moving scenery, the hero, the flying bits, the background things drifting), so draw the moving things as clear separate shapes. Theme "{name}": {scene}

{FIX[code]}

LAYOUT: landscape 1536x1024 with the SAME layout as image 1. The game shows only the wide window from y={y0} to y={y1}, and its thick frame covers about 50 px more at the top and bottom of that window, so the part people really see is y=335 to y=688 (and x from 110 to a diagonal that runs from x=1430 at the top to x=1050 at the bottom). Image 1 is already composed for that: keep the hero the same size and in the same place (its top no higher than y=340, its face fully inside the seen part), keep the key shapes where they are. Above and below the window just continue the scene.

KEEP THE HERO DESIGN: same rock skull with its stripes, cracks and blunt top point, same amber crystals in the same places, same single slanted eye, same snout, same dark-brown speckled body, four short legs and yellow claw tips as image 2, same colours and proportions (big skull, small body). It has no hands and no visible mouth. Tough, determined and brave, but cute.

STYLE: hand-drawn on paper with an ink pen: a wobbly DARK-BROWN outline (about #3A2A1E, not pure black), bold on big shapes, thin inside lines; every area coloured with coloured pencil and wax crayon so the crayon grain is clearly visible (like image 4), bright cheerful colours. Flat colouring: every area ONE even colour, the crayon strokes are only grain. No shading, no shadows (no cast shadow under the hero or anything), no light rays, no highlights, no gloss, no glow, no gradients, no vignette; only the one small white dot in the eye.

NO TEXT AT ALL: no words, letters, numbers, logos or signs.

CANVAS: landscape 1536x1024. No frame, no border, no ribbon banner, no UI (the game draws a thick frame around the banner).
"""


def guide():
    lines = [
        "# Banner động Sọ Thạch Nhi (thach_nhan, hệ Thổ): giai đoạn 1, 3 concept",
        "",
        "Người dùng 2026-12-02: banner động cho 4 tướng khởi đầu còn lại, đẹp ngang bản mẫu \"Tí Tách lướt sóng\", sáng tạo.",
        "Mỗi concept một file prompt, gửi GPT (Codex) đường dẫn file là đủ: GPT tự mở ảnh mẫu và tự lưu ảnh "
        "(máy chạy: `py -3 -I ArtGen/Hud/sanh_v4/banner_thach_nhan/chay.py 3`).",
        "",
        "## Ảnh mẫu (cùng thứ tự trong mọi file)",
        "",
        f"1. `{PORTRAIT}`: Sọ Thạch Nhi trong game, nền trắng, nhìn ngang quay phải: sọ đá kem có vân sọc nâu nhạt và vết nứt, "
        "tinh thể hổ phách cam (sừng lớn phía trước, một viên trên đỉnh, một viên to sau sọ, hàng nhỏ dọc lưng), một mắt xếch nâu, "
        "thân nâu sẫm có chấm vuông, bốn chân ngắn, móng vàng (820x1024).",
        f"2. `{CARD}`: ảnh thẻ cận mặt, nền tím vân chì (384x480).",
        f"3. `{STYLE}`: bản đồ thế giới vẽ tay, nét mực nâu, vân chì sáp (1024x1536).",
        "",
        "## File prompt và chỗ lưu (ngang 1536x1024, game lấy cửa sổ y 286..738)",
        "",
    ]
    for code, (name, _) in CONCEPTS.items():
        lines.append(f"- `{os.path.join(GUI, f'concept_{code}.txt')}` -> `{os.path.join(TAI, f'concept_{code}.png')}`: {name}")
    lines += [
        "",
        "## Lượt 2: vẽ lại theo bố cục ghép (lượt 1 sai cỡ so với khung)",
        "",
        "Viền khung che thêm ~50 px trên / dưới cửa sổ, chỗ thấy thật là y 335..688. `bo_cuc.py` thu / dời mảnh của chính concept lượt 1 "
        "(`bo_cuc\\bo_cuc_<a|b|c>.png`, 1536x1024, ghép thô: mép cắt, lề mờ) làm ảnh mẫu 1; ảnh mẫu 2..4 như trên.",
        "",
    ]
    for code, (name, _) in CONCEPTS.items():
        lines.append(f"- `{os.path.join(GUI, f'concept_{code}_v2.txt')}` -> `{os.path.join(TAI, f'concept_{code}_v2.png')}`: {name}")
    lines += [
        "",
        "## Cách kiểm",
        "",
        "- Đúng tướng: sọ đá kem có sọc + nứt, tinh thể cam đúng chỗ, một mắt xếch, thân nâu bốn chân, móng vàng; không thêm miệng, tay.",
        "- Nét vẽ tay viền nâu sẫm, vân chì sáp; tô phẳng, không bóng (kể cả bóng dưới chân), không sáng, không quầng, không gradient.",
        "- Không chữ, không khung. Tướng to (300–360 px), nằm giữa x 170–900 trong cửa sổ y 286..738; góc dưới phải (sau đường chéo "
        "từ góc trên phải xuống x≈1135 ở đáy) không có thứ quan trọng.",
        "- Khối cảnh lớn chuyển động (tuyết lở bụi / diều rồng / đảo bay + thác cát) là hình rõ, tách được lớp.",
        "",
        "## Câu sửa nhanh (gen_codex.py --note \"...\")",
        "",
        "- \"Keep the hero exactly like image 1: cream rock skull with stripes, amber crystals, one slanted eye, dark-brown body.\"",
        "- \"Remove every shadow under the hero and objects; flat colours only.\"",
        "- \"Make the hero bigger (about 340 px tall) and keep it between x=170 and x=900.\"",
        "- \"Remove all text and letters.\"",
    ]
    return "\n".join(lines) + "\n"


def main():
    os.makedirs(GUI, exist_ok=True)
    os.makedirs(TAI, exist_ok=True)
    for code, (name, scene) in CONCEPTS.items():
        open(os.path.join(GUI, f"concept_{code}.txt"), "w", encoding="utf-8").write(prompt(code, name, scene))
        if os.path.exists(os.path.join(BO_CUC, f"bo_cuc_{code}.png")):
            open(os.path.join(GUI, f"concept_{code}_v2.txt"), "w", encoding="utf-8").write(prompt2(code, name, scene))
    open(os.path.join(GUI, "HUONG_DAN.md"), "w", encoding="utf-8").write(guide())
    print(len(CONCEPTS), "file prompt (+ lượt 2 nếu có bo_cuc/) +", "HUONG_DAN.md")


if __name__ == "__main__":
    main()

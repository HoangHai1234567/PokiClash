# -*- coding: utf-8 -*-
"""Concept BANNER ĐỘNG Thiết Tinh Nhi (`bo_cap`, dạng `tinh_sat_1`, tướng khởi đầu hệ Kim). Chép từ ../build_concept_dong.py (bản mẫu
"Tí Tách lướt sóng", người dùng duyệt 2026-12-02); người dùng 2026-12-02: 4 banner tướng khởi đầu còn lại đẹp ngang bản mẫu, "sáng tạo lên
nhé". Ba hướng khác hẳn nhau (hành động / lễ hội / kỳ ảo), không lặp ý lướt sóng; mỗi hướng có một khối môi trường lớn chuyển động được,
nhân vật làm trò, hạt hệ Kim, vật trôi ở nền (skill banner-dong-petclash).

    py -3 -I ArtGen/Hud/sanh_v4/banner_bo_cap/build_concept.py     -> gui_gpt/concept_bo_cap_<a|b|c>.txt + HUONG_DAN.md
    py -3 -I ArtGen/Hud/sanh_v4/banner_bo_cap/chay.py 3

Khung: ảnh ngang 1536x1024, game lấy cửa sổ y 286..738 (~3,4:1). Ở sảnh ~7 % trái bị che, mép phải xiên từ góc trên phải xuống ~74 % bề
ngang ở mép dưới, dải tên đen đè mép dưới trái. Đường dẫn tính từ chỗ đặt script.
"""
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.normpath(os.path.join(HERE, "..", "..", "..", ".."))
GUI = os.path.join(HERE, "gui_gpt")
TAI = os.path.join(HERE, "tai_ve")
STYLE = os.path.join(PROJ, "ArtGen", "Islands", "refs", "world_style.png")
PORTRAIT = os.path.join(PROJ, "ArtGen", "Heroes", "the_tuong", "mau", "tinh_sat_1_game.png")
CARD = os.path.join(PROJ, "Assets", "03 Art", "HeroCards", "Resources", "HeroCards", "tinh_sat_1.png")
WIN = (286, 738)
# Soi bằng mắt ảnh trong game + ảnh thẻ (2026-12-02); 9 tinh thể + đuôi 3 tinh thể theo rig gốc (ArtGen/Spine/inbox/tinh_sat_ghichu.md).
LOOK = ("a small round IRON-CRYSTAL SPIRIT: a soft cream-white (ivory) egg-shaped puffball body, a little wider at the bottom, with two tiny "
        "stubby cream nubs for hands at its sides and two tiny rounded cream feet; big amber-gold oval eyes with thick navy-blue rims and one "
        "small white dot each, thick slanted navy eyebrows in a determined frown, a small navy smirk with ONE tiny white fang on the viewer's "
        "right; a small pale-blue four-pointed sparkle star on each cheek. Around its body float faceted periwinkle-blue crystal shards drawn "
        "with straight facet lines (they overlap the body edge a little): three on top of its head like a jagged crown (a big one leaning "
        "left, a small one in the middle over the forehead, a big one on the right), one long pointed wing-like shard sticking out sideways "
        "on each side at eye level, and one small pale-aqua shard under each wing; under its bottom hangs a short lilac-purple crystal tail "
        "(a tiny stem shard, a diamond-shaped shard and a long pointed lilac tip shard)")

# (tên, cảnh, các thứ sẽ chuyển động)
CONCEPTS = {
    "a": ("Mine-Cart Stunt",
          "MINE-CART STUNT in a sunny red-rock canyon. Our hero rides a bright RED riveted mine cart that has just launched off the end "
          "of a broken wooden roller-coaster rail and flies across a gap to the right, nose tilted up. The hero sits in the cart (the cart "
          "hides its feet and tail), leaning forward with both tiny stubby hands thrown up, eyebrows in a fierce frown, smirking with its "
          "fang, eyes wide open and focused; its crystal shards are blown back and trail behind it from the speed. A big fan of short "
          "yellow-orange METAL SPARKS and little star-shaped glints sprays back from the cart's iron wheels. On the right, a huge "
          "WATERFALL OF GOLD COINS thunders out of an old mine tunnel high in the cliff and pours straight down into the canyon, coins "
          "bouncing up where it lands: one big flowing mass of gold, clearly drawn as many falling coins, its top starting above the "
          "window. The rail track on tall wooden trestles sweeps in from the lower left; a few big mint-green crystal clusters grow out "
          "of the red rocks; puffy cream clouds drift across a flat warm peach-orange sky; two small birds glide. Colours: warm "
          "terracotta red rock, peach sky, gold, mint green, the red cart; keep large blue areas away from the hero.",
          "the coin waterfall, the sparks, the cart bouncing, the clouds and birds"),
    "b": ("Brass Parade",
          "BRASS CARNIVAL PARADE on a festive street at dusk. Our hero stands on the front of a parade float covered in big paper "
          "flowers and blows, cheeks puffed round, eyebrows fierce, eyes open and determined, into the mouthpiece of a GIGANTIC shiny "
          "BRASS HORN: a cartoon sousaphone far bigger than the hero, its fat tube loops BEHIND the hero (never covering its face or "
          "body; only the mouthpiece touches its mouth, its tiny hands press the valves) and ends in an enormous flared bell, wider than "
          "the hero, pointing up to the right. The tube bulges like rubber with the blast. Out of the bell bursts a huge swirling STREAM "
          "of rainbow confetti, curly ribbons, spinning gold coins, little silver stars and round music-note shapes that sweeps across "
          "the right half of the banner in one big S-curve. Strings of triangle pennant flags (magenta, teal, yellow) hang across the "
          "top; a few balloons float up; a flat warm coral-pink evening sky with two soft clouds; rooftops and lantern poles far in the "
          "background. Colours: coral pink, magenta, teal, brass gold; keep large blue areas away from the hero.",
          "the confetti stream, the bulging horn, the hero puffing, the pennants, the balloons and clouds"),
    "c": ("Sleeping Dragon's Hoard",
          "TREASURE HEIST in a giant cave. Our hero stands proudly on top of a big mountain of GOLD COINS, holding a huge faceted RED "
          "RUBY (bigger than its head) raised up beside its head in one tiny stubby hand like a trophy (the hand stays tiny, no long "
          "arm), eyebrows set, smirking triumphantly with its fang, eyes open and sly, crystal shards fanned out proudly. Right behind "
          "it on the right lies a GIGANTIC SLEEPING JADE-GREEN DRAGON, cute and round, not scary: its big friendly head rests on the "
          "coins in the middle-right of the window with its snout toward the hero, eyes closed in deep sleep, two round puffs of smoke "
          "snoring out of its nostrils; its long scaly body and spiky tail curl around the hoard and across the back of the cave (one big "
          "shape). Coins slide down the pile; a golden goblet, a crown and gems stick out of it; flat four-pointed sparkle stars twinkle "
          "on the gold. The cave walls are deep plum purple with big amber crystal clusters and hanging stalactites; a few small bats "
          "flutter and glitter motes float. Colours: gold, jade green, deep plum, ruby red; keep large blue areas away from the hero.",
          "the dragon breathing and its tail, the smoke puffs, the sliding coins, the sparkles, the bats"),
}


# Sửa bố cục sau lượt đầu (2026-12-02): A1 để tướng + xe cao ~625 px, vương miện và mắt nằm trên cửa sổ (mặt bị cắt nửa); A2 vừa cửa sổ
# nhưng tướng nhỏ, xe to, đứng thẳng mất vẻ lao. A3: tướng to, mặt rõ, nhưng thác xu dạt sang phải vào chỗ mép xiên cắt, xe tụt dưới
# cửa sổ, vương miện đổi dáng (tinh thể giữa to ra). A4: thác xu kéo vào giữa cửa sổ ngay sau tướng, xe nhỏ vẫn thấy bánh, giữ vương miện.
LAYOUT_FIX = {
    "a": " IMPORTANT, everything that matters must be inside the window y=286..738: (1) The hero is bigger than its cart: round body "
         "about 230 px tall, crown tips at about y=300, eyes at about y=490, centred around x=480. (2) The small cart (about 300 px wide) "
         "is in MID-AIR, tilted a little nose-up: its rim at about y=600 (hiding only the lower part of the body), its wheels at about "
         "y=690, clearly visible and not cut off. (3) The broken rail end it just jumped from is at the lower left (x=130..330, y=640..738), "
         "the sparks spray back from the wheels toward it. (4) The GOLD COIN WATERFALL is in the MIDDLE of the window, right behind and "
         "to the right of the hero, between about x=820 and x=1180: it pours from a mine tunnel above the window (y<286) straight down "
         "and lands in a burst of bouncing coins at about y=650..738. Right of x=1200 only red cliffs and sky. (5) Keep the crown "
         "crystals as in image 1 (big left, small middle, big right); only the two wing shards sweep back in the wind, with speed lines "
         "behind the hero; it leans forward with one tiny hand thrown up.",
}


def prompt(code, name, scene, moving):
    save = os.path.join(TAI, f"concept_bo_cap_{code}.png")
    y0, y1 = WIN
    fix = LAYOUT_FIX.get(code, "")
    return f"""IMAGES (attached in this order; open each from its path):
image 1 = {PORTRAIT}: our HERO, a small iron-crystal spirit, exactly as it looks in the game (white background, whole body). Keep this design: {LOOK}.
image 2 = {CARD}: the same hero drawn big in our style on its collectible card (face close-up). Use it to see how its face, eyes, fang and crystals look drawn large; do not copy the pose or background.
image 3 = {STYLE}: the game's drawing style (a hand-drawn world map). Use it for the line and colouring style (ink outline, coloured-pencil and crayon hatching) and its cheerful colours; do not copy its layout.

SAVE: save it as a PNG to {save}
If a file with that name already exists, save as concept_bo_cap_{code}_2.png, concept_bo_cap_{code}_3.png ... in the same folder. Do not edit, move or delete any other file.

TASK: draw the KEY ART of an ANIMATED PLAYER BANNER for a mobile monster-battler game: a wide, lively comic scene starring our hero, like the premium animated banners of top mobile games (a whole new illustrated scene with the character doing something fun and bold, not a plain standing pose). The game will later cut this picture into layers and animate them ({moving}), so make the moving things clear separate shapes. Theme "{name}": {scene}

LAYOUT: landscape 1536x1024, but the game shows only the wide window from y={y0} to y={y1} (the full width, 1536x{y1 - y0}, about 3.4:1). Compose everything for that window. The hero is big and clearly readable even when the banner is shown small (about 680x200 on a phone): its round body about 240 to 300 px tall (the crystals reach further), the whole hero between about x=160 and x=920, its face and eyes between y=330 and y=640. The left 110 px of the picture is hidden in the game. Inside the window the frame cuts off the lower-right corner along a diagonal from the window's top-right corner (1536,{y0}) down to about (1130,{y1}): put only scenery there. Few big shapes, no tiny busy details. Above y={y0} and below y={y1} just continue the scene (it gets cut off).{fix}

KEEP THE HERO DESIGN: same cream egg-shaped body, same face (amber eyes with navy rims, navy frown eyebrows, smirk with one tiny fang), same cheek sparkle stars, same periwinkle crown and wing crystals, pale-aqua lower shards and lilac tail as image 1, same proportions. Its hands stay tiny stubby nubs: no long arms, no fingers, no legs. Only the pose, expression, camera and props change. It looks bold and ready for action, cute, not scary.

STYLE: hand-drawn on paper with an ink pen: a wobbly DARK-BROWN outline (about #3A2A1E, not pure black), bold on big shapes, thin inside lines; every area coloured with coloured pencil and wax crayon so the crayon grain is clearly visible (like image 3), bright cheerful colours. Flat colouring: every area ONE even colour. No shading, no shadows, no light rays, no highlights or shine on metal, gold or gems (only the one small white dot in each eye), no gloss, no glow, no gradients, no vignette.

NO TEXT AT ALL: no words, letters, numbers, logos or signs.

CANVAS: landscape 1536x1024. No frame, no border, no ribbon, no UI (the game draws a thick frame around the banner).
"""


GUIDE = """# Banner động Thiết Tinh Nhi (`bo_cap`): giai đoạn 1, 3 concept

Mỗi lượt một file prompt, gửi GPT (Codex) đường dẫn file là đủ: GPT tự mở ảnh mẫu ghi trong file và tự lưu ảnh. Chạy cả ba:
`py -3 -I ArtGen/Hud/sanh_v4/banner_bo_cap/chay.py 3`.

## Ảnh mẫu (chung cho cả ba)

1. `{portrait}`: Thiết Tinh Nhi trong game, 820x1024 nền trắng, cả người: thân tròn trắng kem, mắt vàng viền xanh đậm, cười một răng nanh,
   vương miện 3 tinh thể xanh lam, 2 cánh tinh thể, 2 tinh thể xanh ngọc nhỏ, đuôi tinh thể tím.
2. `{card}`: ảnh thẻ 384x480, cận mặt trên nền vàng đất.
3. `{style}`: bản đồ thế giới vẽ tay 1024x1536 (nét mực nâu, vân chì sáp).

## File prompt và chỗ lưu

{rows}

## Cách kiểm

- Đúng tướng: thân kem, mắt vàng viền xanh đậm, lông mày cau, một răng nanh, sao trên má, đủ tinh thể (vương miện 3, cánh 2, xanh ngọc 2,
  đuôi tím); tay chỉ là mẩu tròn nhỏ, không mọc tay dài.
- Nét: viền nâu sẫm rung tay, chì màu sáp, tô phẳng; không bóng, không ánh kim, không quầng sáng; không chữ, không khung.
- Bố cục: trong cửa sổ y 286..738 tướng to ở khoảng x 160..920, mặt rõ; góc dưới phải (mép xiên) chỉ có cảnh.

## Câu sửa nhanh (gen_codex.py --note "...")

- "Keep the hero exactly as image 1: tiny stubby hands only, all crystals, amber eyes, one fang."
- "Remove all shading, shine and highlights on gold, gems and metal: flat colours only."
- "Remove all text, letters and numbers."
- "Make the hero bigger and move it left so it sits between x=160 and x=920 inside the window y=286..738."
"""


def main():
    os.makedirs(GUI, exist_ok=True)
    os.makedirs(TAI, exist_ok=True)
    rows = []
    for code, (name, scene, moving) in CONCEPTS.items():
        f = os.path.join(GUI, f"concept_bo_cap_{code}.txt")
        open(f, "w", encoding="utf-8").write(prompt(code, name, scene, moving))
        rows.append(f"- `{f}` -> `{os.path.join(TAI, f'concept_bo_cap_{code}.png')}`: {code.upper()} {name}")
    open(os.path.join(GUI, "HUONG_DAN.md"), "w", encoding="utf-8").write(
        GUIDE.format(portrait=PORTRAIT, card=CARD, style=STYLE, rows="\n".join(rows)))
    print(len(CONCEPTS), "file prompt")


if __name__ == "__main__":
    main()

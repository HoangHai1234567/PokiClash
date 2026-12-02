# -*- coding: utf-8 -*-
"""Concept BANNER ĐỘNG Cầu Gai Nhí (tien_la_1, tướng khởi đầu hệ Mộc), giai đoạn 1: 3 hướng cho người dùng chọn.

Chép và sửa từ ../build_concept_dong.py (bản mẫu Tí Tách lướt sóng, đã duyệt 2026-12-02). Người dùng: 4 banner tướng khởi đầu còn lại
đẹp ngang bản mẫu, "sáng tạo lên nhé". Mỗi hướng phải tính trước cho giai đoạn rig (skill banner-dong-petclash): một khối lớn chuyển
động được (vai trò con sóng cuộn), nhân vật có chỗ nén giãn + phụ kiện phấp phới, hạt Mộc bay được, nền có vật trôi.

Cầu Gai KHÔNG CÓ MẮT (mặt chỉ là cái miệng to): không có chớp mắt, thay bằng miệng đớp / gầm và vương miện cánh hoa phấp phới.

    py -3 -I ArtGen/Hud/sanh_v4/banner_tien_la/build_concept.py     -> gui_gpt/concept_<a|b|c>.txt
    py -3 -I ArtGen/Hud/sanh_v4/banner_tien_la/chay.py 3            -> tai_ve/concept_<a|b|c>.png
    py -3 -I ArtGen/Hud/sanh_v4/banner_tien_la/xem_concept.py       -> xem_concept.jpg

Khung 1536x1024, game lấy cửa sổ y 286..738 (~3,4:1). Khung game hình thang: ~7% trái tràn khỏi màn, mép phải xiên từ góc trên phải
xuống ~74% bề ngang ở mép dưới. Đường dẫn tính từ chỗ đặt script.
"""
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.normpath(os.path.join(HERE, "..", "..", "..", ".."))
GUI = os.path.join(HERE, "gui_gpt")
TAI = os.path.join(HERE, "tai_ve")
STYLE = os.path.join(PROJ, "ArtGen", "Islands", "refs", "world_style.png")
PORTRAIT = os.path.join(PROJ, "ArtGen", "Heroes", "the_tuong", "mau", "tien_la_1_game.png")
CARD = os.path.join(PROJ, "Assets", "03 Art", "HeroCards", "Resources", "HeroCards", "tien_la_1.png")
W = 1536
WIN = (286, 738)
LEFT_HIDE = round(W * 0.07)      # ~7% trái bị che ở sảnh
SLANT_BOTTOM = round(W * 0.74)   # mép phải xiên tới đây ở đáy cửa sổ
HERO_X = (round(W * 0.10), round(W * 0.60))

LOOK = ("a round, slightly egg-shaped green BARREL-CACTUS creature: medium leaf-green body (about #4CBA67) with a few dark-green vertical "
        "rib lines curving over it from top to bottom, small round cream-yellow dots along the ribs, and a few short cream-yellow cone "
        "thorns sticking out of the body; on top of its head a crown of about seven pointed hot-pink petals (about #F54E83), each petal "
        "with one darker vein line, standing up in a row like a fringe; NO EYES and NO NOSE at all: the front of the body is one HUGE "
        "wide-open mouth that fills most of the lower two thirds of the front, with a thick cream-yellow band of teeth along the top "
        "and along the bottom whose inner edges are jagged zigzag fangs (they look a little drippy), and a deep crimson-magenta inside "
        "(about #981944), no tongue; two short thick arms, each built from three stacked rounded green rings ending in a round green "
        "fist with three big cream-yellow cone spikes; two short stumpy green legs with three cream-yellow toe claws each")

CONCEPTS = {
    "a": ("Rodeo bọ tê giác", "BEETLE RODEO",
          "a BEETLE RODEO in a windy autumn meadow at golden hour. Our hero rides bareback on a HUGE bucking RHINOCEROS BEETLE that rears "
          "up to the right with its front legs kicking in the air. The beetle has a flat deep violet-blue shell (one even colour), a big "
          "curved horn with an orange tip, and its two shell halves popped open with thin pale-lilac wings buzzing out behind; it fills "
          "the middle of the banner (roughly x=250 to x=1050), its head and horn up at the right around x=850 to 1050, its back legs and "
          "lower body running off the bottom of the window. The hero sits on the beetle's back in the left half, leaning forward, one "
          "spiky fist gripping a thick green vine rein looped around the horn, the other fist raised high swinging a lasso of flowering "
          "vine (a big loop with small pink flowers) above its head; its huge mouth wide open in a fearless battle roar, its pink petal "
          "crown blown back by the wind. A big billowing cloud of tan dust and swirling orange, red and yellow autumn leaves is kicked up "
          "under and behind the beetle; a few leaves and loose pink petals fly past in front. Background: one flat warm orange-amber sky "
          "colour, a big pale-yellow sun disc near the top right, low rolling hills of tall golden grass, two puffy cream clouds."),
    # Lượt 2 của A (concept_a.png lượt 1: tướng chỉ ~250 px kể cả cánh, thân ~170 px; sừng bọ dài cong như đuôi bọ cạp): máy quay sát
    # hơn, tướng to nhất khung, giải phẫu bọ tê giác rõ (đầu ở mép phải thân, sừng ngắn dày mọc từ đầu).
    "a2": ("Rodeo bọ tê giác", "BEETLE RODEO (CLOSE-UP)",
           "a BEETLE RODEO in a windy autumn meadow at golden hour, seen from CLOSE UP. Our hero rides bareback on a giant RHINOCEROS "
           "BEETLE that gallops and bucks to the right. The camera is so close that the beetle's belly and legs are cut off by the "
           "bottom of the window and the HERO is the biggest, clearest thing in the picture: the hero is about 340 px tall from the "
           "petal tips to its feet, its body about 250 px wide, its huge mouth facing the viewer in three-quarter view. BEETLE ANATOMY "
           "(side view, facing right): a big rounded body with a flat deep violet-blue shell (one even colour) whose two shell halves "
           "are lifted open with two thin pale-lilac wings buzzing out behind (left); in front of the body a small head; from the "
           "TOP OF THE HEAD (the front, right end of the beetle, never from its rear) rises ONE short thick rhinoceros HORN curving "
           "upward like a hook, about as tall as the hero's body, dark violet with an orange tip; six short violet legs, the two front "
           "legs kicking up in the air. The hero sits on the middle of the beetle's back, around x=250..650, leaning forward, one "
           "spiky fist gripping a short thick green vine rein looped around the horn, the other fist raised high swinging a lasso of "
           "flowering vine (a loop with small pink flowers) just above its head; its huge mouth wide open in a fearless battle roar, "
           "its pink petal crown blown back by the wind. A big billowing cloud of tan dust and swirling orange, red and yellow autumn "
           "leaves is kicked up behind the beetle (left); a few leaves and loose pink petals fly past. Background: one flat warm "
           "orange-amber sky colour, a pale-yellow sun disc inside the window near its top right (around x=1250, y=390), low hills of tall golden grass far behind, one puffy "
           "cream cloud."),
    # Lượt 3 của A (concept_a2.png: bọ đúng giải phẫu, tướng to, nhưng cả cảnh nằm thấp: đầu bọ, mặt bọ ở dưới cửa sổ, trong cửa sổ chỉ
    # thấy tướng + mẩu sừng, không đọc ra "cưỡi bọ"; trời có vệt đổi màu ngang ở y≈305): ghi toạ độ cho đầu bọ, mặt bọ nằm trong cửa sổ.
    "a3": ("Rodeo bọ tê giác", "BEETLE RODEO (CLOSE-UP)",
           "a BEETLE RODEO in a windy autumn meadow at golden hour, seen from close up. Our hero rides bareback on a giant RHINOCEROS "
           "BEETLE that gallops and bucks to the right. THE WHOLE STORY MUST READ INSIDE THE SHORT WINDOW y=286..738: the hero, the "
           "beetle's head with its face and the horn are all inside it. POSITIONS: the hero sits on the beetle's back on the left, "
           "about 300 px tall, its petal tips at about y=300 and its feet at about y=600, around x=220..560, its huge mouth facing the "
           "viewer in three-quarter view. BEETLE ANATOMY (side view, facing right): a big rounded body with a flat deep violet-blue shell "
           "(one even colour), the top of its back at about y=590 right under the hero, the body spanning about x=120..800, its belly "
           "and back legs running off below the window; its two shell halves are lifted open with two thin pale-lilac wings buzzing out "
           "to the left behind the hero (about x=60..300, y=520..700); at the FRONT (right end) a rounded head at about x=780..990, "
           "y=520..720, with one small determined eye and short mandibles, its whole face inside the window; from the TOP OF THE HEAD "
           "rises ONE thick rhinoceros HORN curving up like a hook to about y=340 (around x=950..1060), dark violet with an orange tip; "
           "the two front legs kick forward in the air at about x=980..1120, y=640..730. The hero leans forward, one spiky fist gripping "
           "a short thick green vine rein tied around the horn, the other fist raised high swinging a lasso of flowering vine (a loop "
           "with small pink flowers) at the upper left side of its head (about x=120..340, y=300..420); mouth wide open in a fearless "
           "battle roar, its pink petal crown blown back by the wind. A billowing cloud of tan dust and swirling orange, red and yellow "
           "autumn leaves is kicked up behind (left); a few leaves and loose pink petals fly past. Background: ONE flat warm "
           "orange-amber sky colour everywhere (no band, no change of colour), a pale-yellow sun disc at about (1250, 400), low hills of "
           "tall golden grass far behind at about y=600..740, one puffy cream cloud at the top right."),
    "b": ("Múa lân đêm hội", "LION DANCE FESTIVAL",
          "a LION DANCE at a night lantern festival. Our hero performs as the dancing lion: its own huge toothy mouth is the lion's mouth "
          "and its pink petal crown is the lion's mane (it wears NO lion mask or head costume). Tied on its back, just behind the petal "
          "crown, it wears a long lion-dance CLOAK: bright red cloth with a simple pattern of big gold scales and a fluffy white fringe "
          "along the edges, streaming far behind it to the right in a few big S-shaped folds like a festival banner in the wind, ending "
          "in a fluffy gold-and-white tail; the cloak only attaches on its back, so the whole front with the mouth, both arms and the "
          "petal crown stay fully visible. The hero is caught MID-LEAP from one tall wooden pole to the next (round-topped red stilt "
          "poles of different heights rising from the bottom of the picture), arms flung out, legs tucked, mouth wide open in a proud "
          "triumphant shout. Night sky: one flat deep indigo-violet colour (no gradient); two or three big firework bursts drawn as giant "
          "pink and white flower blossoms made of petal shapes (flat shapes, no glow, no sparkle); golden round paper lanterns floating "
          "up; a string of round red lanterns crossing the top; a big pale cream moon at the top right. Pink plum-blossom petals and "
          "small gold paper confetti swirl around the hero."),
    "c": ("Khinh khí cầu bồ công anh", "DANDELION BALLOON VOYAGE",
          "a DANDELION BALLOON VOYAGE above a sea of clouds. Our hero is a brave sky explorer standing in a small round basket made from "
          "half a walnut shell (the basket rim is at the hero's lower belly, BELOW the mouth, so the whole mouth, both arms and the petal "
          "crown show). The basket is carried by a GIANT fluffy white DANDELION SEED HEAD used as a balloon: a big round ball of white "
          "feathery seeds on a bent green stem, tied to the basket with three vine ropes; the wind pulls the dandelion ahead and up to "
          "the right, so it fills the upper middle of the banner (roughly x=600 to x=1100, its top may be cut by the top of the window), "
          "and little dandelion seeds break off it and float away on the wind. The hero leans out over the rim on the left, one spiky "
          "fist pointing ahead to the right, mouth wide open in a bold 'onward!' shout, its pink petal crown streaming in the wind; a "
          "small orange pennant (plain, no symbol) flutters on the basket. Ahead on the right, a small floating island of terracotta rock "
          "with a giant pink flower on top and a thin white waterfall pouring off its edge; far away two more tiny floating islands; "
          "fluffy cream clouds drifting below and around; a small flock of yellow butterflies. One flat soft periwinkle-lavender sky "
          "colour with peach-coloured cloud tops."),
    # Lượt 2 của B (concept_b.png lượt 1: dây đèn lồng, trăng, pháo hoa nằm hết trên cửa sổ, cột chỉ ló một đỉnh, trong cửa sổ chỉ còn
    # tướng + áo trên nền chàm trống): dời mọi thứ của lễ hội vào trong cửa sổ, bỏ trăng.
    "b2": ("Múa lân đêm hội", "LION DANCE FESTIVAL",
           "a LION DANCE at a night lantern festival. Our hero performs as the dancing lion: its own huge toothy mouth is the lion's "
           "mouth and its pink petal crown is the lion's mane (it wears NO lion mask or head costume). Tied on its back, just behind the "
           "petal crown, it wears a long lion-dance CLOAK: bright red cloth with a simple pattern of big gold scales and a fluffy white "
           "fringe along the edges, streaming far behind it to the right in two or three big S-shaped folds like a festival banner in "
           "the wind (to about x=1150), ending in a fluffy gold-and-white tail; the cloak only attaches on its back, so the whole front "
           "with the mouth, both arms and the petal crown stay fully visible. The hero is caught MID-LEAP flying to the LEFT, from one "
           "tall red stilt pole to another, arms flung out, legs tucked, mouth wide open in a proud triumphant shout; the hero is about "
           "320 px tall, around x=280..680, y=300..640. EVERYTHING OF THE FESTIVAL MUST BE INSIDE THE SHORT WINDOW y=286..738 (nothing "
           "important above or below it): a string of round red paper lanterns with gold tassels hangs across the very top of the "
           "window (lanterns centred around y=330, their tops may be cut); three round-topped red stilt poles with gold caps rise from "
           "below, their tops INSIDE the window: the landing pole at the left under the hero (x=200, top at y=650), the take-off pole "
           "at the right under the cloak (x=880, top at y=690), a third shorter one at x=1060 (top at y=720); two big firework bursts "
           "drawn as giant pink and white flower blossoms made of petal shapes (flat shapes, no glow, no sparkle) in the open sky, one "
           "above the cloak around (900, 380) about 200 px wide and one behind the hero's raised arm around (180, 400) about 160 px "
           "wide; three small golden paper lanterns floating up between them. No moon. Night sky: one flat deep indigo-violet colour "
           "(no gradient). Pink plum-blossom petals and small gold paper confetti swirl around the hero."),
    # Lượt 2 của C (concept_c.png lượt 1 đẹp, nhưng thác của đảo bay rơi vào tam giác dưới phải bị khung cắt, bồ công anh lộ nửa dưới):
    # bồ công anh hạ thấp vào cửa sổ, đảo bay dời sang trái.
    "c2": ("Khinh khí cầu bồ công anh", "DANDELION BALLOON VOYAGE",
           "a DANDELION BALLOON VOYAGE above a sea of clouds. Our hero is a brave sky explorer standing in a small round basket made "
           "from half a walnut shell (the basket rim is at the hero's lower belly, BELOW the mouth, so the whole mouth, both arms and "
           "the petal crown show). The basket is carried by a GIANT fluffy white DANDELION SEED HEAD used as a balloon: a round ball of "
           "white feathery seeds on a bent green stem, tied to the basket with three vine ropes; the wind pulls it ahead and up to the "
           "right: the ball is centred around (830, 400), about 420 px wide, so MOST OF IT IS INSIDE THE WINDOW (only its top may be "
           "cut); little dandelion seeds break off it and float away on the wind to the right. The hero is about 330 px tall without "
           "the basket, around x=250..640, leaning out over the rim, one spiky fist pointing ahead to the right, the other fist holding "
           "a rope, mouth wide open in a bold 'onward!' shout, its pink petal crown streaming in the wind; a small orange pennant (plain, "
           "no symbol) flutters on the basket. Ahead, a small floating island of terracotta rock with a giant pink flower on top and a "
           "thin white waterfall pouring off its LEFT edge, placed around x=1030..1300, y=380..640 so that nothing important is in the "
           "cut-away bottom-right corner; one or two tiny floating islands far away; fluffy cream clouds drifting below and around; a "
           "small flock of yellow butterflies. One flat soft periwinkle-lavender sky colour with peach-coloured cloud tops."),
    # Lượt 3 của B (concept_b2.png: bố cục đúng cửa sổ nhưng tướng có khối sáng tối, cánh hoa hai tông, đèn trời sáng rực, răng nhọn
    # hoắt, vân sơn dầu thay vân chì): vẽ lại đúng ảnh B lượt 1 (tướng + áo lân tô phẳng, sát thiết kế) làm ảnh mẫu 4, chỉ dời đồ lễ
    # hội vào trong cửa sổ.
    "b3": ("Múa lân đêm hội", "LION DANCE FESTIVAL (SAME PICTURE, REARRANGED)",
           "REDRAW image 4 (our earlier version of this banner) as the same picture: keep the hero EXACTLY as drawn in image 4 (same "
           "pose flying to the left with arms flung out and legs tucked, same flat colours, same pink petal crown with vein lines, same "
           "drippy cream teeth bands, same size about 350 px tall, same place around x=370..800, y=330..690) and keep the red-gold "
           "lion-dance cloak with its scale pattern, white fringe and fluffy tail exactly as in image 4. The only problem of image 4: "
           "the string of red lanterns, the moon and the firework flowers sit ABOVE the window and are cut off, so inside the window "
           "the night sky looks empty. MOVE THE FESTIVAL THINGS INTO THE WINDOW y=286..738: the string of round red paper lanterns with "
           "gold tassels hangs across the very top of the window (lanterns centred around y=330, their tops may be cut); one big "
           "firework flower burst (pink and cream petal shapes, flat, no glow) above the cloak around (960, 400), about 230 px wide, and "
           "a smaller one at the upper left around (210, 400), about 160 px wide; three small round golden paper lanterns floating up "
           "between them (flat colours, not lit, no glow); round-topped red stilt poles with gold caps rising from below with their "
           "tops INSIDE the window: one at the left under the hero (x=220, top at y=660) and two at the right under the cloak (x=900, top "
           "at y=690; x=1080, top at y=720); a plum-blossom branch at the lower left and right corners like image 4. No moon. Night "
           "sky: one flat deep indigo-violet colour (no gradient). Pink plum-blossom petals and small gold paper confetti swirl around."),
    # Lượt 4 của A (concept_a3.png: bọ đọc rõ cả đầu, mặt, sừng trong cửa sổ, nhưng tướng nhỏ lại ~275 px kể cả cánh, chấm vàng dày
    # đặc, răng tam giác nhọn): vẽ lại đúng ảnh a3, tướng to ~1,3 lần, chấm thưa và dải răng lởm chởm như ảnh 1.
    "a4": ("Rodeo bọ tê giác", "BEETLE RODEO (SAME PICTURE, BIGGER HERO)",
           "REDRAW image 4 (our earlier version of this banner) as the same picture: same orange sky, sun, cloud, golden grass, dust "
           "cloud, flying leaves, and the same violet rhinoceros beetle (same size, same place, same pose, same face, horn and open "
           "wings, the flowering vine rein tied around its horn). Fix only the HERO riding it: make the hero about 1.3 times BIGGER, "
           "about 340 px tall from the petal tips to its feet (its body about 250 px wide), sitting a little further forward on the "
           "beetle's back with its petal tips at about y=300 and its feet on the shell at about y=620, still swinging the flowering "
           "vine lasso at the upper left and gripping the rein with the other fist, mouth wide open in a fearless battle roar. Draw "
           "the hero exactly like image 1: only a few cream-yellow dots in single rows along the dark-green rib lines (not covered in "
           "dots), a few cone thorns, the pink petal crown as about seven pointed petals each with one vein line (blown back by the "
           "wind), and the mouth with thick cream-yellow teeth BANDS whose inner edges are wavy, a little drippy zigzag fangs like "
           "image 1 (not rows of sharp separate triangle teeth), deep crimson-magenta inside. Keep the beetle's head, eye and horn "
           "fully inside the window y=286..738."),
}

# Ảnh mẫu thêm (image 4) cho lượt cần vẽ lại theo ảnh đã gen.
EXTRA_REF = {
    "a4": (os.path.join(TAI, "concept_a3.png"),
           "our earlier version of this banner (1536x1024): REDRAW this same picture with the same beetle and scene; only make the "
           "hero bigger and closer to image 1 as described in TASK"),
    "b3": (os.path.join(TAI, "concept_b.png"),
           "our earlier version of this banner (1536x1024): REDRAW this same picture, keeping the hero and the cloak exactly as drawn "
           "here; only move the festival things into the window as described in TASK"),
}


def prompt(code, theme, scene):
    save = os.path.join(TAI, f"concept_{code}.png")
    y0, y1 = WIN
    extra = f"\nimage 4 = {EXTRA_REF[code][0]}: {EXTRA_REF[code][1]}." if code in EXTRA_REF else ""
    return f"""IMAGES (attached in this order; open each from its path):
image 1 = {PORTRAIT}: our HERO, a little cactus monster, exactly as it looks in the game (white background, whole body, front view). Keep this design: {LOOK}.
image 2 = {CARD}: the same hero drawn big in our style on its collectible card (close-up of the face and one spiky fist). Use it to see how it looks drawn large; do not copy the pose or the grey background.
image 3 = {STYLE}: the game's drawing style (a hand-drawn world map). Use it for the line and colouring style (ink outline, coloured-pencil and crayon hatching) and its cheerful colours; do not copy its layout.{extra}

SAVE: save it as a PNG to {save}
If a file with that name already exists, save as concept_{code}_2.png, concept_{code}_3.png ... in the same folder. Do not edit, move or delete any other file.

TASK: draw the KEY ART of an ANIMATED PLAYER BANNER for a mobile monster-battler game: a wide, lively comic scene starring our hero, like the premium animated banners of top mobile games (a whole new illustrated scene with the character doing something fun and bold, not a plain standing pose). The game will later cut this picture into layers and animate them (the big moving thing, the hero squashing and stretching, its petals fluttering, leaves and petals flying, background things drifting), so draw the moving things as clear separate shapes that do not merge into each other. Theme "{theme}": {scene}

LAYOUT: landscape 1536x1024, but the game shows only the wide window from y={y0} to y={y1} (the full width, 1536x{y1 - y0}, about 3.4:1). Compose everything for that window. The game frame is a trapezoid: the left {LEFT_HIDE} px are hidden off-screen, and the right edge slants from the top-right corner (1536, {y0}) down to about x={SLANT_BOTTOM} at the bottom of the window, so the bottom-right corner triangle is cut away: put nothing important there. The hero is BIG and clearly readable even when the banner is shown small (about 680x200 on a phone): the hero about 280 to 360 px tall, inside x={HERO_X[0]}..{HERO_X[1]}, its whole head, petal crown and mouth inside the window. Few big shapes, no tiny busy details. Above y={y0} and below y={y1} just continue the scene (it gets cut off; the game uses it for movement).

KEEP THE HERO DESIGN: same round green cactus body, ribs, dots, thorns, pink petal crown, huge toothy mouth, ringed spiky arms and stumpy clawed legs as image 1, same colours and proportions. It has NO EYES: do not add eyes, eyebrows, pupils or a nose; all its expression is in the mouth and the pose. No hat, no clothes over its body (only the props named above). Only the pose, expression, camera angle (three-quarter view is fine) and props change. A bold, determined, fearless attitude: cute but tough, not silly, not scary.

STYLE: hand-drawn on paper with an ink pen: a wobbly DARK-BROWN outline (about #3A2A1E, not pure black), bold on big shapes, thin inside lines; every area coloured with coloured pencil and wax crayon so the crayon grain is clearly visible (like image 3), bright cheerful colours that contrast with the green hero. Flat colouring: every area ONE even colour. No shading, no shadows, no cast shadows, no light rays, no highlights, no gloss, no glow, no gradients, no vignette.

NO TEXT AT ALL: no words, letters, numbers, logos, symbols or signs.

CANVAS: landscape 1536x1024. No frame, no border, no ribbon, no UI (the game draws a thick frame around the banner).
"""


def main():
    os.makedirs(GUI, exist_ok=True)
    os.makedirs(TAI, exist_ok=True)
    for code, (_vi, theme, scene) in CONCEPTS.items():
        open(os.path.join(GUI, f"concept_{code}.txt"), "w", encoding="utf-8").write(prompt(code, theme, scene))
    print(len(CONCEPTS), "file prompt ->", GUI)


if __name__ == "__main__":
    main()

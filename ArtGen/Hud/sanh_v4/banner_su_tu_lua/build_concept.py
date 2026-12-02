# -*- coding: utf-8 -*-
"""Concept BANNER ĐỘNG tướng khởi đầu hệ Hỏa: Tiểu Quỷ Lava (id su_tu_lua, dạng quy_lava_1). Chép từ ../build_concept_dong.py (bản mẫu
"Tí Tách lướt sóng" đã duyệt 2026-12-02); người dùng dặn 4 banner tướng khởi đầu đẹp ngang bản mẫu, "sáng tạo lên nhé".

Ba hướng khác hẳn nhau, không lặp ý lướt sóng; mỗi cảnh có một khối môi trường lớn chuyển động được (núi lửa phun, rồng lồng đèn uốn,
cực quang gợn), nhân vật làm trò (nén giãn, chớp mắt, phụ kiện phấp phới), hạt Hỏa (tia lửa, than hồng, khói) và vật trôi ở nền.

    py -3 -I ArtGen/Hud/sanh_v4/banner_su_tu_lua/build_concept.py   -> gui_gpt/concept_<a|b|c>.txt + HUONG_DAN.md
    py -3 -I ArtGen/Hud/sanh_v4/banner_su_tu_lua/chay.py 3 concept_a concept_b concept_c

Khung 1536x1024, game lấy cửa sổ y 286..738 (~3,4:1). Khung game hình thang: ~7 % trái khuất, mép phải xiên từ góc trên phải xuống
~74 % bề ngang ở mép dưới. Đường dẫn tính từ chỗ đặt script.
"""
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.normpath(os.path.join(HERE, "..", "..", "..", ".."))
GUI = os.path.join(HERE, "gui_gpt")
TAI = os.path.join(HERE, "tai_ve")
STYLE = os.path.join(PROJ, "ArtGen", "Islands", "refs", "world_style.png")
PORTRAIT = os.path.join(PROJ, "ArtGen", "Heroes", "the_tuong", "mau", "quy_lava_1_game.png")
CARD = os.path.join(PROJ, "Assets", "03 Art", "HeroCards", "Resources", "HeroCards", "quy_lava_1.png")
WIN = (286, 738)
W = 1536
X_HIDE = round(W * 0.07)        # mép trái khuất ngoài màn
X_CUT = round(W * 0.74)         # mép phải xiên tới đây ở mép dưới cửa sổ
LOOK = ("a small chubby LAVA IMP: one egg-shaped body (head and body in one, wider at the bottom) of deep brick red, with a lighter "
        "salmon-red belly patch whose top edge is a soft wavy line, and three small darker-red round spots on the upper left of its head; "
        "two thick curved horns of dark-brown stone with branching bright-orange lava-crack lines, growing from the top of the head; a big "
        "blazing FLAME of hair rising from the crown and back of the head, taller than the head, red outside, orange then yellow inside, "
        "with a few loose flame tongues; fierce slanted yellow eyes with thick dark-brown rims; a small straight mouth with two little white "
        "fangs pointing down; very short arms almost hidden by two HUGE blocky fists of dark-brown cracked stone (like boulder gauntlets, "
        "rounded knuckles, orange lava cracks); short stubby dark-brown stone feet with round toes. In the game it carries a tall dark-stone "
        "shield with an orange lava crack and a weapon with a long pointed bright-orange molten blade (yellow stripe) and a dark cracked-stone "
        "hilt")

CONCEPTS = {
    "a": ("Bóng chày núi lửa", "VOLCANO BASEBALL on a bright sunny day. Our imp stands on a round grassy mint-green hilltop on the left, in "
          "the middle of a powerful baseball swing toward the right: body twisted, feet planted wide, both huge stone fists gripping its "
          "lava weapon like a bat (the long bright-orange molten blade with the yellow stripe, short dark cracked-stone grip), flame hair "
          "whipping back with the swing, eyes narrowed in a fierce, confident look, fangs showing. It does not carry its shield here. The bat "
          "hits a round lava ball (bright orange with a few dark crust patches, about 110 px wide) exactly at the moment of impact, at about "
          "x=760..880, y=420..540: a crisp star-shaped burst of flat sparks, embers and small dark rock chips flies out from the hit. On the "
          "right stands a big lilac-blue stone VOLCANO with crayon-hatched slopes, its crater at about x=1130..1360, y=360..420. The volcano "
          "is the 'pitcher': a huge billowing cream-and-light-grey smoke cloud rolls up out of the crater into the upper right, a fan of "
          "orange lava spurts up from the crater, and two more lava balls fly through the sky in arcs from the crater toward the imp, each "
          "leaving a little puffy smoke trail. Clear turquoise sky, two puffy cream clouds on the upper left, a few small birds."),
    "b": ("Múa rồng lồng đèn", "LANTERN DRAGON DANCE at a night festival. Our imp leads the dragon dance: it stands on the left on the "
          "edge of a pale wooden festival stage, in a lively wide stance, both huge stone fists holding a long bamboo pole raised toward the "
          "upper right; on top of the pole spins a big round FIRE PEARL (a ball of orange and yellow flame with a few curling flame tongues, "
          "about 150 px wide, at about x=700..860, y=300..450) trailing a spiral of small sparks and embers. The imp grins fiercely with its "
          "fangs showing, eyes bright and determined, flame hair blazing. It does not carry its weapon or shield here. A big round cream full "
          "moon hangs right behind the imp's head and horns, so its dark horns and flame hair read clearly against it. From the right a giant "
          "festive DRAGON LANTERN chases the pearl: its big head (jade green, cream snout and cheeks, big round white eyes with dark pupils, "
          "wide-open mouth with cream teeth and a curled pink tongue, a fluffy teal mane, two long white whiskers, two small cream antlers) "
          "lunges left toward the pearl at about x=880..1200, y=300..640; its long body is a chain of round jade-and-teal paper-lantern "
          "segments with cream ribs and a frilly cream belly fringe, rising in two big humps across the upper right and leaving the picture "
          "at the top right. Deep plum-violet night sky with crayon stars; small cream, pink and mint sky lanterns floating upward; a string "
          "of round paper lanterns (teal, cream, pink, mint) sagging across the top of the window; a few flat star-shaped firework sparkles "
          "in the sky. No red lanterns and no red dragon: the hero is the only red thing in the picture."),
    "c": ("Cá voi cực quang", "AURORA WHALE VOYAGE, a fantasy flight over the frozen north at night. A giant gentle flying WHALE of pale "
          "ice-blue and white (thin frost-swirl lines on its back, a cream belly with long grooves, a small calm smiling eye, a long white "
          "flipper) glides to the right through the sky, its long body filling the bottom of the window: its back runs under the imp from "
          "the left edge, its big round head is at the lower middle-right (about x=780..1150, y=480..740), and a puff of frosty mist rises "
          "from its blowhole. Our imp is the explorer-captain standing on the whale's back at the left (feet at about y=650): feet planted "
          "wide, leaning forward, one huge stone fist gripping a thick rope rein looped around the whale, the other stone fist raising its "
          "lava weapon forward like a torch pointing the way, a trail of small sparks and embers streaming back from the blade in the wind; "
          "a long knitted mint-and-cream striped scarf tied to its left horn streams back in the wind; flame hair blazing and blown back; a "
          "brave, determined look full of wonder. It does not carry its shield here. Where its stone feet stand on the icy whale, little puffs "
          "of white steam rise. Across the whole sky ripple huge AURORA curtains: wide flat wavy ribbons of mint green, teal and soft pink, one "
          "of them passing right behind the imp's head and horns so its silhouette reads clearly. Dark teal-blue night sky with crayon stars, "
          "white snowy peaks and small icebergs far below, slow snowflakes drifting, two small white snow birds."),
    # Lượt 2 (soi lượt 1): a ra tướng nhỏ, cầm gậy như đâm kiếm, viền đứt nét, cảnh thưa; c để mặt cá voi và cực quang ngoài cửa sổ,
    # trời gạch chéo như mưa. Giữ b.
    "a2": ("Bóng chày núi lửa (lượt 2)", "VOLCANO BASEBALL on a bright sunny day, an epic home-run moment. Our imp stands on a small rocky "
           "ledge with mint-green grass tufts at the left, caught at the end of a real BASEBALL SWING: both huge stone fists held close "
           "together at the bottom of the grip near its left side, the bat swept around in a wide flat arc to the right, body twisted hard "
           "toward the right, one stubby foot planted and the other heel lifted, flame hair whipping sideways with the swing, eyes squeezed "
           "into a fierce, triumphant look, fangs showing. The bat is its lava weapon: a long bright-orange molten blade with a yellow stripe "
           "and a short dark cracked-stone grip. It does not carry its shield here. The tip of the bat smashes a round LAVA BOMB (a ball of "
           "dark-brown crusty rock with bright-orange lava cracks, about 120 px wide, not a sports ball) at about x=800..920, y=400..520, at "
           "the moment of impact: a big crisp star-shaped burst of flat yellow-orange sparks, embers and small dark rock chips flies out, "
           "with three curved swoosh lines behind the bat. On the right, close and big, a lilac-blue stone VOLCANO with crayon-hatched slopes "
           "and two flat orange lava streams down its sides; its crater is at about x=1080..1320, y=340..400. The volcano is the pitcher: a "
           "huge billowing cloud of cream and light-grey smoke rolls up out of the crater and fills the upper right, a fan of orange lava "
           "spurts out of the crater, and two more lava bombs arc through the turquoise sky from the crater toward the imp, each trailing a "
           "puffy cream smoke trail. Far pale-lilac hills on the horizon, a few dark-green round bushes at the volcano's foot, two cream "
           "clouds on the upper left, a few small birds fleeing. Every outline is one continuous wobbly ink line, never dashed or dotted."),
    "c2": ("Cá voi cực quang (lượt 2)", "AURORA WHALE VOYAGE, a fantasy flight over the frozen north at night. Everything important "
           "must be INSIDE the window y=286..738. A giant gentle flying WHALE of pale ice-blue and white (thin frost-swirl lines on its "
           "back, a cream belly with long grooves, a calm smiling closed eye, a long white flipper) glides to the right: its long back runs "
           "under the imp from the left edge at about y=680, and its big round HEAD, with the smiling eye, the long smiling mouth line and "
           "the flipper, is fully visible at the middle-right of the window (head at about x=800..1160, y=480..730, eye at about x=1050, "
           "y=590). A puff of frosty white mist rises from its blowhole at about x=820, y=470. Our imp is the explorer-captain standing on "
           "the whale's back at the left (feet at about y=690, top of its flame hair at about y=300): feet planted wide, leaning forward, "
           "one huge stone fist gripping a thick rope rein looped around the whale, the other stone fist raising its lava weapon forward "
           "like a torch pointing the way, a trail of small sparks and embers streaming back from the blade in the wind; a long knitted "
           "mint-and-cream striped scarf wrapped once around its body just below its face, both ends streaming back in the wind; flame hair "
           "blazing and blown back; a brave, determined look full of wonder. It does not carry its shield here. Where its stone feet stand "
           "on the icy whale, little puffs of white steam rise. Huge AURORA curtains ripple across the upper half of the window (y=290..520): "
           "two or three wide flat wavy ribbons of mint green, teal and soft pink, one passing right behind the imp's head and horns so its "
           "silhouette reads clearly, another arching over the whale. Dark teal-blue night sky coloured with fine crayon grain (no long "
           "diagonal streaks that look like rain), a few crayon stars, a few round snowflakes, white snowy peaks low on the horizon behind "
           "the whale, two small white snow birds in the upper right."),
}


# Lượt 3: sửa trên bản nháp tốt nhất (ảnh nháp làm ảnh 1, giữ bố cục, chỉ đổi những điểm nêu). a2 mọc cánh, tướng nhỏ: sửa trên a;
# c2 đúng bố cục (mặt cá voi + cực quang trong cửa sổ) nhưng tướng nhỏ, dải cực quang chuyển màu: sửa trên c2.
EDITS = {
    "a3": ("concept_a.png", "VOLCANO BASEBALL", [
        "Make the imp about 1.25 times bigger, growing from its feet (feet stay on the grass at about y=700, the tip of its flame hair "
        "at about y=300), its body centred around x=430.",
        "Make its pose a real baseball swing: both huge stone fists held close together at the bottom of the grip, the bat swept wide to "
        "the right with its tip hitting the lava ball, body twisted toward the right, three curved swoosh lines behind the bat. The bat "
        "is its long bright-orange molten blade with a yellow stripe and a short dark cracked-stone grip.",
        "The lava balls are dark-brown crusty rock with a few branching bright-orange lava cracks (like the cracks on the hero's horns), "
        "NOT a football or honeycomb pattern.",
        "Every outline is one continuous wobbly dark-brown ink line: the clouds, smoke and hills must have solid outlines, never dashed or "
        "dotted.",
        "The imp has NO wings and no extra limbs: only its egg body, two horns, flame hair, two huge stone fists and two stubby stone feet.",
        "Keep everything else as in image 1: the turquoise sky, the lilac volcano with its billowing cream-grey smoke and lava spurts, the "
        "two lava balls arcing in with smoke trails, the hit burst, the mint hill, clouds and birds, the colours and the crayon texture."]),
    "c3": ("concept_c2.png", "AURORA WHALE VOYAGE", [
        "Make the imp about 1.3 times bigger, growing from its feet (feet stay on the whale's back at about y=680, the tip of its flame "
        "hair at about y=290), body centred around x=450; keep its pose, rope rein, raised lava blade with the trail of embers, and the "
        "mint-and-cream scarf streaming back.",
        "Make the whale bigger and rounder: a fuller, taller body and a big round head (head at about x=780..1180, y=470..740) with the "
        "same smiling closed eye, smiling mouth line, white flipper and cream grooved belly; the puff of frosty mist from its blowhole.",
        "Each aurora ribbon is ONE flat colour (mint green, teal or soft pink) with visible crayon grain; no colour blending between ribbons, "
        "no gradient. Make the ribbons wider and wavier, rippling like curtains, one passing behind the imp's head and horns.",
        "Add a few slow round snowflakes, two small icebergs and snowy peaks low on the horizon (inside the window only at its bottom "
        "left), and little puffs of white steam where the imp's stone feet touch the whale.",
        "Keep everything else as in image 1: the dark teal-blue night sky with crayon stars, the two white snow birds, the colours, the "
        "wobbly dark-brown ink outline and crayon texture, flat colouring with no shading."]),
}


def prompt_edit(code, base, title, changes):
    save = os.path.join(TAI, f"concept_{code}.png")
    y0, y1 = WIN
    items = "\n".join(f"- {c}" for c in changes)
    return f"""IMAGES (attached in this order; open each from its path):
image 1 = {os.path.join(TAI, base)}: our draft of this banner key art ("{title}"). Redraw THIS picture with only the changes listed below.
image 2 = {PORTRAIT}: our HERO, the little lava imp, exactly as it looks in the game. Keep this design: {LOOK}.
image 3 = {CARD}: the same hero drawn big in our style on its collectible card. Use it to see how it looks drawn large; do not copy the pose or background.

SAVE: save it as a PNG to {save}
If a file with that name already exists, save as concept_{code}_2.png, concept_{code}_3.png ... in the same folder. Do not edit, move or delete any other file.

TASK: redraw image 1 (the key art of an animated player banner for a mobile monster-battler game) with these changes:
{items}

LAYOUT: landscape 1536x1024; the game shows only the window y={y0}..{y1} (full width, about 3.4:1), so the whole hero, including the tip of its flame hair, must be inside that window. The left edge (x<{X_HIDE}) is hidden; the lower-right corner right of the slanted line from (x=1536, y={y0}) to (x={X_CUT}, y={y1}) is cut away, so nothing important there.

KEEP THE HERO DESIGN: same egg-shaped brick-red body, salmon belly with the wavy edge, the three dark spots, the two dark-stone horns with orange lava cracks, the tall red-orange-yellow flame hair, the fierce yellow eyes, the two little fangs, the huge dark-stone fists and the stubby stone feet, same colours and proportions as images 2 and 3. Cute but fierce and battle-ready, not a human, not scary.

STYLE: same as image 1: hand-drawn with a wobbly DARK-BROWN ink outline (about #3A2A1E), coloured with coloured pencil and wax crayon with visible grain. Flat colouring: every area ONE even colour. No shading, no shadows, no light rays, no highlights, no gloss, no glow, no gradients, no vignette.

NO TEXT AT ALL: no words, letters, numbers, logos or signs.

CANVAS: landscape 1536x1024. No frame, no border, no UI.
"""


def prompt(code, name, scene):
    save = os.path.join(TAI, f"concept_{code}.png")
    y0, y1 = WIN
    return f"""IMAGES (attached in this order; open each from its path):
image 1 = {PORTRAIT}: our HERO, the little lava imp, exactly as it looks in the game (white background, whole body). Keep this design: {LOOK}.
image 2 = {CARD}: the same hero drawn big in our style on its collectible card (close-up of its face, fist, blade and shield). Use it to see how it looks drawn large; do not copy the pose or background.
image 3 = {STYLE}: the game's drawing style (a hand-drawn world map). Use it for the line and colouring style (ink outline, coloured-pencil and crayon hatching) and its cheerful colours; do not copy its layout.

SAVE: save it as a PNG to {save}
If a file with that name already exists, save as concept_{code}_2.png, concept_{code}_3.png ... in the same folder. Do not edit, move or delete any other file.

TASK: draw the KEY ART of an ANIMATED PLAYER BANNER for a mobile monster-battler game: a wide, lively comic scene starring our hero, like the premium animated banners of top mobile games (a whole new illustrated scene with the character doing something fun, not a plain standing pose). The game will later cut this picture into layers and animate them (the big moving scenery, the hero, the sparks, embers, smoke and floating things), so make the moving things clear separate shapes. The scene: {scene}

LAYOUT: landscape 1536x1024, but the game shows only the wide window from y={y0} to y={y1} (the full width, 1536x{y1 - y0}, about 3.4:1). Compose everything for that window. The hero is big and clearly readable even when the banner is shown small (about 680x200 on a phone): the whole hero, including the tip of its flame hair, about 360 to 430 px tall and inside the window; its body centred around x=380..560 and the whole hero between x=150 and x=900. Few big shapes, no tiny busy details. Above y={y0} and below y={y1} just continue the scene (it gets cut off, and the animation uses that extra room).

FRAME SAFE AREA: the game frame is a slanted trapezoid. The left edge (x<{X_HIDE}) is hidden off-screen. The right edge slants from the top-right corner of the window (x=1536, y={y0}) down to x={X_CUT} at the bottom of the window (y={y1}), so the lower-right corner is cut away: put nothing important to the right of that slanted line, only background. Keep the hero's face well above the bottom edge of the window.

KEEP THE HERO DESIGN: same egg-shaped brick-red body, salmon belly with the wavy edge, the three dark spots, the two dark-stone horns with orange lava cracks, the tall red-orange-yellow flame hair, the fierce yellow eyes, the two little fangs, the huge dark-stone fists and the stubby stone feet, same colours and proportions as images 1 and 2. It is a cute but fierce, battle-ready little creature with a determined face, not a human and not scary. Do not give it long arms, hands with fingers, clothes or a hat beyond the props named in the theme. Only the pose, expression, camera and props change.

STYLE: hand-drawn on paper with an ink pen: a wobbly DARK-BROWN outline (about #3A2A1E, not pure black), bold on big shapes, thin inside lines; every area coloured with coloured pencil and wax crayon so the crayon grain is clearly visible (like image 3), bright cheerful colours. Flat colouring: every area ONE even colour. No shading, no shadows (no drop shadows, no shadow under the feet), no light rays, no highlights, no gloss, no glow, no gradients, no vignette. Fire, lava, embers and sparks are flat colour shapes too, with no glow around them.

NO TEXT AT ALL: no words, letters, numbers, logos or signs.

CANVAS: landscape 1536x1024. No frame, no border, no ribbon, no UI (the game draws a thick frame around the banner).
"""


HUONG_DAN = """# Banner động Tiểu Quỷ Lava (su_tu_lua): giai đoạn 1, 3 concept

Mỗi lượt một file prompt (tiếng Anh). Gửi GPT (Codex) đường dẫn file là đủ: GPT tự mở ảnh mẫu ghi trong file và tự lưu ảnh.
Máy chạy bằng `chay.py` (Codex song song); hết hạn mức Codex thì `ArtGen/Spine/gen_magnific.py <file prompt>` (trần 100 credit / ảnh).

## Ảnh mẫu (cùng thứ tự trong mọi file)

1. `{portrait}`: Tiểu Quỷ Lava trong game, 820x1024 nền trắng, cả người: thân trứng đỏ gạch, bụng hồng cá hồi viền gợn, 3 đốm,
   2 sừng đá nâu sẫm vân nứt cam, tóc lửa đỏ-cam-vàng cao hơn đầu, mắt vàng xếch, 2 răng nanh, 2 nắm đấm đá to, khiên đá, lưỡi dung nham cam.
2. `{card}`: ảnh thẻ 384x480, cận mặt cùng tướng trên nền xanh lục, nét vẽ tay to.
3. `{style}`: bản đồ thế giới vẽ tay 1024x1536 (nét mực nâu, vân chì sáp).

## Ba file prompt

| File | Lưu vào | Cảnh |
|---|---|---|
{rows}

## Cách kiểm

- Đúng tướng: thân trứng đỏ gạch, bụng hồng viền gợn, 3 đốm, 2 sừng đá vân cam, tóc lửa ba màu, mắt vàng xếch, 2 nanh, nắm đấm đá to, chân đá.
- Nét: viền mực nâu sẫm hơi rung, vân chì sáp rõ; tô phẳng, không bóng, không quầng sáng, không gradient; không chữ, không khung.
- Bố cục: cắt thử cửa sổ y 286..738; tướng to trong khoảng 10–60 % bề ngang, trọn tóc lửa trong cửa sổ; góc dưới phải (phải đường
  xiên từ góc trên phải xuống 74 % bề ngang ở đáy) không có thứ quan trọng.

## Câu sửa nhanh (chay / gen_codex --note "...")

- "Keep the hero exactly like image 1: brick-red egg body, two dark-stone horns with orange cracks, tall flame hair, huge stone fists."
- "Make the hero bigger: about 420 px tall inside the window y 286..738, centred around x=450."
- "Flat colouring only: remove every shadow, highlight, glow and gradient."
- "Remove all text and letters."
- "Move everything important out of the lower-right corner (right of the line from x=1536,y=286 to x=1137,y=738)."
"""


def main():
    os.makedirs(GUI, exist_ok=True)
    os.makedirs(TAI, exist_ok=True)
    rows = []
    for code, (name, scene) in CONCEPTS.items():
        open(os.path.join(GUI, f"concept_{code}.txt"), "w", encoding="utf-8").write(prompt(code, name, scene))
        rows.append(f"| `{os.path.join(GUI, f'concept_{code}.txt')}` | `{os.path.join(TAI, f'concept_{code}.png')}` | {code.upper()}: {name} |")
    for code, (base, title, changes) in EDITS.items():
        if not os.path.exists(os.path.join(TAI, base)):
            continue  # lượt sửa cần ảnh nháp của lượt trước
        open(os.path.join(GUI, f"concept_{code}.txt"), "w", encoding="utf-8").write(prompt_edit(code, base, title, changes))
        rows.append(f"| `{os.path.join(GUI, f'concept_{code}.txt')}` | `{os.path.join(TAI, f'concept_{code}.png')}` | {code.upper()}: sửa trên {base} |")
    open(os.path.join(GUI, "HUONG_DAN.md"), "w", encoding="utf-8").write(
        HUONG_DAN.format(portrait=PORTRAIT, card=CARD, style=STYLE, rows="\n".join(rows)))
    print(len(CONCEPTS), "file prompt ->", GUI)


if __name__ == "__main__":
    main()

# -*- coding: utf-8 -*-
"""Tách lớp banner động "Tiểu Quỷ múa rồng" (mã mua_rong, concept B người dùng chọn 2026-12-02) để rig AtomSpine.

Mỗi lớp một ảnh 1536x1024 cùng khung concept (tai_ve/concept_b.png làm ảnh mẫu duy nhất, theo bản mẫu build_luot_song.py: thêm
chân dung tướng thì GPT chép mặt chân dung, mất thần thái concept). Lớp ngoài nền trời vẽ trên nền hồng sen phẳng #FF00FF, mỗi mảnh vẽ
ĐỦ (phần bị che vẽ liền) để chuyển động không lộ lỗ:
  troi      trời đêm + trăng + sao (đục, không lỗ)
  san       sàn gỗ + lan can (trước đèn trời, sau tướng)
  day_den   dây đèn lồng trên đỉnh (đung đưa)
  den_troi  đèn trời bay (cắt từng chiếc, bay lên chậm)
  rong_than thân rồng (chuỗi đốt lồng đèn: lưới + chuỗi xương uốn lượn)
  rong_dau  đầu rồng KHÔNG hàm dưới, KHÔNG râu (sau hàm là cằm / bờm, chỉ khe miệng là lòng miệng)
  rong_ham  hàm dưới + răng dưới + lưỡi (ngoạm)
  rong_rau  hai sợi râu trắng (chuỗi xương, trễ)
  quy_than  thân Tiểu Quỷ (mặt, sừng, chân), đủ phần bị nắm đấm / gậy che, không tóc lửa
  quy_toc   tóc lửa (đủ phần sau đầu / sừng)
  quy_tay   hai nắm đấm + gậy tre + quả cầu lửa (mảnh dính nhau gen liền, cắt quả cầu bằng hình học)
  fx        tờ 6 hạt Hỏa (tia lửa, cánh lửa, than hồng, khói, pháo hoa, sao lấp lánh) lưới 3 x 2 ô 512

    py -3 -I ArtGen/Hud/sanh_v4/banner_su_tu_lua/build_tach_lop.py
    py -3 -I ArtGen/Hud/sanh_v4/banner_su_tu_lua/chay.py 4 mr_troi mr_san ...
"""
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
GUI = os.path.join(HERE, "gui_gpt")
TAI = os.path.join(HERE, "tai_ve")
CONCEPT = os.path.join(TAI, "concept_b.png")

COMMON = """STYLE: exactly the style of image 1 (hand-drawn ink outline in dark brown, coloured-pencil and wax-crayon grain, flat colours, no shading, no shadows, no glow, no gradients). NO TEXT.

CANVAS: landscape 1536x1024, EXACTLY the same framing as image 1: every kept element at the SAME position, SAME size and SAME angle as in image 1, so the layers can be stacked back on top of each other and line up perfectly. Do not move, resize, rotate, crop or redraw the composition differently. No frame, no border."""

MAG = "paint it all as perfectly flat solid MAGENTA (#FF00FF), with no texture"

LAYERS = {
    "troi": ("THE NIGHT-SKY BACKGROUND PLATE", f"""Redraw image 1 with ONLY the background left: the deep plum-violet night sky with its crayon hatching, the big round cream full moon (exactly the same place and size) and the small cream four-point stars. REMOVE completely: the little red lava imp, its stone fists, the bamboo pole, the fire ball with all its flames and flying flame bits, the green dragon (head, mane, whiskers, body), the string of paper lanterns across the top, every floating sky lantern, every firework burst, and the wooden stage and railing at the bottom. Where they were, simply continue the plum sky (and the moon where the imp covered it), same colours and hatching. The result is an opaque full picture with no holes."""),
    "san": ("THE WOODEN STAGE LAYER", f"""Redraw ONLY the pale wooden festival stage of image 1, at exactly its place and size: the plank deck along the bottom, its front edge and the wooden cross supports under it, and the wooden railing with its posts and round post caps. Draw them COMPLETE where the imp covered them (the railing continues straight behind the imp, the deck continues under its feet). Everything else (sky, moon, stars, the imp, its fists, the pole, the fire ball, the dragon, the lanterns, the fireworks) is NOT drawn: {MAG}. Never use magenta inside the stage."""),
    "day_den": ("THE LANTERN STRING LAYER", f"""Redraw ONLY the string of round paper lanterns hanging across the top of image 1, at exactly its place and size: the cream rope and every lantern hanging from it (teal, cream, pink and mint lanterns with their ribs, caps and short cords), complete from the left edge to the right edge. Everything else (sky, moon, stars, the imp, the fire ball, the dragon, the floating sky lanterns, the fireworks, the stage) is NOT drawn: {MAG}. Where the fire-ball flames or the dragon covered a lantern or the rope, complete it. Never use magenta inside a lantern."""),
    "den_troi": ("THE FLOATING SKY-LANTERNS LAYER", f"""Redraw ONLY the small floating sky lanterns of image 1 (the little cream, pink and mint paper lanterns with a flame-shaped pattern and a small opening at the bottom), every one at exactly its place and size, complete where something covered it. Do NOT draw the string of round lanterns at the top, the fireworks, the stars, the moon, the sky, the imp, the dragon or the stage: {MAG}. Never use magenta inside a lantern."""),
    "rong_than": ("THE DRAGON BODY PART", f"""Redraw ONLY the long BODY of the green dragon of image 1, at exactly its place and size: the chain of round green paper-lantern segments with cream ribs and the frilly cream belly fringe, from its neck to where it leaves the picture at the right edge. Draw it COMPLETE: continue the body smoothly to the left behind the dragon's head and teal mane, ending in a simple rounded neck end at about x=1110, y=470 (it will be hidden behind the head). Do NOT draw the head, the teal mane, the antlers, the jaws, the whiskers, the round lanterns hanging over it or anything else: {MAG}. Never use magenta inside the body."""),
    "rong_dau": ("THE DRAGON HEAD PART", f"""Redraw ONLY the HEAD of the green dragon of image 1, at exactly its place, size and angle: the green head, the cream snout with its curly nostrils, the two big round eyes with dark pupils, the two cream antlers, the fluffy teal mane, the green frills, the cream upper jaw with its cream upper teeth, and the dark red-brown inside of the open mouth right under the upper teeth. Do NOT draw the LOWER JAW (the cream lower jaw with its lower teeth and fang), the PINK TONGUE or the two long white WHISKERS. In the area the lower jaw and tongue covered, draw instead what is behind them: the green chin frills and the teal mane, completed naturally (keep the dark inside of the mouth only in the open gap just under the upper teeth). Do NOT draw the dragon's body behind the head, the lanterns, the sky or anything else: {MAG}. Never use magenta inside the head."""),
    "rong_ham": ("THE DRAGON LOWER-JAW PART", f"""Redraw ONLY the LOWER JAW of the green dragon of image 1, at exactly its place, size and angle: the cream lower jaw with its cream lower teeth and the small fang, and the pink tongue lying in it, complete. Do NOT draw the upper jaw, the head, the mane, the whiskers, the body or anything else: {MAG}. Never use magenta inside the jaw or tongue."""),
    "rong_rau": ("THE DRAGON WHISKERS PART", f"""Redraw ONLY the two long white WHISKERS of the green dragon of image 1 (white strands with a dark-brown outline), at exactly their place, size and curve: the one curling up and back above the snout and the long one sweeping back to the right under the head. Continue each whisker a little further into the snout at its root. Do NOT draw the head, snout, mane, jaws, body or anything else: {MAG}. Never use magenta inside a whisker."""),
    "quy_than": ("THE IMP BODY PART", f"""Redraw ONLY the BODY of the little red lava imp of image 1, at exactly its place, size and angle: the egg-shaped brick-red body with the lighter salmon belly and its soft wavy top edge, the three small dark-red spots, the face, the two thick dark-stone horns with orange lava cracks, and the two stubby dark-stone feet. Keep the face EXACTLY as drawn in image 1, including its EXPRESSION: fierce, half-lidded yellow eyes with thick dark-brown rims and dark pupils looking toward the fire ball, the slanted top edges of the eyes like angry brows, the confident grin with two little white fangs. Draw the WHOLE body COMPLETE, including the parts hidden behind its two stone fists and the bamboo pole (the lower body, the belly, both sides): the body simply continues there (no arms). Do NOT draw the flame hair, the two stone fists, the bamboo pole, the fire ball, the moon, the railing or anything else: {MAG}. Never use magenta inside the imp."""),
    "quy_toc": ("THE FLAME-HAIR PART", f"""Redraw ONLY the big blazing FLAME HAIR of the little lava imp of image 1 (red outside, then orange, yellow inside, with its dark-brown outline) and the small loose flame tongues right next to it, at exactly their place, size and shape. Draw it COMPLETE: continue the flames down behind the imp's head and horns, so the hair is one whole shape whose lower part would be hidden behind the head. Do NOT draw the head, the horns, the body, the fists, the pole, the fire ball, the moon or anything else: {MAG}. Never use magenta inside the flames."""),
    "quy_tay": ("THE FISTS, POLE AND FIRE-BALL PART", f"""Redraw ONLY the imp's two huge dark-stone FISTS with orange lava cracks, the long golden bamboo POLE they hold, and the big round FIRE BALL on top of the pole with its streaming flame tongues, at exactly their place, size and angle in image 1. Draw the pole COMPLETE between the fists and below the lower fist, up to its end cap inside the fire ball. Do NOT draw the small loose flame bits and sparks flying around the fire ball, nor the imp's body, face, horns, hair, the moon, the railing, the lanterns or anything else: {MAG}. Never use magenta inside the fists, pole or fire ball."""),
    # lượt sửa 2 (điều phối 2026-12-02): khung ngoạm khép kín + thân rồng vồng trong vùng thấy được của khung
    "rong_dau_khep": ("THE DRAGON HEAD, MOUTH SHUT (snap frame)", f"""Redraw ONLY the HEAD of the green dragon of image 1, at exactly the same place, size and angle, but at the instant it SNAPS ITS JAWS SHUT: the cream lower jaw is closed tight against the cream upper jaw, the mouth is a closed line with only the tips of two small cream fangs showing, the pink tongue and the dark inside of the mouth are completely hidden. Its two big round eyes are SQUEEZED SHUT: each eye keeps its round bulging outline shape but is drawn as a green closed eyelid with one bold curved dark-brown lash line across it (like a happy closed eye), no white and no pupil showing. Keep everything else exactly like image 1: the green head, the cream snout with its curly nostrils, the two cream antlers, the fluffy teal mane, the green chin frills under the closed jaw. Do NOT draw the two long white whiskers, the body, the lanterns, the sky or anything else: {MAG}. Never use magenta inside the head."""),
    "rong_than_2": ("THE DRAGON BODY PART, NEW PATH", f"""Redraw ONLY the long BODY of the green dragon of image 1 (the chain of round green paper-lantern segments with cream ribs and the frilly cream belly fringe, the same thickness, colours and style as in image 1), but along a NEW PATH: it starts at a simple rounded neck end hidden behind the dragon's teal mane at about x=1170, y=520, then rises steeply upward and slightly to the LEFT in a tall arch close behind the mane and the antlers (passing about x=1215, y=440 and x=1240, y=380), its highest point at about x=1270, y=345, then it bends back to the right and goes up out of the picture through the TOP edge between x=1340 and x=1480. Show at least four or five clear segments in the part between y=340 and y=520. Keep the whole body to the left of a slanted line from (1500, 280) down to (1250, 620). Do NOT draw the head, the mane, the antlers, the jaws, the whiskers, the lanterns or anything else: {MAG}. Never use magenta inside the body."""),
}

FX = """IMAGES (attached in this order; open each from its path):
image 1 = {concept}: the animated banner these little effect sprites will fly over (hand-drawn, coloured pencil, a little lava imp with a fire ball at a night lantern festival). Match its line and colours.

SAVE: save it as a PNG to {save}
If a file with that name already exists, save as mr_fx_2.png, mr_fx_3.png ... in the same folder. Do not edit, move or delete any other file.

TASK: draw a SHEET OF SIX small separate FIRE EFFECT SPRITES for this animated banner (the game moves, spins and fades them). Simple, bold, readable when small.

LAYOUT: landscape 1536x1024 split into a grid of 3 columns x 2 rows of 512x512 cells (no grid lines). One sprite per cell, centred, filling about 70 percent of the cell, never touching the cell edges (at least 50 px of background around it).
- cell 1 (x 0..512, y 0..512): one SPARK: a slim fire streak shaped like an upside-down teardrop, its round bright-yellow head at the BOTTOM, an orange rim, tapering to a long pointed tail at the TOP (vertical).
- cell 2 (x 512..1024, y 0..512): one FLAME PETAL: a small curved flame tongue, red outside, orange, a yellow core, pointed tip curling up, exactly like the loose flame bits flying around the fire ball in image 1.
- cell 3 (x 1024..1536, y 0..512): one EMBER: a small round hot coal, orange with a yellow centre and a few dark crust specks.
- cell 4 (x 0..512, y 512..1024): one SMOKE PUFF: a cluster of three round puffs, soft lilac-grey with one cream curl line inside.
- cell 5 (x 512..1024, y 512..1024): one FIREWORK BURST: a ring of short radiating strokes in pink, cream and mint around a small empty centre, like the small fireworks in image 1, evenly spaced all around.
- cell 6 (x 1024..1536, y 512..1024): one four-point SPARKLE star, cream-yellow, like the stars in image 1.

STYLE: exactly like image 1: hand-drawn with an ink pen, a wobbly DARK-BROWN outline (about #3A2A1E), bold on the silhouette (about 12 px at this size); coloured pencil and wax crayon grain; every area ONE even colour. No shading, no shadows, no highlights, no gloss, no glow, no gradients, no text.

BACKGROUND: perfectly flat solid MAGENTA (#FF00FF) everywhere outside the sprites: no texture, no shadow, no gradient. Never use that magenta inside a sprite.

CANVAS: landscape 1536x1024. No frame, no border, no labels.
"""


def prompt(code, title, body):
    save = os.path.join(TAI, f"mr_{code}.png")
    return f"""IMAGES (attached in this order; open each from its path):
image 1 = {CONCEPT}: the approved key art of our animated banner "Lantern dragon dance" (1536x1024; the game shows the window y 286..738). This is the exact composition to keep.

SAVE: save it as a PNG to {save}
If a file with that name already exists, save as mr_{code}_2.png, mr_{code}_3.png ... in the same folder. Do not edit, move or delete any other file.

TASK: cut the approved banner art (image 1) into animation layers. This picture is {title}.
{body}

{COMMON}
"""


def main():
    os.makedirs(GUI, exist_ok=True)
    for code, (title, body) in LAYERS.items():
        open(os.path.join(GUI, f"mr_{code}.txt"), "w", encoding="utf-8").write(prompt(code, title, body))
    open(os.path.join(GUI, "mr_fx.txt"), "w", encoding="utf-8").write(FX.format(concept=CONCEPT, save=os.path.join(TAI, "mr_fx.png")))
    print(len(LAYERS) + 1, "file prompt")


if __name__ == "__main__":
    main()

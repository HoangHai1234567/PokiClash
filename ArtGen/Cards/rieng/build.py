# -*- coding: utf-8 -*-
"""Gói gửi GPT (Codex) vẽ TRANH THẺ RIÊNG của tướng: mỗi tướng một lượt, một tấm 1536 x 1024 có 3 ô tranh 16:10 (704 x 440):
ô 1 Chiêu, ô 2 Tuyệt kỹ (hàng trên), ô 3 Bị động (hàng dưới, giữa). Nét, nền giấy, bộ ký hiệu (tim, khiên, mũi tên, hình nộm rơm
làm địch) y như 75 tranh thẻ chung (ArtGen/Cards, tấm mẫu tai_ve/luot_01_2.png); tướng (dạng mang tên chính) là nhân vật chính.

    py -3 -I ArtGen/Cards/rieng/prep.py                  (một lần: _vao/<hệ>.json)
    viết cảnh từng thẻ vào canh/<hệ>.json               ({"<mã thẻ>": "cảnh tiếng Anh"}; build gộp mọi canh/*.json)
    py -3 -I ArtGen/Cards/rieng/build.py                 -> gui_gpt/<mã tướng>.txt, gui_gpt/bo_cuc_3.png, gui_gpt/HUONG_DAN.md
    py -3 -I ArtGen/Cards/rieng/chay.py                  (Codex song song, lưu tai_ve/<mã tướng>.png; hết hạn mức thì Magnific)
    py -3 -I ArtGen/Cards/rieng/cat.py                   (cắt 3 ô -> cat/<mã thẻ>.png 448 x 280)
    py -3 -I ArtGen/Cards/rieng/chep_vao_game.py         (-> Assets/03 Art/Cards/tranh_<mã thẻ>.png)

Đường dẫn tính từ chỗ đặt script (hai máy khác ổ).
"""
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
CARDS = os.path.normpath(os.path.join(HERE, ".."))
VAO = os.path.join(HERE, "_vao")
CANH = os.path.join(HERE, "canh")
GUI = os.path.join(HERE, "gui_gpt")
TAI = os.path.join(HERE, "tai_ve")
DUYET_CHUNG = os.path.join(CARDS, "tai_ve", "luot_01_2.png")  # tấm tranh thẻ chung người dùng đã duyệt (2026-11-27)
BO_CUC = os.path.join(GUI, "bo_cuc_3.png")
ELEMS = ["hoa", "thuy", "moc", "kim", "tho"]

W, H = 1536, 1024
PW, PH = 704, 440  # ô 16:10; trên thẻ hiện 272 x 170
BOXES = [(32, 48, 32 + PW, 48 + PH), (800, 48, 800 + PW, 48 + PH), (416, 536, 416 + PW, 536 + PH)]

NO_SHADOWS = ("NO SHADOWS: no drop shadow, no hard offset shadow, no cast shadow, no shadow under the feet or on the ground or background.\n"
              "Shade only with colour-pencil hatching inside the shapes; the game adds shadows itself where needed.")


def ve_bo_cuc():
    im = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(im)
    try:
        font = ImageFont.truetype("arial.ttf", 160)
    except OSError:
        font = ImageFont.load_default()
    for i, (x0, y0, x1, y1) in enumerate(BOXES, 1):
        d.rectangle((x0, y0, x1, y1), fill=(236, 236, 236), outline=(150, 150, 150), width=4)
        d.text(((x0 + x1) / 2, (y0 + y1) / 2), str(i), fill=(175, 175, 175), font=font, anchor="mm")
    os.makedirs(GUI, exist_ok=True)
    im.save(BO_CUC)


def prompt(h, scenes):
    save = os.path.join(TAI, h["hero_id"] + ".png")
    L = [
        "IMAGES (attached in this order; open each from its path):",
        f"image 1 = {h['portrait']}: our HERO exactly as it looks in the game (820x1024, white background, standing). This is the design "
        f"to keep in all three pictures: {h['look']}",
        f"image 2 = {DUYET_CHUNG}: an approved sheet of nine OTHER cards of this same card game (1536x1024). Match its rendering EXACTLY: "
        "the wobbly dark-brown ink outlines, flat coloured-pencil and crayon fills, the cream paper background with one loose oval patch of "
        "coloured hatching, the thin wobbly ink border around each picture, and the exact look of its symbols (red heart, green plus, blue "
        "shield, green up-arrow, impact star, the straw training dummy). Ignore its subjects.",
        f"image 3 = {BO_CUC}: the layout of the image you draw now: 3 numbered picture rectangles (1536x1024); follow it exactly.",
        "",
        f"SAVE: save it as a PNG to {save}",
        f"If a file with that name already exists, save as {h['hero_id']}_2.png, {h['hero_id']}_3.png ... in the same folder. "
        "Do not edit, move or delete any other file.",
        "",
        f"WHAT THIS IS: the three card illustrations of ONE hero (image 1, a {h['elem_en']}-element creature) in a vertical mobile "
        "monster-battle card game: its SKILL card, its ULTIMATE card and its PASSIVE card. Each picture sits in the art window of one card, "
        "above the card's name and rules text, and is shown only about 272 x 170 px on a phone, so it must read instantly at that small size.",
        "",
        f"LAYOUT: one 1536 x 1024 image on a plain pure white (#FFFFFF) background with 3 picture rectangles exactly where image 3 shows "
        f"them, each {PW} x {PH} px (16:10, landscape): picture 1 top-left, picture 2 top-right, picture 3 bottom-centre. Each picture "
        "fills its whole rectangle edge to edge and has a thin wobbly dark-brown ink border (about 5 px). Nothing crosses a rectangle's "
        "border or touches the white gutters. Do not draw the numbers, the grey guide fill or any text.",
        "",
        "THE MOST IMPORTANT RULES:",
        "1. A player who glances at a picture must understand, or at least guess, what the card DOES (hits hard, burns, stuns, shields, "
        "heals, gains rage...). Show the hero DOING the move and show the EFFECT with the shared symbols below, big and clear.",
        "2. The hero is unmistakably the hero of image 1 in every picture: same head and body shape, face, eyes, mouth, horns / ears / crest, "
        "colours, markings, weapon and accessories, same number of limbs, same low level of detail. Only the pose, the camera angle and the "
        "expression change. Do not add armour, jewellery, scars, extra horns, spikes, patterns, weapons, arms or anything image 1 does not "
        "have. It is a cute but fierce battle creature: determined, ready-to-fight expression, never a happy mascot, never scary or gory.",
        "3. The hero is BIG: its body spans at least half of the picture height (the ultimate picture may crop it at the picture edge). "
        "When it attacks, it sits on the left part of the picture, turned three-quarters toward the right, and the attack flies to the right.",
        "",
        "VISUAL LANGUAGE (use exactly these looks every time, as in image 2):",
        "- health = a red heart; healing = a green plus sign; a health bar = a short horizontal red bar in an ink frame;",
        "- mana = a blue water drop; rage = an orange flame;",
        "- attack = a steel sword; defense = a blue kite shield; a shield barrier = a light-blue bubble dome around the hero;",
        "- more / increase = a chunky green up-arrow; less / decrease = a chunky red down-arrow;",
        "- lasts several turns = a small hourglass; stun = yellow stars circling the enemy's head; burn = small orange flames licking the enemy; "
        "poison = green bubbles; lower defense = a cracked blue shield with a red down-arrow; lower attack = a snapped sword with a red down-arrow;",
        "- critical hit = a big jagged yellow impact star; dodge = the hero leaning aside while a projectile whizzes past along a dashed line;",
        "- THE ENEMY = always the same cute straw training dummy of image 2: round burlap-sack head with two stitched dot eyes and a stitched "
        "frown, straw tufts at the neck and arms, a patch on the body, standing on a wooden post. Anything done TO the enemy (hit, burned, "
        "stunned, armour broken) is drawn ON this dummy, on the right side of the picture, smaller than the hero. When the card only helps "
        "the hero itself, do not draw the dummy. Never draw any other creature or person.",
        "",
        "EVERY PICTURE:",
        "- one big, clear idea filling the rectangle: chunky simple shapes with bold silhouettes; the effect symbols big enough to read at "
        "272 x 170 px; action lines, sparks, puffs, small flying pieces; nothing tiny or fussy.",
        "- the ULTIMATE (picture 2) is the most dramatic of the three: the biggest pose and the biggest effect, the move clearly stronger "
        "than the skill.",
        "- background: cream paper (#FBF4E2) with one loose oval patch of light coloured-pencil hatching behind the subject, in a pale "
        "colour that contrasts with the hero; nothing else, no scenery, no ground line unless the scene needs it.",
        "",
        "RENDERING: bold dark-brown ink outlines (#2B2118), about 7 px, slightly wobbly like a real pen, thinner (3 px) on small inner "
        "details. Fill every area with ONE flat colour with a soft colour-pencil and crayon grain, as in image 2; the grain is texture only, "
        "never light and dark modelling. Keep the hero's own colours from image 1.",
        NO_SHADOWS,
        "No glow, no halo, no soft light, no gradient, no white shine spots (only a small white catchlight dot in each eye), no glossy or 3D "
        "look, no shine on metal. Energy (flames, lightning, magic, rays, water jets, explosions) is drawn as flat solid shapes with ink outlines.",
        "No text, no letters, no numbers, no runes, no readable symbols anywhere.",
        "",
        "THE 3 PICTURES (number = rectangle in image 3; the card's kind, name and what it does in the game, then what to draw):",
    ]
    for i, c in enumerate(h["cards"], 1):
        L.append(f'{i}. {c["kind"].upper()} "{c["name_en"]}" ({c["does"]}): {scenes[c["id"]].rstrip(". ")}.')
    L += ["", "CANVAS: 1536x1024, landscape.", "", f"Remember: save the image to {save}"]
    return "\n".join(L) + "\n"


def huong_dan(rows, missing):
    L = ["# Tranh thẻ riêng của tướng: gói gửi GPT", "",
         "Người dùng 2026-12-02: gen tranh riêng cho 3 thẻ của mỗi tướng (Chiêu, Tuyệt kỹ, Bị động), một dạng mỗi tướng (dạng mang tên chính).",
         "Mỗi tướng một file prompt: GPT tự mở ảnh mẫu ghi trong file và tự lưu ảnh vào `ArtGen/Cards/rieng/tai_ve/<mã tướng>.png`.",
         "Claude chạy `py -3 -I ArtGen/Cards/rieng/chay.py` (Codex song song, hết hạn mức thì Magnific), soi, rồi `cat.py`, `chep_vao_game.py`.", "",
         "## Ảnh mẫu trông thế nào", "",
         "- image 1: chân dung tướng trong game (`ArtGen/Heroes/the_tuong/mau/<dạng>_game.png`, 820 × 1024, nền trắng, đứng toàn thân).",
         "- image 2: `ArtGen/Cards/tai_ve/luot_01_2.png` (1536 × 1024, nền trắng): tấm 9 tranh thẻ chung đã duyệt, để giữ nét và bộ ký hiệu.",
         "- image 3: `ArtGen/Cards/rieng/gui_gpt/bo_cuc_3.png` (1536 × 1024, nền trắng): 3 ô xám 704 × 440 đánh số 1–3 (hai ô trên, một ô dưới giữa).", "",
         "## Cách kiểm", "",
         "- Đủ 3 ô đúng chỗ, mỗi ô có viền mực, khe trắng giữa các ô; ô 1 Chiêu, ô 2 Tuyệt kỹ, ô 3 Bị động.",
         "- Tướng đúng thiết kế ảnh 1 (đầu, mặt, sừng / tai, màu, vũ khí, số chi), không thêm đồ.",
         "- Nhìn là đoán được thẻ làm gì: đòn đánh trúng hình nộm rơm, cháy = lửa cam trên hình nộm, choáng = sao vàng, giảm thủ = khiên nứt + mũi tên đỏ,"
         " giảm sát thương nhận = khiên xanh / bong bóng, hồi = tim + dấu cộng xanh.",
         "- Tuyệt kỹ hoành tráng hơn Chiêu.",
         "- Không chữ, không số; không bóng đổ, không quầng sáng, không bóng loáng; tô phẳng.", "",
         "## Câu sửa nhanh (gửi GPT kèm file prompt)", "",
         "- Lệch ô: `Same pictures, but put each one exactly inside its rectangle from image 3, with white gutters between them.`",
         "- Tướng sai hình: `Same pictures, but the hero must look exactly like image 1 (same head, face, colours, weapon); change only the pose.`",
         "- Bóng, sáng: `Same pictures, but flat colours only: no shading, no glow, no shine spots, no drop shadows.`",
         "- Nhỏ, rối: `Same pictures, but make the hero and the effect bigger and simpler, readable at 272 x 170 px.`", "",
         f"## File prompt ({len(rows)} tướng)", "",
         "| Tướng | Hệ | Dạng | File prompt | Lưu vào |", "|---|---|---|---|---|"]
    for h, path in rows:
        L.append(f"| {h['name']} | {h['elem']} | {h['form']} | `{path}` | `tai_ve/{h['hero_id']}.png` |")
    if missing:
        L += ["", "Chưa có cảnh (chưa dựng prompt): " + ", ".join(missing)]
    return "\n".join(L) + "\n"


def main():
    ve_bo_cuc()
    os.makedirs(TAI, exist_ok=True)
    rows, missing = [], []
    # cảnh gộp từ mọi canh/*.json (mỗi người viết một file: <hệ>.json, thu.json cho lượt thử)
    scenes = {}
    for f in sorted(os.listdir(CANH)) if os.path.isdir(CANH) else []:
        if f.endswith(".json"):
            scenes.update(json.load(open(os.path.join(CANH, f), encoding="utf-8")))
    for e in ELEMS:
        heroes = json.load(open(os.path.join(VAO, e + ".json"), encoding="utf-8"))
        for h in heroes:
            if not all(scenes.get(c["id"]) for c in h["cards"]):
                missing.append(h["hero_id"])
                continue
            path = os.path.join(GUI, h["hero_id"] + ".txt")
            txt = prompt(h, scenes)
            # chỉ ghi khi đổi: luồng gen đang đọc file cũ thì không bị ghi đè giữa chừng
            if not os.path.exists(path) or open(path, encoding="utf-8").read() != txt:
                open(path, "w", encoding="utf-8").write(txt)
            rows.append((h, path))
    open(os.path.join(GUI, "HUONG_DAN.md"), "w", encoding="utf-8").write(huong_dan(rows, missing))
    print(len(rows), "file prompt;", len(missing), "tướng chưa có cảnh:", " ".join(missing))


if __name__ == "__main__":
    main()

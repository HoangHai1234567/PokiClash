# -*- coding: utf-8 -*-
"""Gói gửi GPT (Codex) vẽ BANNER CHIÊU CUỐI: dải truyện tranh ngang sân lúc tướng tung tuyệt kỹ (UltCutIn). Người dùng 2026-12-01: "cái
thẻ banner khi tướng dùng chiêu cuối bạn thử gen cho tôi thử 5 cái mới thật đẹp vào, 5 tướng bất kỳ tôi test thử, bằng gpt nhé"; duyệt
lượt thử 5 tướng khởi đầu rồi dặn "ok ổn nhớ localize, chia gpt 10 luồng chạy đi" (làm đủ mọi dạng, mỗi dạng một banner).

    py -3 -I ArtGen/Heroes/banner_ult/build_banner.py prep   -> mo_ta/_vao_<hệ>.json (dữ liệu cho người viết mô tả), mo_ta/_nen.json
    py -3 -I ArtGen/Heroes/banner_ult/build_banner.py        -> gui_gpt/<dạng>.txt (dạng nào đã có mô tả trong mo_ta/<hệ>.json), HUONG_DAN.md
    py -3 -I ArtGen/Heroes/banner_ult/chay_codex.py ...      (Codex vẽ nhiều luồng, lưu tai_ve/<dạng>_banner.png; hết hạn mức thì Magnific)
    py -3 -I ArtGen/Heroes/banner_ult/dua_vao_game.py        (cắt cửa sổ dải, đưa vào Assets/03 Art/UltBanners/Resources/UltBanners)

- mo_ta/<hệ>.json: { "<dạng>": {"shot": "...", "move": "...", ["bg": [tên, mã, màu vệt]]} } tiếng Anh: shot = tướng (dáng tung chiêu, biểu
  cảm, quay sang phải), move = chiêu cuối bùng ra quét sang phải (đúng hiệu ứng chiêu cuối trong game của dạng đó), chạy dọc mép trên /
  dưới, giữa để trống cho chữ. "look" lấy từ mô tả ảnh thẻ (ArtGen/Heroes/the_tuong/mo_ta).
- Nền: mỗi DÒNG tướng một màu tối đậm trong DARK (tướng và chiêu sáng hơn nền), chọn màu có sắc độ xa màu chính của tướng (đo trên chân
  dung như ảnh thẻ), tướng cùng hệ không trùng; mô tả có "bg" thì dùng "bg" (5 tướng khởi đầu của lượt thử).
- Ảnh mẫu 1 = chân dung trong game (the_tuong/mau/<dạng>_game.png, 820x1024 nền trắng): thiết kế phải giữ. Ảnh mẫu 2 = ảnh thẻ tướng đã
  duyệt (the_tuong/tai_ve/<dạng>_the.png, 1024x1536). Ảnh mẫu 3 = ArtGen/Islands/refs/world_style.png: nét vẽ, vân chì sáp.
- Hình học (UltCutIn: dải cao 360, xiên Lean 90, mặt tại -290, khối chữ 560 x 240 tại +190, màn 1080 ngang): ảnh ngang 1536x1024, game
  chỉ lấy cửa sổ y 240..784 (1536 x 544, ~2,82:1, phủ khung 1028 x 360 của dải, k ~1,49). Tướng bên trái quay phải (phe mình); phe
  địch game lật gương. Vùng chữ (x 640..1470, y 390..670) giữ yên: chiêu chạy dọc mép trên / dưới, giữa chỉ nền và vệt tốc độ.
- Banner không có chữ (chữ trên dải game in theo ngôn ngữ, qua Loc).
- Đường dẫn tính từ chỗ đặt script (hai máy khác ổ).
"""
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
THE = os.path.join(PROJ, "ArtGen", "Heroes", "the_tuong")
DATA = os.path.join(PROJ, "Assets", "02 Data", "Json")
STAGE = os.path.join(PROJ, "Assets", "01 Script", "Game", "Battle", "StageView.cs")
MOTA = os.path.join(HERE, "mo_ta")
GUI = os.path.join(HERE, "gui_gpt")
TAI = os.path.join(HERE, "tai_ve")
STYLE = os.path.join(PROJ, "ArtGen", "Islands", "refs", "world_style.png")
WIN = (240, 784)  # cửa sổ dải trong ảnh 1536x1024
ELEMS = ("kim", "moc", "thuy", "hoa", "tho")
ELEM_VI = {"kim": "Kim", "moc": "Mộc", "thuy": "Thủy", "hoa": "Hỏa", "tho": "Thổ"}

sys.path.insert(0, THE)
from build_the import forms_of, hero_hues, hsv_of, hue_dist  # noqa: E402

# nền tối đậm: tên, mã, màu vệt tốc độ sáng hơn (tướng và chiêu phải sáng hơn nền)
DARK = [
    ("deep stormy violet", "#3B2D5E", "lighter dusty violet (about #5E4F8C)"),
    ("deep dark teal", "#1E4A48", "lighter muted teal (about #3D7470)"),
    ("deep rust brown", "#5A2E22", "lighter burnt orange-brown (about #8A4C34)"),
    ("deep wine red", "#56203A", "lighter muted raspberry (about #844060)"),
    ("deep navy blue", "#22345A", "lighter slate blue (about #42577F)"),
    ("deep forest green", "#24432C", "lighter moss green (about #46694C)"),
    ("deep plum", "#4A2448", "lighter mauve (about #74466F)"),
    ("deep indigo", "#2A2F63", "lighter periwinkle (about #4D5592)"),
    ("deep olive", "#3E4220", "lighter olive green (about #646A3A)"),
    ("deep petrol blue", "#1F3F4F", "lighter steel teal (about #3E6577)"),
    ("deep brick brown", "#4B2626", "lighter brick red (about #774240)"),
    ("deep charcoal blue", "#2B3340", "lighter slate grey (about #4C5668)"),
    ("deep magenta", "#5A1F4F", "lighter orchid (about #8A447C)"),
    ("deep pine", "#1F3D36", "lighter sage teal (about #3F6458)"),
    ("deep ochre brown", "#5A4220", "lighter amber brown (about #8A6A3C)"),
    ("deep sapphire", "#1D3466", "lighter cornflower blue (about #3F5C9A)"),
]


def load():
    heroes = json.load(open(os.path.join(DATA, "heroes.json"), encoding="utf-8"))["heroes"]
    cards = json.load(open(os.path.join(DATA, "cards.json"), encoding="utf-8"))
    byid = {c["id"]: c for k in ("innate", "traits") for c in cards.get(k, [])}
    return heroes, byid


def looks():
    out = {}
    for e in ELEMS:
        out.update(json.load(open(os.path.join(THE, "mo_ta", e + ".json"), encoding="utf-8")))
    return out


def descs():
    out = {}
    for e in ELEMS:
        p = os.path.join(MOTA, e + ".json")
        if os.path.exists(p):
            out.update(json.load(open(p, encoding="utf-8")))
    return out


def refs(form):
    return (os.path.join(THE, "mau", form + "_game.png"), os.path.join(THE, "tai_ve", form + "_the.png"))


def info():
    """dạng -> (tên tướng / dạng, tên chiêu cuối): cho tờ xem thử"""
    heroes, byid = load()
    out = {}
    for h in heroes:
        u = byid.get(h.get("ult"), {})
        for _, form, fname in forms_of(h):
            out[form] = (fname, u.get("name", ""))
    return out


def stage_notes(hid):
    """các dòng bảng hiệu ứng của StageView có dòng tướng này (chú thích tả chiêu mana / chiêu cuối / đòn đánh theo dạng)"""
    lines = open(STAGE, encoding="utf-8").read().splitlines()
    pat = re.compile(r'^\s*\{ "' + re.escape(hid) + r'",')
    return [ln.strip() for ln in lines if pat.search(ln)]


def assign_bg(heroes, d):
    """mỗi dòng tướng một màu nền tối; cùng hệ không trùng; xa sắc độ chính của tướng; dòng có "bg" sẵn giữ nguyên"""
    used_elem, used_all, out = {}, {}, {}
    fixed = {}
    for h in heroes:
        for _, form, _ in forms_of(h):
            if d.get(form, {}).get("bg"):
                fixed[h["id"]] = tuple(d[form]["bg"])
    for hid, bg in fixed.items():
        e = next(h["elem"] for h in heroes if h["id"] == hid)
        used_elem.setdefault(e, set()).add(bg[0])
        used_all[bg[0]] = used_all.get(bg[0], 0) + 1
        out[hid] = bg
    for h in sorted(heroes, key=lambda x: (x["elem"], x["id"])):
        if h["id"] in out:
            continue
        peaks, colorful = hero_hues([a for _, a, _ in forms_of(h)])
        best = None
        for name, hexc, lines in DARK:
            if name in used_elem.get(h["elem"], set()):
                continue
            hh, ss, _ = hsv_of(hexc)
            strong = [p for p, w in peaks if w > 0.08]
            score = (min(hue_dist(hh, p) for p in strong) if strong else 0.5) * (0.6 + ss)
            if colorful < 0.25:  # tướng xám / trắng: nền có sắc rõ
                score += ss * 0.8
            score -= 0.05 * used_all.get(name, 0)  # rải đều bảng màu
            if best is None or score > best[0]:
                best = (score, (name, hexc, lines))
        bg = best[1]
        used_elem.setdefault(h["elem"], set()).add(bg[0])
        used_all[bg[0]] = used_all.get(bg[0], 0) + 1
        out[h["id"]] = bg
    return out


def prep():
    heroes, byid = load()
    lk = looks()
    the = {}
    for e in ELEMS:
        the.update(json.load(open(os.path.join(THE, "mo_ta", e + ".json"), encoding="utf-8")))
    os.makedirs(MOTA, exist_ok=True)
    per = {}
    for h in heroes:
        fs = forms_of(h)
        for idx, form, fname in fs:
            u = byid.get(h.get("ult"), {})
            game, card = refs(form)
            per.setdefault(h["elem"], []).append({
                "form": form, "form_index": idx, "form_count": len(fs), "form_name": fname,
                "hero_id": h["id"], "hero_name": h["name"], "title": h.get("title", ""), "rarity": h["rarity"],
                "ult": {"name": u.get("name"), "effects": u.get("effects")},
                "look": lk.get(form, {}).get("look"), "card_idea": the.get(form, {}).get("idea"),
                "portrait": game, "card": card, "stage_fx_notes": stage_notes(h["id"]),
            })
    for e, rows in per.items():
        json.dump(rows, open(os.path.join(MOTA, f"_vao_{e}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(e, len(rows), "dạng")
    bg = assign_bg(heroes, descs())
    json.dump({k: list(v) for k, v in bg.items()}, open(os.path.join(MOTA, "_nen.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("nền:", len(bg), "dòng tướng")


def prompt(form, d, look, bg):
    game, card = refs(form)
    save = os.path.join(TAI, form + "_banner.png")
    name, hexc, lines = bg
    y0, y1 = WIN
    return f"""IMAGES (attached in this order; open each from its path):
image 1 = {game}: our HERO exactly as it looks in the game, 820x1024, white background, standing full body. This is the design to keep: {look}
image 2 = {card}: the same hero already drawn close-up in our style for its collectible card (1024x1536). Use it to see how this hero looks drawn big in our style; do not copy its pose, framing or background.
image 3 = {STYLE}: the game's drawing style (a hand-drawn world map, 1024x1536). Use it only for the line and colouring style (ink outline, coloured-pencil and crayon hatching); do not copy its objects, colours or layout.

SAVE: save it as a PNG to {save}
If a file with that name already exists, save as {form}_banner_2.png, {form}_banner_3.png ... in the same folder. Do not edit, move or delete any other file.

TASK: draw the ULTIMATE-MOVE CUT-IN BANNER of our hero (image 1) for a mobile monster-battler game: the wide comic-panel strip that slams across the screen for one second when the hero unleashes its ultimate move. It must look epic, explosive and very polished, like the super-move cut-in of a top fighting game, while staying in our hand-drawn style. The hero is the star: big, close, full of attitude, with its ultimate move exploding out of it.

THE HERO: {d['shot']}

THE ULTIMATE MOVE: {d['move']}

LAYOUT: the canvas is landscape 1536x1024, but the game shows only the wide window from y={y0} to y={y1}, the full width (1536x{y1 - y0}). Compose everything for that window.
- Hero zone, left part (x 0..660): the hero, big and close (head and upper body, or the whole round body for a ball-shaped hero), facing the VIEWER'S RIGHT (mirror image 1 as needed). The head is large, about 300 to 400 px tall, centred around x 300..380; the top of the head, crest, horns or crown stay inside the window (below y={y0 + 30}); the body may be cut by the bottom edge of the window.
- Action zone (x 560..1500): the ultimate move bursts out of the hero and sweeps toward the right. The middle of this zone (x 640..1470, y 390..670) is kept EMPTY on purpose, because the game lays its own interface over it later. So the big shapes of the move run along the TOP and BOTTOM edges of the action zone and at its far right end; that middle band stays background with speed lines and only a few long thin streaks: no face, no eyes, no small busy details, no large white or very pale areas, and NO lettering there.
- The window is a slanted parallelogram and is mirrored when the enemy uses the move: keep all four corners of the window (triangles about 140 px wide along the top and bottom edges) free of anything important.

KEEP THE DESIGN: same hero as image 1: same shape of head and body, same face, eyes, mouth, ears, crest, colours, markings and accessories, same low level of detail, same number of limbs. Only the camera, the pose and the expression change. Do not add armour, jewellery, scars, extra horns, spikes, patterns, weapons, arms, mouths or anything that image 1 does not have.

STYLE: hand-drawn on paper with an ink pen: a wobbly DARK-BROWN outline (about #3A2A1E, not pure black), bold on the silhouette, thin inside lines; every area coloured with coloured pencil and wax crayon so the crayon grain is clearly visible everywhere (not a clean vector look). Flat colouring: every area ONE even colour; the strokes are only grain texture. No shading, no shadows of any kind, no light, no highlights, no gloss, no shine, no glow, no rim light, no gradients, no lens flare. Only a small white catchlight dot in each eye. The effects of the move are drawn the same way: flat ink-outlined shapes in a few solid colours with crayon grain, bold and readable, never glowing or blurred.

BACKGROUND: a dramatic comic-book panel background: one flat {name} colour (about {hexc}) covered with manga focus lines radiating from behind the hero's head across the whole strip, drawn as long tapered coloured-pencil strokes in a {lines} tone, plus a few thin dark ink strokes and a couple of bold ink impact marks near the hero. The background stays darker than the hero and the move so they pop out. No gradient, no glow, no light beams, no vignette, no scenery other than what the move itself creates.

NO TEXT AT ALL: do not write the name of the move or any title, word, letter, number, sound-effect lettering (no onomatopoeia like "BOOM") or logo anywhere in the picture, in any language. The picture is only the hero, the move and the background.

CANVAS: landscape 1536x1024; above y={y0} and below y={y1} just continue the background and the shapes (they get cut off). No frame, no border, no panel edges, no UI.
"""


def guide(rows):
    y0, y1 = WIN
    L = [
        "# Banner chiêu cuối (dải tuyệt kỹ): mọi dạng tướng",
        "",
        "Người dùng 2026-12-01: gen banner chiêu cuối thật đẹp bằng GPT; duyệt lượt thử 5 tướng khởi đầu rồi cho làm đủ mọi dạng, Codex 10 luồng.",
        "Mỗi dạng một file prompt, gửi GPT (Codex) đường dẫn file là đủ: GPT tự mở ảnh mẫu ghi trong file và tự lưu ảnh.",
        "Claude chạy `chay_codex.py` (10 luồng, hết hạn mức Codex thì Magnific), rồi `dua_vao_game.py` đưa vào game.",
        "",
        "Ảnh mẫu của mọi file:",
        "- ảnh 1 = chân dung tướng trong game (`the_tuong/mau/<dạng>_game.png`, 820x1024, nền trắng, đứng toàn thân): thiết kế phải giữ;",
        "- ảnh 2 = ảnh thẻ tướng đã duyệt (`the_tuong/tai_ve/<dạng>_the.png`, 1024x1536, cận mặt trên phông trầm): con này vẽ to theo nét game;",
        f"- ảnh 3 = `{STYLE}` (bản đồ thế giới vẽ tay 1024x1536: nét vẽ, gạch chì).",
        f"Lưu vào `{TAI}\\<dạng>_banner.png` (trùng tên thì thêm _2, _3).",
        "",
        f"Ảnh ngang 1536x1024; game chỉ lấy cửa sổ y {y0}..{y1} (1536 x {y1 - y0}), phủ dải 1028 x 360 của màn 1080 ngang.",
        "Tướng bên trái quay phải (phe mình); phe địch game lật gương ảnh. Chữ \"Tuyệt kỹ · tên tướng\" + tên chiêu game in đè ở nửa phải (theo ngôn ngữ).",
        "",
        "## Danh sách",
        "",
        "| Hệ | Tướng | Dạng | Chiêu cuối | Nền | File prompt |",
        "|---|---|---|---|---|---|",
    ]
    for h, form, fname, ult, bg, path in rows:
        L.append(f"| {ELEM_VI[h['elem']]} | {h['name']} | {fname} (`{form}`) | {ult} | {bg[0]} {bg[1]} | `{path}` |")
    L += [
        "",
        "## Cách kiểm",
        "",
        "- Tướng to bên trái, quay phải, đầu cao ~300–400 px, đỉnh đầu trong cửa sổ; đúng thiết kế (màu, mào, tai, vệt, số chi), không thêm thứ con gốc không có.",
        "- Biểu cảm \"chiến\", dáng tung chiêu có lực; chiêu bùng ra quét sang phải, đúng chiêu trong game.",
        "- Vùng chữ (x 640..1470, y 390..670) yên: nền + vệt tốc độ, không mặt, không mảng trắng lớn.",
        "- Bốn góc cửa sổ không có thứ quan trọng (dải xiên, phe địch lật gương).",
        "- Nét mực nâu rung, vân chì sáp rõ; tô phẳng, không bóng, không ánh sáng, không quầng; một chấm sáng trong mắt. Không chữ.",
        "",
        "## Câu sửa nhanh (gen.py --note \"...\")",
        "",
        "- \"Bigger hero: the head must be about 380 px tall inside the window.\"",
        "- \"Keep the middle of the right half calm: move the big effect shapes to the top and bottom edges.\"",
        "- \"Keep the design of image 1 exactly: same face, eyes and markings; remove the added details.\"",
        "- \"Dark-brown wobbly outline and visible crayon grain, not a clean vector look.\"",
        "- \"Flat colours only: remove every shadow, highlight and glow.\"",
        "- \"The hero must face the viewer's right.\"",
    ]
    return "\n".join(L) + "\n"


def build():
    heroes, byid = load()
    lk = looks()
    d = descs()
    bgs = assign_bg(heroes, d)
    os.makedirs(GUI, exist_ok=True)
    os.makedirs(TAI, exist_ok=True)
    rows, missing = [], []
    for h in heroes:
        ult = byid.get(h.get("ult"), {}).get("name", "")
        for _, form, fname in forms_of(h):
            dd = d.get(form)
            if not dd or not dd.get("shot") or not dd.get("move"):
                missing.append(form)
                continue
            if not all(os.path.exists(r) for r in refs(form)):
                print("thiếu ảnh mẫu:", form)
                missing.append(form)
                continue
            path = os.path.join(GUI, form + ".txt")
            text = prompt(form, dd, lk[form]["look"], bgs[h["id"]])
            if not os.path.exists(path) or open(path, encoding="utf-8").read() != text:
                open(path, "w", encoding="utf-8").write(text)
            rows.append((h, form, fname, ult, bgs[h["id"]], path))
    rows.sort(key=lambda r: (ELEMS.index(r[0]["elem"]), r[0]["id"], r[1]))
    open(os.path.join(GUI, "HUONG_DAN.md"), "w", encoding="utf-8").write(guide(rows))
    print(len(rows), "file prompt;", len(missing), "dạng chưa có mô tả")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "prep":
        prep()
    else:
        build()

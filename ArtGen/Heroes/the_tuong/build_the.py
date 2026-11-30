# -*- coding: utf-8 -*-
"""Gói gửi GPT (Codex) vẽ ảnh THẺ TƯỚNG cho mọi dạng tướng: cận mặt, biểu cảm, góc máy động (người dùng 2026-11-30: "concept kiểu
chụp lại pose tướng không đẹp, sáng tạo hơn làm kiểu pose cận mặt có biểu cảm, như kiểu thẻ trong clash royale"; duyệt lượt thử 5 tướng
rồi dặn: "đừng để background các tướng cùng hệ giống nhau quá ... nên chọn những màu nào chìm một chút để tôn tướng lên").

    py -3 -I ArtGen/Heroes/the_tuong/build_the.py prep     -> mau/<dạng>_game.png, mo_ta/_vao_<hệ>.json (dữ liệu cho người viết mô tả),
                                                              mo_ta/_nen.json (màu phông từng tướng)
    py -3 -I ArtGen/Heroes/the_tuong/build_the.py          -> gui_gpt/<dạng>.txt (dạng nào đã có mô tả trong mo_ta/<hệ>.json), HUONG_DAN.md
    py -3 -I ArtGen/Spine/gen.py ArtGen/Heroes/the_tuong/gui_gpt/<dạng>.txt     (Codex vẽ, lưu tai_ve/<dạng>_the.png)
    py -3 -I ArtGen/Heroes/the_tuong/dua_vao_game.py     (cắt khung 4:5, đưa vào Assets/03 Art/HeroCards/Resources/HeroCards)

- Ảnh mẫu 1 = chân dung trong game (Assets/03 Art/Heroes/Resources/<dạng>/<dạng>_portrait.png, lưu vuông 512 kéo giãn từ khung 4:5):
  prep trả về đúng 4:5, lót trắng, phóng 2 lần vào mau/. Không đính concept cũ (vài con đã đổi hình sau concept: Linh Điểu, Nhật Vương).
- mo_ta/<hệ>.json: { "<dạng>": {"look": "...", "idea": "...", "fly": "..."} } tiếng Anh: look = tả hình (để GPT giữ đúng thiết kế),
  idea = cảnh cận mặt (bộ phận nào trong khung, biểu cảm, bộ phận chồm vào ống kính, lấy ý từ chiêu), fly = vật bay quanh (theo hệ).
- Phông: mỗi DÒNG tướng một màu trầm (hơi xỉn, độ sáng vừa) trong bảng PALETTE; chọn màu có sắc độ xa nhất với màu chính của tướng
  (đo trên chân dung các dạng), các tướng cùng hệ không trùng màu; tướng xám / trắng (ít màu) chọn màu có sắc rõ hơn. Vật bay theo
  hệ giữ chất hệ (thẻ đã có nhãn hệ, vòng Tương khắc).
- Ảnh thẻ: dọc 1024x1536, thẻ trong game cắt khung 4:5 ở giữa (y 128..1408). Đường dẫn tính từ chỗ đặt script (hai máy khác ổ).
"""
import colorsys
import json
import os
import sys

import numpy as np
from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
ART = os.path.join(PROJ, "Assets", "03 Art", "Heroes", "Resources")
DATA = os.path.join(PROJ, "Assets", "02 Data", "Json")
MAU = os.path.join(HERE, "mau")
MOTA = os.path.join(HERE, "mo_ta")
GUI = os.path.join(HERE, "gui_gpt")
TAI = os.path.join(HERE, "tai_ve")
STYLE = os.path.join(PROJ, "ArtGen", "Islands", "refs", "world_style.png")

ELEM_EN = {"kim": "metal", "moc": "wood", "thuy": "water", "hoa": "fire", "tho": "earth"}
ELEM_VI = {"kim": "Kim", "moc": "Mộc", "thuy": "Thủy", "hoa": "Hỏa", "tho": "Thổ"}
RAR_VI = {"common": "thường", "uncommon": "không thường", "rare": "hiếm", "epic": "sử thi", "legend": "huyền thoại"}
FLY_DEFAULT = {
    "kim": "a few small gears, bolts and metal flakes",
    "moc": "a few green leaves and small seeds",
    "thuy": "water droplets and a few small bubbles",
    "hoa": "small embers and tiny flames",
    "tho": "small pebbles and sand grains",
}
# màu phông trầm: hơi xỉn, độ sáng vừa (tướng sáng, đậm màu nổi lên); tên + mã để GPT bám
PALETTE = [
    ("dusty teal", "#5E8C8A"), ("slate blue", "#5B6E8F"), ("muted plum", "#7A5C7E"), ("olive moss", "#7C8452"),
    ("warm taupe", "#8C7B6B"), ("dusty rose", "#A87C80"), ("muted indigo", "#535C86"), ("sage green", "#8FA387"),
    ("muted terracotta", "#A0695A"), ("petrol blue", "#3F6F7A"), ("muted mustard", "#B0974F"), ("lavender grey", "#8E89A8"),
    ("muted burgundy", "#80485A"), ("pine green", "#4A6E5A"), ("dusty violet", "#6E5E99"), ("faded denim", "#6F87A6"),
    ("clay brown", "#8A6A52"), ("seafoam grey", "#7FA39A"), ("mauve", "#9A7690"), ("stone grey", "#7D8087"),
]


def hsv_of(hexc):
    r, g, b = (int(hexc[i:i + 2], 16) / 255 for i in (1, 3, 5))
    return colorsys.rgb_to_hsv(r, g, b)


def load():
    heroes = json.load(open(os.path.join(DATA, "heroes.json"), encoding="utf-8"))["heroes"]
    cards = json.load(open(os.path.join(DATA, "cards.json"), encoding="utf-8"))
    byid = {}
    for k in ("innate", "traits"):
        for c in cards.get(k, []):
            byid[c["id"]] = c
    return heroes, byid


def forms_of(h):
    seen, out = set(), []
    for i, f in enumerate(h.get("forms") or []):
        a = f["aola"] if isinstance(f, dict) else f
        if a in seen:
            continue
        seen.add(a)
        out.append((i + 1, a, f.get("name", h["name"]) if isinstance(f, dict) else h["name"]))
    return out


def ref_path(form):
    return os.path.join(MAU, form + "_game.png")


def make_ref(form):
    os.makedirs(MAU, exist_ok=True)
    src = os.path.join(ART, form, form + "_portrait.png")
    dst = ref_path(form)
    im = Image.open(src).convert("RGBA").resize((820, 1024), Image.LANCZOS)
    bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
    bg.alpha_composite(im)
    bg.convert("RGB").save(dst)
    return dst


def hero_hues(forms):
    """màu chính của tướng: sắc độ của các điểm đậm màu (bỏ nét mực, điểm xám / trắng) trên chân dung các dạng; trả (danh sách
    (sắc độ 0..1, trọng số), tỉ lệ điểm đậm màu)"""
    hist = np.zeros(36)
    tot = sat = 0
    for form in forms:
        p = os.path.join(ART, form, form + "_portrait.png")
        if not os.path.exists(p):
            continue
        a = np.asarray(Image.open(p).convert("RGBA").resize((128, 128))).astype(np.float32) / 255
        m = a[..., 3] > 0.8
        rgb = a[..., :3][m]
        if not len(rgb):
            continue
        mx, mn = rgb.max(1), rgb.min(1)
        s = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
        keep = (mx > 0.3) & (s > 0.28)
        tot += len(rgb)
        sat += int(keep.sum())
        for r, g, b, w in zip(*rgb[keep].T, s[keep]):
            h, _, _ = colorsys.rgb_to_hsv(r, g, b)
            hist[int(h * 36) % 36] += w
    if hist.sum() == 0:
        return [], 0.0
    hist /= hist.sum()
    peaks = [(i / 36 + 1 / 72, hist[i]) for i in np.argsort(-hist)[:6] if hist[i] > 0.04]
    return peaks, sat / max(1, tot)


def hue_dist(a, b):
    d = abs(a - b) % 1
    return min(d, 1 - d)


def assign_bg(heroes):
    """mỗi dòng tướng một màu phông; cùng hệ không trùng; xa sắc độ chính của tướng"""
    used_elem, used_all, out = {}, {}, {}
    for h in sorted(heroes, key=lambda x: (x["elem"], x["id"])):
        peaks, colorful = hero_hues([a for _, a, _ in forms_of(h)])
        best = None
        for name, hexc in PALETTE:
            if name in used_elem.get(h["elem"], set()):
                continue
            hh, ss, vv = hsv_of(hexc)
            if peaks:
                d = min(hue_dist(hh, p) for p, w in peaks if w > 0.08) if any(w > 0.08 for _, w in peaks) else 0.5
                score = d * (0.6 + ss)  # màu xỉn quá thì kém tách với tướng
            else:
                score = 0.25
            if colorful < 0.25:  # tướng xám / trắng: cần phông có sắc rõ, không xám
                score += ss * 0.8 - (0.4 if ss < 0.15 else 0)
            score -= 0.03 * used_all.get(name, 0)  # rải đều bảng màu
            if best is None or score > best[0]:
                best = (score, name, hexc)
        _, name, hexc = best
        used_elem.setdefault(h["elem"], set()).add(name)
        used_all[name] = used_all.get(name, 0) + 1
        out[h["id"]] = {"name": name, "hex": hexc, "hero_hues": [round(p * 360) for p, _ in peaks[:3]], "colorful": round(colorful, 2)}
    return out


def card_info(byid, cid):
    c = byid.get(cid)
    if not c:
        return None
    return {"name": c.get("name"), "flavor": c.get("flavor") or c.get("desc") or ""}


def prep():
    heroes, byid = load()
    os.makedirs(MOTA, exist_ok=True)
    per_elem = {}
    for h in heroes:
        for idx, form, fname in forms_of(h):
            make_ref(form)
            per_elem.setdefault(h["elem"], []).append({
                "form": form, "form_index": idx, "form_count": len(forms_of(h)), "form_name": fname,
                "hero_id": h["id"], "hero_name": h["name"], "title": h.get("title", ""), "rarity": h["rarity"],
                "skill": card_info(byid, h.get("skill")), "ult": card_info(byid, h.get("ult")), "passive": card_info(byid, h.get("passive")),
                "portrait": ref_path(form),
            })
    for e, rows in per_elem.items():
        json.dump(rows, open(os.path.join(MOTA, f"_vao_{e}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(e, len(rows), "dạng")
    bg = assign_bg(heroes)
    json.dump(bg, open(os.path.join(MOTA, "_nen.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("màu phông:", len(bg), "tướng")


def prompt(h, form, d, bg):
    ref = ref_path(form)
    fly = d.get("fly") or FLY_DEFAULT[h["elem"]]
    save = os.path.join(TAI, form + "_the.png")
    return f"""IMAGES (attached in this order; open each from its path):
image 1 = {ref}: our HERO exactly as it looks in the game, 820x1024, white background, standing full body. This is the design to keep: {d['look']}
image 2 = {STYLE}: the game's drawing style (a hand-drawn world map, 1024x1536). Use it only for the line and colouring style (ink outline, coloured-pencil and crayon hatching); do not copy its objects, colours or layout.

SAVE: save it as a PNG to {save}
If a file with that name already exists, save as {form}_the_2.png, {form}_the_3.png ... in the same folder. Do not edit, move or delete any other file.

TASK: draw a collectible CARD ILLUSTRATION of our hero (image 1) for the hero card of a mobile monster-battler game. It must be a dramatic, creative CLOSE-UP with a big expression, NOT a copy of the standing pose of image 1 and NOT a full-body picture.

THE SHOT: {d['idea']}

FRAMING:
- Tight close-up: the face is the subject and fills a large part of the card (about half of the window height); the body is cut by the bottom edge of the card window, as if the hero leans into the camera. The whole silhouette of the head stays readable.
- Dynamic camera: a slightly low angle, a small tilt, strong foreshortening on the part that reaches toward the viewer. That part may go past the left, right or bottom edge of the window; the top of the head, crest, ears or crown stay inside the window.
- Big, readable, exaggerated cartoon expression with attitude, still cute; not a happy mascot, not scary or gory.
- Keep the top-left and top-right corners of the window (about 22% of the width and 14% of the height each) free of the face and eyes: the game puts a badge and a ribbon there (flying bits may pass there).

KEEP THE DESIGN: same hero as image 1: same shape of head and body, same face, eyes, mouth, ears, crest, colours, markings and accessories, same low level of detail, same number of limbs. Only the camera, the pose and the expression change. Do not add armour, jewellery, scars, extra horns, spikes, patterns, weapons, arms, mouths or anything that image 1 does not have.

STYLE: hand-drawn on paper with an ink pen: a wobbly DARK-BROWN outline (about #3A2A1E, not pure black), bold on the silhouette, thin inside lines; every area coloured with coloured pencil and wax crayon so the crayon grain is clearly visible everywhere (not a clean vector look). Flat colouring: every area ONE even colour; the strokes are only grain texture. No shading, no shadows of any kind, no light, no highlights, no gloss, no shine on metal, no glow, no rim light, no gradients. Only a small white catchlight dot in each eye.

BACKGROUND: one flat, muted {bg['name']} background (about {bg['hex']}, a soft mid-tone colour) with diagonal coloured-pencil hatching in slightly lighter and darker tones of that same colour, drawn like image 2. It is a quiet colour that must stay clearly different in hue and brightness from the hero's own colours, so the hero pops out. Plus {fly} (small, ink outlined, flat colour) and a few short ink speed strokes to add motion. No scenery, no ground, no horizon, no halo or glow behind the hero, no light rays, no vignette.

CANVAS: portrait 1024x1536. The card shows only the 4:5 window in the middle: the full width, from y=128 to y=1408. Compose the picture for that window; the strips above y=128 and below y=1408 get cut off (just continue the background and the body there). No frame, no border, no text, no logo, no card template.
"""


def build():
    heroes, _ = load()
    bgs = json.load(open(os.path.join(MOTA, "_nen.json"), encoding="utf-8"))
    os.makedirs(GUI, exist_ok=True)
    os.makedirs(TAI, exist_ok=True)
    rows, missing = [], []
    for h in heroes:
        desc = {}
        p = os.path.join(MOTA, h["elem"] + ".json")
        if os.path.exists(p):
            desc = json.load(open(p, encoding="utf-8"))
        for idx, form, fname in forms_of(h):
            d = desc.get(form)
            if not d or not d.get("look") or not d.get("idea"):
                missing.append(form)
                continue
            path = os.path.join(GUI, form + ".txt")
            open(path, "w", encoding="utf-8").write(prompt(h, form, d, bgs[h["id"]]))
            rows.append((h, idx, form, fname, path))
    open(os.path.join(GUI, "HUONG_DAN.md"), "w", encoding="utf-8").write(guide(rows, bgs))
    print(len(rows), "file prompt;", len(missing), "dạng chưa có mô tả:", " ".join(missing))


def guide(rows, bgs):
    L = [
        "# Ảnh thẻ tướng: cận mặt, biểu cảm (mọi dạng tướng)",
        "",
        "Người dùng dặn 2026-11-30: kiểu thẻ đánh nhau, cận mặt, biểu cảm mạnh, góc máy động; phông màu trầm, tướng cùng hệ không trùng phông.",
        "Mỗi dạng một file prompt, gửi GPT (Codex) đường dẫn file là đủ: GPT tự mở ảnh mẫu ghi trong file và tự lưu ảnh.",
        "Claude chạy bằng `py -3 -I ArtGen/Spine/gen.py <file prompt>` (từng file một), rồi `dua_vao_game.py` đưa vào game.",
        "",
        "Ảnh mẫu của mọi file: ảnh 1 = chân dung tướng trong game (mau/<dạng>_game.png, 820x1024, nền trắng, đứng toàn thân);",
        f"ảnh 2 = `{STYLE}` (bản đồ thế giới vẽ tay 1024x1536: nét vẽ, gạch chì). Lưu vào `{TAI}\\<dạng>_the.png` (trùng tên thì thêm _2, _3).",
        "",
        "## Danh sách",
        "",
        "| Hệ | Tướng | Dạng | Độ hiếm | Phông | File prompt |",
        "|---|---|---|---|---|---|",
    ]
    for h, idx, form, fname, path in sorted(rows, key=lambda r: (r[0]["elem"], r[0]["id"], r[1])):
        bg = bgs[h["id"]]
        L.append(f"| {ELEM_VI[h['elem']]} | {h['name']} | {fname} ({idx}) | {RAR_VI.get(h['rarity'], h['rarity'])} | {bg['name']} {bg['hex']} | `{path}` |")
    L += [
        "",
        "## Cách kiểm",
        "",
        "- Cận mặt, mặt chiếm khoảng nửa khung, thân bị mép dưới cắt; không phải dáng đứng toàn thân.",
        "- Biểu cảm rõ, có thái độ mà vẫn dễ thương; góc máy động, một bộ phận chồm về phía người xem.",
        "- Đúng thiết kế con trong game (màu, mào, tai, vệt, phụ kiện, số chi); không thêm giáp, gai, hoa văn, miệng, tay.",
        "- Nét mực nâu rung, vân chì sáp rõ (không phẳng như vector); tô phẳng, không bóng, không ánh sáng; một chấm sáng trong mắt.",
        "- Phông đúng màu trầm ghi trong bảng, khác hẳn màu tướng; tướng cùng hệ không trùng phông; vài vật bay theo hệ; không cảnh.",
        "- Khung thẻ là phần giữa y 128..1408 của ảnh 1024x1536; hai góc trên khung không có mặt, mắt.",
        "",
        "## Câu sửa nhanh (gen.py --note \"...\")",
        "",
        "- \"Closer: the face must fill about half of the card window; cut the body at the bottom edge.\"",
        "- \"Pull the camera back a little: the whole head and shoulders must be readable.\"",
        "- \"Keep the design of image 1 exactly: same face, eyes and markings; remove the added details.\"",
        "- \"Dark-brown wobbly outline and visible crayon grain, not a clean vector look.\"",
        "- \"Flat colours only: remove every shadow, highlight and glow.\"",
        "- \"Keep the top corners of the window clear of the face.\"",
    ]
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "prep":
        prep()
    else:
        build()

# -*- coding: utf-8 -*-
"""Gói gửi GPT (Codex) cho UI sảnh bản 4 (người dùng 2026-12-02, gửi ảnh sảnh Clash Royale: "thiết kế lại UI phần đảo chính này cho gọn
gàng": thanh kinh nghiệm ở trên; ô cấp thành BANNER người chơi (tạm vài banner tĩnh, banner động bán sau), chạm mở màn hồ sơ; icon nhận
quà và icon bên phải đơn giản, ít chi tiết, màu nổi, dễ nhìn; nút cài đặt ba gạch trong ô vuông bo góc đồng bộ; dời nút AFK).

    py -3 -I ArtGen/Hud/sanh_v4/build_v4.py          -> gui_gpt/to_icon_<a..d>.txt, gui_gpt/banner_<mã>.txt, gui_gpt/HUONG_DAN.md
    py -3 -I ArtGen/Spine/gen.py ArtGen/Hud/sanh_v4/gui_gpt/<file>.txt     (Codex vẽ, lưu vào tai_ve/)
    py -3 -I ArtGen/Hud/sanh_v4/cat_v4.py            -> cắt icon (tách nền hồng sen), banner (cửa sổ dải) vào Assets/03 Art/Hud/v4

- Tờ icon: ngang 1536x1024, lưới 3 cột x 2 hàng ô 512; mỗi ô một icon giữa ô, nền HỒNG SEN phẳng #FF00FF (cat_v4.py tách nền bằng loang từ
  mép + gỡ viền hồng ở mép nét mực). Icon chỉ là vật: game đặt nó trong ô vuông bo góc viền trắng, lòng tô màu (HubTileMenu / HubHudMenu).
- Banner: ngang 1536x1024, game lấy cửa sổ y 272..752 (1536 x 480, 3,2:1); dải tối dưới cùng của banner do game vẽ để in tên người chơi.
- Đường dẫn tính từ chỗ đặt script (hai máy khác ổ).
"""
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
GUI = os.path.join(HERE, "gui_gpt")
TAI = os.path.join(HERE, "tai_ve")
STYLE = os.path.join(PROJ, "ArtGen", "Islands", "refs", "world_style.png")
ISLE = os.path.join(PROJ, "Assets", "03 Art", "Islands")
WIN = (272, 752)

# tờ icon: mã tờ -> 6 icon (tên file sau khi cắt, mô tả tiếng Anh), theo thứ tự ô trái -> phải, trên -> dưới
SHEETS = {
    "a": [
        ("den", "a round GOLD MEDAL with a big five-point star in the middle and two short red ribbon tails hanging under it"),
        ("hang", "a cluster of THREE big VIOLET CRYSTALS growing from one small grey rock, the middle crystal tallest"),
        ("so_phep", "a thick CLOSED SPELL BOOK seen at a slight angle: deep purple cover with one gold star emblem on the front, cream page edges"),
        ("so_the", "THREE playing CARDS fanned out like a hand: a blue card, a yellow card in front with one white star, a green card"),
        ("afk", "an HOURGLASS with a chunky wooden frame (top and bottom caps, two side posts) and bright PINK sand: a small pile in the bottom bulb, a little left in the top bulb"),
        ("lo_bi", "a round GLASS JAR with a brown cork, holding four big PINK balls (each ball pink on top, white on the bottom, a thin dark band and a small round button in the middle)"),
    ],
    "b": [
        ("nhap_mon", "a cube GIFT BOX: red box, wide yellow ribbon crossing it, a big yellow bow on top"),
        ("khoi_hanh", "a chunky green adventurer BACKPACK with one front pocket and a brown strap, a rolled orange blanket on top"),
        ("flash", "a big zig-zag LIGHTNING BOLT, bright yellow"),
        ("hot", "a big FLAME: orange outer flame with a yellow inner flame, three rounded tongues"),
        ("relief", "a LIFE RING: thick ring with four red and four white segments"),
        ("companion", "a big plump red HEART"),
    ],
    "c": [
        ("nearstar", "a big plump five-point GOLD STAR with a small green up-arrow at its lower right"),
        ("jump", "a small cartoon ROCKET flying up-right: white body, red nose cone and red fins, one round blue window, a short orange flame at the tail"),
        ("newisle", "a tiny round ISLAND: a sandy mound with one green palm tree and a small red flag"),
        ("comeback", "a closed ENVELOPE, cream paper, with a round red heart seal in the middle"),
        ("chain", "TWO small GIFT BOXES side by side (a purple box with a yellow ribbon, a blue box with a pink ribbon) joined by a short golden chain"),
        ("offer", "a PRICE TAG: an orange tag with a round hole and a short string, one white star on it"),
    ],
    "d": [
        ("menu", "a MENU ICON: three thick horizontal cream bars with rounded ends, stacked with even gaps (nothing else)"),
        ("cup", "a gold TROPHY CUP with two round handles on a short dark base"),
        ("flag", "a red FLAG on a short wooden pole stuck in a small green grass mound"),
        ("pen", "a yellow PENCIL lying diagonally, pink eraser on the top end, sharpened tip at the lower left"),
        ("crown", "a small gold CROWN with three points, each point topped with a round red gem"),
        ("fav", "a big plump pink-red HEART with a small gold five-point star on its upper left"),
    ],
}

# banner tĩnh: mã -> (tên Việt, đảo mẫu hoặc None, cảnh tiếng Anh)
BANNERS = {
    "ban_do": ("Bản Đồ", None, "an old explorer's MAP spread out: warm parchment colour, a big hand-drawn compass rose on the left third, a dotted route line winding to the right past two tiny islands drawn on the map, a small sailing ship on the right, a few faint wave marks"),
    "thuy": ("Biển Xanh", "thuy", "a bright tropical SEA panorama: big curling turquoise waves rolling from left to right, a red and white striped lighthouse on a small rock near the right, two simple seagulls, a few white foam curls"),
    "hoa": ("Núi Lửa", "hoa", "a VOLCANO panorama: a big dark-red volcano on the right erupting with orange lava, lava rivers flowing down, dark grey rocks in front, round orange embers floating, a warm orange sky"),
    "moc": ("Rừng Già", "moc", "a lush FOREST panorama: a giant old tree with a huge round green canopy on the left, smaller round trees and bushes going to the right, a few red-capped mushrooms, falling green leaves, a light green sky"),
    "kim": ("Xưởng Máy", "kim", "a MACHINE WORKSHOP panorama: big brass and steel gears interlocking, copper pipes with rivets running across, a small chimney puffing round grey steam clouds, a few yellow sparks, a muted blue-grey sky"),
    "tho": ("Hẻm Đá", "tho", "a DESERT CANYON panorama: tall orange-tan sandstone cliffs with layered stripes, a natural rock arch in the middle-right, a round yellow sun, a few green cacti, small pebbles in the sand"),
}

ICON_STYLE = """STYLE OF EVERY ICON: a chunky, simple mobile-game LOBBY BUTTON icon. One bold object with a big, clear, instantly readable silhouette; at most three flat, bright, saturated colours plus the outline; very few inner lines; NO tiny details, no sparkles, no stars around it, no motion lines, no text, no numbers. Hand-drawn on paper with an ink pen: a wobbly DARK-BROWN outline (about #3A2A1E, not pure black), bold on the silhouette (about 12 px at this size), thin inside lines; colours laid in with coloured pencil and wax crayon so a light crayon grain shows (like image 1), but every area stays ONE even colour. No shading, no shadows (no drop shadow, no cast shadow under the object), no highlights, no gloss, no glow, no gradients. No white sticker border around the icon: the outline is the outer edge."""


def sheet_prompt(code, items):
    save = os.path.join(TAI, f"to_icon_{code}.png")
    cells = []
    for k, (name, desc) in enumerate(items):
        col, row = k % 3, k // 3
        x0, y0 = col * 512, row * 512
        cells.append(f"- cell {k + 1} (x {x0}..{x0 + 512}, y {y0}..{y0 + 512}): {desc}.")
    return f"""IMAGES (attached in this order; open each from its path):
image 1 = {STYLE}: the game's drawing style (a hand-drawn world map, 1024x1536). Use it only for the line and colouring style (ink outline, coloured-pencil and crayon grain); do not copy its objects, colours or layout.

SAVE: save it as a PNG to {save}
If a file with that name already exists, save as to_icon_{code}_2.png, to_icon_{code}_3.png ... in the same folder. Do not edit, move or delete any other file.

TASK: draw a SHEET OF SIX separate game ICONS on one canvas, for the side buttons of the main lobby of a mobile monster-battler game. The game puts each icon inside a rounded square button with its own colour, so draw only the object itself.

LAYOUT: landscape 1536x1024 split into a grid of 3 columns x 2 rows of 512x512 cells (no grid lines drawn). One icon per cell, centred, filling about 75 to 80 percent of the cell, never touching the cell edges (keep at least 40 px of background around it), never overlapping another cell.
{chr(10).join(cells)}
All six icons share exactly the same style, outline thickness and level of detail, as one matching set.

{ICON_STYLE}

BACKGROUND: perfectly flat solid MAGENTA (#FF00FF) everywhere outside the icons, the same in all cells: no texture, no paper grain, no shadows, no gradient, no lines on it. Never use that pure magenta inside an icon: any pink in an icon (balls, sand, eraser) is a soft rose pink (about #F08AA8), clearly different from the background.

CANVAS: landscape 1536x1024. No frame, no border, no labels, no text anywhere.
"""


def banner_prompt(code, name, isle, scene):
    save = os.path.join(TAI, f"banner_{code}.png")
    y0, y1 = WIN
    refs = [f"image 1 = {STYLE}: the game's drawing style (a hand-drawn world map, 1024x1536). Use it for the line and colouring style (ink outline, coloured-pencil and crayon hatching) and its cheerful colours; do not copy its layout."]
    if isle:
        p = os.path.join(ISLE, f"sanh_dao_{isle}.png")
        refs.append(f"image 2 = {p}: one island of the game's world map, the {name} island. Use it for the look, materials and colours of this theme; do not copy its layout or camera (the banner is a side view panorama, not a top-down island).")
    return f"""IMAGES (attached in this order; open each from its path):
{chr(10).join(refs)}

SAVE: save it as a PNG to {save}
If a file with that name already exists, save as banner_{code}_2.png, banner_{code}_3.png ... in the same folder. Do not edit, move or delete any other file.

TASK: draw a decorative PLAYER BANNER for the profile of a mobile monster-battler game: a wide panoramic strip the player shows off next to their name in the lobby and on their profile page. Theme "{name}": {scene}.

LAYOUT: landscape 1536x1024, but the game shows only the wide window from y={y0} to y={y1} (the full width, 1536x{y1 - y0}, 3.2:1). Compose the whole scene for that window: the main shapes big and readable even when the banner is shown small (about 560x175 on a phone), only a few large elements, no small busy details. The bottom quarter of the window (y {y1 - 120}..{y1}) stays simple (plain ground, sand, sea or paper) because the game lays a dark strip with the player's name over it. Above y={y0} and below y={y1} just continue the scene (it gets cut off).

STYLE: hand-drawn on paper with an ink pen: a wobbly DARK-BROWN outline (about #3A2A1E, not pure black), bold on big shapes, thin inside lines; every area coloured with coloured pencil and wax crayon so the crayon grain is clearly visible (like image 1), bright cheerful colours. Flat colouring: every area ONE even colour, the strokes are only grain. No shading, no shadows, no light rays, no highlights, no gloss, no glow, no gradients, no vignette.

NO TEXT AT ALL: no words, letters, numbers, logos or signs anywhere. No characters, no people, no monsters: only the scene.

CANVAS: landscape 1536x1024. No frame, no border, no ribbon, no UI.
"""


def main():
    os.makedirs(GUI, exist_ok=True)
    os.makedirs(TAI, exist_ok=True)
    files = []
    for code, items in SHEETS.items():
        p = os.path.join(GUI, f"to_icon_{code}.txt")
        open(p, "w", encoding="utf-8").write(sheet_prompt(code, items))
        files.append(p)
    for code, (name, isle, scene) in BANNERS.items():
        p = os.path.join(GUI, f"banner_{code}.txt")
        open(p, "w", encoding="utf-8").write(banner_prompt(code, name, isle, scene))
        files.append(p)
    open(os.path.join(GUI, "HUONG_DAN.md"), "w", encoding="utf-8").write(guide())
    print(len(files), "file prompt")


def guide():
    L = ["# UI sảnh bản 4: icon đơn giản + banner người chơi", "",
         "Người dùng 2026-12-02: sảnh gọn kiểu Clash Royale; icon nhận quà / cột phải đơn giản, màu nổi; nút ≡; banner tĩnh thay ô cấp.",
         "Mỗi lượt một file prompt, gửi GPT (Codex) đường dẫn file là đủ: GPT tự mở ảnh mẫu ghi trong file và tự lưu ảnh.",
         f"Ảnh mẫu chung: `{STYLE}` (bản đồ thế giới vẽ tay 1024x1536: nét mực nâu, vân chì sáp). Banner hệ thêm ảnh đảo của hệ đó "
         f"(`{ISLE}\\sanh_dao_<hệ>.png`, ảnh đảo nhìn từ trên, nền trong).", "",
         "## Tờ icon (ngang 1536x1024, lưới 3 x 2 ô 512, nền hồng sen phẳng #FF00FF)", ""]
    for code, items in SHEETS.items():
        L.append(f"- `gui_gpt\\to_icon_{code}.txt` -> `tai_ve\\to_icon_{code}.png`: " + ", ".join(n for n, _ in items))
    L += ["", "## Banner (ngang 1536x1024, game lấy cửa sổ y 272..752)", ""]
    for code, (name, isle, _) in BANNERS.items():
        L.append(f"- `gui_gpt\\banner_{code}.txt` -> `tai_ve\\banner_{code}.png`: {name}" + (f" (ảnh đảo {isle})" if isle else ""))
    L += ["", "## Cách kiểm", "",
          "- Icon: một vật to, hình bóng rõ, tối đa 3 màu tươi + nét mực nâu; không lấp lánh, không chữ, không bóng; nền hồng sen phẳng không vân.",
          "- Sáu icon một tờ cùng nét, cùng độ dày viền; mỗi icon nằm gọn trong ô, cách mép ô ≥ 40 px.",
          "- Banner: cảnh to, ít chi tiết, đọc được khi nhỏ; 1/4 dưới cửa sổ đơn giản (game in tên đè); không chữ, không nhân vật.", "",
          "## Câu sửa nhanh (gen.py --note \"...\")", "",
          "- \"Simpler: fewer inner lines, no small details, one big readable shape.\"",
          "- \"The background must be perfectly flat magenta #FF00FF with no texture.\"",
          "- \"Keep every icon inside its own 512 cell with at least 40 px of margin.\"",
          "- \"Remove all text and letters.\""]
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    main()

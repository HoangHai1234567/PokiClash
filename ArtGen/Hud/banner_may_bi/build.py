# -*- coding: utf-8 -*-
"""Gói gửi GPT (Codex) cho 3 banner TĨNH thưởng ở mốc quà Máy Bi (người dùng 2026-12-02: "thêm các mốc trong máy pachinko cho người chơi
thu thập 1 vài banner tĩnh"). Cùng khổ, cùng luật vẽ với banner tĩnh sảnh bản 4 (ArtGen/Hud/sanh_v4/build_v4.py): ảnh 1536x1024, game lấy
cửa sổ y 272..752 (3,2:1) rồi thu về 960x300; dải tối dưới cùng do game vẽ để in tên người chơi.

    py -3 -I ArtGen/Hud/banner_may_bi/build.py        -> gui_gpt/banner_<mã>.txt, gui_gpt/HUONG_DAN.md
    py -3 -I ArtGen/Heroes/tools/gen_codex.py ArtGen/Hud/banner_may_bi/gui_gpt/banner_<mã>.txt   (Codex vẽ, lưu vào tai_ve/)
    py -3 -I ArtGen/Hud/banner_may_bi/cat.py          -> Assets/03 Art/PlayerBanners/Resources/PlayerBanners/<mã>.png (960x300)

Đường dẫn tính từ chỗ đặt script (hai máy khác ổ).
"""
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
GUI = os.path.join(HERE, "gui_gpt")
TAI = os.path.join(HERE, "tai_ve")
STYLE = os.path.join(PROJ, "ArtGen", "Islands", "refs", "world_style.png")
MAY = os.path.join(PROJ, "ArtGen", "Pachinko", "v4", "concept_C.png")
DAO = os.path.join(PROJ, "Assets", "03 Art", "Islands", "sanh_dao_casino.png")
WIN = (272, 752)

# mã -> (tên Việt, ảnh mẫu chủ đề [(đường dẫn, mô tả)], cảnh tiếng Anh)
BANNERS = {
    "may_bi": ("Tháp Máy Bi", [
        (MAY, "the game's pachinko machine screen (portrait 752x1344). Use it for the look of the machine cabinet: red, teal and gold body, rope trim, brass pipes, golden pins on a dark blue board, round life-buoy bumpers, sea and pier around it. Do not copy the screen layout, the buttons, the numbers or any text"),
        (DAO, "the casino island of the game's world map (760x459). Use it only for the tall pachinko TOWER in its centre: red and gold dome roof with a little red flag, glass front with coloured balls"),
    ], "a big PACHINKO MACHINE TOWER standing on a wooden pier by the sea, a little left of the centre and taller than the window: a tall cabinet with a red and gold dome roof and a small red flag on top, a glass front full of golden pins with big bright balls (red, blue, yellow, green) bouncing between them, rope trim and brass pipes on its sides; a few big coloured balls rolling on the pier planks in front; on the right a turquoise sea, a small striped lighthouse on a rock, two seagulls; a light blue sky with two round clouds"),
    "mua_bi": ("Mưa Bi Vàng", [
        (DAO, "the casino island of the game's world map (760x459). Use it for the theme and colours: sandy paths, palm trees, colourful bunting, wooden crates, coloured balls"),
    ], "a SHOWER OF GOLDEN BALLS raining down from the sky onto a sandy beach of a casino island: big round flat-yellow balls falling everywhere (all the same simple size, some still in the air, some bouncing on the sand), an open wooden treasure chest on the left overflowing with golden and coloured balls, a few piles of balls on the sand, two palm trees on the right, a string of colourful triangle bunting flags across the top, a warm yellow-orange sky"),
    "dem_casino": ("Đêm Casino", [
        (DAO, "the casino island of the game's world map (760x459). Use it for the buildings of this theme: the pachinko tower with a red and gold dome in the middle, purple market tents, the racing track stand, palm trees; do not copy the top-down camera (the banner is a side view panorama)"),
    ], "the casino island at NIGHT seen from the sea: the tall pachinko tower with its red and gold dome in the middle, purple market tents on the left, a striped racing stand and palm trees on the right, strings of round paper lanterns hung between them (each lantern one flat warm yellow or red shape, no glow), three big firework bursts drawn as flat star-shaped flowers (pink, yellow, teal) in a deep blue night sky with small star dots, a big round pale-yellow moon top left, a calm dark blue sea along the bottom with a few wave marks"),
}


def banner_prompt(code, name, refs, scene):
    save = os.path.join(TAI, f"banner_{code}.png")
    y0, y1 = WIN
    lines = [f"image 1 = {STYLE}: the game's drawing style (a hand-drawn world map, 1024x1536). Use it for the line and colouring style (ink outline, coloured-pencil and crayon hatching) and its cheerful colours; do not copy its layout."]
    for k, (path, desc) in enumerate(refs):
        lines.append(f"image {k + 2} = {path}: {desc}.")
    return f"""IMAGES (attached in this order; open each from its path):
{chr(10).join(lines)}

SAVE: save it as a PNG to {save}
If a file with that name already exists, save as banner_{code}_2.png, banner_{code}_3.png ... in the same folder. Do not edit, move or delete any other file.

TASK: draw a decorative PLAYER BANNER for the profile of a mobile monster-battler game: a wide panoramic strip the player shows off next to their name in the lobby and on their profile page. It is a collectible reward from the game's pachinko (ball machine) milestones. Theme "{name}": {scene}.

LAYOUT: landscape 1536x1024, but the game shows only the wide window from y={y0} to y={y1} (the full width, 1536x{y1 - y0}, 3.2:1). Compose the whole scene for that window: the main shapes big and readable even when the banner is shown small (about 560x175 on a phone), only a few large elements, no small busy details. The bottom quarter of the window (y {y1 - 120}..{y1}) stays simple (plain planks, sand, sea or ground) because the game lays a dark strip with the player's name over it. Above y={y0} and below y={y1} just continue the scene (it gets cut off).

STYLE: hand-drawn on paper with an ink pen: a wobbly DARK-BROWN outline (about #3A2A1E, not pure black), bold on big shapes, thin inside lines; every area coloured with coloured pencil and wax crayon so the crayon grain is clearly visible (like image 1), bright cheerful colours. Flat colouring: every area ONE even colour, the strokes are only grain. No shading, no shadows (no drop shadow, no cast shadow on the ground), no light rays, no highlights, no gloss, no glow, no gradients, no vignette.

NO TEXT AT ALL: no words, letters, numbers, logos or signs anywhere (no numbers on the machine either). No characters, no people, no monsters: only the scene.

CANVAS: landscape 1536x1024. No frame, no border, no ribbon, no UI.
"""


def guide():
    y0, y1 = WIN
    L = ["# Banner tĩnh mốc Máy Bi", "",
         "Người dùng 2026-12-02: mốc quà máy bi tặng vài banner tĩnh. Ba banner, Codex vẽ, cắt cửa sổ "
         f"y {y0}..{y1} của ảnh 1536x1024 rồi thu về 960x300 (`cat.py`).", "",
         "| File prompt | Lưu vào | Banner |", "|---|---|---|"]
    for code, (name, refs, _) in BANNERS.items():
        L.append(f"| `{os.path.join(GUI, 'banner_' + code + '.txt')}` | `{os.path.join(TAI, 'banner_' + code + '.png')}` | {name} |")
    L += ["", "## Ảnh mẫu", "",
          f"- `{STYLE}`: bản đồ thế giới vẽ tay (dọc 1024x1536), chỉ lấy nét bút mực nâu và vân chì sáp.",
          f"- `{MAY}`: màn máy bi bản C (dọc 752x1344): tủ đỏ, xanh ngọc, vàng đồng, viền thừng, đinh vàng trên nền xanh sẫm.",
          f"- `{DAO}`: đảo Casino trên bản đồ (760x459): tháp máy bi mái vòm đỏ vàng ở giữa, lều tím, trường đua, cọ.", "",
          "## Cách kiểm", "",
          f"- Mở ảnh: nội dung chính nằm trong dải y {y0}..{y1}; một phần tư dưới của dải (y {y1 - 120}..{y1}) trơn để in tên.",
          "- Không chữ, không số, không nhân vật; tô phẳng, không bóng, không quầng sáng.", "",
          "## Câu sửa nhanh", "",
          "- \"Keep everything the same but remove all text and numbers.\"",
          f"- \"Move the main subject inside the window y {y0}..{y1}; keep the bottom 120 px of that window plain.\"",
          "- \"Remove the shadows and the glow; colour every area flat with crayon grain.\""]
    return "\n".join(L) + "\n"


def main():
    os.makedirs(GUI, exist_ok=True)
    os.makedirs(TAI, exist_ok=True)
    for code, (name, refs, scene) in BANNERS.items():
        p = os.path.join(GUI, f"banner_{code}.txt")
        open(p, "w", encoding="utf-8").write(banner_prompt(code, name, refs, scene))
        print(p)
    open(os.path.join(GUI, "HUONG_DAN.md"), "w", encoding="utf-8").write(guide())


if __name__ == "__main__":
    main()

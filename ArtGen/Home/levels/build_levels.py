# Gói gen hình công trình Nhà theo cấp (người dùng 2026-12-04: "các cấp building khác nhau cũng phải có hình ảnh khác nhau").
# Mỗi loại tối đa 4 bậc hình (HomeScene.LookTier): bậc 1 là ảnh gốc home_b_<loại>, bậc 2..4 vẽ mới trên cùng chân thoi.
# Mỗi lượt gen một tờ 1536 x 1024 có ba (hoặc ít hơn) chỗ đánh số 2, 3, 4 = các bậc nâng cấp, ảnh mẫu là hình bậc 1 đang có trong game.
# Sinh: refs/frame_tiers.png, refs/frame_tiers2.png (hai chỗ), refs/<loại>_lv1.png (ảnh gốc trên nền trắng), luot_<loại>.txt, HUONG_DAN.md.
# Chạy: py -3 -I ArtGen/Home/levels/build_levels.py [loại ...]   (không ghi loại: mọi loại có bảng mô tả)
# Gen: py -3 -I ArtGen/Spine/gen.py ArtGen/Home/levels/luot_<loại>.txt   rồi nhập: py -3 -I ArtGen/Home/levels/import_levels.py <loại>
import os
import sys

from PIL import Image, ImageDraw, ImageFont

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))  # thư mục project, tính từ chỗ đặt script (hai máy khác ổ)
ART = os.path.join(ROOT, "Assets", "03 Art", "Home")
REFS = os.path.join(HERE, "refs")
OUT = os.path.join(HERE, "tai_ve")
STYLE = os.path.join(ROOT, "ArtGen", "Islands", "refs", "world_style.png")
INK = (60, 40, 30)
GREY = (205, 205, 205)
W, H = 1536, 1024
DW, BOTTOM, TOP = 430, 995, 215  # chân thoi mỗi chỗ (px), góc dưới, mép trên khung xám

# loại → (tên tả bậc 1, số ô chân thoi, [mô tả bậc 2, 3, 4]); số mô tả = số bậc mới của loại (HomeScene.LookTier: tối đa 4 bậc)
TIERS = {
    "main": ("the main house", 6, [
        "the same cottage, upgraded: a second small wing on the right wall with its own red tiled roof, a covered wooden porch with "
        "railings over the front door on the left wall, a wider stone chimney with a little smoke curl, more flower boxes, a lantern "
        "by the door, a short white picket fence along the two front edges of the diamond",
        "grown into a big three-storey house: a round stone turret with a pointed red cone roof rising at the right corner, a wooden "
        "balcony on the upper floor, dark timber framing on cream walls, a bigger front door with stone steps on the left wall, two "
        "small flags, flower beds along the front edges",
        "a grand manor, the most impressive version: a tall stone turret with a golden weathervane and a blue-and-gold pennant, a "
        "stone ground floor with arched windows, red tiled roofs with golden ridge trims, a big arched double door with wide steps on "
        "the left wall, a large teal crystal set on top of the turret, trimmed hedges and a small garden lamp along the front edges",
    ]),
    # công trình 7 cấp: bậc 2, 3, 4 (cấp 3–4, 5–6, 7)
    "field": ("the fenced vegetable field", 4, [
        "a bigger vegetable garden: neat raised soil rows packed with more crops (pumpkins, carrots, cabbages, tomatoes on little "
        "stakes), a sturdier log fence with the same little wooden gate, a small scarecrow in the back corner",
        "a rich farm plot: tall corn stalks and tomato vines on bamboo trellises, a small wooden tool shed with a red roof in the back "
        "corner, a watering can and a wheelbarrow of vegetables, a stone path between the rows, the log fence painted cream",
        "a grand prize farm, the most impressive version: one giant prize pumpkin, golden wheat and lush colourful vegetable rows, a "
        "cute shed with a little windmill on its roof in the back corner, a white fence with flower posts, a small glass cold frame, "
        "baskets overflowing with produce",
    ]),
    "orchard": ("the fenced apple orchard", 4, [
        "more and bigger fruit trees heavy with red apples and yellow pears, the same wooden fence and gate, a ladder, full baskets "
        "and a small wooden beehive box",
        "a lush orchard: big round trees with apples, oranges and peaches, a small wooden fruit stand with a striped awning in the "
        "back corner, crates of fruit, a stone path from the gate",
        "a grand orchard, the most impressive version: one huge old fruit tree in the centre with golden apples and a tiny treehouse "
        "platform with a rope ladder, smaller trees around it with colourful fruit, a white fence with little lanterns, overflowing "
        "fruit baskets",
    ]),
    "sawmill": ("the open timber sawmill", 4, [
        "a bigger timber workshop: the blue roof extended over a second open bay, bigger stacks of logs and planks, a sawhorse, a "
        "chopping block with an axe",
        "a two-storey sawmill: plank walls on the ground floor with the big round saw seen through a wide open side, a small loft with "
        "a window under the blue roof, a wooden pulley crane lifting a log, neat lumber stacks",
        "a large lumber mill, the most impressive version: a tall blue-roofed hall with a small chimney and a timber tower with a rope "
        "hoist, a big roped log pile, a log cart on short rails, piles of planks, golden trims on the roof",
    ]),
    "pond": ("the stone-edged fish pond", 4, [
        "a bigger stone-edged fish pond with more lily pads and pink lotus flowers, a longer wooden pier with a fishing rod leaning on "
        "it, a few orange fish in the water",
        "a fish pond with a little wooden fishing hut with a red roof standing on stilts at the back corner, the wooden pier, a small "
        "rowboat, cattails and flowers along the stone edge",
        "a beautiful koi garden pond, the most impressive version: a small arched red wooden bridge over the water, a stone lantern, "
        "big lotus flowers, orange and white koi, a little pavilion with a curved roof at the back corner, mossy stone edge",
    ]),
    "mine": ("the rocky gem mine", 6, [
        "the same rocky mountain with a sturdier timber-framed tunnel entrance, a second mine cart on the rails, more and bigger "
        "pink, blue and purple gem crystals, a lantern post and a rack of pickaxes",
        "a bigger mine: a second tunnel entrance higher on the mountain with a wooden scaffold and ladder, the rails splitting to two "
        "carts full of gems, a small wooden hut with a lantern, large pink, blue and purple crystals",
        "a grand crystal mine, the most impressive version: a taller rocky mountain crowned with giant colourful crystals, a big "
        "stone-and-timber mine gate with a golden gem emblem (no letters), a wooden lift tower with a rope pulley, rails and carts "
        "overflowing with gems, lanterns",
    ]),
    "forge": ("the thatched blacksmith forge", 4, [
        "a bigger forge: a wider thatched roof, a larger stone furnace with bright orange coals, two anvils, a rack of tools, a water "
        "barrel and a leather bellows",
        "a stone-walled blacksmith workshop: a thick two-layer yellow thatched roof, a tall brick chimney with smoke, an open front with a "
        "big furnace, a rack of swords and shields, a grindstone wheel",
        "a grand smithy, the most impressive version: a sturdy stone hall with a tall chimney and an iron-banded roof, a huge furnace "
        "with a dragon-head shaped stone hood, a big golden anvil, racks of shiny weapons and armour, a large bellows",
    ]),
    "kitchen": ("the thatched cooking hut", 4, [
        "a bigger kitchen hut: the thatched roof extended over a small outdoor counter, a second cooking pot, strings of onions and "
        "red peppers hanging, more barrels and a sack of flour",
        "a cosy cookhouse: a bigger two-layer yellow thatched roof, a large stone oven with a tall chimney and smoke, an outdoor table with plates of food, "
        "hanging sausages and herbs, a striped awning",
        "a grand feast kitchen, the most impressive version: a two-storey timber cookhouse with a big stone oven chimney, a long "
        "outdoor table with pies, a roast and fruit, a string of paper lanterns, a big copper cauldron, a hanging wooden sign with a "
        "cooking pot picture (no letters)",
    ]),
    "storage": ("the red storage barn", 4, [
        "a bigger red barn: a smaller lean-to shed added on the side, more crates, sacks and barrels stacked around, a hay bale",
        "a large red barn with a hayloft door and a pulley hook at the top, a wooden loading ramp, stacks of crates, barrels and "
        "sacks, a small hand cart",
        "a grand warehouse, the most impressive version: a big red barn joined to a round stone silo with a cone roof, golden trims, "
        "a big double door, piles of crates, barrels and sacks, a weathervane on top",
    ]),
    # 3 cấp: bậc 2, 3; 2 cấp: bậc 2
    "well": ("the small stone well", 2, [
        "a sturdier well: a taller and wider round stone wall whose base fills the whole diamond exactly like image 2, a bigger "
        "yellow shingled roof on thicker wooden posts, a crank with rope and a wooden bucket hanging inside; nothing around it (no "
        "grass patch, no pots, no bucket on the ground)",
        "a grand well, the most impressive version: a carved cream stone well with decorative panels whose round base fills the "
        "whole diamond exactly like image 2, a decorative golden-yellow tiled roof with curled eaves and a golden finial, a little "
        "stone step built into the wall; nothing around it (no grass patch, no pots, no trough)",
    ]),
    "waterwheel": ("the small watermill", 4, [
        "a bigger mill house: a larger water wheel, a stone ground floor, a second window, a wider stream running under the wheel",
        "a two-storey watermill, the most impressive version: a big double water wheel, a tall red roof with a small tower, a stone "
        "base, the stream with a little wooden footbridge",
    ]),
    "hotspring": ("the bamboo-fenced hot spring", 4, [
        "a luxurious hot spring: a bigger steaming pool with smooth rocks, a small wooden pavilion with a curved roof over the back of "
        "the pool, the bamboo fence, wooden buckets and folded towels, stone lanterns, flowers",
    ]),
}

CHUNG = (
    "FRAME (most important): follow image 3 exactly. Each green diamond is the ground footprint of one building (twice as wide as tall, "
    "bottom corner pointing down). Draw each building standing on its own diamond: its base fills the diamond and follows the diamond "
    "edges exactly like the building in image 2 fills its footprint; we see its roof and its left and right walls; it may rise upward "
    "inside the grey frame. Do not draw the numbers, the grey lines or the flat green diamonds (the building's own small ground patch "
    "replaces them). Everything else pure flat white.\n"
    "STYLE: same strict isometric 2:1 angle as image 2, drawn like image 1 and like image 2: hand-drawn, wobbly dark-brown ink outlines "
    "(#2B2118), coloured pencil and wax crayon hatching, one flat colour per area, chunky cute shapes, the same low detail density as "
    "image 2 (big readable shapes, no tiny clutter). No glossy highlights, no glow, no gradients, no 3D render. No text, no numbers, "
    "no letters, no creatures, no people.\n"
    "NO SHADOWS: no drop shadow, no hard offset shadow, no cast shadow, no shadow under the building or on the ground or background. "
    "Shade only with colour-pencil hatching inside the shapes.\n"
    "Background: plain flat pure white everywhere around and between the buildings; the buildings are fully separate with white space "
    "between them and nothing crosses the grey frames."
)


def font(sz):
    for f in ["C:/Windows/Fonts/arialbd.ttf", "C:/Windows/Fonts/arial.ttf"]:
        if os.path.exists(f):
            return ImageFont.truetype(f, sz)
    return ImageFont.load_default()


def frame(name, labels):
    im = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(im)
    n = len(labels)
    for k, lab in enumerate(labels):
        cx = W * (k + 0.5) / n
        q = [(cx, BOTTOM - DW / 2), (cx + DW / 2, BOTTOM - DW / 4), (cx, BOTTOM), (cx - DW / 2, BOTTOM - DW / 4)]
        d.polygon(q, fill=(178, 214, 128), outline=INK)
        x0, x1 = cx - DW / 2, cx + DW / 2
        d.line([(x0, q[3][1]), (x0, TOP), (x1, TOP), (x1, q[1][1])], fill=GREY, width=2)
        d.text((cx, BOTTOM - DW / 4), lab, fill=INK, font=font(44), anchor="mm")
    path = os.path.join(REFS, name)
    im.save(path)
    return path


def lv1_ref(key):
    """ảnh bậc 1 đang có trong game, đặt trên nền trắng (GPT đọc rõ hơn ảnh trong suốt)"""
    src = Image.open(os.path.join(ART, f"home_b_{key}.png")).convert("RGBA")
    pad = 40
    bg = Image.new("RGBA", (src.width + 2 * pad, src.height + 2 * pad), (255, 255, 255, 255))
    bg.alpha_composite(src, (pad, pad))
    path = os.path.join(REFS, f"{key}_lv1.png")
    bg.convert("RGB").save(path)
    return path, src.size


def prompt(key, frames):
    name, cells, tiers = TIERS[key]
    n = len(tiers)
    labels = [str(k + 2) for k in range(n)]
    fr = frames[n]
    ref, size = lv1_ref(key)
    save = os.path.join(OUT, f"{key}_tiers.png")
    lines = [
        f"image 1 = {STYLE}: drawing style (hand-drawn ink + coloured pencil + wax crayon)",
        f"image 2 = {ref}: {name} exactly as it is in the game now (level 1, {size[0]} x {size[1]} px on white): keep its identity, "
        f"colours, angle and footprint",
        f"image 3 = {fr}: frame {W} x {H}: {n} green diamonds numbered {', '.join(labels)} = the ground footprint of each upgraded version",
        f"SAVE: save it as a PNG to {save} (if the name exists add _2, _3...; do not edit, move or delete any other file)",
        "",
        f"A {W} x {H} landscape sheet with {n} upgraded versions of {name} of image 2 ({cells} x {cells} cells footprint), for the "
        f"upgrade levels of a cozy island base-building mobile game, drawn left to right on the numbered diamonds of image 3.",
        "SAME BUILDING, GROWING: every version is clearly the same building as image 2 (same main colours and materials, same "
        "entrance side, same angle), and each one is visibly bigger, richer and more impressive than the one before it, with a clearly "
        "different silhouette, so players see the upgrade at a glance. The base of every version fills its diamond exactly (the same "
        "footprint as image 2); higher versions may rise taller inside the grey frame.",
        "",
    ]
    for k, t in enumerate(tiers):
        tag = " (max level)" if k == n - 1 and n == 3 else ""
        lines.append(f"{k + 2} (upgrade {k + 2}{tag}): {t}.")
    lines += ["", CHUNG, ""]
    path = os.path.join(HERE, f"luot_{key}.txt")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    return path, save, ref, size, fr


def main(keys):
    os.makedirs(REFS, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    frames = {3: frame("frame_tiers.png", ["2", "3", "4"]), 2: frame("frame_tiers2.png", ["2", "3"]), 1: frame("frame_tiers1.png", ["2"])}
    rows = []
    for key in keys or list(TIERS):
        if key not in TIERS:
            print("không có mô tả bậc cho", key)
            continue
        rows.append((key,) + prompt(key, frames))
    hd = [
        "# Hình công trình Nhà theo cấp (gói gửi GPT)",
        "",
        "Mỗi loại công trình có tối đa 4 bậc hình: bậc 1 là ảnh đang có, bậc 2–4 vẽ mới (Nhà chính 10 cấp: cấp 1–3, 4–6, 7–9, 10;",
        "công trình 7 cấp: 1–2, 3–4, 5–6, 7; 3 cấp và 2 cấp: mỗi cấp một hình). Mỗi lượt là một file prompt, GPT tự mở ảnh mẫu và tự lưu.",
        "",
    ]
    for key, path, save, ref, size, fr in rows:
        name, cells, tiers = TIERS[key]
        hd += [
            f"## {key}",
            f"- File prompt: `{path}`",
            f"- Ảnh mẫu 1: `{STYLE}`: tranh bản đồ vẽ tay (nét mực nâu rung, chì màu, sáp màu), dùng làm nét vẽ.",
            f"- Ảnh mẫu 2: `{ref}`: hình bậc 1 đang có trong game ({size[0]} x {size[1]} px, đặt trên nền trắng, lề 40 px).",
            f"- Ảnh mẫu 3: `{fr}`: khung {W} x {H} nền trắng, {len(tiers)} thoi xanh đánh số {', '.join(str(k + 2) for k in range(len(tiers)))} "
            f"(chân công trình), khung xám là chỗ được vẽ cao lên.",
            f"- Lưu: `{save}` (trùng tên thì thêm _2, _3).",
            "- Kiểm: mỗi bản đứng đúng thoi của nó, chân phủ kín thoi; nhận ra là cùng công trình với bậc 1; bậc sau to và sang hơn bậc trước,",
            "  dáng khác hẳn; nền trắng phẳng, không bóng đổ, không chữ, không số.",
            "- Câu sửa nhanh: \"keep the base exactly on its diamond\", \"make each upgrade clearly bigger and more different\",",
            "  \"no shadow on the ground\", \"same colours as image 2\".",
            "",
        ]
    with open(os.path.join(HERE, "HUONG_DAN.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(hd))
    for r in rows:
        print("prompt:", r[1])


if __name__ == "__main__":
    main(sys.argv[1:])

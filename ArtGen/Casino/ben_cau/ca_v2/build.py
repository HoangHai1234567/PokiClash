# Gói gen bộ cá bản 2 + icon thanh nút Bến câu (người dùng 2026-12-04: "mấy con cá này gen không đẹp, gen lại bộ cá mới, học hỏi clash of
# critters đi", rồi "thiết kế lại bộ UI ở dưới nữa, xấu quá").
# Học ở Critters (refs/critters_ca.png, cá mái chèo của họ): hình khối chắc, dáng uốn S / C nhìn 3/4, viền đậm, màu tươi, vân to ít chi tiết,
# mắt to có tròng màu. Giữ nét vẽ tay của game (viền mực nâu, chì màu + sáp) như bộ icon v4 (refs/icon_style.png). Giữ 35 loài trong
# balance.json (tên, hệ, độ hiếm), chỉ vẽ lại hình.
# Dựng ảnh mẫu vào refs/ và file prompt vào gui_gpt/; ảnh gen lưu vào tai_ve/. Đường dẫn tính từ chỗ đặt script (hai máy khác ổ).
# Lượt 1: to_thuy.txt (tờ mẫu) + icon_ben_cau.txt. Lượt 2 (khi đã có tai_ve/to_thuy.png): to_kim/moc/hoa/tho.txt lấy tờ Thủy làm ảnh mẫu.
# Chạy: py -3 -I ArtGen/Casino/ben_cau/ca_v2/build.py   rồi   py -3 -I ArtGen/Spine/gen.py ArtGen/Casino/ben_cau/ca_v2/gui_gpt/<tệp>.txt
# Cắt: py -3 -I ArtGen/Casino/ben_cau/ca/cat_ca.py --src ArtGen/Casino/ben_cau/ca_v2/tai_ve
import os
import sys

from PIL import Image, ImageDraw, ImageFont

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
ART = os.path.join(ROOT, "Assets", "03 Art")
REFS = os.path.join(HERE, "refs")
GUI = os.path.join(HERE, "gui_gpt")
OUT = os.path.join(HERE, "tai_ve")
W, H = 1536, 1024
MAG = (255, 0, 255)

# ô của 7 con trên tờ (x0, y0, x1, y1): hàng trên 4 con thường → hiếm, hàng dưới sử thi, huyền thoại, Cá Vua (ô to nhất)
FISH_BOX = [(0, 24, 384, 492), (384, 24, 768, 492), (768, 24, 1152, 492), (1152, 24, 1536, 492),
            (0, 516, 470, 1000), (470, 516, 960, 1000), (960, 516, 1536, 1000)]
ICON_BOX = [(0, 0, 768, 512), (768, 0, 1536, 512), (0, 512, 768, 1024), (768, 512, 1536, 1024)]


def font(n):
    for f in ("arialbd.ttf", "arial.ttf", "DejaVuSans-Bold.ttf"):
        try:
            return ImageFont.truetype(f, n)
        except OSError:
            pass
    return ImageFont.load_default()


def p(*a):
    return os.path.join(*a)


def icon_style():
    """tờ 8 icon v4 của game trên nền trắng: mẫu nét mực + chì sáp + màu tươi"""
    names = ["v4_crown", "v4_hot", "v4_khoi_hanh", "v4_so_phep", "v4_lo_bi", "v4_relief", "icon_dock_shop", "icon_dock_team"]
    im = Image.new("RGB", (1536, 768), (255, 255, 255))
    for k, n in enumerate(names):
        src = Image.open(p(ART, "Icons", n + ".png")).convert("RGBA")
        src.thumbnail((330, 330), Image.LANCZOS)
        x = (k % 4) * 384 + (384 - src.width) // 2
        y = (k // 4) * 384 + (384 - src.height) // 2
        im.paste(src, (x, y), src)
    im.save(p(REFS, "icon_style.png"))


def critters_icons():
    """hai icon đồ câu của Critters trên nền trắng (chỉ học độ chắc, dễ đọc của hình)"""
    im = Image.new("RGB", (1024, 512), (255, 255, 255))
    for k, n in enumerate(["critters_moi.png", "critters_can.png"]):
        src = Image.open(p(REFS, n)).convert("RGBA")
        src.thumbnail((440, 440), Image.LANCZOS)
        im.paste(src, (k * 512 + (512 - src.width) // 2, (512 - src.height) // 2), src)
    im.save(p(REFS, "critters_icon.png"))


def layout(boxes, name):
    """khung bố cục: ô viền lam mảnh + số to trên nền hồng tím (chỉ là ghi chú)"""
    im = Image.new("RGB", (W, H), MAG)
    d = ImageDraw.Draw(im)
    f = font(60)
    for k, (x0, y0, x1, y1) in enumerate(boxes):
        d.rectangle((x0 + 6, y0 + 6, x1 - 6, y1 - 6), outline=(40, 90, 255), width=4)
        d.text((x0 + 22, y0 + 14), str(k + 1), fill=(40, 90, 255), font=f)
    im.save(p(REFS, name))


STYLE = """STYLE (very important):
- Our game's hand-drawn sticker look, exactly like image 2: a dark-brown ink outline about 7 px thick at this canvas size, slightly wobbly but confident and clean; inside every area coloured-pencil hatching and wax-crayon grain clearly visible; one flat even colour per area; saturated, bright, juicy colours (not pastel, not muddy, not washed out).
- Design quality like image 1 (a fish icon from a mobile game we admire; do NOT copy that fish): a chunky readable silhouette; a dynamic pose (body bent in an S or C curve, twisting, leaping or diving, seen in 3/4 view so we see a bit of the back or the belly); strong contrast between body colour and fin colour; a few big simple patterns (bold stripes, spots, scale rows) instead of many tiny details; a large clear eye with a coloured iris, a dark pupil and one small white dot.
- Allowed: one slightly darker tone of the same colour as a narrow band along the underside of the body (simple two-tone, like image 1), made of crayon hatching. Not allowed: gradients, airbrush, glossy shine streaks, glow, halos, sparkles, drop shadows, cast shadows, a shadow under the fish, a white border around the fish (the game adds its own sticker edge).
- Personality: game creatures with a spirited, confident look: determined eyes, a slight frown, or a mouth snapping open showing a few small teeth. Cute, not scary. NOT a smiling mascot: no happy open-mouth grin, no blush cheeks, no sparkly kawaii eyes.
- Variety: no two fish in the same pose; mix left-facing, right-facing, arching up, diving down, curled. Never a plain flat side profile.
- Rarity ladder (1 to 7): 1-2 Common: a real kind of fish, simple but chunky and colourful; 3 Uncommon: one bold element feature; 4 Rare: a clearly unusual body; 5 Epic: dramatic and striking; 6 Legendary: majestic, exotic, ornate flowing fins, the most beautiful one; 7 King: a boss, the biggest and most impressive, crown-like features, a bit intimidating.
- NO TEXT: no letters, no numbers, no labels anywhere."""

LAYOUT = """LAYOUT: follow image 3 exactly: seven fish, one in each numbered box (boxes 1-4 on the top row, 5-7 on the bottom row; box 7, the King, is the biggest). Each fish fills about 80-90% of its box and stays fully inside it, with at least 30 px of empty background between the fish and the box edge, so neighbours never touch. Every fin, whisker, petal and flame connects to its own fish (nothing floating loose). The blue boxes and numbers of image 3 are notes only: never draw them.
BACKGROUND: perfectly flat solid MAGENTA #FF00FF everywhere outside the fish: no texture, no paper grain, no water, no bubbles, no splashes, no ground. Never use magenta or hot pink inside a fish.
CANVAS: landscape 1536x1024."""

ELEMS = {
    "thuy": ("WATER", "blues, aqua, navy, white foam, a touch of jade and gold", [
        "Silver Sardine (Common): a slim sardine leaping in an arc, steel-blue back with one row of round dark spots, bright silver-white belly, deeply forked tail, yellow-rimmed eye.",
        "River Goby (Common): a chubby goby with an oversized head and thick lips, sandy tan with big chocolate blotches, wide fan-like pectoral fins planted like hands, perched and looking up to the side.",
        "Azure Carp (Uncommon): a koi-style carp curving upward in a C, azure blue with big white wave-shaped patches, long flowing veil fins tipped white, two short whiskers.",
        "Bubble Puffer (Rare): a round puffed-up pufferfish whose skin is pale aqua and see-through like a soap bubble with a few small bubbles inside, short blue spikes, tiny fins, cheeks puffed, grumpy face, seen 3/4 from the front.",
        "Wave Ray (Epic): a manta ray banking in a turn, deep navy back with white swirl markings, its wing tips curling into crashing wave crests with white foam curls, long whip tail; we see part of the pale underside.",
        "Jade Whale (Legendary): a small chubby whale made of carved jade (fresh jade green with lighter jade swirl inlays and thin gold cloud ornaments), flowing jade-leaf fins and tail, a small curled water spout on its head, tilted diving pose.",
        "KING - Longwhisker Leviathan: a sea-dragon fish coiled in an S, deep cobalt-blue scales, very long golden whiskers curling around it, a tall spiny crest fin like a crown of coral, pale aqua belly, white foam fin edges, a fierce eye.",
    ]),
    "kim": ("METAL", "tin, iron, steel grey, copper orange, brass and gold, rivets, plates, gears, a touch of teal patina", [
        "Tin Fish (Common): a small fish of dull silver tin plates with a few rivets and a small dent, bent as if wriggling, a tiny wind-up key on its side.",
        "Iron Flounder (Common): a flat oval flounder of dark iron plate seen from above at an angle, both eyes on the top side, a frilly fin border made of small riveted plates, rusty orange freckles.",
        "Copper Boxfish (Uncommon): a cube-shaped boxfish built from bright copper hexagon panels with green patina spots, tiny fins, puckered mouth.",
        "Gear Seahorse (Rare): a brass seahorse standing proud, its tail curled into a gear spiral, a small gear on its chest, ridged snout, teal patina accents.",
        "Steel Shark (Epic): a chunky steel-plated shark diving toward the viewer in 3/4, jaws snapping open with a row of triangular teeth, bolts along its gills, blade-like fins with blue-steel edges.",
        "Golden Dragonfish (Legendary): a golden arowana-style dragonfish with big round gold scales outlined in amber, long barbels, sweeping flame-like golden fins with cream tips, a small red jewel on its forehead.",
        "KING - Iron-Scale Fish King: an armoured knight-fish with silver-steel scale armour trimmed in gold, a golden crown with a ruby, a spiked horn helm, cape-like flowing fins in royal blue.",
    ]),
    "moc": ("WOOD", "fresh greens, bark browns, a little soft peach-pink and red-orange", [
        "Bamboo Leaf Fish (Common): a slim fish shaped like a bamboo leaf with a centre vein and side veins, fresh lime green with a darker green back, leaf-shaped tail, swimming in an S.",
        "Moss Fish (Common): a round chubby fish covered in soft moss tufts in several greens, a little two-leaf sprout on its head, peeking face.",
        "Rootwhisker Catfish (Uncommon): a long catfish with bark-brown skin texture, whiskers that are thin roots with tiny root hairs, twig-like fins with small leaves, crawling pose.",
        "Lotus Fish (Rare): a fish whose fins and tail are big soft peach-pink lotus petals, cream body with pink scale rows, a lotus bud on its head, rising upward.",
        "Elder Oak Sturgeon (Epic): a big sturgeon with a row of bark scutes along its back, small oak branches with leaves and an acorn growing from the scutes, mossy patches, long pointed snout.",
        "Lingzhi Fish (Legendary): a majestic fish whose fins are layered lingzhi mushroom caps (deep red-orange with cream growth rings), cloud-swirl body pattern in amber and violet, flowing tail.",
        "KING - Ancient Wood Fish: a huge ancient fish carrying a tiny island with a bonsai pine tree on its back, a beard of hanging roots, a bark-plated face, leafy fins, a wise but stern eye.",
    ]),
    "hoa": ("FIRE", "reds, oranges, yellows, charcoal black, lava orange", [
        "Fire Perch (Common): a perch with bold orange and red stripes, a flame-shaped dorsal fin with yellow tips, mouth open snapping.",
        "Charcoal Halfbeak (Common): a slim halfbeak of charcoal black with thin orange ember cracks (flat orange lines, no glow), a long needle lower jaw, darting forward.",
        "Lava Grouper (Uncommon): a chunky grouper of black basalt with thick orange-yellow lava crack lines, thick lips, small rocky fins, heavy and grumpy.",
        "Fire-Breathing Fish (Rare): a round red-orange puffer-like fish breathing a short jet of flame from its mouth (the flame touches the mouth), cheeks puffed.",
        "Blaze Swordfish (Epic): a swordfish lunging forward in 3/4, scarlet body, fins and tail made of flames, a long sharp sword bill.",
        "Phoenix Fish (Legendary): a phoenix-like fish with flame feathers for fins, long trailing flame plumes for a tail, a golden crest, rising in a graceful curve.",
        "KING - Flame Fish King: a big armoured fish king with a small smoking volcano rising from its back like a crown, black lava-rock armour with orange cracks, huge fiery fins, fierce eyes.",
    ]),
    "tho": ("EARTH", "stone greys, mud browns, sand ochre, cream, a little moss green and amber crystal", [
        "Pebble Fish (Common): a round fish like a smooth river pebble, warm grey with large pale pebble spots, small stubby fins.",
        "Mud Snakehead (Common): a long snakehead fish in a wavy S, muddy brown with dark chocolate blotches, a toothy snapping mouth.",
        "Granite Fish (Uncommon): a blocky fish made of speckled pink-grey granite with flat facets, chunky square fins.",
        "Fossil Fish (Rare): a fish of sandstone whose side shows a fossil skeleton print, an ammonite spiral shell on its head, ochre and cream.",
        "Mountain Barbel (Epic): a barbel with a range of snow-capped mountain peaks along its back as the dorsal fin, rocky grey-blue body, long barbels.",
        "Earth Unicorn Fish (Legendary): a majestic unicorn fish with a tall amber crystal horn, an olive-and-gold body, ornate swirl fins and flowing mane-like fins.",
        "KING - Stone Fish King: a massive stone fish with a crown of amber crystals, rock armour plates with moss and tiny ruins on its back, amber crystal eyes.",
    ]),
}


def fish_prompt(elem):
    word, colours, fish = ELEMS[elem]
    save = p(OUT, f"to_{elem}.png")
    refs = [
        (p(REFS, "critters_ca.png"), "a fish icon from a mobile game we admire (600x600, transparent background shown as white or checker): learn its design quality only (chunky silhouette, dynamic coiled pose, bold outline, juicy colours, clear big eye). Do not copy it."),
        (p(REFS, "icon_style.png"), "eight icons from OUR game (1536x768, on white): this is the drawing style to use (dark-brown wobbly ink outline, coloured pencil + wax crayon, flat saturated colours, no shadows)."),
        (p(REFS, "khung_ca.png"), "the LAYOUT (1536x1024 on magenta): seven numbered boxes, one fish per box. Notes only, never draw the boxes or numbers."),
    ]
    if elem != "thuy":
        refs.append((p(OUT, "to_thuy.png"), "the WATER fish sheet of this same set, already approved (1536x1024 on magenta): match its outline thickness, crayon texture, colour strength, level of detail and the size of the fish in their boxes. Use completely different fish."))
    lines = ["IMAGES (attached in this order; open each from its path):"]
    for k, (path, what) in enumerate(refs):
        lines.append(f"image {k + 1} = {path}: {what}")
    lines += ["",
              f"SAVE: save it as a PNG to {save}",
              f"If a file with that name already exists, save as to_{elem}_2.png, to_{elem}_3.png ... in the same folder. Do not edit, move or delete any other file.",
              "",
              f"TASK: one sheet of seven {word}-element fish for a fishing mini-game collection book, each a separate sticker icon. Element palette: {colours}.",
              "The fish, in box order:"]
    for k, f in enumerate(fish):
        lines.append(f"{k + 1}. {f}")
    lines += ["", STYLE, "", LAYOUT, ""]
    return "\n".join(lines)


ICONS = [
    "FISH BOOK (collection book): a chunky closed book standing slightly turned, teal-blue cover with a golden fish emblem inside a round golden frame, a red ribbon bookmark sticking out at the bottom, cream page edges.",
    "FISH BASKET: a woven wicker fishing basket (creel) with a leather strap, packed with fish: three colourful fish (an orange one, a blue one, a green one) poking out of the top, heads and tails visible.",
    "BAIT CAN: a small round tin can of fishing bait with its lid peeled back, two plump pink worms peeking out (simple dot eyes), a round fish emblem on the side of the can (a picture, no text).",
    "FISHING BOBBER: a classic round fishing float, top half red, bottom half white, a short stem on top with a tiny loop of line, slightly tilted.",
]


def icon_prompt():
    save = p(OUT, "icon_ben_cau.png")
    refs = [
        (p(REFS, "icon_style.png"), "eight icons from OUR game (1536x768, on white): copy this exact drawing style (dark-brown wobbly ink outline about 10 px thick, coloured pencil + wax crayon, flat saturated colours, chunky shapes, no shadows)."),
        (p(REFS, "critters_icon.png"), "two fishing icons from a mobile game we admire (a bait bag and a fishing rod, on white): learn only how chunky, bold and readable they are at small size. Do not copy them."),
        (p(REFS, "khung_icon.png"), "the LAYOUT (1536x1024 on magenta): four numbered boxes, one icon per box. Notes only, never draw the boxes or numbers."),
    ]
    lines = ["IMAGES (attached in this order; open each from its path):"]
    for k, (path, what) in enumerate(refs):
        lines.append(f"image {k + 1} = {path}: {what}")
    lines += ["",
              f"SAVE: save it as a PNG to {save}",
              "If a file with that name already exists, save as icon_ben_cau_2.png, icon_ben_cau_3.png ... in the same folder. Do not edit, move or delete any other file.",
              "",
              "TASK: four game UI icons for the buttons of a fishing pier screen, one per box of image 3, each centred in its box and about 400 px tall/wide (fully inside the box with at least 50 px of empty background around it). They are shown small (about 110 px) on round buttons, so make them bold and simple: big shapes, few details, strong colours.",
              ]
    for k, t in enumerate(ICONS):
        lines.append(f"{k + 1}. {t}")
    lines += ["",
              "STYLE (very important): exactly the hand-drawn sticker style of image 1: a dark-brown ink outline about 10 px thick, slightly wobbly; coloured-pencil hatching and wax-crayon grain clearly visible inside every area; one flat even colour per area; saturated bright colours. No gradients, no glossy shine, no glow, no sparkles, no drop shadow, no cast shadow, no shadow under the icon, no white border around it (the game adds its own). NO TEXT: no letters or numbers anywhere.",
              "BACKGROUND: perfectly flat solid MAGENTA #FF00FF outside the icons, no texture. Never use magenta inside an icon.",
              "CANVAS: landscape 1536x1024.", ""]
    return "\n".join(lines)


GUIDE = """# Bộ cá bản 2 + icon thanh nút Bến câu (gói gửi GPT)

Người dùng 2026-12-04: "mấy con cá này gen không đẹp, gen lại bộ cá mới, học hỏi clash of critters đi" và "thiết kế lại bộ UI ở dưới nữa".
Dựng lại gói: `py -3 -I {build}`.

## Lượt 1
- `{gui}\\to_thuy.txt`: tờ 7 cá hệ Thủy (tờ mẫu cho cả bộ). Lưu `{out}\\to_thuy.png`.
- `{gui}\\icon_ben_cau.txt`: 4 icon nút (Sổ Cá, giỏ cá, hộp mồi, phao câu). Lưu `{out}\\icon_ben_cau.png`.

## Lượt 2 (dựng khi đã duyệt tờ Thủy)
- `to_kim.txt`, `to_moc.txt`, `to_hoa.txt`, `to_tho.txt`: lấy tờ Thủy làm ảnh mẫu thứ 4 cho cùng nét. Lưu `to_<hệ>.png` cùng chỗ.

## Ảnh mẫu
- `refs\\critters_ca.png`: cá mái chèo đỏ trắng của Clash of Critters, 600 × 600 nền trong suốt: dáng cuộn chữ S, viền đậm, màu tươi. Chỉ học cách
  thiết kế, không chép.
- `refs\\icon_style.png`: 8 icon v4 của game trên nền trắng, 1536 × 768 (vương miện, lửa, ba lô, sách tím, lọ bi, phao cứu sinh, quầy, mặt sói):
  nét mực nâu + chì sáp, màu tươi. Đây là nét phải theo.
- `refs\\khung_ca.png`: bố cục 7 ô số trên nền hồng tím 1536 × 1024 (4 trên, 3 dưới; ô 7 Cá Vua to nhất).
- `refs\\critters_icon.png`: túi mồi đỏ + cần câu xanh của Critters trên nền trắng, 1024 × 512 (chỉ học độ chắc).
- `refs\\khung_icon.png`: bố cục 4 ô 2 × 2 trên nền hồng tím.

## Kiểm
- Nền hồng tím phẳng, cá không chạm nhau, không mảnh rời; đúng thứ tự độ hiếm (ô 1–4 trên, 5–7 dưới).
- Viền mực dày (~7 px), vân chì sáp thấy rõ, màu tươi; không bóng đổ, không bóng loáng, không quầng sáng, không chữ.
- Mỗi con một dáng (uốn S / C, nhìn 3/4), mắt quả quyết, không miệng cười toe kiểu linh vật.

## Câu sửa nhanh
- Cá chạm nhau: "Make every fish smaller so there are at least 40 px of magenta between any two fish."
- Dáng nghiêng phẳng: "Redraw fish N in a dynamic 3/4 pose, body bent in an S curve."
- Màu nhạt: "Make all colours more saturated and juicy, like image 1."
- Có bóng: "Remove every shadow and shine; flat colours with crayon grain only."

Cắt vào game: `py -3 -I ArtGen/Casino/ben_cau/ca/cat_ca.py --src ArtGen/Casino/ben_cau/ca_v2/tai_ve`
(ra `Assets/03 Art/Casino/BenCau/Ca/<id>.png`), icon: `py -3 -I ArtGen/Casino/ben_cau/ca_v2/cat_icon.py`.
"""


def main():
    os.makedirs(REFS, exist_ok=True)
    os.makedirs(GUI, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    icon_style()
    critters_icons()
    layout(FISH_BOX, "khung_ca.png")
    layout(ICON_BOX, "khung_icon.png")
    todo = ["thuy"]
    if os.path.exists(p(OUT, "to_thuy.png")):
        todo += ["kim", "moc", "hoa", "tho"]
    for e in todo:
        open(p(GUI, f"to_{e}.txt"), "w", encoding="utf-8").write(fish_prompt(e))
    open(p(GUI, "icon_ben_cau.txt"), "w", encoding="utf-8").write(icon_prompt())
    open(p(GUI, "HUONG_DAN.md"), "w", encoding="utf-8").write(
        GUIDE.format(build=p(HERE, "build.py"), gui=GUI, out=OUT))
    print("Đã dựng:", ", ".join(f"to_{e}.txt" for e in todo), "+ icon_ben_cau.txt ở", GUI)


if __name__ == "__main__":
    main()

# Gói gen máy bi bản 5 (người dùng 2026-12-04, gửi 4 ảnh màn máy bi):
#  1. ô thưởng: "gen lại hết tất cả những icon này, ảnh xấu, số lượng không rõ và không cần chữ common/rare ... gen lại cả khung viền"
#  2. phần dưới máy: "bỏ cuộn dây và la bàn đi, đẩy phần x1 lên trên nhưng làm cảm giác 3D nằm trên mặt phẳng. Phần ô quà cũng vậy,
#     đẩy lên trên mặt phẳng cùng mặt với nút bấm. Khi nhận quà thì rương lơ lửng ở trên kiểu 3D"
#  3. hai nấm thưởng: "gen lại cho đẹp hơn và có 1 thanh progress tròn bọc quanh giống clash of critters"
#  4. bảng số: "nhìn chưa liên quan lắm với máy mới, gen lại đẹp hơn nữa và căn chỉnh không che mất máy"
#  5. lượt sau cùng ngày: "nối bản thông báo điểm với máy pachinko đi nhìn tách rời không hợp lý" -> cột đỡ bảng (cot_bang_v5.txt):
#     hai cột gỗ xanh ngọc đai đồng nối từ hai trụ đầu bảng xuống, chân khuất sau vành vòm
# Dựng ảnh mẫu (khung bố cục vẽ bằng PIL, bản sao ảnh cũ trên nền trắng) vào v5/refs và 5 file prompt vào v5/gui_gpt; ảnh gen lưu vào
# tai_ve/hai_trinh/v5. Đường dẫn tính từ chỗ đặt script (hai máy khác ổ).
# Chạy: py -3 -I ArtGen/Pachinko/v5/build_v5.py   rồi   py -3 -I ArtGen/Spine/gen.py ArtGen/Pachinko/v5/gui_gpt/<tệp>.txt
import os
import shutil
import sys

from PIL import Image, ImageDraw, ImageFont

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
PK = os.path.abspath(os.path.join(HERE, ".."))
ROOT = os.path.abspath(os.path.join(PK, "..", ".."))
ART = os.path.join(ROOT, "Assets", "03 Art")
REFS = os.path.join(HERE, "refs")
GUI = os.path.join(HERE, "gui_gpt")
OUT = os.path.join(PK, "tai_ve", "hai_trinh", "v5")
SHOTS = os.path.join(HERE, "anh_nguoi_dung")  # 4 ảnh người dùng gửi 2026-12-04 (chép vào đây một lần)
MAG = (255, 0, 255)

# bàn điều khiển: ảnh cũ 1720 x 600 ghép vào thân máy; trên khung gen 1536 x 1024 bàn nằm trong dải cao 536 giữa ảnh
BW, BH = 1536, 1024
S = 1536 / 1720
OY = (1024 - 600 * S) / 2  # 244


def P(x, y):
    """toạ độ ảnh bàn cũ 1720 x 600 -> khung gen 1536 x 1024"""
    return x * S, OY + y * S


def font(n):
    for f in ("arialbd.ttf", "arial.ttf", "DejaVuSans-Bold.ttf"):
        try:
            return ImageFont.truetype(f, n)
        except OSError:
            pass
    return ImageFont.load_default()


def on_white(src, dst, bg=(255, 255, 255)):
    im = Image.open(src).convert("RGBA")
    out = Image.new("RGBA", im.size, bg + (255,))
    out.alpha_composite(im)
    out.convert("RGB").save(dst)
    return out.size


def label(d, xy, text, n=34, fill=(20, 40, 160)):
    d.text(xy, text, font=font(n), fill=fill, anchor="mm")


def ref_console():
    im = Image.new("RGB", (BW, BH), MAG)
    d = ImageDraw.Draw(im)
    blue = (30, 60, 200)

    def box(x0, y0, x1, y1, fill, num=None, w=4):
        a, b = P(x0, y0)
        c, e = P(x1, y1)
        d.rectangle([a, b, c, e], fill=fill, outline=blue, width=w)
        if num:
            label(d, ((a + c) / 2, (b + e) / 2), num)

    # 1 dải đỏ trên, trụ góc, 2 mặt bàn, mép bàn, 4 mặt trước, đế đỏ, chân
    box(0, 0, 1720, 60, (235, 120, 120), "1")
    box(95, 60, 1625, 238, (250, 222, 160), None)
    a, b = P(110, 70)
    label(d, (a + 40, b + 25), "2")
    box(95, 238, 1625, 268, (240, 200, 110), None)
    box(95, 268, 1625, 505, (150, 215, 200), None)
    a, b = P(800, 470)
    label(d, (a, b), "4")
    box(0, 505, 1720, 560, (235, 120, 120), None)
    box(0, 40, 95, 505, (120, 190, 180), None)
    box(1625, 40, 1720, 505, (120, 190, 180), None)
    box(40, 560, 200, 600, (235, 120, 120), None)
    box(1520, 560, 1680, 600, (235, 120, 120), None)
    # 3 ổ đồng giữa (giữ đúng chỗ ổ cũ: vành x 655–1065 y 108–215, lòng x 708–1012 y 128–188)
    a, b = P(655, 108)
    c, e = P(1065, 215)
    d.ellipse([a, b, c, e], fill=(225, 175, 60), outline=blue, width=4)
    a, b = P(708, 128)
    c, e = P(1012, 188)
    d.ellipse([a, b, c, e], fill=(90, 50, 30), outline=blue, width=3)
    label(d, ((a + c) / 2, (b + e) / 2), "3", fill=(255, 255, 255))
    # 5 tấm đồng dưới ổ
    pts = [P(720, 250), P(1000, 250), P(960, 365), P(760, 365)]
    d.polygon(pts, fill=(225, 175, 60), outline=blue)
    label(d, P(860, 315), "5")
    # 6 tấm cược bầu dục nằm phẳng trên mặt bàn (trái), 7 khay chữ nhật nằm phẳng (phải): cùng phối cảnh với ổ
    a, b = P(170, 100)
    c, e = P(520, 215)
    d.ellipse([a, b, c, e], fill=(225, 175, 60), outline=blue, width=4)
    a2, b2 = P(205, 118)
    c2, e2 = P(485, 197)
    d.ellipse([a2, b2, c2, e2], fill=(40, 60, 120), outline=blue, width=3)
    label(d, ((a + c) / 2, (b + e) / 2), "6", fill=(255, 255, 255))
    # khay: hình thang (mép sau hẹp hơn), vành đồng, lòng xanh than
    tray = [P(1225, 100), P(1525, 100), P(1555, 215), P(1195, 215)]
    d.polygon(tray, fill=(225, 175, 60), outline=blue)
    inner = [P(1250, 116), P(1500, 116), P(1523, 199), P(1227, 199)]
    d.polygon(inner, fill=(40, 60, 120), outline=blue)
    label(d, P(1375, 158), "7", fill=(255, 255, 255))
    # 8 vùng ván trơn cho hai thanh (game đặt)
    for x0, x1 in ((110, 560), (1150, 1610)):
        a, b = P(x0, 405)
        c, e = P(x1, 492)
        for k in range(int(a), int(c), 14):
            d.line([(k, b), (k + 7, b)], fill=blue, width=2)
            d.line([(k, e), (k + 7, e)], fill=blue, width=2)
        label(d, ((a + c) / 2, (b + e) / 2), "8")
    # 9 mỏ neo
    label(d, P(88, 520), "9")
    p = os.path.join(REFS, "khung_ban_v5.png")
    im.save(p)
    return p


def ref_tile():
    im = Image.new("RGB", (1024, 1024), MAG)
    d = ImageDraw.Draw(im)
    blue = (30, 60, 200)
    # ô 1 (trái trên): khung ô vuông viền trắng, lòng trống
    for cx, cy, orn in ((256, 256, False), (768, 768, True)):
        d.rounded_rectangle([cx - 200, cy - 200, cx + 200, cy + 200], 46, fill=(245, 245, 245), outline=blue, width=4)
        d.rounded_rectangle([cx - 156, cy - 156, cx + 156, cy + 156], 22, fill=MAG, outline=blue, width=4)
        label(d, (cx, cy), "1" if not orn else "4")
        if orn:
            for sx in (-1, 1):
                for sy in (-1, 1):
                    x, y = cx + sx * 178, cy + sy * 178
                    d.regular_polygon((x, y, 20), 4, rotation=45, fill=(250, 210, 80), outline=blue)
    # ô 2 (phải trên): viên số
    d.rounded_rectangle([768 - 190, 256 - 52, 768 + 190, 256 + 52], 52, fill=(40, 50, 90), outline=blue, width=4)
    label(d, (768, 256), "2", fill=(255, 255, 255))
    # ô 3 (trái dưới): vòng huy hiệu
    d.ellipse([256 - 110, 768 - 110, 256 + 110, 768 + 110], fill=(245, 245, 245), outline=blue, width=4)
    d.ellipse([256 - 84, 768 - 84, 256 + 84, 768 + 84], fill=MAG, outline=blue, width=4)
    label(d, (256, 768), "3")
    d.line([(512, 0), (512, 1024)], fill=(200, 0, 200), width=1)
    d.line([(0, 512), (1024, 512)], fill=(200, 0, 200), width=1)
    p = os.path.join(REFS, "khung_o_thuong_v5.png")
    im.save(p)
    return p


def ref_items():
    im = Image.new("RGB", (1536, 1024), MAG)
    d = ImageDraw.Draw(im)
    blue = (30, 60, 200)
    for i in range(6):
        cx, cy = 256 + (i % 3) * 512, 256 + (i // 3) * 512
        d.rounded_rectangle([cx - 240, cy - 150, cx + 240, cy + 150], 14, fill=(250, 243, 225), outline=blue, width=4)
        label(d, (cx, cy), str(i + 1), n=60)
    p = os.path.join(REFS, "khung_tranh_mon_v5.png")
    im.save(p)
    return p


def ref_bumper():
    im = Image.new("RGB", (1024, 1024), MAG)
    d = ImageDraw.Draw(im)
    blue = (30, 60, 200)
    for cx, cy, plate in ((256, 256, (250, 240, 215)), (768, 256, (255, 225, 110))):
        d.ellipse([cx - 220, cy - 220, cx + 220, cy + 220], fill=(225, 175, 60), outline=blue, width=4)  # a vành đồng
        d.ellipse([cx - 180, cy - 180, cx + 180, cy + 180], fill=(25, 30, 55), outline=blue, width=4)  # b rãnh trống
        d.ellipse([cx - 132, cy - 132, cx + 132, cy + 132], fill=(225, 175, 60), outline=blue, width=4)  # c gờ trong
        d.ellipse([cx - 118, cy - 118, cx + 118, cy + 118], fill=plate, outline=blue, width=4)  # d đĩa giữa
        label(d, (cx, cy - 200), "a")
        label(d, (cx, cy - 156), "b", fill=(255, 255, 255))
        label(d, (cx, cy), "1" if cx < 512 else "2", n=60)
    for cx, cy, num in ((256, 768, "3"), (768, 768, "4")):
        d.rectangle([cx - 150, cy - 130, cx + 150, cy + 130], outline=blue, width=4)
        label(d, (cx, cy), num, n=60)
    p = os.path.join(REFS, "khung_nam_v5.png")
    im.save(p)
    return p


def ref_board():
    im = Image.new("RGB", (1536, 1024), MAG)
    d = ImageDraw.Draw(im)
    blue = (30, 60, 200)
    x0, y0, x1, y1 = 28, 330, 1508, 694  # 1480 x 364 (4,07 : 1)
    # trụ hai đầu
    d.rectangle([x0, y0 + 20, x0 + 96, y1 - 20], fill=(120, 190, 180), outline=blue, width=4)
    d.rectangle([x1 - 96, y0 + 20, x1, y1 - 20], fill=(120, 190, 180), outline=blue, width=4)
    label(d, (x0 + 48, (y0 + y1) / 2), "4")
    label(d, (x1 - 48, (y0 + y1) / 2), "4")
    # khung ray đỏ có hàng bóng
    d.rounded_rectangle([x0 + 70, y0, x1 - 70, y1], 30, fill=(235, 120, 120), outline=blue, width=4)
    d.rounded_rectangle([x0 + 130, y0 + 60, x1 - 130, y1 - 60], 18, fill=(40, 50, 90), outline=blue, width=4)
    label(d, ((x0 + x1) / 2, (y0 + y1) / 2), "2  (empty dark screen)", fill=(255, 255, 255))
    n = 14
    for i in range(n):
        x = x0 + 130 + (x1 - x0 - 260) * (i + 0.5) / n
        for y in (y0 + 30, y1 - 30):
            d.ellipse([x - 14, y - 14, x + 14, y + 14], fill=(255, 245, 215), outline=blue, width=2)
    for y in ((y0 + y1) / 2 - 50, (y0 + y1) / 2 + 50):
        for x in (x0 + 100, x1 - 100):
            d.ellipse([x - 14, y - 14, x + 14, y + 14], fill=(255, 245, 215), outline=blue, width=2)
    label(d, ((x0 + x1) / 2, y0 - 26), "1", n=30)
    p = os.path.join(REFS, "khung_bang_so_v5.png")
    im.save(p)
    return p


def save_block(name, extra=""):
    path = os.path.join(OUT, name)
    stem = name[:-4]
    return (f"SAVE: save it as a PNG to {path}\n"
            f"If a file with that name already exists, save as {stem}_2.png, {stem}_3.png ... in the same folder. "
            f"Do not edit, move or delete any other file.{extra}\n")


STYLE = ("STYLE (very important): exactly the hand-drawn style of the reference art: wobbly dark-brown ink outline, coloured-pencil "
         "hatching and wax-crayon grain clearly visible inside every filled area, one flat colour per area, slightly rough paper feel, "
         "chunky cute shapes. Not vector, not glossy, not a 3D render. No drop shadows, no cast shadows, no shadow under anything, no "
         "gradients, no glow, no white highlight streaks or shine spots. NO TEXT, no letters, no numbers anywhere.")


def write(name, body):
    p = os.path.join(GUI, name)
    with open(p, "w", encoding="utf-8") as f:
        f.write(body.strip() + "\n")
    return p


def main():
    for d in (REFS, GUI, OUT):
        os.makedirs(d, exist_ok=True)
    shot = {k: os.path.join(SHOTS, f"{k}.png") for k in ("1", "2", "3", "4")}
    miss = [p for p in shot.values() if not os.path.exists(p)]
    if miss:
        sys.exit("Thiếu ảnh người dùng: " + ", ".join(miss))

    # ---- ảnh mẫu dùng chung ----
    ban_cu = os.path.join(REFS, "ban_dieu_khien_cu.png")
    on_white(os.path.join(PK, "tai_ve", "hai_trinh", "ban_dieu_khien.png"), ban_cu)
    than = os.path.join(REFS, "than_may_hien_tai.png")
    im = Image.open(os.path.join(ART, "Pachinko", "pk_than_may_v2.png")).convert("RGBA").resize((680, 1020), Image.LANCZOS)
    bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
    bg.alpha_composite(im)
    bg.convert("RGB").save(than)
    # tranh thẻ mẫu (6 tranh 448 x 280)
    tranh = os.path.join(REFS, "tranh_the_mau.png")
    names = ["tranh_ho_khoan_skill.png", "tranh_ho_khoan_ult.png"]
    names += sorted(f for f in os.listdir(os.path.join(ART, "Cards")) if f.startswith("tranh_") and f.endswith(".png"))[:4]
    sheet = Image.new("RGB", (448 * 3, 280 * 2), (255, 255, 255))
    for i, n in enumerate(names):
        sheet.paste(Image.open(os.path.join(ART, "Cards", n)).convert("RGB"), ((i % 3) * 448, (i // 3) * 280))
    sheet.save(tranh)
    # icon món hiện có (bi, XP, đá tiềm năng, đá tiến hóa, đá tinh) trên nền trắng
    icons = os.path.join(REFS, "icon_mon_hien_tai.png")
    srcs = [os.path.join(ART, "Icons", "icon_ball.png"), os.path.join(ART, "Icons", "icon_exp.png"),
            os.path.join(ART, "Cave", "hang_da_tiem_nang.png"), os.path.join(ART, "Cave", "hang_da_tien_hoa.png"),
            os.path.join(ART, "Cave", "hang_da_tinh.png")]
    sheet = Image.new("RGBA", (256 * 5, 256), (255, 255, 255, 255))
    for i, s in enumerate(srcs):
        a = Image.open(s).convert("RGBA")
        a.thumbnail((240, 240), Image.LANCZOS)
        sheet.alpha_composite(a, (i * 256 + (256 - a.width) // 2, (256 - a.height) // 2))
    sheet.convert("RGB").save(icons)
    # rương bạc hiện có (rương bay ra từ nấm, nằm trong khay)
    ruong = os.path.join(REFS, "ruong_bac_hien_tai.png")
    rsrc = os.path.join(ART, "Pachinko", "pk_ruong_bac_than.png")
    if not os.path.exists(rsrc):
        rsrc = next(os.path.join(ART, "Pachinko", f) for f in sorted(os.listdir(os.path.join(ART, "Pachinko")))
                    if f.startswith("pk_ruong_bac") and f.endswith(".png"))
    on_white(rsrc, ruong)
    nam_cu = os.path.join(REFS, "nam_hien_tai.png")
    sheet = Image.new("RGBA", (540, 270), (24, 40, 90, 255))
    for i, n in enumerate(("pk_bumper.png", "pk_bumper_sang.png")):
        a = Image.open(os.path.join(ART, "Pachinko", n)).convert("RGBA")
        sheet.alpha_composite(a, (i * 270 + 7, 7))
    sheet.convert("RGB").save(nam_cu)
    bang_cu = os.path.join(REFS, "bang_so_cu.png")
    on_white(os.path.join(ART, "Pachinko", "pk_bang_so_v2.png"), bang_cu)
    concept = os.path.join(PK, "v4", "xem_man_v4_sang.jpg")

    k_ban, k_tile, k_items, k_nam, k_bang = ref_console(), ref_tile(), ref_items(), ref_bumper(), ref_board()

    # ================= 1. bàn điều khiển =================
    write("ban_v5.txt", f"""
IMAGES (attached in this order; open each from its path):
image 1 = {ban_cu}: the CURRENT front console of our ship-themed pinball cabinet (1720x600, on white). Keep its colours, ink, crayon texture, red rails with cream bulbs, teal planks, brass, corner posts, anchor, rope garland, feet. It is the part BELOW the five prize slots.
image 2 = {k_ban}: the exact LAYOUT of the new console (a wireframe on magenta, 1536x1024; the console fills the band from y=244 to y=780). Numbers, blue lines and dashed lines are notes only: never draw them.
image 3 = {shot['2']}: a screenshot of the game today: the console with the game's own bet button "x1" and chest tray "(empty)" stuck on the FRONT face, plus a coiled rope and a compass on the desk. This is what must change.
image 4 = {than}: the whole cabinet (the console is its bottom part), for colours and pen.

{save_block("ban_v5.png")}
TASK: redraw the front console in fake 3D, like a desk sticking out toward the viewer under the upright playfield. The camera looks slightly down at it: we see its flat horizontal TOP SURFACE (strongly foreshortened) and, under the front edge, its upright FRONT FACE. Follow image 2 exactly: same zones, same positions, same sizes, filling the band y=244..780 across the full width 0..1536.

Zones (left and right as seen by the viewer):
1. Top band (y 244..298): the red rail with a row of round cream bulbs and thin brass trim, exactly like image 1.
2. TOP SURFACE of the desk (y 298..456), between the corner posts: warm honey wooden planks running away from the viewer (plank lines slightly converging toward the back). REMOVE the coiled rope and the compass of image 1: no loose objects on the desk at all.
3. The round brass socket in the middle of the desk, EXACTLY where it is in image 1 (outer ring x 585..951, y 340..436; dark recess x 632..904, y 358..412): a flat elliptical brass ring plate with rivets and a dark round recess. Empty (the game puts its push button in it).
6. LEFT of the socket, lying FLAT on the desk top (centre x 308, y 386; outer size about 312 x 103): an oval BET PLATE inlaid in the desk: a flat brass oval rim with 4 small rivets (front, back, left, right) and a flat dark NAVY-BLUE inner oval with crayon grain, empty (the game writes the bet on it). It lies flat like the socket: same squashed perspective, about 3 times wider than tall.
7. RIGHT of the socket, lying FLAT on the desk top (centre x 1228, y 386): a rectangular CHEST TRAY inlaid in the desk, seen in the same perspective: a trapezoid, back edge about 268 px long (x 1094..1362, y 333), front edge about 322 px long (x 1067..1389, y 436), with a flat brass frame (4 corner rivets) and a flat dark NAVY-BLUE inner floor with crayon grain, empty (the game puts a floating chest above it). It is a shallow tray seen from above, not a box standing up.
   The socket, the bet plate and the tray are all flat things on the SAME desk surface, drawn with the SAME camera angle.
4. Under the desk: a rounded brass-trimmed front lip (y 456..483), then the upright FRONT FACE of painted teal planks with brass rivets (y 483..695), with the rope garland hanging in loops just under the lip on both sides of the brass mount plate, like image 1.
5. A brass mount plate under the socket on the front face (x 643..893, y 483..570), slightly narrower at the bottom, with rivets.
8. The two dashed zones on the front face (x 98..500 and x 1027..1438, y 606..683) stay PLAIN teal planks: the game puts its own bars there. No frames, no panels, no portholes there.
9. A small golden anchor at the bottom-left corner of the front face, like image 1.
Corner posts at the far left (x 0..85) and far right (x 1451..1536): teal posts with brass bands and round brass caps, from the base up to the desk top, like image 1. Bottom: a red base strip with small brass studs (y 695..744) and two short red feet (y 744..780).

No push button, no bet text, no chest, no rope coil, no compass, no ship's wheel. Everything outside the console (above y 244, below the feet, between the feet) is perfectly flat solid MAGENTA #FF00FF with no texture; never use magenta inside the console.

{STYLE} Ink outline about 6 px thick at this image size.

CANVAS: landscape 1536x1024, the console exactly in the band of image 2.
""")

    # ================= 2. khung ô thưởng =================
    write("o_thuong_v5.txt", f"""
IMAGES (attached in this order; open each from its path):
image 1 = {shot['1']}: a screenshot of the game's reward popup today: square reward tiles with a pale frame, a "COMMON" ribbon on top, a tiny dark strip with "x1" that is hard to read, a round hero badge at the bottom-left. The players find the frames plain and the numbers unreadable.
image 2 = {k_tile}: the exact LAYOUT of the new sprite sheet (a wireframe on magenta, 1024x1024, 2x2 grid). Numbers and blue lines are notes only: never draw them.
image 3 = {tranh}: card paintings of the same game (the tiles will show these paintings inside the frame), for the pen, paper and crayon look.
image 4 = {than}: our ship-themed pinball cabinet, for the brass and ink look.

{save_block("o_thuong_v5.png")}
TASK: draw a sprite sheet of NEW reward-tile parts, one part in each quarter of a 2x2 grid, at exactly the places and sizes of image 2, on a perfectly flat solid MAGENTA #FF00FF background (no texture on the magenta, never use magenta inside a part):
1. top-left quarter: the TILE FRAME: a square frame 400 x 400 px centred in the quarter (x 56..456, y 56..456), rounded outer corners. A thick rim about 44 px wide, painted almost WHITE (very light warm grey) with clearly visible coloured-pencil hatching, so the game can tint it in the colour of the item's rarity; a dark-brown ink outline about 6 px on the outer edge and on the inner edge, and a thin second ink line just inside the outer edge like a small bevel. The whole inside of the rim (x 100..412, y 100..412) is EMPTY: flat magenta (the game puts a painting there).
2. top-right quarter: the COUNT PLAQUE: a horizontal pill 380 x 104 px centred in the quarter (x 578..958, y 204..308): flat dark navy-blue with crayon grain, dark-brown ink outline about 6 px, a thin cream line running just inside the outline. Empty inside (the game writes a big number like x12 on it).
3. bottom-left quarter: the HERO BADGE RING: a round ring, outer diameter 220 px, centred (256, 768), rim about 26 px wide, almost WHITE crayon (tintable), ink outline on both edges; the inside of the ring is flat magenta (the game puts a hero face there).
4. bottom-right quarter: the PRECIOUS TILE FRAME for epic and legendary items: EXACTLY the same frame as part 1 (same size, same rim, same empty inside, x 568..968, y 568..968), plus a small four-point star stud in pale gold on each of the four corners of the rim. The rim stays almost WHITE (tintable); only the four studs are pale gold.

No ribbon, no banner, no rarity word, no shadow under any part. {STYLE}

CANVAS: square 1024x1024, the parts exactly where image 2 shows them.
""")

    # ================= 3. tranh món =================
    write("tranh_mon_v5.txt", f"""
IMAGES (attached in this order; open each from its path):
image 1 = {tranh}: six card paintings of our game (each 448x280): a cream paper card with a thin ink border line, a soft pastel crayon background wash, one big clear subject in the middle, a few small action marks. This is the exact style to copy.
image 2 = {icons}: the current icons of five reward items, left to right: a PINBALL (pink ball with a dark-brown band and a cream button), XP (a purple star with the letters XP and a small yellow sparkle), POTENTIAL STONE (a rounded brown stone with an orange swirl), EVOLUTION STONE (a hexagonal gem, purple on top fading to teal, with a white four-point star), CRYSTAL (a cluster of light-teal crystals on grey rocks). Keep each item's identity, shapes and colours, but draw them in the style of image 1.
image 3 = {k_items}: the exact LAYOUT of the sheet (a wireframe on magenta, 1536x1024, 3x2 grid of painting cards, each card 480x300). Numbers and blue lines are notes only: never draw them.

{save_block("tranh_mon_v5.png")}
TASK: paint SIX small reward paintings in the style of image 1, one painting card in each cell of image 3 (card 480x300 centred in its 512x512 cell, at exactly the place of the cream rectangle). Each card: cream paper with a thin dark-brown ink border line about 4 px inside its edge, a soft pastel crayon background wash in the colour given, and ONE big subject filling about 70 % of the card height, centred, plus two or three small sparkle or motion marks around it. Outside the six cards the sheet is perfectly flat solid MAGENTA #FF00FF (no texture).
1. top-left: PINBALLS: a small heap of five pink pinballs exactly like the pinball icon (pink, dark-brown band, cream button), three at the bottom, two on top. Light sky-blue background.
2. top-middle: XP: one big purple star like the XP icon with the two letters "XP" on it in cream with a dark outline (the only letters allowed in the whole sheet), one small yellow sparkle. Light butter-yellow background.
3. top-right: POTENTIAL STONE: one big rounded brown stone with the orange swirl, like the icon. Light mint-green background.
4. bottom-left: EVOLUTION STONE: one big hexagonal gem, purple on top, teal at the bottom, white four-point star in its middle, like the icon. Light pink background.
5. bottom-middle: CRYSTAL: a cluster of three light-teal crystals on a few grey rocks, like the icon. Light lilac background.
6. bottom-right: CARD PACK: three playing cards fanned out, seen from their backs: cream backs with a teal border and a small gold star emblem in the middle. Light peach background.

{STYLE.replace("NO TEXT, no letters, no numbers anywhere.", "No text anywhere except the letters XP on the XP star.")}

CANVAS: landscape 1536x1024, exactly the grid of image 3.
""")

    # ================= 4. nấm thưởng =================
    write("nam_v5.txt", f"""
IMAGES (attached in this order; open each from its path):
image 1 = {shot['3']}: a screenshot of the game today: two big round bumpers on the dark-blue playfield of our ship-themed pinball machine (left one gives a chest, right one gives +5 balls), drawn like red-and-white life buoys. The players find them plain, and they cannot see how many more hits a bumper needs.
image 2 = {nam_cu}: the current bumper sprites (normal and lit) on the playfield colour.
image 3 = {k_nam}: the exact LAYOUT of the new sprite sheet (a wireframe on magenta, 1024x1024, 2x2 grid). Letters, numbers and blue lines are notes only: never draw them.
image 4 = {than}: our pinball cabinet (teal planks, brass bands, red rails with cream bulbs), for colours and pen.
image 5 = {ruong}: the game's silver chest (the left bumper gives this chest).
image 6 = {icons}: the game's reward icons; the first one is the PINBALL (pink, dark-brown band, cream button).

{save_block("nam_v5.png")}
TASK: draw a sprite sheet of NEW bumper parts for this ship-themed pinball machine, one part in each quarter, exactly at the places and sizes of image 3, on a perfectly flat solid MAGENTA #FF00FF background (no texture on the magenta, never use magenta inside a part).
1. top-left quarter, BUMPER NORMAL: a perfectly round chunky bumper like a ship's brass porthole, centred (256, 256), outer diameter 440 px. From the outside in:
   a. a thick brass outer rim (radius 220 down to 180) with eight small round brass rivets evenly spaced around it;
   b. a wide EMPTY CHANNEL ring (radius 180 down to 132), flat very dark navy-black (#151a30) with a little crayon grain and a dark-brown ink line on both edges. Keep this channel completely plain and evenly wide all around: the game fills it with a glowing progress arc;
   c. a thin brass inner lip (radius 132 down to 118);
   d. a round inner plate (radius 118), cream paper colour with crayon grain and a thin teal ring just inside its edge. The centre is empty: the game puts the reward icon there.
2. top-right quarter, BUMPER LIT (the instant a ball hits it): IDENTICAL shape, size and position (centred (768, 256), same radii), only brighter: brass rim in a lighter, warmer gold, rivets pale cream, the channel stays the same dark navy-black, the inner plate warm butter yellow. No glow around it, no rays.
3. bottom-left quarter: a SILVER CHEST icon for the left bumper, about 300 px wide, centred (256, 768): the chest of image 5 seen from the front and slightly above, closed, chunky and cute, same colours as image 5.
4. bottom-right quarter: a BALLS icon for the right bumper, about 300 px wide, centred (768, 768): three pink pinballs exactly like the pinball icon of image 6, two at the bottom and one on top, touching.

{STYLE} Ink outline about 6 px thick at this image size.

CANVAS: square 1024x1024, the parts exactly where image 3 shows them.
""")

    # ================= 5. bảng số =================
    write("bang_so_v5.txt", f"""
IMAGES (attached in this order; open each from its path):
image 1 = {shot['4']}: a screenshot of the game today: the score board on top of our pinball cabinet (a gold frame with cream bulbs around a dark-red LED screen; the game draws a purple candy icon and the number on the screen). It does not look like it belongs to the new ship-themed cabinet, and it is too tall: it covers the top of the cabinet's arch.
image 2 = {bang_cu}: the current score board sprite (1024x324, on white).
image 3 = {concept}: the whole machine screen (an older composite): the ship-themed cabinet with teal planks, brass bands, red rails with cream bulbs, a dark navy playfield with faint waves, on a wooden pier by the sea. The new board must match THIS cabinet.
image 4 = {than}: the cabinet sprite itself, for colours and pen.
image 5 = {k_bang}: the exact LAYOUT of the new board (a wireframe on magenta, 1536x1024). Numbers, words and blue lines are notes only: never draw them.

{save_block("bang_so_v5.png")}
TASK: draw ONE new score board sign for the top of this ship-themed cabinet, exactly at the place and size of image 5: the whole board from x 28 to 1508 and from y 330 to 694 (wide and short, about 4 : 1). It is the cabinet's name board, made of the same parts as the cabinet:
1. The top edge is a straight, flat brass trim (a seagull of the game sometimes stands on it).
2. The middle: a big EMPTY SCREEN (x 158..1378, y 390..634), flat dark navy-blue like the playfield of image 3, with a few very faint lighter wave lines and crayon grain, and NOTHING else on it (the game writes a candy icon and the score there).
3. Around the screen: a red rail frame exactly like the red rails of the cabinet, with thin brass trim on both edges and round cream light bulbs evenly spaced in it: 14 bulbs along the top, 14 along the bottom, 2 at the left end and 2 at the right end, all the same size (about 28 px), clearly separate from each other, as in image 5. Rounded brass corner plates with one rivet each.
4. At the far left and the far right: short teal-painted wooden end posts with brass bands and round brass caps (like the cabinet's side columns of image 4), holding the red frame between them.
No rope, no life buoy, no compass, no anchor, no lanterns (the game hangs its own lanterns), no chains. Everything outside the board is perfectly flat solid MAGENTA #FF00FF (no texture); never use magenta inside the board.

{STYLE} Ink outline about 6 px thick at this image size.

CANVAS: landscape 1536x1024, the board exactly where image 5 shows it.
""")

    # ================= 6. cột đỡ bảng số =================
    tren = os.path.join(REFS, "dinh_tu_hien_tai.png")
    th = Image.open(os.path.join(ART, "Pachinko", "pk_than_may_v2.png")).convert("RGBA")
    bs = Image.open(os.path.join(ART, "Pachinko", "pk_bang_so_v2.png")).convert("RGBA")
    kk = 1360 / 1020  # px ảnh thân máy / px khối
    top = Image.new("RGBA", (1360, round(560 * kk)), (150, 200, 235, 255))
    top.alpha_composite(th.crop((0, 0, 1360, round((560 - 110) * kk))), (0, round(110 * kk)))
    bw = round(600 * kk)
    b2 = bs.resize((bw, round(bw * bs.height / bs.width)), Image.LANCZOS)
    top.alpha_composite(b2, (round(210 * kk), round(152 * kk) - b2.height))
    top.convert("RGB").save(tren)
    write("cot_bang_v5.txt", f"""
IMAGES (attached in this order; open each from its path):
image 1 = {bang_cu}: our score board sign (1024x267, on white). Look at its two short END POSTS at the far left and far right: teal-painted wooden posts with vertical plank lines, brass bands with three small rivets, dark-brown wobbly ink outline, crayon grain. This is the exact look to copy.
image 2 = {tren}: the top of our ship-themed pinball cabinet today, on a light-blue sky: the sign floats above the cabinet's teal arch and does not touch it, which looks wrong.
image 3 = {than}: the whole cabinet sprite, for colours and pen.

{save_block("cot_bang_v5.png")}
TASK: draw ONE long vertical support POLE that the game will put under each end of the sign of image 2, from the end post of the sign down to behind the arch, so the sign stands on two poles. The pole continues the end post of image 1 downward:
- a straight vertical wooden pole, teal painted like the end posts of image 1 (same teal, same vertical plank lines and crayon grain), 120 px wide and 960 px tall, centred in the canvas (x 452..572, y 32..992);
- brass bands across it like the bands of image 1 (warm gold, thin brown ink lines, three small rivets each), one every 190 px, the first one 120 px from the top;
- both ends are cut straight and plain (no caps, no feet, no tips): the top end hides behind the sign and the bottom end hides behind the arch;
- dark-brown wobbly ink outline about 7 px on both long sides.
Nothing else: no rope, no flag, no lantern, no bracket, no background objects. Everything outside the pole is perfectly flat solid MAGENTA #FF00FF (no texture); never use magenta inside the pole.

{STYLE}

CANVAS: square 1024x1024, the pole standing straight up in the middle.
""")

    # ---- hướng dẫn ----
    with open(os.path.join(GUI, "HUONG_DAN.md"), "w", encoding="utf-8") as f:
        f.write(f"""# Máy bi bản 5: ô thưởng, bàn điều khiển, nấm, bảng số (2026-12-04)

Dựng bằng `py -3 -I ArtGen/Pachinko/v5/build_v5.py`. Gen từng file (Codex): `py -3 -I ArtGen/Spine/gen.py <file>`; Codex hết hạn mức thì
`py -3 -I ArtGen/Spine/gen_magnific.py <file>`. Ảnh lưu ở `{OUT}`.

| File prompt | Ảnh ra | Là gì |
|---|---|---|
| ban_v5.txt | ban_v5.png | bàn điều khiển giả 3D mới: bỏ cuộn dây, la bàn; tấm cược bầu dục (trái) và khay rương (phải) nằm phẳng trên mặt bàn cùng ổ nút |
| o_thuong_v5.txt | o_thuong_v5.png | khung ô thưởng viền trắng (game tô màu độ hiếm), viên số, vòng huy hiệu tướng, khung quý có sao góc |
| tranh_mon_v5.txt | tranh_mon_v5.png | 6 tranh món cùng nét tranh thẻ: bi, XP, đá tiềm năng, đá tiến hóa, đá tinh, xấp thẻ |
| nam_v5.txt | nam_v5.png | nấm thưởng kiểu ô cửa sổ đồng có rãnh trống cho vòng tiến độ (thường, sáng), icon rương bạc, icon 3 bi |
| bang_so_v5.txt | bang_so_v5.png | bảng số kiểu bảng tên tủ: ray đỏ 32 bóng kem, màn xanh than, trụ gỗ xanh ngọc hai đầu, thấp hơn bảng cũ |
| cot_bang_v5.txt | cot_bang_v5.png | một cột gỗ xanh ngọc đai đồng thẳng đứng (120 x 960 giữa ảnh 1024), game đặt hai cột dưới hai trụ đầu bảng số, chân khuất sau vòm |

Ảnh mẫu (thư mục `{REFS}`):
- `khung_*.png`: khung bố cục nền hồng tím (magenta), vùng tô màu nhạt đánh số, nét xanh; chỉ là ghi chú.
- `ban_dieu_khien_cu.png` (1720x600, nền trắng): bàn điều khiển đang dùng (có cuộn dây, la bàn).
- `than_may_hien_tai.png` (680x1020, nền trắng): cả tủ máy hải trình đang dùng.
- `tranh_the_mau.png` (1344x560): 6 tranh thẻ (Hổ Khoan và 4 thẻ chung) làm mẫu nét cho tranh món.
- `icon_mon_hien_tai.png` (1280x256, nền trắng): icon bi, XP, đá tiềm năng, đá tiến hóa, đá tinh hiện có.
- `ruong_bac_hien_tai.png`: rương bạc của game. `nam_hien_tai.png`: nấm cũ (thường, sáng) trên nền xanh than.
- `bang_so_cu.png` (1024x267, nền trắng): bảng số đang dùng (bản 5).
- `dinh_tu_hien_tai.png` (1360x747, nền trời xanh nhạt): đỉnh tủ với bảng số lơ lửng trên vòm (lý do làm cột đỡ). Ảnh màn hình người dùng gửi ở `{SHOTS}`.

Kiểm: nền ngoài vật là magenta phẳng; không chữ (trừ XP trên ngôi sao); không bóng đổ; bàn điều khiển giữ ổ đúng chỗ, tấm cược và khay
nằm phẳng cùng góc nhìn với ổ; rãnh nấm đều, trống; bảng số đủ bóng tách rời, màn trống.

Câu sửa nhanh: "keep the background flat magenta", "remove all text", "the bet plate and the tray must lie flat on the desk like the socket",
"leave the channel ring empty and evenly wide".
""")
    for f in sorted(os.listdir(GUI)):
        print(os.path.join(GUI, f))


if __name__ == "__main__":
    main()

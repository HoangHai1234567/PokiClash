# Ghép thử màn máy bi bản 4 "hải trình" theo bố cục (như cat_v2.py --xem) cho ba giờ: sáng / chiều tà / tối, thêm đèn lồng treo hai
# bên bảng số (tối, chiều: đèn sáng + quầng), phao nấm đỉnh, phỉnh nấm lớn. Không đụng Unity.
# Vị trí đèn lồng ở đây phải trùng MachineV2Menu (LanternArm, LanternH ...).
# Chạy: py -3 -I ArtGen/Pachinko/v4/xem_man.py [out.jpg]
import json
import sys as _s
_s.stdout.reconfigure(encoding="utf-8")
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
PK = os.path.abspath(os.path.join(HERE, ".."))
ROOT = os.path.abspath(os.path.join(PK, "..", ".."))
ART = os.path.join(ROOT, "Assets", "03 Art", "Pachinko")
BAKED = os.path.join(ROOT, "Assets", "03 Art", "Baked", "Machine")
REF2 = os.path.join(PK, "v2", "refs")
LAY = json.load(open(os.path.join(REF2, "bo_cuc_v2.json"), encoding="utf-8"))
DO = json.load(open(os.path.join(REF2, "v2_do.json"), encoding="utf-8"))
MV = json.load(open(os.path.join(REF2, "mat_v2.json"), encoding="utf-8"))
GEOM = json.load(open(os.path.join(PK, "refs", "mat_may.json"), encoding="utf-8"))

# đèn lồng (px khối máy): tay đòn đồng chui ra sau hai đầu bảng số, móc ở đầu ngoài; đèn treo dưới móc
ARM_W, ARM_ROD_Y = 92, 150  # bề ngang tay đòn, độ cao thanh ngang
ARM_IN = 16  # tay đòn lấn vào sau bảng số
LANTERN_H = 150


def lantern_rects():
    sb = LAY["score"]
    arm_h = ARM_W * 46 / 120
    out = []
    for side in (-1, 1):
        x_in = sb[0] + ARM_IN if side < 0 else sb[2] - ARM_IN
        x_out = x_in + side * ARM_W
        arm = [min(x_in, x_out), ARM_ROD_Y - arm_h * 12 / 46, max(x_in, x_out), ARM_ROD_Y - arm_h * 12 / 46 + arm_h]
        hook_x = x_in + side * ARM_W * 100 / 120
        hook_y = arm[1] + arm_h * 30 / 46
        lw = LANTERN_H * 146 / 256
        lan = [hook_x - lw / 2, hook_y - 4, hook_x + lw / 2, hook_y - 4 + LANTERN_H]
        out.append((side, arm, lan))
    return out


def compose(bg_name, lit, path, W=1080, H=1920, bg_img=None):
    top = 150 + (H - 150 - 240 - 1530) / 2 + 120  # 1920: như cat_v2.preview (đỉnh khối 270)
    scr = Image.new("RGBA", (W, H))
    bg = bg_img.convert("RGBA") if bg_img is not None else Image.open(os.path.join(ART, bg_name + ".png")).convert("RGBA")
    s = max(W / bg.width, H / bg.height)
    bg = bg.resize((round(bg.width * s), round(bg.height * s)), Image.LANCZOS)
    scr.alpha_composite(bg, ((W - bg.width) // 2, (H - bg.height) // 2))

    def put(img, rect, flip=False):
        if isinstance(img, str):
            folder = BAKED if img == "may_tinh_v2" else ART
            img = Image.open(os.path.join(folder, img + ".png")).convert("RGBA")
        x0, y0, x1, y1 = rect
        img = img.resize((max(1, round(x1 - x0)), max(1, round(y1 - y0))), Image.LANCZOS)
        if flip:
            img = img.transpose(Image.FLIP_LEFT_RIGHT)
        scr.alpha_composite(img, (round(x0), round(y0 + top)))

    r = DO["unity"]["rect"]
    put("pk_than_may_v2", [r[0], r[1], r[0] + r[2], r[1] + r[3]])
    core = DO["fx_core"]["fx2_den_vang"]
    for i, (bx, by, br) in enumerate(DO["cabinet"]["bulbs"] + DO["cabinet"]["rail"]):
        if i % 2 == 0:
            d = 2 * br / core
            put("fx2_den_vang", [bx - d / 2, by - d / 2, bx + d / 2, by + d / 2])
    bd = LAY["board"]
    ku = (bd[2] - bd[0]) / 460
    put("may_tinh_v2", [bd[0], bd[1], bd[2] + MV["ext"] * ku, bd[3]])
    for x, y, rr, kind in GEOM["pegs"]:
        if kind in ("Top", "Bumper"):
            d = (rr + (1 if kind == "Top" else 2)) * 2 * ku
            cx, cy = bd[0] + x * ku, bd[1] + y * ku
            put("pk_nam_dinh" if kind == "Top" else "pk_bumper", [cx - d / 2, cy - d / 2, cx + d / 2, cy + d / 2])
    sb = LAY["score"]
    for side, arm, lan in lantern_rects():
        put("pk_moc_den", arm, flip=side < 0)
    put("pk_bang_so_v2", sb)
    for side, arm, lan in lantern_rects():
        if lit:
            g = 2.6 * (lan[2] - lan[0])
            cx, cy = (lan[0] + lan[2]) / 2, lan[1] + (lan[3] - lan[1]) * 0.55
            glow = Image.open(os.path.join(ART, "fx2_quang.png")).convert("RGBA")
            a = glow.split()[3].point(lambda v: int(v * 0.55))
            glow.putalpha(a)
            put(glow, [cx - g / 2, cy - g / 2, cx + g / 2, cy + g / 2])
        put("pk_den_long_sang" if lit else "pk_den_long", lan)
    uv = DO["score"]["screen_uv"]
    sx0, sy0 = sb[0] + uv[0] * (sb[2] - sb[0]), sb[1] + uv[1] * (sb[3] - sb[1])
    sx1, sy1 = sb[0] + uv[2] * (sb[2] - sb[0]), sb[1] + uv[3] * (sb[3] - sb[1])
    dh = (sy1 - sy0) * 0.72
    g = Image.open(os.path.join(ART, "pk_so_0.png"))
    w = dh * g.width / g.height
    put("pk_so_0", [(sx0 + sx1) / 2 - w / 2, (sy0 + sy1) / 2 - dh / 2, (sx0 + sx1) / 2 + w / 2, (sy0 + sy1) / 2 + dh / 2])
    for i, (u, v, rr) in enumerate(DO["score"]["bulbs"]):
        if i % 2 == 0:
            bx, by = sb[0] + u * (sb[2] - sb[0]), sb[1] + v * (sb[3] - sb[1])
            d = 2 * rr * (sb[3] - sb[1]) / core
            put("fx2_den_vang", [bx - d / 2, by - d / 2, bx + d / 2, by + d / 2])
    put("pk_push_thuong", LAY["push"])
    put("pk_v2_cuoc", LAY["bet"])
    put("pk_v2_khay", LAY["tray"])
    put("pk_v2_dem", LAY["counter"])
    scr.convert("RGB").save(path, quality=90)
    return scr


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "xem_man_v4.jpg")
    parts = []
    for name, lit in (("pk_nen_sang", False), ("pk_nen_chieu", True), ("pk_nen_dem", True)):
        p = out.replace(".jpg", f"_{name[7:]}.jpg")
        parts.append(compose(name, lit, p))
    W, H = parts[0].size
    sheet = Image.new("RGB", (W * 3 + 40, H), (30, 30, 30))
    for i, im in enumerate(parts):
        sheet.paste(im.convert("RGB"), (i * (W + 20), 0))
    sheet.resize((sheet.width // 2, sheet.height // 2), Image.LANCZOS).save(out, quality=88)
    print("ảnh ghép thử:", out)


if __name__ == "__main__":
    main()

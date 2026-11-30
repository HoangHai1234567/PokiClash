# Đưa 5 đảo rời ít chi tiết (bản 2, xep_sat.py) vào sảnh (người dùng 2026-11-29: "ổn đấy, thay vào đi, đừng quên tuyết").
# Thay cho build_sanh.py (cắt đảo từ tranh liền): đảo là ảnh rời đã khớp toạ độ bản đồ, chồng lên nhau theo lớp LAYER (thứ tự trong
# hub_map.json "islands" = thứ tự vẽ trong Unity, HubMapMenu / HubIslandSwapMenu).
# Ghi (sao lưu bản cũ một lần vào cu/):
#   Assets/03 Art/Islands/sanh_dao_<hệ>.png  : cat_v2/<hệ>_xep.png; đảo Thủy thêm vật trên biển cắt từ ảnh Thủy cũ (xoáy nước, san hô,
#                                              thuyền: easter egg e_xoay, e_sanho và phần động swirl bám vào chúng)
#   Assets/03 Art/Islands/world_map.png       : ghép biển lát + 5 đảo (2048 x 3592; nuoc_dong.py đọc ảnh này)
#   Assets/03 Art/Islands/sanh_sang_<hệ>.png  : quầng sáng mốc (tach_dao.landmark_glow, mốc LANDMARKS chỉnh theo hình mới)
#   hub_map.json "islands" (thứ tự lớp, rect, glow); khoá world_map của island_anim.json: items (ANIM), lights
# Sau đó chạy: may_mem_sanh.py --rieng --ghi (mây), nuoc_dong.py (nước chảy + easter egg), den_dem.py (đèn đêm), rồi tuyết Noel
# (tuyet_moi.py) và menu Unity "PokiClash/Prefab/Sảnh và đảo/Đảo sảnh rời: thay ảnh đảo".
# Toạ độ trong file này: ảnh nới 1024 x 1796 (= world_map / 2), như nuoc_dong.py, trung_sanh.py.
# py -3 -I dua_vao_sanh.py
import json
import os
import shutil
import sys

import cv2
import numpy as np
from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
SANH = os.path.dirname(HERE)
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
ART = os.path.join(ROOT, "Assets", "03 Art", "Islands")
sys.path.insert(0, SANH)
import tach_dao  # noqa: E402

MAP_W, MAP_H = 2048, 3592
W1, H1 = 1024, 1796
TOP = 90  # tranh gốc 1024 x 1536 → ảnh nới (build_sanh.py)
LAYER = ["hoa", "kim", "tho", "moc", "thuy"]  # vẽ trước → sau (đảo trên màn nằm dưới)
CU = os.path.join(HERE, "cu")

# vật trên biển của ảnh Thủy cũ: (tên, khung ảnh nới cũ x0, y0, x1, y1, tâm mới hoặc None = giữ chỗ). Chỉ lấy vật + viền bọt trắng
# (bỏ vòng nước vẽ của bản đồ cũ, khác màu biển lát). Hai cụm san hô dưới dời khỏi bờ mới; đá bỏ (bớt chi tiết). Xoáy nước vẽ cũ bỏ
# (dính vách đảo cũ, nét cũ): thay bằng phần động "whirlpool" (hình xoáy quay, đặc) ở biển bên phải đồi Thủy mới.
PROPS = [
    ("thuyen_trai", (110, 1183, 197, 1264), None),
    ("thuyen_phai", (843, 1288, 939, 1372), None),
    ("sanho_1", (98, 1318, 172, 1392), None),
    ("sanho_2", (116, 1440, 194, 1509), None),
    ("sanho_3", (272, 1430, 328, 1478), (248, 1520)),
    ("sanho_4", (330, 1467, 392, 1508), (330, 1560)),
]

# phần động (IslandAnim): k, (x, y) ảnh nới, cỡ px ảnh nới, thêm
ANIM = [
    ("plume", (370, 190), 46, {"c": "#8f8580", "v": 1, "n": 8, "l": 4.4}),  # miệng núi lửa
    ("whirlpool", (895, 1215), 130, {"t": 0}),  # xoáy nước, không đinh ba (easter egg e_xoay ở đây)
    ("ripple", (150, 1470), 30, None), ("ripple", (912, 1492), 30, None), ("ripple", (150, 1225), 28, None), ("ripple", (885, 1330), 28, None),
    ("sparkle", (782, 272), 30, None), ("sparkle", (785, 615), 30, None), ("sparkle", (512, 1190), 22, None),
    ("wave", (130, 1150), 70, None), ("wave", (985, 1290), 70, None), ("wave", (620, 1580), 70, None), ("wave", (120, 1560), 60, None),
    ("leaf", (150, 650), 24, None), ("leaf", (320, 610), 22, None),
]
LIGHTS = [("glow", (372, 230), 150), ("glow", (307, 1294), 60), ("glow", (782, 272), 110), ("glow", (785, 615), 120),
          ("glow", (512, 1192), 60)]
# mốc phát quầng (tach_dao.LANDMARKS, toạ độ tranh gốc 1024 x 1536 = ảnh nới − TOP): mặt trời Kim và miệng núi lửa dời theo hình mới
LANDMARKS = dict(tach_dao.LANDMARKS)
LANDMARKS["kim"] = ("circle", (783, 182, 58), "gold")
LANDMARKS["hoa"] = ("ellipse", (366, 105, 108, 50), "lava")


def backup():
    if os.path.isdir(CU):
        return
    os.makedirs(CU)
    names = [f"sanh_dao_{z}.png" for z in LAYER] + [f"sanh_sang_{z}.png" for z in LAYER] + [f"sanh_phat_{z}.png" for z in LAYER]
    names += [f"sanh_nuoc_{z}.png" for z in LAYER] + ["world_map.png", "hub_map.json", "hub_night.json", "island_anim.json"]
    for n in names:
        p = os.path.join(ART, n)
        if os.path.exists(p):
            shutil.copy2(p, os.path.join(CU, n))
    baked = os.path.join(ROOT, "Assets", "03 Art", "Baked", "Islands", "Resources")
    for z in LAYER:
        p = os.path.join(baked, f"sanh_nuoc_{z}_hc.png")
        if os.path.exists(p):
            shutil.copy2(p, os.path.join(CU, f"sanh_nuoc_{z}_hc.png"))
    noel = os.path.join(ROOT, "Assets", "03 Art", "Seasons", "Resources", "Seasons", "noel")
    for z in LAYER:
        p = os.path.join(noel, f"tuyet_{z}.png")
        if os.path.exists(p):
            shutil.copy2(p, os.path.join(CU, f"tuyet_{z}.png"))
    print("đã sao lưu bản cũ vào", CU)


def props_layer():
    """Vật trên biển cắt từ ảnh Thủy cũ (alpha của ảnh cũ: vật + vòng nước ven), đặt vào khung bản đồ 2048 x 3592."""
    old_hub = json.load(open(os.path.join(CU, "hub_map.json"), encoding="utf-8"))
    rect = next(i["rect"] for i in old_hub["islands"] if i["zone"] == "thuy")
    ox, oy = round(rect[0] * MAP_W), round(rect[1] * MAP_H)
    old = np.asarray(Image.open(os.path.join(CU, "sanh_dao_thuy.png")).convert("RGBA"))
    can = Image.new("RGBA", (MAP_W, MAP_H))
    k3 = np.ones((3, 3), np.uint8)
    for name, (x0, y0, x1, y1), to in PROPS:
        X0, Y0, X1, Y1 = x0 * 2 - ox, y0 * 2 - oy, x1 * 2 - ox, y1 * 2 - oy
        piece = old[Y0:Y1, X0:X1].copy()
        # thân vật = điểm không phải màu biển, không trắng (thân + nét mực), khối lớn nhất, lấp kín bên trong (buồm trắng nằm trong nét);
        # giữ thêm bọt trắng trong vòng 6 px quanh thân (bọt xa dính bờ cũ, nước vẽ cũ bỏ); mép mềm
        a = piece[..., :3].astype(np.int16)
        r, g, b = a[..., 0], a[..., 1], a[..., 2]
        mn, mx = a.min(2), a.max(2)
        sea = (b > 175) & (g > 130) & (r < 160) & ((b - r) > 60)
        white = (mn > 195) & (mx - mn < 50)
        core = cv2.morphologyEx((~sea & ~white & (piece[..., 3] > 100)).astype(np.uint8), cv2.MORPH_OPEN, k3, iterations=1)
        n, lab, st, _ = cv2.connectedComponentsWithStats(core, connectivity=8)
        if n > 1:
            core = (lab == 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))).astype(np.uint8)
        cs, _ = cv2.findContours(core, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        core = np.zeros(core.shape, np.uint8)
        cv2.drawContours(core, cs, -1, 1, thickness=cv2.FILLED)
        ring = cv2.dilate(core, np.ones((13, 13), np.uint8)) & white.astype(np.uint8)
        m = cv2.morphologyEx(((core | ring) * 255).astype(np.uint8), cv2.MORPH_CLOSE, k3, iterations=1)
        m = cv2.GaussianBlur(m, (3, 3), 0)
        piece[..., 3] = np.minimum(piece[..., 3], m)
        cx, cy = to if to else ((x0 + x1) / 2, (y0 + y1) / 2)
        can.alpha_composite(Image.fromarray(piece), (round(cx * 2 - piece.shape[1] / 2), round(cy * 2 - piece.shape[0] / 2)))
    return can


def main():
    backup()
    xep = json.load(open(os.path.join(HERE, "cat_v2", "xep.json"), encoding="utf-8"))
    sea = Image.open(os.path.join(ART, "sanh_bien.png")).convert("RGBA")
    world = Image.new("RGBA", (MAP_W, MAP_H))
    for y in range(0, MAP_H, sea.height):
        for x in range(0, MAP_W, sea.width):
            world.paste(sea, (x, y))
    islands = []
    for z in LAYER:
        p = xep[z]
        full = Image.new("RGBA", (MAP_W, MAP_H))
        if z == "thuy":
            full.alpha_composite(props_layer())
        full.alpha_composite(Image.open(os.path.join(HERE, "cat_v2", f"{z}_xep.png")).convert("RGBA"), (p["x"], p["y"]))
        x0, y0, x1, y1 = full.getbbox()
        spr = full.crop((x0, y0, x1, y1))
        spr.save(os.path.join(ART, f"sanh_dao_{z}.png"), optimize=True)
        world.alpha_composite(full)
        islands.append({"zone": z, "sprite": f"sanh_dao_{z}",
                        "rect": [round(x0 / MAP_W, 5), round(y0 / MAP_H, 5), round(x1 / MAP_W, 5), round(y1 / MAP_H, 5)]})
        print("đảo", z, spr.size, "tại", (x0, y0))
    world = world.convert("RGB")
    world.save(os.path.join(ART, "world_map.png"))
    # quầng sáng mốc: tranh gốc 1024 x 1536 lấy từ ảnh ghép
    fixsrc = world.resize((W1, H1), Image.LANCZOS).crop((0, TOP, W1, TOP + 1536))
    tach_dao.LANDMARKS.update(LANDMARKS)
    for e in islands:
        lg, lb = tach_dao.landmark_glow(fixsrc, e["zone"], TOP)
        if lg is not None:
            lg.save(os.path.join(ART, f"sanh_sang_{e['zone']}.png"), optimize=True)
            e["glow"] = f"sanh_sang_{e['zone']}"
            e["glowRect"] = [round(lb[0] / W1, 5), round(lb[1] / H1, 5), round(lb[2] / W1, 5), round(lb[3] / H1, 5)]
    # hub_map.json: chỉ thay "islands" (mây: may_mem_sanh.py --rieng --ghi)
    hp = os.path.join(ART, "hub_map.json")
    raw = open(hp, "rb").read()
    nl = "\r\n" if b"\r\n" in raw else "\n"
    hub = json.loads(raw.decode("utf-8"))
    hub["islands"] = islands
    hub["layered"] = True  # đảo rời chồng lớp (thứ tự "islands" = thứ tự vẽ)
    open(hp, "w", encoding="utf-8", newline=nl).write(json.dumps(hub, ensure_ascii=False, indent=1))
    # khoá world_map: items (ANIM), lights; nước chảy + easter egg do nuoc_dong.py thêm
    ap = os.path.join(ART, "island_anim.json")
    raw = open(ap, "rb").read()
    nl = "\r\n" if b"\r\n" in raw else "\n"
    anim = json.loads(raw.decode("utf-8"))
    P = lambda x, y: (round(x / W1, 4), round(y / H1, 4))
    items = []
    for k, (x, y), s, ex in ANIM:
        u, v = P(x, y)
        it = {"k": k, "x": u, "y": v, "s": round(s / W1, 4)}
        if ex:
            it.update(ex)
        items.append(it)
    wm = anim.setdefault("world_map", {})
    wm["items"] = items
    wm["rivers"] = []
    wm["lights"] = [{"k": k, "x": P(x, y)[0], "y": P(x, y)[1], "s": round(s / W1, 4)} for k, (x, y), s in LIGHTS]
    open(ap, "w", encoding="utf-8", newline=nl).write(json.dumps(anim, ensure_ascii=False, indent=1))
    print("đã ghi 5 ảnh đảo, world_map.png, hub_map.json (islands), island_anim.json (items, lights)")


if __name__ == "__main__":
    main()

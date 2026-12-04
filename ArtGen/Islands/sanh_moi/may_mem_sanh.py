# Mây mềm ở sảnh (người dùng 2026-11-28: "mây đang quá nhiều và outline quá đậm ... làm nó to hơn, ít mây đi, bỏ outline đậm, mềm mại
# hơn"; ảnh mẫu ArtGen/UI/may_mem/ref_may_mem.png, hình mây ArtGen/UI/may_mem/ve_may.py → Assets/03 Art/Islands/may_mem_1..4.png).
# Sinh lại hai khoá của hub_map.json, giữ nguyên các khoá khác (không dựng lại ảnh bản đồ, đảo):
#   ring            : mây vành rời trên biển (CloudRing): 506 đám ngang 200–300 px → ~130 đám ngang 380–470 px tranh gốc
#   realms[].clouds : mây che từng đảo (HubFog): lưới thưa hơn, đám to hơn, soát che kín vùng đảo (thiếu chỗ nào thì thêm đám ở đó)
# Mỗi đám: [u, v, w, lật, hình 0..3, tông]; tông 1 (lớp sau, trắng) / 0,955 / 0,91 (lớp trước, xám nhạt, vẽ sau) như ảnh mẫu.
# Mặt nạ đất tính y như build_sanh.py (tranh gốc + biển mở + bờ đảo vá). Ra thêm xem_may_mem.png (trước / sau, vẽ bằng hình mây thật).
# Sau --ghi chạy tiếp may_nhuong_dao.py --ghi (đám mây đảo khác đè lên đảo đã mở thì tan theo, người dùng 2026-12-04).
# Rồi trong Unity: menu "PokiClash/Prefab/Sảnh và đảo/Mây mềm: vành sảnh, Nhà, Casino, chuyến tàu".
# Chạy: py -3 -I may_mem_sanh.py [--ghi]   (không --ghi thì chỉ ghi tờ soi)
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_sanh as B  # noqa: E402
import tach_dao as T  # noqa: E402

ART = B.ART
ARTS = [f"may_mem_{i}" for i in range(1, 5)]
TONES = [(1.0, 0.45), (0.955, 0.35), (0.91, 0.20)]  # (tông, tỉ lệ)


def load_arts():
    ims = []
    for n in ARTS:
        p = os.path.join(ART, n + ".png")
        if not os.path.exists(p):
            p = os.path.join(B.ROOT, "ArtGen", "UI", "may_mem", "ra", n + ".png")
        ims.append(Image.open(p).convert("RGBA"))
    return ims


def pick_tone(rng):
    r = rng.random()
    acc = 0
    for t, w in TONES:
        acc += w
        if r < acc:
            return t
    return TONES[-1][0]


def ell_hits_rect(x, y, rx, ry, rect):
    x0, y0, x1, y1 = rect
    nx, ny = min(max(x, x0), x1), min(max(y, y0), y1)
    return ((nx - x) / rx) ** 2 + ((ny - y) / ry) ** 2 < 1


def ring_clouds(land, avoid, aspects, margin=480, seed=57, step=(196, 128)):
    """Mây vành: lưới so le thưa trên biển; tâm đám cách đất >= 0,40 bề ngang + 12 px (mép đám chỉ chạm nhẹ bờ như bản cũ);
    càng xa bờ càng dày; có cả lề ngoài ảnh. Không đè bến tàu (80% elip đám không chạm khung AVOID)."""
    H, W = land.shape
    big = np.zeros((H + 2 * margin, W + 2 * margin), bool)
    big[margin:margin + H, margin:margin + W] = land
    d = ndimage.distance_transform_edt(~big)
    rng = np.random.default_rng(seed)
    out = []
    row = 0
    for y in range(-margin, H + margin, step[1]):
        off = (row % 2) * step[0] / 2
        row += 1
        for x in range(-margin, W + margin, step[0]):
            jx, jy = x + off + rng.uniform(-40, 40), y + rng.uniform(-24, 24)
            art = int(rng.integers(len(aspects)))
            w = rng.uniform(380, 470)
            h = w * aspects[art]
            ix = int(np.clip(jx + margin, 0, W + 2 * margin - 1))
            iy = int(np.clip(jy + margin, 0, H + 2 * margin - 1))
            need = 0.40 * w + 12
            if d[iy, ix] < need:
                continue
            p = np.clip((d[iy, ix] - need) / 120, 0.55, 1)
            if rng.random() > p:
                continue
            if any(ell_hits_rect(jx, jy, 0.4 * w, 0.4 * h, r) for r in avoid):
                continue
            out.append([jx, jy, w, int(rng.random() < 0.5), art, pick_tone(rng)])
    return out


def fog_clouds(poly, avoid, aspects, shape, seed, step=(165, 108), mask=None):
    """Mây che một đảo: tâm trong vùng (cách mép vùng >= 0,18 bề ngang để mây không tràn sang đảo bên cạnh quá bản cũ), rồi soát che
    kín: điểm vùng nào chưa nằm trong 85% elip một đám thì thêm đám ở đó (tới khi kín hết, trừ khung bến tàu).
    mask (đảo rời, --rieng): vùng là phần nhìn thấy của đảo thay cho đa giác poly."""
    rng = np.random.default_rng(seed)
    H, W = shape
    pm = mask if mask is not None else T.poly_mask(poly, shape)
    dpoly = ndimage.distance_transform_edt(pm)
    if mask is not None:
        yy0, xx0 = np.nonzero(mask)
        xs, ys = [xx0.min(), xx0.max()], [yy0.min(), yy0.max()]
    else:
        xs = [p[0] for p in poly]
        ys = [p[1] for p in poly]
    out = []

    def ok_avoid(x, y, w, h):
        return not any(ell_hits_rect(x, y, 0.4 * w, 0.4 * h, r) for r in avoid)

    row = 0
    for y in range(int(min(ys)) - 20, int(max(ys)) + 40, step[1]):
        off = (row % 2) * step[0] / 2
        row += 1
        for x in range(int(min(xs)) - 30, int(max(xs)) + 40, step[0]):
            jx, jy = x + off + rng.uniform(-28, 28), y + rng.uniform(-18, 18)
            if mask is not None:
                if not mask[int(np.clip(jy, 0, H - 1)), int(np.clip(jx, 0, W - 1))]:
                    continue
            elif not B.inside(poly, jx, jy):
                continue
            art = int(rng.integers(len(aspects)))
            w = rng.uniform(340, 420)
            h = w * aspects[art]
            ix, iy = int(np.clip(jx, 0, W - 1)), int(np.clip(jy, 0, H - 1))
            if dpoly[iy, ix] < 0.12 * w:
                continue
            if not ok_avoid(jx, jy, w, h):
                continue
            out.append([jx, jy, w, int(rng.random() < 0.5), art, 1.0 if rng.random() < 0.6 else 0.955])
    # soát che kín (vùng trừ khung bến tàu)
    need = pm.copy()
    for x0, y0, x1, y1 in avoid:
        need[max(0, int(y0)):max(0, int(y1)), max(0, int(x0)):max(0, int(x1))] = False
    yy, xx = np.mgrid[0:H, 0:W]
    n_grid = len(out)
    miss = need
    for _ in range(60):
        cov = np.zeros(shape, bool)
        for x, y, w, f, a, t in out:
            h = w * aspects[a]
            rx, ry = 0.425 * w, 0.425 * h
            y0, y1 = int(max(0, y - ry)), int(min(H, y + ry + 1))
            x0, x1 = int(max(0, x - rx)), int(min(W, x + rx + 1))
            if y0 >= y1 or x0 >= x1:
                continue
            cov[y0:y1, x0:x1] |= ((xx[y0:y1, x0:x1] - x) / rx) ** 2 + ((yy[y0:y1, x0:x1] - y) / ry) ** 2 < 1
        miss = need & ~cov
        if miss.sum() < 30:
            break
        # thêm một đám ở điểm hở sâu nhất (xa mép chỗ hở nhất; tâm khối của cụm hở hình chữ U có thể nằm ngoài cụm, thêm mãi không kín)
        dm = ndimage.distance_transform_edt(miss)
        cy, cx = np.unravel_index(int(np.argmax(dm)), dm.shape)
        art = int(rng.integers(len(aspects)))
        w = rng.uniform(340, 400)
        out.append([float(cx), float(cy), w, int(rng.random() < 0.5), art, 1.0])
    print('  lưới', n_grid, 'thêm', len(out) - n_grid, 'còn hở', int(miss.sum()), 'px')
    return out


def order(cl):
    # vẽ: tông trắng (lớp sau) trước, xám (lớp trước) sau; cùng lớp thì trên xuống dưới
    return sorted(cl, key=lambda c: (-c[5], c[1]))


def draw(prev, cl, arts, alpha=255):
    for x, y, w, f, a, t in cl:
        im = arts[a]
        im = im.resize((max(2, int(w)), max(2, int(w * im.height / im.width))), Image.LANCZOS)
        if f:
            im = im.transpose(Image.FLIP_LEFT_RIGHT)
        arr = np.asarray(im, np.float32).copy()
        arr[..., :3] *= t
        if alpha < 255:
            arr[..., 3] *= alpha / 255
        im = Image.fromarray(arr.clip(0, 255).astype(np.uint8), "RGBA")
        x0, y0 = int(x - im.width / 2), int(y - im.height / 2)
        sx0, sy0 = max(0, -x0), max(0, -y0)
        sx1, sy1 = min(im.width, prev.width - x0), min(im.height, prev.height - y0)
        if sx0 < sx1 and sy0 < sy1:
            prev.alpha_composite(im.crop((sx0, sy0, sx1, sy1)), (x0 + sx0, y0 + sy0))


def rieng_masks(data, W, H):
    """Đảo rời chồng lớp (dao_rieng/dua_vao_sanh.py): phần nhìn thấy của từng đảo ở cỡ ảnh nới W x H (đảo sau trong "islands" đè đảo
    trước). Trả (đất = hợp mọi đảo kể cả vật trên biển, {hệ: khối nhìn thấy lớn nhất của đảo})."""
    alphas = []
    for isl in data["islands"]:
        u0, v0, u1, v1 = isl["rect"]
        a = Image.open(os.path.join(ART, isl["sprite"] + ".png")).convert("RGBA").getchannel("A")
        x0, y0, x1, y1 = round(u0 * W), round(v0 * H), round(u1 * W), round(v1 * H)
        m = np.zeros((H, W), bool)
        m[y0:y1, x0:x1] = np.asarray(a.resize((x1 - x0, y1 - y0), Image.BILINEAR)) > 128
        alphas.append((isl["zone"], m))
    land = np.zeros((H, W), bool)
    vis = {}
    for i, (zone, m) in enumerate(alphas):
        later = np.zeros((H, W), bool)
        for _, m2 in alphas[i + 1:]:
            later |= m2
        v = m & ~later
        lab, n = ndimage.label(v)
        if n:
            sizes = ndimage.sum(v, lab, range(1, n + 1))
            v = lab == (int(np.argmax(sizes)) + 1)
        vis[zone] = v
        land |= m
    return land, vis


def main():
    ghi = "--ghi" in sys.argv
    arts = load_arts()
    aspects = [im.height / im.width for im in arts]
    path = os.path.join(ART, "hub_map.json")
    data = json.load(open(path, encoding="utf-8"))
    avoid = [(x0, y0 + B.TOP, x1, y1 + B.TOP) for x0, y0, x1, y1 in B.AVOID]
    if "--rieng" in sys.argv or data.get("layered"):
        # đảo rời (2026-11-29): đất, vùng mây che lấy từ ảnh đảo trong hub_map.json, ảnh soi là world_map.png thu nửa
        W, H = data["img"]
        src = Image.open(os.path.join(ART, "world_map.png")).convert("RGB").resize((W, H), Image.LANCZOS)
        land, vis = rieng_masks(data, W, H)
        realm_src = [(r["zone"], None, vis.get(r["zone"])) for r in data["realms"]]
    else:
        src0 = Image.open(B.SRC).convert("RGB")
        src, fill = B.open_sea(src0)
        fix = os.path.join(HERE, "bo_dao", "sua_bo_dao_1.png")
        if os.path.exists(fix):
            src.paste(Image.open(fix).convert("RGB").resize((src0.width, src0.height), Image.LANCZOS), (0, B.TOP))
        W, H = src.size
        land = T.land_mask(src)
        realm_src = [(zone, [(p[0], p[1] + B.TOP) for p in poly], None) for zone, at, poly in B.REALMS]
    ring = order(ring_clouds(land, avoid, aspects))
    realms = []
    for i, (zone, polys, mask) in enumerate(realm_src):
        if polys is None and mask is None:
            continue
        cl = order(fog_clouds(polys, avoid, aspects, land.shape, 31 + i, mask=mask))
        realms.append((zone, cl))
        print(zone, len(cl), "đám mây che")
    print("mây vành", len(ring), "đám")

    old_ring = data.get("ring", [])
    # tờ soi: trái bản cũ (hình mây cũ), phải bản mới; trên: chỉ vành, dưới: vành + mây che
    pad = 240
    base = Image.new("RGBA", (W + 2 * pad, H + 2 * pad), (126, 200, 222, 255))
    base.paste(src.convert("RGBA"), (pad, pad))
    old_art = Image.open(os.path.join(ART, "land_thuy_may_2.png")).convert("RGBA")
    old = base.copy()
    draw(old, [[u * W + pad, v * H + pad, w * W, f, 0, 1.0] for u, v, w, f, *_ in old_ring], [old_art])
    for r in data["realms"]:
        draw(old, [[c[0] * W + pad, c[1] * H + pad, c[2] * W, c[3], 0, 1.0] for c in r["clouds"]], [old_art], 150)
    new = base.copy()
    draw(new, [[x + pad, y + pad, w, f, a, t] for x, y, w, f, a, t in ring], arts)
    for zone, cl in realms:
        draw(new, [[x + pad, y + pad, w, f, a, t] for x, y, w, f, a, t in cl], arts, 150)
    sheet = Image.new("RGB", (old.width * 2 + 30, old.height), (255, 255, 255))
    sheet.paste(old.convert("RGB"), (0, 0))
    sheet.paste(new.convert("RGB"), (old.width + 30, 0))
    sheet = sheet.resize((sheet.width // 2, sheet.height // 2), Image.LANCZOS)
    sheet.save(os.path.join(HERE, "xem_may_mem.png"))
    # mây che đủ đặc (không trong suốt) để soát chỗ hở
    full = base.copy()
    for zone, cl in realms:
        draw(full, [[x + pad, y + pad, w, f, a, t] for x, y, w, f, a, t in cl], arts)
    full.convert("RGB").resize((full.width // 2, full.height // 2), Image.LANCZOS).save(os.path.join(HERE, "xem_may_mem_che.png"))

    if ghi:
        def enc(c):
            x, y, w, f, a, t = c
            return [round(x / W, 4), round(y / H, 4), round(w / W, 4), int(f), int(a), round(float(t), 3)]
        data["cloud"] = ARTS[0]
        data["cloudArt"] = ARTS
        data["ring"] = [enc(c) for c in ring]
        by = dict(realms)
        for r in data["realms"]:
            if r["zone"] in by:
                r["clouds"] = [enc(c) for c in by[r["zone"]]]
                r.pop("yield", None)  # chỉ số đám đổi: tính lại bằng may_nhuong_dao.py --ghi
        raw = open(path, "rb").read()
        nl = "\r\n" if b"\r\n" in raw else "\n"
        open(path, "w", encoding="utf-8", newline=nl).write(json.dumps(data, ensure_ascii=False, indent=1))
        print("đã ghi", path)
        print("mây che đổi: chạy tiếp may_nhuong_dao.py --ghi (mây đảo khác nhường đảo đã mở)")


if __name__ == "__main__":
    main()

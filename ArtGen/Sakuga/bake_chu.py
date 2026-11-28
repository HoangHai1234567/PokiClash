# Tô chữ tượng thanh theo đúng cách repo sakuga-vfx (core.js bake()): bóng chữ đen -> viền dày 3,5 % bề ngang chữ + ruột màu.
#   mặc định: ruột tím than #1d1a4a, viền trắng | hollow: ruột trắng, viền tím than | dotted: ruột chấm lưới tím than trên trắng
#   (chấm bán kính 5,2, lưới 22 x 44 + chấm giữa, tính theo chữ rộng 520 như repo) | whoosh: ruột #5a4fd8 viền trắng (thanh trượt)
# Đầu vào: gen/chu_den_v2.png (tờ 3 x 2 bóng đen, Magnific). Đầu ra: Assets/03 Art/Kit/Resources/Sakuga/chu_*.png (rộng ~448).
# Kèm: khung công tắc của repo (toggle/frames.webp, MIT) thay chữ カチッ! bằng CLICK! hồng viền tím than ->
#   Assets/03 Art/Baked/Sakuga/cong_tac_khung.png (43 khung 300 x 325, 8 cột).
# py -3 -I bake_chu.py <đường dẫn repo sakuga-vfx>
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT_WORDS = os.path.join(PROJ, "Assets", "03 Art", "Kit", "Resources", "Sakuga")
OUT_FRAMES = os.path.join(PROJ, "Assets", "03 Art", "Baked", "Sakuga")
NAVY = (0x1d, 0x1a, 0x4a)
WHITE = (255, 255, 255)
VIOLET = (0x5a, 0x4f, 0xd8)
ORDER = ["bam", "click", "pop", "whoosh", "skid", "rumble"]  # theo ô: hàng 1 trái → phải, hàng 2
STYLE = {"bam": "default", "click": "hollow", "pop": "hollow", "whoosh": "violet", "skid": "dotted", "rumble": "default"}
FINAL_W = 448


def words(sheet):
    a = np.array(Image.open(sheet).convert("RGBA")).astype(np.float32)
    alpha = a[..., 3] / 255.0 * (1 - a[..., :3].mean(axis=2) / 255.0 * 0.0)
    h, w = alpha.shape
    lab, n = ndimage.label(ndimage.binary_dilation(alpha > 0.5, iterations=4))
    cells = {}
    for k, sl in enumerate(ndimage.find_objects(lab)):
        m = lab[sl] == k + 1
        if m.sum() < 30:
            continue
        cy = (sl[0].start + sl[0].stop) / 2
        cx = (sl[1].start + sl[1].stop) / 2
        cell = int(cy // (h / 2)) * 3 + int(cx // (w / 3))
        cells.setdefault(cell, []).append(k + 1)
    out = {}
    for cell, ids in cells.items():
        m = np.isin(lab, ids)
        al = np.where(m, alpha, 0)
        ys, xs = np.nonzero(al > 0.02)
        out[ORDER[cell]] = al[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    return out


def bake(al, fill, edge, e_frac=0.035, dotted=False):
    """al: độ phủ bóng chữ (0..1). Trả RGBA: viền (giãn e) màu edge, ruột màu fill (hoặc chấm lưới)."""
    W = al.shape[1]
    e = W * e_frac
    pad = int(e + 6)
    al = np.pad(al, pad)
    h, w = al.shape
    d = ndimage.distance_transform_edt(al < 0.5)
    edge_a = np.clip(e + 0.5 - d, 0, 1)
    edge_a = np.maximum(edge_a, al)
    rgb = np.zeros((h, w, 3), np.float32)
    rgb[:] = edge
    if dotted:
        s = W / 520.0  # lưới chấm của repo tính theo chữ rộng 520
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        px, py = (xx / s) % 22, (yy / s) % 44
        dist = np.full((h, w), 1e9, np.float32)
        for cx, cy in [(0, 0), (22, 0), (0, 44), (22, 44), (11, 22)]:
            dist = np.minimum(dist, np.hypot(px - cx, py - cy))
        dot = np.clip(5.2 + 0.5 - dist * 1.0, 0, 1)[..., None]
        fill_rgb = np.array(WHITE, np.float32) * (1 - dot) + np.array(edge, np.float32) * dot
    else:
        fill_rgb = np.array(fill, np.float32)
    k = al[..., None]
    rgb = rgb * (1 - k) + fill_rgb * k
    return np.dstack([rgb, edge_a * 255]).clip(0, 255).astype(np.uint8)


def save_word(name, rgba, width=FINAL_W):
    im = Image.fromarray(rgba, "RGBA")
    s = width / im.width
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    os.makedirs(OUT_WORDS, exist_ok=True)
    p = os.path.join(OUT_WORDS, "chu_%s.png" % name)
    im.save(p)
    return im.size


def toggle_frames(repo, click_al):
    """khung công tắc của repo, thay chữ カチッ! (mảng có màu hồng ở nửa trên, khung 19–30) bằng CLICK! cùng chỗ, cùng cỡ"""
    src = Image.open(os.path.join(repo, "toggle", "frames.webp")).convert("RGBA")
    sh = np.array(src).astype(np.float32)
    FW, FH, C, N = 300, 325, 8, 43
    # màu chữ vẽ sẵn: lấy trung vị điểm hồng của khung 22
    f22 = sh[(22 // C) * FH:(22 // C + 1) * FH, (22 % C) * FW:(22 % C + 1) * FW]
    r, g, b, a = [f22[..., i] for i in range(4)]
    pinkm = (a > 200) & (r > 200) & (g < 140) & (b > 110) & (b < 220)
    pinkm[140:] = False
    pink = tuple(int(v) for v in np.median(f22[..., :3][pinkm], axis=0))
    word = bake(click_al, pink, NAVY, e_frac=0.03)
    wim = Image.fromarray(word, "RGBA")
    log = []
    for i in range(19, 31):
        y0, x0 = (i // C) * FH, (i % C) * FW
        f = sh[y0:y0 + FH, x0:x0 + FW]
        r, g, b, a = [f[..., k] for k in range(4)]
        pk = (a > 100) & (r > 200) & (g < 140) & (b > 110) & (b < 220)
        lab, n = ndimage.label(a > 20)
        rm = np.zeros_like(pk)
        for k, sl in enumerate(ndimage.find_objects(lab)):
            if sl is None or sl[0].start > 150:
                continue  # nêm hồng ở đầu rãnh (y > 175) giữ nguyên
            m = lab[sl] == k + 1
            if (pk[sl] & m).any():
                rm[sl] |= m
        if not rm.any():
            continue
        ys, xs = np.nonzero(rm)
        bx0, bx1, by0, by1 = xs.min(), xs.max(), ys.min(), ys.max()
        clear = ndimage.binary_dilation(rm, iterations=2)
        clear[160:] = False
        f[clear] = 0
        # dán CLICK!: cao bằng chữ cũ, tâm trùng tâm chữ cũ, không rộng quá 1,5 lần chữ cũ
        hh = by1 - by0 + 1
        s = hh * 0.92 / wim.height
        s = min(s, (bx1 - bx0 + 1) * 1.5 / wim.width)
        ww = max(1, round(wim.width * s))
        hw = max(1, round(wim.height * s))
        wi = wim.resize((ww, hw), Image.LANCZOS)
        fim = Image.fromarray(f.clip(0, 255).astype(np.uint8), "RGBA")
        cx, cy = (bx0 + bx1) / 2, (by0 + by1) / 2
        fim.alpha_composite(wi, (int(round(cx - ww / 2)), int(round(cy - hw / 2))))
        sh[y0:y0 + FH, x0:x0 + FW] = np.array(fim).astype(np.float32)
        log.append((i, int(bx0), int(bx1), int(by0), int(by1), ww, hw))
    os.makedirs(OUT_FRAMES, exist_ok=True)
    p = os.path.join(OUT_FRAMES, "cong_tac_khung.png")
    Image.fromarray(sh.clip(0, 255).astype(np.uint8), "RGBA").save(p)
    return pink, log


def main():
    repo = sys.argv[1]
    al = words(os.path.join(HERE, "gen", "chu_den_v2.png"))
    for name in ORDER:
        st = STYLE[name]
        if st == "default":
            rgba = bake(al[name], NAVY, WHITE)
        elif st == "hollow":
            rgba = bake(al[name], WHITE, NAVY)
        elif st == "violet":
            rgba = bake(al[name], VIOLET, WHITE)
        else:
            rgba = bake(al[name], WHITE, NAVY, dotted=True)
        print(name, st, save_word(name, rgba))
    pink, log = toggle_frames(repo, al["click"])
    print("hong", pink)
    for l in log:
        print("khung %d: chu cu x%d-%d y%d-%d -> CLICK %dx%d" % l)


if __name__ == "__main__":
    main()

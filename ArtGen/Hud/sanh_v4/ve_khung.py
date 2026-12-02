# -*- coding: utf-8 -*-
"""Sprite khung cho UI sảnh bản 4 (Assets/03 Art/Hud/v4):
- nen_bo.png: lòng ô bo góc trắng có vân chì sáp nhẹ (cùng hình bo góc với Shop/v3/o_san_nen), game tô màu bằng Image.color: ô sảnh
  đơn giản (bản cũ o_san_nen có tia + caro + dải tối, người dùng chê rối 2026-12-02). Cũng làm mặt nạ bo góc của banner (cắt 9 phần).
- khung_bo.png: bản sao viền trắng giấy + nét mực của ô sảnh (Shop/v3/o_san_vien) để cắt 9 phần riêng cho banner (menu ô sảnh đặt lại
  border của o_san_vien về 0 nên không dùng chung).
    py -3 -I ArtGen/Hud/sanh_v4/ve_khung.py
"""
import os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
V3 = os.path.join(PROJ, "Assets", "03 Art", "Shop", "v3")
OUT = os.path.join(PROJ, "Assets", "03 Art", "Hud", "v4")
os.makedirs(OUT, exist_ok=True)
random.seed(7)
nen = Image.open(os.path.join(V3, "o_san_nen.png")).convert("RGBA")
alpha = nen.getchannel("A")
W, H = nen.size
tex = Image.new("L", (W, H), 252)
d = ImageDraw.Draw(tex)
for _ in range(900):  # nét sáp chéo mảnh
    x, y = random.uniform(-40, W), random.uniform(-40, H)
    L = random.uniform(10, 34)
    v = random.randint(228, 246)
    d.line((x, y, x + L * 0.82, y - L * 0.57), fill=v, width=random.choice((1, 2)))
tex = tex.filter(ImageFilter.GaussianBlur(0.4))
out = Image.merge("RGBA", (tex, tex, tex, alpha))
out.save(os.path.join(OUT, "nen_bo.png"))
Image.open(os.path.join(V3, "o_san_vien.png")).save(os.path.join(OUT, "khung_bo.png"))
print("ok", W, H)


# khung banner bản 2 (người dùng 2026-12-02: "banner họ lúc nào cũng có outline dày ... vót tròn góc nhưng cho dày hơn, dài hơn"):
# viền mực nâu dày + dải giấy kem + nét mực mảnh trong, bo tròn; vẽ 4 lần to rồi thu nhỏ cho mượt, nét hơi rung tay. Cắt 9 phần (border 64).
# mat_day.png: mặt nạ cùng hình lòng khung (ảnh banner nằm trong).
def khung_day():
    S, R, K = 256, 60, 4  # cạnh, bán kính góc (px ở cỡ cuối), hệ số vẽ to
    big = S * K
    ink = (58, 42, 30, 255)
    paper = (255, 248, 232, 255)
    def rr(img, inset, rad, fill):
        d = ImageDraw.Draw(img)
        d.rounded_rectangle((inset, inset, big - 1 - inset, big - 1 - inset), radius=rad, fill=fill)
    frame = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    rr(frame, 0, R * K, ink)                 # viền mực ngoài dày
    rr(frame, 13 * K, (R - 13) * K, paper)   # dải giấy
    rr(frame, 21 * K, (R - 21) * K, ink)     # nét mực trong mảnh
    hole = Image.new("L", (big, big), 0)
    ImageDraw.Draw(hole).rounded_rectangle((25 * K, 25 * K, big - 1 - 25 * K, big - 1 - 25 * K), radius=(R - 25) * K, fill=255)
    a = np.asarray(frame.getchannel("A")).copy()
    a[np.asarray(hole) > 0] = 0
    frame.putalpha(Image.fromarray(a))
    # rung tay: dời nhẹ từng hàng theo nhiễu mượt (chỉ ở mép), rồi thu nhỏ
    frame = frame.resize((S, S), Image.LANCZOS)
    frame.save(os.path.join(OUT, "khung_day.png"))
    mask = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    ImageDraw.Draw(mask).rounded_rectangle((20 * K, 20 * K, big - 1 - 20 * K, big - 1 - 20 * K), radius=(R - 20) * K, fill=(255, 255, 255, 255))
    mask.resize((S, S), Image.LANCZOS).save(os.path.join(OUT, "mat_day.png"))
    print("khung_day, mat_day", S)


khung_day()


# khung banner bản 3 (người dùng 2026-12-02 khoanh đỏ trên ảnh sảnh: "làm theo shape tôi tô đỏ"): HÌNH THANG như ruy băng banner của họ:
# trái tràn mép màn, cạnh trên ngang, CẠNH PHẢI XIÊN chéo xuống về trái (đo trên nét đỏ: lệch ngang ~0,89 lần chiều cao), cạnh dưới ngắn
# hơn, các góc vót tròn; viền mực dày + dải giấy + nét mực mảnh. Tỉ lệ 3,4:1 (680 x 200 ở sảnh, 1020 x 300 ở hồ sơ, 920 x 271 ở bảng
# chọn): một ảnh 1360 x 400 phóng đều, không cắt 9 phần (cạnh xiên không giãn được).
def khung_xien():
    W, H = 1360, 400
    slant = 0.89
    ink1, paper, ink2 = 24, 14, 6  # dày viền mực ngoài, dải giấy, nét mực trong (px ở cỡ 1360)
    R = 34  # bán kính vót góc
    m = 3
    poly = np.array([(m, m), (W - m, m), (W - m - slant * (H - 2 * m), H - m), (m, H - m)], dtype=np.float64)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float64) + 0.5

    def inset(P, d):
        # đa giác lồi (chiều kim đồng hồ trong hệ y xuống): dời mỗi cạnh vào trong d rồi giao các cạnh kề
        n = len(P)
        lines = []
        for i in range(n):
            a, b = P[i], P[(i + 1) % n]
            e = b - a
            nrm = np.array([-e[1], e[0]]) / np.hypot(*e)  # pháp tuyến trong (y xuống, đi chiều kim đồng hồ)
            lines.append((a + nrm * d, e))
        out = []
        for i in range(n):
            (p1, d1), (p2, d2) = lines[i - 1], lines[i]
            A = np.array([d1, -d2]).T
            t = np.linalg.solve(A, p2 - p1)
            out.append(p1 + d1 * t[0])
        return np.array(out)

    def sdist(P):
        # khoảng cách có dấu tới đa giác lồi (âm bên trong)
        n = len(P)
        inside = np.ones_like(xx, dtype=bool)
        dmin = np.full_like(xx, 1e9)
        for i in range(n):
            a, b = P[i], P[(i + 1) % n]
            e = b - a
            L2 = e @ e
            t = np.clip(((xx - a[0]) * e[0] + (yy - a[1]) * e[1]) / L2, 0, 1)
            px, py = a[0] + t * e[0], a[1] + t * e[1]
            dmin = np.minimum(dmin, np.hypot(xx - px, yy - py))
            cross = e[0] * (yy - a[1]) - e[1] * (xx - a[0])
            inside &= cross >= 0
        return np.where(inside, -dmin, dmin)

    core = inset(poly, R)
    d = sdist(core) - R  # khoảng cách có dấu tới hình thang vót góc bán kính R
    # rung tay nhẹ: nhiễu mượt ±1 px
    rng = np.random.default_rng(5)
    noise = Image.fromarray((rng.random((H // 40 + 2, W // 40 + 2)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)
    d = d + (np.asarray(noise, np.float64) / 255 - 0.5) * 2.0

    def band(lo, hi):
        # độ phủ mịn của dải lo < -d <= hi (khử răng cưa 1 px)
        x = -d
        return np.clip(x - lo + 0.5, 0, 1) * np.clip(hi - x + 0.5, 0, 1)

    a_ink1 = band(0, ink1)
    a_paper = band(ink1, ink1 + paper)
    a_ink2 = band(ink1 + paper, ink1 + paper + ink2)
    img = np.zeros((H, W, 4), np.float64)
    for a, col in ((a_ink1, (58, 42, 30)), (a_paper, (255, 248, 232)), (a_ink2, (58, 42, 30))):
        for c in range(3):
            img[..., c] += a * col[c]
        img[..., 3] += a
    rgb = img[..., :3] / np.maximum(img[..., 3:4], 1e-6)
    out = np.dstack([rgb, np.clip(img[..., 3], 0, 1) * 255]).astype(np.uint8)
    Image.fromarray(out, "RGBA").save(os.path.join(OUT, "khung_xien.png"))
    hole = np.clip(-d - (ink1 + paper + ink2) + 3 + 0.5, 0, 1)  # mặt nạ lòng: lấn dưới nét mực trong 3 px
    Image.fromarray(np.dstack([np.full((H, W, 3), 255), hole * 255]).astype(np.uint8), "RGBA").save(os.path.join(OUT, "mat_xien.png"))
    print("khung_xien, mat_xien", W, H)



def duoi_xien():
    """dải tên dưới banner (người dùng 2026-12-02 tô đỏ): mảng đen mờ nối liền mép dưới khung xiên, mép phải nối tiếp đường chéo của
    khung, vót tròn góc dưới phải; mép trái / trên tràn ra ngoài ảnh (mép trên nằm dưới viền khung). Cùng tỉ lệ khung (1360 ngang):
    đỉnh ảnh ở y = Y0 của khung, ảnh trắng có alpha, game tô màu."""
    W, H, slant, m = 1360, 400, 0.89, 3
    Y0, HS, R = 368, 160, 30
    yy, xx = np.mgrid[0:HS, 0:W].astype(np.float64) + 0.5

    def xs(y):  # mép phải khung xiên ở độ cao y (hệ ảnh dải)
        return (W - m) - slant * (y + Y0 - m)

    B = HS - 3
    poly = np.array([(-80, -80), (xs(-80), -80), (xs(B), B), (-80, B)], dtype=np.float64)

    def inset(P, d):
        n = len(P)
        lines = []
        for i in range(n):
            a, b = P[i], P[(i + 1) % n]
            e = b - a
            nrm = np.array([-e[1], e[0]]) / np.hypot(*e)
            lines.append((a + nrm * d, e))
        out = []
        for i in range(n):
            (p1, d1), (p2, d2) = lines[i - 1], lines[i]
            t_ = np.linalg.solve(np.array([d1, -d2]).T, p2 - p1)
            out.append(p1 + d1 * t_[0])
        return np.array(out)

    def sdist(P):
        n = len(P)
        inside = np.ones_like(xx, dtype=bool)
        dmin = np.full_like(xx, 1e9)
        for i in range(n):
            a, b = P[i], P[(i + 1) % n]
            e = b - a
            tt = np.clip(((xx - a[0]) * e[0] + (yy - a[1]) * e[1]) / (e @ e), 0, 1)
            dmin = np.minimum(dmin, np.hypot(xx - (a[0] + tt * e[0]), yy - (a[1] + tt * e[1])))
            inside &= e[0] * (yy - a[1]) - e[1] * (xx - a[0]) >= 0
        return np.where(inside, -dmin, dmin)

    d = sdist(inset(poly, R)) - R
    a = np.clip(-d + 0.5, 0, 1)
    Image.fromarray(np.dstack([np.full((HS, W, 3), 255), a * 255]).astype(np.uint8), "RGBA").save(os.path.join(OUT, "duoi_xien.png"))
    print("duoi_xien", W, HS, "y0", Y0)


khung_xien()
duoi_xien()

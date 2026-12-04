# -*- coding: utf-8 -*-
# Nền lều Đêm Bài (bj) / Vòng Xoay (rl) bản 2: vải lều một màu trơn, mờ nhẹ (người dùng 2026-12-04: "background blackjack và roulette
# đang rõ quá, nên làm đơn sắc và mờ đi chút như slotmachine"; cách làm như ArtGen/Casino/may_qua/leu/nen_v2/lam_mo.py).
# - Ảnh vào: d3/nen_v2/tai_ve/nen_leu_bai_tron_mg.png, d4/nen_v2/tai_ve/nen_leu_xoay_tron_mg.png (Magnific GPT 2.6 9:16, prompt ở
#   d3|d4/nen_v2/prompt_magnific.txt).
# - Lớp bàn bj_ban.png / rl_ban.png (vành + khay + nỉ, cắt từ nền CŨ, đè hông Lão Mực) giữ nguyên, nên ảnh mới phải khớp mép bàn cũ:
#   đo độ lệch (dx, dy) giữa ảnh mới và ảnh cũ quanh khay chip bằng tương quan pha, dời ảnh mới cho trùng rồi mới làm mờ.
# - Làm mờ theo chiều sâu như Máy Quả: phía trên (vải lều, đèn lồng) --mo px, quanh mép bàn trở xuống --mo_duoi px; nhạt màu --nhat.
# - Ghi d3|d4/nen_v2/nen_2k.jpg (chưa mờ), nen_2k_mo.jpg và Assets/03 Art/Casino/Leu/bj_nen.jpg | rl_nen.jpg (giữ .meta, giữ guid).
#   Lần đầu chạy chép nền đang dùng ra d3|d4/nen_v2/nen_cu.jpg để so / trả lại.
# Chạy: py -3 -I lam_mo_nen.py bj|rl [--mo 3.4] [--mo_duoi 1.4] [--nhat 0.1] [--thu] [--xem]   (--thu: chỉ đo, in; --xem: ghi nen_v2/*.jpg, chưa ghi Assets)
import os, shutil, sys
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
LEU = os.path.join(PROJECT, "Assets", "03 Art", "Casino", "Leu")
W, H = 1144, 2048
# rim: hàng mép trên vành bàn ở giữa (ảnh 2k, đo tay trong tach_lop.json); vùng đo lệch: quanh khay chip
TENTS = {
    "bj": dict(dir="d3", src="nen_leu_bai_tron_mg.png", out="bj_nen.jpg", rim=849, box=(250, 700, 900, 1000)),
    "rl": dict(dir="d4", src="nen_leu_xoay_tron_mg.png", out="rl_nen.jpg", rim=684, box=(250, 560, 900, 860)),
}


def arg(name, default):
    if name in sys.argv:
        return float(sys.argv[sys.argv.index(name) + 1])
    return default


def gray(im, box):
    a = np.asarray(im.convert("L").crop(box)).astype(np.float32)
    a = a - a.mean()
    # cửa sổ Hann cho đỡ nhiễu mép
    wy, wx = np.hanning(a.shape[0])[:, None], np.hanning(a.shape[1])[None, :]
    return a * wy * wx


def shift_of(old, new, box):
    """(dx, dy) cần dời ảnh mới để trùng ảnh cũ trong vùng box (tương quan pha, chính xác tới 1 px)."""
    a, b = gray(old, box), gray(new, box)
    F = np.fft.fft2(a) * np.conj(np.fft.fft2(b))
    r = np.fft.ifft2(F / (np.abs(F) + 1e-6)).real
    dy, dx = np.unravel_index(np.argmax(r), r.shape)
    if dy > a.shape[0] // 2:
        dy -= a.shape[0]
    if dx > a.shape[1] // 2:
        dx -= a.shape[1]
    return int(dx), int(dy), float(r.max())


def main():
    key = next((a for a in sys.argv[1:] if a in TENTS), None)
    if not key:
        raise SystemExit("cần bj hoặc rl")
    t = TENTS[key]
    d = os.path.join(HERE, t["dir"], "nen_v2")
    out = os.path.join(LEU, t["out"])
    cu = os.path.join(d, "nen_cu.jpg")
    if not os.path.exists(cu):
        shutil.copyfile(out, cu)
        print("đã cất nền cũ:", cu)
    old = Image.open(cu).convert("RGB")
    assert old.size == (W, H), old.size
    big = Image.open(os.path.join(d, "tai_ve", t["src"])).convert("RGB").resize((W, H), Image.LANCZOS)
    dx, dy, peak = shift_of(old, big, t["box"])
    print("%s: lệch ảnh mới so với cũ quanh khay chip: dx %d, dy %d (độ tin %.3f)" % (key, dx, dy, peak))
    if dx or dy:
        # dời ảnh mới; phần hở ở mép lấy theo hàng / cột sát nó
        a = np.asarray(big)
        a = np.roll(a, (dy, dx), axis=(0, 1))
        if dy > 0:
            a[:dy] = a[dy]
        elif dy < 0:
            a[dy:] = a[dy - 1]
        if dx > 0:
            a[:, :dx] = a[:, dx:dx + 1]
        elif dx < 0:
            a[:, dx:] = a[:, dx - 1:dx]
        big = Image.fromarray(a)
        dx2, dy2, _ = shift_of(old, big, t["box"])
        print("   sau khi dời: dx %d, dy %d" % (dx2, dy2))
    if "--thu" in sys.argv:
        return
    big.save(os.path.join(d, "nen_2k.jpg"), quality=94)
    mo, mo_duoi, nhat = arg("--mo", 3.4), arg("--mo_duoi", 1.4), arg("--nhat", 0.1)
    top = big.filter(ImageFilter.GaussianBlur(mo))
    bot = big.filter(ImageFilter.GaussianBlur(mo_duoi))
    y = np.linspace(0, 1, H)[:, None, None]
    c = t["rim"] / H
    k = np.clip((y - (c - 0.06)) / 0.12, 0, 1)
    k = k * k * (3 - 2 * k)
    o = np.asarray(top).astype(np.float32) * (1 - k) + np.asarray(bot).astype(np.float32) * k
    img = ImageEnhance.Color(Image.fromarray(o.clip(0, 255).astype(np.uint8))).enhance(1 - nhat)
    img.save(os.path.join(d, "nen_2k_mo.jpg"), quality=94)
    if "--xem" in sys.argv:   # chỉ ghi nen_v2/*.jpg để soi, chưa ghi Assets
        return
    img.save(out, quality=92)
    print("đã ghi", out)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()

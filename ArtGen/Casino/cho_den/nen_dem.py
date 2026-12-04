# Nền Chợ đen bản đêm (người dùng 2026-12-04: "thiết kế lại chợ đen tối màu thôi, xem shop hiện tại, phải ra đúng chất chợ đen").
# Lấy nền ngày Assets/03 Art/Casino/Cho/cho_nen.jpg, nhân màu chàm tối cho cả cảnh, giữ đèn lồng vàng sáng (mặt nạ theo sắc vàng, độ bão hoà,
# độ sáng) và thêm quầng ấm mềm quanh đèn; giữa vách ván (sau kệ hàng) tối thêm cho thẻ hàng nổi. Ra Assets/03 Art/Casino/Cho/cho_nen_dem.jpg
# (cùng cỡ 1152 x 2048; ArtImporter nhận theo tiền tố "/Casino/Cho/cho_nen").
# Chạy: py -3 -I nen_dem.py
import os, sys
import numpy as np
from PIL import Image, ImageFilter
sys.stdout.reconfigure(encoding="utf-8")

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.normpath(os.path.join(HERE, "..", "..", "..", "Assets", "03 Art", "Casino", "Cho"))
SRC = os.path.join(ART, "cho_nen.jpg")
DST = os.path.join(ART, "cho_nen_dem.jpg")

TINT = np.array([0.40, 0.34, 0.56])      # chàm tối (nhân)
GLOW = np.array([1.0, 0.72, 0.30])       # quầng đèn ấm (cộng)

im = Image.open(SRC).convert("RGB")
a = np.asarray(im).astype(np.float32) / 255.0
h, w, _ = a.shape

# mặt nạ đèn lồng: vàng (sắc 38..62 độ), bão hoà, sáng
hsv = np.asarray(im.convert("HSV")).astype(np.float32) / 255.0
hue, sat, val = hsv[..., 0] * 360, hsv[..., 1], hsv[..., 2]
lamp = ((hue > 38) & (hue < 64) & (sat > 0.42) & (val > 0.74)).astype(np.float32)
lamp_img = Image.fromarray((lamp * 255).astype(np.uint8))
# mở hình (co rồi nở): bỏ đốm vàng lẻ của vân chì trên thùng gỗ, kệ; chỉ giữ mảng liền (đèn, chìa khoá, quả cầu treo)
lamp_img = lamp_img.filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.MinFilter(7)).filter(ImageFilter.MaxFilter(11))
lamp_soft = np.asarray(lamp_img.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(3))).astype(np.float32) / 255.0
halo = np.asarray(lamp_img.filter(ImageFilter.GaussianBlur(38))).astype(np.float32) / 255.0
halo = np.clip(halo * 2.2, 0, 1)

dark = a * TINT
# giữa vách ván tối thêm (elip mềm quanh tâm ngang, phần thân kệ)
yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
cx, cy = w * 0.5, h * 0.52
r = np.sqrt(((xx - cx) / (w * 0.42)) ** 2 + ((yy - cy) / (h * 0.40)) ** 2)
wall = np.clip(1.0 - r, 0, 1) ** 1.5
dark *= (1.0 - 0.28 * wall)[..., None]

out = dark * (1 - lamp_soft[..., None]) + a * lamp_soft[..., None]
out = out + GLOW * (halo * 0.16)[..., None] * (1 - lamp_soft[..., None])
out = np.clip(out, 0, 1)
Image.fromarray((out * 255 + 0.5).astype(np.uint8)).save(DST, quality=90)
print("Đã ghi", DST, w, h)

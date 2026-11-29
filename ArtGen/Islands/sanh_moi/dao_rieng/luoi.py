# Kẻ lưới toạ độ ảnh nới 1024 x 1796 (= world_map / 2) lên một vùng ảnh bản đồ 2048 x 3592 để đo chỗ đặt phần động.
# py -3 -I luoi.py <ảnh 2048x3592> <x0> <y0> <x1> <y1> <ra.jpg> [bước]   (toạ độ ảnh nới)
import sys
from PIL import Image, ImageDraw
src, x0, y0, x1, y1, out = sys.argv[1], *map(int, sys.argv[2:6]), sys.argv[6]
step = int(sys.argv[7]) if len(sys.argv) > 7 else 25
im = Image.open(src).convert("RGB").crop((x0 * 2, y0 * 2, x1 * 2, y1 * 2))
d = ImageDraw.Draw(im)
for x in range((x0 // step + 1) * step, x1, step):
    X = (x - x0) * 2
    d.line([(X, 0), (X, im.height)], fill=(255, 0, 0) if x % 100 == 0 else (255, 160, 160), width=1)
    if x % 100 == 0:
        d.text((X + 2, 2), str(x), fill=(0, 0, 0))
for y in range((y0 // step + 1) * step, y1, step):
    Y = (y - y0) * 2
    d.line([(0, Y), (im.width, Y)], fill=(255, 0, 0) if y % 100 == 0 else (255, 160, 160), width=1)
    if y % 100 == 0:
        d.text((2, Y + 2), str(y), fill=(0, 0, 0))
im.save(out, quality=88)
print(out, im.size)

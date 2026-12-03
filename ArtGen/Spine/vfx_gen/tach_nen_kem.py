# Tách nền kem phẳng của tờ khung gen "theo chất liệu tướng" (2026-12-03, luật hai của skill vfx-petclash: vật thể của chiêu lấy chất
# liệu từ chính tướng). Tờ gen nền một màu kem (#F2E8D5) nên tách bằng màu, không gọi AI tách nền: AI hay nuốt cụm bụi màu nhạt và vết
# nứt mảnh. Cách làm:
#   - màu nền = trung vị dải mép tờ;
#   - vùng gần màu nền (chênh < GAN) NỐI VỚI MÉP tờ là nền: alpha theo độ chênh (mép mềm), màu gỡ trộn nền (c = a*s + (1-a)*nen);
#   - vùng gần màu nền nằm trong viền mực kín (ruột cụm bụi, ruột mây) giữ đặc.
#   py -3 -I ArtGen/Spine/vfx_gen/tach_nen_kem.py              (mọi tờ trong goc_tuong/)
#   py -3 -I ArtGen/Spine/vfx_gen/tach_nen_kem.py gai_vien      (vài tờ)
# Vào: goc_tuong/<tên>.png (RGB 1536 x 1024). Ra: trong/<tên>.png (RGBA) cho cat_khung.py, xem/<tên>_tach.jpg (trên nền tối) để soi.
import os, sys, glob
import numpy as np
from PIL import Image
from scipy import ndimage

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
GAN = 16.0      # chênh tối đa (theo kênh) còn coi là nền khi loang từ mép
MEM0 = 4.0      # dưới mức này: trong suốt hẳn
MEM1 = 34.0     # trên mức này: đặc hẳn (mép mực, mép mảng màu)


def tach(name):
    src = os.path.join(HERE, 'goc_tuong', name + '.png')
    im = np.asarray(Image.open(src).convert('RGB')).astype(np.float32)
    h, w, _ = im.shape
    b = 10
    rim = np.concatenate([im[:b].reshape(-1, 3), im[-b:].reshape(-1, 3), im[:, :b].reshape(-1, 3), im[:, -b:].reshape(-1, 3)])
    nen = np.median(rim, axis=0)
    d = np.abs(im - nen).max(axis=2)
    gan = d < GAN
    lab, n = ndimage.label(gan, structure=np.ones((3, 3)))
    vien = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    la_nen = np.isin(lab, list(vien))
    # alpha: vùng nền loang từ mép mềm theo độ chênh; vùng khác đặc. Nới vùng nền thêm 1 px để mép mực có alpha mềm
    a_mem = np.clip((d - MEM0) / (MEM1 - MEM0), 0, 1)
    sat_nen = ndimage.binary_dilation(la_nen, iterations=1)
    a = np.where(sat_nen, a_mem, 1.0)
    a = np.where(la_nen, np.minimum(a, a_mem), a)
    col = (im - (1 - a[..., None]) * nen) / np.maximum(a[..., None], 0.05)
    col = np.where(a[..., None] > 0.02, np.clip(col, 0, 255), 0)
    out = np.dstack([col, a * 255]).astype(np.uint8)
    os.makedirs(os.path.join(HERE, 'trong'), exist_ok=True)
    Image.fromarray(out, 'RGBA').save(os.path.join(HERE, 'trong', name + '.png'))
    # ảnh soi: nền tối (lộ quầng kem sót) và nền cát sân đấu cạnh nhau, thu nửa
    small = Image.fromarray(out, 'RGBA').resize((w // 2, h // 2), Image.LANCZOS)
    xem = Image.new('RGB', (w, h // 2), (40, 44, 52))
    xem.paste((214, 190, 140), (w // 2, 0, w, h // 2))
    xem.paste(small, (0, 0), small)
    xem.paste(small, (w // 2, 0), small)
    os.makedirs(os.path.join(HERE, 'xem'), exist_ok=True)
    xem.save(os.path.join(HERE, 'xem', name + '_tach.jpg'), quality=90)
    print('%s: nền %s, đặc %.1f%%, mép mềm %.1f%%' % (name, nen.astype(int), 100 * (a > 0.98).mean(), 100 * ((a > 0.02) & (a <= 0.98)).mean()))


if __name__ == '__main__':
    names = sys.argv[1:] or [os.path.splitext(os.path.basename(p))[0] for p in sorted(glob.glob(os.path.join(HERE, 'goc_tuong', '*.png')))]
    for nm in names: tach(nm)

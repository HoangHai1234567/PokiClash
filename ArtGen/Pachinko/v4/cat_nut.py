# Cắt tờ nút thả bi tủ hải trình -> Assets/03 Art/Pachinko/pk_push_{thuong,lun,het,lon}.png.
# Tờ tai_ve/hai_trinh/nut_push_hai_trinh.png (Magnific GPT 2.6 1k high, nền trong suốt, lưới 2 x 2: thường, lún, hết bi, cược lớn).
# Lượt 2 (2026-11-29, "chỗ gắn nút không có logic", prompt v4/prompt_nut.txt): vòm có cổ đồng hàng bóng kem, nhìn thấp như ổ đồng trên
# mặt bàn điều khiển giả 3D (tai_ve/hai_trinh/ban_dieu_khien.png), đứng trong ổ; lượt 1 (vòm vành rộng trên bánh lái) giữ ở
# nut_push_hai_trinh_v1.png.
# Bốn trạng thái chung khung: đế (bề ngang hàng gần đáy) bằng nhau, đáy và tâm đế thẳng hàng (như push() của v2/cat_v2.py), để đổi
# ảnh lúc bấm không làm đế nhảy; chừa 8 px dưới đáy (MachineV2Menu tính đệm này). Đặt nút: MachineV2Menu (SocketC, PushW).
# Chạy: py -3 -I ArtGen/Pachinko/v4/cat_nut.py
import importlib.util
import os
import sys

import numpy as np
from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
PK = os.path.abspath(os.path.join(HERE, ".."))
ROOT = os.path.abspath(os.path.join(PK, "..", ".."))
SRC = os.path.join(PK, "tai_ve", "hai_trinh", "nut_push_hai_trinh.png")
ART = os.path.join(ROOT, "Assets", "03 Art", "Pachinko")
NAMES = ["pk_push_thuong", "pk_push_lun", "pk_push_het", "pk_push_lon"]
MAXS = 640
spec = importlib.util.spec_from_file_location("cat_dong", os.path.join(HERE, "cat_dong.py"))
cd = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cd)


def main():
    a = cd.clean(np.array(Image.open(SRC).convert("RGBA")))
    info = []
    for c in cd.cells(a, 2, 2):
        m = c[:, :, 3] > 20
        ys, xs = np.where(m)
        bot = ys.max()
        row = np.where(m[bot - int((bot - ys.min()) * 0.12)])[0]  # hàng gần đáy: bề ngang đế
        info.append((Image.fromarray(c, "RGBA"), xs.min(), ys.min(), xs.max(), bot, (row.min() + row.max()) / 2, row.max() - row.min()))
    base_w = info[0][6]
    outs = []
    for im, x0, y0, x1, bot, bcx, bw in info:
        s = base_w / bw
        cc = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
        outs.append((cc, bcx * s, bot * s, x0 * s, y0 * s, x1 * s))
    left = max(o[1] - o[3] for o in outs) + 6
    right = max(o[5] - o[1] for o in outs) + 6
    up = max(o[2] - o[4] for o in outs) + 6
    W, H = round(left + right), round(up + 8)
    for (cc, bcx, bot, *_), n in zip(outs, NAMES):
        canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        canvas.alpha_composite(cc, (round(left - bcx), round(up - bot)))
        s = min(1.0, MAXS / max(canvas.size))
        if s < 1:
            canvas = canvas.resize((round(W * s), round(H * s)), Image.LANCZOS)
        canvas.save(os.path.join(ART, n + ".png"))
        print(n, canvas.size)


if __name__ == "__main__":
    main()

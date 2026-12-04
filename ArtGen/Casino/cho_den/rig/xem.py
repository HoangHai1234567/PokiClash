# Ảnh soi clip lão Quạ: mỗi clip một tờ khung (atom sheet, 15 hình/giây) cắt thành GIF soi/<clip>.gif + tờ 8 khung soi/<clip>_to.png.
# Chạy: py -3 -I xem.py [clip ...]   (không đối số: mọi clip)
import os
import subprocess
import sys

from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
ATOM = os.path.join(HERE, "atom")
SOI = os.path.join(HERE, "soi")
sys.path.insert(0, HERE)
from atom_cli import CLI  # noqa: E402

DUR = {"idle": 4.0, "talk": 1.2, "ban": 1.6, "lac_ao": 1.3, "che": 1.4, "chao": 1.8}
FPS = 15
CELL = 360


def main():
    names = sys.argv[1:] or list(DUR)
    for n in names:
        frames = int(round(DUR[n] * FPS))
        cols = 10
        out = os.path.join(SOI, f"{n}_khung.png")
        r = subprocess.run(CLI + ["sheet", "--anim", n, "--frames", str(frames), "--cell", str(CELL), "--cols", str(cols), "-o", out,
                                  "-p", ATOM], capture_output=True, text=True, encoding="utf-8", errors="replace")
        if r.returncode != 0:
            print(r.stdout[-500:], r.stderr[-500:])
            continue
        sheet = Image.open(out).convert("RGB")
        cw = sheet.width // cols
        rows = (frames + cols - 1) // cols
        ch = sheet.height // rows
        imgs = [sheet.crop(((i % cols) * cw, (i // cols) * ch, (i % cols + 1) * cw, (i // cols + 1) * ch)) for i in range(frames)]
        imgs[0].save(os.path.join(SOI, f"{n}.gif"), save_all=True, append_images=imgs[1:], duration=int(1000 / FPS), loop=0)
        pick = [imgs[round(i * (frames - 1) / 7)] for i in range(8)]
        to = Image.new("RGB", (cw * 4, ch * 2), (255, 255, 255))
        for i, im in enumerate(pick):
            to.paste(im, ((i % 4) * cw, (i // 4) * ch))
        to.save(os.path.join(SOI, f"{n}_to.png"))
        print(n, frames, "khung", sheet.size, "->", cw, "x", ch)


if __name__ == "__main__":
    main()

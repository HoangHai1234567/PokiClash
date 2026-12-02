# -*- coding: utf-8 -*-
"""(Chép từ ArtGen/Hud/sanh_v4/chay.py cho banner Sọ Thạch Nhi.) Chạy Codex song song các file prompt trong gui_gpt/ chưa có ảnh trong tai_ve/ (gọi thẳng ArtGen/Heroes/tools/gen_codex.py, bỏ khoá
chung như lô ảnh thẻ; người dùng 2026-11-30 cho chia nhiều luồng Codex). Lượt không ra ảnh ghi vào nhật ký, không gửi lại nguyên prompt.

    py -3 -I ArtGen/Hud/sanh_v4/banner_thach_nhan/chay.py [số luồng=5] [tên file ...]
"""
import os
import subprocess
import sys
import threading
import time

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.normpath(os.path.join(HERE, "..", "..", "..", ".."))
GEN = os.path.join(PROJ, "ArtGen", "Heroes", "tools", "gen_codex.py")
GUI = os.path.join(HERE, "gui_gpt")
TAI = os.path.join(HERE, "tai_ve")
LOGS = os.path.join(HERE, "logs")


def has_image(stem):
    return any(f.startswith(stem) and f.endswith(".png") for f in os.listdir(TAI))


def main(args):
    os.makedirs(LOGS, exist_ok=True)
    n = int(args[0]) if args and args[0].isdigit() else 5
    names = [a for a in args if not a.isdigit()]
    todo = names or sorted(f[:-4] for f in os.listdir(GUI) if f.endswith(".txt"))
    todo = [t for t in todo if not has_image(t)]
    lock = threading.Lock()

    def worker(k):
        while True:
            with lock:
                if not todo:
                    return
                stem = todo.pop(0)
            t0 = time.time()
            with open(os.path.join(LOGS, stem + ".log"), "a", encoding="utf-8") as log:
                p = subprocess.run([sys.executable, "-I", GEN, os.path.join(GUI, stem + ".txt"), "--timeout", "1200"], stdout=log,
                                   stderr=subprocess.STDOUT)
            ok = p.returncode == 0 and has_image(stem)
            print(f"{stem}: {'ok' if ok else 'KHÔNG RA ẢNH'} {round(time.time() - t0)} s", flush=True)

    ths = [threading.Thread(target=worker, args=(k,)) for k in range(n)]
    for t in ths:
        t.start()
    for t in ths:
        t.join()


if __name__ == "__main__":
    main(sys.argv[1:])

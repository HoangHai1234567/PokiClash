# -*- coding: utf-8 -*-
"""Chạy GPT vẽ mọi file prompt tranh thẻ riêng (gui_gpt/<mã tướng>.txt) chưa có ảnh trong tai_ve/, nhiều luồng Codex song song
(ArtGen/Heroes/tools/gen_codex.py, không khoá chung). Dừng giữa chừng thì chạy lại: tướng đã có ảnh được bỏ qua.
Codex 3 lượt liền không ra ảnh (hết hạn mức) thì chuyển sang Magnific (ArtGen/Spine/gen_magnific.py, GPT 2.6 1k high 95 credit / ảnh,
project PokiWar), chạy 2 luồng, gen lại các tướng vừa hỏng; Magnific cũng 3 lượt liền hỏng thì dừng. Nhật ký chay.log, kết quả chay.json.

    py -3 -I ArtGen/Cards/rieng/chay.py [--luong 8] [--magnific] [mã tướng ...]
"""
import json
import os
import subprocess
import sys
import threading
import time

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
GEN_CODEX = os.path.join(PROJ, "ArtGen", "Heroes", "tools", "gen_codex.py")
GEN_MAG = os.path.join(PROJ, "ArtGen", "Spine", "gen_magnific.py")
GUI = os.path.join(HERE, "gui_gpt")
TAI = os.path.join(HERE, "tai_ve")
LOG = os.path.join(HERE, "chay.log")
RES = os.path.join(HERE, "chay.json")
MAG_LUONG = 2

lock = threading.Lock()
state = {"engine": "codex", "streak": 0, "failed": [], "stop": False}


def has_image(hid):
    return any(f == hid + ".png" or (f.startswith(hid + "_") and f[len(hid) + 1:-4].isdigit() and f.endswith(".png"))
               for f in os.listdir(TAI))


def log(line):
    with lock:
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(line + "\n")
        print(line, flush=True)


def save_result(hid, entry):
    with lock:
        res = json.load(open(RES, encoding="utf-8")) if os.path.exists(RES) else {}
        res[hid] = entry
        json.dump(res, open(RES, "w", encoding="utf-8"), indent=1)


def worker(n, queue, active):
    while True:
        with lock:
            if state["stop"]:
                return
            if state["engine"] == "magnific" and n >= MAG_LUONG:
                return
            if not queue:
                return
            hid = queue.pop(0)
            engine = state["engine"]
            active.add(hid)
        prompt = os.path.join(GUI, hid + ".txt")
        if not os.path.exists(prompt) or has_image(hid):
            with lock:
                active.discard(hid)
            continue
        t0 = time.time()
        log(f"=== {hid} [{engine}] luồng {n} {time.strftime('%H:%M:%S')}")
        if engine == "codex":
            cmd = [sys.executable, "-I", GEN_CODEX, prompt, "--timeout", "1200"]
        else:
            cmd = [sys.executable, "-I", GEN_MAG, prompt]
        with open(os.path.join(HERE, f"chay_luong_{n}.log"), "a", encoding="utf-8") as lf:
            p = subprocess.run(cmd, stdout=lf, stderr=subprocess.STDOUT)
        ok = has_image(hid)  # tự kiểm ảnh của đúng tướng này (các luồng lưu chung một thư mục)
        dur = round(time.time() - t0)
        save_result(hid, {"ok": ok, "engine": engine, "s": dur, "code": p.returncode, "t": time.strftime("%H:%M:%S")})
        log(f"--- {hid} [{engine}] {'ok' if ok else 'KHÔNG RA ẢNH'} {dur} s")
        with lock:
            active.discard(hid)
            if ok:
                if state["engine"] == engine:
                    state["streak"], state["failed"] = 0, []
                continue
            if state["engine"] != engine:  # lượt cũ của Codex hỏng sau khi đã chuyển: gen lại bằng Magnific
                queue.insert(0, hid)
                continue
            state["streak"] += 1
            state["failed"].append(hid)
            if state["streak"] >= 3:
                if engine == "codex":
                    log("### Codex 3 lượt liền không ra ảnh (hết hạn mức?): chuyển sang Magnific, gen lại " + " ".join(state["failed"]))
                    state["engine"] = "magnific"
                    queue[:0] = state["failed"]
                    state["streak"], state["failed"] = 0, []
                else:
                    log("### Magnific cũng 3 lượt liền không ra ảnh: dừng")
                    state["stop"] = True


def main(args):
    os.makedirs(TAI, exist_ok=True)
    luong = 8
    if "--luong" in args:
        i = args.index("--luong")
        luong = int(args[i + 1])
        del args[i:i + 2]
    if "--magnific" in args:
        args.remove("--magnific")
        state["engine"] = "magnific"
    if args:
        queue = list(args)
    else:
        queue = sorted(f[:-4] for f in os.listdir(GUI) if f.endswith(".txt"))
    queue = [h for h in queue if not has_image(h)]
    log(f"### bắt đầu {time.strftime('%Y-%m-%d %H:%M:%S')}: {len(queue)} tướng, {luong} luồng, {state['engine']}")
    active = set()
    threads = []
    for n in range(luong):
        t = threading.Thread(target=worker, args=(n, queue, active), daemon=True)
        t.start()
        threads.append(t)
        time.sleep(3)  # rải lúc khởi động Codex
    for t in threads:
        t.join()
    # còn tướng trong hàng (luồng thừa đã dừng khi chuyển Magnific) thì chạy nốt bằng các luồng còn lại
    while queue and not state["stop"]:
        ts = [threading.Thread(target=worker, args=(n, queue, active), daemon=True) for n in range(MAG_LUONG)]
        for t in ts:
            t.start()
        for t in ts:
            t.join()
    tong = sorted(f[:-4] for f in os.listdir(GUI) if f.endswith(".txt"))
    done = sum(1 for h in tong if has_image(h))
    log(f"### xong: {done}/{len(tong)} tướng có ảnh")
    return 0 if done == len(tong) else 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

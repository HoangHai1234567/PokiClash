# -*- coding: utf-8 -*-
"""Một luồng gen banner chiêu cuối: lấy lần lượt dạng có file prompt (gui_gpt/<dạng>.txt) mà chưa có ảnh (tai_ve/<dạng>_banner*.png),
đánh dấu tai_ve/.<dạng>.dang để các luồng khác không lấy trùng, gọi thẳng ArtGen/Heroes/tools/gen_codex.py (bỏ khoá chung, người dùng
2026-12-01: "chia gpt 10 luồng chạy đi"). Hết việc mà mô tả chưa viết xong (chưa có mo_ta/.xong) thì chờ file prompt mới.
3 lượt liền không ra ảnh = hết hạn mức Codex: luồng chuyển sang Magnific (ArtGen/Spine/gen_magnific.py, GPT 2.6 1k high 95 credit / ảnh,
project PokiWar; người dùng 2026-11-30 "cứ gen bằng gpt, hết token gpt đổi sang magnific"); Magnific cũng 3 lượt liền hỏng thì luồng dừng.
Một dạng hỏng 3 lần thì bỏ qua (ghi trong chay_codex.json).

    py -3 -I ArtGen/Heroes/banner_ult/chay_codex.py <số luồng> [--magnific]
    10 luồng: for n in 1..10: chạy nền "chay_codex.py n" (nhật ký logs/luong_<n>.log, kết quả gộp chay_codex.json)
"""
import json
import os
import subprocess
import sys
import time

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
GEN = os.path.join(PROJ, "ArtGen", "Heroes", "tools", "gen_codex.py")
GEN_MAG = os.path.join(PROJ, "ArtGen", "Spine", "gen_magnific.py")
GUI = os.path.join(HERE, "gui_gpt")
TAI = os.path.join(HERE, "tai_ve")
LOGS = os.path.join(HERE, "logs")
RES = os.path.join(HERE, "chay_codex.json")
DONE_FLAG = os.path.join(HERE, "mo_ta", ".xong")
ELEM_ORDER = ["hoa", "thuy", "moc", "kim", "tho"]
MAX_TRY = 3
IDLE_MAX = 3 * 3600


def order():
    heroes = json.load(open(os.path.join(PROJ, "Assets", "02 Data", "Json", "heroes.json"), encoding="utf-8"))["heroes"]
    out, seen = [], set()
    for e in ELEM_ORDER:
        for h in heroes:
            if h["elem"] != e:
                continue
            for f in h.get("forms") or []:
                a = f["aola"] if isinstance(f, dict) else f
                if a not in seen:
                    seen.add(a)
                    out.append(a)
    return out


def has_image(form):
    return any(f.startswith(form + "_banner") and f.endswith(".png") for f in os.listdir(TAI))


def results():
    try:
        return json.load(open(RES, encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def save_result(form, entry):
    for _ in range(20):
        try:
            res = results()
            res.setdefault(form, {"tries": 0})
            res[form]["tries"] = res[form].get("tries", 0) + 1
            res[form].update(entry)
            tmp = RES + f".{os.getpid()}.tmp"
            json.dump(res, open(tmp, "w", encoding="utf-8"), indent=1)
            os.replace(tmp, RES)
            return
        except OSError:
            time.sleep(0.5)


def claim(form):
    try:
        os.close(os.open(os.path.join(TAI, "." + form + ".dang"), os.O_CREAT | os.O_EXCL | os.O_WRONLY))
        return True
    except OSError:
        return False


def release(form):
    try:
        os.remove(os.path.join(TAI, "." + form + ".dang"))
    except OSError:
        pass


def next_form(forms):
    res = results()
    for f in forms:
        if not os.path.exists(os.path.join(GUI, f + ".txt")) or has_image(f):
            continue
        if res.get(f, {}).get("tries", 0) >= MAX_TRY or os.path.exists(os.path.join(TAI, "." + f + ".dang")):
            continue
        if claim(f):
            if has_image(f):
                release(f)
                continue
            return f
    return None


def main(args):
    os.makedirs(TAI, exist_ok=True)
    os.makedirs(LOGS, exist_ok=True)
    n = args[0] if args and args[0].isdigit() else "1"
    engine = "magnific" if "--magnific" in args else "codex"
    log = open(os.path.join(LOGS, f"luong_{n}.log"), "a", encoding="utf-8")
    forms = order()
    streak, idle0 = 0, None
    while True:
        form = next_form(forms)
        if form is None:
            if os.path.exists(DONE_FLAG):
                break
            idle0 = idle0 or time.time()
            if time.time() - idle0 > IDLE_MAX:
                log.write("### chờ quá lâu, dừng\n")
                break
            time.sleep(20)
            continue
        idle0 = None
        prompt = os.path.join(GUI, form + ".txt")
        t0 = time.time()
        log.write(f"=== {form} [{engine}] {time.strftime('%H:%M:%S')}\n")
        log.flush()
        cmd = [sys.executable, "-I", GEN, prompt, "--timeout", "1200"] if engine == "codex" else [sys.executable, "-I", GEN_MAG, prompt]
        try:
            p = subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT)
        finally:
            release(form)
        ok = p.returncode == 0 and has_image(form)
        save_result(form, {"ok": ok, "engine": engine, "s": round(time.time() - t0), "t": time.strftime("%H:%M:%S"), "luong": n})
        log.write(f"--- {form} [{engine}] {'ok' if ok else 'KHÔNG RA ẢNH'} {round(time.time() - t0)} s\n")
        log.flush()
        print(f"[{n}] {form} {engine} {'ok' if ok else 'KHÔNG RA ẢNH'}", flush=True)
        if ok:
            streak = 0
            continue
        streak += 1
        if streak >= 3:
            if engine == "codex":
                log.write("### Codex 3 lượt liền không ra ảnh: chuyển sang Magnific\n")
                print(f"[{n}] chuyển sang Magnific", flush=True)
                engine, streak = "magnific", 0
                continue
            log.write("### Magnific cũng 3 lượt liền không ra ảnh: dừng\n")
            return 2
    done = sum(1 for f in forms if has_image(f))
    print(f"[{n}] xong: {done}/{len(forms)} dạng có ảnh", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

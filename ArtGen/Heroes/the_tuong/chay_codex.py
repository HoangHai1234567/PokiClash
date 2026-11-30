# -*- coding: utf-8 -*-
"""Chạy Codex lần lượt mọi file prompt ảnh thẻ (gui_gpt/<dạng>.txt) chưa có ảnh trong tai_ve/ (qua ArtGen/Spine/gen.py: khoá chung,
một lệnh Codex mỗi lúc). Dừng giữa chừng thì chạy lại, dạng đã có ảnh được bỏ qua. Lượt không ra ảnh (bị từ chối, lỗi) không gửi lại
nguyên prompt với cùng đường gen. 3 lượt liền không ra ảnh = hết hạn mức Codex: chuyển sang Magnific (ArtGen/Spine/gen_magnific.py,
GPT 2.6 1k high 95 credit / ảnh, project PokiWar) cho phần còn lại, gen lại cả 3 dạng vừa hỏng (người dùng 2026-11-30: "cứ gen bằng gpt,
hết token gpt đổi sang magnific"); Magnific cũng 3 lượt liền hỏng thì dừng. Nhật ký: chay_codex.log, kết quả: chay_codex.json.

    py -3 -I ArtGen/Heroes/the_tuong/chay_codex.py [--magnific] [--khong-khoa] [--log tên] [dạng ...]
    --magnific: dùng Magnific ngay từ đầu. --khong-khoa: gọi thẳng ArtGen/Heroes/tools/gen_codex.py, bỏ khoá chung của gen.py, để chạy
    vài luồng Codex song song (người dùng 2026-11-30 "chia multi agent codex ra gen cho nhanh"), mỗi luồng một danh sách dạng riêng.
    Kết quả gộp vào chay_codex.json (đọc lại rồi ghi, các luồng không đè nhau).
"""
import json
import os
import subprocess
import sys
import time

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
GEN = os.path.join(PROJ, "ArtGen", "Spine", "gen.py")
GEN_MAG = os.path.join(PROJ, "ArtGen", "Spine", "gen_magnific.py")
GEN_DIRECT = os.path.join(PROJ, "ArtGen", "Heroes", "tools", "gen_codex.py")


def save_result(form, entry):
    """gộp một kết quả vào chay_codex.json: đọc lại bản mới nhất rồi ghi qua file tạm (nhiều luồng chạy cùng lúc)"""
    for _ in range(20):
        try:
            res = json.load(open(RES, encoding="utf-8")) if os.path.exists(RES) else {}
            res[form] = entry
            tmp = RES + f".{os.getpid()}.tmp"
            json.dump(res, open(tmp, "w", encoding="utf-8"), indent=1)
            os.replace(tmp, RES)
            return
        except (OSError, ValueError):
            time.sleep(0.5)
GUI = os.path.join(HERE, "gui_gpt")
TAI = os.path.join(HERE, "tai_ve")
LOG = os.path.join(HERE, "chay_codex.log")
RES = os.path.join(HERE, "chay_codex.json")
ELEM_ORDER = ["hoa", "thuy", "moc", "kim", "tho"]


def has_image(form):
    return any(f.startswith(form + "_the") and f.endswith(".png") for f in os.listdir(TAI))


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


def claim_path(form):
    return os.path.join(TAI, "." + form + ".dang")


def try_claim(form):
    try:
        os.close(os.open(claim_path(form), os.O_CREAT | os.O_EXCL | os.O_WRONLY))
        return True
    except OSError:
        return False


def release(form):
    try:
        os.remove(claim_path(form))
    except OSError:
        pass


def busy_in_logs():
    """dạng các luồng chạy theo danh sách (chay_codex_<n>.log) đang gen: có dòng === mà chưa có dòng ---"""
    import re
    busy = set()
    for f in os.listdir(HERE):
        if re.fullmatch(r"chay_codex_\d+\.log", f):
            started, ended = [], set()
            txt = open(os.path.join(HERE, f), encoding="utf-8", errors="ignore").read()
            for m in re.finditer(r"(===|---) ([a-z0-9_]+) \[(?:codex|magnific)\]", txt):
                (started.append if m.group(1) == "===" else ended.add)(m.group(2))
            busy |= {s for s in started if s not in ended}
    return busy


def next_tail(groups):
    """chế độ --duoi: lấy dạng CUỐI của nhóm còn nhiều dạng chưa làm nhất (các luồng theo danh sách đi từ đầu nhóm)"""
    busy = busy_in_logs()
    best = None
    for g in groups:
        rem = [f for f in g if os.path.exists(os.path.join(GUI, f + ".txt")) and not has_image(f)
               and not os.path.exists(claim_path(f)) and f not in busy]
        if rem and (best is None or len(rem) > best[0]):
            best = (len(rem), rem[-1])
    return best[1] if best else None


def main(args):
    os.makedirs(TAI, exist_ok=True)
    engine = "magnific" if "--magnific" in args else "codex"
    nolock = "--khong-khoa" in args
    logname = LOG
    if "--log" in args:
        i = args.index("--log")
        logname = os.path.join(HERE, args[i + 1])
        del args[i:i + 2]
    groups = None
    if "--duoi" in args:
        # --duoi _nhom_1.txt _nhom_2.txt ...: luồng thêm vào giữa chừng, gặt từ đuôi các nhóm, đánh dấu .dang để không trùng nhau
        i = args.index("--duoi")
        groups = [open(os.path.join(HERE, g), encoding="utf-8").read().split() for g in args[i + 1:]]
        args = args[:i]
        nolock = True
    args = [a for a in args if a not in ("--magnific", "--khong-khoa")]
    forms = args or ([f for g in groups for f in g] if groups else order())
    streak, failed = 0, []
    log = open(logname, "a", encoding="utf-8")
    queue = [] if groups else list(forms)
    while True:
        if queue:
            form = queue.pop(0)
        elif groups:
            form = next_tail(groups)
            if form is None:
                break
            if not try_claim(form):
                continue
        else:
            break
        prompt = os.path.join(GUI, form + ".txt")
        if not os.path.exists(prompt) or has_image(form):
            if groups:
                release(form)
            continue
        t0 = time.time()
        log.write(f"=== {form} [{engine}] {time.strftime('%H:%M:%S')}\n")
        log.flush()
        if engine == "codex":
            cmd = [sys.executable, "-I", GEN_DIRECT if nolock else GEN, prompt, "--timeout", "1200"]
        else:
            cmd = [sys.executable, "-I", GEN_MAG, prompt]
        try:
            p = subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT)
        finally:
            if groups:
                release(form)
        ok = p.returncode == 0 and has_image(form)
        save_result(form, {"ok": ok, "engine": engine, "s": round(time.time() - t0), "t": time.strftime("%H:%M:%S")})
        log.write(f"--- {form} [{engine}] {'ok' if ok else 'KHÔNG RA ẢNH'} {round(time.time() - t0)} s\n")
        log.flush()
        print(form, engine, "ok" if ok else "KHÔNG RA ẢNH", flush=True)
        if ok:
            streak, failed = 0, []
            continue
        streak += 1
        failed.append(form)
        if streak >= 3:
            if engine == "codex":
                print("Codex 3 lượt liền không ra ảnh (hết hạn mức?): chuyển sang Magnific, gen lại " + " ".join(failed), flush=True)
                log.write("### chuyển sang Magnific\n")
                engine = "magnific"
                queue = failed + queue
                streak, failed = 0, []
                continue
            print("Magnific cũng 3 lượt liền không ra ảnh: dừng", flush=True)
            return 2
    done = sum(1 for f in forms if has_image(f))
    print(f"xong: {done}/{len(forms)} dạng có ảnh", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

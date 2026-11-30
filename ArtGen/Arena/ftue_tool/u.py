# -*- coding: utf-8 -*-
"""Cầu nối Unity cho phiên FTUE Đấu trường (dùng lại ArtGen/Arena/tool/unity.py).

    py -3 -I u.py idle                -> thoát 0 nếu Unity rảnh (không Play, không đổi chế độ, không biên dịch), 1 nếu bận
    py -3 -I u.py refresh             -> refresh_unity rồi chờ biên dịch xong
    py -3 -I u.py menu "<đường menu>" -> execute_menu_item (chỉ khi rảnh)
    py -3 -I u.py console             -> 40 dòng lỗi / cảnh báo mới nhất
"""
import json
import os
import sys
import time

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tool"))
import unity  # noqa: E402


def st(sid):
    s = unity.state(sid)
    p = s.get("editor", {}).get("play_mode", {}) if isinstance(s, dict) else {}
    c = s.get("compilation", {}) if isinstance(s, dict) else {}
    return bool(p.get("is_playing")), bool(p.get("is_changing")), bool(c.get("is_compiling")), s


def busy(sid):
    play, chg, comp, _ = st(sid)
    print("playing", play, "changing", chg, "compiling", comp)
    return play or chg or comp


def wait_compile(sid, limit=240):
    t0 = time.time()
    time.sleep(3)
    while time.time() - t0 < limit:
        try:
            play, chg, comp, s = st(sid)
        except Exception as e:  # domain reload làm rớt phiên
            print("cho...", e)
            time.sleep(3)
            sid = unity.session()
            continue
        if not comp and not chg:
            return sid
        time.sleep(2)
    print("quá giờ chờ biên dịch")
    return sid


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "idle"
    sid = unity.session()
    if cmd == "idle":
        sys.exit(1 if busy(sid) else 0)
    if busy(sid):
        print("Unity bận: dừng")
        sys.exit(1)
    if cmd == "refresh":
        print(json.dumps(unity.call(sid, "refresh_unity", {"mode": "if_dirty", "scope": "all", "compile": "request"}), ensure_ascii=False)[:400])
        wait_compile(sid)
        print("xong biên dịch")
    elif cmd == "menu":
        r = unity.call(sid, "execute_menu_item", {"menu_path": sys.argv[2]})
        print(json.dumps(r, ensure_ascii=False)[:800])
    elif cmd == "console":
        r = unity.call(sid, "read_console", {"action": "get", "types": ["error", "warning"], "count": 40, "format": "plain"})
        print(json.dumps(r, ensure_ascii=False)[:6000])


if __name__ == "__main__":
    main()

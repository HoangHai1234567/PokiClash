# Thêm bản dịch tiếng Anh cho chữ mới của màn Đền Huy Hiệu bản sân khấu (2026-11-30) vào Assets/Resources/Loc/en/ui.json.
# Chỉ thêm khoá chưa có (file dùng chung nhiều phiên: đọc bản mới nhất ngay lúc ghi, giữ khoá cũ và thứ tự).
# --soat <file.cs ...>: in các chuỗi Loc.T / Loc.F trong file chưa có bản dịch (sau khi tính cả ADD).
# Chạy: py -3 -I loc_den.py [--soat file.cs ...]
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.environ.get("POKI_PROJ") or os.path.abspath(os.path.join(HERE, "..", ".."))
UI = os.path.join(PROJ, "Assets", "Resources", "Loc", "en", "ui.json")

ADD = {
    "{0} · {1}": "{0} · {1}",
    "Hệ {0} +{1:0}% Máu, Công, Thủ": "{0} +{1:0}% HP, ATK, DEF",
    "mở ": "unlocks ",
    "nâng ": "upgrades ",
    "Mới": "New",
    "Khoá": "Locked",
    "Đánh": "Fight",
    "Đánh lại": "Replay",
    "Đủ sao": "All stars",
    "Lấy sao": "Get stars",
    "Thắng trận {0} trước": "Win fight {0} first",
    "Thắng mini boss {0} (ải {1}) để mở": "Beat the {0} mini boss (stage {1}) to unlock",
    "Thắng mini boss đầu tiên ở một đảo bất kỳ để mở Đền Huy Hiệu": "Beat the first mini boss on any island to open the Badge Temple",
    "{0}: {1}, cấp {2}": "{0}: {1}, level {2}",
    "Boss": "Boss",
    "Phụ": "Ally",
    "3 sao mỗi trận:": "3 stars per fight:",
    "★ Thắng": "★ Win",
    "★ Không tướng nào gục": "★ No hero knocked out",
    "★ Thắng trong {0} hiệp": "★ Win within {0} rounds",
    "Đã lấy {0}/3 sao. Đánh lại để lấy thêm.": "{0}/3 stars so far. Replay to get more.",
    "Thắng lần đầu: +{0} bi": "First win: +{0} balls",
    "Xong bậc {0}: {1}": "Clear {0}: {1}",
    "{0} · {1} · Trận {2}/{3}": "{0} · {1} · Fight {2}/{3}",
    "Đóng": "Close",
    "{0} đá tiến hóa": "{0} evolution stones",
    "{0} đá tinh": "{0} crystal shards",
    "{0} đá tiềm năng": "{0} potential stones",
    "Bậc {0} mở đặc tính {1}.": "{0} unlocks the trait {1}.",
    "Đã đạt · {0}/{1} sao của bậc": "Earned · {0}/{1} stars in this tier",
    "Thắng đủ {0} trận để nhận: {1}": "Win all {0} fights to earn: {1}",
    "Huy hiệu {0} · {1}": "{0} badge · {1}",
    "Sao cả đền: {0}/{1}": "Temple stars: {0}/{1}",
    "Đã nhận hết mốc sao.": "All star rewards claimed.",
    "Mốc {0} sao: {1}": "{0} stars: {1}",
    "Mỗi trận 3 sao: thắng · không ai gục · thắng trong {0} hiệp mỗi địch. Đánh lại để lấy thêm sao.":
        "3 stars per fight: win · nobody knocked out · win within {0} rounds per enemy. Replay to get more stars.",
    "Sao đền": "Temple stars",
    "Đền Huy Hiệu": "Badge Temple",
}


def load():
    raw = open(UI, "rb").read()
    nl = "\r\n" if b"\r\n" in raw else "\n"
    return json.loads(raw.decode("utf-8")), nl


def soat(files):
    ui, _ = load()
    pat = re.compile(r'Loc\.[TF]\("((?:[^"\\]|\\.)*)"')
    miss = set()
    for f in files:
        for m in pat.finditer(open(f, encoding="utf-8").read()):
            k = m.group(1).encode().decode("unicode_escape").encode("latin-1").decode("utf-8")
            if k not in ui and k not in ADD:
                miss.add(k)
    print("thiếu:", len(miss))
    for k in sorted(miss):
        print(" ", repr(k))


def main():
    if len(sys.argv) > 2 and sys.argv[1] == "--soat":
        soat(sys.argv[2:])
        return
    ui, nl = load()
    n = 0
    for k, v in ADD.items():
        if k not in ui:
            ui[k] = v
            n += 1
    text = json.dumps(ui, ensure_ascii=False, indent=1)
    open(UI, "w", encoding="utf-8", newline=nl).write(text)
    print("đã thêm", n, "khoá vào", UI)


if __name__ == "__main__":
    main()

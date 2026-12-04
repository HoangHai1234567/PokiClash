# Bản dịch tiếng Anh cho chuỗi mới của 3 hộp Đảo Đấu Trường bản 2 (Bảng vàng, Quầy đổi xu, Bục vinh quang; 2026-12-04). Chỉ THÊM khoá
# chưa có vào Assets/Resources/Loc/en/ui.json (đọc file mới nhất ngay lúc ghi: nhiều phiên cùng thêm khoá), giữ BOM / xuống dòng / thứ tự.
# Chạy: py -3 -I loc_hop.py [--thieu] [--src <thư mục .cs>]   (--thieu: chỉ in chuỗi Loc.T / Loc.F của các hộp còn thiếu bản dịch)
import json, os, re, sys

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
UI = os.path.join(PROJ, "Assets", "Resources", "Loc", "en", "ui.json")
SRC = sys.argv[sys.argv.index("--src") + 1] if "--src" in sys.argv else os.path.join(PROJ, "Assets", "01 Script", "App", "Scenes", "Arena")
FILES = ["ArenaDialogs.cs", "ArenaHallDialog.cs", "ArenaHallRow.cs", "ArenaExchangeDialog.cs", "ArenaWareCard.cs", "ArenaPodiumDialog.cs", "ArenaTierRow.cs"]

ADD = {
    "Hạng {0}/{1}": "Rank {0}/{1}",
    "Xu Đấu Trường": "Arena Coins",
    "Đá tiềm năng": "Potential Stones",
    "Đá tiến hóa": "Evolution Stones",
    "Đá tinh": "Crystals",
    "Mảnh tướng": "Hero shards",
    "Xu": "Coins",
    "Bi": "Marbles",
    "Hàng mới sau {0}": "New stock in {0}",
    "Thiếu {0} xu. Thắng trận đấu trường để kiếm thêm.": "You need {0} more coins. Win Arena matches to earn more.",
    "Kiếm xu: thắng trận, mốc thắng trong ngày, quà mùa": "Earn coins: win matches, daily win goals, season prizes",
    "Quà mùa trước": "Last season's prize",
    "{0} · hạng {1}": "{0} · rank {1}",
    "Thưởng thêm theo hạng cuối mùa": "Bonus prizes by final rank",
}


def missing():
    keys = set()
    for f in FILES:
        p = os.path.join(SRC, f)
        if os.path.exists(p):
            keys |= set(re.findall(r'Loc\.[TF]\("((?:[^"\\]|\\.)*)"', open(p, encoding="utf-8").read()))
    d = json.loads(open(UI, "rb").read().decode("utf-8-sig"))
    return sorted(k for k in keys if k not in d and k not in ADD)


def merge():
    raw = open(UI, "rb").read()
    bom = raw.startswith(b"\xef\xbb\xbf")
    t = raw.decode("utf-8-sig")
    crlf = "\r\n" in t
    d = json.loads(t)
    was_sorted = list(d.keys()) == sorted(d.keys())
    n = 0
    for k, v in ADD.items():
        if k not in d:
            d[k] = v
            n += 1
        else:
            print("có sẵn:", k, "→", d[k])
    if n == 0:
        print("ui.json + 0 khoá")
        return
    if was_sorted:
        d = dict(sorted(d.items()))
    out = json.dumps(d, ensure_ascii=False, indent=1) + "\n"
    if crlf:
        out = out.replace("\n", "\r\n")
    with open(UI, "w", encoding="utf-8-sig" if bom else "utf-8", newline="") as f:
        f.write(out)
    print("ui.json +", n, "khoá")


if __name__ == "__main__":
    left = missing()
    if left:
        print("Còn thiếu bản dịch (thêm vào ADD):")
        for k in left:
            print(" ", repr(k))
    if "--thieu" not in sys.argv:
        merge()

# -*- coding: utf-8 -*-
"""Đảo Đấu Trường (GD_Claude/40): ghi dữ liệu vào bản MỚI NHẤT trên đĩa (nhiều phiên cùng sửa), chỉ thêm, không đè khoá của người khác.

    py -3 -I du_lieu.py [--check]

- balance.json: khối "arena" (số chính; bậc, quà, quầy dùng mặc định trong ArenaConfig.cs) chèn TRƯỚC khối "casino" (gen_casino.py --apply
  thay từ dòng ' "casino": ' tới cuối file); ads.limits thêm "arena_ticket": 3.
- Resources/Loc/en/ui.json: bản dịch tiếng Anh các chuỗi mới (chỉ thêm khoá chưa có).
"""
import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
BAL = os.path.join(PROJ, "Assets", "02 Data", "Json", "balance.json")
EN = os.path.join(PROJ, "Assets", "Resources", "Loc", "en", "ui.json")

ARENA = {
    "openLevel": 15, "tickets": 5, "adTickets": 3, "board": 50,
    "winCups": 30, "loseCups": 25, "cupDiv": 8, "cupSpread": 80, "tierFloor": False,
    "streakFrom": 3, "streakPts": 3, "streakMax": 9, "winCoins": 10, "tierCoins": 3, "loseCoins": 3,
    "resetFrom": 2000, "carry": 0.5,
    "curveCups": [0, 200, 500, 900, 1400, 2000, 2700, 3000], "curveLv": [12, 25, 45, 72, 105, 145, 192, 200], "maxLv": 200,
    "starFrom": 2900, "starStep": 150,
    "searchMin": 2.5, "searchMax": 5.5, "searchTier": 0.6, "featured": 3,
    "botSpread": 150, "botSpreadK": 0.15, "botRateMin": -40, "botRateMax": 50, "botSkew": 1.0,
    "practice": [0.85, 1.0, 1.15],
    "turnSeconds": 30, "warnSeconds": 10, "randomFirst": True, "openPicks": 1,
    "thinkMin": 1.2, "thinkMax": 3.2, "pickMin": 0.5, "pickMax": 1.6, "slowChance": 0.12, "slowMin": 5, "slowMax": 11,
}

UI = {
    "Đạt cấp {0} để mở Đảo Đấu Trường": "Reach level {0} to unlock Arena Island",
    "Chưa có tướng trong đội": "No hero in your team yet",
    "Hết vé hôm nay": "No tickets left today",
    "Chưa có đối thủ": "No opponent yet",
    "Món này không còn bán": "This item is no longer sold",
    "Tuần này đã đổi hết món này": "Sold out for this week",
    "Không đủ xu đấu trường": "Not enough arena coins",
    "{0} xu": "{0} coins",
    "{0} mảnh tướng nổi bật": "{0} featured hero shards",
    "Bạn": "You",
    "Bảng vàng": "Hall of Fame",
    "Hạng {0}/{1} · hết mùa sau {2} · top 3 có quà thêm": "Rank {0}/{1} · season ends in {2} · top 3 get bonus gifts",
    "Bục vinh quang": "Champions' Podium",
    "Bạn: {0} · {1} điểm · hạng {2} · hết mùa sau {3}": "You: {0} · {1} points · rank {2} · season ends in {3}",
    "Quà mùa trước: {0}, hạng {1}": "Last season: {0}, rank {1}",
    "Nhận quà mùa: {0} xu": "Season gifts claimed: {0} coins",
    "Từ {0} điểm": "From {0} points",
    "Hạng 1 cuối mùa": "Rank 1 at season end",
    "Top {0} cuối mùa": "Top {0} at season end",
    "Thêm vào quà bậc": "Added to the rank gifts",
    "Quầy đổi xu": "Coin Exchange",
    "Bạn có {0} xu · hàng mới sau {1}": "You have {0} coins · new stock in {1}",
    "Còn {0}/{1} lượt tuần này": "{0}/{1} left this week",
    "Hết": "Sold out",
    "Đấu trường": "Arena",
    "Hết mùa sau {0}": "Season ends in {0}",
    "Bậc cao nhất": "Top rank",
    "{0}: {1}": "{0}: {1}",
    "Sân tập: không mất vé, không tính điểm": "Training yard: no ticket, no points",
    "{0} vé": "{0} tickets",
    "+1 vé": "+1 ticket",
    "+1 VÉ": "+1 TICKET",
    "ĐỔI": "SWAP",
    "Thắng hôm nay {0}/{1}": "Wins today {0}/{1}",
    "Đối thủ tập": "Sparring partner",
    "Thắng +{0} · Thua −{1}": "Win +{0} · Lose −{1}",
    "Đối thủ khác": "New partner",
    "Đổi ({0})": "Swap ({0})",
    "Đấu tập": "Spar",
    "Đánh · 1 vé": "Fight · 1 ticket",
    "Lực chiến {0} (đội bạn {1})": "Power {0} (your team {1})",
    "Thắng: +{0} điểm, {1} xu. Thua: −{2} điểm (không tụt bậc), {3} xu.": "Win: +{0} points, {1} coins. Lose: −{2} points (never below your rank), {3} coins.",
    "Đấu tập không mất vé, không tính điểm, không có thưởng.": "Sparring costs no ticket, gives no points and no rewards.",
    "Hết lượt đổi đối thủ hôm nay": "No opponent swaps left today",
    "Thêm 1 vé đấu": "1 arena ticket added",
    "Sân tập: {0}": "Training yard: {0}",
    "Đấu trường · {0}: {1}": "Arena · {0}: {1}",
    "Điểm hạng": "Rank points",
    "Chuỗi {0}": "Streak {0}",
    "Xu đấu trường": "Arena coins",
    "Mốc ngày": "Daily goal",
    "Lên bậc {0}! Cuối mùa nhận quà theo bậc.": "Promoted to {0}! Rank gifts arrive at season end.",
    "Hạng {0} trên bảng mùa.": "Rank {0} on the season board.",
    "Thua nhưng không tụt bậc: điểm giữ ở mốc bậc.": "Lost, but you keep your rank: points stay at the rank floor.",
    "Thử đội khắc hệ tướng đại diện của đối thủ, hoặc chọn đối thủ dễ hơn.": "Try a team that counters the opponent's lead hero, or pick an easier opponent.",
    "Đấu lại": "Spar again",
    "Về Đấu trường": "Back to Arena",
    "Đảo Đấu Trường": "Arena Island",
    "Các nhà thám hiểm từ khắp năm đảo ghé đây so tài. Mỗi trận thắng cho điểm hạng và Xu Đấu Trường; mỗi tuần một mùa, cuối mùa nhận quà theo bậc.":
        "Explorers from all five islands come here to test their teams. Every win gives rank points and Arena Coins; each week is a season, with rank gifts at the end.",
    "Mỗi ngày có vé đánh miễn phí. Chọn đối thủ dễ để chắc thắng, khó để được nhiều điểm hơn.":
        "You get free tickets every day. Pick an easy opponent for a safe win, a hard one for more points.",
    "Vào đảo": "Enter the island",
    "Còn {0} vé": "{0} tickets left",
    "Hạng {0}": "Rank {0}",
    "{0} · {1} điểm": "{0} · {1} points",
    "Sân tập": "Training Yard",
    "Đấu tập, không mất vé": "Spar, no ticket needed",
    "Đảo Đấu Trường đã mở!": "Arena Island is open!",
    # luật cúp + tìm trận, sân tập riêng (2026-11-30)
    "Bạn: {0} · {1} cúp · hạng {2} · hết mùa sau {3}": "You: {0} · {1} trophies · rank {2} · season ends in {3}",
    "Các nhà thám hiểm từ khắp năm đảo ghé đây so tài. Mỗi trận thắng cho cúp và Xu Đấu Trường; mỗi tuần một mùa, cuối mùa nhận quà theo bậc.":
        "Explorers from all five islands come here to test their teams. Every win gives trophies and Arena Coins; each week is a season, with rank gifts at the end.",
    "Cùng bậc {0} · quanh {1} cúp": "Same rank {0} · around {1} trophies",
    "Cúp": "Trophies",
    "Cúp càng cao đối thủ càng mạnh. Nâng cấp, lên sao đội hoặc đổi đội khắc hệ rồi tìm trận lại.":
        "The more trophies, the stronger the opponents. Level up, star up or bring a counter team, then search again.",
    "Huỷ": "Cancel",
    "Mạnh": "Strong",
    "Mỗi ngày có vé đánh miễn phí. Bấm Tìm trận để ghép với người cùng mức cúp; cúp càng cao, đối thủ càng mạnh.":
        "You get free tickets every day. Tap Find Match to meet someone with similar trophies; the more trophies, the stronger the opponents.",
    "Mở rộng phạm vi tìm…": "Widening the search…",
    "Ngang": "Even",
    "Sân tập: không mất vé, không tính cúp, không thưởng": "Training yard: no ticket, no trophies, no rewards",
    "Sẵn sàng": "Ready",
    "Thua nhưng không tụt bậc: cúp giữ ở mốc bậc.": "Lost, but you keep your rank: trophies stay at the rank floor.",
    "Thắng +{0} cúp · Thua −{1} cúp": "Win +{0} trophies · Lose −{1} trophies",
    "Tìm trận": "Find match",
    "TÌM TRẬN": "FIND MATCH",
    "ĐẤU TẬP": "SPAR",
    "Từ {0} cúp": "From {0} trophies",
    "Vào trận sau {0}": "Battle in {0}",
    "Về Sân tập": "Back to Training Yard",
    "Yếu": "Weak",
    "{0} cúp": "{0} trophies",
    "{0} · lực chiến {1} (đội bạn {2})": "{0} · power {1} (your team {2})",
    "{0} · {1} cúp": "{0} · {1} trophies",
    "{0} · {1} cúp · cấp {2}": "{0} · {1} trophies · level {2}",
    "Đang tìm đối thủ": "Searching for an opponent",
    "Đã ghép trận": "Match found",
    "Đã tìm thấy đối thủ!": "Opponent found!",
    "Đấu trường: {0}": "Arena: {0}",
    "Đấu tập không mất vé, không tính cúp, không có thưởng.": "Sparring costs no ticket, gives no trophies and no rewards.",
    "Đội tập {0}": "{0} sparring team",
    # trận xếp hạng như PvP thật: đồng hồ lượt, đồng xu, lời chào (2026-11-30)
    "Tung đồng xu…": "Flipping a coin…",
    "Bạn đi trước!": "You go first!",
    "Đối thủ đi trước!": "Opponent goes first!",
    "Lượt đầu của bạn chỉ chọn {0} thẻ": "Your first turn has only {0} pick",
    "Lượt đầu của đối thủ chỉ chọn {0} thẻ": "The opponent's first turn has only {0} pick",
    "BẠN": "YOU",
    "ĐỐI THỦ": "RIVAL",
    "Hết giờ! Máy chọn nốt lượt này": "Time's up! Auto-picking the rest of this turn",
    "Đấu trường · {0} · {1} cúp": "Arena · {0} · {1} trophies",
    "Chào nhé!": "Hi there!",
    "Chúc may mắn!": "Good luck!",
    "Đánh hay nha!": "Have a good game!",
    "Hello!": "Hello!",
    "Kèo này căng đây": "This one's gonna be close",
    "GLHF": "GLHF",
    # người dẫn trận ở sân đấu, sân tập chỉ tướng đã biết (2026-11-30)
    "Đang tìm đối thủ xứng tầm…": "Looking for a worthy opponent…",
    "Chưa sẵn sàng à? Tôi đợi!": "Not ready yet? I'll wait!",
    "Đối thủ đã tới: {0}!": "Here comes {0}!",
    "Trận đấu bắt đầu!": "Let the battle begin!",
    "{0}!": "{0}!",
    "Thắng đẹp lắm! Khán giả phát cuồng rồi!": "What a win! The crowd goes wild!",
    "Thua keo này, ta bày keo khác!": "Lost this one? There's always the next!",
    "Chào mừng tới Đấu Trường!": "Welcome to the Arena!",
    "Khán giả đã đông đủ, ai lên sàn nào?": "The stands are full, who's stepping in?",
    "Hôm nay ai sẽ leo bậc đây?": "Who's climbing the ranks today?",
    "Mỗi ngày có {0} vé đánh miễn phí!": "{0} free tickets every day!",
    "Cúp càng cao, đối thủ càng mạnh!": "More trophies, tougher rivals!",
    "Thắng {0} trận trong ngày có mảnh tướng nổi bật!": "Win {0} today for featured hero shards!",
    "Chạm sân để đổi đội!": "Tap the sand to change your team!",
    "Bảng vàng đang chờ tên bạn!": "The Hall of Fame awaits your name!",
    "Xu Đấu Trường đổi được đá tiến hóa ở quầy!": "Trade Arena Coins for evolution stones at the stall!",
    "Chưa gặp tướng hệ {0}: đánh ải đảo {0} hoặc mở khoá tướng hệ này": "No {0} heroes met yet: clear {0} island stages or unlock one",
    "Đấu xếp hạng với các nhà thám hiểm khác, leo bậc mỗi tuần, đổi xu lấy đá tiến hóa và mảnh tướng. Chạm nút Đấu trường ở hàng dưới.":
        "Fight ranked battles against other explorers, climb the ranks every week and trade coins for evolution stones and hero shards. Tap the Arena button below.",
}


def read(path):
    raw = open(path, "rb").read()
    bom = raw.startswith(b"\xef\xbb\xbf")
    t = raw.decode("utf-8-sig")
    return t, bom, "\r\n" in t


def write(path, t, bom, crlf):
    if crlf:
        t = t.replace("\n", "\r\n")
    with open(path, "w", encoding="utf-8-sig" if bom else "utf-8", newline="") as f:
        f.write(t)


def balance(check):
    t, bom, crlf = read(BAL)
    t = t.replace("\r\n", "\n")
    data = json.loads(t)
    notes = []
    block = ' "arena": ' + json.dumps(ARENA, ensure_ascii=False, separators=(", ", ": ")) + ",\n"
    if "arena" not in data:
        i = t.index('\n "casino": ')
        t = t[:i + 1] + block + t[i + 1:]
        notes.append("thêm khối arena (trước casino)")
    elif data["arena"] != ARENA:
        # khối arena của mình nằm trên một dòng: thay cả dòng (luật cúp 2026-11-30 thay luật ba ô dễ / vừa / khó)
        i = t.index('\n "arena": ') + 1
        j = t.index("\n", i) + 1
        t = t[:i] + block + t[j:]
        notes.append("thay khối arena")
    if "arena_ticket" not in data.get("ads", {}).get("limits", {}):
        i = t.index('\n "ads": ')
        j = t.index('"limits": {', i)
        k = t.index("}", j)
        t = t[:k].rstrip() + ', "arena_ticket": 3' + t[k:]
        notes.append("ads.limits.arena_ticket = 3")
    d2 = json.loads(t)  # kiểm hợp lệ
    assert d2["arena"] == ARENA and d2["ads"]["limits"]["arena_ticket"] == 3
    assert list(d2.keys())[-1] == "casino", "casino phải là khối cuối (gen_casino.py)"
    print("balance.json:", ", ".join(notes) if notes else "đã có")
    if notes and not check:
        write(BAL, t, bom, crlf)


def loc(check):
    t, bom, crlf = read(EN)
    d = json.loads(t)
    was_sorted = list(d.keys()) == sorted(d.keys())
    n = 0
    for k, v in UI.items():
        if k not in d:
            d[k] = v
            n += 1
    print("ui.json: +", n, "khoá")
    if n and not check:
        if was_sorted:
            d = dict(sorted(d.items()))
        write(EN, json.dumps(d, ensure_ascii=False, indent=1) + "\n", bom, crlf)


if __name__ == "__main__":
    chk = "--check" in sys.argv
    balance(chk)
    loc(chk)

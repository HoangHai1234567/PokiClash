# -*- coding: utf-8 -*-
"""Bản tiếng Anh cho câu mới của FTUE Đảo Đấu Trường (GD_Claude/40 mục 8). Chỉ THÊM khoá chưa có vào Resources/Loc/en/ui.json, đọc file
mới nhất ngay lúc ghi (nhiều phiên cùng thêm khoá), giữ nguyên thứ tự và cách viết của file.

    py -3 -I loc_en.py check   -> báo khoá nào thiếu
    py -3 -I loc_en.py apply   -> thêm khoá thiếu
"""
import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
UI = os.path.join(PROJ, "Assets", "Resources", "Loc", "en", "ui.json")

EN = {
    "Chạm Đấu trường để ra đảo.": "Tap Arena to sail to the island.",
    "Cốc cô cồ! Chào mừng tới Đảo Đấu Trường! Tôi là Gà Cồ, người dẫn trận ở đây.":
        "Cock-a-doodle-doo! Welcome to Arena Island! I'm Rocco, your match announcer.",
    "Đây là Đấu trường. Mỗi ngày {0} vé miễn phí: ghép trận với người cùng mức cúp, thắng có cúp và Xu Đấu Trường.":
        "This is the Arena. {0} free tickets every day: get matched with players at your trophy level, win trophies and Arena coins.",
    "Bên kia là Sân tập: đánh thử với đội tập, không mất vé, không mất cúp.":
        "Over there is the Training Yard: spar with practice teams, no tickets, no trophies lost.",
    "Vào Đấu trường đánh trận đầu tiên nào!": "Step into the Arena for your first match!",
    "Xu Đấu Trường đổi ở Quầy đổi xu: đá tiến hóa, đá tiềm năng, đá tinh, mảnh tướng nổi bật. Hàng mới mỗi thứ Hai.":
        "Spend Arena coins at the Coin Exchange: Evolution Stones, Potential Stones, Crystals, featured hero shards. New stock every Monday.",
    "Bảng vàng: {0} nhà thám hiểm cùng đua một mùa. Top 3 cuối mùa có quà thêm!":
        "Hall of Fame: {0} explorers race through each season. The top 3 at season end get extra prizes!",
    "Bục vinh quang: mỗi mùa một tuần, hết vào thứ Hai. Cuối mùa nhận quà theo bậc; trên {0} cúp thì mùa sau giữ một nửa phần dư.":
        "Champions' Podium: each season lasts a week and ends on Monday. Season prizes go by your final tier; above {0} trophies, you keep half the extra next season.",
    "Lần đầu lên sàn hả? Để Gà Cồ chỉ cho!": "First time in the ring? Let Rocco show you around!",
    "Bảng điểm: bậc và cúp của bạn. Thắng cộng cúp, thua trừ cúp; đủ cúp thì lên bậc, từ Đồng tới Huyền Thoại.":
        "The scoreboard shows your tier and trophies. Wins add trophies, losses take some away; enough trophies and you climb a tier, from Bronze to Legend.",
    "Mỗi trận tốn 1 vé. Mỗi ngày có {0} vé miễn phí, mai lại có vé mới.":
        "Each match costs 1 ticket. You get {0} free tickets a day, and fresh ones tomorrow.",
    "Bấm Tìm trận: tôi sẽ ghép bạn với người cùng mức cúp!": "Tap Find match: I'll pair you with someone at your trophy level!",
    "Thắng đẹp lắm!": "Beautiful win!",
    "Thanh này đếm trận thắng hôm nay: thắng {0} trận có quà thêm, như đá tiềm năng và mảnh tướng nổi bật.":
        "This bar counts today's wins: win {0} matches for bonus gifts like Potential Stones and featured hero shards.",
    "Thua keo này thì nâng cấp, lên sao hoặc đổi đội rồi đấu lại. Chạm sân hay nút Đổi đội để đổi.":
        "Lost this one? Level up, add stars or switch teams, then go again. Tap the sand or Change team to switch.",
    "Hết vé hôm nay rồi! Mai có {0} vé mới.": "Out of tickets for today! {0} new ones arrive tomorrow.",
    "Xem quảng cáo được thêm vé, hoặc ra Sân tập đánh không cần vé.":
        "Watch an ad for an extra ticket, or spar at the Training Yard, no ticket needed.",
    "Ra Sân tập đánh thử thì không cần vé.": "Sparring at the Training Yard needs no ticket.",
    "Đối thủ cúp cao hơn thì thắng được nhiều cúp hơn, thua mất ít hơn. Lực chiến đỏ: đội họ mạnh hơn bạn; xanh: yếu hơn.":
        "Beat a higher-trophy opponent for more trophies; lose and you drop fewer. Red power: their team is stronger than yours; green: weaker.",
    "Đồng xu chọn bạn đi trước! Bên đi trước lượt đầu chỉ chọn {0} thẻ cho công bằng.":
        "The coin says you go first! To keep it fair, the first player picks only {0} card on their opening turn.",
    "Đối thủ đi trước, lượt đầu họ chỉ chọn {0} thẻ. Đồng hồ đỏ là lúc họ đang nghĩ.":
        "Your opponent goes first, picking only {0} card on their opening turn. The red clock means they're thinking.",
    "Mỗi lượt có {0} giây, chỉ đếm lúc bạn chọn được. Còn {1} giây thì đồng hồ đỏ; hết giờ máy chọn nốt.":
        "Each turn has {0} seconds, counted only while you can pick. At {1} seconds the clock turns red; when time's up, the game picks for you.",
    "Thắng! +{0} cúp và {1} Xu Đấu Trường. Xu đổi đồ ở Quầy đổi xu trên đảo.":
        "Victory! +{0} trophies and {1} Arena coins. Spend coins at the Coin Exchange on the island.",
    "Thua mất {0} cúp, vẫn được {1} xu. Trận sau ghép theo cúp mới của bạn.":
        "You lost {0} trophies but still earned {1} coins. Your next match is set by your new trophy count.",
    "Sân tập đây! Chọn hệ của đội tập ở hàng này. Hệ có ổ khoá là chưa gặp tướng hệ đó.":
        "Welcome to the Training Yard! Pick the practice team's element in this row. A lock means you haven't met a hero of that element yet.",
    "Yếu, Ngang, Mạnh: đội tập yếu hơn, ngang hay mạnh hơn đội bạn.":
        "Weak, Even, Strong: the practice team is weaker than, equal to or stronger than yours.",
    "Đấu tập không mất vé, không tính cúp, không có thưởng: cứ thử đội mới, thử khắc hệ thoải mái!":
        "Sparring costs no tickets, counts no trophies and gives no rewards: try new teams and element counters freely!",
    "Hết mùa rồi! Quà theo bậc cuối mùa đây, bấm Nhận. Trên {0} cúp thì mùa mới giữ một nửa phần dư.":
        "The season is over! Here are your prizes for your final tier, tap Claim. Above {0} trophies, you keep half the extra next season.",
    "Mỗi ngày {0} vé miễn phí (xem quảng cáo thêm tối đa {1} vé). Bấm Tìm trận để ghép với người cùng mức cúp: thắng cộng cúp, thua trừ cúp; cúp càng cao đối thủ càng mạnh.":
        "{0} free tickets every day (watch ads for up to {1} more). Tap Find match to face someone at your trophy level: wins add trophies, losses take some away; the more trophies, the tougher the opponents.",
    "Mỗi lượt {0} giây, hết giờ máy chọn nốt. Đồng xu chọn bên đi trước; bên đi trước lượt đầu chỉ chọn {1} thẻ.":
        "Each turn has {0} seconds; when time's up, the game picks for you. A coin toss decides who goes first; the first player picks only {1} card on their opening turn.",
    "Thắng {0} trận trong ngày có quà thêm. Xu Đấu Trường đổi ở Quầy đổi xu, hàng mới mỗi thứ Hai.":
        "Win {0} matches in a day for bonus gifts. Spend Arena coins at the Coin Exchange, restocked every Monday.",
    "Mùa dài một tuần, hết vào thứ Hai: nhận quà theo bậc cuối mùa, top 3 bảng vàng có quà thêm; trên {0} cúp thì mùa sau giữ một nửa phần dư.":
        "A season lasts a week and ends on Monday: prizes go by your final tier, and the Hall of Fame top 3 get extra; above {0} trophies, you keep half the extra next season.",
    "Sân tập: đánh thử với đội tập theo hệ, không mất vé, không tính cúp.":
        "Training Yard: spar with practice teams by element, no tickets, no trophies.",
    "Đấu trường: {0} · bỏ trận là thua": "Arena: {0} · leaving counts as a loss",
    "Đấu trường: cúp càng cao, đối thủ càng mạnh. Thua thì đổi đội khắc hệ rồi đấu lại.":
        "Arena: the more trophies, the tougher the opponents. Lost? Switch to a team that counters them and go again.",
}


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "check"
    with open(UI, encoding="utf-8") as f:
        raw = f.read()
    ui = json.loads(raw)
    missing = [k for k in EN if k not in ui]
    print("thiếu", len(missing), "/", len(EN))
    if mode != "apply" or not missing:
        return
    # đọc lại ngay trước khi ghi (phiên khác có thể vừa thêm khoá)
    with open(UI, encoding="utf-8") as f:
        ui = json.loads(f.read())
    for k in EN:
        if k not in ui:
            ui[k] = EN[k]
    with open(UI, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(ui, ensure_ascii=False, indent=1) + "\n")
    print("đã thêm", len([k for k in missing]))


if __name__ == "__main__":
    main()

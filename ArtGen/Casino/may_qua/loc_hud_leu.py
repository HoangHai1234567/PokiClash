# Bản dịch tiếng Anh cho chuỗi mới của HUD lều Casino (2026-12-04: bộ cược ở hàng đáy, chip Hũ bàn mở popup thông tin, dải kết quả,
# popup Bảng trả của Máy Quả). Chỉ THÊM khoá chưa có vào Assets/Resources/Loc/en/ui.json, cùng cách ghi với loc_may_qua.py (đọc file mới
# nhất ngay lúc ghi, giữ BOM / xuống dòng / thứ tự).
# Chạy: py -3 -I loc_hud_leu.py
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import loc_may_qua as base  # noqa: E402

base.ADD = {
    # HUD chung (CasinoTableHud, Editor/CasinoTableHudMenu, CasinoGuide)
    "Hũ bàn": "Table jar",
    "Mức cược": "Bet level",
    "Tướng khách mời": "Guest hero",
    "Đã cược": "Wagered",
    "Ván có thưởng còn": "Prize rounds left",
    "Còn {0} ván có thưởng": "{0} prize rounds left",
    "Hết ván có thưởng hôm nay": "No prize rounds left today",
    "Lượt đầu miễn phí": "First round free",
    "Mảnh tướng có trong Hũ bàn bậc cao": "Hero shards are in higher-tier jars",
    "Mọi bi đã cược (thắng hay thua) đổ vào hũ. Hũ đầy nhận:": "Every ball you bet (win or lose) fills the jar. A full jar gives:",
    "Chạm ô Hũ bàn góc trên bên trái để xem mức cược, quà hũ và nút Cách chơi.":
        "Tap the Table jar at the top left to see bet levels, jar rewards and How to play.",
    # Máy Quả (SlotScene)
    "Lượt đầu miễn phí!": "First spin free!",
    "Trượt không mất gì, trúng thì nhận phần lời": "A miss costs nothing, a win pays out",
    "Quay tập cho vui": "Practice spins for fun",
    "Hết lượt có thưởng hôm nay": "No prize spins left today",
    "Nhanh: bật": "Fast: on",
    "Nhanh: tắt": "Fast: off",
    "+{0} lượt miễn phí!": "+{0} free spins!",
    "Không trúng": "No win",
    "Trượt": "Miss",
    "quay tập, không nhận": "practice, no payout",
    # Bảng trả (SlotPayTable, Editor/CasinoSlotMenu)
    "5 đường trúng": "5 win lines",
    "Sao thay được mọi hình, trừ Rương": "Star replaces any symbol except Chest",
    "Thêm {0} mảnh tướng khách mời (theo mức cược)": "Plus {0} guest hero shards (by bet level)",
    "Huy hiệu khách mời": "Guest badge",
    "Ba viên bi": "Three balls",
    "Ba {0}": "Three {0}",
    "Ba ngọc cùng một hệ": "Three gems of one element",
    "×{0}": "×{0}",
    "{0} lượt": "{0} spins",
    "Hai Rương ở đâu cũng được: × tổng cược": "Two Chests anywhere: × total bet",
    "Ba Rương: lượt quay miễn phí cùng mức cược": "Three Chests: free spins at the same bet",
    "Cược {0} bi chia 5 đường, mỗi đường {1} bi: trúng trả × số này": "{0}-ball bet split over 5 lines, {1} balls each: wins pay × this",
    "Đường trúng trả × cược mỗi đường. Cược {0} bi chia đều 5 đường ({1} bi mỗi đường).":
        "Line wins pay × the bet per line. A {0}-ball bet is split over 5 lines ({1} balls per line).",
}

if __name__ == "__main__":
    base.merge()

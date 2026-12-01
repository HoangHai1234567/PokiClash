# Lượt 2026-12-01: game hiện tại (sau J2), 500 người, chạy --ngay 90. So với J2 game có thêm: Đảo Đấu Trường (runner ArenaVisit),
# túi bi (BallBag), ô đội 3 ở cấp 100 (trước 200), nộ đầu lượt, stages.json mới (hàng bù 3 ô), popup "Sắp hết bi", bậc 3 nạp đầu thêm trứng.
# Chạy trước khi runner có "quay lại hái sau khi thả bi" (sim.reharvest): giữ false để chạy lại ra đúng số cũ. Bản có quay lại hái: N4.
def patch(b):
    b["sim"] = {"reharvest": False}

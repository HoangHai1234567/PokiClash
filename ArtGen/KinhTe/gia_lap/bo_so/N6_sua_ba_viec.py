# Lượt 2026-12-01 sau khi làm ba việc người dùng chọn (theo đề xuất của vòng 4): sàn lực chiến Đấu Trường (arena.powerFloor 0,8),
# nhắc về Nhà khi túi còn chỗ mà Nhà ngừng ra bi (runner đã giả định quay lại hái: sim.reharvest mặc định), Gói Tiến Hóa khi bấm Tiến hóa
# thiếu đá (runner EvoTap). So cặp với N5_game_hai_lai (game trước ba việc, cùng hạt giống).
def patch(b):
    b["arena"]["powerFloor"] = 0.8  # lúc chạy game đang 0,8; sau người dùng chốt 1,0 (N8) nên ghi rõ để chạy lại ra đúng số


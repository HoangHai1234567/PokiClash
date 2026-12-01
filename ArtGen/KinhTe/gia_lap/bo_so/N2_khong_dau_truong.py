# Đối chứng của N1_game_1201 (2026-12-01): y như game hiện tại nhưng người chơi ảo không ra Đảo Đấu Trường. Cùng hạt giống với N1,
# chênh giữa hai lượt là phần Đấu Trường đóng góp.
def patch(b):
    b["sim"] = {"arena": False, "reharvest": False}  # reharvest: như N1

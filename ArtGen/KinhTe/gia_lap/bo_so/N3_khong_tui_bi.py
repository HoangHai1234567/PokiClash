# Đối chứng của N1_game_1201 (2026-12-01): y như game hiện tại nhưng túi bi (BallBag) gần như không có trần (1 trăm triệu; nhân hệ
# số Thẻ Tuần, Thẻ Phiêu Lưu vẫn chưa tràn int). Chênh giữa hai lượt là phần túi bi làm chậm.
def patch(b):
    b["trees"]["ballCap"] = 100000000
    b["trees"]["ballCapPerTree"] = 0
    b["sim"] = {"reharvest": False}  # như N1 (không có trần túi thì cờ này không đổi gì)

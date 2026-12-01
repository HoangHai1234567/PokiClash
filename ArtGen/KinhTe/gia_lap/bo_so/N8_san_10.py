# Thí nghiệm 2026-12-01: như N6_sua_ba_viec nhưng sàn lực chiến Đấu Trường 1,0. N6 (0,8) cho thấy tỉ lệ thắng rất dốc theo lực chiến:
# bot 80–100% lực chiến mình thì người chơi vẫn thắng 87–99%, bot 100–125% thì 25–69%; sàn 0,8 gần như không đổi gì.
# Người dùng chốt 1,0 nên game hiện tại (balance.json) đã là 1,0: lượt này đúng game sau vòng 5.
def patch(b):
    b["arena"]["powerFloor"] = 1.0

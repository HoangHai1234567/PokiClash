# Tờ bố cục cho ảnh gốc rig lão Quạ (Chợ Đen bản rig, 2026-12-04). Khung 2:3 1024 x 1536 như ảnh gốc rig Lão Mực, nền xanh lơ
# #3AD0FF (màu nền ảnh rig). Mảng màu phẳng chỉ chỉ chỗ, GPT không vẽ:
#   đỏ = đầu + mũ; tím sẫm = cổ áo đứng sau đầu; xanh = hai vạt áo mở (mặt lót), mép trên của vạt là mép trước viền vàng chạy từ cổ
#   ra tới tay; xanh nhạt = 6 túi; đỏ rượu = thân (gi lê) + hai chân; nâu = giày; trắng = hai bàn tay găng nắm góc trên ngoài.
# Tay nằm khuất sau vạt (vạt căng từ vai tới bàn tay che cánh tay), giữa hai vạt không có mảnh áo nào.
# Chạy: py -3 -I bo_cuc_rig.py  -> bo_cuc_rig.png cạnh script
import os
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1024, 1536
CYAN = (58, 208, 255)
im = Image.new("RGB", (W, H), CYAN)
d = ImageDraw.Draw(im)

RED = (220, 40, 40)
COLLAR = (90, 30, 110)
FLAP = (40, 60, 170)
POCKET = (120, 170, 240)
BODY = (130, 20, 40)
SHOE = (120, 70, 30)
WHITE = (255, 255, 255)


def mirror(pts):
    return [(W - x, y) for x, y in pts]


# cổ áo đứng sau đầu
d.polygon([(372, 300), (652, 300), (676, 480), (348, 480)], fill=COLLAR)
# vạt trái: góc tay (118, 470) -> theo mép trên vào cổ (448, 470) -> mép trong dọc thân xuống gấu (412, 1405) -> gấu ra (78, 1415)
flap_l = [(112, 452), (452, 462), (440, 540), (414, 1405), (76, 1418), (92, 520)]
d.polygon(flap_l, fill=FLAP)
d.polygon(mirror(flap_l), fill=FLAP)
# 6 túi
for y0 in (610, 872, 1134):
    d.rounded_rectangle([118, y0, 376, y0 + 196], 26, fill=POCKET)
    d.rounded_rectangle([W - 376, y0, W - 118, y0 + 196], 26, fill=POCKET)
# thân + gi lê
d.rounded_rectangle([440, 462, 584, 930], 40, fill=BODY)
# hai chân có khe giữa
d.rounded_rectangle([452, 900, 500, 1420], 20, fill=BODY)
d.rounded_rectangle([524, 900, 572, 1420], 20, fill=BODY)
# giày
d.ellipse([398, 1400, 512, 1470], fill=SHOE)
d.ellipse([512, 1400, 626, 1470], fill=SHOE)
# đầu + mũ (lông vũ chìa lên bên trái)
d.ellipse([392, 210, 640, 450], fill=RED)
d.polygon([(600, 330), (720, 372), (606, 400)], fill=RED)           # mỏ chĩa sang phải
d.ellipse([292, 160, 732, 290], fill=RED)                              # vành mũ
d.rounded_rectangle([400, 70, 624, 230], 40, fill=RED)                # chóp mũ
d.polygon([(410, 160), (330, 40), (370, 30), (440, 140)], fill=RED)    # lông vũ
# hai bàn tay găng ở góc trên ngoài
d.ellipse([62, 400, 192, 530], fill=WHITE)
d.ellipse([W - 192, 400, W - 62, 530], fill=WHITE)

im.save(os.path.join(HERE, "bo_cuc_rig.png"))
print("ok", os.path.join(HERE, "bo_cuc_rig.png"))

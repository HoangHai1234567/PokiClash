# -*- coding: utf-8 -*-
"""Sơ đồ bố cục của CÁO HỔ PHÁCH (mã làm việc ho_phach): tướng khởi đầu MỚI của đảo Thổ, thay hình Thạch Giáp ở suất ải 1 (id
`thach_nhan`, giữ id, thẻ, chỉ số). Người dùng 2026-11-29 (đợt 5 tướng khởi đầu, GD_Claude/38): "tướng hệ thổ nên làm lại 1 con khác đẹp
hơn"; duyệt đề xuất của Claude: cáo sa mạc tai to, đuôi + tai có tinh thể hổ phách, mặt quả quyết (đảo Thổ chưa có thú có lông).

Rig con gốc: `monster_3433` (cáo trắng sáu đuôi, vòng cổ dây thừng, chuông; kho D:/RefAnimation/SwordxStaff, scan/monster_3433/
att_idle0.json quét 2026-11-29). Xương, lưới, chuyển động gốc của nhà phát hành game tham khảo: chỉ dùng nội bộ, không đăng công khai.
KHÔNG đính ảnh con gốc cho GPT: sơ đồ này chỉ có khối từng part ở khung 0 idle_01, tô phẳng theo màu THIẾT KẾ MÌNH, để GPT lấy chỗ đặt, cỡ,
thứ tự chồng; không mang nét, hoa văn, màu của con gốc.

    py -3 -I ArtGen/Spine/ho_phach_bo_cuc.py   → inbox/ho_phach_1/mau/bo_cuc.png (+ bo_cuc_khung.json khung từng nhóm)
"""
import json
import os
import sys

import cv2
import numpy as np
from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
SCAN = r"D:/RefAnimation/SwordxStaff/scan/monster_3433/att_idle0.json"
ATLAS = r"D:/RefAnimation/SwordxStaff/web/assets/Monster/monster_3433/monster_3433.png"
OUT = os.path.join(HERE, "inbox", "ho_phach_1", "mau")
W, H = 1536, 1024
NEN = (58, 224, 58)   # nền xanh lá #3AE03A: cáo cát + hổ phách không dùng màu này (skill pokiclash-spine-rig mục 000)
MAU = {
    "duoi": (240, 168, 60),     # đuôi → đuôi lông cát, chóp tinh thể hổ phách
    "than": (226, 178, 106),    # thân, đầu, bốn chân: lông cát vàng
    "bung": (246, 230, 196),    # lông ngực
    "tai": (210, 150, 80),      # tai to
    "chuoi": (128, 104, 88),    # vòng cổ dây thừng → chuỗi hạt đá
    "ngoc": (246, 152, 40),     # chuông → viên hổ phách
    "dai": (176, 96, 64),       # dải lụa → dải vải đất nung
    "vong": (150, 122, 100),    # vòng chân → vòng đá
}
VAI = {}
for i in range(1, 7):
    VAI[f"P_weiba_0{i}"] = "duoi"
    VAI[f"P_erduo_0{i}"] = "tai"
for s in ("P_zuotui_01", "P_zuotui_02", "P_zuotui_03", "P_youtui_01", "P_youtui_02", "P_youtui_03", "P_zuoshou_01", "P_youshou_01",
          "P_shenti", "P_tou"):
    VAI[s] = "than"
VAI.update({"P_mao_01": "bung", "P_xiangquan_01": "chuoi", "P_xiangquan_02": "chuoi", "P_xiangquan_03": "chuoi", "P_lingdang": "ngoc",
            "P_piaodai_01": "dai", "P_tuishi_01": "vong", "P_tuishi_02": "vong"})
NHOM = {"dau": ["P_tou"], "than": ["P_shenti"], "duoi": [f"P_weiba_0{i}" for i in range(1, 7)], "tai": [f"P_erduo_0{i}" for i in range(1, 7)],
        "chan_truoc_gan": ["P_youshou_01"], "chan_truoc_xa": ["P_zuoshou_01"], "chan_sau_gan": ["P_youtui_01", "P_youtui_02", "P_youtui_03"],
        "chan_sau_xa": ["P_zuotui_01", "P_zuotui_02", "P_zuotui_03"], "vong_co": ["P_xiangquan_01", "P_xiangquan_02", "P_xiangquan_03"],
        "chuong": ["P_lingdang"], "long_nguc": ["P_mao_01"], "dai": ["P_piaodai_01"], "vong_chan": ["P_tuishi_01", "P_tuishi_02"]}


def main():
    global ALPHA, AW, AH
    d = json.load(open(SCAN, encoding="utf-8"))
    atlas = np.array(Image.open(ATLAS).convert("RGBA"))
    ALPHA = atlas[:, :, 3].copy()
    AH, AW = ALPHA.shape
    atts = sorted([a for a in d["atts"] if a.get("xy") and a.get("tris")], key=lambda a: a["order"])
    xs = np.concatenate([np.array(a["xy"][0::2]) for a in atts])
    ys = np.concatenate([np.array(a["xy"][1::2]) for a in atts])
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    s = min((W - 2 * 150) / (x1 - x0), (H - 2 * 110) / (y1 - y0))
    ox = (W - (x1 - x0) * s) / 2 - x0 * s
    oy = (H - (y1 - y0) * s) / 2 + y1 * s

    def P(x, y):
        return np.array([x * s + ox, -y * s + oy])

    S2 = 2
    img = np.zeros((H * S2, W * S2, 3), np.uint8)
    img[:] = NEN
    khung = {}
    for a in atts:
        vai = VAI.get(a["slot"])
        if not vai:
            print("bỏ", a["slot"])
            continue
        pts = np.array([P(x, y) for x, y in zip(a["xy"][0::2], a["xy"][1::2])]) * S2
        m = np.zeros((H * S2, W * S2), np.uint8)
        t = a["tris"]
        for i in range(0, len(t), 3):
            cv2.fillPoly(m, [pts[[t[i], t[i + 1], t[i + 2]]].astype(np.int32)], 255)
        # lưới bọc hình khá sát nhưng gãy góc: làm tròn mép (mờ rồi cắt ngưỡng) cho GPT khỏi vẽ theo góc nhọn của lưới
        m = cv2.GaussianBlur(m, (0, 0), 7 * S2)
        m = np.where(m > 140, 255, 0).astype(np.uint8)
        img[m > 0] = MAU[vai]
        cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        cv2.drawContours(img, cs, -1, (60, 48, 40), 3)   # nét mảnh chia khối cho GPT đọc chỗ chồng (không phải nét viền của hình)
        ys_, xs_ = np.nonzero(m)
        if len(xs_):
            khung[a["slot"]] = [int(xs_.min() / S2), int(ys_.min() / S2), int(xs_.max() / S2), int(ys_.max() / S2)]
    out = Image.fromarray(img).resize((W, H), Image.LANCZOS)
    os.makedirs(OUT, exist_ok=True)
    out.save(os.path.join(OUT, "bo_cuc.png"))
    nhom = {}
    for k, sl in NHOM.items():
        bb = [khung[x] for x in sl if x in khung]
        if bb:
            nhom[k] = [min(b[0] for b in bb), min(b[1] for b in bb), max(b[2] for b in bb), max(b[3] for b in bb)]
    json.dump({"slot": khung, "nhom": nhom, "ti_le_px_tren_don_vi": round(s, 4)}, open(os.path.join(OUT, "bo_cuc_khung.json"), "w",
              encoding="utf-8"), ensure_ascii=False, indent=1)
    print(os.path.join(OUT, "bo_cuc.png"), "tỉ lệ", round(s, 3), "px/đv")
    for k, v in nhom.items():
        print(" ", k, v)


if __name__ == "__main__":
    main()

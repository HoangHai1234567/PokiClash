# Vá một lần (2026-12-02, người dùng chê "chân và giày chưa có độ liên kết") trên ảnh SẠCH hiện có, không chạy lại cả chuan_bi.py:
#   * ống chân: thêm lề trong suốt LEG_PAD mỗi bên (nét viền hai mép ống không bị cắt ở mép ảnh), dời left trong geo.json;
#   * giày: khoét miệng cổ giày chữ U (chuan_bi.khoet_co_giay) để ống chân thụt vào trong cổ giày.
# chuan_bi.py đã làm sẵn hai việc này cho lần dựng lại sau; script này chỉ chạy được MỘT lần (tự kiểm bề rộng ảnh ống chân).
# Sau đó: ve_vien.py -> dung_rig.py --luoi -> hoat_anh.py -> xuất .atomik.
import json, os, sys
from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import chuan_bi as C  # noqa: E402

ATOM = C.ATOM
CLEAN = os.path.join(ATOM, "images_khong_vien")
GEO = os.path.join(ATOM, "geo.json")
geo = json.load(open(GEO, encoding="utf-8"))
P = geo["parts"]
for s in ("t", "p"):
    n = f"chan_{s}"
    path = os.path.join(CLEAN, n + ".png")
    w = Image.open(path).width
    if w != C.LEG_W + 2:
        raise SystemExit(f"{n}.png rộng {w} px: đã vá rồi?")
    C.dem_ngang(path, C.LEG_PAD)
    P[n]["left"] -= C.LEG_PAD
    P[n]["w"] += 2 * C.LEG_PAD
    g = f"giay_{s}"
    y0 = C.khoet_co_giay(os.path.join(CLEAN, g + ".png"), C.LEG_X[s] - 0.5 - P[g]["left"])
    print(n, P[n], "| miệng", g, "thành từ y", y0 - C.MIENG_HAI_BEN, "tới", y0, "võng tới", y0 + C.MIENG_VONG)
json.dump(geo, open(GEO, "w", encoding="utf-8"), indent=1)

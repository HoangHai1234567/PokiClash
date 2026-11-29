# Đèn đêm các đảo trên bản đồ sảnh (người dùng 2026-11-20: "buổi đêm các đảo sáng lên và người chơi cần phải biết là click được vào đảo,
# ban ngày thì không cần sáng, chiều tối thì cần; không dùng mũi tên"; chọn cách 3 + 4: mặt nạ phát sáng + đuốc thắp).
# Đọc ảnh đảo đã tách (Assets/03 Art/Islands/sanh_dao_<hệ>.png, build_sanh.py), ghi:
#   sanh_phat_<hệ>.png : chỗ vốn là nguồn sáng của đảo (dung nham, mặt trời vàng, chuông, xoáy nước, đèn hải đăng...) giữ màu gốc, alpha
#                        theo mặt nạ; game vẽ trên lớp nhuộm đêm (shader PokiClash/UIIslandEmit) nên chỗ này không bị nhuộm tối, chập chờn
#   hub_night.json     : khung ảnh phát sáng và chỗ đặt đuốc (tỉ lệ ảnh đảo, y từ trên), menu "PokiClash/Prefab/Sảnh: đèn đêm các đảo"
# Chạy: py -3 -I ArtGen/Islands/sanh_moi/den_dem.py   (thêm --xem: ghi ảnh soi mặt nạ vào thư mục này, không ghi Assets)
import json
import os
import sys

import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
ART = os.path.join(ROOT, "Assets", "03 Art", "Islands")

# Bản đảo rời ít chi tiết (2026-11-29, ArtGen/Islands/sanh_moi/dao_rieng): khung và đuốc ghi theo toạ độ ảnh nới 1024 x 1796
# (= world_map / 2, như nuoc_dong.py), đổi ra tỉ lệ ảnh đảo theo "rect" trong hub_map.json; đảo chồng lớp nên chỗ phát sáng chỉ lấy phần
# nhìn thấy của đảo (đảo sau trong "islands" che). Bảng tỉ lệ cũ (tranh liền) xem git trước 2026-11-29.
W1, H1 = 1024, 1796
# vùng phát sáng: (khung x0, y0, x1, y1 ảnh nới, bộ lọc màu); chỉ điểm ảnh lọt cả khung lẫn màu mới sáng
EMIT = {
    "hoa": [((225, 145, 525, 470), "lava")],                         # dung nham, miệng núi lửa, hai đám lửa trên miệng
    "kim": [((735, 222, 832, 322), "gold"),                          # ông mặt trời trên tháp chuông
            ((758, 348, 802, 402), "gold")],                         # chuông vàng
    "tho": [((695, 555, 872, 700), "gold")],                         # mặt trời, mái vàng của đền
    "moc": [((118, 628, 442, 872), "glowwood")],                     # vân xoáy, sáng trên thân cây thần
    # xoáy nước là phần động "whirlpool" (IslandAnim), không có trong ảnh đảo
    "thuy": [((445, 1118, 582, 1266), "stone"),                      # cổng rồng, cột đá trắng
             ((292, 1282, 322, 1308), "lamp"),                       # buồng đèn hải đăng
             ((866, 1410, 896, 1442), "lamp")],                      # đèn cột đầu cầu tàu
}

# đuốc: (x, y chân đuốc ảnh nới, kiểu): torch = cột + chậu + lửa; lamp = chỉ ánh lửa trong đèn có sẵn trong tranh
TORCHES = {
    "hoa": [(350, 420, "torch"), (425, 420, "torch"), (555, 142, "lamp")],   # hai bên chân bậc, đèn đầu tháp cầu (bến trên)
    "kim": [(722, 442, "torch"), (848, 442, "torch")],                       # hai góc chân tháp chuông
    "tho": [(742, 758, "torch"), (818, 758, "torch")],                       # chân bậc đền, mép sân tròn
    "moc": [(212, 902, "torch"), (288, 902, "torch")],                       # chân bậc hốc cây
    "thuy": [(455, 1283, "torch"), (594, 1283, "torch"), (307, 1295, "lamp"), (884, 1426, "lamp")],
}


def load_hub():
    return json.load(open(os.path.join(ART, "hub_map.json"), encoding="utf-8"))


def to_ratio(isl, x, y):
    u0, v0, u1, v1 = isl["rect"]
    return (x / W1 - u0) / (u1 - u0), (y / H1 - v0) / (v1 - v0)


def visible(hub, zone, H, W):
    """Mặt nạ phần nhìn thấy của ảnh đảo zone (cỡ H x W): bỏ chỗ các đảo vẽ sau đè lên."""
    isls = hub["islands"]
    i = next(k for k, it in enumerate(isls) if it["zone"] == zone)
    u0, v0, u1, v1 = isls[i]["rect"]
    vis = np.ones((H, W), bool)
    for it in isls[i + 1:]:
        a = np.asarray(Image.open(os.path.join(ART, it["sprite"] + ".png")).convert("RGBA"))[..., 3] > 128
        p0, q0, p1, q1 = it["rect"]
        # khung của đảo sau theo px ảnh đảo này (cùng tỉ lệ px bản đồ)
        sx, sy = W / (u1 - u0), H / (v1 - v0)
        X0, Y0 = round((p0 - u0) * sx), round((q0 - v0) * sy)
        X1, Y1 = X0 + a.shape[1], Y0 + a.shape[0]
        cx0, cy0, cx1, cy1 = max(0, X0), max(0, Y0), min(W, X1), min(H, Y1)
        if cx0 >= cx1 or cy0 >= cy1:
            continue
        vis[cy0:cy1, cx0:cx1] &= ~a[cy0 - Y0:cy1 - Y0, cx0 - X0:cx1 - X0]
    return vis


def color_mask(rgb, kind):
    r, g, b = (rgb[..., i].astype(np.int16) for i in range(3))
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    sat = (mx - mn) / np.maximum(mx, 1)
    # đỏ phải trội hơn lục: không lấy cỏ, lá vàng xanh
    if kind == "lava":  # cam, vàng rực: đỏ cao, lam thấp
        return (r > 205) & (g > 70) & (b < 120) & (r - b > 130) & (sat > 0.55) & (r >= g - 2)
    if kind == "gold":  # vàng kim (không lấy cát vàng nhạt: lam thấp, bão hoà cao)
        return (r > 200) & (g > 140) & (b < 95) & (sat > 0.6) & (r >= g - 2)
    if kind == "glowwood":  # vệt sáng cam nhạt trên thân cây (không lấy nâu sẫm, lá xanh)
        return (r > 215) & (g > 140) & (g < 215) & (b < 140) & (r - g > 25) & (r - b > 90)
    if kind == "stone":  # đá trắng (cổng rồng): sáng, gần như không màu
        return (r > 200) & (g > 200) & (b > 190) & (sat < 0.14)
    if kind == "lamp":  # chỗ sáng (trắng, vàng) trong đèn
        return (r > 215) & (g > 190) & (r >= g - 4)
    raise ValueError(kind)


def build(zone, preview, hub):
    isl = next(it for it in hub["islands"] if it["zone"] == zone)
    src = Image.open(os.path.join(ART, f"sanh_dao_{zone}.png")).convert("RGBA")
    a = np.asarray(src)
    H, W = a.shape[:2]
    rgb, alpha = a[..., :3], a[..., 3]
    vis = visible(hub, zone, H, W)
    mask = np.zeros((H, W), bool)
    for (bx0, by0, bx1, by1), kind in EMIT[zone]:
        x0, y0 = to_ratio(isl, bx0, by0)
        x1, y1 = to_ratio(isl, bx1, by1)
        box = np.zeros((H, W), bool)
        box[max(0, int(y0 * H)):int(y1 * H), max(0, int(x0 * W)):int(x1 * W)] = True
        mask |= box & color_mask(rgb, kind) & (alpha > 200) & vis
    # bỏ hạt lẻ (co rồi nở 1 px), mép mềm 1 px; chỉ dùng PIL, numpy (máy không có scipy)
    m = Image.fromarray((mask * 255).astype(np.uint8), "L").filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(3))
    mask = np.asarray(m) > 127
    soft = np.asarray(m.filter(ImageFilter.GaussianBlur(0.8)), dtype=np.float32) / 255.0
    soft = np.clip(soft * 1.4, 0, 1) * (alpha / 255.0)
    ys, xs = np.nonzero(soft > 0.02)
    if len(xs) == 0:
        return None
    pad = 4
    x0, x1 = max(0, xs.min() - pad), min(W, xs.max() + 1 + pad)
    y0, y1 = max(0, ys.min() - pad), min(H, ys.max() + 1 + pad)
    out = np.zeros((y1 - y0, x1 - x0, 4), np.uint8)
    out[..., :3] = rgb[y0:y1, x0:x1]
    out[..., 3] = (soft[y0:y1, x0:x1] * 255).astype(np.uint8)
    out[out[..., 3] == 0, :3] = 0  # chỗ trong suốt để đen cho file nhẹ
    img = Image.fromarray(out, "RGBA")
    if preview:
        # soi: đảo tối như đêm, chỗ phát sáng giữ màu
        night = (rgb * np.array([0.66, 0.72, 0.93])).astype(np.uint8)
        k = soft[..., None]
        view = (night * (1 - k) + rgb * k).astype(np.uint8)
        v = Image.fromarray(np.dstack([view, alpha]), "RGBA")
        bg = Image.new("RGBA", v.size, (40, 60, 120, 255))
        bg.alpha_composite(v)
        s = 900 / max(bg.size)
        bg.resize((int(bg.width * s), int(bg.height * s)), Image.LANCZOS).convert("RGB").save(os.path.join(HERE, f"_soi_phat_{zone}.jpg"), quality=85)
    else:
        img.save(os.path.join(ART, f"sanh_phat_{zone}.png"), optimize=True)
    return {"zone": zone, "emit": f"sanh_phat_{zone}",
            "emitRect": [round(float(x0) / W, 5), round(float(y0) / H, 5), round(float(x1) / W, 5), round(float(y1) / H, 5)],
            "torches": [{"x": round(rx, 4), "y": round(ry, 4), "k": k}
                        for (rx, ry), k in ((to_ratio(isl, x, y), k) for x, y, k in TORCHES[zone])], "px": int(mask.sum())}


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    preview = "--xem" in sys.argv
    hub = load_hub()
    items = []
    for z in [it["zone"] for it in hub["islands"]]:
        it = build(z, preview, hub)
        if it:
            print(z, it["emitRect"], "điểm sáng", it.pop("px"))
            items.append(it)
    if not preview:
        with open(os.path.join(ART, "hub_night.json"), "w", encoding="utf-8") as f:
            json.dump({"islands": items}, f, ensure_ascii=False, indent=1)
        print("đã ghi", os.path.join(ART, "hub_night.json"))


if __name__ == "__main__":
    main()

# Mây che đảo nhường đảo đã mở (người dùng 2026-12-04: "phần ftue khi chạm đảo để mở nhớ clear phần mây cho rõ ràng để người chơi chạm
# dễ dàng, nãy tôi chơi thấy chọn đảo hỏa nhưng mây không clear đủ tất khó chọn").
# Mỗi đảo một nhóm mây (realms[].clouds, HubFog), nhưng đám ở mép nhóm Kim / Mộc trùm lên quá nửa đảo Hỏa: mới chơi chỉ Hỏa mở thì
# đảo Hỏa vẫn bị mây đảo bên cạnh che, chạm vào đó trúng mây (báo "sắp mở") chứ không vào đảo.
# Script này tính cho từng đám mây những đảo nó phải nhường: đảo X mở (đã tan mây) thì đám của đảo khác đè lên phần nhìn thấy của X
# cũng tan theo (HubFog.Reveal) và tắt luôn (HubFog.Apply). Ghi realms[].yield song song realms[].clouds: chuỗi hệ cách bằng dấu phẩy
# ("" = không nhường đảo nào). Rồi trong Unity: menu "PokiClash/Prefab/Sảnh và đảo/Mây che đảo: nhường đảo đã mở".
# Chạy lại sau mỗi lần may_mem_sanh.py --ghi (đổi mây che thì chỉ số đám đổi).
# Chạy: py -3 -I may_nhuong_dao.py [--ghi]   (không --ghi thì chỉ ghi tờ soi xem_may_nhuong.png)
import json
import os
import sys

import numpy as np
from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import may_mem_sanh as M  # noqa: E402

ART = M.ART
# đám mây tan theo đảo X khi phần đè lên đảo X >= OWN_FRAC diện tích đám, hoặc >= ISLE_FRAC diện tích phần nhìn thấy của X;
# xong mà các đám còn lại vẫn che quá LEFT_FRAC đảo X thì tan thêm đám đè nhiều nhất tới khi dưới ngưỡng
OWN_FRAC = 0.06
ISLE_FRAC = 0.004
LEFT_FRAC = 0.02


def cloud_mask(c, arts, W, H):
    """Mặt nạ phần đặc của một đám [u, v, w, lật, hình, tông] ở cỡ ảnh W x H (như HubMapMenu.Cloud: cao theo tỉ lệ hình)."""
    u, v, w, f = c[0], c[1], c[2], c[3]
    a = arts[c[4] if len(c) > 4 else 0]
    cw = max(2, int(round(w * W)))
    ch = max(2, int(round(cw * a.height / a.width)))
    al = a.getchannel("A").resize((cw, ch), Image.BILINEAR)
    if f:
        al = al.transpose(Image.FLIP_LEFT_RIGHT)
    sub = np.asarray(al) > 128
    m = np.zeros((H, W), bool)
    x0, y0 = int(round(u * W - cw / 2)), int(round(v * H - ch / 2))
    sx0, sy0 = max(0, -x0), max(0, -y0)
    sx1, sy1 = min(cw, W - x0), min(ch, H - y0)
    if sx0 < sx1 and sy0 < sy1:
        m[y0 + sy0:y0 + sy1, x0 + sx0:x0 + sx1] = sub[sy0:sy1, sx0:sx1]
    return m


def main():
    ghi = "--ghi" in sys.argv
    path = os.path.join(ART, "hub_map.json")
    data = json.load(open(path, encoding="utf-8"))
    W, H = data["img"]
    arts = [Image.open(os.path.join(ART, n + ".png")).convert("RGBA") for n in data["cloudArt"]]
    _, vis = M.rieng_masks(data, W, H)
    zones = [r["zone"] for r in data["realms"]]
    masks = {r["zone"]: [cloud_mask(c, arts, W, H) for c in r["clouds"]] for r in data["realms"]}
    yields = {z: [set() for _ in masks[z]] for z in zones}
    for x in zones:
        vx = vis.get(x)
        if vx is None:
            continue
        area = int(vx.sum())
        cand = []
        for g in zones:
            if g == x:
                continue
            for k, m in enumerate(masks[g]):
                ov = int((m & vx).sum())
                if ov:
                    cand.append((ov, g, k, int(m.sum())))
        cand.sort(reverse=True)
        for ov, g, k, own in cand:
            if ov >= OWN_FRAC * own or ov >= ISLE_FRAC * area:
                yields[g][k].add(x)
        # còn che quá ngưỡng thì tan thêm đám đè nhiều nhất
        while True:
            left = np.zeros_like(vx)
            for g in zones:
                if g == x:
                    continue
                for k, m in enumerate(masks[g]):
                    if x not in yields[g][k]:
                        left |= m
            frac = (left & vx).sum() / area
            rest = [(ov, g, k) for ov, g, k, _ in cand if x not in yields[g][k]]
            if frac <= LEFT_FRAC or not rest:
                break
            yields[rest[0][1]][rest[0][2]].add(x)
        n = sum(1 for g in zones for s in yields[g] if x in s)
        print(f"{x}: tan theo {n} đám của đảo khác, còn che {frac * 100:.1f}% đảo")

    # tờ soi: mỗi cột một đảo mở (như lúc mới chơi): trên là trước (mây đảo khác còn đè), dưới là sau (đám nhường đã tan)
    base = Image.open(os.path.join(ART, "world_map.png")).convert("RGBA").resize((W, H), Image.LANCZOS)

    def scene(x, after):
        im = base.copy()
        for r in data["realms"]:
            g = r["zone"]
            if g == x:
                continue
            cl = [c for k, c in enumerate(r["clouds"]) if not (after and x in yields[g][k])]
            M.draw(im, [[c[0] * W, c[1] * H, c[2] * W, c[3], c[4], c[5]] for c in cl], arts)
        return im.convert("RGB").resize((W // 3, H // 3), Image.LANCZOS)

    tw, th = W // 3, H // 3
    sheet = Image.new("RGB", (len(zones) * (tw + 12), 2 * th + 12), (255, 255, 255))
    for i, x in enumerate(zones):
        sheet.paste(scene(x, False), (i * (tw + 12), 0))
        sheet.paste(scene(x, True), (i * (tw + 12), th + 12))
    sheet.save(os.path.join(HERE, "xem_may_nhuong.png"))
    print("tờ soi", os.path.join(HERE, "xem_may_nhuong.png"))

    if ghi:
        for r in data["realms"]:
            r["yield"] = [",".join(z for z in zones if z in s) for s in yields[r["zone"]]]
        raw = open(path, "rb").read()
        nl = "\r\n" if b"\r\n" in raw else "\n"
        open(path, "w", encoding="utf-8", newline=nl).write(json.dumps(data, ensure_ascii=False, indent=1))
        print("đã ghi", path)


if __name__ == "__main__":
    main()

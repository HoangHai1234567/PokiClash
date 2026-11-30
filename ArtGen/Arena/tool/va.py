# -*- coding: utf-8 -*-
"""Vá các file dùng chung cho Đảo Đấu Trường (GD_Claude/40) lên BẢN MỚI NHẤT trên đĩa (nhiều phiên cùng sửa: không chép đè bản cũ).

    py -3 -I va.py overlay   -> ghi bản đã vá vào tool/overlay/<đường dẫn> (biên dịch thử ngoài Unity)
    py -3 -I va.py assets    -> vá thẳng Assets (chỉ chạy trong lượt Unity của mình)
    py -3 -I va.py check     -> báo file nào đã vá / chưa vá / không tìm thấy chỗ neo

Mỗi bước vá: (file, neo, chuỗi chèn / thay, dấu đã vá). Đã có dấu thì bỏ qua (chạy lại được).
"""
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
SCRIPT = os.path.join(PROJ, "Assets", "01 Script")
OVERLAY = os.path.join(HERE, "overlay")

# (đường dẫn tương đối trong 01 Script, dấu đã vá, [(neo, thay bằng)]) ; neo phải xuất hiện đúng 1 lần
PATCHES = [
    ("Core/BalanceConfig.cs", "public ArenaConfig arena", [
        ("        public CasinoConfig casino = new CasinoConfig(); // đảo Casino (2026-11-25, CasinoConfig.cs, GD_Claude/29_DaoCasino.md)\n",
         "        public CasinoConfig casino = new CasinoConfig(); // đảo Casino (2026-11-25, CasinoConfig.cs, GD_Claude/29_DaoCasino.md)\n"
         "        public ArenaConfig arena = ArenaConfig.Default(); // Đảo Đấu Trường (2026-11-30, Core/Arena, GD_Claude/40_DaoDauTruong_PvP.md)\n"),
        ("            c.casino = CasinoConfig.Parse(J.Obj(root, \"casino\"), Rolls);\n",
         "            c.casino = CasinoConfig.Parse(J.Obj(root, \"casino\"), Rolls);\n"
         "            c.arena = ArenaConfig.Parse(J.Obj(root, \"arena\"));\n"),
    ]),
    ("Core/SaveData.cs", "public ArenaState arena", [
        ("        public CasinoState casino; // đảo Casino (Casino.cs, GD_Claude/29_DaoCasino.md; null = chưa ra đảo)\n",
         "        public CasinoState casino; // đảo Casino (Casino.cs, GD_Claude/29_DaoCasino.md; null = chưa ra đảo)\n"
         "        public ArenaState arena; // Đảo Đấu Trường (Core/Arena, GD_Claude/40_DaoDauTruong_PvP.md; null = chưa ra đảo)\n"),
        ("            \"shop\", \"sophep\", \"casino\",\n", "            \"shop\", \"sophep\", \"casino\", \"arena\",\n"),
        ("            s.casino = CasinoState.Read(J.Obj(o, \"casino\"));\n",
         "            s.casino = CasinoState.Read(J.Obj(o, \"casino\"));\n"
         "            s.arena = ArenaState.Read(J.Obj(o, \"arena\"));\n"),
        ("            if (s.casino != null) o[\"casino\"] = s.casino.Write();\n",
         "            if (s.casino != null) o[\"casino\"] = s.casino.Write();\n"
         "            if (s.arena != null) o[\"arena\"] = s.arena.Write();\n"),
    ]),
]


def load_extra():
    """các bước vá của phần App / Game / Editor (va_app.py), tách file cho dễ đọc"""
    p = os.path.join(HERE, "va_app.py")
    if not os.path.exists(p):
        return []
    ns = {}
    exec(open(p, encoding="utf-8").read(), ns)
    return ns["PATCHES"]


def patch_text(t, rel, mark, steps):
    if mark in t:
        return t, "đã vá"
    for anchor, repl in steps:
        n = t.count(anchor)
        if n != 1:
            return None, f"neo xuất hiện {n} lần: {anchor[:70]!r}"
        t = t.replace(anchor, repl)
    return t, "vá"


def main(mode):
    ok = True
    for rel, mark, steps in PATCHES + load_extra():
        src = os.path.join(SCRIPT, rel)
        raw = open(src, "rb").read()
        crlf = b"\r\n" in raw
        t = raw.decode("utf-8-sig").replace("\r\n", "\n")
        bom = raw.startswith(b"\xef\xbb\xbf")
        out, msg = patch_text(t, rel, mark, steps)
        print(f"{rel}: {msg}")
        if out is None:
            ok = False
            continue
        if mode == "check":
            continue
        dst = src if mode == "assets" else os.path.join(OVERLAY, rel)
        if mode == "assets" and msg == "đã vá":
            continue
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        data = out.replace("\n", "\r\n") if crlf else out
        with open(dst, "wb") as f:
            f.write((b"\xef\xbb\xbf" if bom else b"") + data.encode("utf-8"))
    if not ok:
        sys.exit(1)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "check")

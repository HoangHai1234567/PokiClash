# ArtImporter: nền sân đấu / bãi tập Đảo Đấu Trường (1146 x 2048, phủ cả màn) và atlas khán giả (2048 x 512) nhập 2048 cả trên điện thoại
# (ngoài danh sách "big" bị ép 1024 → mờ gấp đôi). Vá theo neo lên bản mới nhất trên đĩa (phiên khác cũng thêm dòng vào đây).
import sys

sys.stdout.reconfigure(encoding="utf-8")
p = sys.argv[1]
raw = open(p, "rb").read()
bom = raw.startswith(b"\xef\xbb\xbf")
t = raw.decode("utf-8-sig")
crlf = "\r\n" in t
t = t.replace("\r\n", "\n")
if '"/Arena/arena_san"' in t:
    print("đã vá")
    sys.exit(0)
a = """                || assetPath.Contains("/Den/den_nen_") // 5 nền đền của Đền Huy Hiệu (ArtGen/Den, 2026-11-30): 1144 x 2048, phủ cả màn
"""
if t.count(a) != 1:
    print("KHONG KHOP neo den_nen")
    sys.exit(1)
t = t.replace(a, a + """                || assetPath.Contains("/Arena/arena_san") || assetPath.Contains("/Arena/arena_tap") // sân đấu, bãi tập Đảo Đấu Trường (GD_Claude/40): 1146 x 2048, phủ cả màn
                || assetPath.Contains("/Arena/lop/arena_kg_atlas") // atlas khán giả sân đấu 2048 x 512 (ArtGen/Arena/tach_lop.py)
""")
if crlf:
    t = t.replace("\n", "\r\n")
open(p, "w", encoding="utf-8-sig" if bom else "utf-8", newline="").write(t)
print("ok")

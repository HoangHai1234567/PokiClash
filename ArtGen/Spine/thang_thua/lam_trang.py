# Trang xem clip thắng / thua (2026-12-04): gom GIF + tờ khung trong xem/ thành xem/index.html. Mỗi tướng một khối (mọi dạng: win, lose),
# tướng có GIF mới nhất lên đầu; nhãn "đã vào game" khi file trong Assets đã có clip win (đọc thẳng .atomik), không thì "chờ duyệt".
#   py -3 -I lam_trang.py [mở]      ("mở": mở trang bằng trình duyệt mặc định)
import glob, gzip, html, json, os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
XEM = os.path.join(HERE, "xem")
PROJ = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
HEROES = os.path.join(PROJ, "Assets", "02 Data", "Json", "heroes.json")
ART = os.path.join(PROJ, "Assets", "03 Art", "Heroes")


def in_game(form):
    for p in glob.glob(os.path.join(ART, "*", form, form + ".atomik")):
        raw = gzip.decompress(open(p, "rb").read()[6:])
        n = struct.unpack("<i", raw[:4])[0]
        j = json.loads(raw[4:4 + n].decode("utf-8"))
        return any(a["name"] == "win" for a in j["anims"])
    return False


def main(a):
    sys.stdout.reconfigure(encoding="utf-8")
    os.makedirs(XEM, exist_ok=True)
    heroes = json.load(open(HEROES, encoding="utf-8"))["heroes"]
    blocks = []
    for h in heroes:
        forms = [f["aola"] for f in h["forms"]]
        cells, newest, ok = [], 0, True
        for f in forms:
            for c in ("win", "lose"):
                p = os.path.join(XEM, f"{f}_{c}.gif")
                if os.path.exists(p):
                    newest = max(newest, os.path.getmtime(p))
                    cells.append(f'<figure><img src="{f}_{c}.gif?t={int(os.path.getmtime(p))}"><figcaption>{f} · {c}</figcaption></figure>')
            ok = ok and in_game(f)
        if not cells:
            continue
        sheets = sorted(os.path.basename(p) for f in forms for p in glob.glob(os.path.join(XEM, f + "_*.png")))
        sh = "".join(f'<a href="{s}" target="_blank">{html.escape(s)}</a> ' for s in sheets)
        tag = '<span class="tag ok">đã vào game</span>' if ok else '<span class="tag">chờ duyệt</span>'
        blocks.append((newest, f"<section><h2>{html.escape(h['name'])} <small>{h['id']} · {h['elem']} · {h['rarity']}</small> {tag}</h2>"
                               f"<div class=row>{''.join(cells)}</div><p class=sh>{sh}</p></section>"))
    blocks.sort(key=lambda b: -b[0])
    page = ("<!DOCTYPE html><meta charset=utf-8><title>Clip thắng / thua</title><style>"
            "body{background:#2b2733;color:#efe6d4;font-family:sans-serif;margin:20px}h2{margin:22px 0 8px}h2 small{color:#a99;font-weight:normal;font-size:14px}"
            ".tag{font-size:13px;background:#6b5a2a;padding:2px 8px;border-radius:10px;margin-left:8px}.tag.ok{background:#2f6b3a}"
            ".row{display:flex;flex-wrap:wrap;gap:14px}figure{margin:0;background:#3a3544;padding:8px;border-radius:8px}"
            "img{display:block;max-height:320px}figcaption{text-align:center;margin-top:6px;font-size:14px}"
            ".sh a{color:#c9b6ff;margin-right:10px;font-size:13px}</style>"
            f"<h1>Clip thắng (win) / thua (lose): {len(blocks)} tướng có GIF</h1>" + ("".join(b for _, b in blocks) or "<p>Chưa có GIF.</p>"))
    p = os.path.join(XEM, "index.html")
    open(p, "w", encoding="utf-8").write(page)
    print(p)
    if a[:1] in (["mở"], ["mo"]):
        os.startfile(p)


if __name__ == "__main__":
    main(sys.argv[1:])

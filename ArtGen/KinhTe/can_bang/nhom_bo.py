# Gom tướng theo bộ kỹ năng (chiêu, tuyệt kỹ, bị động giống hệt nhau) và tính tỉ lệ thắng trung bình từ bảng ma trận
import json, sys, re, os
sys.stdout.reconfigure(encoding="utf-8")
J = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "Assets", "02 Data", "Json"))
H = json.load(open(os.path.join(J, "heroes.json"), encoding="utf-8"))
hs = H if isinstance(H, list) else next(v for v in H.values() if isinstance(v, list))
C = json.load(open(os.path.join(J, "cards.json"), encoding="utf-8"))
by = {c["id"]: c for v in C.values() if isinstance(v, list) for c in v if isinstance(c, dict) and "id" in c}
mat = open(sys.argv[1], encoding="utf-8").read()
win = {}
for l in mat.splitlines():
    m = re.match(r"\| .*? \((\w+)\) \| (\w+) \| (\w+) \| .*?\| ([\d]+) % \| ([\d]+) % \|$", l)
    if m: win[m.group(1)] = (int(m.group(4)), int(m.group(5)))
def sig(c):
    if not c: return "-"
    e = json.dumps(c.get("effects"), ensure_ascii=False, sort_keys=True)
    return f"{json.dumps(c.get('cost', ''), sort_keys=True)}{e}"
groups = {}
for h in hs:
    if h.get("minion") or h["id"] not in win: continue
    k = (sig(by.get(h["skill"])), sig(by.get(h["ult"])), sig(by.get(h["passive"])))
    groups.setdefault(k, []).append(h)
rows = []
for k, g in groups.items():
    w = sum(win[h["id"]][1] for h in g) / len(g)
    rows.append((w, k, g))
rows.sort(key=lambda r: -r[0])
def short(c):
    c = by.get(c)
    if not c: return "-"
    parts = []
    for e in c.get("effects", []):
        s = e["k"] + "".join(f" {kk}={vv}" for kk, vv in e.items() if kk not in ("k", "until"))
        parts.append(s)
    cost = c.get("cost", {})
    return (f"[{','.join(f'{a}{b}' for a, b in cost.items())}] " if cost else "") + "; ".join(parts)
print("| Thắng TB (không khắc hệ) | Số tướng | Tướng | Chiêu | Tuyệt kỹ | Bị động |")
print("|---|---|---|---|---|---|")
for w, k, g in rows:
    h0 = g[0]
    print(f"| {w:.0f}% | {len(g)} | {', '.join(h['name'] + ' (' + h['rarity'][:3] + ', ' + h['elem'] + ' ' + str(win[h['id']][1]) + '%)' for h in g)} | {short(h0['skill'])} | {short(h0['ult'])} | {short(h0['passive'])} |")

# Thử sửa số bộ kỹ năng trên BẢN SAO dữ liệu (out/json_<lượt>), rồi chạy ma trận cân bằng. Không đụng Assets.
#   py -3 -I ky_nang.py <tên lượt> [n]       (bộ sửa ở biến PATCHES bên dưới, chọn theo tên lượt)
# Mỗi sửa: (tướng, thẻ skill|ult|pas, loại hiệu ứng k, khoá, giá trị mới); k = "cost": giá mana / nộ; k = "add": thêm hiệu ứng.
# Lượt "l5" là bộ số đã vào game 2026-12-02 (so với cards.json trước đó). Sau khi vào game, bản gốc mới đã có sẵn các sửa này.
import os, sys, json, shutil, subprocess
sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.normpath(os.path.join(HERE, "..", "..", "..", "Assets", "02 Data", "Json"))
OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)
THUY_MANH = ["han_ngac", "so_ngoc", "giong_bao", "uyen_xa", "lien_kinh"]
THUY_THUONG = ["thach_giai", "ca_den", "ha_ba"]
PATCHES = {
    "l1": [
        *[(h, "pas", "mana", "v", 5) for h in THUY_MANH],
        *[(h, "pas", "rage", "v", 3) for h in THUY_MANH],
        *[(h, "ult", "heal", "pct", 0.18) for h in THUY_MANH],
        *[(h, "skill", "dmg", "mult", 1.0) for h in THUY_THUONG],
        *[(h, "pas", "heal", "pct", 0.06) for h in THUY_THUONG],
        ("tien_la", "skill", "heal", "pct", 0.10), ("tien_la", "pas", "heal", "pct", 0.06),
        ("tho_hoang", "skill", "dmg", "mult", 0.5),
        ("lan_hoa", "skill", "dmg", "mult", 1.5), ("lan_hoa", "pas", "heal", "pct", 0.06),
        ("thanh_long", "skill", "dmg", "mult", 1.5), ("thanh_long", "pas", "heal", "pct", 0.07),
        ("kim_nghe", "skill", "dmg", "mult", 1.5), ("kim_nghe", "pas", "shield", "pct", 0.06),
    ],
}
PATCHES["l2"] = [
    *[(h, "pas", "mana", "v", 3) for h in THUY_MANH],
    *[(h, "pas", "rage", "v", 2) for h in THUY_MANH],
    *[(h, "ult", "heal", "pct", 0.15) for h in THUY_MANH],
    *[(h, "skill", "dmg", "mult", 1.0) for h in THUY_THUONG],
    *[(h, "pas", "heal", "pct", 0.06) for h in THUY_THUONG],
    ("ti_tach", "skill", "dmg", "mult", 1.0), ("ti_tach", "pas", "heal", "pct", 0.07),
    ("mam_u", "pas", "mana", "v", 4),
    ("tien_la", "skill", "dmg", "mult", 0.9), ("tien_la", "skill", "heal", "pct", 0.10), ("tien_la", "pas", "heal", "pct", 0.06),
    ("tho_hoang", "skill", "dmg", "mult", 0.55),
    ("ung_thep", "skill", "dmg", "mult", 1.5),
    ("lan_hoa", "skill", "dmg", "mult", 1.5), ("lan_hoa", "pas", "heal", "pct", 0.07),
    ("thanh_long", "skill", "dmg", "mult", 1.5), ("thanh_long", "pas", "heal", "pct", 0.07),
    ("kim_nghe", "skill", "dmg", "mult", 1.5), ("kim_nghe", "pas", "shield", "pct", 0.06),
]
PATCHES["l3"] = PATCHES["l2"] + [
    ("mam_u", "ult", "status", "chance", 0.3), ("mam_u", "pas", "rage", "v", 3),
    ("tho_hoang", "ult", "dmg", "mult", 2.7), ("tho_hoang", "skill", "cost", "mana", 35),
    ("tam_kiem", "ult", "dmg", "mult", 1.05),
    ("huyen_viem", "skill", "dmg", "mult", 1.4),
]
PATCHES["l4"] = PATCHES["l2"] + [
    ("mam_u", "pas", "mana", "v", 2), ("mam_u", "pas", "rage", "v", 2),
    ("tho_hoang", "skill", "dmg", "mult", 0.45),  # bỏ chỉnh chiêu của l2 (không tác dụng)
    ("tho_hoang", "pas", "add", None, {"k": "buff", "stat": "dmgTaken", "v": -0.1, "turns": 99}),
    ("tam_kiem", "ult", "dmg", "mult", 1.05),
    ("huyen_viem", "skill", "dmg", "mult", 1.4),
]
PATCHES["l5"] = [p for p in PATCHES["l4"] if not (p[0] == "tho_hoang" and p[2] == "add")] + [
    ("tho_hoang", "pas", "add", None, {"k": "buff", "stat": "dmgTaken", "v": -0.08, "turns": 99}),
    ("huyen_viem", "pas", "buff", "v", 0.25),
]
PATCHES["goc"] = []
# sửa thẳng heroes.json: (tướng, trường, giá trị) — thử tách nguyên nhân
HERO_PATCHES = {
    "tach_bo": [("mam_u", "skill", "hoa_nhan_skill"), ("mam_u", "ult", "hoa_nhan_ult"), ("mam_u", "passive", "hoa_nhan_pas"),
                ("tho_hoang", "skill", "moc_tinh_skill"), ("tho_hoang", "ult", "moc_tinh_ult"), ("tho_hoang", "passive", "moc_tinh_pas")],
    "tach_so": [("mam_u", "stats", [45, 40, 50, 40, 50, 60]), ("tho_hoang", "stats", [60, 70, 70, 40, 40, 40])],
    "tach_chieu": [("mam_u", "skill", "hoa_nhan_skill"), ("tho_hoang", "skill", "moc_tinh_skill")],
    "tach_tk": [("mam_u", "ult", "hoa_nhan_ult"), ("tho_hoang", "ult", "moc_tinh_ult")],
    "tach_bd": [("mam_u", "passive", "hoa_nhan_pas"), ("tho_hoang", "passive", "moc_tinh_pas")],
}
for k in HERO_PATCHES: PATCHES.setdefault(k, [])


def apply_heroes(heroes, patches):
    hs = heroes if isinstance(heroes, list) else next(v for v in heroes.values() if isinstance(v, list))
    for hero, field, val in patches:
        h = next(x for x in hs if x["id"] == hero)
        print(f"  {hero}.{field}: {h.get(field)} -> {val}")
        h[field] = val


def apply(cards, patches):
    by = {c["id"]: c for v in cards.values() if isinstance(v, list) for c in v if isinstance(c, dict) and "id" in c}
    for hero, slot, k, key, val in patches:
        c = by[f"{hero}_{slot}"]
        if k == "add":
            c["effects"].append(val)
            print(f"  {hero}_{slot}: thêm {val}")
            continue
        if k == "cost":
            old = c["cost"].get(key)
            c["cost"][key] = val
            print(f"  {hero}_{slot}: cost.{key} {old} -> {val}")
            continue
        es = [e for e in c["effects"] if e["k"] == k]
        assert es, (hero, slot, k)
        old = es[0].get(key)
        es[0][key] = val
        print(f"  {hero}_{slot}: {k}.{key} {old} -> {val}")


if __name__ == "__main__":
    name = sys.argv[1]
    n = sys.argv[2] if len(sys.argv) > 2 else "20"
    dst = os.path.join(OUT, "json_" + name)
    os.makedirs(dst, exist_ok=True)
    for f in os.listdir(SRC):
        if f.endswith(".json"): shutil.copy2(os.path.join(SRC, f), dst)
    cards = json.load(open(os.path.join(dst, "cards.json"), encoding="utf-8"))
    apply(cards, PATCHES[name])
    json.dump(cards, open(os.path.join(dst, "cards.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if name in HERO_PATCHES:
        heroes = json.load(open(os.path.join(dst, "heroes.json"), encoding="utf-8"))
        apply_heroes(heroes, HERO_PATCHES[name])
        json.dump(heroes, open(os.path.join(dst, "heroes.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    out = os.path.join(OUT, f"matrix_{name}.md")
    with open(out, "w", encoding="utf-8") as fh:
        subprocess.run([sys.executable, "-I", os.path.join(HERE, "dich.py"), dst, "synth", "matrix", "30000", n, "6", "3"], stdout=fh, stderr=subprocess.STDOUT)
    r = subprocess.run([sys.executable, "-I", os.path.join(HERE, "nhom_bo.py"), out], capture_output=True, text=True, encoding="utf-8")
    print(r.stdout)

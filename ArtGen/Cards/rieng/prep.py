# -*- coding: utf-8 -*-
"""Tranh THẺ RIÊNG của 50 tướng (Chiêu, Tuyệt kỹ, Bị động; người dùng 2026-12-02: "gen riêng cho từng tướng, 1 dạng thôi"): bước chuẩn bị.

    py -3 -I ArtGen/Cards/rieng/prep.py      -> _vao/<hệ>.json (dữ liệu cho người viết cảnh), _vao/tat_ca.json

Mỗi tướng vẽ bằng DẠNG MANG TÊN CHÍNH của tướng (dạng có name trùng heroes.json "name", là tên game hiện ở "Thẻ bài của <tên>";
44/50 tướng là dạng 2), không khớp tên thì dạng 2, tướng một dạng thì dạng đầu: hình tả sẵn ở ArtGen/Heroes/the_tuong/mo_ta/<hệ>.json ("look"), ảnh chân dung trong game đã
lót trắng ở ArtGen/Heroes/the_tuong/mau/<dạng>_game.png (820x1024). Tác dụng thẻ dịch từ effects trong cards.json sang câu tiếng Anh
ngắn ("does") cho GPT hiểu thẻ làm gì. Cảnh vẽ từng thẻ viết ở canh/<hệ>.json ({"<mã thẻ>": "cảnh tiếng Anh"}), rồi build.py.
Đường dẫn tính từ chỗ đặt script (hai máy khác ổ).
"""
import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
DATA = os.path.join(PROJ, "Assets", "02 Data", "Json")
LOC_EN = os.path.join(PROJ, "Assets", "Resources", "Loc", "en")
THE = os.path.join(PROJ, "ArtGen", "Heroes", "the_tuong")
VAO = os.path.join(HERE, "_vao")
ELEMS = ["hoa", "thuy", "moc", "kim", "tho"]
ELEM_EN = {"kim": "metal", "moc": "wood", "thuy": "water", "hoa": "fire", "tho": "earth"}
KIND_EN = {"skill": "SKILL (costs mana, used often)", "ult": "ULTIMATE (the hero's biggest move, costs rage)",
           "passive": "PASSIVE (always on / triggers by itself)"}
STAT_EN = {"atk": "attack", "def": "defense", "spd": "speed", "crit": "critical-hit chance", "dodge": "dodge chance",
           "dmgTaken": "damage taken"}
TRIG_EN = {"start": "at battle start", "turnStart": "at the start of each turn", "onHit": "each time it is hit",
           "lowHp": "when its health gets low", "onAttack": "each time it attacks", "death": "when it is knocked out"}


def pct(v):
    return f"{round(abs(v) * 100)}%"


def turns(t):
    return "for the whole battle" if t >= 99 else f"for {t} turn{'s' if t != 1 else ''}"


def effect_en(e):
    k = e["k"]
    on_foe = e.get("on") == "foe"
    chance = f"{pct(e['chance'])} chance to " if e.get("chance") else ""
    if k == "dmg":
        m = e.get("mult", 1)
        size = "huge" if m >= 2.5 else "heavy" if m >= 1.6 else "solid"
        return f"deals {size} damage ({round(m * 100)}% of attack) to the enemy"
    if k == "heal":
        return f"{chance}heals itself {pct(e.get('pct', 0))} of max health"
    if k == "shield":
        return f"{chance}gains a shield worth {pct(e.get('pct', 0))} of max health"
    if k == "rage":
        return f"{chance}gains {e.get('v')} rage"
    if k == "mana":
        return f"{chance}gains {e.get('v')} mana"
    if k == "buff":
        st, v = e.get("stat"), e.get("v", 0)
        name = STAT_EN.get(st, st)
        if st == "dmgTaken":
            return f"{chance}takes {pct(v)} {'less' if v < 0 else 'more'} damage {turns(e.get('turns', 1))}"
        who = "the enemy's" if on_foe else "its own"
        verb = "lowers" if v < 0 else "raises"
        return f"{chance}{verb} {who} {name} by {pct(v)} {turns(e.get('turns', 1))}"
    if k == "status":
        sid = e.get("id")
        t = turns(e.get("turns", 1))
        if sid == "burn":
            return f"{chance}sets the enemy on fire (burn damage every turn) {t}"
        if sid == "stun":
            return f"{chance}stun the enemy (it skips its turn)" if chance else f"stuns the enemy {t}"
        if sid == "regen":
            return f"{chance}regenerates health every turn {t}"
        if sid == "poison":
            return f"{chance}poisons the enemy {t}"
        return f"{chance}applies {sid} {t}"
    if k == "evolve":
        return "evolves into a stronger form"
    return k


def card_does(c):
    parts = [effect_en(e) for e in c.get("effects", [])]
    s = "; ".join(parts)
    trig = c.get("trigger")
    if trig:
        s = f"{TRIG_EN.get(trig, trig)}: {s}"
        if c.get("chance"):
            s = f"{pct(c['chance'])} chance, " + s
    return s


def main():
    heroes = json.load(open(os.path.join(DATA, "heroes.json"), encoding="utf-8"))
    starters = set(heroes.get("starters") or [])
    cards = {c["id"]: c for c in json.load(open(os.path.join(DATA, "cards.json"), encoding="utf-8"))["innate"]}
    en_cards = json.load(open(os.path.join(LOC_EN, "cards.json"), encoding="utf-8"))
    en_names = json.load(open(os.path.join(LOC_EN, "names.json"), encoding="utf-8"))
    looks = {}
    for e in ELEMS:
        looks.update(json.load(open(os.path.join(THE, "mo_ta", e + ".json"), encoding="utf-8")))
    os.makedirs(VAO, exist_ok=True)
    per, allrows = {e: [] for e in ELEMS}, []
    for h in heroes["heroes"]:
        names = [f.get("name") for f in h["forms"]]
        f0 = h["forms"][names.index(h["name"])] if h["name"] in names else h["forms"][min(1, len(h["forms"]) - 1)]
        form = f0["aola"]
        row = {
            "hero_id": h["id"], "name": f0.get("name", h["name"]), "name_en": en_names.get(f0.get("name", h["name"]), ""),
            "title": h.get("title", ""), "elem": h["elem"], "elem_en": ELEM_EN[h["elem"]], "starter": h["id"] in starters,
            "form": form, "look": looks[form]["look"],
            "portrait": os.path.join(THE, "mau", form + "_game.png"),
            "cards": [],
        }
        for slot in ("skill", "ult", "passive"):
            c = cards[h[slot]]
            row["cards"].append({"id": c["id"], "kind": c["kind"], "kind_en": KIND_EN[c["kind"]], "name": c["name"],
                                 "name_en": en_cards.get(c["name"], ""), "does": card_does(c), "icon": c.get("icon", "")})
        assert os.path.exists(row["portrait"]), row["portrait"]
        per[h["elem"]].append(row)
        allrows.append(row)
    for e, rows in per.items():
        json.dump(rows, open(os.path.join(VAO, e + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(e, len(rows), "tướng")
    json.dump(allrows, open(os.path.join(VAO, "tat_ca.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("tổng", len(allrows), "tướng,", sum(len(r["cards"]) for r in allrows), "thẻ")


if __name__ == "__main__":
    main()

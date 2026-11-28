# -*- coding: utf-8 -*-
"""Đổi HÌNH suất 8 đảo Thổ (id `ho_kim_cuong`, ải 50 "Vách Kim Cương", có bản boss) sang QUÁI BÙN (mã làm việc quai_bun, rig monster_3668 của
game tham khảo; ghi chú ArtGen/Spine/inbox/quai_bun_ghichu.md). Người dùng 2026-11-17 duyệt rig: "ok cho vào game"; tên: "đặt dễ hiểu là được".

Giữ id tướng, id thẻ, chỉ số, hiệu ứng thẻ (không đổi bản lưu), như tiền lệ 5 tướng Thổ đầu (doi_tho5.py). Đổi:
    tên     Hổ Kim Cương -> Bùn Ngoạm; danh hiệu "Quái bùn nuốt chửng"; dòng "Dòng Bùn Ngoạm"
    dạng    HAI dạng (bảng DANG, 2026-11-28): "Bùn Ngoạm Nhi" (rig quai_bun_non, ghi chú inbox/quai_bun_non_ghichu.md) → "Bùn Ngoạm"
            (quai_bun_1). Dạng 1 vào game là bản gộp tiến hoá quai_bun_non_th.atomik (mang dạng 2 bản trong game, clip evolve) dựng lại
            với cỡ thật bằng `th`. Trước 2026-11-28 tướng chỉ có một dạng (rig dạng 1 làm xong 2026-11-17 nhưng chưa ai đưa vào).
    thẻ     Vuốt Kim Cương -> Đấm Bùn Trồi (claw -> fist); Kim Cương Bạo Phá -> Nuốt Chửng (crack -> fang);
            Giáp Kim Cương -> Thân Bùn (helmet -> shield); thẻ boss Kim Cương Bất Khuất -> Bùn Tái Tạo (crown -> crown)
Hiệu ứng: Assets/01 Script/Game/Battle/HatBun.cs (n_bun_danh / n_bun_troi / n_bun_ngoam), StageView.ThoFx / ThoAtk; cơ chế nuốt / nhổ đối
thủ StageViewNuot.cs (đọc sự kiện ngoam / nho + xương mieng_to của rig).

Sửa `Assets/02 Data/Json/heroes.json`, `cards.json` (từng khối: các phiên khác cũng sửa hai file này). Rồi trong Unity: "PokiClash/Nhập dữ
liệu", "PokiClash/Tướng/Gắn dạng .atomik vào prefab tướng", golden. Chạy lại không đổi gì thêm.

    py -3 -I ArtGen/Spine/quai/doi_quai_bun.py [--kiem]     heroes.json + cards.json (--kiem: chỉ báo, không ghi)
    py -3 -I ArtGen/Spine/quai/doi_quai_bun.py th            gộp lại clip tiến hoá (dạng 1 + dạng 2 bản trong game) theo cỡ trong DANG
    py -3 -I ArtGen/Spine/quai/doi_quai_bun.py chep          chép rig + chân dung vào Resources/<mã>/ (<mã>.atomik, <mã>_portrait.png);
                                                             dạng đã dời sang Heroes/Forms/<mã>/ (ContentPackSetup) thì so / ghi ở đó
    py -3 -I ArtGen/Spine/quai/doi_quai_bun.py lam           th + chep + heroes.json + cards.json
    py -3 -I ArtGen/Spine/quai/doi_quai_bun.py xoa_cu [--kiem]  xoá Resources/ho_kim_cuong_1 (hình cũ) nếu không còn gì tham chiếu GUID
                                                             của nó (chạy SAU khi Unity "Gắn dạng" đã dựng lại prefab)
"""
import json
import os
import shutil
import sys

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import doi_phap_lua as D  # noqa: E402  (khoi_tuong, dat_dang, heroes, cards, chep)

INBOX = os.path.normpath(D.INBOX)
ID = "ho_kim_cuong"
TEN = "Bùn Ngoạm"
KHAC = [("name", "Hổ Kim Cương", TEN), ("title", "Hổ vương giáp kim cương", "Quái bùn nuốt chửng"),
        ("line", "Dòng Hổ Khoan", "Dòng Bùn Ngoạm")]
THE = {"ho_kim_cuong_skill": ("Vuốt Kim Cương", "Đấm Bùn Trồi", "claw", "fist"),
       "ho_kim_cuong_ult": ("Kim Cương Bạo Phá", "Nuốt Chửng", "crack", "fang"),
       "ho_kim_cuong_pas": ("Giáp Kim Cương", "Thân Bùn", "helmet", "shield"),
       "ho_kim_cuong_boss": ("Kim Cương Bất Khuất", "Bùn Tái Tạo", "crown", "crown")}
# các dạng theo thứ tự tiến hoá: (tên dạng, mã rig = thư mục inbox/<mã>/rig và Resources/<mã>, tên file .atomik trong rig, cỡ).
# Cỡ: dạng 2 1,08 = số chỉnh tay của ArtGen/CoTuong/chinh_tay.json (khối bùn đặc; trước đó 1,16). Dạng 1 0,78: độ to M = V^0,6 · cao^0,4
# (cách đo của co_tuong.py) bằng 0,78 lần dạng 2 như mọi dòng 2 dạng (TI_LE); đo trên khung 0 idle hai rig 2026-11-28: M dạng 1 / dạng 2 ở
# cùng size = 1,077 (đầu to, bè) → 0,78 × 1,08 / 1,077 = 0,78.
DANG = [
    (TEN + " Nhi", "quai_bun_non", "quai_bun_non.atomik", 0.78),
    (TEN, "quai_bun_1", "quai_bun.atomik", 1.08),
]
TIEN_HOA = True           # DANG có hai rig: gộp clip evolve vào rig dạng 1 (`th`) trước khi chép
CU = "ho_kim_cuong_1"     # hình cũ (Resources/<CU>/), bỏ hẳn sau khi prefab không còn trỏ tới
# Khối game của bản trong Resources (không sửa rig ở inbox, không xuất lại): soi trong trận 2026-11-17 thấy quả bóng + gai của chiêu cuối bị
# khung camera sticker cắt dọc (rig khai span 3,6 = ±1,8 chiều cao quanh chân; cú lao trong rig 1,23 + bóng 0,47 + gai tới 2,19 chiều cao).
# Đo mọi clip (khung bao mỗi 0,02 s): skill x tới 2,19, cast 2,25 (cast có far: sân dời khung camera theo đích nên không cần). span 4,6.
# Chỉ đổi JSON, giữ nguyên ảnh atlas từng byte. Lần xuất rig sau nên khai luôn span này trong quai_bun_game.json.
GAME = {"span": 4.6}


def sua_game(b, game=None):
    """bytes .atomik → bytes với khối game đã đè `game` (mặc định GAME; atlas giữ nguyên)."""
    import gzip
    import struct
    game = GAME if game is None else game
    assert b[:4] == b"ATMK"
    d = gzip.decompress(b[6:])
    n = struct.unpack("<I", d[:4])[0]
    J = json.loads(d[4:4 + n].decode("utf-8"))
    if all(J.get("game", {}).get(k) == v for k, v in game.items()):
        return b
    J.setdefault("game", {}).update(game)
    js = json.dumps(J, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    body = struct.pack("<I", len(js)) + js + d[4 + n:]
    return b[:6] + gzip.compress(body, 9, mtime=0)


def cung_noi_dung(p, b):
    """file p có cùng nội dung .atomik với bytes b (so phần đã giải nén: gzip ghi giờ nén vào đầu nên hai lần nén khác byte)."""
    import gzip
    if not os.path.exists(p):
        return False
    c = open(p, "rb").read()
    return c[:6] == b[:6] and gzip.decompress(c[6:]) == gzip.decompress(b[6:])


FORMS = os.path.join(os.path.dirname(D.RES), "Forms")  # ContentPackSetup dời phần hình của dạng (ngoài dòng khởi đầu) sang Heroes/Forms/<mã>/


def chep_rig(ma, tep, game=None):
    """chép rig (đã đè `game`, mặc định GAME) + chân dung vào Resources/<ma>/ như doi_phap_lua.chep; dạng đã dời sang Forms/<ma>/ thì
    so / ghi .atomik ở đó (chân dung luôn ở Resources). Chạy lại không đổi thêm."""
    game = GAME if game is None else game
    rig = os.path.join(INBOX, ma, "rig")
    d = os.path.join(D.RES, ma)
    if not D.KIEM:
        os.makedirs(d, exist_ok=True)
    moi = sua_game(open(os.path.join(rig, tep), "rb").read(), game)
    q = os.path.join(FORMS, ma, f"{ma}.atomik")
    if not os.path.exists(q):
        q = os.path.join(d, f"{ma}.atomik")
    giong = cung_noi_dung(q, moi)
    if not giong and not D.KIEM:
        open(q, "wb").write(moi)
    print(f"  {os.path.relpath(q, D.ROOT)}: {'giữ' if giong else 'chép'} ({len(moi) // 1024} KB, game {game})"
          + (" (chỉ kiểm)" if D.KIEM and not giong else ""))
    p, q = os.path.join(rig, "chan_dung.png"), os.path.join(d, f"{ma}_portrait.png")
    giong = os.path.exists(q) and open(p, "rb").read() == open(q, "rb").read()
    if not giong and not D.KIEM:
        shutil.copyfile(p, q)
    print(f"  {os.path.relpath(q, D.ROOT)}: {'giữ' if giong else 'chép'} ({os.path.getsize(p) // 1024} KB)")


def th():
    """gộp dạng 2 vào rig dạng 1 + clip evolve (như doi_tho5_dang2.th, nhưng tên file rig lấy từ DANG: rig dạng 2 ở inbox là quai_bun.atomik)
    → inbox/<dạng 1>/rig/<dạng 1>_th.atomik + khung_evolve.png. Cỡ hai dạng theo DANG; slot ẩn sẵn của hai rig giữ ẩn suốt clip."""
    import numpy as np
    from PIL import Image
    sys.path.insert(0, os.path.join(os.path.dirname(HERE), "mo_xe"))
    import atomik_dang as A
    (_, ma1, tep1, co1), (_, ma2, tep2, co2) = DANG[0], DANG[-1]
    rig1 = os.path.join(INBOX, ma1, "rig")
    J, img, ver = A.load(os.path.join(rig1, tep1))
    JB, imgB, _ = A.load(os.path.join(INBOX, ma2, "rig", tep2))
    an_A = {i for i, s in enumerate(J["slots"]) if s.get("fade", 0) >= 1}
    an_B = {i for i, s in enumerate(JB["slots"]) if s.get("fade", 0) >= 1}
    nA_s = len(J["slots"])
    hA, hB = J["game"]["height"], JB["game"]["height"]
    k_B = co2 / co1 * hA / hB
    bi = A.bi(J)
    than = next((i for i, b in enumerate(J["bones"]) if b["parent"] == bi.get("tam")), bi.get("all", bi.get("bone")))
    img = A.gop_tien_hoa(J, img, JB, imgB, k_B, than_A=than)
    ev = J["anims"][-1]
    n = 0
    for x in ev["sa"]:
        if x["slot"] in an_A or (x["slot"] - nA_s) in an_B:
            x["keys"] = A.rot_keys([(0, 0), (ev["dur"], 0)])
            n += 1
    p = os.path.join(rig1, f"{ma1}_th.atomik")
    if D.KIEM:
        print(f"  {os.path.relpath(p, D.ROOT)}: dạng 2 × {k_B:.3f} (chỉ kiểm, không ghi)")
        return
    kq = A.save(p, J, img, ver)
    print(f"  {os.path.relpath(p, D.ROOT)}: {os.path.getsize(p) // 1024} KB; dạng 2 × {k_B:.3f}; xương rung {J['bones'][than]['name']}; "
          f"{n} slot ẩn giữ ẩn; {kq}")
    ci = A.clip(J, "evolve")
    ts = [0.0, 0.5, 0.9, 1.05, 1.2, 1.35, 1.5, 1.8, 2.2, 2.6, 3.0]
    Ps = [A.Pose(J).at(ci, t) for t in ts]
    bs = np.array([A.bounds(P) for P in Ps])
    box = (bs[:, 0].min() - 20, bs[:, 1].min() - 20, bs[:, 2].max() + 20, bs[:, 3].max() + 20)
    sc = 300.0 / max(1.0, box[3] - box[1])
    ims = [A.render(J, img, A.Pose(J).at(ci, t), box, sc, bg=(150, 150, 150)).convert("RGB") for t in ts]
    cot = 6
    out = Image.new("RGB", (cot * ims[0].width, ((len(ims) + cot - 1) // cot) * ims[0].height), (150, 150, 150))
    for i, im in enumerate(ims):
        out.paste(im, ((i % cot) * im.width, (i // cot) * im.height))
    q = os.path.join(rig1, "khung_evolve.png")
    out.save(q)
    print(f"  {os.path.relpath(q, D.ROOT)} {out.size}")


def kiem_ten():
    h = json.load(open(os.path.join(D.DATA, "Json", "heroes.json"), encoding="utf-8"))
    H = h if isinstance(h, list) else h.get("heroes", [])
    ten = {x["name"]: x["id"] for x in H}
    assert ten.get(TEN, ID) == ID, f"tên {TEN} trùng tướng {ten.get(TEN)}"


def kiem_icon():
    """biểu tượng thẻ mới có trong bộ ảnh thẻ (Editor/ArtImporter.cs) không."""
    p = os.path.join(D.ROOT, "Assets", "01 Script", "Editor", "ArtImporter.cs")
    t = open(p, encoding="utf-8").read()
    for cid, (_, _, _, ic) in THE.items():
        assert f'"{ic}"' in t, f"thẻ {cid}: không thấy biểu tượng {ic} trong ArtImporter.cs"


def dat():
    D.ID, D.KHAC, D.THE = ID, KHAC, THE


def du_lieu():
    kiem_ten()
    kiem_icon()
    dat()
    D.heroes([(ten, ma, co) for ten, ma, _, co in DANG])
    D.cards()


def chep():
    """dạng 1 (có dạng sau) chép bản gộp tiến hoá <mã>_th.atomik, khối game giữ như rig xuất (camera sticker tự nới khung theo clip từ
    2026-11-19); dạng cuối chép bản đè GAME như trước."""
    for i, (_, ma, tep, _) in enumerate(DANG):
        if TIEN_HOA and i < len(DANG) - 1:
            th1 = os.path.join(INBOX, ma, "rig", tep.replace(".atomik", "_th.atomik"))
            if not os.path.exists(th1):
                raise SystemExit(f"chưa có {th1}: chạy `th` trước")
            chep_rig(ma, os.path.basename(th1), game={})
        else:
            chep_rig(ma, tep)


def guid(meta):
    for ln in open(meta, encoding="utf-8"):
        if ln.startswith("guid:"):
            return ln.split()[1]
    return None


def xoa_cu():
    """xoá Resources/<CU> nếu không prefab / asset / scene nào (ngoài chính thư mục đó) trỏ GUID của nó, heroes.json không còn tên đó."""
    d = os.path.join(D.RES, CU)
    if not os.path.isdir(d):
        print(f"  {os.path.relpath(d, D.ROOT)}: không còn (đã xoá)")
        return
    gs = {guid(os.path.join(d, f)): f[:-5] for f in os.listdir(d) if f.endswith(".meta")}
    gs.pop(None, None)
    hj = open(os.path.join(D.DATA, "Json", "heroes.json"), encoding="utf-8").read()
    assert f'"{CU}"' not in hj, f"heroes.json còn trỏ {CU}: chạy doi_quai_bun.py trước"
    con = []
    for goc, _, files in os.walk(os.path.join(D.ROOT, "Assets")):
        if os.path.normpath(goc).startswith(os.path.normpath(d)):
            continue
        for f in files:
            if not f.endswith((".prefab", ".asset", ".unity", ".mat", ".controller")):
                continue
            p = os.path.join(goc, f)
            try:
                t = open(p, encoding="utf-8", errors="ignore").read()
            except OSError:
                continue
            for g, ten in gs.items():
                if g in t:
                    con.append((os.path.relpath(p, D.ROOT), ten))
    if con:
        print(f"  {os.path.relpath(d, D.ROOT)}: CÒN tham chiếu, giữ lại:")
        for p, ten in con:
            print(f"    {p} -> {ten}")
        return
    print(f"  {os.path.relpath(d, D.ROOT)}: không còn tham chiếu ({len(gs)} GUID) " + ("(chỉ kiểm)" if D.KIEM else "-> xoá"))
    if not D.KIEM:
        shutil.rmtree(d)
        if os.path.exists(d + ".meta"):
            os.remove(d + ".meta")


if __name__ == "__main__":
    D.KIEM = "--kiem" in sys.argv
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    if a[:1] == ["th"]:
        th()
    elif a[:1] == ["chep"]:
        chep()
    elif a[:1] == ["lam"]:
        if TIEN_HOA and len(DANG) > 1:
            th()
        chep()
        du_lieu()
    elif a[:1] == ["xoa_cu"]:
        xoa_cu()
    else:
        du_lieu()

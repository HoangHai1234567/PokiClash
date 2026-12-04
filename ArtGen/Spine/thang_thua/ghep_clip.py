# Ghép clip thắng / thua ("win", "lose") vào file .atomik ĐANG DÙNG trong game, không đụng gì khác (2026-12-04).
# Lý do: dựng lại rig từ script nguồn có thể lệch bản trong Assets (script trôi, số chỉnh tay); chỉ chép thêm clip mới thì mọi clip,
# mảnh, xương, ảnh atlas cũ giữ nguyên từng byte nội dung.
#
#   py -3 -I ghep_clip.py <atomik_goc> <atomik_moi> <atomik_ra> [ten_clip ...]     (mặc định: win lose)
#   py -3 -I ghep_clip.py --xem <file.atomik>                                    (in xương, slot, clip, game)
#
# atomik_goc: file trong Assets (bản game đang chạy). atomik_moi: file vừa dựng từ script nguồn, có thêm clip.
# Điều kiện: xương, slot, att của hai file trùng tên và thứ tự (timeline trỏ theo chỉ số). Lệch thì dừng, không ghi.
# Định dạng (ArtGen/Spine/atomik.py, Editor/AtomikImporter.cs): "ATMK" + uint16 phiên bản + gzip( int32 dài + JSON + int32 dài + PNG ).
import gzip, json, struct, sys


def doc(path):
    b = open(path, "rb").read()
    if b[:4] != b"ATMK":
        raise SystemExit(f"{path}: không phải .atomik")
    ver = struct.unpack("<H", b[4:6])[0]
    raw = gzip.decompress(b[6:])
    n = struct.unpack("<i", raw[:4])[0]
    js = json.loads(raw[4:4 + n].decode("utf-8"))
    m = struct.unpack("<i", raw[4 + n:8 + n])[0]
    png = raw[8 + n:8 + n + m]
    return ver, js, png


def ghi(path, ver, js, png):
    jb = json.dumps(js, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    raw = struct.pack("<i", len(jb)) + jb + struct.pack("<i", len(png)) + png
    open(path, "wb").write(b"ATMK" + struct.pack("<H", ver) + gzip.compress(raw, 9))


def ten(lst, k="name"):
    return [x.get(k) for x in lst]


def main(a):
    sys.stdout.reconfigure(encoding="utf-8")
    if a[:1] == ["--xem"]:
        ver, js, png = doc(a[1])
        print("phiên bản", ver, "| rig", js.get("rigName"), "| ảnh", len(png), "byte")
        print("xương:", ", ".join(ten(js["bones"])))
        print("slot:", ", ".join(ten(js["slots"])))
        for c in js["anims"]:
            print(f"clip {c['name']}: {c['dur']:.2f} s, sự kiện {[e.get('name') for e in c.get('ev', [])] if c.get('ev') else []}")
        print("game:", json.dumps(js.get("game"), ensure_ascii=False))
        return
    goc, moi, ra = a[0], a[1], a[2]
    clips = a[3:] or ["win", "lose"]
    vg, jg, pg = doc(goc)
    vm, jm, _ = doc(moi)
    for k in ("bones", "slots", "atts"):
        if ten(jg[k]) != ten(jm[k]):
            raise SystemExit(f"LỆCH {k}: hai file không cùng rig ({len(jg[k])} và {len(jm[k])}); không ghi. "
                             "Dựng lại cho trùng rig trong Assets, hoặc báo Claude chính.")
    moi_c = {c["name"]: c for c in jm["anims"]}
    for c in clips:
        if c not in moi_c:
            raise SystemExit(f"file mới không có clip {c}")
    jg["anims"] = [c for c in jg["anims"] if c["name"] not in clips] + [moi_c[c] for c in clips]
    ghi(ra, vg, jg, pg)
    # soát: đọc lại, mọi thứ ngoài clip mới trùng bản gốc
    v2, j2, p2 = doc(ra)
    _, j0, p0 = doc(goc)
    assert v2 == vg and p2 == p0
    for k in j0:
        if k != "anims":
            assert j2[k] == j0[k], k
    cu = [c for c in j0["anims"] if c["name"] not in clips]
    assert [c for c in j2["anims"] if c["name"] not in clips] == cu
    print(f"đã ghép {clips} vào {ra} (giữ {len(cu)} clip cũ, ảnh, xương, game y nguyên)")


if __name__ == "__main__":
    main(sys.argv[1:])

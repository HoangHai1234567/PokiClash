# Đục thử một bản build Android như kẻ tấn công nghiệp dư (UnityPy ~ AssetStudio): xem còn đọc được gì.
# Nghiệm thu các lớp bảo mật ở GD_Claude/30_BaoMat_MaHoaBuild.md (lần đầu: GD_Claude/39, 2026-11-30).
#   py -3 -I duc_thu.py [đường dẫn .apk | .aab]      (mặc định: bản mới nhất trong Build/)
# Kiểm:
#   1. global-metadata.dat: thô (magic AF1BB1FA, Il2CppDumper đọc thẳng) hay đã mã hoá ("PKM1", Lớp 2)
#   2. HeroDb / CardDb / ZoneDb / BalanceConfig: dữ liệu MonoBehaviour còn chuỗi đọc được (id tướng, khoá balance) không (Lớp 3)
#   3. ảnh hero dạng aola (*_portrait, *_atlas) còn là Texture2D/Sprite không, blob enc/*.bytes có không (Lớp 1a)
import os, re, sys, glob, zipfile, tempfile, shutil

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(os.path.join(HERE, "..", ".."))

# giá trị chắc chắn có trong dữ liệu thô (id / tên tướng, id thẻ, tên ảnh đảo, tên ải, khoá rương); thấy là dữ liệu lộ.
# Bản build không mang tên trường (không typetree), nên dò bằng giá trị chứ không bằng tên trường.
PROBES = {
    "HeroDb": [b"phi_thuong", "Thiết Tinh".encode("utf-8")],
    "CardDb": [b"mai_vuot", b"giap_go"],
    "ZoneDb": [b"zone_", "Bãi Vỏ Sò".encode("utf-8")],
    "BalanceConfig": [b"chest_gold"],
}


# tên MonoBehaviour đọc thẳng từ dữ liệu (bản build không có typetree): PPtr m_GameObject 12 + m_Enabled 4 + PPtr m_Script 12, rồi m_Name
def mb_name(raw):
    try:
        n = int.from_bytes(raw[28:32], "little")
        return raw[32:32 + n].decode("utf-8") if 0 < n < 256 else ""
    except Exception:
        return ""


def newest_build():
    files = glob.glob(os.path.join(PROJ, "Build", "*.apk")) + glob.glob(os.path.join(PROJ, "Build", "*.aab"))
    return max(files, key=os.path.getmtime) if files else None


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else newest_build()
    if not path or not os.path.exists(path):
        print("Không thấy bản build"); return 1
    print("Bản build:", path, f"({os.path.getsize(path) / 1048576:.1f} MB)")
    tmp = tempfile.mkdtemp(prefix="duc_thu_")
    try:
        with zipfile.ZipFile(path) as z:
            z.extractall(tmp)
        report = []

        # 1. global-metadata
        metas = glob.glob(os.path.join(tmp, "**", "global-metadata.dat"), recursive=True)
        if not metas:
            report.append(("Lớp 2 global-metadata", "?", "không thấy tệp"))
        for m in metas:
            head = open(m, "rb").read(4)
            if head == b"\xaf\x1b\xb1\xfa":
                report.append(("Lớp 2 global-metadata", "LỘ", "thô, Il2CppDumper đọc thẳng"))
            elif head == b"PKM1":
                report.append(("Lớp 2 global-metadata", "GIỮ", "đã mã hoá (PKM1)"))
            else:
                report.append(("Lớp 2 global-metadata", "?", "đầu tệp lạ " + head.hex()))

        # 2–4. UnityPy trên dữ liệu + gói Addressables
        import UnityPy
        roots = [d for d in glob.glob(os.path.join(tmp, "**", "bin", "Data"), recursive=True)]
        bundles = glob.glob(os.path.join(tmp, "**", "*.bundle"), recursive=True)
        env = UnityPy.Environment()
        for r in roots:
            for f in os.listdir(r):
                p = os.path.join(r, f)
                if os.path.isfile(p) and not f.endswith((".dat", ".json", ".resS", ".resource", ".config")):
                    try: env.load_file(p)
                    except Exception: pass
        for b in bundles:
            try: env.load_file(b)
            except Exception: pass

        db_hits = {k: None for k in PROBES}
        tex_hero, enc_blobs = [], 0
        for obj in env.objects:
            t = obj.type.name
            try:
                if t == "MonoBehaviour":
                    raw = obj.get_raw_data()
                    name = mb_name(raw)
                    if name in PROBES:
                        db_hits[name] = (len(raw), [p.decode("utf-8") for p in PROBES[name] if p in raw])
                elif t in ("Texture2D", "Sprite"):
                    n = obj.read().m_Name
                    if re.search(r"_(portrait|atlas)$", n):
                        tex_hero.append(n)
                elif t == "TextAsset":
                    # blob mã hoá Resources/enc/<key>.bytes mang tên ảnh gốc (bản build không có container cho Resources)
                    if re.search(r"_(portrait|atlas)$", obj.read().m_Name):
                        enc_blobs += 1
            except Exception:
                continue

        for k, v in db_hits.items():
            if v is None:
                report.append((f"Lớp 3 {k}", "?", "không thấy asset"))
            elif v[1]:
                report.append((f"Lớp 3 {k}", "LỘ", f"{v[0] // 1024} KB, đọc được: {', '.join(v[1])}"))
            else:
                report.append((f"Lớp 3 {k}", "GIỮ", f"{v[0] // 1024} KB, không còn chuỗi mốc"))
        report.append(("Lớp 1a ảnh hero aola", "LỘ" if tex_hero else "GIỮ",
                       f"{len(tex_hero)} Texture/Sprite *_portrait/*_atlas, {enc_blobs} blob enc/*.bytes"
                       + (f" (vd {', '.join(tex_hero[:3])})" if tex_hero else "")))

        w = max(len(r[0]) for r in report)
        print()
        for name, verdict, note in report:
            print(f"  {name:<{w}}  {verdict:<4}  {note}")
        bad = sum(1 for r in report if r[1] == "LỘ")
        print(f"\n=> {bad} mục LỘ / {len(report)} mục")
        return 0
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())

# Chép rig đã ghép clip thắng / thua (ra/<dạng>.atomik) vào game, có kiểm (2026-12-04; người dùng: "làm xong cứ chép vào game hết, tôi
# vào game duyệt sau"). Chỉ chép khi bản trong Assets vẫn là bản lúc ghép: ảnh, xương, slot, att, game và mọi clip cũ trùng nhau, chỉ
# khác clip win / lose. Lệch thì bỏ qua dạng đó và báo (ai đó đã sửa rig trong game: ghép lại từ bản mới).
#   py -3 -I chep_vao_game.py <dạng> [<dạng> ...]
import glob, os, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ghep_clip as g  # noqa: E402

ART = os.path.normpath(os.path.join(HERE, "..", "..", "..", "Assets", "03 Art", "Heroes"))
MOI = ("win", "lose")


def main(forms):
    sys.stdout.reconfigure(encoding="utf-8")
    bad = 0
    for f in forms:
        ra = os.path.join(HERE, "ra", f + ".atomik")
        dst = glob.glob(os.path.join(ART, "*", f, f + ".atomik"))
        if not os.path.exists(ra) or len(dst) != 1:
            print(f"BỎ {f}: thiếu ra/{f}.atomik hoặc không thấy đúng một file trong Assets ({len(dst)})")
            bad += 1
            continue
        vr, jr, pr = g.doc(ra)
        va, ja, pa = g.doc(dst[0])
        cu_r = [c for c in jr["anims"] if c["name"] not in MOI]
        cu_a = [c for c in ja["anims"] if c["name"] not in MOI]
        lech = [k for k in ja if k != "anims" and ja.get(k) != jr.get(k)]
        if vr != va or pr != pa or lech or cu_r != cu_a:
            print(f"BỎ {f}: Assets đã đổi sau lúc ghép ({'ảnh ' if pr != pa else ''}{' '.join(lech)}"
                  f"{' clip cũ' if cu_r != cu_a else ''}); ghép lại từ bản trong game")
            bad += 1
            continue
        if not all(any(c["name"] == m for c in jr["anims"]) for m in MOI):
            print(f"BỎ {f}: ra/ chưa có đủ win + lose")
            bad += 1
            continue
        shutil.copyfile(ra, dst[0])
        print(f"đã chép {f} -> {os.path.relpath(dst[0], os.path.join(ART, '..', '..', '..'))}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main(sys.argv[1:])

# -*- coding: utf-8 -*-
"""(ho_kim_cuong / Bùn Ngoạm, 2026-12-04) Clip thắng / thua ("win", "lose") của Bùn Ngoạm (quai_bun_non, quai_bun_1), theo
ArtGen/Spine/thang_thua/DAC_TA.md. Clip viết trong quai_bun_rig.py (lam_clip: f_win, f_lose); script này dựng, gộp tiến hoá, ghép vào
bản game, kiểm và xuất GIF + tờ khung. Đo / vẽ dùng lại (chỉ đọc) rua_lua_thang_thua.py: tư thế đúng như runtime (mo_xe/atomik_dang.py),
có mặt nạ đất.

    py -3 -I ArtGen/Spine/quai_bun_thang_thua.py dung [1|2]
        dựng rig (quai_bun_rig.py, qua khoá "nang"; dạng 1: QB_DANG=non) → thang_thua/dung/<dạng>/. Dạng 1 trong game là bản GỘP TIẾN
        HOÁ (quai/doi_quai_bun.py th: dạng 2 × 1,08 / 0,78 × cao1 / cao2 + clip evolve): gộp lại y như vậy với dạng 2 lấy từ file trong
        Assets (chỉ đọc) → dung/quai_bun_non/quai_bun_non_th.atomik.
    py -3 -I ArtGen/Spine/quai_bun_thang_thua.py ghep [1|2] [--nop]
        chép CHỈ hai clip win, lose vào file trong Assets (thang_thua/ghep_clip.py) → dung/<dạng>_ghep.atomik (--nop: thang_thua/ra/).
    py -3 -I ArtGen/Spine/quai_bun_thang_thua.py kiem [1|2] [file] [--nop] [--chi-so]
        nối vòng (đầu ↔ cuối; win còn so khung 0 idle của FILE GAME), góc nhảy 360° mọi xương ở 60 khung/giây, bước dời, bề ngang /
        chiều cao, điểm thấp nhất (so đáy idle và mép mặt nạ đất); GIF tốc độ thật + tờ 12 khung → dung/xem/ (--nop: thang_thua/xem/).
"""
import os
import subprocess
import sys

import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
TT = os.path.join(HERE, "thang_thua")
DUNG = os.path.join(TT, "dung")
PROJ = os.path.normpath(os.path.join(HERE, "..", ".."))
FORMS = os.path.join(PROJ, "Assets", "03 Art", "Heroes", "Forms")
sys.path.insert(0, os.path.join(HERE, "mo_xe"))
sys.path.insert(0, TT)
sys.path.insert(0, HERE)
import atomik_dang as A  # noqa: E402
import rua_lua_thang_thua as RL  # noqa: E402  (chỉ dùng hàm đo / vẽ: do, ve, duc_tg, mat_na)

CO = {1: 0.78, 2: 1.08}          # cỡ hai dạng trong heroes.json (quai/doi_quai_bun.py DANG)


def ten(d):
    return "quai_bun_non" if d == 1 else "quai_bun_1"


def file_game(d):
    return os.path.join(FORMS, ten(d), ten(d) + ".atomik")


def file_dung(d):
    return os.path.join(DUNG, ten(d), ("quai_bun_non" if d == 1 else "quai_bun") + ".atomik")


# ---------------------------------------------------------------- dựng
def th():
    """như quai/doi_quai_bun.th() nhưng dạng 2 lấy từ file trong Assets, ghi vào dung/quai_bun_non/quai_bun_non_th.atomik."""
    J, img, ver = A.load(file_dung(1))
    JB, imgB, _ = A.load(file_game(2))
    an_A = {i for i, s in enumerate(J["slots"]) if s.get("fade", 0) >= 1}
    an_B = {i for i, s in enumerate(JB["slots"]) if s.get("fade", 0) >= 1}
    nA_s = len(J["slots"])
    k_B = CO[2] / CO[1] * J["game"]["height"] / JB["game"]["height"]
    bi = A.bi(J)
    than = next((i for i, b in enumerate(J["bones"]) if b["parent"] == bi.get("tam")), bi.get("all", bi.get("bone")))
    img = A.gop_tien_hoa(J, img, JB, imgB, k_B, than_A=than)
    ev = J["anims"][-1]
    for x in ev["sa"]:
        if x["slot"] in an_A or (x["slot"] - nA_s) in an_B:
            x["keys"] = A.rot_keys([(0, 0), (ev["dur"], 0)])
    p = os.path.join(DUNG, ten(1), "quai_bun_non_th.atomik")
    A.save(p, J, img, ver)
    print(f"gộp tiến hoá: {p} (dạng 2 × {k_B:.3f})")
    return p


def dung(d):
    ra = os.path.join(DUNG, ten(d))
    env = dict(os.environ, QB_RA=ra, PYTHONHASHSEED="0")
    if d == 1:
        env["QB_DANG"] = "non"
    else:
        env.pop("QB_DANG", None)
    lenh = [sys.executable, "-I", os.path.join(HERE, "quai", "khoa.py"), "nang", "--", sys.executable, "-I", os.path.join(HERE, "quai_bun_rig.py")]
    r = subprocess.run(lenh, env=env, stdin=subprocess.DEVNULL)
    if r.returncode:
        raise SystemExit(f"dựng dạng {d} lỗi ({r.returncode})")
    if d == 1:
        th()


def ghep(d, nop):
    import ghep_clip
    moi = os.path.join(DUNG, ten(1), "quai_bun_non_th.atomik") if d == 1 else file_dung(2)
    ra = os.path.join(TT, "ra", ten(d) + ".atomik") if nop else os.path.join(DUNG, ten(d) + "_ghep.atomik")
    ghep_clip.main([file_game(d), moi, ra, "win", "lose"])
    return ra


# ---------------------------------------------------------------- kiểm
def kiem(d, path, nop, chi_so):
    RL._DIEM.clear()
    J, img, _ = A.load(path)
    h = J["game"]["height"]
    an = {i for i, s in enumerate(J["slots"]) if s.get("fade", 0) >= 1}
    print(f"{path}: chiều cao game {h:.0f}; clip {[c['name'] for c in J['anims']]}; slot ẩn sẵn (dạng sau) {len(an)}")
    di = RL.do(J, img, "idle")
    P0 = A.Pose(J).at(A.clip(J, "idle"), 0.0)
    y_day = float(RL.duc_tg(J, img, P0)[:, 1].min())
    mk = RL.mat_na(J, P0)
    y_cat = float(mk[0][2][:, 1].min()) if mk else float("nan")
    print(f"  idle: bước dời lớn nhất {di['buoc'][0]:.2f}; ngang {di['ngang'][0]:.0f} = {di['ngang'][0] / h:.2f} × cao; đáy idle y "
          f"{y_day:.1f}; mép mặt nạ đất y {y_cat:.1f}")
    for c in ("win", "lose"):
        o = RL.do(J, img, c)
        print(f"  {c}: {o['dur']:.2f} s, sự kiện {[(round(t, 3), n) for t, n in o['ev']]}")
        print(f"    nối vòng: đầu ↔ cuối lệch {o['dau_cuoi']:.3f}" + (f"; đầu ↔ khung 0 idle lệch {o['dau_idle0']:.3f}" if c == "win" else ""))
        print(f"    góc nhảy 60 khung/giây: khoá {o['goc_khoa'][0]:.1f}° ({o['goc_khoa'][1]} @ {o['goc_khoa'][2]:.3f}s), thế giới "
              f"{o['goc_tg'][0]:.1f}° ({o['goc_tg'][1]} @ {o['goc_tg'][2]:.3f}s); bước lật gương bỏ qua: {o['lat_guong']}")
        print(f"    bước dời lớn nhất {o['buoc'][0]:.1f} ({o['buoc'][1]} @ {o['buoc'][2]:.3f}s)")
        print(f"    ngang lớn nhất {o['ngang'][0]:.0f} = {o['ngang'][0] / h:.2f} × cao (@ {o['ngang'][1]:.2f}s); cao nhất y {o['cao'][0]:.0f} "
              f"(@ {o['cao'][1]:.2f}s); thấp nhất y {o['thap'][0]:.1f} (@ {o['thap'][1]:.2f}s) = đáy idle {o['thap'][0] - y_day:+.1f}, "
              f"trên mép mặt nạ {o['thap'][0] - y_cat:+.1f}; lúc cham_dat: {[(round(t, 2), round(y, 1)) for t, y in o['cham']]}")
        # slot của dạng sau (rig gộp) không được hiện trong clip mới
        ci = A.clip(J, c)
        lo = sorted({J["slots"][s]["name"] for t in np.arange(0, o["dur"], 0.1) for s, a, V, al in A.Pose(J).at(ci, t).items()
                     if s in an and al > 0.01})
        if lo:
            print(f"    LỖI: slot dạng sau hiện: {lo[:6]}")
        if not chi_so:
            gif, png, nf = RL.ve(J, img, c, ten(d), os.path.join(TT, "xem") if nop else os.path.join(DUNG, "xem"))
            print(f"    {gif} ({nf} khung) | {png}")


def main(a):
    nop = "--nop" in a
    chi_so = "--chi-so" in a
    a = [x for x in a if not x.startswith("--")]
    cmd = a[0] if a else ""
    ds = [int(a[1])] if len(a) > 1 and a[1] in ("1", "2") else [1, 2]
    if cmd == "dung":
        for d in ds:
            dung(d)
    elif cmd == "th":
        th()
    elif cmd == "ghep":
        for d in ds:
            ghep(d, nop)
    elif cmd == "kiem":
        for d in ds:
            p = a[2] if len(a) > 2 else (os.path.join(TT, "ra", ten(d) + ".atomik") if nop else os.path.join(DUNG, ten(d) + "_ghep.atomik"))
            kiem(d, p, nop, chi_so)
    else:
        print(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])

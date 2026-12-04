# -*- coding: utf-8 -*-
"""(thiet_phu, 2026-12-04) Clip thắng / thua ("win", "lose") của Thần Cơ (thiet_phu: robot_co_1 = Thần Cơ Nhi, robot_co_2 = Thần Cơ),
theo ArtGen/Spine/thang_thua/DAC_TA.md. Clip viết trong robot_co_rig.py (thang_thua); script này dựng, gộp tiến hoá, ghép vào bản game,
kiểm và xuất GIF + tờ khung (dùng lại bộ đo / vẽ của quang_sat_thang_thua.py, chỉ đọc).

    py -3 -I ArtGen/Spine/robot_co_thang_thua.py dung [1|2]
        dựng rig (robot_co_rig.py qua khoá "nang"; dạng 1: RC_DANG=non) → thang_thua/dung/robot_co_<d>/. Dạng 1 trong game là bản GỘP
        dạng 2 + evolve (quai/doi_robot_co.py th): gộp lại y như vậy với dạng 2 vừa dựng → dung/robot_co_1/robot_co_non_th.atomik.
    py -3 -I ArtGen/Spine/robot_co_thang_thua.py ghep [1|2] [--nop]
        chép CHỈ hai clip win, lose vào file trong Assets (thang_thua/ghep_clip.py) → dung/robot_co_<d>_ghep.atomik
        (--nop: thang_thua/ra/robot_co_<d>.atomik, bản nộp).
    py -3 -I ArtGen/Spine/robot_co_thang_thua.py kiem [1|2] [file] [--nop] [--chi-so]
        trên file đã ghép, tư thế tính như runtime: nối vòng, góc nhảy 360° ở 60 khung/giây, bước dời, bề ngang / cao, điểm thấp lúc
        cham_dat; GIF tốc độ thật + tờ 12 khung → dung/xem/ (--nop: thang_thua/xem/robot_co_<d>_win.gif …).
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import quang_sat_thang_thua as Q  # noqa: E402  (bộ đo / vẽ dùng chung, không sửa)

TT, DUNG, FORMS = Q.TT, Q.DUNG, Q.FORMS


def ten(d):
    return f"robot_co_{d}"


def file_game(d):
    return os.path.join(FORMS, ten(d), ten(d) + ".atomik")


def file_dung(d):
    return os.path.join(DUNG, ten(d), "robot_co_non_th.atomik" if d == 1 else "robot_co.atomik")


def dung(d):
    ra = os.path.join(DUNG, ten(d))
    env = dict(os.environ, RC_RA=ra)
    for k in ("RC_DANG", "RC_GOC", "RC_TEN", "RC_MANH"):
        env.pop(k, None)
    if d == 1:
        env["RC_DANG"] = "non"
    lenh = [sys.executable, "-I", os.path.join(HERE, "quai", "khoa.py"), "nang", "--", sys.executable, "-I",
            os.path.join(HERE, "robot_co_rig.py")]
    r = subprocess.run(lenh, env=env, stdin=subprocess.DEVNULL)
    if r.returncode:
        raise SystemExit(f"dựng dạng {d} lỗi ({r.returncode})")
    if d == 1:
        r2 = os.path.join(DUNG, ten(2))
        if not os.path.exists(os.path.join(r2, "robot_co.atomik")):
            dung(2)
        sys.path.insert(0, os.path.join(HERE, "quai"))
        import doi_robot_co as G
        G.RIG1 = ra                                       # dạng 1 vừa dựng (có win, lose)
        G.RIG2 = r2                                       # dạng 2 vừa dựng (chỉ lấy xương / slot / hình n_* + evolve)
        G.th()


def ghep(d, nop):
    import ghep_clip
    ra = os.path.join(TT, "ra", ten(d) + ".atomik") if nop else os.path.join(DUNG, ten(d) + "_ghep.atomik")
    ghep_clip.main([file_game(d), file_dung(d), ra, "win", "lose"])
    return ra


def kiem(d, path, nop, chi_so):
    Q._DIEM.clear()
    J, img, _ = Q.A.load(path)
    h = J["game"]["height"]
    print(f"{path}: chiều cao game {h:.0f}; clip {[c['name'] for c in J['anims']]}")
    di = Q.do(J, img, "idle")
    print(f"  idle: bước dời lớn nhất {di['buoc'][0]:.2f}; ngang {di['ngang'][0]:.0f} = {di['ngang'][0] / h:.2f} × cao")
    for c in ("win", "lose"):
        o = Q.do(J, img, c)
        print(f"  {c}: {o['dur']:.2f} s, sự kiện {[(round(t, 3), n) for t, n in o['ev']]}")
        print(f"    nối vòng: đầu ↔ cuối lệch {o['dau_cuoi']:.3f}" + (f"; đầu ↔ khung 0 idle lệch {o['dau_idle0']:.3f}" if c == "win" else ""))
        print(f"    góc nhảy 60 khung/giây: khoá {o['goc_khoa'][0]:.1f}° ({o['goc_khoa'][1]} @ {o['goc_khoa'][2]:.3f}s), thế giới "
              f"{o['goc_tg'][0]:.1f}° ({o['goc_tg'][1]} @ {o['goc_tg'][2]:.3f}s); bước lật gương bỏ qua: {o['lat_guong']}")
        print(f"    bước dời lớn nhất {o['buoc'][0]:.1f} ({o['buoc'][1]} @ {o['buoc'][2]:.3f}s)")
        print(f"    ngang lớn nhất {o['ngang'][0]:.0f} = {o['ngang'][0] / h:.2f} × cao (@ {o['ngang'][1]:.2f}s); cao nhất y {o['cao'][0]:.0f} "
              f"(@ {o['cao'][1]:.2f}s); thấp nhất y {o['thap'][0]:.1f} (@ {o['thap'][1]:.2f}s); lúc cham_dat: "
              f"{[(round(t, 2), round(y, 1)) for t, y in o['cham']]}")
        if not chi_so:
            gif, png, nf = Q.ve(J, img, c, ten(d), os.path.join(TT, "xem") if nop else os.path.join(DUNG, "xem"))
            print(f"    {gif} ({nf} khung) | {png}")


def main(a):
    nop = "--nop" in a
    chi_so = "--chi-so" in a
    a = [x for x in a if not x.startswith("--")]
    cmd = a[0] if a else ""
    ds = [int(a[1])] if len(a) > 1 and a[1] in ("1", "2") else [2, 1]
    if cmd == "dung":
        for d in ds:
            dung(d)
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

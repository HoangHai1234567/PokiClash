# -*- coding: utf-8 -*-
"""Tiếng kết trận THẮNG / THUA (2026-12-04, người dùng: "phần thắng/thua vẫn chưa rõ ràng về âm thanh và hình ảnh"). Gen bằng Magnific
(ElevenLabs SFX, project PokiWar), 5 credit mỗi giây mỗi bản, 3 bản mỗi tiếng, tổng 210 credit; bản gốc ở tai_ve/:
- thang_1..3 (4 s): "Short triumphant victory fanfare stinger ...: a quick snare roll, bright brass trumpets rising in three notes into a big
  major final chord with a cymbal crash and a sparkly glockenspiel twinkle on top..."
- thua_1..3 (4 s): "Short defeat stinger ...: a slow descending phrase of muted brass in a minor key, three falling notes, with soft low
  strings underneath and a final soft low timpani thump..."
- dap_1..3 (2 s): "Big cartoon title slam for a game victory banner: a quick whoosh coming in, then one heavy punchy wooden stamp thump
  with a bright cymbal shimmer tail..."
- roi_1..3 (2 s): "A heavy stone sign dropping from above and hitting dirt ground: short falling air whistle, then one dull deep thud..."
- phao_1..3 (2 s): "Party popper confetti cannon: one bright pop burst followed by a short flutter of falling paper confetti..."
Chọn theo số đo (chưa nghe; đường bao RMS 0,25 s): thắng bản 3 (dâng dần tới hợp âm cuối ở ~1 s rồi ngân), thua bản 3 (tiếng trống
trầm kết ở 1,9 s), đập bản 2 (đánh ngay đầu, đuôi chũm chọe 0,7 s), rơi bản 2 cắt bắt đầu sát tiếng thịch (game phát lúc chữ chạm đất),
pháo bản 2 bỏ 1,1 s lặng đầu. Cắt đuôi lặng, mờ cuối 0,25 s, ghi .ogg vào Assets/03 Art/Audio/Sfx/ket_*.ogg.
Khoá tiếng trong game (Editor/AudioImportMenu.cs): battleWin, battleLose, outroWinSlam, outroLoseThud, confetti. Đổi bản thì sửa CHON
rồi chạy lại, xong chạy menu "PokiClash/Âm thanh/Nạp nhạc và tiếng" trong Unity.
    py -3 ArtGen/Sfx/ket_tran/dua_vao_unity.py      (cần numpy, soundfile)
"""
import os
import sys

import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, "..", "..", "..", "Assets", "03 Art", "Audio", "Sfx"))
# file ra: (bản gốc, bắt đầu (giây; None = 0,1 s trước đỉnh), kết thúc tối đa (giây))
CHON = {
    "ket_thang.ogg": ("thang_3.mp3", 0.0, 2.7),
    "ket_thua.ogg": ("thua_3.mp3", 0.0, 3.2),
    "ket_chu_dap.ogg": ("dap_2.mp3", 0.0, 1.0),
    "ket_chu_roi.ogg": ("roi_2.mp3", None, 1.6),
    "ket_phao_giay.ogg": ("phao_2.mp3", 1.10, 2.0),
}
FADE = 0.25


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    for dst, (src, t0, t1) in CHON.items():
        x, sr = sf.read(os.path.join(HERE, "tai_ve", src), always_2d=True)
        m = np.abs(x).max(1)
        if t0 is None:
            t0 = max(0.0, np.argmax(m) / sr - 0.1)
        # đuôi: tới khi dưới -45 dB so với đỉnh, không quá t1
        thr = m.max() * 10 ** (-45 / 20)
        idx = np.where(m > thr)[0]
        end = min(t1, idx[-1] / sr + 0.05)
        a, b = int(t0 * sr), int(end * sr)
        y = x[a:b].copy()
        n_in = int(0.005 * sr)
        y[:n_in] *= np.linspace(0, 1, n_in)[:, None]
        n_out = min(len(y), int(FADE * sr))
        y[-n_out:] *= np.linspace(1, 0, n_out)[:, None]
        p = os.path.join(OUT, dst)
        sf.write(p, y, sr, format="OGG", subtype="VORBIS")
        print(f"{dst}: {src} {t0:.2f}–{end:.2f} s ({len(y) / sr:.2f} s) -> {p}")


if __name__ == "__main__":
    main()

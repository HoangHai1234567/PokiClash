// Đoạn kết trận (2026-12-04, người dùng: "phần thắng/thua vẫn chưa rõ ràng về âm thanh và hình ảnh"): ~2 giây trên sân sau cú hạ gục
// cuối, trước hộp kết quả, cho mọi kiểu trận (ải thường, Đấu trường, Hang, Đền Huy Hiệu, Hầm đấu; BattleController.Finish gọi Run).
// File này điều phối nhịp: nhạc trận, kèn / nhạc thua, tiếng chữ đập, pháo giấy, rung tay, thoại; hình trên sân ở StageViewOutro.cs.
// Nhịp (giây thật, công cụ thử tua nhanh thì nhanh theo):
//   thắng: 0 nhạc trận nhỏ dần (0,25 s), tướng thắng bắt đầu mừng; 0,10 chữ "THẮNG!" hiện, đập xuống 0,24: tiếng nện + kèn "battleWin" +
//          rung Win; 0,46 pháo giấy hai góc (tiếng "confetti" sớm 0,1 s vì tiếng bắt đầu muộn); 0,55 sao lấp lánh quanh tướng thắng;
//          0,65 thoại tướng thắng; 0,90 loạt pháo giấy thứ hai, thưa hơn; 2,05 hộp kết quả.
//   thua / hòa: 0 nhạc trận tắt (0,2 s), nhạc "battleLose" (mở đầu nhẹ), sân tối dần (0,9 s); bên địch mừng (thua), tướng mình còn đứng
//          thì ủ rũ; 0,25 chữ "THUA RỒI" rơi, nện xuống 0,53: tiếng nện (sớm 0,1 s: tiếng có đoạn mở) + rung Lose; 0,60 tro rơi; 2,05 hộp.
// Chạm màn sau SkipAfter giây thì vào hộp ngay (sân vẫn chạy phía sau hộp). Tiếng chưa nạp thì dùng tiếng cũ ("win", "lose", "stamp").
// Hộp kết quả không phát lại tiếng / rung thắng thua (chỉ còn tiếng đóng dấu của con dấu).
using System;
using System.Collections;
using System.Collections.Generic;
using PokiClash.Core;
using UnityEngine;
using UnityEngine.InputSystem;

namespace PokiClash
{
    public static class BattleOutro
    {
        public const float Len = 2.05f, SkipAfter = 0.6f;
        const float WinTitleAt = 0.1f, LoseTitleAt = 0.25f;
        const float ThudLead = 0.12f, ConfettiLead = 0.1f; // tiếng có đoạn mở trước tiếng chính: phát sớm chừng này

        // fast: hệ số tua nhanh của trận (công cụ thử), 1 = thường
        public static IEnumerator Run(StageView st, Battle b, float fast = 1)
        {
            if (st == null || b == null) yield break;
            int w = b.winner;
            bool win = w == 0;
            st.OutroBegin(w);
            App.Audio?.MusicOut(win ? 0.25f : 0.2f);

            var beats = new List<(float at, Action go)>();
            if (win)
            {
                float hit = WinTitleAt + StageView.OutroWinFall;
                beats.Add((WinTitleAt, () => st.OutroTitle(true)));
                beats.Add((hit, () =>
                {
                    Sfx("outroWinSlam", "stamp");
                    Sfx("battleWin", "win");
                    Haptics.Play(Haptic.Win);
                }));
                beats.Add((0.46f - ConfettiLead, () => Sfx("confetti", null)));
                beats.Add((0.46f, () => st.OutroConfetti()));
                beats.Add((0.55f, () => st.OutroStars(0)));
                beats.Add((0.65f, () =>
                {
                    var f = b.ActiveOf(0);
                    if (f != null && !f.dead) HeroVoice.Play(f.hero, Teams.LookStar(b.Data.Cfg, f));
                }));
                beats.Add((0.9f, () => st.OutroConfetti(0.6f)));
            }
            else
            {
                float hit = LoseTitleAt + StageView.OutroLoseFall;
                beats.Add((0, () => Sfx("battleLose", "lose")));
                beats.Add((LoseTitleAt, () => st.OutroTitle(false)));
                beats.Add((hit - ThudLead, () => Sfx("outroLoseThud", "stamp", 0.8f)));
                beats.Add((hit, () => Haptics.Play(Haptic.Lose)));
                beats.Add((hit + 0.07f, () => st.OutroAsh()));
            }
            beats.Sort((x, y) => x.at.CompareTo(y.at));

            float t = 0;
            int next = 0;
            while (t < Len)
            {
                while (next < beats.Count && beats[next].at <= t)
                {
                    try
                    {
                        beats[next].go();
                    }
                    catch (Exception e)
                    {
                        Debug.LogException(e); // một nhịp hỏng không được chặn hộp kết quả
                    }
                    next++;
                }
                if (t >= SkipAfter && Tapped()) yield break;
                yield return null;
                t += Time.unscaledDeltaTime * Mathf.Max(0.01f, fast);
            }
        }

        // phát tiếng name nếu đã nạp, không thì tiếng dự phòng (null: bỏ)
        static void Sfx(string name, string fallback, float pitch = 1)
        {
            var a = App.Audio;
            if (a == null) return;
            if (a.HasClip(name)) a.Play(name, 1, pitch);
            else if (!string.IsNullOrEmpty(fallback)) a.Play(fallback);
        }

        static bool Tapped()
        {
            var p = Pointer.current;
            return p != null && p.press.wasPressedThisFrame;
        }
    }
}

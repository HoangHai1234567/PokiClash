// Thoại tướng (2026-11-29): mỗi tướng một câu (gen Magnific ElevenLabs, chọn ở ArtGen/Sfx/giong/chot.json, đưa vào game bằng
// ArtGen/Sfx/giong/xuat_giong.py rồi menu "PokiClash/Âm thanh/Nạp nhạc và tiếng"). Phát khi tướng phe mình ra sân (BattleController
// EnterBoth, BattlePlayer Swap) và khi mở chi tiết tướng (HeroDetailDialog.Show). Dạng đầu của tướng nhiều dạng dùng bản riêng
// "voice_<mã>_1" nếu có (giọng non hơn), không thì mọi dạng chung một câu. Tướng có nhiều đoạn (người dùng chọn nhiều, 2026-11-30):
// "voice_<mã>", "voice_<mã>_b", "voice_<mã>_c"... mỗi lần phát ngẫu nhiên một đoạn, không lặp liền đoạn vừa phát. Tướng chưa có câu
// thì im. Một giọng một lúc, nhạc nền hạ xuống khi nói (AudioService.Voice).
using System.Collections.Generic;
using PokiClash.Core;
using UnityEngine;

namespace PokiClash
{
    public static class HeroVoice
    {
        public const string Prefix = "voice_";
        const string Alt = "bcdefgh"; // hậu tố các đoạn thêm

        static readonly List<string> pool = new List<string>();
        static readonly Dictionary<string, string> last = new Dictionary<string, string>();

        // star như HeroArt.FormOf (0 = sao của người chơi); delay: chờ cho tiếng mở hộp / clip ra sân bắt đầu trước
        public static bool Play(HeroDef h, int star = 0, float delay = 0)
        {
            if (h == null || App.Audio == null) return false;
            string key = Prefix + h.id;
            if (h.forms != null && h.forms.Length > 1 && HeroArt.FormOf(h, star) == h.forms[0] && App.Audio.HasClip(key + "_1"))
                return App.Audio.Voice(key + "_1", delay);
            pool.Clear();
            if (App.Audio.HasClip(key)) pool.Add(key);
            foreach (char c in Alt)
            {
                string k = key + "_" + c;
                if (!App.Audio.HasClip(k)) break;
                pool.Add(k);
            }
            if (pool.Count == 0) return false;
            last.TryGetValue(h.id, out var prev);
            if (pool.Count > 1 && prev != null) pool.Remove(prev);
            string pick = pool[Random.Range(0, pool.Count)];
            bool ok = App.Audio.Voice(pick, delay);
            if (ok) last[h.id] = pick;
            return ok;
        }
    }
}

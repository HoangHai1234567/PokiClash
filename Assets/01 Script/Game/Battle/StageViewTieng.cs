// TIẾNG CHIÊU trên sân (2026-11-24, làm lại 2026-11-28; bảng tiếng ở SkillSfx.cs). Một chỗ điều phối: StageView gọi SkillSound ở PreFx / AtkFx
// / UltFx / FireBeam với mã chiêu và giờ tới lúc trúng; các mốc của bảng hẹn theo giờ SÂN (HatLua.At: dừng / tua cùng trận), cao độ ±4 %
// cho đỡ nhàm. Chiêu nhiều phát nghe từng cú: mỗi cú rung màn (HatLua.Shake) hay nhịp trúng (NuocPulse / DanhTrung / HoaTrung) của chiêu
// đang diễn gọi ImpactSound — trước lúc trúng là tiếng "cast" (dậm, bắn pháo), sau lúc trúng là "rep" (đạn, thiên thạch, nhát chém tới
// nơi) hay "big" (cú rung mạnh nhất, nổ kết), cách nhau ≥ 0,1 s, tối đa 16 cú. Chiêu mới (clip đánh / chiêu / tuyệt kỹ bắt đầu) xoá chiêu
// cũ nên cú rung của đòn sau không phát nhầm tiếng chiêu trước.
// 2026-12-01: NhipSound: cú có tên do hàm hạt báo đúng lúc (HatLua.Nhip: từng tia sét, từng nhát chém / vết nổ) → tiếng "tên=tiếng" của bảng,
// mỗi cú một tiếng. LocSound: NỀN TIẾNG LỐC (người dùng: "tiếng lốc xoáy các hệ chưa được rõ ràng"; trước: fx_loc một phát ở đầu chiêu, lốc
// sống vài giây bị tiếng nước / nổ / đá lấn): hàm lốc vẽ sẵn của mọi hệ báo HatLua.Loc(hệ, đời) lúc lốc hiện → fx_loc gối đầu mỗi LocNhip
// giây suốt đời lốc (cao độ đổi nhẹ từng lớp, lớp đầu nhỏ rồi to dần, nhỏ dần lúc lốc tan), lót tiếng theo hệ nhỏ hơn cách một lớp; nhiều lốc
// chồng giờ gộp một nền; trong lúc có nền lốc, tiếng cú trúng phụ (rep / cast) nhỏ đi LocNen cho tiếng lốc nổi lên.
using UnityEngine;

namespace PokiClash
{
    public sealed partial class StageView
    {
        const float RepGap = 0.1f, CastGap = 0.15f, PulseMin = 0.35f;
        const float LocNhip = 0.6f, LocNen = 0.7f;
        const int RepMax = 16;

        SkillSfx.Cue tieng;          // chiêu đang diễn (null = không có)
        float tiengTrung, tiengHet;  // giờ sân lúc trúng, hết cửa sổ nghe cú trúng phụ
        float tiengRep, tiengCast;   // giờ sân của tiếng cú trúng / tiếng cast vừa phát
        int tiengSoRep;
        bool tiengBig;
        float locHet = -9, locXep = -9; // giờ sân: lốc tan sau cùng, lớp fx_loc đã hẹn xa nhất
        float locManh;
        int locLop;
        string locHe;

        void TiengMoi() => tieng = null;

        void SkillSound(Actor a, string kind, float tHit)
        {
            if (a?.hero == null || App.Audio == null) return;
            var cue = SkillSfx.Get(kind, a.hero.elem, a.hero.id);
            if (cue == null) return;
            tHit = Mathf.Max(0, tHit);
            tieng = cue;
            tiengTrung = Clock + tHit;
            tiengHet = tiengTrung + cue.win;
            tiengRep = tiengTrung; // cú rung đúng lúc trúng đã có tiếng trúng của bảng
            tiengCast = -9;
            tiengSoRep = 0;
            tiengBig = false;
            var h = Hat;
            foreach (var m in cue.marks)
            {
                float at = SkillSfx.When(m, tHit);
                string s = m.snd;
                float vol = at <= 0.02f ? 0.85f : 0.9f;
                if (at <= 0.02f || h == null) Tieng(s, vol);
                else h.At(at, () => Tieng(s, vol));
            }
        }

        static void Tieng(string s, float vol) => App.Audio?.Play(s, vol, Random.Range(0.96f, 1.04f));

        // mag: độ rung (Shake) hoặc độ mạnh nhịp trúng 0..1 (pulse)
        void ImpactSound(float mag, bool pulse)
        {
            var c = tieng;
            if (c == null || Clock > tiengHet) return;
            if (pulse ? mag < PulseMin : mag < c.min) return;
            float now = Clock;
            float nen = now < locHet ? LocNen : 1; // đang có nền lốc: tiếng phụ nhỏ đi
            if (now < tiengTrung - 0.05f)
            {
                if (c.cast == null || now - tiengCast < CastGap) return;
                tiengCast = now;
                Tieng(c.cast, 0.8f * nen);
                return;
            }
            if (now - tiengRep < RepGap) return;
            if (c.big != null && !tiengBig && !pulse && mag >= c.bigMin)
            {
                tiengBig = true;
                tiengRep = now;
                Tieng(c.big, 1f);
                return;
            }
            if (c.rep == null || tiengSoRep >= RepMax) return;
            tiengSoRep++;
            tiengRep = now;
            Tieng(c.rep, 0.75f * nen);
        }

        // cú có tên (HatLua.Nhip): bảng của chiêu đang diễn khai "tên=tiếng" thì phát, độ to / cao độ do hàm hạt đưa. Cú rung đi kèm ngay sau
        // (trong RepGap) không phát thêm tiếng "rep"
        void NhipSound(string ten, float vol, float pitch)
        {
            var c = tieng;
            if (c?.nhip == null || App.Audio == null || !c.nhip.TryGetValue(ten, out var s)) return;
            App.Audio.Play(s, vol, pitch);
            tiengRep = Mathf.Max(tiengRep, Clock);
        }

        static readonly float[] LocCao = { 1.06f, 0.96f, 1.03f, 0.94f, 1f };

        // một lốc vừa hiện (HatLua.Loc), sống song giây: mở nền mới hoặc kéo dài nền đang chạy, hẹn thêm lớp fx_loc tới lúc lốc tan sau cùng
        void LocSound(string he, float song, float manh)
        {
            var h = Hat;
            if (App.Audio == null || h == null || song <= 0.05f) return;
            float now = Clock;
            if (now > locHet + 0.05f) // nền mới
            {
                locXep = now - LocNhip;
                locLop = 0;
                locManh = 0;
            }
            locHet = Mathf.Max(locHet, now + song);
            locManh = Mathf.Max(locManh, manh);
            locHe = he;
            while (locXep + LocNhip < locHet - 0.3f)
            {
                locXep += LocNhip;
                float at = locXep - now;
                if (at <= 0.01f) LocLop();
                else h.At(at, LocLop);
            }
        }

        // một lớp nền lốc (fx_loc phồng lên tới đỉnh ~0,7 s sau đầu tệp, tắt hẳn ở 1,9 s): độ to theo lúc lốc mọc / tan đo ở giờ phát (nền có
        // thể vừa được kéo dài); lót tiếng theo hệ cách một lớp
        void LocLop()
        {
            float r = locHet - Clock;
            if (r < 0.2f || App.Audio == null) return;
            float vao = locLop == 0 ? 0.62f : locLop == 1 ? 0.85f : 1f;   // to dần lúc lốc mạnh lên
            float tan = Mathf.Clamp01((r - 0.15f) / 0.85f);               // nhỏ dần lúc lốc tan
            float m = Mathf.Clamp01(locManh);
            float vol = (0.85f + 0.15f * m) * vao * Mathf.Lerp(0.35f, 1f, tan);
            App.Audio.Play("fx_loc", vol, LocCao[locLop % LocCao.Length] * (1.03f - 0.06f * m)); // lốc mạnh trầm hơn
            if ((locLop & 1) == 0)
            {
                string s = null;
                float v = 0, p = 1;
                switch (locHe)
                {
                    case "hoa": s = "fx_lua_bay"; v = 0.5f; break;           // lửa phù phù
                    case "thuy": s = "fx_mua"; v = 0.55f; p = 1.1f; break;   // nước bụi xối
                    case "tho": s = "fx_mua"; v = 0.5f; p = 0.78f; break;    // cát rào rạo (tiếng mưa hạ giọng)
                    case "moc": s = "fx_la"; v = 0.45f; break;               // lá xào xạc
                }
                if (s != null) App.Audio.Play(s, v * vol, p * Random.Range(0.96f, 1.04f));
            }
            locLop++;
        }
    }
}

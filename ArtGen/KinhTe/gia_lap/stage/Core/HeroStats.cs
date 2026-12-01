// Chỉ số tướng, một nguồn cho trận và màn Tướng (chép heroStats của Web/src/core/battle.ts).
//   m    = sức theo độ hiếm × (1 + lvStep)^(cấp − 1) × hệ số sao
//          (thang cấp 1–200 từ 2026-11-04: mỗi cấp mạnh thêm lvStep, nhân dồn, để chênh 1 cấp ở cấp 150 nặng như ở cấp 5)
//   hệ số sao (bậc sao 2026-11-17, StarTier) = tierPower[bậc] × (1 + starStep·(sao trong bậc − 1)): mỗi sao trong bậc cộng ít,
//          tiến hóa sang bậc sau là cú nhảy rõ
//   Máu  = hpBase  × √(máu gốc / tb) × m (× bossHp)
//   Công = atkBase × √(max(công, công phép) / tb) × m (× bossAtk)
//   Thủ  = defBase × √(tb(thủ, thủ phép) / tb) × m
//   Tốc  = tốc gốc + cấp
// tb là trung bình (công, thủ, máu) của chính tướng. mods: phần cộng của side meta (huy hiệu, đá tiềm năng), mặc định không có.
using System;
using System.Collections.Generic;

namespace PokiClash.Core
{
    public sealed class StatMods
    {
        public double hpPct, atkPct, defPct; // cộng phần trăm (0,05 = +5%)
        public double spd; // cộng thẳng
        public bool IsEmpty => hpPct == 0 && atkPct == 0 && defPct == 0 && spd == 0;
    }

    public struct Stats
    {
        public double hp, atk, def, spd;
    }

    public static class HeroStats
    {
        // sức theo độ hiếm (Thường, Khá, Hiếm, Sử thi, Huyền thoại). 2026-11-17 (người dùng: boss cuối đảo phải cách xa tướng thứ 9):
        // giãn từ 1; 1,1; 1,22; 1,36; 1,5 để Huyền thoại hơn Sử thi cùng cấp, cùng sao khoảng 30% lực chiến, các bậc dưới cách đều
        // khoảng 12%. Địch đảo 70 ải quy về Khá (Islands.EnemyMods) nên chỉ tướng của người chơi đổi sức.
        static readonly double[] RarityPower = { 1, 1.1, 1.23, 1.38, 1.76 };

        public static double PowerOf(Rarity r) => RarityPower[(int)r];
        public static Dictionary<string, double> HeroMult;
        public static double PowerOfHero(HeroDef h) => HeroMult != null && HeroMult.TryGetValue(h.id, out var v) ? v : RarityPower[(int)h.rarity];

        // hệ số sao: bậc (Đồng, Bạc, Vàng, Kim Cương) nhân tierPower, mỗi sao trong bậc thêm starStep. Asset cũ chưa có tierPower
        // (chưa chạy lại "Nhập dữ liệu") thì theo công thức cũ 1 + starStep·(sao − 1).
        public static double StarMult(BalanceConfig cfg, int star)
        {
            var tp = cfg.tierPower;
            if (tp == null || tp.Length < StarTier.Count) return 1 + cfg.starStep * (star - 1);
            star = Math.Max(1, Math.Min(StarTier.MaxStar, star));
            return tp[StarTier.Tier(star)] * (1 + cfg.starStep * (StarTier.InTier(star) - 1));
        }

        // hệ số của cấp: (1 + lvStep)^(cấp − 1). Thủ của trận cũng so với defK × hệ số cấp của người đánh (Battle.Hit),
        // nên hai bên cùng cấp thì thủ giảm sát thương như nhau ở mọi cấp
        public static double LevelMult(BalanceConfig cfg, int level) => Math.Pow(1 + cfg.lvStep, level - 1);

        public static Stats Compute(BalanceConfig cfg, HeroDef h, int level, int star, bool boss = false, StatMods mods = null)
        {
            double atkP = h.stats[0], defP = h.stats[1], matk = h.stats[2], mdef = h.stats[3], hpS = h.stats[4], spd = h.stats[5];
            double a = Math.Max(atkP, matk), d = (defP + mdef) / 2, mean = (a + d + hpS) / 3;
            double m = PowerOfHero(h) * LevelMult(cfg, level) * StarMult(cfg, star);
            double hp = cfg.hpBase * Math.Sqrt(hpS / mean) * m * (boss ? cfg.bossHp : 1);
            double atk = cfg.atkBase * Math.Sqrt(a / mean) * m * (boss ? cfg.bossAtk : 1);
            double def = cfg.defBase * Math.Sqrt(d / mean) * m;
            // nhân thêm chỉ khi có mods, để số không mods khớp từng bit với bản web
            if (mods != null && !mods.IsEmpty)
            {
                hp *= 1 + mods.hpPct;
                atk *= 1 + mods.atkPct;
                def *= 1 + mods.defPct;
                spd += mods.spd;
            }
            return new Stats { hp = Js.Round(hp), atk = Js.Round(atk), def = Js.Round(def), spd = spd + level };
        }

        // Lực chiến (chỉ để hiện, trận không dùng): 2·√(máu hiệu dụng × Công), máu hiệu dụng = Máu × (k + Thủ) / k với
        // k = defK × hệ số cấp (sát thương nhận × k / (k + Thủ) khi người đánh cùng cấp). Tăng gần đúng tỉ lệ với m: tướng thường cấp 1 khoảng 800.
        public static int Power(BalanceConfig cfg, Stats s, int level)
        {
            double k = cfg.defK * LevelMult(cfg, level);
            return (int)Math.Round(2 * Math.Sqrt(s.hp * (k + s.def) / k * s.atk));
        }

        // chỉ số một tướng khi vào trận (khớp Battle.MakeFighter), để hiện ở hộp Chuẩn bị trận; tướng tiến hóa trong trận thì theo
        // dạng form của dòng (máu, Công nhân hệ số của dạng, Battle.EvoMult)
        public static Stats InBattle(BalanceConfig cfg, HeroDef h, Member m, int form = 0)
        {
            var s = Compute(cfg, h, m.level, m.star, m.boss, m.mods);
            if (!m.evo) return s;
            var k = Battle.EvoMult(cfg, Math.Max(1, h.forms.Length), form);
            s.hp = Js.Round(s.hp * k.hp);
            s.atk = Js.Round(s.atk * k.atk);
            return s;
        }

        // lực chiến của một tướng trong đội (cấp, sao, boss, phần cộng, cấp thẻ); boss tiến hóa gánh máu cả dòng (cfg.bossEvoHp)
        public static int Power(BalanceConfig cfg, HeroDef h, Member m)
        {
            var s = Compute(cfg, h, m.level, m.star, m.boss, m.mods);
            if (m.evo) s.hp *= cfg.bossEvoHp;
            int p = Power(cfg, s, m.level);
            double k = CardPowerMult(cfg, m);
            return k == 1 ? p : (int)Math.Round(p * k);
        }

        // phần lực chiến của cấp thẻ (BalanceConfig.cardPower, 2026-12-02): theo cấp trung bình ba thẻ (Chiêu, Tuyệt kỹ, Bị động)
        public static double CardPowerMult(BalanceConfig cfg, Member m)
        {
            if (cfg.cardPower <= 0) return 1;
            double avg = Math.Max(1, (m.cardSkill + m.cardUlt + m.cardPassive) / 3.0);
            return 1 + cfg.cardPower * (avg - 1);
        }
    }

    public static class TeamPower
    {
        public static int Of(BalanceConfig cfg, GameData d, TeamSetup t)
        {
            int sum = 0;
            foreach (var m in t.members) sum += HeroStats.Power(cfg, d.Hero(m.heroId), m);
            return sum;
        }

        // 12345 -> "12.345" (dấu chấm ngăn nghìn như tiếng Việt)
        public static string Text(int v) => v.ToString("#,0", System.Globalization.CultureInfo.InvariantCulture).Replace(',', '.');

        // khắc hệ quy ra hệ số lực chiến của đội mình trước đội địch (2026-12-02): giả lập 1 đấu 1 cho thấy bị khắc (×1,5 / ×0,75) phải hơn
        // khoảng 41% lực chiến mới ngang, khắc thì ngang lực chiến đã thắng như hơn 41%, đúng bằng √(hệ số mình đánh ÷ hệ số bị đánh).
        // Mỗi cặp (tướng mình, tướng địch) lấy hệ số đó (tính luật tướng đồng hành), trung bình nhân theo trọng số lực chiến hai bên.
        // 1: không ai khắc ai; dưới 1: đội mình bị khắc. Chỉ để hiện (nhãn Dễ / Khó ở hộp chuẩn bị trận), không vào lực chiến
        public static double ElemFactor(BalanceConfig cfg, GameData d, TeamSetup mine, TeamSetup foe)
        {
            double sumW = 0, sumL = 0;
            foreach (var a in mine.members)
            foreach (var b in foe.members)
            {
                var ha = d.Hero(a.heroId);
                var hb = d.Hero(b.heroId);
                if (ha == null || hb == null) continue;
                double w = (double)HeroStats.Power(cfg, ha, a) * HeroStats.Power(cfg, hb, b);
                double e = System.Math.Sqrt(Elements.Mult(ha.elem, hb.elem, a.partner, b.partner) / Elements.Mult(hb.elem, ha.elem, b.partner, a.partner));
                sumW += w;
                sumL += w * System.Math.Log(e);
            }
            return sumW > 0 ? System.Math.Exp(sumL / sumW) : 1;
        }
    }
}

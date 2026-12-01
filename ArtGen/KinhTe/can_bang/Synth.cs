// Giả lập cân bằng không cần bản lưu: đội dựng tay (không huy hiệu, tiềm năng, Sổ Phép, không tướng đồng hành), hai bên máy tự đánh,
// mỗi cặp đánh cả hai lượt đi trước (bên 0 luôn đi trước mỗi hiệp ở trận thường).
//   synth scen                 : trận giống người dùng kể (cấp 100, 2 tướng Kim ~50k gặp 2 tướng Hỏa ~35k ở Hang / Đền)
//   synth curve [n]            : tỉ lệ thắng theo tỉ lệ lực chiến, cùng hệ trung tính và khi bị khắc hệ
//   synth matrix [lực chiến] [n] [sao] [thẻ] : 50 tướng chỉnh cấp cho cùng lực chiến, đánh vòng tròn 1 đấu 1
using System;
using System.Collections.Generic;
using System.Linq;
using PokiClash.Core;

static class Synth
{
    static SaveData Make(GameData d, int lv, params (string id, int star, int card)[] heroes)
    {
        var s = SaveData.New(d, 0, d.Starters[0]);
        Tutorial.Skip(s);
        s.starter = ""; // không tướng đồng hành (đồng hành không chịu thiệt khắc hệ)
        s.level = lv;
        foreach (var (id, star, card) in heroes)
        {
            var p = s.Hero(id);
            p.owned = true;
            p.star = star;
            p.skill.lv = p.ult.lv = p.passive.lv = card;
        }
        s.team = heroes.Select(h => h.id).ToList();
        return s;
    }

    static TeamSetup Team(GameData d, SaveData s)
    {
        var t = Teams.Player(s, s.team, d);
        t.ai = true;
        return t;
    }

    static int Power(GameData d, SaveData s) => TeamPower.Of(d.Cfg, d, Teams.Player(s, s.team, d));

    // đội nhân đều máu và công ×f (lực chiến ×f, giữ cấp, tốc độ, thẻ)
    static TeamSetup Scaled(GameData d, SaveData s, double f)
    {
        var t = Team(d, s);
        foreach (var m in t.members) m.mods = new StatMods { hpPct = f - 1, atkPct = f - 1 };
        return t;
    }

    static int PowerScaled(GameData d, SaveData s, double f) => TeamPower.Of(d.Cfg, d, Scaled(d, s, f));

    // A (×fa) đánh B (×fb) n trận mỗi lượt đi trước; trả tỉ lệ thắng của A
    static double DuelScaled(GameData d, SaveData a, double fa, SaveData b, double fb, int n, int seed0 = 1)
    {
        int w = 0;
        for (int k = 0; k < n; k++)
        {
            uint seed = (uint)(seed0 * 100003 + k * 7919 + 13);
            var b1 = Battle.Create(d, Scaled(d, a, fa), Scaled(d, b, fb), seed, a.level, b.level);
            BattleSim.Run(b1);
            if (b1.winner == 0) w++;
            var b2 = Battle.Create(d, Scaled(d, b, fb), Scaled(d, a, fa), seed ^ 0x5bd1e995u, b.level, a.level);
            BattleSim.Run(b2);
            if (b2.winner == 1) w++;
        }
        return w / (2.0 * n);
    }

    // A đánh B n trận mỗi lượt đi trước; trả tỉ lệ thắng của A
    static double Duel(GameData d, SaveData a, SaveData b, int n, int seed0 = 1)
    {
        int w = 0;
        for (int k = 0; k < n; k++)
        {
            uint seed = (uint)(seed0 * 100003 + k * 7919 + 13);
            var b1 = Battle.Create(d, Team(d, a), Team(d, b), seed, a.level, b.level);
            BattleSim.Run(b1);
            if (b1.winner == 0) w++;
            var b2 = Battle.Create(d, Team(d, b), Team(d, a), seed ^ 0x5bd1e995u, b.level, a.level);
            BattleSim.Run(b2);
            if (b2.winner == 1) w++;
        }
        return w / (2.0 * n);
    }

    // cấp để một tướng (sao, thẻ) có lực chiến gần target nhất
    static int LevelFor(GameData d, string id, int star, int card, int target)
    {
        int best = 1, bd = int.MaxValue;
        for (int lv = 1; lv <= 260; lv++)
        {
            int p = Power(d, Make(d, lv, (id, star, card)));
            if (Math.Abs(p - target) < bd)
            {
                bd = Math.Abs(p - target);
                best = lv;
            }
        }
        return best;
    }

    public static int Run(GameData d, string[] a)
    {
        string cmd = a.Length > 0 ? a[0] : "scen";
        if (cmd == "scen") return Scen(d);
        if (cmd == "scen2") return Scen2(d);
        if (cmd == "cards") return Cards(d, a.Length > 1 ? int.Parse(a[1]) : 60);
        if (cmd == "team2") return Team2(d, a.Length > 1 ? int.Parse(a[1]) : 400, a.Length > 2 ? int.Parse(a[2]) : 8);
        if (cmd == "curve") return Curve(d, a.Length > 1 ? int.Parse(a[1]) : 40);
        if (cmd == "matrix") return Matrix(d, a.Length > 1 ? int.Parse(a[1]) : 30000, a.Length > 2 ? int.Parse(a[2]) : 6, a.Length > 3 ? int.Parse(a[3]) : 6, a.Length > 4 ? int.Parse(a[4]) : 3,
            a.Length > 5 ? int.Parse(a[5]) : 100);
        Console.WriteLine("lệnh: scen | curve [n] | matrix [lực chiến] [n] [sao] [thẻ]");
        return 1;
    }

    static List<HeroDef> Of(GameData d, Elem e) => d.Heroes.Where(h => h.elem == e && !h.minion).ToList();

    static int Scen(GameData d)
    {
        Console.WriteLine("Hang Tiềm Năng hệ Hỏa (theo cấp, không lọc bản lưu):");
        for (int t = 0; t < d.Cfg.cave.tiers.Count; t++)
        {
            var st = Potential.CaveStage(d, Elem.Hoa, t);
            var en = Teams.Enemy(st, d);
            Console.WriteLine($"  tầng {t} {d.Cfg.cave.tiers[t].name} cấp {d.Cfg.cave.tiers[t].level} buff {d.Cfg.cave.tiers[t].buff:+0.00;-0.00}: " +
                              $"{string.Join(" + ", en.members.Select(m => d.Hero(m.heroId).name + (m.boss ? "(boss)" : "")))} lực chiến {TeamPower.Of(d.Cfg, d, en)}");
        }
        Console.WriteLine("Đền Huy Hiệu dãy Hỏa, trận 2 (hai tướng) mỗi bậc:");
        for (int t = 1; t <= Badges.MaxTier(d.Cfg); t++)
        {
            var st = Badges.Stage(d, Elem.Hoa, t, 2);
            var en = Teams.Enemy(st, d);
            Console.WriteLine($"  bậc {t}: cấp {st.enemies.Max(e => e.level)} {string.Join(" + ", en.members.Select(m => d.Hero(m.heroId).name))} lực chiến {TeamPower.Of(d.Cfg, d, en)}");
        }
        // trận gần đúng lời người dùng: chọn tầng hang / bậc đền có địch Hỏa gần 35k và cấp gần 100; đội 2 tướng Kim cấp 100, chỉnh sao cho
        // gần 50k; so với đội cùng lực chiến hệ trung tính (Thổ) và hệ khắc Hỏa (Thủy)
        StageDef pick = null;
        int bestGap = int.MaxValue;
        for (int t = 0; t < d.Cfg.cave.tiers.Count; t++)
        {
            var st = Potential.CaveStage(d, Elem.Hoa, t);
            int g = Math.Abs(TeamPower.Of(d.Cfg, d, Teams.Enemy(st, d)) - 35000);
            if (g < bestGap) { bestGap = g; pick = st; }
        }
        for (int t = 1; t <= Badges.MaxTier(d.Cfg); t++)
        {
            var st = Badges.Stage(d, Elem.Hoa, t, 2);
            int g = Math.Abs(TeamPower.Of(d.Cfg, d, Teams.Enemy(st, d)) - 35000);
            if (g < bestGap) { bestGap = g; pick = st; }
        }
        var foe = Teams.Enemy(pick, d);
        int foeLv = pick.enemies.Max(e => e.level);
        Console.WriteLine($"\nTrận chọn: {pick.name} (địch cấp {foeLv}, lực chiến {TeamPower.Of(d.Cfg, d, foe)})");
        foreach (var e in new[] { Elem.Kim, Elem.Tho, Elem.Thuy })
        {
            var hs = Of(d, e).OrderByDescending(h => (int)h.rarity).Take(2).Select(h => h.id).ToArray();
            int lv = 100;
            int star = 1;
            SaveData s = null;
            for (star = 1; star <= StarTier.MaxStar; star++)
            {
                s = Make(d, lv, (hs[0], star, 2), (hs[1], star, 2));
                if (Power(d, s) >= 50000) break;
            }
            double w = Win(d, s, pick, 200);
            Console.WriteLine($"  đội {e} ({string.Join(", ", hs.Select(h => d.Hero(h).name))}, cấp {lv} sao {star} thẻ 2): lực chiến {Power(d, s)} → thắng {w:P0}");
        }
        return 0;
    }

    // mọi cặp 2 tướng Kim, cấp 100, chỉnh sao (thẻ 1 và 3) cho lực chiến gần 50k; đánh Đền Hỏa Bạc trận 2 (hạt giống cố định như game và
    // hạt giống ngẫu nhiên) và Hang Hỏa tầng 3
    static int Scen2(GameData d)
    {
        var badge = Badges.Stage(d, Elem.Hoa, 2, 2);
        uint fixedSeed = Badges.Seed(d, Elem.Hoa, 2, 2);
        var cave = Potential.CaveStage(d, Elem.Hoa, 3);
        var kim = Of(d, Elem.Kim);
        Console.WriteLine($"Đền Hỏa Bạc trận 2: {TeamPower.Of(d.Cfg, d, Teams.Enemy(badge, d))} | Hang Hỏa tầng 3: {TeamPower.Of(d.Cfg, d, Teams.Enemy(cave, d))}");
        Console.WriteLine("| Đội Kim | Sao | Thẻ | Lực chiến | Đền: thắng (ngẫu nhiên) | Đền: hạt giống cố định | Hang tầng 3: thắng |");
        Console.WriteLine("|---|---|---|---|---|---|---|");
        int lose = 0, rows = 0;
        var wins = new List<double>();
        for (int i = 0; i < kim.Count; i++)
        for (int j = i + 1; j < kim.Count; j++)
        foreach (int card in new[] { 1, 3 })
        {
            SaveData s = null;
            int star;
            for (star = 1; star <= StarTier.MaxStar; star++)
            {
                s = Make(d, 100, (kim[i].id, star, card), (kim[j].id, star, card));
                if (Power(d, s) >= 48000) break;
            }
            int p = Power(d, s);
            if (p < 45000 || p > 56000) continue;
            double wr = Win(d, s, badge, 150);
            var fb = Battle.Create(d, Team(d, s), Teams.Enemy(badge, d), fixedSeed, s.level, Math.Max(s.level, badge.enemies[0].level));
            BattleSim.Run(fb);
            double wc = Win(d, s, cave, 150);
            rows++;
            wins.Add(wr);
            if (fb.winner != 0) lose++;
            Console.WriteLine($"| {kim[i].name} ({kim[i].rarity}) + {kim[j].name} ({kim[j].rarity}) | {star} | {card} | {p} | {wr:P0} | {(fb.winner == 0 ? "thắng" : "THUA")} | {wc:P0} |");
        }
        Console.WriteLine($"\n{rows} đội; thắng Đền trung bình {wins.Average():P0}, thấp nhất {wins.Min():P0}; hạt giống cố định: thua {lose}/{rows} đội");
        return 0;
    }

    // cấp thẻ đáng bao nhiêu lực chiến: tướng thẻ cấp c (cả 3 thẻ) đánh chính nó thẻ cấp 1 nhân máu, công ×f; chia đôi tìm f cho 50%
    static int Cards(GameData d, int n)
    {
        var hs = d.Heroes.Where(h => !h.minion).GroupBy(h => h.rarity).SelectMany(g => g.OrderBy(h => h.id).Take(3)).ToList();
        Console.WriteLine($"Hệ số lực chiến tương đương của cấp thẻ (cấp 100, sao 6; {n} trận mỗi lượt đi trước, chia đôi 9 bước):");
        Console.WriteLine("| Tướng | thẻ 2 | thẻ 3 | thẻ 4 | thẻ 5 |");
        Console.WriteLine("|---|---|---|---|---|");
        var sum = new double[6];
        foreach (var h in hs)
        {
            var low = Make(d, 100, (h.id, 6, 1));
            var cells = new List<string>();
            for (int c = 2; c <= 5; c++)
            {
                var hi = Make(d, 100, (h.id, 6, c));
                double lo = 1.0, up = 2.0;
                for (int it = 0; it < 9; it++)
                {
                    double mid = (lo + up) / 2;
                    if (DuelScaled(d, hi, 1, low, mid, n, c * 31 + it) > 0.5) lo = mid;
                    else up = mid;
                }
                double f = (lo + up) / 2;
                sum[c] += f;
                cells.Add($"×{f:0.00}");
            }
            Console.WriteLine($"| {h.name} ({h.rarity}) | " + string.Join(" | ", cells) + " |");
        }
        Console.WriteLine("| **Trung bình** | " + string.Join(" | ", Enumerable.Range(2, 4).Select(c => $"×{sum[c] / hs.Count:0.00}")) + " |");
        return 0;
    }

    // đội 2 tướng ghép ngẫu nhiên (cố định hạt giống), mỗi tướng nhân máu, công cho lực chiến bằng nhau; mỗi đội đánh k đội ngẫu nhiên
    // khác, mỗi cặp 4 trận mỗi lượt đi trước; tỉ lệ thắng của từng tướng = trung bình các trận đội có nó (chỉ cặp đội không dính khắc hệ)
    static int Team2(GameData d, int teams, int k)
    {
        var hs = d.Heroes.Where(h => !h.minion).ToList();
        var rng = new Rng(12345);
        var baseS = hs.ToDictionary(h => h.id, h => Make(d, 100, (h.id, 6, 3)));
        var f = hs.ToDictionary(h => h.id, h => 15000.0 / Power(d, baseS[h.id]));
        var list = new List<(string a, string b)>();
        while (list.Count < teams)
        {
            var a = rng.Pick(hs).id;
            var b = rng.Pick(hs).id;
            if (a != b) list.Add((a, b));
        }
        TeamSetup T((string a, string b) t)
        {
            var s = Make(d, 100, (t.a, 6, 3), (t.b, 6, 3));
            var ts = Team(d, s);
            foreach (var m in ts.members) m.mods = new StatMods { hpPct = f[m.heroId] - 1, atkPct = f[m.heroId] - 1 };
            return ts;
        }
        bool Neutral((string a, string b) x, (string a, string b) y) =>
            new[] { x.a, x.b }.All(p => new[] { y.a, y.b }.All(q => Elements.Mult(d.Hero(p).elem, d.Hero(q).elem) == 1 && Elements.Mult(d.Hero(q).elem, d.Hero(p).elem) == 1));
        var acc = hs.ToDictionary(h => h.id, h => (w: 0.0, n: 0));
        int games = 0;
        for (int i = 0; i < list.Count; i++)
        for (int j = 0; j < k; j++)
        {
            var o = list[rng.Int(0, list.Count - 1)];
            if (o.Equals(list[i]) || !Neutral(list[i], o)) continue;
            int w = 0;
            for (int r = 0; r < 4; r++)
            {
                uint seed = (uint)(i * 7919 + j * 104729 + r * 13);
                var b1 = Battle.Create(d, T(list[i]), T(o), seed, 100, 100);
                BattleSim.Run(b1);
                if (b1.winner == 0) w++;
                var b2 = Battle.Create(d, T(o), T(list[i]), seed ^ 0x9e3779b9u, 100, 100);
                BattleSim.Run(b2);
                if (b2.winner == 1) w++;
            }
            double wr = w / 8.0;
            games++;
            foreach (var h in new[] { list[i].a, list[i].b }) acc[h] = (acc[h].w + wr, acc[h].n + 1);
            foreach (var h in new[] { o.a, o.b }) acc[h] = (acc[h].w + 1 - wr, acc[h].n + 1);
        }
        Console.WriteLine($"Đội 2 tướng ghép ngẫu nhiên, cùng lực chiến mỗi tướng; {games} cặp đội không khắc hệ, 8 trận mỗi cặp");
        Console.WriteLine("| Tướng (id) | Thắng | Số cặp |");
        Console.WriteLine("|---|---|---|");
        foreach (var h in hs.OrderByDescending(x => acc[x.id].w / Math.Max(1, acc[x.id].n)))
            Console.WriteLine($"| {h.name} ({h.id}) | {acc[h.id].w / Math.Max(1, acc[h.id].n):P0} | {acc[h.id].n} |");
        return 0;
    }

    static double Win(GameData d, SaveData s, StageDef st, int n)
    {
        int w = 0;
        for (int k = 0; k < n; k++)
        {
            var b = Battle.Create(d, Team(d, s), Teams.Enemy(st, d), (uint)(k * 7919 + 13), s.level, Math.Max(s.level, st.enemies[0].level));
            BattleSim.Run(b);
            if (b.winner == 0) w++;
        }
        return w / (double)n;
    }

    // A cố định cấp 100 sao 6 thẻ 3; B đổi cấp để lực chiến B / A chạy từ 0,6 tới 1,6. Ba cặp: cùng hệ trung tính, A bị khắc, A khắc
    static int Curve(GameData d, int n)
    {
        HeroDef Pick(Elem e) => Of(d, e).Where(h => h.rarity == Rarity.Epic).OrderBy(h => h.id).First();
        var pairs = new (string name, HeroDef a, HeroDef b)[]
        {
            ("Kim đấu Thổ (trung tính)", Pick(Elem.Kim), Pick(Elem.Tho)),
            ("Kim đấu Hỏa (Kim bị khắc)", Pick(Elem.Kim), Pick(Elem.Hoa)),
            ("Kim đấu Mộc (Kim khắc)", Pick(Elem.Kim), Pick(Elem.Moc)),
        };
        double[] ratios = { 0.6, 0.7, 0.8, 0.9, 1.0, 1.1, 1.25, 1.4, 1.6 };
        Console.WriteLine($"Tỉ lệ thắng của A theo lực chiến A ÷ B (cùng sao 6, thẻ 3; {n} trận mỗi lượt đi trước):");
        Console.WriteLine("| Cặp | " + string.Join(" | ", ratios.Select(r => "A÷B " + r.ToString("0.00"))) + " |");
        foreach (var (name, ha, hb) in pairs)
        {
            var A = Make(d, 100, (ha.id, 6, 3));
            var B = Make(d, 100, (hb.id, 6, 3));
            double pa = Power(d, A), pb = Power(d, B);
            var cells = new List<string>();
            foreach (double r in ratios) cells.Add($"{DuelScaled(d, A, 1, B, pa / (r * pb), n):P0}"); // B ×f để lực chiến B = A ÷ r
            Console.WriteLine($"| {name}: {ha.name} / {hb.name} | " + string.Join(" | ", cells) + " |");
        }
        return 0;
    }

    // cân bằng theo lực chiến: mỗi tướng chỉnh cấp cho lực chiến ≈ target (cùng sao, thẻ), đánh vòng tròn 1 đấu 1
    static int Matrix(GameData d, int target, int n, int star, int card, int lvl)
    {
        var hs = d.Heroes.Where(h => !h.minion).ToList();
        // cùng cấp, sao, thẻ; nhân đều máu và công cho lực chiến = target (tách hẳn phần bộ kỹ năng, tốc độ, phân bổ chỉ số)
        var sv = hs.ToDictionary(h => h.id, h => Make(d, lvl, (h.id, star, card)));
        var fs = hs.ToDictionary(h => h.id, h => target / (double)Power(d, sv[h.id]));
        var all = hs.ToDictionary(h => h.id, h => (w: 0.0, k: 0));
        var neu = hs.ToDictionary(h => h.id, h => (w: 0.0, k: 0));
        var sw = System.Diagnostics.Stopwatch.StartNew();
        for (int i = 0; i < hs.Count; i++)
        for (int j = i + 1; j < hs.Count; j++)
        {
            var a = hs[i];
            var b = hs[j];
            double w = DuelScaled(d, sv[a.id], fs[a.id], sv[b.id], fs[b.id], n, i * 97 + j);
            all[a.id] = (all[a.id].w + w, all[a.id].k + 1);
            all[b.id] = (all[b.id].w + 1 - w, all[b.id].k + 1);
            if (Elements.Mult(a.elem, b.elem) == 1 && Elements.Mult(b.elem, a.elem) == 1)
            {
                neu[a.id] = (neu[a.id].w + w, neu[a.id].k + 1);
                neu[b.id] = (neu[b.id].w + 1 - w, neu[b.id].k + 1);
            }
        }
        Console.WriteLine($"Vòng tròn 1 đấu 1: {hs.Count} tướng, lực chiến ≈ {target} (sao {star}, thẻ {card}), {n} trận mỗi lượt đi trước, {sw.Elapsed.TotalSeconds:F0} giây");
        Console.WriteLine("| Tướng | Hệ | Độ hiếm | Lực chiến gốc (cấp 100) | Hệ số nhân | Tốc | Thắng (mọi đối thủ) | Thắng (đối thủ không khắc hệ) |");
        Console.WriteLine("|---|---|---|---|---|---|---|---|");
        foreach (var h in hs.OrderByDescending(x => neu[x.id].w / Math.Max(1, neu[x.id].k)))
        {
            var s = sv[h.id];
            var st = HeroStats.Compute(d.Cfg, h, lvl, star);
            Console.WriteLine($"| {h.name} ({h.id}) | {h.elem} | {h.rarity} | {Power(d, s)} | ×{fs[h.id]:0.00} | {st.spd} | {all[h.id].w / all[h.id].k:P0} | {neu[h.id].w / Math.Max(1, neu[h.id].k):P0} |");
        }
        return 0;
    }
}

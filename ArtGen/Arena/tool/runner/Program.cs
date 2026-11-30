// Runner Đảo Đấu Trường (GD_Claude/40): xếp hạng theo cúp. Đo bằng máy tự đánh (hai bên đều máy) + mức "người giỏi hơn máy".
// py -3 -I build.py run [board] [cal [n]] [week [tuần]]
// - board: bảng bot quanh một mức cúp, đối thủ ghép được.
// - cal: người chơi bình thường từng cấp đánh đối thủ cấp lệch bao nhiêu thì thắng bao nhiêu, mức cúp đứng (thắng ×winCups = thua ×loseCups).
// - week: người chơi từng cấp vào đảo từ 0 cúp, đánh hết vé mỗi ngày (thắng / thua bằng trận máy thật), cúp / bậc / hạng / xu từng tuần.
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using PokiClash.Core;

static class Program
{
    static GameData D;
    const double Skill = 0.10; // người thật đánh khá hơn máy (cộng vào tỉ lệ thắng)

    static string R(string f) => File.ReadAllText(Path.Combine("data", f));

    // 10 giờ sáng thứ Tư 2/12/2026 (giờ máy)
    static readonly double Now = new DateTimeOffset(2026, 12, 2, 10, 0, 0, TimeZoneInfo.Local.GetUtcOffset(new DateTime(2026, 12, 2))).ToUnixTimeMilliseconds();

    static int Main(string[] args)
    {
        Console.OutputEncoding = System.Text.Encoding.UTF8;
        D = GameData.FromJson(R("heroes.json"), R("cards.json"), R("zones.json"), R("stages.json"), R("balance.json"));
        GameData.Current = D;
        var err = D.Validate();
        err.AddRange(D.Cfg.arena.Validate(D));
        foreach (var e in err) Console.WriteLine("LOI: " + e);
        string what = args.Length > 0 ? args[0] : "all";
        if (what == "all" || what == "board") Board();
        if (what == "first")
            foreach (int op in args.Length > 2 ? args.Skip(2).Select(int.Parse) : new[] { 0 })
            {
                OpenPicks = op;
                Console.WriteLine($"-- lượt đầu bên đi trước: {(op == 0 ? "như thường" : op + " lần chọn")}");
                First(args.Length > 1 ? int.Parse(args[1]) : 40);
            }
        if (what == "all" || what == "cal") Cal(args.Length > 1 && what == "cal" ? int.Parse(args[1]) : 24);
        if (what == "all" || what == "cal" || what == "top") Top(args.Length > 1 && what != "all" ? int.Parse(args[1]) : 24);
        if (what == "all" || what == "week") Week(args.Length > 1 && what == "week" ? int.Parse(args[1]) : 3);
        return err.Count > 0 ? 1 : 0;
    }

    static SaveData Player(int level, uint seed)
    {
        int size = Math.Max(1, Progress.SlotsAt(level));
        var pool = ArenaBots.Pool(D);
        var rng = new Rng(seed);
        var team = new List<string>();
        while (team.Count < size)
        {
            var h = rng.Pick(pool).id;
            if (!team.Contains(h)) team.Add(h);
        }
        var s = Sim.Setup(D, team, level, Math.Min(StarTier.MaxStar, Teams.EnemyStar(level)), Teams.EnemyCard(level));
        s.starter = team[0];
        return s;
    }

    // cúp thấp nhất cho đối thủ cấp lv
    static int CupsFor(int lv)
    {
        for (int c = 0; c < 6000; c += 5)
            if (D.Cfg.arena.LevelAt(c) >= lv) return c;
        return 6000;
    }

    // first: bên đi trước (-1: tung đồng xu theo hạt giống, như trận xếp hạng)
    static int OpenPicks = -1; // -1: theo cấu hình đấu trường

    static bool Fight(SaveData s, ArenaFoe f, uint seed, int first = -1)
    {
        var me = Teams.Player(s, Arena.Team(s), D);
        me.ai = true;
        var b = Battle.Create(D, me, Arena.Enemy(D, f), seed, s.level, Math.Max(s.level, f.level));
        b.first = first >= 0 ? first : (int)((seed * 2654435761u) >> 31);
        b.openPicks = OpenPicks >= 0 ? OpenPicks : D.Cfg.arena.openPicks;
        BattleSim.Run(b);
        return b.winner == 0;
    }

    static void Board()
    {
        var c = D.Cfg.arena;
        Console.WriteLine("Cấp đối thủ theo cúp: " + string.Join(", ", new[] { 0, 200, 500, 900, 1400, 2000, 2700, 3000 }.Select(x => $"{x}→{c.LevelAt(x)}")));
        var s = Player(80, 5);
        var st = Arena.Roll(s, D, Now);
        st.pts = st.start = 1000;
        var rows = Arena.Board(s, D, Now, "Bạn");
        Console.WriteLine($"Bảng mùa quanh 1000 cúp (thứ Tư 10 giờ): hạng 1 {rows[0].pts}, hạng 10 {rows[9].pts}, hạng 25 {rows[24].pts}, hạng 49 {rows[48].pts}; bạn hạng {rows.FindIndex(r => r.me) + 1}");
        double end = Now + (7 - Arena.Days(Now) - 0.05) * 86400000.0;
        var endRows = Arena.Board(s, D, end, "Bạn");
        Console.WriteLine($"Cuối mùa: hạng 1 {endRows[0].pts}, hạng 3 {endRows[2].pts}, hạng 10 {endRows[9].pts}, hạng 25 {endRows[24].pts}, hạng 49 {endRows[48].pts}");
        for (int i = 0; i < 3; i++)
        {
            var f = Arena.Match(s, D, Now);
            Console.WriteLine($"  Ghép: {f.name} {f.pts} cúp, cấp {f.level}, đội {string.Join(", ", f.team.Select(m => $"{D.Hero(m.hero).name} sao {m.star} thẻ {m.card}"))}, lực chiến {f.power} / đội mình {Arena.MyPower(s, D)} (thắng +{Arena.WinCups(D, st.pts, f.pts)}, thua −{Arena.LoseCups(D, st.pts, f.pts)})");
            st.fights++;
        }
    }

    // tỉ lệ thắng của người chơi bình thường cấp lv trước đối thủ cấp lv + k (đội bot thật), mức cúp đứng
    static void Cal(int n)
    {
        var c = D.Cfg.arena;
        double target = c.loseCups / (double)(c.winCups + c.loseCups); // tỉ lệ thắng thật ở điểm đứng
        Console.WriteLine($"Tỉ lệ thắng (máy đánh, {n} trận mỗi ô, 4 đội mỗi mức) và mức đứng (thắng thật {target:P0} = máy {target - Skill:P0} + {Skill:P0} người giỏi hơn máy):");
        var bots = ArenaBots.Of(D, Arena.SeasonNow(Now), 3);
        foreach (int lv in new[] { 15, 30, 45, 60, 80, 100, 130, 160, 185 })
        {
            var ks = new[] { -24, -16, -8, 0, 8, 16, 24, 32 };
            var rate = new double[ks.Length];
            for (int j = 0; j < ks.Length; j++)
            {
                int flv = Math.Max(1, lv + ks[j]);
                int win = 0, tot = 0;
                for (int t = 0; t < 4; t++)
                {
                    var s = Player(lv, (uint)(100 + t * 31 + lv));
                    for (int i = 0; i < n; i++)
                    {
                        var b = bots[(i * 7 + t * 3 + j) % bots.Count];
                        var f = Arena.FoeAt(D, b, CupsFor(flv));
                        if (Fight(s, f, (uint)(7000 + i * 7919 + t * 13 + j))) win++;
                        tot++;
                    }
                }
                rate[j] = win / (double)tot;
            }
            // mức đứng: nội suy chỗ tỉ lệ máy cắt target - Skill
            double want = target - Skill, eq = double.NaN;
            for (int j = 1; j < ks.Length; j++)
                if (rate[j - 1] >= want && rate[j] < want)
                {
                    double a = (rate[j - 1] - want) / Math.Max(1e-6, rate[j - 1] - rate[j]);
                    eq = ks[j - 1] + (ks[j] - ks[j - 1]) * a;
                    break;
                }
            if (double.IsNaN(eq)) eq = rate[ks.Length - 1] >= want ? ks[ks.Length - 1] : ks[0];
            int eqLv = (int)Math.Round(lv + eq), cups = CupsFor(eqLv);
            Console.WriteLine($"  cấp {lv,3} ({Progress.SlotsAt(lv)} tướng): " + string.Join(" ", ks.Select((k, j) => $"{k:+0;-0;0}:{rate[j] * 100,3:0}%")) +
                              $" → đứng ở địch cấp {eqLv} ≈ {cups} cúp ({Arena.Tier(D, cups).Name})");
        }
    }

    // lợi thế đi trước: người chơi thường cấp lv gặp đối thủ cùng cấp, đi trước / đi sau
    static void First(int n)
    {
        var bots = ArenaBots.Of(D, Arena.SeasonNow(Now), 3);
        Console.WriteLine($"Đi trước / đi sau (máy đánh, đối thủ cùng cấp, {n} trận × 4 đội mỗi ô):");
        foreach (int lv in new[] { 20, 45, 70, 100, 140, 180 })
        {
            var w = new int[2];
            int tot = 0;
            for (int t = 0; t < 4; t++)
            {
                var s = Player(lv, (uint)(300 + t * 31 + lv));
                for (int i = 0; i < n; i++)
                {
                    var f = Arena.FoeAt(D, bots[(i * 7 + t * 3) % bots.Count], CupsFor(lv));
                    uint seed = (uint)(5000 + i * 7919 + t * 13);
                    if (Fight(s, f, seed, 0)) w[0]++;
                    if (Fight(s, f, seed, 1)) w[1]++;
                    tot++;
                }
            }
            Console.WriteLine($"  cấp {lv,3} ({Progress.SlotsAt(lv)} tướng): đi trước thắng {w[0] * 100 / tot}%, đi sau {w[1] * 100 / tot}%");
        }
    }

    // cấp tối đa (3 tướng): đối thủ cấp 200, thêm sao theo cúp
    static void Top(int n)
    {
        var bots = ArenaBots.Of(D, Arena.SeasonNow(Now), 3);
        var parts = new List<string>();
        foreach (int cups in new[] { 2700, 2900, 3050, 3200, 3350, 3500, 3800 })
        {
            int win = 0, tot = 0;
            for (int t = 0; t < 4; t++)
            {
                var s = Player(200, (uint)(500 + t * 31));
                for (int i = 0; i < n; i++)
                {
                    var f = Arena.FoeAt(D, bots[(i * 7 + t * 3) % bots.Count], cups);
                    if (Fight(s, f, (uint)(9000 + i * 7919 + t * 13))) win++;
                    tot++;
                }
            }
            parts.Add($"{cups}: {win * 100 / tot}%");
        }
        Console.WriteLine("  cấp 200 (3 tướng, sao 15) trước đối thủ theo cúp: " + string.Join("  ", parts));
    }

    // người chơi cấp lv vào đảo từ 0 cúp, đánh hết vé (có / không quảng cáo) weeks tuần
    static void Week(int weeks)
    {
        Console.WriteLine($"Từ 0 cúp, đánh hết vé mỗi ngày, thắng / thua bằng trận máy thật + {Skill:P0}:");
        foreach (var (lv, ads) in new[] { (15, false), (30, false), (60, false), (60, true), (100, true), (150, true), (200, true) })
        {
            var s = Player(lv, (uint)(9 + lv));
            var rng = new Rng((uint)(77 + lv));
            double t0 = Now - Arena.Days(Now) * 86400000.0 + 3600000.0; // 1 giờ sáng thứ Hai
            var st = Arena.Roll(s, D, t0);
            st.pts = st.start = 0;
            var line = new List<string>();
            int fights = 0, won = 0;
            for (int w = 0; w < weeks; w++)
            {
                int c0 = st.coins, f0 = fights, w0 = won;
                for (int day = 0; day < 7; day++)
                {
                    double now = t0 + (w * 7 + day) * 86400000.0 + 12 * 3600000.0;
                    if (ads)
                        while (Arena.AddAdTicket(s, D, now)) { }
                    while (Arena.Tickets(s, D, now) > 0)
                    {
                        var f = Arena.Match(s, D, now);
                        if (!Arena.Start(s, D, now, out _)) break;
                        bool win = Fight(s, f, (uint)rng.Int(0, int.MaxValue - 1)) || rng.Chance(Skill / 0.6);
                        Arena.Finish(s, D, Arena.Ref(s, D, f, now), win, now, rng);
                        fights++;
                        if (win) won++;
                    }
                }
                double end = t0 + (w * 7 + 6) * 86400000.0 + 22 * 3600000.0;
                int place = Arena.Place(s, D, end);
                var items = Arena.SeasonItems(D, Arena.TierOf(D, st.pts), place);
                int seasonCoins = items.Where(x => x.k == ArenaConfig.Coin).Sum(x => x.n);
                line.Add($"T{w + 1}: {st.pts} cúp ({Arena.Tier(D, st.pts).Name}), hạng {place}, thắng {(won - w0) * 100 / Math.Max(1, fights - f0)}%, xu {st.coins - c0}+{seasonCoins}");
            }
            Console.WriteLine($"  cấp {lv,3}{(ads ? " +QC" : "")}: " + string.Join(" | ", line));
        }
    }
}

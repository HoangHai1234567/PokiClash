// Dò hàng cộng thêm "3 ô" (IslandGen.Plan.extra[2]) cho từng đảo khi ô đội 3 mở ở cấp X.
// mono tune.exe <thư mục json> <X> <số trận> [đảo]
// Đội dò: 3 tướng Khá (uncommon) của hệ khắc đảo; đội gốc: 2 tướng đầu trong số đó (như lúc dò hàng 2 ô).
// Cấp người chơi = cấp địch cao nhất của ải, sao và thẻ theo cấp (như địch). Chỉ các ải cấp ≥ X.
// W2 = tỉ lệ thắng của đội 2 tướng khi ải mang hàng 2 ô; W3(v) = đội 3 tướng khi nhóm đó mang hàng 2 ô + v.
// Dò v sao cho W3(v) ≈ W2 (giữ độ khó như lúc chỉ có 2 ô). Phần bù đang có trong stages.json tính theo Progress.SlotLevels của Core
// (IslandGen.Extra), nên dữ liệu đã bù hay chưa bù đều dò đúng; cột "đội 3 hiện tại" là ải đúng như stages.json.
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using PokiClash.Core;
using PokiClash.EditorTools;

static class Tune
{
    static GameData d;
    static int N;

    static int Group(StageDef st)
    {
        if (st.kind == StageKind.Boss) return IslandGen.XBoss;
        if (st.kind == StageKind.Mini) return IslandGen.XMini;
        if (st.tag == StageTag.Hero) return IslandGen.XIntro;
        return Math.Min(IslandGen.XThree, st.enemies.Count);
    }

    static int Lv(StageDef st) => st.enemies.Max(e => e.level);

    // target: phần bù của nhóm g mà ải mang khi đánh (null: giữ như stages.json)
    static double Win(IslandGen.Plan p, int g, IList<StageDef> sts, IList<string> team, double? target)
    {
        double sum = 0;
        foreach (var st in sts)
        {
            var orig = st.enemies.Select(e => e.buff).ToArray();
            double shift = target is double v ? v - IslandGen.Extra(p, Lv(st), g) : 0;
            for (int i = 0; i < st.enemies.Count; i++) st.enemies[i].buff = Math.Round(orig[i] + shift, 2);
            int lv = Lv(st);
            var s = Sim.Setup(d, team, lv, Sim.StarAt(d.Cfg, lv), Teams.EnemyCard(lv));
            sum += Sim.Stage(d, s, st, N, 1000, team).WinRate;
            for (int i = 0; i < st.enemies.Count; i++) st.enemies[i].buff = orig[i];
        }
        return sum / Math.Max(1, sts.Count);
    }

    static int Main(string[] a)
    {
        Console.OutputEncoding = System.Text.Encoding.UTF8;
        string dir = a[0];
        string R(string f) => File.ReadAllText(Path.Combine(dir, f));
        d = GameData.FromJson(R("heroes.json"), R("cards.json"), R("zones.json"), R("stages.json"), R("balance.json"));
        int X = int.Parse(a[1]);
        N = int.Parse(a[2]);
        string only = a.Length > 3 ? a[3] : null;
        string[] gname = { "tướng thường", "1 địch", "2 địch", "3 địch", "mini boss", "boss" };
        foreach (var p in IslandGen.All)
        {
            if (only != null && Keys.Of(p.zone) != only) continue;
            var foe = Elements.All.First(e => Elements.Beats(e) == p.zone);
            var team3 = d.Heroes.Where(h => h.elem == foe && h.rarity == Rarity.Uncommon).Select(h => h.id).Take(3).ToList();
            var team2 = team3.Take(2).ToList();
            var row2 = p.extra[1];
            var outRow = (double[])row2.Clone();
            Console.WriteLine($"== Đảo {Keys.Of(p.zone)} (đội {string.Join(", ", team3.Select(h => d.Hero(h).name))}), ô 3 ở cấp {X}");
            var all = d.ZoneStages(p.zone).Where(st => Lv(st) >= X).ToList();
            for (int g = 0; g < 6; g++)
            {
                var sts = all.Where(st => Group(st) == g).ToList();
                if (sts.Count == 0) continue;
                double w2 = Win(p, g, sts, team2, row2[g]), w30 = Win(p, g, sts, team3, row2[g]), wNow = Win(p, g, sts, team3, null);
                // W3(v) giảm theo v; dò nhị phân độ cộng thêm so với hàng 2 ô
                double lo = 0, hi = 4;
                for (int it = 0; it < 9; it++)
                {
                    double mid = (lo + hi) / 2;
                    if (Win(p, g, sts, team3, row2[g] + mid) > w2) lo = mid; else hi = mid;
                }
                double add = Math.Round((lo + hi) / 2, 2);
                outRow[g] = Math.Round(row2[g] + add, 2);
                double w3 = Win(p, g, sts, team3, outRow[g]);
                Console.WriteLine($"   {gname[g],-13} {sts.Count,2} ải | đội 2: {w2:P0} | đội 3 chưa bù: {w30:P0} | đội 3 hiện tại: {wNow:P0} | bù +{add:F2} (hàng 3 ô {outRow[g]:F2}) → {w3:P0}");
            }
            Console.WriteLine($"   hàng 3 ô: {{ {string.Join(", ", outRow.Select(v => v.ToString("0.##", System.Globalization.CultureInfo.InvariantCulture)))} }}");
        }
        return 0;
    }
}

// Công cụ soát cân bằng sức mạnh (nháp 2026-12-02): đọc bản sao bản lưu (giải mã bằng SaveCrypt của lõi), dựng lại trận Đền / Hang,
// đánh thử nhiều lần bằng máy tự đánh (BattleSim), tách phần khắc hệ, cấp thẻ, buff địch.
//   can_bang.exe <thư mục Json> <bản lưu> info
//   can_bang.exe <thư mục Json> <bản lưu> fight <badge|cave> <hệ địch> <bậc|tầng> [trận] [số lần]
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;
using PokiClash.Core;

static class CanBang
{
    static string R(string dir, string f) => File.ReadAllText(Path.Combine(dir, f));

    static GameData Load(string dir) =>
        GameData.FromJson(R(dir, "heroes.json"), R(dir, "cards.json"), R(dir, "zones.json"), R(dir, "stages.json"), R(dir, "balance.json"));

    static Elem ElemOf(string k) => Elements.All.First(e => Keys.Of(e) == k || e.ToString().Equals(k, StringComparison.OrdinalIgnoreCase));

    static string HeroLine(GameData d, SaveData s, string id)
    {
        var h = d.Hero(id);
        var p = s.Hero(id);
        var m = Teams.MemberOf(s, id, d);
        int pw = HeroStats.Power(d.Cfg, h, m);
        var st = HeroStats.Compute(d.Cfg, h, m.level, m.star, false, m.mods);
        return $"{id} ({h.name}, {h.elem}, {h.rarity}) sao {p.star} thẻ {p.skill.lv}/{p.ult.lv}/{p.passive.lv} cấp {m.level} | máu {st.hp} công {st.atk} thủ {st.def} tốc {st.spd} | lực chiến {pw}" +
               (m.mods != null && !m.mods.IsEmpty ? $" | cộng máu {m.mods.hpPct:P0} công {m.mods.atkPct:P0} thủ {m.mods.defPct:P0}" : "") + (id == s.starter ? " | đồng hành" : "");
    }

    static string FoeLine(GameData d, Member m)
    {
        var h = d.Hero(m.heroId);
        var st = HeroStats.InBattle(d.Cfg, h, m);
        return $"{m.heroId} ({h.name}, {h.elem}, {h.rarity}) cấp {m.level} sao {m.star} thẻ {m.cardSkill}{(m.boss ? " boss" : "")} | máu {st.hp} công {st.atk} thủ {st.def} | lực chiến {HeroStats.Power(d.Cfg, h, m)}";
    }

    static int Main(string[] a)
    {
        Console.OutputEncoding = Encoding.UTF8;
        var d = Load(a[0]);
        if (a[1] == "synth") return Synth.Run(d, a.Skip(2).ToArray());
        string plain = SaveCrypt.Unprotect(File.ReadAllText(a[1]));
        if (plain == null)
        {
            Console.WriteLine("không giải mã được bản lưu");
            return 1;
        }
        var stt = SaveCodec.Read(plain, d, out var s);
        Console.WriteLine($"bản lưu: {stt} | cấp {s.level} | đội [{string.Join(", ", s.team)}] | đảo {string.Join(",", s.zones)} | tầng hang đã qua {s.caveFloor}");
        string cmd = a.Length > 2 ? a[2] : "info";
        if (cmd == "info")
        {
            Console.WriteLine("Đội:");
            foreach (var id in s.team.Where(h => s.Hero(h)?.owned == true)) Console.WriteLine("  " + HeroLine(d, s, id));
            Console.WriteLine($"  lực chiến đội: {TeamPower.Of(d.Cfg, d, Teams.Player(s, s.team, d))}");
            Console.WriteLine("Tướng đã có (lực chiến cao nhất trước):");
            foreach (var h in d.Heroes.Where(x => s.Hero(x.id)?.owned == true).OrderByDescending(x => HeroStats.Power(d.Cfg, x, Teams.MemberOf(s, x.id, d))))
                Console.WriteLine("  " + HeroLine(d, s, h.id));
            Console.WriteLine("Đền Huy Hiệu (bậc, đã thắng, trận kế):");
            foreach (var z in Elements.All)
            {
                var bp = s.badges[(int)z];
                var cur = Badges.Current(s, d.Cfg, z);
                string next = "";
                if (cur is (int t, int i))
                {
                    var st = Badges.Stage(d, z, t, i, s);
                    var en = Teams.Enemy(st, d);
                    next = $" | trận kế bậc {t} trận {i}: {string.Join(" + ", en.members.Select(m => d.Hero(m.heroId).name + " c" + m.level))} lực chiến {TeamPower.Of(d.Cfg, d, en)}";
                }
                Console.WriteLine($"  {z}: mở {Badges.LineOpen(s, z)} bậc {bp.tier} thắng {bp.won}{next}");
            }
            Console.WriteLine("Hang Tiềm Năng (hệ Hỏa, các tầng đã mở):");
            for (int t = 0; t < d.Cfg.cave.tiers.Count && t <= s.caveFloor; t++)
            {
                var st = Potential.CaveStage(d, Elem.Hoa, t, s);
                var en = Teams.Enemy(st, d);
                Console.WriteLine($"  tầng {t} {d.Cfg.cave.tiers[t].name}: {string.Join(" + ", en.members.Select(m => d.Hero(m.heroId).name + " c" + m.level))} lực chiến {TeamPower.Of(d.Cfg, d, en)}");
            }
            return 0;
        }
        if (cmd == "fight")
        {
            string mode = a[3];
            var z = ElemOf(a[4]);
            int tier = int.Parse(a[5]);
            int fi = a.Length > 6 ? int.Parse(a[6]) : 1;
            int n = a.Length > 7 ? int.Parse(a[7]) : 300;
            var st = mode == "cave" ? Potential.CaveStage(d, z, tier, s) : Badges.Stage(d, z, tier, fi, s);
            var team = s.team.Where(h => s.Hero(h)?.owned == true).Take(Progress.TeamSlots(s)).ToList();
            Report(d, s, st, team, n, "đội đang dùng");
            return 0;
        }
        return 0;
    }

    // đánh n trận máy tự đánh hai bên; thêm các bản tách: tướng mình coi như hệ trung tính, địch không buff, thẻ mình bằng thẻ địch
    static void Report(GameData d, SaveData s, StageDef st, List<string> team, int n, string label)
    {
        var foe = Teams.Enemy(st, d);
        var mine = Teams.Player(s, team, d);
        Console.WriteLine($"Trận: {st.name} | địch:");
        foreach (var m in foe.members) Console.WriteLine("  " + FoeLine(d, m));
        Console.WriteLine($"  lực chiến địch {TeamPower.Of(d.Cfg, d, foe)} | {label}: {string.Join(", ", team)} lực chiến {TeamPower.Of(d.Cfg, d, mine)}");
        Console.WriteLine($"  thắng (máy tự đánh, {n} trận): {Win(d, s, st, team, n):P0}");
        // hệ trung tính: đổi tạm hệ tướng mình sang hệ không khắc / không bị khắc địch
        var foeElem = d.Hero(foe.members[0].heroId).elem;
        var neutral = Elements.All.First(e => Elements.Mult(e, foeElem) == 1 && Elements.Mult(foeElem, e) == 1 && e != foeElem);
        var keep = team.ToDictionary(h => h, h => d.Hero(h).elem);
        foreach (var h in team) d.Hero(h).elem = neutral;
        Console.WriteLine($"  nếu tướng mình là hệ {neutral} (không khắc hệ): {Win(d, s, st, team, n):P0}");
        foreach (var h in team) d.Hero(h).elem = keep[h];
        // địch không buff
        var bare = new StageDef { id = st.id, zone = st.zone, idx = st.idx, name = st.name, kind = st.kind, tag = st.tag };
        foreach (var e in st.enemies) bare.enemies.Add(new StageEnemy { hero = e.hero, level = e.level, boss = e.boss, buff = 0, evo = e.evo, trait = e.trait });
        var fb = Teams.Enemy(bare, d);
        Console.WriteLine($"  nếu địch không buff (lực chiến {TeamPower.Of(d.Cfg, d, fb)}): {Win(d, s, bare, team, n):P0}");
    }

    static double Win(GameData d, SaveData s, StageDef st, List<string> team, int n)
    {
        int w = 0;
        for (int k = 0; k < n; k++)
        {
            var mine = Teams.Player(s, team, d);
            mine.ai = true;
            var b = Battle.Create(d, mine, Teams.Enemy(st, d), (uint)(k * 7919 + 13), s.level, Math.Max(s.level, st.enemies[0].level));
            BattleSim.Run(b);
            if (b.winner == 0) w++;
        }
        return w / (double)n;
    }
}

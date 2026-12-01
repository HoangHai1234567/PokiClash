// Tính lại golden phụ thuộc dữ liệu ải ngoài Unity, đúng mã IslandGenMenu.Goldens và phần "sim" của GoldenRecalcMenu.
// mono gold.exe <thư mục "02 Data"> <thư mục ra>
// Ra: islands.json, roster.json, zones.json, cardtext.json (toàn file), sim_cells.json ({id: [[win, rounds] x5]}).
using System;
using System.Collections.Generic;
using System.IO;
using PokiClash.Core;
using PokiClash.EditorTools;

static class Gold
{
    static int Main(string[] a)
    {
        Console.OutputEncoding = System.Text.Encoding.UTF8;
        string dir = a[0], outDir = a[1];
        string R(string f) => File.ReadAllText(Path.Combine(dir, f));
        var d = GameData.FromJson(R("Json/heroes.json"), R("Json/cards.json"), R("Json/zones.json"), R("Json/stages.json"), R("Json/balance.json"));
        var enc = new System.Text.UTF8Encoding(false);
        File.WriteAllText(Path.Combine(outDir, "islands.json"), IslandGen.IslandsGolden(d), enc);
        File.WriteAllText(Path.Combine(outDir, "roster.json"), IslandGen.RosterGolden(d, R("Golden/roster.json")), enc);
        File.WriteAllText(Path.Combine(outDir, "cardtext.json"), IslandGen.CardTextGolden(d), enc);
        File.WriteAllText(Path.Combine(outDir, "zones.json"), IslandGen.ZonesGolden(d, R("Golden/zones.json")), enc);

        var g = J.Obj(MiniJson.Parse(R("Golden/sim.json")));
        int n = J.Int(g, "n");
        var cells = new Dictionary<string, object>();
        foreach (var zx in J.Arr(g, "zones"))
        {
            var zone = d.Zone(Keys.ToElem(J.Str(J.Obj(zx), "zone")));
            var levels = Sim.Levels(zone);
            var tm = d.Cfg.SimTeamOf(zone.id);
            foreach (var st in d.ZoneStages(zone.id))
            {
                var row = new List<object>();
                foreach (int lv in levels)
                {
                    var c = Sim.Stage(d, Sim.Setup(d, tm.team, lv, tm.star, tm.card), st, n);
                    row.Add(new List<object> { (double)c.win, c.rounds });
                }
                cells[st.id.ToString()] = row;
            }
        }
        File.WriteAllText(Path.Combine(outDir, "sim_cells.json"), MiniJson.Write(cells, false), enc);
        Console.WriteLine("xong: " + outDir);
        return 0;
    }
}

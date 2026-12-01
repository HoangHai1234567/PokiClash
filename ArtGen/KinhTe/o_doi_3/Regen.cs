// Sinh lại stages.json bằng IslandGen (bản Editor, C# thuần) ngoài Unity, với cấp mở ô đội 3 tuỳ chọn.
// mono regen.exe <thư mục json vào> <stages.json ra> <cấp ô 3>
using System;
using System.IO;
using PokiClash.Core;
using PokiClash.EditorTools;

static class P
{
    static int Main(string[] a)
    {
        Console.OutputEncoding = System.Text.Encoding.UTF8;
        string dir = a[0];
        string R(string f) => File.ReadAllText(Path.Combine(dir, f));
        Progress.SlotLevels[2] = int.Parse(a[2]);
        var d = GameData.FromJson(R("heroes.json"), R("cards.json"), R("zones.json"), R("stages.json"), R("balance.json"));
        string sj = R("stages.json");
        foreach (var p in IslandGen.All) sj = IslandGen.ApplyToStages(sj, p, d);
        File.WriteAllText(a[1], sj, new System.Text.UTF8Encoding(false));
        Console.WriteLine("đã ghi " + a[1]);
        return 0;
    }
}

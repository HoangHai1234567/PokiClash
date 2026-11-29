// Cheat của PokiClash trong tab Options của SRDebugger (chạm 3 lần góc trái dưới màn hình để mở bảng).
// Bật ở mọi bản build như ClashMaster (người dùng chốt 2026-11-05). Mở hết ải, mở hết tướng làm giống nút cùng tên trong Sổ tay dev
// (01 Script/App/Dev/NotebookDev.cs).
using System;
using System.ComponentModel;
using PokiClash;
using PokiClash.Core;
using PokiClash.Game;

public partial class SROptions
{
    const string PokiCategory = "PokiClash";

    // mọi ải của 5 đảo coi như đã qua (ải mở khi ải trước đã qua, Progress.StageOpen)
    [Category(PokiCategory), DisplayName("Mở hết ải"), Sort(0)]
    public void PokiUnlockAllStages() => PokiCheat("Mở hết ải", (s, d) =>
    {
        foreach (var e in Elements.All) s.zones[(int)e] = Islands.Size(e);
    });

    [Category(PokiCategory), DisplayName("Mở hết tướng"), Sort(1)]
    public void PokiUnlockAllHeroes() => PokiCheat("Mở hết tướng", (s, d) =>
    {
        foreach (var h in d.Heroes) s.Hero(h.id).owned = true;
    });

    [Category(PokiCategory), DisplayName("+100 bi"), Sort(2)]
    public void PokiAddBalls100() => PokiCheat("+100 bi", (s, d) => s.balls += 100);

    [Category(PokiCategory), DisplayName("+1000 bi"), Sort(3)]
    public void PokiAddBalls1000() => PokiCheat("+1000 bi", (s, d) => s.balls += 1000);

    // cấp người chơi (cũng là cấp tướng mình trong trận, mở ô đội, trang trại, cây bi, hang): đổi là lưu ngay, EXP về 0.
    // Hạ cấp không cần sửa đội: chỗ nào dùng đội cũng chỉ lấy đủ số ô đã mở (Progress.TeamSlots).
    // Khung ô số 1..200 theo maxLevel của balance.json; số thật vẫn kẹp theo App.Data.Cfg.maxLevel.
    [Category(PokiCategory), DisplayName("Cấp"), NumberRange(1, 200), Increment(1), Sort(4)]
    public int PokiLevel
    {
        get => App.Save?.Data?.level ?? 1;
        set => PokiSetLevel(value);
    }

    [Category(PokiCategory), DisplayName("Cấp tối đa"), Sort(5)]
    public void PokiMaxLevel() => PokiSetLevel(App.Data != null ? App.Data.Cfg.maxLevel : 200);

    // ---------- tài nguyên Nhà, đá (người dùng 2026-11-29) ----------
    // Gỗ, quặng cộng thẳng, được vượt sức chứa Kho (để thử nâng cấp cao). Bánh đặt đầy theo breadCap. Đá tiến hóa, đá tiềm năng nằm ở bản lưu
    // chung nên cộng được cả khi chưa mở Nhà. Hai nút thử nhanh: xong ngay mọi việc xây / nâng cấp; tua giờ của Nhà (sản xuất, nghỉ, việc).
    const string HomeCategory = "PokiClash: Nhà, đá";

    [Category(HomeCategory), DisplayName("+100 gỗ"), Sort(0)]
    public void PokiWood100() => PokiHomeCheat("+100 gỗ", (s, d, h) => h.wood += 100);

    [Category(HomeCategory), DisplayName("+1000 gỗ"), Sort(1)]
    public void PokiWood1000() => PokiHomeCheat("+1000 gỗ", (s, d, h) => h.wood += 1000);

    [Category(HomeCategory), DisplayName("+100 quặng"), Sort(2)]
    public void PokiOre100() => PokiHomeCheat("+100 quặng", (s, d, h) => h.ore += 100);

    [Category(HomeCategory), DisplayName("+1000 quặng"), Sort(3)]
    public void PokiOre1000() => PokiHomeCheat("+1000 quặng", (s, d, h) => h.ore += 1000);

    [Category(HomeCategory), DisplayName("Bánh đầy"), Sort(4)]
    public void PokiBreadFull() => PokiHomeCheat("Bánh đầy", (s, d, h) => h.bread = Math.Max(h.bread, d.Cfg.home.breadCap));

    [Category(HomeCategory), DisplayName("+10 đá tiến hóa"), Sort(5)]
    public void PokiEvo10() => PokiCheat("+10 đá tiến hóa", (s, d) => s.evoStones += 10);

    [Category(HomeCategory), DisplayName("+100 đá tiến hóa"), Sort(6)]
    public void PokiEvo100() => PokiCheat("+100 đá tiến hóa", (s, d) => s.evoStones += 100);

    [Category(HomeCategory), DisplayName("+10 đá tiềm năng"), Sort(7)]
    public void PokiStones10() => PokiCheat("+10 đá tiềm năng", (s, d) => s.potentialStones += 10);

    [Category(HomeCategory), DisplayName("+100 đá tiềm năng"), Sort(8)]
    public void PokiStones100() => PokiCheat("+100 đá tiềm năng", (s, d) => s.potentialStones += 100);

    // mọi công trình đang xây / nâng cấp xong ngay (như rút giờ quảng cáo tới 0)
    [Category(HomeCategory), DisplayName("Nhà: xây, lên cấp xong ngay"), Sort(9)]
    public void PokiHomeFinish() => PokiHomeCheat("Nhà: xây, lên cấp xong ngay", (s, d, h) =>
    {
        double now = SaveService.Now();
        foreach (var b in h.buildings)
            if (b.job != 0)
                b.until = Math.Min(b.until, now);
        Home.Tick(s, d, now);
    });

    // tua giờ của Nhà (Home.Travel): tướng làm ra đồ, hết ca, nghỉ xong, việc xây chạy như đã trôi qua chừng ấy
    [Category(HomeCategory), DisplayName("Nhà: tua 1 giờ"), Sort(10)]
    public void PokiHomeHour() => PokiHomeCheat("Nhà: tua 1 giờ", (s, d, h) => PokiHomeTravel(s, d, 1));

    [Category(HomeCategory), DisplayName("Nhà: tua 10 giờ (đầy kho công trình)"), Sort(11)]
    public void PokiHomeTen() => PokiHomeCheat("Nhà: tua 10 giờ", (s, d, h) => PokiHomeTravel(s, d, 10));

    static void PokiHomeTravel(SaveData s, GameData d, double hours)
    {
        double now = SaveService.Now();
        Home.Tick(s, d, now); // chốt phần đã chạy tới giờ, rồi mới lùi mốc
        Home.Travel(s, hours * 3600000);
        Home.Tick(s, d, now);
    }

    // như PokiCheat, cần bản lưu đã có Nhà (mở sau ải thứ 2)
    static void PokiHomeCheat(string name, Action<SaveData, GameData, HomeState> fn) => PokiCheat(name, (s, d) =>
    {
        if (s.home == null)
        {
            UnityEngine.Debug.LogWarning("[SRDebugger] " + name + ": chưa mở Nhà");
            return;
        }
        fn(s, d, s.home);
    });

    void PokiSetLevel(int lv)
    {
        if (App.Data != null) lv = Math.Min(lv, App.Data.Cfg.maxLevel);
        lv = Math.Max(1, lv);
        if (App.Save?.Data != null && App.Save.Data.level == lv) return;
        PokiCheat("Đặt cấp " + lv, (s, d) =>
        {
            s.level = lv;
            s.exp = 0;
        });
        OnPropertyChanged(nameof(PokiLevel));
    }

    // sửa bản lưu rồi lưu: SaveService.Changed làm mới thanh trên và scene đang mở (App.OnSaveChanged)
    static void PokiCheat(string name, Action<SaveData, GameData> fn)
    {
        if (App.Save == null || App.Save.Data == null)
        {
            UnityEngine.Debug.LogWarning("[SRDebugger] " + name + ": chưa nạp bản lưu");
            return;
        }
        fn(App.Save.Data, App.Data);
        App.Save.Save();
        if (App.Audio != null) App.Audio.Play("coin");
        UnityEngine.Debug.Log("[SRDebugger] " + name);
    }
}

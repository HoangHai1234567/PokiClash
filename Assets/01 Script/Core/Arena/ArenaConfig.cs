// Đảo Đấu Trường (GD_Claude/40_DaoDauTruong_PvP.md): số liệu, khối "arena" của balance.json. Thiếu khoá nào thì dùng số mặc định ở đây
// (bằng bảng trong GD_Claude/40), nên balance.json chỉ cần ghi phần muốn đổi.
// Xếp hạng theo CÚP (người dùng 2026-11-30: không chia dễ / khó, cúp càng cao thì đối thủ càng cao cấp, quái càng mạnh): đối thủ ghép
// quanh cúp mình, đội của nó là một người chơi bình thường ở cấp curveLv (nội suy theo cúp của đối thủ).
// Món thưởng dùng CasinoItem như đảo Casino: k = "coin" (Xu Đấu Trường, Arena tự cộng), "stones", "evo", "crystal", "shards" (h = "*arena"
// tướng nổi bật của tuần, "*arena:k" tướng nổi bật thứ k), các loại khác đi qua Casino.Grant / Shop.Grant.
using System;
using System.Collections.Generic;
using System.Linq;

namespace PokiClash.Core
{
    [Serializable]
    public sealed class ArenaTier
    {
        public string name;
        public int pts; // cúp tối thiểu của bậc
        public List<CasinoItem> season = new List<CasinoItem>(); // quà mùa khi cúp cuối mùa ở bậc này

        public string Name => Loc.T(name);
    }

    // mốc thắng trong ngày
    [Serializable]
    public sealed class ArenaGift
    {
        public int wins;
        public List<CasinoItem> items = new List<CasinoItem>();
    }

    // quà thêm theo hạng cuối mùa trên bảng (hạng ≤ upTo, lấy mốc nhỏ nhất khớp)
    [Serializable]
    public sealed class ArenaPlace
    {
        public int upTo;
        public List<CasinoItem> items = new List<CasinoItem>();
    }

    // một món ở Quầy đổi xu
    [Serializable]
    public sealed class ArenaWare
    {
        public string id;
        public int price;
        public int limit; // số lần mua mỗi tuần
        public List<CasinoItem> items = new List<CasinoItem>();
    }

    [Serializable]
    public sealed class ArenaConfig
    {
        public const string Coin = "coin";

        public int openLevel = 15;
        public int tickets = 5; // vé miễn phí mỗi ngày
        public int adTickets = 3; // vé thêm bằng quảng cáo mỗi ngày (AdGate "arena_ticket")
        public int board = 50; // số người trên bảng mùa (gồm người chơi)
        // cúp mỗi trận khi đối thủ bằng cúp mình; mỗi cupDiv cúp đối thủ hơn mình thì thắng +1, thua −1 (kém thì ngược lại)
        public int winCups = 30, loseCups = 25, cupDiv = 8;
        public int cupSpread = 80; // đối thủ ghép trong ±cupSpread cúp
        public int streakFrom = 3, streakPts = 3, streakMax = 9; // chuỗi thắng: từ trận thứ streakFrom, +streakPts cúp mỗi trận, tối đa streakMax
        public int winCoins = 10, tierCoins = 3, loseCoins = 3; // xu thắng = winCoins + tierCoins × bậc (Đồng 0)
        // thua không tụt dưới mốc bậc đang đứng. Tắt mặc định: đối thủ theo cúp nên người chơi kẹt ở mốc bậc toàn gặp đội quá sức
        // (giả lập 2026-11-30: thắng 20–33%); để cúp tự về đúng sức thì thắng quanh 45%
        public bool tierFloor = false;
        // sang mùa: phần cúp trên resetFrom chỉ giữ carry (dưới resetFrom giữ nguyên)
        public int resetFrom = 2000;
        public double carry = 0.5;
        // cấp người chơi của đối thủ theo cúp của nó (nội suy giữa các mốc); tướng cấp đó, sao / thẻ / số ô đội như người chơi thường cùng cấp
        public int[] curveCups = { 0, 200, 500, 900, 1400, 2000, 2700, 3000 };
        public int[] curveLv = { 12, 25, 45, 72, 105, 145, 192, 200 };
        public int maxLv = 200;
        // trên starFrom cúp đối thủ (đã cấp tối đa) thêm 1 sao mỗi starStep cúp: người nuôi kỹ (bậc sao Kim Cương), tối đa StarTier.MaxStar
        public int starFrom = 2900, starStep = 150;
        // tìm trận (giây, chỉ là màn chờ): searchMin..searchMax + searchTier × bậc
        public double searchMin = 2.5, searchMax = 5.5, searchTier = 0.6;
        public int featured = 3; // số tướng nổi bật mỗi tuần (mảnh ở quầy, quà mốc ngày)
        // bot: cúp đầu mùa = cúp đầu mùa người chơi ± (botSpread + botSpreadK × cúp); cúp mỗi ngày từ botRateMin tới botRateMax theo
        // tay nghề^botSkew (lệch về thấp: ít bot leo nhanh)
        public double botSpread = 150, botSpreadK = 0.15, botRateMin = -20, botRateMax = 70, botSkew = 1.8;
        // trận xếp hạng như PvP thật (người dùng 2026-11-30): mỗi lượt người chơi turnSeconds giây (còn warnSeconds thì đỏ + tích tắc;
        // hết giờ máy chọn nốt lượt đó), tung đồng xu chọn bên đi trước (randomFirst). Đi trước lợi ~35 điểm tỉ lệ thắng (máy đánh, cùng
        // cấp) nên lượt đầu của bên đi trước chỉ openPicks lần chọn (1: còn lợi ~6 điểm, như game thẻ bài thật).
        public int turnSeconds = 30, warnSeconds = 10;
        public bool randomFirst = true;
        public int openPicks = 1;
        // đối thủ "suy nghĩ" như người: đầu lượt thinkMin..thinkMax giây, mỗi lần chọn pickMin..pickMax giây; thỉnh thoảng (slowChance)
        // nghĩ lâu slowMin..slowMax giây
        public double thinkMin = 1.2, thinkMax = 3.2, pickMin = 0.5, pickMax = 1.6, slowChance = 0.12, slowMin = 5, slowMax = 11;
        // sân tập: lực chiến đội tập / đội mình (Yếu, Ngang, Mạnh)
        public double[] practice = { 0.85, 1.0, 1.15 };
        // sàn lực chiến (người dùng chọn 2026-12-01 sau giả lập 500 người: ghép chỉ theo cúp thì người mạnh mà ít đánh, cúp thấp, thắng
        // 85–95%): đội bot xếp hạng không yếu hơn powerFloor × lực chiến đội mình, thiếu thì bot lên cấp (người chơi bình thường ở cấp cao
        // hơn). Vẫn chọn đối thủ theo cúp. Thắng rất dốc theo lực chiến (bot 80–100% lực chiến mình: vẫn thắng 87–99%) nên 0,8 gần như
        // không tác dụng; 1,0: người chi nhiều còn thắng 67–78%, người không chi gần như không đổi (người dùng chốt 1,0). 0: tắt
        public double powerFloor = 1.0;
        public List<ArenaTier> tiers = new List<ArenaTier>();
        public List<ArenaGift> daily = new List<ArenaGift>();
        public List<ArenaPlace> places = new List<ArenaPlace>();
        public List<ArenaWare> shop = new List<ArenaWare>();

        static CasinoItem It(string k, int n, string h = null) => new CasinoItem { k = k, n = n, h = h };

        static List<CasinoItem> L(params CasinoItem[] a) => a.ToList();

        // bảng mặc định (GD_Claude/40 mục 3, 4)
        public static ArenaConfig Default()
        {
            var c = new ArenaConfig();
            c.FillDefaults();
            return c;
        }

        void FillDefaults()
        {
            if (tiers.Count == 0)
                tiers = new List<ArenaTier>
                {
                    new ArenaTier { name = "Đồng", pts = 0, season = L(It(Coin, 30)) },
                    new ArenaTier { name = "Bạc", pts = 200, season = L(It(Coin, 60), It("stones", 2)) },
                    new ArenaTier { name = "Vàng", pts = 500, season = L(It(Coin, 100), It("stones", 4)) },
                    new ArenaTier { name = "Bạch Kim", pts = 900, season = L(It(Coin, 150), It("stones", 6), It("evo", 1)) },
                    new ArenaTier { name = "Kim Cương", pts = 1400, season = L(It(Coin, 220), It("stones", 8), It("evo", 1), It("crystal", 1)) },
                    new ArenaTier { name = "Cao Thủ", pts = 2000, season = L(It(Coin, 300), It("stones", 10), It("evo", 2), It("crystal", 1)) },
                    new ArenaTier { name = "Huyền Thoại", pts = 2700, season = L(It(Coin, 400), It("stones", 12), It("evo", 3), It("crystal", 2)) },
                };
            if (daily.Count == 0)
                daily = new List<ArenaGift>
                {
                    new ArenaGift { wins = 1, items = L(It(Coin, 10)) },
                    new ArenaGift { wins = 3, items = L(It(Coin, 20), It("stones", 1)) },
                    new ArenaGift { wins = 5, items = L(It(Coin, 30), It("shards", 3, "*arena")) },
                };
            if (places.Count == 0)
                places = new List<ArenaPlace>
                {
                    new ArenaPlace { upTo = 1, items = L(It(Coin, 150)) },
                    new ArenaPlace { upTo = 3, items = L(It(Coin, 80)) },
                    new ArenaPlace { upTo = 10, items = L(It(Coin, 40)) },
                };
            if (shop.Count == 0)
                shop = new List<ArenaWare>
                {
                    new ArenaWare { id = "hero_0", price = 60, limit = 4, items = L(It("shards", 5, "*arena:0")) },
                    new ArenaWare { id = "hero_1", price = 60, limit = 4, items = L(It("shards", 5, "*arena:1")) },
                    new ArenaWare { id = "hero_2", price = 60, limit = 4, items = L(It("shards", 5, "*arena:2")) },
                    new ArenaWare { id = "evo", price = 150, limit = 2, items = L(It("evo", 1)) },
                    new ArenaWare { id = "stones", price = 40, limit = 5, items = L(It("stones", 3)) },
                    new ArenaWare { id = "crystal", price = 200, limit = 1, items = L(It("crystal", 1)) },
                };
        }

        // sao thêm của đối thủ có cups cúp (trên starFrom)
        public int StarBonus(int cups) => cups < starFrom ? 0 : (cups - starFrom) / starStep + 1;

        // cấp người chơi của đối thủ có cups cúp (1..maxLv)
        public int LevelAt(int cups)
        {
            int n = Math.Min(curveCups.Length, curveLv.Length);
            if (n == 0) return 1;
            double lv = curveLv[n - 1];
            if (cups <= curveCups[0]) lv = curveLv[0];
            else
                for (int i = 1; i < n; i++)
                {
                    if (cups > curveCups[i]) continue;
                    double a = (cups - curveCups[i - 1]) / (double)Math.Max(1, curveCups[i] - curveCups[i - 1]);
                    lv = curveLv[i - 1] + (curveLv[i] - curveLv[i - 1]) * a;
                    break;
                }
            return Math.Max(1, Math.Min(maxLv, (int)Math.Round(lv)));
        }

        // ---------- đọc balance.json ----------

        static List<CasinoItem> Items(object arr)
        {
            var list = new List<CasinoItem>();
            foreach (var x in J.Arr(arr))
            {
                var o = J.Obj(x);
                if (o == null) continue;
                list.Add(new CasinoItem { k = J.Str(o, "k"), n = J.Int(o, "n", 1), h = J.Str(o, "h"), r = J.Int(o, "r", -1), chance = J.Num(o, "chance", 1) });
            }
            return list;
        }

        static int[] Ints(Dictionary<string, object> o, string k, int[] def) =>
            o.ContainsKey(k) ? J.Arr(o, k).Select(x => x is double v ? (int)v : 0).ToArray() : def;

        static double[] Nums(Dictionary<string, object> o, string k, double[] def) =>
            o.ContainsKey(k) ? J.Arr(o, k).Select(x => x is double v ? v : 0).ToArray() : def;

        public static ArenaConfig Parse(Dictionary<string, object> o)
        {
            var c = new ArenaConfig();
            if (o != null)
            {
                c.openLevel = J.Int(o, "openLevel", c.openLevel);
                c.tickets = J.Int(o, "tickets", c.tickets);
                c.adTickets = J.Int(o, "adTickets", c.adTickets);
                c.board = Math.Max(4, J.Int(o, "board", c.board));
                c.winCups = J.Int(o, "winCups", c.winCups);
                c.loseCups = J.Int(o, "loseCups", c.loseCups);
                c.cupDiv = Math.Max(1, J.Int(o, "cupDiv", c.cupDiv));
                c.cupSpread = Math.Max(0, J.Int(o, "cupSpread", c.cupSpread));
                c.streakFrom = J.Int(o, "streakFrom", c.streakFrom);
                c.streakPts = J.Int(o, "streakPts", c.streakPts);
                c.streakMax = J.Int(o, "streakMax", c.streakMax);
                c.winCoins = J.Int(o, "winCoins", c.winCoins);
                c.tierCoins = J.Int(o, "tierCoins", c.tierCoins);
                c.loseCoins = J.Int(o, "loseCoins", c.loseCoins);
                c.tierFloor = J.Bool(o, "tierFloor", c.tierFloor);
                c.resetFrom = J.Int(o, "resetFrom", c.resetFrom);
                c.carry = J.Num(o, "carry", c.carry);
                c.curveCups = Ints(o, "curveCups", c.curveCups);
                c.curveLv = Ints(o, "curveLv", c.curveLv);
                c.maxLv = J.Int(o, "maxLv", c.maxLv);
                c.starFrom = J.Int(o, "starFrom", c.starFrom);
                c.starStep = Math.Max(1, J.Int(o, "starStep", c.starStep));
                c.searchMin = J.Num(o, "searchMin", c.searchMin);
                c.searchMax = J.Num(o, "searchMax", c.searchMax);
                c.searchTier = J.Num(o, "searchTier", c.searchTier);
                c.featured = Math.Max(1, J.Int(o, "featured", c.featured));
                c.botSpread = J.Num(o, "botSpread", c.botSpread);
                c.botSpreadK = J.Num(o, "botSpreadK", c.botSpreadK);
                c.botRateMin = J.Num(o, "botRateMin", c.botRateMin);
                c.botRateMax = J.Num(o, "botRateMax", c.botRateMax);
                c.botSkew = J.Num(o, "botSkew", c.botSkew);
                c.practice = Nums(o, "practice", c.practice);
                c.powerFloor = J.Num(o, "powerFloor", c.powerFloor);
                c.turnSeconds = Math.Max(5, J.Int(o, "turnSeconds", c.turnSeconds));
                c.warnSeconds = J.Int(o, "warnSeconds", c.warnSeconds);
                c.randomFirst = J.Bool(o, "randomFirst", c.randomFirst);
                c.openPicks = J.Int(o, "openPicks", c.openPicks);
                c.thinkMin = J.Num(o, "thinkMin", c.thinkMin);
                c.thinkMax = J.Num(o, "thinkMax", c.thinkMax);
                c.pickMin = J.Num(o, "pickMin", c.pickMin);
                c.pickMax = J.Num(o, "pickMax", c.pickMax);
                c.slowChance = J.Num(o, "slowChance", c.slowChance);
                c.slowMin = J.Num(o, "slowMin", c.slowMin);
                c.slowMax = J.Num(o, "slowMax", c.slowMax);
                foreach (var x in J.Arr(o, "tiers"))
                {
                    var t = J.Obj(x);
                    if (t != null) c.tiers.Add(new ArenaTier { name = J.Str(t, "name"), pts = J.Int(t, "pts"), season = Items(J.Get(t, "season")) });
                }
                foreach (var x in J.Arr(o, "daily"))
                {
                    var t = J.Obj(x);
                    if (t != null) c.daily.Add(new ArenaGift { wins = J.Int(t, "wins"), items = Items(J.Get(t, "items")) });
                }
                foreach (var x in J.Arr(o, "places"))
                {
                    var t = J.Obj(x);
                    if (t != null) c.places.Add(new ArenaPlace { upTo = J.Int(t, "upTo"), items = Items(J.Get(t, "items")) });
                }
                foreach (var x in J.Arr(o, "shop"))
                {
                    var t = J.Obj(x);
                    if (t != null)
                        c.shop.Add(new ArenaWare { id = J.Str(t, "id"), price = J.Int(t, "price"), limit = J.Int(t, "limit", 1), items = Items(J.Get(t, "items")) });
                }
            }
            c.FillDefaults();
            c.tiers.Sort((a, b) => a.pts.CompareTo(b.pts));
            c.daily.Sort((a, b) => a.wins.CompareTo(b.wins));
            c.places.Sort((a, b) => a.upTo.CompareTo(b.upTo));
            return c;
        }

        // ---------- kiểm (menu Nhập dữ liệu) ----------

        public List<string> Validate(GameData d)
        {
            var err = new List<string>();
            if (curveCups.Length < 2 || curveCups.Length != curveLv.Length) err.Add("arena: curveCups, curveLv phải cùng độ dài, ít nhất 2 mốc");
            for (int i = 1; i < curveCups.Length; i++)
                if (curveCups[i] <= curveCups[i - 1]) err.Add("arena.curveCups phải tăng dần");
            if (practice.Length != 3) err.Add("arena.practice phải đủ 3 số (Yếu, Ngang, Mạnh)");
            if (winCups <= 0 || loseCups < 0) err.Add("arena: winCups phải > 0, loseCups >= 0");
            if (searchMax < searchMin) err.Add("arena: searchMax phải >= searchMin");
            if (tiers.Count == 0 || tiers[0].pts != 0) err.Add("arena.tiers: bậc đầu phải từ 0 cúp");
            if (tickets <= 0) err.Add("arena.tickets phải > 0");
            if (carry < 0 || carry > 1) err.Add("arena.carry phải trong 0..1");
            var ids = new HashSet<string>();
            foreach (var w in shop)
            {
                if (string.IsNullOrEmpty(w.id) || !ids.Add(w.id)) err.Add($"arena.shop: mã trùng / trống \"{w.id}\"");
                if (w.price <= 0) err.Add($"arena.shop.{w.id}: giá phải > 0");
            }
            foreach (var it in tiers.SelectMany(t => t.season).Concat(daily.SelectMany(g => g.items)).Concat(places.SelectMany(p => p.items))
                         .Concat(shop.SelectMany(w => w.items)))
            {
                if (it.k == "shards" && it.h != null && !it.h.StartsWith("*") && d.Hero(it.h) == null) err.Add($"arena: tướng lạ \"{it.h}\"");
            }
            return err;
        }
    }
}

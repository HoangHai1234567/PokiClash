// Bot của Đảo Đấu Trường (GD_Claude/40 mục 2): không có máy chủ, mọi "người chơi" khác trên bảng mùa sinh trên máy, cố định theo (mùa,
// số thứ tự bot) nên mở lại game vẫn y nguyên.
// - Tên: bảng tên lẫn Việt / Anh kiểu tên game, xáo theo mùa (không trùng trong một bảng). Không ghi "online" hay "người thật" ở đâu.
// - Tướng đại diện + đội: chọn trong tướng không phải lính, cố định cả mùa (tướng đầu là đại diện).
// - Cúp: cúp đầu mùa = cúp đầu mùa của người chơi ± (botSpread + botSpreadK × cúp) + nhiễu, cộng cúp mỗi ngày theo tay nghề
//   (botRateMin..Max, có thể âm: bot đang tụt; lệch về thấp theo botSkew) × nhiễu ngày 0,7–1,3; trong ngày chỉ cộng dần giữa giờ dậy
//   (7–12) và giờ nghỉ (20–24) của bot. Đội đem ra đánh do Arena.FoeAt dựng theo cúp (bot chỉ giữ tên + thứ tự tướng).
using System;
using System.Collections.Generic;
using System.Linq;

namespace PokiClash.Core
{
    public sealed class ArenaBot
    {
        public int i;
        public string name;
        public List<string> team = new List<string>(); // tướng, đầu là đại diện
        public double skill; // 0..1
        public double rate; // điểm mỗi ngày (trung bình)
        public int baseOffset; // nhiễu cúp đầu mùa
        public double baseMult; // 0,5..1,5: vị trí trong dải cúp quanh người chơi (1 = bằng)
        public double spread, spreadK; // dải cúp đầu mùa (cấu hình lúc sinh)
        public double wake, sleep; // giờ trong ngày bắt đầu / thôi cộng điểm

        public string Lead => team.Count > 0 ? team[0] : null;
    }

    // một dòng bảng xếp hạng
    public sealed class ArenaRow
    {
        public int bot = -1; // -1 = người chơi
        public string name, hero;
        public int pts;
        public bool me;
    }

    public static class ArenaBots
    {
        // bảng tên (tên trong game, không phải người thật). Thêm thì thêm cuối, đừng xoá giữa (đổi tên bot của các mùa đã qua cũng không sao)
        public static readonly string[] Names =
        {
            "Bé Na 2k9", "TuanPro", "Rồng Lửa", "MeoMup", "HoangLong99", "Kiki", "Lan Anh", "Tí Nị", "Bảo Bảo", "xXSatThuXx",
            "PokiMaster", "Gấu Trúc", "Mèo Lười", "Sói Đơn Độc", "Vua Biển", "Minh Khôi", "Ngọc Hân", "ThanhTung", "Bin Bin", "Cún Con",
            "Thỏ Ngọc", "Đức Anh", "Hải Đăng", "SkyHunter", "DragonZ", "NightOwl", "LuckyStar", "Shadow", "Captain Bi", "Zuzu",
            "Nhím Xù", "Cá Mập", "Bánh Bao", "Kem Dâu", "Sấm Sét", "Gió Lốc", "Hổ Con", "Phượng Hoàng", "Lão Ngư", "Tiểu Long",
            "Mập Ú", "Bông", "Su Su", "Mít Ướt", "Quỷ Nhỏ", "Huy Hoàng", "Gia Bảo", "Khánh Linh", "Thảo Vy", "Quốc Bảo",
            "Ken", "Rio", "Momo", "Tom", "Leo", "Max", "Luna", "Nova", "Ace", "Rex",
            "VipPro123", "HeoCon", "ChimSe", "BiBo", "SieuNhan", "KhoaiTay", "BapRang", "TraSua", "KeoDeo", "TaoDo",
            "Thần Gió", "Kiếm Khách", "Hiệp Sĩ", "Pháp Sư", "Cung Thủ", "Thợ Săn", "Ninja Lá", "Samurai", "Đô Vật", "Võ Sĩ",
            "Ông Kẹ", "Bà Tám", "Chú Tễu", "Cô Ba", "Anh Hai", "Em Út", "Bé Bự", "Tí Hon", "Đen Thui", "Trắng Tinh",
            "Hoa Sen", "Lá Me", "Cỏ May", "Mây Trắng", "Trăng Rằm", "Sao Mai", "Bình Minh", "Hoàng Hôn", "Biển Xanh", "Núi Cao",
            "Poki Fan", "GoGoBi", "BiThan", "MayBiVip", "DaoChinh", "ThuyQuai", "HoaLong", "KimCuong", "MocTinh", "ThoDia",
            "Tèo", "Tũn", "Bống", "Cốm", "Sữa", "Bơ", "Mận", "Na", "Ổi", "Xoài",
        };

        static uint Hash(int a, int b, int c) => unchecked((uint)(a * 73856093) ^ (uint)(b * 19349663) ^ (uint)(c * 83492791) ^ 0x9E3779B9u);

        // tướng có thể làm đội bot (không lính), theo thứ tự cố định
        public static List<HeroDef> Pool(GameData d) =>
            d.Heroes.Where(h => !h.minion && h.forms != null).OrderBy(h => h.id, StringComparer.Ordinal).ToList();

        // thứ tự tên của mùa (xáo theo mùa): bot i dùng tên order[i]
        static int[] NameOrder(int season)
        {
            var idx = Enumerable.Range(0, Names.Length).ToArray();
            var rng = new Rng(Hash(season, 7, 1));
            for (int k = idx.Length - 1; k > 0; k--)
            {
                int j = rng.Int(0, k);
                (idx[k], idx[j]) = (idx[j], idx[k]);
            }
            return idx;
        }

        static readonly Dictionary<long, List<ArenaBot>> cache = new Dictionary<long, List<ArenaBot>>();

        // các bot của mùa (board - 1 con); size = số tướng mỗi đội (theo số ô đội người chơi)
        public static List<ArenaBot> Of(GameData d, int season, int size)
        {
            var c = d.Cfg.arena;
            long key = ((long)season << 8) ^ ((long)size << 2) ^ c.board;
            if (cache.TryGetValue(key, out var list) && list.Count == c.board - 1) return list;
            var pool = Pool(d);
            var order = NameOrder(season);
            list = new List<ArenaBot>();
            for (int i = 0; i < c.board - 1; i++)
            {
                var rng = new Rng(Hash(season, i, 3));
                var b = new ArenaBot
                {
                    i = i,
                    name = Names[order[i % order.Length]] + (i >= order.Length ? " " + (i / order.Length + 1) : ""),
                    skill = rng.Next(),
                    baseMult = rng.Range(0.5, 1.5),
                    baseOffset = rng.Int(-60, 60),
                    wake = rng.Range(7, 12),
                    sleep = rng.Range(20, 24),
                    spread = c.botSpread,
                    spreadK = c.botSpreadK,
                };
                b.rate = c.botRateMin + (c.botRateMax - c.botRateMin) * Math.Pow(b.skill, c.botSkew);
                // đội: bot tay nghề cao hay chọn tướng hiếm hơn
                for (int k = 0; k < Math.Max(1, size) && pool.Count > 0; k++)
                {
                    HeroDef h = null;
                    for (int t = 0; t < 12 && (h == null || b.team.Contains(h.id)); t++)
                    {
                        h = rng.Weighted(pool, x => 1 + (int)x.rarity * (0.4 + b.skill));
                    }
                    if (h != null && !b.team.Contains(h.id)) b.team.Add(h.id);
                }
                list.Add(b);
            }
            if (cache.Count > 16) cache.Clear();
            cache[key] = list;
            return list;
        }

        // cúp bot ở lúc "days" ngày tính từ 0 giờ thứ Hai đầu mùa (0..7), với điểm đầu mùa của người chơi start
        public static int Pts(int season, ArenaBot b, int start, double days)
        {
            double pts = Math.Max(0, start + (b.baseMult - 1) * 2 * (b.spread + b.spreadK * start) + b.baseOffset);
            days = Math.Max(0, Math.Min(7, days));
            int whole = (int)Math.Floor(days);
            for (int k = 0; k <= whole && k < 7; k++)
            {
                var rng = new Rng(Hash(season, b.i, 100 + k));
                double gain = b.rate * rng.Range(0.7, 1.3);
                double frac = k < whole ? 1 : DayFrac(b, (days - whole) * 24);
                pts += gain * frac;
            }
            return Math.Max(0, (int)Math.Round(pts));
        }

        // phần điểm trong ngày đã cộng tới giờ h (0..24)
        static double DayFrac(ArenaBot b, double h) => Math.Max(0, Math.Min(1, (h - b.wake) / Math.Max(1, b.sleep - b.wake)));

        // bảng xếp hạng (người chơi + bot), điểm giảm dần; cùng điểm thì người chơi đứng trên
        public static List<ArenaRow> Board(GameData d, int season, int size, int start, double days, int myPts, string myName, string myHero)
        {
            var rows = Of(d, season, size).Select(b => new ArenaRow { bot = b.i, name = b.name, hero = b.Lead, pts = Pts(season, b, start, days) }).ToList();
            rows.Add(new ArenaRow { bot = -1, name = myName, hero = myHero, pts = myPts, me = true });
            return rows.OrderByDescending(r => r.pts).ThenBy(r => r.me ? 0 : 1).ThenBy(r => r.bot).ToList();
        }
    }
}

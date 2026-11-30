// Bot của Đảo Đấu Trường (GD_Claude/40 mục 2): không có máy chủ, mọi "người chơi" khác trên bảng mùa sinh trên máy, cố định theo (mùa,
// số thứ tự bot) nên mở lại game vẫn y nguyên.
// - Tên: bảng tên nhiều nước, nhiều kiểu đặt (người dùng 2026-11-30: "đừng chỉ tiếng Việt, nhiều người chơi nhiều ngôn ngữ, nhiều cách
//   đặt tên"): tên thật, tên + số, biệt danh, tên viết thường kiểu tài khoản, thẻ hội [VN], tên trang trí, tên gõ bừa, tên mặc định chưa
//   đổi; chữ Nhật / Hàn / Trung / Kirin viết bằng chữ gốc. Việt chừng một phần năm. Xáo theo mùa (không trùng trong một bảng); tên có chữ
//   máy không vẽ được thì bỏ qua (Shows, App gắn phông dự phòng NameFonts). Không ghi "online" hay "người thật" ở đâu.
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
        // bảng tên (tên trong game, không phải người thật; không lấy tên người nổi tiếng, thương hiệu). Tối đa 14 ký tự cho vừa dòng bảng.
        // Thứ tự không quan trọng (xáo theo mùa); đổi bảng thì tên bot mùa đang chạy đổi theo, không sao.
        public static readonly string[] Names =
        {
            // Việt: có dấu, không dấu, teen, tên tài khoản, thẻ hội
            "Bé Na 2k9", "TuanPro", "HoangLong99", "Lan Anh", "Tí Nị", "xXSatThuXx", "Minh Khôi", "Ngọc Hân", "ThanhTung", "Đức Anh",
            "Gia Bảo", "Khánh Linh", "Thảo Vy", "Huy Hoàng", "VipPro123", "HeoCon", "TraSua", "Mèo Lười", "Sói Đơn Độc", "Rồng Lửa",
            "Bánh Bao", "Tèo", "Bống", "nguyenvana", "tran.minh.duc", "Phúc Lê", "Trùm Poki", "Ngân 2k7", "Ken Nguyễn", "Bin Bin",
            "Thỏ Ngọc", "Mít Ướt", "[VN] Hải Đăng", "Linh Chi ♡", "Út Mập", "Tũn", "Tiểu Long", "Anh Hai", "Long Nhật", "Vy Vy",
            "Đại Ca Lớp 7", "Nấm Lùn", "Phở Bò", "kiet_2010", "Hưng Đẹp Trai", "Bé Mỡ", "Khoa Pug", "MinhAnh.07", "Quân Sư", "duong_hn",
            "Gấu Trúc", "Cún Con", "Sữa Chua", "Lâm Tặc Nhí", "dat cute",
            // Anh, Mỹ, Úc
            "ShadowFang", "xX_Reaper_Xx", "NoobMaster", "jake.m", "Mr Potato", "lilsunny", "Kayla", "TheRealMike", "DragonSlayer07", "sleepyhead",
            "Ethan W", "Mia_xo", "chloe ♡", "Liam", "Noah2013", "TacoTuesday", "PixelPete", "zombie_kid", "Lucky Duck", "itsjustbob",
            "Grandpa Joe", "Tyler", "AceOfSpades", "frosty", "BlueberryPie", "SnackAttack", "NightOwl", "SkyHunter", "DadOf3", "mom_plays",
            "Ava B", "Oliver", "big_dave", "Jaxon", "Emily", "sk8erboi", "CoolKid2012", "Harper", "Mason_UK", "PotatoQueen",
            // biệt danh ngắn, trang trí, gõ bừa, tên mặc định chưa đổi
            "Luna", "Nova", "Rex", "Max", "Ace", "Zuzu", "Momo", "Kiki", "★Stella★", "x_Ghost_x",
            "Dr4g0n", "~Nana~", "asdfgh", "aaaaaa", "qwerty", "...", "lol", "Player48213", "Player90127", "Player30554",
            "Guest_7731", "PokiPro", "gg wp", "xXxXx", "NoName", "?????", "z",
            // Tây Ban Nha, Mỹ Latin
            "Sofía_22", "elpepe", "Mateo", "La Chuchi", "Valentina", "Santi 10", "Diego_MX", "Pablito", "Camila ♡", "xX_Matías_Xx",
            "Juanma", "Lupita", "elcrack777", "Joaquín", "Martina", "Nico_AR",
            // Bồ Đào Nha, Brazil
            "JoãoGamer", "Gabriel BR", "Lucas_BR", "Thiago", "Ana Júlia", "Pedro Henrique", "Vitória", "Bruninho", "Fernanda", "Zé Carlos",
            "Rafa_PT", "Luana",
            // Pháp
            "Théo", "Kévin_59", "Chloé", "Léa_mtl", "Mathis", "Enzo", "Inès", "Maxime", "Noé",
            // Đức, Hà Lan, Bắc Âu
            "Jürgen", "Lukas_HD", "Maximilian", "Lena", "Jonas", "Sören", "Fenna", "Björn", "Søren", "Freja",
            // Ý, Ba Lan, Séc
            "Giulia", "Lorenzo", "Matteo_IT", "Francesca", "Chiara", "Kuba", "Zosia", "Łukasz", "Ondřej", "Wojtek",
            // Thổ Nhĩ Kỳ
            "Emre", "Yiğit", "Ayşe", "Elif", "Mert_34", "Zeynep", "Kerem",
            // Nga, Ukraina
            "Дима", "Настя", "Саша_2010", "Артём", "Котик", "Kirill", "Masha", "Vanya", "Sonya",
            // Indonesia, Malaysia
            "Budi Santoso", "PutriCantik", "[ID] Rizky", "Dimas", "Ayu", "Agus", "Siti", "Fajar_07", "Bang Jago", "Wahyu",
            "Nurul", "Adit",
            // Philippines
            "Juan dela Cruz", "kuyaJM", "Ate Joy", "Paolo", "Jhun", "Princess", "Bea", "[PH] Migz",
            // Thái (biệt danh kiểu Thái)
            "Somchai", "Nong Ploy", "Bank", "Mild", "Beam", "Fern", "Toey", "Tonkla",
            // Nhật
            "さくら", "ゆうき", "ハルト", "けんた", "みゆ", "ねこ", "翔太", "ツYukiツ", "Kenta_JP", "Haruto",
            "Sora", "Ren", "Aoi",
            // Hàn
            "민준", "지우", "서연", "도윤", "하늘", "ㅋㅋㅋ", "별빛", "Minho", "Jiwoo", "[KR] Seojun",
            // Trung
            "小龙", "阿杰", "可乐", "猫猫", "小雨", "大白", "XiaoMing", "Wang Lei", "LiNa", "Chen_88",
            "Zhang Wei",
            // Ấn Độ
            "Aarav", "Rohit_007", "Priya", "Arjun", "Ishaan", "Ananya", "Vikram", "Sneha", "Kabir",
            // Ả Rập, Trung Đông
            "Omar.k", "Ahmed_10", "Yousef", "Layla", "Khalid", "Noor", "Hamza", "Mariam",
        };

        // tên có hiện được trên máy không (App đặt sau khi gắn phông dự phòng, NameFonts); null = mọi tên (test ngoài Unity)
        static Func<string, bool> shows;
        public static Func<string, bool> Shows
        {
            get => shows;
            set
            {
                shows = value;
                cache.Clear();
            }
        }

        static uint Hash(int a, int b, int c) => unchecked((uint)(a * 73856093) ^ (uint)(b * 19349663) ^ (uint)(c * 83492791) ^ 0x9E3779B9u);

        // tướng có thể làm đội bot (không lính), theo thứ tự cố định
        public static List<HeroDef> Pool(GameData d) =>
            d.Heroes.Where(h => !h.minion && h.forms != null).OrderBy(h => h.id, StringComparer.Ordinal).ToList();

        // tên của mùa (xáo theo mùa, bỏ tên máy không vẽ được): bot i dùng tên order[i]. Chỉ soát tới khi đủ need tên (soát chữ có thể
        // phải nạp chữ vào atlas phông)
        static List<string> NameOrder(int season, int need)
        {
            var idx = Enumerable.Range(0, Names.Length).ToArray();
            var rng = new Rng(Hash(season, 7, 1));
            for (int k = idx.Length - 1; k > 0; k--)
            {
                int j = rng.Int(0, k);
                (idx[k], idx[j]) = (idx[j], idx[k]);
            }
            var list = new List<string>();
            foreach (int k in idx)
            {
                if (list.Count >= need) break;
                if (shows == null || shows(Names[k])) list.Add(Names[k]);
            }
            if (list.Count == 0) list.Add(Names[0]);
            return list;
        }

        static readonly Dictionary<long, List<ArenaBot>> cache = new Dictionary<long, List<ArenaBot>>();

        // các bot của mùa (board - 1 con); size = số tướng mỗi đội (theo số ô đội người chơi)
        public static List<ArenaBot> Of(GameData d, int season, int size)
        {
            var c = d.Cfg.arena;
            long key = ((long)season << 8) ^ ((long)size << 2) ^ c.board;
            if (cache.TryGetValue(key, out var list) && list.Count == c.board - 1) return list;
            var pool = Pool(d);
            var order = NameOrder(season, c.board - 1);
            list = new List<ArenaBot>();
            for (int i = 0; i < c.board - 1; i++)
            {
                var rng = new Rng(Hash(season, i, 3));
                var b = new ArenaBot
                {
                    i = i,
                    name = order[i % order.Count] + (i >= order.Count ? " " + (i / order.Count + 1) : ""),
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

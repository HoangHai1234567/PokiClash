// Đảo Đấu Trường (GD_Claude/40_DaoDauTruong_PvP.md): đấu xếp hạng theo cúp với bot, mùa một tuần.
// - Mùa = tuần cửa hàng (Shop.Week, thứ Hai 0 giờ giờ máy). Sang mùa: chốt cúp + hạng mùa cũ (quà chờ nhận ở lần ghé đảo sau), phần cúp
//   trên resetFrom chỉ giữ carry, bảng bot sinh lại quanh cúp đầu mùa mới.
// - Vé: tickets miễn phí mỗi ngày + tối đa adTickets vé quảng cáo. Vé trừ lúc ghép được trận (Start); bỏ trận giữa chừng tính thua.
// - Tìm trận (người dùng 2026-11-30: như PvP thật, không chia dễ / khó): đối thủ là bot có cúp gần mình (trong ±cupSpread), đội của nó là
//   người chơi bình thường ở cấp LevelAt(cúp của nó): tướng cấp đó, sao / thẻ như địch ở ải cùng cấp (Teams.EnemyStar / EnemyCard), số
//   tướng theo ô đội của cấp đó. Cúp càng cao thì đối thủ càng cao cấp, đội càng mạnh. Tất định theo (mùa, số trận): huỷ tìm rồi tìm lại
//   vẫn gặp cùng người.
// - Thắng: +winCups (± chênh cúp / cupDiv, + chuỗi thắng), xu winCoins + tierCoins × bậc; thua: −loseCups (± chênh) nhưng không tụt dưới
//   mốc bậc đang đứng nếu bật tierFloor (mặc định tắt), loseCoins xu. Mốc thắng trong ngày (daily) trao ngay lúc đạt. Không có bi, không EXP (giữ tường cấp, GD_Claude/34).
// - Quầy đổi xu: món theo tuần, trần mỗi tuần; mảnh "*arena:k" là tướng nổi bật thứ k của tuần (Featured).
// - Sân tập (màn riêng ArenaTraining): đội tập theo hệ (tướng cùng hệ) và độ mạnh (practice: Yếu / Ngang / Mạnh × lực chiến đội mình),
//   không vé, không cúp, không thưởng (ArenaRef.practice). Chỉ dùng tướng người chơi đã biết (người dùng 2026-11-30): đã mở khoá, hoặc là
//   địch ở ải đã qua / ải đang mở của từng đảo (Known); hệ chưa biết tướng nào thì khoá.
using System;
using System.Collections.Generic;
using System.Linq;

namespace PokiClash.Core
{
    public sealed class ArenaMember
    {
        public string hero;
        public int level = 1, star = 1, card = 1;
    }

    // một đối thủ đang chào
    public sealed class ArenaFoe
    {
        public int bot = -1; // số thứ tự bot trên bảng mùa (-1: đội sân tập)
        public int slot; // sân tập: độ mạnh 0 Yếu, 1 Ngang, 2 Mạnh; xếp hạng: 0
        public string name, hero; // tên, tướng đại diện (lưu lại cho chắc khi bảng tên đổi)
        public int pts; // cúp của đối thủ lúc ghép
        public int level = 1; // cấp người chơi của đối thủ
        public int power; // lực chiến đội lúc chào
        public List<ArenaMember> team = new List<ArenaMember>();

        public Dictionary<string, object> Write() => new Dictionary<string, object>
        {
            ["bot"] = (double)bot, ["slot"] = (double)slot, ["name"] = name ?? "", ["hero"] = hero ?? "", ["pts"] = (double)pts, ["lv"] = (double)level, ["power"] = (double)power,
            ["team"] = team.Select(m => (object)new Dictionary<string, object>
            {
                ["h"] = m.hero, ["lv"] = (double)m.level, ["s"] = (double)m.star, ["c"] = (double)m.card,
            }).ToList(),
        };

        public static ArenaFoe Read(Dictionary<string, object> o)
        {
            if (o == null) return null;
            var f = new ArenaFoe
            {
                bot = J.Int(o, "bot", -1), slot = J.Int(o, "slot"), name = J.Str(o, "name", ""), hero = J.Str(o, "hero", ""),
                pts = J.Int(o, "pts"), level = Math.Max(1, J.Int(o, "lv", 1)), power = J.Int(o, "power"),
            };
            foreach (var x in J.Arr(o, "team"))
            {
                var m = J.Obj(x);
                if (m != null && J.Str(m, "h") != null)
                    f.team.Add(new ArenaMember { hero = J.Str(m, "h"), level = Math.Max(1, J.Int(m, "lv", 1)), star = Math.Max(1, J.Int(m, "s", 1)), card = Math.Max(1, J.Int(m, "c", 1)) });
            }
            return f.team.Count > 0 ? f : null;
        }
    }

    // trận đấu trường đang đánh (BattleArgs.arena): đội địch đi kèm, không tra lại bản lưu
    public sealed class ArenaRef
    {
        public int slot; // độ "epic" của trận (BattleController): xếp hạng theo bậc (0..2), sân tập theo độ mạnh
        public int season;
        public bool practice;
        public ArenaFoe foe;
    }

    public sealed class ArenaState
    {
        public bool intro; // đã xem lời giới thiệu đảo
        public int season = -1; // mùa (tuần) đang tính
        public int pts, best, start; // điểm, điểm cao nhất mùa này, điểm đầu mùa (gốc bảng bot)
        public int seasonFights;
        public int day = -1; // ngày của các đếm trong ngày
        public int used, ads, wins, gifts; // vé đã dùng, vé quảng cáo đã nhận, trận thắng, bit mốc thắng đã nhận
        public int streak; // chuỗi thắng hiện tại
        public int coins; // Xu Đấu Trường
        public int fights, won; // tổng trận, tổng thắng (mọi mùa)
        public int roll; // số lần tìm trận (hạt giống)
        public int shopWeek = -1;
        public Dictionary<string, int> bought = new Dictionary<string, int>();
        public int prevSeason = -1, prevPts, prevPlace; // mùa trước chờ nhận quà (-1: không có)
        // bước hướng dẫn của đảo đã xong (App/Scenes/Arena/ArenaGuide, mã "dt_…"): cờ riêng của đảo, không theo cờ FTUE chung, nên bản lưu
        // cũ cũng được gà MC dẫn lần đầu ra đảo (như Lão Mực ở đảo Casino)
        public HashSet<string> guide = new HashSet<string>();

        public static ArenaState Read(Dictionary<string, object> o)
        {
            if (o == null) return null;
            var s = new ArenaState
            {
                intro = J.Bool(o, "intro"), season = J.Int(o, "season", -1), pts = J.Int(o, "pts"), best = J.Int(o, "best"), start = J.Int(o, "start"),
                seasonFights = J.Int(o, "seasonFights"), day = J.Int(o, "day", -1), used = J.Int(o, "used"), ads = J.Int(o, "ads"),
                wins = J.Int(o, "wins"), gifts = J.Int(o, "gifts"), streak = J.Int(o, "streak"),
                coins = J.Int(o, "coins"), fights = J.Int(o, "fights"), won = J.Int(o, "won"), roll = J.Int(o, "roll"),
                shopWeek = J.Int(o, "shopWeek", -1), prevSeason = J.Int(o, "prevSeason", -1), prevPts = J.Int(o, "prevPts"), prevPlace = J.Int(o, "prevPlace"),
            };
            foreach (var kv in J.Obj(o, "bought") ?? new Dictionary<string, object>())
                if (kv.Value is double n) s.bought[kv.Key] = (int)n;
            foreach (var g in J.Arr(o, "guide"))
                if (g is string id && id.Length > 0) s.guide.Add(id);
            return s;
        }

        public Dictionary<string, object> Write() => new Dictionary<string, object>
        {
            ["intro"] = intro, ["season"] = (double)season, ["pts"] = (double)pts, ["best"] = (double)best, ["start"] = (double)start,
            ["seasonFights"] = (double)seasonFights, ["day"] = (double)day, ["used"] = (double)used, ["ads"] = (double)ads,
            ["wins"] = (double)wins, ["gifts"] = (double)gifts, ["streak"] = (double)streak,
            ["coins"] = (double)coins, ["fights"] = (double)fights, ["won"] = (double)won, ["roll"] = (double)roll,
            ["shopWeek"] = (double)shopWeek, ["bought"] = bought.ToDictionary(kv => kv.Key, kv => (object)(double)kv.Value),
            ["prevSeason"] = (double)prevSeason, ["prevPts"] = (double)prevPts, ["prevPlace"] = (double)prevPlace,
            ["guide"] = guide.OrderBy(x => x, StringComparer.Ordinal).Select(x => (object)x).ToList(),
        };
    }

    public sealed class ArenaOutcome
    {
        public bool won;
        public int delta; // cúp cộng / trừ (đã gồm chuỗi thắng)
        public int bonus; // phần của chuỗi thắng
        public int streak;
        public int coins; // xu (trận + mốc ngày)
        public int ptsBefore, ptsAfter, tierBefore, tierAfter, placeBefore, placeAfter;
        public List<int> gifts = new List<int>(); // mốc thắng ngày vừa đạt (chỉ số trong cfg.daily)
        public List<Reward> rewards = new List<Reward>(); // món của mốc ngày (ngoài xu)
    }

    public sealed class ArenaSeasonResult
    {
        public int season, pts, place, tier, coins;
        public List<Reward> rewards = new List<Reward>();
    }

    public static class Arena
    {
        public const string AdKey = "arena_ticket"; // chỗ quảng cáo (AdGate, ads.limits) cho vé thêm

        public static ArenaConfig C(GameData d) => d.Cfg.arena;

        public static ArenaState Of(SaveData s) => s.arena ?? (s.arena = new ArenaState());

        public static bool Open(SaveData s, GameData d) => s.level >= C(d).openLevel;

        public static string Need(GameData d) => Loc.F("Đạt cấp {0} để mở Đảo Đấu Trường", C(d).openLevel);

        // ---------- ngày, mùa ----------

        public static int Today(double now) => Afk.Today(now);

        public static int SeasonOf(int day) => Shop.Week(day);

        public static int SeasonNow(double now) => SeasonOf(Today(now));

        // ngày đầu (thứ Hai) của mùa (Shop.Week = floor((ngày + 3) / 7))
        public static int FirstDay(int season) => season * 7 - 3;

        // số ngày đã qua của mùa đang chạy (0..7, có phần lẻ theo giờ)
        public static double Days(double now)
        {
            int day = Today(now);
            return Math.Max(0, Math.Min(7, day - FirstDay(SeasonOf(day)) + Casino.Hour(now) / 24.0));
        }

        // còn bao lâu (ms) tới hết mùa
        public static double SeasonLeft(double now) => Math.Max(0, (7 - Days(now)) * 86400000.0);

        // sang ngày / sang mùa
        public static ArenaState Roll(SaveData s, GameData d, double now)
        {
            var st = Of(s);
            int day = Today(now), season = SeasonOf(day);
            if (st.season != season)
            {
                if (st.season >= 0)
                {
                    if (st.seasonFights > 0)
                    {
                        st.prevSeason = st.season;
                        st.prevPts = st.pts;
                        st.prevPlace = PlaceAt(s, d, st.season, st.start, st.pts, 7);
                    }
                    st.pts = Reset(d, st.pts);
                }
                st.season = season;
                st.start = st.pts;
                st.best = st.pts;
                st.seasonFights = 0;
                st.streak = 0;
            }
            if (st.day != day)
            {
                st.day = day;
                st.used = st.ads = st.wins = st.gifts = 0;
            }
            if (st.shopWeek != season)
            {
                st.shopWeek = season;
                st.bought.Clear();
            }
            return st;
        }

        // cúp sau khi sang mùa: phần trên resetFrom chỉ giữ carry
        public static int Reset(GameData d, int pts)
        {
            var c = C(d);
            return pts <= c.resetFrom ? pts : c.resetFrom + (int)Math.Floor((pts - c.resetFrom) * c.carry);
        }

        // ---------- vé ----------

        public static int Tickets(SaveData s, GameData d, double now)
        {
            var st = Roll(s, d, now);
            return Math.Max(0, C(d).tickets + st.ads - st.used);
        }

        public static int AdLeft(SaveData s, GameData d, double now) => Math.Max(0, C(d).adTickets - Roll(s, d, now).ads);

        // xem quảng cáo xong: thêm một vé
        public static bool AddAdTicket(SaveData s, GameData d, double now)
        {
            if (AdLeft(s, d, now) <= 0) return false;
            Of(s).ads++;
            return true;
        }

        // ---------- bậc ----------

        public static int TierOf(GameData d, int pts)
        {
            var t = C(d).tiers;
            int k = 0;
            for (int i = 0; i < t.Count; i++)
                if (pts >= t[i].pts) k = i;
            return k;
        }

        public static ArenaTier Tier(GameData d, int pts) => C(d).tiers[TierOf(d, pts)];

        // mốc bậc sau (-1: đã bậc cuối)
        public static int NextPts(GameData d, int pts)
        {
            int k = TierOf(d, pts);
            return k + 1 < C(d).tiers.Count ? C(d).tiers[k + 1].pts : -1;
        }

        // phần đường từ mốc bậc đang đứng tới mốc bậc sau (bậc cuối: 1)
        public static double TierProgress(GameData d, int pts)
        {
            int next = NextPts(d, pts);
            if (next < 0) return 1;
            int floor = Tier(d, pts).pts;
            return Math.Max(0, Math.Min(1, (pts - floor) / (double)Math.Max(1, next - floor)));
        }

        // ---------- đội ----------

        public static int Size(SaveData s) => Math.Max(1, Progress.TeamSlots(s));

        public static List<string> Team(SaveData s) => s.team.Where(h => s.Hero(h)?.owned == true).Take(Size(s)).ToList();

        public static string MyHero(SaveData s) => Team(s).FirstOrDefault() ?? s.starter;

        public static int MyPower(SaveData s, GameData d, IEnumerable<string> team = null) =>
            TeamPower.Of(d.Cfg, d, Teams.Player(s, (team ?? Team(s)).ToList(), d));

        public static TeamSetup Enemy(GameData d, ArenaFoe f)
        {
            var t = new TeamSetup { name = f.name, ai = true };
            foreach (var m in f.team)
                t.members.Add(new Member { heroId = m.hero, level = m.level, star = m.star, cardSkill = m.card, cardUlt = m.card, cardPassive = m.card });
            return t;
        }

        public static int Power(GameData d, ArenaFoe f) => TeamPower.Of(d.Cfg, d, Enemy(d, f));

        // ải giả cho trận (nền, nhạc như ải thường): đảo theo hệ tướng đại diện của đối thủ
        public static StageDef Stage(GameData d, ArenaFoe f)
        {
            var lead = f.team.FirstOrDefault()?.hero;
            var st = new StageDef
            {
                id = 95000 + f.slot, zone = d.Hero(lead)?.elem ?? Elem.Kim, idx = f.slot + 1, name = f.name, kind = StageKind.Normal,
            };
            foreach (var m in f.team) st.enemies.Add(new StageEnemy { hero = m.hero, level = m.level });
            return st;
        }

        // đội cho lực chiến target: các tướng cho sẵn (đủ size), sao / cấp thẻ cho sẵn, dò cấp chung trúng target nhất (sân tập)
        public static ArenaFoe BotTeam(GameData d, IList<string> heroes, int size, int target, int star, int card)
        {
            var f = new ArenaFoe();
            var ids = heroes.Where(h => d.Hero(h) != null).Take(Math.Max(1, size)).ToList();
            if (ids.Count == 0) ids = ArenaBots.Pool(d).Take(1).Select(h => h.id).ToList();
            int P(int lv)
            {
                f.team = ids.Select(h => new ArenaMember { hero = h, level = lv, star = star, card = card }).ToList();
                return Power(d, f);
            }
            int lo = 1, hi = 260;
            while (lo < hi)
            {
                int mid = (lo + hi) / 2;
                if (P(mid) < target) lo = mid + 1;
                else hi = mid;
            }
            int L = lo;
            if (L > 1 && Math.Abs(P(L - 1) - target) < Math.Abs(P(L) - target)) L--;
            f.power = P(L);
            f.level = L;
            return f;
        }

        static uint Seed(int a, int b, int c) => unchecked((uint)(a * 2654435761u) ^ (uint)(b * 40503) ^ (uint)(c * 69069) ^ 0xA5A5u);

        // sao, cấp thẻ trung bình của đội mình (đội tập theo cùng mức nuôi)
        static (int star, int card) Grow(SaveData s, IList<string> team)
        {
            var ps = team.Select(h => s.Hero(h)).Where(p => p != null).ToList();
            if (ps.Count == 0) return (1, 1);
            int star = (int)Math.Round(ps.Average(p => p.star));
            int card = (int)Math.Round(ps.Average(p => (p.skill.lv + p.ult.lv + p.passive.lv) / 3.0));
            return (Math.Max(1, star), Math.Max(1, card));
        }

        // ---------- tìm trận ----------

        // đội của một người chơi bình thường ở cấp LevelAt(cups): tướng của bot (theo số ô đội của cấp đó), sao / thẻ như địch ở ải cùng cấp;
        // cúp rất cao (trên starFrom) thêm sao: người nuôi kỹ
        public static ArenaFoe FoeAt(GameData d, ArenaBot b, int cups, int maxLv = int.MaxValue) =>
            FoeLv(d, b, cups, Math.Min(C(d).LevelAt(cups), Math.Max(1, maxLv)));

        // đội bot như người chơi bình thường ở cấp lv (cúp vẫn là cups); addStar, addCard: nuôi kỹ hơn mức thường (sàn lực chiến ở cấp tối đa)
        static ArenaFoe FoeLv(GameData d, ArenaBot b, int cups, int lv, int addStar = 0, int addCard = 0)
        {
            int size = Math.Max(1, Math.Min(3, Progress.SlotsAt(lv)));
            int star = Math.Min(StarTier.MaxStar, Teams.EnemyStar(lv) + C(d).StarBonus(cups) + addStar);
            int card = Math.Min(Math.Max(1, d.Cfg.cardMax), Teams.EnemyCard(lv) + addCard);
            var ids = b.team.Where(h => d.Hero(h) != null).Take(size).ToList();
            if (ids.Count == 0) ids = ArenaBots.Pool(d).Take(1).Select(h => h.id).ToList();
            var f = new ArenaFoe
            {
                bot = b.i, slot = 0, name = b.name, hero = b.Lead ?? ids[0], pts = cups, level = lv,
                team = ids.Select(h => new ArenaMember { hero = h, level = lv, star = star, card = card }).ToList(),
            };
            f.power = Power(d, f);
            return f;
        }

        // trận xếp hạng đầu tiên (FTUE đấu trường, GD_Claude/40 mục 8): đối thủ thấp hơn mình ít nhất FirstFoeGap cấp, để trận đầu là trận
        // khởi động (học đồng xu, đồng hồ lượt) chứ không phải lần thua đầu. Chỉ khi chưa đánh trận nào và còn ở bậc đầu (người mới ra đảo)
        public const int FirstFoeGap = 5;

        public static bool FirstFight(SaveData s, GameData d) => Of(s).fights == 0 && Of(s).pts < (C(d).tiers.Count > 1 ? C(d).tiers[1].pts : 1);

        // ghép trận: một trong mấy bot có cúp gần mình nhất; cúp đối thủ kẹp trong ±cupSpread (bot ở xa thì coi như vừa leo / tụt tới)
        public static ArenaFoe Match(SaveData s, GameData d, double now)
        {
            var st = Roll(s, d, now);
            var c = C(d);
            var bots = ArenaBots.Of(d, st.season, 3);
            if (bots.Count == 0) return null;
            double days = Days(now);
            var rng = new Rng(Seed(st.season, st.fights, 313));
            var near = bots.Select(b => (b, p: ArenaBots.Pts(st.season, b, st.start, days))).OrderBy(x => Math.Abs(x.p - st.pts)).Take(6).ToList();
            var pick = rng.Pick(near);
            int jitter = rng.Int(-c.cupSpread / 4, c.cupSpread / 4);
            int cups = Math.Max(0, Math.Min(st.pts + c.cupSpread, Math.Max(st.pts - c.cupSpread, pick.p + jitter)));
            if (FirstFight(s, d)) return FoeAt(d, pick.b, cups, Math.Max(1, s.level - FirstFoeGap));
            return Floor(d, pick.b, FoeAt(d, pick.b, cups), (int)Math.Ceiling(MyPower(s, d) * c.powerFloor));
        }

        // sàn lực chiến (ArenaConfig.powerFloor, 2026-12-01): đội bot yếu hơn want thì lên cấp tới cấp thấp nhất đạt want (không quá maxLv);
        // tới maxLv vẫn chưa đạt thì thêm sao (tới sao tối đa), rồi thêm cấp thẻ (tới cardMax): bot nuôi kỹ như người chi tiền. Hết cả hai
        // vẫn chưa đạt thì để mức cao nhất (người nuôi vượt mọi bot)
        public static ArenaFoe Floor(GameData d, ArenaBot b, ArenaFoe f, int want)
        {
            if (f == null || want <= 0 || f.power >= want) return f;
            int lo = f.level + 1, hi = Math.Max(lo, C(d).maxLv);
            while (lo < hi)
            {
                int mid = (lo + hi) / 2;
                if (FoeLv(d, b, f.pts, mid).power < want) lo = mid + 1;
                else hi = mid;
            }
            var g = FoeLv(d, b, f.pts, lo);
            if (g.power >= want) return g;
            for (int k = 1; k <= StarTier.MaxStar && g.team[0].star < StarTier.MaxStar && g.power < want; k++) g = FoeLv(d, b, f.pts, lo, k);
            int addStar = g.team[0].star - FoeLv(d, b, f.pts, lo).team[0].star;
            for (int k = 1; k <= d.Cfg.cardMax && g.team[0].card < d.Cfg.cardMax && g.power < want; k++) g = FoeLv(d, b, f.pts, lo, addStar, k);
            return g;
        }

        // cúp được khi thắng / mất khi thua trước đối thủ có foeCups (chưa tính chuỗi thắng; mất đã tính bảo hộ bậc nếu bật tierFloor)
        public static int WinCups(GameData d, int pts, int foeCups)
        {
            var c = C(d);
            int v = c.winCups + (int)Math.Round((foeCups - pts) / (double)c.cupDiv);
            return Math.Max(c.winCups / 2, Math.Min(c.winCups * 3 / 2, v));
        }

        public static int LoseCups(GameData d, int pts, int foeCups)
        {
            var c = C(d);
            int v = c.loseCups + (int)Math.Round((pts - foeCups) / (double)c.cupDiv);
            v = Math.Max(c.loseCups / 2, Math.Min(c.loseCups * 3 / 2, v));
            return c.tierFloor ? Math.Min(v, Math.Max(0, pts - Tier(d, pts).pts)) : Math.Min(v, pts);
        }

        // xu khi thắng ở bậc của pts
        public static int WinCoins(GameData d, int pts) => C(d).winCoins + C(d).tierCoins * TierOf(d, pts);

        // giây chờ của màn tìm trận (bậc cao chờ lâu hơn)
        public static double SearchTime(GameData d, int pts, Rng rng)
        {
            var c = C(d);
            return rng.Range(c.searchMin, c.searchMax) + c.searchTier * TierOf(d, pts);
        }

        // độ "epic" của trận xếp hạng (0..2) theo bậc
        public static int Epic(GameData d, int pts) => Math.Min(2, TierOf(d, pts) / 2);

        // ---------- sân tập ----------

        // tướng người chơi đã biết: đã mở khoá, hoặc là địch ở ải đã qua / ải đang mở (StageOpen) của từng đảo
        public static HashSet<string> Known(SaveData s, GameData d)
        {
            var set = new HashSet<string>();
            foreach (var h in ArenaBots.Pool(d))
                if (s.Hero(h.id)?.owned == true) set.Add(h.id);
            foreach (var st in d.Stages)
            {
                int z = (int)st.zone;
                if (z < 0 || z >= s.zones.Length || st.idx > s.zones[z] + 1) continue;
                foreach (var e in st.enemies)
                    if (!string.IsNullOrEmpty(e.hero)) set.Add(e.hero);
            }
            return set;
        }

        // tướng đội tập hệ elem được dùng (rỗng: hệ đó khoá ở sân tập)
        public static List<HeroDef> PracticePool(SaveData s, GameData d, Elem elem)
        {
            var known = Known(s, d);
            return ArenaBots.Pool(d).Where(h => h.elem == elem && known.Contains(h.id)).ToList();
        }

        // đội tập hệ elem, độ mạnh strength (0 Yếu, 1 Ngang, 2 Mạnh): tướng cùng hệ người chơi đã biết (cố định trong ngày), lực chiến
        // đội mình × practice. null: hệ đó chưa biết tướng nào
        public static ArenaFoe Practice(SaveData s, GameData d, double now, Elem elem, int strength)
        {
            var c = C(d);
            strength = Math.Max(0, Math.Min(c.practice.Length - 1, strength));
            int size = Size(s);
            var team = Team(s);
            var pool = PracticePool(s, d, elem);
            if (pool.Count == 0) return null;
            var rng = new Rng(Seed(Today(now), (int)elem + 11, 59));
            var ids = new List<string>();
            for (int t = 0; ids.Count < Math.Min(size, pool.Count) && t < 100; t++)
            {
                var h = rng.Pick(pool).id;
                if (!ids.Contains(h)) ids.Add(h);
            }
            var (star, card) = Grow(s, team);
            int target = Math.Max(1, (int)Math.Round(MyPower(s, d, team) * c.practice[strength]));
            var f = BotTeam(d, ids, size, target, star, card);
            f.bot = -1;
            f.slot = strength;
            f.name = Loc.F("Đội tập {0}", Elements.Name(elem));
            f.hero = ids.FirstOrDefault();
            return f;
        }

        // ---------- trận ----------

        // ghép được trận: trừ vé
        public static bool Start(SaveData s, GameData d, double now, out string why)
        {
            why = null;
            if (!Open(s, d))
            {
                why = Need(d);
                return false;
            }
            var st = Roll(s, d, now);
            if (Team(s).Count == 0)
            {
                why = Loc.T("Chưa có tướng trong đội");
                return false;
            }
            if (Tickets(s, d, now) <= 0)
            {
                why = Loc.T("Hết vé hôm nay");
                return false;
            }
            st.used++;
            st.fights++;
            st.seasonFights++;
            st.roll++;
            return true;
        }

        // trận xếp hạng với foe (sau Match + Start)
        public static ArenaRef Ref(SaveData s, GameData d, ArenaFoe foe, double now) =>
            foe == null ? null : new ArenaRef { slot = Epic(d, Roll(s, d, now).pts), season = Roll(s, d, now).season, foe = foe };

        // kết trận xếp hạng (thua cả khi bỏ trận giữa chừng)
        public static ArenaOutcome Finish(SaveData s, GameData d, ArenaRef r, bool won, double now, Rng rng)
        {
            var c = C(d);
            var st = Roll(s, d, now);
            int foeCups = r?.foe?.pts ?? st.pts;
            var o = new ArenaOutcome { won = won, ptsBefore = st.pts, tierBefore = TierOf(d, st.pts), placeBefore = Place(s, d, now) };
            int coins;
            if (won)
            {
                st.streak++;
                st.won++;
                st.wins++;
                o.bonus = st.streak >= c.streakFrom ? Math.Min(c.streakMax, (st.streak - c.streakFrom + 1) * c.streakPts) : 0;
                o.delta = WinCups(d, st.pts, foeCups) + o.bonus;
                coins = WinCoins(d, st.pts);
            }
            else
            {
                st.streak = 0;
                o.delta = -LoseCups(d, st.pts, foeCups);
                coins = c.loseCoins;
            }
            st.pts = Math.Max(0, st.pts + o.delta);
            st.best = Math.Max(st.best, st.pts);
            st.coins += coins;
            o.coins = coins;
            o.streak = st.streak;
            if (won)
                for (int i = 0; i < c.daily.Count; i++)
                {
                    if (st.wins < c.daily[i].wins || (st.gifts & (1 << i)) != 0) continue;
                    st.gifts |= 1 << i;
                    o.gifts.Add(i);
                    o.rewards.AddRange(Grant(s, d, c.daily[i].items, now, rng, out int gc));
                    o.coins += gc;
                }
            o.ptsAfter = st.pts;
            o.tierAfter = TierOf(d, st.pts);
            o.placeAfter = Place(s, d, now);
            return o;
        }

        // ---------- thưởng ----------

        // tướng nổi bật của mùa (quầy, mốc ngày): ưu tiên Sử Thi, Huyền Thoại
        public static List<string> Featured(GameData d, int season)
        {
            var all = ArenaBots.Pool(d);
            var pool = all.Where(h => h.rarity >= Rarity.Epic).Select(h => h.id).ToList();
            if (pool.Count < C(d).featured) pool = all.Select(h => h.id).ToList();
            var rng = new Rng(Seed(season, 31, 7));
            var list = new List<string>();
            int n = Math.Min(C(d).featured, pool.Count);
            for (int t = 0; list.Count < n && t < 200; t++)
            {
                var h = rng.Pick(pool);
                if (!list.Contains(h)) list.Add(h);
            }
            return list;
        }

        // tướng của món "*arena" / "*arena:k" (null: không phải món tướng nổi bật)
        public static string FeaturedOf(GameData d, string h, int season, Rng rng = null)
        {
            if (h == null || !h.StartsWith("*arena")) return null;
            var feat = Featured(d, season);
            if (feat.Count == 0) return null;
            if (h.Length > 7 && int.TryParse(h.Substring(7), out int k)) return feat[Math.Max(0, Math.Min(k, feat.Count - 1))];
            return rng != null ? rng.Pick(feat) : feat[0];
        }

        // trao món: xu cộng thẳng, món "*arena" đổi ra tướng nổi bật, còn lại đi qua Casino.Grant (không nhân bậc cấp)
        public static List<Reward> Grant(SaveData s, GameData d, IEnumerable<CasinoItem> items, double now, Rng rng, out int coins)
        {
            coins = 0;
            var rest = new List<CasinoItem>();
            int season = SeasonNow(now);
            foreach (var it in items)
            {
                if (it == null) continue;
                if (it.k == ArenaConfig.Coin)
                {
                    coins += it.n;
                    continue;
                }
                var x = new CasinoItem { k = it.k, n = it.n, h = it.h, r = it.r, chance = it.chance };
                var fh = FeaturedOf(d, x.h, season, rng);
                if (x.h != null && x.h.StartsWith("*arena")) x.h = fh ?? "*carry";
                rest.Add(x);
            }
            Of(s).coins += coins;
            return rest.Count > 0 ? Casino.Grant(s, d, rest, now, rng, null, false) : new List<Reward>();
        }

        // ---------- bảng xếp hạng ----------

        public static List<ArenaRow> Board(SaveData s, GameData d, double now, string myName)
        {
            var st = Roll(s, d, now);
            return ArenaBots.Board(d, st.season, 3, st.start, Days(now), st.pts, myName, MyHero(s));
        }

        public static int Place(SaveData s, GameData d, double now) => Board(s, d, now, "").FindIndex(r => r.me) + 1;

        static int PlaceAt(SaveData s, GameData d, int season, int start, int pts, double days) =>
            ArenaBots.Board(d, season, 3, start, days, pts, "", null).FindIndex(r => r.me) + 1;

        // ---------- quà mùa ----------

        public static bool SeasonPending(SaveData s, GameData d, double now) => Roll(s, d, now).prevSeason >= 0;

        // quà mùa của bậc tier, hạng place (place <= 0: không tính hạng)
        public static List<CasinoItem> SeasonItems(GameData d, int tier, int place)
        {
            var c = C(d);
            var list = new List<CasinoItem>(c.tiers[Math.Max(0, Math.Min(tier, c.tiers.Count - 1))].season);
            var pl = place > 0 ? c.places.FirstOrDefault(p => place <= p.upTo) : null;
            if (pl != null) list.AddRange(pl.items);
            return list;
        }

        public static ArenaSeasonResult ClaimSeason(SaveData s, GameData d, double now, Rng rng)
        {
            var st = Roll(s, d, now);
            if (st.prevSeason < 0) return null;
            var r = new ArenaSeasonResult { season = st.prevSeason, pts = st.prevPts, place = st.prevPlace, tier = TierOf(d, st.prevPts) };
            r.rewards = Grant(s, d, SeasonItems(d, r.tier, r.place), now, rng, out r.coins);
            st.prevSeason = -1;
            return r;
        }

        // ---------- quầy đổi xu ----------

        public static int Bought(SaveData s, GameData d, string id, double now)
        {
            var st = Roll(s, d, now);
            return st.bought.TryGetValue(id, out var n) ? n : 0;
        }

        public static int Left(SaveData s, GameData d, ArenaWare w, double now) => Math.Max(0, w.limit - Bought(s, d, w.id, now));

        // tướng của món (món mảnh tướng nổi bật), để hiện chân dung
        public static string WareHero(GameData d, ArenaWare w, double now)
        {
            var it = w.items.FirstOrDefault(x => x.k == "shards");
            if (it == null) return null;
            return FeaturedOf(d, it.h, SeasonNow(now)) ?? (it.h != null && !it.h.StartsWith("*") ? it.h : null);
        }

        public static bool Buy(SaveData s, GameData d, string id, double now, Rng rng, out List<Reward> got, out string why)
        {
            got = null;
            why = null;
            var w = C(d).shop.Find(x => x.id == id);
            var st = Roll(s, d, now);
            if (w == null)
            {
                why = Loc.T("Món này không còn bán");
                return false;
            }
            if (Left(s, d, w, now) <= 0)
            {
                why = Loc.T("Tuần này đã đổi hết món này");
                return false;
            }
            if (st.coins < w.price)
            {
                why = Loc.T("Không đủ xu đấu trường");
                return false;
            }
            st.coins -= w.price;
            st.bought[id] = Bought(s, d, id, now) + 1;
            got = Grant(s, d, w.items, now, rng, out _);
            return true;
        }
    }
}

// Đảo Đấu Trường (Core/Arena, GD_Claude/40_DaoDauTruong_PvP.md): cấu hình hợp lệ; mở theo cấp; vé (miễn phí + quảng cáo, về lại sang
// ngày); tìm trận theo cúp (đối thủ gần cúp mình, cấp theo cúp của nó, cúp cao thì đội mạnh hơn, tất định); cúp thắng / thua theo chênh
// lệch, chuỗi thắng, bảo hộ bậc; mốc thắng ngày; sang mùa (phần trên resetFrom giữ carry, quà mùa chờ nhận một lần); bảng bot tất định;
// sân tập theo hệ và độ mạnh; trận tung đồng xu + bù lượt đầu cho bên đi sau; quầy đổi xu (giá, trần tuần); bản lưu đọc ghi.
using System;
using System.Linq;
using NUnit.Framework;
using PokiClash.Core;

namespace PokiClash.Tests
{
    public class ArenaTests
    {
        static GameData D => TestData.Load();
        static ArenaConfig C => D.Cfg.arena;

        // giờ máy của ngày y-m-d (2/12/2026 là thứ Tư)
        static double At(int y, int m, int d, int hour = 12) =>
            new DateTimeOffset(new DateTime(y, m, d, hour, 0, 0, DateTimeKind.Local)).ToUnixTimeMilliseconds();

        static SaveData Save(int level = 40)
        {
            var s = SaveData.New(D, 0, TestData.OldStarter);
            s.level = level;
            s.Hero(TestData.OldStarter).owned = true;
            s.team = new System.Collections.Generic.List<string> { TestData.OldStarter };
            return s;
        }

        // một trận xếp hạng: ghép, trừ vé, kết trận
        static ArenaOutcome Play(SaveData s, double t, bool won, uint seed = 1)
        {
            var foe = Arena.Match(s, D, t);
            Assert.IsNotNull(foe);
            Assert.IsTrue(Arena.Start(s, D, t, out var why), why);
            return Arena.Finish(s, D, Arena.Ref(s, D, foe, t), won, t, new Rng(seed));
        }

        [Test]
        public void CauHinh_HopLe()
        {
            Assert.IsEmpty(C.Validate(D), string.Join("\n", C.Validate(D)));
            Assert.AreEqual(7, C.tiers.Count);
            Assert.AreEqual(0, C.tiers[0].pts);
            Assert.AreEqual(C.curveLv[0], C.LevelAt(0));
            for (int cups = 0; cups < 4000; cups += 50) Assert.LessOrEqual(C.LevelAt(cups), C.LevelAt(cups + 50), "cấp đối thủ không giảm theo cúp");
            Assert.LessOrEqual(C.LevelAt(99999), C.maxLv);
        }

        [Test]
        public void Mo_TheoCap()
        {
            Assert.IsFalse(Arena.Open(Save(C.openLevel - 1), D));
            Assert.IsTrue(Arena.Open(Save(C.openLevel), D));
            var s = Save(C.openLevel - 1);
            Assert.IsFalse(Arena.Start(s, D, At(2026, 12, 2), out var why));
            StringAssert.Contains(C.openLevel.ToString(), why);
        }

        [Test]
        public void Ve_MienPhi_QuangCao_SangNgay()
        {
            var s = Save();
            double t = At(2026, 12, 2);
            Assert.AreEqual(C.tickets, Arena.Tickets(s, D, t));
            for (int i = 0; i < C.tickets; i++) Play(s, t, i % 2 == 0);
            Assert.AreEqual(0, Arena.Tickets(s, D, t));
            Assert.IsFalse(Arena.Start(s, D, t, out _));
            for (int i = 0; i < C.adTickets; i++) Assert.IsTrue(Arena.AddAdTicket(s, D, t));
            Assert.IsFalse(Arena.AddAdTicket(s, D, t));
            Assert.AreEqual(C.adTickets, Arena.Tickets(s, D, t));
            // sang ngày: vé về lại, vé quảng cáo không dồn
            Assert.AreEqual(C.tickets, Arena.Tickets(s, D, At(2026, 12, 3)));
        }

        // đội bot theo cúp (tắt sàn lực chiến để chỉ thử phần cúp; sàn lực chiến thử ở TimTran_SanLucChien)
        [Test]
        public void TimTran_TheoCup_CupCaoDoiManh()
        {
            double t = At(2026, 12, 2);
            int lastLv = 0, lastPower = 0;
            double floor0 = C.powerFloor;
            C.powerFloor = 0;
            try
            {
                foreach (int cups in new[] { 0, 500, 1400, 2700 })
                {
                    var s = Save(60);
                    var st = Arena.Roll(s, D, t);
                    st.pts = st.start = cups;
                    var f = Arena.Match(s, D, t);
                    Assert.IsNotNull(f);
                    Assert.LessOrEqual(Math.Abs(f.pts - cups), C.cupSpread, "đối thủ gần cúp mình");
                    Assert.AreEqual(C.LevelAt(f.pts), f.level);
                    Assert.IsTrue(f.team.All(m => m.level == f.level && m.star == Math.Min(StarTier.MaxStar, Teams.EnemyStar(f.level) + C.StarBonus(f.pts))));
                    Assert.AreEqual(Math.Max(1, Math.Min(3, Progress.SlotsAt(f.level))), f.team.Count);
                    Assert.GreaterOrEqual(f.level, lastLv);
                    Assert.Greater(f.power, lastPower, "cúp cao thì đội mạnh hơn");
                    lastLv = f.level;
                    lastPower = f.power;
                    // huỷ tìm rồi tìm lại: cùng đối thủ
                    var g = Arena.Match(s, D, t);
                    Assert.AreEqual(f.name + f.pts + f.power, g.name + g.pts + g.power);
                }
            }
            finally
            {
                C.powerFloor = floor0;
            }
        }

        // sàn lực chiến (người dùng chọn 2026-12-01 sau giả lập 500 người): người mạnh mà cúp thấp gặp bot không yếu hơn powerFloor × lực
        // chiến đội mình (bot lên cấp, cúp giữ nguyên); người yếu thì bot theo cúp như cũ
        [Test]
        public void TimTran_SanLucChien()
        {
            double t = At(2026, 12, 2);
            Assert.Greater(C.powerFloor, 0);
            Assert.LessOrEqual(C.powerFloor, 1);
            var s = Save(120);
            var st = Arena.Roll(s, D, t);
            st.fights = 1; // qua trận khởi động
            st.pts = st.start = 0;
            int want = (int)Math.Ceiling(Arena.MyPower(s, D) * C.powerFloor);
            var f = Arena.Match(s, D, t);
            Assert.Greater(f.level, C.LevelAt(f.pts), "bot lên cấp");
            Assert.GreaterOrEqual(f.power, want, "bot không yếu hơn sàn");
            Assert.LessOrEqual(Math.Abs(f.pts - st.pts), C.cupSpread, "vẫn là đối thủ gần cúp mình");
            Assert.IsTrue(f.team.All(m => m.level == f.level), "cả đội cùng cấp, như người chơi bình thường ở cấp đó");
            Assert.AreEqual(f.name + f.level + f.power, Arena.Match(s, D, t).name + Arena.Match(s, D, t).level + Arena.Match(s, D, t).power, "tìm lại: cùng đối thủ");

            // người yếu ở cúp cao: bot đã mạnh hơn sàn, theo cúp như cũ
            var w = Save(C.openLevel);
            var ws = Arena.Roll(w, D, t);
            ws.fights = 1;
            ws.pts = ws.start = 1400;
            var g = Arena.Match(w, D, t);
            Assert.AreEqual(C.LevelAt(g.pts), g.level);

            // tới cấp tối đa vẫn dưới sàn: bot thêm sao, rồi thêm cấp thẻ (nuôi kỹ như người chi tiền); quá sức mọi bot thì để mức cao nhất
            var bot = ArenaBots.Of(D, Arena.SeasonNow(t), 3)[0];
            var top = Arena.Floor(D, bot, Arena.FoeAt(D, bot, 0), int.MaxValue);
            Assert.AreEqual(C.maxLv, top.level);
            Assert.IsTrue(top.team.All(m => m.star == StarTier.MaxStar && m.card == D.Cfg.cardMax), "quá sức mọi bot: sao, thẻ tối đa");
            var near = Arena.Floor(D, bot, Arena.FoeAt(D, bot, 0), top.power - 1);
            Assert.AreEqual(C.maxLv, near.level);
            Assert.Greater(near.team[0].star, Teams.EnemyStar(C.maxLv), "cấp tối đa chưa đủ sàn: thêm sao");
            Assert.GreaterOrEqual(near.power, top.power - 1);
        }

        [Test]
        public void Cup_Thang_Thua_Chuoi_BaoHoBac()
        {
            var s = Save();
            double t = At(2026, 12, 2);
            var st = Arena.Roll(s, D, t);
            st.pts = 1000;
            Assert.AreEqual(C.winCups, Arena.WinCups(D, 1000, 1000));
            Assert.Greater(Arena.WinCups(D, 1000, 1060), C.winCups, "thắng người cúp cao hơn được nhiều hơn");
            Assert.Less(Arena.LoseCups(D, 1000, 1060), C.loseCups, "thua người cúp cao hơn mất ít hơn");
            var foe = Arena.Match(s, D, t);
            Arena.Start(s, D, t, out _);
            var o = Arena.Finish(s, D, Arena.Ref(s, D, foe, t), true, t, new Rng(1));
            Assert.AreEqual(Arena.WinCups(D, 1000, foe.pts), o.delta);
            int dayCoins = C.daily.Where(g => g.wins == 1).SelectMany(g => g.items).Where(x => x.k == ArenaConfig.Coin).Sum(x => x.n);
            Assert.AreEqual(Arena.WinCoins(D, 1000), o.coins - dayCoins);
            // chuỗi thắng: trận thứ streakFrom có thưởng
            for (int i = 1; i < C.streakFrom - 1; i++) Play(s, t, true);
            var o3 = Play(s, t, true);
            Assert.AreEqual(C.streakPts, o3.bonus);
            // thua: mất cúp, chuỗi về 0
            st.pts = C.tiers[1].pts + 3;
            var l = Play(s, At(2026, 12, 3), false);
            Assert.AreEqual(0, l.streak);
            Assert.Less(l.delta, 0);
            Assert.AreEqual(C.tiers[1].pts + 3 + l.delta, st.pts);
            Assert.AreEqual(C.tierFloor ? 1 : 0, Arena.TierOf(D, st.pts), "tierFloor tắt: tụt bậc được");
            // bật bảo hộ bậc: không tụt dưới mốc
            C.tierFloor = true;
            try
            {
                Assert.AreEqual(3, Arena.LoseCups(D, C.tiers[1].pts + 3, C.tiers[1].pts));
                Assert.AreEqual(0, Arena.LoseCups(D, C.tiers[1].pts, C.tiers[1].pts));
            }
            finally
            {
                C.tierFloor = false;
            }
            Assert.LessOrEqual(Arena.LoseCups(D, 5, 5), 5, "không xuống dưới 0");
        }

        [Test]
        public void MocThangNgay_TraoMotLan()
        {
            var s = Save();
            double t = At(2026, 12, 2);
            var st = Arena.Roll(s, D, t);
            int wins = C.daily.Max(g => g.wins);
            int got = 0;
            for (int i = 0; i < wins + 2; i++) got += Arena.Finish(s, D, null, true, t, new Rng((uint)i)).gifts.Count;
            Assert.AreEqual(C.daily.Count, got);
            Assert.AreEqual((1 << C.daily.Count) - 1, st.gifts);
            // ngày sau làm lại
            Assert.AreEqual(1, Arena.Finish(s, D, null, true, At(2026, 12, 3), new Rng(9)).gifts.Count);
        }

        [Test]
        public void SangMua_GiuCup_QuaMuaMotLan()
        {
            var s = Save();
            double t = At(2026, 12, 2); // thứ Tư
            var st = Arena.Roll(s, D, t);
            Play(s, t, true);
            int high = C.resetFrom + 600;
            st.pts = high;
            int season = st.season;
            Assert.IsFalse(Arena.SeasonPending(s, D, t));
            double next = At(2026, 12, 7, 9); // thứ Hai tuần sau
            Assert.AreEqual(season + 1, Arena.SeasonNow(next));
            Assert.IsTrue(Arena.SeasonPending(s, D, next));
            Assert.AreEqual(C.resetFrom + (int)Math.Floor(600 * C.carry), st.pts, "phần trên resetFrom giữ carry");
            Assert.AreEqual(high, st.prevPts);
            Assert.Greater(st.prevPlace, 0);
            int coins = st.coins;
            var r = Arena.ClaimSeason(s, D, next, new Rng(3));
            Assert.IsNotNull(r);
            Assert.AreEqual(Arena.TierOf(D, high), r.tier);
            Assert.Greater(st.coins, coins);
            Assert.IsNull(Arena.ClaimSeason(s, D, next, new Rng(3)));
            // dưới resetFrom: giữ nguyên
            Assert.AreEqual(C.resetFrom - 1, Arena.Reset(D, C.resetFrom - 1));
        }

        [Test]
        public void BangBot_TatDinh_DuNguoi()
        {
            var s = Save();
            double t = At(2026, 12, 3, 15);
            Arena.Roll(s, D, t).pts = 800;
            Arena.Of(s).start = 800;
            var a = Arena.Board(s, D, t, "Bạn");
            var b = Arena.Board(s, D, t, "Bạn");
            Assert.AreEqual(C.board, a.Count);
            Assert.AreEqual(1, a.Count(r => r.me));
            Assert.AreEqual(a.Select(r => r.name + r.pts).ToArray(), b.Select(r => r.name + r.pts).ToArray());
            Assert.AreEqual(a.Count, a.Select(r => r.name).Distinct().Count(), "tên không trùng");
            for (int i = 1; i < a.Count; i++) Assert.GreaterOrEqual(a[i - 1].pts, a[i].pts);
            // bot quanh cúp mình: có người trên, kẻ dưới
            Assert.IsTrue(a.Any(r => !r.me && r.pts > 800) && a.Any(r => !r.me && r.pts < 800));
        }

        // chữ riêng tiếng Việt (ă â đ ê ô ơ ư, dấu thanh)
        static bool Viet(string n) => n.Any(c => "ăâđêôơưĂÂĐÊÔƠƯ".IndexOf(c) >= 0 || c >= 0x1EA0 && c <= 0x1EF9);

        [Test]
        public void TenBot_NhieuNuoc_BoTenKhongVeDuoc()
        {
            var names = ArenaBots.Names;
            Assert.AreEqual(names.Length, names.Distinct().Count(), "bảng tên không trùng");
            Assert.GreaterOrEqual(names.Length, 200);
            foreach (var n in names) Assert.IsTrue(n.Length > 0 && n.Length <= 14, "tên dài quá dòng bảng: " + n);
            // không chỉ tiếng Việt: tên có dấu Việt dưới một phần năm, có chữ Kirin / kana / Hangul / Hán
            Assert.Less(names.Count(Viet), names.Length / 5);
            Assert.IsTrue(names.Any(n => n.Any(c => c >= 0x0400 && c <= 0x04FF)), "Kirin");
            Assert.IsTrue(names.Any(n => n.Any(c => c >= 0x3040 && c <= 0x30FF)), "kana");
            Assert.IsTrue(names.Any(n => n.Any(c => c >= 0xAC00 && c <= 0xD7A3)), "Hangul");
            Assert.IsTrue(names.Any(n => n.Any(c => c >= 0x4E00 && c <= 0x9FFF)), "Hán");

            var s = Save();
            double t = At(2026, 12, 3, 15);
            Arena.Roll(s, D, t).pts = 800;
            Arena.Of(s).start = 800;
            try
            {
                // máy không vẽ được chữ ngoài Latin: bảng vẫn đủ người, không trùng, không có tên chữ lạ
                ArenaBots.Shows = n => n.All(c => c < 0x0250);
                var a = Arena.Board(s, D, t, "Bạn");
                Assert.AreEqual(C.board, a.Count);
                Assert.AreEqual(a.Count, a.Select(r => r.name).Distinct().Count(), "tên không trùng");
                Assert.IsTrue(a.All(r => r.me || r.name.All(c => c < 0x0250)), string.Join(", ", a.Select(r => r.name)));
            }
            finally
            {
                ArenaBots.Shows = null;
            }
            // vẽ được hết: bảng một mùa lẫn nhiều kiểu tên, Việt không áp đảo
            var b = Arena.Board(s, D, t, "Bạn").Where(r => !r.me).ToList();
            Assert.Less(b.Count(r => Viet(r.name)), b.Count / 2, string.Join(", ", b.Select(r => r.name)));
        }

        static readonly Elem[] Elems5 = { Elem.Kim, Elem.Moc, Elem.Thuy, Elem.Hoa, Elem.Tho };

        [Test]
        public void SanTap_ChiTuongDaBiet()
        {
            var s = Save(60);
            double t = At(2026, 12, 2);
            var known = Arena.Known(s, D);
            Assert.IsTrue(known.Contains(TestData.OldStarter), "tướng đã mở khoá");
            foreach (Elem e in Elems5)
            {
                var f = Arena.Practice(s, D, t, e, 1);
                if (f == null)
                {
                    Assert.IsEmpty(Arena.PracticePool(s, D, e), "hệ khoá khi chưa biết tướng nào");
                    continue;
                }
                Assert.IsTrue(f.team.All(m => known.Contains(m.hero)), "đội tập chỉ có tướng đã biết");
            }
            // qua thêm ải thì biết thêm địch của ải đó
            var z = Elem.Hoa;
            var next = D.ZoneStages(z).OrderBy(x => x.idx).Skip(5).First();
            int before = Arena.Known(s, D).Count;
            s.zones[(int)z] = next.idx;
            var after = Arena.Known(s, D);
            Assert.GreaterOrEqual(after.Count, before);
            Assert.IsTrue(next.enemies.All(en => after.Contains(en.hero)));
        }

        [Test]
        public void SanTap_TheoHe_DoManh()
        {
            var s = Save(60);
            for (int z = 0; z < 5; z++) s.zones[z] = 40; // đã đánh xa: đủ tướng mỗi hệ
            double t = At(2026, 12, 2);
            foreach (Elem e in new[] { Elem.Kim, Elem.Hoa })
            {
                var w = Arena.Practice(s, D, t, e, 0);
                var n = Arena.Practice(s, D, t, e, 1);
                var m = Arena.Practice(s, D, t, e, 2);
                Assert.IsTrue(n.team.All(x => D.Hero(x.hero).elem == e), "đội tập cùng hệ");
                Assert.LessOrEqual(w.power, n.power);
                Assert.LessOrEqual(n.power, m.power);
                Assert.AreEqual(-1, n.bot);
                var again = Arena.Practice(s, D, t, e, 1);
                Assert.AreEqual(string.Join(",", n.team.Select(x => x.hero)), string.Join(",", again.team.Select(x => x.hero)), "cố định trong ngày");
            }
            // sân tập không đụng vé, cúp
            Assert.AreEqual(C.tickets, Arena.Tickets(s, D, t));
        }

        [Test]
        public void Tran_DongXu_BenDiSauDuocBu()
        {
            var s = Save(60);
            double t = At(2026, 12, 2);
            var foe = Arena.Match(s, D, t);
            Battle Make(int first, int open)
            {
                var b = Battle.Create(D, Teams.Player(s, Arena.Team(s), D), Arena.Enemy(D, foe), 7, s.level, foe.level);
                b.first = first;
                b.openPicks = open;
                b.StartBattle();
                return b;
            }
            Assert.Greater(C.turnSeconds, C.warnSeconds);
            // mặc định (mọi trận thường): người chơi đi trước, đủ lần chọn
            var b0 = Make(0, 0);
            Assert.AreEqual(Phase.Picking, b0.phase);
            Assert.AreEqual(0, b0.turn.side);
            Assert.AreEqual(D.Cfg.picks, b0.turn.picksTotal);
            // đối thủ thắng đồng xu: đi trước nhưng lượt đầu chỉ openPicks lần chọn
            var b1 = Make(1, C.openPicks);
            Assert.AreEqual(1, b1.turn.side);
            Assert.AreEqual(C.openPicks, b1.turn.picksTotal);
            // bạn thắng đồng xu: cũng bị bù như vậy
            var b2 = Make(0, C.openPicks);
            Assert.AreEqual(0, b2.turn.side);
            Assert.AreEqual(C.openPicks, b2.turn.picksTotal);
        }

        [Test]
        public void Quay_GiaVaTranTuan()
        {
            var s = Save();
            double t = At(2026, 12, 2);
            var st = Arena.Roll(s, D, t);
            var w = C.shop.First(x => x.id == "stones");
            st.coins = w.price * (w.limit + 2);
            int stones = s.potentialStones;
            for (int i = 0; i < w.limit; i++) Assert.IsTrue(Arena.Buy(s, D, w.id, t, new Rng(1), out _, out _));
            Assert.IsFalse(Arena.Buy(s, D, w.id, t, new Rng(1), out _, out var why));
            Assert.IsNotNull(why);
            Assert.AreEqual(w.price * 2, st.coins);
            Assert.AreEqual(stones + w.limit * w.items[0].n, s.potentialStones);
            // tuần sau bán lại
            Assert.AreEqual(w.limit, Arena.Left(s, D, w, At(2026, 12, 8)));
            // món tướng nổi bật ra đúng tướng
            var hw = C.shop.First(x => x.id == "hero_0");
            Assert.AreEqual(Arena.Featured(D, Arena.SeasonNow(t))[0], Arena.WareHero(D, hw, t));
        }

        // FTUE đấu trường (GD_Claude/40 mục 8): trận xếp hạng đầu (chưa đánh trận nào, còn bậc đầu) đối thủ thấp hơn mình ít nhất FirstFoeGap
        // cấp; từ trận thứ hai ghép theo cúp như thường. Trang Cách chơi "Đấu trường" mở khi đã ra đảo
        [Test]
        public void HuongDan_TranDauDe_TrangCachChoi()
        {
            double t = At(2026, 12, 2);
            foreach (int lv in new[] { C.openLevel, 16, 20, 40 })
            {
                var s = Save(lv);
                Assert.IsTrue(Arena.FirstFight(s, D));
                var f = Arena.Match(s, D, t);
                Assert.LessOrEqual(f.level, Math.Max(1, lv - Arena.FirstFoeGap), "trận đầu: đối thủ thấp hơn mình");
                Assert.AreEqual(Math.Min(C.LevelAt(f.pts), Math.Max(1, lv - Arena.FirstFoeGap)), f.level);
                Assert.AreEqual(f.name + f.level, Arena.Match(s, D, t).name + Arena.Match(s, D, t).level, "huỷ tìm rồi tìm lại: cùng đối thủ");
                Assert.IsTrue(Arena.Start(s, D, t, out var why), why);
                Assert.IsFalse(Arena.FirstFight(s, D));
                var g = Arena.Match(s, D, t);
                // từ trận thứ hai: cấp theo cúp, có sàn lực chiến (2026-12-01: bot yếu hơn sàn thì lên cấp)
                Assert.GreaterOrEqual(g.level, C.LevelAt(g.pts), "từ trận thứ hai: cấp theo cúp");
                Assert.IsTrue(g.power >= (int)Math.Ceiling(Arena.MyPower(s, D) * C.powerFloor) || g.level == C.maxLv, "từ trận thứ hai: không dưới sàn lực chiến");
            }
            // đã có cúp quá bậc đầu (bản lưu cũ chưa đánh mà được cộng cúp) thì không nhường
            var s2 = Save(60);
            Arena.Roll(s2, D, t).pts = C.tiers[1].pts;
            Assert.IsFalse(Arena.FirstFight(s2, D));

            var s3 = Save();
            var page = Tutorial.Pages(D.Cfg).FirstOrDefault(p => p.step == Tutorial.ArenaPage);
            Assert.IsNotNull(page);
            StringAssert.Contains(C.tickets.ToString(), page.text);
            Tutorial.Begin(s3);
            Assert.IsFalse(Tutorial.PageOpen(s3, page), "chưa ra đảo: trang Đấu trường chưa mở");
            Arena.Of(s3).intro = true;
            Assert.IsTrue(Tutorial.PageOpen(s3, page));
        }

        [Test]
        public void BanLuu_DocGhi()
        {
            var s = Save();
            double t = At(2026, 12, 2);
            Play(s, t, true);
            var st = Arena.Of(s);
            st.bought["evo"] = 1;
            SaveCodec.Read(SaveCodec.Write(s), D, out var s2);
            var b = s2.arena;
            Assert.IsNotNull(b);
            Assert.AreEqual(st.pts, b.pts);
            Assert.AreEqual(st.coins, b.coins);
            Assert.AreEqual(st.season, b.season);
            Assert.AreEqual(st.fights, b.fights);
            Assert.AreEqual(1, b.bought["evo"]);
            Assert.AreEqual(st.streak, b.streak);
            Assert.IsFalse(s2.extra.ContainsKey("arena"));
            // cờ hướng dẫn đảo (ArenaGuide) đọc ghi được; bản lưu chưa có khoá "guide" thì rỗng
            st.guide.Add("dt_port");
            st.guide.Add("dt_enter");
            SaveCodec.Read(SaveCodec.Write(s), D, out var s3);
            CollectionAssert.AreEquivalent(new[] { "dt_port", "dt_enter" }, s3.arena.guide);
            var w = st.Write();
            w.Remove("guide");
            Assert.AreEqual(0, ArenaState.Read(w).guide.Count);
            // đối thủ đọc ghi được (kèm cấp)
            var f = Arena.Match(s, D, t);
            var f2 = ArenaFoe.Read(f.Write());
            Assert.AreEqual(f.level, f2.level);
            Assert.AreEqual(f.team.Count, f2.team.Count);
        }
    }
}

// Cây bi so với bản web (golden trees.json): mở theo tiến độ, ra đều, đầy thì ngừng, hái giữ phần lẻ, hái ×2, lùi giờ máy,
// tua, Thẻ Phiêu Lưu (×1,5 tốc độ và sức chứa); thêm các tình huống ví dụ và lưu rồi đọc lại. Túi bi (BallBag, 2026-11-27): đầy thì không hái,
// gần đầy hái tới trần, quà cộng vượt trần.
using NUnit.Framework;
using PokiClash.Core;

namespace PokiClash.Tests
{
    public class TreesTests
    {
        const double H = 3600000;

        [Test]
        public void ChayLaiTungBuoc_KhopBanWeb()
        {
            var d = TestData.Load();
            // golden chụp ở bản web với cây 5 bi mỗi giờ, chứa 50, cây sau ở cấp 30/50/80/110: chạy cơ chế trên đúng số đó
            // (balance.json đổi số 2026-11-24), xong trả lại
            var keep = d.Cfg.trees;
            d.Cfg.trees = new TreesConfig { perHour = 5, cap = 50, unlockLevels = new System.Collections.Generic.List<int> { 30, 50, 80, 110 } };
            try
            {
                Replay(d);
            }
            finally
            {
                d.Cfg.trees = keep;
            }
        }

        static void Replay(GameData d)
        {
            var g = J.Obj(MiniJson.Parse(TestData.Read("Golden/trees.json")));
            double t0 = J.Num(g, "t0");
            var s = SaveData.New(d, 0);
            OpenHome(s, d); // cây bi mở cùng Nhà (2026-11-23); bản web chưa có Nhà
            int i = 0;
            foreach (var x in J.Arr(g, "steps"))
            {
                var o = J.Obj(x);
                string op = J.Str(o, "op"), at = $"bước {i++} ({op})";
                double t = t0 + J.Num(o, "h") * H;
                var arg = J.Get(o, "arg");
                var want = J.Get(o, "r");
                switch (op)
                {
                    case "tick": Assert.AreEqual(want, Trees.Tick(s, d.Cfg, t), at); break;
                    case "stock": Assert.AreEqual((double)want, Trees.Stock(s, d.Cfg, t), at); break;
                    case "harvest": Assert.AreEqual((double)want, Trees.Harvest(s, d.Cfg, t), at); break;
                    case "harvest2": Assert.AreEqual((double)want, Trees.Harvest(s, d.Cfg, t, 2), at); break;
                    case "travel": Trees.Travel(s, (double)arg * H); break;
                    case "zone":
                        if ((string)arg == "clear1") s.zones[(int)Elem.Thuy] = 1;
                        else s.zones[(int)Keys.ToElem((string)arg)] = Islands.Size(Keys.ToElem((string)arg));
                        break;
                    case "level": s.level = (int)(double)arg; break; // cây 2–5 mở theo cấp người chơi (đảo song song, 2026-11-05)
                    case "pass": Assert.AreEqual(want, AdGate.Buy(s, d.Cfg, "adventure_pass", t), at); break;
                }
                Assert.AreEqual(J.Int(o, "open"), Trees.Open(s, d.Cfg), at + " số cây mở");
                Assert.AreEqual(J.Num(o, "cap"), Trees.Cap(s, d.Cfg, t), at + " sức chứa");
                Assert.AreEqual(J.Int(o, "balls"), s.balls, at + " bi");
                var wt = J.Obj(o, "trees");
                if (wt == null)
                {
                    Assert.IsNull(s.trees, at);
                    continue;
                }
                Assert.AreEqual(J.Num(wt, "lastTick"), s.trees.lastTick, at + " lastTick");
                var ws = J.Arr(wt, "stock");
                Assert.AreEqual(ws.Count, s.trees.stock.Count, at + " số cây");
                for (int k = 0; k < ws.Count; k++) Assert.AreEqual((double)ws[k], s.trees.stock[k], 1e-9, at + " cây " + k);
            }
        }

        [Test]
        public void ViDu_Day10Gio_DayThiNgung_LuuDocLai()
        {
            var d = TestData.Load();
            var s = SaveData.New(d, 0);
            OpenHome(s, d);
            Assert.AreEqual(0, Trees.Open(s, d.Cfg), "chưa qua ải nào: chưa có cây");
            s.zones[(int)Elem.Thuy] = 1;
            s.level = d.Cfg.trees.unlockLevels[1];
            Assert.AreEqual(3, Trees.Open(s, d.Cfg), "qua ải 1, đủ cấp mở cây 3: 3 cây");
            // số theo balance.json (2026-11-24: 4 bi mỗi giờ, chứa đủ 24 giờ)
            double rate = d.Cfg.trees.perHour, cap = d.Cfg.trees.cap, full = cap / rate;
            Assert.Less(5 * rate, cap, "5 giờ chưa đầy");
            Trees.Tick(s, d.Cfg, 0);
            Assert.AreEqual(3 * (int)(5 * rate), Trees.Stock(s, d.Cfg, 5 * H), "5 giờ: 5 lần tốc độ mỗi cây");
            Assert.AreEqual(3 * (int)cap, Trees.Stock(s, d.Cfg, full * H), "đủ giờ: đầy");
            Assert.AreEqual(3 * (int)cap, Trees.Stock(s, d.Cfg, (full + 20) * H), "đầy thì ngừng");
            Assert.IsTrue(Trees.Full(s, d.Cfg, (full + 20) * H));
            Assert.IsFalse(Trees.Tick(s, d.Cfg, (full + 10) * H), "lùi giờ máy");
            Assert.AreEqual(LoadStatus.Ok, SaveCodec.Read(SaveCodec.Write(s), d, out var back));
            Assert.AreEqual(s.trees.lastTick, back.trees.lastTick);
            CollectionAssert.AreEqual(s.trees.stock, back.trees.stock);
            Assert.AreEqual(3 * (int)cap, Trees.Harvest(back, d.Cfg, (full + 10) * H));
            Assert.AreEqual(0, Trees.Stock(back, d.Cfg, (full + 10) * H));
        }

        [Test]
        public void TuiBi_DayThiKhongHai_GanDayHaiToiTran_QuaVuotTran()
        {
            var d = TestData.Load();
            var s = SaveData.New(d, 0);
            s.zones[(int)Elem.Thuy] = 1;
            OpenHome(s, d);
            s.level = 1;
            Assert.AreEqual(1, Trees.Open(s, d.Cfg));
            Assert.AreEqual(d.Cfg.trees.ballCap, BallBag.Cap(s, d.Cfg, 0), "một cây: túi gốc");
            s.level = d.Cfg.trees.unlockLevels[1];
            Assert.AreEqual(d.Cfg.trees.ballCap + 2 * d.Cfg.trees.ballCapPerTree, BallBag.Cap(s, d.Cfg, 0), "ba cây: túi gốc + 2 nấc");
            int cap = BallBag.Cap(s, d.Cfg, 0);
            double full = d.Cfg.trees.cap / d.Cfg.trees.perHour;
            Trees.Tick(s, d.Cfg, 0);
            int stock = Trees.Stock(s, d.Cfg, full * H);
            Assert.Greater(stock, 20);

            // túi đầy: không hái được, bi nằm nguyên trên cây
            s.balls = cap;
            Assert.IsTrue(BallBag.Full(s, d.Cfg, full * H));
            Assert.AreEqual(0, Trees.Harvest(s, d.Cfg, full * H));
            Assert.AreEqual(stock, Trees.Stock(s, d.Cfg, full * H));

            // còn 10 chỗ: hái đúng 10, phần còn lại nằm trên cây; Hái ×2 chỉ lấy 5 (×2 = 10)
            s.balls = cap - 10;
            Assert.AreEqual(10, Trees.Harvest(s, d.Cfg, full * H));
            Assert.AreEqual(cap, s.balls);
            Assert.AreEqual(stock - 10, Trees.Stock(s, d.Cfg, full * H));
            s.balls = cap - 10;
            Assert.AreEqual(10, Trees.Harvest(s, d.Cfg, full * H, 2));
            Assert.AreEqual(stock - 15, Trees.Stock(s, d.Cfg, full * H));

            // quà / rương / gói nạp không qua túi: cộng vượt trần, rồi cây vẫn không hái được
            var got = Shop.Grant(s, d, new System.Collections.Generic.List<ShopItem> { new ShopItem { k = "balls", n = 500 } }, full * H, new Rng(1));
            Assert.AreEqual(cap + 500, s.balls, "quà cộng vượt trần");
            Assert.AreEqual(0, BallBag.Room(s, d.Cfg, full * H));
            Assert.AreEqual(0, Trees.Harvest(s, d.Cfg, full * H));
        }

        [Test]
        public void CayBi_MoCungNha()
        {
            var d = TestData.Load();
            var s = SaveData.New(d, 0);
            s.zones[(int)Elem.Thuy] = 1;
            Assert.AreEqual(0, Trees.Open(s, d.Cfg), "qua ải 1 mà chưa mở Nhà: chưa có cây (cây bi ở trong Nhà)");
            OpenHome(s, d);
            Assert.AreEqual(1, Trees.Open(s, d.Cfg), "mở Nhà: có cây đầu");
        }

        // cây bi mở cùng Nhà (2026-11-23): cho bản lưu đủ tướng để mở Nhà (Farm.Open)
        // nhắc về Nhà (2026-12-01): túi còn chỗ mà cây đã đầy (ngừng ra bi) thì nhắc; túi đầy, cây chưa đầy, chưa xong hướng dẫn thì không
        [Test]
        public void TuiBi_NhacVeNha_KhiCayDayMaTuiConCho()
        {
            var d = TestData.Load();
            var s = SaveData.New(d, 0);
            s.zones[(int)Elem.Thuy] = 1;
            OpenHome(s, d);
            Tutorial.Skip(s);
            s.level = 1;
            double full = d.Cfg.trees.cap / d.Cfg.trees.perHour;
            Trees.Tick(s, d.Cfg, 0);
            double half = full / 2 * H;
            Assert.IsFalse(BallBag.Stopped(s, d, half), "cây chưa đầy: còn đang ra bi");
            Assert.IsFalse(BallBag.Remind(s, d, half));
            Assert.Greater(BallBag.Waiting(s, d, half), 0);

            double at = (full + 1) * H;
            Assert.IsTrue(Trees.Full(s, d.Cfg, at));
            Assert.IsTrue(BallBag.Stopped(s, d, at));
            Assert.IsTrue(BallBag.Remind(s, d, at), "cây đầy, túi trống: nhắc");
            Assert.AreEqual(Trees.Stock(s, d.Cfg, at), BallBag.Waiting(s, d, at), "chưa có công trình ra bi: bi chờ là bi trên cây");

            s.balls = BallBag.Cap(s, d.Cfg, at);
            Assert.IsFalse(BallBag.Remind(s, d, at), "túi đầy: chưa nhắc (phải thả bi trước)");
            s.balls = 0;
            Trees.Harvest(s, d.Cfg, at);
            Assert.IsFalse(BallBag.Remind(s, d, at), "hái rồi: thôi nhắc");

            var n = SaveData.New(d, 0);
            Tutorial.Begin(n); // người mới (bản lưu không cờ coi như bản cũ đã xong hướng dẫn)
            n.zones[(int)Elem.Thuy] = 1;
            OpenHome(n, d);
            Trees.Tick(n, d.Cfg, 0);
            Assert.IsFalse(BallBag.Remind(n, d, at), "chưa xong hướng dẫn: không nhắc");
        }

        internal static void OpenHome(SaveData s, GameData d)
        {
            foreach (var h in d.Heroes)
            {
                if (Home.Open(s, d.Cfg)) break;
                s.Hero(h.id).owned = true;
            }
        }
    }
}

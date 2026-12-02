// Hồ sơ người chơi (Core/Profile.cs, 2026-12-02): lọc tên, banner mở theo số ải đảo / mốc Máy Bi / quà khởi đầu / mua, tướng yêu thích, ghi / đọc bản lưu.
using NUnit.Framework;
using PokiClash.Core;

namespace PokiClash.Tests
{
    public class ProfileTests
    {
        [Test]
        public void LocTen()
        {
            Assert.IsNull(Profile.CleanName(null));
            Assert.IsNull(Profile.CleanName("   "));
            Assert.AreEqual("Ti Tach", Profile.CleanName("  Ti   Tach "));
            var tag = Profile.CleanName("<b>bold</b>");
            Assert.IsFalse(tag.Contains("<") || tag.Contains(">"), "không giữ thẻ rich text: " + tag);
            Assert.AreEqual(Profile.NameMax, Profile.CleanName(new string('a', 40)).Length);
            Assert.IsFalse(Profile.CleanName("a\nb\tc").Contains("\n"));
        }

        [Test]
        public void BannerMoTheoAiDao()
        {
            var d = TestData.Load();
            var s = SaveData.New(d, 0);
            Assert.AreEqual("ban_do", Profile.Current(s).id, "mới chơi: banner mặc định");
            int Bg() { int n = 0; foreach (var b in Profile.Layer(BannerLayer.Bg)) if (b.gift == null && Profile.Owned(s, b)) n++; return n; } // banner mở theo ải (quà khởi đầu tính riêng)
            Assert.AreEqual(1, Bg());
            Assert.IsFalse(Profile.SetBanner(s, "thuy"), "chưa qua ải đảo Thủy: không chọn được");
            s.zones[(int)Elem.Thuy] = Profile.BannerStages;
            Assert.IsTrue(Profile.SetBanner(s, "thuy"));
            Assert.AreEqual("thuy", Profile.Current(s).id);
            Assert.AreEqual(2, Bg(), "qua 10 ải đảo Thủy: mở Biển Xanh (banner động Tí Tách là quà khởi đầu, không mở theo ải)");
            Assert.IsFalse(Profile.SetBanner(s, "khong_co"));
        }

        [Test]
        public void BannerDongLuotSong_QuaKhoiDau()
        {
            var d = TestData.Load();
            var b = Profile.Banner("luot_song");
            Assert.IsNotNull(b);
            Assert.AreEqual(BannerLayer.Bg, b.layer, "banner riêng (lớp nền), không phối tiền cảnh");
            Assert.AreEqual("luot_song", b.atomik);
            Assert.AreEqual("ti_tach", b.gift);
            var other = SaveData.New(d, 0, "su_tu_lua");
            Assert.IsFalse(Profile.SetBanner(other, "luot_song"), "khởi đầu tướng khác: không có banner Tí Tách");
            other.zones[(int)Elem.Thuy] = Profile.BannerStages;
            Assert.IsFalse(Profile.Owned(other, b), "qua ải đảo Thủy cũng không mở (quà khởi đầu)");
            var s = SaveData.New(d, 0, "ti_tach");
            Assert.IsTrue(Profile.SetBanner(s, "luot_song"), "khởi đầu Tí Tách: có ngay");
            Assert.AreEqual("luot_song", Profile.Current(s).id);
            Assert.IsNull(Profile.CurrentFg(s), "không có tiền cảnh");
            Assert.AreEqual(LoadStatus.Ok, SaveCodec.Read(SaveCodec.Write(s), d, out var r));
            Assert.AreEqual("luot_song", r.profile.banner);
        }

        // mốc quà Máy Bi tặng banner tĩnh (người dùng 2026-12-02): banner thay quà ở đúng mốc, nhận rồi thì mốc sau là quà thường
        [Test]
        public void BannerMayBi_ThayQuaMoc()
        {
            var d = TestData.Load();
            var cfg = d.Cfg;
            var s = SaveData.New(d, 0);
            s.legendDone = true;
            var may = Profile.Banner("may_bi");
            Assert.Greater(may.machine, 1);
            Assert.IsFalse(Profile.Owned(s, may), "chưa tới mốc: chưa có");
            s.giftTier = may.machine - 2;
            Assert.IsFalse(Pachinko.GiftNow(s, cfg) is BannerGiftStep, "mốc trước: quà thường");
            Assert.IsTrue(Pachinko.GiftAt(s, cfg, 1) is BannerGiftStep, "mốc kế là banner");
            s.giftTier = may.machine - 1;
            var g = Pachinko.GiftNow(s, cfg);
            Assert.IsTrue(g is BannerGiftStep b && b.banner == "may_bi");
            Assert.AreEqual(cfg.gifts[s.giftTier % cfg.gifts.Count].n, g.n, "số bi như mốc gốc");
            var got = Pachinko.GiftAdd(s, d, g.n);
            Assert.AreEqual(1, got.Count);
            Assert.AreEqual(RewardKind.Banner, got[0].k);
            Assert.AreEqual("may_bi", got[0].id);
            Assert.IsTrue(Profile.Owned(s, may));
            Assert.IsFalse(Pachinko.GiftNow(s, cfg) is BannerGiftStep, "nhận rồi: mốc sau là quà thường");
            Assert.IsTrue(Profile.SetBanner(s, "may_bi"));
            Assert.AreEqual(LoadStatus.Ok, SaveCodec.Read(SaveCodec.Write(s), d, out var r));
            Assert.IsTrue(Profile.Owned(r, may), "ghi / đọc giữ banner đã nhận");
            Assert.AreEqual("may_bi", Profile.Current(r).id);
        }

        // bản lưu cũ đã qua các mốc banner: nhận lần lượt ở các mốc kế tiếp, mỗi mốc một banner
        [Test]
        public void BannerMayBi_BanLuuCuQuaMoc()
        {
            var d = TestData.Load();
            var s = SaveData.New(d, 0);
            s.legendDone = true;
            s.giftTier = 999;
            var left = Profile.MachineLeft(s);
            Assert.GreaterOrEqual(left.Count, 2);
            for (int i = 0; i < left.Count; i++)
                Assert.AreEqual(left[i].id, (Pachinko.GiftAt(s, d.Cfg, i) as BannerGiftStep)?.banner, $"mốc kế {i}");
            Assert.IsFalse(Pachinko.GiftAt(s, d.Cfg, left.Count) is BannerGiftStep, "hết banner: quà thường");
        }

        // banner động của 5 tướng khởi đầu: tướng chọn lúc FTUE có sẵn, 4 cái kia mua ở cửa hàng (gói banner_<mã>, ~3 USD, mua một lần)
        [Test]
        public void BannerDong_QuaKhoiDauVaMua()
        {
            var d = TestData.Load();
            Assert.AreEqual(5, d.Starters.Count);
            foreach (var id in d.Starters)
            {
                var b = Profile.GiftOf(id);
                Assert.IsNotNull(b, "tướng khởi đầu " + id + " có banner động");
                Assert.IsTrue(b.sold && b.animated && b.atomik == b.id, b.id);
                var pk = d.Cfg.shop.Pack(Profile.PackId(b));
                Assert.IsNotNull(pk, "gói " + Profile.PackId(b));
                Assert.AreEqual("banner", pk.kind);
                Assert.That(pk.price, Is.InRange(2.5, 3.5));
            }
            var s = SaveData.New(d, 0, "ti_tach");
            Assert.IsTrue(Profile.Owned(s, Profile.Banner("luot_song")), "quà khởi đầu");
            Assert.IsFalse(Shop.CanBuy(s, d, d.Cfg.shop.Pack("banner_luot_song"), 0), "đã có thì không bán");
            var other = Profile.GiftOf("su_tu_lua");
            Assert.IsFalse(Profile.Owned(s, other));
            Assert.IsFalse(Profile.SetBanner(s, other.id));
            var got = Shop.BuyPack(s, d, Profile.PackId(other), 0, new Rng(1));
            Assert.IsNotNull(got);
            Assert.AreEqual(RewardKind.Banner, got[0].k);
            Assert.IsTrue(Profile.Owned(s, other));
            Assert.IsTrue(Profile.SetBanner(s, other.id));
            Assert.IsFalse(Shop.CanBuy(s, d, d.Cfg.shop.Pack(Profile.PackId(other)), 0), "mua một lần");
            Assert.AreEqual(LoadStatus.Ok, SaveCodec.Read(SaveCodec.Write(s), d, out var r));
            Assert.IsTrue(Profile.Owned(r, other), "ghi / đọc giữ banner đã mua");
            Assert.AreEqual(Profile.Banners[0], Profile.Current(SaveData.New(d, 0, "bo_cap")), "mới chơi: banner tĩnh mặc định");
        }

        [Test]
        public void TuongYeuThich_LuiVeDongHanh()
        {
            var d = TestData.Load();
            var s = SaveData.New(d, 0);
            Assert.AreEqual(s.starter, Profile.Fav(s, d));
            string other = null;
            foreach (var h in d.Heroes)
                if (h.id != s.starter) { other = h.id; break; }
            Profile.SetFav(s, other); // chưa có tướng đó: bỏ qua
            Assert.AreEqual(s.starter, Profile.Fav(s, d));
            s.Hero(other).owned = true;
            Profile.SetFav(s, other);
            Assert.AreEqual(other, Profile.Fav(s, d));
        }

        [Test]
        public void GhiDocBanLuu()
        {
            var d = TestData.Load();
            var s = SaveData.New(d, 0);
            Assert.IsFalse(SaveCodec.Write(s).Contains("\"profile\""), "chưa đụng hồ sơ: không ghi khoá");
            Profile.SetName(s, "Nhà Mạo Hiểm");
            s.zones[(int)Elem.Hoa] = 70;
            Profile.SetBanner(s, "hoa");
            Assert.AreEqual(LoadStatus.Ok, SaveCodec.Read(SaveCodec.Write(s), d, out var r));
            Assert.AreEqual("Nhà Mạo Hiểm", r.profile.name);
            Assert.AreEqual("hoa", r.profile.banner);
            Assert.AreEqual("hoa", Profile.Current(r).id);
        }
    }
}

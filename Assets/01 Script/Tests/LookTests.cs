// Dạng hiển thị (người dùng dặn 2026-11-30): tướng đã tiến hóa vẫn hiện hình bậc trước nếu người chơi chọn (StarTier.ShowStar,
// Progress.SetLook, HeroProg.look). Chỉ đổi phần vẽ: chỉ số, sao, bậc giữ nguyên; bậc chưa tới không chọn được; tiến hóa thì về hình mới.
using System.Linq;
using NUnit.Framework;
using PokiClash.Core;

namespace PokiClash.Tests
{
    public class LookTests
    {
        // tướng có ít nhất 3 bậc (3 hình), không thì 2 bậc
        static HeroDef Multi(GameData d) =>
            d.Heroes.Where(h => !h.minion && StarTier.Tiers(h) >= 2).OrderByDescending(h => StarTier.Tiers(h)).First();

        [Test]
        public void ChonDangCu_ChiDoiHinh_KhongDoiChiSo()
        {
            var d = TestData.Load();
            var cfg = d.Cfg;
            var h = Multi(d);
            int tiers = StarTier.Tiers(h);
            var s = SaveData.New(d, 0, h.id);
            var p = s.Hero(h.id);
            Assert.IsTrue(p.owned);
            p.star = StarTier.TierStartStar(cfg, h, tiers - 1) + 1; // bậc cuối, đã qua sao đầu bậc
            int top = tiers - 1;
            Assert.AreEqual(p.star, StarTier.ShowStar(cfg, h, p), "chưa chọn: vẽ theo sao");
            Assert.AreEqual(top, StarTier.ShownTier(cfg, h, p));
            var before = HeroStats.Power(cfg, h, Teams.MemberOf(s, h.id, d));

            Assert.IsTrue(Progress.SetLook(s, d, h.id, 0));
            Assert.AreEqual(1, p.look);
            Assert.AreEqual(0, StarTier.ShownTier(cfg, h, p));
            Assert.AreEqual(h.forms[0].aola, cfg.FormOf(h, StarTier.ShowStar(cfg, h, p)).aola, "hiện hình dạng 1");
            Assert.AreEqual(top, StarTier.TierOf(cfg, h, p.star), "bậc thật không đổi");
            var m = Teams.MemberOf(s, h.id, d);
            Assert.AreEqual(p.star, m.star, "sao trận theo sao thật");
            Assert.AreEqual(StarTier.ShowStar(cfg, h, p), m.look, "sao để vẽ trong trận");
            Assert.AreEqual(before, HeroStats.Power(cfg, h, m), "lực chiến giữ nguyên");

            // chọn lại bậc đang ở là về mặc định
            Assert.IsTrue(Progress.SetLook(s, d, h.id, top));
            Assert.AreEqual(0, p.look);
            Assert.AreEqual(0, Teams.MemberOf(s, h.id, d).look);
        }

        [Test]
        public void BacChuaToi_KhongChonDuoc_TienHoaVeHinhMoi()
        {
            var d = TestData.Load();
            var cfg = d.Cfg;
            var h = Multi(d);
            var s = SaveData.New(d, 0, h.id);
            var p = s.Hero(h.id);
            p.star = StarTier.TierStartStar(cfg, h, 1); // bậc 2
            Assert.IsFalse(Progress.SetLook(s, d, h.id, 2), "bậc chưa tới");
            Assert.IsFalse(Progress.SetLook(s, d, "khong_co", 0));
            Assert.IsTrue(Progress.SetLook(s, d, h.id, 0));
            // look cũ cao hơn bậc đang ở (hạ sao bằng hack): coi như theo sao
            p.look = 3;
            Assert.AreEqual(p.star, StarTier.ShowStar(cfg, h, p));
            // tiến hóa: về hình mới
            p.look = 1;
            p.star = StarTier.TierStartStar(cfg, h, 2) - 1;
            if (StarTier.Tiers(h) >= 3)
            {
                Assert.IsTrue(StarTier.AtGate(cfg, h, p.star), "sao cuối bậc 2 là mốc tiến hóa");
                s.level = 200;
                s.evoStones = 9999;
                Assert.IsTrue(Progress.Evolve(s, d, h.id));
                Assert.AreEqual(0, p.look, "tiến hóa xoá dạng đã chọn");
            }
        }

        [Test]
        public void BanLuu_GhiDocDangHienThi_ChuaChonThiKhongGhi()
        {
            var d = TestData.Load();
            var cfg = d.Cfg;
            var h = Multi(d);
            var s = SaveData.New(d, 0, h.id);
            Assert.IsFalse(SaveCodec.Write(s).Contains("\"look\""), "chưa chọn: bản lưu không có trường look");
            s.Hero(h.id).star = StarTier.TierStartStar(cfg, h, 1);
            Assert.IsTrue(Progress.SetLook(s, d, h.id, 0));
            var json = SaveCodec.Write(s);
            Assert.AreNotEqual(LoadStatus.Corrupt, SaveCodec.Read(json, d, out var r));
            Assert.AreEqual(1, r.Hero(h.id).look);
            Assert.AreEqual(0, StarTier.ShownTier(cfg, h, r.Hero(h.id)));
        }
    }
}

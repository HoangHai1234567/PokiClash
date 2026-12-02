// Hồ sơ người chơi (người dùng 2026-12-02, gửi ảnh sảnh Clash Royale: "chỗ ô level tôi muốn làm như clash royale bây giờ kiểu banner có
// hình động hoặc banner tĩnh (hình động thì bắt người chơi mua nhưng làm sau), bạn cứ làm tạm 1 vài banner tĩnh trước. Click vào hiện ra
// profile, tướng yêu thích, đảo chinh phục tới đâu, cúp,..."). Tên người chơi, banner đang dùng, tướng yêu thích; danh mục banner và điều
// kiện mở. Banner động (bán ở cửa hàng) thêm sau: BannerDef.shop.
// Ảnh banner: Assets/03 Art/PlayerBanners/Resources/PlayerBanners/<id>.png (960 x 300, ArtGen/Hud/sanh_v4); App vẽ ở ô banner thanh sảnh
// (TopBars) và đầu màn hồ sơ (ProfileDialog) qua BannerView.
// Hai lớp như Clash Royale (mổ APK 2026-12-02, D:\Ripper\ClashRoyale\BAO_CAO.md; người dùng: "ok làm như họ", "banner động nên lấy luôn
// các tướng"): NỀN (cảnh, Layer.Bg) + TIỀN CẢNH (Layer.Fg) là một TƯỚNG đứng động bằng rig của chính tướng đó, nhô khỏi dải nền; chọn
// riêng từng lớp. Banner động: nền có lớp hiệu ứng chạy trên ảnh (animated), tiền cảnh tướng diễn clip ra sân (mở đầu) rồi đứng (lặp).
// Nguồn banner (người dùng 2026-12-02: "thêm các mốc trong máy pachinko cho người chơi thu thập 1 vài banner tĩnh và thêm chỗ mua iap các
// banner động trong shop ..., bán banner động của 4 con đầu tiên giá khoảng 3 đô, ở ftue người chơi chọn tướng nào thì được tặng banner
// tướng đó. Cho người chơi 1 banner tĩnh default ban đầu"):
// - mặc định: Bản Đồ (Banners[0]), ai cũng có từ đầu;
// - đảo: qua BannerStages ải của đảo đó;
// - mốc quà Máy Bi (BannerDef.machine): banner thay quà ở mốc đó (Pachinko.GiftAt), nhận rồi ghi vào ProfileState.got;
// - banner động của 5 tướng khởi đầu: tướng chọn lúc FTUE có sẵn (gift), 4 cái kia bán ở cửa hàng (sold: gói "banner_<id>" trong
//   shop.packs của balance.json, 2,99 USD), mua rồi ghi vào got.
using System.Collections.Generic;
using System.Linq;

namespace PokiClash.Core
{
    public enum BannerLayer { Bg, Fg }

    // một banner: id, tên (tiếng Việt, App dịch qua Loc), lớp; nền: hệ của đảo cần qua (null: có sẵn), số ải đảo đó cần qua; tiền cảnh:
    // tướng đứng trên banner (mở khi đã có tướng đó)
    public sealed class BannerDef
    {
        public string id, name;
        public BannerLayer layer;
        public Elem? elem;
        public int need;
        public string hero; // tiền cảnh: id tướng (mở khi có tướng đó; không có art thì vẽ bằng rig dạng hiển thị của người chơi)
        public string art; // tiền cảnh vẽ riêng: ảnh PlayerBanners/<art> phủ cùng khung với nền, chuyển động theo motion
        public string motion; // kiểu chuyển động của tiền cảnh vẽ (BannerView): "luot" = lướt sóng
        public string atomik; // banner động dựng bằng AtomSpine: rig PlayerBanners/<atomik>.bytes (bản .atomik), clip "intro" rồi "loop"
        public bool animated; // nền có lớp hiệu ứng động / tiền cảnh là tướng động
        // bán ở cửa hàng (gói PackId trong shop.packs): không tự mở theo đảo; có khi mua (hoặc là quà khởi đầu của mình)
        public bool sold;
        // mốc quà Máy Bi thứ mấy (đếm từ mốc quà đầu sau mốc Huyền thoại, = Pachinko giftTier + 1) thì banner thay quà mốc đó; 0: không phải
        public int machine;
        // quà tướng khởi đầu (người dùng 2026-12-02: "người chơi khi vào game chọn tướng nào khởi đầu sẽ được tặng 1 banner của tướng
        // đó"; banner tướng về sau bán IAP): id tướng khởi đầu, có banner khi save.starter là tướng đó
        public string gift;
    }

    public sealed class ProfileState
    {
        public string name; // null / rỗng: tên mặc định (App ghi "Nhà thám hiểm" theo ngôn ngữ)
        public string banner; // id banner đang dùng; null: banner mặc định
        public string fav; // tướng yêu thích; null: tướng mạnh nhất đang có
        public string fg; // tiền cảnh banner đang dùng (id BannerDef lớp Fg); null: không có tướng
        public List<string> got = new List<string>(); // banner đã nhận ở mốc Máy Bi hoặc đã mua

        public static ProfileState Read(Dictionary<string, object> o)
        {
            if (o == null) return null;
            var st = new ProfileState { name = J.Str(o, "name"), banner = J.Str(o, "banner"), fav = J.Str(o, "fav"), fg = J.Str(o, "fg") };
            foreach (var x in J.Arr(o, "got"))
                if (x is string id && !st.got.Contains(id)) st.got.Add(id);
            return st;
        }

        public Dictionary<string, object> Write()
        {
            var o = new Dictionary<string, object>();
            if (!string.IsNullOrEmpty(name)) o["name"] = name;
            if (!string.IsNullOrEmpty(banner)) o["banner"] = banner;
            if (!string.IsNullOrEmpty(fav)) o["fav"] = fav;
            if (!string.IsNullOrEmpty(fg)) o["fg"] = fg;
            if (got.Count > 0) o["got"] = new List<object>(got);
            return o;
        }
    }

    public static class Profile
    {
        public const int NameMax = 16;
        // banner hệ mở khi qua chừng này ải của đảo đó (tới mini boss đầu, người mới cũng sớm có banner để chọn)
        public const int BannerStages = 10;

        public static readonly BannerDef[] Banners =
        {
            new BannerDef { id = "ban_do", name = "Bản Đồ" },
            new BannerDef { id = "thuy", name = "Biển Xanh", elem = Elem.Thuy, need = BannerStages, animated = true }, // bản thử nền động (hải âu, bọt, lấp lánh)
            new BannerDef { id = "hoa", name = "Núi Lửa", elem = Elem.Hoa, need = BannerStages },
            new BannerDef { id = "moc", name = "Rừng Già", elem = Elem.Moc, need = BannerStages },
            new BannerDef { id = "kim", name = "Xưởng Máy", elem = Elem.Kim, need = BannerStages },
            new BannerDef { id = "tho", name = "Hẻm Đá", elem = Elem.Tho, need = BannerStages },
            // banner động "Tí Tách lướt sóng" (concept A người dùng chọn 2026-12-02): MỘT banner riêng, không phối nền / tiền cảnh (người dùng:
            // "để tí tách lướt sóng là 1 khung riêng, không mix"), rig AtomSpine (.atomik: sóng cuộn bằng lưới, thạch Tí Tách nén giãn, giọt nước
            // bắn) ArtGen/Hud/sanh_v4/atom; ảnh tĩnh PlayerBanners/luot_song.png cho ô chọn
            new BannerDef { id = "luot_song", name = "Tí Tách lướt sóng", gift = "ti_tach", animated = true, atomik = "luot_song", sold = true },
            // banner động của 4 tướng khởi đầu còn lại (phiên làm rig đặt id theo cảnh như luot_song; ảnh tĩnh PlayerBanners/<id>.png + rig
            // <id>.bytes): App chỉ hiện khi đã có ảnh (BannerArt.Ready)
            new BannerDef { id = "mua_rong", name = "Tiểu Quỷ múa rồng", gift = "su_tu_lua", animated = true, atomik = "mua_rong", sold = true },
            new BannerDef { id = "trom_ngoc", name = "Thiết Tinh trộm ngọc", gift = "bo_cap", animated = true, atomik = "trom_ngoc", sold = true },
            new BannerDef { id = "cuoi_bo", name = "Cầu Gai cưỡi bọ", gift = "tien_la", animated = true, atomik = "cuoi_bo", sold = true },
            new BannerDef { id = "phi_bui", name = "Sọ Thạch phi nước đại", gift = "thach_nhan", animated = true, atomik = "phi_bui", sold = true },
            // banner tĩnh mốc quà Máy Bi (ArtGen/Hud/banner_may_bi). Một vòng mốc quà ~260 bi, người chơi vừa thả ~1.600 bi / ngày (GD_Claude/33):
            // mốc 15, 80, 250 rơi vào khoảng ngày 1, 3, 8
            new BannerDef { id = "may_bi", name = "Tháp Máy Bi", machine = 15 },
            new BannerDef { id = "mua_bi", name = "Mưa Bi Vàng", machine = 80 },
            new BannerDef { id = "dem_casino", name = "Đêm Casino", machine = 250 },
        };

        // mã gói bán banner trong shop.packs (balance.json)
        public static string PackId(BannerDef b) => "banner_" + b.id;

        public static IEnumerable<BannerDef> Layer(BannerLayer l) => Banners.Where(b => b.layer == l);

        public static ProfileState Of(SaveData s) => s.profile ?? (s.profile = new ProfileState());

        public static BannerDef Banner(string id) => Banners.FirstOrDefault(b => b.id == id);

        public static bool Owned(SaveData s, BannerDef b)
        {
            if (b == null) return false;
            if (Got(s, b.id)) return true;
            if (b.gift != null) return s.starter == b.gift;
            if (b.sold || b.machine > 0) return false;
            if (b.hero != null) return s.Hero(b.hero)?.owned == true;
            return b.elem == null || s.zones[(int)b.elem.Value] >= b.need;
        }

        // đã nhận ở mốc Máy Bi / đã mua (không tạo hồ sơ khi chưa có)
        public static bool Got(SaveData s, string id) => s.profile?.got != null && s.profile.got.Contains(id);

        // trao banner (mốc Máy Bi, mua); false: không có banner đó hoặc đã có
        public static bool Grant(SaveData s, string id)
        {
            var b = Banner(id);
            if (b == null || Owned(s, b)) return false;
            var st = Of(s);
            if (st.got == null) st.got = new List<string>();
            st.got.Add(id);
            return true;
        }

        // banner mốc Máy Bi chưa có, theo thứ tự mốc
        public static List<BannerDef> MachineLeft(SaveData s) => Banners.Where(b => b.machine > 0 && !Owned(s, b)).OrderBy(b => b.machine).ToList();

        // banner quà khởi đầu của một tướng (null: tướng đó không có)
        public static BannerDef GiftOf(string starter) => starter == null ? null : Banners.FirstOrDefault(b => b.gift == starter);

        // nền đang dùng: nền đã chọn nếu còn sở hữu, không thì nền mặc định
        public static BannerDef Current(SaveData s)
        {
            var b = Banner(s.profile?.banner);
            return Owned(s, b) && b.layer == BannerLayer.Bg ? b : Banners[0];
        }

        // tiền cảnh đang dùng (null: không có tướng)
        public static BannerDef CurrentFg(SaveData s)
        {
            var b = Banner(s.profile?.fg);
            return Owned(s, b) && b.layer == BannerLayer.Fg ? b : null;
        }

        // chọn một lớp (nền hoặc tiền cảnh); id null: bỏ tiền cảnh
        public static bool SetBanner(SaveData s, string id)
        {
            if (id == null)
            {
                Of(s).fg = null;
                return true;
            }
            var b = Banner(id);
            if (!Owned(s, b)) return false;
            if (b.layer == BannerLayer.Fg) Of(s).fg = b.id;
            else Of(s).banner = b == Banners[0] ? null : b.id;
            return true;
        }

        public static int OwnedCount(SaveData s) => Banners.Count(b => Owned(s, b));

        // tên đã lọc: bỏ ký tự điều khiển, gộp khoảng trắng, cắt NameMax ký tự; rỗng = về tên mặc định (null)
        public static string CleanName(string raw)
        {
            if (raw == null) return null;
            var chars = raw.Where(c => !char.IsControl(c) && c != '<' && c != '>').ToArray(); // không cho thẻ rich text
            var t = string.Join(" ", new string(chars).Split(new[] { ' ', '\t' }, System.StringSplitOptions.RemoveEmptyEntries));
            if (t.Length > NameMax) t = t.Substring(0, NameMax).TrimEnd();
            return t.Length == 0 ? null : t;
        }

        public static void SetName(SaveData s, string raw) => Of(s).name = CleanName(raw);

        // tướng yêu thích: tướng đã chọn nếu còn có, không thì tướng đồng hành, không nữa thì tướng có đầu tiên
        public static string Fav(SaveData s, GameData d)
        {
            var f = s.profile?.fav;
            if (f != null && s.Hero(f)?.owned == true && d.Hero(f) != null) return f;
            if (s.starter != null && s.Hero(s.starter)?.owned == true) return s.starter;
            return d.Heroes.FirstOrDefault(h => s.Hero(h.id)?.owned == true)?.id;
        }

        public static void SetFav(SaveData s, string id)
        {
            if (id != null && s.Hero(id)?.owned == true) Of(s).fav = id;
        }

        // số đảo đã chinh phục (qua hết ải)
        public static int Conquered(SaveData s) => Enumerable.Range(0, 5).Count(i => Progress.ZoneDone(s, (Elem)i));

        // tổng bậc Đền Huy Hiệu của 5 hệ (mỗi hệ 0..10)
        public static int BadgeTiers(SaveData s) => s.badges.Sum(b => b.tier);
    }
}

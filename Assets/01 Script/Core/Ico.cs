// Icon trong chữ (người dùng 2026-12-05: "tất cả các phần thưởng đều phải thể hiện bằng icon, ví dụ +24 balls phải đổi thành +24 icon
// ball"; chọn phạm vi "thưởng + giá/cược"): thẻ <sprite> của TextMeshPro trỏ sprite asset IconChu (Assets/03 Art/Kit/Resources/Sprite
// Assets/IconChu.asset, TMP nạp theo tên qua Resources; dựng lại bằng menu "PokiClash/Prefab/Icon trong chữ (TMP)", Editor/IconChuMenu.cs).
// Dùng cho số lượng món hiện trên UI: thưởng nhận, giá, cược, số dư trong mini game, cửa hàng, máy bi, quà. Lời thoại dẫn truyện,
// hướng dẫn (Lão Mực, FTUE, ArenaGuide) và câu giải thích dài giữ chữ. Chuỗi dịch giữ chỗ điền: Loc.F("Bán cá được {0}", Ico.N(n, Ico.Ball)).
namespace PokiClash.Core
{
    public static class Ico
    {
        public const string Asset = "IconChu";

        // tên sprite trong IconChu (khớp IconChuMenu.Icons)
        public static string Of(string name) => "<sprite=\"" + Asset + "\" name=\"" + name + "\">";

        public static readonly string Ball = Of("bi");
        public static readonly string Exp = Of("exp");
        public static readonly string Shard = Of("manh");
        public static readonly string Stone = Of("da_tiem_nang"); // đá tiềm năng (Hang Tiềm Năng)
        public static readonly string Evo = Of("da_tien_hoa"); // đá tiến hóa (đá nhuộm tím như ô thưởng, RewardTile.EvoTint)
        public static readonly string Crystal = Of("da_tinh");
        public static readonly string Card = Of("the"); // bản sao thẻ
        public static readonly string Chest = Of("ruong");
        public static readonly string Coin = Of("xu"); // Xu Đấu Trường
        public static readonly string ArenaTicket = Of("ve_dau_truong");
        public static readonly string Trophy = Of("cup");
        public static readonly string Deco = Of("nha"); // món trang trí Nhà
        public static readonly string Bait = Of("moi");
        public static readonly string Wood = Of("go");
        public static readonly string Ore = Of("quang");
        public static readonly string Bread = Of("banh");
        public static readonly string Egg = Of("trung");
        public static readonly string Ticket = Of("ve"); // vé chọn tướng của cửa hàng

        // "24 [icon]"; "+24 [icon]"; "−24 [icon]" (dấu trừ thật như chữ cũ)
        public static string N(long n, string icon) => n + " " + icon;
        public static string Plus(long n, string icon) => "+" + n + " " + icon;
        public static string Minus(long n, string icon) => "−" + n + " " + icon;
        // số đã định dạng sẵn ("1.2k", "3/10")
        public static string N(string n, string icon) => n + " " + icon;

        // icon của một loại thưởng (Pachinko.Reward); null nếu loại không có icon riêng (tướng, banner, gói...)
        public static string Of(RewardKind k)
        {
            switch (k)
            {
                case RewardKind.Balls: return Ball;
                case RewardKind.Exp: return Exp;
                case RewardKind.Shards: return Shard;
                case RewardKind.Stones: return Stone;
                case RewardKind.EvoStones: return Evo;
                case RewardKind.Crystal: return Crystal;
                case RewardKind.Card: case RewardKind.LegendCopies: return Card;
                case RewardKind.Chest: case RewardKind.HeroChest: case RewardKind.GoldChest: return Chest;
                case RewardKind.Egg: return Egg;
                case RewardKind.Bait: return Bait;
                case RewardKind.Deco: return Deco;
                case RewardKind.Ticket: return Ticket;
                default: return null;
            }
        }

        // icon của thứ công trình Nhà / Nông trại làm ra (BuildingDef.output); null nếu không có (lò câu: "lần câu")
        public static string OfOutput(string output)
        {
            switch (output)
            {
                case "balls": return Ball;
                case "wood": return Wood;
                case "ore": return Ore;
                case "stones": return Stone;
                case "bread": return Bread;
                default: return null;
            }
        }

        // icon của khoá món Casino / Cửa hàng (CasinoItem.k, ShopItem.k); null nếu không có
        public static string OfItem(string k)
        {
            switch (k)
            {
                case "balls": return Ball;
                case "exp": return Exp;
                case "shards": return Shard;
                case "stones": return Stone;
                case "evo": return Evo;
                case "crystal": return Crystal;
                case "copies": return Card;
                case Casino.Bait: return Bait;
                case Shop.Egg: return Egg;
                case Shop.Ticket: case Shop.TicketWeek: return Ticket;
                case Shop.HeroChest: case Shop.GoldChest: return Chest;
                default: return null;
            }
        }
    }
}

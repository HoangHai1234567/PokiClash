// Túi bi (người dùng 2026-11-27: "cần phải giới hạn max số bóng 1 lúc người chơi có thể cầm ... Khi đang max bóng người chơi sẽ không thể nhận
// thêm từ cây từ home nữa nhưng nếu nhận từ các phần quà / mở rương hoặc iap thì vẫn nhận được"). Học Clash of Critters (trang cộng đồng,
// GD_Claude/26 mục 16): túi 420 bi, mốc trại "Kho Bi" +80 ba lần; cây 50 bi, đầy thì ngừng ra; dưới trần mới hái được cây; quà, sự kiện, thư,
// gói nạp cộng vượt trần.
// - Trần = (ballCap + ballCapPerTree × (số cây đã mở − 1)) × hệ số sức chứa cây (Thẻ Tuần, Thẻ Phiêu Lưu): 400 lúc mở Nhà, 800 khi đủ 5 cây.
// - Chỉ chặn nguồn tự sinh ở Nhà: cây bi (Trees.Harvest), công trình ra bi (Home.Collect), trang trại (Farm.Harvest). Hái tới đầy túi, phần
//   thừa nằm lại chỗ cũ (khác Critters: họ cho hái cả cây khi còn dưới trần, sinh mẹo xả về 419 rồi hái tràn).
// - Quà, rương, ải, sự kiện, quảng cáo, gói nạp không qua đây nên cộng vượt trần; đang vượt trần thì Room = 0.
// - Nhắc về Nhà (người dùng chọn 2026-12-01 sau giả lập 500 người: người chơi ít có chi tiền mất 30–40% bi nếu không quay lại hái sau khi
//   thả bi, 8% nếu quay lại): Remind = túi còn chỗ mà ở Nhà có chỗ đã đầy, đang ngừng ra bi (cây đầy, ô công trình ra bi chạm trần).
//   Màn máy bi hỏi "Về Nhà" lúc thoát, nút Nhà ở sảnh hiện chấm "!".
using System;
using System.Linq;

namespace PokiClash.Core
{
    public static class BallBag
    {
        // bi đang chờ hái ở Nhà: cây bi + công trình ra bi (+ trang trại của bản lưu cũ)
        public static int Waiting(SaveData s, GameData d, double now)
        {
            if (!Home.Open(s, d.Cfg)) return 0;
            int n = Trees.Stock(s, d.Cfg, now);
            if (s.home != null)
            {
                Home.Tick(s, d, now);
                n += s.home.buildings.Where(b => Home.Def(d.Cfg, b.def)?.output == "balls").Sum(b => Home.Stock(b));
            }
            if (s.farm != null) n += Farm.Stock(s, d, now);
            return n;
        }

        // ở Nhà có chỗ đã đầy nên đang ngừng ra bi: một cây đầy, hoặc một ô có tướng của công trình ra bi chạm trần
        public static bool Stopped(SaveData s, GameData d, double now)
        {
            if (!Home.Open(s, d.Cfg)) return false;
            if (Trees.Full(s, d.Cfg, now)) return true;
            if (s.home == null) return false;
            Home.Tick(s, d, now);
            foreach (var b in s.home.buildings)
            {
                var df = Home.Def(d.Cfg, b.def);
                if (df == null || df.kind != "prod" || df.output != "balls") continue;
                double capH = Home.CapHours(d.Cfg, df, b.level);
                foreach (var sl in b.slots)
                    if (sl.hero != null && sl.stock >= Home.Rate(s, d, sl.hero, b) * capH - 1e-9) return true;
            }
            return false;
        }

        // nên nhắc về Nhà hái: đã xong chuỗi hướng dẫn, túi còn chỗ, ở Nhà có chỗ đang ngừng ra bi vì đầy
        public static bool Remind(SaveData s, GameData d, double now) =>
            Tutorial.CoreDone(s) && Room(s, d.Cfg, now) > 0 && Stopped(s, d, now) && Waiting(s, d, now) > 0;

        public static int Cap(SaveData s, BalanceConfig cfg, double now)
        {
            int trees = Math.Max(1, Trees.Open(s, cfg));
            double c = (cfg.trees.ballCap + cfg.trees.ballCapPerTree * (trees - 1)) * Trees.CapMult(s, cfg, now);
            return (int)Math.Round(c);
        }

        // còn chứa thêm được bao nhiêu bi từ nguồn tự sinh
        public static int Room(SaveData s, BalanceConfig cfg, double now) => Math.Max(0, Cap(s, cfg, now) - s.balls);

        public static bool Full(SaveData s, BalanceConfig cfg, double now) => Room(s, cfg, now) <= 0;
    }
}

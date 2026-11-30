// Hướng dẫn Đảo Đấu Trường (FTUE, GD_Claude/40_DaoDauTruong_PvP.md mục 8; người dùng 2026-11-30: "làm ftue thật kĩ cho phần đấu trường").
// Người dẫn là gà trống MC Gà Cồ (người dẫn trận ở ban công sân đấu): ở sân đấu chính ông nói, màn khác ông trồi lên góc dưới màn
// (Guide.SayGa / SayGaAt / ForceGa). Theo nếp FTUE Nhà (2026-11-29): rải theo lúc gặp, mỗi lần một thứ; bước làm lần đầu thì ép chạm
// (vào Đấu trường, Tìm trận), lời giải thích là lời có khoanh, chạm đâu cũng qua.
//
// Thứ tự người chơi gặp:
// - sảnh: "Đảo Đấu Trường đã mở!" (Tutorial h_arena) rồi ép chạm nút Đấu trường (h_arena2, HubScene);
// - đảo, lần đầu: chào, khoanh Đấu trường (vé, cúp, xu), khoanh Sân tập (không mất gì), ép chạm Đấu trường (Port, EnterForce);
// - sân đấu, lần đầu: bảng điểm (bậc, cúp), vé, ép bấm Tìm trận (Lobby, SearchForce);
// - ghép trận đầu: dừng đếm 3-2-1, khoanh dòng cúp được / mất và lực chiến hai bảng tên (Stakes);
// - trận xếp hạng đầu: sau đồng xu nói luật đi trước, lượt đầu của bạn khoanh đồng hồ 30 giây (Coin, Timer; đồng hồ đứng khi lớp phủ chặn);
//   trận đầu đối thủ thấp hơn mình ít nhất Arena.FirstFoeGap cấp (Arena.FirstFight);
// - kết trận đầu: khoanh ô cúp, nói cúp và xu (Result);
// - về sân sau trận: thanh mốc thắng ngày (lần đầu), đổi đội khi thua (lần thua đầu) (AfterFight); hết vé lần đầu: mai có vé, quảng cáo,
//   Sân tập (NoTickets);
// - về đảo sau trận đầu, mỗi lần ghé một thứ: Quầy đổi xu, Bảng vàng, Bục vinh quang (IslandTip); tự mở hộp đó trước thì coi như đã biết;
// - Sân tập lần đầu: hàng chip hệ, chip độ mạnh, nút Đấu tập (Training);
// - hết mùa lần đầu: khoanh nút Nhận quà mùa (Claim).
// Cờ "đã xong" lưu ở ArenaState.guide (bản lưu đảo), không theo cờ FTUE chung: bản lưu cũ (cờ "*") cũng được dẫn lần đầu ra đảo. Câu giải
// thích đánh dấu xong ngay khi xếp được (rời màn giữa chừng thì thôi); bước ép đánh dấu khi làm xong việc (vào sân, bấm Tìm trận). Công tắc
// "Gợi ý" tắt thì không dẫn: đảo lùi về hộp giới thiệu cũ.
using System;
using System.Collections.Generic;
using System.Linq;
using PokiClash.Core;

namespace PokiClash
{
    public static class ArenaGuide
    {
        static SaveData S => App.Save?.Data;
        static GameData D => App.Data;
        static ArenaConfig C => Arena.C(D);

        // ---------- mã bước (cờ trong ArenaState.guide; cũng là mã yêu cầu của lớp phủ) ----------
        public const string Port = "dt_port", Enter = "dt_enter", EnterGo = "dt_enter_go", Lobby = "dt_lobby", Search = "dt_search",
            SearchGo = "dt_search_go", Stakes = "dt_vs", Coin = "dt_coin", Timer = "dt_timer", Result = "dt_result", Day = "dt_day",
            Team = "dt_team", NoTicket = "dt_ve", Shop = "dt_quay", Board = "dt_bang", Season = "dt_buc", Train = "dt_tap", Claim = "dt_mua";

        static readonly string[] All =
            { Port, Enter, Lobby, Search, Stakes, Coin, Timer, Result, Day, Team, NoTicket, Shop, Board, Season, Train, Claim };

        // ---------- khoá chỗ khoanh (các màn đăng ký bằng Guide.Mark / MarkGroup) ----------
        public const string KBoard = "arena.board", KTickets = "arena.tickets", KDay = "arena.day", KTeam = "arena.team", KFight = "arena.fight",
            KAd = "arena.ad", KStakes = "arena.stakes", KTimer = "arena.timer", KCups = "arena.cups", KClaim = "arena.claim",
            KElems = "train.elems", KLevels = "train.levels", KTrain = "train.fight";

        // điểm chạm trên bản đồ đảo (ArenaScene.Ids)
        public static string Spot(string spotId) => "arena_" + spotId;

        // ---------- cờ ----------

        public static bool Seen(string id) => S == null || Arena.Of(S).guide.Contains(id);

        public static void Mark(string id)
        {
            var s = S;
            if (s == null || !Arena.Of(s).guide.Add(id)) return;
            App.Save.Save();
        }

        // người chơi tự mở hộp (Bảng vàng, Bục, Quầy) trước khi được dẫn: coi như đã biết, không khoanh lại
        public static void Saw(string id) => Mark(id);

        // tour Editor chạy trên bản lưu thật: coi như đã nghe hết (lời dẫn chặn chạm)
        public static void SkipAll(SaveData s)
        {
            if (s == null) return;
            foreach (var id in All) Arena.Of(s).guide.Add(id);
        }

        // menu thử: chạy lại hướng dẫn đảo từ đầu (cả lời giới thiệu đảo)
        public static void Restart(SaveData s)
        {
            if (s == null) return;
            var st = Arena.Of(s);
            st.guide.Clear();
            st.intro = false;
        }

        // ---------- chạy chuỗi câu ----------

        struct Line
        {
            public string id, text, pose, key;
            public bool force;
            public Action done;
        }

        static Line L(string text, string pose = null, string key = null) => new Line { text = text, pose = pose, key = key };

        // xếp chuỗi câu vào lớp phủ (mỗi câu một mã tag_i); câu đầu không hiện được (Gợi ý tắt, tour tắt hướng dẫn, chưa có lớp phủ) thì trả
        // false để màn lùi về cách cũ; then: gọi khi câu cuối xong
        static bool Run(string tag, IList<Line> lines, Action then = null)
        {
            for (int i = 0; i < lines.Count; i++)
            {
                var l = lines[i];
                string id = lines.Count == 1 ? tag : tag + "_" + i;
                Action after = i == lines.Count - 1 ? then : null;
                bool ok = l.force ? Guide.ForceGa(id, l.key, l.text, l.pose, after)
                    : string.IsNullOrEmpty(l.key) ? Guide.SayGa(id, l.text, l.pose, after)
                    : Guide.SayGaAt(id, l.key, l.text, l.pose, after);
                if (!ok && i == 0) return false;
            }
            return true;
        }

        // câu giải thích một lần: đánh dấu ngay khi xếp được
        static bool Once(string id, IList<Line> lines, Action then = null)
        {
            if (Seen(id) || Busy) return false;
            if (!Run(id, lines, then)) return false;
            Mark(id);
            return true;
        }

        // lớp phủ đang dẫn bước khác của đảo: chờ, không chen
        static bool Busy => !Guide.Idle;

        // ---------- đảo ----------

        // lần đầu ra đảo: chào, Đấu trường, Sân tập, rồi ép vào Đấu trường
        public static bool PortIntro()
        {
            if (Seen(Port)) return false;
            return Once(Port, new[]
            {
                L(Loc.T("Cốc cô cồ! Chào mừng tới Đảo Đấu Trường! Tôi là Gà Cồ, người dẫn trận ở đây."), "shout"),
                L(Loc.F("Đây là Đấu trường. Mỗi ngày {0} vé miễn phí: ghép trận với người cùng mức cúp, thắng có cúp và Xu Đấu Trường.", C.tickets),
                    "point", Spot("dau_truong")),
                L(Loc.T("Bên kia là Sân tập: đánh thử với đội tập, không mất vé, không mất cúp."), "point", Spot("san_tap")),
            }, () => EnterForce());
        }

        // ép chạm Đấu trường tới khi vào sân lần đầu (lần ghé sau vẫn dẫn nếu chưa vào)
        public static bool EnterForce()
        {
            if (Seen(Enter) || !Seen(Port) || Guide.Pending(EnterGo)) return false;
            return Guide.ForceGa(EnterGo, Spot("dau_truong"), Loc.T("Vào Đấu trường đánh trận đầu tiên nào!"), "shout");
        }

        // về đảo sau trận xếp hạng đầu: mỗi lần ghé giới thiệu một công trình
        public static bool IslandTip()
        {
            var s = S;
            if (s == null || !Seen(Enter) || Arena.Of(s).fights < 1 || Busy) return false;
            if (!Seen(Shop))
                return Once(Shop, new[]
                {
                    L(Loc.T("Xu Đấu Trường đổi ở Quầy đổi xu: đá tiến hóa, đá tiềm năng, đá tinh, mảnh tướng nổi bật. Hàng mới mỗi thứ Hai."),
                        "point", Spot("quay_xu")),
                });
            if (!Seen(Board))
                return Once(Board, new[]
                {
                    L(Loc.F("Bảng vàng: {0} nhà thám hiểm cùng đua một mùa. Top 3 cuối mùa có quà thêm!", C.board), "point", Spot("bang_vang")),
                });
            if (!Seen(Season))
                return Once(Season, new[]
                {
                    L(Loc.F("Bục vinh quang: mỗi mùa một tuần, hết vào thứ Hai. Cuối mùa nhận quà theo bậc; trên {0} cúp thì mùa sau giữ một nửa phần dư.",
                        C.resetFrom), "cheer", Spot("buc_vinh_quang")),
                });
            return false;
        }

        // ---------- sân đấu ----------

        // vào sân: bước nào tới lượt thì dẫn (trả true: người dẫn trận để yên, không chào / nói mẹo)
        public static bool EnterLobby(ArenaReturn back, bool adOn)
        {
            var s = S;
            if (s == null) return false;
            Mark(Enter);
            var d = D;
            int left = Arena.Tickets(s, d, PokiClash.Game.SaveService.Now());
            if (back != null && !back.practice && AfterFight(back.won)) return true;
            if (!Seen(Lobby))
                return Once(Lobby, new[]
                {
                    L(Loc.T("Lần đầu lên sàn hả? Để Gà Cồ chỉ cho!"), "shout"),
                    L(Loc.T("Bảng điểm: bậc và cúp của bạn. Thắng cộng cúp, thua trừ cúp; đủ cúp thì lên bậc, từ Đồng tới Huyền Thoại."), "point", KBoard),
                    L(Loc.F("Mỗi trận tốn 1 vé. Mỗi ngày có {0} vé miễn phí, mai lại có vé mới.", C.tickets), "point", KTickets),
                }, () => SearchForce());
            if (left <= 0) return NoTickets(adOn);
            return SearchForce();
        }

        // ép bấm Tìm trận tới khi tìm trận lần đầu
        public static bool SearchForce()
        {
            var s = S;
            if (s == null || Seen(Search) || Guide.Pending(SearchGo)) return false;
            if (Arena.Tickets(s, D, PokiClash.Game.SaveService.Now()) <= 0 || Arena.Team(s).Count == 0) return false;
            return Guide.ForceGa(SearchGo, KFight, Loc.T("Bấm Tìm trận: tôi sẽ ghép bạn với người cùng mức cúp!"), "shout");
        }

        // về sân sau trận xếp hạng: thanh mốc thắng ngày (lần đầu), đổi đội (lần thua đầu)
        static bool AfterFight(bool won)
        {
            if (!Seen(Day))
            {
                string wins = string.Join(", ", C.daily.Select(g => g.wins));
                return Once(Day, new[]
                {
                    L((won ? Loc.T("Thắng đẹp lắm!") + " " : "") +
                      Loc.F("Thanh này đếm trận thắng hôm nay: thắng {0} trận có quà thêm, như đá tiềm năng và mảnh tướng nổi bật.", wins),
                        won ? "cheer" : "point", KDay),
                });
            }
            if (!won && !Seen(Team))
                return Once(Team, new[]
                {
                    L(Loc.T("Thua keo này thì nâng cấp, lên sao hoặc đổi đội rồi đấu lại. Chạm sân hay nút Đổi đội để đổi."), "point", KTeam),
                });
            return false;
        }

        // hết vé lần đầu
        public static bool NoTickets(bool adOn)
        {
            string text = Loc.F("Hết vé hôm nay rồi! Mai có {0} vé mới.", C.tickets) + " " +
                          (adOn ? Loc.T("Xem quảng cáo được thêm vé, hoặc ra Sân tập đánh không cần vé.") : Loc.T("Ra Sân tập đánh thử thì không cần vé."));
            return Once(NoTicket, new[] { L(text, "idle", adOn ? KAd : KFight) });
        }

        // ghép trận đầu: khoanh dòng cúp được / mất và hai bảng tên (sân đấu chờ câu này xong rồi mới đếm 3-2-1)
        public static bool StakesTip() => Once(Stakes, new[]
        {
            L(Loc.T("Đối thủ cúp cao hơn thì thắng được nhiều cúp hơn, thua mất ít hơn. Lực chiến đỏ: đội họ mạnh hơn bạn; xanh: yếu hơn."), "point", KStakes),
        });

        // ---------- trận xếp hạng ----------

        // sau đồng xu (trận chờ câu này xong rồi mới chia bài)
        public static bool CoinTip(int first, int openPicks)
        {
            string text = first == 0
                ? Loc.F("Đồng xu chọn bạn đi trước! Bên đi trước lượt đầu chỉ chọn {0} thẻ cho công bằng.", openPicks)
                : Loc.F("Đối thủ đi trước, lượt đầu họ chỉ chọn {0} thẻ. Đồng hồ đỏ là lúc họ đang nghĩ.", openPicks);
            return Once(Coin, new[] { L(text, "shout") });
        }

        // lượt đầu của bạn: khoanh đồng hồ lượt (đồng hồ đứng khi lớp phủ chặn chạm)
        public static bool TimerTip() => Once(Timer, new[]
        {
            L(Loc.F("Mỗi lượt có {0} giây, chỉ đếm lúc bạn chọn được. Còn {1} giây thì đồng hồ đỏ; hết giờ máy chọn nốt.", C.turnSeconds, C.warnSeconds),
                "point", KTimer),
        });

        // kết trận xếp hạng đầu: khoanh ô cúp
        public static bool ResultTip(ArenaOutcome o)
        {
            if (o == null) return false;
            string text = o.won
                ? Loc.F("Thắng! +{0} cúp và {1} Xu Đấu Trường. Xu đổi đồ ở Quầy đổi xu trên đảo.", o.delta, o.coins)
                : Loc.F("Thua mất {0} cúp, vẫn được {1} xu. Trận sau ghép theo cúp mới của bạn.", -o.delta, o.coins);
            return Once(Result, new[] { L(text, o.won ? "cheer" : "point", KCups) });
        }

        // ---------- sân tập ----------

        public static bool Training() => Once(Train, new[]
        {
            L(Loc.T("Sân tập đây! Chọn hệ của đội tập ở hàng này. Hệ có ổ khoá là chưa gặp tướng hệ đó."), "point", KElems),
            L(Loc.T("Yếu, Ngang, Mạnh: đội tập yếu hơn, ngang hay mạnh hơn đội bạn."), "point", KLevels),
            L(Loc.T("Đấu tập không mất vé, không tính cúp, không có thưởng: cứ thử đội mới, thử khắc hệ thoải mái!"), "cheer", KTrain),
        });

        // ---------- hết mùa ----------

        public static bool ClaimTip() => Once(Claim, new[]
        {
            L(Loc.F("Hết mùa rồi! Quà theo bậc cuối mùa đây, bấm Nhận. Trên {0} cúp thì mùa mới giữ một nửa phần dư.", C.resetFrom), "cheer", KClaim),
        });
    }
}

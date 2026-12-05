// Màn Đảo Đấu Trường (GD_Claude/40_DaoDauTruong_PvP.md mục 5): bản đồ đảo kéo + phóng nhẹ như đảo Casino, ảnh đảo một lớp
// (03 Art/Arena/arena_dao.png), các điểm chạm cố định (CasinoSpot dùng chung prefab Items/DiemCasino) phủ lên công trình:
// - Đấu trường (giữa): vào sân đấu xếp hạng (scene ArenaFight);
// - Bảng vàng: bảng xếp hạng mùa (ArenaBoardDialog);
// - Bục vinh quang: bậc, quà mùa, nhận quà mùa trước (ArenaSeasonDialog);
// - Quầy đổi xu: đổi Xu Đấu Trường (ArenaShopDialog);
// - Sân tập: màn riêng ArenaTraining (bãi tập, không vé, không cúp, không thưởng).
// Đi tàu như đảo Casino (ShipVoyage: sảnh → đảo chéo lên phải); chạm tàu ở bến là về sảnh. Lần đầu ra đảo: gà MC Gà Cồ đón ở bến, khoanh
// Đấu trường, Sân tập rồi ép vào Đấu trường (ArenaGuide; công tắc Gợi ý tắt thì hộp giới thiệu cũ); sau trận đầu mỗi lần ghé giới thiệu một
// công trình (Quầy, Bảng vàng, Bục). Có quà mùa trước chờ nhận thì mở Bục vinh quang. Prefab Screens/Arena (menu "PokiClash/Prefab/Đảo Đấu Trường/Đảo: dựng màn", Editor/ArenaSceneMenu.cs).
using System.Collections;
using PokiClash.Core;
using PokiClash.Game;
using PokiClash.UI;
using UnityEngine;

namespace PokiClash
{
    public sealed class ArenaScene : SceneRoot
    {
        public override string Title => Loc.T("Đảo Đấu Trường");
        public override string BackTo => SceneIds.Hub;
        // thanh sảnh chung + kệ chung (LobbyDock): ô Đấu trường ở hàng đáy thành "Đảo chính"
        public override TopBar Bar => TopBar.Hud;

        // thứ tự điểm trong prefab (CasinoSpot.Id)
        public static readonly string[] Ids = { "dau_truong", "bang_vang", "buc_vinh_quang", "quay_xu", "san_tap" };

        [SerializeField] CasinoSpot[] spots;
        [Tooltip("Tàu đậu ở bến nam (chuyến tàu qua mây sảnh ↔ đảo cập / rời ở đây; chạm tàu là về sảnh)")]
        [SerializeField] PierShip pier;
        [SerializeField] HubPan pan;
        [Tooltip("Giao diện cố định: chuyến tàu ẩn đi trước khi chụp màn làm nền trôi")]
        [SerializeField] CanvasGroup chrome;
        Coroutine chromeFade;
        float nextTick;

        static SaveData S => App.Save.Data;
        static GameData D => App.Data;
        static double Now => SaveService.Now();

        // Dùng khi dựng prefab (Editor).
        public void Setup(CasinoSpot[] spotList, PierShip ship, HubPan mapPan, CanvasGroup ui)
        {
            spots = spotList;
            pier = ship;
            pan = mapPan;
            chrome = ui;
        }

        void HookPier()
        {
            if (!pier) return;
            pier.Frame = (p, w) =>
            {
                if (pan) pan.FrameAt(p, w);
            };
            pier.Glide = GlideTo;
            pier.OnTap = () => App.Router.Go(SceneIds.Hub);
        }

        IEnumerator GlideTo(RectTransform p)
        {
            if (!pan) yield break;
            pan.GlideTo(p);
            float t0 = Time.unscaledTime;
            while (pan.Gliding && Time.unscaledTime - t0 < 1f) yield return null;
        }

        public override void Chrome(bool on, bool fade)
        {
            if (!chrome) return;
            if (chromeFade != null) StopCoroutine(chromeFade);
            chromeFade = null;
            chrome.blocksRaycasts = on;
            if (fade && isActiveAndEnabled) chromeFade = StartCoroutine(FadeChrome(on ? 1 : 0));
            else chrome.alpha = on ? 1 : 0;
        }

        IEnumerator FadeChrome(float to)
        {
            float from = chrome.alpha;
            for (float t = 0; t < 0.25f; t += Time.unscaledDeltaTime)
            {
                chrome.alpha = Mathf.Lerp(from, to, t / 0.25f);
                yield return null;
            }
            chrome.alpha = to;
            chromeFade = null;
        }

        public override void Enter(object args)
        {
            HookPier();
            Chrome(true, false);
            // banner người chơi che góc trên trái: cho kéo bản đồ xuống thêm để chạm được công trình nằm dưới banner (người dùng 2026-12-02)
            if (pan) pan.SetPadTop(TopBars.BannerCover);
            if (spots != null)
                foreach (var sp in spots)
                    if (sp)
                        Guide.Mark(ArenaGuide.Spot(sp.Id), sp); // chỗ gà MC khoanh khi dẫn
            Arena.Roll(S, D, Now);
            Render();
            StartCoroutine(AfterArrive());
        }

        public override void Refresh() => Render();

        // lời giới thiệu, quà mùa: chờ tàu cập bến, giao diện hiện lại
        IEnumerator AfterArrive()
        {
            float t0 = Time.unscaledTime;
            while ((App.Router.Busy || (chrome && chrome.alpha < 0.99f)) && Time.unscaledTime - t0 < 20) yield return null;
            var st = Arena.Of(S);
            // lần đầu: gà MC đón ở bến (lời có khoanh), không được thì hộp giới thiệu cũ
            if (!st.intro && ArenaGuide.PortIntro())
            {
                st.intro = true;
                App.Save.Save();
            }
            else if (!st.intro)
            {
                App.Modals.Alert(Loc.T("Đảo Đấu Trường"),
                    Loc.T("Các nhà thám hiểm từ khắp năm đảo ghé đây so tài. Mỗi trận thắng cho cúp và Xu Đấu Trường; mỗi tuần một mùa, cuối mùa nhận quà theo bậc.") + "\n\n" +
                    Loc.T("Mỗi ngày có vé đánh miễn phí. Bấm Tìm trận để ghép với người cùng mức cúp; cúp càng cao, đối thủ càng mạnh."),
                    Loc.T("Vào đảo"), () =>
                    {
                        Arena.Of(S).intro = true;
                        App.Save.Save();
                        SeasonGift();
                    });
            }
            else
            {
                SeasonGift();
                // chưa vào sân lần nào: dẫn lại vào Đấu trường; đã đánh: mỗi lần ghé giới thiệu một công trình (chờ hộp quà mùa đóng)
                if (!ArenaGuide.EnterForce()) ArenaGuide.IslandTip();
            }
        }

        void SeasonGift()
        {
            if (Arena.SeasonPending(S, D, Now)) ArenaSeasonDialog.Open(Render);
        }

        void Update()
        {
            if (Time.unscaledTime < nextTick) return;
            nextTick = Time.unscaledTime + 1f;
            Render();
        }

        void Render()
        {
            if (spots == null) return;
            var s = S;
            var d = D;
            double now = Now;
            var st = Arena.Roll(s, d, now);
            foreach (var sp in spots)
            {
                if (!sp) continue;
                switch (sp.Id)
                {
                    case "dau_truong":
                    {
                        int left = Arena.Tickets(s, d, now);
                        sp.Bind(Loc.T("Đấu trường"), Loc.F("Còn {0}", Ico.N(left, Ico.ArenaTicket)), false, left > 0,
                            () => App.Router.Go(SceneIds.ArenaFight));
                        break;
                    }
                    case "bang_vang":
                        sp.Bind(Loc.T("Bảng vàng"), Loc.F("Hạng {0}", Arena.Place(s, d, now)), false, false, () => ArenaBoardDialog.Open());
                        break;
                    case "buc_vinh_quang":
                        sp.Bind(Loc.T("Bục vinh quang"), Loc.F("{0} · {1}", Arena.Tier(d, st.pts).Name, Ico.N(st.pts, Ico.Trophy)), false, st.prevSeason >= 0,
                            () => ArenaSeasonDialog.Open(Render));
                        break;
                    case "quay_xu":
                        sp.Bind(Loc.T("Quầy đổi xu"), Ico.N(NumFmt.Short(st.coins), Ico.Coin), false, false, () => ArenaShopDialog.Open(Render));
                        break;
                    case "san_tap":
                        sp.Bind(Loc.T("Sân tập"), Loc.T("Đấu tập, không mất vé"), false, false,
                            () => App.Router.Go(SceneIds.ArenaTraining));
                        break;
                }
            }
        }
    }
}

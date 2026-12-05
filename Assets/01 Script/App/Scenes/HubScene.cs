// Sảnh (chép worldScreen của Web/src/view/screens/world.ts): đảo lớn chia 5 vùng hệ, làng máy bi ở giữa.
// Bản đồ thế giới (người dùng 2026-11-19, ArtGen/Islands/sanh_moi): năm đảo liền nhau có địa hình cao thấp, kéo được 4 hướng, vành mây
// che miền chưa mở; không còn làng máy bi trên đảo, công trình side meta ra cột nút cố định. Mây che từng đảo (HubFog): mới chơi che
// hết, chọn tướng khởi đầu thì tan đảo cùng hệ, xong trận hướng dẫn (tạm: thắng ải đầu) thì tan nốt (HubIslands). Mỗi đảo mới mở
// diễn tan mây một lần, khoá chạm trong lúc diễn, camera lướt tới đảo đó.
// Không khoá vùng nào: bảng tên ghi cấp đề nghị, độ khó so với cấp người chơi, tiến độ. Mũi tên nhún chỉ đảo nên đánh.
// Hàng nút đáy, cột công trình và cột ưu đãi là giao diện sảnh chung LobbyDock trong App.prefab (người dùng 2026-11-27: sống qua sảnh, Nhà,
// đảo Casino); màn này chỉ né chúng khi giữ bảng tên đảo trong khung nhìn. Lần đầu hiện màn giới thiệu.
// Prefab màn hình Assets/04 Prefabs/Screens/Hub: vùng đảo (Items/BangVung) và công trình (Items/CongTrinh) đặt sẵn theo toạ độ ảnh.
// Ảnh đảo ghép từ đảo gen rời (ArtGen/Islands/compose_islands.py), kéo được (HubPan), ra rìa là vành mây; dựng bằng menu
// "PokiClash/Prefab/Sảnh và đảo/Đảo sảnh: ghép ảnh, kéo, mây viền".
using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using PokiClash.Core;
using PokiClash.UI;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace PokiClash
{
    public sealed class HubScene : SceneRoot
    {
        public override TopBar Bar => TopBar.Hud;
        public override string Title => Loc.T("Sảnh");

        // công trình side meta theo thứ tự đặt trên sảnh: tên, icon, điều kiện mở, lệch so với làng (toạ độ ảnh)
        // (dựng mỗi lần đọc để chữ theo ngôn ngữ đang dùng)
        public static (string name, string icon, string need, float dx, float dy)[] Buildings => new[]
        {
            // Nhà thay Trang trại (2026-11-18), icon giữ "seed"; mở sau ải thứ 2 (2026-11-24, Home.OpenStages)
            (Loc.T("Nhà"), "seed", Loc.T("Qua 2 ải để mở Nhà"), -0.27f, 0.035f),
            (Loc.T("Đền Huy Hiệu"), "crown", Loc.T("Thắng mini boss đầu tiên ở một đảo bất kỳ để mở Đền Huy Hiệu"), 0.27f, 0.035f),
            (Loc.T("Hang Tiềm Năng"), "rock", Loc.F("Đạt cấp {0} để mở Hang Tiềm Năng", Progress.CaveLevel), 0f, 0.155f),
            // ô thứ 4 (trước là Cây bi, dời vào Nhà 2026-11-23) giờ là Sổ Phép (2026-11-24, GD_Claude/28_SoPhep.md); icon "pencil" vá vào
            // prefab bằng menu "PokiClash/Prefab/Hộp thoại và màn/Sổ Phép"
            (Loc.T("Sổ Phép"), "pencil", Loc.F("Đạt cấp {0} để mở Sổ Phép", 50), -0.27f, 0.155f),
            // ô thứ 5 (người dùng 2026-11-30): Sổ thẻ dời từ hàng nút đáy sang cột công trình (ô đó thành Đảo Đấu Trường, GD_Claude/40);
            // hình Icons/san_so_the, thẻ the_Sổ thẻ thêm vào App.prefab bằng menu "PokiClash/Prefab/Đảo Đấu Trường/Sảnh: nút Đấu trường, Sổ thẻ"
            (Loc.T("Sổ thẻ"), "cards", "", 0f, 0.275f),
        };

        [SerializeField] RectTransform[] clouds;
        [SerializeField] HubZone[] zones;
        [SerializeField] ClickCatcher village;
        [SerializeField] TextMeshProUGUI villageBalls;
        // cũ: hàng nút đáy và cột công trình đã dời sang LobbyDock (App.prefab); chỉ để menu "Sảnh chung: dời ..." đọc lúc dời, dời xong để trống
        [SerializeField, HideInInspector] LobbyDock.BottomButton[] bottom = new LobbyDock.BottomButton[0];
        [SerializeField, HideInInspector] HubBuilding[] buildings = new HubBuilding[0];
        [Tooltip("Mây che từng đảo của bản đồ thế giới (menu PokiClash/Prefab/Sảnh bản đồ thế giới)")]
        [SerializeField] HubFog fog;
        [SerializeField] HubPan pan;
        [Tooltip("Tàu ở bến cạnh đảo Thủy (menu PokiClash/Prefab/Bến tàu: ...)")]
        [SerializeField] PierShip pier;
        [Tooltip("Ảnh từng đảo trên bản đồ: bấm theo hình đảo, nhún, đèn đêm của đảo (HubIslandArt)")]
        [SerializeField] HubIslandArt[] islandArts = new HubIslandArt[0];
        [Tooltip("Giao diện cố định riêng của sảnh: ẩn lúc chuyến tàu qua mây (hàng nút, cột thẻ đã dời sang LobbyDock, đứng yên trên chuyến tàu)")]
        [SerializeField] CanvasGroup[] chrome = new CanvasGroup[0];
        Coroutine chromeFade;

        Coroutine reveal;

        // Dùng khi nướng prefab (Editor).
        public void Setup(RectTransform[] cloudRts, HubZone[] zoneItems, ClickCatcher villageClick, TextMeshProUGUI villageText)
        {
            clouds = cloudRts;
            zones = zoneItems;
            village = villageClick;
            villageBalls = villageText;
        }

        // Dùng khi dựng prefab (Editor): bản đồ thế giới.
        public void SetupMap(HubFog fogLayer, HubPan panLayer)
        {
            fog = fogLayer;
            pan = panLayer;
        }

        public void SetupIslands(HubIslandArt[] arts) => islandArts = arts;
        // (đảo Casino thu nhỏ trên bản đồ đã gỡ 2026-11-28, menu "PokiClash/Prefab/Sảnh: gỡ đảo Casino": vào Casino bằng nút giữa thanh dưới)

        public void SetupPier(PierShip p, CanvasGroup[] chromeGroups)
        {
            pier = p;
            chrome = chromeGroups;
        }

        public override void Chrome(bool on, bool fade)
        {
            if (chromeFade != null) StopCoroutine(chromeFade);
            chromeFade = null;
            if (fade && isActiveAndEnabled) chromeFade = StartCoroutine(FadeChrome(on));
            else
                foreach (var g in chrome)
                    if (g)
                    {
                        g.alpha = on ? 1 : 0;
                        g.blocksRaycasts = on;
                    }
        }

        IEnumerator FadeChrome(bool on)
        {
            foreach (var g in chrome)
                if (g) g.blocksRaycasts = on;
            float from = chrome.Length > 0 && chrome[0] ? chrome[0].alpha : 0, to = on ? 1 : 0;
            for (float t = 0; t < 0.25f; t += Time.unscaledDeltaTime)
            {
                foreach (var g in chrome)
                    if (g) g.alpha = Mathf.Lerp(from, to, t / 0.25f);
                yield return null;
            }
            foreach (var g in chrome)
                if (g) g.alpha = to;
            chromeFade = null;
        }

        // bến tàu: camera cho chuyến tàu qua mây (đặt ngay / lướt tới tàu), chạm tàu là về Nhà
        void HookPier()
        {
            if (!pier) return;
            pier.Frame = (p, w) =>
            {
                if (pan) pan.FrameAt(p, w);
            };
            pier.Glide = GlideTo;
            pier.OnTap = () => LobbyDock.GoHome(true);
        }

        // hướng dẫn C21: ép chạm nút Nhà ở hàng đáy (cờ đánh ở HomeScene.Enter). Người dùng 2026-11-27: khoanh nút Nhà, không khoanh
        // con tàu ở bến (tàu vẫn bấm được để về, nhưng hướng dẫn chỉ vào nút)
        void ForceHome(string text) => Guide.Force(Tutorial.HomeGo, "hub.home", text, null, true);

        IEnumerator GlideTo(RectTransform p)
        {
            if (!pan) yield break;
            pan.GlideTo(p);
            float t0 = Time.unscaledTime;
            while (pan.Gliding && Time.unscaledTime - t0 < 1f) yield return null;
        }

        public override void Enter(object args)
        {
            softTip = false;
            HookPier();
            Chrome(true, false);
            Render();
            var start = StartFocus();
            if (pan && start) pan.GlideTo(start);
            if (!App.Save.Data.intro || App.Save.Data.starter == null) StartCoroutine(IntroLater());
        }

        public override void Refresh() => Render();

        // người chơi mới: lời mở đầu (GD_Claude/25_FTUE.md bước A2, thay hộp giới thiệu 4 khung), rồi chọn tướng khởi đầu (bản lưu
        // chưa có starter thì mở hộp chọn mỗi lần vào sảnh). Chưa dựng lớp phủ hướng dẫn thì dùng hộp giới thiệu cũ.
        IEnumerator IntroLater()
        {
            while (App.Booting) yield return null; // màn mở game còn che sảnh
            yield return new WaitForSecondsRealtime(0.5f);
            void PickStarter()
            {
                if (App.Save.Data.starter == null) Dialogs.Starter(_ => Render());
            }
            void Seen()
            {
                App.Save.Data.intro = true;
                App.Save.Save();
                PickStarter();
            }
            if (App.Save.Data.intro) PickStarter();
            // lời chào do nhân vật chính của cốt truyện nói (cậu bé thuần thú sư cầm sổ phép, GD_Claude/25_FTUE.md mục 11)
            else if (!Guide.Show(Tutorial.Intro, Guide.Mode.Say, null,
                         Loc.T("Sổ phép đưa mình tới đây... Năm hòn đảo, năm hệ. Phải tìm một bạn đồng hành đã!"), Seen, true, Guide.Me))
                Dialogs.Intro(PickStarter);
        }

        // ---------- hướng dẫn người mới trên sảnh (GD_Claude/25_FTUE.md) ----------

        Coroutine tutor;

        // chọn bước hướng dẫn kế tiếp theo trạng thái bản lưu (tắt game giữa chừng thì vào lại đúng bước), chờ sảnh rảnh rồi mới hiện
        void TutorNext()
        {
            if (tutor != null || !isActiveAndEnabled) return;
            tutor = StartCoroutine(TutorLater());
        }

        IEnumerator TutorLater()
        {
            yield return new WaitForSecondsRealtime(0.4f);
            // App chưa sẵn (script nạp lại giữa Play làm mất các dịch vụ tĩnh): thôi
            if (App.Router == null || App.Modals == null || App.Save == null)
            {
                tutor = null;
                yield break;
            }
            while (App.Booting || App.Router.Busy || reveal != null || App.Modals.Count > 0 || !Guide.Idle) yield return null;
            tutor = null;
            var s = App.Save.Data;
            if (!s.intro || string.IsNullOrEmpty(s.starter) || Tutorial.Off) yield break;
            TutorStep(s, App.Data);
        }

        void TutorStep(SaveData s, GameData d)
        {
            var h = Tutorial.Starter(s, d);
            if (h == null) return;
            // A6–A7: vào đảo của tướng đồng hành, đánh ải 1 (trận gương)
            if (Progress.TotalCleared(s) == 0)
            {
                if (!Tutorial.Done(s, Tutorial.Home1))
                    Guide.Say(Tutorial.Home1, Loc.F("{0} là nhà mình. Đi nào!", d.Zone(h.elem)?.name ?? Elements.Name(h.elem)), TutorNext);
                else
                {
                    if (pan && fog && fog.Center(h.elem) && !Guide.Pending(Tutorial.Island)) pan.GlideTo(fog.Center(h.elem));
                    Guide.Force(Tutorial.Island, "hub.zone." + h.elem, Loc.T("Chạm đảo để vào."), null, true);
                }
                return;
            }
            // B8–C5: thả bi tới khi mở rương đầu (6 bi đầu viết sẵn: lên cấp 2, rương bạc 2 bản sao Chiêu). Không ép thả hết bi
            // (người dùng 2026-11-23): mở rương đầu xong là xong đoạn Máy Bi (C7), bi còn lại người chơi tự thả lúc nào cũng được
            if (!Tutorial.Done(s, Tutorial.NoBalls))
            {
                if (!Tutorial.Done(s, Tutorial.Chest) && (s.balls > 0 || s.chests.Count > 0))
                {
                    Guide.Force(Tutorial.Balls, "hub.machine",
                        Tutorial.Done(s, Tutorial.Drop) ? Loc.T("Thả tiếp bi để mở rương.") : Loc.T("Bi! Thả bi vào Máy Bi để lên cấp."), null, true);
                    return;
                }
                Guide.Skip(Tutorial.Balls, Tutorial.NoBalls);
            }
            // C8: nâng Chiêu bằng 2 bản sao của rương đầu
            if (!Tutorial.Done(s, Tutorial.UpCard))
            {
                if (Tutorial.UpCardDue(s, d))
                {
                    Guide.Force(Tutorial.Heroes, "hub.heroes", Loc.F("Nâng cấp Chiêu cho {0}.", h.name), null, true);
                    return;
                }
                Guide.Skip(Tutorial.Heroes, Tutorial.HeroTile, Tutorial.UpCard);
                Render(); // 4 đảo còn lại tan mây
                return;
            }
            // C11–C12: 4 đảo còn lại, rồi trận 2 ở đảo mình khắc
            if (!Tutorial.Done(s, Tutorial.Isles))
            {
                Guide.SayMe(Tutorial.Isles, Loc.T("Bốn đảo nữa! Mỗi đảo có một bạn đang chờ."), TutorNext);
                return;
            }
            var ce = Tutorial.CounterIsland(s, d);
            if (!Tutorial.Done(s, Tutorial.CounterIsle))
            {
                // C12a (người dùng 2026-11-27: người chơi phải biết khắc hệ quan trọng với chiến thuật): hộp Tương khắc dạng bài học, vòng
                // 5 hệ vẽ dần từ hệ của tướng đồng hành, đóng bằng "Hiểu rồi!" rồi mới khoanh đảo mình khắc. Chưa dựng hộp thì bỏ qua bước
                if (s.zones[(int)ce] == 0 && !Tutorial.Done(s, Tutorial.CounterWheel))
                {
                    Guide.Log(Tutorial.CounterWheel, "hien");
                    if (ElementWheelDialog.OpenLesson(h, () =>
                        {
                            Guide.Log(Tutorial.CounterWheel, "xong");
                            Guide.Skip(Tutorial.CounterWheel);
                            TutorNext();
                        }))
                        return;
                    Guide.Skip(Tutorial.CounterWheel);
                }
                if (s.zones[(int)ce] == 0)
                {
                    // đảo cần khoanh có thể nằm ngoài khung nhìn (sau khi 4 đảo tan mây), mà nền tối chặn kéo bản đồ: lướt camera tới trước
                    if (pan && fog && fog.Center(ce)) pan.GlideTo(fog.Center(ce));
                    Guide.Force(Tutorial.CounterIsle, "hub.zone." + ce,
                        Loc.F("{0}: {1} khắc {2}, đòn của bạn ×1,5.", d.Zone(ce)?.name ?? Elements.Name(ce), Elements.Name(h.elem), Elements.Name(ce)), null, true);
                    return;
                }
                Guide.Skip(Tutorial.CounterWheel, Tutorial.CounterIsle, Tutorial.CounterGo, Tutorial.Counter);
            }
            // sau trận 2 (người dùng 2026-11-24): Sổ thẻ → Nhà (giới thiệu ở HomeScene.Tutor) → Cửa hàng → C17 lời chào cuối
            if (!Tutorial.CoreDone(s))
            {
                if (!Tutorial.Battle2Won(s, d)) return;
                Guide.Skip(Tutorial.Shards);
                // C18: ép chạm Sổ thẻ, chạm là đủ (cờ đánh ở CardsScene.Enter, không đua với lớp phủ)
                if (!Tutorial.Done(s, Tutorial.CardsGo))
                {
                    Guide.Force(Tutorial.CardsGo, "hub.cards", Loc.T("Sổ thẻ: mọi thẻ của mọi tướng. Chạm để xem."), null, true);
                    return;
                }
                // C20–C21: Nhà mở (Home.OpenStages), ép chạm nút Nhà; về sảnh giữa chừng thì dẫn về Nhà lại
                if (Home.Open(s, d.Cfg) && !Tutorial.HomeToured(s))
                {
                    if (!Tutorial.Done(s, Tutorial.HomeNews))
                    {
                        Guide.Skip("g1", "g2"); // khoảnh khắc "Nhà đã mở" cũ (sau chuỗi) không báo lại
                        Guide.Show(Tutorial.HomeNews, Guide.Mode.Say, null,
                            $"<b>{Loc.T("Nhà đã mở!")}</b>\n{Loc.T("Tướng làm việc ở Nhà ra bi và gỗ, cả khi bạn vắng.")}", () =>
                            {
                                Render();
                                ForceHome(Loc.T("Chạm nút Nhà để về Nhà."));
                            }, false, s.starter);
                        return;
                    }
                    ForceHome(Tutorial.Done(s, Tutorial.HomeGo) ? Loc.T("Về Nhà đặt Cây bi nhé.") : Loc.T("Chạm nút Nhà để về Nhà."));
                    return;
                }
                // C26: Cửa hàng hiện (Tutorial.Shows), khoanh sáng nút một lần rồi lời chào cuối
                if (!Tutorial.Done(s, Tutorial.ShopNews))
                {
                    Guide.SayAt(Tutorial.ShopNews, "hub.shop", $"<b>{Loc.T("Cửa hàng đã mở!")}</b>\n{Loc.T("Quà miễn phí mỗi ngày, bi và rương.")}", TutorNext);
                    return;
                }
                Guide.Say(Tutorial.Free, Loc.T("Giờ bạn tự đi nhé. Quên luật thì mở Sổ tay, mục Cách chơi."), Render);
                return;
            }
            // sau chuỗi bắt buộc: khoảnh khắc mở tính năng (xếp hàng), rồi gợi ý theo lúc, mỗi lần vào sảnh một cái
            double now = PokiClash.Game.SaveService.Now();
            var u = Tutorial.NextUnlock(s, d);
            if (u != null)
            {
                Guide.Show(u.id, Guide.Mode.Say, null, $"<b>{u.title}</b>\n{u.text}", () =>
                {
                    Render();
                    if (u.id == "h_sophep") Guide.Force("h_sophep2", "hub.sophep", Loc.T("Chạm Sổ Phép để vẽ nét đầu tiên."), null, true);
                    // Đảo Đấu Trường (GD_Claude/40 mục 8): ép chạm nút Đấu trường ở hàng đáy, ra đảo thì gà MC dẫn tiếp (ArenaGuide)
                    if (u.id == "h_arena") Guide.Force(Tutorial.ArenaGo, "hub.arena", Loc.T("Chạm Đấu trường để ra đảo."), null, true);
                    if (u.id != "g1") return;
                    Guide.Force("g2", "hub.home", Loc.T("Chạm nút Nhà để về Nhà."));
                }, false, s.starter);
                return;
            }
            if (softTip) return;
            softTip = true;
            if (Tutorial.Shows(s, d, Tutorial.HubPart.Afk, now) && Guide.Hint(Tutorial.AfkBtn, "bar.afk",
                    Loc.F("Lúc bạn vắng, {0} vẫn đánh ải đã qua: ra mảnh và rương.", h.name)))
                return;
            // E3 (hái cây bi) dời vào Nhà cùng Cây bi (2026-11-23): HomeScene.Tutor
            // D9 (gợi ý "Xem mọi thẻ trong Sổ thẻ") bỏ 2026-11-23: người dùng không muốn hướng dẫn bắt xem sổ thẻ; nút Sổ thẻ cứ hiện từ cấp 3
            if (s.heroes.Any(kv => kv.Value.owned && Progress.CanStarUp(s, d, kv.Key)) &&
                Guide.Hint(Tutorial.StarUp, "hub.heroes", Loc.T("Mảnh dư dùng để lên sao: mạnh thêm.")))
                return;
            softTip = false; // không có gì để gợi ý: lần làm mới sau xét lại
        }

        bool softTip; // đã hiện một gợi ý mềm trong lần vào sảnh này

        static Sprite Icon(string n) => App.Art ? App.Art.Icon(n) : null;

        void Render()
        {
            if (zones == null) return; // chưa nướng prefab màn hình
            var d = App.Data;
            var s = App.Save.Data;
            int open = HubIslands.Open(s, d);
            var recoZone = RecoZone(s, d, open);
            foreach (var item in zones)
            {
                var z = d.Zone(item.Zone);
                item.gameObject.SetActive(z != null);
                if (z == null) continue;
                int prog = s.zones[(int)z.id];
                item.Bind(z, prog, Progress.NextLevel(s, d, z.id), Progress.DifficultyOf(s, d, z), z == recoZone && open != 0);
                Guide.Mark("hub.zone." + z.id, item);
                Action go = () =>
                {
                    App.Audio.Play("click");
                    App.Router.Go(SceneIds.Zone, z.id);
                };
                item.SetOnClick(go);
                // bấm vào hình đảo cũng vào đảo (đảo nhún nhẹ); đảo chưa mở (mây che) thì không sáng, không nhận bấm
                foreach (var art in islandArts)
                    if (art && art.Zone == z.id)
                    {
                        art.OnClick = go;
                        art.SetOpen((open & HubIslands.Bit(z.id)) != 0);
                    }
            }
            if (villageBalls) villageBalls.text = Loc.F("{0} đang có", Ico.N(s.balls, Ico.Ball));
            if (village)
                village.OnClick = () =>
                {
                    App.Audio.Play("click");
                    App.Router.Go(SceneIds.Machine);
                };
            // hàng nút / cột chung (LobbyDock) hiện theo bước hướng dẫn mới (đổi ngay trong màn, chưa chắc qua lần lưu)
            if (LobbyDock.I) LobbyDock.I.Refresh();
            Fog(s, d, open);
            if (pier) Guide.Mark("hub.ship", pier);
            TutorNext();
        }

        // đảo nên đánh: chưa mở hết thì là đảo đã mở (đảo của tướng khởi đầu)
        static ZoneDef RecoZone(SaveData s, GameData d, int open)
        {
            var reco = Progress.RecommendedZone(s, d);
            if (open == HubIslands.All || open == 0 || (open & HubIslands.Bit(reco.id)) != 0) return reco;
            foreach (var e in Elements.All)
                if ((open & HubIslands.Bit(e)) != 0 && d.Zone(e) != null)
                    return d.Zone(e);
            return reco;
        }

        // chỗ nhìn lúc vào sảnh: đảo vừa mở (sắp diễn tan mây), không thì đảo nên đánh
        RectTransform StartFocus()
        {
            if (!fog) return null;
            var s = App.Save.Data;
            var d = App.Data;
            int open = HubIslands.Open(s, d), fresh = open & ~HubIslands.Shown(s);
            if (fresh != 0 && fresh != HubIslands.All)
                foreach (var e in Elements.All)
                    if ((fresh & HubIslands.Bit(e)) != 0)
                        return fog.Center(e);
            if (fresh == HubIslands.All || open == 0) return null; // mở cả bản đồ / chưa mở gì: nhìn toàn cảnh từ giữa
            return fog.Center(RecoZone(s, d, open).id);
        }

        // mây che các đảo chưa mở; đảo mới mở mà chưa diễn thì diễn tan mây
        void Fog(SaveData s, GameData d, int open)
        {
            if (!fog || reveal != null) return; // đang diễn tan mây: không dựng lại mây giữa chừng
            int shown = HubIslands.Shown(s) & open;
            int fresh = open & ~shown;
            fog.Apply(HubIslands.All & ~shown, LockedTap);
            if (fresh != 0 && reveal == null) reveal = StartCoroutine(Reveal(fresh));
        }

        void LockedTap(Elem e)
        {
            App.Audio.Play("error");
            var s = App.Save.Data;
            string msg = string.IsNullOrEmpty(s.starter)
                ? Loc.T("Chọn bạn đồng hành để mở đảo đầu tiên")
                : Progress.TotalCleared(s) > 0 ? Loc.F("{0}: sắp mở, làm theo hướng dẫn nhé", App.Data.Zone(e)?.name ?? Loc.T("Đảo"))
                : Loc.F("{0}: hoàn thành trận đầu tiên để mở", App.Data.Zone(e)?.name ?? Loc.T("Đảo"));
            App.Toasts.Show(msg, Icon("lock"));
        }

        IEnumerator Reveal(int fresh)
        {
            // chờ màn chuyển xong, hộp thoại (chọn tướng khởi đầu) đóng
            while (App.Booting || App.Router.Busy || (App.Modals != null && App.Modals.Count > 0)) yield return null;
            var cover = FindAnyObjectByType<CloudCover>(FindObjectsInactive.Include);
            if (cover) cover.Block(true);
            yield return new WaitForSecondsRealtime(0.35f);
            int n = 0;
            foreach (var e in Elements.All)
                if ((fresh & HubIslands.Bit(e)) != 0)
                    n++;
            if (n == 1)
            {
                foreach (var e in Elements.All)
                    if ((fresh & HubIslands.Bit(e)) != 0)
                    {
                        if (pan && fog.Center(e)) pan.GlideTo(fog.Center(e));
                        float t0 = Time.unscaledTime;
                        while (pan && pan.Gliding && Time.unscaledTime - t0 < 1.5f) yield return null;
                        yield return fog.Reveal(e);
                    }
            }
            else
            {
                // mở nhiều đảo một lúc: lần lượt tan từng đảo, cách nhau một nhịp ngắn, camera giữ toàn cảnh
                Coroutine last = null;
                foreach (var e in Elements.All)
                    if ((fresh & HubIslands.Bit(e)) != 0)
                    {
                        last = StartCoroutine(fog.Reveal(e));
                        yield return new WaitForSecondsRealtime(0.45f);
                    }
                if (last != null) yield return last;
            }
            HubIslands.SetShown(App.Save.Data, HubIslands.Shown(App.Save.Data) | fresh);
            // lưu ngay (người dùng 2026-11-20: "mây chỉ che toàn bộ đảo lần đầu tiên thôi, từ các lần sau boot vào là mây không che nữa"):
            // trước đây chờ lần lưu kế tiếp, tắt game trước đó thì lần boot sau mây che lại, diễn tan lại
            App.Save.Save();
            if (cover) cover.Block(false);
            reveal = null;
            TutorNext();
        }

        void OnDisable()
        {
            if (reveal == null) return;
            StopCoroutine(reveal);
            reveal = null;
            var cover = FindAnyObjectByType<CloudCover>(FindObjectsInactive.Include);
            if (cover) cover.Block(false);
        }

        float tutorPoll;

        void Update()
        {
            // hướng dẫn: bước bị bỏ (chỗ cần khoanh chưa sẵn) thì vài giây xét lại một lần
            if ((tutorPoll += Time.unscaledDeltaTime) > 2.5f)
            {
                tutorPoll = 0;
                if (App.I && Guide.Idle) TutorNext();
            }
            if (clouds == null) return;
            // mây trôi
            float w = PokiCanvas.RefW + 520;
            for (int i = 0; i < clouds.Length; i++)
            {
                if (!clouds[i]) continue;
                float period = 70 + i * 25;
                float k = Mathf.Repeat(Time.unscaledTime / period + i * 0.33f, 1f);
                clouds[i].anchoredPosition = new Vector2(-260 + k * w, -(260 + i * 500));
            }
        }

        // bảng tên đảo né cột thẻ công trình, hàng nút đáy (LobbyDock) và mép màn khi kéo bản đồ (soát UI 2026-11-23); giao diện sảnh
        // chung đang ẩn thì chỉ né mép màn. 2026-12-04 (máy tính bảng): né cả banner người chơi và cột ưu đãi trái; điểm ảnh mỗi đơn vị
        // canvas lấy theo cách khớp của PokiCanvas (màn rộng hơn 9:16 khớp chiều cao: Screen.width / 1080 làm lề, thanh trên lệch to)
        readonly List<Rect> blocks = new List<Rect>();
        HubShop shopCol;
        bool shopLooked;

        void LateUpdate()
        {
            if (zones == null || zones.Length == 0) return;
            float k = Mathf.Min(Screen.width / PokiCanvas.RefW, Screen.height / PokiCanvas.RefH), edge = 14 * k;
            float bottomY = edge, topY = Screen.height - (SceneRoot.BarHeight + 10) * k;
            var block = new Rect();
            blocks.Clear();
            var dock = LobbyDock.I;
            if (dock && dock.Visible)
            {
                foreach (var b in dock.Bottom)
                    {
                        if (b.button && b.button.gameObject.activeInHierarchy) bottomY = Mathf.Max(bottomY, ScreenRect(b.button.Rect).yMax + 8 * k);
                        if (b.badge && b.badge.gameObject.activeInHierarchy) bottomY = Mathf.Max(bottomY, ScreenRect(b.badge).yMax + 6 * k);
                    }
                bool any = false;
                foreach (var hb in dock.Buildings)
                    {
                        if (!hb || !hb.gameObject.activeInHierarchy) continue;
                        var r = ScreenRect((RectTransform)hb.transform);
                        block = any ? Rect.MinMaxRect(Mathf.Min(block.xMin, r.xMin), Mathf.Min(block.yMin, r.yMin), Mathf.Max(block.xMax, r.xMax), Mathf.Max(block.yMax, r.yMax)) : r;
                        any = true;
                    }
                if (any) blocks.Add(Rect.MinMaxRect(block.xMin - 10 * k, block.yMin - 10 * k, Screen.width, block.yMax + 10 * k));
                // banner người chơi (dưới thanh EXP, góc trên trái): phủ từ mép trái màn
                var banner = App.Bars ? App.Bars.Banner : null;
                if (banner && banner.gameObject.activeInHierarchy)
                {
                    var r = ScreenRect(banner);
                    blocks.Add(Rect.MinMaxRect(0, r.yMin - 10 * k, r.xMax + 10 * k, Screen.height));
                }
                // cột ưu đãi trái (HubShop, ô AFK ...): các ô đang hiện
                if (!shopLooked)
                {
                    shopLooked = true;
                    shopCol = FindAnyObjectByType<HubShop>(FindObjectsInactive.Include);
                }
                if (shopCol && shopCol.isActiveAndEnabled)
                {
                    bool anyS = false;
                    var col = new Rect();
                    foreach (var b in shopCol.GetComponentsInChildren<SketchButton>())
                    {
                        var r = ScreenRect((RectTransform)b.transform);
                        col = anyS ? Rect.MinMaxRect(Mathf.Min(col.xMin, r.xMin), Mathf.Min(col.yMin, r.yMin), Mathf.Max(col.xMax, r.xMax), Mathf.Max(col.yMax, r.yMax)) : r;
                        anyS = true;
                    }
                    if (anyS) blocks.Add(Rect.MinMaxRect(0, col.yMin - 10 * k, col.xMax + 10 * k, col.yMax + 10 * k));
                }
            }
            var safe = Rect.MinMaxRect(edge, bottomY, Screen.width - edge, topY);
            foreach (var z in zones)
                if (z && z.gameObject.activeInHierarchy) z.KeepInView(safe, blocks, 300 * k, Time.unscaledDeltaTime);
        }

        static readonly Vector3[] screenCorners = new Vector3[4];

        // khung trên màn (điểm ảnh) của một phần giao diện, theo camera canvas chứa nó
        static Rect ScreenRect(RectTransform rt)
        {
            var cv = rt.GetComponentInParent<Canvas>();
            var root = cv ? cv.rootCanvas : null;
            var cam = root && root.renderMode != RenderMode.ScreenSpaceOverlay ? root.worldCamera : null;
            rt.GetWorldCorners(screenCorners);
            Vector2 a = RectTransformUtility.WorldToScreenPoint(cam, screenCorners[0]), b = RectTransformUtility.WorldToScreenPoint(cam, screenCorners[2]);
            return Rect.MinMaxRect(Mathf.Min(a.x, b.x), Mathf.Min(a.y, b.y), Mathf.Max(a.x, b.x), Mathf.Max(a.y, b.y));
        }
    }
}

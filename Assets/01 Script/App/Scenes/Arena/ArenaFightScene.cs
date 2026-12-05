// Sân đấu xếp hạng của Đảo Đấu Trường (GD_Claude/40_DaoDauTruong_PvP.md mục 5), scene ArenaFight. Prefab Screens/ArenaFight (menu
// "PokiClash/Prefab/Đảo Đấu Trường/Sân đấu: dựng scene", Editor/ArenaFightMenu.cs). Lõi: Core/Arena/Arena.cs. Sân khấu, không danh sách
// (người dùng 2026-11-26 chê màn chia hàng). Xếp hạng theo cúp như PvP thật (người dùng 2026-11-30): không chọn đối thủ, bấm Tìm trận.
// - Sảnh: nền đấu trường lộ thiên (03 Art/Arena/arena_san.jpg). Bảng điểm giữa khán đài: huy hiệu bậc, tên bậc, cúp, thanh tới bậc sau
//   (chạm: Bục vinh quang). Đội mình đứng idle giữa sàn cát (rig thật, chạm: đổi đội). Khung an toàn: vé + nút quảng cáo thêm vé, đồng hồ
//   hết mùa, thanh mốc thắng trong ngày (icon quà); dải đáy: đội mình, Đổi đội, Tìm trận.
// - Tìm trận: bảng tìm phủ lên cổng (vòng quay quanh huy hiệu bậc, "Đang tìm đối thủ…", đồng hồ đếm lên, dòng phụ "cùng bậc · quanh n
//   cúp" rồi "Mở rộng phạm vi tìm…"); nút Tìm trận thành Huỷ. Thời gian chờ Arena.SearchTime (bậc cao chờ lâu hơn).
// - Ghép được: trừ vé ngay (Arena.Start, không lùi được nữa), "Đã tìm thấy đối thủ!", đội mình dạt sang trái, đội đối thủ chạy từ cổng ra
//   bên phải, hai bảng tên (huy hiệu, tên, bậc · cúp · cấp, lực chiến) với dấu VS giữa, dòng cúp được / mất, hai dấu Sẵn sàng, đếm 3-2-1
//   trên nút đáy rồi vào trận (BattleArgs.arena). Kết trận "Về Đấu trường" quay lại sảnh (ArenaReturn).
// - Cổng sắt dưới bảng điểm (song là lớp rời, trượt lên sau vòm đá) mở khi đối thủ chạy ra rồi sập lại; khán giả (ArenaCrowd: ảnh gen
//   riêng xếp lên hàng ghế trống, ArtGen/Arena/tach_lop.py) nhún nhẹ suốt, reo lên khi đội mình vào sân, đối thủ ra sân, dấu VS đập
//   xuống; tiếng ồn nền và tiếng reo dùng chung với Hầm đấu (pitCrowd, pitCheer1/2) (người dùng 2026-11-30).
// - Người dẫn trận (ArenaAnnouncer, gà trống MC ở ban công trái): chào khi vào sân (vừa thắng / thua thì nói khác), hô lúc tìm trận, chỉ
//   đối thủ khi ra cổng, hô bắt đầu + đếm 3-2-1; rảnh thì nói mẹo, chạm vào cũng nói mẹo.
// - Hướng dẫn (ArenaGuide, GD_Claude/40 mục 8): lớp phủ mượn chính người dẫn trận (Guide.GaActor). Lần đầu: bảng điểm, vé, ép bấm Tìm
//   trận; ghép trận đầu: dừng đếm 3-2-1 tới khi nghe xong dòng cúp được / mất; về sân sau trận: mốc thắng ngày, đổi đội khi thua; hết vé.
//   Lúc đang dẫn, người dẫn trận không chào, không chen mẹo.
// Sân tập là màn riêng (ArenaTrainingScene, nền bãi tập), không dùng màn này.
using System;
using System.Collections;
using System.Linq;
using PokiClash.Core;
using PokiClash.Game;
using PokiClash.UI;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace PokiClash
{
    // về lại sân sau một trận
    public sealed class ArenaReturn
    {
        public int slot;
        public bool won, practice;
    }

    public sealed class ArenaFightScene : SceneRoot
    {
        [Serializable]
        public struct Face
        {
            public GameObject root;
            public Image frame;
            public RectTransform art;
            public HeroPortrait portrait;
        }

        // mốc thắng trong ngày trên thanh: icon quà, dấu đã nhận
        [Serializable]
        public struct Gift
        {
            public RectTransform root;
            public Image icon;
            public GameObject done;
            public TextMeshProUGUI need;
        }

        // bảng tên một bên lúc ghép trận
        [Serializable]
        public struct Plate
        {
            public RectTransform root;
            public Image emblem;
            public TextMeshProUGUI name, sub, power;
            public GameObject ready;
        }

        enum Phase { Lobby, Search, Found }

        [Header("Bảng điểm")]
        [SerializeField] Image emblem;
        [SerializeField] TextMeshProUGUI tierName, points, nextTier;
        [SerializeField] UiBar tierBar;
        [SerializeField] ClickCatcher boardTap;
        [Header("Sân")]
        [SerializeField] RectTransform stage;
        [SerializeField] ArenaSquad mine, foe;
        [SerializeField] ClickCatcher sandTap;
        [Header("Cổng, khán giả")]
        [Tooltip("Song sắt của cổng (con của khung mặt nạ lòng vòm): trượt lên để mở")]
        [SerializeField] RectTransform gateBars;
        [SerializeField] ArenaCrowd crowd;
        [SerializeField] ArenaAnnouncer mc;
        [Header("Tìm trận")]
        [SerializeField] RectTransform searchRoot, spinner;
        [SerializeField] CanvasGroup searchGroup;
        [SerializeField] Image searchEmblem;
        [SerializeField] TextMeshProUGUI searchTitle, searchTime, searchHint;
        [Header("Ghép trận")]
        [SerializeField] RectTransform vs;
        [SerializeField] Plate myPlate, foePlate;
        [SerializeField] RectTransform stakesRoot;
        [SerializeField] TextMeshProUGUI stakes;
        [Header("Khung an toàn")]
        [SerializeField] TextMeshProUGUI tickets, clock;
        [SerializeField] SketchButton adTicket;
        [SerializeField] UiBar dayBar;
        [SerializeField] Gift[] gifts;
        [SerializeField] Face[] myFaces;
        [SerializeField] TextMeshProUGUI myPower;
        [SerializeField] SketchButton team, fight;
        [SerializeField] TeamPickerDialog pickerPrefab;

        public override string Title => Loc.T("Đấu trường");
        public override string BackTo => SceneIds.Arena;
        public override string Music => "tran";

        static SaveData S => App.Save.Data;
        static GameData D => App.Data;
        static double Now => SaveService.Now();
        static Sprite Icon(string n) => App.Art ? App.Art.Icon(n) : null;

        // chỗ đứng (toạ độ sân khấu, gốc mép trên giữa: x, y chân, cao dáng đứng) theo số tướng, tướng đại diện trước
        // sảnh: đội mình giữa sàn cát
        static readonly Vector3[][] Lobby =
        {
            new[] { new Vector3(0, -1385, 300) },
            new[] { new Vector3(-120, -1395, 285), new Vector3(170, -1275, 240) },
            new[] { new Vector3(0, -1400, 290), new Vector3(-300, -1255, 225), new Vector3(300, -1255, 225) },
        };
        // ghép xong: đội mình nửa trái (nhìn sang phải), đối thủ nửa phải (đối xứng)
        static readonly Vector3[][] Left =
        {
            new[] { new Vector3(-265, -1390, 275) },
            new[] { new Vector3(-215, -1400, 255), new Vector3(-405, -1280, 215) },
            new[] { new Vector3(-235, -1405, 245), new Vector3(-425, -1290, 205), new Vector3(-90, -1270, 195) },
        };
        static readonly Vector2 Gate = new Vector2(0, -975); // chân cổng song sắt dưới bảng điểm (arena_san.json "cong")
        static readonly Vector2 FromLeft = new Vector2(-760, -1420); // đội mình chạy vào từ mép trái

        static Vector3[] Pick(Vector3[][] table, int n) => table[Mathf.Clamp(n, 1, table.Length) - 1];

        static Vector3[] Mirror(Vector3[] a) => a.Select(v => new Vector3(-v.x, v.y, v.z)).ToArray();

        // cổng sắt: mở GateOpen giây (song trượt lên hết chiều cao), sập GateShut giây; tiếng khán giả như Hầm đấu
        const float GateOpen = 0.18f, GateShut = 0.12f, CrowdHum = 0.3f, CheerVolume = 0.75f, CheerGap = 1.1f;

        Phase phase;
        Coroutine searchCo, runCo, gateCo;
        float nextTick, gateY, lastCheer = -10, nextChat;
        bool gateKnown, cheerFlip;

        // ---------- dựng prefab (Editor) ----------

        public void SetupBoard(Image emblemImg, TextMeshProUGUI tierText, TextMeshProUGUI ptsText, TextMeshProUGUI nextText, UiBar bar, ClickCatcher tap)
        {
            emblem = emblemImg; tierName = tierText; points = ptsText; nextTier = nextText; tierBar = bar; boardTap = tap;
        }

        public void SetupField(RectTransform stageRt, ArenaSquad mineSquad, ArenaSquad foeSquad, ClickCatcher sand)
        {
            stage = stageRt; mine = mineSquad; foe = foeSquad; sandTap = sand;
        }

        public void SetupGate(RectTransform bars, ArenaCrowd arenaCrowd, ArenaAnnouncer announcer)
        {
            gateBars = bars; crowd = arenaCrowd; mc = announcer;
        }

        public void SetupSearch(RectTransform root, RectTransform spin, CanvasGroup g, Image emblemImg, TextMeshProUGUI title, TextMeshProUGUI time,
            TextMeshProUGUI hint)
        {
            searchRoot = root; spinner = spin; searchGroup = g; searchEmblem = emblemImg; searchTitle = title; searchTime = time; searchHint = hint;
        }

        public void SetupMatch(RectTransform vsRt, Plate me, Plate them, RectTransform stakesRt, TextMeshProUGUI stakesText)
        {
            vs = vsRt; myPlate = me; foePlate = them; stakesRoot = stakesRt; stakes = stakesText;
        }

        public void SetupSafe(TextMeshProUGUI ticketText, TextMeshProUGUI clockText, SketchButton adBtn, UiBar bar, Gift[] giftList, Face[] faces,
            TextMeshProUGUI power, SketchButton teamBtn, SketchButton fightBtn, TeamPickerDialog picker)
        {
            tickets = ticketText; clock = clockText; adTicket = adBtn; dayBar = bar; gifts = giftList; myFaces = faces; myPower = power; team = teamBtn;
            fight = fightBtn; pickerPrefab = picker;
        }

        // ---------- vào / ra ----------

        public override void Enter(object args)
        {
            team.SetOnClick(PickTeam);
            fight.SetOnClick(OnFight);
            adTicket.SetOnClick(AdTicket);
            boardTap.OnClick = () =>
            {
                if (phase == Phase.Lobby) ArenaSeasonDialog.Open(Render);
            };
            sandTap.OnClick = () =>
            {
                if (phase == Phase.Lobby && !mine.Busy) PickTeam();
            };
            Arena.Roll(S, D, Now);
            App.Save.Save();
            phase = Phase.Lobby;
            HideMatch();
            foe.Clear();
            if (gateBars)
            {
                if (!gateKnown) gateY = gateBars.anchoredPosition.y;
                gateKnown = true;
                gateBars.anchoredPosition = new Vector2(gateBars.anchoredPosition.x, gateY);
            }
            App.Audio.Loop("pitCrowd", CrowdHum);
            Guide.GaActor = mc;
            ArenaGuide.Mark(ArenaGuide.Enter); // đã vào sân: đảo thôi ép chạm Đấu trường
            MarkGuide();
            if (mc)
                mc.Tapped = () =>
                {
                    if (phase == Phase.Lobby && Guide.Idle) mc.Say(Tip(), ArenaAnnouncer.Pose.Point, 3.2f);
                };
            StartCoroutine(Greet(args as ArenaReturn));
            nextChat = Time.unscaledTime + UnityEngine.Random.Range(14f, 20f);
            FillMine(Pick(Lobby, Arena.Team(S).Count));
            runCo = StartCoroutine(mine.RunFrom(FromLeft, 0.85f, () => CheerNow(1f)));
            Render();
        }

        public override void Exit()
        {
            if (Guide.GaActor == mc) Guide.GaActor = null;
            App.Audio.Loop("pitCrowd", 0);
            mine.Clear();
            foe.Clear();
        }

        public override void Refresh() => Render();

        // tìm: huỷ tìm; đã ghép: không lùi (vé đã trừ, đang vào trận)
        public override void OnBack()
        {
            if (phase == Phase.Search) Cancel();
            else if (phase == Phase.Lobby) base.OnBack();
        }

        void Update()
        {
            // người dẫn trận rảnh thì chen một mẹo
            if (mc && phase == Phase.Lobby && !mc.Talking && Guide.Idle && Time.unscaledTime > nextChat)
            {
                nextChat = Time.unscaledTime + UnityEngine.Random.Range(14f, 20f);
                mc.Say(Tip(), ArenaAnnouncer.Pose.Idle, 3.2f);
            }
            if (Time.unscaledTime < nextTick) return;
            nextTick = Time.unscaledTime + 0.5f;
            Clock();
        }

        // ---------- vẽ ----------

        void Clock()
        {
            if (clock) clock.text = Loc.F("Hết mùa sau {0}", ShopUi.Clock(Arena.SeasonLeft(Now)));
        }

        void Render()
        {
            var s = S;
            var d = D;
            double now = Now;
            var c = Arena.C(d);
            var st = Arena.Roll(s, d, now);
            Clock();

            // bảng điểm
            int tier = Arena.TierOf(d, st.pts);
            emblem.sprite = Emblem(tier);
            tierName.text = c.tiers[tier].Name;
            points.text = Ico.N(NumFmt.Short(st.pts), Ico.Trophy);
            int nextPts = Arena.NextPts(d, st.pts);
            nextTier.text = nextPts < 0 ? Loc.T("Bậc cao nhất") : Loc.F("{0}: {1}", c.tiers[tier + 1].Name, Ico.N(NumFmt.Short(nextPts), Ico.Trophy));
            tierBar.Set((float)Arena.TierProgress(d, st.pts), 1, 0, "", true);

            // vé, mốc ngày
            int left = Arena.Tickets(s, d, now);
            tickets.text = left.ToString(); // ô vé đã có hình vé trong prefab
            int adLeft = Mathf.Min(Arena.AdLeft(s, d, now), Ads.Left(Arena.AdKey));
            adTicket.gameObject.SetActive(phase == Phase.Lobby && adLeft > 0 && left <= 0);
            if (adTicket.gameObject.activeSelf) Ads.Bind(adTicket, Ico.Plus(1, Ico.ArenaTicket), Arena.AdKey, adLeft > 0);
            int maxWins = c.daily.Count > 0 ? c.daily.Max(g => g.wins) : 1;
            dayBar.Set(Mathf.Min(st.wins, maxWins), maxWins, 0, Loc.F("Thắng hôm nay {0}/{1}", Mathf.Min(st.wins, maxWins), maxWins), true);
            for (int i = 0; i < gifts.Length; i++)
            {
                bool on = i < c.daily.Count;
                gifts[i].root.gameObject.SetActive(on);
                if (!on) continue;
                var g = c.daily[i];
                gifts[i].root.anchoredPosition = new Vector2(Mathf.Lerp(-1, 1, g.wins / (float)maxWins) * ((RectTransform)dayBar.transform).rect.width / 2f,
                    gifts[i].root.anchoredPosition.y);
                gifts[i].icon.sprite = GiftIcon(g);
                gifts[i].done.SetActive((st.gifts & (1 << i)) != 0);
                gifts[i].need.text = g.wins.ToString();
            }

            // đội mình, nút
            var mineTeam = Arena.Team(s);
            for (int k = 0; k < myFaces.Length; k++) BindFace(myFaces[k], k < mineTeam.Count ? d.Hero(mineTeam[k]) : null);
            myPower.text = NumFmt.Short(Arena.MyPower(s, d));
            team.SetText(Loc.T("Đổi đội"));
            team.Locked = phase != Phase.Lobby;
            if (phase == Phase.Search)
            {
                fight.Locked = false;
                fight.SetText(Loc.T("Huỷ"));
                fight.SetRole(BtnColor.Paper);
            }
            else if (phase == Phase.Found)
            {
                fight.Locked = true;
                fight.SetRole(BtnColor.Green);
            }
            else if (left <= 0)
            {
                fight.Locked = true;
                fight.SetText(Loc.T("Hết vé hôm nay"));
                fight.SetRole(BtnColor.Paper);
            }
            else
            {
                fight.Locked = mineTeam.Count == 0;
                fight.SetText(Loc.T("Tìm trận"));
                fight.SetRole(BtnColor.Green);
            }
        }

        public static Sprite Emblem(int tier)
        {
            if (!App.Art) return null;
            var sp = App.Art.Get("arena_hang_" + (tier + 1));
            return sp ? sp : App.Art.Icon("trophy");
        }

        static Sprite GiftIcon(ArenaGift g)
        {
            var it = g.items.FirstOrDefault(x => x.k != ArenaConfig.Coin) ?? g.items.FirstOrDefault();
            return ArenaUi.ItemIcon(it);
        }

        public static void BindFace(Face f, HeroDef h)
        {
            f.root.SetActive(h != null);
            if (h == null) return;
            f.frame.color = Color.Lerp(Theme.Of(h.elem), Color.white, 0.45f);
            var c = PortraitBoxes.Of(HeroArt.FormOf(h, 0).aola);
            const float aspect = HeroArt.W / (float)HeroArt.H;
            var box = f.art.rect.size;
            float height = Mathf.Min(box.y / Mathf.Max(0.05f, c.height), box.x / Mathf.Max(0.05f, c.width * aspect)) * 0.96f;
            f.portrait.Bind(h, Mathf.Min(height, box.y * 2), false, 0);
            var rt = f.portrait.Rect;
            rt.anchorMin = rt.anchorMax = new Vector2(0.5f, 0.5f);
            rt.pivot = c.center;
            rt.anchoredPosition = Vector2.zero;
        }

        void FillMine(Vector3[] stand) => mine.Fill(ArenaSquad.Of(S, D, Arena.Team(S)), stand, false);

        void HideMatch()
        {
            searchRoot.gameObject.SetActive(false);
            vs.gameObject.SetActive(false);
            myPlate.root.gameObject.SetActive(false);
            foePlate.root.gameObject.SetActive(false);
            stakesRoot.gameObject.SetActive(false);
        }

        // ---------- tìm trận ----------

        void OnFight()
        {
            if (phase == Phase.Search)
            {
                Cancel();
                return;
            }
            if (phase != Phase.Lobby) return;
            var s = S;
            var d = D;
            if (Arena.Team(s).Count == 0)
            {
                PickTeam();
                return;
            }
            if (!Arena.Open(s, d) || Arena.Tickets(s, d, Now) <= 0)
            {
                App.Audio.Play("error");
                App.Toasts.Show(Arena.Open(s, d) ? Loc.T("Hết vé hôm nay") : Arena.Need(d), Icon("lock"));
                Render();
                return;
            }
            phase = Phase.Search;
            ArenaGuide.Mark(ArenaGuide.Search);
            Guide.Cancel(ArenaGuide.SearchGo);
            Render();
            if (mc) mc.Say(Loc.T("Đang tìm đối thủ xứng tầm…"), ArenaAnnouncer.Pose.Shout, 0);
            searchCo = StartCoroutine(Search());
        }

        void Cancel()
        {
            if (phase != Phase.Search) return;
            if (searchCo != null) StopCoroutine(searchCo);
            searchCo = null;
            SketchButton.Sound?.Invoke("click");
            searchRoot.gameObject.SetActive(false);
            phase = Phase.Lobby;
            Render();
            if (mc) mc.Say(Loc.T("Chưa sẵn sàng à? Tôi đợi!"), ArenaAnnouncer.Pose.Idle, 2f);
            nextChat = Time.unscaledTime + UnityEngine.Random.Range(14f, 20f);
        }

        static string Elapsed(float sec)
        {
            int k = Mathf.FloorToInt(sec);
            return $"{k / 60}:{k % 60:00}";
        }

        IEnumerator Search()
        {
            var d = D;
            var st = Arena.Roll(S, d, Now);
            int tier = Arena.TierOf(d, st.pts);
            float len = (float)Arena.SearchTime(d, st.pts, new Rng(Rng.RandomSeed()));
            Haptics.Play(Haptic.UiTap);
            searchRoot.gameObject.SetActive(true);
            spinner.gameObject.SetActive(true);
            searchEmblem.sprite = Emblem(tier);
            searchEmblem.rectTransform.localScale = Vector3.one;
            searchHint.text = Loc.F("Cùng bậc {0} · quanh {1}", Arena.C(d).tiers[tier].Name, Ico.N(NumFmt.Short(st.pts), Ico.Trophy));
            searchTime.text = Elapsed(0);
            StartCoroutine(ChestBox.Pop(searchRoot, 1.06f));
            bool wide = false;
            for (float u = 0; u < len; u += Time.unscaledDeltaTime)
            {
                searchGroup.alpha = Mathf.Clamp01(u / 0.15f);
                spinner.Rotate(0, 0, -240 * Time.unscaledDeltaTime);
                float p = 1 + 0.06f * Mathf.Sin(u * 5.5f);
                searchEmblem.rectTransform.localScale = new Vector3(p, p, 1);
                searchTitle.text = Loc.T("Đang tìm đối thủ") + new string('.', 1 + (int)(u * 2.5f) % 3);
                searchTime.text = Elapsed(u);
                if (!wide && u > len * 0.6f)
                {
                    wide = true;
                    searchHint.text = Loc.T("Mở rộng phạm vi tìm…");
                }
                yield return null;
            }
            searchCo = null;
            yield return Found();
        }

        IEnumerator Found()
        {
            var s = S;
            var d = D;
            double now = Now;
            var f = Arena.Match(s, d, now);
            string why = Loc.T("Chưa có đối thủ");
            if (f == null || !Arena.Start(s, d, now, out why))
            {
                App.Audio.Play("error");
                App.Toasts.Show(why, Icon("lock"));
                searchRoot.gameObject.SetActive(false);
                phase = Phase.Lobby;
                Render();
                yield break;
            }
            var r = Arena.Ref(s, d, f, now);
            var myTeam = Arena.Team(s);
            App.Save.Save();
            phase = Phase.Found;
            fight.SetText(Loc.T("Đã ghép trận"));
            Render();
            var st = Arena.Of(s);
            var c = Arena.C(d);

            // đã tìm thấy
            App.Audio.Play("prize");
            Haptics.Play(Haptic.Reward);
            spinner.gameObject.SetActive(false);
            searchEmblem.rectTransform.localScale = Vector3.one;
            searchEmblem.sprite = Emblem(Arena.TierOf(d, f.pts));
            searchTitle.text = Loc.T("Đã tìm thấy đối thủ!");
            searchHint.text = f.name;
            StartCoroutine(ChestBox.Pop(searchRoot, 1.12f));
            yield return Wait(0.6f);
            for (float u = 0; u < 0.2f; u += Time.unscaledDeltaTime)
            {
                searchGroup.alpha = 1 - u / 0.2f;
                yield return null;
            }
            searchRoot.gameObject.SetActive(false);

            // hai đội vào chỗ: mình dạt trái, đối thủ chạy từ cổng ra bên phải
            if (runCo != null) StopCoroutine(runCo);
            StartCoroutine(mine.MoveTo(Pick(Left, mine.Count), 0.35f));
            var them = ArenaSquad.Of(d, f);
            foe.Fill(them, Mirror(Pick(Left, them.Count)), true);
            yield return foe.RunFrom(Gate, 0.3f, OpenGate);
            if (mc) mc.Say(Loc.F("Đối thủ đã tới: {0}!", f.name), ArenaAnnouncer.Pose.Point, 0);
            if (gateCo != null) StopCoroutine(gateCo);
            gateCo = StartCoroutine(MoveGate(false));

            // bảng tên + VS
            BindPlate(myPlate, Loc.T("Bạn"), st.pts, s.level, Arena.MyPower(s, d, myTeam), -1);
            BindPlate(foePlate, f.name, f.pts, f.level, f.power, Arena.MyPower(s, d, myTeam));
            myPlate.root.gameObject.SetActive(true);
            StartCoroutine(ChestBox.Pop(myPlate.root, 1.1f));
            yield return Wait(0.08f);
            foePlate.root.gameObject.SetActive(true);
            StartCoroutine(ChestBox.Pop(foePlate.root, 1.1f));
            yield return Wait(0.12f);
            vs.gameObject.SetActive(true);
            App.Audio.Play("stamp");
            Haptics.Play(Haptic.Stamp);
            StartCoroutine(Punch(vs));
            StartCoroutine(Shake(stage, 14, 0.25f));
            Cheer(1.2f);
            if (mc) mc.Say(Loc.T("Trận đấu bắt đầu!"), ArenaAnnouncer.Pose.Cheer, 0);
            stakes.text = Loc.F("Thắng {0} · Thua {1}", Ico.Plus(Arena.WinCups(d, st.pts, f.pts), Ico.Trophy), Ico.Minus(Arena.LoseCups(d, st.pts, f.pts), Ico.Trophy));
            stakesRoot.gameObject.SetActive(true);
            StartCoroutine(ChestBox.Pop(stakesRoot, 1.08f));
            // ghép trận đầu: gà MC giải thích cúp được / mất và lực chiến, đếm vào trận chờ nghe xong
            if (ArenaGuide.StakesTip())
            {
                yield return Wait(0.3f);
                while (Guide.Pending(ArenaGuide.Stakes)) yield return null;
            }

            // sẵn sàng
            yield return Wait(0.35f);
            myPlate.ready.SetActive(true);
            SketchButton.Sound?.Invoke("pick");
            StartCoroutine(mine.Hop());
            yield return Wait(UnityEngine.Random.Range(0.45f, 1.1f));
            foePlate.ready.SetActive(true);
            SketchButton.Sound?.Invoke("pick");
            StartCoroutine(foe.Hop());

            // đếm vào trận
            for (int k = 3; k >= 1; k--)
            {
                fight.SetText(Loc.F("Vào trận sau {0}", k));
                if (mc) mc.Say(Loc.F("{0}!", k), ArenaAnnouncer.Pose.Shout, 0);
                StartCoroutine(ChestBox.Pop(fight.Rect, 1.08f));
                App.Audio.Play("click");
                yield return Wait(0.6f);
            }
            App.Router.Go(SceneIds.Battle, new BattleArgs { stageId = 95000 + f.slot, team = myTeam, arena = r });
        }

        // ---------- cổng sắt, khán giả ----------

        // cổng kéo lên, khán giả reo (ngay trước lúc đối thủ lao ra)
        IEnumerator OpenGate()
        {
            if (gateCo != null) StopCoroutine(gateCo);
            gateCo = null;
            yield return MoveGate(true);
            Cheer(1.5f);
        }

        // song sắt trượt lên sau vòm đá (mở) hoặc sập xuống rồi nảy nhẹ (đóng), như Hầm đấu
        IEnumerator MoveGate(bool open)
        {
            if (!gateBars) yield break;
            float rise = gateBars.rect.height;
            float from = gateBars.anchoredPosition.y, to = gateY + (open ? rise : 0);
            float len = open ? GateOpen : GateShut;
            App.Audio.Play(open ? "whoosh" : "stamp", open ? 0.5f : 0.6f, open ? 1.25f : 0.8f);
            for (float u = 0; u < len; u += Time.unscaledDeltaTime)
            {
                float a = u / len;
                a = open ? 1 - (1 - a) * (1 - a) : a * a; // mở: chậm dần; sập: nhanh dần
                gateBars.anchoredPosition = new Vector2(gateBars.anchoredPosition.x, Mathf.Lerp(from, to, a));
                yield return null;
            }
            gateBars.anchoredPosition = new Vector2(gateBars.anchoredPosition.x, to);
            if (!open)
            {
                Haptics.Play(Haptic.UiTap);
                for (float u = 0; u < 0.14f; u += Time.unscaledDeltaTime)
                {
                    float a = u / 0.14f;
                    gateBars.anchoredPosition = new Vector2(gateBars.anchoredPosition.x, to + Mathf.Sin(a * Mathf.PI) * rise * 0.07f);
                    yield return null;
                }
                gateBars.anchoredPosition = new Vector2(gateBars.anchoredPosition.x, to);
                gateCo = null;
            }
        }

        // khán giả reo: hình nhảy cao (PitCrowd) + tiếng reo (hai biến thể xen kẽ, không dồn nhau)
        void Cheer(float secs)
        {
            if (crowd) crowd.Cheer(secs);
            if (Time.unscaledTime - lastCheer < CheerGap) return;
            lastCheer = Time.unscaledTime;
            cheerFlip = !cheerFlip;
            App.Audio.Play(cheerFlip ? "pitCheer1" : "pitCheer2", CheerVolume, UnityEngine.Random.Range(0.96f, 1.05f));
        }

        // chỗ gà MC khoanh khi dẫn (ArenaGuide)
        void MarkGuide()
        {
            Guide.Mark(ArenaGuide.KBoard, boardTap);
            Guide.Mark(ArenaGuide.KTickets, tickets ? tickets.transform.parent : null);
            var day = new System.Collections.Generic.List<Component> { dayBar };
            if (gifts != null) day.AddRange(gifts.Where(g => g.root).Select(g => (Component)g.root));
            Guide.MarkGroup(ArenaGuide.KDay, day.ToArray());
            var squad = new System.Collections.Generic.List<Component> { team };
            if (myFaces != null) squad.AddRange(myFaces.Where(f => f.root).Select(f => (Component)f.root.transform));
            Guide.MarkGroup(ArenaGuide.KTeam, squad.ToArray());
            Guide.Mark(ArenaGuide.KFight, fight);
            Guide.Mark(ArenaGuide.KAd, adTicket);
            Guide.MarkGroup(ArenaGuide.KStakes, stakesRoot, myPlate.root, foePlate.root);
        }

        // lời chào khi vào sân (sau khi đội mình chạy vào); bước hướng dẫn tới lượt thì gà MC dẫn thay lời chào
        IEnumerator Greet(ArenaReturn back)
        {
            for (float u = 0; u < 1.1f; u += Time.unscaledDeltaTime) yield return null;
            while (App.Router.Busy) yield return null;
            if (phase != Phase.Lobby) yield break;
            if (ArenaGuide.EnterLobby(back, adTicket && adTicket.gameObject.activeSelf))
            {
                if (back != null && back.won) Cheer(1.4f);
                yield break;
            }
            if (!mc) yield break;
            if (back != null && back.won) mc.Say(Loc.T("Thắng đẹp lắm! Khán giả phát cuồng rồi!"), ArenaAnnouncer.Pose.Cheer, 2.8f);
            else if (back != null) mc.Say(Loc.T("Thua keo này, ta bày keo khác!"), ArenaAnnouncer.Pose.Point, 2.8f);
            else
            {
                string[] hi = { "Chào mừng tới Đấu Trường!", "Khán giả đã đông đủ, ai lên sàn nào?", "Hôm nay ai sẽ leo bậc đây?" };
                mc.Say(Loc.T(hi[UnityEngine.Random.Range(0, hi.Length)]), ArenaAnnouncer.Pose.Shout, 2.8f);
            }
            if (back != null && back.won) Cheer(1.4f);
        }

        // mẹo của người dẫn trận
        static string Tip()
        {
            var c = Arena.C(D);
            int maxWins = c.daily.Count > 0 ? c.daily[c.daily.Count - 1].wins : 5;
            switch (UnityEngine.Random.Range(0, 6))
            {
                case 0: return Loc.F("Mỗi ngày có {0} vé đánh miễn phí!", c.tickets);
                case 1: return Loc.T("Cúp càng cao, đối thủ càng mạnh!");
                case 2: return Loc.F("Thắng {0} trận trong ngày có mảnh tướng nổi bật!", maxWins);
                case 3: return Loc.T("Chạm sân để đổi đội!");
                case 4: return Loc.T("Bảng vàng đang chờ tên bạn!");
                default: return Loc.T("Xu Đấu Trường đổi được đá tiến hóa ở quầy!");
            }
        }

        IEnumerator CheerNow(float secs)
        {
            Cheer(secs);
            yield break;
        }

        static IEnumerator Wait(float sec)
        {
            for (float u = 0; u < sec; u += Time.unscaledDeltaTime) yield return null;
        }

        // dấu VS đập xuống: to → nhỏ quá đà → về
        static IEnumerator Punch(RectTransform rt)
        {
            const float len = 0.32f;
            for (float u = 0; u < len; u += Time.unscaledDeltaTime)
            {
                float a = u / len;
                float sc = a < 0.55f ? Mathf.Lerp(2.4f, 0.88f, a / 0.55f) : Mathf.Lerp(0.88f, 1f, (a - 0.55f) / 0.45f);
                rt.localScale = new Vector3(sc, sc, 1);
                rt.localRotation = Quaternion.Euler(0, 0, Mathf.Lerp(-14, -6, a));
                yield return null;
            }
            rt.localScale = Vector3.one;
            rt.localRotation = Quaternion.Euler(0, 0, -6);
        }

        static IEnumerator Shake(RectTransform rt, float amp, float len)
        {
            if (!rt) yield break;
            var home = rt.anchoredPosition;
            for (float u = 0; u < len; u += Time.unscaledDeltaTime)
            {
                float k = amp * (1 - u / len);
                rt.anchoredPosition = home + new Vector2(UnityEngine.Random.Range(-k, k), UnityEngine.Random.Range(-k, k));
                yield return null;
            }
            rt.anchoredPosition = home;
        }

        // bảng tên: huy hiệu bậc, tên, "bậc · cúp · cấp", lực chiến (đối thủ: đỏ khi hơn đội mình, xanh khi kém); mine < 0 là bảng của mình
        void BindPlate(Plate p, string name, int pts, int level, int power, int mine)
        {
            var d = D;
            int tier = Arena.TierOf(d, pts);
            p.emblem.sprite = Emblem(tier);
            p.name.text = name;
            p.sub.text = Loc.F("{0} · {1} · cấp {2}", Arena.C(d).tiers[tier].Name, Ico.N(NumFmt.Short(pts), Ico.Trophy), level);
            p.power.text = NumFmt.Short(power);
            p.power.color = mine < 0 ? Theme.Yellow : power > mine * 1.05f ? Theme.Hex("#ff8a7a") : power < mine * 0.95f ? Theme.Hex("#9be38c") : Theme.Yellow;
            p.ready.SetActive(false);
        }

        // ---------- thao tác ----------

        void AdTicket()
        {
            Ads.Show(Arena.AdKey, ok =>
            {
                if (ok && Arena.AddAdTicket(S, D, Now))
                {
                    App.Save.Save();
                    App.Toasts.Show(Loc.T("Thêm 1 vé đấu"), Icon("arena_ticket"));
                }
                Render();
            });
        }

        void PickTeam()
        {
            if (!pickerPrefab || phase != Phase.Lobby) return;
            var s = S;
            var dlg = App.Modals.Open(pickerPrefab);
            dlg.Show(Arena.Team(s), Progress.TeamSlots(s), null, list =>
            {
                if (list != null && list.Count > 0)
                {
                    s.team = list;
                    App.Save.Save();
                    FillMine(Pick(Lobby, Arena.Team(s).Count));
                    if (runCo != null) StopCoroutine(runCo);
                    runCo = StartCoroutine(mine.RunFrom(FromLeft, 0.85f, () => CheerNow(0.8f)));
                }
                Render();
            });
        }

        // ---------- cho lượt chụp ----------

        public bool Idle => phase == Phase.Lobby && !mine.Busy;
        public void SearchForTest() => OnFight();
    }
}

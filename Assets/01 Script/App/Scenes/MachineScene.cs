// Máy bi: bấm thả thì bi phóng lên làn phải, ra bàn ở hốc trên phải, dội qua đinh và nấm rồi rơi vào ô EXP / rương (bàn chép máy
// tham khảo, Core/Pachinko.cs). Ô rơi chọn theo bảng tỉ lệ cfg.odds rồi phát đường bi vật lý rơi đúng ô đó; lúc rảnh, máy thử sẵn
// vài đường mỗi khung (Board.Warm) để lúc phóng lấy ngay. Hai nấm lớn có vòng tiến độ (cfg.rings): mỗi lần chạm cộng nấc theo
// cược, đầy thì ra quà (rương vào khay, bi về dòng đếm).
// Nút ×N là mức cược: tốn N bi mỗi lần thả, thưởng ×N. Mức cược mở theo số bi đang có (cfg.xSteps, như máy tham khảo: nhiều bi
// thì được thả nhanh hơn); bi tụt dưới mốc thì hết đợt cược tự về mức cao nhất còn mở. Mỗi đợt tối đa MaxPerDrop(cấp) bi; đợt xong
// (mọi bi đã rơi) thì mở lần lượt rương trong khay, rồi hộp "Huyền thoại!" (nếu vừa vượt mốc), rồi "Lên cấp!". Rương chờ nằm trong bản lưu.
// Hàng dưới cùng bên phải là thanh mốc: mốc Huyền thoại (một lần), xong thì các mốc quà vòng lại (cfg.gifts): tiêu đủ n bi thì
// ô quà ở đầu thanh nhún, quà bay ra (rương vào khay, sao EXP lên thanh, bi về dòng đếm) rồi ô quà đổi sang quà kế.
// Prefab màn hình Assets/04 Prefabs/Screens/Machine (mặt máy, cột cược, khay rương 3 nút dựng sẵn, nút thả); hộp Dialogs/TiLeMayBi, Dialogs/HuyenThoai.
// Ô quà dựng bằng menu "PokiClash/Prefab/Máy bi/mốc quà".
// Trên đầu máy là thanh kinh nghiệm (MachineExpBar): EXP rơi vào ô bay lên thanh. Số trên ô đổi theo mức cược (MachineBoard.SetMult).
// Nút vẽ tay (2026-11-06, học máy tham khảo, gói ArtGen/Pachinko/gui_gpt/bo_moi): nút thả là nút vòm to giữa dưới máy (4 trạng thái),
// nút thả liền vòm nhỏ, viên cược tròn, đèn vòm chạy; dựng bằng menu "PokiClash/Prefab/Máy bi/nút tròn, viên cược, đèn vòm".
// Đang thả (từ bi đầu tới khi đợt xong hẳn: bi rơi hết, bảng số đổ EXP, mở rương, Lên cấp) thì khoá mọi nút trừ Thả bi / Thả liền
// (2026-11-20): bảng tỉ lệ, cược, khay rương, thanh mốc quà, nút quay lại và phím Back. Nút khoá mờ, chạm im lặng (SketchButton.Locked).
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using PokiClash.Core;
using PokiClash.UI;
using TMPro;
using UnityEngine;

namespace PokiClash
{
    public sealed class MachineScene : SceneRoot
    {
        public override string Title => Loc.T("Máy bi");
        // vào từ đảo Casino (args = SceneIds.Casino) thì nút quay lại về đảo (GD_Claude/29_DaoCasino.md mục 4)
        public override string BackTo => from == SceneIds.Casino ? SceneIds.Casino : SceneIds.Hub;
        string from;
        [Tooltip("Nút Ra đảo: sang đảo Casino (menu PokiClash/Prefab/Đảo Casino/Máy bi: nút Ra đảo)")]
        [SerializeField] SketchButton toIsland;
        public void SetupIsland(SketchButton b) => toIsland = b;

        public const float MachineTop = 100; // mép trên máy trong khối giữa
        public const float BlockH = 1530;
        const double Tick = Board.Dt;
        static int lastX = 1; // mức cược nhớ trong lần chơi này

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] // Play không reload domain
        static void ResetStatics() => lastX = 1;

        // khay "Rương chờ": thứ tự nút dựng sẵn, vàng trên cùng
        public static readonly SlotKind[] TrayKinds = { SlotKind.ChestGold, SlotKind.ChestSilver, SlotKind.ChestWood };

        [System.Serializable]
        public struct Parts
        {
            public MachineBoard machine;
            public RectTransform trayCol;
            public SketchButton rates, drop, auto;
            public HoldArea dropHold; // chạm-giữ trên nút "Thả bi"
            public SketchButton[] bets; // nút cược theo cfg.xSteps lúc nướng
            public TextMeshProUGUI[] betLocks; // chữ "n bi" trên nút cược chưa mở
            public SketchButton[] tray; // nút khay theo TrayKinds
            public TextMeshProUGUI[] trayCounts; // "×n" trên nút khay
            public GameObject trayEmpty; // "(trống)"
            public TextMeshProUGUI counter, legendText;
            public UiBar legendBar;
            public MachineRatesDialog ratesDialog;
            public LegendMilestoneDialog legendDialog;
            public MachineExpBar expBar; // thanh kinh nghiệm trên đầu máy (menu "PokiClash/Prefab/Máy bi/thanh kinh nghiệm")
            // ô quà ở đầu thanh mốc (menu "PokiClash/Prefab/Máy bi/mốc quà"): rương kit, hoặc icon bi/XP/sao kèm số
            public RectTransform giftBadge;
            public ChestIcon giftChest;
            public UnityEngine.UI.Image giftIcon;
            public TextMeshProUGUI giftCount;
            public UnityEngine.UI.Button giftButton; // chạm thanh hoặc ô quà: báo các mốc kế
            // nút tròn vẽ tay (menu "PokiClash/Prefab/Máy bi/nút tròn, viên cược, đèn vòm"; học nút vòm của máy tham khảo): ảnh vòm
            // của nút thả và nút thả liền (nền SketchButton để trong suốt), vòng đứt nhịp quanh nút thả khi giữ, ảnh viên cược theo
            // thứ tự bets, bóng đèn rời đặt khít bóng vẽ trên vòm tủ (chạy vòng, nhanh hơn khi đang thả, cả dãy nháy khi trúng két)
            public UnityEngine.UI.Image dropDome, autoDome, holdRing;
            public UnityEngine.UI.Image[] betTokens;
            public UnityEngine.UI.Image[] bulbs;
            // bản 2 (concept 2, GD_Claude/23, menu "PokiClash/Prefab/Máy bi: bố cục bản 2"): chỗ bảng số trên đỉnh vòm (bảng dựng lúc vào
            // màn đúng chỗ này, thanh kinh nghiệm không dời), khung khay (chỉ hiện rương bậc cao nhất kèm tổng số, chạm mở cả khay), viên
            // cược bấm đổi mức (thay cột cược), ảnh của viên. Bóng đèn bulbs khi đó là lớp sáng fx2_den_* phủ bóng vẽ sẵn trên thân máy.
            public RectTransform scoreSlot, trayFrame;
            public SketchButton betCycle;
            public UnityEngine.UI.Image betCycleArt;
            // bản 5 (2026-12-04, Editor/MachineV5Menu): bóng elip trên khay nằm phẳng trên mặt bàn, dưới rương chờ lơ lửng
            public UnityEngine.UI.Image trayShadow;
            // thanh túi bi (menu "PokiClash/Prefab/Máy bi: thanh túi bi, ô cấp tròn", 2026-11-27, học thanh "10/30" dưới nút thả của Clash of
            // Critters): phần tô trong khung đếm, neo phải = bi / trần túi (BallBag); chữ đếm ghi "bi/trần"
            public RectTransform bagFill;
            public UnityEngine.UI.Image bagFillImg;
            // tủ hải trình (menu "PokiClash/Prefab/Máy bi: hàng thanh dưới (hải trình)", 2026-11-30): vùng tô bắt đầu dưới vòng lỗ bi, phần
            // tô lộ ra từ tỉ lệ này của vùng (0 = cả vùng như bản cũ)
            public float bagFill0;
        }

        [SerializeField] Parts p;
        bool V2 => p.scoreSlot;
        static readonly Color BagFill = Theme.Hex("#ff8fc0"), BagFull = Theme.Hex("#ffa630");

        Board board;
        MachineBoard view;
        MachineScoreBoard score; // bảng số dưới thanh kinh nghiệm (dựng lúc vào màn)
        UnityEngine.UI.Button barBtn; // chạm thanh mốc (như ô quà)
        Rng rng;
        readonly List<(SketchButton b, TextMeshProUGUI lockText, int x)> xBtns = new List<(SketchButton, TextMeshProUGUI, int)>();

        int x = 1;
        bool upgradeAsked; // đã hỏi nâng rương bằng quảng cáo trong lần vào máy này
        bool holding;
        float holdTimer, time, saveTimer;
        double acc;
        int session; // số lần thả trong đợt này
        int autoLeft;
        int lvFrom = -1; // cấp lúc bắt đầu đợt / lúc mở rương, để báo "Lên cấp!" một lần sau cùng
        Reward bigReward; // mốc Huyền thoại vừa vượt trong đợt
        // banner vừa nhận ở mốc quà (người dùng 2026-12-02: mốc máy bi tặng banner tĩnh): popup "Banner mới!" cuối đợt, sau hộp "Huyền thoại!"
        readonly List<string> newBanners = new List<string>();
        bool ending, opening, leaving, dirty;
        float slowT; // còn bao lâu chạy chậm (rương vàng)
        int giftBusy; // quà mốc đang nhận: thanh giữ đầy, ô quà chưa đổi sang quà kế
        float giftPopT = -1, giftPunchT = -1, counterPopT = -1;
        float giftScale; // cỡ gốc của ô quà trong prefab (bản hải trình thu nhỏ ô); nhún quanh cỡ này
        string giftShown; // quà đang hiện ở ô quà (đổi thì nhún vào)
        int maxX; // mức cược cao nhất đang mở, để báo khi có đủ bi mở thêm mức
        float ringT, bulbStep, partyT; // vòng giữ nút; bước chạy đèn vòm; còn bao lâu cả dãy đèn nháy (trúng két)
        bool domeDown; // ảnh nút thả đang ở trạng thái lún (chữ dời theo nắp)
        readonly Dictionary<int, int> pegHits = new Dictionary<int, int>(); // bi id → số lần chạm đinh (tiếng cao dần)

        // nút thả: cược từ mức này dùng nắp vàng có sao (cùng mốc với bi vàng, MachineBoard.BallColor)
        const int BigBet = 5;
        static readonly Color Clear = new Color(1, 1, 1, 0);
        static readonly Dictionary<string, Sprite> art = new Dictionary<string, Sprite>();

        static Sprite Art(string n)
        {
            if (!art.TryGetValue(n, out var s) || !s) art[n] = s = App.Art ? App.Art.Get(n) : null;
            return s;
        }

        static void SetSprite(UnityEngine.UI.Image img, string n)
        {
            var s = Art(n);
            if (img && s && img.sprite != s) img.sprite = s;
        }

        // rương vàng: máy chạy chậm SlowScale lần trong SlowHold giây rồi nhanh dần lại trong SlowRamp giây, máng thả tạm ngừng;
        // mặt máy rung, vòng loé đôi, nhạc mừng ngắn. Chỉ rương vàng có những thứ này (tiếng và hình tỉ lệ với giá trị thật).
        public const float SlowScale = 0.3f, SlowHold = 0.45f, SlowRamp = 0.25f, ShakeAmp = 14f, ShakeTime = 0.4f;

        // cho công cụ thử
        public int Session => session;
        public bool Idle => session == 0 && !ending && !opening && board != null && board.balls.Count == 0;

        // đang thả: từ bi đầu của đợt tới khi đợt xong hẳn (cả lúc mở rương từ khay); trong lúc này chỉ nút thả nhận chạm
        bool Busy => session > 0 || ending || opening;

        static SaveData S => App.Save.Data;
        static GameData D => App.Data;

        // Dùng khi nướng prefab (Editor).
        public void Setup(Parts parts) => p = parts;

        public override void Enter(object args)
        {
            from = args as string;
            if (toIsland)
            {
                // bỏ nút Ra đảo (người dùng 2026-11-27: "bỏ nút ra đảo đi"): ra đảo Casino từ bản đồ sảnh
                toIsland.gameObject.SetActive(false);
                toIsland.SetOnClick(() =>
                {
                    if (Busy) return;
                    App.Router.Go(SceneIds.Casino);
                });
            }
            rng = new Rng(Rng.RandomSeed());
            board = new Board(Rng.RandomSeed()) { odds = D.Cfg.odds.Length > 0 ? D.Cfg.odds : null };
            view = p.machine;
            view.Bind(board);
            for (int i = 0; i < D.Cfg.rings.Count && i < S.rings.Length; i++)
            {
                view.RingReward(i, D.Cfg.rings[i]);
                view.SetRing(i, RingFill(i), true);
            }
            view.Hold.Down = StartHold;
            view.Hold.Up = () => holding = false;

            p.rates.SetOnClick(Rates);
            BindBets();
            if (p.betCycle) p.betCycle.SetOnClick(CycleBet);
            foreach (var b in p.tray) b.SetOnClick(OpenFromTray);
            p.drop.ClickSound = null;
            p.dropHold.Down = StartHold;
            p.dropHold.Up = () => holding = false;
            p.auto.SetOnClick(Auto);
            // bỏ nút thả liền (người dùng 2026-11-27: "bro cái thả liền 20 này đi"): thả bằng chạm / giữ nút thả
            p.auto.gameObject.SetActive(false);
            if (p.autoDome) p.autoDome.gameObject.SetActive(false);
            if (p.giftButton) p.giftButton.onClick.AddListener(GiftInfo);
            barBtn = p.legendBar.GetComponent<UnityEngine.UI.Button>();
            if (barBtn) barBtn.onClick.AddListener(GiftInfo);
            x = Progress.XBest(S, D.Cfg, lastX);
            maxX = Progress.XBest(S, D.Cfg, int.MaxValue);
            giftShown = null;
            if (p.expBar)
            {
                p.expBar.Bind();
                p.expBar.LeveledUp -= OnBarLevel;
                p.expBar.LeveledUp += OnBarLevel;
            }
            BuildScore();
            LiftHeader();
            BuildPushGlow();
            BuildBetNote();
            RefreshUi();
            view.SetMult(x, false);
            RebuildTray();
            TutorEnter();
        }

        // ---------- đầu máy, nút PUSH, bong bóng mốc cược (người dùng 2026-11-27) ----------

        // "đẩy các ô level và thanh kinh nghiệm lên": khối máy cao cố định, đứng giữa vùng nội dung, nên màn dài (18:9 trở lên) dư một
        // khoảng giữa thanh trên và đầu máy. Dời thanh kinh nghiệm (kèm ô cấp tròn) và nút Tỉ lệ lên theo khoảng dư thật, chừa HeaderGap px
        // dưới thanh trên; màn 9:16 không dư thì giữ chỗ cũ. Bảng số trên đỉnh vòm không dời.
        const float HeaderGap = 16, HeaderLiftMax = 150;
        Vector2 expHome, ratesHome;
        bool headerHome;

        void LiftHeader()
        {
            if (!p.expBar) return;
            var bar = (RectTransform)p.expBar.transform;
            var area = bar.parent ? bar.parent.parent as RectTransform : null; // khối máy → vùng nội dung (dưới thanh trên)
            if (!area) return;
            if (!headerHome)
            {
                expHome = bar.anchoredPosition;
                ratesHome = p.rates ? p.rates.Rect.anchoredPosition : Vector2.zero;
                headerHome = true;
            }
            bar.anchoredPosition = expHome;
            if (p.rates) p.rates.Rect.anchoredPosition = ratesHome;
            Canvas.ForceUpdateCanvases();
            // mép trên cao nhất của thanh và huy hiệu cấp (sao trên huy hiệu nhô quá thanh), toạ độ vùng nội dung
            float top = float.MinValue;
            var c = new Vector3[4];
            foreach (var g in bar.GetComponentsInChildren<UnityEngine.UI.Graphic>())
            {
                g.rectTransform.GetWorldCorners(c);
                top = Mathf.Max(top, area.InverseTransformPoint(c[1]).y);
            }
            if (top == float.MinValue) return;
            float lift = Mathf.Clamp(area.rect.yMax - top - HeaderGap, 0, HeaderLiftMax);
            bar.anchoredPosition = expHome + new Vector2(0, lift);
            if (p.rates) p.rates.Rect.anchoredPosition = ratesHome + new Vector2(0, lift);
        }

        // "làm nút ấn khi thả bóng to hơn chút nữa, làm nó sáng lên để người chơi biết là ấn được": nút PUSH to thêm PushGrow; quầng
        // sáng mềm cộng sáng (pk_g_quang, material UIAdditive) sau vòm, thở khi bấm được (hết bi / hết lượt đợt thì tắt).
        // Bản hải trình (2026-11-29 "nút thả bi chưa khớp với máy"): vòm là con cỡ cố định trong vùng bấm, MachineV2Menu đặt đúng cỡ trong
        // vành bánh lái vẽ trên tủ, nên không phóng nút lúc chạy (phóng thì vòm trồi lên dải đỏ, lệch phải); bản casino (vòm căng theo nút)
        // giữ cách cũ.
        const float PushGrow = 1.16f;
        Vector2 dropHome, dropPosHome;
        UnityEngine.UI.Image pushGlow;

        void BuildPushGlow()
        {
            if (!p.dropDome || !V2) return;
            var dr = p.drop.Rect;
            var dome = p.dropDome.rectTransform;
            bool fixedDome = dome.anchorMin == dome.anchorMax;
            if (!fixedDome)
            {
                if (dropHome == Vector2.zero)
                {
                    dropHome = dr.sizeDelta;
                    dropPosHome = dr.anchoredPosition;
                }
                // to lên từ chân nút (mép dưới đứng yên, khỏi đè thanh túi bi bên dưới)
                dr.sizeDelta = dropHome * PushGrow;
                dr.anchoredPosition = dropPosHome + new Vector2(0, dr.pivot.y * (dr.sizeDelta.y - dropHome.y));
            }
            if (pushGlow) return;
            var go = new GameObject("sang_nut", typeof(RectTransform), typeof(CanvasRenderer), typeof(UnityEngine.UI.Image));
            go.layer = dr.gameObject.layer;
            var rt = (RectTransform)go.transform;
            rt.SetParent(p.dropDome.transform.parent, false);
            rt.SetSiblingIndex(p.dropDome.transform.GetSiblingIndex()); // ngay sau vòm (dưới vòm)
            rt.anchorMin = rt.anchorMax = rt.pivot = new Vector2(0.5f, 0.5f);
            if (fixedDome)
            {
                // giữa vòm (vòm neo giữa vùng bấm, gốc ở chân vòm)
                rt.anchoredPosition = dome.anchoredPosition + (new Vector2(0.5f, 0.5f) - dome.pivot) * dome.sizeDelta;
                rt.sizeDelta = dome.sizeDelta * PushGrow * 1.45f;
            }
            else
            {
                rt.anchoredPosition = dome.anchoredPosition;
                rt.sizeDelta = dropHome * PushGrow * 1.45f;
            }
            pushGlow = go.GetComponent<UnityEngine.UI.Image>();
            pushGlow.sprite = Art("pk_g_quang");
            pushGlow.material = Resources.Load<Material>("UIAdditive");
            pushGlow.raycastTarget = false;
            pushGlow.color = new Color(1f, 0.82f, 0.36f, 0);
        }

        void UpdatePushGlow(bool ready)
        {
            if (!pushGlow) return;
            // bấm được: thở 1,0 ↔ 1,07, sáng 0,30 ↔ 0,62 (chu kỳ 1,6 giây); đang giữ thì sáng hẳn; không bấm được thì tắt dần
            float b = 0.5f + 0.5f * Mathf.Sin(time * Mathf.PI * 2 / 1.6f);
            float target = !ready ? 0 : holding ? 0.75f : 0.30f + 0.32f * b;
            var col = pushGlow.color;
            col.a = Mathf.MoveTowards(col.a, target, Time.unscaledDeltaTime * 3f);
            pushGlow.color = col;
            pushGlow.rectTransform.localScale = Vector3.one * (ready ? 1 + 0.07f * b : 1);
        }

        // "nút multiply khi đến giới hạn phải có 1 noti mốc sau yêu cầu bao nhiêu bi (ở ngay nút đó)" (học pbui_pinball_multi_popup của Clash
        // of Critters: ở mức cao nhất, bóng nổi trên nút ghi "Mốc sau" + số tiền + viên ×N kế): viên cược đang ở mức cao nhất đã mở mà còn
        // mức chưa đủ bi thì hiện bong bóng ngay trên viên "Mốc sau ×M / cần N bi"; nhún vào khi mới hiện, dập dềnh nhẹ; đang thả thì ẩn.
        RectTransform betNote;
        TextMeshProUGUI betNoteText;
        float betNoteT = -1;
        Vector2 betNoteHome;

        void BuildBetNote()
        {
            if (!p.betCycle || betNote) return;
            var br = p.betCycle.Rect;
            var parent = br.parent as RectTransform;
            if (!parent) return;
            var go = new GameObject("bao_moc_cuoc", typeof(RectTransform), typeof(CanvasRenderer), typeof(UnityEngine.UI.Image));
            go.layer = br.gameObject.layer;
            betNote = (RectTransform)go.transform;
            betNote.SetParent(parent, false);
            betNote.SetSiblingIndex(br.GetSiblingIndex() + 1);
            // giữa mép trên viên cược (viên neo trên trái), chân bong bóng chạm mép trên viên
            betNote.anchorMin = betNote.anchorMax = br.anchorMin;
            betNote.pivot = new Vector2(0.5f, 0);
            float cx = br.anchoredPosition.x + (0.5f - br.pivot.x) * br.rect.width;
            float topY = br.anchoredPosition.y + (1 - br.pivot.y) * br.rect.height;
            betNoteHome = new Vector2(cx, topY + 6);
            betNote.anchoredPosition = betNoteHome;
            betNote.sizeDelta = new Vector2(Mathf.Max(260, br.rect.width + 40), 104);
            var bg = go.GetComponent<UnityEngine.UI.Image>();
            Theme.SetSprite(bg, Sketch.Panel);
            bg.type = UnityEngine.UI.Image.Type.Sliced;
            bg.color = Theme.Hex("#4a1d5e");
            bg.raycastTarget = false;
            var tgo = new GameObject("chu", typeof(RectTransform), typeof(CanvasRenderer), typeof(TextMeshProUGUI));
            tgo.layer = go.layer;
            var tr = (RectTransform)tgo.transform;
            tr.SetParent(betNote, false);
            tr.anchorMin = Vector2.zero;
            tr.anchorMax = Vector2.one;
            tr.offsetMin = new Vector2(14, 8);
            tr.offsetMax = new Vector2(-14, -8);
            betNoteText = tgo.GetComponent<TextMeshProUGUI>();
            // chữ thường (Pangolin), không đậm (người dùng 2026-11-27: không dùng chữ đen đậm làm tiêu đề, chữ đậm khó nhìn)
            if (Theme.Body)
            {
                betNoteText.font = Theme.Body;
                betNoteText.fontSharedMaterial = Theme.Body.material;
            }
            betNoteText.fontSize = 28;
            betNoteText.enableAutoSizing = true;
            betNoteText.fontSizeMin = 18;
            betNoteText.fontSizeMax = 28;
            betNoteText.alignment = TextAlignmentOptions.Center;
            betNoteText.color = Theme.Hex("#f6eedb");
            betNoteText.lineSpacing = -8;
            betNoteText.raycastTarget = false;
            betNote.gameObject.SetActive(false);
        }

        // mức kế chưa đủ bi khi viên đang ở mức cao nhất đã mở; null: chưa tới giới hạn hoặc đã mở hết
        XStep NextLockedStep(List<int> allowed)
        {
            var steps = D.Cfg.xSteps;
            if (steps.Count == 0 || x != Progress.XBest(S, D.Cfg, int.MaxValue)) return null;
            return steps.Find(q => q.x > x && !allowed.Contains(q.x));
        }

        void RefreshBetNote(List<int> allowed, bool idle)
        {
            if (!betNote) return;
            var nx = idle ? NextLockedStep(allowed) : null;
            bool on = nx != null;
            if (on)
                betNoteText.text = Loc.F("Mốc sau ×{0}", nx.x) + "\n<color=#ffd44f>" + Loc.F("cần {0}", Ico.N(nx.balls, Ico.Ball)) + "</color>";
            if (on && !betNote.gameObject.activeSelf) betNoteT = 0; // mới hiện: nhún vào
            if (betNote.gameObject.activeSelf != on) betNote.gameObject.SetActive(on);
        }

        void AnimateBetNote(float dt)
        {
            if (!betNote || !betNote.gameObject.activeSelf) return;
            float s = 1;
            if (betNoteT >= 0)
            {
                betNoteT += dt;
                float k = betNoteT / 0.3f;
                s = k < 0.6f ? Mathf.Lerp(0.2f, 1.1f, k / 0.6f) : Mathf.Lerp(1.1f, 1, Mathf.Clamp01((k - 0.6f) / 0.4f));
                if (k >= 1) betNoteT = -1;
            }
            betNote.localScale = Vector3.one * s;
            betNote.anchoredPosition = betNoteHome + new Vector2(0, 4 * Mathf.Sin(time * Mathf.PI * 2 / 2.2f));
        }

        // ---------- hướng dẫn người mới (GD_Claude/25_FTUE.md bước C1–C7, F4–F6) ----------

        void TutorEnter()
        {
            Guide.Mark("machine.drop", p.drop);
            Guide.Mark("machine.exp", p.expBar);
            Guide.Mark("machine.legend", p.legendBar);
            Guide.Mark("machine.bet", p.betCycle ? p.betCycle : p.bets != null && p.bets.Length > 1 ? p.bets[1] : null);
            // máy bi lần đầu: 6 bi đầu có kết quả viết sẵn (lên cấp 2 ở bi thứ 5, rồi rương bạc), đường bi vẫn là vật lý thật
            if (!Tutorial.Done(S, Tutorial.Drop) && Tutorial.Starter(S, D) != null)
            {
                board.forced.Clear();
                foreach (var o in Tutorial.MachineOutcomes) board.forced.Enqueue(o);
                Guide.Force(Tutorial.Drop, "machine.drop", Loc.T("Chạm để thả một bi."));
                return;
            }
            TutorIdle(); // vào lại máy sau rương đầu mà chưa về sảnh
            if (!Tutorial.CoreDone(S)) return;
            if (!S.legendDone && Guide.Hint(Tutorial.Legend, "machine.legend",
                    Loc.F("Thả đủ {0} bi: nhận {1}, tướng Huyền thoại!", D.Cfg.legendMilestone, D.Hero(D.LegendMilestoneHero).name)))
                return;
            if (S.balls >= 40) Guide.Hint(Tutorial.Bet, "machine.bet", Loc.T("Cược ×2: tốn 2 bi mỗi lần, thưởng ×2. Nhanh hơn, không lời hơn."));
        }

        // bi đầu rơi: kinh nghiệm (C2), rồi giữ để thả liền (C3)
        void TutorLand()
        {
            if (Tutorial.Done(S, Tutorial.Exp) || !Tutorial.Done(S, Tutorial.Drop)) return;
            Guide.Note(Tutorial.Exp, "machine.exp", Loc.T("Kinh nghiệm! Cấp của bạn là cấp của mọi tướng."), 3.6f);
            Guide.Hint(Tutorial.Hold, "machine.drop", Loc.T("Giữ nút để thả liền."), 6);
        }

        // hết đợt thả, đã mở rương đầu (bi thứ 6): xong đoạn Máy Bi, chỉ đường về sảnh nâng Chiêu (C7). Gợi ý không chặn, không ép thả
        // hết bi (người dùng 2026-11-23): còn bi thì thả tiếp tuỳ ý, về sảnh lúc nào thì sảnh dẫn vào màn Tướng
        void TutorIdle()
        {
            if (!Tutorial.Done(S, Tutorial.Chest) || Tutorial.Done(S, Tutorial.NoBalls) || Busy || S.chests.Count > 0) return;
            var h = Tutorial.Starter(S, D);
            if (h == null) return;
            Guide.Hint(Tutorial.NoBalls, "bar.back", S.balls >= x
                ? Loc.F("Về sảnh nâng Chiêu cho {0}. Bi còn lại thả lúc nào cũng được.", h.name)
                : Loc.F("Về sảnh nâng Chiêu cho {0}.", h.name), 8);
        }

        // bảng số (chép bảng LED của máy tham khảo): chiếm chỗ thanh kinh nghiệm ở đầu máy (vòng cấp + rãnh), cao tới mép trên mặt
        // chơi; thanh dời lên vòm tủ, nằm trên bảng. Màn dùng lại thì giữ bảng cũ (thanh đã dời).
        void BuildScore()
        {
            if (!p.expBar) return;
            var bar = (RectTransform)p.expBar.transform;
            var block = bar.parent as RectTransform;
            var old = block ? block.Find("bang_so") : null;
            if (old)
            {
                score = old.GetComponent<MachineScoreBoard>();
                if (score) score.Clear();
                return;
            }
            if (!block || !view.FloatTextPrefab) return;
            if (V2)
            {
                // bản 2: bảng to trên đỉnh vòm, đúng chỗ dựng sẵn; thanh kinh nghiệm ở trên cùng, không dời
                var slot = p.scoreSlot;
                var sr = new Rect(slot.anchoredPosition.x - slot.pivot.x * slot.rect.width, -slot.anchoredPosition.y - (1 - slot.pivot.y) * slot.rect.height,
                    slot.rect.width, slot.rect.height);
                score = MachineScoreBoard.Build(block, sr, view.FloatTextPrefab);
                if (score) score.Rect.SetSiblingIndex(slot.GetSiblingIndex() + 1);
                return;
            }
            var ap = bar.anchoredPosition;
            var size = bar.rect.size;
            float y = -ap.y - 2;
            var r = new Rect(ap.x - 6, y, size.x + 12, MachineTop + 4 - y);
            score = MachineScoreBoard.Build(block, r, view.FloatTextPrefab);
            if (!score) return; // chưa có prefab bảng số: EXP bay thẳng lên thanh như cũ
            score.Rect.SetSiblingIndex(bar.GetSiblingIndex()); // thanh vẽ đè lên bảng
            bar.anchoredPosition = ap + new Vector2(0, size.y + 2);
        }

        // bản lưu đổi từ nơi khác (bảng thử, thanh trên): làm mới; khay chỉ dựng lại khi máy rảnh (trong đợt, rương bay vào rồi mới hiện)
        public override void Refresh()
        {
            RefreshUi();
            if (session == 0 && !ending && !opening) RebuildTray();
        }

        // nút cược dựng sẵn theo cfg.xSteps lúc nướng: gán lại mức và số bi cần có theo dữ liệu, nút thừa ẩn
        void BindBets()
        {
            var steps = D.Cfg.xSteps;
            // bản 2 trở đi: cột nút cược ẩn, viên / tấm cược bấm vòng theo cấu hình (xSteps thêm ×20, ×50 ngày 2026-12-04), nút thiếu không sao
            if (steps.Count > p.bets.Length && !p.betCycle)
                Debug.LogWarning($"[Máy bi] Prefab có {p.bets.Length} nút cược, cấu hình có {steps.Count} mức: nướng lại màn Máy bi (ghi đè)");
            xBtns.Clear();
            for (int i = 0; i < p.bets.Length; i++)
            {
                var b = p.bets[i];
                b.gameObject.SetActive(i < steps.Count);
                if (i >= steps.Count) continue;
                int bx = steps[i].x, need = steps[i].balls;
                b.name = "cuoc_x" + bx;
                b.SetText("×" + bx);
                b.SetOnClick(() => PickX(bx, need));
                p.betLocks[i].text = Ico.N(need, Ico.Ball);
                xBtns.Add((b, p.betLocks[i], bx));
            }
        }

        static int Need(int bx) => D.Cfg.xSteps.Find(q => q.x == bx)?.balls ?? 0;

        // nút cược chưa mở: mờ như nút tắt nhưng vẫn chạm được (báo cần bao nhiêu bi)
        static Color Locked => Color.Lerp(Theme.Paper, Theme.Paper3, 0.75f) * new Color(1, 1, 1, 0.75f);

        // ---------- giao diện ----------

        void RefreshUi()
        {
            if (board == null) return;
            var s = S;
            var allowed = Progress.XAllowed(s, D.Cfg);
            bool idle = !Busy;
            // bi tụt dưới mốc của mức đang chọn: hết đợt mới hạ (đợt đang chạy giữ nguyên cược), về mức cao nhất còn mở
            if (!allowed.Contains(x) && idle)
            {
                int nx = Progress.XBest(s, D.Cfg, x);
                App.Toasts.Show(Loc.F("Còn {0}, cược về ×{1} (×{2} cần có {3})", Ico.N(s.balls, Ico.Ball), nx, x, Ico.N(Need(x), Ico.Ball)), App.Art.Icon("ball"));
                x = lastX = nx;
            }
            // có đủ bi mở thêm mức: báo và nhún nút mới (như bảng "mốc tiếp theo" của máy tham khảo)
            if (idle)
            {
                int top = Progress.XBest(s, D.Cfg, int.MaxValue);
                if (top > maxX)
                {
                    App.Toasts.Show(Loc.F("Có {0}: mở cược ×{1}, thả nhanh hơn", Ico.N(s.balls, Ico.Ball), top), App.Art.Icon("ball"));
                    App.Audio.Play("pick", 0.7f, 1.2f);
                    var nb = p.betCycle ? p.betCycle : xBtns.Find(q => q.x == top).b;
                    if (nb) StartCoroutine(PopRect(nb.Rect, !p.betCycle && top == x ? 1.08f : 1f));
                }
                maxX = top;
            }
            view.SetMult(x, false);
            view.LowFlash = s.settings.lowFlash;
            if (p.expBar) p.expBar.Sync();
            int topX = D.Cfg.xSteps.Count > 0 ? D.Cfg.xSteps[D.Cfg.xSteps.Count - 1].x : 1;
            for (int i = 0; i < xBtns.Count; i++)
            {
                var (b, lockText, bx) = xBtns[i];
                bool ok = allowed.Contains(bx);
                var token = p.betTokens != null && i < p.betTokens.Length ? p.betTokens[i] : null;
                b.Interactable = true;
                b.Label.alpha = ok ? 1 : 0.6f;
                b.Rect.localScale = Vector3.one * (bx == x ? 1.08f : 1f);
                lockText.gameObject.SetActive(!ok);
                if (token)
                {
                    // viên cược vẽ tay: thường, đang chọn (vàng), mức cao nhất đang chọn (tím), khoá (xám có ổ khoá)
                    b.SetColor(Clear);
                    SetSprite(token, !ok ? "pk_cuoc_khoa" : bx != x ? "pk_cuoc" : bx == topX ? "pk_cuoc_max" : "pk_cuoc_chon");
                    b.Label.color = ok && bx == x && bx == topX ? Color.white : Theme.Text;
                    if (ok) b.Label.rectTransform.Stretch(10, 10, 10, 12);
                    else b.Label.rectTransform.Stretch(14, 16, 14, 52);
                    continue;
                }
                b.SetColor(!ok ? Locked : bx == x ? Theme.Yellow : Theme.Paper);
                if (ok) b.Label.rectTransform.Stretch(8, 4, 14, 14);
                else b.Label.rectTransform.Stretch(8, 0, 14, 40);
            }
            int max = D.Cfg.MaxPerDrop(s.level);
            if (p.betCycle)
            {
                // viên cược bản 2: một viên, chữ ×N, bấm đổi sang mức mở kế tiếp
                p.betCycle.SetColor(Clear);
                p.betCycle.SetText("×" + x);
                p.betCycle.Interactable = true;
                // bản hải trình: mức cược cao nhất là viên men đỏ (pk_v2_cuoc_max, ArtGen/Pachinko/v4/cat_duoi.py); thiếu ảnh thì giữ viên thường.
                // Bản 5 (2026-12-04): tấm cược nằm phẳng trên mặt bàn điều khiển (pk_v5_cuoc cắt từ bàn, bản men đỏ pk_v5_cuoc_max)
                if (p.betCycleArt)
                {
                    bool v5 = Art("pk_v5_cuoc");
                    string plain = v5 ? "pk_v5_cuoc" : "pk_v2_cuoc", top = v5 ? "pk_v5_cuoc_max" : "pk_v2_cuoc_max";
                    SetSprite(p.betCycleArt, x == topX && Art(top) ? top : plain);
                }
            }
            RefreshBetNote(allowed, idle);
            // thanh đếm bản 2 có icon bi ở đầu: chỉ số; bản cũ: câu đủ
            // thanh túi bi: bi đang có / trần túi (BallBag); vượt trần (quà, gói nạp) thì thanh đầy, đổi màu cam
            int cap = BallBag.Cap(s, D.Cfg, Game.SaveService.Now());
            p.counter.text = V2 ? $"{s.balls}/{cap}" : session > 0 ? Loc.F("Đợt này: {0}/{1}", session, max) : Loc.F("{0} · tốn {1}/lần", Ico.N(s.balls, Ico.Ball), Ico.N(x, Ico.Ball));
            if (p.bagFill)
            {
                float f = Mathf.Clamp01(s.balls / (float)Mathf.Max(1, cap));
                p.bagFill.anchorMax = new Vector2(p.bagFill0 + f * (1 - p.bagFill0), 1);
                p.bagFill.gameObject.SetActive(s.balls > 0);
            }
            if (p.bagFillImg) p.bagFillImg.color = s.balls >= cap ? BagFull : BagFill;
            p.auto.SetText(V2 ? Loc.F("Liền ×{0}", max) : p.autoDome ? Loc.F("Thả liền\n{0}", max) : Loc.F("Thả liền {0}", max)); // bản 2: chú thích dưới nút
            if (p.dropDome) p.drop.SetColor(Clear);
            else p.drop.SetColor(CanDrop() ? Theme.Red : Color.Lerp(Theme.Red, Theme.Paper3, 0.6f));
            if (p.autoDome) p.auto.SetColor(Clear);
            UpdateDomes(0);
            RefreshMilestone();
            Lock(!idle);
        }

        // khoá mọi nút trừ Thả bi / Thả liền (mờ, chạm im lặng), cả nút quay lại trên thanh trên; phím Back chặn ở OnBack.
        // Thanh mốc quà chỉ thôi nhận chạm, không mờ (vẫn chạy theo từng bi).
        void Lock(bool on)
        {
            if (p.rates) p.rates.Locked = on;
            foreach (var q in xBtns) q.b.Locked = on;
            if (p.betCycle) p.betCycle.Locked = on;
            foreach (var b in p.tray) b.Locked = on;
            if (p.giftButton) p.giftButton.interactable = !on;
            if (barBtn) barBtn.interactable = !on;
            if (App.Bars) App.Bars.LockBack(on);
            TrayRigs(!on);
        }

        // rương chờ trong khay (rig AtomSpine, GD_Claude/23): máy rảnh thì nhắc mở (nhún, lắc, nắp hé có sáng ấm lọt khe), các nút lệch
        // nhịp nhau cho khỏi nhảy cùng lúc; đang thả, đang mở thì chỉ đứng thở. Thiếu rig thì ảnh tĩnh như cũ.
        void TrayRigs(bool idle)
        {
            if (p.tray == null) return;
            for (int i = 0; i < p.tray.Length; i++)
            {
                var b = p.tray[i];
                if (!b || !b.gameObject.activeInHierarchy) continue;
                var ic = b.GetComponentInChildren<ChestIcon>(true);
                if (!ic || !ic.gameObject.activeSelf) continue; // bản 5: rương trong nút giấu, rương nhỏ trên khay chạy rig ở dưới
                // icon khay nướng sẵn trong prefab: gán bậc một lần trong lần chạy này (Kind, ảnh gen không lưu trong prefab)
                if (!ic.Bound || ic.Kind != TrayKinds[i]) ic.Bind(TrayKinds[i], ic.Rect.sizeDelta.x);
                ic.PlayRig(idle ? "nhac" : "cho", true, idle ? i * 1.07f : 0);
            }
            // rương nhỏ bản 5: rảnh thì rương quý nhất (hàng trước, bên trái) nhắc mở, còn lại đứng thở lệch nhịp
            int frontFirst = minis.Count(m => m && m.gameObject.activeSelf) >= 4 ? minis.Count(m => m && m.gameObject.activeSelf) / 2 : 0;
            for (int j = 0; j < minis.Count; j++)
            {
                var m = minis[j];
                if (!m || !m.gameObject.activeSelf) continue;
                m.PlayRig(idle && j == frontFirst ? "nhac" : "cho", true, j * 0.73f);
            }
        }

        // nút vòm: đang giữ thì nắp lún (chữ dời xuống theo nắp) và vòng đứt nhịp ra ngoài 0,4 giây một nhịp; hết bi hay hết lượt
        // đợt thì nắp xám; cược lớn nắp vàng có sao. Nút thả liền: đang thả liền thì nắp lún xanh ngọc.
        void UpdateDomes(float dt)
        {
            if (p.dropDome && V2)
            {
                // nút PUSH bản 2 (vòm sao vàng; lún, xám, hồng cược lớn). Nhịp của nút máy tham khảo: rảnh thì cứ 15 giây nhảy một lần
                // ở giây 13,48 (cao ×1,038 → 0,988 → 1,027 → 1 trong 0,42 giây); đang giữ thì ảnh lún, thấp thêm chút
                bool down = holding;
                bool ready = CanDrop();
                SetSprite(p.dropDome, down ? "pk_push_lun" : !ready ? "pk_push_het" : x >= BigBet ? "pk_push_lon" : "pk_push_thuong");
                float sy = 1;
                if (down) sy = 0.96f;
                else if (ready && session == 0)
                {
                    float c = time % 15f - 13.48f;
                    if (c >= 0 && c < 0.42f) sy = MachineFx.Curve(PushHop, c);
                }
                var dr = p.dropDome.rectTransform;
                dr.localScale = new Vector3(1 + (1 - sy) * 0.4f, sy, 1);
                UpdatePushGlow(ready);
            }
            else if (p.dropDome)
            {
                bool down = holding;
                SetSprite(p.dropDome, down ? "pk_nut_tha_nhan" : !CanDrop() ? "pk_nut_tha_het" : x >= BigBet ? "pk_nut_tha_lon" : "pk_nut_tha");
                if (down != domeDown && p.drop.Label)
                {
                    float shift = p.drop.Rect.rect.height * 0.08f; // nắp lún: tâm nắp xuống khoảng 8 % chiều cao nút
                    p.drop.Label.rectTransform.anchoredPosition += new Vector2(0, down ? -shift : shift);
                    domeDown = down;
                }
            }
            if (p.holdRing)
            {
                bool on = holding;
                if (p.holdRing.gameObject.activeSelf != on) p.holdRing.gameObject.SetActive(on);
                if (on)
                {
                    ringT += dt;
                    float k = ringT % 0.4f / 0.4f;
                    p.holdRing.rectTransform.localScale = Vector3.one * (1 + 0.3f * k);
                    p.holdRing.color = new Color(Theme.Yellow.r, Theme.Yellow.g, Theme.Yellow.b, 0.95f * (1 - k));
                }
                else ringT = 0;
            }
            if (p.autoDome) SetSprite(p.autoDome, V2 ? (autoLeft > 0 ? "pk_v2_lien_bat" : "pk_v2_lien") : autoLeft > 0 ? "pk_nut_lien_bat" : "pk_nut_lien");
        }

        static readonly float[] PushHop = { 0, 1, 0.1f, 1.038f, 0.2f, 0.988f, 0.31f, 1.027f, 0.42f, 1 };

        // ---------- kịch bản đèn vòm (GD_Claude/23 giai đoạn 2) ----------
        // nền theo trạng thái: hết bi / hết lượt thì chạy chậm, thưa (1 bóng trong 5); sẵn sàng thì cứ ba bóng sáng một chạy 3,5 bước/giây
        // (cược lớn 6) và mỗi 6 giây một đợt sóng quét qua cả dãy; đang thả 9 bước/giây. Đè lên trên là đợt diễn một lần: quét (ô EXP),
        // toả từ giữa hai lần (rương gỗ, bạc), dồn từ hai đầu vào giữa rồi nháy (lên cấp), nháy xen vàng hồng (jackpot, partyT).
        enum BulbShow { None, Sweep, Center, Fill, Tease }
        BulbShow show;
        float showT, waveT;

        void Show(BulbShow s)
        {
            if (partyT > 0 && s != BulbShow.Tease) return; // đang nháy jackpot: để yên
            show = s;
            showT = 0;
        }

        void UpdateBulbs(float dt)
        {
            if (p.bulbs == null || p.bulbs.Length == 0) return;
            int n = p.bulbs.Length;
            bool low = S.settings.lowFlash;
            bool ready = CanDrop();
            bulbStep += dt * (session > 0 ? 9 : !ready ? 1.5f : x >= BigBet ? 6 : 3.5f);
            if (partyT > 0) partyT -= dt;
            waveT += dt;
            if (show != BulbShow.None) showT += dt;
            int step = (int)bulbStep;
            for (int i = 0; i < n; i++)
            {
                var b = p.bulbs[i];
                if (!b) continue;
                if (!b.gameObject.activeSelf) b.gameObject.SetActive(true);
                int lit = 0; // 0 tắt, 1 vàng, 2 hồng
                if (partyT > 0)
                {
                    // jackpot: hai nửa dãy đổi màu cho nhau 8 lần/giây (giảm nhấp nháy: 3 lần/giây, cả dãy sáng)
                    int ph = (int)(partyT * (low ? 3 : 8));
                    lit = low ? (ph % 2 == 0 ? 1 : 2) : ((i + ph) % 2 == 0 ? 1 : 2);
                }
                else if (show == BulbShow.Tease)
                {
                    // báo trước jackpot: đèn dồn về giữa ngày càng nhanh
                    float sp = 10 + showT * 30;
                    int mid = n / 2, d = Mathf.Abs(i - mid);
                    lit = ((int)(showT * sp) - d) % 3 == 0 ? 1 : 0;
                    if (showT > 1.6f) show = BulbShow.None;
                }
                else if (show == BulbShow.Sweep)
                {
                    float head = showT / 0.5f * (n + 3);
                    float g = head - i;
                    lit = g >= 0 && g < 3 ? 1 : 0;
                    if (showT > 0.6f) show = BulbShow.None;
                }
                else if (show == BulbShow.Center)
                {
                    float r = showT % 0.45f / 0.45f * (n / 2 + 2);
                    float d = Mathf.Abs(i - (n - 1) / 2f);
                    lit = Mathf.Abs(d - r) < 1.2f ? 2 : 0;
                    if (showT > 0.9f) show = BulbShow.None;
                }
                else if (show == BulbShow.Fill)
                {
                    float f = showT / 0.6f * (n / 2 + 1);
                    float d = Mathf.Min(i, n - 1 - i);
                    lit = showT < 0.6f ? (d < f ? 1 : 0) : ((int)((showT - 0.6f) * (low ? 3 : 8)) % 2 == 0 ? 1 : 0);
                    if (showT > 1.1f) show = BulbShow.None;
                }
                else if (session == 0 && ready && waveT % 6f < 0.6f)
                {
                    // rảnh mà còn bi: sóng quét qua cả dãy mỗi 6 giây, mời thả
                    float g = waveT % 6f / 0.6f * (n + 3) - i;
                    lit = g >= 0 && g < 3 ? 2 : (((i - step) % 3 + 3) % 3 == 0 ? 1 : 0);
                }
                else if (V2 && (ready || session > 0))
                {
                    // bản 2: hai nhóm xen kẽ như vòm 87 bóng của máy tham khảo (bản đục 2026-11-20). Rảnh: chu kỳ 1,43 giây (cả hai
                    // nhóm 0,31 → A 0,54 → B 0,54); đang thả: 0,5 giây (A 0,2 → tối 0,05 → B 0,2 → tối 0,05). Cứ 5 bóng một bóng hồng.
                    int g;
                    if (session > 0)
                    {
                        float c = time % 0.5f;
                        g = c < 0.2f ? 0 : c < 0.25f ? -1 : c < 0.45f ? 1 : -1;
                    }
                    else
                    {
                        float c = time % 1.43f;
                        g = c < 0.31f ? 2 : c < 0.85f ? 0 : c < 1.39f ? 1 : 2;
                    }
                    lit = g == 2 || g >= 0 && i % 2 == g ? (i % 5 == 2 ? 2 : 1) : 0;
                }
                else
                {
                    int every = ready || session > 0 ? 3 : 5;
                    lit = ((i - step) % every + every) % every == 0 ? (i % 2 == 0 ? 1 : 2) : 0;
                }
                if (V2)
                {
                    // lớp sáng phủ bóng vẽ sẵn: tắt là trong suốt
                    SetSprite(b, lit == 2 ? "fx2_den_hong" : "fx2_den_vang");
                    float a = lit == 0 ? 0 : 1;
                    if (b.color.a != a) b.color = new Color(1, 1, 1, a);
                }
                else SetSprite(b, lit == 0 ? "pk_den_tat" : lit == 1 ? "pk_den_sang" : "pk_den_sang_hong");
            }
        }

        // ---------- báo trước jackpot, đèn chạy qua ô (GD_Claude/23 giai đoạn 2, 3) ----------
        // kết quả mỗi bi đã chọn trước (Ball.target), nên biết trước bi nào vào ô rương vàng: còn khoảng 0,6 giây (bi xuống thấp)
        // thì đèn dồn về giữa, máy chậm dần, khối máy phóng to nhẹ về phía ô, tiếng tích tắc cao dần. Bi rơi đúng ô đó (thật, không phải
        // "suýt trúng"). Thả một bi (không thả liền) thì đèn chạy qua các ô khi bi xuống thấp, dừng ở ô thật lúc bi rơi.
        readonly HashSet<int> teased = new HashSet<int>();
        int rolledFor = -1;
        float teaseT, tickT, tickPitch;
        RectTransform zoomRoot;
        Vector2 zoomPos0, zoomPivot;
        Vector3 zoomScale0;
        float zoomCur = 1, zoomWant = 1;
        const float TeaseY = 175, RollY = 260, ZoomMax = 1.06f; // RollY: bắt đầu chạy qua ô khi bi còn cách miệng ô chừng này (khoảng 0,7 giây)

        int GoldSlot()
        {
            for (int i = 0; i < board.slots.Count; i++)
                if (board.slots[i].reward == SlotKind.ChestGold) return i;
            return -1;
        }

        void WatchBalls(float dt)
        {
            int gold = GoldSlot();
            Ball single = board.balls.Count == 1 ? board.balls[0] : null;
            foreach (var b in board.balls)
            {
                if (b.lane >= 0 || b.target < 0 || b.target >= board.slots.Count) continue;
                var sl = board.slots[b.target];
                if (b.target == gold && !teased.Contains(b.id) && b.y > sl.y0 - TeaseY)
                {
                    teased.Add(b.id);
                    StartTease(b.target);
                }
            }
            // đèn chạy qua ô: chỉ khi một bi (thả liền nhiều bi thì rối), bi không vào ô jackpot (đã có báo trước riêng)
            if (single != null && single.lane < 0 && single.target >= 0 && single.target < board.slots.Count && single.target != gold &&
                rolledFor != single.id && single.y > board.slots[single.target].y0 - RollY)
            {
                rolledFor = single.id;
                view.StartRoll();
            }
            if (teaseT > 0)
            {
                teaseT -= dt;
                tickT -= dt;
                if (tickT <= 0)
                {
                    tickT = 0.085f;
                    tickPitch = Mathf.Min(2f, tickPitch + 0.07f);
                    App.Audio.Play("counter", 0.5f, tickPitch);
                }
            }
            UpdateZoom(dt);
        }

        void OnBarLevel() => Show(BulbShow.Fill);

        void StartTease(int slot)
        {
            Show(BulbShow.Tease);
            teaseT = 0.75f;
            tickT = 0;
            tickPitch = 1f;
            Haptics.Play(Haptic.Peg);
            if (!S.settings.lowFlash) ZoomTo(slot, ZoomMax);
        }

        // phóng khối máy quanh miệng ô (giữ điểm đó đứng yên); scale 1 = trả về
        void ZoomTo(int slot, float scale)
        {
            if (!zoomRoot)
            {
                zoomRoot = view ? view.Root.parent as RectTransform : null;
                if (!zoomRoot) return;
                zoomPos0 = zoomRoot.anchoredPosition;
                zoomScale0 = zoomRoot.localScale;
            }
            if (slot >= 0 && slot < board.slots.Count)
            {
                var sl = board.slots[slot];
                zoomPivot = zoomRoot.InverseTransformPoint(view.World((sl.x0 + sl.x1) / 2, sl.y0));
            }
            zoomWant = scale;
        }

        void UpdateZoom(float dt)
        {
            if (!zoomRoot || Mathf.Approximately(zoomCur, zoomWant)) return;
            zoomCur = Mathf.MoveTowards(zoomCur, zoomWant, dt * (zoomWant > zoomCur ? 0.12f : 0.1f));
            zoomRoot.localScale = zoomScale0 * zoomCur;
            zoomRoot.anchoredPosition = zoomPos0 + (1 - zoomCur) * zoomPivot;
        }

        // thanh mốc: mốc Huyền thoại cho tới khi nhận (vừa vượt trong đợt thì đứng đầy tới hộp "Huyền thoại!" cuối đợt),
        // rồi mốc quà đang chạy; lúc đang nhận quà thì giữ đầy
        void RefreshMilestone()
        {
            var s = S;
            var cfg = D.Cfg;
            bool legend = !s.legendDone || bigReward != null;
            var g = Pachinko.GiftNow(s, cfg);
            bool gifts = !legend && g != null && p.giftBadge;
            p.legendBar.gameObject.SetActive(legend || gifts);
            p.legendText.gameObject.SetActive(!legend && !gifts);
            if (p.giftBadge) p.giftBadge.gameObject.SetActive(legend || gifts);
            if (legend)
            {
                int need = cfg.legendMilestone;
                p.legendBar.Set(Mathf.Min(s.ballsSpent, need), need, 0, V2 ? Ico.N(Mathf.Min(s.ballsSpent, need) + "/" + need, Ico.Ball) : Loc.F("Huyền thoại: {0}", Ico.N(Mathf.Min(s.ballsSpent, need) + "/" + need, Ico.Ball)));
                ShowGift("legend", null);
            }
            else if (gifts)
            {
                if (giftBusy > 0) p.legendBar.Set(1, 1, 0, Loc.T("Nhận quà!"));
                else
                {
                    p.legendBar.Set(s.gift, g.n, 0, V2 ? Ico.N(s.gift + "/" + g.n, Ico.Ball) : Loc.F("{0}: {1}", Pachinko.GiftLabel(g), Ico.N(s.gift + "/" + g.n, Ico.Ball))); // bản 2: thanh hẹp, quà đã vẽ ở ô quà
                    ShowGift(g.k + s.giftTier, g);
                }
            }
            else p.legendText.text = LegendDoneText(D);
        }

        // ô quà ở đầu thanh mốc: rương (kit Ruong) hoặc icon kèm số; đổi quà thì nhún vào
        void ShowGift(string key, GiftStep g)
        {
            if (!p.giftBadge || key == giftShown) return;
            bool first = giftShown == null;
            giftShown = key;
            bool chest = g != null && g.k.StartsWith("chest");
            bool banner = g is BannerGiftStep; // mốc banner: cờ, không số
            if (p.giftChest)
            {
                p.giftChest.gameObject.SetActive(chest);
                if (chest) p.giftChest.Bind(Pachinko.FromKey(g.k), p.giftChest.Rect.sizeDelta.x);
            }
            if (p.giftIcon)
            {
                p.giftIcon.gameObject.SetActive(!chest);
                if (banner) p.giftIcon.sprite = App.Art.HasArt("v4_flag") ? App.Art.Get("v4_flag") : App.Art.Icon("crown");
                else if (!chest) p.giftIcon.sprite = App.Art.Icon(g == null ? "star" : g.k == "balls" ? "ball" : "exp");
            }
            if (p.giftCount)
            {
                p.giftCount.gameObject.SetActive(g != null && !chest && !banner);
                if (g != null && !chest && !banner) p.giftCount.text = "+" + g.v;
            }
            if (!first) giftPopT = 0;
        }

        // chạm thanh mốc: báo các mốc kế (bi còn phải thả tính dồn)
        void GiftInfo()
        {
            if (Busy) return;
            var s = S;
            var cfg = D.Cfg;
            if (!s.legendDone)
            {
                App.Toasts.Show(Loc.F("Thả thêm {0}: chắc chắn ra tướng Huyền thoại. Sau đó là các mốc quà.", Ico.N(Mathf.Max(0, cfg.legendMilestone - s.ballsSpent), Ico.Ball)), App.Art.Icon("star"));
                return;
            }
            if (cfg.gifts.Count == 0) return;
            var parts = new List<string>();
            int left = 0;
            bool bannerNear = false;
            for (int i = 0; i < Mathf.Min(3, cfg.gifts.Count); i++)
            {
                var g = Pachinko.GiftAt(s, cfg, i);
                left += i == 0 ? g.n - s.gift : g.n;
                parts.Add(Loc.F("{0} sau {1}", Pachinko.GiftLabel(g), Ico.N(left, Ico.Ball)));
                bannerNear |= g is BannerGiftStep;
            }
            // banner mốc kế (còn xa): báo mốc thứ mấy
            var nb = Profile.MachineLeft(s).FirstOrDefault();
            if (nb != null && !bannerNear)
                parts.Add(Loc.F("Banner {0} ở mốc quà thứ {1} (đang ở mốc {2})", Loc.T(nb.name), nb.machine, s.giftTier + 1));
            App.Toasts.Show(Loc.T("Mốc quà: ") + string.Join(" · ", parts), App.Art.Icon("chest"));
        }

        static readonly float[] GiftPop = { 0, 1, 0.08f, 1.35f, 0.25f, 0.92f, 0.4f, 1 };

        IEnumerator PopRect(RectTransform rt, float rest)
        {
            for (float t = 0; t < 0.4f && rt; t += Time.unscaledDeltaTime)
            {
                rt.localScale = Vector3.one * rest * MachineFx.Curve(GiftPop, t);
                yield return null;
            }
            if (rt) rt.localScale = Vector3.one * rest;
        }

        public static string LegendDoneText(GameData d) => Loc.F("Đã nhận {0}. Từ giờ Huyền thoại rất hiếm.", d.Hero(d.LegendMilestoneHero).name);

        // viên cược bản 2: bấm thì sang mức mở kế tiếp (hết thì về ×1); viên nhún như nút cược máy tham khảo (cao 0,9 → 1,1 → 1 trong
        // 0,167 giây). Còn mức chưa đủ bi: lúc quay về ×1 báo mức kế cần bao nhiêu bi.
        void CycleBet()
        {
            if (Busy) return;
            var allowed = Progress.XAllowed(S, D.Cfg);
            var steps = D.Cfg.xSteps;
            if (steps.Count == 0) return;
            int i = steps.FindIndex(q => q.x == x);
            int next = -1;
            for (int k = i + 1; k < steps.Count; k++)
                if (allowed.Contains(steps[k].x))
                {
                    next = k;
                    break;
                }
            if (next < 0)
            {
                var locked = steps.Find(q => !allowed.Contains(q.x));
                if (locked != null) App.Toasts.Show(Loc.F("Có {0} để mở ×{1} (đang có {2})", Ico.N(locked.balls, Ico.Ball), locked.x, Ico.N(S.balls, Ico.Ball)), App.Art.Icon("ball"));
                next = 0;
            }
            PickX(steps[next].x, steps[next].balls);
            StartCoroutine(BetSquash(p.betCycle.Rect));
        }

        static IEnumerator BetSquash(RectTransform r)
        {
            for (float t = 0; t < 0.167f; t += Time.unscaledDeltaTime)
            {
                float k = t / 0.167f;
                float sy = k < 0.4f ? Mathf.Lerp(1, 0.9f, k / 0.4f) : k < 0.75f ? Mathf.Lerp(0.9f, 1.1f, (k - 0.4f) / 0.35f) : Mathf.Lerp(1.1f, 1, (k - 0.75f) / 0.25f);
                r.localScale = new Vector3(1 + (1 - sy) * 0.5f, sy, 1);
                yield return null;
            }
            r.localScale = Vector3.one;
        }

        // hạ cược về mức cao nhất còn đủ bi cho một lần thả; false nếu đang ở ×1
        bool LowerBet()
        {
            var steps = D.Cfg.xSteps;
            var allowed = Progress.XAllowed(S, D.Cfg);
            var pick = steps.Where(q => q.x < x && q.x <= S.balls && allowed.Contains(q.x)).OrderByDescending(q => q.x).FirstOrDefault();
            if (pick == null) return false;
            PickX(pick.x, pick.balls);
            App.Toasts.Show(Loc.F("Đã hạ cược ×{0}", pick.x), App.Art.Icon("ball"));
            return true;
        }

        void PickX(int bx, int need)
        {
            if (Busy) return; // nút đã khoá, chặn thêm cho công cụ bấm hộ
            if (!Progress.XAllowed(S, D.Cfg).Contains(bx))
            {
                App.Audio.Play("machineDeny");
                App.Toasts.Show(Loc.F("Cần có {0} để mở ×{1} (đang có {2})", Ico.N(need, Ico.Ball), bx, Ico.N(S.balls, Ico.Ball)), App.Art.Icon("ball"));
                return;
            }
            bool changed = bx != x;
            x = lastX = bx;
            // số trên ô nhún theo cược mới, chữ "×N" to nổi giữa máy (như bảng hệ số bật lên của máy tham khảo)
            view.SetMult(x);
            RefreshUi();
            if (!changed) return;
            view.Float(Board.BW / 2, Board.BH * 0.4, "×" + x, Theme.Hex("#f39a2d"), 64);
            App.Audio.Play("bet", 0.8f, 0.9f + Mathf.Min(x, 10) * 0.03f);
        }

        // khay "Rương chờ": đếm theo loại, vàng trên cùng; chạm để mở. Nút loại không có rương ẩn, nút còn lại xếp từ trên xuống.
        void RebuildTray()
        {
            if (board == null) return;
            if (p.trayFrame)
            {
                // bản 2: khung khay chỉ hiện rương bậc cao nhất đang có, số là tổng rương trong khay (chạm mở cả khay)
                int total = S.chests.Count, first = -1;
                for (int i = 0; i < TrayKinds.Length && i < p.tray.Length; i++)
                {
                    string key = Pachinko.Key(TrayKinds[i]);
                    bool has = S.chests.Any(c => c.kind == key);
                    if (has && first < 0) first = i;
                    var b = p.tray[i];
                    b.gameObject.SetActive(has && first == i);
                    if (first != i) continue;
                    p.trayCounts[i].text = "×" + total;
                    // nằm thẳng trên ván gỗ của khung: bỏ nền giấy của nút, rương vào giữa khung (bù chỗ icon lệch trong nút)
                    b.SetColor(Clear);
                    var ic = b.GetComponentInChildren<ChestIcon>(true);
                    if (p.trayShadow)
                    {
                        CoverTray(b, ic, i);
                        continue;
                    }
                    if (ic)
                    {
                        Vector2 off = b.Rect.InverseTransformPoint(ic.Rect.TransformPoint(ic.Rect.rect.center));
                        off -= b.Rect.rect.center;
                        b.Rect.anchoredPosition = new Vector2(-off.x * b.Rect.localScale.x, TrayLift);
                    }
                }
                p.trayEmpty.SetActive(first < 0);
                if (p.trayShadow) TrayMinis();
                TrayRigs(!Busy);
                return;
            }
            float y = -48;
            int shown = 0;
            for (int i = 0; i < TrayKinds.Length && i < p.tray.Length; i++)
            {
                string key = Pachinko.Key(TrayKinds[i]);
                int n = S.chests.Count(c => c.kind == key);
                var b = p.tray[i];
                b.gameObject.SetActive(n > 0);
                if (n == 0) continue;
                b.Rect.anchoredPosition = new Vector2(0, y);
                p.trayCounts[i].text = "×" + n;
                y -= 124;
                shown++;
            }
            p.trayEmpty.SetActive(shown == 0);
            TrayRigs(!Busy);
        }

        // bản 5 (người dùng 2026-12-04: "khi nhận quà thì rương lơ lửng ở trên kiểu 3D"; lượt 2: "phần rương ở trên ô phần quà làm nhỏ đi,
        // để vài cái vào, nếu vượt quá 5 để 5 cái, nhỏ nhỏ, mờ thôi nhưng đừng mờ quá"): khay nằm phẳng trên mặt bàn, trên khay lơ lửng tối đa
        // MiniMax rương nhỏ (mỗi rương chờ một cái, quý trước; từ 4 cái xếp hai hàng, hàng sau cao hơn, nhỏ hơn), mờ MiniAlpha, nhấp nhô
        // lệch nhịp; còn nhiều hơn thì chữ "+n" nhỏ. Nút khay (bậc cao nhất) giấu hình, phủ cả khay để chạm mở như cũ. Bóng elip trên khay
        // nở theo số rương, co lại, nhạt đi khi rương lên cao; khay trống thì tắt bóng. Ghép thử: ArtGen/Pachinko/v5/xem_v5.py --ban.
        const float TrayLift = 6;
        const int MiniMax = 5;
        const float MiniAlpha = 0.8f, MiniBase = 6, MiniBack = 30, MiniBackScale = 0.88f, MiniBob = 7;
        readonly List<ChestIcon> minis = new List<ChestIcon>();
        readonly List<Vector2> miniAt = new List<Vector2>();
        RectTransform miniBox;
        TextMeshProUGUI miniMore;
        Vector2 miniShadow = Vector2.one;

        // nút khay bản 5: giấu rương to và số trong nút; vùng chạm phủ khay_ruong và cả khay bên dưới
        void CoverTray(SketchButton b, ChestIcon ic, int i)
        {
            if (ic && ic.gameObject.activeSelf) ic.gameObject.SetActive(false);
            if (p.trayCounts[i] && p.trayCounts[i].gameObject.activeSelf) p.trayCounts[i].gameObject.SetActive(false);
            var parent = b.Rect.parent as RectTransform;
            if (!parent) return;
            var pr = parent.rect;
            float xMin = pr.xMin, xMax = pr.xMax, yMin = pr.yMin, yMax = pr.yMax;
            if (p.trayFrame)
            {
                var c = new Vector3[4];
                p.trayFrame.GetWorldCorners(c);
                foreach (var w in c)
                {
                    Vector2 l = parent.InverseTransformPoint(w);
                    xMin = Mathf.Min(xMin, l.x);
                    xMax = Mathf.Max(xMax, l.x);
                    yMin = Mathf.Min(yMin, l.y);
                    yMax = Mathf.Max(yMax, l.y);
                }
            }
            float s = Mathf.Max(1e-3f, b.Rect.localScale.x);
            b.Rect.anchorMin = b.Rect.anchorMax = b.Rect.pivot = new Vector2(0.5f, 0.5f);
            b.Rect.anchoredPosition = new Vector2((xMin + xMax) / 2, (yMin + yMax) / 2) - pr.center;
            b.Rect.sizeDelta = new Vector2(xMax - xMin, yMax - yMin) / s;
        }

        void TrayMinis()
        {
            var host = p.tray != null && p.tray.Length > 0 && p.tray[0] ? p.tray[0].Rect.parent as RectTransform : null;
            if (!host || !p.trayFrame) return;
            if (!miniBox)
            {
                var go = new GameObject("ruong_nho", typeof(RectTransform), typeof(CanvasGroup));
                go.layer = host.gameObject.layer;
                miniBox = (RectTransform)go.transform;
                miniBox.SetParent(host, false);
                miniBox.SetAsFirstSibling(); // sau nút khay (vùng chạm), không chặn chạm
                var cg = go.GetComponent<CanvasGroup>();
                cg.alpha = MiniAlpha;
                cg.blocksRaycasts = false;
                cg.interactable = false;
            }
            // hộp trùng khay (tâm = tâm khay), toạ độ rương tính từ tâm khay
            miniBox.anchorMin = miniBox.anchorMax = miniBox.pivot = new Vector2(0.5f, 0.5f);
            miniBox.localScale = Vector3.one;
            miniBox.sizeDelta = p.trayFrame.rect.size;
            miniBox.position = TrayPoint();
            var kinds = S.chests.OrderBy(q => Rank(q.kind)).Take(MiniMax).Select(q => Pachinko.FromKey(q.kind)).ToList();
            int n = kinds.Count;
            float w = n <= 1 ? 66 : n == 2 ? 60 : n <= 4 ? 56 : 54;
            int front = n >= 4 ? (n + 1) / 2 : n, back = n - front;
            miniAt.Clear();
            // thứ tự vẽ: hàng sau (rương kém hơn) trước, hàng trước sau
            for (int j = 0; j < n; j++)
            {
                bool isBack = j < back;
                var kind = isBack ? kinds[front + j] : kinds[j - back];
                if (minis.Count <= j)
                {
                    var r = MachineBoard.ChestIcon(miniBox, kind, w);
                    minis.Add(r ? r.GetComponent<ChestIcon>() : null);
                }
                var ic = minis[j];
                if (!ic) continue;
                ic.gameObject.SetActive(true);
                if (ic.Kind != kind || !ic.Bound || !Mathf.Approximately(ic.Rect.sizeDelta.x, w)) ic.Bind(kind, w);
                ic.transform.SetSiblingIndex(j);
                float sc = isBack ? MiniBackScale : 1;
                float h = ic.Rect.sizeDelta.y * sc;
                var at = isBack
                    ? new Vector2((j - (back - 1) / 2f) * (w + 6), MiniBase + MiniBack + h / 2)
                    : new Vector2((j - back - (front - 1) / 2f) * (w + 4), MiniBase + h / 2);
                var rt = ic.Rect;
                rt.anchorMin = rt.anchorMax = rt.pivot = new Vector2(0.5f, 0.5f);
                rt.localScale = Vector3.one * sc;
                rt.anchoredPosition = at;
                miniAt.Add(at);
            }
            for (int j = n; j < minis.Count; j++)
                if (minis[j] && minis[j].gameObject.activeSelf)
                {
                    minis[j].StopRig();
                    minis[j].gameObject.SetActive(false);
                }
            miniShadow = n <= 1 ? new Vector2(0.65f, 1) : n == 2 ? new Vector2(1.2f, 1) : n == 3 ? new Vector2(1.5f, 1) : new Vector2(1.5f, 1.35f);
            // còn nhiều rương hơn số hiện: "+n" nhỏ ở góc trên phải đám rương
            int more = S.chests.Count - n;
            if (more > 0 && !miniMore && view && view.FloatTextPrefab)
            {
                miniMore = Ui.Spawn(view.FloatTextPrefab, miniBox);
                miniMore.name = "them";
                miniMore.font = Theme.Title;
                var ol = Theme.Outlined(Theme.Title, 0.3f);
                miniMore.fontSharedMaterial = ol ? ol : Theme.Title.material;
                miniMore.fontSize = 30;
                miniMore.fontStyle = FontStyles.Normal;
                miniMore.color = Theme.Hex("#fff3c4");
                miniMore.alignment = TextAlignmentOptions.Left;
                miniMore.textWrappingMode = TextWrappingModes.NoWrap;
                miniMore.raycastTarget = false;
                var tr = miniMore.rectTransform;
                tr.anchorMin = tr.anchorMax = new Vector2(0.5f, 0.5f);
                tr.pivot = new Vector2(0, 0.5f);
                tr.sizeDelta = new Vector2(80, 40);
            }
            if (miniMore)
            {
                miniMore.gameObject.SetActive(more > 0);
                miniMore.text = "+" + more;
                miniMore.transform.SetAsLastSibling();
                miniMore.rectTransform.anchoredPosition = new Vector2((front - 1) / 2f * (w + 4) + w * 0.5f - 6, MiniBase + w * 0.84f + 2);
            }
        }

        void TrayFloat()
        {
            if (!p.trayShadow || p.tray == null) return;
            bool any = false;
            foreach (var m in minis)
                if (m && m.gameObject.activeSelf)
                {
                    any = true;
                    break;
                }
            if (p.trayShadow.gameObject.activeSelf != any) p.trayShadow.gameObject.SetActive(any);
            if (!any) return;
            for (int j = 0; j < minis.Count && j < miniAt.Count; j++)
            {
                var m = minis[j];
                if (!m || !m.gameObject.activeSelf) continue;
                float kj = 0.5f + 0.5f * Mathf.Sin(time * 2.3f - j * 1.3f); // lệch nhịp từng rương
                m.Rect.anchoredPosition = miniAt[j] + new Vector2(0, kj * MiniBob);
            }
            float k = 0.5f + 0.5f * Mathf.Sin(time * 2.3f); // 0 thấp nhất, 1 cao nhất
            float sc = 1 - 0.12f * k;
            p.trayShadow.rectTransform.localScale = new Vector3(miniShadow.x * sc, miniShadow.y * sc, 1);
            var c = p.trayShadow.color;
            c.a = 0.8f - 0.25f * k;
            p.trayShadow.color = c;
        }

        Vector3 TrayPoint() => p.trayFrame ? p.trayFrame.TransformPoint(p.trayFrame.rect.center) : p.trayCol.TransformPoint(new Vector3(0, -100, 0));

        // ---------- thả ----------

        bool CanDrop() => !ending && !opening && S.balls >= x && session < D.Cfg.MaxPerDrop(S.level);

        static float RingFill(int i) => i < D.Cfg.rings.Count && D.Cfg.rings[i].n > 0 ? (float)S.rings[i] / D.Cfg.rings[i].n : 0;

        bool DropOne()
        {
            if (!CanDrop()) return false;
            if (session == 0) lvFrom = S.level;
            var r = Pachinko.SpendBall(S, D, x);
            if (r != null) bigReward = r;
            Shop.PiggyAdd(S, D.Cfg.shop, x); // Lọ Bi (cửa hàng, GD_Claude/26 mục 6.7)
            Casino.Track(S, D, "drop", x, Game.SaveService.Now()); // nhiệm vụ Quán trọ "Thả {0} bi ở Tháp Máy Bi" (đảo Casino)
            int credit = Pachinko.GiftCredit(S, D.Cfg, x, r);
            if (credit > 0) giftPunchT = 0;
            foreach (var g in Pachinko.GiftAdd(S, D, credit))
            {
                // rương mốc quà vào hàng chờ như rương ở ô (không nhân cược: mốc đã tính theo số bi)
                if (g.k == RewardKind.Chest) S.chests.Add(new PendingChest { kind = Pachinko.Key(g.chest), x = 1 });
                StartCoroutine(GiftClaim(g));
            }
            board.Launch(x);
            view.Launch();
            session++;
            dirty = true;
            // tiếng phóng dài (lò xo + bi lăn): giữ nút thả 0,16 giây một bi thì cách nhau 0,25 giây cho khỏi chồng
            App.Audio.PlayGap("launch", 0.25f, 0.7f, Random.Range(0.97f, 1.03f));
            Haptics.Play(Haptic.Drop);
            RefreshUi();
            return true;
        }

        void StartHold()
        {
            if (leaving || App.Modals.Count > 0) return;
            if (!CanDrop())
            {
                DenyDrop();
                return;
            }
            holding = true;
            DropOne();
            holdTimer = 0;
        }

        void DenyDrop()
        {
            if (ending || opening) return;
            App.Audio.Play("machineDeny");
            int max = D.Cfg.MaxPerDrop(S.level);
            // cửa hàng (GD_Claude/26 mục 7.4): còn bi mà thiếu cho mức cược thì hạ về mức cao nhất đủ bi; hết hẳn thì popup Hết bi
            if (session < max && S.balls < x)
            {
                if (S.balls > 0 && LowerBet()) return;
                if (S.balls <= 0 && Tutorial.Done(S, Tutorial.NoBalls))
                {
                    int before = OfferHost.Pending;
                    OfferHost.Raise(new OfferCtx { e = OfferEvent.OutOfBalls });
                    if (OfferHost.Pending > before) return;
                }
            }
            string msg = session >= max ? Loc.F("Tối đa {0} một đợt, chờ bi rơi hết", Ico.N(max, Ico.Ball))
                : S.balls <= 0 ? Loc.T("Hết bi rồi! Thắng ải để có thêm bi") : Loc.F("Cần {0} cho mỗi lần thả ×{1}", Ico.N(x, Ico.Ball), x);
            App.Toasts.Show(msg, App.Art.Icon("ball"));
        }

        void Auto()
        {
            if (autoLeft > 0) return;
            autoLeft = Mathf.Min(D.Cfg.MaxPerDrop(S.level) - session, S.balls / x);
            if (ending || opening) autoLeft = 0;
            if (autoLeft <= 0)
            {
                autoLeft = 0;
                DenyDrop();
                return;
            }
            DropOne();
            autoLeft--;
            holdTimer = 0;
        }

        void Update()
        {
            if (board == null || leaving) return;
            float dt = Mathf.Min(0.05f, Time.unscaledDeltaTime);
            time += dt;
            float sim = 1;
            if (slowT > 0)
            {
                slowT -= dt;
                sim = slowT > SlowRamp ? SlowScale : Mathf.Lerp(1, SlowScale, Mathf.Max(0, slowT) / SlowRamp);
            }
            acc += dt * sim;
            while (acc >= Tick)
            {
                acc -= Tick;
                foreach (var e in board.Step())
                {
                    if (!e.land)
                    {
                        view.Flash(e.peg);
                        // tiếng đinh cao dần theo số lần chạm của chính bi đó (GD_Claude/23 giai đoạn 4)
                        pegHits.TryGetValue(e.ball.id, out var hits);
                        pegHits[e.ball.id] = ++hits;
                        if (App.Audio.Peg((float)e.speed, hits)) Haptics.Play(Haptic.Peg);
                        int ring = System.Array.IndexOf(board.ringPeg, e.peg);
                        if (ring >= 0) RingHit(ring, e.ball.mult);
                    }
                    else
                    {
                        pegHits.Remove(e.ball.id);
                        OnLand(e.reward, e.slot, e.ball.x, e.ball.y, e.ball.mult);
                    }
                }
            }
            WatchBalls(dt);
            // tiếng bi lăn: to dần theo số bi trên máy (tối đa 0,5), hết bi thì nhỏ dần
            int rolling = board.balls.Count;
            App.Audio.Loop("roll", rolling > 0 ? Mathf.Min(0.5f, 0.2f + 0.1f * rolling) : 0);
            view.Blend = Mathf.Clamp01((float)(acc / Tick));
            // rảnh tay (không chạy chậm): thử sẵn vài đường bi cho các ô còn thiếu trong kho
            if (slowT <= 0) board.Warm(2);
            // máng thả tạm ngừng khi đang chạy chậm
            if ((holding || autoLeft > 0) && slowT <= 0)
            {
                holdTimer += dt;
                if (holdTimer > 0.16f)
                {
                    holdTimer = 0;
                    if (!DropOne())
                    {
                        if (holding) DenyDrop();
                        holding = false;
                        autoLeft = 0;
                    }
                    else if (autoLeft > 0) autoLeft--;
                }
            }
            view.Sync(dt, dt * sim, CanDrop() ? x : 0);
            UpdateDomes(dt);
            TrayFloat();
            AnimateBetNote(dt);
            UpdateBulbs(dt);
            AnimateMilestone(dt);
            if (session > 0 && board.balls.Count == 0 && !holding && autoLeft == 0 && !ending) StartCoroutine(SessionEnd());
            if (dirty && (saveTimer += dt) > 0.5f) SaveNow();
        }

        // ô quà nhún (nhận, đổi quà), thanh mốc nhún mỗi lần bi tính vào mốc (dáng như khung thanh EXP), dòng đếm nhún khi bi quà về
        void AnimateMilestone(float dt)
        {
            if (giftPopT >= 0 && p.giftBadge)
            {
                if (giftScale <= 0) giftScale = p.giftBadge.localScale.x;
                giftPopT += dt;
                float end = GiftPop[GiftPop.Length - 2];
                p.giftBadge.localScale = Vector3.one * (giftScale * (giftPopT >= end ? 1 : MachineFx.Curve(GiftPop, giftPopT)));
                if (giftPopT >= end) giftPopT = -1;
            }
            if (giftPunchT >= 0)
            {
                giftPunchT += dt;
                var c = MachineExpBar.PunchCurve;
                float end = c[c.Length - 2];
                float k = giftPunchT >= end ? 0 : MachineFx.Curve(c, giftPunchT);
                p.legendBar.transform.localScale = new Vector3(1 + MachineExpBar.PunchX * k, 1 + MachineExpBar.PunchY * k, 1);
                if (giftPunchT >= end) giftPunchT = -1;
            }
            if (counterPopT >= 0)
            {
                counterPopT += dt;
                float end = GiftPop[GiftPop.Length - 2];
                float s = counterPopT >= end ? 1 : 1 + (MachineFx.Curve(GiftPop, counterPopT) - 1) * 0.5f;
                p.counter.rectTransform.localScale = Vector3.one * s;
                if (counterPopT >= end) counterPopT = -1;
            }
        }

        void SaveNow()
        {
            dirty = false;
            saveTimer = 0;
            App.Save.Save();
        }

        // ---------- vòng nấm ----------

        // bi chạm nấm lớn: vòng cộng nấc (×cược); đầy thì nấm phồng, loé, quà bay ra từ nấm (rương vào khay, bi về dòng đếm)
        void RingHit(int ring, int mult)
        {
            var got = Pachinko.RingHit(S, D.Cfg, ring, mult);
            var pg = board.pegs[board.ringPeg[ring]];
            App.Audio.PlayGap("giftPeg", 0.12f, 0.55f);
            if (got.Count > 0) view.RingFull(ring);
            view.SetRing(ring, RingFill(ring));
            if (Tutorial.CoreDone(S) && RingFill(ring) >= 0.5f)
                Guide.Note(Tutorial.Rings, null, Loc.T("Bi chạm nấm 25 lần: nấm trái ra rương bạc, nấm phải ra 5 bi."), 3.6f);
            dirty = true;
            foreach (var g in got)
            {
                var from = view.World(pg.x, pg.y);
                switch (g.k)
                {
                    case RewardKind.Chest:
                        S.chests.Add(new PendingChest { kind = Pachinko.Key(g.chest), x = 1 });
                        view.Float(pg.x, pg.y - pg.r - 8, Pachinko.ChestName(g.chest) + "!", MachineBoard.ChestColor(g.chest), 28);
                        App.Audio.Play("prize", 0.9f);
                        Haptics.Play(Haptic.LandSilver);
                        StartCoroutine(FlyChest(g.chest, from));
                        SaveNow();
                        break;
                    case RewardKind.Balls:
                        view.Float(pg.x, pg.y - pg.r - 8, Ico.Plus(g.n, Ico.Ball), MachineBoard.BallPink, 28);
                        App.Audio.Play("balls", 0.9f, 1.05f);
                        Haptics.Play(Haptic.LandSmall);
                        FlyBalls(from, g.n);
                        break;
                    case RewardKind.Exp:
                        view.Float(pg.x, pg.y - pg.r - 8, Ico.Plus(g.n, Ico.Exp), MachineBoard.XpColor, 28);
                        GainExp(from, g.n);
                        App.Audio.Play("xp");
                        break;
                }
            }
        }

        // ---------- bi rơi ----------

        void OnLand(SlotKind kind, int slot, double bx, double by, int mult)
        {
            var r = Pachinko.SlotReward(S, D.Cfg, kind, mult);
            bool gold = kind == SlotKind.ChestGold;
            TutorLand();
            view.StopRoll(); // đèn chạy qua ô dừng ở ô thật
            // đèn vòm diễn một lần theo giá trị: ô thường quét, rương gỗ / bạc toả từ giữa (jackpot nháy riêng trong Jackpot)
            if (!gold) Show(r.k == RewardKind.Chest ? BulbShow.Center : BulbShow.Sweep);
            if (slot >= 0)
            {
                view.Glow(slot, gold ? 2 : r.k == RewardKind.Chest ? 1 : 0);
                view.SlotFx(slot);
            }
            else view.CupFx(bx, by);
            switch (r.k)
            {
                case RewardKind.Exp:
                    // ô EXP: cột sáng dâng, cụm "kẹo + số" bật ở miệng ô; chùm kẹo phụt ra từ ô ngay sau (0,1 giây, trước 0,3) rồi bay
                    // về bảng số (2026-11-21)
                    if (slot >= 0) view.ExpPop(slot, bx, by, r.n);
                    else view.Float(bx, by - 20, Ico.Plus(r.n, Ico.Exp), MachineBoard.XpColor);
                    GainExp(view.World(bx, by - 24), r.n, slot >= 0 ? 0.1f : 0);
                    App.Audio.Play("xp");
                    Haptics.Play(Haptic.LandSmall);
                    dirty = true;
                    break;
                case RewardKind.Balls:
                    view.Float(bx, by - 20, Ico.Plus(r.n, Ico.Ball), MachineBoard.BallPink);
                    App.Audio.Play("balls");
                    Haptics.Play(Haptic.LandSmall);
                    dirty = true;
                    break;
                default:
                    S.chests.Add(new PendingChest { kind = Pachinko.Key(kind), x = mult });
                    var col = MachineBoard.ChestColor(kind);
                    // rương trong cốc quà: chỉ vòng toả của CupFx (người dùng 2026-12-06), không vòng răng cưa + bảng loé
                    if (slot >= 0 || gold)
                    {
                        view.Burst(bx, by - 10, col);
                        view.ChestFx(bx, by - 10, gold ? 3 : 2);
                    }
                    view.Float(bx, by - 30, Pachinko.ChestName(kind) + "!", col, gold ? 36 : 30);
                    App.Audio.Play(gold ? "jackpot" : "prize"); // jackpot đã có chuông + xu đổ, không cần ba tiếng xu cũ
                    if (gold)
                    {
                        Jackpot(bx, by - 10, col, slot);
                        OfferHost.Raise(new OfferCtx { e = OfferEvent.Jackpot }); // Ưu Đãi Nóng 10 phút (hiện khi máy rảnh)
                    }
                    else Haptics.Play(kind == SlotKind.ChestSilver ? Haptic.LandSilver : Haptic.LandWood);
                    SaveNow();
                    StartCoroutine(FlyChest(kind, view.World(bx, by)));
                    break;
            }
        }

        // EXP rơi vào ô / từ nấm: kẹo bay lên bảng số (hết đợt bảng mới đổ lên thanh); không có bảng thì bay thẳng lên thanh
        void GainExp(Vector3 from, int n, float delay = 0)
        {
            if (!p.expBar) return;
            if (score) score.Receive(p.expBar, from, n, delay);
            else p.expBar.Fly(from, n);
        }

        // rương vàng: chạy chậm, rung mặt máy, vòng loé thứ hai to hơn (tiếng "jackpot" phát ở OnLand)
        void Jackpot(double bx, double by, Color col, int slot = -1)
        {
            bool low = S.settings.lowFlash;
            slowT = SlowHold + SlowRamp;
            view.Shake(low ? ShakeAmp * 0.4f : ShakeAmp, ShakeTime);
            view.Burst(bx, by, col, 1.8f);
            view.JackpotFx(bx, by);
            partyT = low ? 1.6f : 1.8f;
            show = BulbShow.None;
            Haptics.Play(Haptic.LandGold);
            // GD_Claude/23 giai đoạn 3: chữ "JACKPOT!" nảy từng chữ giữa máy, vòi xu phun từ ô, khối máy về cỡ cũ sau khi mừng
            view.Banner("JACKPOT!", Theme.Hex("#ffd84a"));
            if (slot >= 0) view.CoinFountain(slot);
            StartCoroutine(ZoomBack(1.1f));
        }

        IEnumerator ZoomBack(float after)
        {
            yield return new WaitForSecondsRealtime(after);
            if (!leaving) ZoomTo(-1, 1);
        }

        // rương bay từ chỗ rơi vào khay (bản sao prefab kit Kit/Ruong, xoá khi tới nơi)
        IEnumerator FlyChest(SlotKind kind, Vector3 from)
        {
            var ic = MachineBoard.ChestIcon(Frame, kind, 88);
            ic.position = from;
            var to = TrayPoint();
            for (float t = 0; t < 0.62f; t += Time.unscaledDeltaTime)
            {
                if (!ic) yield break;
                float k = t / 0.62f;
                float e = 1 - (1 - k) * (1 - k);
                var pos = Vector3.Lerp(from, to, e);
                pos.y += Mathf.Sin(k * Mathf.PI) * 0.12f * Vector3.Distance(from, to);
                ic.position = pos;
                ic.localScale = Vector3.one * Mathf.Lerp(1.15f, 0.8f, k);
                yield return null;
            }
            if (ic) Destroy(ic.gameObject);
            RebuildTray();
        }

        // ---------- mốc quà ----------

        // nhận quà mốc (bản lưu đã cộng lúc thả): thanh đứng đầy, ô quà nhún, loé to, quà bay ra; rồi ô quà đổi sang quà kế
        IEnumerator GiftClaim(Reward g)
        {
            giftBusy++;
            RefreshMilestone();
            var from = p.giftBadge ? p.giftBadge.position : TrayPoint();
            giftPopT = 0;
            giftPunchT = 0;
            if (p.expBar) p.expBar.Burst(from, true);
            App.Audio.Play(g.k == RewardKind.Chest || g.k == RewardKind.Banner ? "prize" : g.k == RewardKind.Balls ? "balls" : "xp", 0.9f);
            if (g.k == RewardKind.Banner) newBanners.Add(g.id);
            Haptics.Play(Haptic.LandSilver);
            yield return new WaitForSecondsRealtime(0.3f);
            if (!leaving)
                switch (g.k)
                {
                    case RewardKind.Chest:
                        StartCoroutine(FlyChest(g.chest, from));
                        break;
                    case RewardKind.Exp:
                        if (p.expBar) p.expBar.Fly(from, g.n);
                        break;
                    case RewardKind.Balls:
                        FlyBalls(from, g.n);
                        break;
                }
            yield return new WaitForSecondsRealtime(0.45f);
            giftBusy--;
            RefreshUi();
        }

        // bi quà bay từ ô quà về dòng đếm bi, tới nơi dòng đếm nhún (số bi đã cộng sẵn trong bản lưu)
        void FlyBalls(Vector3 from, int n)
        {
            int k = Mathf.Clamp(n / 3, 2, 5);
            var to = p.counter.rectTransform.TransformPoint(p.counter.rectTransform.rect.center);
            for (int i = 0; i < k; i++)
            {
                float pitch = 1.1f + i * 0.05f;
                System.Action arrive = () =>
                {
                    counterPopT = 0;
                    App.Audio.Play("counter", 0.5f, pitch);
                };
                if (p.expBar) p.expBar.FlyIcon(App.Art.Icon("ball"), from, to, i * 0.05f, arrive);
                else arrive();
            }
        }

        IEnumerator SessionEnd()
        {
            ending = true;
            session = 0;
            holding = false;
            SaveNow();
            RefreshUi();
            // chờ rương cuối bay vào khay, chữ nổi cuối kịp hiện, sao EXP cuối bay tới thanh
            yield return new WaitForSecondsRealtime(S.chests.Count > 0 ? 0.75f : 0.3f);
            for (float t = 0; p.expBar && p.expBar.Busy && !leaving && t < 2; t += Time.unscaledDeltaTime) yield return null;
            // bảng số đổ EXP của đợt lên thanh (kẹo bay từ bảng tới đầu thanh, số đếm lùi)
            if (score && p.expBar && !leaving) yield return score.Collect(p.expBar);
            if (S.chests.Count > 0 && !leaving) yield return OpenChests();
            if (bigReward != null && !leaving)
            {
                var r = bigReward;
                bigReward = null;
                yield return Legend(r);
            }
            // banner mốc quà: "Banner mới!" (Dùng ngay / Để sau)
            while (newBanners.Count > 0 && !leaving)
            {
                string id = newBanners[0];
                newBanners.RemoveAt(0);
                bool shut = false;
                ShopSheet.OpenBannerGot(id, Loc.F("Quà ở mốc quà Máy Bi thứ {0}.", Profile.Banner(id)?.machine ?? 0), () => shut = true);
                while (!shut && !leaving) yield return null;
            }
            if (!leaving) LevelUp();
            ending = false;
            RefreshUi();
            TutorIdle();
            if (!leaving) BallsCheck();
        }

        // thả xong một đợt mà hết bi hay không đủ một đợt đầy ở cược đang chọn: popup Hết bi / Sắp hết bi bán Gói Bổ Sung Bi (người dùng
        // 2026-11-27), hiện khi máy rảnh (sau bảng lên cấp). Chưa xong bước hướng dẫn hết bi thì để gợi ý "về đánh ải" lo
        void BallsCheck()
        {
            if (!Tutorial.Done(S, Tutorial.NoBalls) || S.shop == null) return;
            if (S.balls <= 0) OfferHost.Raise(new OfferCtx { e = OfferEvent.OutOfBalls });
            else if (S.balls < D.Cfg.MaxPerDrop(S.level) * x) OfferHost.Raise(new OfferCtx { e = OfferEvent.LowBalls });
        }

        void LevelUp()
        {
            if (lvFrom >= 0 && S.level > lvFrom)
            {
                Haptics.Play(Haptic.LevelUp);
                Dialogs.LevelUp(lvFrom, S.level);
            }
            lvFrom = -1;
        }

        // ---------- rương ----------

        void OpenFromTray()
        {
            if (S.chests.Count == 0 || Busy) return;
            StartCoroutine(OpenFromTrayRun());
        }

        IEnumerator OpenFromTrayRun()
        {
            ending = true;
            lvFrom = S.level;
            yield return OpenChests();
            if (!leaving) LevelUp();
            ending = false;
            RefreshUi();
        }

        static int Rank(string kind) => kind == "chest_gold" ? 0 : kind == "chest_silver" ? 1 : 2;

        IEnumerator OpenChests()
        {
            opening = true;
            RefreshUi();
            while (S.chests.Count > 0 && !leaving)
            {
                // mở theo nhóm tối đa 5 rương như màn mở capsule của máy tham khảo; rương quý trước, cùng loại theo thứ tự rơi vào
                var group = S.chests.OrderBy(q => Rank(q.kind)).Take(5).ToList();
                var wood = group.FirstOrDefault(q => q.kind == "chest_wood");
                if (wood != null && !upgradeAsked && Tutorial.CoreDone(S) && Ads.Ready && Ads.Left(Ads.ChestUpgrade) > 0)
                {
                    upgradeAsked = true;
                    bool decided = false;
                    App.Modals.Confirm(Loc.T("Nâng rương?"), Loc.T("Xem quảng cáo để nâng 1 Rương Gỗ thành Rương Bạc."), Loc.T("Nâng"), () =>
                        Ads.Show(Ads.ChestUpgrade, ok =>
                        {
                            if (ok) wood.kind = "chest_silver";
                            decided = true;
                        }), Loc.T("Thôi"), BtnColor.Blue, ad: true).OnClose += () => App.I.StartCoroutine(DecideLater());
                    IEnumerator DecideLater()
                    {
                        yield return new WaitForSecondsRealtime(0.2f);
                        if (App.Modals.Count == 0) decided = true;
                    }
                    while (!decided && !leaving) yield return null;
                    group = S.chests.OrderBy(q => Rank(q.kind)).Take(5).ToList();
                }
                var items = new List<MachineChestOpen.Item>();
                foreach (var c in group)
                {
                    S.chests.Remove(c);
                    var kind = Pachinko.FromKey(c.kind);
                    int cx = Mathf.Max(1, c.x);
                    // rương đầu của người mới: 2 bản sao thẻ Chiêu của tướng đồng hành (nâng Chiêu ngay, GD_Claude/25_FTUE.md C5–C10)
                    var rewards = Tutorial.FirstChest(S, D) ?? Pachinko.OpenChest(S, D, kind, cx, rng);
                    items.Add(new MachineChestOpen.Item { kind = kind, x = cx, rewards = rewards });
                }
                int groups = ChestGroups(S);
                S.extra[ChestGroupsKey] = groups + 1;
                SaveNow();
                RebuildTray();
                int left = S.chests.Count;
                // EXP trong rương: bản lưu đã cộng, thanh giữ lại tới khi đóng màn mở rương rồi mới nhận theo chùm kẹo toả ra từ giữa màn
                int chestExp = items.Sum(it => it.rewards == null ? 0 : it.rewards.Where(r => r.k == RewardKind.Exp).Sum(r => r.n));
                if (p.expBar && chestExp > 0) p.expBar.Held += chestExp;
                if (Frame && view.FloatTextPrefab && view.ParticlePrefab && MachineChestOpen.Ready)
                {
                    bool canSkip = (groups >= SkipAfter || S.stats.dropped >= SkipDropped) && (left > 0 || items.Count > 1);
                    yield return MachineChestOpen.Play(Frame, items, left, TrayPoint(), view.FloatTextPrefab, view.ParticlePrefab, canSkip);
                    if (MachineChestOpen.Skipped && !leaving)
                    {
                        int exp0 = chestExp;
                        yield return OpenRest(items, !MachineChestOpen.SummaryShown, e => chestExp += e);
                        if (p.expBar && chestExp > exp0) p.expBar.Held += chestExp - exp0;
                    }
                }
                else
                    foreach (var it in items)
                        yield return ChestBox.Show(Pachinko.ChestName(it.kind) + (it.x > 1 ? $" ×{it.x}" : ""), it.kind, null, it.rewards, Loc.T("Nhận"));
                // rương ra trứng capsule (2026-11-23): trứng vào túi, nở ở mục Trứng của cửa hàng
                if (items.Any(it => it.rewards != null && it.rewards.Any(r => r.k == RewardKind.Egg)))
                    App.Toasts.Show(Loc.T("Trứng vào túi: nở ở Cửa hàng"), App.Art.Icon("shop"));
                if (p.expBar && chestExp > 0)
                {
                    int k = MachineExpBar.SprayCount(chestExp), total = chestExp;
                    var bar = p.expBar;
                    bar.Spray(MachineScoreBoard.Candy, Frame ? Frame.position : bar.TipWorld, () => bar.TipWorld, k, 0.05f,
                        i => bar.Deposit(MachineExpBar.Part(total, k, i)), 62, 150);
                }
                RefreshUi();
            }
            opening = false;
            RebuildTray();
            RefreshUi();
            if (Tutorial.Done(S, Tutorial.Chest))
                Guide.Note(Tutorial.Copies, null, Loc.T("Bản sao thẻ: nâng cấp Chiêu ở mục Tướng."), 3.6f);
        }

        // "Bỏ qua" ở màn mở rương (người dùng 2026-12-04: "khi có nhiều rương quá bắt người chơi mở hết không hay, sau khi mở vài lần đầu
        // nên có nút skip mở rương và show quà luôn"): nút hiện từ nhóm thứ SkipAfter + 1 (đếm cả đời, extra["chestGroups"]); bấm thì mở
        // hết rương còn lại một lượt (quý trước, không hỏi nâng rương gỗ) và hiện một bảng tổng kết gộp mọi thưởng chưa hiện (nhóm đang mở
        // nếu chưa tới bảng của nó + phần còn lại). items nhận thêm rương mở ở đây (máy báo trứng theo items); exp: EXP thêm cho thanh.
        // bản lưu cũ chưa đếm nhóm: đã thả từ SkipDropped bi (stats.dropped) thì coi như đã mở đủ vài lần
        const int SkipAfter = 3, SkipDropped = 600;
        const string ChestGroupsKey = "chestGroups";

        static int ChestGroups(SaveData s)
        {
            if (s?.extra == null || !s.extra.TryGetValue(ChestGroupsKey, out var o) || o == null) return 0;
            try
            {
                return System.Convert.ToInt32(o);
            }
            catch (System.Exception)
            {
                return 0;
            }
        }

        IEnumerator OpenRest(List<MachineChestOpen.Item> items, bool withGroup, System.Action<int> exp)
        {
            var shown = withGroup ? items.SelectMany(it => it.rewards ?? new List<Reward>()).ToList() : new List<Reward>();
            int count = withGroup ? items.Count : 0;
            var rest = S.chests.OrderBy(q => Rank(q.kind)).ToList();
            int restExp = 0;
            foreach (var c in rest)
            {
                S.chests.Remove(c);
                var kind = Pachinko.FromKey(c.kind);
                int cx = Mathf.Max(1, c.x);
                var rewards = Tutorial.FirstChest(S, D) ?? Pachinko.OpenChest(S, D, kind, cx, rng);
                items.Add(new MachineChestOpen.Item { kind = kind, x = cx, rewards = rewards });
                if (rewards == null) continue;
                shown.AddRange(rewards);
                restExp += rewards.Where(r => r.k == RewardKind.Exp).Sum(r => r.n);
            }
            count += rest.Count;
            if (rest.Count > 0)
            {
                S.extra[ChestGroupsKey] = ChestGroups(S) + (rest.Count + 4) / 5;
                SaveNow();
                RebuildTray();
            }
            exp?.Invoke(restExp);
            if (shown.Count > 0 && Frame)
                yield return MachineChestOpen.PlaySummary(Frame, shown, count, view.FloatTextPrefab, view.ParticlePrefab);
        }

        // ---------- mốc Huyền thoại ----------

        IEnumerator Legend(Reward r)
        {
            var h = D.Hero(r.hero);
            if (r.k == RewardKind.LegendCopies)
            {
                App.Toasts.Show(Loc.F("Mốc {0}: {1} thẻ Huyền thoại của {2}", Ico.N(D.Cfg.legendMilestone, Ico.Ball), Ico.Plus(r.n, Ico.Card), h.name), App.Art.Icon("star"));
                yield break;
            }
            bool closed = false;
            App.Audio.Play("level");
            App.Modals.Open(p.legendDialog, () => closed = true).Show(h, D.Cfg.legendMilestone);
            while (!closed) yield return null;
        }

        // ---------- bảng tỉ lệ ----------

        void Rates()
        {
            if (Busy) return;
            App.Modals.Open(p.ratesDialog).Show(D.Cfg);
        }

        // ---------- rời máy ----------

        // nút quay lại / phím Back: chặn trong lúc đang thả (hộp đang mở vẫn đóng được: App.Back đóng hộp trước khi gọi tới đây)
        public override void OnBack()
        {
            if (Busy) return;
            if (HomeRemind()) return;
            base.OnBack();
        }

        // túi bi (người dùng chọn 2026-12-01 sau giả lập 500 người): thả bi xong mà túi còn chỗ, ở Nhà có cây / công trình ra bi đã đầy
        // (đang ngừng ra bi) thì lúc thoát hỏi về Nhà hái. Mỗi lần mở game hỏi tối đa một lần mỗi RemindGapH giờ; "Để sau" ở lại máy,
        // bấm quay lại lần nữa thì đi như thường
        const double RemindGapH = 3;
        static double remindAt = double.MinValue;

        bool HomeRemind()
        {
            var s = S;
            double now = Game.SaveService.Now();
            if (now - remindAt < RemindGapH * 3600000 || !BallBag.Remind(s, D, now)) return false;
            remindAt = now;
            int n = Mathf.Min(BallBag.Waiting(s, D, now), BallBag.Room(s, D.Cfg, now));
            App.Modals.Confirm(Loc.T("Nhà có bi chờ hái"),
                Loc.F("Ở Nhà có chỗ đã đầy bi nên đang ngừng ra bi. Túi còn chỗ: về hái được {0} bi.", n),
                Loc.T("Về Nhà"), () => App.Router.Go(SceneIds.Home), Loc.T("Để sau"), BtnColor.Green);
            return true;
        }

        public override void Exit()
        {
            leaving = true;
            App.Audio.Loop("roll", 0);
            holding = false;
            autoLeft = 0;
            partyT = 0;
            show = BulbShow.None;
            teaseT = 0;
            pegHits.Clear();
            if (view) view.StopRoll();
            if (zoomRoot) // khối máy về cỡ, chỗ cũ (đang phóng to báo trước jackpot)
            {
                zoomRoot.localScale = zoomScale0;
                zoomRoot.anchoredPosition = zoomPos0;
                zoomCur = zoomWant = 1;
            }
            Lock(false);
            if (board != null) UpdateDomes(0); // nắp nút thả bật lên, chữ về chỗ
            slowT = 0;
            giftBusy = 0;
            giftPopT = giftPunchT = counterPopT = -1;
            if (p.expBar) p.expBar.Clear();
            if (score) score.Clear();
            if (board == null) return;
            var s = S;
            // bi còn bay: tính như đã rơi vào ô đã chọn cho nó (vật lý thuần thì EXP 10), rương vào hàng chờ
            foreach (var b in board.balls)
            {
                var kind = b.target < 0 ? SlotKind.Exp10 : b.target < board.slots.Count ? board.slots[b.target].reward : board.cups[b.target - board.slots.Count].reward;
                if (Pachinko.SlotReward(s, D.Cfg, kind, b.mult).k == RewardKind.Chest) s.chests.Add(new PendingChest { kind = Pachinko.Key(kind), x = b.mult });
            }
            board.balls.Clear();
            session = 0;
            if (bigReward != null)
            {
                var h = D.Hero(bigReward.hero);
                App.Toasts.Show(bigReward.k == RewardKind.Hero ? Loc.F("Mốc {0}: nhận {1}!", Ico.N(D.Cfg.legendMilestone, Ico.Ball), h.name) : Loc.F("{0} thẻ Huyền thoại của {1}", Ico.Plus(bigReward.n, Ico.Card), h.name), App.Art.Icon("star"));
                bigReward = null;
            }
            if (lvFrom >= 0 && s.level > lvFrom) App.Toasts.Show(Loc.F("Lên cấp {0}!", s.level), App.Art.Icon("exp"));
            lvFrom = -1;
            SaveNow();
        }
    }
}

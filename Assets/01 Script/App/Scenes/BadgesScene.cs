// Đền Huy Hiệu, bản sân khấu. Người dùng 2026-11-30 chê bản cũ (khung giới thiệu + 5 thẻ bệ chữ + hộp danh sách trận): "sáng tạo hơn
// trong thiết kế đi tôi thấy cái này chưa đẹp, cần thì tạo hẳn scene riêng". Prefab Screens/Badges do menu "PokiClash/Prefab/Nhà và side
// meta/Đền Huy Hiệu: dựng sân khấu" (Editor/BadgeTempleMenu.cs) dựng; ảnh ở Assets/03 Art/Den (ArtGen/Den). Luật: Core/Badges.cs.
// - Năm ngôi đền, mỗi hệ một ảnh nền vẽ riêng cùng bố cục (Thủy san hô thác nước, Hỏa dung nham lò lửa, Kim bánh răng chuông đồng, Mộc cây
//   nấm đèn lồng, Thổ sa thạch hổ phách): mái, bảng đá trống, hốc tròn trên vách, sân đá sáng. Vuốt ngang trên sân, mũi tên hai bên hoặc
//   chạm ô hệ ở đáy để sang đền khác: cả mặt đền lướt ra, đền mới lướt vào.
// - Hốc tròn: huy hiệu của bậc đang xem (10 khung theo bậc Đồng … Thần Thoại, biểu tượng hệ ở lòng): đã đạt thì đủ màu, đung đưa; chưa
//   đạt thì mờ như bóng in trên vách. Dãy chưa mở: ổ khoá trong hốc, thẻ điều kiện trên sân. Chạm hốc / bảng: hộp chi tiết huy hiệu.
// - Bảng đá: "Hệ · Bậc" (chữ sáng viền mực trên băng màu hệ) và phần cộng của bậc.
// - Sân: địch của trận đang xem là rig thật đứng idle (1–3 con: boss trước giữa, tướng phụ sau hai bên), thẻ cấp dưới chân; đổi trận thì
//   bước ra từ hốc huy hiệu (nhỏ rồi to, nhún). Chạm sân: hộp chi tiết trận (địch, luật 3 sao, thưởng).
// - Thanh trên (ngay dưới thanh tên màn): đầu thanh "‹ huy hiệu nhỏ · Bậc ›" (xem bậc đã qua để đánh lại lấy sao) và thẻ sao cả đền tới
//   mốc quà kế (icon quà của mốc). Rãnh: mỗi trận của bậc một nút (số trận; trận cuối là icon boss), dưới nút 3 sao đã lấy; đã thắng xanh,
//   trận đang đánh vàng nhún nhẹ, chưa tới xám; nút đang xem to, viền vàng, mũi tên chỉ xuống. Cuối rãnh: rương xong bậc kèm đá tiến hóa,
//   đá tinh (thưởng bằng icon, không viết chữ).
// - Dải đáy: 5 ô hệ (huy hiệu bậc cao nhất của dãy, tên bậc / "Khoá"; chấm đỏ: dãy mới mở chưa đánh), thẻ 3 sao của trận đang xem, nút
//   Đánh / Đánh lại / Đủ sao / Khoá, thẻ thưởng trận (bi khi trận đang đánh, "Lấy sao" khi đánh lại).
// - Bản 2026-12-02 (người dùng: "hệ nào được chọn làm nổi bật hơn, glowing màu hệ đó, thanh ở trên các nút chuyển qua lại nhỏ quá"):
//   ô hệ đang chọn phóng 1,12, nhô lên, viền sáng màu hệ và quầng toả màu hệ (shader UIRadiantGlow, thở chậm, loé lên khi đổi hệ); ô khác
//   thu nhỏ, tối đi. Nút đổi bậc ở thanh trên to gấp rưỡi, nền vàng, chevron mực; không đi được thì mờ hẳn; đang xem bậc cũ thì nút sang
//   bậc sau nhích mời gọi.
// - Về từ trận (BadgeBack): vừa thắng trận đang đánh thì rãnh vàng chạy tới nút kế; vừa xong bậc thì huy hiệu đóng vào hốc rồi sang bậc mới.
// Mọi vật dựng sẵn trong prefab; lúc chạy chỉ dựng sticker tướng (mỗi khung một cái).
using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using System.Text;
using PokiClash.Core;
using PokiClash.Game;
using PokiClash.UI;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace PokiClash
{
    // về lại Đền sau một trận (BadgeResult "Về Đền", bỏ trận): trận vừa đánh và kết quả
    public sealed class BadgeBack
    {
        public Elem zone;
        public int tier, i;
        public bool won, replay;
        public int tierDone; // > 0: trận vừa thắng xong bậc này
    }

    public sealed class BadgesScene : SceneRoot
    {
        // một nút trận trên rãnh
        [Serializable]
        public struct Node
        {
            public RectTransform root;
            public Image ring, disc, icon;
            public TextMeshProUGUI num;
            public Image[] stars;
            public ClickCatcher click;
        }

        // chỗ đứng một địch trên sân: gốc ở chân; body chứa sticker, portrait là chân dung tĩnh hiện trước khi rig sẵn; thẻ cấp dưới chân
        [Serializable]
        public struct Spot
        {
            public RectTransform root, body;
            public HeroPortrait portrait;
            public GameObject tag;
            public TextMeshProUGUI tagText;
        }

        // một ô hệ ở dải đáy
        [Serializable]
        public struct Tab
        {
            public SketchButton button;
            public Image medal, elem;
            public TextMeshProUGUI label;
            public GameObject lockMark, dot;
        }

        public override string Title => Loc.T("Đền Huy Hiệu");

        [SerializeField] RectTransform stage, face;
        [SerializeField] Image ceil, bg, bgNext, side;
        [SerializeField] Sprite[] shrines; // theo (int)Elem
        [SerializeField] Color[] tops, bottoms; // màu mép trên / đáy từng ảnh đền, theo (int)Elem
        [SerializeField] RectTransform sign;
        [SerializeField] TextMeshProUGUI signTitle, signSub;
        [SerializeField] RectTransform socket;
        [SerializeField] Image medal, medalElem;
        [SerializeField] GameObject socketLock;
        [SerializeField] ClickCatcher socketTap, signTap;
        [SerializeField] Sprite[] medals; // 10 khung huy hiệu theo bậc
        [SerializeField] Vector3[] holes; // lòng kem từng khung: tâm (tỉ lệ ảnh, y từ dưới), bán kính theo bề cao ảnh

        [SerializeField] RectTransform rail, railFill, marker;
        [SerializeField] Node[] nodes;
        [SerializeField] SketchButton tierPrev, tierNext;
        [SerializeField] Image headMedal, headElem;
        [SerializeField] TextMeshProUGUI headText, starText;
        [SerializeField] Image giftIcon;
        [SerializeField] ClickCatcher starTap;
        [SerializeField] RectTransform prize;
        [SerializeField] Image prizeChest;
        [SerializeField] GameObject prizeDone, evoTag, crystalTag;
        [SerializeField] TextMeshProUGUI evoText, crystalText;
        [SerializeField] ClickCatcher prizeTap;

        [SerializeField] RectTransform squad;
        [SerializeField] CanvasGroup squadGroup;
        [SerializeField] Spot[] spots; // 0 boss, 1 phụ trái, 2 phụ phải
        [SerializeField] GameObject lockCard;
        [SerializeField] TextMeshProUGUI lockText;
        [SerializeField] SwipeArea swipe;
        [SerializeField] SketchButton prev, next;

        [SerializeField] Tab[] tabs;
        [SerializeField] SketchButton go;
        [SerializeField] GameObject starsCard, rewardCard;
        [SerializeField] Image[] fightStars;
        [SerializeField] ClickCatcher starsTap;
        [SerializeField] Image rewardIcon;
        [SerializeField] TextMeshProUGUI rewardText;
        [SerializeField] Sprite ballIcon, starIcon, evoIcon, crystalIcon, bossIcon;
        [SerializeField] Image signBand; // băng màu hệ sau tên bảng đá
        [SerializeField] RectTransform tabSel; // cụm làm nổi ô hệ đang chọn (quầng + viền sáng), nằm sau mọi ô, theo ô chọn
        [SerializeField] Image tabGlow, tabRim;

        // nút trận: đã thắng / đang đánh / chưa tới (nền sáng để chữ, icon đọc rõ trên thanh tối)
        static readonly Color DoneFill = new Color32(0xc6, 0xe6, 0xb8, 0xff), NextFill = new Color32(0xff, 0xf1, 0xc4, 0xff),
            LockFill = new Color32(0xd6, 0xd0, 0xe4, 0xff), NodeInk = new Color32(0x2a, 0x1d, 0x16, 0xff);
        static readonly Color StarOff = new Color(0.05f, 0.04f, 0.09f, 0.55f), Ghost = new Color(1, 1, 1, 0.24f);
        // sân khấu cao bằng ảnh nền 1144 x 2048 thu về bề ngang 1080 (đơn vị sân khấu, gốc mép trên giữa). Số đo ảnh (ArtGen/Den/den.json,
        // 5 đền trùng nhau trong vài px): lòng hốc tròn tâm (0, 777) bán kính 171; mặt sân y 1037–1400 (tướng phụ đứng thấp cho đầu khỏi che nơ huy hiệu)
        const float StageH = 2048 * 1080f / 1144, ArrowX = 476, HoleR = 92, SlideX = 1080;
        static readonly Vector2 Gate = new Vector2(-4, -777);
        // chỗ đứng (x, y chân, cao dáng đứng) theo số địch: [số địch - 1][chỗ]; chỗ 0 boss trước, 1 phụ trái sau, 2 phụ phải sau
        static readonly Vector3[][] Stand =
        {
            new[] { new Vector3(0, -1335, 440) },
            new[] { new Vector3(-100, -1340, 430), new Vector3(250, -1212, 300) },
            new[] { new Vector3(0, -1348, 430), new Vector3(-290, -1208, 290), new Vector3(290, -1208, 290) },
        };
        const float SlideOut = 0.13f, RunLen = 0.32f, RunLag = 0.08f, RigWait = 0.6f, ZoneLen = 0.34f;
        // rãnh (đơn vị thanh): mép trái, mép phải nút cuối
        const float RailL = -464, RailR = 354;
        // ô hệ: ô chọn phóng + nhô lên, ô khác thu nhỏ; viền sáng tràn RimPad; quầng tràn TabGlowPad (thử số bằng mô phỏng Linear trên ảnh chụp
        // của người dùng, ArtGen ở scratchpad phiên 2026-12-02); nhịp thở quầng; mờ của nút đổi bậc không đi được
        const float TabSelScale = 1.12f, TabIdleScale = 0.94f, TabLift = 18, RimPad = 7, GlowPeriod = 1.6f, ArrowOff = 0.32f;
        static readonly Vector2 TabGlowPad = new Vector2(120, 150);
        static readonly Color TabDark = new Color32(0x2a, 0x26, 0x3e, 0xff);

        readonly List<Elem> order = new List<Elem>();
        Elem zone;
        int tier = 1, fight = 1, bindFrame;
        bool sliding, locked, ghost, stageKnown, stamping;
        float t, dragX, fillTime, stageY0;
        Coroutine slideCo;
        Material glowMat;
        float selFlare; // loé của cụm ô chọn khi vừa đổi hệ (1 → 0)
        RectTransform nextChevron;
        readonly AolaSticker[] anim = new AolaSticker[3];
        readonly string[] waitForm = new string[3];
        readonly HeroDef[] heroes = new HeroDef[3];
        readonly float[] heights = new float[3];
        readonly Vector2[] standPos = new Vector2[3];

        static SaveData S => App.Save.Data;
        static GameData D => App.Data;
        static BalanceConfig Cfg => App.Data.Cfg;
        static Sprite Icon(string n) => App.Art ? App.Art.Icon(n) : null;

        // ---------- dựng prefab (Editor) ----------

        public void SetupStage(RectTransform stageRt, RectTransform faceRt, Image ceilImg, Image bgImg, Image bgNextImg, Image sideImg, Sprite[] shrineSprites,
            Color[] topColors, Color[] bottomColors)
        {
            stage = stageRt; face = faceRt; ceil = ceilImg; bg = bgImg; bgNext = bgNextImg; side = sideImg; shrines = shrineSprites; tops = topColors;
            bottoms = bottomColors;
        }

        public void SetupShrine(RectTransform signRt, TextMeshProUGUI title, TextMeshProUGUI sub, ClickCatcher signClick, RectTransform socketRt, Image medalImg,
            Image medalElemImg, GameObject lockRoot, ClickCatcher socketClick, Sprite[] medalSprites, Vector3[] medalHoles)
        {
            sign = signRt; signTitle = title; signSub = sub; signTap = signClick; socket = socketRt; medal = medalImg; medalElem = medalElemImg;
            socketLock = lockRoot; socketTap = socketClick; medals = medalSprites; holes = medalHoles;
        }

        public void SetupBand(RectTransform railRt, RectTransform fill, RectTransform markerRt, Node[] nodeList, SketchButton prevTier, SketchButton nextTier,
            Image miniMedal, Image miniElem, TextMeshProUGUI head, TextMeshProUGUI stars, Image gift, ClickCatcher starsClick, RectTransform prizeRt,
            Image chest, GameObject done, GameObject evo, TextMeshProUGUI evoNum, GameObject crystal, TextMeshProUGUI crystalNum, ClickCatcher prizeClick)
        {
            rail = railRt; railFill = fill; marker = markerRt; nodes = nodeList; tierPrev = prevTier; tierNext = nextTier; headMedal = miniMedal;
            headElem = miniElem; headText = head; starText = stars; giftIcon = gift; starTap = starsClick; prize = prizeRt; prizeChest = chest;
            prizeDone = done; evoTag = evo; evoText = evoNum; crystalTag = crystal; crystalText = crystalNum; prizeTap = prizeClick;
        }

        public void SetupSquad(RectTransform squadRt, CanvasGroup squadCg, Spot[] spotList, GameObject lockRoot, TextMeshProUGUI lockLabel, SwipeArea swipeArea,
            SketchButton prevBtn, SketchButton nextBtn)
        {
            squad = squadRt; squadGroup = squadCg; spots = spotList; lockCard = lockRoot; lockText = lockLabel; swipe = swipeArea; prev = prevBtn; next = nextBtn;
        }

        public void SetupBottom(Tab[] tabList, SketchButton goBtn, GameObject starsRoot, Image[] starImgs, ClickCatcher starsClick, GameObject rewardRoot,
            Image rewardImg, TextMeshProUGUI rewardLabel)
        {
            tabs = tabList; go = goBtn; starsCard = starsRoot; fightStars = starImgs; starsTap = starsClick; rewardCard = rewardRoot; rewardIcon = rewardImg;
            rewardText = rewardLabel;
        }

        public void SetupIcons(Sprite ball, Sprite star, Sprite evo, Sprite crystal, Sprite boss)
        {
            ballIcon = ball; starIcon = star; evoIcon = evo; crystalIcon = crystal; bossIcon = boss;
        }

        public void SetupHighlight(Image signBandImg, RectTransform tabSelRt, Image glow, Image rim)
        {
            signBand = signBandImg; tabSel = tabSelRt; tabGlow = glow; tabRim = rim;
        }

        // ---------- vào / ra ----------

        public override void Enter(object args)
        {
            Fit();
            order.Clear();
            order.AddRange(D.Zones.OrderBy(x => x.order).Select(x => x.id));
            prev.SetOnClick(() => StepZone(-1));
            next.SetOnClick(() => StepZone(1));
            tierPrev.SetOnClick(() => StepTier(-1));
            tierNext.SetOnClick(() => StepTier(1));
            swipe.Began = () => dragX = 0;
            swipe.Dragged = d => dragX += d.x;
            swipe.Ended = () =>
            {
                if (Mathf.Abs(dragX) > Screen.width * 0.06f) StepZone(dragX < 0 ? 1 : -1);
            };
            swipe.Tapped = _ => FightDetail();
            socketTap.OnClick = MedalDetail;
            signTap.OnClick = MedalDetail;
            starTap.OnClick = StarDetail;
            prizeTap.OnClick = MedalDetail;
            starsTap.OnClick = FightDetail;
            for (int i = 0; i < nodes.Length; i++)
            {
                int k = i + 1;
                nodes[i].click.OnClick = () => Pick(k);
            }
            for (int k = 0; k < tabs.Length; k++)
            {
                int idx = k;
                tabs[k].button.SetOnClick(() => JumpZone(idx));
            }
            go.SetOnClick(Fight);
            nextChevron = tierNext.transform.Find("mui") as RectTransform;
            selFlare = 0;
            face.anchoredPosition = Vector2.zero;
            bgNext.gameObject.SetActive(false);
            squad.anchoredPosition = Vector2.zero;
            squadGroup.alpha = 1;
            sliding = stamping = false;

            int grow = -1, stampTier = 0;
            if (args is BadgeBack back)
            {
                zone = back.zone;
                var cur = Badges.Current(S, Cfg, zone);
                if (back.won && back.tierDone > 0)
                {
                    // vừa xong bậc: xem bậc vừa xong (huy hiệu còn mờ), đóng huy hiệu vào hốc rồi sang bậc mới
                    tier = back.tierDone;
                    fight = Badges.Count(Cfg, tier);
                    stampTier = back.tierDone;
                }
                else if (back.won && !back.replay && cur != null && cur.Value.tier == back.tier && cur.Value.i == back.i + 1)
                {
                    // vừa thắng trận đang đánh: xem trận kế, rãnh vàng chạy từ nút vừa thắng
                    tier = cur.Value.tier;
                    fight = cur.Value.i;
                    grow = back.i;
                }
                else
                {
                    tier = back.tier;
                    fight = back.i;
                }
            }
            else
            {
                zone = args is Elem z ? z : DefaultZone();
                (tier, fight) = DefaultView(zone);
            }
            ghost = stampTier > 0;
            Clamp();
            Render();
            FillSquad();
            slideCo = StartCoroutine(RunOut());
            if (grow > 0) StartCoroutine(GrowFill(grow));
            if (stampTier > 0) StartCoroutine(Stamp(stampTier));
        }

        public override void Exit() => ClearSquad();

        void OnDestroy()
        {
            ClearSquad();
            if (glowMat) Destroy(glowMat);
        }

        // bản lưu đổi ở chỗ khác: vẽ lại, giữ trận đang xem
        public override void Refresh()
        {
            if (sliding) return;
            Clamp();
            Render();
        }

        // dãy mở đầu tiên (theo thứ tự đảo) còn trận để đánh; không có thì dãy đầu
        Elem DefaultZone()
        {
            foreach (var z in order)
                if (Badges.Current(S, Cfg, z) != null) return z;
            return order.Count > 0 ? order[0] : Elem.Thuy;
        }

        // trận mặc định của dãy: trận đang đánh; xong dãy thì trận đầu chưa đủ 3 sao của bậc cuối; dãy chưa mở: bậc 1 trận 1
        static (int tier, int i) DefaultView(Elem z)
        {
            var s = S;
            var cfg = Cfg;
            var cur = Badges.Current(s, cfg, z);
            if (cur != null) return cur.Value;
            if (!Badges.LineOpen(s, z)) return (1, 1);
            return (Badges.MaxTier(cfg), FirstShort(z, Badges.MaxTier(cfg)));
        }

        // trận đầu chưa đủ 3 sao của một bậc đã thắng hết (đủ cả thì trận cuối)
        static int FirstShort(Elem z, int tr)
        {
            int n = Badges.Count(Cfg, tr);
            for (int i = 1; i <= n; i++)
                if (Badges.Stars(S, Cfg, z, tr, i) < 3) return i;
            return n;
        }

        // bậc cao nhất xem được: bậc đang đánh (xong dãy thì bậc cuối; dãy chưa mở thì bậc 1)
        int TopTier => Badges.Current(S, Cfg, zone)?.tier ?? (Badges.LineOpen(S, zone) ? Badges.MaxTier(Cfg) : 1);

        void Clamp()
        {
            tier = Mathf.Clamp(tier, 1, TopTier);
            fight = Mathf.Clamp(fight, 1, Badges.Count(Cfg, tier));
        }

        // sân khấu neo mép trên màn (Canvas/Nen phủ cả tai thỏ): dời xuống bằng phần tai thỏ để thanh trên nằm ngay dưới thanh tên màn và
        // chữ trên bảng đá khớp ảnh; phần trên lộ ra là lớp "tran" cùng màu mép trên ảnh. Màn dài hơn ảnh: phóng cho đáy ảnh chạm đáy màn
        void Fit()
        {
            if (!stage || !Frame) return;
            if (!stageKnown)
            {
                stageY0 = stage.anchoredPosition.y;
                stageKnown = true;
            }
            var nen = (RectTransform)stage.parent;
            var a = new Vector3[4];
            var b = new Vector3[4];
            nen.GetWorldCorners(a);
            Frame.GetWorldCorners(b);
            float sc = nen.lossyScale.y;
            Inset = sc > 0 ? Mathf.Max(0, (a[1].y - b[1].y) / sc) : 0;
            stage.anchoredPosition = new Vector2(stage.anchoredPosition.x, stageY0 - Inset);
            float s = Mathf.Max(1f, (nen.rect.height - Inset) / StageH);
            stage.localScale = new Vector3(s, s, 1);
            foreach (var (btn, dir) in new[] { (prev, -1), (next, 1) })
            {
                if (!btn) continue;
                btn.Rect.localScale = new Vector3(1 / s, 1 / s, 1);
                btn.Rect.anchoredPosition = new Vector2(dir * ArrowX / s, btn.Rect.anchoredPosition.y);
            }
            Scale = s;
        }

        void Update()
        {
            t += Mathf.Min(0.05f, Time.unscaledDeltaTime);
            Fit();
            for (int i = 0; i < anim.Length; i++)
            {
                if (anim[i] == null) continue;
                anim[i].Tint = locked ? 0.12f : 1f;
                anim[i].Show(HeroViewer.Idle, t + i * 0.37f, true, squadGroup.alpha, false, 0);
            }
            // huy hiệu đã đạt đung đưa nhẹ
            if (medal && !stamping)
                medal.rectTransform.localEulerAngles = new Vector3(0, 0, Earned && !ghost ? Mathf.Sin(t * 1.4f) * 2.6f : 0);
            // nút trận đang đánh nhún nhẹ (khi không phải nút đang xem)
            var cur = Badges.Current(S, Cfg, zone);
            if (cur != null && cur.Value.tier == tier && cur.Value.i != fight && cur.Value.i - 1 < nodes.Length)
            {
                float sc = 1 + 0.08f * Mathf.Max(0, Mathf.Sin(t * 5f));
                nodes[cur.Value.i - 1].root.localScale = new Vector3(sc, sc, 1);
            }
            // ô hệ đang chọn: quầng thở chậm (gợn sóng của shader theo cùng nhịp), loé + cụm nảy khi vừa đổi hệ
            selFlare = Mathf.Max(0, selFlare - Time.unscaledDeltaTime / 0.45f);
            if (tabGlow && tabGlow.gameObject.activeInHierarchy)
            {
                float tt = Time.unscaledTime, b = 0.5f - 0.5f * Mathf.Cos(tt * Mathf.PI * 2 / GlowPeriod);
                if (glowMat) glowMat.SetFloat("_T", tt);
                var gc = tabGlow.color;
                gc.a = Mathf.Min(1, 0.78f + 0.22f * b + 0.6f * selFlare);
                tabGlow.color = gc;
                float ps = 1 + 0.14f * selFlare * selFlare;
                tabSel.localScale = new Vector3(ps, ps, 1);
            }
            // đang xem bậc cũ, bậc đang đánh ở phía sau: chevron nút bậc sau nhích hai cái mỗi 2,2 giây
            if (nextChevron)
            {
                float off = 0;
                if (cur != null && cur.Value.tier > tier && tierNext.Interactable)
                {
                    float ph = Mathf.Repeat(t, 2.2f) / 0.5f;
                    if (ph < 1) off = Mathf.Sin(ph * Mathf.PI * 2) * 8 * (1 - ph);
                }
                nextChevron.anchoredPosition = new Vector2(Mathf.Abs(off), nextChevron.anchoredPosition.y);
            }
        }

        // dựng sticker đang chờ: không trong khung vừa bày, mỗi khung một cái, boss trước
        void LateUpdate()
        {
            if (Time.frameCount <= bindFrame || !AolaSticker.CanBuildNow) return;
            bool late = Time.unscaledTime - fillTime > RigWait;
            for (int i = 0; i < waitForm.Length; i++)
                if (waitForm[i] != null && heroes[i] != null && late) spots[i].portrait.gameObject.SetActive(true);
            for (int i = 0; i < waitForm.Length; i++)
            {
                if (waitForm[i] == null) continue;
                if (heroes[i] == null)
                {
                    waitForm[i] = null;
                    continue;
                }
                if (!AolaActor.Ready(waitForm[i])) continue;
                anim[i] = AolaSticker.TryCreate(spots[i].body, heroes[i], waitForm[i], heights[i], true);
                if (anim[i] != null)
                {
                    spots[i].portrait.gameObject.SetActive(false);
                }
                waitForm[i] = null;
                return;
            }
        }

        // ---------- vẽ ----------

        bool Open => Badges.LineOpen(S, zone);
        bool Earned => Open && Badges.Tier(S, zone) >= tier;

        // huy hiệu bậc tr đặt sao cho tâm lòng kem nằm ở pivot của img, bán kính lòng holeR; biểu tượng hệ (con) phủ ~78 % lòng
        void PlaceMedal(Image img, Image elem, Elem e, int tr, float holeR)
        {
            int k = Mathf.Clamp(tr, 1, medals.Length) - 1;
            var sp = medals[k];
            var h = holes[k];
            img.sprite = sp;
            float hh = holeR / Mathf.Max(0.05f, h.z);
            float ww = sp ? hh * sp.rect.width / sp.rect.height : hh;
            var rt = img.rectTransform;
            rt.pivot = new Vector2(h.x, h.y);
            rt.sizeDelta = new Vector2(ww, hh);
            if (!elem) return;
            elem.sprite = Icon("e_" + Keys.Of(e));
            var er = elem.rectTransform;
            er.anchorMin = er.anchorMax = new Vector2(h.x, h.y);
            er.pivot = new Vector2(0.5f, 0.5f);
            er.anchoredPosition = Vector2.zero;
            er.sizeDelta = new Vector2(holeR * 1.56f, holeR * 1.56f);
        }

        void Render()
        {
            var s = S;
            var d = D;
            var cfg = Cfg;
            bool temple = Badges.TempleOpen(s), open = Open;
            locked = !open;
            int z = (int)zone, n = Badges.Count(cfg, tier);
            var cur = Badges.Current(s, cfg, zone);
            bool now = cur != null && cur.Value.tier == tier && cur.Value.i == fight;
            bool won = open && Badges.Won(s, cfg, zone, tier, fight);
            int star = won ? Badges.Stars(s, cfg, zone, tier, fight) : 0;
            var tierColor = BadgeArt.ColorOf(tier);

            // mặt đền
            if (z < shrines.Length) bg.sprite = shrines[z];
            if (z < tops.Length) ceil.color = tops[z];
            if (side && z < bottoms.Length) side.color = bottoms[z];

            // bảng đá: hệ · bậc, phần cộng
            signTitle.text = Loc.F("{0} · {1}", Elements.Name(zone), Badges.TierName(cfg, tier));
            // chữ sáng viền mực trên băng màu hệ (chữ màu bậc trên gỗ sáng khó đọc); hệ màu sáng (Kim, Thổ) thì băng sẫm hơn cho chữ trắng nổi
            if (signBand)
            {
                var ec = Theme.Of(zone);
                signBand.color = Color.Lerp(ec, Theme.Ink, 0.12f + Mathf.Clamp01((ec.grayscale - 0.45f) * 1.2f));
                signTitle.color = Color.white;
            }
            else signTitle.color = tierColor;
            string trait = cfg.badges.traitTiers.Contains(tier) ? " · " + (Badges.TraitLevel(cfg, tier) == 1 ? Loc.T("mở ") : Loc.T("nâng ")) + Badges.TraitName(cfg, zone) : "";
            signSub.text = Loc.F("Hệ {0} +{1:0}% Máu, Công, Thủ", Elements.Name(zone), Badges.Bonus(cfg, tier) * 100) + trait;
            signSub.color = Earned ? Theme.Hex("#3d6b22") : Theme.Hex("#7a5a3c");

            // hốc tròn: huy hiệu (đạt: đủ màu; chưa: bóng mờ) hoặc ổ khoá
            medal.gameObject.SetActive(open);
            socketLock.SetActive(!open);
            if (open)
            {
                PlaceMedal(medal, medalElem, zone, tier, HoleR);
                bool lit = Earned && !ghost;
                medal.color = lit ? Color.white : Ghost;
                medalElem.color = lit ? Color.white : new Color(1, 1, 1, 0.32f);
            }

            // đầu thanh: bậc đang xem, sao cả đền tới mốc kế
            PlaceMedal(headMedal, headElem, zone, tier, 58 * holes[Mathf.Clamp(tier, 1, holes.Length) - 1].z);
            headMedal.color = Earned ? Color.white : new Color(1, 1, 1, 0.55f);
            headText.text = open ? $"{Badges.TierName(cfg, tier)} {Mathf.Min(WonCount(), n)}/{n}" : Badges.TierName(cfg, tier);
            Arrow(tierPrev, open && tier > 1);
            Arrow(tierNext, open && tier < TopTier);
            int total = Badges.TotalStars(s, cfg), nextGift = Badges.NextGift(s, cfg);
            starText.text = nextGift > 0 ? $"{total}/{Badges.GiftAt(cfg, nextGift)}" : $"{total}";
            var gift = nextGift > 0 ? Badges.GiftOf(cfg, nextGift) : null;
            giftIcon.gameObject.SetActive(gift != null);
            if (gift != null) giftIcon.sprite = GiftSprite(gift);

            // rãnh trận
            for (int i = 0; i < nodes.Length; i++)
            {
                bool on = i < n;
                nodes[i].root.gameObject.SetActive(on);
                if (on) BindNode(nodes[i], i + 1, n, cur);
            }
            if (fight - 1 < nodes.Length) nodes[fight - 1].root.SetAsLastSibling(); // nút đang xem (to hơn) vẽ đè hai nút cạnh
            SetFill(FillTo(cur, n));
            marker.anchoredPosition = new Vector2(NodeX(fight, n), marker.anchoredPosition.y);
            marker.gameObject.SetActive(open);

            // cuối rãnh: rương xong bậc, đá tiến hóa, đá tinh
            var chest = Pachinko.FromKey(cfg.badges.chest[Mathf.Min(tier, cfg.badges.chest.Count) - 1]);
            prizeChest.sprite = ChestSprite(chest);
            bool tierWon = Earned;
            prizeChest.color = tierWon ? new Color(1, 1, 1, 0.6f) : Color.white;
            prizeDone.SetActive(tierWon);
            int evo = tier <= cfg.badges.evo.Length ? cfg.badges.evo[tier - 1] : 0, cry = tier <= cfg.badges.crystal.Length ? cfg.badges.crystal[tier - 1] : 0;
            evoTag.SetActive(evo > 0 && !tierWon);
            evoText.text = "×" + evo;
            crystalTag.SetActive(cry > 0 && !tierWon);
            crystalText.text = "×" + cry;

            // sân: thẻ cấp, thẻ khoá
            var st = Badges.Stage(d, zone, tier, fight, S);
            var stand = Stand[Mathf.Clamp(st.enemies.Count, 1, Stand.Length) - 1];
            for (int i = 0; i < spots.Length; i++)
            {
                var en = i < st.enemies.Count && i < stand.Length ? st.enemies[i] : null;
                bool show = en != null && open;
                spots[i].tag.SetActive(show);
                if (!show) continue;
                spots[i].tagText.text = $"Lv{en.level}";
                spots[i].tagText.color = en.boss && s.level < en.level - 2 ? Theme.RedD : Theme.Text;
            }
            lockCard.SetActive(!open);
            lockText.text = !temple ? Loc.T("Thắng mini boss đầu tiên ở một đảo bất kỳ để mở Đền Huy Hiệu")
                : Loc.F("Thắng mini boss {0} (ải {1}) để mở", d.Zone(zone).name, Islands.MiniAt(zone));

            // dải đáy: sao của trận, nút chính, thưởng trận
            starsCard.SetActive(open && (won || now));
            for (int i = 0; i < fightStars.Length; i++) fightStars[i].color = i < star ? Color.white : StarOff;
            bool replay = won && star < 3;
            go.name = "danh_tran";
            go.SetText(!open ? Loc.T("Khoá") : now ? Loc.T("Đánh") : replay ? Loc.T("Đánh lại") : won ? Loc.T("Đủ sao") : Loc.T("Khoá"));
            go.SetRole(now ? BtnColor.Green : replay ? BtnColor.Yellow : BtnColor.Paper);
            go.Interactable = open && (now || replay);
            rewardCard.SetActive(open && (now || replay));
            if (now)
            {
                rewardIcon.sprite = ballIcon;
                rewardText.text = "+" + (cfg.badges.ballsBase + cfg.badges.ballsPerTier * tier);
            }
            else if (replay)
            {
                rewardIcon.sprite = starIcon;
                rewardText.text = Loc.T("Lấy sao");
            }

            BindTabs(zone);
        }

        // nút đổi bậc: không đi được thì mờ hẳn (vẫn chạm được để lắc + kêu lỗi), đi được thì đủ màu
        static void Arrow(SketchButton b, bool on)
        {
            b.Interactable = on;
            var cg = b.GetComponent<CanvasGroup>();
            if (cg) cg.alpha = on ? 1 : ArrowOff;
        }

        // ô hệ: sel là hệ đang chọn (đổi hệ thì gọi ngay lúc bấm, trước khi đền lướt xong)
        void BindTabs(Elem sel)
        {
            for (int k = 0; k < tabs.Length; k++)
            {
                bool on = k < order.Count;
                tabs[k].button.gameObject.SetActive(on);
                if (on) BindTab(tabs[k], order[k], order[k] == sel);
            }
            AimTabSel(sel);
        }

        // cụm làm nổi (quầng + viền sáng) đặt đúng sau ô hệ đang chọn
        void AimTabSel(Elem sel)
        {
            if (!tabSel) return;
            int k = order.IndexOf(sel);
            bool on = k >= 0 && k < tabs.Length && tabs[k].button;
            tabSel.gameObject.SetActive(on);
            if (!on) return;
            var tr = tabs[k].button.Rect;
            tabSel.anchoredPosition = new Vector2(tr.anchoredPosition.x, TabLift);
            var rim = tr.rect.size * TabSelScale + 2 * RimPad * Vector2.one;
            var c = Theme.Of(sel);
            if (tabRim)
            {
                tabRim.rectTransform.sizeDelta = rim;
                tabRim.color = Color.Lerp(c, Color.white, 0.6f);
            }
            if (tabGlow) FitTabGlow(rim, Color.Lerp(c, Color.white, 0.35f));
        }

        // quầng toả màu hệ sau ô chọn (cách làm như nút ×2 quà hôm nay, DailyGiftView.FitGlow): Image không ảnh tràn TabGlowPad mỗi bên
        void FitTabGlow(Vector2 box, Color c)
        {
            if (!glowMat)
            {
                var src = Resources.Load<Material>("UIRadiantGlow");
                if (!src)
                {
                    tabGlow.gameObject.SetActive(false);
                    return;
                }
                glowMat = new Material(src);
                glowMat.SetFloat("_Glow", 1f);
                glowMat.SetFloat("_Rays", 0.35f);
                glowMat.SetFloat("_RayN", 7);
                glowMat.SetFloat("_Rim", 0.25f);
                glowMat.SetFloat("_RimS", 8);
                glowMat.SetFloat("_Wave", 0.12f);
                glowMat.SetFloat("_Reach", 50);
                glowMat.SetFloat("_Radius", 20);
                glowMat.SetFloat("_Period", GlowPeriod);
                glowMat.SetVector("_Ellipse", new Vector4(1.2f, 1.9f, 0, 0));
            }
            var rt = tabGlow.rectTransform;
            rt.anchorMin = rt.anchorMax = rt.pivot = new Vector2(0.5f, 0.5f);
            rt.anchoredPosition = Vector2.zero;
            rt.sizeDelta = box + 2 * TabGlowPad;
            tabGlow.sprite = null;
            tabGlow.raycastTarget = false;
            tabGlow.material = glowMat;
            glowMat.SetVector("_Box", new Vector4(box.x * 0.5f, box.y * 0.5f, 0, 0));
            glowMat.SetVector("_Size", new Vector4(rt.sizeDelta.x, rt.sizeDelta.y, 0, 0));
            glowMat.SetVector("_Pad", new Vector4(TabGlowPad.x, TabGlowPad.y, 0, 0));
            c.a = tabGlow.color.a;
            tabGlow.color = c;
        }

        int WonCount()
        {
            int n = Badges.Count(Cfg, tier), c = 0;
            for (int i = 1; i <= n; i++)
                if (Badges.Won(S, Cfg, zone, tier, i)) c++;
            return c;
        }

        static float NodeX(int i, int n) => n <= 1 ? (RailL + RailR) / 2 : RailL + (i - 1) * (RailR - RailL) / (n - 1);

        // phần rãnh tô vàng: tới nút trận đang đánh (bậc đang đánh), cả rãnh (bậc đã qua), không (dãy chưa mở)
        float FillTo((int tier, int i)? cur, int n)
        {
            if (!Open) return RailL;
            if (cur == null || cur.Value.tier > tier) return RailR;
            return cur.Value.tier == tier ? NodeX(cur.Value.i, n) : RailL;
        }

        void SetFill(float x) => railFill.sizeDelta = new Vector2(Mathf.Max(0, x - RailL), railFill.sizeDelta.y);

        void BindNode(Node nd, int i, int n, (int tier, int i)? cur)
        {
            var s = S;
            var cfg = Cfg;
            bool open = Open, won = open && Badges.Won(s, cfg, zone, tier, i);
            bool now = cur != null && cur.Value.tier == tier && cur.Value.i == i, sel = i == fight;
            int star = won ? Badges.Stars(s, cfg, zone, tier, i) : 0;
            nd.root.anchoredPosition = new Vector2(NodeX(i, n), nd.root.anchoredPosition.y);
            bool boss = i == n;
            nd.icon.gameObject.SetActive(boss);
            nd.icon.sprite = bossIcon;
            nd.icon.color = won || now ? Color.white : new Color(1, 1, 1, 0.55f);
            nd.num.gameObject.SetActive(!boss);
            nd.num.text = i.ToString();
            nd.num.color = won || now ? NodeInk : new Color(0.42f, 0.38f, 0.5f, 1);
            nd.disc.color = won ? DoneFill : now ? NextFill : LockFill;
            nd.ring.color = sel ? Theme.Yellow : NodeInk;
            for (int k = 0; k < nd.stars.Length; k++)
            {
                nd.stars[k].gameObject.SetActive(won);
                nd.stars[k].color = k < star ? Color.white : StarOff;
            }
            float sc = sel ? 1.18f : 1f;
            nd.root.localScale = new Vector3(sc, sc, 1);
        }

        void BindTab(Tab tb, Elem z, bool sel)
        {
            var s = S;
            var cfg = Cfg;
            bool open = Badges.LineOpen(s, z);
            int tr = Badges.Tier(s, z);
            PlaceMedal(tb.medal, tb.elem, z, Mathf.Max(1, tr), 96 * holes[Mathf.Clamp(Mathf.Max(1, tr), 1, holes.Length) - 1].z);
            float lum = sel ? 1 : 0.78f; // ô không chọn: huy hiệu, biểu tượng tối theo ô
            Color Lum(float a) => new Color(lum, lum, lum, a);
            tb.medal.color = Lum(open && tr > 0 ? 1 : open ? 0.5f : 0.3f);
            tb.elem.color = Lum(open ? 1 : 0.45f);
            tb.lockMark.SetActive(!open);
            tb.dot.SetActive(open && tr == 0 && s.badges[(int)z].won == 0);
            tb.label.text = !open ? Loc.T("Khoá") : tr > 0 ? Badges.TierName(cfg, tr) : Loc.T("Mới");
            tb.label.color = sel ? Color.white : new Color(0.84f, 0.82f, 0.9f, open ? 0.85f : 0.6f);
            tb.button.name = "thu_thach_" + Keys.Of(z); // giữ tên nút bản cũ cho PlayTour (thu_thach_thuy rồi danh_tran)
            var c = Theme.Of(z);
            tb.button.SetColor(sel ? c : Color.Lerp(c, TabDark, open ? 0.5f : 0.7f));
            float sc = sel ? TabSelScale : TabIdleScale;
            var rt = tb.button.Rect;
            rt.localScale = new Vector3(sc, sc, 1);
            rt.anchoredPosition = new Vector2(rt.anchoredPosition.x, sel ? TabLift : 0);
        }

        static string ChestArt(SlotKind k) => k == SlotKind.ChestGold ? "pk_ruong_vang" : k == SlotKind.ChestSilver ? "pk_ruong_bac" : "pk_ruong_go";

        static Sprite ChestSprite(SlotKind k)
        {
            string n = ChestArt(k);
            return ArtLibrary.Current && ArtLibrary.Current.HasArt(n) ? ArtLibrary.Current.Get(n) : Icon("chest");
        }

        // icon quà của một mốc sao: rương nếu có, không thì đá tiến hóa > đá tinh > đá tiềm năng
        Sprite GiftSprite(BadgeGift g) =>
            !string.IsNullOrEmpty(g.chest) ? ChestSprite(Pachinko.FromKey(g.chest)) : g.evo > 0 ? evoIcon : g.crystal > 0 ? crystalIcon : Icon("rock");

        // ---------- địch trên sân ----------

        void ClearSquad()
        {
            for (int i = 0; i < anim.Length; i++)
            {
                anim[i]?.Destroy();
                anim[i] = null;
                waitForm[i] = null;
                heroes[i] = null;
            }
        }

        // bày địch của trận đang xem: sticker dựng dần ở LateUpdate; tướng chưa nhập rig thì chân dung tĩnh ngay; dãy chưa mở thì bóng tối
        void FillSquad()
        {
            ClearSquad();
            var d = D;
            var st = Badges.Stage(d, zone, tier, fight, S);
            var stand = Stand[Mathf.Clamp(st.enemies.Count, 1, Stand.Length) - 1];
            for (int i = 0; i < spots.Length; i++)
            {
                var sp = spots[i];
                var en = i < st.enemies.Count && i < stand.Length ? st.enemies[i] : null;
                var h = en != null ? d.Hero(en.hero) : null;
                sp.root.gameObject.SetActive(h != null);
                if (h == null) continue;
                int star = Math.Max(1, Teams.EnemyStar(en.level));
                var at = stand[i];
                heroes[i] = h;
                heights[i] = at.z;
                standPos[i] = new Vector2(at.x, at.y);
                sp.root.anchoredPosition = standPos[i];
                sp.root.localScale = Vector3.one;
                string form = HeroArt.FormOf(h, star).aola;
                bool rig = AolaActor.Find(form, out _, out _);
                var c = PortraitBoxes.Of(form);
                sp.portrait.Bind(h, at.z * 1.2f / Mathf.Max(0.2f, c.height), locked, star);
                var pr = sp.portrait.Rect;
                pr.anchorMin = pr.anchorMax = new Vector2(0.5f, 0);
                pr.pivot = new Vector2(c.center.x, c.yMin);
                pr.anchoredPosition = Vector2.zero;
                pr.localScale = new Vector3(-1, 1, 1);
                sp.portrait.gameObject.SetActive(!rig);
                if (rig)
                {
                    waitForm[i] = form;
                    AolaActor.Ready(form);
                }
            }
            bindFrame = Time.frameCount;
            fillTime = Time.unscaledTime;
        }

        // địch vừa bày bước ra từ hốc huy hiệu tới chỗ đứng: chờ rig (tối đa RigWait), rồi từng con nhỏ → to, nhún một cái
        IEnumerator RunOut()
        {
            sliding = true;
            squad.anchoredPosition = Vector2.zero;
            squadGroup.alpha = 0;
            float t0 = Time.unscaledTime;
            while (App.Router.Busy && Time.unscaledTime - t0 < 10) yield return null; // vừa vào màn: chờ mây chuyển cảnh tan
            t0 = Time.unscaledTime;
            fillTime = Mathf.Max(fillTime, t0);
            while (waitForm.Any(w => w != null) && Time.unscaledTime - t0 < RigWait) yield return null;
            int n = heroes.Count(h => h != null);
            if (n > 0) App.Audio.Play("whoosh", 0.45f, 1.1f);
            float len = RunLen + RunLag * Mathf.Max(0, n - 1);
            for (float u = 0; u < len; u += Time.unscaledDeltaTime)
            {
                squadGroup.alpha = Mathf.Clamp01(u / 0.08f);
                for (int i = 0; i < spots.Length; i++)
                {
                    if (heroes[i] == null) continue;
                    float a = Mathf.Clamp01((u - i * RunLag) / RunLen);
                    float e = 1 - Mathf.Pow(1 - a, 3);
                    var p = Vector2.LerpUnclamped(Gate, standPos[i], e);
                    p.y += Mathf.Sin(a * Mathf.PI) * 60;
                    spots[i].root.anchoredPosition = p;
                    float sc = Mathf.Lerp(0.25f, 1f, e);
                    spots[i].root.localScale = new Vector3(sc, sc, 1);
                }
                yield return null;
            }
            squadGroup.alpha = 1;
            for (int i = 0; i < spots.Length; i++)
            {
                if (heroes[i] == null) continue;
                spots[i].root.anchoredPosition = standPos[i];
                spots[i].root.localScale = Vector3.one;
            }
            sliding = false;
            slideCo = null;
        }

        // vừa thắng trận đang đánh: rãnh vàng chạy từ nút vừa thắng tới nút kế, nút kế nảy
        IEnumerator GrowFill(int from)
        {
            int n = Badges.Count(Cfg, tier);
            SetFill(NodeX(from, n));
            float t0 = Time.unscaledTime;
            while (App.Router.Busy && Time.unscaledTime - t0 < 10) yield return null;
            yield return new WaitForSecondsRealtime(0.35f);
            float x0 = NodeX(from, n), x1 = NodeX(from + 1, n);
            for (float u = 0; u < 0.45f; u += Time.unscaledDeltaTime)
            {
                float a = u / 0.45f;
                SetFill(Mathf.Lerp(x0, x1, 1 - (1 - a) * (1 - a)));
                yield return null;
            }
            SetFill(x1);
            App.Audio.Play("stamp", 0.55f, 1.15f);
            Haptics.Play(Haptic.UiTap);
            if (from < nodes.Length) yield return ChestBox.Pop(nodes[from].root, 1.35f);
            Render();
        }

        // vừa xong bậc: huy hiệu mờ trong hốc đóng vào (phóng rồi nảy về, đủ màu), rồi sang bậc mới (nếu còn)
        IEnumerator Stamp(int done)
        {
            float t0 = Time.unscaledTime;
            while (App.Router.Busy && Time.unscaledTime - t0 < 10) yield return null;
            yield return new WaitForSecondsRealtime(0.7f);
            stamping = true;
            var rt = medal.rectTransform;
            for (float u = 0; u < 0.16f; u += Time.unscaledDeltaTime)
            {
                float a = u / 0.16f;
                rt.localScale = Vector3.one * Mathf.Lerp(1f, 1.35f, a);
                yield return null;
            }
            ghost = false;
            Render();
            App.Audio.Play("stamp", 0.8f, 0.95f);
            Haptics.Play(Haptic.Stamp);
            for (float u = 0; u < 0.22f; u += Time.unscaledDeltaTime)
            {
                float a = u / 0.22f;
                rt.localScale = Vector3.one * (1 + 0.35f * (1 - a) * Mathf.Cos(a * Mathf.PI * 2.5f));
                yield return null;
            }
            rt.localScale = Vector3.one;
            stamping = false;
            yield return ChestBox.Pop(sign, 1.08f);
            yield return new WaitForSecondsRealtime(1.1f);
            var cur = Badges.Current(S, Cfg, zone);
            if (cur != null && cur.Value.tier == done + 1 && !sliding) Go(cur.Value.tier, cur.Value.i);
        }

        // ---------- chọn trận / bậc / hệ ----------

        // đổi trận hoặc bậc trong cùng đền: địch cũ lướt ra, địch mới bước ra từ hốc; bảng đá nảy
        void Go(int tr, int i)
        {
            SketchButton.Sound?.Invoke("pick");
            Haptics.Play(Haptic.UiTap);
            if (slideCo != null) StopCoroutine(slideCo);
            slideCo = StartCoroutine(Slide(tr, i));
        }

        IEnumerator Slide(int tr, int i)
        {
            sliding = true;
            for (float u = 0; u < SlideOut; u += Time.unscaledDeltaTime)
            {
                float a = u / SlideOut;
                squadGroup.alpha = 1 - a;
                yield return null;
            }
            bool tierChanged = tr != tier;
            tier = tr;
            fight = i;
            Clamp();
            Render();
            FillSquad();
            if (tierChanged)
            {
                StartCoroutine(ChestBox.Pop(medal.rectTransform, 1.12f));
                StartCoroutine(ChestBox.Pop(sign, 1.06f));
            }
            yield return RunOut();
        }

        void Pick(int i)
        {
            if (sliding || i == fight) return;
            var cfg = Cfg;
            if (!Open)
            {
                App.Toasts.Show(lockText.text, Icon("lock"));
                return;
            }
            var cur = Badges.Current(S, cfg, zone);
            bool now = cur != null && cur.Value.tier == tier && cur.Value.i == i;
            if (!now && !Badges.Won(S, cfg, zone, tier, i))
            {
                App.Toasts.Show(Loc.F("Thắng trận {0} trước", cur?.i ?? 1), Icon("lock"));
                if (i - 1 < nodes.Length) StartCoroutine(ChestBox.Pop(nodes[i - 1].root, 1.1f));
                return;
            }
            Go(tier, i);
        }

        void StepTier(int dir)
        {
            if (sliding) return;
            int tr = Mathf.Clamp(tier + dir, 1, TopTier);
            if (tr == tier) return;
            var cur = Badges.Current(S, Cfg, zone);
            int i = cur != null && cur.Value.tier == tr ? cur.Value.i : FirstShort(zone, tr);
            Go(tr, i);
        }

        void StepZone(int dir)
        {
            int n = order.Count;
            if (sliding || n < 2) return;
            int k = order.IndexOf(zone);
            SwitchZone(order[(k + dir + n) % n], dir);
        }

        void JumpZone(int k)
        {
            if (sliding || k < 0 || k >= order.Count || order[k] == zone) return;
            SwitchZone(order[k], k > order.IndexOf(zone) ? 1 : -1);
        }

        void SwitchZone(Elem z, int dir)
        {
            SketchButton.Sound?.Invoke("pick");
            Haptics.Play(Haptic.UiTap);
            BindTabs(z);
            selFlare = 1;
            if (slideCo != null) StopCoroutine(slideCo);
            slideCo = StartCoroutine(ZoneSlide(z, dir));
        }

        // sang đền khác: cả mặt đền (nền, bảng, hốc, địch) lướt ra phía ngược hướng vuốt, ảnh đền mới lướt vào; tới nơi thì gán đền mới cho
        // mặt đền (cùng ảnh nên liền mạch), địch mới bước ra từ hốc
        IEnumerator ZoneSlide(Elem z, int dir)
        {
            sliding = true;
            int zi = (int)z;
            bgNext.sprite = zi < shrines.Length ? shrines[zi] : null;
            bgNext.gameObject.SetActive(true);
            Color c0 = ceil.color, c1 = zi < tops.Length ? tops[zi] : c0;
            Color s0 = side ? side.color : Color.clear, s1 = zi < bottoms.Length ? bottoms[zi] : s0;
            App.Audio.Play("whoosh", 0.4f, 0.9f);
            for (float u = 0; u < ZoneLen; u += Time.unscaledDeltaTime)
            {
                float a = u / ZoneLen, e = a < 0.5f ? 4 * a * a * a : 1 - Mathf.Pow(-2 * a + 2, 3) / 2;
                face.anchoredPosition = new Vector2(-dir * SlideX * e, 0);
                bgNext.rectTransform.anchoredPosition = new Vector2(dir * SlideX * (1 - e), 0);
                ceil.color = Color.Lerp(c0, c1, e);
                if (side) side.color = Color.Lerp(s0, s1, e);
                yield return null;
            }
            zone = z;
            (tier, fight) = DefaultView(z);
            ghost = false;
            ClearSquad();
            squadGroup.alpha = 0;
            Render();
            FillSquad();
            face.anchoredPosition = Vector2.zero;
            bgNext.gameObject.SetActive(false);
            StartCoroutine(ChestBox.Pop(sign, 1.06f));
            if (Open) StartCoroutine(ChestBox.Pop(medal.rectTransform, 1.1f));
            yield return RunOut();
        }

        // ---------- hộp chi tiết, vào trận ----------

        string TierRewardText(int tr)
        {
            var cfg = Cfg;
            var parts = new List<string> { Pachinko.ChestName(Pachinko.FromKey(cfg.badges.chest[Mathf.Min(tr, cfg.badges.chest.Count) - 1])) };
            if (tr <= cfg.badges.evo.Length && cfg.badges.evo[tr - 1] > 0) parts.Add(Loc.F("{0} đá tiến hóa", cfg.badges.evo[tr - 1]));
            if (tr <= cfg.badges.crystal.Length && cfg.badges.crystal[tr - 1] > 0) parts.Add(Loc.F("{0} đá tinh", cfg.badges.crystal[tr - 1]));
            return string.Join(", ", parts);
        }

        void FightDetail()
        {
            if (sliding) return;
            var s = S;
            var d = D;
            var cfg = Cfg;
            int n = Badges.Count(cfg, tier);
            var st = Badges.Stage(d, zone, tier, fight, S);
            var sb = new StringBuilder();
            foreach (var en in st.enemies)
                sb.AppendLine(Loc.F("{0}: {1}, cấp {2}", en.boss ? Loc.T("Boss") : Loc.T("Phụ"), d.Hero(en.hero)?.name ?? en.hero, en.level));
            if (!Open) sb.AppendLine(lockText.text);
            sb.AppendLine();
            sb.AppendLine(Loc.T("3 sao mỗi trận:"));
            sb.AppendLine(Loc.T("★ Thắng"));
            sb.AppendLine(Loc.T("★ Không tướng nào gục"));
            sb.AppendLine(Loc.F("★ Thắng trong {0} hiệp", Badges.StarRounds(cfg, st.enemies.Count)));
            if (Open && Badges.Won(s, cfg, zone, tier, fight)) sb.AppendLine(Loc.F("Đã lấy {0}/3 sao. Đánh lại để lấy thêm.", Badges.Stars(s, cfg, zone, tier, fight)));
            sb.AppendLine();
            sb.AppendLine(Loc.F("Thắng lần đầu: +{0} bi", cfg.badges.ballsBase + cfg.badges.ballsPerTier * tier));
            sb.Append(Loc.F("Xong bậc {0}: {1}", Badges.TierName(cfg, tier), TierRewardText(tier)));
            App.Modals.Alert(Loc.F("{0} · {1} · Trận {2}/{3}", Elements.Name(zone), Badges.TierName(cfg, tier), fight, n), sb.ToString(), Loc.T("Đóng"));
        }

        void MedalDetail()
        {
            if (sliding) return;
            var cfg = Cfg;
            var sb = new StringBuilder();
            sb.AppendLine(BadgeResult.TierBody(cfg, zone, tier));
            int next = Badges.NextTraitTier(cfg, tier);
            if (next > 0 && !cfg.badges.traitTiers.Contains(tier))
                sb.AppendLine(Loc.F("Bậc {0} mở đặc tính {1}.", Badges.TierName(cfg, next), Badges.TraitName(cfg, zone)));
            sb.AppendLine();
            if (!Open) sb.Append(lockText.text);
            else if (Earned) sb.Append(Loc.F("Đã đạt · {0}/{1} sao của bậc", Badges.TierStars(S, cfg, zone, tier), 3 * Badges.Count(cfg, tier)));
            else sb.Append(Loc.F("Thắng đủ {0} trận để nhận: {1}", Badges.Count(cfg, tier), TierRewardText(tier)));
            App.Modals.Alert(Loc.F("Huy hiệu {0} · {1}", Elements.Name(zone), Badges.TierName(cfg, tier)), sb.ToString(), Loc.T("Đóng"));
        }

        void StarDetail()
        {
            if (sliding) return;
            var s = S;
            var cfg = Cfg;
            var sb = new StringBuilder();
            sb.AppendLine(Loc.F("Sao cả đền: {0}/{1}", Badges.TotalStars(s, cfg), Badges.MaxStars(cfg)));
            int m = Badges.NextGift(s, cfg);
            if (m == 0) sb.AppendLine(Loc.T("Đã nhận hết mốc sao."));
            for (int k = 0; m > 0 && k < 3 && m + k <= Badges.GiftsTotal(cfg); k++)
            {
                var g = Badges.GiftOf(cfg, m + k);
                var parts = new List<string>();
                if (!string.IsNullOrEmpty(g.chest)) parts.Add(Pachinko.ChestName(Pachinko.FromKey(g.chest)));
                if (g.evo > 0) parts.Add(Loc.F("{0} đá tiến hóa", g.evo));
                if (g.crystal > 0) parts.Add(Loc.F("{0} đá tinh", g.crystal));
                if (g.stones > 0) parts.Add(Loc.F("{0} đá tiềm năng", g.stones));
                sb.AppendLine(Loc.F("Mốc {0} sao: {1}", Badges.GiftAt(cfg, m + k), string.Join(", ", parts)));
            }
            sb.AppendLine();
            sb.Append(Loc.F("Mỗi trận 3 sao: thắng · không ai gục · thắng trong {0} hiệp mỗi địch. Đánh lại để lấy thêm sao.", cfg.badges.starRounds));
            App.Modals.Alert(Loc.T("Sao đền"), sb.ToString(), Loc.T("Đóng"));
        }

        void Fight()
        {
            if (sliding || !Open) return;
            var cfg = Cfg;
            var cur = Badges.Current(S, cfg, zone);
            bool now = cur != null && cur.Value.tier == tier && cur.Value.i == fight;
            bool replay = Badges.Won(S, cfg, zone, tier, fight) && Badges.Stars(S, cfg, zone, tier, fight) < 3;
            if (now || replay) StagePrep.OpenBadge(zone, tier, fight);
        }

        // ---------- cho lượt chụp ----------

        public void ZoneForTest(Elem z) => JumpZone(order.IndexOf(z));
        public void PickForTest(int i) => Pick(i);
        public void TierForTest(int dir) => StepTier(dir);
        public bool SquadReady => !sliding && waitForm.All(w => w == null);
        public float Inset { get; private set; } // phần tai thỏ (đơn vị canvas) sân khấu đang dời xuống
        public float Scale { get; private set; } = 1; // hệ số phóng sân khấu cho vừa chiều cao màn
    }
}

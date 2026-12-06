// Thanh trên dùng chung cho mọi scene (trong prefab App ở Boot, đổi theo SceneRoot.Bar):
// - Hud (sảnh): vòng cấp có cung EXP, chip bi, nút AFK (số bi chờ hoặc số phút, nhún khi có từ 5 bi, chấm đỏ khi có rương AFK mở được), nút Sổ tay;
//   Thanh Hud dùng chung cho sảnh, Nhà và đảo Casino (người dùng 2026-11-27: "các UI này sống qua các màn home/đảo chính/đảo casino ...
//   ở 2 scene kia bỏ tên và nút back đi"), đi kèm giao diện sảnh chung LobbyDock (hàng nút đáy, cột công trình, cột ưu đãi); Sổ tay mở từ
//   màn nào thì quay lại màn đó.
// - Back (scene con): nút quay lại, tên scene, ô cấp tròn, chip bi.
// - Sảnh bản 4 (người dùng 2026-12-02, ảnh sảnh Clash Royale: "thiết kế lại UI phần đảo chính này cho gọn gàng"; menu "PokiClash/Prefab/
//   Sảnh và đảo/Sảnh bản 4: thanh EXP, banner, icon gọn", Editor/HubHudMenu.cs): hàng trên là huy hiệu cấp + THANH EXP ngang (số EXP / EXP
//   lên cấp; vòng EXP cũ quanh huy hiệu tắt lúc chạy), nút ≡ ô vuông góc phải (mở Sổ tay như nút bánh răng cũ); dưới là BANNER người
//   chơi (ảnh banner đang dùng + tên; chỉ ở sảnh), chạm mở màn hồ sơ (ProfileDialog). Nút AFK dời thành ô đầu cột trái (ô vuông đồng hồ
//   cát, số bi / giờ ở đáy ô); khi ô AFK hiện thì nhóm ưu đãi lùi xuống một ô.
// Chip bi chỉ hiện ở máy bi và đảo Casino (người dùng 2026-11-27: "Phần số bi chỉ cần hiện khi ở máy pinball hoặc đảo casino"); túi bi đầy
// (BallBag) thì số đỏ.
using PokiClash.Core;
using PokiClash.UI;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace PokiClash
{
    public sealed class TopBars : MonoBehaviour
    {
        [SerializeField] RectTransform hud, back;
        [SerializeField] Image expArc;
        [SerializeField] TextMeshProUGUI lvText, ballsText, backTitle, backLv, backBalls;
        [SerializeField] SketchButton afkBtn, notebookBtn, backBtn;
        [SerializeField] GameObject afkDot;
        // ô cấp tròn của thanh màn con (chép Hud/vong_cap, menu "PokiClash/Prefab/Máy bi: thanh túi bi, ô cấp tròn", 2026-11-27: người dùng
        // "ô level để nhất quán 1 kiểu ô tròn level ở màn đảo chính thôi"): thay chip "Cấp N"; máy bi có vòng cấp riêng nên ẩn
        [SerializeField] GameObject backBadge;
        [SerializeField] Image backArc;
        [SerializeField] TextMeshProUGUI backLvNum;
        // giao diện sảnh chung (App.prefab, nút sanh_chung; menu "PokiClash/Prefab/Sảnh và đảo/Sảnh chung: ..."): hiện cùng thanh Hud
        [SerializeField] LobbyDock lobby;
        // sảnh bản 4 (HubHudMenu): thanh EXP ngang, ô banner người chơi, nhóm ưu đãi cột trái lùi khi có ô AFK; trống thì như cũ
        [SerializeField] RectTransform expFill; // vạch đầy trong lòng thanh EXP (neo trái, rộng theo phần EXP)
        [SerializeField] TextMeshProUGUI expText;
        // thanh EXP nét v2 (người dùng 2026-12-06 "to hơn, đẹp hơn, rõ ràng hơn"; menu "PokiClash/Prefab/Sảnh và đảo/Sảnh: thanh EXP nét v2"):
        // ruột vàng khi cấp tối đa thay ruột xanh; trống thì như cũ
        [SerializeField] Sprite expFillMax;
        Image expFillImg;
        Sprite expFillBase;
        [SerializeField] RectTransform banner;
        [SerializeField] Image bannerArt;
        [SerializeField] TextMeshProUGUI bannerName;
        [SerializeField] ClickCatcher bannerClick;
        [SerializeField] RectTransform afkShift;
        [SerializeField] float afkStep;
        // sao cấp tím ở đầu thanh EXP, số cấp ở giữa (người dùng 2026-12-02: "bỏ cái icon tròn sau banner đi, thanh kinh nghiệm nên thêm 1
        // cái icon ... kiểu ngôi sao tím rồi cho số vào đấy"): có sao thì huy hiệu cấp tròn cũ (vong_cap) ẩn lúc chạy; prefab vẫn giữ
        // vong_cap vì menu thanh máy bi chép nó
        [SerializeField] RectTransform levelStar;
        [SerializeField] TextMeshProUGUI levelStarText;
        // khiên bậc Đấu Trường ở góc phải dải tên dưới banner (người dùng 2026-12-02, ảnh sảnh Clash Royale: "tên tách hẳn ra khỏi banner,
        // bên góc phải để rank đấu trường"): icon arena_hang_<bậc + 1> theo cúp hiện tại (chưa ra đảo Đấu Trường: bậc Đồng)
        [SerializeField] Image bannerRank;
        // banner hai lớp (nền + tướng tiền cảnh, BannerView; người dùng 2026-12-02 "làm như họ", "banner động nên lấy luôn các tướng")
        [SerializeField] BannerView bannerView;
        bool bannerIntro; // đã chạy đoạn mở đầu của banner ở sảnh trong phiên này

        // Dùng khi dựng prefab (Editor): banner hai lớp
        public void SetBannerView(BannerView view) => bannerView = view;

        // Dùng khi dựng prefab (Editor): khiên bậc Đấu Trường của dải tên
        public void SetBannerRank(Image rank) => bannerRank = rank;

        // icon bậc Đấu Trường theo cúp hiện tại (dải tên banner ở sảnh, màn hồ sơ)
        public static Sprite ArenaRankIcon(SaveData s)
        {
            if (!App.Art || App.Data == null) return null;
            int tier = Arena.TierOf(App.Data, s?.arena?.pts ?? 0);
            string n = "arena_hang_" + (tier + 1);
            return App.Art.HasArt(n) ? App.Art.Get(n) : App.Art.Icon(n);
        }

        // Dùng khi dựng prefab (Editor): sao cấp ở đầu thanh EXP
        public void SetLevelStar(RectTransform star, TextMeshProUGUI num)
        {
            levelStar = star;
            levelStarText = num;
        }

        // Dùng khi dựng prefab (Editor): sảnh bản 4
        public void SetupV4(RectTransform fill, TextMeshProUGUI text, RectTransform bannerRt, Image art, TextMeshProUGUI name, ClickCatcher click,
            RectTransform shift, float step)
        {
            expFill = fill;
            expText = text;
            banner = bannerRt;
            bannerArt = art;
            bannerName = name;
            bannerClick = click;
            afkShift = shift;
            afkStep = step;
        }

        // Dùng khi dựng prefab (Editor): thanh EXP nét v2
        public void SetExpBar(RectTransform fill, TextMeshProUGUI text, Sprite fillMax)
        {
            expFill = fill;
            expText = text;
            expFillMax = fillMax;
        }

        public RectTransform Banner => banner;
        // khoảng banner + dải tên che từ mép trên vùng an toàn (đơn vị UI; Editor/HubHudMenu: BannerY 128 + cao 264, nới thêm)
        public const float BannerCover = 420;

        // Dùng khi dựng prefab (Editor).
        public void SetLobby(LobbyDock dock) => lobby = dock;

        // Dùng khi nướng prefab (Editor): ô cấp tròn của thanh màn con
        public void SetBackBadge(GameObject badge, Image arc, TextMeshProUGUI num)
        {
            backBadge = badge;
            backArc = arc;
            backLvNum = num;
        }

        TextMeshProUGUI afkText;
        Color ballsInk, backBallsInk;
        bool afkPulse;
        float refreshTimer;

        // Dùng khi nướng prefab (Editor).
        public void Setup(RectTransform hudRt, RectTransform backRt, Image arc, TextMeshProUGUI lv, TextMeshProUGUI balls, TextMeshProUGUI title,
            TextMeshProUGUI bLv, TextMeshProUGUI bBalls, SketchButton afk, SketchButton notebook, SketchButton backButton, GameObject dot)
        {
            hud = hudRt;
            back = backRt;
            expArc = arc;
            lvText = lv;
            ballsText = balls;
            backTitle = title;
            backLv = bLv;
            backBalls = bBalls;
            afkBtn = afk;
            notebookBtn = notebook;
            backBtn = backButton;
            afkDot = dot;
        }

        void Awake()
        {
            afkText = afkBtn.Label;
            ballsInk = ballsText.color;
            backBallsInk = backBalls.color;
            afkBtn.SetOnClick(() => App.OpenAfk?.Invoke());
            // Sổ tay nhận màn đang đứng (sảnh, Nhà, đảo Casino) để quay lại đó
            notebookBtn.SetOnClick(() => App.Router.Go(SceneIds.Notebook, App.Router.Current));
            backBtn.SetOnClick(App.Back);
            Guide.Mark("bar.back", backBtn);
            Guide.Mark("bar.afk", afkBtn);
            if (bannerClick)
            {
                bannerClick.OnClick = () =>
                {
                    App.Audio.Play("click");
                    ProfileDialog.Open();
                };
                if (!bannerClick.GetComponent<UiPress>()) bannerClick.gameObject.AddComponent<UiPress>();
            }
            if (expFill && expArc) expArc.enabled = false; // thanh EXP ngang thay vòng EXP quanh huy hiệu
            if (levelStar && expArc && expArc.transform.parent) expArc.transform.parent.gameObject.SetActive(false); // sao cấp thay huy hiệu tròn
            Show(TopBar.None, "");
        }

        public void Show(TopBar kind, string title)
        {
            hud.gameObject.SetActive(kind == TopBar.Hud);
            back.gameObject.SetActive(kind == TopBar.Back);
            backTitle.text = title ?? "";
            string scene = App.Router != null ? App.Router.Current : null;
            if (lobby) lobby.Show(kind == TopBar.Hud);
            // banner người chơi + dải tên ở mọi màn có thanh sảnh: sảnh, các đảo (Casino, Đấu Trường), Nhà (người dùng 2026-12-02: "banner và
            // tên để sống qua các đảo và kể cả home"); màn kéo bản đồ cho kéo dư trên BannerCover để lộ công trình bị banner che
            if (banner) banner.gameObject.SetActive(kind == TopBar.Hud);
            // lần đầu thấy banner trong phiên: chạy đoạn mở đầu (rig AtomSpine: intro rồi loop)
            if (bannerView && banner && banner.gameObject.activeSelf && !bannerIntro && App.Save?.Data != null)
            {
                bannerIntro = true;
                bannerView.Show(App.Save.Data, true);
            }
            bool balls = BallsHere(scene);
            Chip(ballsText).SetActive(balls);
            Chip(backBalls).SetActive(balls);
            if (backBadge)
            {
                Chip(backLv).SetActive(false);
                // bỏ ô cấp tròn ở mọi màn con (người dùng 2026-11-27, Sổ thẻ rồi Hội Quả: "bỏ icon level nhỏ kiểu này đi ... bỏ hết trong
                // các màn nào giống như này"); cấp xem ở vòng cấp của thanh sảnh
                backBadge.SetActive(false);
            }
            backBtn.Locked = false;
            ballsHeld = 0;
            Refresh();
        }

        // khoá nút quay lại (máy bi lúc đang thả: mờ, chạm im lặng); đổi màn thì Show tự mở lại
        public void LockBack(bool on) => backBtn.Locked = on;

        public void SetTitle(string title) => backTitle.text = title;

        // màn có hiện số bi: máy bi, đảo Casino và các trò trên đảo
        public static bool BallsHere(string scene) => scene == SceneIds.Machine || scene != null && scene.StartsWith(SceneIds.Casino);

        static GameObject Chip(TextMeshProUGUI t) => (t.transform.parent ? t.transform.parent : t.transform).gameObject;

        public static string Fmt(int n) => n >= 10000 ? (n / 1000f).ToString("0.#") + "k" : n.ToString();

        // chip bi đang hiện (thanh sảnh hoặc thanh màn con): đồ bay về đây (bi Cây bi ở Nhà); chip bi đang ẩn (chỉ hiện ở máy bi, đảo
        // Casino) mà kệ sảnh chung đang hiện thì là nút giữa của kệ (bi "chui vào ô" Casino / Máy Bi); null nếu thanh đang ẩn
        public RectTransform BallChip
        {
            get
            {
                var t = back && back.gameObject.activeInHierarchy ? backBalls : hud && hud.gameObject.activeInHierarchy ? ballsText : null;
                var chip = t ? (RectTransform)(t.transform.parent ? t.transform.parent : t.transform) : null;
                if (chip && chip.gameObject.activeInHierarchy) return chip;
                var dock = lobby && lobby.Visible ? lobby : null;
                var mid = dock && dock.Bottom != null && dock.Bottom.Length > 2 ? dock.Bottom[2].button : null;
                return mid && mid.gameObject.activeInHierarchy ? mid.Rect : chip;
            }
        }

        // vòng cấp đang hiện (thanh sảnh: vòng có cung EXP; thanh màn con: ô cấp tròn): kinh nghiệm bay về đây (RewardFly); null nếu không có
        public RectTransform LevelRing
        {
            get
            {
                if (hud && hud.gameObject.activeInHierarchy && levelStar && levelStar.gameObject.activeInHierarchy) return levelStar;
                if (hud && hud.gameObject.activeInHierarchy && expArc) return (RectTransform)(expArc.transform.parent ? expArc.transform.parent : expArc.transform);
                if (back && back.gameObject.activeInHierarchy && backBadge && backBadge.activeInHierarchy) return (RectTransform)backBadge.transform;
                return null;
            }
        }

        // bi vừa bay tới chip: chip nảy nhẹ (số đếm chạy do Refresh)
        public void PunchBalls(float k = 0.35f)
        {
            var chip = BallChip;
            if (chip) UiMotion.Of(chip).Punch(k);
        }

        // lớp cho đồ bay về chip (phủ cả màn, trên canvas của màn): vẽ trên mọi thứ của màn và trên chip lúc tới
        public RectTransform FlyLayer => transform as RectTransform;

        // bi đã cộng vào bản lưu nhưng còn đang bay: chip chưa đếm phần này (lưu xong Refresh vẫn hiện số cũ); mỗi viên tới thì nhả
        // phần của nó, chip đếm chạy lên. Đổi màn thì nhả hết.
        int ballsHeld;

        public void HoldBalls(int n) => ballsHeld = Mathf.Max(0, ballsHeld + n);

        public void ReleaseBalls(int n)
        {
            ballsHeld = Mathf.Max(0, ballsHeld - n);
            Refresh();
        }

        public void Refresh()
        {
            var s = App.Save?.Data;
            if (s == null) return;
            var cfg = GameData.Current.Cfg;
            float p = s.level >= cfg.maxLevel ? 1 : (float)s.exp / Mathf.Max(1, Progress.ExpToNext(s.level, cfg));
            expArc.fillAmount = Mathf.Clamp01(p);
            lvText.text = s.level.ToString();
            ExpBar(s, cfg, Mathf.Clamp01(p));
            if (levelStarText) levelStarText.text = s.level.ToString();
            BannerChip(s);
            // số bi đổi thì đếm chạy rồi chip nảy (bộ UI Sa Bàn); trừ phần bi còn đang bay tới chip
            int balls = Mathf.Max(0, s.balls - ballsHeld);
            NumberTicker.Set(ballsText, balls, v => Fmt((int)v));
            NumberTicker.Set(backBalls, balls, v => Fmt((int)v));
            bool full = BallBag.Full(s, cfg, PokiClash.Game.SaveService.Now());
            ballsText.color = full ? Theme.RedD : ballsInk;
            backBalls.color = full ? Theme.RedD : backBallsInk;
            backLv.text = Loc.F("Cấp {0}", s.level);
            if (backArc) backArc.fillAmount = Mathf.Clamp01(p);
            if (backLvNum) backLvNum.text = s.level.ToString();
            // người mới: nút AFK ẩn tới khi AFK đã có mảnh hoặc rương (GD_Claude/25_FTUE.md bước F1)
            afkBtn.gameObject.SetActive(Tutorial.Shows(s, GameData.Current, Tutorial.HubPart.Afk, PokiClash.Game.SaveService.Now()));
            if (afkShift) afkShift.anchoredPosition = new Vector2(afkShift.anchoredPosition.x, afkBtn.gameObject.activeSelf ? -afkStep : 0);
            // nút đồng hồ: chưa qua ải nào thì ghi "AFK"; có bi trên cây thì ghi số bi, không thì số giờ AFK đã dồn
            if (Progress.TotalCleared(s) == 0)
            {
                afkText.text = "AFK";
                afkPulse = false;
                afkDot.SetActive(false);
            }
            else
            {
                double now = PokiClash.Game.SaveService.Now();
                var ap = Afk.Pending(s, cfg, now);
                int tree = Trees.Stock(s, cfg, now);
                afkText.text = tree > 0 ? $"+{tree}" : ap.hours >= 1 ? $"{(int)ap.hours}g" : $"{(int)(ap.hours * 60)}p";
                afkPulse = Trees.Full(s, cfg, now);
                afkDot.SetActive(Afk.ReadyChests(s, cfg, now) > 0);
            }
            refreshTimer = 0;
            if (lobby) lobby.Refresh();
        }

        // thanh EXP ngang: vạch đầy rộng theo phần EXP (tối thiểu một chấm tròn bằng bề cao), chữ "EXP / EXP lên cấp"
        void ExpBar(SaveData s, BalanceConfig cfg, float p)
        {
            if (!expFill) return;
            var lo = (RectTransform)expFill.parent;
            float w = lo.rect.width, h = lo.rect.height;
            expFill.gameObject.SetActive(p > 0.001f);
            // sao cấp đè đầu thanh: ruột tính từ mép sao (ngang tâm thanh mép sao ở ~0,75 bán kính) nên EXP ít vẫn thấy đầu ruột (người dùng
            // 2026-12-06: dưới ~5% ruột khuất hết sau sao); 100% vẫn kín lòng
            float hidden = 0;
            if (levelStar && levelStar.gameObject.activeInHierarchy)
            {
                var edge = lo.InverseTransformPoint(levelStar.TransformPoint(new Vector3(levelStar.rect.center.x + levelStar.rect.width * 0.5f * 0.75f, 0, 0)));
                hidden = Mathf.Clamp(edge.x - lo.rect.xMin, 0, w * 0.4f);
            }
            float fw = hidden + (w - hidden) * p;
            if (hidden > 0) fw = Mathf.Max(fw, hidden + h * 0.6f);
            expFill.sizeDelta = new Vector2(Mathf.Max(h * 1.1f, fw), expFill.sizeDelta.y); // ≥ hai đầu tròn của ruột 9-slice
            if (expFillMax)
            {
                if (!expFillImg && expFill.TryGetComponent(out expFillImg)) expFillBase = expFillImg.sprite;
                var want = s.level >= cfg.maxLevel ? expFillMax : expFillBase;
                if (expFillImg && want && expFillImg.sprite != want) expFillImg.sprite = want;
            }
            if (expText)
                expText.text = s.level >= cfg.maxLevel ? Loc.T("Cấp tối đa") : s.exp + " / " + Progress.ExpToNext(s.level, cfg);
        }

        // ô banner người chơi: ảnh banner đang dùng, tên
        void BannerChip(SaveData s)
        {
            if (!banner) return;
            if (bannerView) bannerView.Show(s, false); // nền + tướng tiền cảnh (dựng lại phần đổi, đổi thì chạy đoạn mở đầu)
            else
            {
                var sp = PokiClash.Game.PokiArt.LoadSprite("PlayerBanners/" + Profile.Current(s).id);
                if (sp && bannerArt && bannerArt.sprite != sp) bannerArt.sprite = sp;
            }
            if (bannerName) bannerName.text = ProfileDialog.DisplayName(s);
            if (bannerRank)
            {
                var r = ArenaRankIcon(s);
                if (r && bannerRank.sprite != r) bannerRank.sprite = r;
            }
        }

        void Update()
        {
            // số AFK đổi theo giờ: làm mới mỗi 20 giây khi đang ở sảnh
            if (hud.gameObject.activeSelf && (refreshTimer += Time.unscaledDeltaTime) > 20) Refresh();
            // nút AFK nhún nhịp nhàng khi có từ 5 bi chờ (web: pulse 1 giây)
            float s = afkPulse ? 1 + 0.08f * (0.5f - 0.5f * Mathf.Cos(Time.unscaledTime * Mathf.PI * 2)) : 1;
            afkBtn.Rect.localScale = new Vector3(s, s, 1);
        }
    }
}

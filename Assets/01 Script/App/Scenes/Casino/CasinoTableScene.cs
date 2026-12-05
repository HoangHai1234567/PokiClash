// Phần chung của ba lều may rủi đảo Casino (GD_Claude/29_DaoCasino.md mục 6.6–6.7, 8, 12; mốc C7): Blackjack (BlackjackScene),
// Vòng Xoay (RouletteScene), Máy Quả (SlotScene). Mỗi lều một scene, chỉ mở khi sự kiện của lều đang mở (Casino.BoothOpen).
// - Hàng bậc cược (4 nút, bậc chưa tới cấp thì khoá), dòng chơi có trách nhiệm "Hôm nay đã cược / đã thắng / còn N ván có thưởng",
//   dòng chế độ (ván đầu miễn phí, ván tập khi hết lượt), Hũ bàn (thanh đầy + rương bậc kế), khách mời của sự kiện, nút Cách chơi
//   (tự mở lần đầu vào lều).
// - Không popup bán bi / ưu đãi ở đây (OfferHost bỏ qua scene bàn); hết bi thì chỉ báo, mời đi chỗ khác.
// - Hiệu ứng thắng tỉ lệ với số thắng thật (thắng nhỏ kêu nhỏ).
// - Bản HUD (2026-12-04, CasinoTableHud): prefab có hud thì bộ cược −/+ ở hàng đáy, chip Hũ bàn mở popup thông tin to, dải kết quả;
//   các trường bảng gập cũ (tiers, today, ...) để trống. Prefab chưa dựng lại thì chạy như cũ.
using System.Linq;
using PokiClash.Core;
using PokiClash.Game;
using PokiClash.UI;
using TMPro;
using UnityEngine;

namespace PokiClash
{
    public abstract class CasinoTableScene : SceneRoot
    {
        [SerializeField] protected SketchButton[] tiers;
        [SerializeField] protected TextMeshProUGUI today, modeText, guestText, jarText;
        [SerializeField] protected UiBar jarBar;
        [SerializeField] protected SketchButton help;
        // bản gọn (cả ba lều): bậc cược, tờ tin, Hũ bàn, Cách chơi nằm trong MỘT bảng gập; nút gập ở góc trái dưới ghi mức cược đang chọn
        [SerializeField] protected SketchButton infoToggle;
        [SerializeField] protected RectTransform infoPanel;
        // bản HUD (CasinoTableHud): bộ cược, chip Hũ bàn, popup thông tin, dải kết quả
        [SerializeField] protected CasinoTableHud hud;

        public override string BackTo => SceneIds.Casino;

        protected static SaveData S => App.Save.Data;
        protected static GameData D => App.Data;
        protected static double Now => SaveService.Now();
        protected static Sprite Icon(string n) => App.Art ? App.Art.Icon(n) : null;

        protected int tier;
        protected Rng rng;

        protected abstract string Game { get; }
        protected abstract CasinoTable Table { get; }
        protected abstract string HelpText { get; }
        // đang giữa ván (không đổi bậc, không rời lều giữa chừng mà mất cược)
        protected abstract bool Busy { get; }

        public static string ElemIcon(Elem e) => e == Elem.Hoa ? "e_hoa" : e == Elem.Thuy ? "e_thuy" : e == Elem.Moc ? "e_moc" : e == Elem.Kim ? "e_kim" : "e_tho";

        // Dùng khi dựng prefab (Editor).
        public void SetupTable(SketchButton[] tierBtns, TextMeshProUGUI todayText, TextMeshProUGUI mode, TextMeshProUGUI guest, UiBar jar,
            TextMeshProUGUI jarLabel, SketchButton helpBtn)
        {
            tiers = tierBtns; today = todayText; modeText = mode; guestText = guest; jarBar = jar; jarText = jarLabel; help = helpBtn;
        }

        // Dùng khi dựng prefab (Editor): nút gập + bảng chứa phần chung.
        public void SetupInfo(SketchButton toggle, RectTransform panel)
        {
            infoToggle = toggle; infoPanel = panel;
        }

        // Dùng khi dựng prefab (Editor/CasinoTableHudMenu).
        public void SetupHud(CasinoTableHud h) => hud = h;

        public CasinoTableHud Hud => hud;

        protected bool InfoOpen => hud ? hud.IsOpen : infoPanel && infoPanel.gameObject.activeSelf;

        protected void SetInfo(bool open)
        {
            if (hud)
            {
                hud.SetOpen(open);
                return;
            }
            if (!infoPanel) return;
            infoPanel.gameObject.SetActive(open);
            if (infoToggle) infoToggle.SetRole(open ? BtnColor.Yellow : BtnColor.Paper);
        }

        // Lão Mực đứng sau bàn (lớp con trả rig): lời dẫn lần đầu (CasinoGuide.Table) do chính ông nói
        protected virtual DealerRig StageDealer => null;

        // lần vào này Lão Mực đang dẫn: lớp con bỏ câu chào riêng (câu dẫn đầu đã chào)
        protected bool Guiding { get; private set; }

        public override void Enter(object args)
        {
            rng = new Rng(Rng.RandomSeed());
            var s = S;
            Guide.MucActor = StageDealer;
            bool howto = !Casino.Of(s).seen.Contains("howto:" + Game) && Casino.BoothOpen(s, D, Game, Now);
            Guiding = howto && CasinoGuide.Table(Game, Mode == TableMode.Free, hud);
            // bậc mặc định: bậc cao nhất đã mở mà còn đủ bi cho 5 ván, không thì bậc 1
            tier = Enumerable.Range(0, Table.bets.Length).LastOrDefault(i => Casino.BetOpen(s, Table, i) && s.balls >= 5 * Casino.Bet(s, D, Table, i));
            if (tiers != null)
                for (int i = 0; i < tiers.Length; i++)
                {
                    int k = i;
                    if (tiers[i]) tiers[i].SetOnClick(() => PickTier(k));
                }
            if (help)
            {
                help.SetText(Loc.T("Cách chơi"));
                help.SetOnClick(ShowHelp);
            }
            if (hud) hud.Bind(() => StepTier(-1), () => StepTier(1), PickTier, ShowHelp, () => Busy, TimerText);
            else if (infoToggle)
            {
                infoToggle.SetOnClick(() =>
                {
                    if (Busy) return;
                    SetInfo(!InfoOpen);
                });
                SetInfo(false);
            }
            EnterTable();
            RenderTable();
            if (!Casino.BoothOpen(s, D, Game, Now))
            {
                App.Toasts.Show(Loc.T("Lều này đã nhổ đi rồi, hẹn đoàn sau"), Icon("flag"));
                return;
            }
            // lần đầu mà Lão Mực không dẫn được (Gợi ý tắt): hộp Cách chơi như trước
            if (howto && !Guiding)
            {
                Casino.MarkSeen(s, "howto:" + Game);
                App.Save.Save();
                ShowHelp();
            }
        }

        protected abstract void EnterTable();

        // lượt chụp: gieo lại bộ sinh số của bàn để ván kế ra đúng bài đã dò trước (Editor/CasinoDealerTour.cs)
        public void SeedForTest(uint seed) => rng = new Rng(seed);

        // nút − / + của bộ cược: sang bậc kề (bậc chưa mở thì PickTier báo cấp mở)
        protected void StepTier(int dir)
        {
            if (Busy) return;
            int k = tier + dir;
            if (k < 0 || k >= Table.bets.Length) return;
            PickTier(k);
        }

        string TimerText()
        {
            var span = Casino.Booth(D, Game, Now);
            return span != null ? Loc.F("Còn {0}", ShopUi.Clock(Casino.Left(span, Now))) : Loc.T("Lều đã đóng");
        }

        protected void PickTier(int k)
        {
            if (Busy) return;
            if (!Casino.BetOpen(S, Table, k))
            {
                App.Toasts.Show(Loc.F("Mở ở cấp {0}", Casino.BetLevel(Table, k)), Icon("lock"));
                return;
            }
            tier = k;
            App.Audio.Play("bet");
            RenderTable();
            OnTierChanged();
            if (!hud) SetInfo(false);   // bảng gập cũ: chọn xong mức cược thì gập bảng (popup HUD giữ mở, người chơi tự đóng)
        }

        protected virtual void OnTierChanged() { }

        protected TableMode Mode => Casino.ModeOf(S, D, Game, Now);

        // bậc thật của ván kế (ván đầu miễn phí luôn ở bậc 1)
        protected int PlayTier => Mode == TableMode.Free ? 0 : tier;

        protected int BetNow => Casino.Bet(S, D, Table, PlayTier);

        protected void RenderTable()
        {
            var s = S;
            var d = D;
            double now = Now;
            var st = Casino.Roll(s, d, now);
            if (hud)
            {
                RenderHud(st);
                return;
            }
            if (infoToggle) infoToggle.SetText(Loc.F("Cược {0}", Ico.N(NumFmt.Short(BetNow), Ico.Ball)));
            for (int i = 0; i < tiers.Length; i++)
            {
                bool has = i < Table.bets.Length;
                tiers[i].gameObject.SetActive(has);
                if (!has) continue;
                bool open = Casino.BetOpen(s, Table, i);
                tiers[i].SetText(open ? Ico.N(NumFmt.Short(Casino.Bet(s, d, Table, i)), Ico.Ball) : Loc.F("Cấp {0}", Casino.BetLevel(Table, i)));
                tiers[i].SetRole(i == PlayTier ? BtnColor.Yellow : BtnColor.Paper); // ván miễn phí luôn ở bậc 1
                tiers[i].Locked = !open;
            }
            int left = Casino.PlaysLeft(s, d, Game, now);
            today.text = Loc.F("Hôm nay đã cược {0} · đã thắng {1} · còn {2} ván có thưởng", Ico.N(st.betToday, Ico.Ball), Ico.N(st.wonToday, Ico.Ball), left);
            var mode = Mode;
            modeText.gameObject.SetActive(mode != TableMode.Paid);
            modeText.text = mode == TableMode.Free ? Loc.T("Ván đầu miễn phí: không mất bi, thắng thì nhận phần lời")
                : Loc.T("Hết ván có thưởng hôm nay: ván tập (không cược, không thưởng)");
            modeText.color = mode == TableMode.Free ? Theme.GreenD : Theme.BlueD;
            // Hũ bàn: đầy theo bi đã cược, rương theo bậc cao nhất đã dùng
            float frac = (float)Casino.JarFrac(s, d, Game, now);
            jarBar.Set(frac * 100, 100, 0, Loc.F("Hũ bàn {0}%", Mathf.FloorToInt(frac * 100)), true);
            var jar = st.Jar(Game);
            int jt = Mathf.Clamp(Mathf.Max(jar.tier, PlayTier), 0, Table.jar.Count - 1);
            jarText.text = Table.jar.Count > 0 ? Loc.F("Hũ đầy: {0}", CasinoUi.Items(Table.jar[jt].items)) : "";
            var span = Casino.Booth(d, Game, now);
            var g = d.Hero(Casino.GuestOf(d, Game, now) ?? "");
            guestText.text = (span != null ? Loc.F("{0} · còn {1}", span.ev.Name, ShopUi.Clock(Casino.Left(span, now))) : Loc.T("Lều đã đóng")) +
                             (g != null ? "\n" + Loc.F("Khách mời: {0} (mảnh ở Hũ bàn bậc cao)", g.name) : "");
        }

        void RenderHud(CasinoState st)
        {
            var s = S;
            var d = D;
            double now = Now;
            var c = Table;
            var jar = st.Jar(Game);
            int jt = Mathf.Clamp(Mathf.Max(jar.tier, PlayTier), 0, c.jar.Count - 1);
            var span = Casino.Booth(d, Game, now);
            hud.Render(new CasinoTableHud.View
            {
                title = span != null ? span.ev.Name : Title,
                timer = TimerText(),
                guest = d.Hero(Casino.GuestOf(d, Game, now) ?? ""),
                betToday = st.betToday,
                wonToday = st.wonToday,
                left = Casino.PlaysLeft(s, d, Game, now),
                daily = c.daily,
                mode = Mode,
                jarFrac = (float)Casino.JarFrac(s, d, Game, now),
                jarItems = c.jar.Count > 0 ? c.jar[jt].items : null,
                bet = Casino.Bet(s, d, c, tier),
                canMinus = tier > 0,
                canPlus = tier < c.bets.Length - 1,
                tierCount = c.bets.Length,
                tierSel = tier,
                tier = i => Casino.BetOpen(s, c, i)
                    ? (NumFmt.Short(Casino.Bet(s, d, c, i)), true)
                    : (Loc.F("Cấp {0}", Casino.BetLevel(c, i)), false),
            });
        }

        // chữ dải kết quả (bản HUD); bản cũ không có dải chung, lều tự vẽ chữ của mình
        protected void Result(string main, string sub = null, CasinoTableHud.Tone tone = CasinoTableHud.Tone.Idle)
        {
            if (hud) hud.Result(main, sub, tone);
        }

        void ShowHelp()
        {
            var c = Table;
            string bets = string.Join(" / ", Enumerable.Range(0, c.bets.Length).Select(i => Casino.Bet(S, D, c, i).ToString()));
            App.Modals.Alert(Title, HelpText + "\n\n" +
                                    Loc.F("Bậc cược: {0} (bậc cao mở theo cấp). Mỗi ngày {1} ván có thưởng; hết thì chơi ván tập.", Ico.N(bets, Ico.Ball), c.daily) + "\n" +
                                    Loc.T("Hũ bàn: mọi bi đã cược (thắng hay thua) đổ vào hũ; hũ đầy cho rương theo bậc cao nhất đã cược, bậc cao có mảnh tướng khách mời."),
                Loc.T("Đã hiểu"));
        }

        // trả kết quả ván có cược: hiệu ứng theo số thắng thật, hũ đầy thì mở rương
        protected void AfterRound(int net, JarResult jar, System.Collections.Generic.List<Reward> extra)
        {
            if (net > 0)
            {
                bool big = net >= BetNow * 5;
                App.Audio.Play(big ? "prize" : "coin", big ? 1f : 0.6f);
                Haptics.Play(big ? Haptic.Win : Haptic.UiTap);
            }
            if (extra != null && extra.Count > 0) App.Toasts.Show(CasinoUi.Rewards(extra), Icon("star"));
            // bi thắng và quà kèm bay từ giữa bàn về chip bi / ô chứa (RewardFly)
            var mid = Content ? Content : (RectTransform)transform;
            var at = mid.TransformPoint(mid.rect.center);
            if (net > 0) RewardFly.Balls(net, at);
            RewardFly.Rewards(extra, at, 0.15f);
            App.Save.Save();
            RenderTable();
            if (jar != null && jar.full && jar.rewards.Count > 0)
                StartCoroutine(ChestBox.Show(Loc.T("Hũ bàn đầy!"), jar.tier >= 2 ? SlotKind.ChestGold : SlotKind.ChestSilver, null, jar.rewards, Loc.T("Nhận")));
        }

        // thiếu bi: chỉ báo, không gạ mua (mục 8)
        protected void NoBalls(string why)
        {
            App.Audio.Play("error");
            App.Toasts.Show(why == Loc.T("Không đủ bi") ? Loc.T("Không đủ bi. Thử bậc thấp hơn, hoặc ghé Bến câu, Trường đua kiếm thêm") : why, Icon("ball"));
        }
    }
}

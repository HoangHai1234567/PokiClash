// Scene Chợ đen của đảo Casino (GD_Claude/29_DaoCasino.md mục 6.4, mốc C6; mỗi trò một scene). Prefab Screens/CasinoMarket (menu
// "PokiClash/Prefab/Đảo Casino/Chợ đen: dựng scene"). Lõi: Core/Casino/BlackMarket.cs.
// Bản sân khấu (người dùng 2026-12-04 "chợ đen nhìn vẫn xấu, sáng tạo lên"; trước là kệ 8 ô thẻ): lão Quạ buôn lậu đứng giữa hẻm chợ
// đêm mở toang áo khoác (nền ArtGen/Casino/cho_den/v2). Hàng ngày cắm trong 6 túi lót áo (món nằm sau mặt trước túi), thẻ giá giấy
// kraft ghim lên mặt túi ghi [icon bi][giá]; chạm thẻ giá hay chạm món đều hỏi mua. Mua xong túi trống, dấu mộc đỏ "Đã bán".
// Hàng đêm (19 giờ tới 5 giờ): vali dưới chân mở ra, 2 món trong hai ngăn; ban ngày vali khoá, nhãn trăng đếm giờ tới lúc mở.
// Lời lái buôn là bóng thoại cạnh mỏ (đổi theo lượt hàng, ngày / đêm, khi có đồ để thu mua).
// Lão Quạ có xương (người dùng 2026-12-04 "rig xương vào làm animation"; rig ArtGen/Casino/cho_den/rig, vẽ bằng DealerRig hai lớp):
// món và thẻ giá túi 0–5 bám xương tui_i (vị trí + góc), bóng thoại bám xương head. Clip: chao (vào chợ, bung áo), talk (lặp khi đổi
// lời), ban (mua được), lac_ao (làm mới: giũ áo, hàng nảy lên ở sự kiện "doi"), che (thiếu bi).
// - Sân khấu san_khau (1080 x 1930, đúng nền 1144 x 2044 thu về ngang 1080) nằm ở Canvas/Nen, co theo chiều cao màn (FitStage): máy
//   dài cắt bớt hai bên (túi vẫn trọn), máy bè (tablet) lộ nền chợ cũ hai bên.
// - Vùng an toàn: trên trái đồng hồ tới lượt hàng sau; dưới: Tỉ lệ túi lậu (xúc xắc), Làm mới ([LÀM MỚI][bi][giá], số lượt còn ở góc),
//   Thu mua (giỏ cá, chấm đỏ khi có đồ bán được) mở tờ thu mua: bán cả giỏ cá (Fishing.SellCreel); bản sao thẻ thừa của thẻ đã tối
//   đa cấp đổi đá tiềm năng, có trần mỗi ngày (BlackMarket.SellSpare; không đổi ra bi, GD_Claude/33 mục 2.1).
// - Mua: hỏi lại (tên, giá); Túi hàng lậu mở bằng hộp rương chung (ChestBox), món khác báo bằng dòng thưởng + món bay về ô chứa.
// Mọi vật dựng sẵn trong prefab (8 ô), không sinh lúc chạy.
using System.Collections.Generic;
using System.Linq;
using PokiClash.Core;
using PokiClash.Game;
using PokiClash.UI;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace PokiClash
{
    public sealed class MarketScene : SceneRoot
    {
        public const float StageW = 1080, StageH = 1930;

        [System.Serializable]
        public struct Slot
        {
            public GameObject root;     // lớp món (sau mặt trước túi / thành trước vali); bấm vào món cũng hỏi mua
            public RewardTile tile;
            public SketchButton pick;   // vùng chạm của món (trong suốt)
            public GameObject front;    // lớp trên mặt túi: thẻ giá, số lượng, dấu mộc
            public SketchButton buy;    // thẻ giá kraft: nhãn là số, icon bi cạnh số
            public TextMeshProUGUI count;
            public GameObject sold;     // dấu mộc "Đã bán"
            public TextMeshProUGUI soldText;
        }

        // nút có hàng [chữ][icon][số]: nhãn của SketchButton là số; chữ, icon riêng
        [System.Serializable]
        public struct PriceRow
        {
            public TextMeshProUGUI verb;
            public Image icon;
        }

        [System.Serializable]
        public struct Parts
        {
            public RectTransform stage;
            public TextMeshProUGUI talk, clock;
            public Slot[] slots;
            public DealerRig rig;          // lão Quạ (lớp sau / lớp trước kẹp món túi)
            public GameObject caseShut;    // vali đóng trước chân lão (ẩn khi vali mở ban đêm)
            public RectTransform bubble;   // bóng thoại: bám đầu lão
            public GameObject caseOpen, caseFront, caseBadge; // vali mở (sau món), thành trước vali mở (trên món), nhãn trăng ban ngày
            public TextMeshProUGUI caseBadgeText;
            public SketchButton refresh, odds, sellOpen;
            public PriceRow refreshRow;
            public TextMeshProUGUI refreshLeft;
            public GameObject sellDot;
            public GameObject sellPanel;
            public SketchButton sellClose;
            public ClickCatcher sellDim;   // nền mờ của tờ thu mua: chạm để đóng
            public TextMeshProUGUI fishText, spareText;
            public SketchButton sellFish, sellSpare;
            public PriceRow fishRow, spareRow;
            // tờ mua: ô thưởng to, tên ngắn, nút [icon bi][giá]
            public GameObject buyPanel;
            public RewardTile buyTile;
            public TextMeshProUGUI buyTitle;
            public SketchButton buyBtn, buyClose;
            public PriceRow buyRow;
            public ClickCatcher buyDim;
        }

        [SerializeField] Parts u;

        public override string Title => Loc.T("Chợ đen");
        public override string BackTo => SceneIds.Casino;

        static SaveData S => App.Save.Data;
        static GameData D => App.Data;
        static double Now => SaveService.Now();
        static Sprite Icon(string n) => App.Art ? App.Art.Icon(n) : null;

        // thẻ giá: số mực nâu; thiếu bi thì thẻ ngả xám, số đỏ son
        public static readonly Color PriceInk = Theme.Hex("#4a2a14"), PricePoor = Theme.Hex("#b3261e"), TagPoor = new Color(0.74f, 0.71f, 0.69f, 1f);

        int stamp = -1;
        bool night;
        float nextTick;
        Vector2 lastStage;
        Rng rng;

        // bám xương: xương tui_i của ô 0–5, góc gốc của xương và của món / lớp mặt túi; xương head + chỗ gốc của bóng thoại
        const int RigPockets = 6;
        int[] tuiBone;
        float[] tuiRot0, monRot0, matRot0;
        int headBone = -1;
        Vector2 head0, bub0;
        bool rigBound;
        float talkEnd;

        // Dùng khi dựng prefab (Editor).
        public void Setup(Parts parts) => u = parts;

        // nút hàng giá: chữ (động từ), icon hiện khi có số
        static void Row(SketchButton b, PriceRow r, string verb, string num)
        {
            if (r.verb) r.verb.text = verb.ToUpperInvariant();
            if (r.icon) r.icon.gameObject.SetActive(!string.IsNullOrEmpty(num));
            b.SetText(num ?? "");
        }

        public override void Enter(object args)
        {
            rng = new Rng(Rng.RandomSeed());
            u.refresh.SetOnClick(Restock);
            u.odds.SetOnClick(Odds);
            u.sellOpen.SetOnClick(() => ShowSell(true));
            if (u.sellClose) u.sellClose.SetOnClick(() => ShowSell(false));
            if (u.sellDim) u.sellDim.OnClick = () => ShowSell(false);
            u.sellFish.SetOnClick(SellFish);
            u.sellSpare.SetOnClick(SellSpare);
            if (u.sellPanel) u.sellPanel.SetActive(false);
            if (u.buyClose) u.buyClose.SetOnClick(() => ShowBuy(false));
            if (u.buyDim) u.buyDim.OnClick = () => ShowBuy(false);
            if (u.buyPanel) u.buyPanel.SetActive(false);
            FitStage();
            BindRig();
            // vào chợ: lão nhún rồi bung áo khoe hàng (hàng nảy lên ở sự kiện mo_ao), xong thì nói câu đang hiện
            if (u.rig) u.rig.Play("chao", () => Mouth(1.6f, true));
            Render();
            CasinoGuide.Market(); // lần đầu: Lão Mực trồi lên góc màn giới thiệu chợ
        }

        // ---------- lão Quạ ----------

        void BindRig()
        {
            if (rigBound || !u.rig || !u.rig.Ready()) return;
            var a = u.rig.Asset;
            var st = u.rig.State;
            st.Apply();
            int n = Mathf.Min(RigPockets, u.slots.Length);
            tuiBone = new int[n];
            tuiRot0 = new float[n];
            monRot0 = new float[n];
            matRot0 = new float[n];
            for (int i = 0; i < n; i++)
            {
                tuiBone[i] = a.FindBone("tui_" + i);
                tuiRot0[i] = tuiBone[i] >= 0 ? st.pose.BoneRotation(tuiBone[i]) : 0;
                monRot0[i] = u.slots[i].root ? u.slots[i].root.transform.localEulerAngles.z : 0;
                matRot0[i] = u.slots[i].front ? u.slots[i].front.transform.localEulerAngles.z : 0;
            }
            headBone = a.FindBone("head");
            if (headBone >= 0) head0 = st.pose.BonePos(headBone);
            if (u.bubble) bub0 = u.bubble.anchoredPosition;
            u.rig.Fired -= OnRigEvent;
            u.rig.Fired += OnRigEvent;
            rigBound = true;
        }

        // sự kiện clip: bung áo (chao), giũ áo (lac_ao) thì hàng trong túi nảy lên
        void OnRigEvent(string e)
        {
            if (e != "mo_ao" && e != "doi") return;
            for (int i = 0; i < u.slots.Length && i < RigPockets; i++)
            {
                var r = u.slots[i].root;
                if (r && r.activeInHierarchy) StartCoroutine(ChestBox.Pop((RectTransform)r.transform, 1.1f));
            }
        }

        // nói: mỏ chạy clip talk (lặp) một lúc theo độ dài câu; đang diễn clip khác thì thôi (clip đó có miệng riêng)
        void Mouth(float sec, bool force = false)
        {
            if (!u.rig || !force && !u.rig.IsIdle) return;
            u.rig.Loop("talk");
            talkEnd = Time.unscaledTime + sec;
        }

        void Say(string text)
        {
            if (u.talk.text == text) return;
            u.talk.text = text;
            Mouth(Mathf.Clamp(text.Length * 0.045f, 1f, 2.8f));
        }

        // món, thẻ giá theo túi; bóng thoại theo đầu (sau DealerRig.Update: tư thế khung này đã tính)
        void LateUpdate()
        {
            if (!rigBound) return;
            if (talkEnd > 0 && Time.unscaledTime > talkEnd)
            {
                talkEnd = 0;
                if (u.rig.Current == "talk") u.rig.Stop();
            }
            var pose = u.rig.State.pose;
            for (int i = 0; i < tuiBone.Length; i++)
            {
                int b = tuiBone[i];
                if (b < 0) continue;
                var w = u.rig.RigToWorld(pose.BonePos(b));
                float dr = Mathf.DeltaAngle(tuiRot0[i], pose.BoneRotation(b));
                var sl = u.slots[i];
                if (sl.root)
                {
                    sl.root.transform.position = w;
                    sl.root.transform.localEulerAngles = new Vector3(0, 0, monRot0[i] + dr);
                }
                if (sl.front)
                {
                    sl.front.transform.position = w;
                    sl.front.transform.localEulerAngles = new Vector3(0, 0, matRot0[i] + dr);
                }
            }
            if (u.bubble && headBone >= 0 && u.bubble.parent is RectTransform bp)
            {
                var d = u.rig.RigToWorld(pose.BonePos(headBone)) - u.rig.RigToWorld(head0);
                u.bubble.anchoredPosition = bub0 + (Vector2)bp.InverseTransformVector(d);
            }
        }

        public override void Refresh() => Render();

        public override void OnBack()
        {
            if (u.buyPanel && u.buyPanel.activeSelf) ShowBuy(false);
            else if (u.sellPanel && u.sellPanel.activeSelf) ShowSell(false);
            else base.OnBack();
        }

        void Update()
        {
            if (u.stage && u.stage.parent is RectTransform p && p.rect.size != lastStage) FitStage();
            if (Time.unscaledTime < nextTick) return;
            nextTick = Time.unscaledTime + 0.5f;
            // sang mốc hàng mới (0, 8, 16 giờ) hoặc ngày / đêm đổi thì bày lại; không thì chỉ chạy đồng hồ
            double now = Now;
            if (BlackMarket.Stamp(D, now) != stamp || Casino.Night(now) != night) Render();
            else Clock(now);
        }

        // sân khấu theo chiều cao màn: máy dài (cao hơn 16:9) cắt hai bên, máy bè cho to thêm tối đa 10 % (cắt chút trên dưới) rồi lộ nền hai bên
        public static float StageScale(Vector2 parent)
        {
            float h = parent.y / StageH;
            float s = Mathf.Max(h, Mathf.Min(parent.x / StageW, h * 1.1f));
            return s <= 0 || float.IsNaN(s) ? 1 : s;
        }

        void FitStage()
        {
            if (!u.stage || !(u.stage.parent is RectTransform p)) return;
            lastStage = p.rect.size;
            float s = StageScale(p.rect.size);
            u.stage.localScale = new Vector3(s, s, 1);
        }

        // ---------- vẽ ----------

        void Render()
        {
            var s = S;
            var d = D;
            double now = Now;
            stamp = BlackMarket.Stamp(d, now);
            night = Casino.Night(now);
            var stock = BlackMarket.Stock(s, d, now);
            var c = d.Cfg.casino.market;
            Say(Talk(stock));
            // ô hàng ngày (6 túi) điền từ đầu; ô hàng đêm (2 ngăn vali) sau c.slots ô ngày
            var day = stock.Where(x => !x.night).ToList();
            var nite = stock.Where(x => x.night).ToList();
            for (int i = 0; i < u.slots.Length; i++)
            {
                bool nightRow = i >= c.slots;
                var sl = nightRow ? (i - c.slots < nite.Count ? nite[i - c.slots] : null) : (i < day.Count ? day[i] : null);
                BindSlot(u.slots[i], sl);
            }
            bool hasNight = c.nightSlots > 0;
            if (u.caseOpen) u.caseOpen.SetActive(night && hasNight);
            if (u.caseFront) u.caseFront.SetActive(night && hasNight);
            if (u.caseBadge) u.caseBadge.SetActive(!night && hasNight);
            if (u.caseShut) u.caseShut.SetActive(!(night && hasNight));
            int cost = BlackMarket.RefreshCost(s, d, now);
            Row(u.refresh, u.refreshRow, cost < 0 ? Loc.T("Hết lượt làm mới") : Loc.T("Làm mới"), cost < 0 ? "" : NumFmt.Short(cost));
            u.refresh.Locked = cost < 0;
            Clock(now);
            // thu mua
            var st = Casino.Of(s);
            int fishV = Fishing.CreelValue(s, d);
            u.fishText.text = st.creel.Count > 0 ? Loc.F("Giỏ cá: {0} con", st.creel.Count) : Loc.T("Giỏ cá trống");
            Row(u.sellFish, u.fishRow, Loc.T("Bán"), fishV > 0 ? NumFmt.Short(fishV) : "");
            u.sellFish.Locked = fishV <= 0;
            int spareN = BlackMarket.SpareCopies(s, d), spareV = BlackMarket.SpareValue(s, d, now);
            bool spareCap = spareN >= c.copyPerStone && BlackMarket.SpareStonesLeft(s, d, now) <= 0; // đủ thẻ nhưng hết lượt đổi hôm nay
            u.spareText.text = spareN > 0 ? Loc.F("Bản sao thẻ thừa: {0} ({1} đổi {2})", Ico.N(spareN, Ico.Card), Ico.N(c.copyPerStone, Ico.Card), Ico.N(1, Ico.Stone))
                : Loc.T("Chưa có bản sao thẻ thừa (thẻ đã tối đa cấp)");
            Row(u.sellSpare, u.spareRow, spareCap && spareV <= 0 ? Loc.T("Hết lượt hôm nay") : Loc.T("Đổi"), spareV > 0 ? spareV.ToString() : "");
            u.sellSpare.Locked = spareV <= 0;
            u.sellOpen.SetText(Loc.T("Thu mua"));
            if (u.sellDot) u.sellDot.SetActive(fishV > 0 || spareV > 0);
        }

        void Clock(double now)
        {
            var c = D.Cfg.casino.market;
            u.clock.text = ShopUi.Clock(BlackMarket.NextRefresh(D, now));
            int used = Casino.Of(S).mkRefreshDay == Casino.Today(now) ? Casino.Of(S).mkRefresh : 0;
            int left = Mathf.Max(0, c.refresh.Length - used);
            if (u.refreshLeft)
            {
                u.refreshLeft.text = left.ToString();
                u.refreshLeft.transform.parent.gameObject.SetActive(left > 0);
            }
            // ban ngày: vali khoá, nhãn trăng đếm tới 19 giờ (Casino.Night: 19 giờ tới 5 giờ)
            if (u.caseBadgeText && !Casino.Night(now))
                u.caseBadgeText.text = ShopUi.Clock(Mathf.Max(0f, (float)(19 - Casino.Hour(now))) * 3600000.0);
        }

        // lời lái buôn (ngắn cho vừa bóng thoại cạnh mỏ): theo lượt hàng (cố định trong lượt), có câu riêng ban đêm, hết hàng và khi có
        // đồ để thu mua
        string Talk(List<MkSlot> stock)
        {
            var s = S;
            if (Casino.Of(s).creel.Count > 0 || BlackMarket.SpareCopies(s, D) > 0)
                return Loc.T("Có cá thì ta mua, thẻ thừa ta đổi đá cho.");
            if (stock.Count > 0 && stock.All(x => x.bought)) return Loc.T("Hết hàng! Đợi lượt sau, hoặc trả bi để ta lục kho.");
            if (night) return Loc.T("Vali mở rồi! Hàng này ban ngày không có đâu.");
            string[] lines =
            {
                Loc.T("Hàng mới về! Mảnh tướng biết trước, hơi chát thôi."),
                Loc.T("Đêm xuống, vali này mới mở. Ghé lại sau 7 giờ tối."),
                Loc.T("Túi hàng lậu hên xui, tỉ lệ ta dán sẵn đấy."),
            };
            return lines[(stamp % lines.Length + lines.Length) % lines.Length];
        }

        void BindSlot(Slot ui, MkSlot sl)
        {
            bool on = sl != null;
            ui.root.SetActive(on && !sl.bought); // mua rồi: túi trống
            if (ui.front) ui.front.SetActive(on);
            if (!on) return;
            string count = FillTile(ui.tile, sl);
            if (ui.count)
            {
                ui.count.text = count;
                ui.count.gameObject.SetActive(!sl.bought && !string.IsNullOrEmpty(count));
            }
            if (ui.sold) ui.sold.SetActive(sl.bought);
            if (ui.soldText) ui.soldText.text = Loc.T("Đã bán").ToUpperInvariant();
            ui.buy.gameObject.SetActive(!sl.bought);
            bool can = S.balls >= sl.price;
            ui.buy.SetText(NumFmt.Short(sl.price));
            ui.buy.SetColor(can ? Color.white : TagPoor);
            if (ui.buy.Label) ui.buy.Label.color = can ? PriceInk : PricePoor;
            var idx = sl.idx;
            ui.buy.SetOnClick(() => Buy(idx));
            if (ui.pick) ui.pick.SetOnClick(() => Buy(idx));
        }

        // điền ô thưởng theo món; trả chuỗi số lượng ("×5", rỗng với túi hàng lậu)
        static string FillTile(RewardTile tile, MkSlot sl)
        {
            var art = App.Art;
            var o = sl.offer;
            switch (o.kind)
            {
                case Casino.Bait:
                    tile.Item(art.Icon("cau_moi"), "×" + o.n, Loc.T("Mồi câu"), Rarity.Common);
                    return "×" + o.n;
                case "mystery":
                    tile.Item(art.Icon("chest"), "?", Loc.T("Túi hàng lậu"), Rarity.Epic); // hên xui: không ghi số
                    return "";
                case "home":
                    // icon khay Xây của Nhà (icon_home_<mã>)
                    tile.Item(art.Icon("home_" + sl.deco), "×" + Mathf.Max(1, o.n), D.Cfg.home.Def(sl.deco)?.Name ?? sl.deco, Rarity.Rare);
                    return "×" + Mathf.Max(1, o.n);
                default:
                    if (sl.items.Count > 0) ShopUi.Tile(tile, sl.items[0]);
                    return sl.items.Count > 0 ? "×" + sl.items[0].n : "";
            }
        }

        // tên ngắn cho băng tên tờ mua (số lượng đã in trên ô thưởng): mảnh / bản sao thẻ ghi tên tướng
        static string ShortName(MkSlot sl)
        {
            var o = sl.offer;
            if (o.kind == Casino.Bait) return Loc.T("Mồi câu");
            if (o.kind == "mystery") return Loc.T("Túi hàng lậu");
            if (o.kind == "home") return D.Cfg.home.Def(sl.deco)?.Name ?? sl.deco;
            if (sl.items.Count == 0) return o.kind;
            var it = sl.items[0];
            if (it.k == "shards" || it.k == "copies") return D.Hero(it.h)?.name ?? it.h;
            return ShopUi.ItemName(it);
        }

        static string ItemName(MkSlot sl)
        {
            var o = sl.offer;
            if (o.kind == Casino.Bait) return Ico.N(o.n, Ico.Bait);
            if (o.kind == "mystery") return Loc.T("Túi hàng lậu");
            if (o.kind == "home") return Mathf.Max(1, o.n) + " " + (D.Cfg.home.Def(sl.deco)?.Name ?? sl.deco);
            if (sl.items.Count == 0) return o.kind;
            var it = sl.items[0];
            if (it.k == "shards") return Ico.N(it.n, Ico.Shard) + " " + (D.Hero(it.h)?.name ?? it.h);
            if (it.k == "copies") return Ico.N(it.n, Ico.Card) + " " + (D.Hero(it.h)?.name ?? it.h);
            string ic = Ico.OfItem(it.k);
            return ic != null ? Ico.N(it.n, ic) : it.n + " " + ShopUi.ItemName(it);
        }

        // ---------- thao tác ----------

        void Buy(int idx)
        {
            var s = S;
            var d = D;
            var sl = BlackMarket.Stock(s, d, Now).Find(x => x.idx == idx);
            if (sl == null || sl.bought)
            {
                Render();
                return;
            }
            if (!u.buyPanel)
            {
                if (Poor(sl.price)) return;
                App.Modals.Confirm(Loc.T("Mua hàng"), Loc.F("Mua {0} với {1}?", ItemName(sl), Ico.N(sl.price, Ico.Ball)), Loc.T("Mua"), () => DoBuy(idx), null,
                    BtnColor.Green);
                return;
            }
            // tờ mua: hình món to, tên ngắn, nút [icon bi][giá] (thiếu bi thì nút xám, bấm báo thiếu)
            FillTile(u.buyTile, sl);
            u.buyTile.Caption(Color.white, false); // tên đã ở băng tên trên tờ
            u.buyTitle.text = ShortName(sl);
            bool can = s.balls >= sl.price;
            Row(u.buyBtn, u.buyRow, "", NumFmt.Short(sl.price));
            u.buyBtn.SetColor(can ? ShopHue.Lime : ShopHue.Slate.fill);
            int price = sl.price;
            u.buyBtn.SetOnClick(() =>
            {
                if (Poor(price)) return;
                ShowBuy(false);
                DoBuy(idx);
            });
            ShowBuy(true);
        }

        // thiếu bi: báo, lão chê; true nếu thiếu
        bool Poor(int price)
        {
            if (S.balls >= price) return false;
            App.Audio.Play("error");
            App.Toasts.Show(Loc.F("Cần {0}, bạn có {1}", Ico.N(price, Ico.Ball), Ico.N(S.balls, Ico.Ball)), Icon("ball"));
            if (u.rig) u.rig.Play("che");
            return true;
        }

        void ShowBuy(bool on)
        {
            if (!u.buyPanel) return;
            u.buyPanel.SetActive(on);
            if (on) StartCoroutine(ChestBox.Pop((RectTransform)u.buyPanel.transform.Find("khung"), 1.05f));
        }

        void DoBuy(int idx)
        {
            var s = S;
            var d = D;
            var sl = BlackMarket.Stock(s, d, Now).Find(x => x.idx == idx);
            bool mystery = sl?.offer.kind == "mystery";
            int k = UiOf(idx);
            // chỗ món bay đi (lấy trước khi vẽ lại: mua xong món ẩn, túi trống)
            Vector3 from = k >= 0 ? u.slots[k].root.transform.position : Vector3.zero;
            var r = BlackMarket.Buy(s, d, idx, Now, rng, out var why);
            if (r == null)
            {
                App.Audio.Play("error");
                App.Toasts.Show(why, Icon("lock"));
                Render();
                return;
            }
            App.Save.Save();
            App.Audio.Play("coin");
            Haptics.Play(Haptic.UiTap);
            if (u.rig) u.rig.Play("ban");
            Render();
            if (mystery) StartCoroutine(ChestBox.Show(Loc.T("Túi hàng lậu"), SlotKind.ChestSilver, null, r, Loc.T("Nhận")));
            else
            {
                App.Toasts.Show(CasinoUi.Rewards(r), Icon("shop"));
                CasinoGuide.Bought(); // Lão Mực bình phẩm (thỉnh thoảng)
            }
            // món mua bay từ túi về ô chứa (RewardFly); túi hàng lậu bay từ hộp nhận quà. Dấu mộc "Đã bán" đóng xuống mặt túi
            if (!mystery && k >= 0) RewardFly.Rewards(r, from);
            if (k >= 0 && u.slots[k].sold) StartCoroutine(ChestBox.Pop((RectTransform)u.slots[k].sold.transform, 1.25f));
        }

        // ô giao diện của ô hàng idx (ô ngày điền từ đầu, ô đêm sau c.slots ô ngày), −1 nếu không hiện
        int UiOf(int idx)
        {
            var c = D.Cfg.casino.market;
            var stock = BlackMarket.Stock(S, D, Now);
            var day = stock.Where(x => !x.night).ToList();
            var nite = stock.Where(x => x.night).ToList();
            int i = day.FindIndex(x => x.idx == idx);
            if (i >= 0) return i < c.slots && i < u.slots.Length ? i : -1;
            i = nite.FindIndex(x => x.idx == idx);
            return i >= 0 && c.slots + i < u.slots.Length ? c.slots + i : -1;
        }

        void Restock()
        {
            var s = S;
            int cost = BlackMarket.RefreshCost(s, D, Now);
            if (cost < 0) return;
            if (s.balls < cost)
            {
                App.Audio.Play("error");
                App.Toasts.Show(Loc.F("Cần {0}, bạn có {1}", Ico.N(cost, Ico.Ball), Ico.N(s.balls, Ico.Ball)), Icon("ball"));
                if (u.rig) u.rig.Play("che");
                return;
            }
            if (!BlackMarket.Refresh(s, D, Now)) return;
            App.Save.Save();
            App.Audio.Play("deal");
            Render();
            u.talk.text = Loc.T("Được rồi, để ta lục kho xem còn gì...");
            // lão giũ áo: hàng mới trong túi nảy lên ở sự kiện "doi" của clip (OnRigEvent); hàng vali (và khi thiếu rig) nảy ngay
            bool shake = u.rig && u.rig.Has("lac_ao");
            if (shake) u.rig.Play("lac_ao");
            for (int i = 0; i < u.slots.Length; i++)
            {
                var r = u.slots[i].root;
                if ((!shake || i >= RigPockets) && r && r.activeInHierarchy) StartCoroutine(ChestBox.Pop((RectTransform)r.transform, 1.1f));
            }
        }

        void ShowSell(bool on)
        {
            if (!u.sellPanel) return;
            u.sellPanel.SetActive(on);
            if (on)
            {
                Render();
                StartCoroutine(ChestBox.Pop((RectTransform)u.sellPanel.transform.Find("khung"), 1.05f));
            }
        }

        // tỉ lệ Túi hàng lậu (công bố, như máy bi)
        void Odds()
        {
            var d = D;
            double band = Casino.Band(S, d);
            var sb = new System.Text.StringBuilder();
            sb.AppendLine(Loc.F("Giá túi: {0}. Mỗi túi ra một món:", Ico.N(BlackMarket.MysteryPrice(S, d), Ico.Ball)));
            sb.AppendLine();
            foreach (var (roll, p) in BlackMarket.MysteryOdds(d))
                sb.AppendLine($"{RollText(roll, band)}: {p * 100:0.#}%");
            App.Modals.Alert(Loc.T("Tỉ lệ túi lậu"), sb.ToString().TrimEnd(), Loc.T("Đóng"));
        }

        static string RollText(ChestRoll r, double band)
        {
            string Range(int a, int b) => a == b ? a.ToString() : $"{a}–{b}";
            switch (r.k)
            {
                case "balls": return Ico.N(Range(Shop.RoundBalls(r.min * band), Shop.RoundBalls(r.max * band)), Ico.Ball);
                case "stones": return Ico.N(Range(r.min, r.max), Ico.Stone);
                case "evo": return Ico.N(Range(r.min, r.max), Ico.Evo);
                case "shards": return Ico.N(Range(r.min, r.max), Ico.Shard);
                case "egg": return Range(r.min, r.max) + " " + ShopUi.EggName(r.tier);
                default: return r.k;
            }
        }

        void SellFish()
        {
            int v = Fishing.SellCreel(S, D);
            if (v <= 0) return;
            App.Save.Save();
            App.Audio.Play("coin");
            App.Toasts.Show(Loc.F("Bán cá được {0}", Ico.N(v, Ico.Ball)), Icon("ball"));
            RewardFly.Balls(v, u.sellFish.transform.position);
            Render();
        }

        void SellSpare()
        {
            var s = S;
            int v = BlackMarket.SpareValue(s, D, Now), n = v * D.Cfg.casino.market.copyPerStone;
            if (v <= 0) return;
            App.Modals.Confirm(Loc.T("Đổi thẻ thừa"),
                Loc.F("Đổi {0} thẻ thừa (thẻ đã tối đa cấp, không dùng được nữa) lấy {1}? Mỗi ngày đổi tối đa {2}.", Ico.N(n, Ico.Card), Ico.N(v, Ico.Stone), Ico.N(D.Cfg.casino.market.stoneDaily, Ico.Stone)),
                Loc.T("Đổi"), () =>
                {
                    int got = BlackMarket.SellSpare(S, D, Now);
                    if (got <= 0) return;
                    App.Save.Save();
                    App.Audio.Play("coin");
                    App.Toasts.Show(Loc.F("Đổi thẻ thừa được {0}", Ico.N(got, Ico.Stone)), Icon("rock"));
                    RewardFly.Send(RewardFly.To.Cave, App.Art.Icon("rock"), u.sellSpare.transform.position, got);
                    Render();
                }, null, BtnColor.Green);
        }

        // ---------- cho lượt chụp ----------

        // mua ô hàng ngày đầu tiên chưa mua, bỏ qua hỏi lại (lượt chụp)
        public bool BuyFirstForTest(string kind = null)
        {
            var sl = BlackMarket.Stock(S, D, Now).FirstOrDefault(x => !x.bought && (kind == null || x.offer.kind == kind));
            if (sl == null) return false;
            DoBuy(sl.idx);
            return true;
        }
    }
}

// Hộp của Đảo Đấu Trường (GD_Claude/40 mục 5). Bản 2 (người dùng 2026-12-04: "thiết kế lại 3 pop up này cho đẹp hơn, nhìn phải ra chất
// luôn, hiện nhìn quá đơn giản và xấu quá"): mỗi hộp một prefab riêng nền tối kiểu cửa hàng bản 3, viền vàng, huy hiệu gắn băng tên (menu
// "PokiClash/Prefab/Đảo Đấu Trường/Hộp bản 2: Bảng vàng, Quầy, Bục", Editor/ArenaPopupMenu.cs):
// - ArenaBoardDialog → ArenaHallDialog (Dialogs/DauTruongBangVang): bục ba bậc có tướng rig đứng, danh sách hạng 4–50, dòng của bạn ghim đáy;
// - ArenaSeasonDialog → ArenaPodiumDialog (Dialogs/DauTruongBuc): thẻ bậc hiện tại + thanh tới bậc sau, thang bậc có trục vàng, quà bằng ô
//   thưởng; quà mùa trước chờ nhận ở thẻ vàng đầu danh sách, nút Nhận;
// - ArenaShopDialog → ArenaExchangeDialog (Dialogs/DauTruongQuay): số xu to, lưới thẻ món màu tươi, nút giá xanh lá [icon xu][giá].
// Tự mở hộp nào thì gà MC không giới thiệu công trình đó nữa (ArenaGuide.Saw); quà mùa trước lần đầu thì gà MC khoanh nút Nhận.
// Hộp danh sách bản 1 (ArenaListDialog, Dialogs/DauTruong) không còn ai mở.
using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using PokiClash.Core;
using PokiClash.Game;
using PokiClash.UI;
using UnityEngine;

namespace PokiClash
{
    // chữ, icon, ô thưởng, màu của đảo
    public static class ArenaUi
    {
        static Sprite Icon(string n) => App.Art ? App.Art.Icon(n) : null;

        public static Sprite ItemIcon(CasinoItem it)
        {
            if (it == null) return Icon("arena_coin");
            switch (it.k)
            {
                case ArenaConfig.Coin: return Icon("arena_coin");
                case "stones": return Icon("rock");
                case "evo": return Icon("up");
                case "crystal": return Icon("shard");
                case "shards": return Icon("shard");
                case "balls": return Icon("ball");
                default: return Icon("chest");
            }
        }

        public static string ItemText(CasinoItem it, string hero = null)
        {
            switch (it.k)
            {
                case ArenaConfig.Coin: return Loc.F("{0} xu", it.n);
                case "stones": return Loc.F("{0} đá tiềm năng", it.n);
                case "evo": return Loc.F("{0} đá tiến hóa", it.n);
                case "crystal": return Loc.F("{0} đá tinh", it.n);
                case "shards":
                    return hero != null && App.Data.Hero(hero) is HeroDef h ? Loc.F("{0} mảnh {1}", it.n, h.name) : Loc.F("{0} mảnh tướng nổi bật", it.n);
                case "balls": return Loc.F("{0} bi", it.n);
                default: return it.n + " " + it.k;
            }
        }

        // chữ trong một nhãn dựng sẵn (nhãn BẠN, dấu Hết): chữ trong prefab không tự dịch, gán lúc chạy
        public static void Label(GameObject go, string text)
        {
            if (!go) return;
            var t = go.GetComponentInChildren<TMPro.TextMeshProUGUI>(true);
            if (t) t.text = text;
        }

        public static string ItemsText(IEnumerable<CasinoItem> items) => string.Join(" · ", items.Select(x => ItemText(x)));

        // tên ngắn của món (đầu thẻ quầy): mảnh thì tên tướng
        public static string ItemName(CasinoItem it, HeroDef hero = null)
        {
            switch (it.k)
            {
                case ArenaConfig.Coin: return Loc.T("Xu Đấu Trường");
                case "stones": return Loc.T("Đá tiềm năng");
                case "evo": return Loc.T("Đá tiến hóa");
                case "crystal": return Loc.T("Đá tinh");
                case "shards": return hero != null ? hero.name : Loc.T("Mảnh tướng");
                case "balls": return Loc.T("Bi");
                default: return it.k;
            }
        }

        // ô thưởng dùng chung (Items/OThuong) cho một món của đảo: xu viền hổ phách, đá tranh riêng, mảnh là mặt tướng + icon mảnh
        public static RewardTile Fill(RewardTile t, CasinoItem it, HeroDef hero = null)
        {
            string n = "×" + NumFmt.Short(it.n);
            switch (it.k)
            {
                case ArenaConfig.Coin: return t.Item(Icon("arena_coin"), n, Loc.T("Xu"));
                case "stones": return t.Item(Icon("rock"), n, Loc.T("Đá tiềm năng"), Rarity.Epic);
                case "evo": return t.EvoStones(it.n);
                case "crystal":
                    ShopUi.Tile(t, new ShopItem { k = "crystal", n = it.n });
                    return t;
                case "shards":
                    return hero != null ? t.Hero(hero, n) : t.Item(Icon("shard"), n, Loc.T("Mảnh tướng"), Rarity.Epic);
                case "balls": return t.Item(Icon("ball"), n, Loc.T("Bi"));
                default: return t.Item(Icon("chest"), n, it.k);
            }
        }

        // ô thưởng của một danh sách món, xếp vào parent (xoá ô cũ trong list)
        public static void Tiles(RewardTile prefab, Transform parent, IEnumerable<CasinoItem> items, List<RewardTile> list, bool caption = false)
        {
            foreach (var t in list)
                if (t) UnityEngine.Object.Destroy(t.gameObject);
            list.Clear();
            if (!prefab || !parent) return;
            foreach (var it in items)
            {
                var t = Ui.Spawn(prefab, parent);
                Fill(t, it);
                t.Caption(Color.white, caption);
                list.Add(t);
            }
        }

        // màu chữ tên bậc trên nền tối: Đồng, Bạc, Vàng, Bạch Kim, Kim Cương, Cao Thủ, Huyền Thoại
        static readonly Color[] TierInk =
        {
            Theme.Hex("#f0a46c"), Theme.Hex("#d5ddf0"), Theme.Hex("#ffd24a"), Theme.Hex("#86ead8"), Theme.Hex("#9ad6ff"),
            Theme.Hex("#dcb0ff"), Theme.Hex("#ffb84d"),
        };

        public static Color TierColor(int k) => TierInk[Mathf.Clamp(k, 0, TierInk.Length - 1)];

        // màu hạng 1 / 2 / 3 (huy chương, bục): vàng, bạc, đồng
        public static readonly Color[] PlaceColor = { Theme.Hex("#ffc93a"), Theme.Hex("#c7d1e4"), Theme.Hex("#d98a52") };

        public static Color Place(int place) => place >= 1 && place <= 3 ? PlaceColor[place - 1] : Color.white;

        // món thưởng thêm của hạng place (top 1 / 3 / 10); null nếu ngoài top
        public static ArenaPlace PlaceGift(ArenaConfig c, int place) => c.places.OrderBy(p => p.upTo).FirstOrDefault(p => place <= p.upTo);

        public static int CoinsOf(IEnumerable<CasinoItem> items) => items?.Where(x => x.k == ArenaConfig.Coin).Sum(x => x.n) ?? 0;

        // hiện vào: mờ → rõ, trượt từ bên phải vào, phanh gấp (vượt nhẹ rồi về); inner là con của dòng (dòng nằm trong layout, không dời được)
        public static IEnumerator SlideIn(RectTransform inner, CanvasGroup g, float delay, float from = 70)
        {
            if (!inner) yield break;
            var home = inner.anchoredPosition;
            inner.anchoredPosition = home + new Vector2(from, 0);
            if (g) g.alpha = 0;
            float t = -delay;
            while (t < 0.26f)
            {
                t += Time.unscaledDeltaTime;
                float k = Mathf.Clamp01(t / 0.26f);
                float e = 1 - Mathf.Pow(1 - k, 3);
                float over = Mathf.Sin(k * Mathf.PI) * 0.06f;
                if (inner) inner.anchoredPosition = home + new Vector2(from * (1 - e) - from * over, 0);
                if (g) g.alpha = Mathf.Clamp01(k * 2.2f);
                yield return null;
            }
            if (inner) inner.anchoredPosition = home;
            if (g) g.alpha = 1;
        }

        // nảy hiện: phóng từ nhỏ, vượt 10% rồi về
        public static IEnumerator PopIn(Transform tr, float delay, float len = 0.32f)
        {
            if (!tr) yield break;
            var baseScale = tr.localScale;
            tr.localScale = Vector3.zero;
            float t = -delay;
            while (t < len)
            {
                t += Time.unscaledDeltaTime;
                float k = Mathf.Clamp01(t / len);
                float s = k < 0.6f ? Mathf.Lerp(0, 1.12f, k / 0.6f) : Mathf.Lerp(1.12f, 1, (k - 0.6f) / 0.4f);
                if (tr) tr.localScale = baseScale * s;
                yield return null;
            }
            if (tr) tr.localScale = baseScale;
        }

        // trồi lên từ dưới (khối bục): dời y từ +depth xuống, vượt rồi về
        public static IEnumerator RiseIn(RectTransform rt, float delay, float depth = 260, float len = 0.34f)
        {
            if (!rt) yield break;
            var home = rt.anchoredPosition;
            rt.anchoredPosition = home - new Vector2(0, depth);
            float t = -delay;
            while (t < len)
            {
                t += Time.unscaledDeltaTime;
                float k = Mathf.Clamp01(t / len);
                float e = 1 - Mathf.Pow(1 - k, 3);
                float over = Mathf.Sin(k * Mathf.PI) * 0.08f;
                if (rt) rt.anchoredPosition = home - new Vector2(0, depth * (1 - e) - depth * over);
                yield return null;
            }
            if (rt) rt.anchoredPosition = home;
        }
    }

    public static class ArenaBoardDialog
    {
        public static void Open()
        {
            ArenaGuide.Saw(ArenaGuide.Board);
            App.Modals.Open<ArenaHallDialog>().Show();
        }
    }

    public static class ArenaSeasonDialog
    {
        public static void Open(Action changed = null)
        {
            ArenaGuide.Saw(ArenaGuide.Season);
            App.Modals.Open<ArenaPodiumDialog>(changed).Show(changed);
        }
    }

    public static class ArenaShopDialog
    {
        public static void Open(Action changed = null)
        {
            ArenaGuide.Saw(ArenaGuide.Shop);
            App.Modals.Open<ArenaExchangeDialog>(changed).Show(changed);
        }
    }
}

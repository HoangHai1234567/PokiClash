// Hộp của Đảo Đấu Trường (GD_Claude/40 mục 5): một prefab danh sách dùng chung Dialogs/DauTruong (ArenaListDialog, menu
// "PokiClash/Prefab/Đảo Đấu Trường/Hộp danh sách", Editor/ArenaFightMenu.cs): băng tiêu đề màu (chữ sáng viền mực), dòng phụ, danh sách
// cuộn (dòng nhân từ mẫu ẩn lúc chạy), nút cuối. Ba cách mở:
// - ArenaBoardDialog: bảng vàng mùa này (50 người, dòng của mình tô vàng, cuộn tới dòng mình);
// - ArenaSeasonDialog: bậc và quà mùa (bậc đang đứng tô vàng), quà top 3; quà mùa trước chờ nhận ở dòng đầu, nút Nhận;
// - ArenaShopDialog: Quầy đổi xu (giá, lượt còn trong tuần, nút đổi).
// Tự mở hộp nào thì gà MC không giới thiệu công trình đó nữa (ArenaGuide.Saw); quà mùa trước lần đầu thì gà MC khoanh nút Nhận.
using System;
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
    // chữ, icon món thưởng của đảo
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

        public static string ItemsText(IEnumerable<CasinoItem> items) => string.Join(" · ", items.Select(x => ItemText(x)));
    }

    public static class ArenaBoardDialog
    {
        public static void Open()
        {
            var s = App.Save.Data;
            var d = App.Data;
            double now = SaveService.Now();
            ArenaGuide.Saw(ArenaGuide.Board);
            var dlg = App.Modals.Open<ArenaListDialog>();
            var rows = Arena.Board(s, d, now, Loc.T("Bạn"));
            int me = rows.FindIndex(r => r.me);
            dlg.Header(Loc.T("Bảng vàng"), Loc.F("Hạng {0}/{1} · hết mùa sau {2} · top 3 có quà thêm", me + 1, rows.Count, ShopUi.Clock(Arena.SeasonLeft(now))));
            dlg.Clear();
            for (int i = 0; i < rows.Count; i++)
            {
                var r = rows[i];
                int tier = Arena.TierOf(d, r.pts);
                dlg.Row().Set((i + 1).ToString(), null, d.Hero(r.hero), r.name, Arena.C(d).tiers[tier].Name, Loc.F("{0} cúp", NumFmt.Short(r.pts)), r.me);
            }
            dlg.Footer(null, BtnColor.Paper, null);
            dlg.Focus(me);
        }
    }

    public static class ArenaSeasonDialog
    {
        static Sprite Icon(string n) => App.Art ? App.Art.Icon(n) : null;

        public static void Open(Action changed = null)
        {
            ArenaGuide.Saw(ArenaGuide.Season);
            var dlg = App.Modals.Open<ArenaListDialog>(changed);
            Fill(dlg, changed);
        }

        static void Fill(ArenaListDialog dlg, Action changed)
        {
            var s = App.Save.Data;
            var d = App.Data;
            double now = SaveService.Now();
            var c = Arena.C(d);
            var st = Arena.Roll(s, d, now);
            int tier = Arena.TierOf(d, st.pts);
            dlg.Header(Loc.T("Bục vinh quang"), Loc.F("Bạn: {0} · {1} cúp · hạng {2} · hết mùa sau {3}", c.tiers[tier].Name, NumFmt.Short(st.pts),
                Arena.Place(s, d, now), ShopUi.Clock(Arena.SeasonLeft(now))));
            dlg.Clear();
            if (st.prevSeason >= 0)
            {
                int pt = Arena.TierOf(d, st.prevPts);
                var items = Arena.SeasonItems(d, pt, st.prevPlace);
                ArenaRowView row = null;
                row = dlg.Row().Set(null, ArenaFightScene.Emblem(pt), null, Loc.F("Quà mùa trước: {0}, hạng {1}", c.tiers[pt].Name, st.prevPlace),
                    ArenaUi.ItemsText(items), null, true, Loc.T("Nhận"), BtnColor.Yellow, false, () =>
                    {
                        var r = Arena.ClaimSeason(s, d, SaveService.Now(), new Rng(Rng.RandomSeed()));
                        App.Save.Save();
                        if (r != null)
                        {
                            App.Audio.Play("coin");
                            RewardFly.Rewards(r.rewards, row ? row.Act.transform.position : Vector3.zero);
                            App.Toasts.Show(Loc.F("Nhận quà mùa: {0} xu", r.coins), Icon("arena_coin"));
                        }
                        changed?.Invoke();
                        Fill(dlg, changed);
                    });
                if (row)
                {
                    Guide.Mark(ArenaGuide.KClaim, row.Act);
                    ArenaGuide.ClaimTip();
                }
            }
            for (int k = c.tiers.Count - 1; k >= 0; k--)
            {
                var t = c.tiers[k];
                dlg.Row().Set(null, ArenaFightScene.Emblem(k), null, t.Name, Loc.F("Từ {0} cúp", NumFmt.Short(t.pts)), ArenaUi.ItemsText(t.season), k == tier);
            }
            foreach (var p in c.places)
                dlg.Row().Set(null, Icon("trophy"), null, p.upTo == 1 ? Loc.T("Hạng 1 cuối mùa") : Loc.F("Top {0} cuối mùa", p.upTo), Loc.T("Thêm vào quà bậc"),
                    ArenaUi.ItemsText(p.items), false);
            dlg.Footer(null, BtnColor.Paper, null);
        }
    }

    public static class ArenaShopDialog
    {
        static Sprite Icon(string n) => App.Art ? App.Art.Icon(n) : null;

        public static void Open(Action changed = null)
        {
            ArenaGuide.Saw(ArenaGuide.Shop);
            var dlg = App.Modals.Open<ArenaListDialog>(changed);
            Fill(dlg, changed);
        }

        static void Fill(ArenaListDialog dlg, Action changed)
        {
            var s = App.Save.Data;
            var d = App.Data;
            double now = SaveService.Now();
            var st = Arena.Roll(s, d, now);
            dlg.Header(Loc.T("Quầy đổi xu"), Loc.F("Bạn có {0} xu · hàng mới sau {1}", NumFmt.Short(st.coins), ShopUi.Clock(Arena.SeasonLeft(now))));
            dlg.Clear();
            foreach (var w in Arena.C(d).shop)
            {
                var it = w.items.FirstOrDefault();
                if (it == null) continue;
                string hero = Arena.WareHero(d, w, now);
                int left = Arena.Left(s, d, w, now);
                var hd = hero != null ? d.Hero(hero) : null;
                ArenaRowView row = null;
                string id = w.id;
                row = dlg.Row().Set(null, ArenaUi.ItemIcon(it), hd, ArenaUi.ItemText(it, hero), Loc.F("Còn {0}/{1} lượt tuần này", left, w.limit), null, false,
                    left <= 0 ? Loc.T("Hết") : Loc.F("{0} xu", w.price), left <= 0 ? BtnColor.Paper : BtnColor.Green, left <= 0 || st.coins < w.price, () =>
                    {
                        if (!Arena.Buy(s, d, id, SaveService.Now(), new Rng(Rng.RandomSeed()), out var got, out var why))
                        {
                            App.Audio.Play("error");
                            App.Toasts.Show(why, Icon("lock"));
                            return;
                        }
                        App.Save.Save();
                        App.Audio.Play("coin");
                        RewardFly.Rewards(got, row ? row.Act.transform.position : Vector3.zero);
                        changed?.Invoke();
                        Fill(dlg, changed);
                    });
            }
            dlg.Footer(null, BtnColor.Paper, null);
        }
    }
}

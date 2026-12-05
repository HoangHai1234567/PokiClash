// Quầy đổi xu bản 2 (người dùng 2026-12-04: "thiết kế lại ... nhìn phải ra chất luôn"; prefab Dialogs/DauTruongQuay, Editor/ArenaPopupMenu.cs).
// Hộp tối kiểu cửa hàng bản 3, viền vàng, đồng xu gắn đầu băng tên. Viên số xu to (icon xu + số vàng), viên đồng hồ hàng mới; lưới thẻ
// món 3 cột (ArenaWareCard, nhân từ mẫu ẩn) theo khối arena.shop; dòng nhắc cách kiếm xu ở đáy. Đổi xong: icon món bay về ô chứa, số xu
// chạy, thẻ vừa đổi nảy. Vào hộp: các thẻ nảy lên lệch nhịp.
using System;
using System.Collections;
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
    public sealed class ArenaExchangeDialog : Dialog
    {
        [SerializeField] TextMeshProUGUI title, coins, clock, note;
        [SerializeField] RectTransform coinIcon;
        [SerializeField] RectTransform grid;
        [SerializeField] ArenaWareCard template;
        [SerializeField] RewardTile tilePrefab;

        readonly List<ArenaWareCard> cards = new List<ArenaWareCard>();
        Action changed;

        static Sprite Icon(string n) => App.Art ? App.Art.Icon(n) : null;

        // Dùng khi nướng prefab (Editor).
        public void Setup(TextMeshProUGUI titleText, TextMeshProUGUI coinText, TextMeshProUGUI clockText, TextMeshProUGUI noteText, RectTransform coinIc, RectTransform gridRt, ArenaWareCard card, RewardTile tile)
        {
            title = titleText; coins = coinText; clock = clockText; note = noteText; coinIcon = coinIc; grid = gridRt; template = card; tilePrefab = tile;
        }

        public void Show(Action onChanged)
        {
            changed = onChanged;
            title.text = Loc.T("Quầy đổi xu");
            if (note) note.text = Loc.T("Kiếm xu: thắng trận, mốc thắng trong ngày, quà mùa");
            Fill(-1);
            StartCoroutine(Intro());
        }

        void Fill(int bought)
        {
            var s = App.Save.Data;
            var d = App.Data;
            double now = SaveService.Now();
            var st = Arena.Roll(s, d, now);
            coins.text = NumFmt.Short(st.coins);
            string left = ShopUi.Clock(Arena.SeasonLeft(now));
            clock.text = left;
            template.gameObject.SetActive(false);
            int i = 0;
            foreach (var w in Arena.C(d).shop)
            {
                var it = w.items.FirstOrDefault();
                if (it == null) continue;
                string hero = Arena.WareHero(d, w, now);
                var hd = hero != null ? d.Hero(hero) : null;
                if (i >= cards.Count)
                {
                    var c = Instantiate(template, grid);
                    c.gameObject.SetActive(true);
                    cards.Add(c);
                }
                var card = cards[i];
                string id = w.id;
                int price = w.price;
                card.Set(tilePrefab, it, hd, Arena.Left(s, d, w, now), w.limit, price, st.coins >= price, Loc.F("Hàng mới sau {0}", left),
                    () => Buy(id, price, card));
                if (i == bought) StartCoroutine(ArenaUi.PopIn(card.Inner, 0, 0.26f));
                i++;
            }
            for (int k = cards.Count - 1; k >= i; k--)
            {
                Destroy(cards[k].gameObject);
                cards.RemoveAt(k);
            }
        }

        void Buy(string id, int price, ArenaWareCard card)
        {
            var s = App.Save.Data;
            var d = App.Data;
            int have = Arena.Roll(s, d, SaveService.Now()).coins;
            if (have < price)
            {
                App.Audio.Play("error");
                App.Toasts.Show(Loc.F("Thiếu {0}. Thắng trận đấu trường để kiếm thêm.", Ico.N(price - have, Ico.Coin)), Icon("arena_coin"));
                if (coinIcon) StartCoroutine(ArenaUi.PopIn(coinIcon, 0, 0.24f));
                return;
            }
            if (!Arena.Buy(s, d, id, SaveService.Now(), new Rng(Rng.RandomSeed()), out var got, out var why))
            {
                App.Audio.Play("error");
                App.Toasts.Show(why, Icon("lock"));
                return;
            }
            App.Save.Save();
            App.Audio.Play("coin");
            var from = card && card.Tile ? card.Tile.FlyFrom : card ? card.transform.position : Vector3.zero;
            RewardFly.Rewards(got, from);
            changed?.Invoke();
            Fill(cards.IndexOf(card));
            if (coinIcon) StartCoroutine(ArenaUi.PopIn(coinIcon, 0, 0.24f));
        }

        IEnumerator Intro()
        {
            for (int i = 0; i < cards.Count; i++) StartCoroutine(ArenaUi.PopIn(cards[i].Inner, 0.08f + i * 0.05f));
            yield break;
        }
    }
}

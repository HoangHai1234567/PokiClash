// Bục vinh quang bản 2 (người dùng 2026-12-04: "thiết kế lại ... nhìn phải ra chất luôn"; prefab Dialogs/DauTruongBuc, Editor/ArenaPopupMenu.cs).
// Hộp tối kiểu cửa hàng bản 3, viền vàng, vương miện gắn đầu băng tên; hai viên: hạng của bạn, đồng hồ hết mùa.
// - Thẻ bậc hiện tại: huy hiệu bậc to trên vầng tia xoay + nguyệt quế, tên bậc màu bậc, [cúp] số cúp, thanh tới bậc sau (chạy từ 0 lúc vào)
//   kèm huy hiệu bậc sau mờ; bậc cao nhất thì thanh đầy, ghi "Bậc cao nhất".
// - Danh sách cuộn: thẻ vàng quà mùa trước (khi có, nút Nhận, gà MC khoanh lần đầu), thang bậc Huyền Thoại → Đồng (ArenaTierRow: trục dọc
//   vàng tới bậc đang đứng, quà mùa bằng ô thưởng), dải "Thưởng thêm theo hạng" + quà top cuối mùa. Cuộn tới bậc đang đứng.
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
    public sealed class ArenaPodiumDialog : Dialog
    {
        [Serializable]
        public struct Status
        {
            public Image emblem, next, barFill;
            public RectTransform barTrack;
            public TextMeshProUGUI tier, pts, bar, nextName;
        }

        [Serializable]
        public struct Claim
        {
            public RectTransform root, tiles;
            public Image emblem;
            public TextMeshProUGUI title, sub;
            public SketchButton button;
        }

        [SerializeField] TextMeshProUGUI title, rankText, clockText;
        [SerializeField] Status status;
        [SerializeField] Claim claim;
        [SerializeField] ScrollRect scroll;
        [SerializeField] RectTransform list, placesHead;
        [SerializeField] ArenaTierRow template;
        [SerializeField] RewardTile tilePrefab;

        readonly List<ArenaTierRow> rows = new List<ArenaTierRow>();
        readonly List<RewardTile> claimTiles = new List<RewardTile>();
        Action changed;
        int currentRow = -1;
        float barGoal;

        static Sprite Icon(string n) => App.Art ? App.Art.Icon(n) : null;

        // Dùng khi nướng prefab (Editor).
        public void Setup(TextMeshProUGUI titleText, TextMeshProUGUI rank, TextMeshProUGUI clock, Status st, Claim cl, ScrollRect sr, RectTransform listRt, RectTransform head,
            ArenaTierRow row, RewardTile tile)
        {
            title = titleText; rankText = rank; clockText = clock; status = st; claim = cl; scroll = sr; list = listRt; placesHead = head; template = row; tilePrefab = tile;
        }

        public void Show(Action onChanged)
        {
            changed = onChanged;
            Fill();
            StartCoroutine(Intro());
        }

        void Fill()
        {
            var s = App.Save.Data;
            var d = App.Data;
            double now = SaveService.Now();
            var c = Arena.C(d);
            var st = Arena.Roll(s, d, now);
            int tier = Arena.TierOf(d, st.pts);
            title.text = Loc.T("Bục vinh quang");
            rankText.text = Loc.F("Hạng {0}", Arena.Place(s, d, now));
            clockText.text = ShopUi.Clock(Arena.SeasonLeft(now));

            // thẻ bậc hiện tại
            status.emblem.sprite = ArenaFightScene.Emblem(tier);
            status.tier.text = c.tiers[tier].Name;
            status.tier.color = ArenaUi.TierColor(tier);
            status.pts.text = NumFmt.Short(st.pts);
            bool top = tier >= c.tiers.Count - 1;
            status.next.gameObject.SetActive(!top);
            status.nextName.gameObject.SetActive(!top);
            if (top)
            {
                barGoal = 1;
                status.bar.text = Loc.T("Bậc cao nhất");
            }
            else
            {
                var nt = c.tiers[tier + 1];
                status.next.sprite = ArenaFightScene.Emblem(tier + 1);
                status.nextName.text = nt.Name;
                status.nextName.color = ArenaUi.TierColor(tier + 1);
                barGoal = Mathf.Clamp01((float)Arena.TierProgress(d, st.pts));
                status.bar.text = $"{NumFmt.Short(st.pts)} / {NumFmt.Short(nt.pts)}";
            }
            status.barFill.color = ArenaUi.TierColor(tier);
            SetBar(barGoal);

            // quà mùa trước
            bool pending = st.prevSeason >= 0;
            claim.root.gameObject.SetActive(pending);
            if (pending)
            {
                int pt = Arena.TierOf(d, st.prevPts);
                claim.emblem.sprite = ArenaFightScene.Emblem(pt);
                claim.title.text = Loc.T("Quà mùa trước");
                claim.sub.text = Loc.F("{0} · hạng {1}", c.tiers[pt].Name, st.prevPlace);
                ArenaUi.Tiles(tilePrefab, claim.tiles, Arena.SeasonItems(d, pt, st.prevPlace), claimTiles);
                claim.button.SetText(Loc.T("Nhận"));
                claim.button.SetOnClick(ClaimNow);
                Guide.Mark(ArenaGuide.KClaim, claim.button);
                ArenaGuide.ClaimTip();
            }

            // thang bậc Huyền Thoại → Đồng, rồi quà top
            foreach (var r in rows)
                if (r) Destroy(r.gameObject);
            rows.Clear();
            template.gameObject.SetActive(false);
            int n = c.tiers.Count;
            currentRow = -1;
            for (int k = n - 1; k >= 0; k--)
            {
                var t = c.tiers[k];
                var row = Spawn();
                bool cur = k == tier;
                if (cur) currentRow = rows.Count - 1;
                row.Set(ArenaFightScene.Emblem(k), Color.white, t.Name, ArenaUi.TierColor(k), NumFmt.Short(t.pts) + "+", true, t.season, tilePrefab, cur, k <= tier, k < n - 1, k < tier, k > 0, k <= tier);
            }
            if (placesHead) placesHead.SetAsLastSibling();
            var places = c.places.OrderBy(p => p.upTo).ToList();
            for (int i = 0; i < places.Count; i++)
            {
                var p = places[i];
                var row = Spawn();
                string label = p.upTo == 1 ? Loc.T("Hạng 1 cuối mùa") : Loc.F("Top {0} cuối mùa", p.upTo);
                var tint = i < ArenaUi.PlaceColor.Length ? Color.Lerp(ArenaUi.PlaceColor[i], Color.white, i == 0 ? 0.6f : 0.15f) : Color.white;
                row.Set(Icon("trophy"), tint, label, i < ArenaUi.PlaceColor.Length ? ArenaUi.PlaceColor[i] : Color.white, Loc.T("Thêm vào quà bậc"),
                    false, p.items, tilePrefab, false, false, false, false, false, false);
            }
            if (placesHead)
            {
                placesHead.gameObject.SetActive(places.Count > 0);
                ArenaUi.Label(placesHead.gameObject, Loc.T("Thưởng thêm theo hạng cuối mùa"));
            }
        }

        ArenaTierRow Spawn()
        {
            var row = Instantiate(template, list);
            row.gameObject.SetActive(true);
            rows.Add(row);
            return row;
        }

        void SetBar(float k)
        {
            var w = status.barTrack.rect.width;
            var h = status.barTrack.rect.height;
            var rt = status.barFill.rectTransform;
            rt.sizeDelta = new Vector2(Mathf.Max(h, w * Mathf.Clamp01(k)), rt.sizeDelta.y);
            status.barFill.enabled = k > 0.001f;
        }

        void ClaimNow()
        {
            var s = App.Save.Data;
            var d = App.Data;
            var from = claim.button ? claim.button.transform.position : Vector3.zero;
            var r = Arena.ClaimSeason(s, d, SaveService.Now(), new Rng(Rng.RandomSeed()));
            App.Save.Save();
            if (r != null)
            {
                App.Audio.Play("coin");
                RewardFly.Rewards(r.rewards, from);
                App.Toasts.Show(Loc.F("Nhận quà mùa: {0}", Ico.N(r.coins, Ico.Coin)), Icon("arena_coin"));
            }
            changed?.Invoke();
            Fill();
        }

        void Focus(int i)
        {
            if (i < 0 || i >= rows.Count) return;
            float content = list.rect.height, view = ((RectTransform)scroll.transform).rect.height;
            if (content <= view) return;
            float y = -rows[i].Rt.anchoredPosition.y - view / 2f;
            scroll.verticalNormalizedPosition = 1 - Mathf.Clamp01(y / (content - view));
        }

        IEnumerator Intro()
        {
            Canvas.ForceUpdateCanvases();
            // quà mùa trước đang chờ thì để thẻ vàng ở đầu khung, không thì cuộn tới bậc đang đứng
            if (!claim.root.gameObject.activeSelf) Focus(currentRow);
            StartCoroutine(ArenaUi.PopIn(status.emblem.transform, 0.08f, 0.36f));
            var view = (RectTransform)scroll.transform;
            float top = -list.anchoredPosition.y, bottom = top + view.rect.height;
            int n = 0;
            foreach (var r in rows)
            {
                float y = -r.Rt.anchoredPosition.y;
                if (y + r.Rt.rect.height / 2 < top || y - r.Rt.rect.height / 2 > bottom) continue;
                StartCoroutine(ArenaUi.SlideIn(r.Inner, r.Group, 0.15f + n * 0.05f));
                n++;
            }
            if (currentRow >= 0 && currentRow < rows.Count) StartCoroutine(ArenaUi.PopIn(rows[currentRow].Emblem, 0.45f, 0.3f));
            // thanh chạy từ 0 tới số thật
            SetBar(0);
            float t = -0.25f;
            while (t < 0.6f)
            {
                t += Time.unscaledDeltaTime;
                float k = Mathf.Clamp01(t / 0.6f);
                SetBar(barGoal * (1 - Mathf.Pow(1 - k, 3)));
                yield return null;
            }
            SetBar(barGoal);
        }
    }
}

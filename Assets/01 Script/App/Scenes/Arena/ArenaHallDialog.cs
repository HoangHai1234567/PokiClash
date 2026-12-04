// Bảng vàng bản 2 (người dùng 2026-12-04: "thiết kế lại ... nhìn phải ra chất luôn"; prefab Dialogs/DauTruongBangVang, Editor/ArenaPopupMenu.cs).
// Hộp tối kiểu cửa hàng bản 3, viền vàng, cúp gắn đầu băng tên; hai viên: hạng của bạn, đồng hồ hết mùa.
// - Bục ba bậc (hop_buc tô vàng / bạc / đồng; hạng 2 trái, 1 giữa cao nhất, 3 phải): tướng đại diện của ba người đầu là rig thật đứng idle
//   trên mặt bục (ArenaSquad, chân dung tĩnh khi rig chưa nạp), vương miện trên đầu hạng 1, vầng tia xoay + nguyệt quế sau hạng 1; huy chương
//   số trên đai bục, viên quà top (+xu) dưới huy chương; tên + cúp dưới bục. Bạn ở top 3 thì có nhãn BẠN trên đầu.
// - Danh sách hạng 4–50 (ArenaHallRow, nhân từ mẫu ẩn) cuộn tới dòng của bạn; dòng của bạn ghim đáy hộp (luôn thấy hạng, cúp).
// - Vào hộp: bục trồi lên lần lượt 3 → 2 → 1, tướng hiện, vương miện nảy; các dòng đang thấy trượt vào lệch nhịp.
using System;
using System.Collections;
using System.Collections.Generic;
using PokiClash.Core;
using PokiClash.Game;
using PokiClash.UI;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace PokiClash
{
    public sealed class ArenaHallDialog : Dialog
    {
        [Serializable]
        public struct Spot
        {
            public RectTransform block; // khối bục (trồi lên lúc vào)
            public TextMeshProUGUI name, pts, gift;
            public GameObject giftRoot, me;
        }

        [SerializeField] TextMeshProUGUI title, rankText, clockText;
        [SerializeField] ArenaSquad squad;
        [SerializeField] Spot[] spots = new Spot[3]; // 0 = hạng 1 (giữa), 1 = hạng 2 (trái), 2 = hạng 3 (phải)
        [SerializeField] Vector3[] stand = new Vector3[3]; // chỗ đứng trên mặt bục (x, y chân, cao) theo khung squad
        [SerializeField] RectTransform crown;
        [SerializeField] ScrollRect scroll;
        [SerializeField] RectTransform list;
        [SerializeField] ArenaHallRow template, mine;

        readonly List<ArenaHallRow> rows = new List<ArenaHallRow>();

        // Dùng khi nướng prefab (Editor).
        public void Setup(TextMeshProUGUI titleText, TextMeshProUGUI rank, TextMeshProUGUI clock, ArenaSquad sq, Spot[] sp, Vector3[] st, RectTransform crownRt, ScrollRect sr,
            RectTransform listRt, ArenaHallRow row, ArenaHallRow mineRow)
        {
            title = titleText; rankText = rank; clockText = clock; squad = sq; spots = sp; stand = st; crown = crownRt; scroll = sr; list = listRt; template = row; mine = mineRow;
        }

        public void Show()
        {
            var s = App.Save.Data;
            var d = App.Data;
            double now = SaveService.Now();
            var c = Arena.C(d);
            var board = Arena.Board(s, d, now, Loc.T("Bạn"));
            int me = board.FindIndex(r => r.me);
            title.text = Loc.T("Bảng vàng");
            rankText.text = Loc.F("Hạng {0}/{1}", me + 1, board.Count);
            clockText.text = ShopUi.Clock(Arena.SeasonLeft(now));

            // bục: hạng 1, 2, 3
            var team = new List<(HeroDef, int)>();
            var at = new List<Vector3>();
            for (int i = 0; i < spots.Length; i++)
            {
                var sp = spots[i];
                bool has = i < board.Count;
                if (sp.name) sp.name.gameObject.SetActive(has);
                if (sp.pts) sp.pts.transform.parent.gameObject.SetActive(has);
                if (!has)
                {
                    if (sp.me) sp.me.SetActive(false);
                    if (sp.giftRoot) sp.giftRoot.SetActive(false);
                    continue;
                }
                var r = board[i];
                sp.name.text = r.name ?? "";
                sp.name.color = r.me ? Theme.Hex("#ffd84a") : Theme.Hex("#fff3d6");
                sp.pts.text = NumFmt.Short(r.pts);
                if (sp.me)
                {
                    sp.me.SetActive(r.me);
                    if (r.me) ArenaUi.Label(sp.me, Loc.T("BẠN"));
                }
                int coins = ArenaUi.CoinsOf(ArenaUi.PlaceGift(c, i + 1)?.items);
                if (sp.giftRoot) sp.giftRoot.SetActive(coins > 0);
                if (sp.gift) sp.gift.text = "+" + NumFmt.Short(coins);
                var (hero, star) = HeroOf(s, d, r);
                if (hero != null && i < stand.Length)
                {
                    team.Add((hero, star));
                    at.Add(stand[i]);
                }
            }
            if (squad)
            {
                squad.Alpha = 0;
                squad.Fill(team, at.ToArray(), false);
            }

            // danh sách hạng 4..n
            foreach (var r in rows)
                if (r) Destroy(r.gameObject);
            rows.Clear();
            template.gameObject.SetActive(false);
            for (int i = 3; i < board.Count; i++)
            {
                var row = Instantiate(template, list);
                row.gameObject.SetActive(true);
                SetRow(row, i, board[i], s, d);
                rows.Add(row);
            }
            if (me >= 0) SetRow(mine, me, board[me], s, d);
            mine.gameObject.SetActive(me >= 0);

            Canvas.ForceUpdateCanvases();
            Focus(me - 3);
            StartCoroutine(Intro());
        }

        static (HeroDef hero, int star) HeroOf(SaveData s, GameData d, ArenaRow r)
        {
            if (r.me)
            {
                var mineList = ArenaSquad.Of(s, d, new[] { Arena.MyHero(s) });
                if (mineList.Count > 0) return mineList[0];
            }
            return (d.Hero(r.hero), 1);
        }

        void SetRow(ArenaHallRow row, int i, ArenaRow r, SaveData s, GameData d)
        {
            int tier = Arena.TierOf(d, r.pts);
            var (hero, star) = HeroOf(s, d, r);
            row.Set(i + 1, r, hero, star, tier, Arena.C(d).tiers[tier].Name, ArenaFightScene.Emblem(tier));
        }

        // cuộn cho dòng i (trong danh sách hạng 4..n) vào giữa khung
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
            // bục trồi 3 → 2 → 1
            int[] order = { 2, 1, 0 };
            for (int k = 0; k < order.Length; k++)
                if (order[k] < spots.Length && spots[order[k]].block)
                    StartCoroutine(ArenaUi.RiseIn(spots[order[k]].block, 0.05f + k * 0.09f));
            if (crown) StartCoroutine(ArenaUi.PopIn(crown, 0.5f));
            // dòng đang thấy trượt vào lệch nhịp
            var view = (RectTransform)scroll.transform;
            float top = -list.anchoredPosition.y, bottom = top + view.rect.height;
            int n = 0;
            foreach (var r in rows)
            {
                float y = -r.Rt.anchoredPosition.y;
                if (y + r.Rt.rect.height / 2 < top || y - r.Rt.rect.height / 2 > bottom) continue;
                StartCoroutine(ArenaUi.SlideIn(r.Inner, r.Group, 0.12f + n * 0.04f));
                n++;
            }
            StartCoroutine(ArenaUi.SlideIn(mine.Inner, mine.Group, 0.3f, -70));
            // tướng hiện sau khi bục lên
            float t = 0;
            while (t < 0.45f)
            {
                t += Time.unscaledDeltaTime;
                yield return null;
            }
            if (!squad) yield break;
            t = 0;
            while (t < 0.2f)
            {
                t += Time.unscaledDeltaTime;
                squad.Alpha = Mathf.Clamp01(t / 0.2f);
                yield return null;
            }
            squad.Alpha = 1;
        }
    }
}

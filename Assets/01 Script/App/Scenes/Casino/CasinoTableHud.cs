// Giao diện chung của các lều may rủi đảo Casino (người dùng 2026-12-04 soi lều Máy Quả: "tất cả các UI trong này đều không đẹp nhìn
// không rõ chức năng, thiết kế lại cho rõ ràng các thông tin, làm thành pop up to hơn cũng được"; Đêm Bài, Vòng Xoay, Trường đua dùng
// chung bản này). Thay bảng giấy gập cũ (nút "Cược N bi" góc trái + bảng nhỏ chữ dày đặc). Dựng sẵn trong prefab bằng
// Editor/CasinoTableHudMenu.Build; CasinoTableScene lái (RenderTable, chọn bậc, Cách chơi), lều con đẩy chữ kết quả bằng Result.
// - Bộ cược (hàng đáy, trái): chữ "Cược", nút −, viên số bi đang cược (icon bi + số to), nút +; bậc chưa tới cấp thì nút + báo cấp mở.
//   Nhãn chế độ (ván đầu miễn phí / quay tập) nằm trên viên số. Giữa ván thì mờ, không bấm.
// - Chip Hũ bàn (dưới thanh trên, trái): icon rương + thanh vàng + "%"; dòng "còn N ván có thưởng". Chạm mở popup thông tin.
// - Dải kết quả: băng tối mép mực, chữ chính to màu theo kết quả (thắng vàng, thua hồng nhạt, chờ kem), dòng phụ nhỏ (đường thắng...).
// - Popup thông tin (to, nền tối như cửa hàng): băng tên sự kiện + đồng hồ còn lại, thẻ tướng khách mời (mặt + tên + chỗ có mảnh),
//   ba ô số hôm nay (đã cược, đã thắng, ván có thưởng còn), Hũ bàn (thanh + ô quà khi đầy), hàng bậc cược (chọn được), nút Cách chơi
//   và nút phụ của lều (Bảng trả của Máy Quả, Gợi ý của Đêm Bài). Mở / đóng có nảy nhẹ; chạm nền tối hoặc nút X để đóng.
using System;
using System.Collections;
using System.Collections.Generic;
using PokiClash.Core;
using PokiClash.UI;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace PokiClash
{
    public sealed class CasinoTableHud : MonoBehaviour
    {
        public enum Tone { Idle, Busy, Win, Big, Lose, Free }

        // bộ cược
        [SerializeField] RectTransform betRoot;
        [SerializeField] CanvasGroup betGroup;
        [SerializeField] SketchButton betMinus, betPlus;
        [SerializeField] TextMeshProUGUI betValue, betCaption, betTag;
        [SerializeField] Image betTagBg;
        // chip Hũ bàn (mở popup)
        [SerializeField] SketchButton infoBtn;
        [SerializeField] Image jarFill;
        [SerializeField] TextMeshProUGUI jarPct, playsLeft;
        // dải kết quả
        [SerializeField] RectTransform resultRoot;
        [SerializeField] Image resultPlate;
        [SerializeField] TextMeshProUGUI resultMain, resultSub;
        // popup thông tin
        [SerializeField] RectTransform popup, popupPanel;
        [SerializeField] CanvasGroup popupGroup;
        [SerializeField] ClickCatcher popupDim;
        [SerializeField] SketchButton popupClose, howTo, extra;
        [SerializeField] TextMeshProUGUI pTitle, pTimer, pGuestName, pGuestNote, pBet, pWon, pLeft, pJarPct, pJarNote, pMode;
        [SerializeField] Image pGuestFace, pJarFill;
        [SerializeField] RectTransform pGuestRow;
        [SerializeField] Image[] pJarIcons;
        [SerializeField] TextMeshProUGUI[] pJarCounts;
        [SerializeField] SketchButton[] pTiers;
        [SerializeField] TextMeshProUGUI[] pTierLabels;
        [SerializeField] Image[] pTierLocks;
        [SerializeField] Image[] pTierBalls;   // icon bi của bậc mở; bậc khoá thì ổ khoá đứng thế chỗ
        [SerializeField] ArtLibrary art;       // icon quà hũ khi App.Art chưa có (chụp prefab không Play)

        public SketchButton Extra => extra;
        public SketchButton HowTo => howTo;
        public SketchButton InfoButton => infoBtn;
        public bool IsOpen => popup && popup.gameObject.activeSelf;
        public RectTransform BetRow => betRoot;

        // Ẩn / hiện bộ cược (Đêm Bài lúc đang ván thay hàng đáy bằng 4 nút phủ cả bề ngang, phiên assets-d5 2026-12-04)
        public void ShowBet(bool on)
        {
            if (betRoot && betRoot.gameObject.activeSelf != on) betRoot.gameObject.SetActive(on);
        }

        Func<bool> busy;
        Func<string> timer;
        Coroutine anim, pop;
        float timerAcc;
        Vector2 resultBase;
        bool resultBaseSet;

        // Dùng khi dựng prefab (Editor/CasinoTableHudMenu): gán theo tên trường bằng SerializedObject.

        public void Bind(Action minus, Action plus, Action<int> pickTier, Action showHelp, Func<bool> isBusy, Func<string> timerText)
        {
            busy = isBusy;
            timer = timerText;
            if (betMinus) betMinus.SetOnClick(() => minus?.Invoke());
            if (betPlus) betPlus.SetOnClick(() => plus?.Invoke());
            if (infoBtn) infoBtn.SetOnClick(() => SetOpen(!IsOpen));
            if (popupClose) popupClose.SetOnClick(() => SetOpen(false));
            if (popupDim) popupDim.OnClick = () => SetOpen(false);
            if (howTo)
            {
                howTo.SetText(Loc.T("Cách chơi"));
                howTo.SetOnClick(() => showHelp?.Invoke());
            }
            if (pTiers != null)
                for (int i = 0; i < pTiers.Length; i++)
                {
                    int k = i;
                    if (pTiers[i]) pTiers[i].SetOnClick(() => pickTier?.Invoke(k));
                }
            if (popup) popup.gameObject.SetActive(false);
        }

        // ---------- số liệu ----------

        public struct View
        {
            public string title, timer;
            public HeroDef guest;
            public int betToday, wonToday, left, daily;
            public TableMode mode;
            public float jarFrac;
            public List<CasinoItem> jarItems;
            public int bet;
            public bool canMinus, canPlus;
            public int tierCount, tierSel;
            public Func<int, (string text, bool open)> tier;
        }

        Sprite Icon(string n) => App.Art ? App.Art.Icon(n) : art ? art.Icon(n) : null;

        public void Render(View v)
        {
            // bộ cược
            if (betValue) betValue.text = NumFmt.Short(v.bet);
            if (betCaption) betCaption.text = Loc.T("Cược");
            if (betMinus) betMinus.Locked = !v.canMinus;
            if (betPlus) betPlus.Locked = !v.canPlus;
            bool tag = v.mode != TableMode.Paid;
            if (betTagBg) betTagBg.gameObject.SetActive(tag);
            if (betTag)
            {
                betTag.text = v.mode == TableMode.Free ? Loc.T("Lượt đầu miễn phí") : Loc.T("Quay tập");
                if (betTagBg) betTagBg.color = v.mode == TableMode.Free ? Theme.Hex("#3f9a3a") : Theme.Hex("#3a6fb0");
            }
            // chip Hũ bàn
            float frac = Mathf.Clamp01(v.jarFrac);
            Bar(jarFill, frac);
            if (jarPct) jarPct.text = Mathf.FloorToInt(frac * 100) + "%";
            if (playsLeft) playsLeft.text = v.left > 0 ? Loc.F("Còn {0} ván có thưởng", v.left) : Loc.T("Hết ván có thưởng hôm nay");
            // popup
            if (pTitle) pTitle.text = v.title;
            if (pTimer) pTimer.text = v.timer;
            if (pGuestRow) pGuestRow.gameObject.SetActive(v.guest != null);
            if (v.guest != null)
            {
                if (pGuestName) pGuestName.text = v.guest.name;
                if (pGuestNote) pGuestNote.text = Loc.T("Mảnh tướng có trong Hũ bàn bậc cao");
                if (pGuestFace)
                {
                    pGuestFace.sprite = HeroArt.Face(v.guest);
                    pGuestFace.preserveAspect = true;
                    pGuestFace.enabled = pGuestFace.sprite;
                }
            }
            if (pBet) pBet.text = NumFmt.Short(v.betToday);
            if (pWon) pWon.text = NumFmt.Short(v.wonToday);
            if (pLeft) pLeft.text = v.daily > 0 ? $"{Mathf.Max(0, v.left)}/{v.daily}" : Mathf.Max(0, v.left).ToString();
            Bar(pJarFill, frac);
            if (pJarPct) pJarPct.text = Mathf.FloorToInt(frac * 100) + "%";
            if (pJarNote) pJarNote.text = Loc.T("Mọi bi đã cược (thắng hay thua) đổ vào hũ. Hũ đầy nhận:");
            int n = 0;
            if (v.jarItems != null)
                foreach (var it in v.jarItems)
                {
                    if (it == null || pJarIcons == null || n >= pJarIcons.Length) continue;
                    var (icon, count) = ItemLook(it);
                    if (pJarIcons[n])
                    {
                        pJarIcons[n].transform.parent.gameObject.SetActive(true);
                        pJarIcons[n].sprite = Icon(icon);
                        pJarIcons[n].preserveAspect = true;
                        pJarIcons[n].enabled = pJarIcons[n].sprite;
                    }
                    if (pJarCounts != null && n < pJarCounts.Length && pJarCounts[n]) pJarCounts[n].text = count;
                    n++;
                }
            if (pJarIcons != null)
                for (int i = n; i < pJarIcons.Length; i++)
                    if (pJarIcons[i]) pJarIcons[i].transform.parent.gameObject.SetActive(false);
            if (pMode)
            {
                pMode.gameObject.SetActive(v.mode != TableMode.Paid);
                pMode.text = v.mode == TableMode.Free ? Loc.T("Ván đầu miễn phí: không mất bi, thắng thì nhận phần lời")
                    : Loc.T("Hết ván có thưởng hôm nay: ván tập (không cược, không thưởng)");
                pMode.color = v.mode == TableMode.Free ? Theme.Hex("#a6ff6e") : Theme.Hex("#9fd0ff");
            }
            if (pTiers != null)
                for (int i = 0; i < pTiers.Length; i++)
                {
                    if (!pTiers[i]) continue;
                    bool has = i < v.tierCount;
                    pTiers[i].gameObject.SetActive(has);
                    if (!has) continue;
                    var (text, open) = v.tier(i);
                    if (pTierLabels != null && i < pTierLabels.Length && pTierLabels[i]) pTierLabels[i].text = text;
                    else pTiers[i].SetText(text);
                    if (pTierLocks != null && i < pTierLocks.Length && pTierLocks[i]) pTierLocks[i].gameObject.SetActive(!open);
                    if (pTierBalls != null && i < pTierBalls.Length && pTierBalls[i]) pTierBalls[i].gameObject.SetActive(open);
                    pTiers[i].SetRole(i == v.tierSel ? BtnColor.Yellow : BtnColor.Paper);
                    pTiers[i].Locked = !open;
                }
        }

        // thanh đầy: ảnh viên thuốc giãn theo phần đầy (neo phải = frac), quá ngắn thì ẩn
        static void Bar(Image fill, float frac)
        {
            if (!fill) return;
            var r = fill.rectTransform;
            r.anchorMin = Vector2.zero;
            r.anchorMax = new Vector2(Mathf.Clamp01(frac), 1);
            fill.enabled = frac > 0.04f;
        }

        // icon + số của một món quà hũ (bi nhân bậc cấp như CasinoUi.Items)
        static (string icon, string count) ItemLook(CasinoItem it)
        {
            int n = it.n;
            switch (it.k)
            {
                case "balls":
                    n = Shop.RoundBalls(it.n * Casino.Band(App.Save.Data, App.Data));
                    return ("ball", "+" + NumFmt.Short(n));
                case "shards": return ("shard", "+" + n);
                case "evo": return ("up", "+" + n);
                case "stones": return ("rock", "+" + n);
                case "crystal": return ("star", "+" + n);
                case "copies": return ("cards", "+" + n);
                default:
                    return it.k == Casino.Bait ? ("seed", "+" + n) : ("chest", "+" + n);
            }
        }

        // ---------- dải kết quả ----------

        public void Result(string main, string sub = null, Tone tone = Tone.Idle)
        {
            if (!resultRoot) return;
            if (!resultBaseSet)
            {
                resultBase = resultRoot.anchoredPosition;
                resultBaseSet = true;
            }
            resultRoot.gameObject.SetActive(!string.IsNullOrEmpty(main));
            if (resultMain)
            {
                resultMain.text = main ?? "";
                resultMain.color = tone == Tone.Win ? Theme.Hex("#ffd84a") : tone == Tone.Big ? Theme.Hex("#ffe36b")
                    : tone == Tone.Lose ? Theme.Hex("#ffb3c1") : tone == Tone.Free ? Theme.Hex("#a6ff6e") : Theme.Hex("#fff3d6");
            }
            bool hasSub = !string.IsNullOrEmpty(sub);
            if (resultSub)
            {
                resultSub.gameObject.SetActive(hasSub);
                resultSub.text = sub ?? "";
            }
            // dải cao lên khi có dòng phụ (đáy giữ nguyên)
            if (resultPlate)
            {
                var r = resultRoot;
                r.sizeDelta = new Vector2(r.sizeDelta.x, hasSub ? 170 : 104);
                if (resultMain)
                {
                    var m = resultMain.rectTransform;
                    m.anchoredPosition = new Vector2(0, hasSub ? 30 : 0);
                }
            }
            if (isActiveAndEnabled && (tone == Tone.Win || tone == Tone.Big || tone == Tone.Lose || tone == Tone.Free))
            {
                if (pop != null) StopCoroutine(pop);
                pop = StartCoroutine(Pop(tone == Tone.Big ? 1.16f : tone == Tone.Lose ? 1.03f : 1.09f));
            }
        }

        IEnumerator Pop(float peak)
        {
            var r = resultRoot;
            float t = 0;
            while (t < 0.32f)
            {
                t += Time.unscaledDeltaTime;
                float k = t / 0.32f;
                float s = k < 0.35f ? Mathf.Lerp(0.85f, peak, k / 0.35f) : Mathf.Lerp(peak, 1f, (k - 0.35f) / 0.65f);
                r.localScale = new Vector3(s, s, 1);
                yield return null;
            }
            r.localScale = Vector3.one;
            pop = null;
        }

        // ---------- popup ----------

        public void SetOpen(bool open)
        {
            if (!popup) return;
            if (open == IsOpen) return;
            if (open && busy != null && busy()) return;
            if (anim != null) StopCoroutine(anim);
            if (open)
            {
                popup.gameObject.SetActive(true);
                popup.SetAsLastSibling(); // trên mọi nút của lều
                if (pTimer && timer != null) pTimer.text = timer();
                App.Audio.Play("click");
                anim = StartCoroutine(Show(true));
            }
            else if (isActiveAndEnabled) anim = StartCoroutine(Show(false));
            else popup.gameObject.SetActive(false);
            // chip giấy cũ đổi màu khi mở; chip tấm tối (2026-12-04, tô Custom) giữ nguyên màu
            if (infoBtn && infoBtn.Role != BtnColor.Custom) infoBtn.SetRole(open ? BtnColor.Yellow : BtnColor.Paper);
        }

        IEnumerator Show(bool open)
        {
            float dur = open ? 0.22f : 0.14f, t = 0;
            while (t < dur)
            {
                t += Time.unscaledDeltaTime;
                float k = Mathf.Clamp01(t / dur);
                if (popupGroup) popupGroup.alpha = open ? k : 1 - k;
                if (popupPanel)
                {
                    // mở: phóng từ 0,9 vượt 1,03 rồi về 1; đóng: co về 0,94
                    float s = open ? (k < 0.7f ? Mathf.Lerp(0.9f, 1.03f, k / 0.7f) : Mathf.Lerp(1.03f, 1f, (k - 0.7f) / 0.3f)) : Mathf.Lerp(1f, 0.94f, k);
                    popupPanel.localScale = new Vector3(s, s, 1);
                }
                yield return null;
            }
            if (popupGroup) popupGroup.alpha = open ? 1 : 0;
            if (popupPanel) popupPanel.localScale = Vector3.one;
            if (!open) popup.gameObject.SetActive(false);
            anim = null;
        }

        void Update()
        {
            bool b = busy != null && busy();
            if (betGroup)
            {
                betGroup.alpha = Mathf.MoveTowards(betGroup.alpha, b ? 0.45f : 1f, Time.unscaledDeltaTime * 6f);
                betGroup.blocksRaycasts = !b;
            }
            if (IsOpen && timer != null && pTimer)
            {
                timerAcc += Time.unscaledDeltaTime;
                if (timerAcc >= 1f)
                {
                    timerAcc = 0;
                    pTimer.text = timer();
                }
            }
        }

        void OnDisable()
        {
            anim = null;
            pop = null;
            if (popup) popup.gameObject.SetActive(false);
            if (resultRoot) resultRoot.localScale = Vector3.one;
        }
    }
}

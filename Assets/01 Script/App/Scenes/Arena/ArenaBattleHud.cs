// Lớp phủ trận xếp hạng của Đảo Đấu Trường cho giống PvP thật (người dùng 2026-11-30: "giới hạn mỗi lượt 30 giây, random ai đi trước"):
// - Đồng hồ lượt: vòng tròn giữa mép dưới sân, xanh khi tới lượt bạn, đỏ khi tới đối thủ; còn warnSeconds thì đỏ, phập phồng, tích tắc
//   mỗi giây. Hết giờ của bạn: BattleController cho máy chọn nốt lượt đó. Đối thủ (bot) "suy nghĩ" vài giây, đồng hồ của nó cũng chạy.
// - Tung đồng xu trước hiệp 1: đồng xu hai mặt (Bạn / Đối thủ) tung lên lật rồi rơi xuống mặt trúng, dòng luật bù cho bên đi sau.
// Prefab Dialogs/TranDauTruong (menu "PokiClash/Prefab/Đảo Đấu Trường/Trận: đồng hồ, đồng xu", Editor/ArenaFightMenu.cs), đăng ký trong
// UiKit.dialogs chỉ để tra prefab theo kiểu; không mở bằng ModalService mà Spawn đặt thẳng lên lớp phủ của trận (BattleView.Overlay).
using System.Collections;
using PokiClash.Core;
using PokiClash.UI;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace PokiClash
{
    public sealed class ArenaBattleHud : Dialog
    {
        [Header("Đồng hồ lượt")]
        [SerializeField] RectTransform timer;
        [SerializeField] Image timerFill, timerDisk;
        [SerializeField] TextMeshProUGUI timerText;
        [Header("Đồng xu")]
        [SerializeField] CanvasGroup coinGroup;
        [SerializeField] RectTransform coin;
        [SerializeField] Image coinFace;
        [SerializeField] TextMeshProUGUI coinLabel, coinTitle, coinSub;
        // mặt xu vẽ tay nét v2 (người dùng 2026-12-06 "gen lại coin mới cho đẹp"; ArtGen/Hud/xu_exp, Assets/03 Art/Arena/xu; menu "PokiClash/
        // Prefab/Đảo Đấu Trường/Trận: đồng xu nét v2"): vành vàng có đinh, mặt xanh (Bạn) / đỏ (Đối thủ), giữa trống cho chữ. Lật xu thì đổi
        // ảnh mặt thay đổi màu đĩa; trống thì đĩa màu như cũ
        [SerializeField] Sprite coinMine, coinFoe;

        static readonly Color Mine = Theme.Hex("#4fae4a"), Foe = Theme.Hex("#e0533d"), Warn = Theme.Hex("#ff3b2f");
        static readonly Color MineFace = Theme.Hex("#3d7be0"), FoeFace = Theme.Hex("#d9483a");

        // vòng đồng hồ lượt (gà MC khoanh ở lượt đầu của trận xếp hạng đầu, ArenaGuide.TimerTip)
        public RectTransform Timer => timer;

        int side;
        float total;
        int lastSec = -1;
        Coroutine pulse;

        // Dùng khi nướng prefab (Editor).
        public void Setup(RectTransform timerRt, Image fill, Image disk, TextMeshProUGUI text, CanvasGroup cg, RectTransform coinRt, Image face,
            TextMeshProUGUI label, TextMeshProUGUI title, TextMeshProUGUI sub)
        {
            timer = timerRt; timerFill = fill; timerDisk = disk; timerText = text; coinGroup = cg; coin = coinRt; coinFace = face; coinLabel = label;
            coinTitle = title; coinSub = sub;
        }

        // Dùng khi nướng prefab (Editor): mặt xu vẽ tay
        public void SetCoinArt(Sprite mine, Sprite foe)
        {
            coinMine = mine;
            coinFoe = foe;
        }

        // đặt lên lớp phủ của trận (kéo kín)
        public static ArenaBattleHud Spawn(RectTransform parent)
        {
            if (!parent || !Theme.Prefabs) return null;
            ArenaBattleHud prefab;
            try
            {
                prefab = Theme.Prefabs.GetDialog<ArenaBattleHud>();
            }
            catch (System.Exception e)
            {
                Debug.LogWarning("[Đấu trường] " + e.Message);
                return null;
            }
            var h = Instantiate(prefab, parent, false);
            var rt = (RectTransform)h.transform;
            rt.anchorMin = Vector2.zero;
            rt.anchorMax = Vector2.one;
            rt.offsetMin = rt.offsetMax = Vector2.zero;
            rt.SetAsLastSibling();
            h.timer.gameObject.SetActive(false);
            h.coinGroup.gameObject.SetActive(false);
            return h;
        }

        // ---------- đồng hồ lượt ----------

        public void TurnStart(int who, float seconds)
        {
            side = who;
            total = Mathf.Max(1, seconds);
            lastSec = -1;
            timer.gameObject.SetActive(true);
            timer.localScale = Vector3.one;
            TurnTick(seconds);
            StartCoroutine(ChestBox.Pop(timer, 1.12f));
        }

        public void TurnTick(float left)
        {
            if (!timer.gameObject.activeSelf) return;
            left = Mathf.Max(0, left);
            int sec = Mathf.CeilToInt(left);
            timerFill.fillAmount = left / total;
            int warn = App.Data != null ? Arena.C(App.Data).warnSeconds : 10;
            bool hurry = sec <= warn;
            timerFill.color = hurry ? Warn : side == 0 ? Mine : Foe;
            timerText.text = sec.ToString();
            timerText.color = hurry ? Theme.Hex("#ffd0c8") : Color.white;
            if (sec != lastSec)
            {
                lastSec = sec;
                if (hurry && sec > 0)
                {
                    if (side == 0) App.Audio.Play("click", 0.8f, sec <= 3 ? 1.35f : 1.1f);
                    if (pulse != null) StopCoroutine(pulse);
                    pulse = StartCoroutine(Beat(sec <= 3 ? 1.22f : 1.12f));
                }
            }
        }

        public void TurnEnd()
        {
            if (pulse != null) StopCoroutine(pulse);
            pulse = null;
            timer.gameObject.SetActive(false);
        }

        // hết giờ: vòng đỏ rung lên một nhịp rồi tắt (BattleController cho máy chọn nốt lượt)
        public void TimeUp()
        {
            App.Audio.Play("error");
            Haptics.Play(Haptic.UiError);
            timerText.text = "0";
            if (pulse != null) StopCoroutine(pulse);
            pulse = StartCoroutine(Beat(1.3f));
        }

        IEnumerator Beat(float peak)
        {
            const float len = 0.28f;
            for (float u = 0; u < len; u += Time.unscaledDeltaTime)
            {
                float a = u / len;
                float s = 1 + (peak - 1) * Mathf.Sin(a * Mathf.PI);
                timer.localScale = new Vector3(s, s, 1);
                yield return null;
            }
            timer.localScale = Vector3.one;
            pulse = null;
        }

        // ---------- tung đồng xu ----------

        // first: bên đi trước (0 bạn, 1 đối thủ); openPicks: số lần chọn lượt đầu của bên đi trước (0: không bù)
        public IEnumerator Coin(int first, int openPicks)
        {
            coinGroup.gameObject.SetActive(true);
            coinGroup.alpha = 0;
            coinTitle.text = Loc.T("Tung đồng xu…");
            coinSub.text = "";
            for (float u = 0; u < 0.2f; u += Time.unscaledDeltaTime)
            {
                coinGroup.alpha = u / 0.2f;
                yield return null;
            }
            coinGroup.alpha = 1;
            App.Audio.Play("coin");
            // lật 9 hoặc 10 nửa vòng (mặt đầu là Bạn): số nửa vòng chẵn thì rơi mặt Bạn
            int halves = 9 + (first == 0 ? 1 : 0);
            const float len = 1.5f;
            var home = coin.anchoredPosition;
            for (float u = 0; u < len; u += Time.unscaledDeltaTime)
            {
                float a = u / len;
                float e = 1 - Mathf.Pow(1 - a, 2.2f); // chậm dần
                float ang = e * halves * Mathf.PI;
                float c = Mathf.Cos(ang);
                bool mine = Mathf.FloorToInt(ang / Mathf.PI + 0.5f) % 2 == 0;
                Face(mine);
                // tung "về phía người xem": phóng to + nảy thấp thay nảy cao 260 (xu trùm dòng "Tung đồng xu…" ở trên, người dùng
                // 2026-12-06 "chỉnh luôn"); đỉnh xu ≤ 40 + 20 + 140 x 1,28 ≈ 239, mép dưới tiêu đề ~252
                float lift = Mathf.Sin(a * Mathf.PI);
                float k = 1 + 0.28f * lift;
                coin.localScale = new Vector3(Mathf.Max(0.06f, Mathf.Abs(c)) * k, k, 1);
                coin.anchoredPosition = home + new Vector2(0, lift * 20);
                yield return null;
            }
            coin.anchoredPosition = home;
            coin.localScale = Vector3.one;
            Face(first == 0);
            App.Audio.Play("stamp");
            Haptics.Play(Haptic.Stamp);
            StartCoroutine(ChestBox.Pop(coin, 1.18f));
            coinTitle.text = first == 0 ? Loc.T("Bạn đi trước!") : Loc.T("Đối thủ đi trước!");
            coinSub.text = openPicks <= 0 ? ""
                : first == 0 ? Loc.F("Lượt đầu của bạn chỉ chọn {0} thẻ", openPicks)
                : Loc.F("Lượt đầu của đối thủ chỉ chọn {0} thẻ", openPicks);
            StartCoroutine(ChestBox.Pop(coinTitle.rectTransform, 1.1f));
            for (float u = 0; u < 1.3f; u += Time.unscaledDeltaTime) yield return null;
            for (float u = 0; u < 0.25f; u += Time.unscaledDeltaTime)
            {
                coinGroup.alpha = 1 - u / 0.25f;
                yield return null;
            }
            coinGroup.gameObject.SetActive(false);
        }

        void Face(bool mine)
        {
            if (coinMine && coinFoe)
            {
                var s = mine ? coinMine : coinFoe;
                if (coinFace.sprite != s) coinFace.sprite = s;
                coinFace.color = Color.white;
            }
            else coinFace.color = mine ? MineFace : FoeFace;
            coinLabel.text = mine ? Loc.T("BẠN") : Loc.T("ĐỐI THỦ");
        }

        // ---------- lời chào của đối thủ (chữ nổi trên tướng địch) ----------

        static readonly string[] Hello = { "Chào nhé!", "Chúc may mắn!", "Đánh hay nha!", "Hello!", "Kèo này căng đây", "GLHF" };

        public static string Greeting() => Random.value < 0.55f ? Loc.T(Hello[Random.Range(0, Hello.Length)]) : null;
    }
}

// Màn mở thẻ mới (người dùng 2026-11-30: "từ giờ khi unlock thẻ nào bạn phải có pop up thông báo đã unlock như kiểu unlock tướng (có
// thể là unlock 1 thẻ hoặc nhiều thẻ 1 lúc)"). Gọi từ Dialogs.LevelUp khi hộp "Lên cấp!" đóng mà có thẻ chung vừa vào bộ rút (mọi đường
// lên cấp đều qua đó: trận, máy bi, AFK, đền, bảng thử). Prefab Assets/04 Prefabs/Items/MoKhoaThe (UiKit.cardUnlock, menu
// "PokiClash/Prefab/Hộp thoại và màn/Màn mở thẻ mới (MoKhoaThe)", Editor/CardUnlockMenu.cs), canvas riêng trên mọi hộp như màn mở khoá
// tướng (HeroUnlockView), sinh dưới App.Modals. Cùng tông với Sổ thẻ bản kệ (nền tối kiểu cửa hàng, lưng thẻ lung_<bậc>, viền lửa độ hiếm
// của trận, ánh kim Sử thi / Huyền thoại):
//   1. nền tối hiện ra, tia xoay sau thẻ nhuộm màu độ hiếm cao nhất trong lô;
//   2. các thẻ úp (lưng màu độ hiếm) bay theo cung từ đáy màn vào chỗ, lệch nhịp; 1 thẻ to giữa màn, nhiều thẻ xếp hàng (tối đa 3, từ 7
//      thẻ 4 mỗi hàng), thu nhỏ theo số thẻ;
//   3. mở từng thẻ, mỗi bậc một kiểu (người dùng 2026-11-30: "thẻ thường/xanh chỉ cần lắc lắc rồi quay lại; xanh nước biển lắc lâu hơn
//      chút; tím tụ ánh sáng xung quanh hút vào thẻ rồi flash trắng hiện ra; legend thẻ xoay liên tục, hút ánh sáng xung quanh, flash
//      trắng rồi hiện ra"):
//      - Thường, Khá: lắc nhẹ 0,36 s rồi lật;
//      - Hiếm: lắc lâu hơn (0,85 s), mạnh dần, nảy nhẹ, viền xanh hé ra, rồi lật;
//      - Sử thi: đốm sáng tím / trắng từ quanh thẻ xoáy vào tâm, thẻ run và to dần, viền sáng dần; chớp trắng (tấm trắng phẳng phủ thẻ +
//        chớp nhẹ cả màn), dưới chớp thẻ ngửa ra, nảy to rồi về;
//      - Huyền thoại: thẻ xoay quanh trục dọc liên tục, nhanh dần, hai đợt đốm sáng vàng xoáy vào, tia nền rực dần; chớp trắng mạnh hơn,
//        thẻ hiện ra nảy to.
//      Ngửa ra thì viền lửa Hiếm trở lên bung (màu đỉnh r = pha bung của shader UICardAura), sao trắng bắn ra, tiếng theo bậc. Chớp và đốm
//      sáng tô phẳng (không quầng mờ);
//   4. ruy băng "THẺ MỚI!" đóng xuống, dòng "Đã vào bộ rút thẻ" và nút Tiếp / Xem Sổ thẻ nảy ra.
// Nhiều thẻ một lúc thì tách đợt theo bậc (người dùng 2026-11-30: "khi unlock 1 lúc nhiều thẻ thì cho mở các thẻ thường/xanh lá trước,
// sau đó đến xanh dương, tím rồi legend"): Thường + Khá → Hiếm → Sử thi → Huyền thoại, mỗi đợt một màn riêng (ruy băng, nút Tiếp), bấm
// Tiếp sang đợt sau. Chạm màn trong lúc diễn thì lật hết đợt đó ngay. Nhiều lô cùng lúc thì xếp hàng; done gọi khi đợt cuối đóng.
using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using PokiClash.Core;
using PokiClash.UI;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace PokiClash
{
    public sealed class CardUnlockView : MonoBehaviour
    {
        [Serializable]
        public struct Parts
        {
            public Button catcher; // chạm để lật hết ngay
            public Image rays; // tia xoay sau thẻ
            public RectTransform auraLayer, cardLayer, fx; // viền lửa (sau thẻ), thẻ, sao
            public Image[] stars; // sao trắng bắn ra khi lật (dùng vòng)
            public Image[] orbs; // đốm sáng tròn tụ vào thẻ (Sử thi, Huyền thoại)
            public Image cardFlash, screenFlash; // tấm trắng phủ thẻ, chớp cả màn
            public Image ribbon;
            public TextMeshProUGUI ribbonText, subtitle;
            public SketchButton next, view;
            public CardBack backPrefab; // Items/LungThe (ẩn viên khoá)
            public Image auraPrefab; // Items/VienHiemThe
            public Material[] auraMats; // the_aura_Rare / _Epic / _Legend
            public Image foilPrefab; // Items/AnhKimThe
            public Material[] foilMats; // anh_kim_Epic / _Legend
            public Sprite[] backs; // lung_<bậc>, Thường → Huyền thoại
        }

        [SerializeField] Parts p;

        static readonly Queue<(List<CardDef> cards, Action done)> queue = new Queue<(List<CardDef>, Action)>();
        public static bool Playing { get; private set; }

        static readonly Vector2 CardSize = new Vector2(320, 464); // UiCard.NormalSize
        const float FlyT = 0.32f, Stagger = 0.09f, FlipHalf = 0.09f, FlipGap = 0.24f;

        sealed class Slot
        {
            public CardDef card;
            public RectTransform back, face, aura;
            public Image auraImg;
            public Vector2 at;
            public float scale, burst = -1;
            public bool flipped;
        }

        readonly List<Slot> slots = new List<Slot>();
        bool tapped;
        int starNext;
        Vector2 ribbonHome;

        // Dùng khi nướng prefab (Editor).
        public void Setup(Parts parts) => p = parts;

        // xếp hàng một lô thẻ vừa mở (bỏ thẻ trùng), tách đợt theo bậc: Thường + Khá, Hiếm, Sử thi, Huyền thoại; done gọi khi đợt cuối đóng
        public static void Play(IEnumerable<CardDef> cards, Action done = null)
        {
            var list = (cards ?? Enumerable.Empty<CardDef>()).Where(c => c != null).Distinct().OrderBy(c => c.rarity).ThenBy(c => c.unlock).ToList();
            if (list.Count == 0)
            {
                done?.Invoke();
                return;
            }
            var waves = list.GroupBy(c => Wave(c.rarity)).OrderBy(g => g.Key).Select(g => g.ToList()).ToList();
            for (int i = 0; i < waves.Count; i++) queue.Enqueue((waves[i], i == waves.Count - 1 ? done : null));
            if (!Playing) Next();
        }

        // đợt mở: Thường và Khá chung một đợt, các bậc trên mỗi bậc một đợt
        static int Wave(Rarity r) => r <= Rarity.Uncommon ? 0 : (int)r - 1;

        static void Next()
        {
            if (queue.Count == 0)
            {
                Playing = false;
                return;
            }
            var (cards, done) = queue.Dequeue();
            var prefab = Theme.Prefabs ? Theme.Prefabs.cardUnlock : null;
            if (!prefab || App.Modals == null)
            {
                done?.Invoke();
                Next();
                return;
            }
            Playing = true;
            var v = Ui.Spawn(prefab, App.Modals.transform);
            v.name = "mo_khoa_the";
            var rt = (RectTransform)v.transform;
            rt.Stretch();
            rt.SetAsLastSibling();
            App.I.StartCoroutine(v.Run(cards, () =>
            {
                done?.Invoke();
                Next();
            }));
        }

        IEnumerator Run(List<CardDef> cards, Action done)
        {
            var top = cards.Max(c => c.rarity);
            var tc = Theme.Of(top);
            p.rays.color = new Color(tc.r, tc.g, tc.b, 0.55f); // quầng UIRadialGlow cộng sáng: alpha là độ mạnh
            ribbonHome = p.ribbon.rectTransform.anchoredPosition;
            p.ribbon.gameObject.SetActive(false);
            p.subtitle.gameObject.SetActive(false);
            p.next.gameObject.SetActive(false);
            p.view.gameObject.SetActive(false);
            foreach (var s in p.stars)
                if (s) s.gameObject.SetActive(false);
            p.catcher.onClick.AddListener(() => tapped = true);
            var cg = GetComponent<CanvasGroup>();

            // 1. nền hiện ra
            App.Audio?.Play("whoosh");
            for (float t = 0; t < 0.2f; t += Dt)
            {
                if (cg) cg.alpha = t / 0.2f;
                yield return null;
            }
            if (cg) cg.alpha = 1;

            // 2. thẻ úp bay vào chỗ
            Layout(cards);
            var from = new Vector2(0, -1100);
            for (int i = 0; i < slots.Count; i++)
            {
                var s = slots[i];
                s.back.anchoredPosition = from;
                s.back.localScale = Vector3.one * s.scale * 0.6f;
                s.back.localEulerAngles = new Vector3(0, 0, (i % 2 == 0 ? -1 : 1) * 25);
            }
            float t0 = Time.unscaledTime;
            float flyEnd = FlyT + Stagger * (slots.Count - 1);
            int played = -1;
            while (Time.unscaledTime - t0 < flyEnd && !tapped)
            {
                float e = Time.unscaledTime - t0;
                for (int i = 0; i < slots.Count; i++)
                {
                    float k = Mathf.Clamp01((e - i * Stagger) / FlyT);
                    if (k > 0 && i > played)
                    {
                        played = i;
                        App.Audio?.Play("card", 0.7f, 0.95f + 0.04f * i);
                    }
                    Fly(slots[i], from, k);
                }
                yield return null;
            }
            foreach (var s in slots) Fly(s, from, 1);

            // 3. mở từng thẻ, mỗi bậc một kiểu
            for (int i = 0; i < slots.Count && !tapped; i++)
            {
                var s = slots[i];
                switch (s.card.rarity)
                {
                    case Rarity.Common:
                    case Rarity.Uncommon:
                        yield return Wiggle(s, 0.36f, 4f, false);
                        yield return Flip(s);
                        break;
                    case Rarity.Rare:
                        ShowAura(s, 0.3f);
                        yield return Wiggle(s, 0.85f, 6.5f, true);
                        yield return Flip(s);
                        break;
                    case Rarity.Epic:
                        yield return Gather(s, 0.85f, 14, Theme.Hex("#d9b8ff"), false);
                        yield return FlashReveal(s, 0.35f);
                        break;
                    default:
                        yield return Gather(s, 1.45f, 24, Theme.Hex("#ffd86a"), true);
                        yield return FlashReveal(s, 0.6f);
                        break;
                }
                yield return Wait(FlipGap);
            }
            // chạm giữa chừng: tắt đốm sáng, chớp; ngửa nốt ngay
            HideOrbs();
            Hide(p.cardFlash);
            Hide(p.screenFlash);
            foreach (var s in slots)
            {
                if (s.flipped) continue;
                s.back.localEulerAngles = Vector3.zero;
                Reveal(s, true);
            }

            // 4. ruy băng, dòng chữ, nút
            p.ribbonText.text = cards.Count > 1 ? Loc.F("{0} THẺ MỚI!", cards.Count) : Loc.T("THẺ MỚI!");
            p.ribbon.gameObject.SetActive(true);
            StartCoroutine(Stamp(p.ribbon.rectTransform));
            App.Audio?.Play("stamp");
            Haptics.Play(Haptic.Stamp);
            yield return Wait(0.12f);
            p.subtitle.text = Loc.T("Đã vào bộ rút thẻ");
            p.subtitle.gameObject.SetActive(true);
            StartCoroutine(Pop(p.subtitle.rectTransform));
            yield return Wait(0.14f);
            bool close = false, toBook = false;
            p.next.SetText(Loc.T("Tiếp"));
            p.next.SetOnClick(() => close = true);
            p.next.gameObject.SetActive(true);
            StartCoroutine(Pop(p.next.Rect));
            bool canView = App.Router != null && App.Router.CurrentRoot is not CardsScene;
            p.view.gameObject.SetActive(canView);
            if (canView)
            {
                p.view.SetText(Loc.T("Xem Sổ thẻ"));
                p.view.SetOnClick(() =>
                {
                    toBook = true;
                    close = true;
                });
                StartCoroutine(Pop(p.view.Rect));
            }
            float nudge = Time.unscaledTime + 3;
            while (!close)
            {
                if (Time.unscaledTime > nudge)
                {
                    nudge = Time.unscaledTime + 3;
                    StartCoroutine(Pop(p.next.Rect));
                }
                yield return null;
            }

            for (float t = 0; t < 0.18f; t += Dt)
            {
                if (cg) cg.alpha = 1 - t / 0.18f;
                yield return null;
            }
            Playing = queue.Count > 0;
            Destroy(gameObject);
            if (toBook)
            {
                queue.Clear();
                App.Modals.CloseAll();
                App.Router.Go(SceneIds.Cards);
            }
            done?.Invoke();
        }

        static float Dt => Mathf.Min(Time.unscaledDeltaTime, 0.05f);

        static IEnumerator Wait(float s)
        {
            for (float t = 0; t < s; t += Dt) yield return null;
        }

        // chỗ từng thẻ: 1 thẻ to giữa, ≤ 3 một hàng, 4 → 2 + 2, 5 → 3 + 2, 6 → 3 + 3, từ 7 thẻ 4 mỗi hàng; tâm khối hơi trên giữa màn
        void Layout(List<CardDef> cards)
        {
            int n = cards.Count;
            int perRow = n <= 3 ? n : n == 4 ? 2 : n <= 6 ? 3 : 4;
            int rows = (n + perRow - 1) / perRow;
            float scale = n == 1 ? 1.25f : n == 2 ? 1.02f : n == 3 ? 0.9f : n <= 6 ? 0.78f : rows <= 2 ? 0.62f : Mathf.Max(0.42f, 1.24f / rows);
            float w = CardSize.x * scale, h = CardSize.y * scale, gapX = 34 * scale + 10, gapY = 46 * scale + 14;
            float blockH = rows * h + (rows - 1) * gapY;
            float cy = 60; // tâm khối thẻ (trên giữa màn một chút, chừa ruy băng trên, nút dưới)
            for (int i = 0; i < n; i++)
            {
                int r = i / perRow, c = i % perRow;
                int inRow = Mathf.Min(perRow, n - r * perRow);
                float rowW = inRow * w + (inRow - 1) * gapX;
                var at = new Vector2(-rowW / 2 + w / 2 + c * (w + gapX), cy + blockH / 2 - h / 2 - r * (h + gapY));
                var card = cards[i];
                var b = Ui.Spawn(p.backPrefab, p.cardLayer);
                b.name = "lung_" + card.id;
                int k = (int)card.rarity;
                b.Bind(p.backs != null && k < p.backs.Length ? p.backs[k] : null, "", null);
                b.HideLock();
                var brt = (RectTransform)b.transform;
                brt.anchorMin = brt.anchorMax = brt.pivot = new Vector2(0.5f, 0.5f);
                slots.Add(new Slot { card = card, back = brt, at = at, scale = scale });
            }
        }

        // bay theo cung: lên cao rồi hạ vào chỗ, dựng thẳng, to dần
        static void Fly(Slot s, Vector2 from, float k)
        {
            float e = 1 - (1 - k) * (1 - k) * (1 - k);
            var mid = (from + s.at) / 2 + new Vector2(0, 260);
            var a = Vector2.Lerp(from, mid, e);
            var b = Vector2.Lerp(mid, s.at, e);
            s.back.anchoredPosition = Vector2.Lerp(a, b, e);
            s.back.localScale = Vector3.one * s.scale * Mathf.Lerp(0.6f, 1, e);
            var r = s.back.localEulerAngles.z;
            s.back.localEulerAngles = new Vector3(0, 0, Mathf.LerpAngle(r > 180 ? r - 360 : r, 0, e));
        }

        IEnumerator Flip(Slot s)
        {
            for (float t = 0; t < FlipHalf; t += Dt)
            {
                s.back.localScale = new Vector3(s.scale * (1 - t / FlipHalf), s.scale * (1 + 0.06f * t / FlipHalf), 1);
                yield return null;
            }
            Reveal(s, false);
            for (float t = 0; t < FlipHalf * 1.3f; t += Dt)
            {
                float k = t / (FlipHalf * 1.3f);
                float o = 1 + 0.12f * Mathf.Sin(k * Mathf.PI);
                s.face.localScale = new Vector3(s.scale * k * o, s.scale * o, 1);
                yield return null;
            }
            s.face.localScale = Vector3.one * s.scale;
        }

        // lắc trước khi lật: góc dao động nhanh, biên độ lớn dần; hop: nảy nhẹ (Hiếm)
        IEnumerator Wiggle(Slot s, float dur, float amp, bool hop)
        {
            App.Audio?.Play("card", 0.5f, hop ? 0.9f : 1.05f);
            for (float t = 0; t < dur && !tapped; t += Dt)
            {
                float k = t / dur;
                s.back.localEulerAngles = new Vector3(0, 0, Mathf.Sin(t * 48) * amp * (0.45f + 0.55f * k));
                float y = hop ? Mathf.Abs(Mathf.Sin(t * 11)) * 14 * s.scale * k : 0;
                s.back.anchoredPosition = s.at + new Vector2(0, y);
                yield return null;
            }
            s.back.localEulerAngles = Vector3.zero;
            s.back.anchoredPosition = s.at;
        }

        // tụ sáng: đốm sáng tròn từ quanh thẻ xoáy vào tâm thẻ, nhanh dần, nhỏ dần; viền độ hiếm sáng dần.
        // spin (Huyền thoại): thẻ xoay quanh trục dọc liên tục, nhanh dần, to lên chút, đốm sáng hai đợt, tia nền rực dần.
        // Không spin (Sử thi): thẻ run nhẹ, to dần
        IEnumerator Gather(Slot s, float dur, int n, Color tint, bool spin)
        {
            int used = Mathf.Min(n, p.orbs != null ? p.orbs.Length : 0);
            var a0 = new float[used];
            var r0 = new float[used];
            var d0 = new float[used];
            for (int i = 0; i < used; i++)
            {
                a0[i] = (i + UnityEngine.Random.value * 0.7f) / used * Mathf.PI * 2;
                r0[i] = UnityEngine.Random.Range(300f, 470f) * Mathf.Max(0.8f, s.scale);
                d0[i] = (spin && i % 2 == 1 ? dur * 0.35f : 0) + UnityEngine.Random.value * dur * 0.2f;
                var o = p.orbs[i];
                if (!o) continue;
                var c = i % 3 == 0 ? Color.white : tint;
                o.color = new Color(c.r, c.g, c.b, 0);
                o.gameObject.SetActive(true);
            }
            var raysC = p.rays.color;
            App.Audio?.Play("whoosh", 0.8f, spin ? 0.85f : 1.15f);
            float phase = 0;
            for (float t = 0; t < dur && !tapped; t += Dt)
            {
                float k = t / dur;
                for (int i = 0; i < used; i++)
                {
                    var o = p.orbs[i];
                    if (!o) continue;
                    float q = Mathf.Clamp01((t - d0[i]) / Mathf.Max(0.05f, dur - d0[i]));
                    if (q <= 0)
                    {
                        SetA(o, 0);
                        continue;
                    }
                    float e = q * q;
                    float ang = a0[i] + e * 2.2f;
                    o.rectTransform.anchoredPosition = s.at + new Vector2(Mathf.Cos(ang), Mathf.Sin(ang)) * r0[i] * (1 - e);
                    float sc = Mathf.Lerp(0.7f, 0.25f, e);
                    o.rectTransform.localScale = new Vector3(sc, sc, 1);
                    SetA(o, q < 0.15f ? q / 0.15f : q > 0.92f ? (1 - q) / 0.08f : 1);
                }
                if (spin)
                {
                    phase += Mathf.Lerp(1.6f, 7f, k * k) * Mathf.PI * 2 * Dt; // vòng / giây
                    float lift = 1 + 0.12f * k;
                    s.back.localScale = new Vector3(s.scale * lift * Mathf.Cos(phase), s.scale * lift, 1);
                    p.rays.color = new Color(raysC.r, raysC.g, raysC.b, Mathf.Lerp(raysC.a, 1f, k));
                }
                else
                {
                    float g = 1 + 0.07f * k;
                    s.back.localScale = new Vector3(s.scale * g, s.scale * g, 1);
                    s.back.localEulerAngles = new Vector3(0, 0, (UnityEngine.Random.value - 0.5f) * 3f * k);
                }
                ShowAura(s, 0.8f * k);
                yield return null;
            }
            HideOrbs();
            s.back.localEulerAngles = Vector3.zero;
            p.rays.color = raysC;
        }

        // chớp trắng: tấm trắng phủ thẻ sáng vụt lên, dưới chớp thẻ ngửa ra (không lật), chớp tắt dần cùng chớp nhẹ cả màn; thẻ nảy to rồi về
        IEnumerator FlashReveal(Slot s, float screen)
        {
            var f = p.cardFlash;
            if (f)
            {
                var rt = f.rectTransform;
                rt.anchoredPosition = s.at;
                rt.sizeDelta = CardSize * Mathf.Abs(s.back.localScale.y) * 1.06f;
                rt.localEulerAngles = Vector3.zero;
                f.gameObject.SetActive(true);
            }
            for (float t = 0; t < 0.07f; t += Dt)
            {
                if (f) SetA(f, t / 0.07f);
                yield return null;
            }
            if (f) SetA(f, 1);
            if (p.screenFlash)
            {
                p.screenFlash.gameObject.SetActive(true);
                SetA(p.screenFlash, screen);
            }
            Reveal(s, false, false);
            const float Pop0 = 1.16f, T = 0.3f;
            for (float t = 0; t < T; t += Dt)
            {
                float k = t / T;
                if (f) SetA(f, 1 - k);
                if (p.screenFlash) SetA(p.screenFlash, screen * (1 - k));
                s.face.localScale = Vector3.one * s.scale * Mathf.Lerp(Pop0, 1, 1 - (1 - k) * (1 - k));
                yield return null;
            }
            Hide(f);
            Hide(p.screenFlash);
            s.face.localScale = Vector3.one * s.scale;
        }

        void HideOrbs()
        {
            if (p.orbs == null) return;
            foreach (var o in p.orbs)
                if (o && o.gameObject.activeSelf)
                    o.gameObject.SetActive(false);
        }

        static void SetA(Image img, float a)
        {
            var c = img.color;
            c.a = a;
            img.color = c;
        }

        static void Hide(Image img)
        {
            if (!img) return;
            SetA(img, 0);
            img.gameObject.SetActive(false);
        }

        // ngửa thẻ: ẩn lưng, sinh mặt thẻ (kèm ánh kim Sử thi / Huyền thoại), viền bung, sao bắn, tiếng theo bậc.
        // flip: mặt thẻ bắt đầu dẹt (nửa sau của cú lật); không thì hiện đủ cỡ (dưới chớp trắng)
        void Reveal(Slot s, bool instant, bool flip = true)
        {
            if (s.flipped) return;
            s.flipped = true;
            s.back.gameObject.SetActive(false);
            var ui = UiCard.Create(p.cardLayer, s.card, 1, false, App.Art.Icon(s.card.icon));
            ui.ClickSound = null;
            var rt = (RectTransform)ui.transform;
            rt.anchorMin = rt.anchorMax = rt.pivot = new Vector2(0.5f, 0.5f);
            rt.anchoredPosition = s.at;
            rt.localScale = instant || !flip ? Vector3.one * s.scale : new Vector3(0, s.scale, 1);
            s.face = rt;
            AddFoil(ui);
            ShowAura(s, 1);
            // viền bung chỉ ở Sử thi trở lên (như lá rút trong trận); Hiếm chỉ hiện viền
            if (s.auraImg) s.burst = instant || s.card.rarity < Rarity.Epic ? -1 : 0.001f;
            Burst(s.at, s.scale, s.card.rarity);
            if (!instant)
            {
                App.Audio?.Play(s.card.rarity >= Rarity.Epic ? "prize" : "pick", 1f, 0.9f + 0.05f * (int)s.card.rarity);
                Haptics.Play(s.card.rarity >= Rarity.Epic ? Haptic.OpenGold : s.card.rarity >= Rarity.Rare ? Haptic.OpenSilver : Haptic.OpenWood);
            }
        }

        // viền lửa độ hiếm (Hiếm trở lên) sau thẻ, như DraftDeck.TakeAura
        void ShowAura(Slot s, float alpha)
        {
            int k = (int)s.card.rarity - (int)Rarity.Rare;
            if (k < 0 || !p.auraPrefab || p.auraMats == null || k >= p.auraMats.Length || !p.auraMats[k]) return;
            if (!s.auraImg)
            {
                s.auraImg = Ui.Spawn(p.auraPrefab, p.auraLayer);
                s.auraImg.name = "vien_" + s.card.id;
                s.auraImg.raycastTarget = false;
                s.auraImg.material = p.auraMats[k];
                s.aura = s.auraImg.rectTransform;
                s.aura.anchorMin = s.aura.anchorMax = s.aura.pivot = new Vector2(0.5f, 0.5f);
                s.aura.sizeDelta = DraftDeck.AuraSize;
            }
            var c = s.auraImg.color;
            s.auraImg.color = new Color(c.r, 0, 0, alpha);
        }

        void AddFoil(UiCard ui)
        {
            int k = (int)ui.Card.rarity - (int)Rarity.Epic;
            var art = ui.ArtImage;
            if (!p.foilPrefab || p.foilMats == null || k < 0 || k >= p.foilMats.Length || !p.foilMats[k] || !art || !art.sprite) return;
            var img = Ui.Spawn(p.foilPrefab, art.transform);
            img.name = "anh_kim";
            img.raycastTarget = false;
            img.sprite = art.sprite;
            img.type = art.type;
            img.preserveAspect = art.preserveAspect;
            img.material = p.foilMats[k];
            img.color = Color.white;
            var rt = img.rectTransform;
            rt.anchorMin = Vector2.zero;
            rt.anchorMax = Vector2.one;
            rt.pivot = new Vector2(0.5f, 0.5f);
            rt.offsetMin = rt.offsetMax = Vector2.zero;
            rt.localScale = Vector3.one;
        }

        // sao trắng bắn ra quanh thẻ vừa lật (càng hiếm càng nhiều)
        void Burst(Vector2 at, float scale, Rarity r)
        {
            if (p.stars == null || p.stars.Length == 0) return;
            int n = 4 + (int)r * 2;
            for (int i = 0; i < n; i++)
            {
                var s = p.stars[starNext++ % p.stars.Length];
                if (!s) continue;
                float ang = (i + UnityEngine.Random.value * 0.6f) / n * Mathf.PI * 2;
                var dir = new Vector2(Mathf.Cos(ang), Mathf.Sin(ang));
                StartCoroutine(Star(s, at + dir * 60 * scale, dir * UnityEngine.Random.Range(170f, 300f) * scale, 0.5f + UnityEngine.Random.value * 0.25f));
            }
        }

        static IEnumerator Star(Image s, Vector2 at, Vector2 v, float life)
        {
            var rt = s.rectTransform;
            s.gameObject.SetActive(true);
            for (float t = 0; t < life; t += Dt)
            {
                float k = t / life;
                rt.anchoredPosition = at + v * (1 - (1 - k) * (1 - k));
                float sc = Mathf.Lerp(1.1f, 0.3f, k);
                rt.localScale = new Vector3(sc, sc, 1);
                rt.localEulerAngles = new Vector3(0, 0, k * 140);
                var c = s.color;
                c.a = k < 0.7f ? 1 : 1 - (k - 0.7f) / 0.3f;
                s.color = c;
                yield return null;
            }
            s.gameObject.SetActive(false);
        }

        static IEnumerator Stamp(RectTransform rt)
        {
            var home = rt.anchoredPosition;
            float[] ks = { 0, 6 * F, 10 * F };
            float[] sc = { 1.4f, 0.92f, 1 };
            float[] dy = { 60, 0, 0 };
            for (float t = 0; t < ks[2]; t += Dt)
            {
                int i = t < ks[1] ? 0 : 1;
                float k = (t - ks[i]) / (ks[i + 1] - ks[i]);
                float s = Mathf.Lerp(sc[i], sc[i + 1], k);
                rt.localScale = new Vector3(s, s, 1);
                rt.anchoredPosition = home + new Vector2(0, Mathf.Lerp(dy[i], dy[i + 1], k));
                yield return null;
            }
            rt.localScale = Vector3.one;
            rt.anchoredPosition = home;
        }

        const float F = 1 / 60f;

        static IEnumerator Pop(RectTransform rt)
        {
            if (!rt) yield break;
            for (float t = 0; t < 0.22f; t += Dt)
            {
                float k = t / 0.22f;
                float s = k < 0.6f ? Mathf.Lerp(0.6f, 1.08f, k / 0.6f) : Mathf.Lerp(1.08f, 1, (k - 0.6f) / 0.4f);
                rt.localScale = new Vector3(s, s, 1);
                yield return null;
            }
            rt.localScale = Vector3.one;
        }

        // viền bám thẻ (vị trí, cỡ, góc); pha bung viền chạy 0,5 s sau khi lật
        void LateUpdate()
        {
            float dt = Dt;
            foreach (var s in slots)
            {
                if (!s.aura) continue;
                var tg = s.face ? s.face : s.back;
                if (!tg) continue;
                s.aura.anchoredPosition = tg.anchoredPosition;
                s.aura.localScale = new Vector3(Mathf.Abs(tg.localScale.x), tg.localScale.y, 1);
                s.aura.localRotation = tg.localRotation;
                if (s.burst >= 0)
                {
                    s.burst += dt / 0.5f;
                    if (s.burst >= 1) s.burst = -1;
                }
                var c = s.auraImg.color;
                float r = s.burst >= 0 ? Mathf.Clamp(s.burst, 0.004f, 0.996f) : 0;
                if (Mathf.Abs(c.r - r) > 0.0005f) s.auraImg.color = new Color(r, 0, 0, c.a);
            }
        }
    }
}

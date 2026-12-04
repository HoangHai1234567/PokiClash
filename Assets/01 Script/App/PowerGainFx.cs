// Phản hồi tăng sức mạnh (người dùng 2026-12-04: "upgrade thì tôi không thấy phản hồi gì ngay, không biết tăng bao nhiêu sức mạnh,
// không có hoạt ảnh động"; học Clash of Critters, bản mổ D:\Ripper\ClashOfCritters: Pet/pbui_pet_upgrade_attribute_tips,
// Pet/Upgrade/pbui_upgrade_levelup, PinBall/pbui_pinball_upgrade_notification). Dựng lúc chạy, không cần prefab; thời gian không theo
// timeScale. Gồm:
// - Tips: các dòng chỉ số vừa tăng (icon + "+số", chữ sáng viền mực trên viên tối) hiện lần lượt quanh một điểm rồi trôi lên, theo nhịp
//   anui_pet_upgrade_attribute_tips_in: so le 0,05 s; nền nảy 0 → 1,4 → 0,95 → 1,02 → 1 trong 0,4 s, chữ 0,7 → 1,82 → 0,95 → 1,02 → 1,
//   icon xoay 20° → −5° → 4° → −2° → 0; cả dòng trôi lên đều; cuối đời phồng 1,1 rồi co mất trong 0,12 s. Giữ 1,45 s (bản gốc 0,97 s)
//   để kịp đọc số.
// - Count: chữ số (viên lực chiến) đếm từ số cũ tới số mới (0,7 s, chậm dần), tô xanh lúc đếm; xong thì viên nảy, gạch nhấn và lấp lánh
//   sakuga quanh viên, "+chênh" xanh bật ra trên viên rồi trôi lên (float: false thì chỉ đếm, gọi done).
// - Pop: một dòng hiện ra kiểu thông báo của Critters (anui_pinball_upgrade_notification_in: dẹt (0,5; 0,6) → (1,05; 1) → (1,1; 1) → 1
//   trong 0,17 s).
// - Float: chữ "+x" bật ra rồi trôi lên, co mất.
using System;
using System.Collections.Generic;
using PokiClash.Core;
using PokiClash.UI;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace PokiClash
{
    // một dòng tăng: icon + chữ ("+1.234")
    public struct GainLine
    {
        public Sprite icon;
        public string text;

        public GainLine(Sprite icon, string text)
        {
            this.icon = icon;
            this.text = text;
        }
    }

    public static class PowerGainFx
    {
        public static readonly Color Light = Theme.Hex("#a8ee7c"); // chữ "+" trên nền tối
        public static readonly Color Dark = Theme.GreenD; // chữ đang đếm trên nền giấy
        internal static readonly Color TipBg = new Color(43 / 255f, 33 / 255f, 24 / 255f, 0.9f); // Linear: 0,9 trông như ~0,75

        // "+1.234" (dưới 10.000 ghi đủ), "+12.5k"
        public static string Plus(double v) => "+" + (v < 10000 ? TeamPower.Text((int)Math.Round(v)) : NumFmt.Short(v));

        // các dòng tăng hiện lần lượt từ điểm at (localPosition trong parent, dòng đầu ở đó, dòng sau xuống dưới) rồi trôi lên
        public static void Tips(RectTransform parent, Vector3 at, IList<GainLine> lines, float delay = 0, float gap = 76)
        {
            if (!parent || lines == null || lines.Count == 0) return;
            var root = Node("chi_so_tang", parent);
            root.anchorMin = root.anchorMax = root.pivot = new Vector2(0.5f, 0.5f);
            root.sizeDelta = Vector2.zero;
            root.localPosition = at;
            root.SetAsLastSibling();
            root.gameObject.AddComponent<LayoutElement>().ignoreLayout = true;
            root.gameObject.AddComponent<GainTips>().Go(lines, delay, gap);
        }

        // đếm chữ số từ from tới to; float: xong thì nảy viên (cha của chữ) và bật "+chênh"; done: gọi khi đếm xong
        public static void Count(TextMeshProUGUI text, long from, long to, Func<long, string> fmt, float delay = 0.1f, bool popUp = true,
            Action done = null)
        {
            if (!text) return;
            var c = text.TryGetComponent<GainCount>(out var x) ? x : text.gameObject.AddComponent<GainCount>();
            c.Go(text, from, to, fmt ?? (n => n.ToString()), delay, popUp, done);
        }

        // dòng hiện ra kiểu thông báo (ẩn tới lúc delay)
        public static void Pop(RectTransform rt, float delay)
        {
            if (!rt) return;
            var p = rt.TryGetComponent<GainPop>(out var x) ? x : rt.gameObject.AddComponent<GainPop>();
            p.Go(delay);
        }

        // chữ bật ra trên đỉnh target (cùng cha với target, vẽ trên cùng) rồi trôi lên, co mất
        public static void Float(RectTransform target, string text, Color color, float size = 46)
        {
            if (!target || !target.parent) return;
            var parent = (RectTransform)target.parent;
            var r = target.rect;
            var top = parent.InverseTransformPoint(target.TransformPoint(new Vector3(r.center.x, r.yMax, 0)));
            var root = Node("so_tang", parent);
            root.anchorMin = root.anchorMax = root.pivot = new Vector2(0.5f, 0.5f);
            root.sizeDelta = new Vector2(10, 10);
            root.localPosition = top + new Vector3(0, size * 0.55f, 0);
            root.SetAsLastSibling();
            var le = root.gameObject.AddComponent<LayoutElement>();
            le.ignoreLayout = true;
            var t = Label(root, text, size, color, 0.25f); // viền đã nướng của phông tiêu đề: 0,22 và 0,25
            t.rectTransform.sizeDelta = new Vector2(t.GetPreferredValues(text).x + 20, size * 1.3f);
            root.gameObject.AddComponent<GainFloat>();
        }

        // lấp lánh + gạch nhấn sakuga quanh một ô (lớp sakuga của màn; không có thì thôi)
        public static void Sparkle(Component owner, RectTransform rt, int kira = 3)
        {
            var fx = SakugaFx.For(owner);
            if (!fx || !fx.isActiveAndEnabled || !rt) return;
            fx.Ticks(fx.At(rt, 1.02f, 0.95f), 3, 14, 9, 0.7f, 0.4f);
            fx.Ticks(fx.At(rt, -0.02f, 0.95f), 3, 14, 9, Mathf.PI - 0.7f, 0.4f);
            for (int i = 0; i < kira; i++)
            {
                float fx0 = UnityEngine.Random.Range(-0.1f, 1.1f), fy0 = UnityEngine.Random.Range(0.6f, 1.25f);
                var p = fx.At(rt, fx0, fy0);
                float wait = i * 0.07f;
                fx.Later(wait, () => fx.Kira(p, UnityEngine.Random.Range(7f, 11f), 0.55f));
            }
        }

        // ---------- dựng ----------

        internal static RectTransform Node(string name, Transform parent)
        {
            var go = new GameObject(name, typeof(RectTransform));
            go.layer = parent.gameObject.layer;
            var rt = (RectTransform)go.transform;
            rt.SetParent(parent, false);
            return rt;
        }

        internal static TextMeshProUGUI Label(Transform parent, string s, float size, Color color, float outline)
        {
            var rt = Node("chu", parent);
            rt.anchorMin = rt.anchorMax = rt.pivot = new Vector2(0.5f, 0.5f);
            var t = rt.gameObject.AddComponent<TextMeshProUGUI>();
            t.font = Theme.Title;
            var m = outline > 0 ? Theme.Outlined(Theme.Title, outline) : null;
            if (m) t.fontSharedMaterial = m;
            t.fontSize = size;
            t.color = color;
            t.alignment = TextAlignmentOptions.Center;
            t.textWrappingMode = TextWrappingModes.NoWrap;
            t.overflowMode = TextOverflowModes.Overflow;
            t.raycastTarget = false;
            t.text = s;
            return t;
        }

        internal static Image Pic(Transform parent, string name, Sprite s, Color color)
        {
            var rt = Node(name, parent);
            rt.anchorMin = rt.anchorMax = rt.pivot = new Vector2(0.5f, 0.5f);
            var img = rt.gameObject.AddComponent<Image>();
            Theme.SetSprite(img, s);
            img.color = color;
            img.raycastTarget = false;
            img.preserveAspect = true;
            return img;
        }

        // nội suy theo khoá (ts tăng dần), mượt giữa hai khoá như đường cong clip gốc
        internal static float Key(float t, float[] ts, float[] vs)
        {
            if (t <= ts[0]) return vs[0];
            for (int i = 1; i < ts.Length; i++)
                if (t < ts[i])
                {
                    float u = (t - ts[i - 1]) / (ts[i] - ts[i - 1]);
                    u = u * u * (3 - 2 * u);
                    return Mathf.LerpUnclamped(vs[i - 1], vs[i], u);
                }
            return vs[vs.Length - 1];
        }

        internal static float Dt => Mathf.Min(0.05f, Time.unscaledDeltaTime);

        // ---------- các dòng chỉ số tăng ----------

        sealed class GainTips : MonoBehaviour
        {
            const float Stagger = 0.05f, Hold = 1.45f, OutLen = 0.12f, Rise = 100, RowH = 64, IconS = 50, PadL = 14, PadR = 22, Gap = 8, Font = 44;
            static readonly float[] BgT = { 0, 0.017f, 0.117f, 0.217f, 0.317f, 0.4f }, BgV = { 0, 0.7f, 1.4f, 0.95f, 1.02f, 1 };
            static readonly float[] TxT = { 0, 0.1f, 0.2f, 0.3f, 0.383f }, TxV = { 0.7f, 1.817f, 0.95f, 1.02f, 1 };
            static readonly float[] IrT = { 0.05f, 0.15f, 0.25f, 0.35f, 0.433f }, IrV = { 20, -5, 4, -2, 0 };
            static readonly float[] IsT = { 0, 0.017f, 0.133f, 0.233f, 0.333f, 0.417f }, IsV = { 0, 0.5f, 1.1f, 0.95f, 1.025f, 1 };
            static readonly float[] OutT = { 0, 0.033f, 0.1f, 0.12f }, OutV = { 1, 1.1f, 0.7f, 0 };

            sealed class Row
            {
                public RectTransform rt, bg, icon, text;
                public Image bgImg;
                public TextMeshProUGUI label;
                public float y0;
            }

            readonly List<Row> rows = new List<Row>();
            float t, delay, end;

            public void Go(IList<GainLine> lines, float d, float gap)
            {
                delay = d;
                var rt = (RectTransform)transform;
                for (int i = 0; i < lines.Count; i++)
                {
                    var row = new Row { rt = Node("dong_" + i, rt), y0 = -i * gap };
                    row.rt.anchorMin = row.rt.anchorMax = row.rt.pivot = new Vector2(0.5f, 0.5f);
                    row.label = Label(row.rt, lines[i].text, Font, Theme.CardFill, 0.22f);
                    float tw = row.label.GetPreferredValues(lines[i].text).x;
                    bool hasIcon = lines[i].icon;
                    float w = PadL + (hasIcon ? IconS + Gap : 0) + tw + PadR;
                    row.rt.sizeDelta = new Vector2(w, RowH);
                    row.bgImg = Pic(row.rt, "nen", Sketch.Pill, TipBg);
                    row.bgImg.type = Image.Type.Sliced;
                    row.bgImg.preserveAspect = false;
                    row.bg = row.bgImg.rectTransform;
                    row.bg.sizeDelta = new Vector2(w, RowH);
                    row.bg.SetAsFirstSibling();
                    float x = -w / 2 + PadL;
                    if (hasIcon)
                    {
                        var ic = Pic(row.rt, "icon", lines[i].icon, Color.white);
                        row.icon = ic.rectTransform;
                        row.icon.sizeDelta = new Vector2(IconS, IconS);
                        row.icon.anchoredPosition = new Vector2(x + IconS / 2, 0);
                        x += IconS + Gap;
                    }
                    row.text = row.label.rectTransform;
                    row.text.sizeDelta = new Vector2(tw + 8, RowH);
                    row.text.anchoredPosition = new Vector2(x + tw / 2, 2);
                    rows.Add(row);
                }
                end = d + (lines.Count - 1) * Stagger + Hold + OutLen + 0.05f;
                Step(0);
            }

            void Update() => Step(Dt);

            void Step(float dt)
            {
                t += dt;
                for (int i = 0; i < rows.Count; i++)
                {
                    var r = rows[i];
                    float lt = t - delay - i * Stagger;
                    bool on = lt >= 0;
                    if (r.rt.gameObject.activeSelf != on) r.rt.gameObject.SetActive(on);
                    if (!on) continue;
                    float o = lt - Hold, all = o >= 0 ? Key(o, OutT, OutV) : 1;
                    r.rt.anchoredPosition = new Vector2(0, r.y0 + Rise * Mathf.Clamp01(lt / (Hold + OutLen)));
                    r.rt.localScale = new Vector3(all, all, 1);
                    float b = Key(lt, BgT, BgV);
                    r.bg.localScale = new Vector3(b, b, 1);
                    var c = TipBg;
                    c.a *= Mathf.Clamp01(lt / 0.05f) * (o >= 0 ? 1 - Mathf.Clamp01(o / 0.033f) : 1);
                    r.bgImg.color = c;
                    float s = Key(lt, TxT, TxV);
                    r.text.localScale = new Vector3(s, s, 1);
                    r.label.alpha = lt >= 0.017f ? 1 : 0;
                    if (r.icon)
                    {
                        float k = Key(lt, IsT, IsV);
                        r.icon.localScale = new Vector3(k, k, 1);
                        r.icon.localEulerAngles = new Vector3(0, 0, Key(lt, IrT, IrV));
                    }
                }
                if (t >= end) Destroy(gameObject);
            }
        }

        // ---------- đếm số ----------

        sealed class GainCount : MonoBehaviour
        {
            const float Len = 0.7f;
            TextMeshProUGUI text;
            Func<long, string> fmt;
            long from, to, shown;
            float t = -1, wait;
            bool popUp, hasBase;
            Color baseColor;
            Action done;

            public void Go(TextMeshProUGUI tx, long a, long b, Func<long, string> f, float d, bool pop, Action onDone)
            {
                if (t >= 0) a = shown; // đang đếm dở: chạy tiếp từ số đang hiện
                text = tx;
                fmt = f;
                if (!hasBase)
                {
                    baseColor = tx.color;
                    hasBase = true;
                }
                from = shown = a;
                to = b;
                wait = d;
                t = 0;
                popUp = pop;
                done = onDone;
                text.text = fmt(a);
                text.color = Dark;
            }

            void Update()
            {
                if (t < 0) return;
                float dt = Dt;
                if (wait > 0)
                {
                    wait -= dt;
                    return;
                }
                t += dt;
                float k = Mathf.Min(1, t / Len);
                shown = (long)Math.Round(from + (to - from) * (1 - Math.Pow(1 - k, 3)));
                text.text = fmt(shown);
                if (k < 1) return;
                t = -1;
                text.color = baseColor;
                if (popUp)
                {
                    var chip = transform.parent as RectTransform;
                    if (!chip || chip.GetComponent<LayoutGroup>() == null) chip = (RectTransform)transform;
                    UiMotion.Of(chip).Punch(1.6f);
                    if (to > from) Float(chip, Plus(to - from), Light);
                    Sparkle(this, chip);
                }
                var d = done;
                done = null;
                d?.Invoke();
            }

            void OnDisable()
            {
                // tắt giữa chừng: hiện thẳng số cuối
                if (t < 0 || !text) return;
                t = -1;
                text.text = fmt(to);
                text.color = baseColor;
                done = null;
            }
        }

        // ---------- dòng hiện ra kiểu thông báo ----------

        sealed class GainPop : MonoBehaviour
        {
            static readonly float[] T = { 0, 0.067f, 0.1f, 0.167f }, X = { 0.5f, 1.05f, 1.1f, 1 }, Y = { 0.6f, 1, 1, 1 };
            float t = -1, wait;

            public void Go(float d)
            {
                wait = d;
                t = 0;
                transform.localScale = new Vector3(0, 0, 1);
            }

            void Update()
            {
                if (t < 0) return;
                float dt = Dt;
                if (wait > 0)
                {
                    wait -= dt;
                    return;
                }
                t += dt;
                transform.localScale = new Vector3(Key(t, T, X), Key(t, T, Y), 1);
                if (t >= T[T.Length - 1]) t = -1;
            }

            void OnDisable()
            {
                if (t < 0) return;
                t = -1;
                transform.localScale = Vector3.one;
            }
        }

        // ---------- chữ bật ra trôi lên ----------

        sealed class GainFloat : MonoBehaviour
        {
            const float Life = 1.35f, Rise = 70;
            static readonly float[] ST = { 0, 0.1f, 0.2f, 0.3f, 1.15f, 1.2f, 1.35f }, SV = { 0, 1.35f, 0.92f, 1, 1, 1.1f, 0 };
            float t;
            Vector3 p0;

            void Start() => p0 = transform.localPosition;

            void Update()
            {
                t += Dt;
                float s = Key(t, ST, SV);
                transform.localScale = new Vector3(s, s, 1);
                transform.localPosition = p0 + new Vector3(0, Rise * (1 - Mathf.Pow(1 - Mathf.Clamp01(t / Life), 2)), 0);
                if (t >= Life) Destroy(gameObject);
            }
        }
    }
}

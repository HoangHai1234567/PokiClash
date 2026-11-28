// Nền cầu tàu sau máy bi theo giờ (bản 4 "hải trình"). Lượt 2 (người dùng 2026-11-28: "gen lại back 3 phần, làm shader nước cho đẹp,
// ... làm mặt trời lên xuống các thứ nữa theo giờ"): nền là 3 lớp dải ngang con của ảnh khung ban_go (căng theo khung 2:3), mỗi lớp
// một bản ngày và các bản chồng lên hiện dần theo giờ thật (DayCycle.Hour; ép giờ thử bằng menu Thử/Đảo và sảnh/Giờ trong game):
//   trời: sáng (đáy) + chiều tà (độ đục = độ hoàng hôn, cả bình minh) + đêm (độ đục = độ đêm);
//   biển (shader PokiClash/UIPierSea): ngày + đêm, chiều tà nhuộm ấm;
//   cầu tàu: ngày + đêm, chiều tà nhuộm ấm.
// Mặt trời, trăng, mây, chim, sao... ở MachinePier. Hai đèn lồng treo hai bên bảng số sáng khi trời đủ tối (đêm + hoàng hôn), quầng
// ấm cộng sáng lập loè nhẹ (dựng sau khi bàn máy Bind), đèn đung đưa quanh móc.
// Gắn và nối bằng menu PokiClash/Prefab/Máy bi/bố cục bản 2 (MachineV2Menu); ảnh cắt bằng ArtGen/Pachinko/v4/cat_lop.py.
using UnityEngine;
using UnityEngine.UI;

namespace PokiClash
{
    public sealed class MachineDayBg : MonoBehaviour
    {
        public Image skyDay, skyDusk, skyNight, seaDay, seaNight, pierDay, pierNight;
        public Image[] lanterns;
        public Sprite lanternOff, lanternOn;

        const float GlowSize = 2.6f, GlowAlpha = 0.5f; // quầng: bề ngang theo bề ngang đèn; độ đục (không gian linear: thấp đã sáng)
        const float SwayDeg = 2.4f; // đèn lồng đung đưa (độ)
        const float LitOn = 0.4f, LitOff = 0.3f; // đèn lồng bật / tắt theo độ tối (có trễ cho khỏi nháy ở ngưỡng)
        static readonly Color DuskSea = new Color(1f, 0.9f, 0.82f), DuskPier = new Color(1f, 0.85f, 0.74f);

        // độ đêm, độ hoàng hôn (đã trừ phần đêm) của giờ h. Riêng cảnh này đêm buông muộn hơn đồng hồ chung DayCycle.Night (17h30 → 20h)
        // để trời cam còn rõ quanh lúc mặt trời lặn 18h25 (ghép thử ArtGen/Pachinko/v4/xem_lop.py): đêm 18h30 → 20h, sáng dần 4h40 → 6h;
        // hoàng hôn đậm nhất 5h55 và 18h10
        static float Ramp(float x, float a, float b) => Mathf.SmoothStep(0, 1, Mathf.InverseLerp(a, b, x));
        public static float NightW(float h) => h < 12 ? 1 - Ramp(h, 4.65f, 6.0f) : Ramp(h, 18.5f, 20f);
        public static float DuskW(float h)
        {
            float Bell(float c, float w) => Mathf.Exp(-(h - c) * (h - c) / (2 * w * w));
            return Mathf.Max(Bell(5.92f, 0.7f), Bell(18.17f, 0.8f)) * (1 - NightW(h));
        }

        // pha rời cho các trò của MachinePier (hải âu ngủ...): 0 ngày, 1 chiều tà / bình minh, 2 đêm
        public static int Phase(float h) => NightW(h) > 0.55f ? 2 : DuskW(h) > 0.5f ? 1 : 0;

        bool lit;
        Image[] glows;

        void OnEnable()
        {
            lit = false;
            Apply(true);
        }

        void Update() => Apply(false);

        static void A(Image img, float a)
        {
            if (!img) return;
            bool on = a > 0.003f;
            if (img.enabled != on) img.enabled = on;
            if (!on) return;
            var c = img.color;
            c.a = Mathf.Clamp01(a);
            img.color = c;
        }

        static void Tint(Image img, Color c)
        {
            if (img) img.color = new Color(c.r, c.g, c.b, img.color.a);
        }

        void Apply(bool first)
        {
            float h = DayCycle.Hour, n = NightW(h), d = DuskW(h);
            A(skyDusk, d);
            A(skyNight, n);
            A(seaNight, n);
            A(pierNight, n);
            Tint(seaDay, Color.Lerp(Color.white, DuskSea, d));
            Tint(pierDay, Color.Lerp(Color.white, DuskPier, d));

            float dark = n + d * 0.8f;
            bool want = lit ? dark > LitOff : dark > LitOn;
            if (first || want != lit)
            {
                lit = want;
                SetLanterns(lit);
            }
            float t = Time.unscaledTime;
            if (lanterns != null)
                for (int i = 0; i < lanterns.Length; i++)
                    if (lanterns[i]) lanterns[i].rectTransform.localEulerAngles = new Vector3(0, 0, SwayDeg * Mathf.Sin(t * 1.8f + i * 1.3f));
            // bộ prefab ánh sáng (MachineGlow.Prefabs) chỉ có sau khi bàn máy Bind: mở màn lúc tối thì quầng dựng trễ ở đây
            if (lit && glows == null && MachineGlow.Prefabs.image) SetLanterns(true);
            if (glows != null && lit)
                for (int i = 0; i < glows.Length; i++)
                {
                    if (!glows[i]) continue;
                    float f = 0.9f + 0.06f * Mathf.Sin(t * 5.3f + i * 1.7f) + 0.04f * Mathf.Sin(t * 11.1f + i * 0.6f);
                    glows[i].color = new Color(1f, 0.78f, 0.42f, GlowAlpha * f * Mathf.Clamp01(dark * 1.4f));
                }
        }

        void SetLanterns(bool on)
        {
            if (lanterns == null) return;
            if (on && glows == null) MakeGlows();
            for (int i = 0; i < lanterns.Length; i++)
            {
                var l = lanterns[i];
                if (!l) continue;
                var s = on ? lanternOn : lanternOff;
                if (s) l.sprite = s;
                if (glows != null && i < glows.Length && glows[i]) glows[i].gameObject.SetActive(on);
            }
        }

        // quầng ấm sau mỗi đèn (cộng sáng như đèn máy, ảnh fx2_quang), tâm ở giữa lồng kính
        void MakeGlows()
        {
            if (!MachineGlow.Prefabs.image) return; // chưa Bind: Update thử lại
            glows = new Image[lanterns.Length];
            for (int i = 0; i < lanterns.Length; i++)
            {
                var l = lanterns[i];
                if (!l) continue;
                var g = MachineGlow.Make("quang_den", l.transform.parent, "fx2_quang", new Color(1f, 0.78f, 0.42f, GlowAlpha));
                if (!g) continue;
                var lr = l.rectTransform;
                var gr = g.rectTransform;
                gr.anchorMin = gr.anchorMax = lr.anchorMin;
                gr.pivot = new Vector2(0.5f, 0.5f);
                float w = lr.rect.width * GlowSize;
                gr.sizeDelta = new Vector2(w, w);
                // tâm lồng kính: 55 % chiều cao đèn tính từ đỉnh
                var top = lr.anchoredPosition + new Vector2((0.5f - lr.pivot.x) * lr.rect.width, (1 - lr.pivot.y) * lr.rect.height);
                gr.anchoredPosition = top + new Vector2(0, -0.55f * lr.rect.height);
                g.transform.SetSiblingIndex(l.transform.GetSiblingIndex());
                glows[i] = g;
            }
        }
    }
}

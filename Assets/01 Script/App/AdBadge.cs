// Huy hiệu TV ở góc phải trên của nút xem quảng cáo thưởng (người dùng dặn 2026-12-02: "bất kì button nào xem ad reward bạn phải để
// icon xem ad ở góc phải để người chơi hiểu"). Ads.Mark gắn lúc chạy (Ads.Bind tự gọi), không cần dựng lại prefab: đĩa giấy viền mực
// (Sketch.Round) + hình TV, nghiêng nhẹ, nhô ra ngoài góc nút như tem dán. Cỡ theo chiều cao nút, tự đặt lại khi nút đổi cỡ.
// Không nhận chạm (phần nhô ra ngoài nút không bấm được), không bóng (luật UI).
using PokiClash.UI;
using UnityEngine;
using UnityEngine.UI;

namespace PokiClash
{
    public sealed class AdBadge : MonoBehaviour
    {
        public const string Name = "qc_goc";
        // cỡ = chiều cao nút × K, kẹp [Min, Max]; tâm lùi vào trong góc InsetX / InsetY phần cỡ, phần còn lại nhô ra ngoài nút
        const float K = 0.5f, Min = 34, Max = 64, InsetX = 0.3f, InsetY = 0.25f, Tilt = -10, IconK = 0.72f;

        RectTransform rt, owner;
        float lastH = -1;

        public static AdBadge Make(RectTransform button)
        {
            var go = new GameObject(Name, typeof(RectTransform));
            go.layer = button.gameObject.layer;
            var rt = (RectTransform)go.transform;
            rt.SetParent(button, false);
            rt.anchorMin = rt.anchorMax = Vector2.one;
            rt.pivot = new Vector2(0.5f, 0.5f);
            rt.localEulerAngles = new Vector3(0, 0, Tilt);
            go.AddComponent<LayoutElement>().ignoreLayout = true;
            var disc = Sketch.Round;
            if (disc)
            {
                var bg = go.AddComponent<Image>();
                Theme.SetSprite(bg, disc);
                bg.color = Theme.CardFill;
                bg.raycastTarget = false;
            }
            var icon = new GameObject("hinh_tv", typeof(RectTransform)).AddComponent<Image>();
            icon.gameObject.layer = go.layer;
            icon.rectTransform.SetParent(rt, false);
            icon.rectTransform.anchorMin = new Vector2(0.5f - IconK * 0.5f, 0.5f - IconK * 0.5f);
            icon.rectTransform.anchorMax = new Vector2(0.5f + IconK * 0.5f, 0.5f + IconK * 0.5f);
            icon.rectTransform.offsetMin = icon.rectTransform.offsetMax = Vector2.zero;
            Theme.SetSprite(icon, App.Art ? App.Art.Icon("tv") : null);
            icon.preserveAspect = true;
            icon.raycastTarget = false;
            var b = go.AddComponent<AdBadge>();
            b.rt = rt;
            b.owner = button;
            b.Fit();
            return b;
        }

        void LateUpdate()
        {
            if (owner && Mathf.Abs(owner.rect.height - lastH) > 0.5f) Fit();
        }

        void Fit()
        {
            if (!owner) return;
            lastH = owner.rect.height;
            float s = Mathf.Clamp(lastH * K, Min, Max);
            rt.sizeDelta = new Vector2(s, s);
            rt.anchoredPosition = new Vector2(-s * InsetX, -s * InsetY);
        }
    }
}

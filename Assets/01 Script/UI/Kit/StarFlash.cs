// Sao lóe: thỉnh thoảng (4–8 giây, mỗi hàng lệch nhịp) một vệt sáng chạy qua các sao đã có của hàng sao: từng sao lần lượt trắng lên và
// nảy nhẹ rồi trở lại (người dùng 2026-11-30, thẻ màn Tướng: "sao ... sáng hơn, thi thoảng có flash qua"). Sao trống (alpha < 0,95,
// UiStars.SetEmpty) không lóe. Gắn lúc chạy (HeroTile), không cần prefab. Đổi màu / cỡ tạm, trả lại đúng như cũ khi xong hay khi tắt.
using System.Collections;
using UnityEngine;
using UnityEngine.UI;

namespace PokiClash.UI
{
    public sealed class StarFlash : MonoBehaviour
    {
        const float Step = 0.07f, Dur = 0.3f, White = 0.85f, Pop = 0.22f;

        Image[] stars;
        Color[] keep;
        float next;
        Coroutine run;

        // gọi SAU khi hàng sao đã tô màu mới: dừng lượt lóe dở, trả cỡ, KHÔNG trả màu cũ (màu mới đã đặt)
        public void Bind(Image[] images)
        {
            Restore(false);
            stars = images;
            next = Time.unscaledTime + Random.Range(1f, 5f);
        }

        void OnEnable() => next = Time.unscaledTime + Random.Range(1f, 5f);

        void OnDisable() => Restore(true);

        void Update()
        {
            if (stars == null || run != null || Time.unscaledTime < next) return;
            next = Time.unscaledTime + Random.Range(4f, 8f);
            run = StartCoroutine(Flash());
        }

        IEnumerator Flash()
        {
            keep = new Color[stars.Length];
            for (int i = 0; i < stars.Length; i++) keep[i] = stars[i] ? stars[i].color : Color.clear;
            float end = stars.Length * Step + Dur, t0 = Time.unscaledTime;
            while (Time.unscaledTime - t0 < end)
            {
                float e = Time.unscaledTime - t0;
                for (int i = 0; i < stars.Length; i++)
                {
                    var s = stars[i];
                    if (!s || !s.gameObject.activeInHierarchy || keep[i].a < 0.95f) continue;
                    float u = Mathf.Clamp01((e - i * Step) / Dur);
                    float k = Mathf.Sin(u * Mathf.PI);
                    s.color = Color.Lerp(keep[i], Color.white, k * White);
                    s.rectTransform.localScale = Vector3.one * (1 + k * Pop);
                }
                yield return null;
            }
            run = null;
            Restore(true);
        }

        void Restore(bool colors)
        {
            if (run != null) StopCoroutine(run);
            run = null;
            if (stars == null) return;
            for (int i = 0; i < stars.Length; i++)
            {
                if (!stars[i]) continue;
                if (colors && keep != null && i < keep.Length && keep[i].a > 0) stars[i].color = keep[i];
                stars[i].rectTransform.localScale = Vector3.one;
            }
            keep = null;
        }
    }
}

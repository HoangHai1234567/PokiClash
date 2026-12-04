// Thanh cuộn mảnh + mũi tên gợi ý cho danh sách cuộn (người dùng 2026-12-05: "tất cả các tab có scroll thêm thanh scroll trắng mờ, bo tròn
// 2 đầu, nhỏ thôi ở bên phải, vuốt thì hiện, dừng thì biến mất"; mở popup không biết còn nội dung bên dưới). Gắn trên GameObject có
// ScrollRect; hai hình con thanh_cuon, mui_ten_cuon đặt sẵn trong prefab bằng menu "PokiClash/Prefab/Thanh cuộn cho mọi danh sách"
// (Editor/ScrollCueMenu.cs, chạy lại được). Bản đồ kéo (đảo hệ, Nhà, trang trại) không gắn.
// - Thanh: viên thuốc trắng mờ viền nâu mảnh (Kit/ui_cuon_thanh, 9 mảnh; viền để còn thấy trên nền giấy), sát mép phải khung nhìn
//   (danh sách ngang: mép dưới), dài theo tỉ lệ khung / nội dung. Hiện khi nội dung chạy (vuốt, quán tính, code cuộn), dừng `hold` giây
//   thì mờ đi. Kéo quá đầu thì thanh co lại như iOS.
// - Lúc mở (bật màn / hộp) hay nội dung đổi dài (đổi tab), chờ `openDelay` cho hộp bung xong: còn nội dung phía dưới thì thanh hiện sẵn
//   `openShow` giây rồi mờ, và mũi tên chữ V nhỏ nhún ở mép dưới (ngang: mép phải). Mũi tên tắt khi người chơi vuốt hoặc đã tới đáy, mở lại
//   thì hiện lại.
// Chỉ đặt vị trí, cỡ, độ mờ (CanvasRenderer.SetAlpha, không dựng lại lưới); không sinh gì lúc chạy. Hình không nhận chạm.
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace PokiClash.UI
{
    [DisallowMultipleComponent]
    public sealed class ScrollCue : MonoBehaviour, IBeginDragHandler, IScrollHandler
    {
        [SerializeField] ScrollRect scroll;
        [Tooltip("Viên thuốc (Image Sliced, neo giữa, gốc giữa)")]
        [SerializeField] Image thumb;
        [Tooltip("Mũi tên gợi ý còn nội dung (bỏ trống thì không có)")]
        [SerializeField] Image arrow;

        [Header("Thanh")]
        [Tooltip("Bề ngang thanh (đơn vị UI)")]
        [SerializeField] float thickness = 10f;
        [Tooltip("Cách mép phải khung nhìn (ngang: mép dưới)")]
        [SerializeField] float edge = 8f;
        [Tooltip("Chừa ở đầu trên (ngang: đầu trái) của rãnh")]
        [SerializeField] float padStart = 12f;
        [Tooltip("Chừa ở đầu dưới (ngang: đầu phải); tăng nếu khung nhìn chui dưới thanh đáy")]
        [SerializeField] float padEnd = 12f;
        [SerializeField] float minLength = 60f;
        [SerializeField, Range(0f, 1f)] float alpha = 0.65f;
        [Tooltip("Giây còn hiện sau khi nội dung dừng")]
        [SerializeField] float hold = 0.6f;
        [SerializeField] float fadeIn = 0.1f;
        [SerializeField] float fadeOut = 0.35f;

        [Header("Lúc mở")]
        [Tooltip("Chờ hộp bung, danh sách dựng xong (giây, tính từ lần cuối nội dung đổi dài)")]
        [SerializeField] float openDelay = 0.3f;
        [Tooltip("Thanh hiện sẵn bao lâu khi còn nội dung phía dưới")]
        [SerializeField] float openShow = 1.5f;

        [Header("Mũi tên")]
        [Tooltip("Tâm mũi tên cách mép dưới khung nhìn (ngang: mép phải)")]
        [SerializeField] float arrowInset = 30f;
        [Tooltip("Biên độ nhún (đơn vị UI)")]
        [SerializeField] float arrowBob = 7f;
        [SerializeField] float arrowPeriod = 1.1f;
        [SerializeField, Range(0f, 1f)] float arrowAlpha = 0.9f;
        [Tooltip("Còn ít hơn chừng này phía dưới thì coi như tới đáy")]
        [SerializeField] float endSlack = 24f;

        static readonly Vector3[] C = new Vector3[4];
        float a, arrowA, setA = -1f, setArrowA = -1f;
        float showUntil = -1f, flashAt = -1f, lastLen = -1f;
        Vector2 lastPos;
        bool hint;

        void Reset() => scroll = GetComponent<ScrollRect>();

        void OnEnable()
        {
            a = arrowA = 0f;
            showUntil = flashAt = lastLen = -1f;
            hint = true;
            if (scroll && scroll.content) lastPos = scroll.content.anchoredPosition;
            Apply(thumb, 0f, ref setA, true);
            Apply(arrow, 0f, ref setArrowA, true);
        }

        public void OnBeginDrag(PointerEventData e) => hint = false;
        public void OnScroll(PointerEventData e) => hint = false;

        void LateUpdate()
        {
            if (!scroll || !scroll.content || !thumb) return;
            bool vert = scroll.vertical || !scroll.horizontal;
            var view = scroll.viewport ? scroll.viewport : (RectTransform)scroll.transform;
            var content = scroll.content;
            float now = Time.unscaledTime, dt = Time.unscaledDeltaTime;

            // nội dung đo trong không gian khung nhìn
            content.GetWorldCorners(C);
            Vector3 lo = view.InverseTransformPoint(C[0]), hi = view.InverseTransformPoint(C[2]);
            var vr = view.rect;
            float cMin = vert ? lo.y : lo.x, cMax = vert ? hi.y : hi.x;
            float vMin = vert ? vr.yMin : vr.xMin, vMax = vert ? vr.yMax : vr.xMax;
            float cLen = cMax - cMin, vLen = vMax - vMin, range = cLen - vLen;
            bool over = range > 8f && vLen > 1f;
            // đã qua (dọc: khuất phía trên; ngang: khuất bên trái) và còn lại (dọc: phía dưới; ngang: bên phải); âm khi kéo quá đầu
            float passed = vert ? cMax - vMax : vMin - cMin;
            float remain = vert ? vMin - cMin : cMax - vMax;

            var pos = content.anchoredPosition;
            bool moved = (pos - lastPos).sqrMagnitude > 0.25f;
            lastPos = pos;
            if (Mathf.Abs(cLen - lastLen) > 1f)
            {
                if (lastLen >= 0f) hint = true; // đổi tab, nạp lại danh sách: gợi ý lại
                lastLen = cLen;
                flashAt = now + openDelay;
            }
            if (moved && over) showUntil = Mathf.Max(showUntil, now + hold);
            if (flashAt >= 0f && now >= flashAt)
            {
                flashAt = -1f;
                if (over && remain > endSlack) showUntil = Mathf.Max(showUntil, now + openShow);
            }
            if (over && flashAt < 0f && remain <= endSlack) hint = false;

            bool showT = over && now < showUntil;
            a = Mathf.MoveTowards(a, showT ? 1f : 0f, dt / Mathf.Max(0.01f, showT ? fadeIn : fadeOut));
            bool showA = arrow && hint && over && flashAt < 0f && remain > endSlack;
            arrowA = Mathf.MoveTowards(arrowA, showA ? 1f : 0f, dt / (showA ? 0.25f : 0.2f));

            if (a > 0f || arrowA > 0f)
            {
                var parent = (RectTransform)thumb.rectTransform.parent;
                view.GetWorldCorners(C);
                Vector3 p0 = parent.InverseTransformPoint(C[0]), p2 = parent.InverseTransformPoint(C[2]);
                if (a > 0f) PlaceThumb(vert, p0, p2, cLen, vLen, range, passed, remain);
                if (arrowA > 0f && arrow) PlaceArrow(vert, p0, p2, now);
            }
            Apply(thumb, a * alpha, ref setA, false);
            Apply(arrow, arrowA * arrowAlpha, ref setArrowA, false);
        }

        void PlaceThumb(bool vert, Vector3 p0, Vector3 p2, float cLen, float vLen, float range, float passed, float remain)
        {
            float track = (vert ? p2.y - p0.y : p2.x - p0.x) - padStart - padEnd;
            if (track <= thickness) return;
            float len = Mathf.Max(minLength, track * vLen / cLen);
            float overshoot = Mathf.Max(0f, -passed) + Mathf.Max(0f, -remain);
            len = Mathf.Clamp(len - overshoot * track / vLen, thickness * 1.5f, track);
            float along = (track - len) * Mathf.Clamp01(passed / range);
            var rt = thumb.rectTransform;
            rt.sizeDelta = vert ? new Vector2(thickness, len) : new Vector2(len, thickness);
            rt.localPosition = vert
                ? new Vector3(p2.x - edge - thickness * 0.5f, p2.y - padStart - along - len * 0.5f, 0f)
                : new Vector3(p0.x + padStart + along + len * 0.5f, p0.y + edge + thickness * 0.5f, 0f);
        }

        void PlaceArrow(bool vert, Vector3 p0, Vector3 p2, float now)
        {
            // nhún về phía còn nội dung: 0 → arrowBob → 0, êm
            float off = (0.5f - 0.5f * Mathf.Cos(now * Mathf.PI * 2f / Mathf.Max(0.1f, arrowPeriod))) * arrowBob;
            arrow.rectTransform.localPosition = vert
                ? new Vector3((p0.x + p2.x) * 0.5f, p0.y + arrowInset - off, 0f)
                : new Vector3(p2.x - arrowInset + off, (p0.y + p2.y) * 0.5f, 0f);
        }

        static void Apply(Graphic g, float value, ref float last, bool force)
        {
            if (!g || (!force && Mathf.Abs(value - last) < 0.002f)) return;
            last = value;
            // tắt hẳn lúc ẩn cho khỏi tốn lượt vẽ; bật lại trước rồi mới đặt độ mờ
            bool on = value > 0.001f;
            if (g.enabled != on) g.enabled = on;
            g.canvasRenderer.SetAlpha(value);
        }
    }
}

// Thanh trượt sakuga, y như <sakuga-slider> của repo sakuga-vfx: số nằm trong bong bóng nghiêng theo cú kéo; núm giãn dài theo tốc độ
// và trễ theo lò xo (420, 30); kéo nhanh thì dãy mây cuộn lên sau núm kèm vạch tốc độ, mảnh pha lê và WHOOSH!; thả tay khi đang nhanh
// thì lưỡi chém bay tiếp về trước, sao va chạm, mảnh, nêm, rồi hai cụm bụi và cung rung ở lại phía sau. Chạm đầu / cuối thì văng mảnh.
// Số đo theo CSS repo × K (hộp 230 × 46, rãnh cao 14 cách đỉnh 16, núm 28, viền 3,2). Giá trị 0..1 theo bước Step.
// Chạm (không kéo) thì nhảy tới chỗ chạm; kéo dọc thì nhường cho ScrollRect cha (Sổ tay cuộn dọc).
// OnInput: mỗi lần giá trị đổi lúc kéo; OnChange: lúc thả / chạm; OnStep: mỗi khi qua một nấc 10 % (tiếng tách thử âm lượng).
// Prefab Kit/SakugaThanhTruot (menu "PokiClash/Prefab/Giao diện chung/Sakuga: lớp hiệu ứng, công tắc, thanh trượt + Sổ tay").
using System;
using TMPro;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;
using Random = UnityEngine.Random;

namespace PokiClash.UI
{
    public sealed class SakugaSlider : MonoBehaviour, IPointerClickHandler, IInitializePotentialDragHandler, IBeginDragHandler, IDragHandler,
        IEndDragHandler
    {
        const float K = SakugaFx.K;

        [SerializeField] SakugaCapsule track;
        [SerializeField] SakugaCircle thumb;
        [SerializeField] RectTransform bubble;
        [SerializeField] TextMeshProUGUI label;
        [SerializeField] float step = 0.01f;

        public Action<float> OnInput, OnChange;
        public Action OnStep;

        float value = 1, peak, acc, t, said = -9;
        int lastNotch = -1;
        bool dragging, toParent, moved;
        readonly SkSpring s = new SkSpring(1, 420, 30);
        ScrollRect parentScroll;
        SakugaFx fx;

        public float Value => value;

        // Dùng khi nướng prefab (Editor).
        public void Setup(SakugaCapsule trk, SakugaCircle th, RectTransform bub, TextMeshProUGUI text)
        {
            track = trk;
            thumb = th;
            bubble = bub;
            label = text;
        }

        public void Set(float v)
        {
            if (dragging) return;
            value = Quant(v);
            s.Snap(value);
            lastNotch = Notch(value);
            Sync();
            Apply();
        }

        float Quant(float v) => step > 0 ? Mathf.Clamp01(Mathf.Round(Mathf.Clamp01(v) / step) * step) : Mathf.Clamp01(v);
        static int Notch(float v) => Mathf.FloorToInt(v * 10 + 0.001f);

        void OnEnable()
        {
            parentScroll = transform.parent ? transform.parent.GetComponentInParent<ScrollRect>() : null;
            Sync();
            Apply();
        }

        RectTransform Rt => (RectTransform)transform;
        float ThumbD => thumb ? thumb.rectTransform.rect.width : 28 * K;
        float W => Rt.rect.width - ThumbD; // quãng chạy của mép trái núm

        void Sync()
        {
            s.to = value;
            if (label) label.text = Mathf.RoundToInt(value * 100) + "%";
        }

        float ValueAt(PointerEventData e)
        {
            if (!RectTransformUtility.ScreenPointToLocalPointInRectangle(Rt, e.position, e.pressEventCamera, out var lp)) return value;
            var r = Rt.rect;
            return Quant(Mathf.InverseLerp(r.xMin + ThumbD * 0.5f, r.xMax - ThumbD * 0.5f, lp.x));
        }

        void SetValue(float v)
        {
            v = Quant(v);
            if (Mathf.Approximately(v, value)) return;
            value = v;
            Sync();
            int n = Notch(v);
            if (n != lastNotch)
            {
                lastNotch = n;
                OnStep?.Invoke();
            }
            OnInput?.Invoke(v);
        }

        public void OnPointerClick(PointerEventData e)
        {
            if (moved || e.dragging) return;
            float before = value;
            SetValue(ValueAt(e));
            if (!Mathf.Approximately(before, value)) Release();
        }

        public void OnInitializePotentialDrag(PointerEventData e)
        {
            moved = false;
            e.useDragThreshold = true;
            if (parentScroll) parentScroll.OnInitializePotentialDrag(e);
        }

        public void OnBeginDrag(PointerEventData e)
        {
            moved = true;
            var dv = e.position - e.pressPosition;
            toParent = Mathf.Abs(dv.y) > Mathf.Abs(dv.x);
            if (toParent)
            {
                if (parentScroll) parentScroll.OnBeginDrag(e);
                return;
            }
            DragTo(ValueAt(e));
        }

        public void OnDrag(PointerEventData e)
        {
            if (toParent)
            {
                if (parentScroll) parentScroll.OnDrag(e);
                return;
            }
            DragTo(ValueAt(e));
        }

        public void OnEndDrag(PointerEventData e)
        {
            if (toParent)
            {
                toParent = false;
                if (parentScroll) parentScroll.OnEndDrag(e);
                return;
            }
            Release();
        }

        // kéo tới giá trị v (kéo bằng tay đi qua đây; menu xem trước gọi thẳng)
        public void DragTo(float v)
        {
            dragging = true;
            SetValue(v);
        }

        // thả tay ("change" của repo)
        public void Release()
        {
            dragging = false;
            var f = Fx();
            if (f)
            {
                var c = ThumbAt();
                float dir = Mathf.Sign(peak);
                if (dir == 0) dir = 1;
                if (Mathf.Abs(peak) > 1.3f)
                {
                    f.Slash(c + new Vector2(dir * 34, 0) * K, 150, dir > 0 ? 0 : Mathf.PI, 0.5f, 12, f.shade);
                    f.Burst(c + new Vector2(dir * 4, 0) * K, 24, 11, 0.28f);
                    f.Shards(c + new Vector2(dir * 10, 0) * K, 4, 190, 4, 0.75f, dir > 0 ? 0 : Mathf.PI, 2.4f);
                    f.Ticks(c + new Vector2(dir * 52, 30) * K, 3, 4, 10, dir > 0 ? 0.6f : 2.5f);
                    var me = this;
                    f.Later(0.52f, () =>
                    {
                        if (!me) return;
                        var ff = me.Fx();
                        if (!ff) return;
                        ff.Puff(c + new Vector2(-dir * 60, 34) * K, 4, 11, new Vector2(0, 10), 0.8f);
                        ff.Puff(c + new Vector2(-dir * 22, 22) * K, 3, 6, new Vector2(0, 8), 0.6f);
                        ff.Wob(c + new Vector2(-dir * 82, 34) * K, -1, 9);
                    });
                }
                if (value >= 1 || value <= 0) f.Shards(c, 5, 190, 5, 0.75f, dir > 0 ? Mathf.PI : 0, 2);
            }
            peak = 0;
            OnChange?.Invoke(value);
        }

        SakugaFx Fx()
        {
            if (!fx || !fx.isActiveAndEnabled) fx = SakugaFx.For(this);
            return fx;
        }

        // tâm núm (chưa giãn) trong toạ độ lớp hiệu ứng
        Vector2 ThumbAt()
        {
            var f = Fx();
            if (!f || !thumb) return Vector2.zero;
            var trt = thumb.rectTransform;
            var r = Rt.rect;
            float cx = r.xMin + Mathf.Clamp01(s.x) * W + ThumbD * 0.5f;
            return f.Local(Rt.TransformPoint(new Vector3(cx, trt.localPosition.y, 0)));
        }

        void Update() => Step(Time.unscaledDeltaTime);

        // một bước đồng hồ (Update gọi; menu xem trước trong Editor gọi tay); chép frame(dt) của repo
        public void Step(float dt)
        {
            dt = Mathf.Min(dt, 0.034f);
            t += dt;
            s.Step(dt);
            float v = s.v;
            if (Mathf.Abs(v) > Mathf.Abs(peak)) peak = v;
            else peak *= Mathf.Pow(0.96f, dt * 60);
            if (Mathf.Abs(v) > 0.35f)
            {
                var f = Fx();
                if (f)
                {
                    // nhanh: dãy mây cuộn lên sau núm, vạch tốc độ, mảnh
                    acc += dt * Mathf.Abs(v) * 20;
                    var c = ThumbAt();
                    float dir = Mathf.Sign(v), big = Mathf.Min(1, Mathf.Abs(v) / 2.4f);
                    while (acc > 1)
                    {
                        acc -= 1;
                        f.Puff(c + new Vector2(-dir * Random.Range(14f, 30f), Random.Range(2f, 12f) + big * 8) * K, 4, Random.Range(6f, 9f) + big * 9,
                            new Vector2(-dir * Random.Range(26f, 70f), Random.Range(22f, 58f) * (0.5f + big)), Random.Range(0.7f, 1.15f));
                        f.Lines(c + new Vector2(-dir * 16, -Random.Range(-4f, 12f)) * K, 1, dir > 0 ? Mathf.PI : 0, 50 + big * 50, 2, 0.24f);
                        if (Random.value < 0.3f) f.Shards(c + new Vector2(-dir * 20, -6) * K, 1, 120, 3.5f, 0.75f, dir > 0 ? Mathf.PI - 0.5f : 0.5f, 1);
                    }
                    if (Mathf.Abs(v) > 1.5f && t - said > 1.1f)
                    {
                        said = t;
                        f.Word(SkWord.Whoosh, c + new Vector2(-dir * 6, 78) * K, 104, 0.16f, 0.75f);
                    }
                }
            }
            Apply();
        }

        void Apply()
        {
            var r = Rt.rect;
            float x = s.x, v = s.v;
            if (track) track.SetEdge(Mathf.Clamp01(x));
            if (thumb)
            {
                // núm giãn theo tốc độ, giữ mép trước đứng yên (transform-origin 100% / 0), giữ thể tích
                float st = 1 + Mathf.Min(1.5f, Mathf.Abs(v) * 0.3f), R = ThumbD * 0.5f;
                float cx = r.xMin + x * W + R - Mathf.Sign(v) * (st - 1) * R;
                var trt = thumb.rectTransform;
                trt.localPosition = new Vector3(cx, trt.localPosition.y, 0);
                trt.localScale = new Vector3(st, 1 / Mathf.Sqrt(st), 1);
            }
            if (bubble)
            {
                // bong bóng số đi theo núm, nghiêng theo tốc độ (gốc xoay 50 % 160 %)
                bubble.localPosition = new Vector3(r.xMin + x * W + ThumbD * 0.5f, bubble.localPosition.y, 0);
                bubble.localEulerAngles = new Vector3(0, 0, Mathf.Clamp(v * 5, -14, 14));
            }
        }
    }
}

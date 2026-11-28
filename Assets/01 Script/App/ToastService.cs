// Thông báo ngắn ở phía trên, diễn theo <sakuga-toast> của repo sakuga-vfx (MIT; 2026-11-28, người dùng: "gắn hiệu ứng sakuga cho
// thông báo"): lao vào từ trái, kéo dài theo tốc độ (lò xo 280, 18), vạch tốc độ sau đuôi → đáp: chùm vạch, ba cụm bụi dưới chân, mảnh,
// nêm, chữ SKID! chấm, hai cung rung → đứng HoldT giây → co nhỏ biến mất (lò xo 500) kèm một cụm bụi, không mờ dần.
// Mỗi thông báo là một bản sao prefab Assets/04 Prefabs/Dialogs/ThongBao (giấy nhớ vàng băng keo hồng). Hiệu ứng vẽ trên lớp
// Kit/SakugaLop dưới "Thong bao" của App (không có lớp thì vẫn bay, đáp, co như trên, chỉ không có hiệu ứng).
// Chống dồn (người dùng dặn 2026-11-04, bấm liên tục ở máy bi, bảng chặng): thông báo cùng nội dung đang hiện thì không sinh thêm,
// thông báo cũ nảy lại và đứng lại từ đầu; hiện tối đa MaxShown thông báo, thông báo mới đẩy thông báo cũ nhất đi ngay.
// Xếp chồng do lớp này tự làm (tắt VerticalLayoutGroup lúc chạy, đọc lề trên / khoảng cách của nó): layout group ghi đè vị trí mỗi khi
// dựng lại nên không cho thông báo lao ngang được; thông báo trên rời đi thì các thông báo dưới trượt lên lấp chỗ.
using System.Collections.Generic;
using System.Linq;
using PokiClash.UI;
using UnityEngine;
using UnityEngine.UI;

namespace PokiClash
{
    public sealed class ToastService : MonoBehaviour
    {
        public const float Life = 2.7f; // tổng thời gian hiện (giữ tên cũ cho chỗ khác đọc)
        public const int MaxShown = 3;
        const float HoldT = 2.0f, K = SakugaFx.K;

        [SerializeField] UiToast toastPrefab;

        // một thông báo đang hiện. state: 1 lao vào, 2 đứng, 3 co nhỏ
        sealed class Entry
        {
            public UiToast toast;
            public string text;
            public bool bump, leaving;
            public int state;
            public float held, y;
            public SkSpring sx, ss;
        }

        readonly List<Entry> live = new List<Entry>();
        float padTop = 20, spacing = 12;
        bool laidOut;
        SakugaFx fx;

        // Dùng khi nướng prefab (Editor).
        public void Setup(UiToast prefab) => toastPrefab = prefab;

        void Awake() => TakeLayout();

        // đọc lề / khoảng cách của layout group rồi tắt nó (lớp này tự xếp chồng)
        void TakeLayout()
        {
            if (laidOut) return;
            laidOut = true;
            var vlg = GetComponent<VerticalLayoutGroup>();
            if (!vlg) return;
            padTop = vlg.padding.top;
            spacing = vlg.spacing;
            vlg.enabled = false;
        }

        public void Show(string text, Sprite icon = null)
        {
            TakeLayout();
            var same = live.Find(e => !e.leaving && e.text == text);
            if (same != null)
            {
                same.bump = true;
                return;
            }
            foreach (var old in live.Where(e => !e.leaving).Take(Mathf.Max(0, live.Count(e => !e.leaving) - MaxShown + 1)).ToList())
                old.leaving = true;
            var t = Ui.Spawn(toastPrefab, transform);
            t.name = "thong_bao";
            t.Set(text, icon);
            var rt = t.Rect;
            rt.anchorMin = rt.anchorMax = new Vector2(0.5f, 1);
            rt.pivot = new Vector2(0.5f, 0.5f);
            Canvas.ForceUpdateCanvases(); // ContentSizeFitter tính cỡ theo chữ trước khi đặt chỗ
            float w = Mathf.Max(rt.rect.width, 200), hostW = ((RectTransform)transform).rect.width;
            var e = new Entry
            {
                toast = t, text = text, state = 1,
                sx = new SkSpring(-(hostW * 0.5f + w * 0.6f), 280, 18) { to = 0, v = 1000 * K },
                ss = new SkSpring(1, 420, 26),
                y = StackY(live.Count) - rt.rect.height * 0.5f,
            };
            // lớp hiệu ứng (con của "Thong bao") phải nằm trên mọi thông báo
            var f = Fx();
            if (f && f.transform.parent == transform) f.transform.SetAsLastSibling();
            if (SakugaFx.Calm)
            {
                e.sx.Snap(0);
                e.state = 2;
            }
            live.Add(e);
            Apply(e);
        }

        // đỉnh của chỗ thứ i trong chồng (tính theo cỡ đang hiện của các thông báo phía trên)
        float StackY(int i)
        {
            float y = -padTop;
            for (int k = 0; k < i && k < live.Count; k++)
                y -= live[k].toast.Rect.rect.height * Mathf.Clamp01(live[k].ss.x) + spacing;
            return y;
        }

        SakugaFx Fx()
        {
            if (!fx || !fx.isActiveAndEnabled) fx = SakugaFx.For(this);
            return fx;
        }

        void Update() => Step(Time.unscaledDeltaTime);

        // một bước đồng hồ (Update gọi; menu xem trước trong Editor gọi tay)
        public void Step(float dt)
        {
            dt = Mathf.Min(dt, 0.034f);
            float top = -padTop;
            for (int i = 0; i < live.Count; i++)
            {
                var e = live[i];
                if (!e.toast)
                {
                    live.RemoveAt(i--);
                    continue;
                }
                var rt = e.toast.Rect;
                float h = rt.rect.height;
                float sc = Mathf.Clamp01(e.ss.x);
                // trượt êm về chỗ trong chồng (đỉnh chỗ - nửa cao)
                float targetY = top - h * 0.5f;
                e.y = Mathf.Lerp(e.y, targetY, Mathf.Min(1, dt * 14));
                top -= h * sc + spacing;
                Tick(e, dt);
                if (e.state == 0)
                {
                    Destroy(rt.gameObject);
                    live.RemoveAt(i--);
                    continue;
                }
                Apply(e);
            }
        }

        void Tick(Entry e, float dt)
        {
            e.sx.Step(dt);
            e.ss.Step(dt);
            var f = Fx();
            var rt = e.toast.Rect;
            if (e.state == 1)
            {
                if (f)
                {
                    var c = f.At(rt);
                    float w = rt.rect.width * f.ScaleOf(rt);
                    if (Random.value < 0.8f) f.Lines(c + new Vector2(-w / 2 - 6 * K, Random.Range(-14f, 14f) * K), 1, Mathf.PI, 80, 2, 0.22f);
                }
                if (e.sx.x > -10 * K) Land(e);
                else if (e.leaving) Hide(e);
            }
            else if (e.state == 2)
            {
                if (e.bump)
                {
                    // cùng nội dung gọi lại: nảy (lò xo nén) + nêm, đứng lại từ đầu
                    e.bump = false;
                    e.held = 0;
                    e.ss.v += 3.2f;
                    if (f)
                    {
                        var c = f.At(rt, 1, 1);
                        f.Ticks(c, 3, 6, 10, 0.7f, 0.4f);
                    }
                }
                e.held += dt;
                if (e.leaving || e.held > HoldT) Hide(e);
            }
            else if (e.state == 3 && e.ss.x < 0.03f) e.state = 0;
        }

        // đáp: chùm vạch, bụi dưới chân, mảnh, nêm, SKID!, cung rung (số đo của repo, px CSS × K)
        void Land(Entry e)
        {
            e.state = 2;
            e.held = 0;
            var f = Fx();
            if (!f) return;
            var rt = e.toast.Rect;
            var c = f.At(rt);
            float s = f.ScaleOf(rt), w = rt.rect.width * s, h = rt.rect.height * s;
            f.Lines(c + new Vector2(-w / 2 - 4 * K, 0), 9, Mathf.PI, 70, 18, 0.4f);
            foreach (float u in new[] { -0.5f, -0.36f, -0.2f })
                f.Puff(c + new Vector2(w * u, -h / 2 - 4 * K), 4, Random.Range(8f, 12f), new Vector2(-Random.Range(10f, 30f), 8), Random.Range(0.7f, 1f));
            f.Puff(c + new Vector2(w / 2 + 8 * K, -10 * K), 3, 7, new Vector2(20, 18), 0.6f);
            f.Shards(c + new Vector2(-w / 2, -12 * K), 4, 190, 4, 0.75f, Mathf.PI - 0.5f, 1.6f);
            f.Ticks(c + new Vector2(30 * K, -h / 2 - 12 * K), 2, 4, 16, -0.5f);
            f.Word(SkWord.Skid, c + new Vector2(-34 * K, 58 * K), 124, 0.1f, 0.95f);
            f.Wob(c + new Vector2(w / 2 + 6 * K, 0), 1);
        }

        // co nhỏ biến mất, một cụm bụi ở giữa
        void Hide(Entry e)
        {
            e.state = 3;
            e.leaving = true;
            e.ss.to = 0;
            e.ss.k = 500;
            var f = Fx();
            if (f) f.Puff(f.At(e.toast.Rect), 4, 9, null, 0.5f);
        }

        // vị trí + kéo dài theo tốc độ (giữ thể tích) + co
        static void Apply(Entry e)
        {
            var rt = e.toast.Rect;
            float st = 1 + Mathf.Min(1.5f, Mathf.Abs(e.sx.v) / K * 0.0017f), sc = Mathf.Max(0, e.ss.x);
            rt.anchoredPosition = new Vector2(e.sx.x, e.y);
            rt.localScale = new Vector3(st * sc, sc / Mathf.Sqrt(st), 1);
        }
    }
}

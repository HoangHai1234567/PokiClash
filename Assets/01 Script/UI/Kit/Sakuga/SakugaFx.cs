// Lớp hiệu ứng "sakuga" (học repo sakuga-vfx của Justin Finkelman, MIT, 2026-11-28): control UI lúc nghỉ thì trơn, dùng thì nhún trên
// lò xo và văng hiệu ứng vẽ quanh nó như một cú hoạt hình: bụi mây, sao va chạm, mảnh pha lê, lưỡi chém, vương miện nước, gạch nhấn,
// vạch tốc độ, chữ tượng thanh (BAM!, CLICK!, POP!, WHOOSH, SKID!, RUMBLE; ảnh gen ở Kit/Resources/Sakuga, ArtGen/Sakuga).
// Một Graphic phủ cả màn (prefab Kit/SakugaLop, con cuối của canvas màn), mỗi khung dựng một lưới cho mọi hiệu ứng đang sống, hết hiệu
// ứng thì đứng yên. Mọi số đo, nhịp, lò xo chép từ core.js của repo (người dùng duyệt chuyển động); lớp áo theo theme game (người dùng
// 2026-11-28: "làm các hiệu ứng này sang theme của mình"): vẽ bằng material Kit (UIInkBoil, _Encoded = 1) với bảng texel mã hoá
// sk_Sakuga: nét = mực nâu _PokiInk (G = 1), tô kem / vàng sáp / giấy sẫm có vân sáp sáng (B = 1) hoặc tối (B = 0,5), nhấn đỏ cam.
// Luật của repo: hai tông + nét, không gradient, không quầng; hiệu ứng rời đi bằng co nhỏ / mảnh dần, không mờ dần; một chữ mỗi phản
// ứng, đúng lúc va chạm. Số đo ghi theo px CSS của repo, nhân K khi vẽ (control repo 108 × 54 = game 173 × 86).
// Toạ độ là toạ độ cục bộ của lớp (y lên trên); At(rt, fx, fy) đổi điểm trên một RectTransform sang toạ độ lớp.
using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
using Random = UnityEngine.Random;

namespace PokiClash.UI
{
    public enum SkWord { Bam, Click, Pop, Whoosh, Skid, Rumble }

    // lò xo: vượt đích rồi lắng (repo: "springs, not easings" cho mọi thứ tay điều khiển)
    public sealed class SkSpring
    {
        public float x, v, to, k, d;

        public SkSpring(float x0 = 0, float stiff = 300, float damp = 20)
        {
            x = to = x0;
            k = stiff;
            d = damp;
        }

        public float Step(float dt)
        {
            if (!(dt > 0)) return x;
            int n = Mathf.CeilToInt(dt / 0.008f);
            float h = dt / n;
            for (; n > 0; n--)
            {
                v += (-k * (x - to) - d * v) * h;
                x += v * h;
            }
            return x;
        }

        public bool Still(float eps = 0.001f) => Mathf.Abs(x - to) < eps && Mathf.Abs(v) < eps * 10;

        public void Snap(float x0)
        {
            x = to = x0;
            v = 0;
        }
    }

    // vật vẽ liên tục trên lớp (mây giông của thanh tải): Paint gọi mỗi lần dựng lưới; Busy = còn gì để vẽ (không thì lớp đứng yên)
    public interface ISakugaPainter
    {
        bool Busy { get; }
        void Paint(SakugaFx f);
    }

    [ExecuteAlways] // tờ xem trước trong Editor (SakugaKitMenu.Preview) cần lớp đăng ký khi chưa Play
    [RequireComponent(typeof(CanvasRenderer))]
    public sealed class SakugaFx : MaskableGraphic
    {
        public enum Tex { Ink, Fill, Light, Dark }

        public const float K = 1.6f; // 1 px CSS của repo = 1,6 đơn vị UI (khung 1080)
        const float TAU = Mathf.PI * 2;

        [SerializeField] Texture2D palette; // sk_Sakuga 4 × 1: mực, tô trơn, vân sáng, vân tối (null: tô phẳng màu đỉnh)
        [SerializeField] Image[] wordSlots; // ô chữ dựng sẵn trong prefab (material Plain), ẩn khi rảnh
        [SerializeField] Sprite[] wordSprites; // theo thứ tự SkWord, đã tô sẵn theo theme (ArtGen/Sakuga/bake_theme.py)
        [Header("Màu theo theme (Theme.cs)")]
        public Color fill = new Color32(0xff, 0xfa, 0xf0, 0xff); // kem (CardFill)
        public Color shade = new Color32(0xf7, 0xd4, 0x8a, 0xff); // vàng sáp: sao va chạm, mảnh, lưỡi chém
        public Color dust = new Color32(0xe6, 0xd4, 0xa8, 0xff); // giấy sẫm (Paper3): bụi mây
        public Color water = new Color32(0x8c, 0xc4, 0xef, 0xff); // nước toé
        public Color line = new Color32(0x2b, 0x21, 0x18, 0xff); // mực nâu (Ink); có bảng texel thì shader lấy _PokiInk
        public Color accent = new Color32(0xe8, 0x55, 0x3f, 0xff); // đỏ cam (Red): kim, nêm, lấp lánh

        // tắt hết hiệu ứng (giữ lò xo và đổi trạng thái), như prefers-reduced-motion của repo
        public static bool Calm;

        // lớp "sau": đặt ngay trước một nút chính (anh em liền trước) để vẽ sao nổ SAU nút như back layer của repo; For() bỏ qua lớp này
        [Tooltip("Lớp vẽ sau một nút (sao nổ của nút chính), không phải lớp hiệu ứng chung của màn")]
        public bool sau;

        public int LastVerts { get; private set; } // số đỉnh của lưới vừa dựng (phép thử ép tải)
        public int LiveCount => live.Count;

        public void AddPainter(ISakugaPainter p)
        {
            if (p != null && !painters.Contains(p)) painters.Add(p);
        }

        public void RemovePainter(ISakugaPainter p) => painters.Remove(p);

        // vật vẽ đã bị huỷ (component Unity) mà chưa kịp gỡ (ngoài Play không có OnDisable): bỏ đi
        static bool Alive(ISakugaPainter p) => p != null && !(p is UnityEngine.Object o && o == null);

        bool PaintersBusy()
        {
            painters.RemoveAll(p => !Alive(p));
            foreach (var p in painters)
                if (p.Busy)
                    return true;
            return false;
        }

        static readonly List<SakugaFx> layers = new List<SakugaFx>();

        abstract class Fx
        {
            public float t, life;
            public abstract void Draw(SakugaFx f, float k);
        }

        sealed class Timer
        {
            public float at;
            public Action a;
        }

        sealed class WordFx
        {
            public Image img;
            public SkSpring s;
            public Vector2 p;
            public float t, life, k0, rot;
        }

        readonly List<Fx> live = new List<Fx>();
        readonly List<ISakugaPainter> painters = new List<ISakugaPainter>();
        readonly List<Timer> timers = new List<Timer>();
        readonly List<WordFx> words = new List<WordFx>();
        float now;
        bool drewLast;
        VertexHelper vh;

        public override Texture mainTexture => palette ? palette : s_WhiteTexture;

        // Dùng khi nướng prefab (Editor).
        public void Setup(Texture2D pal, Image[] slots, Sprite[] sprites)
        {
            palette = pal;
            wordSlots = slots;
            wordSprites = sprites;
        }

        // lớp của màn đang mở (cùng canvas gốc với control), không có thì lớp bật gần nhất
        public static SakugaFx For(Component c)
        {
            if (!c) return null;
            var canvas = c.GetComponentInParent<Canvas>();
            var root = canvas ? canvas.rootCanvas : null;
            for (int i = layers.Count - 1; i >= 0; i--)
                if (layers[i] && !layers[i].sau && layers[i].canvas && layers[i].canvas.rootCanvas == root)
                    return layers[i];
            for (int i = layers.Count - 1; i >= 0; i--)
                if (layers[i] && !layers[i].sau)
                    return layers[i];
            return null;
        }

        protected override void OnEnable()
        {
            base.OnEnable();
            raycastTarget = false;
            if (!layers.Contains(this)) layers.Add(this);
            HideWords();
        }

        protected override void OnDisable()
        {
            layers.Remove(this);
            live.Clear();
            timers.Clear();
            words.Clear();
            HideWords();
            base.OnDisable();
        }

        void HideWords()
        {
            if (wordSlots == null) return;
            foreach (var w in wordSlots)
                if (w)
                    w.enabled = false;
        }

        // ---------- toạ độ ----------

        public Vector2 Local(Vector3 world) => rectTransform.InverseTransformPoint(world);

        // điểm (fx, fy) trong khung của rt (0..1, y = 0 ở đáy) đổi sang toạ độ lớp
        public Vector2 At(RectTransform rt, float fx = 0.5f, float fy = 0.5f)
        {
            var r = rt.rect;
            return Local(rt.TransformPoint(new Vector3(r.xMin + r.width * fx, r.yMin + r.height * fy, 0)));
        }

        // một đơn vị trong rt bằng bao nhiêu đơn vị của lớp (control nằm trong khung đã thu phóng)
        public float ScaleOf(RectTransform rt)
        {
            float a = rt.lossyScale.x, b = rectTransform.lossyScale.x;
            return b > 1e-6f ? a / b : 1;
        }

        // ---------- đồng hồ ----------

        public void Later(float sec, Action a)
        {
            if (a == null) return;
            timers.Add(new Timer { at = now + sec, a = a });
        }

        void Update() => Step(Time.unscaledDeltaTime);

        // một bước đồng hồ (Update gọi; menu xem trước trong Editor gọi tay)
        public void Step(float dt)
        {
            dt = Mathf.Clamp(dt, 0, 0.034f);
            now += dt;
            for (int i = 0; i < timers.Count; i++)
            {
                if (timers[i].at > now) continue;
                var a = timers[i].a;
                timers.RemoveAt(i--);
                a();
            }
            for (int i = live.Count - 1; i >= 0; i--)
            {
                live[i].t += dt;
                if (live[i].t >= live[i].life) live.RemoveAt(i);
            }
            UpdateWords(dt);
            bool busy = live.Count > 0 || PaintersBusy();
            if (busy || drewLast) SetVerticesDirty();
            drewLast = busy;
        }

        // trần: kéo thanh trượt liên tục sinh ~60 cụm mây / giây (như repo); lưới UI tối đa 65 000 đỉnh (lỗi "Mesh can not have more
        // than 65000 vertices" 2026-11-28) nên giới hạn số hiệu ứng sống và chặn đỉnh lúc dựng lưới
        const int MaxLive = 160, MaxVerts = 56000;

        Fx Add(Fx f, float life)
        {
            if (Calm || !isActiveAndEnabled || live.Count >= MaxLive) return f;
            f.life = Mathf.Max(0.01f, life);
            live.Add(f);
            return f;
        }

        // ---------- vẽ ----------

        static float Clamp01(float v) => v < 0 ? 0 : v > 1 ? 1 : v;
        static float Out(float t) => 1 - (1 - t) * (1 - t) * (1 - t);
        static float In(float t) => t * t * t;
        static float Back(float t) => 1 + 2.70158f * Mathf.Pow(t - 1, 3) + 1.70158f * (t - 1) * (t - 1);
        static float Rnd(float a, float b) => Random.Range(a, b);
        static Vector2 Dir(float a) => new Vector2(Mathf.Cos(a), Mathf.Sin(a));

        Vector4 UV(Tex t) => palette ? new Vector4(((int)t + 0.5f) / 4f, 0.5f, 0, 0) : new Vector4(0.5f, 0.5f, 0, 0);

        protected override void OnPopulateMesh(VertexHelper toFill)
        {
            toFill.Clear();
            if (live.Count == 0 && !PaintersBusy()) return;
            vh = toFill;
            foreach (var p in painters)
                if (Alive(p) && p.Busy)
                    p.Paint(this);
            foreach (var f in live)
            {
                if (vh.currentVertCount > MaxVerts) break;
                f.Draw(this, Clamp01(f.t / f.life));
            }
            LastVerts = vh.currentVertCount;
            vh = null;
        }

        void Tri(Vector2 a, Vector2 b, Vector2 c, Color32 col, Tex tx)
        {
            var uv = UV(tx);
            int i = vh.currentVertCount;
            vh.AddVert(a, col, uv);
            vh.AddVert(b, col, uv);
            vh.AddVert(c, col, uv);
            vh.AddTriangle(i, i + 1, i + 2);
        }

        void Disc(Vector2 c, float r, Color32 col, Tex tx, float sy = 1)
        {
            if (r < 0.3f) return;
            int n = Mathf.Clamp(Mathf.CeilToInt(r * 0.4f), 8, 32);
            var uv = UV(tx);
            int i0 = vh.currentVertCount;
            vh.AddVert(c, col, uv);
            for (int k = 0; k < n; k++)
            {
                float a = k * TAU / n;
                vh.AddVert(c + new Vector2(Mathf.Cos(a) * r, Mathf.Sin(a) * r * sy), col, uv);
            }
            for (int k = 0; k < n; k++) vh.AddTriangle(i0, i0 + 1 + k, i0 + 1 + (k + 1) % n);
        }

        // đa giác hình sao so với tâm c (lồi, sao gai, giọt...)
        void Fan(Vector2 c, List<Vector2> pts, Color32 col, Tex tx)
        {
            if (pts.Count < 3) return;
            var uv = UV(tx);
            int i0 = vh.currentVertCount;
            vh.AddVert(c, col, uv);
            foreach (var p in pts) vh.AddVert(p, col, uv);
            int n = pts.Count;
            for (int k = 0; k < n; k++) vh.AddTriangle(i0, i0 + 1 + k, i0 + 1 + (k + 1) % n);
        }

        static Vector2 Centroid(List<Vector2> pts)
        {
            var s = Vector2.zero;
            foreach (var p in pts) s += p;
            return pts.Count > 0 ? s / pts.Count : s;
        }

        void Seg(Vector2 a, Vector2 b, float w, Color32 col, Tex tx)
        {
            var d = b - a;
            float len = d.magnitude;
            if (len < 1e-3f || w <= 0.05f) return;
            var n = new Vector2(-d.y, d.x) / len * (w * 0.5f);
            var uv = UV(tx);
            int i = vh.currentVertCount;
            vh.AddVert(a + n, col, uv);
            vh.AddVert(a - n, col, uv);
            vh.AddVert(b - n, col, uv);
            vh.AddVert(b + n, col, uv);
            vh.AddTriangle(i, i + 1, i + 2);
            vh.AddTriangle(i, i + 2, i + 3);
        }

        // nét mực dọc đường gấp khúc, chỗ nối và hai đầu tròn
        void Stroke(List<Vector2> pts, bool closed, float w, Color32 col, Tex tx = Tex.Ink, bool joints = true)
        {
            if (pts.Count < 2 || w <= 0.05f) return;
            int n = pts.Count, segs = closed ? n : n - 1;
            for (int i = 0; i < segs; i++) Seg(pts[i], pts[(i + 1) % n], w, col, tx);
            if (!joints || w < 1.2f) return;
            int jn = Mathf.Clamp(Mathf.CeilToInt(w * 0.5f), 5, 10);
            for (int i = 0; i < n; i++) DiscN(pts[i], w * 0.5f, col, tx, jn);
        }

        void DiscN(Vector2 c, float r, Color32 col, Tex tx, int n)
        {
            if (r < 0.3f) return;
            var uv = UV(tx);
            int i0 = vh.currentVertCount;
            vh.AddVert(c, col, uv);
            for (int k = 0; k < n; k++)
            {
                float a = k * TAU / n;
                vh.AddVert(c + new Vector2(Mathf.Cos(a) * r, Mathf.Sin(a) * r), col, uv);
            }
            for (int k = 0; k < n; k++) vh.AddTriangle(i0, i0 + 1 + k, i0 + 1 + (k + 1) % n);
        }

        // cắt đa giác lồi subject theo đa giác lồi clip (Sutherland–Hodgman), chiều nào cũng được
        static readonly List<Vector2> clipA = new List<Vector2>(), clipB = new List<Vector2>();

        static List<Vector2> ClipConvex(List<Vector2> subject, List<Vector2> clip)
        {
            clipA.Clear();
            clipA.AddRange(subject);
            float area = 0;
            for (int i = 0; i < clip.Count; i++)
            {
                var p = clip[i];
                var q = clip[(i + 1) % clip.Count];
                area += p.x * q.y - q.x * p.y;
            }
            float side = area >= 0 ? 1 : -1;
            for (int e = 0; e < clip.Count && clipA.Count > 0; e++)
            {
                var a = clip[e];
                var b = clip[(e + 1) % clip.Count];
                clipB.Clear();
                for (int i = 0; i < clipA.Count; i++)
                {
                    var p = clipA[i];
                    var q = clipA[(i + 1) % clipA.Count];
                    float dp = side * Cross(b - a, p - a), dq = side * Cross(b - a, q - a);
                    if (dp >= 0) clipB.Add(p);
                    if (dp >= 0 != dq >= 0)
                    {
                        float t = dp / (dp - dq);
                        clipB.Add(p + (q - p) * t);
                    }
                }
                clipA.Clear();
                clipA.AddRange(clipB);
            }
            return clipA;
        }

        static float Cross(Vector2 a, Vector2 b) => a.x * b.y - a.y * b.x;

        // hình hai tông: nét mực (vẽ dưới, lộ một nửa), tông tối, tông sáng dời lên trái và cắt trong hình (hình lồi)
        readonly List<Vector2> tmpShift = new List<Vector2>();

        void Shape(List<Vector2> pts, float lw, float off, Color fillC, Color shadeC)
        {
            Stroke(pts, true, lw * 2, line);
            var c = Centroid(pts);
            Fan(c, pts, shadeC, Tex.Dark);
            tmpShift.Clear();
            var d = new Vector2(-off * 0.7f, off);
            foreach (var p in pts) tmpShift.Add(p + d);
            var lit = ClipConvex(tmpShift, pts);
            if (lit.Count >= 3) Fan(Centroid(lit), lit, fillC, Tex.Light);
        }

        // cụm múi tròn (mây, bụi): mực quanh mọi múi, tông tối, tông sáng là múi dời (lx, lên) cắt trong múi của nó;
        // arcs: vẽ lại cung trên của từng múi thành đường chia múi (mây tích)
        readonly List<Vector2> tmpPts = new List<Vector2>();

        void Blob(List<Vector3> cs, float lw, float lx, float deep, bool arcs, Color fillC, Color shadeC)
        {
            foreach (var c in cs)
                if (c.z > 0.3f)
                    Disc(c, c.z + lw, line, Tex.Ink);
            foreach (var c in cs)
                if (c.z > 0.3f)
                    Disc(c, c.z, shadeC, Tex.Dark);
            float r0 = cs.Count > 0 ? cs[0].z : 8;
            var off = new Vector2(lx * r0 * 0.2f * deep, r0 * 0.26f * deep);
            foreach (var c in cs)
            {
                if (c.z <= 0.3f) continue;
                Vector2 cc = c, o = cc + off;
                if (off.magnitude >= 2 * c.z) continue;
                tmpPts.Clear();
                int n = Mathf.Clamp(Mathf.CeilToInt(c.z * 0.4f), 10, 28);
                for (int k = 0; k < n; k++)
                {
                    var p = o + Dir(k * TAU / n) * c.z;
                    var dv = p - cc;
                    if (dv.magnitude > c.z) p = cc + dv.normalized * c.z;
                    tmpPts.Add(p);
                }
                Fan(Centroid(tmpPts), tmpPts, fillC, Tex.Light);
            }
            if (!arcs) return;
            foreach (var c in cs)
            {
                if (c.z <= 3 * K) continue;
                tmpPts.Clear();
                for (int k = 0; k <= 10; k++) tmpPts.Add((Vector2)c + Dir(Mathf.Lerp(0.5f, 2.7f, k / 10f)) * c.z);
                float aw = lw * 0.75f;
                Stroke(tmpPts, false, aw, line, Tex.Ink, false);
                DiscN(tmpPts[0], aw * 0.5f, line, Tex.Ink, 6);
                DiscN(tmpPts[tmpPts.Count - 1], aw * 0.5f, line, Tex.Ink, 6);
            }
        }

        // ---------- cho vật vẽ liên tục (chỉ gọi trong ISakugaPainter.Paint) ----------

        // cụm múi mây (x, y, bán kính), nét lw, tông sáng dời (lx, lên) × deep, arcs: đường chia múi
        public void PaintBlob(List<Vector3> cs, float lw, float lx, float deep, bool arcs) => Blob(cs, lw, lx, deep, arcs, fill, dust);

        // như PaintBlob, tông tối riêng (bọt sóng thanh tải: kem + lam nhạt thay giấy sẫm)
        public void PaintBlob(List<Vector3> cs, float lw, float lx, float deep, bool arcs, Color shadeC) => Blob(cs, lw, lx, deep, arcs, fill, shadeC);

        // nét gấp khúc màu nhấn (đầu tròn)
        public void PaintAccentLine(List<Vector2> pts, float w) => Stroke(pts, false, w, accent, Tex.Fill);

        // lấp lánh bốn cánh: ruột kem, viền mực
        public void PaintSparkle(Vector2 p, float s, float lw)
        {
            float q = s * 0.14f;
            var pts = tmpShift;
            pts.Clear();
            Vector2 n = new Vector2(0, s), e = new Vector2(s * 0.75f, 0), so = new Vector2(0, -s), w = new Vector2(-s * 0.75f, 0);
            void Q(Vector2 a, Vector2 c, Vector2 b)
            {
                for (int i = 1; i <= 5; i++)
                {
                    float u = i / 5f;
                    pts.Add(p + (1 - u) * (1 - u) * a + 2 * (1 - u) * u * c + u * u * b);
                }
            }
            Q(n, new Vector2(q, q), e);
            Q(e, new Vector2(q, -q), so);
            Q(so, new Vector2(-q, -q), w);
            Q(w, new Vector2(-q, q), n);
            Fan(p, pts, fill, Tex.Light);
            Stroke(pts, true, lw, line, Tex.Ink);
        }

        // ---------- hiệu ứng ----------

        sealed class PuffFx : Fx
        {
            public Vector2 p, vel;
            public float size;
            public Vector3[] lobes; // (góc, khoảng, bán kính) + pha, tốc trong lobeExtra
            public Vector2[] extra;
            public Color? shade; // tông tối (null: giấy sẫm dust)
            static readonly List<Vector3> cs = new List<Vector3>();

            public override void Draw(SakugaFx f, float k)
            {
                float grow = Back(Clamp01(t / 0.22f)), die = 1 - In(Clamp01((k - 0.55f) / 0.45f));
                var c = p + vel * (Out(k) * life);
                cs.Clear();
                for (int i = 0; i < lobes.Length; i++)
                {
                    var l = lobes[i];
                    var e = extra[i];
                    float a = l.x + t * 0.9f * e.y, d = l.y * (0.5f + Out(k) * 0.9f);
                    cs.Add(new Vector3(c.x + Mathf.Cos(a) * d, c.y + Mathf.Sin(a) * d + Out(k) * 5 * K * e.y,
                        l.z * grow * die * (1 + Mathf.Sin(t * 9 + e.x) * 0.05f)));
                }
                f.Blob(cs, 1.5f * K, 0.5f, 1.5f, size > 6.5f * K, f.fill, shade ?? f.dust);
            }
        }

        // bụi mây: múi phồng lên có nảy, cuộn, co nhỏ rồi mất (vel: đơn vị CSS mỗi giây, y lên trên)
        public void Puff(Vector2 p, int n = 5, float size = 13, Vector2? vel = null, float life = 0.8f, float spread = 1, Color? shade = null)
        {
            size *= K;
            var v = (vel ?? new Vector2(0, 18)) * K;
            var lobes = new Vector3[n + 1];
            var extra = new Vector2[n + 1];
            lobes[0] = new Vector3(0, 0, size);
            extra[0] = new Vector2(0, 1);
            for (int i = 1; i <= n; i++)
            {
                lobes[i] = new Vector3((i - 1f) / n * TAU + Rnd(0, 0.6f), Rnd(0.25f, 0.9f) * size * spread, Rnd(0.55f, 1f) * size);
                extra[i] = new Vector2(Rnd(0, TAU), Rnd(0.6f, 1.3f));
            }
            Add(new PuffFx { p = p, vel = v, size = size, lobes = lobes, extra = extra, shade = shade }, life);
        }

        sealed class BurstFx : Fx
        {
            public Vector2 p;
            public float r, rot;
            public float[] j;
            public Vector3[] pins; // góc, dài, nửa rộng
            static readonly List<Vector2> pts = new List<Vector2>(), lit = new List<Vector2>();

            void Star(List<Vector2> o, float R, float turn, float inner)
            {
                o.Clear();
                for (int i = 0; i < j.Length; i++)
                {
                    float a = rot + turn + (float)i / j.Length * TAU;
                    float rr = R * (i % 2 == 1 ? j[i] * inner : j[i]);
                    o.Add(p + Dir(a) * rr);
                }
            }

            public override void Draw(SakugaFx f, float k)
            {
                // nở nhanh, rồi gai mảnh dần (vòng trong phình ra), 20 % cuối co lại cho khỏi tắt phụt
                float shrink = 1 - In(Clamp01((k - 0.8f) / 0.2f)) * 0.85f;
                float R = r * Out(Clamp01(k / 0.3f)) * shrink, hollow = 1 + In(Clamp01((k - 0.35f) / 0.65f)) * 1.3f;
                float r0 = R * 0.6f * Mathf.Min(1.9f, hollow);
                foreach (var n in pins)
                {
                    float l = R * n.y;
                    if (l <= r0) continue;
                    f.Tri(p + Dir(n.x - n.z) * r0, p + Dir(n.x) * l, p + Dir(n.x + n.z) * r0, f.accent, Tex.Fill);
                }
                Star(pts, R * 1.16f, 0.19f, hollow);
                f.Fan(p, pts, f.shade, Tex.Dark);
                f.Stroke(pts, true, 1.2f * K, f.line);
                Star(pts, R * 0.84f, 0, hollow);
                f.Stroke(pts, true, 2.8f * K, f.line);
                f.Fan(p, pts, f.shade, Tex.Dark);
                // tông sáng: sao nhỏ hơn một khoảng off, dời lên trái, nằm gọn trong sao tối
                float off = 3 * K;
                Star(lit, Mathf.Max(0, R * 0.84f - off * 1.6f), 0, hollow);
                var d = new Vector2(-off * 0.7f, off);
                for (int i = 0; i < lit.Count; i++) lit[i] += d;
                f.Fan(p + d, lit, f.fill, Tex.Light);
            }
        }

        // sao va chạm: kim đỏ, sao tông tối, sao kem đè lên; rời đi bằng gai mảnh dần
        public void Burst(Vector2 p, float r = 44, int spikes = 13, float life = 0.34f)
        {
            var j = new float[spikes * 2];
            for (int i = 0; i < j.Length; i++) j[i] = i % 2 == 1 ? Rnd(0.34f, 0.5f) : Rnd(0.75f, 1.15f);
            var pins = new Vector3[8];
            for (int i = 0; i < 8; i++) pins[i] = new Vector3(i / 8f * TAU + Rnd(0, 0.5f), Rnd(1.25f, 1.75f), Rnd(0.03f, 0.055f));
            Add(new BurstFx { p = p, r = r * K, rot = Rnd(0, TAU), j = j, pins = pins }, life);
        }

        sealed class ShardFx : Fx
        {
            public Vector2 p, vel;
            public float s, spin, a, grav;
            public Vector2[] shape;
            static readonly List<Vector2> pts = new List<Vector2>();

            public override void Draw(SakugaFx f, float k)
            {
                var c = p + vel * t + new Vector2(0, -grav * t * t);
                float sc = s * (1 - In(Clamp01((k - 0.6f) / 0.4f)));
                if (sc < 0.2f) return;
                float rot = spin * t + a, cs = Mathf.Cos(rot), sn = Mathf.Sin(rot);
                pts.Clear();
                foreach (var q in shape) pts.Add(c + new Vector2(q.x * cs - q.y * sn, q.x * sn + q.y * cs) * sc);
                f.Shape(pts, 1.1f * K, sc * 0.45f, f.fill, f.shade);
                if (sc > 2.5f * K) f.Seg(pts[1], pts[4], 0.9f * K, f.line, Tex.Ink);
            }
        }

        // mảnh pha lê: mảnh dài lật vòng rồi rơi (dir: góc bay, rad, y lên trên)
        public void Shards(Vector2 p, int n = 7, float speed = 190, float size = 5, float life = 0.75f, float dir = Mathf.PI / 2,
            float arc = Mathf.PI, float grav = 420)
        {
            Vector2[] baseShape = { new Vector2(-1.4f, -0.1f), new Vector2(-0.6f, 0.7f), new Vector2(1.2f, 0.45f), new Vector2(1.5f, -0.15f), new Vector2(0.4f, -0.75f) };
            for (int i = 0; i < n; i++)
            {
                float a = dir + Rnd(-arc, arc) / 2, v = speed * Rnd(0.5f, 1.15f) * K;
                var sh = new Vector2[baseShape.Length];
                for (int q = 0; q < sh.Length; q++) sh[q] = new Vector2(baseShape[q].x * Rnd(0.8f, 1.2f), baseShape[q].y * Rnd(0.8f, 1.2f));
                Add(new ShardFx { p = p, vel = Dir(a) * v, s = size * Rnd(0.6f, 1.4f) * K, spin = Rnd(-7, 7), a = a, grav = grav * K, shape = sh },
                    life * Rnd(0.7f, 1f));
            }
        }

        sealed class RingFx : Fx
        {
            public Vector2 p;
            public float rx, ry, w;
            static readonly List<Vector2> pts = new List<Vector2>();

            public override void Draw(SakugaFx f, float k)
            {
                float s = Out(k), lw = w * (1 - k);
                pts.Clear();
                for (int i = 0; i < 40; i++)
                {
                    float a = i * TAU / 40;
                    pts.Add(p + new Vector2(Mathf.Cos(a) * rx * (0.3f + s), Mathf.Sin(a) * ry * (0.3f + s)));
                }
                f.Stroke(pts, true, lw + 2.4f * K, f.line);
                if (lw > 0.3f * K) f.Stroke(pts, true, lw, f.fill, Tex.Light);
            }
        }

        // vòng dẹt trên đất, nở ra và mảnh dần
        public void Ring(Vector2 p, float rx = 40, float ry = 12, float life = 0.5f, float w = 5) =>
            Add(new RingFx { p = p, rx = rx * K, ry = ry * K, w = w * K }, life);

        sealed class SplashFx : Fx
        {
            public Vector2 p;
            public float w, h;
            public Vector4[] ts; // u, cao, nghiêng, trễ
            public Color water, foam;
            static readonly List<Vector2> outline = new List<Vector2>();

            static void Quad(List<Vector2> o, Vector2 a, Vector2 c, Vector2 b, int n)
            {
                for (int i = 1; i <= n; i++)
                {
                    float u = (float)i / n;
                    o.Add((1 - u) * (1 - u) * a + 2 * (1 - u) * u * c + u * u * b);
                }
            }

            public override void Draw(SakugaFx f, float k)
            {
                int n = ts.Length;
                float half = w / n * 0.62f;
                outline.Clear();
                var cur = new Vector2(p.x - w * 0.62f, p.y);
                outline.Add(cur);
                for (int i = 0; i < n; i++)
                {
                    var s = ts[i];
                    float kk = Clamp01((k - s.w) / 0.8f), up = Mathf.Sin(kk * Mathf.PI) * s.y * (1 - kk * 0.25f);
                    float bx = p.x + s.x * w, tx = bx + (s.x * 1.6f + s.z) * up * 0.5f;
                    var tip = new Vector2(tx, p.y + up);
                    tips[i] = new Vector3(tx, p.y + up, up);
                    var end = new Vector2(bx + half, p.y);
                    var tg = tongues[i];
                    tg.Clear();
                    tg.Add(cur);
                    Quad(tg, cur, new Vector2(bx - half, p.y + up * 0.25f), tip, 6);
                    Quad(tg, tip, new Vector2(bx + half * 0.5f, p.y + up * 0.3f), end, 6);
                    for (int q = 1; q < tg.Count; q++) outline.Add(tg[q]);
                    cur = end;
                }
                outline.Add(new Vector2(p.x + w * 0.62f, p.y));
                f.Stroke(outline, true, 2.8f * K, f.line);
                // tô từng lưỡi nước từ chân của nó (lưỡi là hình sao so với chân), thêm dải đáy
                for (int i = 0; i < n; i++)
                    if (tongues[i].Count >= 3)
                        f.Fan(new Vector2(p.x + ts[i].x * w, p.y), tongues[i], water, Tex.Dark);
                f.Seg(new Vector2(p.x - w * 0.62f, p.y), new Vector2(p.x + w * 0.62f, p.y), 1.4f * K, water, Tex.Dark);
                for (int i = 0; i < n; i++)
                {
                    var tp = tips[i];
                    if (tp.z > 4 * K) f.Disc(new Vector2(tp.x, tp.y - tp.z * 0.24f), tp.z * 0.17f + 1.2f * K, foam, Tex.Light, 1.6f);
                }
            }

            readonly List<Vector2>[] tongues = { new List<Vector2>(), new List<Vector2>(), new List<Vector2>(), new List<Vector2>(), new List<Vector2>(), new List<Vector2>(), new List<Vector2>() };
            readonly Vector3[] tips = new Vector3[7];
        }

        sealed class DropFx : Fx
        {
            public Vector2 p, vel;
            public float r0, grav;
            public Color water, foam;
            static readonly List<Vector2> pts = new List<Vector2>();

            public override void Draw(SakugaFx f, float k)
            {
                var c = p + vel * t + new Vector2(0, -grav * t * t);
                float r = r0 * (1 - In(Clamp01((k - 0.6f) / 0.4f)));
                if (r < 0.5f * K) return;
                var v = vel + new Vector2(0, -2 * grav * t);
                float ang = Mathf.Atan2(v.y, v.x), cs = Mathf.Cos(ang), sn = Mathf.Sin(ang);
                pts.Clear();
                // giọt hình lệ, mũi nhọn chĩa về phía vừa bay tới
                pts.Add(new Vector2(-r * 2.6f, 0));
                for (int i = 1; i <= 4; i++)
                {
                    float u = i / 4f;
                    pts.Add((1 - u) * (1 - u) * new Vector2(-r * 2.6f, 0) + 2 * (1 - u) * u * new Vector2(-r * 0.6f, r * 1.05f) + u * u * new Vector2(r * 0.5f, r * 0.9f));
                }
                for (int i = 1; i < 8; i++)
                {
                    float a = Mathf.Lerp(1.4f, -1.4f, i / 8f);
                    pts.Add(new Vector2(r * 0.4f, 0) + Dir(a) * r * 0.95f);
                }
                for (int i = 0; i < 4; i++)
                {
                    float u = i / 4f;
                    pts.Add((1 - u) * (1 - u) * new Vector2(r * 0.5f, -r * 0.9f) + 2 * (1 - u) * u * new Vector2(-r * 0.6f, -r * 1.05f) + u * u * new Vector2(-r * 2.6f, 0));
                }
                for (int i = 0; i < pts.Count; i++)
                {
                    var q = pts[i];
                    pts[i] = c + new Vector2(q.x * cs - q.y * sn, q.x * sn + q.y * cs);
                }
                f.Shape(pts, 1 * K, r * 0.5f, foam, water);
            }
        }

        // vương miện nước: lưỡi nước dâng khỏi một vạch rồi rơi về, bọt trên ngọn, giọt bay (water: màu nước, null = lam nhạt)
        public void Splash(Vector2 p, float w = 34, float h = 26, float life = 0.7f, Color? water = null, Color? foam = null)
        {
            var wc = water ?? this.water;
            var fc = foam ?? fill;
            const int n = 7;
            var ts = new Vector4[n];
            for (int i = 0; i < n; i++)
            {
                float u = i / (n - 1f) - 0.5f;
                ts[i] = new Vector4(u, h * K * Rnd(0.55f, 1.1f) * (1 - Mathf.Abs(u) * 0.7f), Rnd(-0.4f, 0.4f), Rnd(0, 0.14f));
            }
            Add(new SplashFx { p = p, w = w * K, h = h * K, ts = ts, water = wc, foam = fc }, life);
            for (int i = 0; i < 7; i++)
            {
                float a = Mathf.PI / 2 + Rnd(-1.1f, 1.1f), v = Rnd(100, 210) * K;
                Add(new DropFx { p = p + new Vector2(0, 6 * K), vel = Dir(a) * v, r0 = Rnd(2, 4) * K, grav = 520 * K, water = wc, foam = fc }, life * Rnd(0.8f, 1.15f));
            }
        }

        // giọt nước toé (hình lệ như giọt của Splash) bay theo hướng dir ± spread (rad, y lên trên), tốc speed px CSS / giây
        public void Drops(Vector2 p, int n = 3, float dir = Mathf.PI / 2, float spread = 0.6f, float speed = 150, float size = 3, float life = 0.6f,
            Color? water = null, Color? foam = null)
        {
            var wc = water ?? this.water;
            var fc = foam ?? fill;
            for (int i = 0; i < n; i++)
                Add(new DropFx { p = p, vel = Dir(dir + Rnd(-spread, spread)) * speed * Rnd(0.7f, 1.2f) * K, r0 = size * Rnd(0.7f, 1.2f) * K, grav = 520 * K, water = wc, foam = fc },
                    life * Rnd(0.8f, 1.15f));
        }

        sealed class SlashFx : Fx
        {
            public Vector2 c;
            public float R, a0, sweep, thick;
            public Color col;
            static readonly List<Vector2> outer = new List<Vector2>(), inner = new List<Vector2>(), ring = new List<Vector2>();

            // dải trăng khuyết từ đuôi tới đầu, dày T ở giữa, thuôn hai đầu; để lại outer / inner của lần dựng
            void Band(SakugaFx f, float tail, float head, float T, Color col, Tex tx)
            {
                const int N = 26;
                outer.Clear();
                inner.Clear();
                for (int i = 0; i <= N; i++)
                {
                    float q = (float)i / N, u = Mathf.Lerp(tail, head, q), a = a0 + sweep * u;
                    float rr = R - T * Mathf.Pow(Mathf.Sin(q * Mathf.PI), 0.7f);
                    outer.Add(c + Dir(a) * R);
                    inner.Add(c + Dir(a) * rr);
                }
                for (int i = 0; i < N; i++)
                {
                    f.Tri(outer[i], outer[i + 1], inner[i + 1], col, tx);
                    f.Tri(outer[i], inner[i + 1], inner[i], col, tx);
                }
            }

            public override void Draw(SakugaFx f, float k)
            {
                float head = Out(Clamp01(k / 0.42f)), tail = In(Clamp01((k - 0.22f) / 0.78f));
                if (head - tail < 0.01f) return;
                Band(f, tail, head, thick, col, Tex.Fill);
                ring.Clear();
                ring.AddRange(outer);
                for (int i = inner.Count - 1; i >= 0; i--) ring.Add(inner[i]);
                Band(f, tail, head, thick * 0.42f, f.fill, Tex.Light);
                f.Stroke(ring, true, 1.3f * K, f.line);
            }
        }

        // lưỡi chém trăng khuyết: đầu lao tới trước, đuôi đuổi theo (ang: hướng chém, rad, y lên trên)
        public void Slash(Vector2 p, float len = 110, float ang = 0.5f, float life = 0.42f, float thick = 15, Color? col = null)
        {
            float R = len * 0.9f * K;
            var c = p - Dir(ang + Mathf.PI / 2) * R * 0.86f;
            Add(new SlashFx { c = c, R = R, a0 = ang + Mathf.PI / 2 + 0.62f, sweep = -1.24f, thick = thick * K, col = col ?? accent }, life);
        }

        sealed class LineFx : Fx
        {
            public Vector2 p;
            public float dir, l, d, w;

            public override void Draw(SakugaFx f, float k)
            {
                float kk = Clamp01((k - d) / (1 - d));
                if (kk <= 0) return;
                float a = Out(kk), b = In(kk);
                var u = Dir(dir);
                f.Seg(p + u * (l * b * 1.4f), p + u * (l * (0.2f + a * 1.2f)), w * (1 - b), f.line, Tex.Ink);
            }
        }

        // vạch tốc độ: nét bắn về một phía rồi mảnh dần (dir: rad, y lên trên)
        public void Lines(Vector2 p, int n = 7, float dir = Mathf.PI, float len = 46, float spread = 26, float life = 0.3f)
        {
            var side = new Vector2(-Mathf.Sin(dir), Mathf.Cos(dir));
            for (int i = 0; i < n; i++)
                Add(new LineFx { p = p + side * (Rnd(-spread, spread) * K), dir = dir, l = len * Rnd(0.5f, 1.3f) * K, d = Rnd(0, 0.25f), w = Rnd(1, 2.6f) * K }, life);
        }

        sealed class TickFx : Fx
        {
            public Vector2 p;
            public int n;
            public float r, len, dir, fan;

            public override void Draw(SakugaFx f, float k)
            {
                float a = Out(Clamp01(k / 0.5f)), b = In(Clamp01((k - 0.4f) / 0.6f));
                for (int i = 0; i < n; i++)
                {
                    float an = dir + (i - (n - 1) / 2f) * fan, r0 = r + len * b * 1.25f, r1 = r + len * a * 1.25f;
                    float hw = 0.07f + 2.2f * K / (r1 + 8 * K);
                    if (r1 - r0 < 0.6f * K) continue;
                    f.Tri(p + Dir(an) * r0, p + Dir(an - hw) * r1, p + Dir(an + hw) * r1, f.accent, Tex.Fill);
                }
            }
        }

        // gạch nhấn: nêm đỏ nhỏ chĩa vào một thứ rồi bay khỏi nó (dir: rad, y lên trên)
        public void Ticks(Vector2 p, int n = 3, float r = 16, float len = 9, float dir = 0.9f, float life = 0.4f, float fan = 0.42f) =>
            Add(new TickFx { p = p, n = n, r = r * K, len = len * K, dir = dir, fan = fan }, life);

        sealed class WobFx : Fx
        {
            public Vector2 p;
            public int dir;
            public float r;
            static readonly List<Vector2> pts = new List<Vector2>();

            public override void Draw(SakugaFx f, float k)
            {
                float lw = 2.2f * K * (1 - k);
                if (lw < 0.2f) return;
                float c = dir > 0 ? 0 : Mathf.PI;
                var o = p - new Vector2(dir * r, 0);
                foreach (float d in new[] { 0f, 7 * K })
                {
                    float rr = r + d + Out(k) * 8 * K;
                    pts.Clear();
                    for (int i = 0; i <= 8; i++) pts.Add(o + Dir(c - 0.45f + 0.9f * i / 8) * rr);
                    f.Stroke(pts, false, lw, f.line);
                }
            }
        }

        // hai cung nhỏ cạnh thứ vừa dừng (dir 1: bên phải, -1: bên trái)
        public void Wob(Vector2 p, int dir = 1, float r = 16, float life = 0.45f) => Add(new WobFx { p = p, dir = dir, r = r * K }, life);

        sealed class KiraFx : Fx
        {
            public Vector2 p;
            public float r;
            static readonly List<Vector2> pts = new List<Vector2>();

            static void Q(List<Vector2> o, Vector2 a, Vector2 c, Vector2 b)
            {
                for (int i = 1; i <= 5; i++)
                {
                    float u = i / 5f;
                    o.Add((1 - u) * (1 - u) * a + 2 * (1 - u) * u * c + u * u * b);
                }
            }

            public override void Draw(SakugaFx f, float k)
            {
                float s = r * Mathf.Pow(Mathf.Sin(k * Mathf.PI), 0.6f), q = s * 0.16f;
                if (s < 0.5f) return;
                float rot = Mathf.Sin(t * 3) * 0.2f, cs = Mathf.Cos(rot), sn = Mathf.Sin(rot);
                pts.Clear();
                Vector2 n = new Vector2(0, s), e = new Vector2(s * 0.7f, 0), so = new Vector2(0, -s), w = new Vector2(-s * 0.7f, 0);
                Q(pts, n, new Vector2(q, q), e);
                Q(pts, e, new Vector2(q, -q), so);
                Q(pts, so, new Vector2(-q, -q), w);
                Q(pts, w, new Vector2(-q, q), n);
                for (int i = 0; i < pts.Count; i++)
                {
                    var v = pts[i];
                    pts[i] = p + new Vector2(v.x * cs - v.y * sn, v.x * sn + v.y * cs);
                }
                f.Fan(p, pts, f.fill, Tex.Light);
                f.Stroke(pts, true, 2 * K, f.accent, Tex.Fill);
            }
        }

        // lấp lánh bốn cánh mở rồi khép
        public void Kira(Vector2 p, float r = 9, float life = 0.6f) => Add(new KiraFx { p = p, r = r * K }, life);

        // ---------- chữ tượng thanh ----------

        // chữ rơi xuống to hơn một cỡ rồi nảy về, rung nhẹ trong lúc đứng, cuối đời co lại (size: bề ngang, px CSS; rot: rad, ngược kim)
        public void Word(SkWord w, Vector2 p, float size = 64, float rot = 0.14f, float life = 0.95f)
        {
            if (Calm || !isActiveAndEnabled || wordSlots == null || wordSprites == null) return;
            int wi = (int)w;
            if (wi < 0 || wi >= wordSprites.Length || !wordSprites[wi]) return;
            Image slot = null;
            foreach (var s in wordSlots)
            {
                if (!s) continue;
                bool busy = false;
                foreach (var x in words)
                    if (x.img == s)
                        busy = true;
                if (!busy)
                {
                    slot = s;
                    break;
                }
            }
            if (!slot) return;
            var sp = wordSprites[wi];
            slot.sprite = sp;
            slot.SetNativeSize();
            slot.enabled = true;
            float k0 = size * K / Mathf.Max(1, sp.rect.width);
            var spring = new SkSpring(0.2f, 520, 17) { to = 1 };
            var wf = new WordFx { img = slot, s = spring, p = p, life = life, k0 = k0, rot = rot };
            words.Add(wf);
            PlaceWord(wf, 0);
        }

        void PlaceWord(WordFx w, float dt)
        {
            float k = Clamp01(w.t / w.life);
            float sc = w.s.Step(dt) * (1 - In(Clamp01((k - 0.86f) / 0.14f))) * w.k0;
            var rt = w.img.rectTransform;
            rt.anchoredPosition = w.p + new Vector2(Mathf.Sin(w.t * 31) * 0.8f * K, Mathf.Cos(w.t * 27) * 0.8f * K);
            rt.localEulerAngles = new Vector3(0, 0, (w.rot + Mathf.Sin(w.t * 6) * 0.03f) * Mathf.Rad2Deg);
            rt.localScale = new Vector3(sc, sc, 1);
        }

        void UpdateWords(float dt)
        {
            for (int i = words.Count - 1; i >= 0; i--)
            {
                var w = words[i];
                w.t += dt;
                if (w.t >= w.life || !w.img)
                {
                    if (w.img) w.img.enabled = false;
                    words.RemoveAt(i);
                    continue;
                }
                PlaceWord(w, dt);
            }
        }
    }
}

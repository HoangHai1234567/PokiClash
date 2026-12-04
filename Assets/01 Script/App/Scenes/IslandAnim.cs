// Lớp phần động trên ảnh đảo (sảnh: con của ảnh đảo "dao" trong Screens/Hub; đảo hệ: con của ảnh bản đồ trong Screens/Zone):
// đọc island_anim.json (ArtGen/Islands/compose_islands.py ghi; toạ độ tỉ lệ theo ảnh, cỡ tỉ lệ theo bề ngang ảnh) và sprite
// Islands/Anim/anim_<tên>. Mỗi món một kiểu chuyển động: khói bốc nở mờ dần, lửa lật hai hình, bánh răng xoay, chuông lắc rồi
// nghỉ, xoáy nước xoay kèm đinh ba nhấp nhô, bọt phập phồng, lấp lánh, lá rơi, gió cuộn, gợn nước, sóng trôi ngoài biển; sông
// dung nham và suối có đốm lửa / gợn nước chạy dọc. Chụp ảnh tĩnh (Theme.SetBoil(false)) thì đứng yên.
// Sảnh tự gắn theo key (world); màn đảo gọi Bind("zone_<hệ>") mỗi lần vào đảo. Mỗi hình động sinh từ prefab mục Items/HinhDong.
// Hạt dọc dòng chảy lấy cỡ theo bề rộng dòng (w trong json); gợn nước nằm dọc theo dòng.
// Đảo vùng đất (khoá land_<hệ>, ArtGen/Islands/land_thuy/m0/vat_dong.py, góp ý 2026-11-18 "đảo còn tĩnh"): hình rời cắt từ ảnh nền
// (khoá "a" là tên ảnh trong danh mục): drift mây trôi ngang vòng lại, glide hải âu lượn vòng elip, boat thuyền dập dềnh chòng chành
// trôi qua lại; rain mưa rơi xiên dưới mây giông; swirl xoáy nước không kèm đinh ba. "v": tốc trôi (bề ngang ảnh / giây) hoặc bán
// kính lượn (lần bề ngang hình). plume: cột khói / hơi nước nhiều múi (đảo Hỏa vùng đất): "c" màu đáy, "n" số múi, "l" đời múi
// (giây), "v" chiều gió (-1 trái, 1 phải). Nước chảy sảnh (flows, splash, rings, glint): IslandAnimNuoc.cs.
using System;
using System.Collections.Generic;
using PokiClash.Core;
using PokiClash.UI;
using UnityEngine;
using UnityEngine.UI;

namespace PokiClash
{
    public sealed partial class IslandAnim : MonoBehaviour
    {
        [SerializeField] TextAsset data; // Assets/03 Art/Islands/island_anim.json
        [SerializeField] Image itemPrefab; // Items/HinhDong: Image không nhận chạm, neo góc dưới trái
        [Tooltip("Gắn sẵn khi vào màn (sảnh: world); rỗng thì chờ Bind")]
        [SerializeField] string autoKey;

        // một món đang chạy: cập nhật theo thời gian
        abstract class Fx
        {
            public IslandAnim host;
            public abstract void Tick(float t);
        }

        readonly List<Fx> fx = new List<Fx>();
        // món động đứng yên (không trôi, lượn, dập dềnh) kèm chỗ và hình của nó: đảo vùng đất ẩn món nằm trong vùng boss chưa mở
        struct Spot
        {
            public Vector2 at;
            public List<Fx> fx;
            public List<Image> imgs;
        }
        readonly List<Spot> spots = new List<Spot>();
        readonly HashSet<Fx> off = new HashSet<Fx>();
        List<Image> collect; // hình sinh ra trong lúc dựng một món
        Dictionary<string, object> root;
        float clock;

        RectTransform Rt => (RectTransform)transform;

        // Dùng khi dựng prefab (Editor).
        public void Setup(TextAsset json, string key, Image item)
        {
            data = json;
            itemPrefab = item;
            autoKey = key;
        }

        void Start()
        {
            if (!string.IsNullOrEmpty(autoKey)) Bind(autoKey);
        }

        public void Bind(string key)
        {
            foreach (Transform c in transform) Destroy(c.gameObject);
            ClearFlows();
            taps.Clear(); // điểm chạm easter egg (IslandAnimTrung.cs): dọn trước khi dựng món, BindFlows không đụng tới
            fx.Clear();
            spots.Clear();
            off.Clear();
            if (!data || !itemPrefab || !App.Art) return;
            root ??= J.Obj(MiniJson.Parse(data.text));
            var entry = J.Obj(root, key);
            if (entry == null) return;
            int seed = 0;
            foreach (var o in J.Arr(entry, "items"))
            {
                var it = J.Obj(o);
                var p = new Vector2((float)J.Num(it, "x"), (float)J.Num(it, "y"));
                float s = (float)J.Num(it, "s");
                string k = J.Str(it, "k");
                int f0 = fx.Count;
                collect = new List<Image>();
                Add(k, p, s, seed++, it);
                if (k != "drift" && k != "glide" && k != "boat") spots.Add(new Spot { at = p, fx = fx.GetRange(f0, fx.Count - f0), imgs = collect });
                collect = null;
            }
            foreach (var o in J.Arr(entry, "rivers"))
            {
                var rv = J.Obj(o);
                var pts = new List<Vector2>();
                foreach (var q in J.Arr(rv, "pts"))
                {
                    var a = J.Arr(q);
                    pts.Add(new Vector2(Convert.ToSingle(a[0]), Convert.ToSingle(a[1])));
                }
                bool lava = J.Str(rv, "k") == "lava";
                float rw = (float)J.Num(rv, "w", lava ? 0.01 : 0.02);
                fx.Add(new Flow { host = this, path = pts, lava = lava, width = rw, items = NewImages(lava ? "embers" : "ripple", lava ? 7 : 6) });
            }
            BindFlows(entry); // ảnh phủ nước chảy (sảnh, IslandAnimNuoc.cs)
            // vành mây quanh mép ảnh (đảo vùng đất): che biển ngoài ảnh lệch tông, xỉn màu khi chiều tối (góp ý 2026-11-18)
            var frame = J.Obj(entry, "frame");
            if (frame != null) fx.Add(NewFrame(frame));
        }

        void Add(string k, Vector2 p, float s, int seed, Dictionary<string, object> it)
        {
            switch (k)
            {
                case "smoke": fx.Add(new Emitter { host = this, at = p, size = s, kind = k, life = 4f, items = NewImages("smoke_big", 4), alt = SpriteOf("smoke_small"), seed = seed }); break;
                case "plume":
                    {
                        var low = ColorUtility.TryParseHtmlString(J.Str(it, "c") ?? "", out var lc) ? lc : new Color(0.88f, 0.86f, 0.82f);
                        fx.Add(new Plume
                        {
                            host = this, at = p, size = s, seed = seed, life = (float)J.Num(it, "l", 3.8), wind = (float)J.Num(it, "v", 1),
                            items = NewImages("smoke_big", Mathf.Clamp((int)J.Num(it, "n", 7), 3, 12)), big = SpriteOf("smoke_big"),
                            small = SpriteOf("smoke_small"), low = low, high = Color.Lerp(low, Color.white, 0.65f),
                        });
                        break;
                    }
                case "flame": fx.Add(new Flame { host = this, at = p, size = s, img = NewImage("flame_a"), a = SpriteOf("flame_a"), b = SpriteOf("flame_b"), seed = seed }); break;
                case "gear": fx.Add(new Spin { host = this, at = p, size = s, img = NewImage("gear_big"), speed = -40 }); break;
                case "gear2": fx.Add(new Spin { host = this, at = p, size = s, img = NewImage("gear_small"), speed = 55 }); break;
                case "bell": fx.Add(new Bell { host = this, at = p, size = s, img = NewImage("bell"), seed = seed }); break;
                case "whirlpool":
                    fx.Add(new Spin { host = this, at = p, size = s, img = NewImage("whirlpool"), speed = -35 });
                    // "t": 0 = xoáy không kèm đinh ba (xoáy biển ở sảnh; đinh ba chỉ thuộc hồ xoáy đảo Thủy)
                    if (J.Num(it, "t", 1) > 0) fx.Add(new Bob { host = this, at = p, size = s * 0.42f, img = NewImage("trident") });
                    break;
                case "foam": fx.Add(new Pulse { host = this, at = p, size = s, img = NewImage("foam"), seed = seed }); break;
                case "ripple": fx.Add(new Pulse { host = this, at = p, size = s, img = NewImage("ripple"), seed = seed, slow = true }); break;
                case "sparkle": fx.Add(new Twinkle { host = this, at = p, size = s, img = NewImage("sparkle"), seed = seed }); break;
                case "leaf": fx.Add(new Emitter { host = this, at = p, size = s, kind = k, life = 5f, items = NewImages("leaf", 2), seed = seed }); break;
                case "wind": fx.Add(new Emitter { host = this, at = p, size = s, kind = k, life = 3.2f, items = NewImages("wind", 1), seed = seed }); break;
                case "wave": fx.Add(new Emitter { host = this, at = p, size = s, kind = k, life = 4.5f, items = NewImages("wave", 1), seed = seed }); break;
                case "swirl": fx.Add(new Spin { host = this, at = p, size = s, img = NewImage("whirlpool"), speed = -30, alpha = 0.8f }); break;
                case "rain": fx.Add(new Rain { host = this, at = p, size = s, items = NewImages("rain", 8), seed = seed }); break;
                case "drift": fx.Add(new Drift { host = this, at = p, size = s, img = NewArt(J.Str(it, "a")), speed = (float)J.Num(it, "v", 0.003), seed = seed }); break;
                case "glide": fx.Add(new Glide { host = this, at = p, size = s, img = NewArt(J.Str(it, "a")), radius = (float)J.Num(it, "v", 2), seed = seed }); break;
                case "boat": fx.Add(new Boat { host = this, at = p, size = s, img = NewArt(J.Str(it, "a")), seed = seed }); break;
                default: AddMore(k, p, s, seed, it); break; // bọt chân thác, vòng gợn, lấp lánh (IslandAnimNuoc.cs), easter egg sảnh (IslandAnimTrung.cs)
            }
        }

        // ẩn món động đứng yên ở chỗ hidden(at) trả true (at: tỉ lệ ảnh, y từ trên); null: hiện hết. Đảo vùng đất: vùng boss chưa mở
        // vẽ phác chì, không có lấp lánh, mưa, lá bay (ZoneSceneLand, 2026-11-18)
        public void HideWhere(Func<Vector2, bool> hidden)
        {
            off.Clear();
            foreach (var sp in spots)
            {
                bool h = hidden != null && hidden(sp.at);
                foreach (var img in sp.imgs)
                    if (img) img.gameObject.SetActive(!h);
                if (h) foreach (var f in sp.fx) off.Add(f);
            }
        }

        static Sprite SpriteOf(string n) => App.Art.Get("anim_" + n);

        Image NewImage(string n)
        {
            var img = Ui.Spawn(itemPrefab, transform);
            img.name = n;
            Theme.SetSprite(img, SpriteOf(n));
            collect?.Add(img);
            return img;
        }

        Frame NewFrame(Dictionary<string, object> o)
        {
            var arts = new List<string>();
            foreach (var a in J.Arr(o, "a")) arts.Add(a as string);
            if (arts.Count == 0) arts.Add("land_thuy_may_1");
            var f = new Frame { host = this, size = (float)J.Num(o, "s", 0.15), fill = Theme.Hex(J.Str(o, "fill", "#fdf5e7")) };
            // số hàng (trên dưới, hai bên), số đám mỗi hàng, khoảng hàng (lần bề ngang mây), tông từng hàng; thiếu khoá thì như bản cũ
            // (5 / 2 hàng, 16 đám, 0,36). Mây mềm (2026-11-28, ArtGen/Islands/may_mem_dao.py): 3 / 2 hàng, 13 / 9 đám to, khoảng 0,5;
            // hàng sát bản đồ trắng, ra ngoài xám dần (1 / 0,955 / 0,91), khối phủ cùng màu hàng ngoài
            var rows = J.Arr(o, "rows");
            var per = J.Arr(o, "n");
            f.rowsTB = rows.Count > 0 ? Convert.ToInt32(rows[0]) : 5;
            f.rowsSide = rows.Count > 1 ? Convert.ToInt32(rows[1]) : 2;
            int nTB = per.Count > 0 ? Convert.ToInt32(per[0]) : 16, nSide = per.Count > 1 ? Convert.ToInt32(per[1]) : 16;
            f.gap = (float)J.Num(o, "gap", 0.36);
            foreach (var t in J.Arr(o, "t")) f.tones.Add(Convert.ToSingle(t));
            // lùi thêm từng cạnh (trên, dưới, trái, phải; lần bề ngang mây) cho vành mây khỏi đè cờ ải sát mép ảnh (đảo Kim cạnh trái,
            // 2026-12-04; ArtGen/Islands/may_vung_nhuong.py tự tính)
            var push = J.Arr(o, "push");
            for (int i = 0; i < 4 && i < push.Count; i++) f.push[i] = Convert.ToSingle(push[i]);
            for (int i = 0; i < 4; i++)
            {
                var img = Ui.Spawn(itemPrefab, transform); // khối phủ ngoài vẽ trước, mây đè lên
                img.name = "may_phu";
                img.sprite = null;
                img.raycastTarget = false;
                f.fills[i] = img;
            }
            // hàng trong chạm mép ảnh; mỗi hàng đủ dài để phủ cả góc. Dựng theo hàng (hàng trong của cả bốn cạnh trước, hàng ngoài sau):
            // hàng ngoài xám vẽ đè hàng trong trắng như ảnh mẫu. Các hình mây chung một atlas (gộp lệnh vẽ)
            int maxRows = Mathf.Max(f.rowsTB, f.rowsSide);
            for (int row = 0; row < maxRows; row++)
                for (int side = 0; side < 4; side++)
                {
                    if (row >= (side < 2 ? f.rowsTB : f.rowsSide)) continue;
                    int count = side < 2 ? nTB : nSide;
                    for (int k = 0; k < count; k++)
                    {
                        int n = f.clouds.Count;
                        f.clouds.Add(new Frame.Cloud
                        {
                            img = NewArt(arts[n % arts.Count]), side = side, row = row, k = k, count = count,
                            jitter = new Vector2(Hash(n, 1) - 0.5f, Hash(n, 2) - 0.5f), scale = 0.85f + Hash(n, 3) * 0.3f, flip = Hash(n, 4) > 0.5f,
                            phase = Hash(n, 5) * 6.28f,
                        });
                    }
                }
            return f;
        }

        // hình rời của đảo vùng đất: tên ảnh trong danh mục (không có tiền tố anim_)
        Image NewArt(string art)
        {
            var img = Ui.Spawn(itemPrefab, transform);
            img.name = art ?? "art";
            Theme.SetSprite(img, string.IsNullOrEmpty(art) ? null : App.Art.Get(art));
            collect?.Add(img);
            return img;
        }

        Image[] NewImages(string n, int count)
        {
            var arr = new Image[count];
            for (int i = 0; i < count; i++) arr[i] = NewImage(n);
            return arr;
        }

        // toạ độ tỉ lệ (u, v từ trên) -> toạ độ trong lớp (neo góc dưới trái); cỡ tỉ lệ -> đơn vị lớp
        Vector2 P(Vector2 uv) => new Vector2(uv.x * Rt.rect.width, (1 - uv.y) * Rt.rect.height);
        float S(float s) => s * Rt.rect.width;

        static void Place(Image img, Vector2 pos, float w, float alpha = 1, float rot = 0, Vector2? scale = null)
        {
            var rt = img.rectTransform;
            var sp = img.sprite;
            float h = sp ? w * sp.rect.height / sp.rect.width : w;
            rt.sizeDelta = new Vector2(w, h);
            rt.anchoredPosition = pos;
            rt.localEulerAngles = new Vector3(0, 0, rot);
            rt.localScale = scale ?? Vector3.one;
            var c = img.color;
            c.a = Mathf.Clamp01(alpha);
            img.color = c;
        }

        void Update()
        {
            if (fx.Count == 0) return;
            // chụp ảnh tĩnh: đứng yên
            if (Shader.GetGlobalFloat("_PokiBoil") > 0.5f) clock += Mathf.Min(Time.unscaledDeltaTime, 0.1f);
            foreach (var f in fx)
                if (off.Count == 0 || !off.Contains(f)) f.Tick(clock);
        }

        static float Hash(int seed, int i) => Mathf.Repeat(Mathf.Sin(seed * 12.9898f + i * 78.233f) * 43758.547f, 1f);

        // ---------- các kiểu chuyển động ----------

        // cột khói / hơi nước (người dùng 2026-11-19: "làm mấy cái khói bốc lên thành anim đi cho sinh động"; luật khói vfx-petclash
        // mục 1b): cụm nhiều múi to nhỏ xen kẽ sinh dày, gối lên nhau; múi nở nhanh lúc rời miệng rồi chậm dần, bay lên, gió đẩy lệch,
        // tách cụm rồi mới mờ (không vụt tắt); hai tông: đáy đậm (low), đỉnh nhạt (high). Cỡ bằng localScale, sizeDelta chỉ đổi khi
        // đổi hình múi (đỡ dựng lại lưới).
        sealed class Plume : Fx
        {
            public Vector2 at;
            public float size, life, wind;
            public int seed;
            public Image[] items;
            public Sprite big, small;
            public Color low, high;
            public override void Tick(float t)
            {
                float w = host.S(size);
                var p0 = host.P(at);
                int n = items.Length;
                for (int i = 0; i < n; i++)
                {
                    float o = (float)i / n * life + Hash(seed, i) * 0.25f;
                    float age = Mathf.Repeat(t + o, life);
                    float k = age / life;
                    int gen = Mathf.FloorToInt((t + o) / life);
                    float r = Hash(seed, gen * 31 + i); // mỗi lượt một múi khác: cỡ, chỗ, góc
                    var img = items[i];
                    var sp = (i + gen) % 3 == 0 ? small : big;
                    if (img.sprite != sp) img.sprite = sp;
                    var rt = img.rectTransform;
                    var sd = new Vector2(w, sp ? w * sp.rect.height / sp.rect.width : w);
                    if (rt.sizeDelta != sd) rt.sizeDelta = sd;
                    float e = 1 - Mathf.Pow(1 - k, 1.8f); // bay nhanh lúc rời miệng rồi chậm dần
                    float rise = e * w * 2.0f;
                    // loe dần theo độ cao: gió đẩy lệch, mỗi múi lệch một phía, lắc nhẹ (cột không thẳng đứng như chuỗi bóng)
                    float drift = Mathf.Pow(k, 1.4f) * w * 0.9f * wind + Mathf.Sin(age * 1.5f + r * 6.3f) * w * 0.1f * (0.3f + k)
                                  + (r - 0.5f) * w * 0.5f * k;
                    float sc = (0.35f + 1.25f * (1 - Mathf.Pow(1 - k, 2f))) * (0.75f + 0.5f * r);
                    float a = k < 0.1f ? k / 0.1f : k < 0.45f ? 1 : 1 - Mathf.SmoothStep(0, 1, (k - 0.45f) / 0.55f);
                    var c = Color.Lerp(low, high, Mathf.SmoothStep(0, 1, Mathf.Min(1, k * 1.4f)));
                    c.a = a * 0.95f;
                    rt.anchoredPosition = p0 + new Vector2(drift, rise);
                    rt.localEulerAngles = new Vector3(0, 0, (r - 0.5f) * 30 + k * 20 * wind);
                    rt.localScale = new Vector3(sc, sc, 1);
                    img.color = c;
                }
            }
        }

        sealed class Spin : Fx
        {
            public Vector2 at;
            public float size, speed, alpha = 1;
            public Image img;
            public override void Tick(float t) => Place(img, host.P(at), host.S(size), alpha, t * speed);
        }

        // vành mây: mây phóng to xếp dọc bốn mép (nhiều hàng), khối màu ruột mây phủ kín bên ngoài; dập dềnh chậm; màu theo giờ (DayCycle.CloudTint)
        // nhân tông của hàng
        sealed class Frame : Fx
        {
            public sealed class Cloud
            {
                public Image img;
                public int side, row, k, count; // side: 0 trên, 1 dưới, 2 trái, 3 phải; count: số đám của hàng
                public Vector2 jitter;
                public float scale, phase;
                public bool flip;
            }

            public float size;
            public Color fill;
            public int rowsTB = 5, rowsSide = 2;
            public float gap = 0.36f; // khoảng hàng (lần bề ngang mây)
            public readonly List<float> tones = new List<float>(); // tông từng hàng (rỗng: trắng)
            public readonly float[] push = new float[4]; // lùi thêm từng cạnh: trên, dưới, trái, phải (lần bề ngang mây)
            public readonly Image[] fills = new Image[4];
            public readonly List<Cloud> clouds = new List<Cloud>();
            const float Far = 30000; // khối phủ ngoài trải xa (zoom ra hết vẫn kín)

            // hàng mây lùi ra ngoài mép (lần bề ngang mây)
            float RowOff(int row) => 0.04f + row * gap;
            float Tone(int row) => tones.Count == 0 ? 1 : tones[Mathf.Min(row, tones.Count - 1)];

            public override void Tick(float t)
            {
                var r = host.Rt.rect;
                float L = r.width, H = r.height, cw = size * L;
                var tint = DayCycle.CloudTint(DayCycle.Hour);
                var fc = fill * tint;
                fc.a = 1;
                // khối phủ bắt đầu sau hàng mây ngoài cùng
                float insetTB = cw * (RowOff(rowsTB - 1) + 0.05f), inset = cw * (RowOff(rowsSide - 1) + 0.04f);
                float iT = insetTB + push[0] * cw, iB = insetTB + push[1] * cw, iL = inset + push[2] * cw, iR = inset + push[3] * cw;
                Rect(fills[0], new Vector2(L * 0.5f, H + iT + Far * 0.5f), new Vector2(L + 2 * Far, Far), fc);
                Rect(fills[1], new Vector2(L * 0.5f, -iB - Far * 0.5f), new Vector2(L + 2 * Far, Far), fc);
                Rect(fills[2], new Vector2(-iL - Far * 0.5f, H * 0.5f), new Vector2(Far, H + 2 * Mathf.Max(iT, iB)), fc);
                Rect(fills[3], new Vector2(L + iR + Far * 0.5f, H * 0.5f), new Vector2(Far, H + 2 * Mathf.Max(iT, iB)), fc);
                foreach (var c in clouds)
                {
                    bool horiz = c.side < 2;
                    float span = horiz ? L + 2 * cw : H + 2 * cw, step = span / Mathf.Max(1, c.count - 1);
                    float along = -cw + c.k * step + c.jitter.x * step * 0.5f;
                    float off = (RowOff(c.row) + push[c.side]) * cw + c.jitter.y * cw * 0.12f; // ra ngoài mép
                    Vector2 p = c.side switch
                    {
                        0 => new Vector2(along, H + off),
                        1 => new Vector2(along, -off),
                        2 => new Vector2(-off, along),
                        _ => new Vector2(L + off, along),
                    };
                    p += new Vector2(Mathf.Sin(t * 0.3f + c.phase) * cw * 0.03f, Mathf.Sin(t * 0.45f + c.phase) * cw * 0.02f);
                    float w = cw * c.scale * (1f + c.row * 0.12f); // hàng ngoài mây to dần
                    Place(c.img, p, w, 1, 0, new Vector3(c.flip ? -1 : 1, 1, 1));
                    float tone = Tone(c.row);
                    c.img.color = new Color(tint.r * tone, tint.g * tone, tint.b * tone, 1);
                }
            }

            static void Rect(Image img, Vector2 center, Vector2 size, Color c)
            {
                var rt = img.rectTransform;
                rt.pivot = new Vector2(0.5f, 0.5f);
                rt.sizeDelta = size;
                rt.anchoredPosition = center;
                rt.localEulerAngles = Vector3.zero;
                rt.localScale = Vector3.one;
                img.color = c;
            }
        }

        // mây trôi ngang chậm, ra hết mép này thì vào lại từ mép kia; nhấp nhô rất nhẹ
        sealed class Drift : Fx
        {
            public Vector2 at;
            public float size, speed;
            public int seed;
            public Image img;
            public override void Tick(float t)
            {
                float L = host.Rt.rect.width, w = host.S(size);
                var p0 = host.P(at);
                float x = Mathf.Repeat(p0.x + t * speed * L + w, L + 2 * w) - w;
                Place(img, new Vector2(x, p0.y + Mathf.Sin(t * 0.45f + seed) * w * 0.04f), w);
                var c = DayCycle.CloudTint(DayCycle.Hour); // mây xỉn màu khi chiều tối
                c.a = img.color.a;
                img.color = c;
            }
        }

        // hải âu lượn vòng elip quanh chỗ cũ, quay đầu theo hướng bay, chao cánh theo nhịp
        sealed class Glide : Fx
        {
            public Vector2 at;
            public float size, radius;
            public int seed;
            public Image img;
            public override void Tick(float t)
            {
                float w = host.S(size), rx = w * radius, ry = rx * 0.35f;
                float period = 14f + Hash(seed, 3) * 8f;
                float a = t / period * Mathf.PI * 2 + seed * 1.7f;
                var pos = host.P(at) + new Vector2(Mathf.Cos(a) * rx, Mathf.Sin(a) * ry + Mathf.Sin(t * 3.1f + seed) * w * 0.06f);
                float dir = -Mathf.Sin(a); // hướng bay ngang: âm là sang trái (hình gốc nhìn sang trái)
                float flap = 1 + Mathf.Sin(t * 5.5f + seed) * 0.06f;
                Place(img, pos, w, 1, Mathf.Cos(a) * 7, new Vector3(dir < 0 ? flap : -flap, 1 / flap, 1));
            }
        }

        // thuyền: dập dềnh, chòng chành, trôi qua lại chậm quanh chỗ cũ
        sealed class Boat : Fx
        {
            public Vector2 at;
            public float size;
            public int seed;
            public Image img;
            public override void Tick(float t)
            {
                float w = host.S(size);
                img.rectTransform.pivot = new Vector2(0.5f, 0.25f); // chòng chành quanh mặt nước
                var pos = host.P(at) + new Vector2(Mathf.Sin(t * Mathf.PI * 2 / 38f + seed) * w * 0.45f, Mathf.Sin(t * 1.25f + seed) * w * 0.035f);
                Place(img, pos, w, 1, Mathf.Sin(t * 1.05f + 0.6f + seed) * 4f);
            }
        }

        // mưa: vệt rơi xiên trong ô dưới mây giông, mỗi vệt rơi 0,6 giây rồi sinh lại chỗ khác
        sealed class Rain : Fx
        {
            public Vector2 at;
            public float size;
            public int seed;
            public Image[] items;
            public override void Tick(float t)
            {
                float w = host.S(size);
                var p0 = host.P(at);
                const float life = 0.6f;
                for (int i = 0; i < items.Length; i++)
                {
                    float age = Mathf.Repeat(t + (float)i / items.Length * life, life);
                    int gen = Mathf.FloorToInt((t + (float)i / items.Length * life) / life);
                    float k = age / life;
                    float x = (Hash(seed, gen * 31 + i) - 0.5f) * w;
                    var pos = p0 + new Vector2(x + k * w * 0.12f, w * 0.25f - k * w * 0.7f);
                    Place(items[i], pos, w * 0.05f, Mathf.Sin(k * Mathf.PI) * 0.85f, 12);
                }
            }
        }

        // đinh ba giữa xoáy: nhấp nhô, nghiêng nhẹ
        sealed class Bob : Fx
        {
            public Vector2 at;
            public float size;
            public Image img;
            public override void Tick(float t)
            {
                float w = host.S(size);
                Place(img, host.P(at) + new Vector2(0, w * 0.35f + Mathf.Sin(t * 2.2f) * w * 0.08f), w, 1, Mathf.Sin(t * 1.3f) * 5);
            }
        }

        // chuông: lắc quanh móc treo 1,6 s rồi nghỉ, chu kỳ 4 s
        sealed class Bell : Fx
        {
            public Vector2 at;
            public float size;
            public int seed;
            public Image img;
            public override void Tick(float t)
            {
                img.rectTransform.pivot = new Vector2(0.5f, 1f);
                float w = host.S(size);
                float ph = Mathf.Repeat(t + seed * 1.7f, 4f);
                float ang = ph < 1.6f ? Mathf.Sin(ph * Mathf.PI * 2 / 0.55f) * 16 * Mathf.Sin(ph / 1.6f * Mathf.PI) : 0;
                var sp = img.sprite;
                float h = sp ? w * sp.rect.height / sp.rect.width : w;
                Place(img, host.P(at) + new Vector2(0, h * 0.5f), w, 1, ang);
            }
        }

        // lửa: lật giữa hai hình, phồng nhẹ
        sealed class Flame : Fx
        {
            public Vector2 at;
            public float size;
            public int seed;
            public Image img;
            public Sprite a, b;
            public override void Tick(float t)
            {
                int k = Mathf.FloorToInt(t / 0.16f + seed);
                img.sprite = (k & 1) == 0 ? a : b;
                img.rectTransform.pivot = new Vector2(0.5f, 0.15f);
                float sy = 1 + Mathf.Sin(t * 9 + seed) * 0.08f;
                Place(img, host.P(at), host.S(size), 1, 0, new Vector3(1, sy, 1));
            }
        }

        // bọt, gợn nước tại chỗ: phập phồng
        sealed class Pulse : Fx
        {
            public Vector2 at;
            public float size;
            public int seed;
            public bool slow;
            public Image img;
            public override void Tick(float t)
            {
                float ph = Mathf.Sin(t * (slow ? 2.2f : 4f) + seed);
                float k = 1 + ph * (slow ? 0.12f : 0.08f);
                Place(img, host.P(at), host.S(size), slow ? 0.55f + 0.35f * ph : 0.8f + 0.2f * ph, 0, new Vector3(k, k, 1));
            }
        }

        // lấp lánh: hiện, xoay, tắt; mỗi lần hiện lệch chỗ một chút
        sealed class Twinkle : Fx
        {
            public Vector2 at;
            public float size;
            public int seed;
            public Image img;
            public override void Tick(float t)
            {
                float period = 2.2f + Hash(seed, 0);
                float tt = t + Hash(seed, 1) * period;
                int n = Mathf.FloorToInt(tt / period);
                float ph = Mathf.Repeat(tt, period);
                float k = ph < 0.7f ? Mathf.Sin(ph / 0.7f * Mathf.PI) : 0;
                float w = host.S(size);
                var off = new Vector2(Hash(seed, n) - 0.5f, Hash(seed, n + 99) - 0.5f) * w * 0.8f;
                Place(img, host.P(at) + off, w, k, ph * 120, new Vector3(k, k, 1));
            }
        }

        // khói, lá, gió, sóng: hạt sinh lần lượt, sống life giây
        sealed class Emitter : Fx
        {
            public Vector2 at;
            public float size, life;
            public string kind;
            public int seed;
            public Image[] items;
            public Sprite alt;
            public override void Tick(float t)
            {
                float w = host.S(size);
                for (int i = 0; i < items.Length; i++)
                {
                    float age = Mathf.Repeat(t + (float)i / items.Length * life + Hash(seed, i) * 0.3f, life);
                    float k = age / life;
                    int gen = Mathf.FloorToInt((t + (float)i / items.Length * life) / life);
                    var img = items[i];
                    var p0 = host.P(at);
                    switch (kind)
                    {
                        case "smoke":
                            if (alt) img.sprite = (gen + i) % 2 == 0 ? alt : SpriteOf("smoke_big");
                            float sc = 0.45f + k * 1.1f;
                            float al = k < 0.2f ? k / 0.2f : 1 - (k - 0.2f) / 0.8f;
                            Place(img, p0 + new Vector2(Mathf.Sin(age * 1.4f + i) * w * 0.18f + k * w * 0.3f, k * w * 2.2f), w * sc, al * 0.9f);
                            break;
                        case "leaf":
                            var start = new Vector2(Hash(seed, gen * 7 + i) - 0.5f, Hash(seed, gen * 13 + i) - 0.5f) * w * 3;
                            Place(img, p0 + start + new Vector2(Mathf.Sin(age * 2.4f + i) * w * 0.6f, -age * w * 0.9f), w,
                                k > 0.7f ? (1 - k) / 0.3f : Mathf.Min(1, k * 6), Mathf.Sin(age * 2.4f + i) * 45);
                            break;
                        case "wind":
                            Place(img, p0 + new Vector2((k - 0.5f) * w * 1.2f, Mathf.Sin(age * 3) * w * 0.08f), w, Mathf.Sin(k * Mathf.PI) * 0.9f);
                            break;
                        case "wave":
                            var drift = new Vector2(Hash(seed, gen) - 0.5f, Hash(seed, gen + 5) - 0.5f) * w * 1.5f;
                            float wx = 0.8f + 0.2f * Mathf.Sin(k * Mathf.PI);
                            Place(img, p0 + drift + new Vector2(k * w * 0.5f, 0), w, Mathf.Sin(k * Mathf.PI) * 0.85f, 0, new Vector3(wx, wx, 1));
                            break;
                    }
                }
            }
        }

        // dòng chảy: hạt chạy dọc đường từ đầu tới cuối, mờ ở hai đầu; dung nham nhấp nháy, chậm hơn
        sealed class Flow : Fx
        {
            public List<Vector2> path;
            public bool lava;
            public float width; // bề rộng dòng, tỉ lệ theo bề ngang ảnh
            public Image[] items;
            float[] cum;

            public override void Tick(float t)
            {
                if (path.Count < 2) return;
                var pts = new Vector2[path.Count];
                for (int i = 0; i < pts.Length; i++) pts[i] = host.P(path[i]);
                if (cum == null || cum.Length != pts.Length) cum = new float[pts.Length];
                cum[0] = 0;
                for (int i = 1; i < pts.Length; i++) cum[i] = cum[i - 1] + Vector2.Distance(pts[i - 1], pts[i]);
                float len = cum[pts.Length - 1];
                if (len < 1) return;
                // dung nham: json chỉ đo lõi vàng sáng nên nhân rộng; gợn nước dài bằng bề rộng suối
                float w = host.Rt.rect.width * Mathf.Max(0.006f, width) * (lava ? 2.4f : 1.1f);
                float period = len / (host.Rt.rect.width * (lava ? 0.035f : 0.075f)); // tốc độ chảy theo bề ngang ảnh mỗi giây
                for (int i = 0; i < items.Length; i++)
                {
                    float u = Mathf.Repeat(t / period + (float)i / items.Length, 1f);
                    float d = u * len;
                    int j = 1;
                    while (j < pts.Length - 1 && cum[j] < d) j++;
                    float seg = Mathf.Max(0.001f, cum[j] - cum[j - 1]);
                    var pos = Vector2.Lerp(pts[j - 1], pts[j], (d - cum[j - 1]) / seg);
                    var dir = pts[j] - pts[j - 1];
                    float alpha = Mathf.Sin(u * Mathf.PI);
                    if (lava) alpha *= 0.7f + 0.3f * Mathf.Sin(t * 11 + i * 2.3f);
                    float rot = lava ? 0 : Mathf.Atan2(dir.y, dir.x) * Mathf.Rad2Deg; // nét gợn nằm dọc theo dòng
                    Place(items[i], pos, w, lava ? alpha : alpha * 0.85f, rot);
                }
            }
        }
    }
}

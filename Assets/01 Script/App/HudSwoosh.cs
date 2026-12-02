// Giao diện sảnh lướt vào lúc hết màn tải (người dùng 2026-12-02: "phần UI từ boot làm nó di chuyển từ 2 bên swoosh vào kiểu nhanh xong
// phanh gấp, squash 1 chút kiểu bị ép vì nhanh quá"). ShipVoyage.BootEnd gọi Play ngay trước khung thanh trên hiện lên trên dải mây.
// - Ô lướt: các ô của thanh Hud (thanh EXP, sao cấp, banner, nút ≡); hàng nút đáy và cột công trình (LobbyDock); ô AFK và cột ưu đãi
//   (HubShop). Ô nằm lệch trái bay từ mép trái, lệch phải bay từ mép phải; ô giữa đáy (kệ gỗ, nút Máy Bi, băng keo) trồi từ dưới lên.
// - Mọi ô cùng hướng đi một quãng bằng nhau (đủ đưa ô xa nhất ra khỏi màn), nên các ô chồng nhau (sao cấp trên thanh EXP, băng keo dưới
//   nút Máy Bi) đi liền một khối.
// - Nhịp từng ô: bay rất nhanh (~4000 đơn vị UI/giây, tới sát chỗ đậu vẫn còn ~70 % tốc độ), phanh gấp, trượt quá chỗ đậu vài đơn vị rồi
//   về. Lúc bay giãn dọc hướng đi (vệt nhoè); lúc phanh ép lại dọc hướng đi và bè ra hai bên quanh MÉP TRƯỚC, rồi nảy về 1.
// - Thứ tự: ô trên xuống dưới nối nhau (trễ theo khoảng cách từ mép trên); kệ đáy và nút Máy Bi trồi lên sớm, rồi nút đáy hai bên lướt
//   vào như chia bài (ô trong trước, ô ngoài sau, khỏi chồng nhau lúc bay).
// - Chạy ở LateUpdate và cộng độ lệch lên chỗ gốc. Script khác ghi chỗ / cỡ của ô giữa chừng (LobbyDock.StackSide đặt y, nút AFK nhún)
//   thì lấy giá trị đó làm gốc mới theo từng trục, không đè. Xong thì trả đúng chỗ, cỡ gốc.
// Thử: menu "PokiClash/Thử/Giao diện/Sảnh: UI lướt vào từ hai bên (đang Play)" (thường / chậm 0,25×).
using System.Collections.Generic;
using PokiClash.UI;
using UnityEngine;
using UnityEngine.UI;

namespace PokiClash
{
    public sealed class HudSwoosh : MonoBehaviour
    {
        const float Speed = 4000, TMin = 0.12f, TMax = 0.2f, Margin = 40; // tốc độ bay (đơn vị UI/giây), thời gian bay, chừa ngoài mép
        const float Stretch = 0.16f, StretchW = 0.08f; // lúc bay: dọc hướng đi +16 %, ngang −8 %
        const float Squash = 0.15f, SquashW = 0.1f; // lúc phanh: dọc hướng đi −15 %, ngang +10 %
        const float SquashIn = 0.035f; // từ giãn sang ép trong ~2 khung
        const float SquashHz = 5f, SquashDamp = 12f; // nảy về: một nhịp giãn nhẹ rồi tắt
        const float SkidMax = 22, SkidK = 0.04f, SkidHz = 6f, SkidDamp = 16f; // trượt quá chỗ đậu
        const float Settle = 0.36f; // sau lúc phanh bao lâu thì trả gốc
        const float BottomBand = 330; // ô có tâm cách đáy dưới mức này là hàng nút đáy
        const float TopCascade = 0.4f, RiseDelay = 0.04f, DealDelay = 0.13f, DealStep = 0.05f;

        enum Side { Left, Right, Bottom, Top }

        sealed class Item
        {
            public RectTransform rt;
            public Side side;
            public Vector2 dir; // hướng đi trong hệ cha (đơn vị)
            public float dist, skid; // quãng bay, độ trượt quá (hệ cha)
            public float delay, dur;
            public bool wide; // ô gần hết bề ngang (kệ gỗ): không co bề ngang, ép nhẹ
            public Vector2 min, max, center; // khung ô trên canvas gốc
            public Vector2 pivotC; // gốc xoay của ô trên canvas gốc
            public Vector2 anchorOff; // điểm tựa co giãn (mép trước của khối) trừ gốc xoay, hệ cha
            public int group;
            public Vector2 basePos, lastPos;
            public Vector3 baseScale, lastScale;
        }

        static HudSwoosh I;
        public static bool Running => I && I.items.Count > 0;

        readonly List<Item> items = new List<Item>();
        float t, rate = 1;

        // cho giao diện sảnh lướt vào (slow < 1: chạy chậm để soi)
        public static void Play(float slow = 1)
        {
            var bars = App.Bars;
            if (!bars) return;
            if (!I)
            {
                I = bars.GetComponent<HudSwoosh>();
                if (!I) I = bars.gameObject.AddComponent<HudSwoosh>();
            }
            I.Begin(bars, slow);
        }

        // trả mọi ô về gốc ngay (màn khác cần giao diện đứng yên)
        public static void Stop()
        {
            if (I) I.Restore();
        }

        void OnDisable() => Restore();

        void OnDestroy()
        {
            Restore();
            if (I == this) I = null;
        }

        void Begin(TopBars bars, float slow)
        {
            Restore();
            rate = Mathf.Clamp(slow, 0.05f, 1);
            t = 0;
            var canvas = bars.GetComponentInParent<Canvas>();
            if (!canvas) return;
            var root = (RectTransform)canvas.rootCanvas.transform;
            Collect(bars);
            if (items.Count == 0) return;
            Layout(root);
            App.Audio?.Play("whoosh", 0.55f, 1.35f);
            Apply(); // khung đầu: mọi ô đã ở ngoài màn trước khi canvas vẽ
        }

        // ---------- lấy ô ----------

        readonly List<RectTransform> found = new List<RectTransform>();

        void Collect(TopBars bars)
        {
            found.Clear();
            // thanh Hud: banner là con trực tiếp của Hud
            var hud = bars.Banner ? bars.Banner.parent : bars.transform.Find("Hud");
            if (hud && hud.gameObject.activeInHierarchy) Children(hud);
            // hàng nút đáy, cột công trình
            var dock = LobbyDock.I;
            if (dock && dock.Visible)
                foreach (Transform group in dock.transform)
                    if (group.gameObject.activeInHierarchy) Children(group);
            // ô AFK, cột ưu đãi (nhóm "nhom" không có hình: lấy từng ô trong nó)
            var pc = bars.GetComponentInParent<PokiCanvas>(true);
            var shop = pc ? pc.GetComponentInChildren<HubShop>(false) : null;
            if (shop && shop.isActiveAndEnabled)
                foreach (Transform c in shop.transform)
                {
                    if (!c.gameObject.activeInHierarchy) continue;
                    if (c.GetComponent<Graphic>()) Add(c);
                    else Children(c);
                }
            foreach (var rt in found)
                items.Add(new Item
                {
                    rt = rt,
                    basePos = rt.anchoredPosition,
                    lastPos = rt.anchoredPosition,
                    baseScale = rt.localScale,
                    lastScale = rt.localScale,
                });
        }

        void Children(Transform parent)
        {
            foreach (Transform c in parent) Add(c);
        }

        void Add(Transform c)
        {
            if (!c.gameObject.activeInHierarchy || !(c is RectTransform rt)) return;
            if (!c.GetComponentInChildren<Graphic>(false)) return; // khung trống (khoảng giãn)
            if (!found.Contains(rt)) found.Add(rt);
        }

        // ---------- hướng, quãng, nhịp ----------

        static readonly Vector3[] corners = new Vector3[4];

        void Layout(RectTransform root)
        {
            var R = root.rect;
            var need = new float[4];
            for (int i = 0; i < items.Count; i++)
            {
                var it = items[i];
                it.rt.GetWorldCorners(corners);
                Vector2 mn = new Vector2(float.MaxValue, float.MaxValue), mx = -mn;
                foreach (var w in corners)
                {
                    Vector2 p = root.InverseTransformPoint(w);
                    mn = Vector2.Min(mn, p);
                    mx = Vector2.Max(mx, p);
                }
                it.min = mn;
                it.max = mx;
                it.pivotC = root.InverseTransformPoint(it.rt.position);
                var c = (mn + mx) / 2;
                it.center = c;
                float cx = c.x - R.center.x;
                it.side = Mathf.Abs(cx) > R.width * 0.12f ? (cx < 0 ? Side.Left : Side.Right) : c.y < R.center.y ? Side.Bottom : Side.Top;
                it.wide = mx.x - mn.x > R.width * 0.8f;
                float n = it.side switch
                {
                    Side.Left => mx.x - R.xMin,
                    Side.Right => R.xMax - mn.x,
                    Side.Bottom => mx.y - R.yMin,
                    _ => R.yMax - mn.y,
                };
                need[(int)it.side] = Mathf.Max(need[(int)it.side], n + Margin);
            }
            // nút đáy hai bên: chia như chia bài, ô trong (xa mép nguồn) trước
            var deal = new List<Item>[2] { new List<Item>(), new List<Item>() };
            foreach (var it in items)
                if ((it.side == Side.Left || it.side == Side.Right) && it.center.y - R.yMin < BottomBand)
                    deal[(int)it.side].Add(it);
            deal[0].Sort((a, b) => b.center.x.CompareTo(a.center.x));
            deal[1].Sort((a, b) => a.center.x.CompareTo(b.center.x));
            foreach (var it in items)
            {
                float d = need[(int)it.side];
                var parent = it.rt.parent;
                float k = parent ? root.lossyScale.x / Mathf.Max(1e-6f, parent.lossyScale.x) : 1;
                it.dir = it.side switch
                {
                    Side.Left => Vector2.right,
                    Side.Right => Vector2.left,
                    Side.Bottom => Vector2.up,
                    _ => Vector2.down,
                };
                it.dist = d * k;
                it.skid = Mathf.Min(SkidMax, d * SkidK) * k;
                it.dur = Mathf.Clamp(d / Speed, TMin, TMax);
                int deal0 = it.side <= Side.Right ? deal[(int)it.side].IndexOf(it) : -1;
                if (it.side == Side.Bottom) it.delay = RiseDelay;
                else if (it.side == Side.Top) it.delay = 0;
                else if (deal0 >= 0) it.delay = DealDelay + DealStep * deal0;
                else it.delay = TopCascade * (R.yMax - it.center.y) / Mathf.Max(1, R.height);
            }
            Group(root);
        }

        // ô chồng nhau cùng hướng, cùng lúc (sao cấp trên đầu thanh EXP, băng keo dưới nút Máy Bi) thành một khối: cùng trễ, cùng điểm tựa co
        // giãn ở mép trước của cả khối, nên lúc giãn / ép chúng vẫn dính nhau (mỗi ô co quanh mép riêng thì sao trượt khỏi đầu thanh ~80 đơn vị)
        void Group(RectTransform root)
        {
            int n = items.Count;
            var up = new int[n];
            for (int i = 0; i < n; i++) up[i] = i;
            int Find(int i)
            {
                while (up[i] != i) i = up[i] = up[up[i]];
                return i;
            }
            for (int i = 0; i < n; i++)
            for (int j = i + 1; j < n; j++)
            {
                Item a = items[i], b = items[j];
                if (a.side != b.side || a.wide || b.wide || Mathf.Abs(a.delay - b.delay) > 0.03f) continue;
                if (a.min.x > b.max.x + 2 || b.min.x > a.max.x + 2 || a.min.y > b.max.y + 2 || b.min.y > a.max.y + 2) continue;
                up[Find(i)] = Find(j);
            }
            var gMin = new Vector2[n];
            var gMax = new Vector2[n];
            var gDelay = new float[n];
            for (int i = 0; i < n; i++)
            {
                gMin[i] = new Vector2(float.MaxValue, float.MaxValue);
                gMax[i] = -gMin[i];
                gDelay[i] = float.MaxValue;
            }
            for (int i = 0; i < n; i++)
            {
                int g = items[i].group = Find(i);
                gMin[g] = Vector2.Min(gMin[g], items[i].min);
                gMax[g] = Vector2.Max(gMax[g], items[i].max);
                gDelay[g] = Mathf.Min(gDelay[g], items[i].delay);
            }
            foreach (var it in items)
            {
                int g = it.group;
                it.delay = gDelay[g];
                Vector2 lo = gMin[g], hi = gMax[g], mid = (lo + hi) / 2;
                var a = it.dir.y == 0
                    ? new Vector2(it.dir.x > 0 ? hi.x : lo.x, mid.y)
                    : new Vector2(mid.x, it.dir.y > 0 ? hi.y : lo.y);
                var parent = it.rt.parent;
                float k = parent ? root.lossyScale.x / Mathf.Max(1e-6f, parent.lossyScale.x) : 1;
                it.anchorOff = (a - it.pivotC) * k;
            }
        }

        // ---------- mỗi khung ----------

        void LateUpdate()
        {
            if (items.Count == 0) return;
            t += Mathf.Min(Time.unscaledDeltaTime, 1f / 30) * rate; // khựng một khung lúc nạp thì chậm lại, không nhảy cóc
            Apply();
        }

        void Apply()
        {
            bool live = false;
            for (int i = 0; i < items.Count; i++)
            {
                var it = items[i];
                if (!it.rt) continue;
                Follow(it);
                float lt = t - it.delay;
                if (lt > it.dur + Settle)
                {
                    Put(it, Vector2.zero, Vector3.one);
                    continue;
                }
                live = true;
                float along; // dời dọc hướng đi so với chỗ đậu (âm: chưa tới)
                float sA, sP; // tỉ lệ dọc hướng đi / ngang hướng đi
                if (lt < it.dur)
                {
                    float u = Mathf.Max(0, lt) / it.dur;
                    float p = u * (1.3f - 0.3f * u); // tốc độ 1,3 → 0,7: tới sát chỗ đậu vẫn nhanh
                    along = -it.dist * (1 - p);
                    sA = 1 + Stretch;
                    sP = 1 - StretchW;
                }
                else
                {
                    float s = lt - it.dur;
                    along = it.skid * Mathf.Sin(s * SkidHz * 2 * Mathf.PI) * Mathf.Exp(-s * SkidDamp);
                    if (s < SquashIn)
                    {
                        float k = s / SquashIn;
                        k = k * k * (3 - 2 * k);
                        sA = Mathf.Lerp(1 + Stretch, 1 - Squash, k);
                        sP = Mathf.Lerp(1 - StretchW, 1 + SquashW, k);
                    }
                    else
                    {
                        float s2 = s - SquashIn;
                        float q = Mathf.Cos(s2 * SquashHz * 2 * Mathf.PI) * Mathf.Exp(-s2 * SquashDamp);
                        sA = 1 - Squash * q;
                        sP = 1 + SquashW * q;
                    }
                }
                if (it.wide)
                {
                    sP = 1; // kệ gỗ tràn hai mép: co ngang là hở đầu kệ
                    sA = 1 + (sA - 1) * 0.5f;
                }
                // tỉ lệ quanh MÉP TRƯỚC của khối (dọc hướng đi) và giữa khối (ngang): gốc xoay của ô dời theo phép co quanh điểm tựa
                bool horiz = it.dir.y == 0;
                float sx = horiz ? sA : sP, sy = horiz ? sP : sA;
                var shift = new Vector2(it.anchorOff.x * (1 - sx), it.anchorOff.y * (1 - sy));
                Put(it, it.dir * along + shift, new Vector3(sx, sy, 1));
            }
            if (!live) Finish();
        }

        // script khác vừa ghi chỗ / cỡ (khác cái mình ghi khung trước): lấy làm gốc mới, theo từng trục
        static void Follow(Item it)
        {
            var cur = it.rt.anchoredPosition;
            if (Mathf.Abs(cur.x - it.lastPos.x) > 0.01f) it.basePos.x = cur.x;
            if (Mathf.Abs(cur.y - it.lastPos.y) > 0.01f) it.basePos.y = cur.y;
            var cs = it.rt.localScale;
            if ((cs - it.lastScale).sqrMagnitude > 1e-8f) it.baseScale = cs;
        }

        static void Put(Item it, Vector2 off, Vector3 scale)
        {
            it.rt.anchoredPosition = it.basePos + off;
            it.rt.localScale = Vector3.Scale(it.baseScale, scale);
            it.lastPos = it.rt.anchoredPosition;
            it.lastScale = it.rt.localScale;
        }

        void Finish()
        {
            items.Clear();
        }

        void Restore()
        {
            foreach (var it in items)
                if (it.rt)
                {
                    Follow(it);
                    Put(it, Vector2.zero, Vector3.one);
                }
            items.Clear();
        }
    }
}

// Thanh tải sakuga, theo <sakuga-progress> của repo sakuga-vfx (MIT): một đám mây giông 12 múi cưỡi trên mép phần đầy, to dần theo tiến
// độ, các múi phồng lần lượt nên trông như cuộn tới; mây vụn bứt khỏi đuôi, vạch tốc độ, nêm nhấn; RUMBLE một lần khi đi được 30–90 %;
// đầy thì sao va chạm lớn + nhỏ, mảnh pha lê toả tròn, vòng bụi, BAM!, dấu ✓ nảy lên trên thanh, chữ % nảy. Phần đầy chạy theo tiến độ
// đã làm mịn (không nhảy theo số tải). Bỏ "mặt đất + sỏi" của repo (màn tải của game có chữ % và mẹo ngay dưới thanh).
// Số đo theo px CSS của repo, quy đổi theo chiều cao lõi thanh (repo cao 38 px). Màu theo theme (lớp SakugaFx).
// Đang dùng: màn tải lúc mở game (ShipVoyage, thanh "khung/loi" của ChuyenTau; menu "PokiClash/Prefab/Giao diện chung/Sakuga: ...").
using System;
using System.Collections.Generic;
using TMPro;
using UnityEngine;
using UnityEngine.UI;
using Random = UnityEngine.Random;

namespace PokiClash.UI
{
    public sealed class SakugaProgress : MonoBehaviour, ISakugaPainter
    {
        // múi mây giông: (x, y, bán kính) theo cỡ S, y âm = phía trên (như repo)
        static readonly Vector3[] Lobes =
        {
            new Vector3(0, -0.95f, 1), new Vector3(0.78f, -0.55f, 0.74f), new Vector3(-0.72f, -0.78f, 0.72f), new Vector3(0.36f, -1.7f, 0.7f),
            new Vector3(-0.4f, -1.62f, 0.62f), new Vector3(1.1f, -1.32f, 0.52f), new Vector3(-1.18f, -0.28f, 0.52f), new Vector3(0.62f, 0.3f, 0.5f),
            new Vector3(-0.86f, 0.5f, 0.52f), new Vector3(-1.5f, 0.82f, 0.38f), new Vector3(-2.05f, 1.0f, 0.24f), new Vector3(0.16f, 0.72f, 0.4f),
        };

        [SerializeField] RectTransform bar; // lõi thanh (vùng phần đầy)
        [SerializeField] Image fill; // Image Filled ngang
        [SerializeField] TextMeshProUGUI pct;

        public Action OnDone;

        float p, goal, t, acc, spd;
        bool done, said, dismissed;
        Vector2[] lobePh; // pha, tốc
        readonly SkSpring size = new SkSpring(0, 90, 13), lag = new SkSpring(0, 120, 16), ck = new SkSpring(0, 260, 13), tag = new SkSpring(1, 500, 13);
        readonly List<Vector3> cs = new List<Vector3>();
        readonly List<Vector2> line = new List<Vector2>();
        SakugaFx fx;
        string lastPct;

        public float Value => p;
        public bool Done => done;

        // Dùng khi nướng prefab (Editor).
        public void Setup(RectTransform barRect, Image fillImage, TextMeshProUGUI pctText)
        {
            bar = barRect;
            fill = fillImage;
            pct = pctText;
        }

        // tiến độ đích 0..1; lùi lại thì xoá trạng thái xong (như repo)
        public void Set(float n)
        {
            n = Mathf.Clamp01(n);
            if (done && n >= 1) return;
            if (n < p - 0.001f)
            {
                Clear();
                p = n;
            }
            goal = n;
        }

        public void ResetBar()
        {
            Clear();
            p = goal = 0;
            dismissed = false;
            size.Snap(0);
            ck.Snap(0);
            Apply(0);
        }

        // màn tải mờ đi: dấu ✓ và mây co lại
        public void Dismiss() => dismissed = true;

        void Clear()
        {
            done = false;
            said = false;
        }

        void OnEnable() => Hook();

        // pha, tốc phồng của từng múi (khởi tạo lười: ngoài Play OnEnable không chạy)
        void Init()
        {
            if (lobePh != null) return;
            lobePh = new Vector2[Lobes.Length];
            for (int i = 0; i < Lobes.Length; i++) lobePh[i] = new Vector2(Random.Range(0, 6.28f), Random.Range(1.4f, 2.6f));
        }

        void OnDisable()
        {
            if (fx) fx.RemovePainter(this);
        }

        void Hook()
        {
            if (fx && fx.isActiveAndEnabled) return;
            fx = SakugaFx.For(this);
            if (fx) fx.AddPainter(this);
        }

        public bool Busy => isActiveAndEnabled && bar && (size.x > 0.02f || size.to > 0 || ck.x > 0.02f || ck.to > 0);

        float U => bar ? bar.rect.height / 38f * (fx ? fx.ScaleOf(bar) : 1) : 1; // đơn vị lớp trên 1 px CSS
        float Kp => U / SakugaFx.K; // hệ số cho tham số cỡ của SakugaFx (tính theo px CSS × K)

        void Update() => Step(Time.unscaledDeltaTime);

        // một bước đồng hồ (Update gọi; menu xem trước trong Editor gọi tay); chép frame(dt) của repo
        public void Step(float dt)
        {
            dt = Mathf.Min(dt, 0.034f);
            Init();
            Hook();
            t += dt;
            float was = p;
            if (!done && p < goal) p = Mathf.Min(goal, p + dt * Mathf.Clamp((goal - p) * 3, 0.12f, 0.9f));
            spd = Mathf.Lerp(spd, dt > 0 ? (p - was) / dt : 0, Mathf.Min(1, dt * 8));
            if (fx && bar)
            {
                float u = U, k = Kp;
                var c = fx.At(bar);
                var r = bar.rect;
                float w = r.width * fx.ScaleOf(bar), h = r.height * fx.ScaleOf(bar), L = c.x - w / 2, top = c.y + h / 2;
                float lead = L + (4 + (w / u - 8) * p) * u;
                if (!done)
                {
                    // mây vụn bứt khỏi đuôi đám mây, vạch tốc độ
                    if (p > 0.06f && spd > 0.02f)
                    {
                        acc += dt * (4 + spd * 60);
                        while (acc > 1)
                        {
                            acc -= 1;
                            float S = 10 + 25 * Mathf.Sqrt(p);
                            if (Random.value < 0.5f)
                                fx.Puff(new Vector2(lead - S * Random.Range(0.9f, 1.6f) * u, top + S * Random.Range(0.1f, 0.9f) * u), 2,
                                    (Random.Range(3f, 5.5f) + p * 3) * k, new Vector2(-Random.Range(40f, 90f), -Random.Range(-12f, 4f)) * k, Random.Range(0.4f, 0.7f));
                            else
                                fx.Lines(new Vector2(lead - S * 1.4f * u, top + S * Random.Range(0.2f, 1.3f) * u), 1, Mathf.PI, (30 + spd * 160) * k, 3 * k, 0.3f);
                            if (Random.value < 0.16f) fx.Ticks(new Vector2(lead + S * 1.1f * u, top + S * 1.5f * u), 3, 4 * k, 8 * k, 0.7f, 0.35f);
                        }
                    }
                    if (!said && p > 0.3f && p < 0.9f)
                    {
                        said = true;
                        fx.Word(SkWord.Rumble, new Vector2(c.x - 34 * u, top + 66 * u), 150 * k, 0.1f, 2.9f);
                        fx.Ticks(new Vector2(c.x + 52 * u, top + 84 * u), 2, 4 * k, 10 * k, 0.5f, 0.6f);
                        fx.Ticks(new Vector2(L + 8 * u, top + 40 * u), 2, 4 * k, 10 * k, Mathf.PI - 0.3f, 0.6f);
                    }
                }
                if (!done && p >= 1)
                {
                    // đầy: sao va chạm, mảnh toả tròn, vòng bụi, BAM!
                    done = true;
                    float R = c.x + w / 2;
                    fx.Burst(new Vector2(R - 74 * u, c.y), 70 * k, 15, 0.5f);
                    fx.Burst(new Vector2(R - 60 * u, c.y), 40 * k, 13, 0.3f);
                    fx.Shards(new Vector2(R - 60 * u, c.y), 11, 270 * k, 7 * k, 0.9f, Mathf.PI / 2, Mathf.PI * 2);
                    for (int i = 0; i < 7; i++)
                    {
                        float a = i / 7f * 6.28f + Random.Range(0, 0.5f);
                        fx.Puff(new Vector2(R - 70 * u + Mathf.Cos(a) * 70 * u, c.y - Mathf.Sin(a) * 34 * u), 4, Random.Range(8f, 13f) * k,
                            new Vector2(Mathf.Cos(a) * 46, -Mathf.Sin(a) * 30 + 8) * k, Random.Range(0.6f, 1f));
                    }
                    fx.Word(SkWord.Bam, new Vector2(c.x - 26 * u, top + 62 * u), 170 * k, 0.12f, 1.05f);
                    tag.x = 1.5f;
                    OnDone?.Invoke();
                }
            }
            size.to = done || dismissed || p < 0.015f ? 0 : 10 + 25 * Mathf.Sqrt(p);
            lag.to = spd;
            ck.to = done && !dismissed ? 1 : 0;
            size.Step(dt);
            lag.Step(dt);
            ck.Step(dt);
            Apply(dt);
        }

        void Apply(float dt)
        {
            if (fill) fill.fillAmount = p;
            if (!pct) return;
            int n = done ? 100 : Mathf.FloorToInt(p * 100);
            string key = n + "%";
            if (key != lastPct)
            {
                lastPct = key;
                pct.text = key;
                if (n % 5 == 0 && !done) tag.x = 1.1f;
            }
            float sc = tag.Step(dt);
            pct.rectTransform.localScale = new Vector3(sc, sc, 1);
        }

        // mây giông cưỡi mép thanh + dấu ✓ (chép paint() của repo)
        public void Paint(SakugaFx f)
        {
            if (!bar) return;
            Init();
            float u = U, sc = f.ScaleOf(bar);
            var c = f.At(bar);
            var r = bar.rect;
            float w = r.width * sc, h = r.height * sc, L = c.x - w / 2, top = c.y + h / 2;
            float lead = L + (4 + (w / u - 8) * p) * u;
            float S = Mathf.Max(0, size.x) * u, drag = lag.x;
            if (S > 0.6f * u)
            {
                cs.Clear();
                for (int i = 0; i < Lobes.Length; i++)
                {
                    var l = Lobes[i];
                    float ph = lobePh[i].x, wl = lobePh[i].y;
                    float boil = 1 + 0.16f * Mathf.Sin(t * wl + ph), roll = 0.82f + 0.22f * Mathf.Sin(t * 2.6f - i * 0.9f);
                    float x = lead + 3 * u + (l.x + Mathf.Cos(t * wl * 0.7f + ph) * 0.1f - drag * 1.6f * Mathf.Max(0, -l.y) * 0.5f) * S;
                    float y = c.y + 3 * u - (l.y + Mathf.Sin(t * wl * 0.7f + ph) * 0.1f) * S;
                    cs.Add(new Vector3(x, y, l.z * S * boil * roll));
                }
                f.PaintBlob(cs, 1.6f * u, 1, 1.7f, true);
            }
            float k = Mathf.Max(0, ck.x);
            if (k > 0.02f)
            {
                // dấu ✓ đỏ cam nảy lên trên thanh, bốn tia, lấp lánh
                var o = new Vector2(c.x + 4 * u, top + 56 * u);
                float rot = (1 - k) * 0.5f, cr = Mathf.Cos(rot), sr = Mathf.Sin(rot);
                Vector2 P(float x, float y) => o + new Vector2(x * cr - (-y) * sr, x * sr + (-y) * cr) * (k * u);
                line.Clear();
                line.Add(P(-28, 2));
                line.Add(P(-8, 22));
                line.Add(P(30, -26));
                f.PaintAccentLine(line, 9 * u * k);
                foreach (var (a, d) in new[] { (-2.6f, 58f), (-2.95f, 60f), (-0.35f, 56f), (-0.1f, 60f) })
                {
                    line.Clear();
                    line.Add(P(Mathf.Cos(a) * d, Mathf.Sin(a) * d * 0.7f));
                    line.Add(P(Mathf.Cos(a) * (d + 13), Mathf.Sin(a) * (d + 13) * 0.7f));
                    f.PaintAccentLine(line, 4 * u * k);
                }
                float s = 15 * (0.9f + 0.1f * Mathf.Sin(t * 5)) * u * k;
                f.PaintSparkle(P(74, 28), s, 2.4f * u);
            }
        }
    }
}

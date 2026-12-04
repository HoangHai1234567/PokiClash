// Một vật trên bản đồ Nhà (prefab Items/NhaVat, dựng bằng menu "PokiClash/Prefab/Nhà và side meta/Nhà: dựng màn"): công trình, trang trí, khối rừng,
// bóng ma lúc xây. Ảnh neo ở góc dưới chân thoi (pivot lấy từ home_art.json); nhãn nổi trên đầu (tên, cấp, giờ còn lại); bong bóng
// báo có đồ để thu (Cây bi: bong bóng có số bi đang có, kiểu Clash of Critters). HomeScene đặt vị trí, cỡ và thứ tự vẽ.
// - Chọn (người dùng 2026-11-22): nhún (Bounce: nén rồi giãn quanh chân, tắt dần) và đổi vật liệu sáng nhẹ PokiClash/UIHomeSelect
//   (Select; độ sáng là biến toàn cục _HomeSel do HomeScene đặt). Đổi ảnh (Place) giữ vật liệu chọn.
// - Bong bóng: hiện thì nảy ra, lơ lửng nhẹ lên xuống; thu xong thì nảy to rồi tắt (Pop).
// - Đang xây / lên cấp (người dùng 2026-12-04: "phải có 1 thanh progress giảm dần và hiện 1 cái búa gõ gõ thể hiện đang xây"): Work dựng
//   lúc chạy thanh UiBar của bộ UI (Theme.Assets.prefabs.bar) trên đầu, phần còn lại giảm dần theo giờ, chữ là việc + giờ còn; búa (icon
//   hammer) ở đầu trái thanh vung lên rồi nện xuống, mỗi nhát loé tia sáng, thanh rung, công trình nhún nhẹ. Bong bóng đẩy lên trên thanh.
// - Viền mực ngoài cả khối (người dùng 2026-12-04: "các building bị hòa lẫn với phần đất quá nên người chơi feed back không biết tap vào
//   đâu", học Clash of Critters / Clash of Clans): con "vien" dựng lúc chạy ngay dưới ảnh, cùng sprite, vật liệu Resources/home_rim
//   (shader PokiClash/UIHomeRim), lưới nới RimPad mỗi phía (HomeRimMesh). Không có vật liệu thì không viền.
using System;
using PokiClash.UI;
using TMPro;
using UnityEngine;
using UnityEngine.UI;
using Random = UnityEngine.Random;

namespace PokiClash
{
    public sealed class HomeObject : MonoBehaviour
    {
        [SerializeField] Image img;
        [SerializeField] TextMeshProUGUI label;
        [SerializeField] Image bubble, bubbleIcon;
        [SerializeField] TextMeshProUGUI bubbleCount; // số trong bong bóng (Cây bi); trống thì bong bóng chỉ có icon
        // vòng tiến độ quanh icon (kiểu bong bóng nông trại của Clash of Critters: vòng xanh chạy theo lượng chờ thu, đầy thì phập phồng);
        // nền vòng mờ dưới, vòng đầy dần (Image Filled Radial360) trên
        [SerializeField] Image bubbleTrack, bubbleFill;
        [SerializeField] ClickCatcher bubbleTap; // chạm bong bóng là thu (HomeScene gán BubbleTapped)

        public RectTransform Rt => (RectTransform)transform;
        // chỗ khoanh "chạm bong bóng để thu" của hướng dẫn (FTUE Nhà G5): ô bắt chạm, không có thì nền bong bóng
        public RectTransform BubbleRt => bubbleTap ? (RectTransform)bubbleTap.transform : bubble ? bubble.rectTransform : null;
        public Action<HomeObject> BubbleTapped; // chạm bong bóng
        float fill = -1; // -1 = không vòng
        bool full;
        public Image Img => img;
        public int Id { get; set; } = -1; // công trình (id) hoặc -2 - ô rừng
        public float Depth { get; set; } // y góc dưới (px từ trên xuống): lớn hơn vẽ sau

        Material selMat;
        float bounceT = -1, bounceK = 1;
        float bubbleInT = -1, bubbleOutT = -1, bobPhase;
        Vector2 bubbleBase, bubbleSize0;
        bool bubbleInit;

        const float BounceLen = 0.8f;

        // thanh xây + búa (Work)
        UiBar workBar;
        RectTransform workRt;
        Image hammer, spark;
        float hammerT, sparkT = -1;
        Vector2 barBase;
        const float BarW = 250, BarH = 40, BarGap = 14, HammerS = 78, HitPeriod = 0.78f;
        public bool Working => workRt && workRt.gameObject.activeSelf;

        // viền mực ngoài (SyncRim)
        Image rim;
        static Material rimMat;
        static bool rimTried;
        const float RimPad = 36; // px bản đồ: đủ cho vành mềm 9 px màn khi thu bản đồ còn ~0,25 lần

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetStatics()
        {
            rimMat = null;
            rimTried = false;
        }

        // Dùng khi dựng prefab (Editor).
        public void Setup(Image image, TextMeshProUGUI text, Image bubbleBg, Image icon)
        {
            img = image;
            label = text;
            bubble = bubbleBg;
            bubbleIcon = icon;
        }

        // Dùng khi dựng prefab (Editor): số trong bong bóng
        public void SetupCount(TextMeshProUGUI count) => bubbleCount = count;

        // Dùng khi dựng prefab (Editor): vòng tiến độ và chỗ chạm của bong bóng
        public void SetupRing(Image track, Image fillImg, ClickCatcher tapCatcher)
        {
            bubbleTrack = track;
            bubbleFill = fillImg;
            bubbleTap = tapCatcher;
        }

        void Awake()
        {
            bobPhase = Random.value * 6.28f;
            InitBubble();
            if (bubbleTap) bubbleTap.OnClick = () => BubbleTapped?.Invoke(this);
        }

        // vòng tiến độ: 0..1 (đầy = 1, đổi màu và phập phồng), âm = tắt vòng (Cây bi có số)
        public void Fill(float k)
        {
            fill = k;
            full = k >= 1 - 1e-4f;
            bool on = k >= 0;
            if (bubbleTrack) bubbleTrack.gameObject.SetActive(on);
            if (!bubbleFill) return;
            bubbleFill.gameObject.SetActive(on);
            if (!on) return;
            bubbleFill.fillAmount = Mathf.Clamp01(k);
            bubbleFill.color = full ? Theme.Orange : Theme.Green;
        }

        void InitBubble()
        {
            if (bubbleInit || !bubble) return;
            bubbleInit = true;
            bubbleBase = bubble.rectTransform.anchoredPosition;
            bubbleSize0 = bubble.rectTransform.sizeDelta;
        }

        // sprite, cỡ hiển thị (px), pivot (góc dưới chân thoi), toạ độ góc dưới tính từ góc trên trái bản đồ (y xuống)
        public void Place(Sprite s, Vector2 size, Vector2 pivot, Vector2 at)
        {
            Theme.SetSprite(img, s);
            if (selMat) img.material = selMat; // đang chọn: giữ sáng
            img.preserveAspect = false;
            var rt = Rt;
            rt.anchorMin = rt.anchorMax = new Vector2(0, 1);
            rt.pivot = pivot;
            rt.sizeDelta = size;
            rt.anchoredPosition = new Vector2(at.x, -at.y);
            Depth = at.y;
            SyncRim(s);
        }

        public void Tint(Color c)
        {
            img.color = c;
            if (rim) rim.color = new Color(1, 1, 1, c.a);
        }

        // con "vien" ngay dưới ảnh, cùng sprite (bản mùa: SeasonSkin quét Image con nên viền cũng đổi theo); không ảnh thì tắt
        void SyncRim(Sprite s)
        {
            if (!rimTried)
            {
                rimTried = true;
                rimMat = Resources.Load<Material>("home_rim");
            }
            if (!rimMat || !img) return;
            if (!s || Sketch.IsEncoded(s)) // ảnh mã hoá: alpha của texture không phải hình
            {
                if (rim) rim.gameObject.SetActive(false);
                return;
            }
            if (!rim)
            {
                var go = new GameObject("vien", typeof(RectTransform), typeof(CanvasRenderer), typeof(Image), typeof(HomeRimMesh));
                go.layer = img.gameObject.layer;
                var rt = (RectTransform)go.transform;
                var it = img.rectTransform;
                rt.SetParent(it.parent, false);
                rt.SetSiblingIndex(it.GetSiblingIndex()); // ngay trước ảnh: vẽ dưới
                rt.anchorMin = it.anchorMin;
                rt.anchorMax = it.anchorMax;
                rt.pivot = it.pivot;
                rt.offsetMin = it.offsetMin;
                rt.offsetMax = it.offsetMax;
                rim = go.GetComponent<Image>();
                rim.raycastTarget = false;
                rim.material = rimMat;
                go.GetComponent<HomeRimMesh>().pad = RimPad;
            }
            if (!rim.gameObject.activeSelf) rim.gameObject.SetActive(true);
            rim.sprite = s;
            rim.preserveAspect = img.preserveAspect;
            rim.color = new Color(1, 1, 1, img.color.a);
        }

        // đang xây (upgrade = false) / lên cấp: left / total (cùng đơn vị) là phần còn lại, text là chữ trên thanh; hammerSp: icon búa
        public void Work(double left, double total, bool upgrade, string text, Sprite hammerSp, Sprite sparkSp)
        {
            bool fresh = !workRt;
            if (fresh && !BuildWork(hammerSp, sparkSp)) return;
            if (!workRt.gameObject.activeSelf)
            {
                workRt.gameObject.SetActive(true);
                fresh = true;
                hammerT = Random.value * HitPeriod; // các công trình không gõ cùng nhịp
            }
            workBar.SetKind(upgrade ? UiBar.Kind.Mana : UiBar.Kind.Hp);
            float max = 1000f;
            float v = total > 0 ? (float)(Math.Max(0, Math.Min(left, total)) / total) * max : 0;
            workBar.Set(v, max, 0, text, fresh);
        }

        public void NoWork()
        {
            if (workRt && workRt.gameObject.activeSelf) workRt.gameObject.SetActive(false);
        }

        bool BuildWork(Sprite hammerSp, Sprite sparkSp)
        {
            var prefab = Theme.Assets && Theme.Assets.prefabs ? Theme.Assets.prefabs.bar : null;
            if (!prefab) return false;
            workRt = new GameObject("dang_xay", typeof(RectTransform)).GetComponent<RectTransform>();
            workRt.SetParent(transform, false);
            workRt.anchorMin = workRt.anchorMax = new Vector2(0.5f, 1);
            workRt.pivot = new Vector2(0.5f, 0);
            workRt.sizeDelta = new Vector2(BarW, BarH);
            workRt.anchoredPosition = barBase = new Vector2(HammerS * 0.25f, BarGap); // lệch phải một chút: búa bên trái thanh
            workBar = Ui.Spawn(prefab, workRt);
            var brt = (RectTransform)workBar.transform;
            brt.anchorMin = Vector2.zero;
            brt.anchorMax = Vector2.one;
            brt.pivot = new Vector2(0.5f, 0.5f);
            brt.offsetMin = brt.offsetMax = Vector2.zero;
            brt.localScale = Vector3.one;
            foreach (var g in workBar.GetComponentsInChildren<Graphic>(true)) g.raycastTarget = false;
            if (hammerSp)
            {
                // icon búa: đầu búa trên trái, đuôi cán dưới phải (≈ 0,84; 0,07 của ảnh); lật ngang cho đầu búa sang phải (nện vào thanh),
                // xoay quanh đuôi cán (pivot tính trên ảnh chưa lật)
                hammer = new GameObject("bua", typeof(RectTransform)).AddComponent<Image>();
                var hr = hammer.rectTransform;
                hr.SetParent(workRt, false);
                hr.anchorMin = hr.anchorMax = new Vector2(0, 0.5f);
                hr.pivot = new Vector2(0.84f, 0.07f);
                hr.sizeDelta = new Vector2(HammerS, HammerS);
                hr.anchoredPosition = new Vector2(-HammerS * 0.62f, -BarH * 0.22f);
                hr.localScale = new Vector3(-1, 1, 1);
                Theme.SetSprite(hammer, hammerSp);
                hammer.raycastTarget = false;
                hr.SetAsLastSibling();
            }
            if (sparkSp)
            {
                spark = new GameObject("loe", typeof(RectTransform)).AddComponent<Image>();
                var sr = spark.rectTransform;
                sr.SetParent(workRt, false);
                sr.anchorMin = sr.anchorMax = new Vector2(0, 0.5f);
                sr.pivot = new Vector2(0.5f, 0.5f);
                sr.sizeDelta = new Vector2(46, 46);
                sr.anchoredPosition = new Vector2(4, BarH * 0.3f);
                Theme.SetSprite(spark, sparkSp);
                spark.raycastTarget = false;
                spark.gameObject.SetActive(false);
            }
            return true;
        }

        // một nhịp búa HitPeriod giây: vung lên (0..0,55), nện xuống nhanh (0,55..0,68), nảy nhẹ ở chỗ nện rồi nằm yên (0,68..1)
        void HammerTick(float dt)
        {
            if (!Working) return;
            float prev = hammerT / HitPeriod;
            hammerT = (hammerT + dt) % HitPeriod;
            float a = hammerT / HitPeriod;
            const float Up = 28, Hit = -46;
            float ang;
            if (a < 0.55f)
            {
                float k = a / 0.55f;
                ang = Mathf.Lerp(Hit, Up, 1 - (1 - k) * (1 - k));
            }
            else if (a < 0.68f)
            {
                float k = (a - 0.55f) / 0.13f;
                ang = Mathf.Lerp(Up, Hit, k * k);
            }
            else
            {
                float k = (a - 0.68f) / 0.32f;
                ang = Hit + 7f * Mathf.Sin(Mathf.Clamp01(k * 2.5f) * Mathf.PI) * (1 - k);
            }
            // Unity lật (scale) trước rồi mới xoay: đầu búa đã sang phải, góc âm (theo chiều kim đồng hồ) là nện xuống thanh
            if (hammer) hammer.rectTransform.localEulerAngles = new Vector3(0, 0, ang);
            bool hit = prev < 0.68f && a >= 0.68f;
            if (hit)
            {
                sparkT = 0;
                if (spark) spark.gameObject.SetActive(true);
                Bounce(0.07f);
            }
            // thanh rung nhẹ ngay sau nhát nện
            float shake = a >= 0.68f && a < 0.8f ? Mathf.Sin((a - 0.68f) / 0.12f * Mathf.PI * 3) * 2.5f * (1 - (a - 0.68f) / 0.12f) : 0;
            workRt.anchoredPosition = barBase + new Vector2(0, shake);
            if (sparkT >= 0 && spark)
            {
                sparkT += dt;
                float k = sparkT / 0.24f;
                if (k >= 1)
                {
                    sparkT = -1;
                    spark.gameObject.SetActive(false);
                }
                else
                {
                    float s = k < 0.35f ? Mathf.Lerp(0.3f, 1.2f, k / 0.35f) : Mathf.Lerp(1.2f, 0.2f, (k - 0.35f) / 0.65f);
                    spark.rectTransform.localScale = new Vector3(s, s, 1);
                    spark.rectTransform.localEulerAngles = new Vector3(0, 0, k * 90);
                }
            }
        }

        public void Label(string text)
        {
            if (!label) return;
            label.gameObject.SetActive(!string.IsNullOrEmpty(text));
            label.text = text ?? "";
        }

        // bong bóng trên đầu: icon (null = tắt), count = số đi kèm (Cây bi; null = chỉ icon)
        public void Bubble(Sprite icon, string count = null)
        {
            if (!bubble) return;
            InitBubble();
            if (!icon)
            {
                // đang nảy tắt (vừa thu): để nảy xong tự tắt
                if (bubbleOutT < 0) bubble.gameObject.SetActive(false);
                return;
            }
            bool was = bubble.gameObject.activeSelf && bubbleOutT < 0;
            bubbleOutT = -1;
            bubble.gameObject.SetActive(true);
            if (bubbleIcon) Theme.SetSprite(bubbleIcon, icon);
            LayoutBubble(count);
            if (!was)
            {
                bubbleInT = 0; // vừa hiện: nảy ra
                bubble.rectTransform.localScale = Vector3.zero;
            }
        }

        // không số: tròn 84 x 84, icon phủ (cách mép 14) như prefab; có số: viên dài, icon bên trái, số bên phải
        void LayoutBubble(string count)
        {
            var brt = bubble.rectTransform;
            var irt = bubbleIcon ? bubbleIcon.rectTransform : null;
            bool num = bubbleCount && !string.IsNullOrEmpty(count);
            if (bubbleCount) bubbleCount.gameObject.SetActive(num);
            if (!num)
            {
                brt.sizeDelta = bubbleSize0;
                if (irt)
                {
                    irt.anchorMin = Vector2.zero;
                    irt.anchorMax = Vector2.one;
                    irt.pivot = new Vector2(0.5f, 0.5f);
                    irt.offsetMin = new Vector2(14, 14);
                    irt.offsetMax = new Vector2(-14, -14);
                }
                return;
            }
            const float H = 76, Pad = 12, IconS = 54, Gap = 4;
            bubbleCount.text = count;
            float tw = Mathf.Ceil(bubbleCount.GetPreferredValues(count).x);
            if (irt)
            {
                irt.anchorMin = irt.anchorMax = new Vector2(0, 0.5f);
                irt.pivot = new Vector2(0, 0.5f);
                irt.sizeDelta = new Vector2(IconS, IconS);
                irt.anchoredPosition = new Vector2(Pad, 0);
            }
            var crt = bubbleCount.rectTransform;
            crt.anchorMin = crt.anchorMax = new Vector2(0, 0.5f);
            crt.pivot = new Vector2(0, 0.5f);
            crt.sizeDelta = new Vector2(tw + 4, H - 12);
            crt.anchoredPosition = new Vector2(Pad + IconS + Gap, 2);
            brt.sizeDelta = new Vector2(Pad + IconS + Gap + tw + Pad + 6, H);
        }

        public bool BubbleOn => bubble && bubble.gameObject.activeSelf && bubbleOutT < 0;

        // tâm bong bóng (toạ độ thế giới) nếu đang hiện, không thì đỉnh giữa ảnh: chỗ đồ thu được bay ra
        public Vector3 BubbleWorld()
        {
            if (BubbleOn) return bubble.rectTransform.TransformPoint(bubble.rectTransform.rect.center);
            var r = Rt.rect;
            return Rt.TransformPoint(new Vector3(r.center.x, r.yMax - r.height * 0.25f, 0));
        }

        // thu xong: bong bóng nảy to rồi tắt
        public void PopBubble()
        {
            if (!BubbleOn) return;
            bubbleInT = -1;
            bubbleOutT = 0;
        }

        // chọn / bỏ chọn: vật liệu sáng nhẹ (null = như thường); nhún do HomeScene gọi Bounce riêng
        public void Select(Material m)
        {
            if (m == selMat) return;
            selMat = m;
            if (img) Theme.SetSprite(img, img.sprite); // trả vật liệu hợp ảnh (Plain / Kit)
            if (m && img) img.material = m;
        }

        // nhún: nén xuống rồi giãn lên quanh chân (pivot), tắt dần trong BounceLen giây; k: độ mạnh
        public void Bounce(float k = 1)
        {
            bounceT = 0;
            bounceK = k;
        }

        void Update()
        {
            float dt = Mathf.Min(Time.unscaledDeltaTime, 0.05f);
            if (bounceT >= 0)
            {
                bounceT += dt;
                if (bounceT >= BounceLen)
                {
                    bounceT = -1;
                    transform.localScale = Vector3.one;
                }
                else transform.localScale = Squash(bounceT, bounceK);
            }
            HammerTick(dt);
            if (!bubble || !bubble.gameObject.activeSelf) return;
            var brt = bubble.rectTransform;
            // lơ lửng; đang có thanh xây thì nằm trên thanh
            float lift = Working ? BarH + BarGap + 6 : 0;
            brt.anchoredPosition = bubbleBase + new Vector2(0, lift + 5f * Mathf.Sin(Time.unscaledTime * 2.4f + bobPhase));
            // kho đầy: phập phồng cho thấy nên thu (chỉ khi không đang nảy vào / ra)
            if (bubbleInT < 0 && bubbleOutT < 0)
                brt.localScale = full && fill >= 0 ? Vector3.one * (1 + 0.07f * Mathf.Max(0, Mathf.Sin(Time.unscaledTime * 5.2f + bobPhase))) : Vector3.one;
            if (bubbleOutT >= 0)
            {
                bubbleOutT += dt;
                const float L = 0.22f;
                float t = bubbleOutT / L;
                float s = t < 0.35f ? Mathf.Lerp(1f, 1.25f, t / 0.35f) : Mathf.Lerp(1.25f, 0f, (t - 0.35f) / 0.65f);
                brt.localScale = Vector3.one * Mathf.Max(0, s);
                if (bubbleOutT >= L)
                {
                    bubbleOutT = -1;
                    brt.localScale = Vector3.one;
                    bubble.gameObject.SetActive(false);
                }
            }
            else if (bubbleInT >= 0)
            {
                bubbleInT += dt;
                const float L = 0.3f;
                float t = bubbleInT / L;
                float s = t < 0.55f ? Mathf.Lerp(0f, 1.15f, t / 0.55f) : Mathf.Lerp(1.15f, 1f, (t - 0.55f) / 0.45f);
                brt.localScale = Vector3.one * s;
                if (bubbleInT >= L)
                {
                    bubbleInT = -1;
                    brt.localScale = Vector3.one;
                }
            }
        }

        // nén giãn giữ thể tích: lò xo tắt dần bắt đầu bằng nén (cao 0,9, rộng 1,05), rồi giãn (cao ~1,04), rồi êm
        public static Vector3 Squash(float t, float k)
        {
            float f = -Mathf.Sin(t * Mathf.PI * 2 * 2.6f) * Mathf.Exp(-t * 4.5f);
            float y = 1 + 0.15f * k * f;
            float x = 1 - 0.5f * 0.15f * k * f;
            return new Vector3(x, y, 1);
        }

        void OnDisable()
        {
            bounceT = -1;
            transform.localScale = Vector3.one;
            if (bubble && bubbleOutT >= 0)
            {
                bubbleOutT = -1;
                bubble.rectTransform.localScale = Vector3.one;
                bubble.gameObject.SetActive(false);
            }
        }
    }
}

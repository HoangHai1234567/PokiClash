// Phần động và easter egg của cảnh cầu tàu sau máy bi (bản 4 "hải trình", người dùng 2026-11-28: "thêm các animation easter eggs
// đằng sau hoặc thêm 1 vài yếu tố động để vui hơn"; lượt 2: "gen lại back 3 phần, làm shader nước cho đẹp, làm chim bay chứ có con tĩnh
// con bay thì không ổn, làm mặt trời lên xuống các thứ nữa theo giờ").
// Nền 3 lớp con của khung ban_go (MachineDayBg): trời → lớp động trời "dong_troi" (lớp này: sao, mặt trời, trăng, mây, chim, sao
// băng) → biển (shader PokiClash/UIPierSea) → lớp động biển "dong_bien" (seaFx: thuyền, cá, cá voi, chai, tia hải đăng) → cầu tàu. Hai lớp
// động căng theo khung nên toạ độ là tỉ lệ ảnh nền (u, v gốc trên trái). Mặt trời đi theo cung từ chân trời trái (6h) lên rồi lặn chân
// trời phải (18h25), lặn xuống sau lớp biển; trăng mọc 18h50, lặn 5h35. Vệt phản chiếu trên biển bám theo mặt trời / trăng (biến toàn
// cục _PierSun, _PierSunCol, _PierGlint, _PierTime cho shader). Tranh nền không vẽ chim, thuyền, mặt trời: mọi thứ đó đều động.
// Lớp "dong_truoc" trong khối máy (trên bảng số, có MachinePierTap chuyển cú chạm về đây) cho hải âu đậu bảng số.
// Chạy theo giờ thật (unscaled), không theo máy chậm.
// 5 bí mật chạm vào mới lộ; lần đầu thấy mỗi cái +bi (bay về chip bi), báo "Bí mật cầu tàu n/5" (SaveData.extra["pierEgg"]):
//  0 hải âu đậu bảng số (đêm thì ngủ): chạm thì giật mình kêu, rụng lông, bay mất;
//  1 cá vàng: thỉnh thoảng con cá nhảy là cá vàng, chạm kịp lúc đang nhảy;
//  2 cá voi: thi thoảng nổi ngoài khơi phun nước; chạm lúc đang nổi thì phun cao, vẫy đuôi;
//  3 thư trong chai: chai dập dềnh ven vòm; chạm đọc thư (gợi ý các bí mật khác);
//  4 điều ước sao băng (đêm): chạm kịp sao băng thì mưa sao nhỏ.
// Hình: Pachinko/pk_hai_au_*, pk_long_vu, pk_thuyen, pk_may_1..5, pk_mat_troi, pk_mat_troi_lan, pk_mat_trang (ArtGen/Pachinko/v4/
// cat_dong.py, cat_lop.py); sinh vật biển dùng chung với bản đồ sảnh (Islands/Anim/anim_ca, anim_ca_vang, anim_ca_voi,
// anim_duoi_ca_voi, anim_voi_phun, anim_chai, anim_foam, anim_sparkle, anim_beam, anim_glow); sao băng fx2_vet, fx2_sao4.
// Dựng bằng menu PokiClash/Prefab/Máy bi/bố cục bản 2 (MachineV2Menu).
using System;
using System.Collections.Generic;
using PokiClash.Core;
using PokiClash.UI;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;
using Random = UnityEngine.Random;

namespace PokiClash
{
    public sealed class MachinePier : MonoBehaviour, IPointerDownHandler
    {
        [Tooltip("Items/HinhDong: Image trơn, mỗi hình động sinh từ đây")]
        [SerializeField] Image itemPrefab;
        [Tooltip("ban_go/dong_bien: lớp động trên mặt biển (cùng khung với lớp này), có MachinePierTap")]
        [SerializeField] RectTransform seaFx;
        [Tooltip("khoi_may/dong_truoc: lớp trên bảng số cho hải âu đậu (cùng toạ độ px khối máy)")]
        [SerializeField] RectTransform front;
        [Tooltip("khoi_may/cho_bang_so: chỗ bảng số (hải âu đậu trên mép trên)")]
        [SerializeField] RectTransform score;

        // chỗ trong tranh (u, v), đo bằng ArtGen/Pachinko/v4/cat_lop.py (refs/lop_do.json)
        const float Horizon = 0.3158f;
        static readonly Vector2 Lamp = new Vector2(0.924f, 0.2536f);
        // hai khoảng biển còn lộ ra hai bên vòm máy ở cả màn 9:16 lẫn 18:9 (đo trên ảnh ghép thử ArtGen/Pachinko/v4/xem_man.py): sát
        // chân trời, u từ, u tới; thấp hơn v ~0,37 là vòm tủ che
        static readonly Vector2 SeaL = new Vector2(0.13f, 0.17f), SeaR = new Vector2(0.83f, 0.87f);
        const float SeaLow = 0.37f;
        // mặt trời, trăng: giờ mọc, giờ lặn (khớp hoàng hôn của MachineDayBg: đậm nhất 5h55, 18h10)
        const float SunRise = 6.0f, SunSet = 18.42f, MoonRise = 18.85f, MoonSet = 29.6f;
        static readonly Color NightTint = new Color(0.55f, 0.6f, 0.85f), DuskTint = new Color(1f, 0.82f, 0.72f), Warm = new Color(1f, 0.8f, 0.45f);

        const string EggKey = "pierEgg";
        public const int EggCount = 5;
        public enum Egg { Gull, Gold, Whale, Bottle, Wish }

        static readonly int SunId = Shader.PropertyToID("_PierSun"), SunColId = Shader.PropertyToID("_PierSunCol"),
            GlintId = Shader.PropertyToID("_PierGlint"), TimeId = Shader.PropertyToID("_PierTime");

        RectTransform Layer => (RectTransform)transform;
        Vector2 Size => Layer.rect.size;
        Transform Sea => seaFx ? seaFx : transform;
        int phase = -1;
        float t, night, dusk;
        readonly Dictionary<GameObject, Action> taps = new Dictionary<GameObject, Action>();

        // ---------- dựng hình ----------
        static Sprite Spr(string n) => MachineGlow.Sprite(n);

        Image Make(string name, string sprite, Transform parent = null, bool glow = false)
        {
            var s = Spr(sprite);
            if (!s || !itemPrefab) return null;
            var img = Ui.Spawn(itemPrefab, parent ? parent : transform);
            img.name = name;
            img.sprite = s;
            img.preserveAspect = true;
            img.raycastTarget = false;
            img.color = Color.white;
            if (glow && MachineGlow.Add) img.material = MachineGlow.Add;
            var rt = img.rectTransform;
            rt.anchorMin = rt.anchorMax = new Vector2(0, 1);
            rt.pivot = new Vector2(0.5f, 0.5f);
            rt.localScale = Vector3.one;
            rt.localRotation = Quaternion.identity;
            img.gameObject.SetActive(false);
            return img;
        }

        // cỡ theo bề ngang ảnh nền (w), cao theo tỉ lệ hình
        void SizeW(Image img, float w)
        {
            if (!img) return;
            float W = w * Size.x;
            var s = img.sprite;
            img.rectTransform.sizeDelta = new Vector2(W, s ? W * s.rect.height / s.rect.width : W);
        }

        Vector2 P(float u, float v) => new Vector2(u * Size.x, -v * Size.y);

        static void Show(Image img, bool on)
        {
            if (img && img.gameObject.activeSelf != on) img.gameObject.SetActive(on);
        }

        static void Alpha(Image img, float a, Color? tint = null)
        {
            if (!img) return;
            var c = tint ?? img.color;
            c.a = Mathf.Clamp01(a);
            img.color = c;
        }

        void Hot(Image img, Action a)
        {
            if (!img) return;
            img.raycastTarget = true;
            taps[img.gameObject] = a;
        }

        public void OnPointerDown(PointerEventData e)
        {
            var go = e.pointerCurrentRaycast.gameObject;
            if (go && go.activeInHierarchy && taps.TryGetValue(go, out var a)) a?.Invoke();
        }

        // màu cảnh theo giờ (nhân lên màu hình): chiều tà ấm, đêm ngả xanh tối
        Color Tint(Color c) => c * Color.Lerp(Color.Lerp(Color.white, DuskTint, dusk * 0.6f), NightTint, night);

        // ---------- vòng đời ----------
        void Awake()
        {
            BuildNight();
            BuildSun();
            BuildClouds();
            BuildGull();
        }

        void OnEnable()
        {
            phase = -1;
            gullT = Random.Range(10f, 18f);
            boatT = Random.Range(6f, 14f);
            fishT = Random.Range(4f, 9f);
            whaleT = Random.Range(25f, 45f);
            bottleT = Random.Range(35f, 60f);
            flyT = Random.Range(3f, 7f);
            starT = Random.Range(5f, 10f);
        }

        void Update()
        {
            if (Size.x < 1) return;
            float dt = Mathf.Min(Time.unscaledDeltaTime, 0.1f);
            t += dt;
            float h = DayCycle.Hour;
            night = MachineDayBg.NightW(h);
            dusk = MachineDayBg.DuskW(h);
            phase = MachineDayBg.Phase(h);
            TickSun(h);
            TickClouds(dt);
            TickFlyby(dt);
            TickBoat(dt);
            TickFish(dt);
            TickWhale(dt);
            TickBottle(dt);
            TickNight(dt);
            TickGull(dt);
        }

        // ---------- mặt trời, trăng, biến cho shader nước ----------
        Image sunDay, sunLow, moon, moonGlow;
        const float ArcPad = 0.16f; // cung nới dưới chân trời hai đầu (rad): mặt trời nhô dần lên khỏi biển

        void BuildSun()
        {
            moonGlow = Make("quang_trang", "anim_glow", null, true);
            moon = Make("trang", "pk_mat_trang");
            sunLow = Make("mat_troi_lan", "pk_mat_troi_lan");
            sunDay = Make("mat_troi", "pk_mat_troi");
        }

        // vị trí trên cung (θ 0..π: mọc ở trái, lặn ở phải), u, v ảnh nền
        // mọc / lặn ở u 0,14 / 0,86: còn lộ ra cạnh vòm máy ở cả màn 9:16 lẫn 18:9; giữa trưa lên cao khuất sau bảng số, thanh kinh nghiệm
        static Vector2 Arc(float th) => new Vector2(0.5f - 0.36f * Mathf.Cos(th), Horizon + 0.016f - 0.25f * Mathf.Sin(th));

        static float Theta(float h, float rise, float set) => (h - rise) / (set - rise) * (Mathf.PI + 2 * ArcPad) - ArcPad;

        void TickSun(float h)
        {
            float th = Theta(h, SunRise, SunSet);
            bool sunUp = th > -ArcPad && th < Mathf.PI + ArcPad;
            float s = Mathf.Sin(Mathf.Clamp(th, 0, Mathf.PI)); // độ cao 0..1
            float low = 1 - Mathf.SmoothStep(0.12f, 0.42f, s); // gần chân trời: mặt trời lặn đỏ cam, to
            var sp = Arc(th);
            if (sunDay && sunLow)
            {
                Show(sunDay, sunUp && low < 0.99f);
                Show(sunLow, sunUp && low > 0.01f);
                float w = Mathf.Lerp(0.07f, 0.095f, low);
                SizeW(sunDay, w * 1.25f); // hình mặt trời trưa có tia: đĩa chiếm ~0,6 hình
                SizeW(sunLow, w);
                sunDay.rectTransform.anchoredPosition = sunLow.rectTransform.anchoredPosition = P(sp.x, sp.y);
                sunDay.rectTransform.localEulerAngles = new Vector3(0, 0, -t * 6f); // tia xoay chậm
                Alpha(sunDay, 1 - low, Color.white);
                Alpha(sunLow, low, Color.white);
            }
            float hm = h < 12 ? h + 24 : h;
            float mth = Theta(hm, MoonRise, MoonSet);
            bool moonUp = mth > -ArcPad && mth < Mathf.PI + ArcPad;
            var mp = Arc(mth);
            if (moon)
            {
                Show(moon, moonUp && night > 0.02f);
                SizeW(moon, 0.07f);
                moon.rectTransform.anchoredPosition = P(mp.x, mp.y);
                Alpha(moon, Mathf.Clamp01(night * 1.6f), Color.white);
            }
            if (moonGlow)
            {
                Show(moonGlow, moonUp && night > 0.05f);
                SizeW(moonGlow, 0.15f);
                moonGlow.rectTransform.anchoredPosition = P(mp.x, mp.y);
                Alpha(moonGlow, (0.22f + 0.06f * Mathf.Sin(t * 0.7f)) * night, new Color(1f, 0.96f, 0.8f));
            }
            // vệt phản chiếu: mặt trời khi còn trên trời (đậm lúc thấp), không thì trăng
            Vector4 src;
            Color col;
            if (sunUp && th > -0.05f && th < Mathf.PI + 0.05f)
            {
                float k = Mathf.Lerp(0.3f, 1f, low) * Mathf.Clamp01(1 - night * 1.5f);
                src = new Vector4(sp.x, sp.y, k, 0);
                col = Color.Lerp(new Color(1f, 0.97f, 0.82f), new Color(1f, 0.62f, 0.3f), low);
            }
            else if (moonUp)
            {
                src = new Vector4(mp.x, mp.y, 0.55f * night, 0);
                col = new Color(0.85f, 0.9f, 1f);
            }
            else
            {
                src = Vector4.zero;
                col = Color.white;
            }
            Shader.SetGlobalVector(SunId, src);
            Shader.SetGlobalColor(SunColId, col);
            Shader.SetGlobalFloat(GlintId, Mathf.Lerp(0.6f, 0.15f, night));
            Shader.SetGlobalFloat(TimeId, t);
        }

        // ---------- mây trôi ----------
        static readonly string[] CloudArt = { "pk_may_1", "pk_may_2", "pk_may_3", "pk_may_4", "pk_may_5" };
        static readonly float[] CloudV = { 0.1f, 0.21f, 0.15f, 0.06f, 0.25f }, CloudW = { 0.17f, 0.24f, 0.12f, 0.22f, 0.15f },
            CloudSpeed = { 0.0062f, 0.0045f, 0.0075f, 0.0038f, 0.0055f };
        readonly Image[] clouds = new Image[5];
        readonly float[] cloudU = new float[5];

        void BuildClouds()
        {
            for (int i = 0; i < clouds.Length; i++)
            {
                clouds[i] = Make("may" + i, CloudArt[i]);
                cloudU[i] = Random.Range(-0.1f, 1.1f);
                Show(clouds[i], true);
            }
        }

        void TickClouds(float dt)
        {
            var c = Color.Lerp(Color.Lerp(Color.white, new Color(1f, 0.86f, 0.8f), dusk), new Color(0.42f, 0.5f, 0.75f), night);
            c.a = Mathf.Lerp(0.95f, 0.8f, night);
            for (int i = 0; i < clouds.Length; i++)
            {
                var cl = clouds[i];
                if (!cl) continue;
                cloudU[i] -= CloudSpeed[i] * dt;
                if (cloudU[i] < -0.2f) cloudU[i] = 1.2f;
                SizeW(cl, CloudW[i]);
                cl.rectTransform.anchoredPosition = P(cloudU[i], CloudV[i] + 0.004f * Mathf.Sin(t * 0.3f + i));
                cl.color = c;
            }
        }

        // ---------- hải âu bay ngang trời (ngày, chiều) ----------
        sealed class Flyer
        {
            public Image img;
            public float u, v, dir, speed, w, ph, glide;
        }

        readonly List<Flyer> flyers = new List<Flyer>();
        float flyT;
        static readonly string[] FlapFrames = { "pk_hai_au_bay_1", "pk_hai_au_bay_2", "pk_hai_au_bay_3", "pk_hai_au_bay_2" };
        Sprite[] flap;

        Sprite[] Flap => flap ??= Array.ConvertAll(FlapFrames, Spr);

        void TickFlyby(float dt)
        {
            if (night < 0.5f)
            {
                flyT -= dt;
                if (flyT <= 0)
                {
                    flyT = Random.Range(8f, 16f);
                    int n = Random.value < 0.5f ? 1 : Random.value < 0.7f ? 2 : 3;
                    float dir = Random.value < 0.5f ? 1 : -1, v = Random.Range(0.185f, 0.25f), sp = Random.Range(0.1f, 0.14f); // dưới thanh kinh nghiệm, hai bên bảng số
                    for (int i = 0; i < n; i++) SpawnFlyer(dir, v + Random.Range(-0.025f, 0.025f), sp * Random.Range(0.92f, 1.08f), -dir * i * Random.Range(0.04f, 0.07f));
                }
            }
            for (int i = flyers.Count - 1; i >= 0; i--)
            {
                var f = flyers[i];
                f.u += f.dir * f.speed * dt;
                f.glide -= dt;
                if (f.glide < -Random.Range(2f, 4f)) f.glide = Random.Range(0.6f, 1.2f);
                var fr = Flap;
                f.img.sprite = f.glide > 0 ? Spr("pk_hai_au_luot") ?? fr[0] : fr[(int)((t + f.ph) * 9) % fr.Length] ?? f.img.sprite;
                SizeW(f.img, f.w);
                f.img.rectTransform.anchoredPosition = P(f.u, f.v + 0.006f * Mathf.Sin((t + f.ph) * 2.1f));
                f.img.rectTransform.localScale = new Vector3(f.dir, 1, 1);
                f.img.color = Tint(Color.white);
                if (f.u < -0.15f || f.u > 1.15f)
                {
                    Destroy(f.img.gameObject);
                    flyers.RemoveAt(i);
                }
            }
        }

        void SpawnFlyer(float dir, float v, float speed, float offset)
        {
            var img = Make("hai_au_bay", "pk_hai_au_bay_1");
            if (!img) return;
            Show(img, true);
            flyers.Add(new Flyer
            {
                img = img, dir = dir, v = v, speed = speed, u = (dir > 0 ? -0.1f : 1.1f) + offset, w = Random.Range(0.036f, 0.048f),
                ph = Random.value * 3, glide = -Random.Range(0f, 2f),
            });
        }

        // ---------- thuyền buồm trôi theo chân trời ----------
        Image boat, boatLamp;
        float boatT, boatU, boatDir;
        bool boatOn;

        void TickBoat(float dt)
        {
            if (!boat)
            {
                boat = Make("thuyen", "pk_thuyen", Sea);
                boatLamp = Make("den_thuyen", "anim_glow", Sea, true);
                if (!boat) return;
                boat.rectTransform.pivot = new Vector2(0.5f, 0.08f);
            }
            if (!boatOn)
            {
                boatT -= dt;
                if (boatT > 0) return;
                boatOn = true;
                boatDir = Random.value < 0.5f ? 1 : -1;
                boatU = boatDir > 0 ? -0.06f : 1.06f;
                Show(boat, true);
            }
            boatU += boatDir * 0.018f * dt;
            SizeW(boat, 0.042f);
            var rt = boat.rectTransform;
            rt.anchoredPosition = P(boatU, Horizon + 0.017f + 0.0015f * Mathf.Sin(t * 1.7f));
            rt.localScale = new Vector3(boatDir, 1, 1);
            rt.localEulerAngles = new Vector3(0, 0, 3f * Mathf.Sin(t * 1.2f));
            boat.color = Tint(Color.white);
            bool lamp = night > 0.5f;
            Show(boatLamp, lamp);
            if (lamp && boatLamp)
            {
                SizeW(boatLamp, 0.035f);
                boatLamp.rectTransform.anchoredPosition = rt.anchoredPosition + new Vector2(0, rt.rect.height * 0.25f);
                Alpha(boatLamp, (0.55f + 0.15f * Mathf.Sin(t * 7f)) * night, Warm);
            }
            if (boatU < -0.1f || boatU > 1.1f)
            {
                boatOn = false;
                Show(boat, false);
                Show(boatLamp, false);
                boatT = Random.Range(20f, 40f);
            }
        }

        // ---------- cá nhảy (cá vàng là bí mật 1) ----------
        Image fish, splashA, splashB, fishSpark;
        float fishT, fishK = -1, fishDir;
        Vector2 fishStart;
        float fishW;
        bool fishGold, fishTapped;
        const float FishTime = 1.05f;

        void TickFish(float dt)
        {
            TickSplash(splashA, dt);
            TickSplash(splashB, dt);
            if (fishK < 0)
            {
                fishT -= dt;
                if (fishT > 0) return;
                fishT = Random.Range(9f, 20f);
                StartFish();
                return;
            }
            fishK += dt / FishTime;
            if (fishK >= 1)
            {
                Splash(ref splashB, fishStart + new Vector2(fishDir * 0.03f * Size.x, 0), fishW);
                fishK = -1;
                Show(fish, false);
                Show(fishSpark, false);
                return;
            }
            float k = fishK, H = 0.055f * Size.x, dx = fishDir * 0.03f * Size.x;
            var pos = fishStart + new Vector2(dx * k, H * 4 * k * (1 - k));
            var rt = fish.rectTransform;
            rt.anchoredPosition = pos;
            float ang = Mathf.Atan2(H * 4 * (1 - 2 * k), Mathf.Abs(dx)) * Mathf.Rad2Deg;
            rt.localEulerAngles = new Vector3(0, 0, fishDir * ang);
            rt.localScale = new Vector3(-fishDir, 1, 1) * (fishTapped ? 1.25f : 1f); // hình cá quay đầu sang trái
            if (fishSpark && fishGold)
            {
                Show(fishSpark, true);
                fishSpark.rectTransform.anchoredPosition = pos + new Vector2(-fishDir * fishW * Size.x * 0.4f, fishW * Size.x * 0.25f);
                Alpha(fishSpark, 0.5f + 0.5f * Mathf.Sin(t * 14f));
            }
        }

        void StartFish()
        {
            if (!fish)
            {
                fish = Make("ca", "anim_ca", Sea);
                fishSpark = Make("ca_lap_lanh", "anim_sparkle", Sea, true);
                if (!fish) return;
                Hot(fish, TapFish);
            }
            bool found = (EggBits() & (1 << (int)Egg.Gold)) != 0;
            fishGold = Random.value < (found ? 0.12f : 0.22f);
            fish.sprite = Spr(fishGold ? "anim_ca_vang" : "anim_ca") ?? fish.sprite;
            fishTapped = false;
            var side = Random.value < 0.5f ? SeaL : SeaR;
            fishDir = side.x < 0.5f ? -1 : 1; // nhảy ra phía mép màn cho khỏi lọt sau vòm
            float v = Random.Range(Horizon + 0.02f, SeaLow - 0.005f);
            fishW = 0.034f + (v - Horizon) * 0.15f;
            fishStart = P(fishDir < 0 ? Random.Range(side.y - 0.01f, side.y) : Random.Range(side.x, side.x + 0.01f), v);
            SizeW(fish, fishW);
            SizeW(fishSpark, fishW * 0.45f);
            fish.color = fishGold ? Color.white : Tint(Color.white);
            Show(fish, true);
            fishK = 0;
            Splash(ref splashA, fishStart, fishW);
        }

        void TapFish()
        {
            if (fishK < 0 || fishTapped) return;
            fishTapped = true;
            App.Audio?.Play("splash");
            if (fishGold)
            {
                Burst(Sea, fish.rectTransform.anchoredPosition, 6, 0.02f);
                Found(Egg.Gold, fish.rectTransform.position);
            }
        }

        void Splash(ref Image img, Vector2 at, float w)
        {
            if (!img)
            {
                img = Make("bot", "anim_foam", Sea);
                if (!img) return;
                img.rectTransform.pivot = new Vector2(0.5f, 0.15f);
            }
            SizeW(img, w * 1.1f);
            img.rectTransform.anchoredPosition = at;
            img.rectTransform.localScale = Vector3.one * 0.3f;
            img.color = Tint(Color.white);
            Show(img, true);
        }

        static void TickSplash(Image img, float dt)
        {
            if (!img || !img.gameObject.activeSelf) return;
            float s = img.rectTransform.localScale.x + dt * 2.2f;
            img.rectTransform.localScale = Vector3.one * s;
            Alpha(img, 1.6f - s);
            if (s >= 1.6f) Show(img, false);
        }

        // ---------- cá voi ngoài khơi (bí mật 2) ----------
        Image whale, spout, tail;
        float whaleT, whaleK = -1, whaleDir, tapAt;
        Vector2 whaleAt;
        bool whaleTapped;
        const float WhaleUp = 1.2f, WhaleStay = 5.2f, WhaleEnd = 6.4f;
        const float WhaleW = 0.06f;

        void TickWhale(float dt)
        {
            if (whaleK < 0)
            {
                whaleT -= dt;
                if (whaleT > 0) return;
                whaleT = Random.Range(55f, 100f);
                if (!whale)
                {
                    whale = Make("ca_voi", "anim_ca_voi", Sea);
                    spout = Make("voi_phun", "anim_voi_phun", Sea);
                    tail = Make("duoi_ca_voi", "anim_duoi_ca_voi", Sea);
                    if (!whale) return;
                    whale.rectTransform.pivot = new Vector2(0.5f, 0.02f);
                    if (spout) spout.rectTransform.pivot = new Vector2(0.5f, 0.05f);
                    if (tail) tail.rectTransform.pivot = new Vector2(0.5f, 0.05f);
                    Hot(whale, TapWhale);
                }
                var side = Random.value < 0.5f ? SeaL : SeaR;
                whaleDir = side.x < 0.5f ? 1 : -1; // quay đầu về phía máy
                whaleAt = P((side.x + side.y) / 2, Horizon + 0.016f);
                whaleTapped = false;
                whaleK = 0;
                Show(whale, true);
            }
            whaleK += dt;
            float k = whaleK;
            if (k >= WhaleEnd)
            {
                whaleK = -1;
                Show(whale, false);
                Show(spout, false);
                Show(tail, false);
                return;
            }
            float rise = k < WhaleUp ? Mathf.SmoothStep(0, 1, k / WhaleUp) : k > WhaleStay ? 1 - Mathf.SmoothStep(0, 1, (k - WhaleStay) / (WhaleEnd - WhaleStay)) : 1;
            SizeW(whale, WhaleW);
            var rt = whale.rectTransform;
            rt.anchoredPosition = whaleAt + new Vector2(0, 0.0012f * Size.x * Mathf.Sin(t * 1.4f));
            rt.localScale = new Vector3(whaleDir, Mathf.Max(0.001f, rise), 1); // hình cá voi quay đầu sang phải
            whale.color = Tint(Color.white);
            // phun nước: tự phun 1,6–3,2 giây; chạm thì phun cao từ lúc chạm
            float sp0 = whaleTapped ? tapAt : 1.6f, sp = k - sp0, spLife = whaleTapped ? 2.2f : 1.6f;
            if (spout && sp >= 0 && sp < spLife)
            {
                Show(spout, true);
                SizeW(spout, WhaleW * (whaleTapped ? 0.95f : 0.6f));
                spout.rectTransform.anchoredPosition = rt.anchoredPosition + new Vector2(whaleDir * 0.12f * WhaleW * Size.x, rt.rect.height * 0.8f * rise);
                spout.rectTransform.localScale = new Vector3(1, Mathf.Clamp01(sp / 0.35f), 1);
                Alpha(spout, sp > spLife - 0.5f ? (spLife - sp) / 0.5f : 1, Tint(Color.white));
            }
            else Show(spout, false);
            float tl = k - tapAt - 0.4f;
            if (tail && whaleTapped && tl >= 0 && tl < 1.6f)
            {
                Show(tail, true);
                SizeW(tail, WhaleW * 0.55f);
                tail.rectTransform.anchoredPosition = whaleAt + new Vector2(-whaleDir * 0.75f * WhaleW * Size.x, 0);
                tail.rectTransform.localScale = new Vector3(-whaleDir, Mathf.Sin(Mathf.Clamp01(tl / 1.6f) * Mathf.PI), 1);
                tail.color = Tint(Color.white);
            }
            else Show(tail, false);
        }

        void TapWhale()
        {
            if (whaleK < 0.3f || whaleK > WhaleStay || whaleTapped) return;
            whaleTapped = true;
            whaleK = Mathf.Min(whaleK, WhaleStay - 2.4f); // ở lại đủ lâu cho phun cao và vẫy đuôi
            tapAt = whaleK;
            App.Audio?.Play("splash");
            Found(Egg.Whale, whale.rectTransform.position);
        }

        // ---------- thư trong chai (bí mật 3) ----------
        Image bottle;
        float bottleT, bottleK = -1, bottleU0, bottleDrift, openAt;
        bool bottleOpen;
        const float BottleLife = 22f;
        int letter;

        void TickBottle(float dt)
        {
            if (bottleK < 0)
            {
                bottleT -= dt;
                if (bottleT > 0) return;
                bottleT = Random.Range(70f, 130f);
                if (!bottle)
                {
                    bottle = Make("chai", "anim_chai", Sea);
                    if (!bottle) return;
                    bottle.rectTransform.pivot = new Vector2(0.5f, 0.2f);
                    Hot(bottle, TapBottle);
                }
                var side = Random.value < 0.5f ? SeaL : SeaR;
                bottleU0 = side.x < 0.5f ? side.y - 0.006f : side.x + 0.006f; // bắt đầu sát vòm, trôi ra mép
                bottleDrift = (side.x < 0.5f ? -1 : 1) * 0.0008f;
                bottleOpen = false;
                bottleK = 0;
                Show(bottle, true);
            }
            bottleK += dt;
            float k = bottleK, end = bottleOpen ? openAt + 0.9f : BottleLife;
            if (k >= end)
            {
                bottleK = -1;
                Show(bottle, false);
                return;
            }
            float up = Mathf.Clamp01(k / 0.6f) * Mathf.Clamp01((end - k) / 0.6f);
            SizeW(bottle, 0.04f);
            var rt = bottle.rectTransform;
            rt.anchoredPosition = P(bottleU0 + bottleDrift * k, Horizon + 0.036f + 0.0025f * Mathf.Sin(t * 1.8f));
            float pop = bottleOpen ? 1 + 0.35f * Mathf.Sin(Mathf.Clamp01((k - openAt) / 0.3f) * Mathf.PI) : 1;
            rt.localScale = new Vector3(pop, Mathf.Max(0.001f, up) * pop, 1);
            rt.localEulerAngles = new Vector3(0, 0, 12f * Mathf.Sin(t * 1.3f));
            bottle.color = Tint(Color.white);
        }

        void TapBottle()
        {
            if (bottleK < 0.3f || bottleOpen) return;
            bottleOpen = true;
            openAt = bottleK;
            App.Audio?.Play("pick");
            App.Toasts?.Show(Letter(letter++), Spr("anim_chai"));
            Found(Egg.Bottle, bottle.rectTransform.position);
        }

        static string Letter(int i) => (i % 4) switch
        {
            0 => Loc.T("Hải âu hay đậu trên bảng số máy bi. Nó nhát lắm, đừng làm nó giật mình nhé!"),
            1 => Loc.T("Ven vòm máy có con cá vàng hay nhảy. Nhanh tay mới chạm kịp!"),
            2 => Loc.T("Cá voi ngoài khơi thích được chào. Chạm lúc nó nổi lên xem sao."),
            _ => Loc.T("Đêm trời quang có sao băng. Chạm kịp thì được một điều ước."),
        };

        // ---------- đêm: sao lấp lánh, sao băng (bí mật 4), tia hải đăng ----------
        readonly Image[] stars = new Image[10];
        readonly Vector3[] starAt = new Vector3[10];
        Image beam, lampGlow, streak, streakHead, streakHot;
        float starT, streakK = -1;
        Vector2 streakFrom, streakDir;
        bool wished;

        void BuildNight()
        {
            for (int i = 0; i < stars.Length; i++)
            {
                stars[i] = Make("sao" + i, "anim_sparkle", null, true);
                starAt[i] = new Vector3(Random.Range(0.04f, 0.96f), Random.Range(0.02f, 0.26f), Random.Range(0.011f, 0.02f));
            }
            streak = Make("sao_bang", Spr("fx2_vet") ? "fx2_vet" : "anim_beam", null, true);
            if (streak) streak.rectTransform.pivot = new Vector2(0.85f, 0.5f); // vệt đối xứng: đầu sao ở gần mép phải, đuôi kéo về sau
            streakHead = Make("sao_bang_dau", Spr("fx2_sao4") ? "fx2_sao4" : "anim_sparkle", null, true);
            streakHot = Make("sao_bang_cham", "anim_glow");
            if (streakHot)
            {
                streakHot.color = new Color(1, 1, 1, 0);
                Hot(streakHot, TapStar);
            }
        }

        void TickNight(float dt)
        {
            TickBurst(dt);
            // hải đăng (lớp biển): chùm sáng quay 6 giây một vòng, dài nhất lúc quét ngang, loé ở đèn lúc quay về phía người xem
            if (!beam)
            {
                beam = Make("tia_hai_dang", "anim_beam", Sea, true);
                lampGlow = Make("den_hai_dang", "anim_glow", Sea, true);
                if (beam) beam.rectTransform.pivot = new Vector2(0.02f, 0.5f);
            }
            bool dark = night > 0.05f;
            Show(beam, dark);
            Show(lampGlow, dark);
            float phi = t * Mathf.PI * 2 / 6f, c = Mathf.Cos(phi);
            if (dark && beam)
            {
                beam.rectTransform.sizeDelta = new Vector2(0.32f * Size.x, 0.035f * Size.x);
                beam.rectTransform.anchoredPosition = P(Lamp.x, Lamp.y);
                beam.rectTransform.localScale = new Vector3(c, 1, 1);
                Alpha(beam, (0.25f + 0.35f * Mathf.Abs(c)) * night, Warm);
            }
            if (dark && lampGlow)
            {
                SizeW(lampGlow, 0.05f + 0.03f * (1 - Mathf.Abs(c)));
                lampGlow.rectTransform.anchoredPosition = P(Lamp.x, Lamp.y);
                Alpha(lampGlow, (0.45f + 0.45f * (1 - Mathf.Abs(c))) * night, Warm);
            }
            for (int i = 0; i < stars.Length; i++)
            {
                var s = stars[i];
                if (!s) continue;
                Show(s, dark);
                if (!dark) continue;
                SizeW(s, starAt[i].z);
                s.rectTransform.anchoredPosition = P(starAt[i].x, starAt[i].y);
                Alpha(s, (0.3f + 0.7f * Mathf.Pow(0.5f + 0.5f * Mathf.Sin(t * (0.8f + i * 0.13f) + i * 2.3f), 3)) * night, new Color(1f, 0.95f, 0.75f));
            }
            if (night < 0.7f)
            {
                if (streakK >= 0) EndStreak();
                return;
            }
            if (streakK < 0)
            {
                starT -= dt;
                if (starT > 0) return;
                starT = Random.Range(10f, 22f);
                if (!streak) return;
                streakFrom = new Vector2(Random.Range(0.05f, 0.55f), Random.Range(0.02f, 0.12f));
                float a = Random.Range(18f, 32f) * Mathf.Deg2Rad;
                streakDir = new Vector2(Mathf.Cos(a), Mathf.Sin(a));
                streakK = 0;
                wished = false;
                Show(streak, true);
                Show(streakHead, true);
                Show(streakHot, true);
            }
            streakK += dt / 0.95f;
            if (streakK >= 1)
            {
                EndStreak();
                return;
            }
            float k = streakK;
            var headUv = streakFrom + streakDir * 0.35f * k;
            var head = P(headUv.x, headUv.y);
            float ang = -Mathf.Atan2(streakDir.y, streakDir.x) * Mathf.Rad2Deg;
            float fade = Mathf.Clamp01(k / 0.12f) * Mathf.Clamp01((1 - k) / 0.3f);
            streak.rectTransform.sizeDelta = new Vector2(0.16f * Size.x, 0.02f * Size.x);
            streak.rectTransform.anchoredPosition = head;
            streak.rectTransform.localEulerAngles = new Vector3(0, 0, ang);
            Alpha(streak, fade, new Color(1f, 0.95f, 0.8f));
            SizeW(streakHead, 0.028f);
            streakHead.rectTransform.anchoredPosition = head;
            Alpha(streakHead, fade, Color.white);
            if (streakHot)
            {
                SizeW(streakHot, 0.13f); // vùng chạm rộng hơn hình cho kịp tay
                streakHot.rectTransform.anchoredPosition = head;
            }
        }

        void EndStreak()
        {
            streakK = -1;
            Show(streak, false);
            Show(streakHead, false);
            Show(streakHot, false);
        }

        void TapStar()
        {
            if (streakK < 0 || wished) return;
            wished = true;
            App.Audio?.Play("prize");
            Burst(transform, streakHead.rectTransform.anchoredPosition, 8, 0.03f);
            Found(Egg.Wish, streakHead.rectTransform.position);
        }

        // chùm lấp lánh toả ra rồi rơi (cá vàng, điều ước)
        sealed class Spark
        {
            public Image img;
            public Vector2 pos, vel;
            public float life, w;
        }

        readonly List<Spark> sparks = new List<Spark>();

        void Burst(Transform parent, Vector2 at, int n, float w)
        {
            for (int i = 0; i < n; i++)
            {
                var img = Make("lap_lanh_toa", "anim_sparkle", parent, true);
                if (!img) return;
                Show(img, true);
                float a = (i / (float)n) * Mathf.PI * 2 + Random.Range(-0.3f, 0.3f);
                sparks.Add(new Spark { img = img, pos = at, vel = new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * Random.Range(0.1f, 0.18f) * Size.x, life = 0.9f, w = w * Random.Range(0.7f, 1.2f) });
            }
        }

        void TickBurst(float dt)
        {
            for (int i = sparks.Count - 1; i >= 0; i--)
            {
                var s = sparks[i];
                s.life -= dt;
                s.vel.y -= 0.25f * Size.x * dt;
                s.vel *= 1 - 2.2f * dt;
                s.pos += s.vel * dt;
                SizeW(s.img, s.w);
                s.img.rectTransform.anchoredPosition = s.pos;
                Alpha(s.img, s.life / 0.9f, new Color(1f, 0.92f, 0.5f));
                if (s.life <= 0)
                {
                    Destroy(s.img.gameObject);
                    sparks.RemoveAt(i);
                }
            }
        }

        // ---------- hải âu đậu bảng số (bí mật 0), lớp trước ----------
        enum GullState { Away, In, Sit, Out }
        Image gullFly, gullSit;
        GullState gull = GullState.Away;
        float gullT, gullK, gullStay, actT, actK = -1;
        int act;
        Vector2 gullLand, gullFrom, gullTo;
        float gullDir;
        bool gullScared;
        readonly List<Spark> feathers = new List<Spark>();
        // hải âu đậu: cao GullH px khối máy; khung đứng chung neo ở đáy chân, khung bay neo ở chóp mỏ (v4/refs/dong_do.json)
        const float GullH = 92f, FlyW = 128f;
        static readonly Vector2 FeetPivot = new Vector2(0.4409f, 1 - 0.9394f), BeakPivot = new Vector2(0.8216f, 1 - 0.5125f);

        void BuildGull()
        {
            if (!front) return;
            gullFly = Make("hai_au_den", "pk_hai_au_bay_1", front);
            gullSit = Make("hai_au_dau", "pk_hai_au_dung", front);
            if (gullFly) gullFly.rectTransform.pivot = BeakPivot;
            if (gullSit)
            {
                gullSit.rectTransform.pivot = FeetPivot;
                Hot(gullSit, TapGull);
            }
            if (gullFly) Hot(gullFly, TapGull);
        }

        // mỏ khi đứng so với chân (px khối máy, quay phải): để lúc bay tới / bay đi đổi hình không nhảy
        Vector2 BeakFromFeet(float dir)
        {
            var s = gullSit ? gullSit.sprite : null;
            float w = s ? GullH * s.rect.width / s.rect.height : GullH;
            return new Vector2(dir * (0.86f - FeetPivot.x) * w, (0.87f - FeetPivot.y) * GullH);
        }

        void TickGull(float dt)
        {
            TickFeathers(dt);
            if (!gullFly || !gullSit || !score) return;
            switch (gull)
            {
                case GullState.Away:
                    gullT -= dt;
                    if (gullT > 0) return;
                    // chỗ đậu: mép trên bảng số, chừa hai đầu
                    var sp = score.anchoredPosition;
                    var sz = score.rect.size;
                    gullDir = Random.value < 0.5f ? 1 : -1;
                    gullLand = new Vector2(sp.x + Random.Range(0.18f, 0.82f) * sz.x, sp.y - sz.y * 0.035f);
                    gullTo = gullLand + BeakFromFeet(gullDir);
                    gullFrom = gullTo + new Vector2(-gullDir * 520, 340);
                    gull = GullState.In;
                    gullK = 0;
                    gullScared = false;
                    Show(gullFly, true);
                    Show(gullSit, false);
                    break;
                case GullState.In:
                case GullState.Out:
                    gullK += dt / (gull == GullState.In ? 1.6f : gullScared ? 0.8f : 1.3f);
                    float k = gull == GullState.In ? Mathf.SmoothStep(0, 1, gullK) : gullK * gullK;
                    var a = gull == GullState.In ? gullFrom : gullTo;
                    var b = gull == GullState.In ? gullTo : gullTo + new Vector2(gullDir * 560, 420);
                    var mid = (a + b) / 2 + new Vector2(0, 90);
                    var p = Vector2.Lerp(Vector2.Lerp(a, mid, k), Vector2.Lerp(mid, b, k), k);
                    var fr = Flap;
                    bool glide = gull == GullState.In && gullK > 0.8f;
                    gullFly.sprite = glide ? Spr("pk_hai_au_luot") ?? fr[0] : fr[(int)(t * (gullScared ? 14 : 10)) % fr.Length] ?? gullFly.sprite;
                    var frt = gullFly.rectTransform;
                    var fs = gullFly.sprite;
                    frt.sizeDelta = new Vector2(FlyW, fs ? FlyW * fs.rect.height / fs.rect.width : FlyW);
                    frt.anchoredPosition = p;
                    frt.localScale = new Vector3(gullDir, 1, 1);
                    gullFly.color = Color.white; // lớp trước máy: máy không nhuộm theo giờ nên hải âu cũng không
                    if (gullK >= 1)
                    {
                        if (gull == GullState.In)
                        {
                            gull = GullState.Sit;
                            gullK = 0;
                            gullStay = phase == 2 ? Random.Range(20f, 30f) : Random.Range(10f, 16f);
                            actT = Random.Range(1f, 2.2f);
                            Show(gullFly, false);
                            Show(gullSit, true);
                        }
                        else
                        {
                            gull = GullState.Away;
                            gullT = Random.Range(30f, 60f);
                            Show(gullFly, false);
                        }
                    }
                    break;
                case GullState.Sit:
                    gullK += dt;
                    var srt = gullSit.rectTransform;
                    string frame = phase == 2 ? "pk_hai_au_ngu" : "pk_hai_au_dung";
                    float sy = 1;
                    if (gullK < 0.25f) sy = 1 - 0.15f * Mathf.Sin(gullK / 0.25f * Mathf.PI); // đáp: lún nhẹ
                    if (phase == 2) sy *= 1 + 0.03f * Mathf.Sin(t * 1.6f); // ngủ: thở
                    else
                    {
                        actT -= dt;
                        if (actK < 0 && actT <= 0)
                        {
                            act = Random.Range(0, 4); // 0, 1 mổ; 2 quay đầu; 3 kêu
                            actK = 0;
                            actT = Random.Range(1.4f, 3f);
                            if (act == 2) gullDir = -gullDir;
                        }
                        if (actK >= 0)
                        {
                            actK += dt;
                            if (act <= 1) frame = (actK < 0.22f || (actK > 0.4f && actK < 0.62f)) ? "pk_hai_au_mo" : frame;
                            else if (act == 3) frame = actK < 0.45f ? "pk_hai_au_keu" : frame;
                            if (actK > 0.8f) actK = -1;
                        }
                    }
                    var ss = Spr(frame);
                    if (ss) gullSit.sprite = ss;
                    float w = gullSit.sprite ? GullH * gullSit.sprite.rect.width / gullSit.sprite.rect.height : GullH;
                    srt.sizeDelta = new Vector2(w, GullH);
                    srt.anchoredPosition = gullLand;
                    srt.localScale = new Vector3(gullDir, sy, 1);
                    gullSit.color = Color.white;
                    if (gullK >= gullStay) Leave();
                    break;
            }
        }

        void Leave()
        {
            gull = GullState.Out;
            gullK = 0;
            gullTo = gullLand + BeakFromFeet(gullDir);
            Show(gullSit, false);
            Show(gullFly, true);
        }

        void TapGull()
        {
            if (gull != GullState.Sit || gullScared) return;
            gullScared = true;
            var ss = Spr("pk_hai_au_keu");
            if (ss) gullSit.sprite = ss;
            App.Audio?.Play("whoosh");
            for (int i = 0; i < 3; i++)
            {
                var f = Make("long_vu", "pk_long_vu", front);
                if (!f) break;
                Show(f, true);
                feathers.Add(new Spark
                {
                    img = f, pos = gullLand + new Vector2(Random.Range(-20f, 20f), GullH * 0.5f),
                    vel = new Vector2(Random.Range(-90f, 90f), Random.Range(60f, 140f)), life = 1.8f, w = Random.Range(26f, 36f),
                });
            }
            Found(Egg.Gull, gullSit.rectTransform.position);
            Leave();
        }

        void TickFeathers(float dt)
        {
            for (int i = feathers.Count - 1; i >= 0; i--)
            {
                var f = feathers[i];
                f.life -= dt;
                f.vel.y -= 260 * dt;
                f.vel.y = Mathf.Max(f.vel.y, -70); // lông rơi chậm, đung đưa
                f.pos += new Vector2(f.vel.x * dt + 40 * Mathf.Sin(f.life * 5) * dt, f.vel.y * dt);
                f.vel.x *= 1 - 1.5f * dt;
                var rt = f.img.rectTransform;
                rt.sizeDelta = new Vector2(f.w, f.w * 0.84f);
                rt.anchoredPosition = f.pos;
                rt.localEulerAngles = new Vector3(0, 0, 25 * Mathf.Sin(f.life * 4));
                Alpha(f.img, f.life / 0.8f, Color.white);
                if (f.life <= 0)
                {
                    Destroy(f.img.gameObject);
                    feathers.RemoveAt(i);
                }
            }
        }

        // ---------- bí mật: lần đầu +bi ----------
        static int EggBits()
        {
            var s = App.Save?.Data;
            if (s?.extra == null || !s.extra.TryGetValue(EggKey, out var o) || o == null) return 0;
            try
            {
                return Convert.ToInt32(o);
            }
            catch (Exception)
            {
                return 0;
            }
        }

        static string EggName(Egg e) => e switch
        {
            Egg.Gull => Loc.T("Hải âu trên bảng số"),
            Egg.Gold => Loc.T("Cá vàng nhảy sóng"),
            Egg.Whale => Loc.T("Cá voi ngoài khơi"),
            Egg.Bottle => Loc.T("Thư trong chai"),
            _ => Loc.T("Điều ước sao băng"),
        };

        static void Found(Egg e, Vector3 world)
        {
            var s = App.Save?.Data;
            if (s?.extra == null) return;
            int bits = EggBits(), b = 1 << (int)e;
            if ((bits & b) != 0) return;
            bits |= b;
            s.extra[EggKey] = (double)bits;
            int gift = e == Egg.Gold || e == Egg.Wish ? 10 : 5;
            s.balls += gift;
            int n = 0;
            for (int i = 0; i < EggCount; i++)
                if ((bits & (1 << i)) != 0) n++;
            App.Audio?.Play("coin");
            RewardFly.Balls(gift, world, 0.15f);
            App.Toasts?.Show(Loc.F("Bí mật cầu tàu {0}/{1}: {2} {3}", n, EggCount, EggName(e), Ico.Plus(gift, Ico.Ball)), App.Art ? App.Art.Icon("chest") : null);
            App.Save.Save();
        }

        // tour / thử: gọi ngay một cảnh (gull, fish, gold, whale, bottle, star)
        public void Test(string kind)
        {
            switch (kind)
            {
                case "gull": gullT = 0; break;
                case "fish": fishT = 0; break;
                case "gold": fishT = 0; StartFish(); fishGold = true; if (fish) fish.sprite = Spr("anim_ca_vang") ?? fish.sprite; break;
                case "whale": whaleT = 0; break;
                case "bottle": bottleT = 0; break;
                case "star": starT = 0; break;
            }
        }
    }
}

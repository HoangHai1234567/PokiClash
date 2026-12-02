// Banner người chơi hai lớp như Clash Royale (mổ APK 2026-12-02, D:\Ripper\ClashRoyale\BAO_CAO.md; người dùng: "ok làm như họ", "banner
// động nên lấy luôn các tướng"), dùng ở ô banner thanh sảnh (TopBars) và đầu màn hồ sơ (ProfileDialog):
// - NỀN (Profile.Current): ảnh PlayerBanners/<id> trong mặt nạ bo góc; nền động (BannerDef.animated) có lớp hiệu ứng chạy trên ảnh,
//   kiểu cắt mảnh như họ (mảnh ảnh + dời / xoay / co giãn bằng code): bản thử "thuy" có hải âu vỗ cánh bay ngang, bọt nhấp nhô, lấp lánh
//   trên mặt nước (ảnh PlayerBanners/fx, ArtGen/Hud/sanh_v4/to_fx_bien).
// - TIỀN CẢNH (Profile.CurrentFg): TƯỚNG đứng bằng rig của chính tướng (AolaSticker, dạng hiển thị người chơi chọn), chân ở mép dưới dải
//   nền, lệch trái, nhô khỏi mép trên dải (như nhân vật banner của họ).
// - Nhịp như họ (219 khung 30 khung/giây: mở đầu 0–79, lặp 80–218): ĐOẠN MỞ ĐẦU khi vừa hiện / vừa đổi banner: tướng diễn clip ra sân
//   (appear), vương miện nước + giọt toé quanh chân, lấp lánh bung; rồi ĐOẠN LẶP: tướng đứng (idle), nền chuyển động nhẹ.
using System.Collections.Generic;
using PokiClash.Core;
using PokiClash.Game;
using PokiClash.UI;
using UnityEngine;
using UnityEngine.UI;

namespace PokiClash
{
    public sealed class BannerView : MonoBehaviour
    {
        [SerializeField] Image art; // ảnh nền (trong mặt nạ bo góc)
        [SerializeField] RectTransform fx; // lớp hiệu ứng của nền (trong mặt nạ, trên ảnh, phủ kín ảnh)
        [SerializeField] RectTransform fg; // gốc chân tướng tiền cảnh (ngoài mặt nạ: nhô khỏi dải)
        [SerializeField] float heroH = 200; // cao dáng đứng của tướng tiền cảnh (đơn vị canvas)
        // tiền cảnh VẼ RIÊNG (BannerDef.art, vd Tí Tách lướt sóng): ảnh cùng khung với ảnh nền, nằm ngoài mặt nạ (nhô qua viền như nhân vật
        // banner của họ); mỗi khung căn theo khung ảnh nền rồi cộng chuyển động (BannerDef.motion)
        [SerializeField] Image fgArt;

        // Dùng khi dựng prefab (Editor).
        public void Setup(Image artImg, RectTransform fxLayer, RectTransform fgRoot, float height, Image fgArtImg = null)
        {
            art = artImg;
            fx = fxLayer;
            fg = fgRoot;
            heroH = height;
            fgArt = fgArtImg;
        }

        // banner động dựng bằng AtomSpine (BannerDef.atomik, người dùng 2026-12-02 "làm bằng atomspine đi xuất ra file atomik"): rig phủ kín
        // khung ảnh nền (con của ảnh, trong mặt nạ), gốc rig = góc dưới trái, khung rig RigW px ngang; clip "intro" một lần rồi "loop"
        const float RigW = 1152;
        static readonly Dictionary<string, AtomSpine.AtomikAsset> rigCache = new Dictionary<string, AtomSpine.AtomikAsset>();
        AtomSpine.AtomikGraphic rig;
        string rigId;

        // một mảnh hiệu ứng: ảnh, kiểu chạy, pha / chu kỳ, chỗ gốc (tỉ lệ khung nền, gốc dưới trái)
        struct Part
        {
            public RectTransform rt;
            public Image img;
            public int kind; // 0 hải âu, 1 bọt, 2 lấp lánh
            public float phase, period, size;
            public Vector2 at;
        }

        // hạt toé đoạn mở đầu
        struct Drop
        {
            public RectTransform rt;
            public Image img;
            public Vector2 p, v;
            public float life, max, spin;
        }

        readonly List<Part> parts = new List<Part>();
        readonly List<Drop> drops = new List<Drop>();
        RectTransform crown;
        float crownT = -1;
        Sprite gullUp, gullDown;
        string bgId, fgKey, waitForm;
        HeroDef hero;
        AolaSticker sticker;
        int bindFrame;
        float t, heroT, appearLen;
        bool intro;

        static Sprite Fx(string n) => PokiArt.LoadSprite("PlayerBanners/fx/" + n);

        // vẽ banner theo bản lưu; playIntro: chạy đoạn mở đầu (vừa mở / vừa đổi). Gọi lại mỗi lần làm mới chỉ dựng lại phần đổi.
        public void Show(SaveData s, bool playIntro)
        {
            if (s == null || !art) return;
            var bg = Profile.Current(s);
            if (bg.id != bgId)
            {
                bgId = bg.id;
                var sp = PokiArt.LoadSprite("PlayerBanners/" + bg.id);
                if (sp)
                {
                    art.sprite = sp;
                    // ảnh phủ kín khung giữ tỉ lệ ảnh (khung bản 2 ~3,4:1, ảnh nền 960 x 300)
                    var fit = art.GetComponent<AspectRatioFitter>();
                    if (fit) fit.aspectRatio = sp.rect.width / sp.rect.height;
                }
                BuildFx(bg);
                BuildRig(bg);
                playIntro = true;
            }
            var f = Profile.CurrentFg(s);
            bool drawn = f != null && !string.IsNullOrEmpty(f.art);
            var h = !drawn && f != null && App.Data != null ? App.Data.Hero(f.hero) : null;
            string form = h != null ? HeroArt.FormOf(h).aola : null;
            string key = drawn ? "ve:" + f.art : h != null ? h.id + "|" + form : null;
            if (key != fgKey)
            {
                fgKey = key;
                sticker?.Destroy();
                sticker = null;
                waitForm = null;
                hero = h;
                if (fgArt) fgArt.gameObject.SetActive(false);
                if (h != null && fg && AolaActor.Find(form, out _, out _))
                {
                    waitForm = form;
                    AolaActor.Ready(form);
                    bindFrame = Time.frameCount;
                }
                playIntro = true;
            }
            if (playIntro) Intro();
        }

        void Intro()
        {
            intro = true;
            heroT = 0;
            if (rig && rig.asset)
            {
                // rig AtomSpine tự diễn mở đầu (toé nước nằm trong rig)
                if (HasClip(rig.asset, "intro"))
                {
                    rig.CrossFade("intro", 0f, false);
                    rig.ClearQueue();
                    rig.Queue("loop", true);
                }
                else rig.CrossFade("loop", 0f, true);
                return;
            }
            // banner tĩnh: không hiệu ứng mở đầu (vương miện nước cũ là của bản lướt sóng viết tay; người dùng 2026-12-02 thấy "sóng nước bật lên"
            // khi đổi banner)
        }

        static bool HasClip(AtomSpine.AtomikAsset a, string clip) => a != null && a.FindClip(clip) >= 0;

        // rig AtomSpine của nền (null: gỡ). Rig nạp một lần rồi giữ (bytes trong Resources/PlayerBanners)
        void BuildRig(BannerDef bg)
        {
            string id = bg.atomik;
            if (id == rigId) return;
            rigId = id;
            if (rig) Destroy(rig.gameObject);
            rig = null;
            if (art) art.enabled = true;
            if (string.IsNullOrEmpty(id) || !art) return;
            if (!rigCache.TryGetValue(id, out var asset))
            {
                var bytes = Resources.Load<TextAsset>("PlayerBanners/" + id);
                if (bytes)
                {
                    try { asset = AtomSpine.AtomikFile.Load(bytes.bytes); }
                    catch (System.Exception e) { Debug.LogWarning("[Banner] Không nạp được rig " + id + ": " + e.Message); }
                }
                rigCache[id] = asset;
            }
            if (!asset) return;
            var go = new GameObject("rig", typeof(RectTransform), typeof(CanvasRenderer), typeof(AtomSpine.AtomikGraphic));
            var rt = (RectTransform)go.transform;
            rt.SetParent(art.transform, false);
            rt.anchorMin = Vector2.zero;
            rt.anchorMax = Vector2.one;
            rt.sizeDelta = Vector2.zero;
            rt.anchoredPosition = Vector2.zero;
            rt.pivot = Vector2.zero; // gốc rig = góc dưới trái khung ảnh
            rig = go.GetComponent<AtomSpine.AtomikGraphic>();
            rig.raycastTarget = false;
            rig.scaleMode = AtomSpine.AtomikGraphicScale.RigPixels;
            rig.overlayClip = "";
            // AtomikGraphic bị tắt rồi bật lại (đổi đảo, vào trận, đóng mở hồ sơ) thì dựng lại trạng thái và chạy rig.clip: mặc định "idle" không có
            // trong rig banner nên đứng hình như ảnh tĩnh (người dùng 2026-12-02 "sao giờ banner lại tĩnh rồi"). Đặt sẵn loop, và hết intro thì về
            // loop bằng sự kiện (hàng đợi mất khi trạng thái dựng lại giữa intro)
            rig.clip = "loop";
            rig.loop = true;
            rig.playOnEnable = true;
            var g = rig;
            rig.AnimationCompleted += c =>
            {
                if (g && c == "intro" && g.CurrentClip != "loop") g.CrossFade("loop", 0.15f, true);
            };
            rig.asset = asset;
            FitRig();
            art.enabled = false; // ảnh tĩnh (ô chọn) có cả nhân vật: rig vẽ đủ trời biển nên ẩn ảnh, con (rig) vẫn hiện
        }

        // 1 px rig = bề ngang khung ảnh / RigW (khung rig cùng tỉ lệ ~3,4:1 với khung banner)
        void FitRig()
        {
            if (!rig || !art) return;
            float k = art.rectTransform.rect.width / RigW;
            if (k > 0 && Mathf.Abs(rig.pixelScale - k) > 1e-4f) rig.pixelScale = k;
        }

        void OnDestroy()
        {
            sticker?.Destroy();
            sticker = null;
        }

        // ---------- nền động ----------

        void BuildFx(BannerDef bg)
        {
            parts.Clear();
            if (!fx) return;
            for (int i = fx.childCount - 1; i >= 0; i--) Destroy(fx.GetChild(i).gameObject);
            drops.Clear();
            crown = null;
            if (!bg.animated) return;
            if (bg.id == "thuy") Sea();
        }

        // biển: 2 hải âu bay ngang (vỗ cánh), 3 cụm bọt nhấp nhô trên mặt nước, 4 lấp lánh chớp trên sóng
        void Sea()
        {
            gullUp = Fx("hai_au_1");
            gullDown = Fx("hai_au_2");
            Add(0, gullUp, new Vector2(0, 0.74f), 0.24f, 0.0f, 13f);
            Add(0, gullUp, new Vector2(0, 0.62f), 0.17f, 0.55f, 17f);
            var foam = Fx("bot");
            Add(1, foam, new Vector2(0.30f, 0.16f), 0.17f, 0.0f, 1.7f);
            Add(1, foam, new Vector2(0.58f, 0.10f), 0.14f, 0.4f, 2.1f);
            Add(1, foam, new Vector2(0.86f, 0.18f), 0.15f, 0.7f, 1.9f);
            var spark = Fx("lap_lanh");
            Add(2, spark, new Vector2(0.18f, 0.40f), 0.11f, 0.1f, 2.3f);
            Add(2, spark, new Vector2(0.44f, 0.26f), 0.09f, 0.6f, 2.9f);
            Add(2, spark, new Vector2(0.67f, 0.34f), 0.10f, 0.3f, 2.6f);
            Add(2, spark, new Vector2(0.93f, 0.30f), 0.08f, 0.8f, 3.2f);
        }


        void Add(int kind, Sprite sp, Vector2 at, float size, float phase, float period)
        {
            if (!sp) return;
            var rt = new GameObject(kind == 0 ? "hai_au" : kind == 1 ? "bot" : "lap_lanh", typeof(RectTransform)).GetComponent<RectTransform>();
            rt.SetParent(fx, false);
            rt.anchorMin = rt.anchorMax = Vector2.zero;
            var img = rt.gameObject.AddComponent<Image>();
            img.sprite = sp;
            img.preserveAspect = true;
            img.raycastTarget = false;
            parts.Add(new Part { rt = rt, img = img, kind = kind, at = at, size = size, phase = phase, period = period });
        }

        void AnimateFx(float dt)
        {
            if (!fx || parts.Count == 0 && drops.Count == 0 && crown == null) return;
            var r = fx.rect;
            float W = r.width, H = r.height;
            if (W <= 1 || H <= 1) return;
            for (int i = 0; i < parts.Count; i++)
            {
                var p = parts[i];
                float s = p.size * H;
                var sp = p.img.sprite;
                float aspect = sp ? sp.rect.width / sp.rect.height : 1;
                p.rt.sizeDelta = new Vector2(s * aspect, s);
                switch (p.kind)
                {
                    case 0: // hải âu: bay trái sang phải trong một chu kỳ, lượn sóng nhẹ, vỗ cánh 4 lần / giây
                    {
                        float q = Mathf.Repeat(t / p.period + p.phase, 1f);
                        float x = Mathf.Lerp(-0.12f, 1.12f, q) * W;
                        float y = (p.at.y + Mathf.Sin((t + p.phase * 7) * 1.7f) * 0.03f) * H;
                        p.rt.anchoredPosition = new Vector2(x, y);
                        bool up = Mathf.Repeat(t * 4f + p.phase, 1f) < 0.5f;
                        var want = up ? gullUp : gullDown;
                        if (want && p.img.sprite != want) p.img.sprite = want;
                        p.rt.localEulerAngles = new Vector3(0, 0, Mathf.Sin((t + p.phase * 5) * 1.7f) * 4f);
                        break;
                    }
                    case 1: // bọt: nhấp nhô theo sóng, co giãn nhẹ (≤ 8 %, như đoạn lặp của họ)
                    {
                        float w = Mathf.Sin((t / p.period + p.phase) * Mathf.PI * 2);
                        p.rt.anchoredPosition = new Vector2(p.at.x * W, (p.at.y + w * 0.025f) * H);
                        float k = 1 + w * 0.06f;
                        p.rt.localScale = new Vector3(1 + (k - 1) * 0.5f, k, 1);
                        break;
                    }
                    default: // lấp lánh: chớp rồi tắt, xoay chậm
                    {
                        float q = Mathf.Repeat(t / p.period + p.phase, 1f);
                        float k = q < 0.28f ? Mathf.Sin(q / 0.28f * Mathf.PI) : 0;
                        p.rt.anchoredPosition = new Vector2(p.at.x * W, p.at.y * H);
                        p.rt.localScale = new Vector3(k, k, 1);
                        p.rt.localEulerAngles = new Vector3(0, 0, t * 40 + p.phase * 90);
                        break;
                    }
                }
            }
            // vương miện nước đoạn mở đầu: bật lên 0,22 s rồi mờ dần 0,5 s
            if (crown)
            {
                crownT += dt;
                float k = crownT < 0.22f ? Mathf.Lerp(0.3f, 1.15f, crownT / 0.22f) : Mathf.Lerp(1.15f, 1f, Mathf.Clamp01((crownT - 0.22f) / 0.15f));
                crown.localScale = new Vector3(k, k, 1);
                var img = crown.GetComponent<Image>();
                img.color = new Color(1, 1, 1, Mathf.Clamp01(1 - (crownT - 0.35f) / 0.5f));
                if (crownT > 0.9f)
                {
                    Destroy(crown.gameObject);
                    crown = null;
                }
            }
            // giọt toé: bay lên rồi rơi (trọng lực), xoay, mờ ở 30 % cuối đời
            for (int i = drops.Count - 1; i >= 0; i--)
            {
                var d = drops[i];
                d.life += dt;
                d.v.y -= 2.6f * H * dt;
                d.p += d.v * dt;
                d.rt.anchoredPosition = d.p;
                d.rt.localEulerAngles = new Vector3(0, 0, d.rt.localEulerAngles.z + d.spin * dt);
                float a = Mathf.Clamp01((d.max - d.life) / (d.max * 0.3f));
                d.img.color = new Color(1, 1, 1, a);
                if (d.life >= d.max)
                {
                    Destroy(d.rt.gameObject);
                    drops.RemoveAt(i);
                    continue;
                }
                drops[i] = d;
            }
        }

        // nước toé quanh chân tướng (không có tướng: giữa trái dải): vương miện + 12 giọt + 3 lấp lánh bung
        void Splash()
        {
            if (!fx) return;
            var r = fx.rect;
            float H = r.height;
            if (H <= 1) return;
            Vector2 at = new Vector2(r.width * 0.28f, H * 0.12f);
            if (fg)
            {
                var local = (Vector2)fx.InverseTransformPoint(fg.position);
                at = local - r.min + new Vector2(0, H * 0.08f); // fx neo dưới trái (anchorMin 0)
            }
            var crownSp = Fx("toe");
            if (crownSp)
            {
                if (crown) Destroy(crown.gameObject);
                crown = Spawn("toe", crownSp, at, H * 0.62f);
                crown.pivot = new Vector2(0.5f, 0.1f);
                crown.anchoredPosition = at;
                crownT = 0;
            }
            var drop = Fx("giot");
            var foam = Fx("bot");
            var spark = Fx("lap_lanh");
            for (int i = 0; i < 15; i++)
            {
                var sp = i < 10 ? drop : i < 12 ? foam : spark;
                if (!sp) continue;
                float ang = Random.Range(-70f, 70f) * Mathf.Deg2Rad;
                float speed = Random.Range(0.9f, 1.7f) * H;
                var rt = Spawn("giot", sp, at, H * (i < 10 ? Random.Range(0.08f, 0.13f) : 0.1f));
                drops.Add(new Drop
                {
                    rt = rt, img = rt.GetComponent<Image>(), p = at, v = new Vector2(Mathf.Sin(ang) * speed, Mathf.Cos(ang) * speed),
                    life = 0, max = Random.Range(0.7f, 1.1f), spin = Random.Range(-200f, 200f),
                });
            }
        }

        RectTransform Spawn(string name, Sprite sp, Vector2 at, float h)
        {
            var rt = new GameObject(name, typeof(RectTransform)).GetComponent<RectTransform>();
            rt.SetParent(fx, false);
            rt.anchorMin = rt.anchorMax = Vector2.zero;
            rt.anchoredPosition = at;
            rt.sizeDelta = new Vector2(h * sp.rect.width / sp.rect.height, h);
            var img = rt.gameObject.AddComponent<Image>();
            img.sprite = sp;
            img.raycastTarget = false;
            return rt;
        }

        // ---------- tiền cảnh ----------

        void Update()
        {
            float dt = Mathf.Min(0.05f, Time.unscaledDeltaTime);
            t += dt;
            heroT += dt;
            AnimateFx(dt);
            FitRig();
            if (sticker == null) return;
            // đoạn mở đầu: clip ra sân (rig có clip đó) chạy một lần; rồi đứng lặp
            if (intro && appearLen > 0 && heroT < appearLen) sticker.Show(HeroViewer.Appear, heroT, false, 1, false, 0);
            else
            {
                intro = false;
                sticker.Show(HeroViewer.Idle, t, true, 1, false, 0);
            }
        }

        void LateUpdate()
        {
            if (waitForm == null || hero == null || Time.frameCount <= bindFrame || !AolaSticker.CanBuildNow) return;
            if (!AolaActor.Ready(waitForm)) return;
            sticker = AolaSticker.TryCreate(fg, hero, waitForm, heroH, false);
            waitForm = null;
            if (sticker == null) return;
            sticker.HideShadow(); // tướng đứng trên mép dải banner: không bóng (banner của họ cũng không)
            appearLen = sticker.HasClip(HeroViewer.Appear) ? sticker.Duration(HeroViewer.Appear) : 0;
            heroT = 0; // tướng dựng xong mới bắt đầu ra sân
        }
    }
}

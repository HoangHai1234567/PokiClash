// Đội mình diễn thắng / thua trên hộp kết quả trận (2026-12-04, người dùng: "phần thắng/thua vẫn chưa rõ ràng về âm thanh và hình ảnh.
// Có thể thêm animation thắng/thua cho các tướng"). Khung "doi_minh" trong prefab Dialogs/TranKetQua (menu "PokiClash/Prefab/Hộp thoại
// và màn/Kết quả trận: đội diễn thắng thua" dựng): đội đứng trên mép trên tờ giấy, chân lấn xuống giấy một chút, ngay trên con dấu (tờ
// giấy không cao thêm, không đè dòng nào trong tờ). Tướng đầu đội đứng giữa, trước, to nhất; hai con kia lùi sau (nhỏ hơn, chân cao
// hơn), quay mặt vào giữa. Mỗi tướng một rig thật (AolaSticker, dạng hiện theo sao như đội hình màn Tướng; rig chưa nạp thì chân dung
// tĩnh, dạng chưa có thì chân dung luôn), diễn theo WinLoseMotion (clip "win" / "lose" của rig nếu có, không thì cả hình diễn bằng mã):
// - thắng: lần lượt từ trái sang bật ra (0,88 → 1,07 → 1, nhón lên một chút), cách nhau WinStep nên nhảy mừng lệch pha; pháo giấy (ô màu
//   phẳng, lật như giấy) bung từ sau đội rồi rơi lất phất, sao nhỏ (icon "star") nháy quanh đầu;
// - thua: lần lượt hiện ra lún xuống, sụp vai, clip đứng chạy chậm, nhuộm tối; mỗi lần thở dài một giọt mồ hôi (icon "drop") trượt bên
//   thái dương.
// Bóng chân là ô bóng riêng của chỗ đứng (shader FootShadow, nằm yên trên giấy, co và nhạt khi thân nhảy lên); bóng của sticker tắt.
// Mỗi khung dựng tối đa một sticker (AolaSticker.CanBuildNow), không dựng trong khung mở hộp. Sticker (camera, RenderTexture) xoá ở
// Clear: hộp gọi lại Show, hoặc hộp bị huỷ (mọi nút, nút quảng cáo, Close đều đóng hộp; ModalService huỷ tờ sau 0,15 giây mờ dần).
using System.Collections.Generic;
using PokiClash.Core;
using PokiClash.Game;
using PokiClash.UI;
using UnityEngine;
using UnityEngine.UI;

namespace PokiClash
{
    public sealed class ResultTeamRow : MonoBehaviour
    {
        [System.Serializable]
        public struct Spot
        {
            public RectTransform root, body; // root: chỗ chân (dời theo số tướng); body: con của root, gốc ở chân, nhận dáng diễn
            public CanvasGroup group;        // hiện dần lúc ra
            public HeroPortrait portrait;    // con của body, chờ rig hoặc dạng chưa có
            public Image shadow;             // con của root (sau body), bóng chân
            public Image sweat;              // con của body, giọt mồ hôi khi thua
        }

        // 0: tướng đầu đội (giữa, vẽ sau cùng), 1: trái, 2: phải (prefab xếp 1, 2, 0)
        [SerializeField] Spot[] spots;
        [SerializeField] Image[] confetti; // giấy màu (Image không ảnh), nửa đầu ở lớp sau đội, nửa sau ở lớp trước
        [SerializeField] Image[] stars;    // sao nhỏ lớp trước

        // Dùng khi nướng prefab (Editor).
        public void Setup(Spot[] list, Image[] paper, Image[] sparkle)
        {
            spots = list;
            confetti = paper;
            stars = sparkle;
        }

        // chỗ đứng theo số tướng, thứ tự đội (0 = đầu đội): x, chân (so với mép trên tờ giấy, âm là lấn xuống giấy), chiều cao dáng đứng,
        // hướng nhìn (+1 sang phải: hình gốc của rig; -1 lật). Tờ rộng 900: con bên ở ±250 rộng tới ~±400 vẫn trong tờ. Chân con giữa ở
        // -40: bóng (cao ~0,24 bề rộng) xuống tới ~-70, trên đỉnh con dấu (~-93 ở giữa: ô dấu bắt đầu ở -56, dấu 190 cao giữa ô 265).
        static readonly Vector4[][] Stands =
        {
            new[] { new Vector4(0, -40, 240, 1) },
            new[] { new Vector4(-135, -40, 236, 1), new Vector4(150, -24, 214, -1) },
            new[] { new Vector4(0, -40, 240, 1), new Vector4(-250, -22, 206, 1), new Vector4(250, -22, 206, -1) },
        };

        // nhịp ra: con đầu sau khi tờ trượt vào xong (0,32 s) và dấu đã đóng (chạm giấy 0,12 s); con sau cách WinStep (lệch pha nhảy)
        const float WinFirst = 0.34f, WinStep = 0.17f, WinEnter = 0.3f;
        const float LoseFirst = 0.4f, LoseStep = 0.14f, LoseEnter = 0.24f;
        const float RigWait = 0.5f;        // rig chưa nạp xong quá chừng này sau lúc ra thì hiện chân dung chờ
        const float LoseIdleSpeed = 0.6f;  // thua, rig không có clip riêng: clip đứng chạy chậm (uể oải)
        const float MaxHalfW = 0.78f, MinFit = 0.66f; // rig dài ngang (rồng, rắn): nửa bề ngang dáng đứng quá MaxHalfW lần chiều cao thì thu nhỏ
        const float ShadowW = 0.8f;        // bề rộng bóng theo chiều cao dáng đứng

        readonly AolaSticker[] anim = new AolaSticker[3];
        readonly HeroDef[] heroes = new HeroDef[3];
        readonly string[] waitForm = new string[3];
        readonly string[] clip = new string[3];
        readonly bool[] own = new bool[3];
        readonly float[] height = new float[3], face = new float[3], appear = new float[3], fit = new float[3];
        readonly Image[][] porImg = new Image[3][];
        int count, bindFrame;
        bool playing, win;
        float t;

        // Đội diễn thắng / thua: heroIds theo thứ tự đội (tối đa 3), mã không có trong dữ liệu thì bỏ qua.
        public void Play(IList<string> heroIds, bool won)
        {
            Clear();
            var d = App.Data;
            if (heroIds == null || d == null || spots == null) return;
            count = 0;
            int max = Mathf.Min(spots.Length, anim.Length);
            foreach (var id in heroIds)
            {
                if (count >= max) break;
                var h = string.IsNullOrEmpty(id) ? null : d.Hero(id);
                if (h != null) heroes[count++] = h;
            }
            if (count == 0) return;
            win = won;
            playing = true;
            t = 0;
            bindFrame = Time.frameCount;
            var stand = Stands[count - 1];
            // ra lần lượt từ trái sang phải (thứ hạng theo x)
            for (int i = 0; i < count; i++)
            {
                int rank = 0;
                for (int j = 0; j < count; j++)
                    if (stand[j].x < stand[i].x) rank++;
                appear[i] = win ? WinFirst + WinStep * rank : LoseFirst + LoseStep * rank;
            }
            for (int i = 0; i < spots.Length; i++)
            {
                var sp = spots[i];
                bool on = i < count;
                sp.root.gameObject.SetActive(on);
                if (!on) continue;
                var h = heroes[i];
                var st = stand[i];
                height[i] = st.z;
                face[i] = st.w;
                fit[i] = 1;
                sp.root.anchoredPosition = new Vector2(st.x, st.y);
                sp.root.localScale = Vector3.one;
                sp.body.anchoredPosition = Vector2.zero;
                sp.body.localScale = Vector3.one;
                sp.body.localEulerAngles = Vector3.zero;
                if (sp.group) sp.group.alpha = 0;
                if (sp.sweat)
                {
                    sp.sweat.gameObject.SetActive(false);
                    Fill(sp.sweat, "drop");
                }
                if (sp.shadow && !FootShadow.Apply(sp.shadow)) sp.shadow.gameObject.SetActive(false); // chưa có material: Image trơn là ô đặc
                string form = HeroArt.FormOf(h).aola;
                bool rig = AolaActor.Find(form, out _, out _);
                // chân dung: chân hình (đáy phần có hình, PortraitBoxes) ở chân chỗ đứng, cao như rig (như ArenaSquad)
                if (sp.portrait)
                {
                    var c = PortraitBoxes.Of(form);
                    sp.portrait.Bind(h, st.z * 1.2f / Mathf.Max(0.2f, c.height));
                    var pr = sp.portrait.Rect;
                    pr.anchorMin = pr.anchorMax = new Vector2(0.5f, 0);
                    pr.pivot = new Vector2(c.center.x, c.yMin);
                    pr.anchoredPosition = Vector2.zero;
                    pr.localScale = new Vector3(st.w < 0 ? -1 : 1, 1, 1);
                    porImg[i] = sp.portrait.GetComponentsInChildren<Image>(true);
                }
                Portrait(i, !rig);
                if (rig)
                {
                    waitForm[i] = form;
                    AolaActor.Ready(form);
                }
            }
            if (win && stars != null)
                foreach (var s in stars)
                    Fill(s, "star");
            for (int i = 0; i < count; i++) Pose(i);
        }

        // ảnh icon nướng trong prefab mất (ArtLibrary đổi): lấy lại theo tên; vẫn không có thì Sweat / Stars bỏ qua (Image không ảnh là ô trắng)
        static void Fill(Image img, string icon)
        {
            if (img && !img.sprite && App.Art) Theme.SetSprite(img, App.Art.Icon(icon));
        }

        // hộp bị huỷ (đóng): chỉ xoá sticker (camera, RenderTexture, diễn viên ở xa trong cảnh); khung đi theo hộp
        void OnDestroy() => Drop();

        void Drop()
        {
            playing = false;
            count = 0;
            for (int i = 0; i < anim.Length; i++)
            {
                anim[i]?.Destroy();
                anim[i] = null;
                heroes[i] = null;
                waitForm[i] = null;
                porImg[i] = null;
            }
        }

        void Portrait(int i, bool on)
        {
            var p = spots[i].portrait;
            if (p && p.gameObject.activeSelf != on) p.gameObject.SetActive(on);
        }

        // xoá sticker, ẩn chỗ đứng, giấy, sao (hộp gọi Show lại, hoặc trước mỗi lần Play)
        public void Clear()
        {
            Drop();
            if (spots != null)
                foreach (var sp in spots)
                    if (sp.root) sp.root.gameObject.SetActive(false);
            if (confetti != null)
                foreach (var c in confetti)
                    if (c) c.enabled = false;
            if (stars != null)
                foreach (var s in stars)
                    if (s) s.enabled = false;
            cLife = null;
            burst = false;
        }

        void Update()
        {
            if (!playing) return;
            float dt = Mathf.Min(0.05f, Time.unscaledDeltaTime);
            t += dt;
            for (int i = 0; i < count; i++) Pose(i);
            if (win)
            {
                Confetti(dt);
                Stars();
            }
        }

        // dựng sticker đang chờ: không trong khung mở hộp, mỗi khung một cái, theo thứ tự ra
        void LateUpdate()
        {
            if (!playing || Time.frameCount <= bindFrame) return;
            for (int i = 0; i < count; i++)
                if (waitForm[i] != null && t > appear[i] + RigWait) Portrait(i, true);
            if (!AolaSticker.CanBuildNow) return;
            int next = -1;
            for (int i = 0; i < count; i++)
                if (waitForm[i] != null && AolaActor.Ready(waitForm[i]) && (next < 0 || appear[i] < appear[next])) next = i;
            if (next < 0) return;
            var sp = spots[next];
            var s = AolaSticker.TryCreate(sp.body, heroes[next], waitForm[next], height[next], face[next] < 0);
            waitForm[next] = null;
            if (s == null)
            {
                Portrait(next, true);
                return;
            }
            s.HideShadow(); // bóng riêng của chỗ đứng: nằm yên trên giấy khi thân nhảy (bóng của sticker đi theo thân)
            anim[next] = s;
            clip[next] = WinLoseMotion.ClipFor(s, win, out own[next]);
            if (s.Extent(StageView.Idle, out float mx, out _, out _) && mx > MaxHalfW) fit[next] = Mathf.Max(MinFit, MaxHalfW / mx);
            Portrait(next, false);
            if (sp.sweat) sp.sweat.transform.SetAsLastSibling(); // giọt mồ hôi trước hình tướng (sticker vừa thêm vào cuối body)
            Pose(next);
        }

        // ra sân (alpha, phóng, nhón) rồi diễn thắng / thua; bóng, giọt mồ hôi
        void Pose(int i)
        {
            var sp = spots[i];
            float lt = t - appear[i];
            float enter = win ? WinEnter : LoseEnter;
            float a = 0, pop = 1, dy = 0;
            if (lt >= 0)
            {
                if (win)
                {
                    a = Mathf.Clamp01(lt / 0.08f);
                    if (lt < 0.14f) pop = Mathf.Lerp(0.88f, 1.07f, OutQuad(lt / 0.14f));
                    else if (lt < enter) pop = Mathf.Lerp(1.07f, 1, Smooth((lt - 0.14f) / (enter - 0.14f)));
                    float k = Mathf.Clamp01(lt / enter);
                    dy = 22 * 4 * k * (1 - k); // bật lên một chút
                }
                else
                {
                    a = Mathf.Clamp01(lt / 0.2f);
                    dy = 14 * (1 - OutQuad(Mathf.Clamp01(lt / enter))); // hạ xuống nặng nề
                }
            }
            float pt = Mathf.Max(0, lt - enter);
            var s = anim[i];
            bool mine = s != null && own[i];
            var p = WinLoseMotion.Sample(win, pt, face[i], mine);
            float h = height[i] * fit[i];
            sp.body.anchoredPosition = new Vector2(p.offset.x * h, p.offset.y * h + dy);
            float k2 = pop * fit[i];
            sp.body.localScale = new Vector3(p.scale.x * k2, p.scale.y * k2, 1);
            sp.body.localEulerAngles = new Vector3(0, 0, p.rot);
            if (sp.group) sp.group.alpha = a;
            if (s != null)
            {
                s.Tint = p.tint;
                // clip riêng: chạy từ lúc ra xong; dáng đứng: chạy từ lúc ra (thua thì chậm), chưa ra thì đứng khung đầu (camera không chụp lại)
                float ct = mine ? pt : lt <= 0 ? 0 : win ? lt : lt * LoseIdleSpeed;
                s.Show(clip[i], ct, true, 1, false, 0);
            }
            else if (porImg[i] != null)
                foreach (var img in porImg[i])
                    if (img) img.color = new Color(p.tint, p.tint, p.tint, img.color.a);
            Shadow(i, p, dy, pop);
            if (!win) Sweat(i, pt);
        }

        // bóng nằm yên trên giấy dưới chân: co, nhạt theo độ cao thân rời đất (dáng diễn + cú nhảy của clip rig), loang / co theo thân
        // của rig (AolaSticker.TrackBody)
        void Shadow(int i, WinLoseMotion.Pose p, float dy, float pop)
        {
            var img = spots[i].shadow;
            if (!img || !img.gameObject.activeSelf) return;
            var s = anim[i];
            float h = height[i] * fit[i];
            float lift = Mathf.Max(0, p.offset.y + dy / Mathf.Max(1, h)) + (s != null ? Mathf.Max(0, s.RigLift) : 0);
            float w = ShadowW * h * pop * p.scale.x * (s != null ? s.ShadowW : 1) * FootShadow.Shrink(lift);
            var r = img.rectTransform;
            r.sizeDelta = new Vector2(w, w * FootShadow.Flat);
            r.anchoredPosition = new Vector2((p.offset.x + (s != null ? s.ShadowX : 0)) * h, 0);
            img.color = FootShadow.Tint((s != null ? s.ShadowA : 1) * FootShadow.Fade(lift));
        }

        // giọt mồ hôi bên thái dương (phía mặt) mỗi vòng thở dài (WinLoseMotion.LoseCycle; rig có clip "lose" riêng cũng theo nhịp này):
        // hiện ngay lúc thở ra, trượt xuống, mờ; trước lúc sụp xong thì ẩn. Con của body nên đi theo dáng (lún, cúi); chỗ tính theo chiều
        // cao dáng đứng lúc dựng (body đã nhân fit)
        void Sweat(int i, float pt)
        {
            var img = spots[i].sweat;
            if (!img || !img.sprite) return;
            float u = pt - WinLoseMotion.SlumpIn;
            float k = -1;
            if (u >= 0)
            {
                u = Mathf.Repeat(u, WinLoseMotion.LoseCycle);
                const float from = 0.85f, len = 1.1f;
                if (u >= from && u < from + len) k = (u - from) / len;
            }
            bool on = k >= 0;
            if (img.gameObject.activeSelf != on) img.gameObject.SetActive(on);
            if (!on) return;
            float hh = height[i];
            var r = img.rectTransform;
            r.anchoredPosition = new Vector2(face[i] * 0.36f * hh, 0.84f * hh - 18 * k * k);
            r.localEulerAngles = new Vector3(0, 0, -face[i] * 14);
            float a = k < 0.15f ? k / 0.15f : k > 0.55f ? 1 - Smooth((k - 0.55f) / 0.45f) : 1;
            img.color = new Color(1, 1, 1, a);
        }

        // ---------- pháo giấy, sao (thắng) ----------

        // màu giấy tươi, phẳng: #ff5a4a, #ffd23a, #4eb6f2, #5cd27e, #ff7fbf, #a78bff (Color32, không gọi API Unity lúc nạp lớp)
        static readonly Color32[] Paper =
        {
            new Color32(255, 90, 74, 255), new Color32(255, 210, 58, 255), new Color32(78, 182, 242, 255), new Color32(92, 210, 126, 255),
            new Color32(255, 127, 191, 255), new Color32(167, 139, 255, 255),
        };

        Vector2[] cPos, cVel;
        float[] cLife, cSpin, cRot;
        bool burst;
        float rainAcc;

        float FirstAppear
        {
            get
            {
                float m = float.MaxValue;
                for (int i = 0; i < count; i++) m = Mathf.Min(m, appear[i]);
                return m;
            }
        }

        // bung một lần lúc con đầu ra (từ sau đội, lên cao rồi rơi), sau đó lất phất rơi từ trên đầu đội xuống tới mép giấy thì tan
        void Confetti(float dt)
        {
            if (confetti == null || confetti.Length == 0) return;
            int n = confetti.Length;
            if (cLife == null || cLife.Length != n)
            {
                cPos = new Vector2[n];
                cVel = new Vector2[n];
                cLife = new float[n];
                cSpin = new float[n];
                cRot = new float[n];
            }
            float t0 = FirstAppear + 0.06f;
            if (t < t0) return;
            if (!burst)
            {
                burst = true;
                for (int i = 0; i < n; i++)
                    Spawn(i, new Vector2(Rand(-270, 270), Rand(60, 170)), new Vector2(Rand(-260, 260), Rand(380, 640)), Rand(1.5f, 2.3f));
                rainAcc = 0;
            }
            else if (t > t0 + 1.2f)
            {
                rainAcc = Mathf.Min(3, rainAcc + dt * 4.5f);
                for (int i = 0; i < n && rainAcc >= 1; i++)
                {
                    if (cLife[i] > 0) continue;
                    rainAcc -= 1;
                    Spawn(i, new Vector2(Rand(-410, 410), Rand(330, 380)), new Vector2(Rand(-40, 40), -Rand(50, 110)), Rand(2.6f, 3.4f));
                }
            }
            for (int i = 0; i < n; i++)
            {
                var img = confetti[i];
                if (!img || cLife[i] <= 0) continue;
                cLife[i] -= dt;
                if (cLife[i] <= 0)
                {
                    img.enabled = false;
                    continue;
                }
                var v = cVel[i];
                v.y -= 900 * dt;
                v.x *= Mathf.Exp(-1.6f * dt);
                if (v.y < -170) v.y = -170; // giấy rơi lững lờ
                cVel[i] = v;
                cPos[i] += new Vector2(v.x + Mathf.Sin(t * 5 + i * 1.7f) * 36, v.y) * dt;
                if (cPos[i].y < 8) cLife[i] = Mathf.Min(cLife[i], 0.2f); // chạm giấy: tan nhanh
                cRot[i] += cSpin[i] * dt;
                var r = img.rectTransform;
                r.anchoredPosition = cPos[i];
                r.localEulerAngles = new Vector3(0, 0, cRot[i]);
                r.localScale = new Vector3(Mathf.Cos(t * 7 + i * 2.3f), 1, 1); // lật như tờ giấy
                var c = img.color;
                img.color = new Color(c.r, c.g, c.b, Mathf.Clamp01(cLife[i] / 0.35f));
            }
        }

        void Spawn(int i, Vector2 at, Vector2 vel, float life)
        {
            cPos[i] = at;
            cVel[i] = vel;
            cLife[i] = life;
            cSpin[i] = Rand(-540, 540);
            cRot[i] = Rand(0, 360);
            var img = confetti[i];
            if (!img) return;
            img.enabled = true;
            img.color = Paper[UnityEngine.Random.Range(0, Paper.Length)];
            img.rectTransform.anchoredPosition = at;
        }

        // sao nháy quanh đầu đội: mỗi sao một vòng riêng (phóng 0 → 1 → 0, xoay chậm), mỗi vòng một chỗ mới (giả ngẫu nhiên theo số vòng)
        void Stars()
        {
            if (stars == null) return;
            float t0 = FirstAppear + 0.2f;
            for (int i = 0; i < stars.Length; i++)
            {
                var img = stars[i];
                if (!img || !img.sprite) continue;
                float len = 1.3f + 0.15f * i, lt = t - t0 - 0.23f * i;
                if (lt < 0)
                {
                    img.enabled = false;
                    continue;
                }
                int cycle = Mathf.FloorToInt(lt / len);
                float k = lt / len - cycle;
                img.enabled = true;
                var r = img.rectTransform;
                r.anchoredPosition = new Vector2(Hash(i, cycle, 0) * 780 - 390, 190 + Hash(i, cycle, 1) * 140); // trên đầu đội, ít đè mặt
                float sz = Mathf.Sin(k * Mathf.PI);
                r.localScale = new Vector3(sz, sz, 1);
                r.localEulerAngles = new Vector3(0, 0, 50 * k + 72 * Hash(i, cycle, 2));
            }
        }

        static float Rand(float a, float b) => UnityEngine.Random.Range(a, b);

        // 0..1 cố định theo (sao, vòng, kênh)
        static float Hash(int i, int cycle, int ch)
        {
            uint x = (uint)(i * 73856093) ^ (uint)(cycle * 19349663) ^ (uint)(ch * 83492791 + 12345);
            x ^= x >> 13;
            x *= 0x5bd1e995;
            x ^= x >> 15;
            return (x & 0xFFFF) / 65535f;
        }

        static float OutQuad(float k) => 1 - (1 - k) * (1 - k);
        static float Smooth(float k)
        {
            k = Mathf.Clamp01(k);
            return k * k * (3 - 2 * k);
        }
    }
}

// Thanh tải "Tí Tách lướt sóng" (người dùng 2026-11-30: "thiết kế hẳn lại 1 thanh đẹp hơn, sáng tạo hơn, độc đáo hơn", cảm hứng repo
// sakuga-vfx của Justin Finkelman, MIT; chọn dải khung chính bản B). Học đúng bài của repo: phần phải trông như vẽ thì là tranh vẽ (gen
// Magnific, project PokiWar, cắt bằng ArtGen/Sakuga/song/cat_song.py), phần chuyển động chạy trên lò xo bằng code, hiệu ứng rời đi bằng
// co nhỏ, một chữ mỗi phản ứng đúng lúc va chạm. (Bản mây giông chép repo cũ nằm trong lịch sử git.)
// - Thanh: viền mực + lòng kem + nước (khung 5 của dải B). Nước lộ tới mép phải nhất của mặt sóng (Image Filled, trong mặt nạ lòng).
// - Ngọn sóng: 6 khung vẽ lặp (bọt sôi trên môi, giọt rơi), nhịp 9 → 16 khung / giây theo tốc độ tải; phần trên to dần theo tiến độ
//   (lò xo), phần trong là nét mặt sóng + mảng kem phủ bên phải nên dải bọt của thân nước luôn liền.
// - Tí Tách: 5 dáng vẽ (ngồi, cúi lấy đà, lướt, bật nhảy, ngồi vui) + ván riêng. Đứng ở chỗ ván trên sườn sóng từng khung, theo lò xo
//   nên nhún tự nhiên; tải vọt lên thì cúi 0,2 s rồi lướt (nén giãn giữ thể tích), chậm lại thì ngồi; WHOOSH! một lần khi đang lướt.
// - Đầy: sóng đập đầu phải (vương miện nước 6 khung), BAM!, Tí Tách bật lên trời (ván xoay hai vòng bay riêng), đáp xuống đầu thanh
//   ngồi vui, nảy nén, lấp lánh. OnDone gọi lúc sóng đập.
// - Lớp hiệu ứng (SakugaFx, có thì dùng): giọt toé khỏi môi sóng, vạch tốc độ sau lưng, bọt vụn, chữ; không có lớp (BootTitle) thì chỉ
//   phần vẽ.
// Hai chế độ: ShipVoyage gọi Set(v); BootTitle (external) tự đọc fillAmount của Image "loi" cũ.
// Năm hệ (người dùng 2026-11-30 "làm tiếp cho 4 hệ còn lại"): ngoài Tí Tách (Thủy, art) còn 4 bộ tranh cùng khung thanh, cùng cách chạy
// (others): Tiểu Quỷ Lava cưỡi khiên trên sóng dung nham (Hỏa), Cầu Gai cưỡi lá trên sóng lá (Mộc), Thiết Tinh cưỡi phiến tinh thể trên
// sóng tinh thể (Kim), Sọ Thạch cưỡi phiến đá trên sóng cát (Thổ); tranh ArtGen/Sakuga/he (cat_he.py → Baked/Sakuga/Luot<Hệ>). Mỗi
// lần mở game chọn một hệ khác hệ lần trước (PlayerPrefs), cả phiên dùng chung (BootTitle, ChuyenTau cùng một hệ); hạt toé (giọt, bọt,
// bụi) theo màu chất liệu của hệ (tint).
// Dựng / gắn lại: SakugaKitMenu.SurfInto (menu "Sakuga: thanh tải lướt sóng", ShipBuild, BootTitleMenu gọi). Số đo ở thang master của
// tranh (thanh dày T = 96 px), k = đơn vị UI trên 1 px master.
using System;
using TMPro;
using UnityEngine;
using UnityEngine.UI;
using Random = UnityEngine.Random;

namespace PokiClash.UI
{
    public sealed class SakugaProgress : MonoBehaviour, ISakugaPainter
    {
        public const int Sit = 0, Crouch = 1, Ride = 2, Jump = 3, Happy = 4;

        // phần vẽ + số đo, editor điền khi gắn prefab
        [Serializable]
        public sealed class SurfArt
        {
            public RectTransform root; // "thanh": canvas tranh (w × h px master), tâm ở giữa
            public Image water, crestIn, crestTop, splash, rider, board;
            public Sprite[] crestInFrames, crestTopFrames, splashFrames, poses; // poses: ngồi, cúi, lướt, nhảy, vui
            public Vector2[] ride; // chỗ ván trên sườn từng khung sóng: (dx so với neo mặt sóng, cao hơn mép lòng trên), px master
            public float[] faceMax; // mép phải nhất của mặt sóng so với neo, từng khung
            public float k = 0.79f, w, h, T = 96, innerL, innerR, innerT, outerT, outerL, outerR;
            public float crestReach = 300; // sườn sóng (phần trên) dài bao nhiêu px master về bên trái neo, ở cỡ 1
            public string id = "thuy"; // hệ
            public bool tint; // hạt toé theo màu chất liệu (drop, foam, puff); tắt: màu nước của lớp hiệu ứng (bản Thủy)
            public Color drop, foam, puff;
        }

        [SerializeField] SurfArt art = new SurfArt();
        [SerializeField] SurfArt[] others = new SurfArt[0]; // 4 hệ còn lại; art đổi sang bộ được chọn lúc chạy (UseVariant)
        [SerializeField] Image fill; // Image "loi" cũ (tắt): ghi tiến độ cho ai còn đọc; BootTitle ghi vào đây
        [SerializeField] TextMeshProUGUI pct;
        [SerializeField] bool external; // BootTitle: đọc tiến độ từ fill.fillAmount
        [Header("Chỉnh")]
        public float rideForward = 0.15f; // ván dời về phía môi sóng (phần T)
        public float rideSink = 0.16f; // ván lún vào sóng (phần T)
        public float rideTilt = 6; // độ nghiêng mũi ván khi lướt

        public Action OnDone;

        float p, goal, t, spd, phase, slowT, jumpT, crouchT;
        int frame, pose = Sit, splashF = -1;
        bool done, dismissed, said, landed;
        float accDrop, accLine;
        Vector2 jumpFrom;
        readonly SkSpring size = new SkSpring(0, 160, 16), rx = new SkSpring(0, 260, 22), ry = new SkSpring(0, 260, 22), squash = new SkSpring(0, 380, 14),
            tag = new SkSpring(1, 500, 13), shrink = new SkSpring(1, 200, 20), spark = new SkSpring(0, 260, 13);
        SakugaFx fx;
        string lastPct;

        public float Value => p;
        public bool Done => done;
        // thời gian từ lúc sóng đập, theo đồng hồ của thanh (mỗi khung tối đa 0,05 s): >= JumpDur là Tí Tách đã đáp
        public float JumpTime => done ? jumpT : 0;
        public SurfArt Art => art;

        // Dùng khi nướng prefab (Editor).
        public void Setup(SurfArt a, Image fillImage, TextMeshProUGUI pctText, bool readFill, SurfArt[] extra = null)
        {
            art = a;
            others = extra ?? new SurfArt[0];
            all = null;
            fill = fillImage;
            pct = pctText;
            external = readFill;
        }

        // ---------- năm hệ ----------

        SurfArt[] all; // [Thủy, các hệ khác], chụp trước lần đổi art đầu tiên
        static int pick = -1; // hệ của phiên chơi
        const string PickKey = "sakuga_thanh_tai_he";

        // Editor của dự án tắt tải lại domain khi vào Play (Enter Play Mode Options): biến tĩnh giữ qua các lần Play, nên mỗi lần vào
        // Play ra mãi một hệ (người dùng 2026-11-30 "vào mấy lần thấy mỗi hệ mộc"); đặt lại lúc bắt đầu mỗi phiên chạy
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetPick() => pick = -1;

        SurfArt[] All()
        {
            if (all != null) return all;
            var l = new System.Collections.Generic.List<SurfArt> { art };
            if (others != null)
                foreach (var o in others)
                    if (o != null && o.root)
                        l.Add(o);
            return all = l.ToArray();
        }

        public int VariantCount => All().Length;
        public string VariantId => art != null ? art.id : "";

        // bật bộ tranh i (0 = Thủy), tắt các bộ khác
        public void UseVariant(int i)
        {
            var a = All();
            i = Mathf.Clamp(i, 0, a.Length - 1);
            for (int j = 0; j < a.Length; j++)
                if (a[j].root)
                    a[j].root.gameObject.SetActive(j == i);
            art = a[i];
        }

        void Awake()
        {
            int n = VariantCount;
            if (n < 2) return;
            if (pick < 0 || pick >= n)
            {
                int last = -1;
                try { last = PlayerPrefs.GetInt(PickKey, -1); }
                catch (Exception) { }
                pick = Random.Range(0, last >= 0 && last < n ? n - 1 : n);
                if (last >= 0 && last < n && pick >= last) pick++; // khác hệ lần mở game trước
                try { PlayerPrefs.SetInt(PickKey, pick); }
                catch (Exception) { }
            }
            UseVariant(pick);
        }

        Color DropCol => art.tint ? art.drop : fx.water;
        Color FoamCol => art.tint ? art.foam : fx.fill;
        Color PuffCol => art.tint ? art.puff : fx.water;

        // tiến độ đích 0..1; lùi lại thì xoá trạng thái xong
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
            p = goal = spd = 0;
            dismissed = false;
            size.Snap(0);
            shrink.Snap(1);
            spark.Snap(0);
            var s = SitSpot();
            rx.Snap(s.x);
            ry.Snap(s.y);
            pose = Sit;
            Apply(0);
        }

        // màn tải mờ đi: mọi thứ co nhỏ (không mờ dần)
        public void Dismiss() => dismissed = true;

        void Clear()
        {
            done = false;
            said = false;
            landed = false;
            splashF = -1;
            jumpT = 0;
            spark.to = 0;
        }

        void OnEnable() => Hook();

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

        public bool Busy => isActiveAndEnabled && spark.x > 0.02f;

        void Update() => Step(Time.unscaledDeltaTime);

        // ---------- toạ độ: px master (từ góc trên trái canvas tranh) → toạ độ cục bộ của "thanh" ----------

        Vector2 P(float mx, float my) => new Vector2((mx - art.w * 0.5f) * art.k, (art.h * 0.5f - my) * art.k);

        float FrontX => art.innerL + p * (art.innerR - art.innerL);

        // chỗ ngồi chờ ở đầu trái (chưa có sóng) và chỗ đáp ở đầu phải, trên mép trên của thanh
        Vector2 SitSpot() => new Vector2(art.innerL + 0.75f * art.T, art.outerT + 0.04f * art.T);
        Vector2 LandSpot() => new Vector2(art.outerR - 0.85f * art.T, art.outerT + 0.04f * art.T);

        Vector2 RideSpot(float S)
        {
            if (art.ride == null || art.ride.Length == 0) return SitSpot();
            Vector2 avg = Vector2.zero;
            foreach (var r in art.ride) avg += r;
            avg /= art.ride.Length;
            var r0 = Vector2.Lerp(avg, art.ride[frame % art.ride.Length], 0.5f); // nửa phần nhấp nhô của từng khung: nhún
            float x = FrontX + (r0.x + rideForward * art.T) * S;
            float y = art.innerT - (r0.y - rideSink * art.T) * S;
            return new Vector2(x, y);
        }

        // ---------- đồng hồ ----------

        public void Step(float dt)
        {
            dt = Mathf.Min(dt, 0.05f);
            Hook();
            if (!art.root) return;
            t += dt;
            if (external && fill) Set(fill.fillAmount);
            float was = p;
            if (!done && p < goal) p = Mathf.Min(goal, p + dt * Mathf.Clamp((goal - p) * 3, 0.12f, 0.9f));
            spd = Mathf.Lerp(spd, dt > 0 ? (p - was) / dt : 0, Mathf.Min(1, dt * 8));

            // khung sóng: nhanh hơn khi tải nhanh
            int n = art.crestTopFrames != null ? art.crestTopFrames.Length : 0;
            phase += dt * Mathf.Clamp(9 + spd * 40, 9, 16);
            if (n > 0) frame = (int)phase % n;

            if (!done && p >= 1) Slam();
            if (done) StepJump(dt);
            else StepRide(dt);

            // sóng to dần theo tiến độ, nhưng sườn không dài quá chỗ còn lại tới đầu trái (khỏi bị cắt thẳng ở mép thanh)
            float room = (FrontX - art.outerL + 0.35f * art.T) / Mathf.Max(1, art.crestReach);
            size.to = done || dismissed || p < 0.003f ? 0
                : Mathf.Min(room, Mathf.Max(0.28f, Mathf.SmoothStep(0, 1, p / 0.14f)) * (0.93f + 0.07f * Mathf.Min(1, spd * 8)));
            shrink.to = dismissed ? 0 : 1;
            size.Step(dt);
            rx.Step(dt);
            ry.Step(dt);
            squash.Step(dt);
            shrink.Step(dt);
            spark.Step(dt);
            Apply(dt);
        }

        void StepRide(float dt)
        {
            bool riding = p > 0.003f;
            // dáng theo tốc độ: vọt lên thì cúi lấy đà 0,2 s rồi lướt; chậm hẳn 0,4 s thì ngồi
            int want = pose;
            if (!riding) want = Sit;
            else if (pose == Sit && spd > 0.06f)
            {
                want = Crouch;
                crouchT = 0.2f;
            }
            else if (pose == Crouch)
            {
                crouchT -= dt;
                if (crouchT <= 0) want = Ride;
            }
            else if (pose == Ride)
            {
                slowT = spd < 0.025f ? slowT + dt : 0;
                if (slowT > 0.4f) want = Sit;
            }
            SetPose(want);
            var spot = riding ? RideSpot(Mathf.Max(0, size.x)) : SitSpot();
            rx.to = spot.x;
            ry.to = spot.y;
            if (!fx || dismissed || !riding) return;

            // hiệu ứng theo tốc độ (repo: chậm thì im, nhanh mới văng)
            float S = Mathf.Max(0.28f, size.x);
            var lip = LipPoint(S);
            accDrop += dt * (1.5f + spd * 30);
            while (accDrop > 1)
            {
                accDrop -= 1;
                fx.Drops(ToFx(lip), Random.Range(1, 3), Mathf.PI * 0.62f, 0.4f, (90 + spd * 140) * Kp, Random.Range(1.8f, 2.8f) * Kp, 0.38f, DropCol, FoamCol);
            }
            if (pose == Ride && spd > 0.05f)
            {
                accLine += dt * (2 + spd * 30);
                while (accLine > 1)
                {
                    accLine -= 1;
                    var back = new Vector2(rx.x - 0.9f * art.T, ry.x - Random.Range(0.25f, 0.9f) * art.T);
                    fx.Lines(ToFx(back), 1, Mathf.PI, (26 + spd * 140) * Kp, 3 * Kp, 0.28f);
                    if (Random.value < 0.35f)
                        fx.Puff(ToFx(new Vector2(FrontX - (1.2f + Random.value) * art.T * S, art.innerT - 0.15f * art.T)), 2,
                            Random.Range(2.5f, 4f) * Kp, new Vector2(-Random.Range(30f, 60f), Random.Range(4f, 14f)) * Kp, 0.5f, 1, PuffCol);
                }
                if (!said && p > 0.25f && p < 0.85f)
                {
                    said = true;
                    fx.Word(SkWord.Whoosh, ToFx(new Vector2(rx.x - 1.9f * art.T, ry.x - 0.75f * art.T)), 175 * Kp, 0.12f, 1.1f);
                }
            }
        }

        Vector2 LipPoint(float S)
        {
            var r = art.ride != null && art.ride.Length > 0 ? art.ride[frame % art.ride.Length] : Vector2.zero;
            return new Vector2(FrontX + (r.x + 0.4f * art.T) * S, art.innerT - (r.y + 0.04f * art.T) * S);
        }

        // sóng đập đầu phải: vương miện nước, BAM!, Tí Tách bật lên (ván bay riêng)
        void Slam()
        {
            done = true;
            jumpT = 0;
            landed = false;
            splashF = 0;
            jumpFrom = new Vector2(rx.x, ry.x);
            SetPose(Jump);
            squash.v = 9;
            if (fx && !dismissed)
            {
                var end = ToFx(new Vector2(art.outerR - 0.5f * art.T, art.innerT - 0.4f * art.T));
                fx.Word(SkWord.Bam, ToFx(new Vector2(art.outerR - 3.2f * art.T, art.outerT - 1.3f * art.T)), 150 * Kp, -0.12f, 1.05f);
                fx.Ticks(end, 3, 26 * Kp, 10 * Kp, 0.9f, 0.45f);
                fx.Drops(end, 6, Mathf.PI * 0.5f, 0.9f, 190 * Kp, 3 * Kp, 0.6f, DropCol, FoamCol);
            }
            tag.x = 1.5f;
            OnDone?.Invoke();
        }

        public const float JumpDur = 0.52f;

        void StepJump(float dt)
        {
            int n = art.splashFrames != null ? art.splashFrames.Length : 0;
            if (splashF >= 0)
            {
                splashF = (int)(jumpT * 13);
                if (splashF >= n) splashF = -1;
            }
            jumpT += dt;
            var land = LandSpot();
            if (!landed)
            {
                float u = Mathf.Clamp01(jumpT / JumpDur);
                var a = Vector2.Lerp(jumpFrom, land, u);
                a.y -= Mathf.Sin(u * Mathf.PI) * 1.7f * art.T; // y master hướng xuống: trừ là lên
                rx.Snap(a.x);
                ry.Snap(a.y);
                if (u >= 1)
                {
                    landed = true;
                    SetPose(Happy);
                    squash.v = -10; // đáp: nén xuống rồi nảy
                    spark.to = 1;
                    if (fx && !dismissed)
                    {
                        var foot = ToFx(land);
                        fx.Puff(foot + new Vector2(-30, 0) * Scale, 3, 5 * Kp, new Vector2(-30, 8) * Kp, 0.5f, 1, PuffCol);
                        fx.Puff(foot + new Vector2(30, 0) * Scale, 3, 5 * Kp, new Vector2(30, 8) * Kp, 0.5f, 1, PuffCol);
                    }
                }
            }
            else
            {
                rx.to = land.x;
                ry.to = land.y;
            }
        }

        void SetPose(int want)
        {
            if (want == pose) return;
            pose = want;
            squash.v += want == Crouch ? -6 : 5; // đổi dáng: nén / giãn một nhịp (giữ thể tích)
        }

        float Scale => fx ? fx.ScaleOf(art.root) * art.k : art.k; // 1 px master = ? đơn vị lớp hiệu ứng
        float Kp => Scale / SakugaFx.K; // tham số cỡ của SakugaFx tính theo px CSS × K

        Vector2 ToFx(Vector2 master) => fx.Local(art.root.TransformPoint(P(master.x, master.y)));

        // ---------- áp lên hình ----------

        void Apply(float dt)
        {
            float sh = Mathf.Max(0, shrink.x);
            float S = Mathf.Max(0, size.x) * sh;
            int fi = frame;
            // nước: tới mép phải nhất của mặt sóng (dưới mảng kem phủ); đầy thì cả thanh
            if (art.water)
            {
                float face = art.faceMax != null && art.faceMax.Length > 0 ? art.faceMax[fi % art.faceMax.Length] : 0;
                float edge = done ? art.w : p <= 0.003f ? 0 : FrontX + face;
                art.water.fillAmount = Mathf.Clamp01(edge / Mathf.Max(1, art.w));
            }
            bool crest = !done && p > 0.003f && S > 0.01f;
            if (art.crestIn)
            {
                art.crestIn.enabled = crest;
                if (crest)
                {
                    art.crestIn.sprite = Pick(art.crestInFrames, fi);
                    art.crestIn.rectTransform.anchoredPosition = P(FrontX, art.innerT);
                }
            }
            if (art.crestTop)
            {
                art.crestTop.enabled = crest;
                if (crest)
                {
                    art.crestTop.sprite = Pick(art.crestTopFrames, fi);
                    var rt = art.crestTop.rectTransform;
                    rt.anchoredPosition = P(FrontX, art.innerT);
                    float breath = 1 + 0.04f * Mathf.Sin(t * 3.1f);
                    rt.localScale = new Vector3(S, S * breath, 1);
                }
            }
            if (art.splash)
            {
                bool on = splashF >= 0 && art.splashFrames != null && splashF < art.splashFrames.Length;
                art.splash.enabled = on;
                if (on) art.splash.sprite = art.splashFrames[splashF];
            }
            if (art.rider)
            {
                var rt = art.rider.rectTransform;
                art.rider.sprite = Pick(art.poses, pose);
                rt.anchoredPosition = P(rx.x, ry.x);
                // nén giãn giữ thể tích; nhún nhẹ khi ngồi; nghiêng mũi ván khi lướt
                float q = Mathf.Clamp(squash.x, -0.35f, 0.35f);
                float bob = pose == Sit || pose == Happy ? 0.03f * Mathf.Sin(t * 4.2f) : 0.02f * Mathf.Sin(t * 7);
                float sx = (1 + q - bob) * sh, sy = (1 - q + bob) * sh;
                float start = done ? 1 : Mathf.Lerp(0.85f, 1, Mathf.Clamp01(p / 0.1f));
                rt.localScale = new Vector3(sx * start, sy * start, 1);
                float tilt = pose == Ride ? rideTilt + 3 * Mathf.Sin(t * 5.3f) : pose == Crouch ? 2 : pose == Jump ? -12 + jumpT * 40 : 0;
                rt.localEulerAngles = new Vector3(0, 0, tilt);
            }
            if (art.board)
            {
                bool fly = done && !landed;
                art.board.enabled = fly;
                if (fly)
                {
                    // ván lật kiểu kickflip: nằm ngang, lật quanh trục dọc thân ván (bóp dẹt theo cos) hai vòng, bay thấp hơn và trễ sau Tí Tách
                    float u = Mathf.Clamp01(jumpT / JumpDur);
                    var b = Vector2.Lerp(jumpFrom, LandSpot(), Mathf.Pow(u, 1.25f));
                    b.y -= Mathf.Sin(u * Mathf.PI) * 0.95f * art.T;
                    var rt = art.board.rectTransform;
                    rt.anchoredPosition = P(b.x - 0.2f * art.T * (1 - u), b.y - 0.1f * art.T);
                    float flip = Mathf.Cos(u * Mathf.PI * 4);
                    rt.localEulerAngles = new Vector3(0, 0, 14 * Mathf.Sin(u * Mathf.PI * 2));
                    rt.localScale = new Vector3(sh, sh * (Mathf.Abs(flip) < 0.12f ? 0.12f * Mathf.Sign(flip + 1e-4f) : flip), 1);
                }
            }
            if (fill && !external) fill.fillAmount = p;
            if (!pct) return;
            int nn = done ? 100 : Mathf.FloorToInt(p * 100);
            string key = nn + "%";
            if (key != lastPct)
            {
                lastPct = key;
                pct.text = key;
                if (nn % 5 == 0 && !done) tag.x = 1.1f;
            }
            float sc = tag.Step(dt);
            pct.rectTransform.localScale = new Vector3(sc, sc, 1);
        }

        static Sprite Pick(Sprite[] a, int i) => a != null && a.Length > 0 ? a[Mathf.Clamp(i, 0, a.Length - 1)] : null;

        // lấp lánh bốn cánh cạnh Tí Tách sau khi đáp (vẽ trên lớp hiệu ứng)
        public void Paint(SakugaFx f)
        {
            if (!art.root) return;
            float k = Mathf.Max(0, spark.x) * Mathf.Max(0, shrink.x);
            if (k < 0.02f) return;
            var land = LandSpot();
            var o = f.Local(art.root.TransformPoint(P(land.x + 0.75f * art.T, land.y - 1.15f * art.T)));
            float sc = f.ScaleOf(art.root) * art.k;
            float s = 16 * (0.9f + 0.1f * Mathf.Sin(t * 5)) * sc * k;
            f.PaintSparkle(o, s, 2.4f * sc);
        }
    }
}

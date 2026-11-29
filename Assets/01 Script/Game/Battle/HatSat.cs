// Bộ THIẾT TINH (2026-11-16, tinh linh tinh thể sắt, suất bo_cap ải 1 đảo Kim; rig ArtGen/Spine/tinh_sat_rig.py (dạng 1, monster_3346) và
// tinh_sat_2_rig.py (dạng 2, monster_3347); ghi chú ArtGen/Spine/inbox/tinh_sat_ghichu.md).
// Người dùng: đánh thường "lao vào tông vào đối thủ"; chiêu mana "gọi tất cả các tinh thể sắt quanh người đâm vào đối thủ, làm các tinh thể
// bay lên trên đầu, sau đó dùng code điều khiển"; chiêu cuối "phình to cơ thể nhảy dập lên đầu đối thủ" (rung squash stretch trong rig).
// Đi đường "n_" (StageView.PreFx / AtkFx / UltFx → PlayNuoc). Màu theo Themes["bo_cap"].
// - n_sat_ban1 / n_sat_ban2 (chiêu mana, dạng 1: 8 phát / dạng 2: 10 phát): rig xếp tinh thể thành vòng cung trên đầu rồi ẨN từng viên đúng
//   mốc `ban`; lớp này sinh lại ĐÚNG ẢNH tinh thể đó (Resources/<dạng>/<dạng>_tt_<vùng>.png, cùng chỗ, cùng cỡ, cùng góc của khung ngay trước
//   lúc ẩn), cho bay đường cong tăng tốc găm vào thân đối thủ, mũi xoay theo hướng bay, vệt tia bạc; mỗi viên chạm thì chớp + dăm tinh thể;
//   viên cuối nổ to hơn. Đường bay là mã, đích cố định lúc phát chiêu.
// - n_sat_dap1 / n_sat_dap (chiêu cuối, phát lúc chạm `cham_dat`): chớp lớn, hai vòng sóng đất, VÒNG CỘT TINH THỂ trồi lên quanh đối thủ rồi
//   vỡ thành dăm, bụi, đá vụn, rung mạnh (dạng 1 bản nhẹ). Từ 2026-11-19 vòng cột là khung vẽ sẵn "gai_sat" nhuộm oải hương (KmGaiVong).
// 2026-11-29 (đợt 5 tướng khởi đầu, GD_Claude/38; người dùng: "tướng hệ kim ổn nhưng các skill còn quá đơn giản"): chiêu mana thêm pha tụ
//   (lấp lánh bạc hút vào vòng tinh thể trên đầu, hai vòng co), bóng mờ kéo theo mỗi viên bay, mỗi viên găm xong rơi cắm xuống đất quanh đối
//   thủ, viên cuối tới thì cả rừng tinh thể CỘNG HƯỞNG nổ vỡ cùng lúc; chiêu cuối sau vòng gai thêm LỒNG CỘT TINH THỂ nghiêng vào trong mọc quanh
//   đối thủ, giữ một nhịp rồi vỡ tung (nhịp trúng thứ hai). Khối game của rig bỏ chớp màn của clip cast (chiêu mana không chớp màn như chiêu cuối).
// - n_sat_vuong1 / n_sat_vuong (chiêu cuối từ 2026-11-29 tối, pose "Vương Miện Kiếm Tinh" người dùng chọn, đứng tại chỗ; bản 2 cùng tối:
//   tinh thể nhập dần thành mũi kim khổng lồ, xoay, lao vào đối thủ; bản 3: kim là khoan đa giác 6 mặt xoay thật, gió xoắn ốc đồng bộ,
//   vòng xoáy khí, bụi đất to): xem NSatVuong.
//   n_sat_dap* (nhảy đè) không còn dùng vì rig đã bỏ clip skill_land.
// - n_sat_tong (đòn thường, tướng lao tới): chỗ vỏ tinh thể tông vào thân đối thủ: chớp, tia bạc, dăm tinh thể, bụi dưới chân.
// Chỗ, cỡ, góc ảnh và hướng mũi từng viên lúc ẩn là số đo trên rig đã xuất (phần của chiều cao KHAI cho game, x về phía trước, y lên; độ,
// 0 = phía trước, 90 = lên): đổi clip cast hay hình thì đo lại bằng ArtGen/Spine/tinh_sat_do_hat.py 1 / 2.
using System.Collections.Generic;
using UnityEngine;

namespace PokiClash
{
    public sealed partial class HatLua
    {
        // dạng 1 (tinh_sat_1, chiều cao khai 400,8): khung trúng cast = phát đầu 0,98 s
        static readonly float[] Tt1T = { 0.980f, 1.055f, 1.130f, 1.205f, 1.280f, 1.355f, 1.430f, 1.505f };
        static readonly Vector2[] Tt1P =
        {
            new Vector2(0.551f, 1.045f), new Vector2(-0.320f, 1.039f), new Vector2(-0.140f, 1.167f), new Vector2(0.609f, 0.777f),
            new Vector2(-0.407f, 0.850f), new Vector2(0.294f, 1.036f), new Vector2(-0.266f, 1.022f), new Vector2(0.107f, 1.088f),
        };
        static readonly Vector2[] Tt1S =
        {
            new Vector2(0.240f, 0.421f), new Vector2(0.315f, 0.410f), new Vector2(0.199f, 0.261f), new Vector2(0.519f, 0.310f),
            new Vector2(0.553f, 0.265f), new Vector2(0.296f, 0.101f), new Vector2(0.299f, 0.132f), new Vector2(0.398f, 0.171f),
        };
        static readonly float[] Tt1A = { -87f, -135f, -108f, -43f, -160f, 4f, 143f, -30f };
        static readonly float[] Tt1G = { -19f, -12f, -16f, -9f, -7f, -16f, -12f, -16f };
        static readonly int[] Tt1K = { 6, 2, 0, 3, 1, 5, 4, 7 };
        static readonly string[] Tt1Anh = { "bin1", "bin2", "bin3", "bin6", "bin7", "bin8", "bin9", "tail3" };

        // dạng 2 (tinh_sat_2, chiều cao khai 363,8): khung trúng cast = phát đầu 1,05 s
        static readonly float[] Tt2T = { 1.050f, 1.110f, 1.170f, 1.230f, 1.290f, 1.350f, 1.410f, 1.470f, 1.530f, 1.590f };
        static readonly Vector2[] Tt2P =
        {
            new Vector2(0.141f, 1.266f), new Vector2(-0.125f, 1.255f), new Vector2(-0.447f, 1.192f), new Vector2(0.412f, 1.333f),
            new Vector2(-0.665f, 1.068f), new Vector2(0.628f, 1.192f), new Vector2(-0.776f, 0.908f), new Vector2(0.809f, 1.000f),
            new Vector2(-0.857f, 0.712f), new Vector2(0.876f, 0.831f),
        };
        static readonly Vector2[] Tt2S =
        {
            new Vector2(0.374f, 0.222f), new Vector2(0.374f, 0.222f), new Vector2(0.275f, 0.197f), new Vector2(0.260f, 0.213f),
            new Vector2(0.281f, 0.194f), new Vector2(0.272f, 0.204f), new Vector2(0.374f, 0.151f), new Vector2(0.175f, 0.140f),
            new Vector2(0.375f, 0.152f), new Vector2(0.173f, 0.143f),
        };
        static readonly float[] Tt2A = { 11f, 13f, -155f, 15f, -156f, 14f, 178f, 27f, -179f, 35f };
        static readonly float[] Tt2G = { -18f, -16f, -12f, -23f, -9f, -21f, -5f, -16f, -2f, -9f };
        static readonly int[] Tt2K = { 2, 2, 1, 3, 1, 3, 0, 4, 0, 4 };
        static readonly string[] Tt2Anh = { "P_bc_01", "P_bc_02", "P_bc_03", "P_bc_04", "P_bc_05" };

        const float SatBay = 0.24f; // giây bay ngắn nhất của một tinh thể (mỗi viên cộng thêm 0..0,08 s)
        static readonly Color SatTim = C(167, 159, 211), SatThep = C(142, 163, 203), SatBac = C(214, 220, 236);
        static readonly Color SatBong = C(206, 214, 246); // bóng mờ tinh thể bay, tinh thể cắm loé lúc cộng hưởng (2026-11-29)
        // chớp sắt: viền mực chung #2B2118, thép lam tươi hơn (2026-11-18: "màu tươi hơn"; trước viền chàm sẫm, thép xám tối)
        static readonly Color[] SatChopC = { C(43, 33, 24), C(112, 132, 186), C(164, 186, 226), C(226, 232, 248), C(255, 255, 255) };

        // ảnh tinh thể của rig: sprite gốc ở giữa (AolaImport nhập ảnh <dạng>_tt_<vùng>.png thành sprite), nạp một lần, giữ lại
        static readonly Dictionary<string, Sprite> satAnh = new Dictionary<string, Sprite>();

        static Sprite SatSprite(string dang, string vung)
        {
            string key = dang + "_tt_" + vung;
            if (satAnh.TryGetValue(key, out var s) && s) return s;
            s = PokiClash.Game.ContentPacks.Get<Sprite>(key); // tướng trong gói tải sau (GD_Claude/27)
            if (!s) s = Resources.Load<Sprite>(dang + "/" + key);
            satAnh[key] = s;
            return s;
        }

        // chớp sắt nhìn thẳng (vương miện toé, viền chàm đậm, lõi trắng)
        void SatChop(Vector2 c, float size, int group = Front, float life = 0.14f)
        {
            var p = new P { pos = c, life = life, group = group, ang = U(0, 360), seed = 2 + rng.Next(2), sz = size };
            p.draw = (q, k, buf) =>
            {
                for (int i = 0; i < 5; i++)
                    Put(buf, q.group, 33 + i * 0.1f, S((i == 0 ? "crowns_" : "crown_") + q.seed), SatChopC[i], q.pos,
                        q.sz * (0.6f + 0.5f * EaseOut(k / 0.6f)) * BurstF[i] + (i == 0 ? 5 : 0), 1, q.ang);
            };
            Add(p);
        }

        // dăm tinh thể: kim tím / thép có viền mực, văng xa, rơi, xoay
        void SatDam(Vector2 pos, Vector2 vel, float sz, int group = Front)
        {
            var p = new P
            {
                pos = pos, vel = vel, life = U(0.45f, 0.75f), acc = new Vector2(0, 900), drag = 1.5f, sz = sz, group = group, spin = U(-9, 9),
                ang = U(0, 6.28f), col = (rng.Next(3) == 0) ? SatThep : SatTim
            };
            p.draw = (q, k, buf) =>
            {
                float s2 = q.sz * (1 - SmoothStep(0.7f, 1, k));
                Put(buf, q.group, 44, S("needles_0"), Ink, q.pos, s2 + 4, 0.5f, q.ang * Mathf.Rad2Deg);
                Put(buf, q.group, 44.5f, S("needle_0"), q.col, q.pos, s2, 0.5f, q.ang * Mathf.Rad2Deg);
            };
            Add(p);
        }

        // một viên trúng: chớp, tia bạc, dăm tinh thể; manh: cỡ
        void SatTrung(Vector2 c, Vector2 d, float tH, float manh)
        {
            Shake?.Invoke(0.1f * manh);
            KmBong(c - d * 0.04f * tH, -d, 0.3f * tH * manh, 0.1f, KmBac);   // bông va chạm toé ngược hướng găm (2026-11-18)
            SatChop(c, 0.36f * tH * manh);
            int n = Mathf.RoundToInt(5 * manh);
            for (int i = 0; i < n; i++)   // tia bạc bắn nhanh rồi khựng
            {
                float a = U(0, 6.28f);
                var dd = (new Vector2(Mathf.Cos(a), Mathf.Sin(a) - 0.3f) - d * 0.6f).normalized;
                KmTiaLua(c, dd, U(380, 680), U(6, 9), (i & 1) == 0 ? KmBac[4] : SatBac);
            }
            for (int i = 0; i < Mathf.RoundToInt(4 * manh); i++)
            {
                float a = U(0, 6.28f);
                SatDam(c + U2(-6, 6), new Vector2(Mathf.Cos(a), Mathf.Sin(a) - 0.5f) * U(160, 320) * manh, U(10, 16) * Mathf.Sqrt(manh));
            }
        }

        // MỘT TINH THỂ BAY. p0: tâm lúc rời (sân), w, h: cỡ ảnh (sân), ang0: góc ảnh lúc rời (độ UI), tip0: hướng mũi lúc rời (độ UI), flip: ảnh
        // lật ngang (tướng quay trái), tgt: chỗ găm, D: giây bay, lech: độ cong (±, phần quãng)
        void SatTinh(Sprite sp, Vector2 p0, float w, float h, float ang0, float tip0, bool flip, Vector2 tgt, float D, float lech)
        {
            float delta = ang0 - tip0;                                   // góc ảnh so với hướng mũi: giữ suốt đường bay
            var tipV = new Vector2(Mathf.Cos(tip0 * Mathf.Deg2Rad), -Mathf.Sin(tip0 * Mathf.Deg2Rad)); // hướng mũi (y sân đi xuống)
            float dist = (tgt - p0).magnitude;
            var n = new Vector2(-(tgt - p0).y, (tgt - p0).x) / Mathf.Max(1, dist);
            var c1 = p0 + tipV * (0.3f * dist) + n * (lech * dist);       // điểm lái: đi theo mũi trước rồi bẻ cong về đích
            Vector2 B(float u) => (1 - u) * (1 - u) * p0 + 2 * (1 - u) * u * c1 + u * u * tgt;
            Vector2 dB(float u) => 2 * (1 - u) * (c1 - p0) + 2 * u * (tgt - c1);
            var p = new P { pos = p0, life = D, group = Front, sz = h };
            float bong = 0.04f; // tuổi hạt lúc thả bóng mờ kế tiếp
            p.upd = (q, dt, s3) =>
            {
                float k = Mathf.Clamp01(q.age / q.life);
                float u = k * k * (0.35f + 0.65f * k);                    // chậm lúc rời, lao nhanh dần
                var np = B(u);
                q.vel = dt > 1e-5f ? (np - q.pos) / dt : Vector2.zero; // Step cộng pos += vel·dt ngay sau upd: tới đúng điểm trên đường cong
                // bóng mờ (2026-11-29): bản sao tinh thể nhạt dần ở chỗ vừa đi qua, mỗi 0,03 s, sống 0,13 s
                if (q.age >= bong)
                {
                    bong = q.age + 0.03f;
                    float th0 = VelAng(dB(Mathf.Max(0.02f, u)));
                    float tipG = tip0 + Mathf.DeltaAngle(tip0, th0) * SmoothStep(0, 1, k / 0.3f);
                    var g = new P { pos = q.pos, life = 0.13f, group = Front };
                    g.draw = (z, kk, buf) => Put(buf, Front, 45.4f, sp, SatBong, z.pos, h * (1 - 0.15f * kk), w / Mathf.Max(1e-3f, h), tipG + delta,
                        0.55f * (1 - kk), 0, flip);
                    Add(g);
                }
                // vệt tia bạc phía sau
                if ((float)q.rng.NextDouble() < 0.55f)
                {
                    var v = dB(Mathf.Max(0.02f, u));
                    Spark(q.pos - v.normalized * (0.3f * w), -v + U2(-40, 40), U(40, 110), U(0.12f, 0.22f), U(5, 8), 0);
                }
            };
            p.draw = (q, k, buf) =>
            {
                float u = k * k * (0.35f + 0.65f * k);
                var v = dB(Mathf.Max(0.02f, u));
                float th = VelAng(v);
                float f = SmoothStep(0, 1, k / 0.3f);                    // mũi xoay dần từ hướng lúc rời sang hướng bay
                float tip = tip0 + Mathf.DeltaAngle(tip0, th) * f;
                Put(buf, q.group, 46, sp, Color.white, q.pos, h, w / Mathf.Max(1e-3f, h), tip + delta, 1, 0, flip);
            };
            Add(p);
        }

        // CHIÊU MANA: dang 1 (8 phát) / 2 (10 phát). lead: giây từ đầu clip cast tới khung trúng (= phát đầu). Trả giây tới lúc viên đầu găm.
        public float NSatBan(Vector2 casterFeet, float casterH, Vector2 foeFeet, Vector2 foeBody, float tH, float lead, int dang)
        {
            bool d1 = dang == 1;
            var T = d1 ? Tt1T : Tt2T;
            var Pp = d1 ? Tt1P : Tt2P;
            var Sz = d1 ? Tt1S : Tt2S;
            var A = d1 ? Tt1A : Tt2A;
            var G = d1 ? Tt1G : Tt2G;
            var K = d1 ? Tt1K : Tt2K;
            var Anh = d1 ? Tt1Anh : Tt2Anh;
            string ma = d1 ? "tinh_sat_1" : "tinh_sat_2";
            float manh = d1 ? 0.8f : 1f;
            float dir = foeFeet.x >= casterFeet.x ? 1 : -1;
            bool flip = dir < 0;
            float t00 = Mathf.Max(0.3f, lead) - T[0]; // giờ (tính từ lúc gọi) của giây 0 clip
            int nn = T.Length;
            float tDau = 0, tCuoi = 0;
            var giua = foeBody + new Vector2(-dir * 0.04f * tH, 0);
            // PHA TỤ (2026-11-29): lấp lánh bạc từ quanh người bay xoắn vào vòng cung tinh thể trên đầu, hai vòng co, chớp nhỏ lúc đầy
            var vong = casterFeet + new Vector2(0, -(d1 ? 1.0f : 1.08f) * casterH);
            float tTu0 = Mathf.Max(0.02f, t00 + T[0] - 0.62f), tTu1 = Mathf.Max(tTu0 + 0.1f, t00 + T[0] - 0.02f);
            Every(tTu0, tTu1, x => 18 + 26 * x, x =>
            {
                float a = U(0, 6.28f), rr = U(0.7f, 1.05f) * casterH;
                var from = vong + new Vector2(Mathf.Cos(a) * rr, Mathf.Sin(a) * rr * 0.7f);
                var v = (vong - from) * U(2.2f, 2.8f) + new Vector2(-Mathf.Sin(a), Mathf.Cos(a)) * 90;
                Spark(from, v.normalized, v.magnitude, U(0.3f, 0.4f), U(5, 8), 0, Front, 1.2f);
            });
            for (int r = 0; r < 2; r++)
                At(tTu0 + (tTu1 - tTu0) * (0.25f + 0.45f * r), () => Ring(vong, 0.3f, 0.95f * casterH, 0.35f * casterH, SatBac, 0.55f, Front, 31));
            At(tTu1 - 0.04f, () =>
            {
                Shake?.Invoke(0.1f * manh);
                SatChop(vong, 0.32f * casterH * manh, Front, 0.1f);
            });
            // RỪNG TINH THỂ: mỗi viên găm xong rơi cắm xuống đất quanh đối thủ, đứng tới lúc cộng hưởng thì cùng vỡ
            var cam = new List<(Vector2 at, float ang, int k, float delay)>();
            for (int i = 0; i < nn; i++)
            {
                int k = i;
                float ts = Mathf.Max(0.02f, t00 + T[k]);
                float D = SatBay + U(0, 0.08f);
                // mỗi viên một chỗ găm riêng trên thân đối thủ; viên cuối vào giữa thân
                var tgt = k == nn - 1 ? giua : foeBody + new Vector2(-dir * U(0.0f, 0.12f) * tH, U(-0.26f, 0.2f) * tH);
                float lech = U(0.05f, 0.16f) * (k % 2 == 0 ? 1 : -1);
                At(ts, () =>
                {
                    var sp = SatSprite(ma, Anh[K[k]]);
                    var p0 = casterFeet + new Vector2(dir * Pp[k].x, -Pp[k].y) * casterH;
                    float w = Sz[k].x * casterH, h = Sz[k].y * casterH;
                    float ang0 = flip ? -A[k] : A[k];
                    float tip0 = flip ? 180 - G[k] : G[k];
                    if (sp) SatTinh(sp, p0, w, h, ang0, tip0, flip, tgt, D, lech);
                    // chỗ tinh thể rời: tia bạc toé nhẹ
                    for (int j = 0; j < 3; j++) Spark(p0, new Vector2(dir * U(-0.2f, 1f), U(-1f, 0.4f)), U(120, 240), U(0.15f, 0.25f), U(5, 7), 200);
                });
                float tNo = ts + D;
                if (k == 0) tDau = tNo;
                tCuoi = Mathf.Max(tCuoi, tNo);
                if (k < nn - 1)
                {
                    At(tNo, () =>
                    {
                        if (k > 0) KmNhip(0.4f);   // viên đầu là cú trúng chính (StageView), các viên sau: nhịp phụ
                        SatTrung(tgt, new Vector2(dir, 0), tH, (k % 3 == 2 ? 0.95f : 0.7f) * manh);
                    });
                    // chỗ cắm: quanh chân đối thủ, so le hai bên, nghiêng ra ngoài
                    float side = k % 2 == 0 ? -1 : 1;
                    cam.Add((foeFeet + new Vector2(side * U(0.32f, 0.8f) * tH, U(-8, 10)), side * U(14, 34), k, tNo + 0.1f));
                }
            }
            float tVo = tCuoi + 0.04f + 0.3f;
            foreach (var c in cam)
            {
                var cc = c;
                At(cc.delay, () =>
                {
                    var sp = SatSprite(ma, Anh[K[cc.k]]);
                    if (!sp) return;
                    float hh = Sz[cc.k].y * casterH * 0.85f, ww = Sz[cc.k].x * casterH * 0.85f;
                    float del = (flip ? -A[cc.k] : A[cc.k]) - (flip ? 180 - G[cc.k] : G[cc.k]); // góc ảnh so với hướng mũi (như SatTinh)
                    var p = new P { pos = cc.at, life = Mathf.Max(0.1f, tVo - cc.delay), group = cc.at.y < foeFeet.y ? Back : Front };
                    p.draw = (q, kk, buf) =>
                    {
                        float vao = EaseOut(Mathf.Min(1, q.age / 0.06f));           // cắm phập xuống (rơi từ trên vào)
                        float rung = Mathf.Max(0, 1 - q.age / 0.2f) * Mathf.Sin(q.age * 70) * 6;
                        var at2 = q.pos + new Vector2(0, -(1 - vao) * 18 - 0.32f * hh);
                        float loe = SmoothStep(0.75f, 1, kk);                        // gần lúc vỡ thì loé dần (cộng hưởng)
                        Put(buf, q.group, 45, sp, Color.Lerp(Color.white, SatBong, loe), at2, hh, ww / Mathf.Max(1e-3f, hh), -90 + cc.ang + rung + del, 1, 0, flip); // mũi cắm xuống đất
                    };
                    p.onDeath = (q, s3) =>
                    {
                        SatChop(q.pos + new Vector2(0, -0.3f * hh), 0.26f * tH, q.group, 0.1f);
                        for (int j = 0; j < 3; j++)
                            SatDam(q.pos + new Vector2(0, -0.3f * hh), new Vector2(U(-200, 200), -U(160, 340)), U(10, 15), q.group);
                    };
                    Add(p);
                    Bui(cc.at + new Vector2(0, -2), new Vector2(U(-60, 60), -U(10, 40)), 0, 3, 9, Back);
                });
            }
            // viên cuối tới sau mọi viên khác: nổ lớn, vòng sóng, nhiều dăm
            float tKet = tCuoi + 0.04f;
            At(tKet, () =>
            {
                KmNhip(0.8f);
                SatTrung(giua, new Vector2(dir, 0), tH, 1.5f * manh);
                Shake?.Invoke(0.3f * manh);
                Ring(giua, 0.36f, 0.06f * tH, 0.62f * tH * manh, SatThep, 0.5f, Front, 32);
                for (int j = 0; j < 8; j++)
                {
                    float a = 6.28f * (j + U(0, 0.7f)) / 8;
                    SatDam(giua, new Vector2(Mathf.Cos(a), Mathf.Sin(a) - 0.35f) * U(260, 460) * manh, U(13, 20));
                }
            });
            At(tKet + 0.12f, () =>
            {
                for (int i = 0; i < 4; i++) Bui(foeFeet + new Vector2(U(-0.3f, 0.3f) * tH, U(-4, 2)), new Vector2(U(-120, 120), -U(10, 60)), 0, 4, 11, Back);
            });
            // CỘNG HƯỞNG: rừng tinh thể cắm quanh đối thủ vỡ cùng lúc (onDeath từng viên), chớp giữa, vòng sóng bạc trên đất, nhịp trúng cuối
            At(tVo, () =>
            {
                KmNhip(0.7f);
                Shake?.Invoke(0.35f * manh);
                SatChop(giua, 0.55f * tH * manh);
                Ring(foeFeet + new Vector2(0, 2), 0.42f, 0.1f * tH, 1.05f * tH * manh, SatBac, 0.3f, Floor, 30.6f);
                for (int j = 0; j < 6; j++)
                {
                    float a = 6.28f * (j + U(0, 0.7f)) / 6;
                    KmTiaLua(giua, new Vector2(Mathf.Cos(a), Mathf.Sin(a) - 0.2f), U(420, 700), U(6, 9), (j & 1) == 0 ? KmBac[4] : SatBac);
                }
            });
            return tDau;
        }

        // một cột tinh thể trồi từ đất (đáy bám đất), bật quá cỡ, đứng, rồi vỡ thành dăm
        void SatCot(Vector2 feet, float hgt, float wd, float delay, int group)
        {
            At(delay, () =>
            {
                var p = new P { pos = feet, life = 0.55f, group = group, sz = hgt, wd = wd, col = U(0, 1) < 0.35f ? SatThep : SatTim, ang = U(-14, 14) };
                p.draw = (q, k, buf) =>
                {
                    float t = k * q.life;
                    float g = t < 0.07f ? 1.2f * EaseOut(t / 0.07f) : t < 0.13f ? 1.2f - 0.2f * (t - 0.07f) / 0.06f : 1 - SmoothStep(0.75f, 1, k);
                    float hh = q.sz * g;
                    if (hh < 2) return;
                    float a = q.ang * Mathf.Deg2Rad;
                    var c = q.pos + new Vector2(Mathf.Sin(a), -Mathf.Cos(a)) * (hh * 0.5f);
                    Put(buf, q.group, 43, S("needles_0"), Ink, c, hh + 5, (q.wd + 5) / (hh + 5), -q.ang);
                    Put(buf, q.group, 43.5f, S("needle_0"), q.col, c, hh, q.wd / hh, -q.ang);
                };
                p.onDeath = (q, s3) =>
                {
                    for (int i = 0; i < 3; i++)
                        SatDam(q.pos + new Vector2(U(-0.3f, 0.3f) * q.wd, -U(0.2f, 0.8f) * q.sz), new Vector2(U(-200, 200), -U(160, 320)), U(10, 15), q.group);
                };
                Add(p);
            });
        }

        // CHIÊU CUỐI: phát lúc chạm (`cham_dat` của skill_land). manh: 0,8 dạng 1, 1 dạng 2.
        public float NSatDap(Vector2 foeFeet, Vector2 foeBody, float tH, float manh)
        {
            Shake?.Invoke(0.6f * manh); // chớp trắng màn đã có ở impactFlash của clip skill (rig): không chớp thêm, màn bị trắng bệch
            var tam = foeFeet + new Vector2(0, -0.3f * tH);
            // chớp 2 khung nhỏ ở chân (trước: 0,95 thân trùm kín đối thủ); hai vòng cung dẹt KHÔNG viền nở trên đất (KR5)
            KmChop(tam + new Vector2(0, 0.12f * tH), 0.42f * tH * manh, 0.07f, KmBac);
            KmCung(foeFeet + new Vector2(0, 2), 0.1f * tH, 1.15f * tH * manh, 0.42f, SatBac, 0.3f, Floor, 30.6f, 0.9f);
            KmCung(foeFeet + new Vector2(0, 2), 0.05f * tH, 0.75f * tH * manh, 0.55f, SatTim, 0.3f, Floor, 31, 0.7f);
            // khung vẽ sẵn (2026-11-19, người dùng chê cột kim cũ "gai sắt đâm lên xấu"): vòng cụm gai tinh thể đâm lên bằng khung "gai_sat"
            // nhuộm oải hương / thép lam (KmGaiVong, HatFbKim.cs); khung đã có bụi đất và vụn vỡ nên bớt dăm, bụi rời. Chưa nhập ảnh: cột kim cũ
            bool gai = KmGaiVong(foeFeet, tH, manh, SatTimFb, SatThepFb);
            // vòng cột tinh thể quanh đối thủ: sau lưng (nhóm Sau) cao hơn, phía trước thấp hơn
            int nc = gai ? 0 : Mathf.RoundToInt(9 * manh);
            for (int i = 0; i < nc; i++)
            {
                float a = 6.28f * (i + U(-0.2f, 0.2f)) / nc;
                float rx = 0.62f * tH * manh, ry = 0.16f * tH * manh;
                var at = foeFeet + new Vector2(Mathf.Cos(a) * rx, Mathf.Sin(a) * ry);
                bool sau = Mathf.Sin(a) < 0;
                SatCot(at, U(0.45f, 0.8f) * tH * manh * (sau ? 1.1f : 0.85f), U(0.12f, 0.18f) * tH * manh, 0.03f + 0.02f * (i % 3), sau ? Back : Front);
            }
            for (int i = 0; i < Mathf.RoundToInt((gai ? 6 : 12) * manh); i++)
            {
                float a = U(0, 6.28f);
                SatDam(tam + U2(-10, 10), new Vector2(Mathf.Cos(a), Mathf.Sin(a) - 0.5f) * U(260, 520) * manh, U(13, 21));
            }
            for (int i = 0; i < Mathf.RoundToInt((gai ? 4 : 10) * manh); i++)
            {
                float sd = (i & 1) == 0 ? -1 : 1;
                Bui(foeFeet + new Vector2(sd * U(0.05f, 0.5f) * tH * manh, U(-5, 2)), new Vector2(sd * U(160, 380) * manh, -U(10, 90)), U(0.5f, 0.8f), 5,
                    U(11, 18) * manh, (i & 2) == 0 ? Back : Front);
            }
            for (int i = 0; i < Mathf.RoundToInt(5 * manh); i++)
                Rock(foeFeet + new Vector2(U(-0.35f, 0.35f) * tH, -6), new Vector2(U(-240, 240), -U(260, 460)), foeFeet.y + U(-4, 6), U(13, 19));
            At(0.18f, () =>
            {
                Shake?.Invoke(0.25f * manh);
                SatChop(tam + new Vector2(U(-0.1f, 0.1f) * tH, -0.12f * tH), 0.5f * tH * manh);
            });
            // LỒNG TINH THỂ (2026-11-29): tinh thể lớn nghiêng vào trong mọc lần lượt quanh đối thủ (nửa sau lưng cao hơn), giữ, rồi cả lồng vỡ tung.
            // Thân cột là ẢNH TINH THỂ CỦA RIG phóng to (bản đầu dùng cây kim "needle": mảnh như que, không ra lồng); chưa có ảnh thì về cây kim
            bool d1 = manh < 0.9f;
            string ma = d1 ? "tinh_sat_1" : "tinh_sat_2";
            var Anh = d1 ? Tt1Anh : Tt2Anh;
            var Kk = d1 ? Tt1K : Tt2K;
            var Aa = d1 ? Tt1A : Tt2A;
            var Gg = d1 ? Tt1G : Tt2G;
            var Sz = d1 ? Tt1S : Tt2S;
            int nl = d1 ? 6 : 8;
            const float LongMoc = 0.24f, LongVo = 0.8f;
            for (int i = 0; i < nl; i++)
            {
                float a = 6.28f * (i + 0.5f) / nl;
                float rx = 0.58f * tH * manh, ry = 0.15f * tH * manh;
                var at = foeFeet + new Vector2(Mathf.Cos(a) * rx, Mathf.Sin(a) * ry + 2);
                bool sau = Mathf.Sin(a) < 0;
                float dl = LongMoc + 0.035f * i;
                float dai = U(1.0f, 1.25f) * tH * manh * (sau ? 1.1f : 0.85f);
                int k = (i * 3) % Kk.Length;
                var sp = SatSprite(ma, Anh[Kk[k]]);
                if (sp) SatCotAnh(sp, Sz[k].x, Sz[k].y, Aa[k] - Gg[k], at, dai, 90 + 26 * Mathf.Cos(a), dl, LongVo - dl, sau ? Back : Front);
                else SatCotLong(at, dai, U(0.17f, 0.22f) * tH * manh, dl, LongVo - dl, -Mathf.Cos(a) * 24, sau ? Back : Front);
            }
            At(LongMoc + 0.1f, () => Shake?.Invoke(0.3f * manh));
            // lấp lánh chạy trên lồng trong lúc giữ
            Every(LongMoc + 0.15f, LongVo, 18, x => Spark(foeFeet + new Vector2(U(-0.55f, 0.55f) * tH * manh, -U(0.2f, 1.0f) * tH * manh), U2(-1, 1).normalized,
                U(20, 60), U(0.15f, 0.25f), U(6, 9), 0, U(0, 1) < 0.5f ? Front : Back));
            At(LongVo, () =>
            {
                KmNhip(0.9f);
                Shake?.Invoke(0.65f * manh);
                FlashScreen?.Invoke(new Color(0.92f, 0.94f, 1f, 0.16f));
                KmChop(tam, 0.6f * tH * manh, 0.09f, KmBac);
                SatChop(tam + new Vector2(0, -0.1f * tH), 0.7f * tH * manh);
                KmCung(foeFeet + new Vector2(0, 2), 0.1f * tH, 1.3f * tH * manh, 0.45f, SatBac, 0.3f, Floor, 30.6f, 0.9f);
                for (int j = 0; j < Mathf.RoundToInt(12 * manh); j++)
                {
                    float a = U(0, 6.28f);
                    SatDam(tam + U2(-14, 14), new Vector2(Mathf.Cos(a), Mathf.Sin(a) - 0.45f) * U(300, 600) * manh, U(13, 22), U(0, 1) < 0.5f ? Front : Back);
                }
                for (int j = 0; j < 8; j++)
                {
                    float a = 6.28f * (j + U(0, 0.7f)) / 8;
                    KmTiaLua(tam, new Vector2(Mathf.Cos(a), Mathf.Sin(a) - 0.2f), U(460, 760), U(6, 9), (j & 1) == 0 ? KmBac[4] : SatBac);
                }
            });
            return 0;
        }

        // một tinh thể LỚN của lồng bằng ảnh tinh thể của rig: wRel, hRel cỡ ảnh (phần chiều cao người bắn, chỉ dùng tỉ lệ), delta góc ảnh so với
        // hướng mũi (như SatTinh), dai: chiều dài dọc mũi (sân), tipDeg: hướng mũi (độ UI, 90 = thẳng lên). Trồi lên bật quá cỡ, đứng, loé, vỡ
        void SatCotAnh(Sprite sp, float wRel, float hRel, float delta, Vector2 feet, float dai, float tipDeg, float delay, float life, int group)
        {
            At(delay, () =>
            {
                Bui(feet + new Vector2(0, -2), new Vector2(U(-80, 80), -U(20, 60)), 0, 4, 11, Back);
                float k0 = dai / Mathf.Max(1e-3f, Mathf.Max(wRel, hRel));
                var tip = new Vector2(Mathf.Cos(tipDeg * Mathf.Deg2Rad), -Mathf.Sin(tipDeg * Mathf.Deg2Rad));
                var p = new P { pos = feet, life = Mathf.Max(0.15f, life), group = group, sz = dai };
                p.draw = (q, k, buf) =>
                {
                    float t = q.age;
                    float g = t < 0.07f ? 1.18f * EaseOut(t / 0.07f) : t < 0.13f ? 1.18f - 0.18f * (t - 0.07f) / 0.06f : 1;
                    if (g < 0.05f) return;
                    float rung = t < 0.25f ? Mathf.Sin(t * 60) * 3 * (1 - t / 0.25f) : 0;
                    var c = q.pos + tip * (0.42f * q.sz * g);
                    float loe = SmoothStep(0.82f, 1, k);
                    Put(buf, q.group, 43.5f, sp, Color.Lerp(Color.white, SatBong, loe), c, hRel * k0 * g, wRel / Mathf.Max(1e-3f, hRel), tipDeg + delta + rung);
                };
                p.onDeath = (q, s3) =>
                {
                    var mid = q.pos + tip * (0.4f * q.sz);
                    SatChop(mid, 0.24f * q.sz, q.group, 0.1f);
                    for (int i = 0; i < 4; i++)
                        SatDam(mid + U2(-8, 8), new Vector2(U(-240, 240), -U(180, 360)), U(11, 17), q.group);
                };
                Add(p);
            });
        }

        // một cột tinh thể LỚN của lồng: trồi lên bật quá cỡ (0,1 s), nghiêng `nghieng` độ, đứng tới hết đời (loé trắng ngay trước khi vỡ) rồi vỡ
        void SatCotLong(Vector2 feet, float hgt, float wd, float delay, float life, float nghieng, int group)
        {
            At(delay, () =>
            {
                Bui(feet + new Vector2(0, -2), new Vector2(U(-80, 80), -U(20, 60)), 0, 4, 11, Back);
                var p = new P { pos = feet, life = Mathf.Max(0.15f, life), group = group, sz = hgt, wd = wd, col = U(0, 1) < 0.35f ? SatThep : SatTim, ang = nghieng };
                p.draw = (q, k, buf) =>
                {
                    float t = q.age;
                    float g = t < 0.07f ? 1.18f * EaseOut(t / 0.07f) : t < 0.13f ? 1.18f - 0.18f * (t - 0.07f) / 0.06f : 1;
                    float hh = q.sz * g;
                    if (hh < 2) return;
                    float a = q.ang * Mathf.Deg2Rad;
                    var c = q.pos + new Vector2(Mathf.Sin(a), -Mathf.Cos(a)) * (hh * 0.5f);
                    float loe = SmoothStep(0.8f, 1, k);
                    Put(buf, q.group, 43, S("needles_0"), Ink, c, hh + 6, (q.wd + 6) / (hh + 6), -q.ang);
                    Put(buf, q.group, 43.5f, S("needle_0"), Color.Lerp(q.col, Color.white, 0.7f * loe), c, hh, q.wd / hh, -q.ang);
                };
                p.onDeath = (q, s3) =>
                {
                    for (int i = 0; i < 4; i++)
                        SatDam(q.pos + new Vector2(U(-0.3f, 0.3f) * q.wd, -U(0.2f, 0.9f) * q.sz), new Vector2(U(-240, 240), -U(180, 360)), U(11, 17), q.group);
                };
                Add(p);
            });
        }

        // ĐÒN THƯỜNG (tướng lao tới tông). lead: giây từ đầu clip attack tới khung tông.
        public float NSatTong(Vector2 casterFeet, Vector2 foeFeet, Vector2 foeBody, float tH, float lead)
        {
            float dir = foeFeet.x >= casterFeet.x ? 1 : -1;
            var c = foeBody + new Vector2(-dir * 0.26f * tH, 0.04f * tH);
            At(Mathf.Max(0.02f, lead), () =>
            {
                Shake?.Invoke(0.28f);
                KmBong(c, new Vector2(-dir, -0.3f), 0.32f * tH, 0.12f, KmBac);
                SatChop(c, 0.42f * tH);
                for (int i = 0; i < 8; i++) KmTiaLua(c, new Vector2(dir * U(0.2f, 1f), U(-0.9f, 0.6f)), U(420, 720), U(6, 9), (i & 1) == 0 ? KmBac[4] : SatBac);
                for (int i = 0; i < 6; i++) SatDam(c + U2(-6, 6), new Vector2(dir * U(80, 300), -U(80, 300)), U(10, 16));
                for (int i = 0; i < 3; i++)
                {
                    float sd = (i & 1) == 0 ? 1 : -1;
                    Bui(foeFeet + new Vector2(sd * U(6, 0.25f * tH), U(-5, 2)), new Vector2(sd * U(100, 260), -U(10, 50)), 0, 4, 11, Back);
                }
            });
            return Mathf.Max(0.02f, lead);
        }

        // VƯƠNG MIỆN KIẾM TINH (chiêu cuối từ 2026-11-29 tối; người dùng chọn pose "K1"). Clip skill mới (AtomSpine, ĐỨNG TẠI CHỖ; rig bỏ clip
        // skill_land nên sân không cho nhảy đè): bẹp, bay lên 0,4 s, ngửa lấy đà 1,15, hất tới 1,27 (sự kiện `bat`), giữ, đáp về 2,35; giờ trúng
        // game 1,95. Dạng 2 tinh thể của rig xoè, xoáy rồi tan (0,3–0,48) nhường chỗ bánh xe; dạng 1 gai trên thân xoè như cánh.
        // Bản 2 (người dùng xem Sổ tướng cùng tối: "các tinh thể xung quanh merge vào nhau (sẽ có kiểu flash ánh sáng tỏa ra khi merge xong), từng
        // tinh thể merge 1 sau đó thành 1 mũi kim tinh thể rất to rồi có animation tinh thể đó xoay cực nhanh, tạo ra kiểu gió xoáy xung quanh rồi
        // lao thẳng vào đối thủ làm bụi đất bắn ra"; bản 1 là mưa kiếm + tinh thể khổng lồ rơi từ trời):
        // - BÁNH XE tinh thể (ảnh tinh thể của rig; dạng 1 năm viên, dạng 2 tám viên) hiện sau lưng lúc bay lên, quay nhanh dần;
        // - NHẬP: từng viên rời vành bay vào điểm trước mặt trên cao, mỗi viên tới thì loé nhỏ và MŨI KIM tinh thể ở đó dài thêm; viên cuối nhập xong
        //   thì LOÉ LỚN tỏa ra (sao chớp kem, tia bạc tỏa tròn, vòng nở; không chớp màn);
        // - XOAY: mũi kim chĩa vào đối thủ, xoay cực nhanh (mặt tinh thể nhấp nháy, vệt gió quấn xoắn ốc quanh thân, lốc khí bọc ngoài, bụi cuốn dưới);
        // - LAO thẳng vào đối thủ đúng giờ trúng: bụi đất bắn tung (nổ đất, vòng bụi, hố, đá văng, dăm tinh thể), cắm lại một nhịp, loé rồi vỡ.
        static readonly int[] VmE1 = { 3, 4, 1, 0, 7 };            // mục trong bảng Tt1* làm ảnh bánh xe dạng 1
        static readonly int[] VmE2 = { 0, 2, 3, 4, 5, 6, 7, 9 };   // dạng 2
        // khoan tinh thể (bản 3): mặt cắt dọc trục (phần chiều dài, đuôi -0,5 → mũi 0,5) và bán kính tương đối; ba tông tím phẳng của mặt
        static readonly float[] KhoanS = { -0.5f, -0.36f, 0.1f, 0.5f }, KhoanR = { 0.5f, 1f, 0.8f, 0f };
        static readonly Color[] KhoanC = { C(222, 226, 250), C(176, 168, 222), C(128, 120, 190) };
        static readonly Color KhoanRanh = C(92, 84, 150);   // rãnh xoắn của khoan

        public float NSatVuong(Vector2 casterFeet, float casterH, Vector2 foeFeet, Vector2 foeBody, float tH, float lead, int dang)
        {
            bool d1 = dang == 1;
            var Sz = d1 ? Tt1S : Tt2S;
            var A = d1 ? Tt1A : Tt2A;
            var G = d1 ? Tt1G : Tt2G;
            var K = d1 ? Tt1K : Tt2K;
            var Anh = d1 ? Tt1Anh : Tt2Anh;
            var E = d1 ? VmE1 : VmE2;
            string ma = d1 ? "tinh_sat_1" : "tinh_sat_2";
            float manh = d1 ? 0.8f : 1f;
            float dir = foeFeet.x >= casterFeet.x ? 1 : -1;
            bool flip = dir < 0;
            float L = Mathf.Max(1.2f, lead);
            float sh = L - 1.95f;                         // giờ trúng khác 1,95 thì dời cả bảng
            float goc = T;
            int n = E.Length;
            float tHien = 0.36f + sh, tGop = 0.62f + sh, gap = d1 ? 0.09f : 0.07f;
            const float BayGop = 0.12f;
            float tDu = tGop + (n - 1) * gap + BayGop;    // viên cuối nhập xong
            float tPhong = L - 0.24f;                     // mũi kim rời chỗ lao
            float R = (d1 ? 0.72f : 0.8f) * casterH;
            float CS = d1 ? 1.1f : 1.6f;   // phóng ảnh tinh thể (dạng 2 cỡ gốc nhìn như vầng gai nhỏ; ảnh dạng 1 vốn to, phóng 1,6 thì đè kín thân)
            var C = casterFeet + new Vector2(-dir * 0.04f * casterH, -(d1 ? 0.62f : 0.68f) * casterH);
            if (C.y - R < 26) R = Mathf.Max(0.35f * casterH, C.y - 26);
            var da = new bool[n];
            float Quay(float a) => 90 + 200 * a + 330 * a * a;           // góc quay bánh xe (độ), nhanh dần
            float Delta(int e) => flip ? -A[e] - (180 - G[e]) : A[e] - G[e]; // góc ảnh so với hướng mũi (như SatTinh)
            Vector2 ViTri(int j, float a, out float tipUi)
            {
                float lon = EaseOut(Mathf.Clamp01(a / 0.3f));
                float phi = Quay(a) + j * 360f / n;
                float rr = R * (0.35f + 0.65f * lon) * (1 + 0.03f * Mathf.Sin(a * 9 + j));
                tipUi = flip ? 180 - phi : phi;                              // mũi chĩa ra ngoài vành
                return C + new Vector2(dir * Mathf.Cos(phi * Mathf.Deg2Rad), -Mathf.Sin(phi * Mathf.Deg2Rad)) * rr;
            }

            // MŨI KIM: chỗ nhập (trước mặt, trên cao), hướng chĩa vào thân đối thủ, cỡ (dài dọc mũi)
            var M = casterFeet + new Vector2(-dir * 0.05f * casterH, -1.45f * casterH);   // trên đầu: kim chĩa chéo xuống đối thủ, đường lao dài (bản đầu
            if (M.y < 50) M.y = 50;                                                    // trước mặt 0,98 thân: kim vắt gần chạm đối thủ, lao không thấy đi)
            var tipV = (foeBody - M).normalized;
            float tipUiK = Mathf.Atan2(-tipV.y, tipV.x) * Mathf.Rad2Deg;
            var perp = new Vector2(-tipV.y, tipV.x);
            int eB = d1 ? 3 : 2;
            var spB = SatSprite(ma, Anh[K[eB]]);
            float dai = Mathf.Max((d1 ? 0.85f : 1.05f) * tH, (d1 ? 0.85f : 1.05f) * casterH);
            float k0 = dai / Mathf.Max(1e-3f, Mathf.Max(Sz[eB].x, Sz[eB].y));
            float hB = Sz[eB].y * k0, stB = Sz[eB].x / Mathf.Max(1e-3f, Sz[eB].y), delB = Delta(eB);
            var camTam = foeBody - tipV * (0.28f * dai);                  // tâm mũi kim lúc cắm (mũi xuyên qua thân một chút)
            int nGop = 0;
            float tGopCuoi = -1;
            Vector2 TamKim(float t)                                       // t: giây kể từ lúc gọi
            {
                if (t < tPhong) return M + perp * (Mathf.Sin(t * 47) * (t > tDu ? 2.5f : 0.8f));
                if (t < L) { float u = Mathf.Clamp01((t - tPhong) / (L - tPhong)); return Vector2.LerpUnclamped(M, camTam, u * u); }
                return camTam + perp * (t < L + 0.2f ? Mathf.Sin(t * 70) * 4 * (1 - (t - L) / 0.2f) : 0);
            }
            float DaiKim(float t)
            {
                float f = Mathf.Clamp01(nGop / (float)n);
                float g = tGopCuoi > 0 ? EaseOut(Mathf.Clamp01((t - tGopCuoi) / 0.08f)) : 1;  // mỗi lần nhập: dài thêm êm trong 0,08 s
                float f0 = Mathf.Clamp01((nGop - 1) / (float)n);
                float dl = Mathf.Lerp(0.25f + 0.75f * f0, 0.25f + 0.75f * f, g);
                float puls = t > tDu && t < tDu + 0.12f ? 1 + 0.12f * Mathf.Sin((t - tDu) / 0.12f * Mathf.PI) : 1;
                return dai * dl * puls;
            }
            // KHOAN TINH THỂ: khối 6 mặt (đuôi vát, thân thon dần, mũi nhọn) nhìn ngang; mỗi mặt một tông tím phẳng có viền mực; quay = các mặt
            // trượt vòng quanh trục (mặt quay ra phía người xem thì vẽ, xếp từ sau ra trước). Góc quay chung cho kim và gió (QuayK)
            float QuayK(float t)
            {
                float x = t - tDu;
                float tang = x <= 0 ? 0 : x < 0.3f ? x * x / 0.6f : x - 0.15f;   // tốc tăng 3 → 18 rad/s trong 0,3 s sau khi nhập xong
                return 3 * t + 15 * tang;
            }
            void VeKhoan(Vector2 tam, float dl, float quay, float a, float lay, float sang = 0)
            {
                float R0 = 0.15f * dl;
                const int NM = 8;
                float buoc = 6.2832f / NM;
                for (int lan = 0; lan < 2; lan++)              // lượt 0: mặt nghiêng (cos nhỏ) vẽ trước, lượt 1: mặt chính diện
                    for (int i = 0; i < NM; i++)
                    {
                        float a0 = quay + i * buoc, a1 = a0 + buoc, cm = Mathf.Cos(a0 + 0.5f * buoc);
                        if (cm <= 0 || (lan == 0) != (cm < 0.6f)) continue;
                        int s0 = mp.Count;
                        for (int k = 0; k < KhoanS.Length; k++)
                            mp.Add(tam + tipV * (KhoanS[k] * dl) + perp * (KhoanR[k] * R0 * Mathf.Sin(a0)));
                        for (int k = KhoanS.Length - 1; k >= 0; k--)
                            mp.Add(tam + tipV * (KhoanS[k] * dl) + perp * (KhoanR[k] * R0 * Mathf.Sin(a1)));
                        MSolid(Front, lay + 0.01f * (lan * NM + i), s0, 2 * KhoanS.Length, Color.Lerp(KhoanC[i % 3], KhoanC[0], sang), a, 2f);
                    }
                // ba RÃNH XOẮN chạy dọc thân như mũi khoan: góc rãnh = góc quay + xoắn theo chiều dài; chỉ vẽ đoạn ở nửa quay ra người xem
                for (int r = 0; r < 3; r++)
                {
                    Vector2 truoc = default;
                    bool co = false;
                    for (int k = 0; k <= 12; k++)
                    {
                        float sx = Mathf.Lerp(-0.34f, 0.44f, k / 12f);
                        float th = quay + r * 2.0944f + 7.5f * sx;
                        float rr = RKhoan(sx) * R0 * 1.01f;
                        var pt = tam + tipV * (sx * dl) + perp * (rr * Mathf.Sin(th));
                        bool thay = Mathf.Cos(th) > 0.08f;
                        if (thay && co) DoanKhoan(truoc, pt, Mathf.Max(1.6f, 0.022f * dl), KhoanRanh, a, lay + 0.3f);
                        truoc = pt;
                        co = thay;
                    }
                }
            }
            float RKhoan(float sx)
            {
                for (int k = 0; k < KhoanS.Length - 1; k++)
                    if (sx <= KhoanS[k + 1]) return Mathf.Lerp(KhoanR[k], KhoanR[k + 1], Mathf.InverseLerp(KhoanS[k], KhoanS[k + 1], sx));
                return 0;
            }
            void DoanKhoan(Vector2 a0, Vector2 b0, float w, Color col, float a, float lay)
            {
                var dd = b0 - a0;
                if (dd.sqrMagnitude < 1e-4f) return;
                var nn = new Vector2(-dd.y, dd.x).normalized * (0.5f * w);
                int s0 = mp.Count;
                mp.Add(a0 + nn); mp.Add(b0 + nn); mp.Add(b0 - nn); mp.Add(a0 - nn);
                MFill(Front, lay, s0, 4, col, a, false);
            }

            // BÁNH XE: hiện lúc thân bay lên, vòng bạc nở, các viên quay quanh tâm sau lưng (một bóng nhoè lùi góc)
            At(tHien, () =>
            {
                Shake?.Invoke(0.12f * manh);
                Ring(C, 0.3f, 0.2f * casterH, 1.1f * R, SatBac, 0.5f, Back, 31);
                var pw = new P { pos = C, group = Back, life = tDu - tHien + 0.05f };
                pw.draw = (q, kk, buf) =>
                {
                    float a = q.age, hien = Mathf.Clamp01(a / 0.15f);
                    for (int j = 0; j < n; j++)
                    {
                        if (da[j]) continue;
                        int e = E[j];
                        var sp = SatSprite(ma, Anh[K[e]]);
                        if (!sp) continue;
                        float h = Sz[e].y * casterH * CS, w = Sz[e].x * casterH * CS, del = Delta(e), st = w / Mathf.Max(1e-3f, h);
                        var pb = ViTri(j, Mathf.Max(0, a - 0.03f), out float tb);
                        Put(buf, Back, 44.6f, sp, SatBong, pb, h, st, tb + del, 0.35f * hien, 0, flip);
                        var p = ViTri(j, a, out float tip);
                        Put(buf, Back, 45, sp, Color.white, p, h, st, tip + del, hien, 0, flip);
                    }
                };
                Add(pw);
            });
            // lấp lánh bạc xoắn vào tâm bánh xe trong lúc quay
            Every(tHien + 0.1f, tGop + 0.2f, x => 7 + 9 * x, x =>
            {
                float a = U(0, 6.28f), rr = U(1.0f, 1.4f) * R;
                var from = C + new Vector2(Mathf.Cos(a) * rr, Mathf.Sin(a) * rr * 0.8f);
                var v = (C - from) * U(2.0f, 2.6f) + new Vector2(-Mathf.Sin(a), Mathf.Cos(a)) * 110;
                Spark(from, v.normalized, v.magnitude, U(0.3f, 0.42f), U(5, 8), 0, Front, 1.2f);
            });

            // NHẬP từng viên: rời vành (ảnh, góc lúc rời), bay nhanh dần vào chỗ mũi kim, xoay dần theo hướng mũi kim; tới: loé nhỏ, kim dài thêm
            for (int j = 0; j < n; j++)
            {
                int jj = j;
                float tl = tGop + j * gap;
                At(tl, () =>
                {
                    da[jj] = true;
                    int e = E[jj];
                    var sp = SatSprite(ma, Anh[K[e]]);
                    var p0 = ViTri(jj, T - (goc + tHien), out float tip0);
                    float h = Sz[e].y * casterH * CS, w = Sz[e].x * casterH * CS, del = Delta(e), st = w / Mathf.Max(1e-3f, h);
                    if (!sp) return;
                    var pg = new P { pos = p0, group = Front, life = BayGop };
                    pg.draw = (q, kk, buf) =>
                    {
                        float u = kk * kk;
                        var pos = Vector2.Lerp(p0, M, u);
                        float tip = tip0 + Mathf.DeltaAngle(tip0, tipUiK) * EaseOut(kk);
                        float co = 1 - 0.45f * u;                                       // co lại khi nhập
                        Put(buf, Front, 45.6f, sp, SatBong, Vector2.Lerp(p0, M, Mathf.Max(0, u - 0.12f)), h * co, st, tip + del, 0.4f, 0, flip);
                        Put(buf, Front, 46, sp, Color.white, pos, h * co, st, tip + del, 1, 0, flip);
                    };
                    Add(pg);
                });
                At(tl + BayGop, () =>
                {
                    nGop++;
                    tGopCuoi = T - goc;
                    SatChop(M, (0.16f + 0.02f * jj) * casterH, Front, 0.08f);
                    for (int k2 = 0; k2 < 4; k2++)
                    {
                        float a = U(0, 6.28f);
                        Spark(M, new Vector2(Mathf.Cos(a), Mathf.Sin(a)), U(160, 300), U(0.14f, 0.22f), U(5, 7), 0);
                    }
                    Shake?.Invoke(0.06f + 0.015f * jj);
                });
            }
            // MŨI KIM: khoan tinh thể hiện từ viên nhập đầu tới lúc vỡ; quay chậm lúc đang nhập, quay cực nhanh từ lúc nhập xong
            At(tGop + BayGop, () =>
            {
                float t0k = tGop + BayGop;
                var pk = new P { pos = M, group = Front, life = L + 0.36f - t0k };
                pk.draw = (q, kk, buf) =>
                {
                    float t = t0k + q.age;
                    float loe = t > L ? SmoothStep(L + 0.18f, L + 0.36f, t) : 0;
                    VeKhoan(TamKim(t), DaiKim(t), QuayK(t), 1, 46.5f, loe);
                };
                Add(pk);
            });
            // LOÉ LỚN lúc nhập xong: sao chớp kem, tia bạc tỏa tròn, vòng nở (không chớp màn)
            At(tDu, () =>
            {
                KmNhip(0.6f);
                Shake?.Invoke(0.25f * manh);
                KmChop(M, 0.55f * casterH, 0.1f, KmBac);
                SatChop(M, 0.5f * casterH, Front, 0.14f);
                Ring(M, 0.34f, 0.1f * casterH, 1.2f * casterH, SatBac, 0.45f, Front, 32);
                for (int j = 0; j < 12; j++)
                {
                    float a = 6.28f * (j + U(0, 0.5f)) / 12;
                    KmTiaLua(M, new Vector2(Mathf.Cos(a), Mathf.Sin(a)), U(520, 820), U(6, 9), (j & 1) == 0 ? KmBac[4] : SatBac);
                }
            });
            // GIÓ XOÁY bám theo khoan: vệt gió quấn xoắn ốc CÙNG GÓC QUAY với khoan (hai lớp: sát thân và lớp ngoài rộng gấp đôi), chạy dọc trục
            // từ đuôi ra quá mũi; nửa vòng phía sau vẽ dưới khoan, nửa trước vẽ trên. Một phần vệt là bụi cát bị cuốn lên (màu bụi đất)
            Every(tDu - 0.05f, L + 0.05f, d1 ? 70 : 95, x =>
            {
                bool ngoai = U(0, 1) < 0.4f, bui = U(0, 1) < 0.3f;
                float ph = U(0, 6.2832f), sA = U(-0.6f, -0.2f), sB = U(0.55f, 0.95f), life = U(0.2f, 0.3f), co = U(0.2f, 0.32f);
                var pg = new P { pos = M, group = Front, life = life };
                pg.draw = (q, kk, buf) =>
                {
                    float t = T - goc;
                    var tam = TamKim(t);
                    float dl = DaiKim(t);
                    float phi = QuayK(t) + ph;
                    float sx = Mathf.Lerp(sA, sB, kk);
                    float rk = 0.15f * dl * Mathf.Lerp(1, 0.5f, Mathf.Clamp01((sx + 0.1f) / 0.6f)) * (ngoai ? 2.1f : 1.25f) * (1 + 0.15f * kk);
                    var pos = tam + tipV * (sx * dl) + perp * (rk * Mathf.Sin(phi));
                    bool truoc = Mathf.Cos(phi) > 0;
                    var tiep = (tipV * (0.9f * dl) + perp * (rk * Mathf.Cos(phi) * 18)).normalized;   // tiếp tuyến xoắn ốc
                    float ang = Mathf.Atan2(-tiep.y, tiep.x) * Mathf.Rad2Deg;
                    float a = Mathf.Sin(kk * Mathf.PI) * (ngoai ? 0.7f : 0.9f);
                    int gg = truoc ? Front : Back;
                    float lv = truoc ? 47.2f : 44.2f, dv = co * dl * (ngoai ? 1.15f : 0.9f);
                    Put(buf, gg, lv, S("needles_0"), Ink, pos, dv + 3, 0.17f, ang, a * 0.75f);
                    Put(buf, gg, lv + 0.05f, S("needle_0"), bui ? ToBuiC2 : SatBac, pos, dv, 0.15f, ang, a);
                };
                Add(pg);
            });
            // VÒNG XOÁY KHÍ: vòng dẹt vuông góc trục phụt ra ở mũi khoan, nở, trôi lên trước rồi tan
            Every(tDu, L, 14, x =>
            {
                var pr = new P { pos = M, group = Front, life = 0.32f };
                pr.draw = (q, kk, buf) =>
                {
                    float t = T - goc;
                    float dl = DaiKim(t);
                    var pos = TamKim(t) + tipV * ((0.45f + 0.5f * kk) * dl);
                    float R = 0.15f * dl * (0.6f + 1.8f * EaseOut(kk));
                    float a = (1 - kk) * 0.85f;
                    Put(buf, Front, 47, S("rings"), Ink, pos, 2 * R + 3, 0.26f, tipUiK, a * 0.6f);
                    Put(buf, Front, 47.1f, S("ring"), KhoanC[0], pos, 2 * R, 0.26f, tipUiK, a);
                };
                Add(pr);
            });
            // BỤI ĐẤT bị hút xoáy: cụm bụi to bốc từ mặt đất dưới khoan, xoắn lên về phía khoan; đá vụn bị nhấc lên rồi rơi
            var datDuoi = new Vector2(M.x, casterFeet.y);
            // phễu bụi: mỗi cụm bốc từ đất, bay vòng elip quanh trục phễu, vòng hẹp dần khi lên gần đuôi khoan (nửa vòng sau vẽ sau tướng)
            Every(tDu - 0.05f, tPhong, d1 ? 22 : 30, x =>
            {
                var g0 = datDuoi + new Vector2(U(-0.5f, 0.5f) * casterH, U(-4, 4));
                float ph0 = U(0, 6.2832f), rr0 = U(0.35f, 0.6f) * casterH;
                var b = Bui(g0, Vector2.zero, U(0.55f, 0.8f), 6, U(12, 22), Front);
                b.drag = 0;
                b.upd = (q, dt, s3) =>
                {
                    float u = Mathf.Clamp01(q.age / q.life);
                    float t = T - goc;
                    var dich = TamKim(t) - tipV * (0.3f * DaiKim(t));
                    var truc = Vector2.Lerp(g0, dich, u * u * (3 - 2 * u));
                    float rr = Mathf.Lerp(rr0, 0.1f * casterH, u);
                    float phi = ph0 + 9 * q.age;
                    var np = truc + new Vector2(rr * Mathf.Cos(phi), 0.35f * rr * Mathf.Sin(phi));
                    q.vel = dt > 1e-5f ? (np - q.pos) / dt : Vector2.zero;
                    q.group = Mathf.Sin(phi) < 0 ? Back : Front;
                };
            });
            for (int i = 0; i < 3; i++)
                At(tDu + 0.05f + 0.12f * i, () =>
                {
                    ToCum(datDuoi + new Vector2(U(-0.3f, 0.3f) * casterH, -2), new Vector2(U(-60, 60), -U(40, 90)), 16 * casterH / 150f, 4, Back);
                    for (int k2 = 0; k2 < 2; k2++)
                        Rock(datDuoi + new Vector2(U(-0.4f, 0.4f) * casterH, -4), new Vector2(U(-80, 80), -U(380, 560)), casterFeet.y + U(-4, 6), U(9, 14));
                });
            // LAO: bóng nhoè khoan dọc đường lao, bụi kéo theo
            Every(tPhong, L, 50, x =>
            {
                float t1 = T - goc;
                var tam = TamKim(t1);
                float q1 = QuayK(t1);
                var pg = new P { pos = tam, group = Front, life = 0.12f };
                pg.draw = (q, kk, buf) => VeKhoan(tam, dai, q1, 0.4f * (1 - kk), 46);
                Add(pg);
                Bui(tam - tipV * (0.4f * dai), -tipV * U(60, 140) + U2(-30, 30), U(0.35f, 0.5f), 5, U(10, 16), Back);
            });
            At(tPhong, () =>
            {
                Shake?.Invoke(0.2f);
                for (int k2 = 0; k2 < 8; k2++) Spark(M - tipV * (0.4f * dai), -tipV + U2(-0.5f, 0.5f), U(200, 360), U(0.15f, 0.25f), U(5, 8), 0);
            });
            // CẮM: bụi đất bắn tung, hố, vòng bụi, đá văng, dăm tinh thể, chớp
            At(L, () =>
            {
                KmNhip(1f);
                Shake?.Invoke(0.85f * manh);
                var c = foeBody - tipV * (0.1f * tH);
                KmChop(c, 0.5f * tH * manh, 0.08f, KmBac);
                SatChop(c, 0.55f * tH * manh);
                ToNo(c + new Vector2(0, 0.1f * tH), foeFeet.y, tH, d1 ? 2.0f : 2.5f, ToDa, ToDa2, tipV);
                ToVong(foeFeet, (d1 ? 110 : 140) * tH / 150f, 0.55f);
                ToHo(foeFeet, (d1 ? 30 : 40) * tH / 150f);
                for (int s = -1; s <= 1; s += 2)
                    ToCum(foeFeet + new Vector2(s * 0.35f * tH, -4), new Vector2(s * 140 + tipV.x * 80, -60) * (tH / 150f), 14 * tH / 150f, 4, Front);
                for (int j = 0; j < 6; j++)
                    Rock(foeFeet + new Vector2(U(-0.35f, 0.35f) * tH, -6), new Vector2(U(-260, 260) + tipV.x * 160, -U(280, 480)), foeFeet.y + U(-4, 6), U(12, 18));
                for (int j = 0; j < Mathf.RoundToInt(10 * manh); j++)
                {
                    float a = U(0, 6.28f);
                    SatDam(c + U2(-10, 10), new Vector2(Mathf.Cos(a), Mathf.Sin(a) - 0.5f) * U(280, 540) * manh, U(13, 21));
                }
            });
            // VỠ
            At(L + 0.36f, () =>
            {
                KmNhip(0.6f);
                Shake?.Invoke(0.4f * manh);
                SatChop(camTam, 0.6f * tH * manh);
                Ring(camTam, 0.36f, 0.06f * tH, 0.7f * tH * manh, SatThep, 0.5f, Front, 32);
                for (int j = 0; j < Mathf.RoundToInt(14 * manh); j++)
                {
                    float a = U(0, 6.28f);
                    SatDam(camTam + U2(-14, 14), new Vector2(Mathf.Cos(a), Mathf.Sin(a) - 0.45f) * U(300, 620) * manh, U(13, 22), U(0, 1) < 0.5f ? Front : Back);
                }
                for (int j = 0; j < 8; j++)
                {
                    float a = 6.28f * (j + U(0, 0.7f)) / 8;
                    KmTiaLua(camTam, new Vector2(Mathf.Cos(a), Mathf.Sin(a) - 0.2f), U(460, 760), U(6, 9), (j & 1) == 0 ? KmBac[4] : SatBac);
                }
            });
            return L;
        }
    }
}

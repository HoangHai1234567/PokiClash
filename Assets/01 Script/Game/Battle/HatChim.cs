// Bộ của LINH ĐIỂU (2026-11-12, chim bảo hộ rừng cánh lá đuôi đá, suất gio_loc đảo Mộc; rig ArtGen/Spine/chim_la_rig.py). Ngày 2026-11-17
// suất này bị Cổ Vương đè nhầm (Cổ Vương là tướng 6 đảo Thổ); 2026-11-19 trả lại Linh Điểu, Cổ Vương sang suất hat_de (HatCoVuong.cs).
// Người dùng: "tấn công thường lao tới đâm mỏ vào đối thủ"; "chiêu mana chim đứng dọc dùng cánh quạt mạnh 1 phát, các lá lông trên
// cánh bay ra găm vào người đối thủ rồi lại quay về cánh" (lá là mảnh của RIG bay trên xương fly_*, code lái tới đúng đối thủ; lớp này
// chỉ lo luồng gió lúc quạt, chỗ lá găm, lúc lá rút ra, lúc lá về cánh); "chiêu cuối gọi ra 1 thiên thạch đá rơi từ trên trời xuống
// vào đầu đối thủ".
// Đi chung đường bộ Thủy / Mộc (HatNuoc.PlayNuoc, mã "n_"): phát lúc clip BẮT ĐẦU kèm lead (giờ trúng của clip), màu lấy từ WThemes.
// Mốc của clip (chim_la_clip.py): attack: mổ = lead (0,50). cast: giơ cánh lead − 0,69, quạt + lá rời cánh lead − 0,25, lá găm = lead
// (0,95), lá rút ra lead + 0,35, lá về tới cánh lead + 0,69. skill: gồng lead − 1,68, ngửa cổ gọi lead − 0,86, đá bắt đầu rơi
// lead − 0,60, trúng đầu = lead (1,94).
// Đồ dùng chung ở file này: tảng đá rừng phủ rêu (Thach, DrawThach, ThachNo: cả Cổ Vương), sợi gió (SoiGio: cả Voọc Tướng HatKiem.cs,
// Sói Giáp HatSoi.cs), khung tảng ThachU (cả bộ Thổ HatTho.cs).
// 2026-12-01 (người dùng thử ở màn thử chiêu SkillLab): chiêu mana có VỆT XANH LÁ NHẠT bám từng lá cánh đang bay (đọc chỗ xương la_k của rig
// ở tư thế vừa vẽ qua XuongTuong), lá BAY VỀ nhanh hơn (sân tua đoạn clip lá về: TuaClip); chiêu cuối thiên thạch rơi TỪ NGOÀI MÀN HÌNH vào
// (MepTrenThay), có viền lửa, VỆT KHÓI than ngả xám có tro theo đường rơi, VỤ NỔ lửa lúc chạm.
// Biến tĩnh ở file này không dùng biến tĩnh của HatLua.cs lúc khởi tạo.
using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace PokiClash
{
    public sealed partial class HatLua
    {
        static readonly Color ThachC = C(154, 150, 138), ThachC2 = C(102, 98, 90), ThachC3 = C(190, 186, 172); // xám đá của đuôi chim: giữa, sẫm, mặt sáng
        static readonly Color GioC = C(246, 250, 240); // sợi gió trắng ngà

        // tảng đá rừng: bốn khối tròn lệch nhau chung một viền mực (mọi viền nằm dưới mọi khối nên hình bóng gồ ghề liền một nét): thân
        // xám, một khối sẫm phía dưới, một khối nhạt phía trên; reu: mảng rêu lục trùm đỉnh. Xoay; có ground thì nảy một lần rồi nằm lại
        static readonly Vector3[] ThachU = { new Vector3(0, 0, 1f), new Vector3(0.5f, 0.24f, 0.66f), new Vector3(-0.52f, 0.28f, 0.6f), new Vector3(0.08f, -0.4f, 0.62f) };

        void DrawThach(P q, float k, List<Item> buf)
        {
            float r = q.sz * (1 - SmoothStep(0.72f, 1, k));
            if (r < 1.2f) return;
            int sd = q.seed & 3, g = q.group;
            float a = q.ang;
            float rad = -a * Mathf.Deg2Rad;
            Vector2 Rot(float x, float y) => new Vector2(x * Mathf.Cos(rad) - y * Mathf.Sin(rad), x * Mathf.Sin(rad) + y * Mathf.Cos(rad)) * r;
            float ink = Mathf.Min(4.5f, 2.2f + r * 0.1f);
            int n = r < 6 ? 2 : 4;
            for (int i = 0; i < n; i++)
            {
                var u = ThachU[i];
                var c = q.pos + Rot(u.x, u.y);
                float d = 2 * r * u.z;
                int si = (sd + i) & 3;
                Put(buf, g, q.ph, S("solid_" + si), Ink, c, d + ink, 1, a + i * 50);
                Put(buf, g, q.ph + 0.1f + i * 0.02f, S("blob_" + si), i == 1 ? ThachC2 : i == 3 ? ThachC3 : ThachC, c, d, 1, a + i * 50);
            }
            if (!q.crust || r < 5) return;
            var cr = q.pos + Rot(-0.04f, -0.66f);
            Put(buf, g, q.ph, S("solid_" + ((sd + 2) & 3)), Ink, cr, 0.92f * r + ink, 1.7f, a);
            Put(buf, g, q.ph + 0.3f, S("blob_" + ((sd + 2) & 3)), q.stops[1], cr, 0.92f * r, 1.7f, a);
            Put(buf, g, q.ph + 0.4f, S("blob_" + ((sd + 3) & 3)), q.stops[2], q.pos + Rot(-0.12f, -0.76f), 0.46f * r, 1.8f, a);
        }

        P Thach(Vector2 pos, Vector2 vel, float life, float r, float ground = float.NaN, int group = Front, bool reu = false)
        {
            var p = new P
            {
                pos = pos, vel = vel, life = life, acc = new Vector2(0, 1300), spin = U(-420, 420), spinDrag = 0.6f, ang = U(0, 360), seed = rng.Next(8),
                sz = r, group = group, ground = ground, bounce = 0.34f, crust = reu, stops = W, ph = 44
            };
            p.draw = DrawThach;
            return Add(p);
        }

        // sợi gió: vệt trắng mảnh bay thẳng, hiện rồi tan
        P SoiGio(Vector2 pos, Vector2 vel, float life, float sz, int group = Front)
        {
            var p = new P { pos = pos, vel = vel, life = life, seed = rng.Next(2), sz = sz, group = group, col = GioC, drag = 1.2f };
            p.draw = (q, k, buf) =>
            {
                float a = 1 - Mathf.Abs(2 * k - 1);
                if (a < 0.05f) return;
                Put(buf, q.group, 38, S("streakg_" + (q.seed & 1)), q.col, q.pos, q.sz, Mathf.Clamp(q.vel.magnitude / 80, 2.4f, 5f), VelAng(q.vel),
                    Mathf.Min(1, a * 1.7f));
            };
            return Add(p);
        }

        // đá vỡ to: chớp nhỏ ở trước + toé sau thân (nâng 2026-11-18: bản cũ chớp to ở trước che mặt), tảng con văng rồi nảy trên đất, dăm đá,
        // cụm bụi tách dần
        void ThachNo(Vector2 c, Vector2 foeFeet, float tH, float R, float dir)
        {
            Chop(c, 0.4f * tH, 0.08f);
            BurstFlash(c, 0.7f * tH, Back, 0.16f);
            for (int i = 0; i < 7; i++)
            {
                float a = (-90 + (i - 3) * 34 + U(-10, 10)) * Mathf.Deg2Rad; // nửa trên, rải đều
                var d = new Vector2(Mathf.Cos(a), Mathf.Sin(a));
                Thach(c + d * U(4, 0.4f * R), new Vector2(d.x * U(200, 420) + dir * 60, d.y * U(260, 520)), U(1.0f, 1.4f), R * U(0.22f, 0.4f), foeFeet.y + U(-10, 18),
                    (i & 1) == 0 ? Front : Back, (i % 3) == 0);
            }
            for (int i = 0; i < 12; i++)
            {
                float a = 6.28f * (i + U(0, 0.8f)) / 12;
                var d = new Vector2(Mathf.Cos(a), Mathf.Sin(a) - 0.35f);
                DaVun(c + d * U(4, 14), d * U(220, 460), U(0.45f, 0.8f), U(3.2f, 5.6f));
            }
            for (int i = 0; i < 3; i++)
                BuiCum(c + U2(-0.5f, 0.5f) * R, U2(-80, 80) + new Vector2(0, -50), U(0.11f, 0.15f) * tH, 0, i < 2 ? Back : Front);
        }

        // ĐÂM MỎ (đòn đánh thường, tướng lao tới): bụi lúc bật khỏi chỗ, sợi gió và vài chiếc lá tuột lại lúc lao, mỏ chạm: chớp toé nhỏ,
        // lá bật theo hướng đâm. Nhỏ hơn chiêu mana.
        public float NMoDam(Vector2 casterFeet, float casterH, Vector2 foeFeet, Vector2 foeBody, float tH, float lead)
        {
            float L = Mathf.Max(0.2f, lead);
            float dir = foeFeet.x >= casterFeet.x ? 1 : -1;
            var toi = Vector2.Lerp(casterFeet, foeFeet, 0.72f); // sân kéo đỉnh cú lao tới 72 % quãng tới đối thủ (AolaSticker.Lunge)
            float t0 = Mathf.Max(0.02f, L - 0.22f);
            At(t0, () =>
            {
                Ripple(casterFeet + new Vector2(0, 2), 0.06f * casterH, 0.36f * casterH, 0.35f, BuiC2);
                if (HasFb("khoi")) // khung vẽ sẵn (2026-11-19): hai cụm khói nhuộm đất hất ra sau lúc bật khỏi chỗ thay sáu đốm bụi
                    for (int i = 0; i < 2; i++)
                        MocKhoiFb(casterFeet + new Vector2(-dir * U(2, 14), U(-4, 2)), U(0.08f, 0.1f) * casterH, new Vector2(-dir * U(110, 220), -U(15, 45)), Back, U(3.5f, 4.5f), 1.45f);
                else
                    for (int i = 0; i < 6; i++)
                        Bui(casterFeet + new Vector2(U(-12, 12), U(-5, 2)), new Vector2(-dir * U(110, 260), -U(20, 90)), U(0.35f, 0.6f), 3.5f, U(8, 12), Back);
            });
            float goc = T;
            Every(t0, L, 54, x =>
            {
                float k = Mathf.Clamp01((T - goc - t0) / Mathf.Max(0.02f, L - t0));
                var at = Vector2.Lerp(casterFeet, toi, k) + new Vector2(-dir * U(0.05f, 0.4f) * casterH, -U(0.3f, 0.85f) * casterH);
                if (U(0, 1) < 0.5f) SoiGio(at, new Vector2(-dir * U(160, 300), U(-20, 20)), U(0.2f, 0.32f), U(7, 11), Back);
                else Leaf(at, new Vector2(-dir * U(70, 190), U(-80, 40)), U(0.35f, 0.55f), U(4, 6.5f), 380, 1.5f, U(0, 1) < 0.6f ? Back : Front);
            });
            At(L, () =>
            {
                Shake?.Invoke(0.3f);
                var cham = foeBody + new Vector2(-dir * 0.12f * tH, -0.12f * tH); // mũi mỏ: mặt trước của đối thủ, hơi cao
                BurstFlash(cham, 0.4f * tH);
                for (int i = 0; i < 7; i++)
                {
                    float a = dir * 1.1f + (i - 3) * 0.3f + U(-0.12f, 0.12f); // toả quanh hướng đâm (tính từ phương thẳng lên)
                    var d = new Vector2(Mathf.Sin(a), -Mathf.Cos(a));
                    Leaf(cham + d * U(5, 12), d * U(190, 340), U(0.4f, 0.65f), U(4, 6.5f), 620, 2f);
                }
                WExtra(cham, 2, 240);
            });
            return L;
        }

        // LÁ GĂM (chiêu mana): cánh quạt một phát: luồng gió và bụi thổi về phía đối thủ đúng lúc lá rời cánh; lá (mảnh của rig) găm vào
        // người đối thủ: mỗi chỗ một chớp toé nhỏ, mẩu lá và cánh hoa bật ra; lá rút ra: vụn lá bay theo về phía chim; lá về tới cánh:
        // vòng nhỏ và vài mẩu lá ở cánh.
        public float NLaGam(Vector2 casterFeet, float casterH, Vector2 foeFeet, Vector2 foeBody, float tH, float lead)
        {
            float L = Mathf.Max(0.3f, lead);
            float dir = foeFeet.x >= casterFeet.x ? 1 : -1;
            float tQuat = Mathf.Max(0.02f, L - 0.3f), tNem = Mathf.Max(0.04f, L - 0.25f);
            // sân đặt XuongTuong (đọc chỗ lá thật của rig) và tua nhanh đoạn clip lá về (TuaClip, LaGamVeK lần); ô xem tướng: không có cả hai, đường
            // bay dựng lại theo công thức rig, giờ clip không tua. Mốc về theo giờ sân: lá rời thân đối thủ tVe0, giật ra tRut, về tới cánh tVe
            var xuong = XuongTuong;
            float veK = xuong != null ? LaGamVeK : 1;
            float tVe0 = L + LaGamVeTu, tRut = tVe0 + (LaGamRut - LaGamVeTu) / veK, tVe = tVe0 + (LaGamToi - LaGamVeTu) / veK;
            var canh = casterFeet + new Vector2(dir * 0.12f * casterH, -0.72f * casterH); // quanh hai cánh
            float xa = (foeBody - canh).magnitude;
            var hg = Unit(foeBody - canh); // hướng bắn: từ cánh tới thân đối thủ
            var ng = new Vector2(-hg.y, hg.x);
            // lấy đà: lá và bụi dưới chân bị hút lên theo cánh giơ
            if (L > 0.5f)
                Every(Mathf.Max(0.02f, L - 0.69f), tQuat, 22, x =>
                    Leaf(casterFeet + new Vector2(U(-0.4f, 0.4f) * casterH, -U(0, 0.2f) * casterH), new Vector2(U(-30, 30), -U(160, 300)), U(0.3f, 0.45f),
                        U(3.5f, 5.5f), 0, 1.2f, Back));
            // cú quạt
            At(tQuat, () =>
            {
                Shake?.Invoke(0.2f);
                Ripple(casterFeet + new Vector2(dir * 0.1f * casterH, 2), 0.1f * casterH, 0.6f * casterH, 0.4f, BuiC2);
                if (HasFb("khoi")) // khung vẽ sẵn (2026-11-19): ba cụm khói nhuộm đất bị quạt bay về phía đối thủ thay chín đốm bụi
                    for (int i = 0; i < 3; i++)
                        MocKhoiFb(casterFeet + new Vector2(dir * U(0.02f, 0.32f) * casterH, U(-4, 2)), U(0.08f, 0.11f) * casterH, new Vector2(dir * U(160, 340), -U(10, 40)), Back,
                            U(3.5f, 4.5f), 1.4f);
                else
                    for (int i = 0; i < 9; i++)
                        Bui(casterFeet + new Vector2(dir * U(0, 0.35f) * casterH, U(-6, 2)), new Vector2(dir * U(160, 420), -U(10, 70)), U(0.4f, 0.7f), 4, U(9, 15),
                            Back);
                LaBungCanh(canh, hg, casterH); // 2026-11-19: gió và lá bung ở cánh lúc vỗ phóng
            });
            // 2026-11-19 (người dùng: "chim lông bay nhìn hơi chán, cần nhìn đẹp hơn nữa thêm fx vào"): vệt lá xoáy + gió bám theo từng lá cánh của rig
            // đang bay, thêm 4 lông lá vẽ sẵn bay cùng đợt cho dày. 2026-12-01: chỗ lá lấy từ LaCanhTheo (chỗ thật trên sân), kèm vệt xanh lá nhạt
            var theo = LaCanhTheo(canh, foeBody, casterH, L, tNem, tVe0, tRut, tVe, dir, xuong);
            LaCanhVet(theo, casterH, L, tNem, tVe0, tVe);
            LongLaBay(canh, foeBody, casterH, tH, L, tNem, dir);
            Every(tQuat, tNem + 0.16f, 80, x =>
            {
                // gió và lá vụn thổi theo đúng hướng lá bay: từ cánh tới thân đối thủ (đối thủ đứng chéo lên hoặc chéo xuống)
                var at = canh + hg * U(-0.1f, 0.35f) * casterH + ng * U(-0.45f, 0.45f) * casterH;
                float v = Mathf.Max(520, xa / 0.3f) * U(0.8f, 1.25f);
                if (U(0, 1) < 0.6f) SoiGio(at, hg * v + ng * U(-30, 30), U(0.24f, 0.36f), U(8, 13), U(0, 1) < 0.5f ? Back : Front);
                else Leaf(at, hg * v * 0.7f + ng * U(-70, 70), U(0.35f, 0.55f), U(3.5f, 5.5f), 160, 1.6f, Back);
            });
            // lá găm: ba nhịp sát nhau quanh thân đối thủ
            for (int i = 0; i < 3; i++)
            {
                int ii = i;
                At(L + i * 0.045f, () =>
                {
                    if (ii == 0) Shake?.Invoke(0.45f);
                    var c = foeBody + new Vector2(-dir * U(0.02f, 0.14f) * tH, (ii - 1) * 0.2f * tH + U(-0.05f, 0.05f) * tH);
                    // 2026-11-19: mỗi cú găm đối thủ khựng nhẹ (DanhTrung: sân tự thêm bông toé trắng + nhún) và một bông va chạm lá vẽ sẵn nhỏ (tia_moc_trung,
                    // xoay theo hướng lá bay tới); chưa có khung thì chớp toé cũ
                    DanhTrung?.Invoke(c, ii == 0 ? 0.5f : 0.3f);
                    var hb = Unit(c - canh);
                    bool lat = hb.x < 0;
                    float gb = lat ? Mathf.Atan2(hb.y, -hb.x) * Mathf.Rad2Deg : Mathf.Atan2(-hb.y, hb.x) * Mathf.Rad2Deg;
                    if (Fb("tia_moc_trung", c, (ii == 0 ? 0.42f : 0.32f) * tH, Front, 43, 1.4f, gb * 0.6f, lat, null, 1, 0.34f, 2, 0.14f) == null)
                        BurstFlash(c, (ii == 0 ? 0.42f : 0.3f) * tH);
                    for (int j = 0; j < 5; j++)
                    {
                        float a = -dir * 1.2f + (j - 2) * 0.42f + U(-0.15f, 0.15f); // bật ngược về phía chim, toả hình quạt
                        var d = new Vector2(Mathf.Sin(a), -Mathf.Cos(a));
                        Leaf(c + d * U(4, 10), d * U(160, 320), U(0.4f, 0.65f), U(3.5f, 6f), 620, 2f);
                    }
                    if (ii == 1) WExtra(c, 5, 280);
                });
            }
            At(L + 0.04f, () => Ripple(foeFeet + new Vector2(0, 2), 0.1f * tH, 0.5f * tH));
            // lá rút ra: vụn lá và cánh hoa bị kéo theo về phía chim
            At(tRut, () =>
            {
                Shake?.Invoke(0.15f);
                for (int i = 0; i < 8; i++)
                    Leaf(foeBody + new Vector2(-dir * U(0, 0.15f) * tH, U(-0.25f, 0.25f) * tH), new Vector2(-dir * U(180, 380), U(-120, 60)), U(0.35f, 0.6f),
                        U(3f, 5f), 300, 1.6f);
                WExtra(foeBody, 2, 200);
            });
            // lá về tới cánh
            At(tVe, () =>
            {
                RingN(canh, 0.26f, 0.08f * casterH, 0.3f * casterH, W[3], 1, Front, 32);
                for (int i = 0; i < 6; i++)
                {
                    float a = U(0, 6.28f);
                    var d = new Vector2(Mathf.Cos(a), Mathf.Sin(a));
                    Leaf(canh + d * U(8, 0.2f * casterH), d * U(60, 150) + new Vector2(0, -40), U(0.35f, 0.55f), U(3.5f, 5.5f), 320, 1.8f);
                }
            });
            return L;
        }

        // GIÓ + LÁ BUNG Ở CÁNH lúc vỗ phóng (2026-11-19): chớp nhỏ ở cánh, quạt lá bung ra phía trước theo hướng bắn, sợi gió vút đi, vòng gió mảnh
        void LaBungCanh(Vector2 canh, Vector2 hg, float casterH)
        {
            var ng = new Vector2(-hg.y, hg.x);
            Chop(canh + hg * 0.12f * casterH, 0.22f * casterH, 0.06f);
            VongVa(canh + hg * 0.08f * casterH, 0.08f * casterH, 0.42f * casterH, 0.22f, GioC, Front, 0.8f, 32);
            for (int i = 0; i < 10; i++)
            {
                float a = (i - 4.5f) * 0.17f + U(-0.06f, 0.06f); // quạt ±45° quanh hướng bắn
                var d = hg * Mathf.Cos(a) + ng * Mathf.Sin(a);
                Leaf(canh + d * U(0.05f, 0.2f) * casterH, d * U(260, 480) + new Vector2(0, -U(20, 80)), U(0.32f, 0.5f), U(3.4f, 5.6f), 260, 2.2f,
                    (i & 1) == 0 ? Front : Back);
            }
            for (int i = 0; i < 8; i++)
            {
                float a = (i - 3.5f) * 0.16f;
                var d = hg * Mathf.Cos(a) + ng * Mathf.Sin(a);
                SoiGio(canh + d * U(0.05f, 0.25f) * casterH + ng * U(-0.1f, 0.1f) * casterH, d * U(520, 820), U(0.18f, 0.28f), U(8, 12), (i & 1) == 0 ? Front : Back);
            }
        }

        // ---------- LÁ CÁNH ĐANG BAY (chiêu mana, 2026-12-01) ----------
        // Mốc clip cast của rig (giây so với lead = khung găm 0,95; đo bằng ArtGen/Spine/mo_xe/atomik_dang.py trên gio_loc_1 / gio_loc_2): lá hiện
        // ở cánh lead − 0,25 rồi bay, găm lead + 0,02; đứng trong thân đối thủ tới lead + 0,31 thì bắt đầu rút, giật ra tới lead + 0,33, bay về tới
        // cánh lead + 0,683 (rồi mờ và xương la_k nhảy về dáng gốc tới lead + 0,717: không đọc chỗ lá trong đoạn đó).
        public const float LaGamVeTu = 0.31f, LaGamRut = 0.33f, LaGamToi = 0.683f, LaGamVeDen = 0.72f;
        // Người dùng 2026-12-01: "lúc lông bay về thì nhanh hơn chút". Đường bay về nướng trong clip (xương fly_k chỉ mang phần quãng), nên sân chạy
        // đoạn clip [lead + 0,31, lead + 0,72) nhanh LaGamVeK lần (cả thân chim trong đoạn đó, nên lá vẫn lấp đúng vào cánh): lá về trong 0,27 s thay
        // 0,37 s, gần nhịp bay đi (0,26 s). Đổi số ở đây (1 = như rig).
        public const float LaGamVeK = 1.4f;

        // Đoạn giờ clip mà sân chạy nhanh hơn (StageView.PreFx đặt, StageView.Update áp): trả hệ số (1 = không tua) và [tu, den) theo giờ clip
        public static float TuaClip(string kind, float lead, out float tu, out float den)
        {
            if (kind == "n_la_gam")
            {
                tu = lead + LaGamVeTu;
                den = lead + LaGamVeDen;
                return LaGamVeK;
            }
            if (NuiTuaClip(kind, out tu, out den, out float nk)) return nk; // Hỏa Sơn Long (HatNuiLua.cs): đoạn bắn chạy chậm, loạt đạn dài hơn
            if (TuaNham(kind, lead, out tu, out den, out float kn)) return kn; // Nham Thần (HatNham.cs, 2026-12-01): quả cầu lửa xoay nhanh hơn
            tu = den = 0;
            return 1;
        }

        // Sân đặt ngay trước PlayNuoc rồi bỏ ngay sau: (tên xương, điểm trong hệ xương đó theo pixel rig) → chỗ điểm đó ở tư thế VỪA VẼ của con ra
        // chiêu (toạ độ sân; gồm xương far / fly do game lái), null nếu không đọc được. Ô xem tướng không đặt (đường bay dựng lại theo công thức).
        public Func<string, Vector2, Vector2?> XuongTuong;

        const int LdLaN = 10;
        // tâm từng lá bay trong hệ xương la_k (pixel rig; hai dạng như nhau, cỡ do tỉ lệ xương lo). Lá dài 210–380, rộng 85–120 pixel rig; gốc
        // xương la_k là gốc xương cánh mang lá nên có lá nằm lệch xa gốc (la_2)
        static readonly Vector2[] LdLaTam =
        {
            new Vector2(145.4f, -6.8f), new Vector2(126.3f, 4.3f), new Vector2(388.5f, -112.3f), new Vector2(106.6f, -4.5f), new Vector2(130.3f, -57.2f),
            new Vector2(154f, -16.6f), new Vector2(146.9f, -16.7f), new Vector2(216.9f, 33f), new Vector2(99f, 5.2f), new Vector2(99.5f, -4.4f)
        };
        static readonly string[] LdLaXuong = { "la_0", "la_1", "la_2", "la_3", "la_4", "la_5", "la_6", "la_7", "la_8", "la_9" };
        const float LdVetGiay = 0.13f; // vệt dài bằng quãng lá vừa bay trong chừng này giây (lá găm đứng yên: vệt rút về theo)
        const float LdVetToiDa = 0.85f; // nhưng không dài quá chừng này lần thân con ra chiêu (lá vừa rời cánh bay rất nhanh: ~10 thân / giây)
        const int LdVetMax = 40;      // điểm tối đa mỗi vệt (vòng đệm)
        static readonly Color LdVetC = C(184, 228, 134), LdVetC2 = C(226, 246, 196); // xanh lá nhạt: thân vệt, lõi gần lá

        // chỗ + hướng bay hiện tại của từng lá, và lịch sử chỗ (x, y, giờ sân) cho vệt
        sealed class LdLaTheo
        {
            public readonly Vector2[] pos = new Vector2[LdLaN], huong = new Vector2[LdLaN];
            public readonly bool[] bay = new bool[LdLaN]; // lá đang hiện (trong đoạn bay đi / găm / bay về)
            public readonly Vector3[][] vet = new Vector3[LdLaN][];
            public readonly int[] dau = new int[LdLaN], so = new int[LdLaN];

            public LdLaTheo()
            {
                for (int i = 0; i < LdLaN; i++) vet[i] = new Vector3[LdVetMax];
            }

            public void Them(int i, Vector2 p, float t)
            {
                dau[i] = (dau[i] + 1) % LdVetMax;
                vet[i][dau[i]] = new Vector3(p.x, p.y, t);
                if (so[i] < LdVetMax) so[i]++;
            }

            public Vector3 Diem(int i, int j) => vet[i][(dau[i] - j + LdVetMax) % LdVetMax]; // j = 0: điểm mới nhất
        }

        // THEO LÁ CÁNH (2026-12-01): mỗi bước đặt chỗ 10 lá cánh của rig. Sân (xuong khác null) đọc chỗ THẬT của tâm lá trên xương la_k ở tư thế
        // vừa vẽ (đã gồm far / fly / farAim do game lái và đoạn về đã tua nhanh). Ô xem tướng dựng lại đường bay theo công thức chim_la_rig.py như bản
        // 2026-11-19: lá k đi từ chỗ ước lượng quanh cánh tới quanh thân đối thủ (tản ± 0,09 thân con ra chiêu), cong ngang một cung vong (50–140 /
        // 900 thân) đổi bên theo k; nhịp q = ra(w, 1,3) từ lúc rời cánh (tNem) tới lúc găm (L); về: q 1 → 0 theo vao(w, 1,7) từ lúc giật ra (tRut)
        // tới lúc về (tVe), cung 0,6. Kèm VỆT XANH LÁ NHẠT sau từng lá (LdVeVet).
        LdLaTheo LaCanhTheo(Vector2 canh, Vector2 foeBody, float casterH, float L, float tNem, float tVe0, float tRut, float tVe, float dir,
            Func<string, Vector2, Vector2?> xuong)
        {
            var th = new LdLaTheo();
            var A = new Vector2[LdLaN];
            var Tg = new Vector2[LdLaN];
            var vong = new float[LdLaN];
            for (int i = 0; i < LdLaN; i++)
            {
                A[i] = canh + new Vector2(dir * U(-0.12f, 0.34f) * casterH, U(-0.26f, 0.22f) * casterH);
                Tg[i] = foeBody + new Vector2(dir * U(-0.04f, 0.016f) * casterH, U(-0.09f, 0.09f) * casterH);
                vong[i] = U(50, 140) / 900f * casterH * ((i & 1) == 1 ? 1 : -1);
            }
            Vector2 Duong(int i, float u, float cung)
            {
                var d = Tg[i] - A[i];
                var nn = Unit(new Vector2(-d.y, d.x));
                return A[i] + u * d + nn * (vong[i] * cung * Mathf.Sin(Mathf.PI * u));
            }
            Vector2 CongThuc(int i, float t)
            {
                if (t <= L) return Duong(i, 1 - Mathf.Pow(1 - Mathf.Clamp01((t - tNem) / Mathf.Max(0.02f, L - tNem)), 1.3f), 1);
                if (t <= tRut) return Tg[i];
                return Duong(i, 1 - Mathf.Pow(Mathf.Clamp01((t - tRut) / Mathf.Max(0.02f, tVe - tRut)), 1.7f), 0.6f);
            }
            float goc = T, nhay = 0.6f * casterH, rong = 0.075f * casterH, toiDa = LdVetToiDa * casterH;
            var m = new P { life = tVe + LdVetGiay + 0.15f, group = Back };
            m.upd = (q, dt, s) =>
            {
                float t = s.T - goc;
                bool hien = t >= tNem + 0.005f && t <= tVe;
                for (int i = 0; i < LdLaN; i++)
                {
                    if (!hien)
                    {
                        th.bay[i] = false;
                        continue;
                    }
                    Vector2 v = (xuong != null ? xuong(LdLaXuong[i], LdLaTam[i]) : null) ?? CongThuc(i, t);
                    float l = (v - th.pos[i]).magnitude;
                    if (!th.bay[i] || l > nhay) // lá vừa hiện / nhảy chỗ: vệt bắt đầu lại
                    {
                        th.so[i] = 0;
                        th.huong[i] = Vector2.zero;
                    }
                    else if (l > 0.5f) th.huong[i] = (v - th.pos[i]) / l;
                    th.pos[i] = v;
                    th.bay[i] = true;
                    if (th.so[i] == 0 || l > 1.5f || s.T - th.Diem(i, 0).z > 1 / 45f) th.Them(i, v, s.T);
                }
            };
            m.draw = (q, kq, buf) => LdVeVet(th, rong, toiDa);
            Add(m);
            return th;
        }

        static readonly Vector2[] LdVetP = new Vector2[LdVetMax + 2], LdVetQ = new Vector2[LdVetMax + 2], LdVetN = new Vector2[LdVetMax + 2];
        static readonly float[] LdVetS = new float[LdVetMax + 2], LdVetW = new float[LdVetMax + 2];

        // VỆT XANH LÁ NHẠT sau từng lá đang bay, lớp SAU tướng: lá của rig vẽ trên nên vệt như mọc ra từ đuôi lá; đi qua sau thân đối thủ / chim thì
        // khuất (lá như cắm vào, rút ra khỏi thân). Ba dải mảng liền (HatMang, vân chì) chung đầu ở tâm lá, dài 1 / 0,62 / 0,3 vệt, thuôn nhọn về đuôi:
        // chỗ chồng nhiều đậm hơn nên vệt NHẠT DẦN về đuôi mà không chuyển màu; điểm già hơn LdVetGiay giây thì bỏ. rong: bề ngang đầu (hẹp hơn lá);
        // toiDa: dài tối đa (đơn vị sân)
        void LdVeVet(LdLaTheo th, float rong, float toiDa)
        {
            for (int i = 0; i < LdLaN; i++)
            {
                int n = 0;
                if (th.bay[i]) LdVetP[n++] = th.pos[i];
                for (int j = 0; j < th.so[i] && n < LdVetP.Length; j++)
                {
                    var d = th.Diem(i, j);
                    if (T - d.z > LdVetGiay) break;
                    var p = new Vector2(d.x, d.y);
                    if (n > 0 && (p - LdVetP[n - 1]).sqrMagnitude < 0.25f) continue;
                    LdVetP[n++] = p;
                }
                if (n < 2) continue;
                LdVetS[0] = 0;
                for (int j = 1; j < n; j++) LdVetS[j] = LdVetS[j - 1] + (LdVetP[j] - LdVetP[j - 1]).magnitude;
                float dai = Mathf.Min(LdVetS[n - 1], toiDa);
                if (dai < 3) continue;
                LdVetDai(n, dai, rong, LdVetC, 0.3f, 14);
                LdVetDai(n, 0.62f * dai, 0.82f * rong, LdVetC, 0.3f, 14.01f);
                LdVetDai(n, 0.3f * dai, 0.6f * rong, LdVetC2, 0.34f, 14.02f);
            }
        }

        // một dải thuôn dọc LdVetP[0..n) tính từ đầu, dài len (cắt nội suy ở len), bề ngang đầu w thuôn nhọn về đuôi (MRibbon, lớp sau tướng)
        void LdVetDai(int n, float len, float w, Color col, float alpha, float layer)
        {
            int m = 1;
            while (m < n - 1 && LdVetS[m] < len) m++;
            for (int j = 0; j <= m; j++)
            {
                var p = LdVetP[j];
                float s = LdVetS[j];
                if (j == m && s > len)
                {
                    float f = (len - LdVetS[m - 1]) / Mathf.Max(1e-4f, s - LdVetS[m - 1]);
                    p = Vector2.Lerp(LdVetP[m - 1], LdVetP[m], f);
                    s = len;
                }
                LdVetQ[j] = p;
                LdVetW[j] = s; // tạm giữ quãng, đổi ra bề ngang bên dưới
            }
            if (m == 1) // dải hai điểm: chèn điểm giữa (viền mờ của HatMang lấy hướng ngoài ở điểm giữa dải, điểm đuôi bề ngang 0 thì sai hướng)
            {
                LdVetQ[2] = LdVetQ[1];
                LdVetW[2] = LdVetW[1];
                LdVetQ[1] = 0.5f * (LdVetQ[0] + LdVetQ[2]);
                LdVetW[1] = 0.5f * (LdVetW[0] + LdVetW[2]);
                m = 2;
            }
            for (int j = 0; j <= m; j++) LdVetW[j] = 0.5f * w * Mathf.Pow(Mathf.Clamp01(1 - LdVetW[j] / Mathf.Max(1e-3f, len)), 0.7f);
            for (int j = 0; j <= m; j++)
            {
                var tg = LdVetQ[Mathf.Min(m, j + 1)] - LdVetQ[Mathf.Max(0, j - 1)];
                float l = tg.magnitude;
                LdVetN[j] = l > 1e-4f ? new Vector2(-tg.y, tg.x) / l : Vector2.up;
            }
            int a0 = mp.Count;
            for (int j = 0; j <= m; j++) mp.Add(LdVetQ[j] + LdVetN[j] * LdVetW[j]);
            int b0 = mp.Count;
            for (int j = 0; j <= m; j++) mp.Add(LdVetQ[j] - LdVetN[j] * LdVetW[j]);
            MRibbon(Back, layer, a0, b0, m + 1, col, alpha);
        }

        // HẠT DỌC ĐƯỜNG LÁ BAY (2026-11-19; 2026-12-01 lấy chỗ, hướng lá từ LdLaTheo): lá nhỏ xoáy quanh đường bay ngay sau tâm lá (lá có sẵn, màu lá
        // của tướng) + sợi gió mảnh chạy ngược, hiện rồi tan; lúc bay đi và lúc bay về (lúc găm đứng yên thì thôi)
        void LaCanhVet(LdLaTheo th, float casterH, float L, float tNem, float tVe0, float tVe)
        {
            float goc = T;
            void ThaVet()
            {
                int i = rng.Next(LdLaN);
                var huong = th.huong[i];
                if (!th.bay[i] || huong.sqrMagnitude < 0.5f) return;
                var nn = new Vector2(-huong.y, huong.x);
                float t = T - goc;
                var p = th.pos[i] - huong * 0.1f * casterH + nn * (Mathf.Sin(t * 42 + i * 1.7f) * 0.05f * casterH); // xoáy quanh đường bay
                if (U(0, 1) < 0.6f)
                    Leaf(p, -huong * U(40, 120) + nn * U(-90, 90), U(0.24f, 0.38f), U(2.4f, 3.8f), 90, 2.4f, U(0, 1) < 0.5f ? Front : Back);
                else
                    SoiGio(p, -huong * U(60, 150), U(0.16f, 0.24f), U(6, 9), U(0, 1) < 0.5f ? Front : Back);
            }
            Every(tNem + 0.01f, L + 0.02f, 110, x => ThaVet());
            Every(tVe0, tVe, 80, x => ThaVet());
        }

        // LÔNG LÁ VẼ SẴN bay cùng đợt (2026-11-19, khung long_la: lông lá nhọn bay sang phải, vệt lá xoáy phía sau): 4 chiếc rời cánh so le
        // 0–0,045 s, tới thân đối thủ đúng nhịp găm của lá rig (L, L + 0,02, L + 0,045, L + 0,09); tới nơi thì lá vụn bật ngược + tia vụn nhỏ (nhịp
        // khựng do ba cú găm chính lo). Chưa nhập khung thì thôi.
        void LongLaBay(Vector2 canh, Vector2 foeBody, float casterH, float tH, float L, float tNem, float dir)
        {
            if (!HasFb("long_la")) return;
            float[] toiLuc = { 0f, 0.045f, 0.02f, 0.09f };
            for (int i = 0; i < 4; i++)
            {
                float tRoi = tNem + 0.015f * i;
                var tu = canh + new Vector2(dir * U(-0.05f, 0.3f) * casterH, U(-0.24f, 0.2f) * casterH);
                var toi = foeBody + new Vector2(-dir * U(0.02f, 0.14f) * tH, U(-0.22f, 0.22f) * tH);
                float bay = Mathf.Max(0.08f, L + toiLuc[i] - tRoi);
                float h = U(0.28f, 0.34f) * casterH;
                At(tRoi, () => FbFly("long_la", tu, toi, h, (toi - tu).magnitude / bay, q =>
                {
                    var hb = Unit(toi - tu);
                    for (int j = 0; j < 3; j++)
                        Leaf(q.pos + U2(-5, 5), Unit(-hb + new Vector2(-hb.y, hb.x) * U(-1.1f, 1.1f)) * U(140, 280) + new Vector2(0, -U(30, 90)), U(0.35f, 0.55f),
                            U(3f, 4.6f), 560, 2f, U(0, 1) < 0.6f ? Front : Back);
                    TiaVunCum(q.pos, -hb, 1f, 2, 360, 3.4f);
                }, Front, 34));
            }
        }

        // MÉP TRÊN phần đang thấy, toạ độ sân (y xuống; máy dài có phần dôi phía trên khung sân nên là số âm): đỉnh màn hình, hoặc đỉnh khung cắt
        // RectMask2D gần nhất nếu thấp hơn (ô xem tướng). Gốc toạ độ sân = góc trên trái của lớp hạt (ảnh hạt neo góc trên trái). Không đọc được: 0.
        static readonly Vector3[] LdMepGoc = new Vector3[4];

        float MepTrenThay()
        {
            var g = groups[Front];
            if (!g) return 0;
            var r = g.rect;
            float San(Vector3 w) => -(g.InverseTransformPoint(w).y - r.yMax) / StageView.K;
            float y = float.NegativeInfinity;
            var cv = g.GetComponentInParent<Canvas>();
            var goc = cv ? cv.rootCanvas : null;
            var cam = goc && goc.renderMode != RenderMode.ScreenSpaceOverlay ? goc.worldCamera : null;
            if (RectTransformUtility.ScreenPointToWorldPointInRectangle(g, new Vector2(Screen.width * 0.5f, Screen.height), cam, out var w0)) y = San(w0);
            var mk = g.GetComponentInParent<RectMask2D>();
            if (mk && mk.enabled)
            {
                mk.rectTransform.GetWorldCorners(LdMepGoc);
                y = Mathf.Max(y, San(LdMepGoc[1])); // góc trên trái
            }
            return float.IsInfinity(y) || float.IsNaN(y) ? 0 : y;
        }

        // ĐÁ VỠ không chớp (chiêu cuối Linh Điểu 2026-12-01: chớp và lửa do HoaNo lo): như ThachNo bỏ chớp toé; tảng con văng nửa trên rồi nảy trên
        // đất, dăm đá rải đều góc, cụm bụi tách dần
        void ThachVo(Vector2 c, Vector2 foeFeet, float tH, float R, float dir)
        {
            for (int i = 0; i < 7; i++)
            {
                float a = (-90 + (i - 3) * 34 + U(-10, 10)) * Mathf.Deg2Rad; // nửa trên, rải đều
                var d = new Vector2(Mathf.Cos(a), Mathf.Sin(a));
                Thach(c + d * U(4, 0.4f * R), new Vector2(d.x * U(200, 420) + dir * 60, d.y * U(260, 520)), U(1.0f, 1.4f), R * U(0.22f, 0.4f), foeFeet.y + U(-10, 18),
                    (i & 1) == 0 ? Front : Back, (i % 3) == 0);
            }
            for (int i = 0; i < 12; i++)
            {
                float a = 6.28f * (i + U(0, 0.8f)) / 12;
                var d = new Vector2(Mathf.Cos(a), Mathf.Sin(a) - 0.35f);
                DaVun(c + d * U(4, 14), d * U(220, 460), U(0.45f, 0.8f), U(3.2f, 5.6f));
            }
            for (int i = 0; i < 3; i++)
                BuiCum(c + U2(-0.5f, 0.5f) * R, U2(-80, 80) + new Vector2(0, -50), U(0.11f, 0.15f) * tH, 0, i < 2 ? Back : Front);
        }

        // khung khói "khoi" (nâu xám, già thì sẫm rồi vỡ mảnh) nhân màu cho vệt khói đuôi thiên thạch: xám than, sẫm hơn khói thường một nấc
        // (người dùng chê vệt "tô đen" ở Hỏa Sơn Long: không xuống tới đen)
        static readonly Color ThachKhoiC = new Color(0.74f, 0.72f, 0.71f, 1);

        // THIÊN THẠCH ĐÁ (chiêu cuối): chim gồng: lá và gió quanh người cuốn lên; ngửa cổ gọi: chớp ở mỏ, một chùm lá bay vút lên trời; lá xoáy tụ ở
        // chỗ đá sắp ló vào; tảng đá phủ rêu RƠI TỪ NGOÀI MÀN HÌNH vào (2026-12-01), chéo xuống đầu đối thủ, kéo đuôi lửa cháy hoá khói (duoi_lua),
        // VỆT KHÓI than ngả xám (cụm khung "khoi" nhả theo quãng, tan dần bay lên) + tro, lá tuột, dăm đá, sợi gió; bóng báo trước lớn dần dưới chân
        // đối thủ; trúng ĐẦU: VỤ NỔ lửa (HoaNo: lửa trúng ở đầu + quả nổ "no" neo chân), đá vỡ thành tảng con nảy trên đất, lá nổ tung, khói nổ cuộn
        // lên, bụi lan hai bên, lá và cánh hoa rơi lả tả. manh: dạng 1 (0,78) nhỏ hơn mọi thứ.
        public float NThachRoi(Vector2 casterFeet, float casterH, Vector2 foeFeet, Vector2 foeBody, float tH, float lead, float manh = 1)
        {
            float L = Mathf.Max(0.8f, lead);
            float tTu = Mathf.Max(0.02f, L - 1.68f), tGoi = Mathf.Max(0.06f, L - 0.86f), tRoi = L - 0.60f;
            float dir = foeFeet.x >= casterFeet.x ? 1 : -1;
            float R = Mathf.Clamp(0.25f * tH, 24, 44) * manh; // bán kính khối chính của tảng đá (cả tảng rộng chừng 2,6 R)
            var dau = foeFeet + new Vector2(0, -0.9f * tH); // đỉnh đầu đối thủ
            var dich = dau + new Vector2(0, -0.5f * R);
            // 2026-12-01 (người dùng thử ở màn thử chiêu: thiên thạch phải RƠI TỪ NGOÀI MÀN HÌNH vào): đá xuất phát TRÊN mép trên phần đang thấy
            // (MepTrenThay: máy dài là mép trên phần dôi phía trên sân, máy 9:16 là mép trên khung sân dưới thanh trên; ô xem tướng là mép khung cắt),
            // cả tảng còn khuất, lệch về phía con ra chiêu, rơi chéo nhanh dần vào đầu đối thủ, cỡ gần đủ ngay (0,75 → 1). Quãng rơi đứng kẹp
            // 140–720 đơn vị sân (máy thấp vẫn đủ đà, khung lạ không vọt quá xa). Bản trước giữ cả đường rơi trong sân: đá hiện NHỎ ở mép trên sân
            // rồi lớn dần như đang ở xa.
            float mep = MepTrenThay();
            float y0 = Mathf.Clamp(mep - 1.7f * R, dich.y - 720, dich.y - 140);
            float roi = dich.y - y0;
            var nguon = new Vector2(dich.x - dir * (0.42f * roi + 30), y0); // chỗ đá xuất phát (khuất trên mép)
            var mo = casterFeet + new Vector2(dir * 0.2f * casterH, -0.95f * casterH); // mỏ lúc ngửa cổ
            float TI = L - tRoi;
            Vector2 Path(float t) => Vector2.Lerp(nguon, dich, Mathf.Pow(Mathf.Clamp01(t / TI), 1.35f));
            float Co(float t) => 0.75f + 0.25f * Mathf.Pow(Mathf.Clamp01(t / TI), 1.5f); // cỡ so với cỡ thật
            var hb = Unit(dich - nguon); // hướng bay
            // chỗ đá vừa ló vào phần đang thấy: lá xoáy tụ ở đó báo trước
            var tren = Vector2.Lerp(nguon, dich, Mathf.Clamp01((mep + 0.16f * tH - nguon.y) / Mathf.Max(1, dich.y - nguon.y)));

            // gồng: lá và sợi gió cuốn lên quanh người, bụi dưới chân. Khung vẽ sẵn (2026-11-19): một cột lốc năng lượng (loc) xoáy sau lưng chim
            // suốt lúc gồng, tắt dần ngay sau lúc ngửa cổ gọi; lá và sợi gió cuốn giữ lại nhưng thưa hơn; bụi là cụm khói nhuộm đất bay lên
            bool loc = HasFb("loc"), kh = HasFb("khoi");
            At(tTu, () => Ripple(casterFeet + new Vector2(0, 2), 0.12f * casterH, 0.6f * casterH, 0.45f));
            if (loc && tGoi - tTu > 0.15f) At(tTu, () => MocLocFb(casterFeet + new Vector2(0, -2), 1.15f * casterH, tGoi - tTu + 0.1f));
            Every(tTu, tGoi, x => loc ? 14 + 16 * x : 26 + 30 * x, x =>
            {
                float a = U(0, 6.28f);
                var at = casterFeet + new Vector2(Mathf.Cos(a) * U(0.25f, 0.6f) * casterH, -U(0, 0.25f) * casterH);
                if (U(0, 1) < 0.4f) SoiGio(at, new Vector2(-Mathf.Sin(a) * 60, -U(260, 420)), U(0.3f, 0.45f), U(7, 11), Mathf.Sin(a) < 0 ? Back : Front);
                else Leaf(at, new Vector2(-Mathf.Sin(a) * 90, -U(200, 360)), U(0.4f, 0.6f), U(4, 6.5f), -60, 1.2f, Mathf.Sin(a) < 0 ? Back : Front);
            });
            Every(tTu, tGoi, kh ? 3 : 8, x =>
            {
                var at = casterFeet + new Vector2(U(-0.45f, 0.45f) * casterH, U(-4, 2));
                if (kh) MocKhoiFb(at, U(0.07f, 0.09f) * casterH, new Vector2(U(-30, 30), -U(50, 100)), Back, 2.5f, 1.15f, 0.85f);
                else Bui(at, new Vector2(U(-40, 40), -U(60, 140)), 0, 3, 9, Back);
            });
            // gọi: chớp ở mỏ, chùm lá vút lên trời
            At(tGoi, () =>
            {
                Shake?.Invoke(0.25f);
                BurstFlash(mo, 0.36f * casterH, Back);
                RingN(mo, 0.3f, 0.06f * casterH, 0.42f * casterH, W[3], 1, Front, 32);
                for (int i = 0; i < 12; i++)
                    Leaf(mo + U2(-10, 10), new Vector2(dir * U(40, 200) + U(-60, 60), -U(620, 980)), U(0.4f, 0.6f), U(4, 6.5f), 0, 0.4f, i < 6 ? Back : Front);
                WExtra(mo, 3, 220);
            });
            // trên trời phía đối thủ: lá xoáy tụ về chỗ đá sắp ló vào (ngay dưới mép trên phần đang thấy)
            if (tRoi - tGoi > 0.08f)
                Every(tGoi + 0.05f, tRoi + 0.12f, 44, x =>
                {
                    float a = U(0, 6.28f);
                    var q = Leaf(tren + new Vector2(Mathf.Cos(a), Mathf.Sin(a) * 0.6f) * U(40, 80), Vector2.zero, U(0.22f, 0.3f), U(3, 4.5f), 0, 0, Back);
                    q.vel = (tren - q.pos) / q.life + new Vector2(-Mathf.Sin(a), Mathf.Cos(a)) * 160;
                });
            // bóng báo trước dưới chân đối thủ
            At(tRoi, () =>
            {
                var bong = new P { pos = foeFeet + new Vector2(0, 2), life = TI, group = Floor, sz = R };
                bong.draw = (q, k, buf) => Put(buf, Floor, 1, S("ell"), C(52, 62, 48), q.pos, 1.5f * q.sz * (0.3f + 0.7f * k), 3, 0, 0.16f + 0.3f * k);
                Add(bong);
                // tảng đá
                float t0 = T;
                var da = new P { pos = nguon, life = TI, seed = rng.Next(4), sz = R, group = Front, crust = true, stops = W, spin = -dir * 150, ph = 44 };
                da.upd = (q, dt, s) =>
                {
                    q.pos = Path(s.T - t0);
                    q.vel = Vector2.zero;
                };
                da.draw = (q, k, buf) =>
                {
                    float co = Co(k * TI);
                    q.sz = R * co;
                    DrawThach(q, 0, buf); // k = 0: tảng chính không thu nhỏ theo tuổi
                    // ba chiếc lá dính trên rêu, ngả về sau theo gió
                    for (int j = 0; j < 3; j++)
                    {
                        float rad = -(q.ang + j * 46 - 46) * Mathf.Deg2Rad;
                        var lp = q.pos + new Vector2(Mathf.Sin(rad), -Mathf.Cos(rad)) * q.sz * 1.15f - hb * q.sz * 0.3f;
                        float la = VelAng(-hb) + Mathf.Sin(k * 40 + j * 2) * 14;
                        float ls = Mathf.Max(6, q.sz * 0.7f);
                        Put(buf, q.group, 43.2f, LeafS(j, true), Ink, lp, ls + 3.5f, 0.6f, la);
                        Put(buf, q.group, 43.5f, LeafS(j, false), q.stops[j == 1 ? 2 : 1], lp, ls, 0.56f, la);
                    }
                };
                Add(da);
                bool Con() => !da.dead && da.age < da.life;
                Vector2 Duoi() => da.pos - hb * R * Co(da.age) * 0.7f; // sau lưng tảng đá (theo đường rơi)
                // ĐUÔI LỬA cháy hoá khói ngay sau tảng (khung "duoi_lua" như thiên thạch / cầu lửa của bộ Hỏa), sau tướng
                DuoiLua(Duoi, Con, 0.55f * R, Back, 26, 1.5f, 0.8f);
                // VỆT KHÓI theo đường rơi (người dùng 2026-12-01; khói than ngả xám, có tro, tan dần bay lên, không vụt tắt): cụm khung "khoi" nhả theo
                // QUÃNG (HoaKhoiDuoi: cụm chồng 2/3 nên liền dù đá rơi nhanh dần), to 1,8 R, sống ~1 s, trôi lên chậm, sau tướng, dưới đuôi lửa (gần đầu
                // đối thủ thì khuất sau đầu nó). Chưa nhập khung khói: cụm khói hạt than → xám. Tro: mảnh than / xám bay ngược rồi lượn rơi
                if (HoaKhoiDuoi(Duoi, Con, null, 1.8f * R, ThachKhoiC, 0.75f, 0.38f, 1.0f, Back, 24) == null)
                    Every(0.02f, TI, 40, x => Smoke(Duoi() + U2(-0.3f, 0.3f) * R, -hb * U(30, 80) + new Vector2(0, -U(30, 60)), U(0.8f, 1.1f), 0.3f * R, 0.75f * R, Back));
                Every(0.03f, TI, 16, x => Ash(Duoi() + U2(-0.6f, 0.6f) * R, -hb * U(30, 90) + new Vector2(U(-30, 30), -U(40, 90)), Back));
                // lá tuột, dăm đá, sợi gió (thưa hơn bản 2026-11-19: khói đã dày)
                Every(0.04f, TI, 16, x =>
                {
                    float co = Co(T - t0);
                    Leaf(Path(T - t0) + U2(-0.8f, 0.8f) * R * co, -hb * U(60, 200) + U2(-110, 110), U(0.4f, 0.65f), U(4, 7) * (0.4f + 0.6f * co), 200, 1.2f, Back);
                });
                Every(0.04f, TI, 10, x =>
                {
                    float co = Co(T - t0);
                    DaVun(Path(T - t0) + U2(-0.7f, 0.7f) * R * co, -hb * U(40, 160) + U2(-130, 130), U(0.35f, 0.55f), U(2.6f, 4.2f) * (0.4f + 0.6f * co), Back);
                });
                Every(0.02f, TI, 18, x =>
                {
                    float co = Co(T - t0);
                    SoiGio(Path(T - t0) - hb * R * co + U2(-0.9f, 0.9f) * R * co, -hb * U(220, 380), U(0.2f, 0.3f), U(8, 13) * (0.4f + 0.6f * co), Back);
                });
            });
            // trúng đầu: VỤ NỔ (người dùng 2026-12-01: "có vụ nổ lúc chạm"): nổ lửa khung vẽ sẵn của bộ Hỏa (HoaNo → "trung_lua" ở đầu + quả nổ "no" neo
            // chân, trước tướng, dời 0,15 thân về phía con ra chiêu; dạng 2 cao ~1,5 thân, dạng 1 ~1,3 thân), tảng đá vỡ văng nảy, lá nổ tung, vòng sáng
            At(L, () =>
            {
                Shake?.Invoke(1f);
                HoaNo(dau + new Vector2(0, 0.06f * tH), 1.25f * manh, tH, foeFeet, Front, hb.x >= 0 ? 1 : -1);
                ThachVo(dau, foeFeet, tH, R, dir);
                LaNo(dau + new Vector2(0, 0.1f * tH), foeFeet, tH, 1.3f * manh);
                WExtra(dau, 9, 360);
                RingN(dau + new Vector2(0, 0.15f * tH), 0.3f, 0.14f * tH, 0.7f * tH * manh, W[3], 1, Front, 32);
            });
            // sóng dội xuống đất: vòng bụi, bụi lan hai bên (bỏ chớp nước ở thân: chớp đã có trong vụ nổ)
            At(L + 0.07f, () =>
            {
                Ripple(foeFeet + new Vector2(0, 2), 0.2f * tH, 1.1f * tH, 0.5f, BuiC2);
                if (HasFb("khoi")) // khung vẽ sẵn (2026-11-19): bốn cụm khói nhuộm đất lan hai bên (cụm ngoài to, trôi xa) thay mười bốn đốm bụi
                    for (int i = 0; i < 4; i++)
                    {
                        float sd = (i & 1) == 0 ? 1 : -1, xa = i < 2 ? 1 : 0.55f;
                        MocKhoiFb(foeFeet + new Vector2(sd * U(0.2f, 0.32f) * tH * xa, U(-4, 3)), U(0.13f, 0.16f) * tH * (0.8f + 0.2f * xa), new Vector2(sd * U(160, 300) * xa, -U(10, 40)),
                            Back, U(3.5f, 5f));
                    }
                else
                    for (int i = 0; i < 14; i++)
                    {
                        float sd = (i & 1) == 0 ? 1 : -1;
                        Bui(foeFeet + new Vector2(sd * U(8, 0.3f * tH), U(-6, 3)), new Vector2(sd * U(140, 380), -U(10, 70)), U(0.55f, 0.9f), 5, U(12, 20), Back);
                    }
            });
            // khói nổ cuộn lên sau một nhịp quanh chỗ nổ (sau tướng, tách cụm, bay lên, tan dần) + tro
            At(L + 0.2f, () =>
            {
                int n = manh >= 1 ? 5 : 4;
                for (int i = 0; i < n; i++)
                {
                    float a = i / (float)n * 6.28f + U(-0.4f, 0.4f);
                    var o = new Vector2(Mathf.Cos(a), 0.5f * Mathf.Sin(a));
                    HoaKhoi(foeFeet + o * 0.35f * tH + new Vector2(0, -0.5f * tH), U(0.16f, 0.22f) * tH * manh, Back, o * U(30, 60) + new Vector2(0, -U(60, 100)),
                        U(1.1f, 1.4f), true);
                }
                for (int i = 0; i < 10; i++) Ash(dau + U2(-40, 40), new Vector2(U(-80, 80), -U(80, 160)));
            });
            // lá và cánh hoa rơi lả tả sau cú nổ
            Every(L + 0.06f, L + 0.6f, 30, x =>
                Leaf(dau + new Vector2(U(-0.6f, 0.6f) * tH, -U(-0.1f, 0.5f) * tH), new Vector2(U(-50, 50), U(20, 90)), U(0.55f, 0.85f), U(4, 6.5f), 240, 1.2f,
                    U(0, 1) < 0.5f ? Back : Front));
            Every(L + 0.1f, L + 0.5f, 6, x => WExtra(dau + new Vector2(U(-0.4f, 0.4f) * tH, U(-0.1f, 0.3f) * tH), 1, 120));
            return L;
        }
    }
}

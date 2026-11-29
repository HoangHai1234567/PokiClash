// Bộ TIỂU QUỶ LAVA (suất su_tu_lua, tướng khởi đầu đảo Hỏa; rig quy_lava_1 / quy_lava_2). Đợt "5 tướng khởi đầu đẹp hơn" (2026-11-29,
// GD_Claude/38): người dùng "chiêu cuối nhìn chưa đủ mạnh, chiêu mana nên cho nó tụ 1 quả cầu to hơn lâu hơn rồi bắn".
// Đi đường "n_" (StageView.PreFx → PlayNuoc, phát từ đầu clip, biết `lead` = giờ tới khung trúng của clip).
// - n_lava_cau / n_lava_cau1 (chiêu mana): chĩa giáo (clip cast giữ thế chĩa từ 0,34 s), cầu lửa tụ ở mũi giáo (muzzle = xương `mieng`)
//   khoảng 1 s, lớn gấp đôi cầu lửa thường, lửa trên tóc bị hút vào cầu, dung nham nhỏ giọt; đầy thì toé tia; khung trúng của clip (dạng 1
//   1,30 s, dạng 2 1,40 s) là lúc rút giáo đâm tới: nhả, quả cầu lao tới đối thủ kéo đuôi lửa + khói, nổ lớn. Trước 2026-11-29: "tia_mat"
//   (tia lửa năng lượng, trùng chiêu mana của Hỏa Nhãn).
// - n_lava_nui / n_lava_nui1 (chiêu cuối từ 2026-11-29 tối, pose "Giáo Núi Lửa" người dùng chọn): xem NLavaNui. NLavaGiang dưới đây giờ là
//   pha núi lửa trào ở đối thủ cuối chiêu đó.
// - n_lava_giang / n_lava_giang1 (chiêu cuối cũ, phát ĐÚNG lúc mũi giáo cắm xuống, NuocAtHit): chớp, hố nứt, hai vòng cung, đá văng, cột dung nham
//   lớn trào ngay chỗ cắm; rồi hai cột phụ hai bên đối thủ, đạn dung nham bay vồng rơi quanh, nổ kết. Trước 2026-11-29: "phun_nham" (một cột
//   dung nham trào 0,42 s SAU lúc chạm nên cú cắm giáo không có lực).
using System;
using System.Collections.Generic;
using UnityEngine;

namespace PokiClash
{
    public sealed partial class HatLua
    {
        // giây từ lúc chĩa giáo xong tới lúc nhả, theo clip cast đã sửa (2026-11-29): dạng 1 chĩa 0,34 → nhả 1,30; dạng 2 chĩa 0,41 → nhả 1,40
        const float LavaTu1 = 0.94f, LavaTu2 = 0.97f;

        // CẦU LỬA MŨI GIÁO (chiêu mana). Trả giây tới lúc cầu chạm đối thủ.
        public float NLavaCau(Vector2 casterFeet, float casterH, Vector2 mouth, Vector2 foeFeet, Vector2 foeBody, float tH, float lead, int dang = 2)
        {
            bool non = dang == 1;
            float L = Mathf.Max(0.5f, lead);
            float dir = foeFeet.x >= casterFeet.x ? 1 : -1;
            float t0 = Mathf.Max(0.02f, L - (non ? LavaTu1 : LavaTu2)), goc = T;
            // bán kính cầu (đơn vị sân): ~nửa chiều cao người bắn, gần gấp rưỡi cầu lửa thường (R 19); lần quay đầu 0,3 casterH ra 22 (chạm sàn kẹp),
            // chỉ nhỉnh hơn cầu thường
            float R = Mathf.Clamp((non ? 0.46f : 0.5f) * casterH, non ? 24 : 30, 56);
            var tam = mouth + new Vector2(dir * 0.45f * R, -0.1f * R);
            var pc = Pal[Th.pal];
            float chieu = -dir;

            // tụ: cầu lớn dần, vệt xoắn hút vào, hai vòng co, nén rồi chớp lúc nhả (HoaTuCau); mật độ vệt cao hơn cầu thường vì tụ lâu
            var rt = HoaTuCau(t => tam, R, t0, L, true, 1.5f, null, dir);
            // lửa trên tóc bị hút vào cầu: vệt từ chỏm lửa trên đầu bay vòng xuống mũi giáo
            var toc = casterFeet + new Vector2(-dir * 0.12f, -0.92f) * casterH;
            Every(t0 + 0.1f, L - 0.08f, x => 6 + 12 * x, x =>
                HoaHut(t => tam, rt, toc + U2(-0.18f, 0.18f) * casterH, U(0.32f, 0.44f), U(0, 1) < 0.5f ? pc[1] : pc[2], chieu, goc + L + 0.02f));
            // dung nham nhỏ giọt từ đáy cầu, rơi xuống đất
            Every(t0 + 0.3f, L - 0.05f, 6, x =>
            {
                float r = rt(T);
                LavaDrop(tam + new Vector2(U(-0.5f, 0.5f) * r, 0.75f * r), new Vector2(U(-20, 20), U(10, 60)), U(2.4f, 3.6f), casterFeet.y + U(-4, 6));
            });
            // tàn lửa lách tách quanh cầu, dày dần
            Every(t0 + 0.2f, L, x => 4 + 10 * x, x =>
            {
                float a = U(0, 6.28f);
                var o = new Vector2(Mathf.Cos(a), Mathf.Sin(a));
                HoaTan(tam + o * rt(T) * 1.05f, new Vector2(o.x, o.y - 0.5f) * U(40, 110), U(0.25f, 0.4f), 2);
            });
            // nửa chặng: rung nhẹ; đầy (0,16 s trước khi nhả): toé tia, rung
            At(t0 + 0.5f * (L - t0), () => Shake?.Invoke(0.08f));
            At(Mathf.Max(t0 + 0.2f, L - 0.16f), () =>
            {
                Shake?.Invoke(0.16f);
                for (int j = 0; j < 7; j++)
                {
                    float a = 6.28f * (j + U(0, 0.7f)) / 7;
                    var o = new Vector2(Mathf.Cos(a), Mathf.Sin(a));
                    Spark(tam + o * R, o, U(220, 380), 0, 6, 120);
                }
            });

            // nhả: cú đâm giáo của clip; tia văng ngược, bụi dưới chân trượt lùi, cầu lao tới theo đường vồng nhẹ
            var tgt = foeBody + new Vector2(-dir * 0.06f * tH, 0);
            float bay = Mathf.Clamp((tgt - tam).magnitude / 1500f, 0.26f, 0.42f);
            var d0 = Unit(tgt - tam);
            Vector2 Bay(float t)
            {
                float x = Mathf.Clamp01((t - goc - L) / bay);
                return tam + (tgt - tam) * (x * (0.45f + 0.55f * x)) + new Vector2(0, -0.1f * casterH) * Mathf.Sin(Mathf.PI * x);
            }
            At(L, () =>
            {
                Shake?.Invoke(0.32f);
                for (int j = 0; j < 7; j++) Spark(tam, -d0 + U2(-0.8f, 0.8f), U(220, 400), 0, 6);
                for (int i = 0; i < 6; i++)
                    BuiTro(casterFeet + new Vector2(dir * U(-0.1f, 0.35f) * casterH, U(-5, 2)), new Vector2(-dir * U(80, 200), -U(10, 50)), U(0.35f, 0.6f), 4,
                        U(8, 12), Back);
                Func<float, float> rb = t => R * (1 - 0.15f * Mathf.Clamp01((t - goc - L) / bay)) * (1 + 0.05f * Mathf.Sin(t * 40));
                if (HoaFbCau(Bay, rb, bay + 0.01f, Front, true, 0, KhoiCo(R, tH), KhoiSam, 1.1f) == null) HoaCau(Bay, rb, bay + 0.01f);
            });
            HoaDuoiKhoi(t => Bay(t) - d0 * R, L + 0.03f, L + bay, 13, 17);
            Every(L, L + bay, 16, x => Spark(Bay(T), -d0 + U2(-0.6f, 0.6f), U(160, 300), 0, 6));

            // chạm: nổ lớn, dung nham văng rơi xuống đất, nổ phụ (dạng 2 thêm một nổ và hố cháy), khói cụm, tro
            float tNo = L + bay;
            At(tNo, () =>
            {
                NuocPulse?.Invoke(1f);
                HoaCauNo(tgt, foeFeet, tH, dir, non ? 1.5f : 1.8f);
                for (int j = 0; j < (non ? 5 : 8); j++)
                    LavaDrop(tgt + U2(-8, 8), new Vector2(U(-260, 260), -U(220, 400)), U(3.5f, 5.5f), foeFeet.y + U(-6, 10), U(0, 1) < 0.5f ? Back : Front);
            });
            At(tNo + 0.12f, () =>
            {
                Shake?.Invoke(0.3f);
                HoaNo(tgt + new Vector2(dir * U(6, 22), U(-28, 4)), non ? 0.7f : 0.9f, tH, null, Front, dir);
            });
            if (!non)
                At(tNo + 0.24f, () =>
                {
                    HoaNo(tgt + new Vector2(-dir * U(4, 20), U(-12, 14)), 0.55f, tH, null, Front, -dir);
                    HoaVetChay(foeFeet + new Vector2(0, 2), 0.8f * tH);
                });
            At(tNo + 0.36f, () =>
            {
                for (int i = 0; i < 3; i++)
                    HoaKhoi(foeBody + new Vector2(U(-0.3f, 0.3f) * tH, -U(0.15f, 0.5f) * tH), U(0.14f, 0.19f) * tH, Back, null, 0, true, 0.5f);
                for (int i = 0; i < 4; i++) Ash(foeBody + U2(-30, 30));
            });
            return tNo;
        }

        // GIÁO NHAM GIÁNG THẾ (chiêu cuối): phát đúng lúc mũi giáo cắm xuống. sc: dạng 1 0,85, dạng 2 1. Không trả giờ (chiêu "lúc chạm").
        public float NLavaGiang(Vector2 casterFeet, Vector2 foeFeet, Vector2 foeBody, float tH, float sc = 1)
        {
            float dir = foeFeet.x >= casterFeet.x ? 1 : -1;
            float gy = foeFeet.y;
            var cam = foeFeet + new Vector2(-dir * 0.12f * tH, 2); // chỗ mũi giáo cắm: sát chân, lệch về phía người ra chiêu

            // CẮM: chớp, hố nứt, hai vòng cung dẹt nối nhau, vệt cháy, đá và dung nham bắn lên, cột dung nham lớn trào ngay chỗ cắm
            Shake?.Invoke(0.75f * sc);
            FlashScreen?.Invoke(new Color(1, 0.86f, 0.62f, 0.22f));
            HoaChop(cam + new Vector2(0, -0.12f * tH), 0.5f * tH * sc, 0.1f);
            Crater(cam + new Vector2(0, 4), 34 * sc, 2.2f, tH);
            HoaCung(cam, 0.12f * tH, 1.3f * tH * sc, 0.5f, Th.ring);
            At(0.08f, () => HoaCung(cam, 0.1f * tH, 0.9f * tH * sc, 0.42f, Th.ring2));
            HoaVetChay(cam, 1.1f * tH * sc);
            Extra(cam + new Vector2(0, -20), 5, 420);
            for (int i = 0; i < 6; i++)
            {
                float a = (-90 + U(-60, 60)) * Mathf.Deg2Rad;
                Rock(cam + new Vector2(0, -6), new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * U(380, 700), gy + U(-14, 22));
            }
            for (int i = 0; i < 10; i++)
            {
                float a = (-90 + U(-40, 40)) * Mathf.Deg2Rad;
                LavaDrop(cam + new Vector2(U(-0.15f, 0.15f) * tH, -4), new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * U(320, 560), U(5, 8), gy + U(-10, 18),
                    U(0, 1) < 0.35f ? Front : Back);
            }
            bool fb = HasFb("nham");
            if (fb) Fb("nham", foeFeet + new Vector2(-dir * NoLech * tH, 3), 1.75f * tH * sc, NoNhom, 28, 1.25f, 0, U(0, 1) < 0.5f, null, 1, -1, 2);
            else Every(0, 0.4f, 50, x =>
            {
                var q = Flame(cam + new Vector2(U(-0.14f, 0.14f) * tH, -2), new Vector2(U(-60, 60), -U(640, 880) * (1 - 0.4f * x)), U(0.6f, 0.72f), 12, 20,
                    "krn", "nham", Back, 0.6f, 1500, 1.5f, 0, 0);
                q.stretchK = 700;
            });

            // HAI CỘT PHỤ hai bên đối thủ (sau lưng, lệch xa), mỗi cột một nhịp trúng
            for (int k = 0; k < 2; k++)
            {
                int kk = k;
                At(0.22f + 0.18f * k, () =>
                {
                    float s = kk == 0 ? -1 : 1;
                    var p = foeFeet + new Vector2(s * 0.6f * tH, -4);
                    Shake?.Invoke(0.35f * sc);
                    HoaTrung?.Invoke(foeBody, 0.45f);
                    Crater(p + new Vector2(0, 4), 22 * sc, 1.8f, tH);
                    if (fb) Fb("nham", p, 1.2f * tH * sc, Back, 26, 1.3f, 0, s > 0, null, 1, -1, 2);
                    HoaChop(p + new Vector2(0, -0.08f * tH), 0.28f * tH * sc, 0.08f);
                    for (int i = 0; i < 4; i++)
                    {
                        float a = (-90 + s * U(5, 45)) * Mathf.Deg2Rad;
                        LavaDrop(p, new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * U(280, 460), U(4, 6.5f), gy + U(-10, 14), Back);
                    }
                    Rock(p + new Vector2(0, -6), new Vector2(s * U(80, 220), -U(380, 560)), gy + U(-10, 18));
                });
            }

            // ĐẠN DUNG NHAM: phóng từ đỉnh cột giữa, bay vồng, rơi quanh đối thủ nổ nhỏ (vài quả kéo khói)
            int nb = sc < 0.95f ? 4 : 6;
            for (int i = 0; i < nb; i++)
            {
                int ii = i;
                At(0.16f + 0.09f * i, () =>
                {
                    var tu = foeFeet + new Vector2(U(-0.1f, 0.1f) * tH, -U(0.9f, 1.2f) * tH * sc);
                    float s = (ii & 1) == 0 ? -1 : 1;
                    var toi = foeFeet + new Vector2(s * U(0.45f, 1.25f) * tH, U(-10, 14));
                    float cao = U(0.35f, 0.6f) * tH, life = U(0.42f, 0.58f), t1 = T;
                    Vector2 Duong(float t)
                    {
                        float x = Mathf.Clamp01((t - t1) / life);
                        return Vector2.Lerp(tu, toi, x) + new Vector2(0, -cao * 4 * x * (1 - x));
                    }
                    float r = U(8, 12) * sc;
                    if (HoaFbCau(Duong, _ => r, life, ii % 3 == 0 ? Front : Back, true, 0, ii % 2 == 0 ? KhoiCo(r, tH) * 0.7f : 0) == null)
                        HoaCau(Duong, _ => r, life);
                    At(life, () =>
                    {
                        HoaNo(toi + new Vector2(0, -6), 0.32f * sc, tH, toi, ii % 3 == 0 ? Front : Back, s);
                        for (int j = 0; j < 3; j++) LavaDrop(toi, new Vector2(U(-120, 120), -U(120, 240)), U(2.5f, 4), toi.y + U(-4, 6), Back);
                    });
                });
            }

            // NỔ KẾT ở thân đối thủ
            At(0.66f, () =>
            {
                Shake?.Invoke(0.55f * sc);
                HoaTrung?.Invoke(foeBody, 0.7f);
                HoaNo(foeBody + new Vector2(-dir * 0.1f * tH, 0.1f * tH), 0.9f * sc, tH, foeFeet, Front, -dir);
                if (sc >= 0.95f) FlashScreen?.Invoke(new Color(1, 0.86f, 0.62f, 0.14f));
                for (int i = 0; i < 4; i++) Ash(foeBody + U2(-30, 30));
            });
            // khói cụm bay lên, tro
            Every(0.3f, 1.5f, 4, x => HoaKhoi(foeFeet + new Vector2(U(-0.55f, 0.55f) * tH, -U(0.3f, 0.9f) * tH), U(0.14f, 0.2f) * tH, Back,
                new Vector2(U(-20, 20), -U(50, 90)), U(1.0f, 1.4f)));
            return 0;
        }

        // GIÁO NÚI LỬA (chiêu cuối từ 2026-11-29 tối; người dùng chọn pose "H1" sau khi chê "chiêu cuối của tướng kim và hỏa chưa đủ epic").
        // Clip skill mới (AtomSpine, ĐỨNG TẠI CHỖ, rig khai stay): cắm khiên 0,22 s, giơ giáo dựng thẳng cạnh đầu 0,55, giữ tụ, nhấc thêm lấy đà
        // 1,30, chém bổ qua đỉnh đầu chạm đất 1,42, giữ, về 2,25; giờ trúng game 1,62. Lớp hạt: dung nham từ đất leo lên giáo; NGỌN GIÁO DUNG NHAM
        // KHỔNG LỒ (lõi "kim_lua" + bọc "lua_lap") mọc từ tay cầm dài ~2 thân (dạng 1 ~1,5), nhỏ giọt, tàn lửa; vung theo cú chém (bóng nhoè), đập
        // đất trước mặt toé dung nham; ĐƯỜNG NỨT dung nham phun nối tiếp chạy tới chân đối thủ, tới nơi đúng giờ trúng thì núi lửa trào
        // (NLavaGiang). Trước: n_lava_giang (clip lao tới cắm giáo).
        // Tay cầm (x, y theo rig dạng 2, đơn vị rig, y lên; dạng 1 thấp hơn 76) và góc lưỡi (độ, ngược kim, 0 = phía trước) theo giây clip skill.
        // Từ lúc vung lưỡi nhắm dần vào CHỖ ĐẬP trên đường nối hai con (lần quay đầu đặt chỗ đập theo mặt đất ngang chân mình: sân nhìn chéo nên
        // chỗ đập rơi thẳng dưới đối thủ, vệt nứt dựng đứng như cái thang)
        static readonly float[] NuiT = { 0.55f, 1.30f, 1.33f, 1.36f, 1.42f, 1.60f };
        static readonly Vector3[] NuiK =
        {
            new Vector3(-174, 238, 98), new Vector3(-188, 235, 100), new Vector3(-102, 290, 40), new Vector3(-21, 246, 0),
            new Vector3(-11, 177, -15), new Vector3(-14, 185, -15),
        };

        public float NLavaNui(Vector2 casterFeet, float casterH, Vector2 foeFeet, Vector2 foeBody, float tH, float lead, int dang = 2)
        {
            bool non = dang == 1;
            float L = Mathf.Max(1.0f, lead);
            float Ts = L - 0.2f;                 // lưỡi đập đất (clip 1,42 khi trúng 1,62)
            float sh = Ts - 1.42f;               // giờ trúng khác thì dời cả bảng
            float dir = foeFeet.x >= casterFeet.x ? 1 : -1;
            float kr = casterH / (non ? 285.16f : 344.46f), dy = non ? -76 : 0;
            float goc = T, gy = casterFeet.y;
            float dai0 = (non ? 1.5f : 2.0f) * casterH;
            var pc = Pal[Th.pal];

            Vector2 Grip(float tc, out float ang)   // tc: giây của clip skill
            {
                int i = 0;
                while (i < NuiT.Length - 2 && tc > NuiT[i + 1]) i++;
                float u = Mathf.Clamp01((tc - NuiT[i]) / (NuiT[i + 1] - NuiT[i]));
                var v = Vector3.Lerp(NuiK[i], NuiK[i + 1], u);
                ang = v.z;
                return casterFeet + new Vector2(dir * v.x * kr, -(v.y + dy) * kr);
            }
            Vector2 Huong(float ang) => new Vector2(dir * Mathf.Cos(ang * Mathf.Deg2Rad), -Mathf.Sin(ang * Mathf.Deg2Rad)); // sân: y xuống
            float Dai(Vector2 g, Vector2 u, float lon)
            {
                float d = dai0 * lon;
                if (u.y < -0.05f) d = Mathf.Min(d, (g.y - 22) / -u.y);      // không vượt mép trên sân
                if (u.y > 0.05f) d = Mathf.Min(d, (gy + 4 - g.y) / u.y);    // không cắm xuống dưới mặt đất
                return Mathf.Max(0.25f * casterH, d);
            }
            var artK = FbArt("kim_lua");
            var artL = FbArt("lua_lap");
            FbDef dK = artK != null ? Fbs["kim_lua"] : null, dL = artL != null ? Fbs["lua_lap"] : null;
            // vẽ lưỡi: gốc ở tay cầm g, hướng u, dài d. Bọc lửa "lua_lap" (khung đứng, ngọn lên) xoay theo lưỡi, ép ngang; lõi "kim_lua" (mũi +x)
            void VeLuoi(List<Item> buf, Vector2 g, Vector2 u, float d, float fr, float a, float lay)
            {
                bool fl = u.x < 0;
                float angUi = fl ? Mathf.Atan2(u.y, -u.x) * Mathf.Rad2Deg : Mathf.Atan2(-u.y, u.x) * Mathf.Rad2Deg;
                if (artL != null) DrawFb(buf, artL, dL, fr * dL.fps, g, d * 1.05f, Front, lay - 0.5f, fl ? angUi + 90 : angUi - 90, fl, Color.white, 0.9f * a, 0.42f);
                if (artK != null) DrawFb(buf, artK, dK, fr * dK.fps, g + u * (0.691f * d), d * 54f / 298f, Front, lay, angUi, fl, Color.white, a);
            }
            // CHỖ ĐẬP: trên đường nối chân hai con (sân nhìn chéo: đối thủ xa hơn, cao hơn trên màn), cách người ra chiêu ~tầm lưỡi
            float quang = Mathf.Max(1, (foeFeet - casterFeet).magnitude);
            var cham = Vector2.Lerp(casterFeet, foeFeet, Mathf.Clamp((non ? 1.1f : 1.5f) * casterH / quang, 0.25f, 0.6f)) + new Vector2(0, 2);
            // lưỡi tại giây clip tc: theo tay cầm; từ lúc vung (1,33) nhắm dần vào chỗ đập, mũi chạm đúng chỗ đập lúc đập
            void Luoi(float tc, float lon, out Vector2 g, out Vector2 u, out float d)
            {
                g = Grip(tc, out float an);
                u = Huong(an);
                d = Dai(g, u, lon);
                float b = Mathf.Clamp01((tc - 1.33f) / 0.09f);
                if (b <= 0) return;
                var w = cham - g;
                float dw = Mathf.Max(1, w.magnitude);
                u = Vector2.Lerp(u, w / dw, b).normalized;
                d = Mathf.Lerp(d, dw * lon, b);
            }
            Vector2 Giua(float tAbs)
            {
                var g = Grip(tAbs - goc - sh, out float an);
                var u = Huong(an);
                return g + u * (0.3f * Dai(g, u, 1));
            }

            // CẮM KHIÊN: bụi, đá vụn
            At(0.22f + sh, () =>
            {
                Shake?.Invoke(0.14f);
                var k0 = casterFeet + new Vector2(dir * 0.4f * casterH, 2);
                for (int i = 0; i < 5; i++)
                    BuiTro(k0 + new Vector2(U(-12, 12), U(-3, 2)), new Vector2(U(-90, 90), -U(10, 50)), U(0.35f, 0.55f), 4, U(8, 12), Back);
                Rock(k0 + new Vector2(0, -6), new Vector2(dir * U(40, 120), -U(160, 260)), gy + U(-4, 8));
            });
            // DUNG NHAM LEO LÊN GIÁO: vệt từ đất quanh chân xoắn vào lưỡi, dày dần
            Every(0.3f + sh, Ts - 0.1f, x => 8 + 14 * x, x =>
                HoaHut(Giua, _ => 0.08f * casterH, casterFeet + new Vector2(U(-0.7f, 0.7f) * casterH, U(-4, 4)), U(0.34f, 0.46f),
                    U(0, 1) < 0.5f ? pc[1] : pc[2], -dir, goc + Ts));
            // NGỌN GIÁO KHỔNG LỒ: mọc 0,5 s, phập phồng, theo tay cầm; đập đất xong co lại, tắt dần
            float tA = 0.45f + sh;
            if (artK != null || artL != null)
                At(tA, () =>
                {
                    var pb = new P { pos = casterFeet, group = Front, life = Ts - tA + 0.24f };
                    pb.draw = (q, kk, buf) =>
                    {
                        float tc = tA + q.age - sh;
                        float lon = EaseOut(Mathf.Clamp01(q.age / 0.5f)) * (1 + 0.04f * Mathf.Sin(q.age * 31));
                        float a = 1, sau = q.age - (Ts - tA);
                        if (sau > 0)
                        {
                            a = 1 - sau / 0.24f;
                            lon *= 1 - 0.3f * sau / 0.24f;
                        }
                        Luoi(tc, lon, out var g, out var u, out float d);
                        VeLuoi(buf, g, u, d, q.age, a, 37);
                    };
                    Add(pb);
                });
            // nhỏ giọt + tàn lửa dọc lưỡi trong lúc giữ
            Every(0.7f + sh, Ts - 0.05f, 7, x =>
            {
                var g = Grip(T - goc - sh, out float an);
                var u = Huong(an);
                LavaDrop(g + u * (U(0.25f, 0.95f) * Dai(g, u, 1)), new Vector2(U(-30, 30), U(0, 50)), U(2.6f, 4f), gy + U(-4, 8));
            });
            Every(0.6f + sh, Ts, x => 8 + 10 * x, x =>
            {
                var g = Grip(T - goc - sh, out float an);
                var u = Huong(an);
                HoaTan(g + u * (U(0.2f, 1f) * Dai(g, u, 1)), new Vector2(U(-50, 50), -U(60, 140)), U(0.3f, 0.45f), 2);
            });
            At(0.8f + sh, () => Shake?.Invoke(0.08f));
            At(1.1f + sh, () => Shake?.Invoke(0.1f));
            // LẤY ĐÀ: mũi lưỡi loé, tia toé
            At(1.27f + sh, () =>
            {
                Shake?.Invoke(0.16f);
                var g = Grip(1.27f, out float an);
                var u = Huong(an);
                var mui = g + u * Dai(g, u, 1);
                HoaChop(mui, 0.3f * casterH, 0.09f);
                for (int j = 0; j < 8; j++)
                {
                    float a = U(0, 6.28f);
                    Spark(mui, new Vector2(Mathf.Cos(a), Mathf.Sin(a)), U(220, 380), 0, 6, 120);
                }
            });
            // VUNG: bóng nhoè của lưỡi ở các góc vừa qua
            if (artK != null || artL != null)
                Every(Ts - 0.12f, Ts, 70, x =>
                {
                    Luoi(T - goc - sh, 1, out var g, out var u, out float d);
                    var pg = new P { pos = g, group = Front, life = 0.11f };
                    pg.draw = (q, kk, buf) => VeLuoi(buf, g, u, d, 0, 0.4f * (1 - kk), 36);
                    Add(pg);
                });
            // ĐẬP ĐẤT: chớp, hố, vòng cung, đá, dung nham toé dọc lưỡi, cột dung nham nhỏ ở chỗ mũi lưỡi chạm
            var g1 = Grip(1.42f, out _);
            At(Ts, () =>
            {
                Shake?.Invoke(non ? 0.5f : 0.65f);
                FlashScreen?.Invoke(new Color(1, 0.86f, 0.62f, non ? 0.1f : 0.14f));
                HoaChop(cham + new Vector2(0, -0.1f * casterH), 0.45f * casterH, 0.1f);
                Crater(cham + new Vector2(0, 3), non ? 24 : 32, 2.0f, tH);
                HoaCung(cham, 0.1f * tH, (non ? 0.8f : 1.05f) * tH, 0.45f, Th.ring);
                HoaVetChay(cham, 0.9f * tH);
                for (int i = 0; i < 5; i++)
                {
                    float a = (-90 + U(-55, 55)) * Mathf.Deg2Rad;
                    Rock(cham + new Vector2(0, -6), new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * U(320, 600), gy + U(-12, 18));
                }
                for (int i = 0; i < (non ? 8 : 12); i++)
                    LavaDrop(Vector2.Lerp(g1, cham, U(0.3f, 1f)), new Vector2(U(-200, 200), -U(200, 420)), U(3.5f, 6f), gy + U(-8, 14), U(0, 1) < 0.4f ? Front : Back);
                if (HasFb("nham")) Fb("nham", cham, (non ? 0.8f : 1.0f) * tH, Front, 28, 1.4f, 0, dir < 0, null, 1, -1, 2);
            });
            // ĐƯỜNG NỨT: cột dung nham nhỏ phun nối tiếp từ chỗ đập tới chân đối thủ, vệt cháy liền trên đất
            var dich = foeFeet + new Vector2(-dir * 0.12f * tH, 2);
            int nf = non ? 2 : 3;
            for (int i = 1; i <= nf; i++)
            {
                float f = i / (float)(nf + 1);
                var p = Vector2.Lerp(cham, dich, f) + new Vector2(0, U(-3, 3));
                int ii = i;
                At(Ts + f * (L - Ts), () =>
                {
                    Shake?.Invoke(0.22f);
                    Crater(p + new Vector2(0, 3), 18, 1.6f, tH);
                    HoaVetChay(p, 0.55f * tH);
                    if (HasFb("nham")) Fb("nham", p, (0.55f + 0.12f * ii) * tH, Back, 27, 1.6f, 0, (ii & 1) == 1, null, 1, -1, 2);
                    HoaChop(p + new Vector2(0, -0.06f * tH), 0.2f * tH, 0.07f);
                    for (int j = 0; j < 3; j++) LavaDrop(p, new Vector2(U(-140, 140), -U(220, 380)), U(3, 5), gy + U(-6, 10), Back);
                    Rock(p + new Vector2(0, -4), new Vector2(dir * U(40, 160), -U(240, 400)), gy + U(-6, 12));
                });
            }
            Every(Ts, L, 40, x => HoaVetChay(Vector2.Lerp(cham, dich, x) + new Vector2(0, U(-2, 2)), 0.25f * tH, 1.4f));
            // NÚI LỬA TRÀO ở đối thủ đúng giờ trúng
            At(L, () => NLavaGiang(casterFeet, foeFeet, foeBody, tH, non ? 0.85f : 1f));
            return L;
        }
    }
}

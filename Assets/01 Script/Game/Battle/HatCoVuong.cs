// Bộ của CỔ VƯƠNG (2026-11-17, tượng vua cổ rễ quấn cầm cột đá, tướng 6 đảo THỔ, suất hat_de ải 30; rig ArtGen/Spine/tuong_cot_rig.py
// (dạng 2, rig monster_3608) và tuong_cot_non_rig.py (dạng 1 Cổ Vương Nhi, rig monster_3273); bản xem trước tuong_cot_fx.py).
// 2026-11-17 bị ghép nhầm vào suất gio_loc đảo Mộc (đè Linh Điểu); 2026-11-19 chuyển về hat_de (ArtGen/Spine/quai/doi_suat6_tho.py), thẻ
// giữ hiệu ứng của suất hat_de (chiêu mana 2 nhát, chiêu cuối 3 nhát). Hệ Thổ nhưng chiêu vẫn gọi MocSang (bảng MocTuoi có "hat_de").
// Cột đá (cả cột tung lên trời, cột khổng lồ giáng xuống và bay về, cột nhỏ của dạng 1) là mảnh của RIG trên xương fly_cot → cot_bay
// (AolaActor.FarAtomik lái tới đối thủ thật); lớp này lo rễ, bụi, đá vỡ, lá, bóng báo trước.
// Đi chung đường bộ Thủy / Mộc (HatNuoc.PlayNuoc, mã "n_"): phát lúc clip BẮT ĐẦU kèm lead (giờ trúng của clip), màu lá lấy từ WThemes.
// Mốc của clip:
//   dạng 2  attack: đập cột = lead (0,50) · cast: cột cắm đất lead − 0,36, rễ tới đối thủ = lead (1,12) · skill: tung cột lead − 1,08,
//           gồng lead − 1,02, cột bắt đầu giáng lead − 0,22, cắm = lead (1,64), rễ trồi lead + 0,08, bắt cột lead + 0,98
//   dạng 1  attack: húc = lead (0,46) · cast: nện tay lead − 0,33, rễ tới = lead (0,95) · skill: gồng gọi lead − 0,88, cột nhỏ bắt
//           đầu rơi lead − 0,23, cắm = lead (1,18)
// Nâng 2026-11-18 (người dùng: "khói rải rác chưa thành cụm, chưa mềm", "nổ chưa đẹp", "màu tươi hơn"): bụi thành cụm tách dần (BuiCum), vòng
// cung dẹt đứt đoạn (CungDat), vết đất giữ ~1 s (VetDat), chớp nổ nhỏ ở trước + toé sau thân (không che mặt), vệt hút xoắn vào lõi.
// Biến tĩnh ở file này không dùng biến tĩnh của HatLua.cs lúc khởi tạo.
// KHUNG VẼ SẴN (2026-11-19, HatFlip.cs + HatFbTho.cs; chưa nhập ảnh hat_fb_* thì hạt cũ): mọi cụm bụi (BuiCum) là cụm khói vẽ sẵn nhuộm bụi đất,
// ít cụm mà to (CvBui); đá vỡ to dùng bản riêng CvDaNo (như ThachNo của HatChim.cs nhưng bụi là khung vẽ sẵn). Giữ: lá, tảng đá rêu, dăm, chớp,
// vòng cung đất, vết đất, bóng báo trước, mọi mốc và DanhTrung.
// 2026-12-01 (người dùng thử ở màn thử chiêu):
//  - Chiêu mana: "mấy phần MŨI ĐẤT bắn lên nhìn FAKE quá, không đẹp, làm lại thành những KHỐI ĐẤT kiểu trong AVATAR THE LAST AIRBENDER" →
//    bỏ gai rễ (Re / ReQuan); cú dậm làm dãy KHỐI ĐẤT vuông vức (KhoiDat: mảng liền, mặt trên sáng, mặt trước nâu, mặt bên sẫm theo phối
//    cảnh, góc sứt vát, lớp trầm tích, nứt, sỏi kẹt, gờ đất vụn ở chân) bật lên nối nhau dọc đất từ chân tướng tới đối thủ (to dần), khối
//    cuối nghiêng HÚC đối thủ đúng khung trúng, nhát 2 (thẻ đánh 2 nhát, cách 0,24 s) một khối to trồi sau lưng nó; mỗi khối bật có bụi,
//    sỏi, nứt đất, tiếng riêng (Nhip "khoi"); giữ rồi rút xuống đất lần lượt. Dạng 1 (n_re_troi1): 4 khối nhỏ hơn, dạng 2: 5 khối.
//  - Chiêu cuối: "dạng 2 làm nó gọi NHIỀU CỘT ĐÁ RƠI LIÊN TỤC xuống, dạng 1 gọi 3 CỘT RƠI NHANH và VA CHẠM MẠNH, impact lớn" → cột thêm
//    (CotRoi: ảnh cột của rig hat_de_2_tt_cot nếu đã nhập, chưa có thì cột mảng liền cùng dáng) rơi thẳng từ ngoài màn, vệt tốc độ, cắm đất:
//    chớp, rung, sỏi đá văng, bụi, nứt, vòng sóng đất; dạng 2: 8 cột liên tục quanh / sau lưng đối thủ rồi cột khổng lồ của rig (lớn nhất)
//    giáng đúng lúc trúng: chớp màn, khựng, nứt toả, SÓNG ĐẤT (vòng khối đất trồi nghiêng ra ngoài); dạng 1: hai cột rơi nhanh trước, cột của
//    rig là cột thứ ba; các cột thêm vỡ vụn ở nhát 2, 3 của thẻ (lúc trúng + 0,33 / 0,66).
using System;
using System.Collections.Generic;
using UnityEngine;

namespace PokiClash
{
    public sealed partial class HatLua
    {
        // khung vẽ sẵn (2026-11-19): một cụm bụi (BuiCum bán kính r) → cụm khói vẽ sẵn nhuộm bụi đất cao 2,8 r × to, chân ở pos (sát đất);
        // chưa có khung thì BuiCum cũ
        void CvBui(Vector2 pos, Vector2 vel, float r, int group = Back, bool tach = true, float to = 1)
        {
            if (!HasFb("khoi"))
            {
                BuiCum(pos, vel, r, 0, group, null, tach);
                return;
            }
            float h = 2.8f * r * to;
            FbBui(pos + new Vector2(0, 0.06f * h), vel * 0.5f, h, group, FbBuiC, 1.4f);
        }

        // số cụm bụi: có khung vẽ sẵn thì ít hơn (cụm to hơn × 1,2 bù lại)
        int CvSo(int cu) => HasFb("khoi") ? Mathf.Max(1, Mathf.RoundToInt(cu * 0.67f)) : cu;

        // đá vỡ to (bản của Cổ Vương, như ThachNo ở HatChim.cs): chớp nhỏ ở trước + toé sau thân, tảng con văng rồi nảy, dăm đá; bụi là MỘT cụm
        // khói vẽ sẵn to sau thân (khung vẽ sẵn 2026-11-19). Chưa có khung thì gọi ThachNo cũ
        void CvDaNo(Vector2 c, Vector2 foeFeet, float tH, float R, float dir)
        {
            if (!HasFb("khoi"))
            {
                ThachNo(c, foeFeet, tH, R, dir);
                return;
            }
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
            float h = 0.5f * tH;
            FbBui(new Vector2(c.x, Mathf.Min(foeFeet.y, c.y + 0.1f * h)), new Vector2(U(-30, 30), -40), h, Back, FbBuiC, 1.25f, 0.92f, 2);
        }

        // ĐẬP TRỤ (đòn thường dạng 2, tướng lao tới): giơ cột (bụi dưới chân), đập cột chúi xuống đầu đối thủ: chớp, tảng đá rêu văng, dăm đá,
        // vòng bụi dưới chân nó, lá rơi
        public float NTruDap(Vector2 casterFeet, float casterH, Vector2 foeFeet, Vector2 foeBody, float tH, float lead)
        {
            MocSang();
            float L = Mathf.Max(0.2f, lead);
            float dir = foeFeet.x >= casterFeet.x ? 1 : -1;
            At(Mathf.Max(0.02f, L - 0.3f), () =>
            {
                for (int i = 0; i < 2; i++)                                     // khung vẽ sẵn (2026-11-19): CvBui
                    CvBui(casterFeet + new Vector2(U(-14, 14), U(-4, 2)), new Vector2(-dir * U(60, 160), -U(20, 50)), U(0.07f, 0.1f) * casterH, Back);
            });
            At(L, () =>
            {
                Shake?.Invoke(0.6f);
                var cham = foeBody + new Vector2(-dir * 0.05f * tH, -0.32f * tH); // đầu đối thủ, nơi đầu cột đập xuống
                DanhTrung?.Invoke(cham, 0.8f);
                Chop(cham, 0.36f * tH, 0.07f);
                BurstFlash(cham, 0.5f * tH, Back, 0.16f);
                for (int i = 0; i < 4; i++)
                {
                    float a = (-90 + (i - 1.5f) * 40 + U(-10, 10)) * Mathf.Deg2Rad;
                    var d = new Vector2(Mathf.Cos(a), Mathf.Sin(a));
                    Thach(cham + d * U(4, 12), new Vector2(d.x * U(160, 320) + dir * 40, d.y * U(220, 420)), U(0.8f, 1.1f), U(5, 8), foeFeet.y + U(-8, 14),
                        (i & 1) == 0 ? Front : Back, i == 1);
                }
                for (int i = 0; i < 9; i++)
                {
                    float a = 6.28f * (i + U(0, 0.8f)) / 9;
                    var d = new Vector2(Mathf.Cos(a), Mathf.Sin(a) - 0.4f);
                    DaVun(cham + d * U(4, 12), d * U(200, 400), U(0.45f, 0.75f), U(3f, 5f));
                }
                WExtra(cham, 3, 260);
            });
            At(L + 0.05f, () =>
            {
                CungDat(foeFeet + new Vector2(0, 2), 0.1f * tH, 0.66f * tH, 0.45f, CungC, 0.08f * tH);
                VetDat(foeFeet + new Vector2(0, 3), 0.42f * tH, 0.9f);
                for (int i = 0, nb = CvSo(3); i < nb; i++)                      // khung vẽ sẵn (2026-11-19): hai cụm vẽ sẵn to hơn thay ba cụm hạt
                {
                    float sd = i == 2 ? 0 : i == 0 ? -1 : 1;
                    CvBui(foeFeet + new Vector2(sd * U(0.12f, 0.34f) * tH, U(-5, 2)), new Vector2(sd * U(70, 150), -U(15, 45)), U(0.1f, 0.14f) * tH, Back, true, 1.2f);
                }
            });
            Every(L + 0.04f, L + 0.4f, 16, x =>
                LaRoi(foeBody + new Vector2(U(-0.4f, 0.4f) * tH, -U(0.1f, 0.5f) * tH), new Vector2(U(-50, 50), U(10, 50)), U(0.55f, 0.8f), U(3.4f, 5.2f)));
            return L;
        }

        // HÚC VƯƠNG MIỆN (đòn thường dạng 1, lao tới): chóp vương miện húc vào đối thủ: chớp nhỏ, dăm đá, lá bật
        public float NVuongHuc(Vector2 casterFeet, float casterH, Vector2 foeFeet, Vector2 foeBody, float tH, float lead)
        {
            MocSang();
            float L = Mathf.Max(0.2f, lead);
            float dir = foeFeet.x >= casterFeet.x ? 1 : -1;
            At(Mathf.Max(0.02f, L - 0.18f), () =>
            {
                for (int i = 0; i < 2; i++)                                     // khung vẽ sẵn (2026-11-19): CvBui
                    CvBui(casterFeet + new Vector2(U(-10, 10), U(-4, 2)), new Vector2(-dir * U(80, 180), -U(20, 50)), U(0.06f, 0.09f) * casterH, Back);
            });
            At(L, () =>
            {
                Shake?.Invoke(0.3f);
                var cham = foeBody + new Vector2(-dir * 0.14f * tH, -0.05f * tH);
                DanhTrung?.Invoke(cham, 0.5f);
                Chop(cham, 0.3f * tH, 0.07f);
                BurstFlash(cham, 0.36f * tH, Back, 0.14f);
                for (int i = 0; i < 6; i++)
                {
                    float a = -dir * 1.1f + (i - 2.5f) * 0.35f + U(-0.1f, 0.1f); // bật ngược về phía tướng, toả hình quạt
                    var d = new Vector2(Mathf.Sin(a), -Mathf.Cos(a));
                    if ((i & 1) == 0) DaVun(cham + d * U(4, 10), d * U(180, 320), U(0.4f, 0.65f), U(2.8f, 4.4f));
                    else Leaf(cham + d * U(4, 10), d * U(160, 300), U(0.4f, 0.6f), U(3.5f, 5.5f), 500, 1.8f);
                }
                WExtra(cham, 2, 220);
            });
            return L;
        }

        // ================= KHỐI ĐẤT (2026-12-01, chiêu mana; sóng đất của chiêu cuối) =================
        // Lăng trụ chữ nhật nhìn chếch, mảng liền viền mực (HatMang, tô phẳng × ô vân chì): mặt trên be sáng (đất mặt sân bị nhấc lên), mặt trước
        // nâu ấm, MỘT mặt bên nâu sẫm theo phối cảnh (khối ở trái giữa sân thấy mặt phải, ở phải thấy mặt trái); ba góc trên sứt vát, cạnh đứng
        // gồ ghề, một lớp trầm tích + một nét vỉa mảnh, một vết nứt từ mép trên, hai viên sỏi kẹt, gờ đất vụn (cục đất viền mực) che mép đáy.
        // Khối trồi = phần nhô khỏi đất cao dần (mọi chi tiết bám theo đỉnh: vỉa, nứt, sỏi tính từ mép trên), rút xuống = thấp dần. Dựng trong
        // khung "mặt bên ở phải" rồi lật quanh chân nếu mặt bên ở trái. Bản mẫu Python: scratch kbd_r/work/khoi.py (ảnh xem thử kbd_r/xem).
        static readonly Color KdTren = C(248, 228, 186), KdTruoc = C(206, 160, 106), KdBen = C(158, 110, 70);   // mặt trên, trước, bên
        static readonly Color KdVia = C(180, 132, 84), KdViaB = C(134, 92, 58), KdVach = C(150, 104, 66);      // lớp trầm tích (trước, bên), nét vỉa
        static readonly Color KdSoi = C(238, 220, 184), KdCuc = C(226, 186, 128);                              // sỏi kẹt, cục đất vụn
        static readonly Color[] KdCucC = { C(206, 160, 106), C(226, 186, 128), C(158, 110, 70), C(180, 132, 84) };
        static readonly Color KdKem = new Color(1f, 0.95f, 0.82f, 0.32f);                                      // chớp màn kem ấm

        sealed class KhoiDat
        {
            public Vector2 chan;                                 // giữa mép đáy trước (mặt đất)
            public float w, H, sau, ox, lean, layer;             // rộng, cao đủ, sâu (mặt trên), lệch mặt bên, nghiêng (dời ngang / cao)
            public bool lat;                                     // mặt bên ở trái: lật quanh chan.x
            public int group;
            public float tLen, giu, tLun;                        // giây trồi, giữ, rút
            public readonly float[] jv = new float[2], jl = new float[2], jr = new float[2], jb = new float[4], jt = new float[2];
            public Vector2 cTBR, cTBL, cTL;                      // ba góc vát (dọc cạnh 1, cạnh 2)
            public float va, vb, vp, vc, crkU, crkL;
            public readonly Vector3[] soi = new Vector3[2];      // (phần ngang, phần cao từ đỉnh, bán kính)
            public readonly Vector4[] cuc = new Vector4[5];      // gờ chân: (phần ngang, cỡ, dẹt, màu)
        }

        // khối mới ở chân chan, rộng w, cao h, nghiêng lean (dời ngang của đỉnh / độ cao, + là sang phải màn hình), nhóm vẽ; mặt bên theo phối cảnh
        // giữa sân (StageView.SW / 2)
        KhoiDat KdMoi(Vector2 chan, float w, float h, float lean, int group)
        {
            const float giua = StageView.SW / 2;
            float sau = 0.44f * w;
            float ox = (chan.x < giua ? 1 : -1) * Mathf.Clamp(Mathf.Abs(giua - chan.x) / giua, 0.35f, 0.7f) * sau;
            var k = new KhoiDat { chan = chan, w = w, H = h, sau = sau, ox = Mathf.Abs(ox), lat = ox < 0, lean = ox < 0 ? -lean : lean, group = group };
            k.layer = 20 + chan.y * 0.02f;   // khối gần máy (y lớn) vẽ sau; mỗi khối dùng ≤ 0,013 lớp
            k.jv[0] = U(0.18f, 0.4f); k.jv[1] = U(0.55f, 0.85f);
            for (int i = 0; i < 2; i++)
            {
                k.jl[i] = U(0, 0.045f) * w;
                k.jr[i] = U(0, 0.04f) * w;
                k.jt[i] = U(-0.02f, 0.03f) * w;
            }
            k.jb[0] = U(0.25f, 0.45f); k.jb[1] = U(0.55f, 0.8f); k.jb[2] = U(0, 0.16f) * sau; k.jb[3] = U(0, 0.16f) * sau;
            k.cTBR = new Vector2(U(0.07f, 0.16f), U(0.06f, 0.14f)) * w;
            k.cTBL = new Vector2(U(0.05f, 0.13f), U(0.05f, 0.12f)) * w;
            k.cTL = new Vector2(U(0.05f, 0.12f), U(0.05f, 0.12f)) * w;
            k.va = U(0.38f, 0.5f);
            k.vb = k.va + U(0.09f, 0.15f);
            k.vp = U(0, 6.28f);
            k.vc = U(0.17f, 0.25f);
            k.crkU = U(0, 1) < 0.5f ? U(0.2f, 0.38f) : U(0.62f, 0.8f);
            k.crkL = U(0.24f, 0.38f);
            for (int i = 0; i < 2; i++) k.soi[i] = new Vector3(U(0.18f, 0.82f), U(0.6f, 0.9f), U(0.045f, 0.07f) * w);
            for (int i = 0; i < 5; i++) k.cuc[i] = new Vector4(-0.62f + 1.32f * (i + U(0.1f, 0.9f)) / 5, U(0.09f, 0.16f) * w, U(0.65f, 1f), rng.Next(4));
            return k;
        }

        // khối của dãy / sóng đất ở gần ai (theo chiều sâu): gần kẻ đánh thì so với chân nó, gần đối thủ thì so với chân đối thủ; xa máy hơn
        // chân đó (y nhỏ hơn) thì vẽ SAU tướng, gần máy hơn thì TRƯỚC
        static int KdNhom(Vector2 at, Vector2 casterFeet, Vector2 foeFeet)
        {
            var feet = Mathf.Abs(at.y - casterFeet.y) < Mathf.Abs(at.y - foeFeet.y) ? casterFeet : foeFeet;
            return at.y > feet.y ? Front : Back;
        }

        // phần nhô khỏi đất sau t giây kể từ lúc bắt đầu trồi: bật vượt ~1,07 rồi về đủ cao, giữ, rút nhanh dần
        static float KdCao(KhoiDat k, float t)
        {
            if (t <= 0) return 0;
            if (t < k.tLen)
            {
                float u = t / k.tLen, m = 1 - u;
                return k.H * (1 - m * m * m) * (1 + 0.12f * Mathf.Sin(Mathf.PI * u));
            }
            float s = t - k.tLen - k.giu;
            if (s <= 0) return k.H;
            float v = Mathf.Clamp01(s / k.tLun);
            return k.H * (1 - v * v);
        }

        static Vector2 KdDn(Vector2 p, float v, float lean) => new Vector2(p.x - lean * v, p.y + v);   // xuống dọc cạnh đứng (có nghiêng)
        static Vector2 KdM(KhoiDat k, Vector2 p, float dx) => new Vector2((k.lat ? 2 * k.chan.x - p.x : p.x) + dx, p.y);
        static Vector2 KdTo(Vector2 a, Vector2 b, float len) => a + (b - a).normalized * len;

        readonly List<Vector2> kdL = new List<Vector2>(8), kdB = new List<Vector2>(8), kdTb = new List<Vector2>(8), kdTf = new List<Vector2>(8);
        readonly List<Vector2> kdP = new List<Vector2>(32);

        int KdDay(KhoiDat k, List<Vector2> pts, float dx)
        {
            int s = mp.Count;
            for (int i = 0; i < pts.Count; i++) mp.Add(KdM(k, pts[i], dx));
            return s;
        }

        // nét mảnh dọc đường (dải hở thuôn hai đầu, mép mờ): nét mực trong khối, nét vỉa, vết nứt
        void KdNet(int g, float layer, List<Vector2> pts, float w, Color c, float alpha)
        {
            int n = pts.Count;
            if (n < 2) return;
            int a0 = mp.Count;
            for (int pass = 0; pass < 2; pass++)
                for (int i = 0; i < n; i++)
                {
                    Vector2 e = pts[Mathf.Min(n - 1, i + 1)] - pts[Mathf.Max(0, i - 1)];
                    var nn = new Vector2(-e.y, e.x);
                    nn = nn.sqrMagnitude > 1e-6f ? nn.normalized : new Vector2(0, 1);
                    float hw = 0.5f * w * (n > 2 ? 0.35f + 0.65f * Mathf.Sin(Mathf.PI * (i + 0.5f) / n) : 1);
                    mp.Add(pts[i] + nn * (pass == 0 ? hw : -hw));
                }
            MRibbon(g, layer, a0, a0 + n, n, c, alpha);
        }

        // vẽ khối với phần nhô hh; dx: dời ngang cả khối (rung lúc rút)
        void VeKhoi(KhoiDat k, float hh, float dx, float alpha)
        {
            if (hh < 1.5f || alpha < 0.03f) return;
            float w = k.w, H = k.H, lean = k.lean, L0 = k.layer;
            int g = k.group;
            var TL = new Vector2(k.chan.x - w / 2 + lean * hh, k.chan.y - hh);
            var TR = TL + new Vector2(w, 0);
            var V = new Vector2(k.ox, -k.sau);
            Vector2 TBL = TL + V, TBR = TR + V, FL = KdDn(TL, hh, lean), FR = KdDn(TR, hh, lean), BR = FR + V;
            float cut = 0.45f * hh;
            // góc vát TBR (mặt trên / mặt bên), TBL (mặt trên), TL (mặt trên / mặt trước); bq, tq: chỗ chia hai mặt trên đường vát
            var b1 = KdTo(TBR, BR, Mathf.Min(k.cTBR.x, cut));
            var b2 = KdTo(TBR, TBL, k.cTBR.y);
            var bq = (b1 + b2) * 0.5f;
            var l1 = KdTo(TBL, TBR, k.cTBL.x);
            var l2 = KdTo(TBL, TL, Mathf.Min(k.cTBL.y, 0.45f * k.sau));
            var t1 = KdTo(TL, TBL, Mathf.Min(k.cTL.x, 0.45f * k.sau));
            var t2 = KdTo(TL, FL, Mathf.Min(k.cTL.y, cut));
            var tq = (t1 + t2) * 0.5f;
            kdL.Clear();                                         // cạnh đứng trái: t2 → FL
            kdL.Add(t2);
            for (int i = 0; i < 2; i++)
            {
                float v = k.jv[i] * H;
                if (v > k.cTL.y && v < hh - 2) kdL.Add(KdDn(TL, v, lean) + new Vector2(k.jl[i], 0));
            }
            kdL.Add(FL);
            kdB.Clear();                                         // cạnh đứng sau: BR → b1
            kdB.Add(BR);
            for (int i = 1; i >= 0; i--)
            {
                float v = k.jv[i] * H;
                if (v > k.cTBR.x && v < hh - 2) kdB.Add(KdDn(TBR, v, lean) - new Vector2(k.jr[i], 0));
            }
            kdB.Add(b1);
            kdTb.Clear();                                        // mép trên sau: b2 → l1 (gợn)
            kdTb.Add(b2);
            kdTb.Add(Vector2.Lerp(TBL, TBR, k.jb[1]) + new Vector2(0, k.jb[3]));
            kdTb.Add(Vector2.Lerp(TBL, TBR, k.jb[0]) + new Vector2(0, k.jb[2]));
            kdTb.Add(l1);
            kdTf.Clear();                                        // mép trên trước (trong): tq → TR
            kdTf.Add(tq);
            kdTf.Add(Vector2.Lerp(TL, TR, 0.36f) + new Vector2(0, k.jt[0]));
            kdTf.Add(Vector2.Lerp(TL, TR, 0.68f) + new Vector2(0, k.jt[1]));
            kdTf.Add(TR);
            var trM = Vector2.Lerp(TR, TBR, 0.5f);
            float ink = Mathf.Min(3f, 1.7f + 0.012f * w);
            // viền mực ngoài: t2 ↓ FL → FR → BR ↑ b1 → bq → b2 … l1 → l2 → t1 → tq
            kdP.Clear();
            kdP.AddRange(kdL);
            kdP.Add(FR);
            kdP.AddRange(kdB);
            kdP.Add(bq);
            kdP.AddRange(kdTb);
            kdP.Add(l2);
            kdP.Add(t1);
            kdP.Add(tq);
            int s0 = KdDay(k, kdP, dx), n0 = kdP.Count;
            MBand(g, L0, MGrow(s0, n0, ink), s0, n0, Ink, alpha, true);
            // mặt trước: tq … TR → FR → FL → (cạnh trái ngược) … t2
            kdP.Clear();
            kdP.AddRange(kdTf);
            kdP.Add(FR);
            for (int i = kdL.Count - 1; i >= 0; i--) kdP.Add(kdL[i]);
            MFill(g, L0 + 0.001f, KdDay(k, kdP, dx), kdP.Count, KdTruoc, alpha, false);
            // mặt bên: FR → BR … b1 → bq → giữa mép trên phải → TR
            kdP.Clear();
            kdP.Add(FR);
            kdP.AddRange(kdB);
            kdP.Add(bq);
            kdP.Add(trM);
            kdP.Add(TR);
            MFill(g, L0 + 0.002f, KdDay(k, kdP, dx), kdP.Count, KdBen, alpha, false);
            // mặt trên: tq … TR → giữa → bq → b2 … l1 → l2 → t1
            kdP.Clear();
            kdP.AddRange(kdTf);
            kdP.Add(trM);
            kdP.Add(bq);
            kdP.AddRange(kdTb);
            kdP.Add(l2);
            kdP.Add(t1);
            MFill(g, L0 + 0.003f, KdDay(k, kdP, dx), kdP.Count, KdTren, alpha, false);
            // lớp trầm tích (mặt trước bảy điểm, mặt bên bốn điểm), sóng nhẹ
            float va = k.va * H, vb = Mathf.Min(k.vb * H, hh - 1);
            if (va < hh - 3)
            {
                kdP.Clear();
                for (int i = 0; i < 7; i++)
                {
                    float u = 0.01f + 0.98f * i / 6;
                    kdP.Add(KdDn(Vector2.Lerp(TL, TR, u), va + 0.025f * w * Mathf.Sin(u * 7 + k.vp), lean));
                }
                for (int i = 6; i >= 0; i--)
                {
                    float u = 0.01f + 0.98f * i / 6, wv = 0.025f * w * Mathf.Sin(u * 7 + k.vp);
                    kdP.Add(KdDn(Vector2.Lerp(TL, TR, u), Mathf.Min(hh - 1, vb + 0.8f * wv + 0.02f * w * Mathf.Sin(u * 11 + 2 * k.vp)), lean));
                }
                MFill(g, L0 + 0.004f, KdDay(k, kdP, dx), kdP.Count, KdVia, alpha, false);
                kdP.Clear();
                float s1 = va + 0.025f * w * Mathf.Sin(7 + k.vp), s2 = Mathf.Min(hh - 1, vb + 0.02f * w * Mathf.Sin(11 + 2 * k.vp));
                for (int i = 0; i < 4; i++) kdP.Add(KdDn(Vector2.Lerp(TR, TBR, 0.02f + 0.96f * i / 3), s1, lean));
                for (int i = 3; i >= 0; i--) kdP.Add(KdDn(Vector2.Lerp(TR, TBR, 0.02f + 0.96f * i / 3), s2, lean));
                MFill(g, L0 + 0.004f, KdDay(k, kdP, dx), kdP.Count, KdViaB, alpha, false);
            }
            float vc = k.vc * H;                                 // nét vỉa mảnh
            if (vc < hh - 2)
            {
                kdP.Clear();
                for (int i = 0; i < 5; i++)
                {
                    float u = 0.05f + 0.9f * i / 4;
                    kdP.Add(KdM(k, KdDn(Vector2.Lerp(TL, TR, u), vc + 0.018f * w * Mathf.Sin(u * 9 + k.vp), lean), dx));
                }
                KdNet(g, L0 + 0.005f, kdP, 1.3f, KdVach, alpha);
            }
            float cl = Mathf.Min(k.crkL * H, hh - 2);           // vết nứt từ mép trên xuống
            if (cl > 6)
            {
                float cu = k.crkU;
                kdP.Clear();
                kdP.Add(KdM(k, KdDn(Vector2.Lerp(TL, TR, cu), 1, lean), dx));
                kdP.Add(KdM(k, KdDn(Vector2.Lerp(TL, TR, cu + 0.05f), 0.35f * cl, lean), dx));
                kdP.Add(KdM(k, KdDn(Vector2.Lerp(TL, TR, cu - 0.02f), 0.7f * cl, lean), dx));
                kdP.Add(KdM(k, KdDn(Vector2.Lerp(TL, TR, cu + 0.04f), cl, lean), dx));
                KdNet(g, L0 + 0.006f, kdP, 1.8f, Ink, alpha);
            }
            for (int j = 0; j < 2; j++)                          // sỏi kẹt
            {
                var so = k.soi[j];
                if (so.y * H + so.z >= hh - 2) continue;
                var c = KdDn(Vector2.Lerp(TL, TR, so.x), so.y * H, lean);
                int p0 = mp.Count;
                for (int i = 0; i < 5; i++)
                {
                    float a = i * 1.2566f;
                    mp.Add(KdM(k, c + new Vector2(so.z * Mathf.Cos(a) * (1 + 0.25f * Mathf.Sin(3 * a + so.x * 9)), 0.75f * so.z * Mathf.Sin(a)), dx));
                }
                MSolid(g, L0 + 0.007f, p0, 5, KdSoi, alpha, 1.1f);
            }
            // nét mực trong: mép trên trước, mép trên phải, cạnh trước phải, đường vát góc trái
            kdP.Clear();
            for (int i = 0; i < kdTf.Count; i++) kdP.Add(KdM(k, kdTf[i], dx));
            KdNet(g, L0 + 0.01f, kdP, 1.7f, Ink, alpha);
            kdP.Clear();
            kdP.Add(KdM(k, TR, dx));
            kdP.Add(KdM(k, trM, dx));
            kdP.Add(KdM(k, bq, dx));
            KdNet(g, L0 + 0.01f, kdP, 1.6f, Ink, alpha);
            kdP.Clear();
            kdP.Add(KdM(k, TR, dx));
            kdP.Add(KdM(k, FR, dx));
            KdNet(g, L0 + 0.01f, kdP, 1.9f, Ink, alpha);
            kdP.Clear();
            kdP.Add(KdM(k, t1, dx));
            kdP.Add(KdM(k, t2, dx));
            KdNet(g, L0 + 0.01f, kdP, 1.4f, Ink, alpha);
        }

        // gờ đất vụn ở chân: năm cục đất tròn méo viền mực dọc mép đáy trước và mép đáy bên (che mép đáy thẳng), cỡ × g
        void KdCucVe(KhoiDat k, float g, float alpha)
        {
            if (g < 0.03f || alpha < 0.03f) return;
            for (int j = 0; j < 5; j++)
            {
                var cu = k.cuc[j];
                float s = cu.y * g;
                Vector2 c;
                if (cu.x <= 0.5f) c = new Vector2(k.chan.x + cu.x * k.w, k.chan.y + 0.02f * k.w);
                else
                {
                    float f = (cu.x - 0.5f) / 0.2f;
                    c = new Vector2(k.chan.x + 0.5f * k.w + f * k.ox * 0.8f, k.chan.y - f * k.sau * 0.8f + 0.02f * k.w);
                }
                int p0 = mp.Count;
                for (int i = 0; i < 8; i++)
                {
                    float a = i * 0.7854f, rr = s * (1 + 0.24f * Mathf.Sin(3 * a + cu.x * 7 + j));
                    mp.Add(KdM(k, c + new Vector2(rr * Mathf.Cos(a), -0.25f * s + rr * cu.z * 0.62f * Mathf.Sin(a)), 0));
                }
                MSolid(k.group, k.layer + 0.012f, p0, 8, KdCucC[(int)cu.w & 3], alpha, 1.6f);
            }
        }

        // KHỐI TRỒI (bắt đầu ngay lúc gọi): mảng khối + gờ chân; bật lên kèm bụi hai bên chân, chùm sỏi văng, vết nứt đất, tiếng "khoi" (to
        // dần theo cỡ); vụn đất rơi từ mép trên khi vừa bật xong; lúc rút: rung nhẹ, bụi nhỏ. Trả hạt khối (giữ tới khi rút xong). bui, soi: số
        // cụm bụi / chùm sỏi lúc bật; nut: vết nứt đất (sóng đất của chiêu cuối bớt hạt: một cụm bụi, một chùm sỏi, không nứt)
        P KhoiTroi(KhoiDat k, float vol = 0.7f, int bui = 2, int soi = 2, bool nut = true)
        {
            float sc = k.w / 60f;
            var p = new P { pos = k.chan, life = k.tLen + k.giu + k.tLun, group = k.group };
            p.draw = (q, kk, buf) =>
            {
                float hh = KdCao(k, q.age), lun = q.age - k.tLen - k.giu;
                float dx = lun > 0 ? Mathf.Sin(q.age * 85) * 0.8f * sc : 0;
                VeKhoi(k, hh, dx, 1);
                float g = q.age < k.tLen ? EaseOut(q.age / k.tLen) : 1 - SmoothStep(0.45f, 1, lun / k.tLun);
                KdCucVe(k, g, 1);
            };
            Add(p);
            Nhip?.Invoke("khoi", vol, Mathf.Clamp(1.25f - 0.006f * k.w, 0.85f, 1.15f));
            Shake?.Invoke(Mathf.Clamp(0.0018f * k.H, 0.05f, 0.16f));
            var tren = KdM(k, new Vector2(k.chan.x + k.lean * k.H, k.chan.y - k.H), 0);
            for (int i = 0; i < bui; i++)
            {
                float sd = (i & 1) == 0 ? -1 : 1;
                CvBui(k.chan + new Vector2(sd * 0.55f * k.w, U(-3, 2)), new Vector2(sd * U(60, 140), -U(15, 40)) * sc, U(0.2f, 0.26f) * k.w, k.group, true, 1.1f);
            }
            for (int i = 0; i < soi; i++)
                ToSoiCum(k.chan + new Vector2(U(-0.3f, 0.3f) * k.w, -U(2, 8)), new Vector2(U(-150, 150), -U(230, 340)) * Mathf.Sqrt(sc), U(2.4f, 3.6f) * Mathf.Sqrt(sc),
                    (i & 1) == 0 ? KdTruoc : KdTren, KdBen, k.chan.y + U(2, 7), (i & 1) == 0 ? k.group : Back);
            if (nut)
            {
                var nut0 = k.chan + new Vector2((U(0, 1) < 0.5f ? -0.45f : 0.45f) * k.w, 0.02f * k.w);
                float an = U(-0.6f, 0.6f) + (nut0.x < k.chan.x ? Mathf.PI : 0);
                ToNut(nut0, nut0 + new Vector2(Mathf.Cos(an), 0.4f * Mathf.Sin(an)) * U(0.7f, 1.1f) * k.w, 0.1f, Mathf.Clamp(sc, 0.6f, 1.3f));
            }
            At(k.tLen, () =>
            {
                for (int i = 0; i < 2; i++)
                    ToSoi(tren + new Vector2(U(-0.4f, 0.4f) * k.w, 2), new Vector2(U(-50, 50), -U(20, 70)), U(1.8f, 2.8f) * Mathf.Sqrt(sc), (i & 1) == 0 ? KdTren : KdTruoc,
                        k.chan.y + U(2, 6), 0, k.group);
            });
            At(k.tLen + k.giu, () =>
            {
                CvBui(k.chan + new Vector2(U(-0.2f, 0.2f) * k.w, -2), new Vector2(U(-30, 30), -U(15, 30)), 0.2f * k.w, k.group, false, 0.9f);
                ToSoiCum(k.chan + new Vector2(U(-0.3f, 0.3f) * k.w, -U(4, 10)), new Vector2(U(-80, 80), -U(120, 200)) * Mathf.Sqrt(sc), 2.4f * Mathf.Sqrt(sc), KdTruoc, KdBen,
                    k.chan.y + 4, k.group);
            });
            return p;
        }

        // RỄ TRÓI ĐẤT → DÃY KHỐI ĐẤT (chiêu mana, 2026-12-01; manh < 1: dạng 1). Cột (dạng 2) / hai nắm tay (dạng 1) nện đất: vòng bụi, đất vụn,
        // hai vết nứt chạy về phía đối thủ; KHỐI ĐẤT bật lên lần lượt dọc đường thẳng tới đối thủ (to dần, mỗi khối một tiếng); khối cuối to,
        // NGHIÊNG về phía đối thủ, bật đủ cao đúng khung trúng: HÚC vào thân dưới nó (chớp, vòng va chạm, bông toé ngược, đất văng, khựng);
        // nhát 2 (thẻ 2 nhát: lúc trúng + 0,24) khối to trồi SAU LƯNG đối thủ thúc vào lưng. Giữ, rồi rút xuống lần lượt từ khối đầu.
        public float NReTroi(Vector2 casterFeet, float casterH, Vector2 foeFeet, Vector2 foeBody, float tH, float lead, float manh = 1)
        {
            MocSang();
            float L = Mathf.Max(0.4f, lead);
            bool lon = manh >= 1;
            float kk = lon ? 1 : 0.86f;
            float tCam = Mathf.Max(0.04f, L - (lon ? 0.36f : 0.33f));
            float dir = foeFeet.x >= casterFeet.x ? 1 : -1;
            var goc = casterFeet + new Vector2(dir * 0.3f * casterH, 0);           // chỗ cột / nắm tay nện xuống
            var veKe = Unit(casterFeet - foeFeet);
            var cuoi = foeFeet + (veKe.sqrMagnitude > 0.5f ? veKe : new Vector2(-dir, 0)) * (0.5f * tH); // chân khối cuối: trước mặt đối thủ, trên đường về kẻ đánh
            At(tCam, () =>
            {
                Shake?.Invoke(0.4f);
                Nhip?.Invoke("dam", 0.9f, 1);
                CungDat(goc + new Vector2(0, 2), 0.1f * casterH, 0.75f * casterH, 0.45f, CungC, 0.08f * casterH);
                VetDat(goc + new Vector2(0, 3), 0.4f * casterH, 0.9f);
                for (int i = 0, nb = CvSo(4); i < nb; i++)
                {
                    float sd = (i & 1) == 0 ? 1 : -1;
                    CvBui(goc + new Vector2(sd * U(0.05f, 0.25f) * casterH, U(-6, 2)), new Vector2(sd * U(90, 200), -U(15, 45)), U(0.1f, 0.13f) * casterH,
                        i < 3 ? Back : Front, true, 1.2f);
                }
                for (int i = 0; i < 6; i++) DaVun(goc + new Vector2(U(-20, 20), -4), new Vector2(U(-200, 200), -U(220, 420)), U(0.45f, 0.7f), U(2.8f, 4.4f));
                var huong = cuoi - goc;                                            // hai vết nứt chạy về phía đối thủ trước dãy khối
                for (int i = 0; i < 2; i++)
                {
                    var lech = new Vector2(-huong.y, huong.x).normalized * ((i == 0 ? 1 : -1) * 0.05f * tH);
                    ToNut(goc + lech * 0.4f, goc + huong * U(0.35f, 0.5f) + lech, 0.22f, Mathf.Clamp(tH / 150f, 0.6f, 1.3f));
                }
            });
            // dãy khối dọc đường thẳng (lệch trái / phải xen kẽ một chút), to dần; khối cuối bắt đầu trồi L − 0,07
            int N = lon ? 5 : 4;
            float tDau = tCam + 0.04f, tCuoi = L - 0.07f;
            float gap = Mathf.Max(0.03f, (tCuoi - tDau) / N);
            var p0 = Vector2.Lerp(goc, cuoi, 0.24f);                            // khối đầu ló ra ngoài cột / thân tướng
            var p1 = Vector2.Lerp(goc, cuoi, 0.8f);
            var ngang = Unit(new Vector2(-(cuoi - goc).y, (cuoi - goc).x));
            for (int i0 = 0; i0 < N; i0++)
            {
                int i = i0;
                float f = i / (N - 1f), t0 = tDau + i * gap;
                At(t0, () =>
                {
                    var at = Vector2.Lerp(p0, p1, f) + ngang * (((i & 1) == 0 ? 1 : -1) * 0.05f * tH);
                    var k = KdMoi(at, tH * (0.2f + 0.06f * f) * kk, tH * (0.26f + 0.14f * f) * kk, U(-0.06f, 0.06f), KdNhom(at, casterFeet, foeFeet));
                    k.tLen = 0.08f;
                    k.giu = Mathf.Max(0.15f, L + 0.3f + 0.035f * i - t0 - k.tLen); // At chạy ở giờ t0: khối rút lần lượt từ L + 0,3
                    k.tLun = 0.22f;
                    KhoiTroi(k, 0.55f + 0.06f * i);
                });
            }
            // khối cuối: nghiêng về phía đối thủ, bật đủ cao đúng L
            At(tCuoi, () =>
            {
                var k = KdMoi(cuoi, 0.38f * tH * kk, 0.52f * tH * kk, dir * 0.24f, KdNhom(cuoi, casterFeet, foeFeet));
                k.tLen = L - tCuoi;
                k.giu = 0.32f;                                                     // húc xong rút sớm: khối đứng trước thân dưới đối thủ
                k.tLun = 0.24f;
                KhoiTroi(k, 0.9f, 3);
            });
            At(L, () =>
            {
                var cham = foeBody + new Vector2(-dir * 0.15f * tH, 0.2f * tH);     // mặt trước thân dưới, chỗ góc khối thúc vào
                Shake?.Invoke(0.55f);
                Khung?.Invoke(0.07f);
                DanhTrung?.Invoke(cham, 0.85f);
                Nhip?.Invoke("huc", 1, 0.95f);
                ToChop(cham, 0.36f * tH);
                ToVongVa(cham, 0.42f * tH);
                ToBong(cham, new Vector2(dir, -0.6f), 0.46f * tH, KdTren);
                for (int i = 0; i < 4; i++)
                    ToSoiCum(cham + new Vector2(U(-6, 6), U(-4, 8)), new Vector2(dir * U(80, 260), -U(220, 380)) * (tH / 150f), U(3f, 4.6f) * tH / 150f,
                        (i & 1) == 0 ? KdTruoc : KdTren, KdBen, foeFeet.y + U(-4, 10), (i & 1) == 0 ? Front : Back);
                CvBui(foeFeet + new Vector2(-dir * 0.2f * tH, 0), new Vector2(dir * U(30, 70), -U(20, 40)), 0.13f * tH, Back, true, 1.2f);
                WExtra(cham, 3, 240);
            });
            // nhát 2: khối to trồi sau lưng đối thủ
            var sau = foeFeet + new Vector2(dir * 0.3f * tH, -0.07f * tH);
            At(L + 0.18f, () =>
            {
                var k = KdMoi(sau, 0.44f * tH * kk, 0.86f * tH * kk, -dir * 0.14f, Back);
                k.tLen = 0.06f;
                k.giu = 0.46f;
                k.tLun = 0.24f;
                KhoiTroi(k, 0.85f, 2);
            });
            At(L + 0.24f, () =>
            {
                var cham = foeBody + new Vector2(dir * 0.2f * tH, -0.04f * tH);
                Shake?.Invoke(0.35f);
                DanhTrung?.Invoke(cham, 0.6f);
                Nhip?.Invoke("huc", 0.75f, 1.08f);
                ToChop(cham, 0.26f * tH);
                for (int i = 0; i < 2; i++)
                    ToSoiCum(cham + new Vector2(U(-6, 6), -0.3f * tH), new Vector2(-dir * U(60, 180), -U(200, 320)) * (tH / 150f), U(2.8f, 4f) * tH / 150f, KdTren, KdTruoc,
                        foeFeet.y + U(-6, 8), (i & 1) == 0 ? Front : Back);
            });
            return L;
        }

        // ================= CỘT ĐÁ RƠI (2026-12-01, chiêu cuối) =================
        // Ảnh cột của rig (Resources/hat_de_2/hat_de_2_tt_cot.png: mảnh "cot" của rig xoay đứng, đầu sứt ở trên; AolaImport nhập tên có "_tt_"
        // thành sprite). Chưa có ảnh thì cột mảng liền cùng dáng (CotMang). Cột rơi thẳng từ ngoài màn theo trục của nó (nhanh dần), hai bóng nhoè
        // + vệt tốc độ phía sau, chỗ rơi có vòng sẫm báo trước 0,18 s; cắm đất: lún nhẹ rồi nảy, chớp, rung, đá + đất văng, bụi, nứt, vòng sóng đất;
        // đứng tới lúc vỡ: tảng đá rêu + dăm rơi, bụi, cột mờ đi.
        const string CotKey = "hat_de_2_tt_cot";
        static readonly Color CotDa = C(184, 186, 160), CotDa2 = C(146, 148, 124), CotRe = C(158, 104, 58), CotRe2 = C(122, 78, 44), CotChoi = C(132, 196, 70);
        Sprite cotAnh;
        float cotThu = -9;

        Sprite CotAnh()
        {
            if (cotAnh) return cotAnh;
            if (T - cotThu < 2f) return null;                    // chưa nhập ảnh: thử lại sau 2 giây sân, không nạp mỗi khung
            cotThu = T;
            cotAnh = PokiClash.Game.ContentPacks.Get<Sprite>(CotKey);
            if (!cotAnh) cotAnh = Resources.Load<Sprite>("hat_de_2/" + CotKey);
            return cotAnh;
        }

        // một cột: đáy ở day, dài len, góc ang (độ, ngược kim đồng hồ trên màn hình)
        void VeCot(List<Item> buf, int g, float layer, Vector2 day, float len, float ang, float alpha)
        {
            if (alpha < 0.03f || len < 4) return;
            float r = ang * Mathf.Deg2Rad;
            var up = new Vector2(-Mathf.Sin(r), -Mathf.Cos(r));
            var sp = CotAnh();
            if (sp != null)
            {
                Put(buf, g, layer, sp, Color.white, day + up * (0.5f * len), len, sp.rect.width / Mathf.Max(1, sp.rect.height), ang, alpha);
                return;
            }
            CotMang(g, 20 + day.y * 0.02f + 0.0065f, day, len, up, alpha); // mảng xếp theo chiều sâu cùng khối đất
        }

        // cột mảng liền (chưa có ảnh của rig): thân đá xám lục, mặt bên sẫm, hai đầu vành rộng (đầu trên sứt), hai đai rễ nâu, chồi lá
        static readonly Vector2[] CotVien =
        {
            new Vector2(-0.19f, 0), new Vector2(0.19f, 0), new Vector2(0.19f, 0.1f), new Vector2(0.15f, 0.1f), new Vector2(0.15f, 0.9f),
            new Vector2(0.19f, 0.9f), new Vector2(0.19f, 1f), new Vector2(0.06f, 1f), new Vector2(0.03f, 0.965f), new Vector2(-0.05f, 1f),
            new Vector2(-0.19f, 1f), new Vector2(-0.19f, 0.9f), new Vector2(-0.15f, 0.9f), new Vector2(-0.15f, 0.1f), new Vector2(-0.19f, 0.1f),
        };

        void CotMang(int g, float L0, Vector2 day, float len, Vector2 up, float alpha)
        {
            var rt = new Vector2(-up.y, up.x);                   // sang phải màn hình khi cột đứng thẳng
            Vector2 Q(float x, float y) => day + rt * (x * len) + up * (y * len);
            int s0 = mp.Count;
            for (int i = 0; i < CotVien.Length; i++) mp.Add(Q(CotVien[i].x, CotVien[i].y));
            MSolid(g, L0, s0, CotVien.Length, CotDa, alpha, Mathf.Clamp(0.016f * len, 1.8f, 3f));
            int s1 = mp.Count;                                   // mặt bên phải (sẫm)
            mp.Add(Q(0.05f, 0.1f)); mp.Add(Q(0.15f, 0.1f)); mp.Add(Q(0.15f, 0.9f)); mp.Add(Q(0.05f, 0.9f));
            MFill(g, L0 + 0.002f, s1, 4, CotDa2, alpha, false);
            for (int e = 0; e < 2; e++)                          // hai vành: mặt bên + đường chỉ
            {
                float y0 = e == 0 ? 0 : 0.9f;
                int s2 = mp.Count;
                mp.Add(Q(0.07f, y0)); mp.Add(Q(0.19f, y0)); mp.Add(Q(0.19f, y0 + 0.1f)); mp.Add(Q(0.07f, y0 + 0.1f));
                MFill(g, L0 + 0.003f, s2, 4, CotDa2, alpha, false);
                kdP.Clear();
                kdP.Add(Q(-0.18f, y0 + 0.05f));
                kdP.Add(Q(0.18f, y0 + 0.05f));
                KdNet(g, L0 + 0.006f, kdP, 1.3f, Ink, alpha);
            }
            kdP.Clear();
            kdP.Add(Q(0.05f, 0.1f));
            kdP.Add(Q(0.05f, 0.9f));
            KdNet(g, L0 + 0.006f, kdP, 1.5f, Ink, alpha);
            for (int e = 0; e < 2; e++)                          // hai đai rễ quấn
            {
                float y = e == 0 ? 0.32f : 0.68f, d = 0.045f;
                int s3 = mp.Count;
                mp.Add(Q(-0.17f, y - d)); mp.Add(Q(0f, y - d * 0.4f)); mp.Add(Q(0.17f, y - d * 1.4f)); mp.Add(Q(0.18f, y + d * 0.6f));
                mp.Add(Q(0f, y + d * 1.4f)); mp.Add(Q(-0.18f, y + d));
                MSolid(g, L0 + 0.008f, s3, 6, (e & 1) == 0 ? CotRe : CotRe2, alpha, 1.6f);
                int s4 = mp.Count;                               // chồi lá bên phải đai
                var la = Q(0.24f, y + 0.02f);
                mp.Add(Q(0.17f, y)); mp.Add(la + up * (0.03f * len)); mp.Add(la + rt * (0.06f * len)); mp.Add(la - up * (0.025f * len));
                MSolid(g, L0 + 0.01f, s4, 4, CotChoi, alpha, 1.3f);
            }
        }

        // bản đồ cột thêm quanh đối thủ: (về phía kẻ đánh, gần máy hơn) theo chiều cao đối thủ, z = dài cột / chiều cao đối thủ
        static readonly Vector3[] CotO2 =
        {
            new Vector3(-0.60f, -0.10f, 1.12f), new Vector3(0.66f, -0.14f, 1.05f), new Vector3(-0.98f, 0.14f, 1.0f), new Vector3(0.05f, -0.26f, 1.22f),
            new Vector3(0.95f, 0.16f, 0.98f), new Vector3(-0.32f, -0.40f, 1.18f), new Vector3(-0.60f, 0.24f, 1.02f), new Vector3(0.42f, -0.42f, 1.2f),
        };
        static readonly Vector3[] CotO1 = { new Vector3(-0.56f, -0.10f, 0.92f), new Vector3(0.52f, -0.20f, 0.95f) };

        // MỘT CỘT RƠI: chan (chỗ cắm), len (dài), ang (nghiêng, độ), tRoi (giây rơi), tCham / tVo (giây kể từ lúc gọi: cắm, vỡ), manh (cỡ cú cắm
        // 0..1), gan (cắm sát đối thủ: đối thủ giật), khung (khựng sân lúc cắm)
        void CotRoi(Vector2 chan, float len, float ang, float tRoi, float tCham, float tVo, float manh, bool gan, float khung, int g, Vector2 foeBody,
            float tH)
        {
            float r = ang * Mathf.Deg2Rad;
            var up = new Vector2(-Mathf.Sin(r), -Mathf.Cos(r));
            float quang = chan.y + len + 90;                    // từ ngoài mép trên màn
            float tDau = Mathf.Max(0, tCham - tRoi);
            tRoi = tCham - tDau;
            At(Mathf.Max(0, tCham - 0.18f), () =>                // vòng sẫm báo trước chỗ rơi
            {
                var bao = new P { pos = chan + new Vector2(0, 2), life = 0.2f, group = Floor, sz = 0.26f * len };
                bao.draw = (q, k, buf) => Put(buf, Floor, 1, S("ell"), C(70, 54, 40), q.pos, 1.3f * q.sz * (0.35f + 0.65f * k), 3, 0, 0.1f + 0.2f * k);
                Add(bao);
            });
            float layer = 28 + chan.y * 0.004f;
            At(tDau, () =>
            {
                var p = new P { pos = chan, life = tVo - tDau + 0.14f, group = g, sz = len };
                p.draw = (q, k, buf) =>
                {
                    float t = q.age;
                    if (t < tRoi)                                // rơi: nhanh dần theo trục cột, bóng nhoè + vệt tốc độ
                    {
                        float u = t / Mathf.Max(0.01f, tRoi), e = Mathf.Pow(u, 1.7f);
                        var day = chan + up * (quang * (1 - e));
                        VeCot(buf, g, layer, day + up * (0.16f * len), len, ang, 0.28f);
                        VeCot(buf, g, layer, day + up * (0.34f * len), len, ang, 0.13f);
                        VeCot(buf, g, layer + 0.01f, day, len, ang, 1);
                        for (int j = 0; j < 3; j++)
                            VetPut(buf, g, layer - 0.01f, false, C(250, 244, 226), day + up * ((1.1f + 0.18f * j) * len) + new Vector2(-up.y, up.x) * ((j - 1) * 0.12f * len),
                                -up, (0.55f - 0.1f * j) * len, 2.2f, 0.55f);
                        return;
                    }
                    float s = t - tRoi, lun = s < 0.05f ? 0.05f * len * Mathf.Sin(Mathf.PI * s / 0.05f) : 0;
                    float a = 1 - SmoothStep(tVo - tDau, tVo - tDau + 0.14f, t);
                    var rung = s < 0.25f ? new Vector2(Mathf.Sin(s * 90) * 1.2f * (1 - s / 0.25f), 0) : Vector2.zero;
                    VeCot(buf, g, layer + 0.01f, chan - up * lun + rung, len, ang, a);
                };
                Add(p);
            });
            At(tCham, () => CotCham(chan, len, manh, gan, khung, g, foeBody, tH));
            At(tVo, () => CotVo(chan, len, up, g));
        }

        // cột cắm đất: chớp ở chân, rung, sỏi đá + đất văng hai bên, bụi hai bên chân, hai vết nứt toả, vòng cung đất, vòng sóng đất (cú mạnh)
        void CotCham(Vector2 chan, float len, float manh, bool gan, float khung, int g, Vector2 foeBody, float tH)
        {
            float sc = len / 150f;
            Shake?.Invoke(0.22f + 0.45f * manh);
            if (khung > 0) Khung?.Invoke(khung);
            Nhip?.Invoke("cot", 0.7f + 0.3f * manh, U(0.92f, 1.06f));
            if (gan) DanhTrung?.Invoke(foeBody, 0.45f + 0.35f * manh);
            ToChop(chan + new Vector2(0, -0.05f * len), (0.26f + 0.12f * manh) * len, Front, 0.11f);
            CungDat(chan + new Vector2(0, 2), 0.08f * len, (0.6f + 0.25f * manh) * len, 0.42f, CungC, 0.06f * len);
            if (manh >= 0.5f) ToVong(chan, (0.7f + 0.3f * manh) * len, 0.45f);
            VetDat(chan + new Vector2(0, 3), 0.36f * len, 0.9f);
            for (int i = 0, nn = manh >= 0.5f ? 2 : 1; i < nn; i++)        // vết nứt toả (tám cột của dạng 2: một vết mỗi cột cho nhẹ lưới)
            {
                float an = (i == 0 ? Mathf.PI : 0) + U(-0.5f, 0.5f);
                ToNut(chan + new Vector2((i == 0 ? -0.1f : 0.1f) * len, 1), chan + new Vector2(Mathf.Cos(an), 0.35f * Mathf.Sin(an)) * U(0.45f, 0.7f) * len, 0.12f,
                    Mathf.Clamp(sc, 0.6f, 1.4f));
            }
            for (int i = 0; i < 2; i++)
            {
                float sd = i == 0 ? -1 : 1;
                CvBui(chan + new Vector2(sd * 0.16f * len, U(-3, 2)), new Vector2(sd * U(90, 180), -U(20, 45)) * Mathf.Sqrt(sc), U(0.085f, 0.11f) * len, i == 0 ? Back : g,
                    true, 1.15f);
            }
            int n = manh >= 0.5f ? 4 : 2;
            for (int i = 0; i < n; i++)
            {
                float sd = (i & 1) == 0 ? -1 : 1;
                ToSoiCum(chan + new Vector2(sd * U(0.05f, 0.15f) * len, -U(3, 10)), new Vector2(sd * U(100, 260), -U(260, 420)) * Mathf.Sqrt(sc),
                    U(2.8f, 4.4f) * Mathf.Sqrt(sc) * (0.85f + 0.3f * manh), (i % 3) == 0 ? CotDa : (i % 3) == 1 ? KdTruoc : KdTren, (i & 1) == 0 ? CotDa2 : KdBen,
                    chan.y + U(-2, 8), (i & 1) == 0 ? g : Back);
            }
            if (manh >= 0.5f)
                for (int i = 0; i < 2; i++)
                {
                    float sd = i == 0 ? -1 : 1;
                    Thach(chan + new Vector2(sd * 0.12f * len, -0.06f * len), new Vector2(sd * U(140, 260), -U(260, 380)) * Mathf.Sqrt(sc), U(0.9f, 1.2f), U(0.05f, 0.07f) * len,
                        chan.y + U(-2, 10), i == 0 ? Back : g, i == 0);
                }
        }

        // cột vỡ: cột mờ đi trong ba cụm bụi phủ dọc thân (chân, giữa, đầu), ba tảng đá rêu nhỏ rời thân rơi nảy, dăm đá, rung nhẹ (nhát trúng
        // phụ của thẻ). Bản đầu bốn tảng to + sáu dăm mỗi cột: tám cột vỡ rải đầy đốm xám trên đất
        void CotVo(Vector2 chan, float len, Vector2 up, int g)
        {
            float sc = len / 150f;
            Shake?.Invoke(0.18f);
            for (int i = 0; i < 3; i++)
            {
                var at = chan + up * (len * (0.25f + 0.25f * i)) + new Vector2(U(-0.06f, 0.06f) * len, 0);
                Thach(at, new Vector2(U(-150, 150), -U(60, 180)) * Mathf.Sqrt(sc), U(0.55f, 0.75f), U(0.035f, 0.055f) * len, chan.y + U(-4, 10), (i & 1) == 0 ? g : Back, i == 0);
            }
            for (int i = 0; i < 3; i++)
                DaVun(chan + up * (len * U(0.15f, 0.85f)), new Vector2(U(-200, 200), -U(80, 240)) * Mathf.Sqrt(sc), U(0.4f, 0.6f), U(2.6f, 4f));
            CvBui(chan + up * (0.62f * len), new Vector2(U(-30, 30), -U(30, 60)), 0.12f * len, g, true, 1.15f);
            CvBui(chan + up * (0.28f * len), new Vector2(U(-30, 30), -U(20, 40)), 0.12f * len, g, true, 1.1f);
            CvBui(chan + new Vector2(0, -2), new Vector2(U(-40, 40), -U(15, 30)), 0.1f * len, Back, true, 1.1f);
        }

        // SÓNG ĐẤT quanh chỗ cột lớn cắm: n khối đất nhỏ trồi trên vòng elip bán kính R (bỏ cung ngay trước mặt đối thủ để khỏi che chân nó),
        // nghiêng ra ngoài, lần lượt 0,025 s; giữ tới hetGiu (giây kể từ lúc gọi) rồi rút
        static readonly float[] SongGoc = { 160, 205, 248, 292, 336, 20 };

        void KdSong(Vector2 tam, float R, int n, float tH, float kk, Vector2 casterFeet, Vector2 foeFeet, float hetGiu)
        {
            for (int i0 = 0; i0 < n; i0++)
            {
                int i = i0;
                At(0.02f + 0.025f * i, () =>
                {
                    float a = SongGoc[i % SongGoc.Length] * Mathf.Deg2Rad + U(-0.12f, 0.12f);
                    var at = tam + new Vector2(Mathf.Cos(a) * R * U(0.9f, 1.1f), Mathf.Sin(a) * R * 0.34f);
                    var k = KdMoi(at, U(0.16f, 0.24f) * tH * kk, U(0.2f, 0.32f) * tH * kk, Mathf.Sign(at.x - tam.x) * U(0.18f, 0.32f), KdNhom(at, casterFeet, foeFeet));
                    k.tLen = 0.07f;
                    k.giu = Mathf.Max(0.12f, hetGiu - (0.02f + 0.025f * i) - k.tLen);
                    k.tLun = 0.2f;
                    KhoiTroi(k, 0.5f, 1, 1, false);
                });
            }
        }

        // THẦN TRỤ GIÁNG THẾ (chiêu cuối dạng 2; manh < 1: TIỂU TRỤ GIÁNG của dạng 1). Gồng: lá xung quanh bị hút xoáy vào lõi pha lê, bụi dưới
        // chân. 2026-12-01: dạng 2 gọi TÁM CỘT ĐÁ rơi liên tục (lúc trúng − 0,86 → − 0,12, mỗi 0,105 s) quanh / sau lưng đối thủ, rồi cột khổng lồ
        // của rig (lớn nhất) giáng đúng lúc trúng; dạng 1 hai cột rơi nhanh (− 0,30, − 0,15), cột của rig là cột thứ ba. Cú cắm của rig: rung màn,
        // chớp màn, khựng, hai vòng cung đất, vòng sóng đất, năm vết nứt toả, đá vỡ to, bụi lan, SÓNG ĐẤT (vòng khối đất trồi nghiêng ra ngoài);
        // dạng 2 thêm lá rơi, bụi lúc bắt cột về tay. Các cột thêm vỡ ở nhát 2, 3 của thẻ (lúc trúng + 0,33 / + 0,66).
        public float NTruGiang(Vector2 casterFeet, float casterH, Vector2 foeFeet, Vector2 foeBody, float tH, float lead, float manh = 1)
        {
            MocSang();
            float L = Mathf.Max(0.9f, lead);
            bool lon = manh >= 1;
            float tTu = Mathf.Max(0.04f, L - (lon ? 1.02f : 0.88f)), tGiang = Mathf.Max(tTu + 0.1f, L - 0.22f);
            float dir = foeFeet.x >= casterFeet.x ? 1 : -1;
            var loi = casterFeet + new Vector2(dir * 0.04f * casterH, -(lon ? 0.42f : 0.3f) * casterH); // lõi pha lê
            var cam = foeFeet + new Vector2(-dir * (lon ? 0.18f : 0.12f) * tH, 0); // chân cột của rig (hơi lệch về phía trước đối thủ, như rig)
            // gồng: lá và vệt gió bị hút xoắn vào lõi, nhanh dần, nhập vào lõi; mật độ tăng dần
            At(tTu, () => GatherLa(t => loi, 0, tGiang - tTu - 0.04f, 0.9f * casterH, lon ? 40 : 28));
            At(tTu, () => CungDat(casterFeet + new Vector2(0, 2), 0.12f * casterH, 0.66f * casterH, 0.45f, W[2], 0.06f * casterH));
            Every(tTu, tGiang, 4, x =>
                CvBui(casterFeet + new Vector2(U(-0.45f, 0.45f) * casterH, U(-4, 2)), new Vector2(U(-40, 40), -U(50, 100)), U(0.06f, 0.08f) * casterH, Back));
            // cột thêm rơi (cột đá của tướng triệu hồi)
            var bang = lon ? CotO2 : CotO1;
            for (int i = 0; i < bang.Length; i++)
            {
                var o = bang[i];
                var chan = foeFeet + new Vector2(-dir * o.x * tH, o.y * tH);
                float tc = lon ? L - 0.86f + 0.105f * i : L - (i == 0 ? 0.3f : 0.15f);
                float tv = L + ((i & 1) == 0 ? 0.33f : 0.66f);
                bool gan = Mathf.Abs(o.x) < (lon ? 0.5f : 0.75f);      // cột cắm sát đối thủ: nó giật (dạng 2 chỉ ba cột giữa cho khỏi giật liên hồi)
                CotRoi(chan, o.z * tH, U(-7, 7), lon ? 0.13f : 0.12f, tc, tv, lon ? 0.35f : 0.85f, gan, lon ? 0 : (i == 0 ? 0.06f : 0), chan.y > foeFeet.y ? Front : Back,
                    foeBody, tH);
            }
            // bóng báo trước dưới chân cột của rig
            At(tGiang, () =>
            {
                float R = (lon ? 0.7f : 0.45f) * tH;
                var bong = new P { pos = cam + new Vector2(0, 2), life = L - tGiang + 0.1f, group = Floor, sz = R };
                bong.draw = (q, k, buf) => Put(buf, Floor, 1, S("ell"), C(46, 40, 34), q.pos, 1.4f * q.sz * (0.3f + 0.7f * k), 3, 0, 0.18f + 0.32f * k);
                Add(bong);
            });
            // cột của rig cắm: cú lớn nhất
            At(L, () =>
            {
                Shake?.Invoke(lon ? 1f : 0.75f);
                Khung?.Invoke(lon ? 0.14f : 0.1f);
                FlashScreen?.Invoke(lon ? KdKem : new Color(KdKem.r, KdKem.g, KdKem.b, 0.22f));
                DanhTrung?.Invoke(foeBody, lon ? 1 : 0.8f);
                CungDat(cam + new Vector2(0, 2), 0.18f * tH, (lon ? 1.35f : 0.95f) * tH, 0.55f, CungC, (lon ? 0.13f : 0.1f) * tH);
                CungDat(cam + new Vector2(0, 2), 0.1f * tH, (lon ? 0.9f : 0.62f) * tH, 0.45f, KdCuc, (lon ? 0.08f : 0.06f) * tH, 5);
                ToVong(cam, (lon ? 1.5f : 1.05f) * tH, 0.5f);
                VetDat(cam + new Vector2(0, 3), (lon ? 0.7f : 0.5f) * tH, 1.1f);
                for (int i = 0, nn = lon ? 5 : 4; i < nn; i++)        // vết nứt toả quanh chân cột
                {
                    float an = 6.2832f * (i + U(0.15f, 0.85f)) / nn;
                    var d = new Vector2(Mathf.Cos(an), 0.38f * Mathf.Sin(an));
                    ToNut(cam + d * (0.12f * tH), cam + d * (U(0.7f, 1.05f) * (lon ? 1.2f : 0.9f) * tH), 0.16f, Mathf.Clamp(tH / 150f * (lon ? 1.2f : 1f), 0.7f, 1.6f));
                }
                CvDaNo(cam + new Vector2(0, -0.12f * tH), foeFeet, tH, (lon ? 0.3f : 0.22f) * tH, dir);
                for (int i = 0, nb = CvSo(lon ? 6 : 4); i < nb; i++)
                {
                    float sd = i == 5 ? 0 : (i & 1) == 0 ? 1 : -1;
                    CvBui(cam + new Vector2(sd * U(0.1f, 0.42f) * tH, U(-6, 3)), new Vector2(sd * U(110, 260), -U(10, 45)), U(0.12f, 0.17f) * tH * (lon ? 1 : 0.85f),
                        i < 4 ? Back : Front, true, 1.2f);
                }
                ToChop(foeBody + new Vector2(0, -0.05f * tH), 0.38f * tH);
                WExtra(foeBody, lon ? 6 : 3, 320);
                KdSong(cam, (lon ? 0.95f : 0.75f) * tH, lon ? 6 : 4, tH, lon ? 1 : 0.85f, casterFeet, foeFeet, lon ? 0.62f : 0.55f);
            });
            if (lon)
            {
                Every(L + 0.06f, L + 0.6f, 22, x =>
                    LaRoi(foeFeet + new Vector2(U(-0.6f, 0.6f) * tH, -U(0.4f, 1.0f) * tH), new Vector2(U(-50, 50), U(10, 50)), U(0.6f, 0.9f), U(3.6f, 5.6f),
                        U(0, 1) < 0.5f ? Back : Front));
                At(L + 0.98f, () => // bắt cột về tay
                {
                    Shake?.Invoke(0.2f);
                    for (int i = 0, nb = CvSo(3); i < nb; i++)
                    {
                        float sd = i == 2 ? 0 : i == 0 ? -1 : 1;
                        CvBui(casterFeet + new Vector2(sd * U(0.1f, 0.3f) * casterH, U(-4, 2)), new Vector2(sd * U(60, 140), -U(20, 45)), U(0.08f, 0.11f) * casterH, Back,
                            true, 1.2f);
                    }
                });
            }
            return L;
        }
    }
}

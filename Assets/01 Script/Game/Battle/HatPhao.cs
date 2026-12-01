// Bộ THÚ GIÁP PHÁO (2026-11-17, suất ung_thep ải 60 đảo Kim; rig ArtGen/Spine/thu_phao_rig.py trên rig gốc monster_3629): dạng 1 thu_phao_1
// (TP_DANG=non: thú non mũ hiệp sĩ tròn), dạng 2 thu_phao_2 (thú giáp bạc viền vàng mũ hiệp sĩ); ghi chú ArtGen/Spine/inbox/thu_phao_ghichu.md.
// Người dùng: đánh thường "giống skill_01, bắn 1 quả đạn sắt gây nổ"; chiêu mana "giống skill_03, bắn nhiều quả đạn pháo lên trời, các quả đó
// tách ra thành các tên lửa nhỏ homing missile tấn công mục tiêu"; chiêu cuối "gồng người, tụ 1 quả cầu năng lượng rất lớn ở họng súng rồi bắn
// vào địch, gây giật, giống skill_04_1 nhưng epic hơn và impact hơn".
// Đi đường "n_" (StageView.PreFx / AtkFx → PlayNuoc: phát lúc clip BẮT ĐẦU, `lead` = giờ trúng của clip); mốc là giây clip của rig co theo
// lead; chỗ họng pháo + hướng nòng từng khung là bảng đo ở HatPhaoBang.cs (sinh bằng ArtGen/Spine/thu_phao_do_hat.py: đổi clip hay tỉ lệ rig
// thì chạy lại). Dùng lại hạt chung của HatRobot.cs (cầu năng lượng, hạt hút, chớp, vòng, tia, hơi xì, tên lửa Bézier, phụt miệng ống, nổ tên
// lửa) và tia sét Set() của HatRong.cs.
// - n_phao_ban1 / n_phao_ban (đòn thường): họng nháy sáng một nhịp; BẮN: chớp lửa + phụt lửa khói ở họng theo hướng nòng, vòng, tia, rung;
//   ĐẠN SẮT (quả cầu sắt sẫm viền mực, xoay) bay vòng cung từ họng xuống đối thủ, vệt khói xám; trúng: nổ lửa đỏ cam, chớp, mảnh, khói.
// - n_phao_mua1 / n_phao_mua (chiêu mana, bản 2 2026-12-01): nòng chĩa trời, xì hơi nạp; 5 phát đúng giờ `ban` của clip: mỗi quả đạn bay
//   VÒNG CUNG trong màn (vệt khói) tới một chỗ trên vòm trời trước / trên đầu đối thủ, NỔ GIỮA TRỜI (chớp, khối nổ tròn, vòng, tia, nửa vỏ
//   sắt văng rơi, khói đọng), từ khối nổ 2 / 3 tên lửa nhỏ NỞ RA toả quạt rồi bẻ lái homing lao vào đối thủ, mỗi quả nổ lửa; sau loạt cuối nổ
//   lớn, sóng đất, khói.
// - n_phao_cau1 / n_phao_cau (chiêu cuối): GỒNG: cầu năng lượng vàng lớn dần ở họng pháo, hạt hút từ xa, lưỡi năng lượng liếm, cung điện xoáy,
//   tia sét lách tách quanh cầu, sỏi dưới chân bay lên, bụi xoáy, ba nhịp nạp (nhịp cuối chớp + rung); BẮN: chớp lớn, hai vòng sóng ở họng,
//   hơi xì giật lùi, bụi trượt dưới chân, chớp màn; cầu lao thẳng tới đối thủ (đuôi năng lượng, tia sét); trúng: chớp màn, nổ năng lượng rất
//   lớn, cột năng lượng, sóng đất, nứt đất, đá, khói; GIẬT ĐIỆN: sét đánh lách tách quanh đối thủ ~0,9 s.
using System;
using UnityEngine;

namespace PokiClash
{
    public sealed partial class HatLua
    {
        static readonly Color PfSat = C(78, 82, 96), PfSatSang = C(150, 156, 172);   // sắt sáng hơn (2026-11-18: hợp sân cát sáng)
        static readonly Color[] PfKhoi = { C(150, 146, 146), C(170, 167, 166), C(196, 193, 190), C(222, 219, 216) };

        sealed class PfBang
        {
            public float[] amx, amy, ahx, ahy, cmx, cmy, chx, chy, smx, smy, shx, shy;
        }

        static PfBang pf1, pf2;

        static PfBang PfLay(int dang) =>
            dang == 1
                ? (pf1 ??= new PfBang
                {
                    amx = Pf1AMX, amy = Pf1AMY, ahx = Pf1AHX, ahy = Pf1AHY, cmx = Pf1CMX, cmy = Pf1CMY, chx = Pf1CHX, chy = Pf1CHY, smx = Pf1SMX,
                    smy = Pf1SMY, shx = Pf1SHX, shy = Pf1SHY
                })
                : (pf2 ??= new PfBang
                {
                    amx = Pf2AMX, amy = Pf2AMY, ahx = Pf2AHX, ahy = Pf2AHY, cmx = Pf2CMX, cmy = Pf2CMY, chx = Pf2CHX, chy = Pf2CHY, smx = Pf2SMX,
                    smy = Pf2SMY, shx = Pf2SHX, shy = Pf2SHY
                });

        static Vector2 PfMau(float[] xs, float[] ys, float t)
        {
            float f = Mathf.Max(0, t) / PfDt;
            int i = Mathf.Clamp((int)f, 0, xs.Length - 1), j = Mathf.Min(i + 1, xs.Length - 1);
            float w = Mathf.Clamp01(f - i);
            return new Vector2(Mathf.Lerp(xs[i], xs[j], w), Mathf.Lerp(ys[i], ys[j], w));
        }

        // ---------------------------------------------------------------- hạt riêng

        // ĐẠN SẮT: quả cầu sắt sẫm viền mực, một mảng sắt sáng hơn lệch trên (tô phẳng, không bóng loáng), xoay; bám tam(giờ sân)
        P PfDan(Func<float, Vector2> tam, float r, float life, int group = Front)
        {
            var p = new P { pos = tam(T), life = life, group = group, seed = rng.Next(4), sz = r, ph = U(0, 360) };
            p.upd = (z, dt, s) =>
            {
                z.pos = tam(s.T);
                z.vel = Vector2.zero;
            };
            p.draw = (z, k, buf) =>
            {
                float a = z.ph + z.age * 420;
                Put(buf, z.group, 26, S("solid_" + (z.seed & 3)), RbMuc, z.pos, 2 * z.sz + 5, 1, a);
                Put(buf, z.group, 26.2f, S("blob_" + (z.seed & 3)), PfSat, z.pos, 2 * z.sz, 1, a);
                Put(buf, z.group, 26.4f, S("blob_" + ((z.seed + 1) & 3)), PfSatSang, z.pos + new Vector2(-0.28f, -0.3f) * z.sz, 0.75f * z.sz, 1, a);
            };
            return Add(p);
        }

        // vệt khói sau đạn / quả pháo: một cụm khói xám hai tông một múi (2026-11-18; gọi theo QUÃNG bay qua KmDuoi để đuôi liền)
        void PfVet(Vector2 c, float sz, float doi = 1)
        {
            KmKhoi(c + U2(-1.5f, 1.5f), new Vector2(U(-10, 10), U(-20, -4)), U(1.05f, 1.3f) * sz, U(0.45f, 0.65f) * doi, Back, 0.5f, 0, KmXam, 0, true);
        }

        // đuôi khói liền của đạn bay theo bay(giờ sân) trong dur giây
        // khung vẽ sẵn (2026-11-19, người dùng: "đạn ... nên thêm trail smoke vào"): có khung "khoi" thì vệt khói đuôi KmDuoiKhoi (cụm cao
        // ~3 cỡ đạn × hệ số thưa, 24 cụm/giây × doi) thay chuỗi khói một múi, không để cả hai
        void PfDuoi(Func<float, Vector2> bay, float dur, float sz, float doi = 1, float thua = 1.6f)
        {
            if (KmDuoiKhoi(bay, dur, 3f * sz * (0.7f + 0.25f * thua) / 1.1f, sz, 24 * doi)) return;
            KmDuoi(bay, dur, thua * sz, (pt, ud) => PfVet(pt - ud * sz, sz * (0.7f + 0.25f * thua), doi));
        }

        // khói phụt ở họng pháo theo hướng nòng: cụm khói xám hai tông nhiều múi nở ra, tách cụm rồi tan (2026-11-18)
        void PfKhoiHong(Vector2 m, Vector2 ax, float sc, int n)
        {
            for (int i = 0; i < n; i++)
                KmKhoi(m + ax * U(4, 16) * sc, ax * U(60, 160) * sc + new Vector2(U(-40, 40), -U(20, 60)) * sc, U(15, 21) * sc, U(0.65f, 0.95f), Front, 0.6f,
                    i == 0 ? 2 : 0, KmXam, 0, i > 1);
        }

        // tia sét ngắn lách tách quanh tâm c, bán kính r0 → r1
        void PfSetQuanh(Vector2 c, float r0, float r1, float day, float life = 0.12f)
        {
            float a = U(0, 6.28f);
            var o = new Vector2(Mathf.Cos(a), Mathf.Sin(a));
            Set(c + o * r0, c + o * r1 + U2(-0.2f, 0.2f) * r1, day, 0.25f * (r1 - r0), life, false);
        }

        // ---------------------------------------------------------------- ba đòn

        // ĐÒN THƯỜNG: bắn một quả đạn sắt vòng cung từ họng pháo, nổ ở đối thủ. dang: 1 / 2. Trả giây tới lúc chạm (= lead).
        public float NPhaoBan(Vector2 casterFeet, float casterH, Vector2 foeFeet, Vector2 foeBody, float tH, float lead, int dang)
        {
            float dir = foeFeet.x >= casterFeet.x ? 1 : -1;
            float L0 = Mathf.Max(0.3f, lead), k = L0 / PfALead, T0 = T;
            var B = PfLay(dang);
            float manh = dang == 1 ? 0.85f : 1f;
            Vector2 San(Vector2 v) => casterFeet + new Vector2(dir * v.x * casterH, -v.y * casterH);
            Vector2 Huong(Vector2 v) => Unit(new Vector2(dir * v.x, -v.y));
            float tBan = PfABan * k;
            float R = Mathf.Clamp(0.07f * casterH, 7, 16) * manh;
            var S0 = San(PfMau(B.amx, B.amy, PfABan));
            var d0 = Huong(PfMau(B.ahx, B.ahy, PfABan));
            var tgt = foeBody + new Vector2(-dir * 0.05f * tH, -0.04f * tH);
            float xa = Mathf.Max(60, (tgt - S0).magnitude);
            var Cc = S0 + d0 * xa * 0.55f;                     // rời họng theo hướng nòng rồi vòng xuống đối thủ

            Vector2 Bay(float t)
            {
                float x = Mathf.Clamp01((t - T0 - tBan) / Mathf.Max(0.05f, L0 - tBan));
                float u = 1 - x;
                return u * u * S0 + 2 * u * x * Cc + x * x * tgt;
            }

            // nạp: họng nháy sáng một nhịp, khói mỏng
            At(Mathf.Max(0.02f, tBan - 0.14f * k), () =>
            {
                var m = San(PfMau(B.amx, B.amy, PfABan - 0.14f));
                RbVong(m, 0.14f, 0.3f * R, 1.3f * R, RbNang[2]);
                RbTia(m, 0.4f * R, 4, 90, 160, 60);
            });
            // BẮN: chớp, phụt lửa + khói ở họng theo nòng, vòng, tia, rung
            At(tBan, () =>
            {
                Shake?.Invoke(0.16f * manh);
                RbChop(S0 + d0 * R, 2.8f * R, Front, 0.1f);
                RbPhut(S0, d0, 2.2f * manh);
                PfKhoiHong(S0, d0, manh, 4);
                RbVong(S0, 0.2f, R, 2.8f * R, RbNang[2]);
                for (int i = 0; i < 6; i++) Spark(S0, d0 + U2(-0.6f, 0.6f), U(220, 380));
            });
            // bay: đạn sắt xoay, vệt khói
            At(tBan, () => PfDan(Bay, R, L0 - tBan + 0.02f));
            At(tBan + 0.02f, () => PfDuoi(Bay, L0 - tBan - 0.02f, R));
            // trúng: bông va chạm theo hướng bay + nổ KR5 lửa đỏ cam (lõi sau tướng, khói hai tông tách cụm, vòng cung, vệt cháy)
            At(L0, () =>
            {
                var th0 = Th;
                Th = RbLuaTh;
                Shake?.Invoke(0.3f * manh);
                var dv = Unit(Bay(T0 + L0) - Bay(T0 + L0 - 0.03f));
                KmBong(tgt - dv * 0.05f * tH, -dv, 0.3f * tH * manh, 0.12f, KmLua);
                KmNo(tgt, new Vector2(tgt.x, foeFeet.y), tH, 0.65f * manh, "luat", dir);
                Th = th0;
            });
            return L0;
        }

        // MẢNH VỎ ĐẠN: nửa vỏ sắt (bầu dục dẹt viền mực) văng ra từ chỗ quả pháo nổ, xoay, rơi theo trọng lực, nhỏ dần rồi tắt
        void PfVoDan(Vector2 c, Vector2 d, float r, float sp)
        {
            var p = new P
            {
                pos = c + d * r * 0.5f, vel = d * sp, acc = new Vector2(0, 700), drag = 1.2f, life = U(0.55f, 0.8f), group = Front, seed = rng.Next(4),
                sz = r, ang = U(0, 360), spin = U(-14, 14)
            };
            p.draw = (z, k, buf) =>
            {
                float s = z.sz * (1 - SmoothStep(0.65f, 1, k)), a = z.ang * Mathf.Rad2Deg;
                Put(buf, z.group, 27, S("solid_" + (z.seed & 3)), RbMuc, z.pos, 2 * s + 4, 0.5f, a);
                Put(buf, z.group, 27.2f, S("blob_" + (z.seed & 3)), PfSat, z.pos, 2 * s, 0.5f, a);
                Put(buf, z.group, 27.4f, S("blob_" + ((z.seed + 1) & 3)), PfSatSang, z.pos, 1.1f * s, 0.32f, a);
            };
            Add(p);
        }

        // QUẢ PHÁO NỔ GIỮA TRỜI (2026-12-01, người dùng: "bắn đạn pháo lên trời, đạn nổ nở ra các tên lửa bắn vào mục tiêu"): chớp sao kem, khối nổ
        // tròn (khung "no" đặt tâm khối vào c, không neo đất), vòng sóng, tia lửa toả đều, hai nửa vỏ sắt + mảnh giáp văng rơi, cụm khói xám đọng
        // lại trôi chậm. Không vệt cháy, không sóng đất (nổ trên không). D: cỡ khối nổ (đơn vị sân)
        void PfNoTroi(Vector2 c, float D, float R, float manh)
        {
            var th0 = Th;
            Th = RbLuaTh;
            KmPal();
            Shake?.Invoke(0.07f * manh);
            KmChop(c, 0.55f * D, 0.07f, KmLua);
            // khung "no": vẽ cao 0,75 h, neo đáy quả nổ ở py 0,141 → tâm khối cao hơn neo ~0,27 h; khối lửa rộng ~0,7 khung → h ≈ 1,9 D
            float h = 1.9f * D;
            if (Fb("no", c + new Vector2(0, 0.27f * h), h, Front, 30, 1.35f, U(-10, 10), rng.Next(2) == 0) == null)
            {
                // chưa nhập khung: lưỡi liềm lửa toả đều như cánh hoa + cụm khói (bản hạt)
                for (int i = 0; i < 6; i++)
                {
                    float a = 6.28f * (i + U(-0.3f, 0.3f)) / 6;
                    var d = new Vector2(Mathf.Cos(a), Mathf.Sin(a));
                    KmLiem(c + d * 0.06f * D, d, 0.26f * D, U(300, 460), U(0.2f, 0.28f), KmLua, "luat", Front);
                }
            }
            RbVong(c, 0.2f, 0.35f * D, 1.25f * D, RbNang[1]);
            for (int i = 0; i < 6; i++)
            {
                float a = 6.28f * (i + U(-0.3f, 0.3f)) / 6;
                KmTiaLua(c, new Vector2(Mathf.Cos(a), Mathf.Sin(a)), U(420, 700), U(5, 8), (i & 1) == 0 ? KmLua[4] : KmLua[3]);
            }
            // hai nửa vỏ văng ngược nhau theo một trục ngẫu nhiên, mảnh giáp nhỏ
            float av = U(0, 6.28f);
            var dv = new Vector2(Mathf.Cos(av), Mathf.Sin(av) - 0.3f);
            PfVoDan(c, Unit(dv), 0.95f * R, U(220, 320));
            PfVoDan(c, Unit(-dv + new Vector2(0, -0.6f)), 0.85f * R, U(200, 300));
            Extra(c, 2, 240, Front);
            // khói nổ đọng giữa trời, nở, trôi chậm lên, tan (sau tên lửa)
            KmKhoi(c + U2(-3, 3), new Vector2(U(-14, 14), -U(8, 22)), 0.36f * D, U(0.8f, 1.0f), Back, 0.6f, 1, KmXam, 0.2f);
            Th = th0;
        }

        // CHIÊU MANA (bản 2, 2026-12-01; người dùng: "chiêu mana bắn đạn pháo lên trời nhưng lúc rơi xuống là tên lửa, tôi muốn bạn làm thành bắn
        // đạn pháo lên trời, đạn nổ nở ra các tên lửa bắn vào mục tiêu"). Bản 1 cho quả pháo bay khỏi mép trên màn rồi tách ngoài màn nên chỉ thấy
        // tên lửa từ trên rơi xuống. Bản 2: 5 quả bay VÒNG CUNG trong màn (rời họng theo nòng, vồng lên, chậm dần ở đỉnh) tới 5 chỗ nổ xếp thành
        // vòm trên đầu / trước mặt đối thủ; mỗi quả NỔ GIỮA TRỜI (PfNoTroi), vỏ vỡ, từ khối nổ 2 / 3 tên lửa nhỏ NỞ RA toả quạt (nửa dưới, hơi
        // chếch ngang) rồi bẻ lái homing lao vào đối thủ. Quả đầu chạm đúng lead. Trả giây tới lúc tên lửa đầu tiên chạm (= lead).
        public float NPhaoMua(Vector2 casterFeet, float casterH, Vector2 foeFeet, Vector2 foeBody, float tH, float lead, int dang)
        {
            float dir = foeFeet.x >= casterFeet.x ? 1 : -1;
            float L0 = Mathf.Max(0.6f, lead), k = L0 / PfCLead, T0 = T;
            var B = PfLay(dang);
            float manh = dang == 1 ? 0.85f : 1f;
            int tach = dang == 1 ? 2 : 3;                       // số tên lửa nhỏ mỗi quả
            Vector2 San(Vector2 v) => casterFeet + new Vector2(dir * v.x * casterH, -v.y * casterH);
            Vector2 Huong(Vector2 v) => Unit(new Vector2(dir * v.x, -v.y));
            float R = Mathf.Clamp(0.055f * casterH, 6, 13) * manh;
            float Lt = Mathf.Clamp(0.12f * casterH, 12, 26) * manh; // dài thân tên lửa nhỏ
            float Dn = Mathf.Clamp(0.36f * tH, 34, 64) * manh;      // cỡ khối nổ trên trời (nhỏ hơn nổ kết, to hơn nổ một tên lửa)
            int n = PfCBan.Length;
            // CHỖ NỔ: vòm trên đầu đối thủ, lệch dần về phía người bắn. tx: chỗ trong dải ngang [fMin, fMax] (phần thân đối thủ tính từ nó về
            // phía người bắn); fy: phần khoảng trời `tran` trên đầu nó. Soát hình học hai phía (2026-12-01, toạ độ sân 540 × 464):
            // - mình bắn lên đối thủ đứng xa (trên trái): trên đầu nó chỉ còn ~1 thân tới mép trên sân (y ~24) và bảng máu của nó phủ góc trên
            //   phải từ x ~310, y ≲ 100 → dải 0,05–0,8 thân, `tran` = khoảng tới mép trên − 40, kẹp 0,75 thân;
            // - bên địch bắn xuống (đối thủ đứng thấp hơn hẳn): bảng máu bên địch phủ trời ngay trên đầu mình → dời dải về phía người bắn
            //   (0,4 thân → sát trước thân người bắn 0,4 thân của nó), nổ ở khoảng trời giữa hai con;
            // - ô xem trong hộp chi tiết tướng (gốc toạ độ ở đáy ô, y âm): khoảng trời cố định 0,6 thân.
            float[] tx = { 0.3f, 0.7f, 0.05f, 0.95f, 0.5f };
            float[] fy = { 0.75f, 0.35f, 0.55f, 0.15f, 1f };
            bool tren = foeFeet.y > casterFeet.y + 0.5f * tH;
            float fMin = tren ? 0.4f : 0.05f;
            float fMax = Mathf.Max(fMin, Mathf.Min(0.8f, (Mathf.Abs(foeFeet.x - casterFeet.x) - 0.4f * casterH) / Mathf.Max(1, tH)));
            float dinh = foeFeet.y - tH, tran = dinh > 0 ? Mathf.Clamp(dinh - 40, 0, 0.75f * tH) : 0.6f * tH;

            // nạp: xì hơi ở họng
            At(PfCNap * k, () =>
            {
                var m = San(PfMau(B.cmx, B.cmy, PfCNap));
                RbHoiXi(m, Huong(PfMau(B.chx, B.chy, PfCNap)), 0.9f * manh, 3);
            });

            float tCuoi = L0;
            for (int i = 0; i < n; i++)
            {
                int ii = i;
                float tc = PfCBan[i], ts = tc * k;
                var S0 = San(PfMau(B.cmx, B.cmy, tc));
                var d0 = Huong(PfMau(B.chx, B.chy, tc));
                var Pt = new Vector2(foeFeet.x - dir * (Mathf.Lerp(fMin, fMax, tx[ii % tx.Length]) + U(-0.04f, 0.04f)) * tH,
                    dinh - tran * (fy[ii % fy.Length] + U(-0.06f, 0.06f)));
                // quả pháo bay vòng cung: rời họng theo nòng, điểm lái trên nòng đủ cao cho đỉnh vòm nằm trên chỗ nổ ~0,3 thân (đối thủ đứng dưới
                // thì quả vồng lên rồi nổ lúc đang rơi), chậm dần về cuối như quả pháo ở đỉnh đường bay
                float xa = Mathf.Max(60, (Pt - S0).magnitude);
                float tamLai = Mathf.Clamp((S0.y - Pt.y + 0.3f * tH) / Mathf.Max(0.3f, -d0.y), 0.55f * xa, 1.3f * xa);
                var Cc = S0 + d0 * tamLai;
                float bayLen = 0.55f * k;

                Vector2 Len(float t)
                {
                    float x = Mathf.Clamp01((t - T0 - ts) / bayLen);
                    float s = x * (1.5f - 0.5f * x), u = 1 - s;
                    return u * u * S0 + 2 * u * s * Cc + s * s * Pt;
                }

                At(ts, () =>
                {
                    Shake?.Invoke(0.09f * manh);
                    RbChop(S0 + d0 * R, 2.4f * R, Front, 0.09f);
                    RbPhut(S0, d0, 1.6f * manh);
                    PfKhoiHong(S0, d0, 0.75f * manh, 2);
                    RbVong(S0, 0.16f, R, 2.4f * R, RbNang[2]);
                    PfDan(Len, R, bayLen + 0.02f);
                });
                At(ts + 0.02f, () => PfDuoi(Len, bayLen - 0.02f, R, 0.7f, 2.4f));   // năm quả liền nhau: khói thưa, cụm to hơn, ngắn đời hơn

                // NỔ GIỮA TRỜI ở cuối đường vòng cung: vòng co về quả pháo 2 khung (nén) rồi nổ; tên lửa nở ra từ khối nổ
                float tTach = ts + bayLen;
                At(tTach - 0.08f, () => KmVong(Len, 0.08f, 3.2f * R, 0.9f * R, KmNang[3], 1, 0.8f));
                At(tTach, () => PfNoTroi(Pt, Dn, R, manh));
                // quạt nở: các tên lửa chia đều nửa dưới (−10° … 190°, y sân đi xuống) + xoay ngẫu nhiên cả quạt, không chĩa lên khỏi mép trên
                float xoay = U(-0.25f, 0.25f);
                for (int j = 0; j < tach; j++)
                {
                    int jj = j;
                    float tNo = L0 + 0.12f * ii + 0.05f * jj + (ii == 0 && jj == 0 ? 0 : U(0, 0.04f));
                    float D = Mathf.Max(0.35f, tNo - tTach);
                    float a = -0.17f + (Mathf.PI + 0.34f) * (jj + 0.5f) / tach + xoay + U(-0.15f, 0.15f);
                    var ax = new Vector2(Mathf.Cos(a), Mathf.Sin(a));
                    var tu = Pt + ax * 0.22f * Dn;   // rời mép khối nổ
                    var tgt = foeBody + new Vector2(-dir * U(0f, 0.18f) * tH, U(-0.32f, 0.22f) * tH);
                    // loạt 15 quả bay cùng lúc: một nửa kéo khói (cụm to, ngắn đời), nửa kia chỉ lửa phụt, cho đủ ngân sách hạt. Khung vẽ sẵn
                    // (2026-11-19, người dùng: "tên lửa ... nên thêm trail smoke vào"): có khung "khoi" thì hai trên ba quả mỗi loạt (dạng 1: cả
                    // hai) kéo vệt khói đủ dày cho liền (doi 0,9 ≈ 20 cụm/giây), tan nhanh 2,6 lần: ~10 quả kéo khói, đỉnh ~55 cụm khói
                    float doi = HasFb("khoi") ? (tach == 2 || jj != 1 ? 0.9f : 0) : (ii * tach + jj) % 2 == 0 ? 0.5f : 0;
                    // vòng nở gọn (0,6 tầm vòng thường): bung ra quanh khối nổ, khựng ở ngọn quạt rồi bẻ lái lao xuống
                    At(tTach + 0.02f, () => RbTen(tu, ax, tgt, D - 0.02f, Lt, 1f, doi, 1.3f, 2.6f, 0.6f));
                    At(tTach + D, () => RbNoTen(tgt, foeFeet, tH, ii * tach + jj, 0.75f * manh, dir));
                    tCuoi = Mathf.Max(tCuoi, tTach + D);
                }
            }
            // sau loạt cuối: nổ lớn (lửa đỏ cam), sóng đất, bụi, khói
            float tKet = tCuoi + 0.06f;
            var giua = foeBody + new Vector2(-dir * 0.05f * tH, 0);
            At(tKet, () =>
            {
                var th0 = Th;
                Th = RbLuaTh;
                Shake?.Invoke(0.35f * manh);
                KmNhip(0.7f);
                KmNo(giua, foeFeet, tH, 0.95f * manh, "luat", dir);
                BuiDap(foeFeet, tH, 1.1f * manh, 8);
                Th = th0;
            });
            At(tKet + 0.3f, () =>
            {
                KmKhoi(foeBody + new Vector2(U(-0.2f, 0.2f) * tH, -U(0.25f, 0.45f) * tH), new Vector2(U(-20, 20), -U(40, 70)), 0.16f * tH, U(1.0f, 1.3f), Back, 0, 2);
                for (int i = 0; i < 4; i++) Ash(foeBody + U2(-26, 26));
            });
            return L0;
        }

        // CHIÊU CUỐI: gồng tụ cầu năng lượng rất lớn ở họng pháo, bắn thẳng vào đối thủ, nổ lớn, GIẬT ĐIỆN. Trả giây tới lúc chạm (= lead).
        public float NPhaoCau(Vector2 casterFeet, float casterH, Vector2 foeFeet, Vector2 foeBody, float tH, float lead, int dang)
        {
            float dir = foeFeet.x >= casterFeet.x ? 1 : -1;
            float L0 = Mathf.Max(0.5f, lead), k = L0 / PfSLead, T0 = T;
            var B = PfLay(dang);
            float manh = dang == 1 ? 0.78f : 1f;
            Vector2 San(Vector2 v) => casterFeet + new Vector2(dir * v.x * casterH, -v.y * casterH);
            Vector2 Huong(Vector2 v) => Unit(new Vector2(dir * v.x, -v.y));
            float Tc(float t) => (t - T0) / k;
            Vector2 Hong(float tc) => San(PfMau(B.smx, B.smy, tc));
            Vector2 Nong(float tc) => Huong(PfMau(B.shx, B.shy, tc));
            float R = Mathf.Clamp(0.26f * casterH, 22, 60) * manh;
            float tGong = PfSGong * k, tDay = PfSDay * k, tBan = PfSBan * k;
            float Rt(float tc) => R * (0.12f + 0.88f * Mathf.Sqrt(Mathf.Clamp01((tc - PfSGong) / (PfSDay - PfSGong))));
            var S0 = Hong(PfSBan) + Nong(PfSBan) * R * 0.85f;
            var tgt = foeBody + new Vector2(-dir * 0.04f * tH, -0.06f * tH);
            var d0 = Unit(tgt - S0);

            Vector2 Bay(float t)
            {
                float x = Mathf.Clamp01((t - T0 - tBan) / Mathf.Max(0.05f, L0 - tBan));
                return Vector2.Lerp(S0, tgt, x * (0.55f + 0.45f * x));
            }

            Vector2 Tam(float t) => t - T0 < tBan ? Hong(Tc(t)) + Nong(Tc(t)) * Rt(Tc(t)) * 0.85f : Bay(t);
            float Rr(float t) => t - T0 < tBan ? Rt(Tc(t)) * (1 + 0.04f * Mathf.Sin((t - T0) * 40)) * KmNen(t - T0, tBan) : R;
            KmPal();

            // 1. gồng (2026-11-18): cầu nhiều múi lớn dần theo nhịp đập ở họng; vệt năng lượng XOẮN ỐC vào từ xa, nhanh dần, chạm vỏ cầu thì nhập
            // (dày dần tới lúc bắn); lưỡi năng lượng liếm, hai xoáy cung điện quay ngược nhau; vòng co về cầu ở mỗi nhịp nạp; nén 1–2 khung rồi chớp
            At(tGong, () => RbCau(Tam, Rr, L0 - tGong));
            Every(tGong, tBan - 0.04f * k, x => 16 + 50 * x, x => RbHutXa(Tam, U(1.8f, 3.2f) * Mathf.Max(R * 0.5f, Rr(T)), U(0.4f, 0.6f), U(7, 10), Front, Rr));
            Every(tGong + 0.1f * k, L0, x => 10 + 16 * x, x => RbLiem(Tam(T), Rr(T)));
            At(tGong + 0.15f * k, () =>
            {
                RbXoay(t => Tam(t), 0.9f * R, tBan - tGong - 0.15f * k, 1);
                RbXoay(t => Tam(t), 0.7f * R, tBan - tGong - 0.15f * k, -1);
            });
            // tia sét lách tách quanh cầu, dày dần
            Every(tGong + 0.2f * k, tBan, x => 5 + 16 * x, x =>
            {
                float r = Rr(T);
                PfSetQuanh(Tam(T), 0.8f * r, U(1.5f, 2.3f) * r, Mathf.Clamp(0.05f * r, 2, 5), U(0.08f, 0.14f));
            });
            // năng lượng nén xuống đất: sỏi bay lên, bụi xoáy quanh chân
            Every(tGong + 0.1f * k, tBan, 8, x => RbSoi(casterFeet + new Vector2(U(-0.6f, 0.6f) * casterH, U(-4, 2)), U(5, 9) * manh));
            Every(tGong + 0.2f * k, tBan, 7, x =>
            {
                float sd = rng.Next(2) == 0 ? -1 : 1;
                BuiTro(casterFeet + new Vector2(sd * U(0.1f, 0.55f) * casterH, U(-4, 2)), new Vector2(sd * U(40, 110), -U(5, 30)), U(0.5f, 0.8f), 4,
                    U(8, 12), Back);
            });
            // ba nhịp nạp; nhịp cuối (đầy) chớp + rung + chớp màn
            float[] nhip = { PfSGong + 0.45f * (PfSDay - PfSGong), PfSGong + 0.75f * (PfSDay - PfSGong), PfSDay };
            for (int i = 0; i < nhip.Length; i++)
            {
                int ii = i;
                At(nhip[i] * k, () =>
                {
                    var c = Tam(T);
                    float r = Rr(T);
                    KmVong(Tam, 0.26f, (2.6f + 0.3f * ii) * r, 0.95f * r, KmNang[3 + (ii & 1)], 1, 0.8f);   // vòng co về cầu
                    RbTia(c, r, 5 + 3 * ii, 160, 320, 60);
                    Shake?.Invoke(0.06f + 0.06f * ii);
                    if (ii == nhip.Length - 1)
                    {
                        KmChop(c, 1.5f * r, 0.07f, KmNang);
                        for (int j = 0; j < 4; j++) PfSetQuanh(c, 0.9f * r, U(2.0f, 2.8f) * r, Mathf.Clamp(0.06f * r, 2.5f, 6), 0.16f);
                    }
                });
            }
            // 2. BẮN: chớp lớn, hai vòng sóng ở họng, hơi xì giật lùi, bụi trượt dưới chân, chớp màn, rung
            At(tBan, () =>
            {
                var m = Hong(PfSBan);
                var ax = Nong(PfSBan);
                Shake?.Invoke(0.5f * manh);
                FlashScreen?.Invoke(FlashSet);
                KmChop(S0, 1.8f * R, 0.07f, KmNang);
                RbVong(S0, 0.24f, 0.8f * R, 2.6f * R, RbNang[2]);
                PfKhoiHong(m, ax, 1.3f * manh, 4);
                RbHoiXi(m, -ax, 1.4f * manh, 3);
                for (int i = 0; i < 8; i++) KmTiaLua(S0, d0 + U2(-0.9f, 0.9f), U(420, 720), U(6, 9), KmNang[3 + (i & 1)]);
                for (int i = 0; i < 6; i++)
                    BuiTro(casterFeet + new Vector2(U(-0.4f, 0.4f) * casterH, U(-3, 2)), new Vector2(-dir * U(80, 200), -U(10, 40)), U(0.5f, 0.8f), 4,
                        U(10, 15), Back);
            });
            At(tBan + 0.08f * k, () => RbVong(S0, 0.3f, 1.2f * R, 3.6f * R, RbNang[1]));
            // bay: đuôi năng lượng to LIỀN chia theo quãng bay, tia, sét quấn cầu
            At(tBan, () => KmDuoi(Bay, L0 - tBan, 0.35f * R, (pt, ud) =>
            {
                var q = Flame(pt - ud * R * 0.35f + U2(-0.3f, 0.3f) * R, -ud * U(80, 180) + U2(-40, 40), U(0.16f, 0.26f), 0.75f * R, 0.85f * R, "tron",
                    "vtuoi", Front, 3, -60, 1.4f, 0, 0);
                q.sizeFn = (z, kk) => z.r1 * Mathf.Pow(1 - kk, 1.1f);
            }));
            Every(tBan, L0, 28, x => KmTiaLua(Bay(T), -d0 + U2(-0.7f, 0.7f), U(240, 420), U(5, 8), KmNang[3]));
            // khung vẽ sẵn (2026-11-19, người dùng: "các fireball ... nên thêm trail smoke vào"): vệt khói đuôi sau cầu (KmDuoiKhoi, HatFbKim.cs),
            // cụm tối đa 0,3 thân đối thủ
            At(tBan, () => KmDuoiKhoi(Bay, L0 - tBan, Mathf.Min(1.2f * R, 0.3f * tH), 0.9f * R, 22));
            Every(tBan, L0, 22, x => PfSetQuanh(Bay(T), 0.8f * R, U(1.4f, 2.0f) * R, Mathf.Clamp(0.05f * R, 2, 5), 0.1f));
            // 3. trúng: chớp màn, nổ năng lượng rất lớn, cột năng lượng, sóng đất hai đợt, nứt đất, đá, khói
            // trúng (2026-11-18): bông va chạm theo hướng bay, nổ KR5 năng lượng vàng tươi rất lớn (lõi sau lưng đối thủ, không còn chớp 1,4 thân
            // + cầu lửa CauNo trùm kín), cột năng lượng phía sau, vòng cung dẹt hai đợt, nứt đất, đá, sét giáng
            At(L0, () =>
            {
                Shake?.Invoke(0.95f * manh);
                FlashScreen?.Invoke(FlashSet);
                KmBong(tgt - d0 * 0.08f * tH, -d0, 0.55f * tH * manh, 0.16f, KmNang);
                KmNo(tgt, foeFeet, tH, 1.8f * manh, "vtuoi", dir);
                RbCot(foeFeet, tH, 0.35f, manh);
                KmCung(foeFeet + new Vector2(0, 2), 0.15f * tH, 1.4f * tH * manh, 0.5f, KmNang[3], 0.3f, Floor, 30.6f, 0.8f);
                RbNut(foeFeet + new Vector2(0, 2), tH * manh);
                BuiDap(foeFeet, tH, 1.4f * manh, 10);
                for (int i = 0; i < 5; i++)
                    Rock(foeFeet + new Vector2(U(-0.35f, 0.35f) * tH, -6), new Vector2(U(-320, 320), -U(320, 620)), foeFeet.y + U(-4, 8), U(9, 15) * manh);
                // sét giáng thẳng vào đối thủ ngay khoảnh khắc trúng
                Set(tgt + new Vector2(U(-0.2f, 0.2f) * tH, -1.6f * tH), tgt, 0.07f * tH * manh, 0.18f * tH, 0.24f);
            });
            At(L0 + 0.14f, () =>
            {
                Shake?.Invoke(0.35f * manh);
                KmNhip(0.5f);
                KmCung(foeFeet + new Vector2(0, 2), 0.3f * tH, 1.8f * tH * manh, 0.55f, KmNang[4], 0.3f, Floor, 30.6f, 0.7f);
                KmNo(tgt + new Vector2(dir * U(4, 18), U(-24, 4)), foeFeet, tH, 0.75f * manh, "vtuoi", dir);
            });
            // GIẬT ĐIỆN: sét đánh lách tách quanh đối thủ, tia văng, rung nhỏ dồn dập
            Every(L0 + 0.05f, L0 + 0.95f, x => 22 - 10 * x, x =>
            {
                var c = foeBody + new Vector2(U(-0.12f, 0.12f) * tH, U(-0.25f, 0.15f) * tH);
                float a = U(0, 6.28f);
                var tu = c + new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * U(0.4f, 0.65f) * tH;
                Set(tu, c, Mathf.Clamp(0.03f * tH, 2, 6) * manh, 0.12f * tH, U(0.08f, 0.14f), false);
                if (rng.Next(3) == 0) Spark(c, new Vector2(U(-1, 1), U(-1, 0.3f)), U(160, 300));
            });
            Every(L0 + 0.1f, L0 + 0.9f, 8, x =>
            {
                Shake?.Invoke(0.08f);
                KmNhip(0.35f);   // giật điện: đối thủ chớp + giật theo nhịp
            });
            At(L0 + 0.4f, () =>
            {
                for (int i = 0; i < 2; i++)
                    KmKhoi(foeBody + new Vector2(U(-0.25f, 0.25f) * tH, -U(0.2f, 0.5f) * tH), new Vector2(U(-20, 20), -U(40, 70)), U(0.14f, 0.18f) * tH,
                        U(1.0f, 1.3f), Back, 0, 2);
                for (int i = 0; i < 5; i++) Ash(foeBody + U2(-30, 30));
            });
            return L0;
        }
    }
}

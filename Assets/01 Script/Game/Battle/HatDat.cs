// Bộ VIÊM DŨNG (2026-11-14, chiến binh đất nung lõi dung nham, suất huyen_viem đảo Hỏa; rig ArtGen/Spine/dat_nung_rig.py).
// Người dùng: "chiêu mana làm giống skill_04_1, đâm kiếm vào đối thủ rồi thực hiện nhiều động tác chém". Rig diễn thân và kiếm (clip cast
// khai lunge: sân nắn quãng lướt tới đối thủ vì mã này thuộc CastLao); lớp này lo vệt đâm, vệt chém, tia lửa và dung nham trào ở nhát bổ kết.
// Đi đường "n_" (StageView.PreFx → PlayNuoc: phát từ đầu clip, biết `lead` = giờ tới khung trúng của clip). Màu theo Themes["huyen_viem"].
// Mốc clip cast (giây): lao 0,20, đâm 0,42, hất lên 0,74, chém ngược 1,00, gồng 1,22–1,62 (tu 1,30), bổ kết 1,72 (= lead). Đổi clip thì sửa các hằng Dat*.
//
// 2026-12-01 (người dùng thử ở màn thử chiêu: "chiêu mana chưa đủ ấn tượng, làm IMPACT hơn nữa. Chiêu cuối các MŨI KIẾM phải XOAY VỀ HƯỚNG MỤC
// TIÊU rồi mới BAY, bay NHANH tạo VỆT LỬA, khi va chạm gây NỔ thật EPIC"):
//  - chiêu mana n_dat_dam: lướt tới để lại vệt lửa trên đất; cú ĐÂM XUYÊN (khựng, lửa phụt xuyên ra sau lưng đối thủ); hai nhát chém lửa
//    (cung lưỡi liềm, lửa chữ S phụt dọc nhát, tia lửa); GỒNG: kiếm bốc lửa, tàn lửa xoắn vào kiếm, đất nứt dung nham dưới chân hai con; BỔ KẾT:
//    cung chém dọc + dung nham trào (cột giữa, hai cột phụ, đá, giọt, khói than).
//  - chiêu cuối n_dat_kiem (dạng 1 n_dat_kiem1; trước: mã chung "no_lon" của Hỏa Cung): năm kiếm là mảnh của RIG (xương fly_k / nam_k, sân lái
//    tới đối thủ). Xoay mũi trước khi bay do AolaActor.FarAtomik lo (kiểu "xoay": rig khai sự kiện "xoay", mũi quay về ĐÍCH THẬT từ 1,50 s);
//    lớp này: kiếm bốc lửa lúc ngắm, mũi loé lúc khoá đích, mỗi kiếm phóng có lửa phụt + vệt lửa liền (dải mảng liền + lưỡi lửa + vệt
//    "duoi_lua" thành khói) bám đúng chuôi kiếm đang bay (đọc chỗ thật qua XuongTuong), mỗi kiếm chạm một cú nổ + lửa phụt xuyên, kiếm cuối
//    chạm là NỔ LỚN (quả nổ "no", hai cột dung nham, hố, vòng sóng, đá, khói than).
// Các hàm Nung… ở cuối file dùng chung với Viêm Đao (HatDao.cs): vết nứt dung nham chạy trên đất, dung nham trào, nhát chém lửa, khói than.
using System;
using System.Collections.Generic;
using UnityEngine;

namespace PokiClash
{
    public sealed partial class HatLua
    {
        // quãng (giây) từ từng mốc clip cast tới nhát bổ kết
        const float DatLao = 1.52f, DatDam = 1.30f, DatLen = 0.98f, DatNguoc = 0.72f, DatGong = 0.50f;

        // ================= CHIÊU MANA: lướt tới đâm xuyên, chém liên hoàn, gồng, bổ kết dung nham trào =================
        public float NDatDam(Vector2 casterFeet, float casterH, Vector2 foeFeet, Vector2 foeBody, float tH, float lead)
        {
            float L = Mathf.Max(0.05f, lead);
            float dir = foeFeet.x >= casterFeet.x ? 1 : -1;
            float sc = Mathf.Clamp(casterH / Mathf.Max(1, tH), 0.85f, 1.15f); // dạng 1 nhỏ hơn: hiệu ứng nhỏ theo
            var tam = foeBody + new Vector2(-dir * 0.05f * tH, 0);
            var xuong = XuongTuong;
            float goc = T;
            // chỗ đáp cú lướt: sân nắn quãng lướt của clip cast tới 72 % quãng (StageView.Place, AolaSticker.Lunge) và xương move của rig đứng
            // yên sau cú lướt, nên chỗ thật của một xương = chỗ đáp + (xương − move) ở tư thế vừa vẽ
            var dat = casterFeet + (foeFeet - casterFeet) * 0.72f;
            Vector2? Kiem(float u) // điểm dọc kiếm (0 = xương bone11 gần chuôi, 1 = mũi bone185) trên sân; ô xem tướng: null
            {
                if (xuong == null) return null;
                var g = xuong("bone11", Vector2.zero);
                var m = xuong("bone185", Vector2.zero);
                var mv = xuong("move", Vector2.zero);
                if (!g.HasValue || !m.HasValue || !mv.HasValue) return null;
                return dat + Vector2.Lerp(g.Value, m.Value, u) - mv.Value;
            }

            // LƯỚT: bụi bật sau gót, vệt lửa liếm trên đất theo đường lướt
            NungAt(Mathf.Max(0.02f, L - DatLao), () =>
            {
                Shake?.Invoke(0.12f);
                for (int i = 0; i < 6; i++)
                    Bui(casterFeet + new Vector2(dir * U(-0.1f, 0.15f) * casterH, U(-4, 2)), new Vector2(-dir * U(90, 240), -U(10, 60)), U(0.35f, 0.55f), 4, U(9, 14), Back);
                HoaCung(casterFeet + new Vector2(0, 2), 0.08f * casterH, 0.5f * casterH, 0.32f, Th.ring);
            });
            string pal = Th.pal;
            Every(Mathf.Max(0.02f, L - DatLao), Mathf.Max(0.03f, L - DatDam), 46, x =>
            {
                var p = Vector2.Lerp(casterFeet, dat, x) + new Vector2(U(-6, 6), U(-3, 3));
                HoaLuoi(Flame(p, new Vector2(-dir * U(20, 60), -U(50, 100)), U(0.22f, 0.32f), 5, U(8, 12) * sc, "tron", pal, Back, 2.4f, -200, 1.6f, 0, 0), 1, 0.7f, 0.04f);
                if (U(0, 1) < 0.35f) HoaVetChay(p + new Vector2(0, 2), 0.22f * casterH, 1.2f);
            });

            // ĐÂM XUYÊN: khựng nhẹ, lửa phụt xuyên ra sau lưng đối thủ, tia lửa theo hướng đâm
            NungAt(Mathf.Max(0.03f, L - DatDam), () =>
            {
                var d = Unit(new Vector2(dir, U(-0.08f, 0.04f)));
                Khung?.Invoke(0.05f);
                NungChem(tam, d, 1.2f * tH, tH, 0.95f * sc, false, "dam", 1f);
                NungXuyen(tam, d, tH, 1.1f * sc);
            });
            // HẤT LÊN, CHÉM NGƯỢC: cung lửa lưỡi liềm
            NungAt(Mathf.Max(0.04f, L - DatLen), () => NungChem(tam, Unit(new Vector2(dir * 0.55f, -0.84f)), 1.3f * tH, tH, 0.95f * sc, false, "chem", 1.04f));
            NungAt(Mathf.Max(0.05f, L - DatNguoc), () => NungChem(tam, Unit(new Vector2(-dir * 0.8f, 0.6f)), 1.3f * tH, tH, 0.95f * sc, true, "chem", 0.96f));

            // GỒNG (vung kiếm ra sau lấy đà): kiếm bốc lửa, tàn lửa xoắn vào kiếm, đất nứt dung nham dưới chân hai con, rung nhẹ từng nhịp
            float tG = Mathf.Max(0.06f, L - DatGong);
            NungAt(tG, () =>
            {
                Nhip?.Invoke("tu", 0.6f, 1f);
                Shake?.Invoke(0.08f);
                var a = dat + new Vector2(dir * 0.1f * casterH, 2);
                var b = foeFeet + new Vector2(-dir * 0.1f * tH, 2);
                if ((b - a).magnitude > 0.25f * tH) NungNut(a, b, Mathf.Max(0.1f, DatGong - 0.1f), DatGong + 1.4f, 0.04f * tH * sc, tH, true, 1);
                NungNut(a, a + new Vector2(-dir * 0.42f * casterH, U(-6, 6)), 0.14f, 1.6f, 0.03f * tH * sc, tH, false, 0);
            });
            At(tG + 0.16f, () => Shake?.Invoke(0.08f));
            At(tG + 0.3f, () => Shake?.Invoke(0.1f));
            Every(tG, L - 0.06f, x => 18 + 22 * x, x =>
            {
                var m = Kiem(U(0.15f, 1f));
                if (!m.HasValue) return;
                HoaLuoi(Flame(m.Value + U2(-5, 5), new Vector2(U(-25, 25), -U(60, 130)), U(0.18f, 0.28f), 5, U(9, 14) * sc * (0.6f + 0.4f * x), "tron", pal, Front,
                    2.6f, -220, 1.7f, 0, 0), 1, 0.85f, 0);
            });
            var pc = Pal[pal];
            Every(tG, L - 0.1f, x => 10 + 20 * x, x =>
            {
                var tu = dat + new Vector2(U(-0.7f, 0.7f) * casterH, -U(0, 0.25f) * casterH);
                if (xuong != null)
                    HoaHut(_ => Kiem(0.55f) ?? dat + new Vector2(0, -1.3f * casterH), _ => 0.05f * casterH, tu, U(0.3f, 0.42f), U(0, 1) < 0.5f ? pc[1] : pc[2],
                        U(0, 1) < 0.5f ? -1 : 1, goc + L - 0.04f);
                else Ember(tu, new Vector2(U(-20, 20), -U(90, 160)), U(0.5f, 0.8f), 8);
            });

            // BỔ KẾT: cung chém dọc lớn, lửa trúng đích, dung nham trào dưới chân đối thủ (cột giữa + hai cột phụ, đá, giọt, khói than)
            NungAt(L, () =>
            {
                NungChem(tam, Unit(new Vector2(dir * 0.35f, 0.94f)), 1.6f * tH, tH, 1.35f * sc, false, "ket", 0.95f);
                NungTrao(foeFeet, foeBody, tH, 1.05f * sc, dir, true, true);
            });
            return L;
        }

        // ================= CHIÊU CUỐI: năm kiếm lửa xoay mũi, phóng, vệt lửa, nổ =================
        // mốc clip skill (giây; rig dat_nung_rig.py): kiếm rời tay 0,14, phân thân ±1 0,78, ±2 0,94, xoay mũi 1,50 (FarAtomik quay về đích thật tới
        // 1,80), phóng lần lượt từ kiếm gần đối thủ (kiếm 4 trước, cách 0,06 s), bay 0,17 s, kiếm cuối chạm = trúng 2,442
        const float KiemTrung = 2.442f, KiemXoay = 1.50f, KiemKhoa = 1.86f, KiemBay = 0.17f, KiemPhan1 = 0.78f, KiemPhan2 = 0.94f;
        static readonly float[] KiemBan = { 2.26f, 2.20f, 2.14f, 2.08f, 2.02f };
        static readonly string[] KiemXuong = { "nam_0", "nam_1", "nam_2", "nam_3", "nam_4" };
        // ô xem tướng (không có XuongTuong): chỗ phóng của từng kiếm (xương fly_k ở dáng gốc, phần chiều cao, x tới trước, y lên), đích của rig
        // (xương far) và góc quạt lúc lơ lửng (độ, ngược kim) đo trên dat_nung_1 / dat_nung_non
        static readonly Vector2[] KiemCho2 =
            { new Vector2(-0.888f, 1.231f), new Vector2(-0.516f, 1.501f), new Vector2(-0.067f, 1.596f), new Vector2(0.382f, 1.501f), new Vector2(0.753f, 1.231f) };
        static readonly Vector2[] KiemCho1 =
            { new Vector2(-0.713f, 1.073f), new Vector2(-0.42f, 1.285f), new Vector2(-0.068f, 1.36f), new Vector2(0.286f, 1.285f), new Vector2(0.578f, 1.073f) };
        static readonly Vector2 KiemFar = new Vector2(1.075f, 0.45f);
        static readonly float[] KiemQuat = { 138, 114, 90, 66, 42 };

        // dang: 1 = Viêm Dũng Nhi (kiếm nhỏ, hiệu ứng nhẹ hơn), 2 = Viêm Dũng
        public float NDatKiem(Vector2 casterFeet, float casterH, Vector2 foeFeet, Vector2 foeBody, float tH, float lead, int dang = 2)
        {
            bool non = dang == 1;
            float L = Mathf.Max(1.0f, lead), k = L / KiemTrung; // co giãn mốc theo khung trúng thật của clip
            float dir = foeFeet.x >= casterFeet.x ? 1 : -1;
            float sc = non ? 0.8f : 1f;
            // điểm dọc kiếm trong hệ xương nam_k (đơn vị rig, x = sống kiếm, mũi ở +x): mũi, chuôi
            float mui = non ? 340 : 520, chuoi = non ? -300 : -560;
            var cho = non ? KiemCho1 : KiemCho2;
            var xuong = XuongTuong;
            float goc = T;
            // ô xem tướng: kiếm bay tới đích của rig (không có đối thủ thật)
            var hit = xuong != null ? foeBody : casterFeet + new Vector2(dir * KiemFar.x, -KiemFar.y) * casterH;
            Vector2 San(Vector2 v) => casterFeet + new Vector2(dir * v.x, -v.y) * casterH;
            // chỗ điểm lx dọc kiếm i trên sân ở giờ hiện tại: sân đọc chỗ thật của mảnh rig (gồm xoay mũi, đường bay do sân lái); ô xem tướng
            // dựng lại theo công thức rig (quạt → ngắm đích rig từ 1,50 → bay u^1,45)
            Vector2 Diem(int i, float lx)
            {
                if (xuong != null)
                {
                    var v = xuong(KiemXuong[i], new Vector2(lx, 0));
                    if (v.HasValue) return v.Value;
                }
                float tc = (T - goc) / k;
                var c0 = cho[i];
                float q = KiemQuat[i] * Mathf.Deg2Rad;
                var dq = new Vector2(Mathf.Cos(q), Mathf.Sin(q));
                var dt = Unit(KiemFar - c0);
                var d = Unit(Vector2.Lerp(dq, dt, SmoothStep(KiemXoay, KiemXoay + 0.3f, tc)));
                var c = Vector2.Lerp(c0, KiemFar, Mathf.Pow(Mathf.Clamp01((tc - KiemBan[i]) / KiemBay), 1.45f));
                return San(c + d * (lx * 0.72f / 800f));
            }
            string pal = Th.pal;
            var pc = Pal[pal];

            // PHÂN THÂN: kiếm mới hiện kèm chớp lửa nhỏ + cụm tàn lửa
            for (int w = 0; w < 2; w++)
            {
                int ww = w;
                NungAt((w == 0 ? KiemPhan1 : KiemPhan2) * k, () =>
                {
                    for (int s = 0; s < 2; s++)
                    {
                        int i = ww == 0 ? (s == 0 ? 1 : 3) : (s == 0 ? 0 : 4);
                        var c = Diem(i, 0);
                        HoaChop(c, 0.22f * casterH * sc, 0.08f);
                        HoaTan(c, new Vector2(U(-40, 40), -U(60, 110)), 0, 3);
                    }
                });
            }
            // lơ lửng: tàn lửa nhỏ bốc từ kiếm
            Every(KiemPhan2 * k, KiemXoay * k, 7, x => Ember(Diem(rng.Next(5), U(chuoi * 0.6f, mui)), new Vector2(U(-20, 20), -U(50, 90)), U(0.5f, 0.8f), 7));

            // XOAY MŨI (FarAtomik quay kiếm về đối thủ thật): cả dàn bốc lửa, tàn lửa xoắn vào từng kiếm
            NungAt(KiemXoay * k, () =>
            {
                Nhip?.Invoke("tu", 0.65f, 1f);
                Shake?.Invoke(0.1f);
            });
            for (int i = 0; i < 5; i++)
            {
                int ii = i;
                Every(KiemXoay * k, KiemBan[i] * k, x => (9 + 12 * x) * sc, x =>
                {
                    var a = Diem(ii, chuoi * 0.7f);
                    var b = Diem(ii, mui * 0.9f);
                    var p = Vector2.Lerp(a, b, U(0, 1));
                    HoaLuoi(Flame(p + U2(-3, 3), new Vector2(U(-20, 20), -U(50, 110)), U(0.16f, 0.24f), 4, U(7, 11) * sc * (0.7f + 0.3f * x), "tron", pal, Front, 2.6f,
                        -220, 1.7f, 0, 0), 1, 0.85f, 0);
                });
            }
            Every(KiemXoay * k, KiemBan[4] * k - 0.04f, x => 12 + 16 * x, x =>
            {
                int i = rng.Next(5);
                var c = Diem(i, 0);
                HoaHut(_ => Diem(i, 0), _ => 0.06f * casterH, c + new Vector2(U(-0.45f, 0.45f), U(-0.3f, 0.35f)) * casterH, U(0.26f, 0.36f), U(0, 1) < 0.5f ? pc[1] : pc[2],
                    U(0, 1) < 0.5f ? -1 : 1, goc + KiemBan[i] * k);
            });
            // KHOÁ ĐÍCH: mũi từng kiếm loé, so le (kiếm gần đối thủ trước)
            for (int i = 4; i >= 0; i--)
            {
                int ii = i;
                NungAt(KiemKhoa * k + (4 - i) * 0.035f, () =>
                {
                    var m = Diem(ii, mui);
                    HoaChop(m, 0.16f * casterH * sc, 0.08f);
                    for (int j = 0; j < 3; j++) Spark(m, U2(-1, 1), U(160, 260), 0, 5, 100);
                });
            }

            // PHÓNG + VỆT LỬA + CHẠM: mỗi kiếm
            var huong = new Vector2[5];
            for (int i = 0; i < 5; i++)
            {
                int ii = i, thu = 4 - i; // thứ tự phóng (0 = kiếm đầu)
                float tB = KiemBan[i] * k, tC = (KiemBan[i] + KiemBay) * k;
                bool cuoi = i == 0;
                NungAt(tB, () =>
                {
                    var a = Diem(ii, chuoi);
                    var b = Diem(ii, mui);
                    var d = Unit(b - a);
                    huong[ii] = d;
                    Nhip?.Invoke("ban", 0.55f, 0.96f + 0.05f * thu);
                    // lửa phụt sau chuôi lúc phóng
                    for (int j = 0; j < 4; j++)
                        HoaLuoi(Flame(a + U2(-4, 4), -d * U(140, 260) + new Vector2(-d.y, d.x) * U(-80, 80), U(0.18f, 0.26f), 6, U(11, 15) * sc, "tron", pal, Front, 4,
                            -160, 1.6f, 0, 0), 1, 0.2f, 0);
                    for (int j = 0; j < 4; j++) Spark(a, -d + U2(-0.5f, 0.5f), U(200, 340), 0, 6);
                    NungKhoi(a + new Vector2(0, 0.02f * casterH), 0.07f * casterH * sc, Back, -d * 30 + new Vector2(0, -30), U(0.6f, 0.8f));
                    NungVetKiem(() => Diem(ii, chuoi), () => Diem(ii, mui), tC - tB + 0.02f, 0.05f * casterH * sc, casterH, sc, v => huong[ii] = v);
                });
                NungAt(tC, () =>
                {
                    var d = huong[ii].sqrMagnitude > 0.01f ? huong[ii] : Unit(hit - San(cho[ii]));
                    var c = hit + new Vector2(U(-0.06f, 0.06f), U(-0.08f, 0.06f)) * tH;
                    if (cuoi) return; // kiếm cuối: nổ lớn ở khung trúng (bên dưới)
                    Nhip?.Invoke("no", 0.5f, 0.92f + 0.04f * thu);
                    Shake?.Invoke(0.22f);
                    HoaTrung?.Invoke(c, 0.4f);
                    if (HoaFbTrung(c + d * (0.06f * tH), Mathf.Clamp(0.58f * sc + 0.03f * thu, 0.5f, 0.75f) * tH, d) == null) HoaChop(c, 0.32f * tH, 0.09f);
                    NungXuyen(c, d, tH, 0.75f * sc);
                    for (int j = 0; j < 2; j++) LavaDrop(c, new Vector2(U(-140, 140), -U(160, 300)), U(3, 4.5f), foeFeet.y + U(-6, 12), U(0, 1) < 0.4f ? Front : Back);
                    HoaTan(c, d * 80 + new Vector2(0, -90), 0, 3);
                });
            }

            // NỔ LỚN lúc kiếm cuối chạm (= khung trúng của clip): lửa trúng đích + quả nổ "no", hai cột dung nham, hố, vòng sóng, đá, khói than
            NungAt(L, () =>
            {
                var d = huong[0].sqrMagnitude > 0.01f ? huong[0] : Unit(hit - San(cho[0]));
                Nhip?.Invoke("ket", 0.95f, 0.95f);
                Shake?.Invoke(0.95f * sc);
                FlashScreen?.Invoke(new Color(1, 0.86f, 0.62f, non ? 0.16f : 0.24f));
                HoaTrung?.Invoke(hit, 0.9f);
                HoaChop(hit, 0.6f * tH * sc, 0.1f);
                NungXuyen(hit, d, tH, 1.3f * sc);
                HoaNo(hit, non ? 1.1f : 1.4f, tH, foeFeet, Front, dir); // quả nổ "no" cao ~1,4 / 1,64 thân
                NungTrao(foeFeet, hit, tH, 1.15f * sc, dir, false, false);
                if (HasFb("lua_lap")) HoaFbLua(foeFeet + new Vector2(0, -2), 1.15f * tH * sc, 0.7f, Back, 24, 0.08f, 0.5f, 1.2f);
                for (int i = 0; i < 6; i++)
                {
                    float a = U(0, 6.28f);
                    Spark(hit, new Vector2(Mathf.Cos(a), Mathf.Sin(a)), U(320, 560), 0, 7);
                }
            });
            return L;
        }

        // =================== dùng chung với Viêm Đao (HatDao.cs) ===================

        // At giữ chủ đề lửa lúc gọi (hạt sinh muộn không lấy nhầm chủ đề của chiêu khác đang chạy cùng lúc)
        void NungAt(float t, Action fn)
        {
            var th = Th;
            At(t, () =>
            {
                var o = Th;
                Th = th;
                fn();
                Th = o;
            });
        }

        // KHÓI THAN: cụm khói vẽ sẵn "khoi" nhuộm sẫm một nấc (than ngả xám, không tô đen); chưa nhập khung thì cụm khói hạt
        static readonly Color KhoiThan = new Color(0.78f, 0.74f, 0.72f, 1);

        P NungKhoi(Vector2 pos, float R, int group, Vector2 vel, float life)
        {
            if (HasFb("khoi"))
            {
                var kd = Fbs["khoi"];
                float h = 2.3f * R;
                var f = Fb("khoi", pos + U2(-3, 3) + new Vector2(0, (kd.cy + 0.04f) * h), h, group, 12, (kd.n - 2f) / (kd.fps * Mathf.Max(0.2f, life)), U(-8, 8),
                    U(0, 1) < 0.5f, KhoiThan, 1, -1, 2);
                if (f != null)
                {
                    f.vel = vel * 0.6f;
                    f.drag = 1.3f;
                    f.acc = new Vector2(0, -16);
                    return f;
                }
            }
            return HoaKhoi(pos, R, group, vel, life);
        }

        // LỬA PHỤT XUYÊN qua thân đối thủ theo hướng d (đâm xuyên, kiếm bay xuyên): lưỡi lửa chữ S bắn ra từ mép sau thân, tia lửa dài
        void NungXuyen(Vector2 c, Vector2 d, float tH, float manh)
        {
            d = Unit(d);
            var n = new Vector2(-d.y, d.x);
            string pal = Th.pal;
            int nl = Mathf.RoundToInt(6 * manh);
            for (int i = 0; i < nl; i++)
                HoaLuoi(Flame(c + d * (U(0.16f, 0.28f) * tH) + n * U(-0.07f, 0.07f) * tH, d * U(420, 760) * Mathf.Sqrt(manh) + n * U(-70, 70), U(0.2f, 0.3f), 8 * manh,
                    U(13, 18) * manh, "tron", pal, Front, 5, -120, 1.7f, 0, 0), 1, 0.15f, 0.06f);
            int ns = Mathf.RoundToInt(8 * manh);
            for (int i = 0; i < ns; i++) Spark(c + d * (0.2f * tH), d + n * U(-0.35f, 0.35f), U(420, 700), U(0.22f, 0.34f), 7, 200);
        }

        // NHÁT CHÉM LỬA trúng thân đối thủ ở c theo hướng chém d (sân, y xuống): cung lưỡi liềm lửa (shader "ChemVong" bảng lửa + vệt sáng khi có
        // lưới shader; không thì dải lưỡi liềm mảng liền bốn lớp NungCung), lửa trúng đích "trung_lua" xoay theo hướng chém, lưỡi lửa chữ S phụt dọc
        // nhát, tia lửa toé theo hướng chém, cụm tàn lửa; đối thủ chớp + giật, rung, một tiếng có tên (tieng, cao độ cao). w: bề ngang cung (đơn vị
        // sân); manh: 0,6–1,4; lat: cung cong về phía bên kia (nhát xen kẽ)
        void NungChem(Vector2 c, Vector2 d, float w, float tH, float manh, bool lat, string tieng, float cao)
        {
            d = Unit(d);
            var n = new Vector2(-d.y, d.x);
            float an = Mathf.Atan2(-d.y, d.x) * Mathf.Rad2Deg; // góc trên màn (ngược kim)
            string pal = Th.pal;
            if (NuocShaderOn)
            {
                const int pl = HatNuocFx.PalLua;
                NFbDoan(Front, 6.3f, _ => c, 0.22f, NFb.ChemVong, 0, 9, w, w * 1.15f, an + 90 * (lat ? -1 : 1), 0.3f, 0.1f, 0, lat, pal: pl);
                NFbPhat(Front, 6.35f, c - d * (0.18f * tH), d * 520, 0.15f, NFb.VetSang, w, w * 1.25f, an, 0.3f, 0.3f, 2, d.x < 0, pal: pl);
                NFbPhat(Front, 6.1f, c, Vector2.zero, 0.12f, NFb.ChopHuong, 0.55f * w, 0.8f * w, an, 0.3f, 0.14f, pal: pl);
            }
            else NungCung(c, d, w, lat ? -1 : 1, manh);
            if (HoaFbTrung(c + d * (0.05f * tH), Mathf.Clamp(0.6f * manh, 0.5f, 0.95f) * tH, d) == null) HoaChop(c + d * (0.08f * tH), 0.32f * manh * tH, 0.09f);
            int nl = Mathf.RoundToInt(5 * manh);
            for (int i = 0; i < nl; i++)
            {
                float s = U(-0.42f, 0.42f);
                HoaLuoi(Flame(c + d * (s * w) + n * U(-0.06f, 0.06f) * w, d * U(240, 420) + n * U(-50, 50) + new Vector2(0, -50), U(0.18f, 0.28f), 7 * manh,
                    U(12, 17) * manh, "tron", pal, Front, 4, -160, 1.6f, 0, 0), 1, 0.25f, 0.05f);
            }
            int ns = Mathf.RoundToInt(8 * manh);
            for (int i = 0; i < ns; i++) Spark(c + U2(-6, 6), d + n * U(-0.55f, 0.55f) + new Vector2(0, -0.2f), U(260, 480), U(0.2f, 0.32f), 6);
            HoaTan(c, d * 90 + new Vector2(0, -80), 0, 3);
            Shake?.Invoke(0.22f * manh);
            HoaTrung?.Invoke(c, Mathf.Min(0.6f, 0.32f * manh));
            Nhip?.Invoke(tieng, Mathf.Min(0.75f, 0.45f + 0.15f * manh), cao);
        }

        // dải LƯỠI LIỀM LỬA mảng liền (khi chưa có lưới shader): cung bậc hai qua thân đối thủ theo hướng chém, quét ra trong 0,05 s, dày ở giữa
        // thon hai đầu, bốn lớp phẳng không viền mực (đỏ, cam, vàng, kem), mảnh dần rồi tắt trong 0,22 s
        static readonly Color[] CungLuaC = { C(232, 69, 46), C(255, 164, 58), C(255, 217, 74), C(255, 246, 214) };
        static readonly float[] CungLuaW = { 1, 0.72f, 0.46f, 0.2f };

        void NungCung(Vector2 c, Vector2 d, float w, float lech, float manh)
        {
            var n = new Vector2(-d.y, d.x) * lech;
            var p = new P { pos = c, life = 0.24f, group = Front };
            float day = 0.075f * w * Mathf.Clamp(manh, 0.7f, 1.4f);
            p.draw = (q, k, buf) =>
            {
                float quet = EaseOut(q.age / 0.05f), mong = 1 - 0.8f * SmoothStep(0.25f, 1, k), a = 1 - SmoothStep(0.7f, 1, k);
                const int m = 14;
                for (int li = 0; li < 4; li++)
                {
                    int a0 = mp.Count;
                    for (int side = 0; side < 2; side++)
                        for (int i = 0; i < m; i++)
                        {
                            float s = quet * i / (m - 1);                    // 0 → quet dọc cung
                            float x = s - 0.5f;
                            var pt = q.pos + d * (x * w) + n * ((0.25f - x * x) * 0.9f * w);
                            float hw = day * Mathf.Sin(Mathf.PI * s) * mong * CungLuaW[li];
                            mp.Add(pt + n * (side == 0 ? hw : -hw));
                        }
                    MRibbon(Front, 8 + li * 0.01f, a0, a0 + m, m, CungLuaC[li], a);
                }
            };
            Add(p);
        }

        // VẾT NỨT DUNG NHAM chạy trên đất từ a tới b trong tToi giây rồi nằm lại, nguội dần và khép, sống `song` giây (người dùng 2026-12-01: "dung
        // nham trào dữ dội hơn, vết nứt chạy tới"): đường zig-zag mảng liền bốn lớp trên lớp Đất (mực, vỏ đỏ sẫm, cam, lõi vàng), đầu vết thon nhọn
        // dẫn đầu, lõi phập phồng. phut: đầu vết đi qua mỗi ~0,18 thân thì phụt giọt dung nham, tia lửa, bụi, đá vụn, có lưỡi lửa nhỏ bám đầu vết;
        // nhanh: số nhánh nứt phụ toả ra từ vết chính khi đầu vết đi qua
        static readonly Color NutVo = C(138, 58, 34), NutVoNguoi = C(86, 60, 52);
        readonly List<Vector2> nutP = new List<Vector2>(64);
        readonly List<float> nutS = new List<float>(64);

        P NungNut(Vector2 a, Vector2 b, float tToi, float song, float rong, float tH, bool phut, int nhanh)
        {
            var ab = b - a;
            float L = ab.magnitude;
            if (L < 4) return null;
            var u = ab / L;
            var nn = new Vector2(-u.y, u.x);
            int m = Mathf.Clamp(Mathf.CeilToInt(L / (0.12f * tH)), 2, 28);
            var pts = new Vector2[m + 1];
            var cum = new float[m + 1];
            for (int i = 0; i <= m; i++)
            {
                float x = L * i / m + (i > 0 && i < m ? U(-0.3f, 0.3f) * L / m : 0);
                float lat = i > 0 && i < m ? ((i & 1) == 0 ? 1 : -1) * U(0.35f, 1f) * Mathf.Min(0.035f * tH, 0.5f * L / m) : 0;
                pts[i] = a + u * x + nn * lat;
                if (i > 0) cum[i] = cum[i - 1] + (pts[i] - pts[i - 1]).magnitude;
            }
            float tong = cum[m];
            string pal = Th.pal;
            var p = new P { pos = a, life = Mathf.Max(song, tToi + 0.2f), group = Floor, ph = U(0, 6.28f) };
            Vector2 Diem(float s)
            {
                int i = 1;
                while (i < m && cum[i] < s) i++;
                float f = Mathf.Clamp01((s - cum[i - 1]) / Mathf.Max(1e-3f, cum[i] - cum[i - 1]));
                return Vector2.Lerp(pts[i - 1], pts[i], f);
            }
            float Dau(float age) => tong * (1 - Mathf.Pow(1 - Mathf.Clamp01(age / Mathf.Max(0.02f, tToi)), 1.3f));
            float daPhut = 0, daDau = 0;
            float buoc = Mathf.Max(10, 0.18f * tH);
            int daNhanh = 0;
            p.upd = (q, dt, s) =>
            {
                if (q.age > tToi + 0.05f) return;
                float head = Dau(q.age);
                if (phut)
                {
                    while (daPhut + buoc <= head)
                    {
                        daPhut += buoc;
                        var pp = Diem(daPhut);
                        LavaDrop(pp, new Vector2(U(-60, 60), -U(150, 280)), U(2.6f, 4.2f), pp.y + U(-2, 5), U(0, 1) < 0.3f ? Front : Back);
                        Spark(pp, new Vector2(U(-0.5f, 0.5f), -1), U(160, 300), 0, 5, 300);
                        Bui(pp + new Vector2(U(-4, 4), -2), new Vector2(U(-50, 50), -U(20, 60)), U(0.35f, 0.55f), 3, U(7, 11), Back);
                        if (U(0, 1) < 0.4f) Rock(pp + new Vector2(0, -4), new Vector2(U(-80, 80), -U(220, 360)), pp.y + U(-4, 8), U(9, 13));
                    }
                    if (q.age - daDau > 0.03f && head < tong - 2)
                    {
                        daDau = q.age;
                        var hp = Diem(head);
                        HoaLuoi(Flame(hp, new Vector2(U(-20, 20), -U(60, 120)), U(0.16f, 0.24f), 4, U(8, 12) * Mathf.Clamp(rong / 9, 0.7f, 1.3f), "tron", pal, Front, 2.4f,
                            -200, 1.6f, 0, 0), 1, 0.8f, 0);
                    }
                }
                while (daNhanh < nhanh && head >= tong * (daNhanh + 1f) / (nhanh + 1f))
                {
                    daNhanh++;
                    var g = Diem(tong * daNhanh / (nhanh + 1f));
                    float sg = (daNhanh & 1) == 0 ? 1 : -1;
                    var dn = Unit(u * U(0.6f, 0.85f) + nn * sg * U(0.5f, 0.8f));
                    NungNut(g, g + dn * U(0.22f, 0.38f) * tH, 0.1f, Mathf.Max(0.3f, q.life - q.age), rong * 0.6f, tH, false, 0);
                }
            };
            p.draw = (q, k, buf) =>
            {
                float head = Dau(q.age);
                if (head < 3) return;
                float nguoi = SmoothStep(0.35f, 0.85f, k), khep = 1 - SmoothStep(0.8f, 1, k), a = 1 - SmoothStep(0.9f, 1, k);
                nutP.Clear();
                nutS.Clear();
                for (int i = 0; i <= m && cum[i] < head; i++)
                {
                    nutP.Add(pts[i]);
                    nutS.Add(cum[i]);
                }
                nutP.Add(Diem(head));
                nutS.Add(head);
                int n = nutP.Count;
                if (n < 2) return;
                float dauNhon = Mathf.Max(6, 0.1f * tH), goc0 = Mathf.Max(5, 0.05f * tH);
                for (int li = 0; li < 4; li++)
                {
                    float lw = li == 1 ? 1 : li == 2 ? 0.62f * (1 - nguoi) : li == 3 ? 0.32f * Mathf.Clamp01(1 - 1.5f * nguoi) : 1;
                    if (li >= 2 && lw < 0.02f) continue;
                    var col = li == 0 ? Ink : li == 1 ? Color.Lerp(NutVo, NutVoNguoi, nguoi) : li == 2 ? C(240, 112, 42) : C(255, 217, 74);
                    int a0 = mp.Count;
                    for (int side = 0; side < 2; side++)
                        for (int i = 0; i < n; i++)
                        {
                            Vector2 e1 = i > 0 ? nutP[i] - nutP[i - 1] : nutP[1] - nutP[0];
                            Vector2 e2 = i < n - 1 ? nutP[i + 1] - nutP[i] : e1;
                            var t2 = Unit(Unit(e1) + Unit(e2));
                            var nm = new Vector2(-t2.y, t2.x);
                            float sv = nutS[i];
                            float tp = Mathf.Min(1, sv / goc0 + 0.25f) * Mathf.Min(1, (head - sv) / dauNhon + 0.04f);
                            float w = rong * tp * khep * (1 + 0.16f * Mathf.Sin(sv * 0.21f + q.age * 23 + q.ph)) * lw + (li == 0 ? 2f * khep : 0);
                            mp.Add(nutP[i] + nm * (side == 0 ? w : -w));
                        }
                    MRibbon(Floor, 2.2f + li * 0.01f, a0, a0 + n, n, col, a);
                }
            };
            return Add(p);
        }

        // DUNG NHAM TRÀO dưới chân đối thủ (gọi ĐÚNG lúc trào): cotGiua: cột "nham" lớn trước tướng dời về phía người ra chiêu; hai cột phụ sau lưng
        // hai bên so le (mỗi cột một nhịp trúng + rung); lõi dung nham dẻo phun sau lưng; chớp sát đất, hố dung nham, hai vòng cung dẹt, vệt cháy,
        // hai đợt giọt dung nham văng, đá văng nảy, mảnh theo chủ đề; noThan: nổ lửa ở thân; khói than tách cụm bay lên, tro.
        // sc: độ to (mana ~1, chiêu cuối 1,15); huong: hướng đòn (+1 sang phải, −1 sang trái)
        void NungTrao(Vector2 foeFeet, Vector2 foeBody, float tH, float sc, float huong, bool cotGiua, bool noThan)
        {
            float gy = foeFeet.y;
            string pal = Th.pal;
            bool fb = HasFb("nham");
            Shake?.Invoke(0.75f * sc);
            FlashScreen?.Invoke(new Color(1, 0.88f, 0.66f, 0.18f));
            HoaTrung?.Invoke(foeBody, 0.75f);
            Nhip?.Invoke("trao", 0.85f, 1f);
            HoaChop(foeFeet + new Vector2(0, -0.1f * tH), 0.5f * tH * sc, 0.1f);
            Crater(foeFeet + new Vector2(0, 5), 30 * sc, 1.9f, tH);
            HoaCung(foeFeet + new Vector2(0, 2), 0.15f * tH, 1.2f * tH * sc, 0.5f, Th.ring);
            var r2 = Th.ring2;
            At(0.07f, () => HoaCung(foeFeet + new Vector2(0, 2), 0.1f * tH, 0.85f * tH * sc, 0.42f, r2));
            HoaVetChay(foeFeet + new Vector2(0, 2), 1.0f * tH * sc);
            Extra(foeFeet + new Vector2(0, -20), Mathf.RoundToInt(5 * sc), 400);
            if (cotGiua)
            {
                if (fb) Fb("nham", foeFeet + new Vector2(-huong * NoLech * tH, 3), 1.75f * tH * sc, NoNhom, 28, 1.25f, 0, huong < 0, null, 1, -1, 2);
                Every(0, 0.3f, 38 * sc, x =>
                {
                    var q = Flame(foeFeet + new Vector2(U(-0.12f, 0.12f) * tH, -2), new Vector2(U(-70, 70), -U(620, 900) * (1 - 0.4f * x)), U(0.55f, 0.7f), 11 * sc, 19 * sc,
                        "krn", "nham", Back, 0.6f, 1500, 1.5f, 0, 0);
                    q.stretchK = 700;
                    q.sizeFn = (z, kk) => (z.r0 + (z.r1 - z.r0) * Mathf.Min(1, kk / 0.3f)) * (1 - Mathf.Max(0, (kk - 0.75f) / 0.25f));
                });
            }
            for (int w = 0; w < 2; w++)
            {
                int n = Mathf.RoundToInt((w == 0 ? 12 : 7) * sc);
                At(w * 0.1f, () =>
                {
                    for (int i = 0; i < n; i++)
                    {
                        float a = (-90 + U(-42, 42)) * Mathf.Deg2Rad;
                        LavaDrop(foeFeet + new Vector2(U(-0.2f, 0.2f) * tH, -4), new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * U(320, 620), U(5, 8.5f), gy + U(-10, 18),
                            U(0, 1) < 0.3f ? Front : Back);
                    }
                });
            }
            for (int i = 0; i < Mathf.RoundToInt(5 * sc); i++)
            {
                float a = (-90 + U(-58, 58)) * Mathf.Deg2Rad;
                Rock(foeFeet + new Vector2(0, -6), new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * U(380, 700), gy + U(-14, 22));
            }
            // hai cột phụ: phía người ra chiêu trước, phía bên kia sau
            for (int j = 0; j < 2; j++)
            {
                float s = j == 0 ? -huong : huong;
                At(0.07f + 0.09f * j, () =>
                {
                    var p = foeFeet + new Vector2(s * 0.62f * tH * sc, -3);
                    Shake?.Invoke(0.35f * sc);
                    HoaTrung?.Invoke(foeBody, 0.45f);
                    Crater(p + new Vector2(0, 4), 18 * sc, 1.5f, tH);
                    if (fb) Fb("nham", p, 1.15f * tH * sc, Back, 26, 1.35f, 0, s > 0, null, 1, -1, 2);
                    else
                        for (int i = 0; i < 10; i++)
                            Flame(p + new Vector2(U(-8, 8), -2), new Vector2(U(-50, 50), -U(420, 640)), U(0.5f, 0.65f), 8, 15 * sc, "krn", "nham", Back, 0.6f, 1500, 1.5f, 0, 0);
                    HoaChop(p + new Vector2(0, -0.08f * tH), 0.26f * tH * sc, 0.08f);
                    for (int i = 0; i < 4; i++)
                    {
                        float a = (-90 + s * U(5, 45)) * Mathf.Deg2Rad;
                        LavaDrop(p, new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * U(260, 440), U(4, 6.5f), gy + U(-10, 14), Back);
                    }
                    Rock(p + new Vector2(0, -6), new Vector2(s * U(80, 220), -U(380, 560)), gy + U(-10, 18));
                });
            }
            if (noThan) At(0.04f, () => HoaNo(foeBody + new Vector2(-huong * 0.08f * tH, 0.05f * tH), 0.72f, tH, null, Front, huong));
            // khói than: cụm to bốc lên quanh thân rồi thưa dần, tro
            for (int i = 0; i < 4; i++)
            {
                int ii = i;
                At(0.18f + 0.1f * i, () => NungKhoi(foeFeet + new Vector2((ii - 1.5f) * 0.3f * tH + U(-0.08f, 0.08f) * tH, -U(0.55f, 1.1f) * tH), U(0.17f, 0.24f) * tH * sc,
                    Back, new Vector2(U(-25, 25), -U(55, 95)), U(1.1f, 1.5f)));
            }
            Every(0.4f, 1.4f, 3, x => NungKhoi(foeFeet + new Vector2(U(-0.5f, 0.5f) * tH, -U(0.2f, 0.6f) * tH), U(0.12f, 0.17f) * tH, Back,
                new Vector2(U(-20, 20), -U(40, 80)), U(0.9f, 1.2f)));
            for (int i = 0; i < 6; i++) Ash(foeBody + U2(-30, 30), new Vector2(U(-70, 70), -U(100, 170)));
            HoaTan(foeBody, new Vector2(U(-50, 50), -U(110, 170)), 0, 4);
        }

        // VỆT LỬA bám vật bay (kiếm phóng): duoi(): chỗ chuôi (đuôi vệt), dau(): chỗ mũi, theo giờ hiện tại. Sống dai giây. Gồm: dải lửa mảng liền
        // thon dài bám đường chuôi vừa đi (0,07 s gần nhất; đỏ, cam, vàng, kem, không viền), lưỡi lửa chữ S rải dày theo quãng, tia lửa, vệt
        // "duoi_lua" (lửa đậm nguội thành khói) sau tướng. rong: nửa bề dày dải ở sát chuôi. moiBuoc: báo hướng bay hiện tại
        void NungVetKiem(Func<Vector2> duoi, Func<Vector2> dau, float dai, float rong, float casterH, float sc, Action<Vector2> moiBuoc)
        {
            string pal = Th.pal;
            var vet = new List<Vector3>(16); // x, y, giờ sân
            var last = duoi();
            var p = new P { pos = last, life = dai + 0.08f, group = Front };
            float rai = 0;
            p.upd = (q, dt, s) =>
            {
                if (q.age > dai) return;
                var cur = duoi();
                var mv = cur - last;
                float len = mv.magnitude;
                if (len > 0.5f)
                {
                    var d = Unit(dau() - cur);
                    moiBuoc?.Invoke(d);
                    rai += len;
                    float buoc = Mathf.Max(12, 0.09f * casterH);
                    int lan = 0;
                    while (rai >= buoc && lan < 4)
                    {
                        rai -= buoc;
                        lan++;
                        var pp = Vector2.Lerp(cur, last, rai / len) + U2(-3, 3);
                        HoaLuoi(Flame(pp, -d * U(60, 150) + new Vector2(-d.y, d.x) * U(-40, 40) + new Vector2(0, -30), U(0.12f, 0.18f), 6, U(9, 13) * sc, "tron", pal,
                            Front, 4, -120, 1.7f, 0, 0), 1, 0.2f, 0);
                        if (U(0, 1) < 0.5f) Spark(pp, -d + U2(-0.4f, 0.4f), U(160, 300), U(0.16f, 0.26f), 5, 150);
                    }
                    vet.Add(new Vector3(cur.x, cur.y, s.T));
                    last = cur;
                }
                q.pos = cur;
            };
            p.draw = (q, k, buf) =>
            {
                float now = T;
                while (vet.Count > 0 && now - vet[0].z > 0.07f) vet.RemoveAt(0);
                int n = vet.Count;
                if (n < 2) return;
                for (int li = 0; li < 4; li++)
                {
                    int a0 = mp.Count;
                    for (int side = 0; side < 2; side++)
                        for (int i = n - 1; i >= 0; i--)
                        {
                            var pi = new Vector2(vet[i].x, vet[i].y);
                            var e = i > 0 ? pi - new Vector2(vet[i - 1].x, vet[i - 1].y) : new Vector2(vet[1].x - vet[0].x, vet[1].y - vet[0].y);
                            var t2 = Unit(e);
                            var nm = new Vector2(-t2.y, t2.x);
                            float f = (float)i / (n - 1); // 1 ở chuôi, 0 ở cuối vệt
                            float hw = rong * Mathf.Pow(f, 0.7f) * CungLuaW[li] * (1 + 0.12f * Mathf.Sin(now * 40 + i));
                            mp.Add(pi + nm * (side == 0 ? hw : -hw));
                        }
                    MRibbon(Front, 7 + li * 0.01f, a0, a0 + n, n, CungLuaC[li]);
                }
            };
            Add(p);
            DuoiLua(duoi, () => p.age < dai, Mathf.Max(6, 0.065f * casterH * sc), Back, 26, 1.7f, 2.2f);
        }
    }
}

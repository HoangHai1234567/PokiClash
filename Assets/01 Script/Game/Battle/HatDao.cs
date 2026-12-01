// Bộ VIÊM ĐAO (quỷ lửa vác đại đao, suất giap_long đảo Hỏa; rig ArtGen/Spine/inbox/quy_dao_ghichu.md, dạng 1 quy_dao_non, dạng 2 quy_dao_1).
// 2026-12-01 (người dùng thử ở màn thử chiêu: "chiêu mana và chiêu cuối chưa đủ ẤN TƯỢNG, chưa đủ IMPACT và FX, làm đẹp hơn nữa"):
//  - chiêu mana n_dao_trao (dạng 1 n_dao_trao1; trước: mã cũ "dat_trao" = Eruption phát ở khung trúng): đi đường "n_" (phát từ đầu clip cast,
//    biết lead = giờ bổ cắm đất 1,14) để có pha TỤ: lúc gồng đao giơ quá đầu (0,60–1,04) lưỡi đao bốc lửa, tàn lửa từ đất xoắn vào lưỡi; vung
//    xuống để lại vệt lửa theo mũi đao; BỔ CẮM ĐẤT: khựng, chớp, hố dung nham, vòng sóng, đá văng, bụi toả, đất nứt hình sao; VẾT NỨT DUNG
//    NHAM chạy từ chỗ đao cắm tới chân đối thủ (phụt giọt, tia, đá dọc đường, nhánh nứt phụ); đất dưới đối thủ phồng nứt rồi DUNG NHAM TRÀO
//    (cột giữa, hai cột phụ so le, giọt hai đợt, đá, khói than). Cảm giác trúng / số sát thương dời tới lúc trào (giờ trả về).
//  - chiêu cuối n_dao_lien (dạng 1 n_dao_lien1; chuyển từ HatChieuDoiMau.cs): lao tới để lại vệt lửa trên đất; bảy nhát chém liên hoàn, mỗi
//    nhát một cung lưỡi liềm lửa + lửa trúng đích + lửa chữ S phụt + tia lửa + tiếng riêng; nhát đâm có lửa phụt xuyên; bật nhảy: bụi; trên
//    không: lưỡi đao bốc lửa, tàn lửa xoắn vào; bổ xuống để lại vệt lửa; NHÁT BỔ KẾT: cung chém dọc khổng lồ + vệt sáng giáng, quả nổ "no",
//    đất nứt toả hình sao, hai cột dung nham, hố, vòng sóng, đá, khói than.
// Lưỡi đao đọc chỗ thật qua XuongTuong (xương wuqi_03 chuôi, than_dao, mui_dao); clip skill lao tới (sân nắn quãng lao 72 %) nên chỗ thật = chỗ
// đáp + (xương − move). Ô xem tướng không có XuongTuong: bỏ phần bám lưỡi đao, giữ phần ở đất / ở đối thủ. Hàm Nung… dùng chung ở HatDat.cs.
using System;
using UnityEngine;

namespace PokiClash
{
    public sealed partial class HatLua
    {
        // ================= CHIÊU MANA: gồng đao bốc lửa, bổ cắm đất, vết nứt dung nham chạy tới, dung nham trào =================
        // mốc clip cast (giây): tu 0,60 (gồng tụ lửa 0,64–1,04, bờm bùng), chem 1,04, bổ cắm đất 1,14 (= lead), giữ tới 1,60
        const float DaoGong = 0.54f, DaoVung = 0.10f;

        // manh: dạng 1 0,8 (đao ngắn, con nhỏ), dạng 2 1. Trả giờ tới lúc dung nham trào ở chân đối thủ
        public float NDaoTrao(Vector2 casterFeet, float casterH, Vector2 foeFeet, Vector2 foeBody, float tH, float lead, float manh = 1)
        {
            float L = Mathf.Max(0.3f, lead);
            float dir = foeFeet.x >= casterFeet.x ? 1 : -1;
            var xuong = XuongTuong;
            float goc = T;
            Vector2? Xg(string bone) => xuong?.Invoke(bone, Vector2.zero); // clip cast đứng tại chỗ: chỗ trên sân là chỗ thật
            string pal = Th.pal;
            var pc = Pal[pal];
            float tG = Mathf.Max(0.02f, L - DaoGong);

            // chỗ đao cắm (tính lúc bổ): chỗ lưỡi (chuôi → mũi) cắt đường đất ngang chân, giữ trong 0,25–0,6 chiều cao trước mặt; ô xem tướng 0,3
            Vector2 ChoCam()
            {
                float gy = casterFeet.y + 2, fwd = 0.3f * casterH;
                var g = Xg("wuqi_03");
                var m = Xg("mui_dao");
                if (g.HasValue && m.HasValue)
                {
                    var a = g.Value;
                    var b = m.Value;
                    var c = b.y > gy && a.y < gy ? Vector2.Lerp(a, b, (gy - a.y) / (b.y - a.y)) : b;
                    fwd = Mathf.Clamp((c.x - casterFeet.x) * dir, 0.25f * casterH, 0.6f * casterH);
                }
                return new Vector2(casterFeet.x + dir * fwd, gy);
            }

            // GỒNG: lưỡi đao giơ quá đầu bốc lửa, tàn lửa từ đất quanh chân xoắn vào lưỡi, đất dưới chân sủi tàn lửa, rung từng nhịp
            NungAt(tG, () =>
            {
                Nhip?.Invoke("tu", 0.6f, 1f);
                Shake?.Invoke(0.06f);
            });
            At(tG + 0.16f, () => Shake?.Invoke(0.07f));
            At(tG + 0.32f, () => Shake?.Invoke(0.09f));
            if (xuong != null)
            {
                Every(tG + 0.04f, L - DaoVung, x => (20 + 26 * x) * manh, x =>
                {
                    var g = Xg("wuqi_03");
                    var m = Xg("mui_dao");
                    if (!g.HasValue || !m.HasValue) return;
                    var p = Vector2.Lerp(g.Value, m.Value, U(0.3f, 1f));
                    HoaLuoi(Flame(p + U2(-4, 4), new Vector2(U(-25, 25), -U(70, 140)), U(0.2f, 0.3f), 5, U(9, 14) * manh * (0.6f + 0.4f * x), "tron", pal, Front,
                        2.5f, -220, 1.7f, 0, 0), 1, 0.85f, 0.03f);
                });
                Every(tG + 0.04f, L - DaoVung - 0.02f, x => 10 + 20 * x, x =>
                {
                    var tu = casterFeet + new Vector2(U(-0.8f, 0.8f) * casterH, U(-4, 4));
                    HoaHut(_ => Xg("than_dao") ?? casterFeet + new Vector2(0, -1.1f * casterH), _ => 0.05f * casterH, tu, U(0.3f, 0.42f), U(0, 1) < 0.5f ? pc[1] : pc[2],
                        U(0, 1) < 0.5f ? -1 : 1, goc + L - 0.05f);
                });
            }
            else Every(tG, L - DaoVung, 12, x => Ember(casterFeet + new Vector2(U(-0.5f, 0.5f) * casterH, -U(0, 0.3f) * casterH), new Vector2(U(-20, 20), -U(90, 160)),
                U(0.5f, 0.8f), 8));
            Every(tG, L - 0.02f, 7, x => HoaTan(casterFeet + new Vector2(U(-0.45f, 0.45f) * casterH, U(-4, 2)), new Vector2(U(-20, 20), -U(60, 110)), U(0.4f, 0.6f), 2, Back));

            // VUNG XUỐNG: lửa rải theo đường mũi và thân đao vừa quét
            if (xuong != null)
                NungAt(L - DaoVung, () => NungVetDao(() => Xg("mui_dao"), () => Xg("than_dao"), DaoVung + 0.03f, 12 * manh));

            // BỔ CẮM ĐẤT: khựng, chớp, hố dung nham, vòng sóng, đá văng, bụi toả, đất nứt hình sao quanh chỗ cắm; vết nứt dung nham chạy tới đối thủ
            var dich = foeFeet + new Vector2(-dir * 0.1f * tH, 2);
            float quang = Mathf.Max(20, (dich - casterFeet).magnitude);
            float tChay = Mathf.Clamp(quang / 950f, 0.2f, 0.36f);
            NungAt(L, () =>
            {
                var c0 = ChoCam();
                Khung?.Invoke(0.06f);
                Shake?.Invoke(0.55f * manh);
                FlashScreen?.Invoke(new Color(1, 0.88f, 0.66f, 0.12f));
                Nhip?.Invoke("dap", 0.9f, 1f);
                Nhip?.Invoke("nut", 0.7f, 1f);
                HoaChop(c0 + new Vector2(0, -0.1f * casterH), 0.45f * casterH * manh, 0.1f);
                Crater(c0 + new Vector2(0, 3), 22 * manh, 1.7f, casterH);
                HoaCung(c0, 0.1f * casterH, 0.95f * casterH * manh, 0.45f, Th.ring);
                HoaVetChay(c0, 0.8f * casterH * manh);
                for (int i = 0; i < 5; i++)
                {
                    float a = (-90 + U(-60, 60)) * Mathf.Deg2Rad;
                    Rock(c0 + new Vector2(0, -6), new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * U(320, 600), c0.y + U(-10, 16));
                }
                for (int i = 0; i < 8; i++)
                    LavaDrop(c0 + new Vector2(U(-10, 10), -4), new Vector2(U(-200, 200), -U(220, 420)), U(3.5f, 6f), c0.y + U(-8, 14), U(0, 1) < 0.35f ? Front : Back);
                for (int i = 0; i < 10; i++)
                {
                    float a = 6.28f * (i + U(-0.3f, 0.3f)) / 10;
                    Bui(c0 + new Vector2(Mathf.Cos(a) * 0.12f * casterH, Mathf.Sin(a) * 0.04f * casterH - 2),
                        new Vector2(Mathf.Cos(a) * U(160, 300), Mathf.Sin(a) * U(40, 90) - U(10, 40)), U(0.4f, 0.6f), 4, U(10, 15), Back);
                }
                NungKhoi(c0 + new Vector2(-dir * 0.15f * casterH, -0.1f * casterH), 0.12f * casterH, Back, new Vector2(-dir * 20, -60), 1.0f);
                NungKhoi(c0 + new Vector2(dir * 0.1f * casterH, -0.05f * casterH), 0.1f * casterH, Back, new Vector2(dir * 20, -50), 0.9f);
                // đất nứt hình sao quanh chỗ cắm, rồi vết nứt chính chạy tới đối thủ (nhánh phụ toả ra dọc đường)
                for (int i = 0; i < 3; i++)
                {
                    float a = (i == 0 ? 180 : i == 1 ? 125 : 235) * Mathf.Deg2Rad;
                    var dn = new Vector2(dir * Mathf.Cos(a), Mathf.Sin(a) * 0.4f);
                    NungNut(c0, c0 + Unit(dn) * U(0.3f, 0.45f) * casterH, 0.09f, 1.5f, 0.032f * tH * manh, tH, false, 0);
                }
                NungNut(c0, dich, tChay, tChay + 1.7f, 0.045f * tH * manh, tH, true, 2);
            });
            Every(L + 0.05f, L + tChay, 9, x => Shake?.Invoke(0.1f));
            // ĐẤT PHỒNG dưới đối thủ: nứt toả, sủi dung nham, bụi
            NungAt(L + tChay - 0.07f, () =>
            {
                Shake?.Invoke(0.25f);
                for (int i = 0; i < 4; i++)
                {
                    float a = (45 + 90 * i + U(-20, 20)) * Mathf.Deg2Rad;
                    NungNut(dich, dich + new Vector2(Mathf.Cos(a) * 0.4f, Mathf.Sin(a) * 0.14f) * tH, 0.07f, 1.6f, 0.035f * tH * manh, tH, false, 0);
                }
                for (int i = 0; i < 5; i++)
                    LavaDrop(dich + new Vector2(U(-0.3f, 0.3f) * tH, -2), new Vector2(U(-50, 50), -U(130, 230)), U(2.6f, 4f), dich.y + U(-4, 6), Back);
                for (int i = 0; i < 6; i++)
                {
                    float sd = (i & 1) == 0 ? 1 : -1;
                    Bui(foeFeet + new Vector2(sd * U(0.1f, 0.4f) * tH, U(-4, 2)), new Vector2(sd * U(120, 260), -U(20, 60)), U(0.4f, 0.6f), 4, U(10, 14), Back);
                }
            });
            // DUNG NHAM TRÀO
            NungAt(L + tChay, () =>
            {
                Nhip?.Invoke("no", 0.85f, 0.96f);
                NungTrao(foeFeet, foeBody, tH, 1.1f * manh, dir, true, true);
            });
            return L + tChay;
        }

        // LỬA THEO LƯỠI ĐAO đang vung (mui(), than(): chỗ mũi, thân đao theo giờ; null thì thôi), sống dai giây: rải lưỡi lửa chữ S dày theo quãng
        // mũi và thân vừa quét (thành một cung lửa theo đường vung), vài tia lửa
        void NungVetDao(Func<Vector2?> mui, Func<Vector2?> than, float dai, float co)
        {
            string pal = Th.pal;
            Vector2? m0 = mui(), t0 = than();
            float rai = 0;
            var p = new P { life = dai, group = Front };
            p.upd = (q, dt, s) =>
            {
                var m1 = mui();
                var t1 = than();
                if (!m1.HasValue || !t1.HasValue || !m0.HasValue || !t0.HasValue)
                {
                    m0 = m1;
                    t0 = t1;
                    return;
                }
                var mv = m1.Value - m0.Value;
                float len = mv.magnitude;
                rai += len;
                int lan = 0;
                while (rai >= 11 && lan < 8)
                {
                    rai -= 11;
                    lan++;
                    float f = len > 1e-3f ? rai / len : 0;
                    var pm = Vector2.Lerp(m1.Value, m0.Value, f);
                    var pt = Vector2.Lerp(t1.Value, t0.Value, f);
                    var d = len > 1e-3f ? mv / len : Vector2.zero;
                    HoaLuoi(Flame(Vector2.Lerp(pt, pm, U(0.2f, 1f)), -d * U(40, 120) + new Vector2(0, -40), U(0.14f, 0.22f), 6, U(0.85f, 1.2f) * co, "tron", pal, Front, 4,
                        -140, 1.7f, 0, 0), 1, 0.3f, 0);
                    if (U(0, 1) < 0.4f) Spark(pm, d + U2(-0.4f, 0.4f), U(200, 360), U(0.16f, 0.24f), 5, 200);
                }
                m0 = m1;
                t0 = t1;
            };
            Add(p);
        }

        // ================= CHIÊU CUỐI: lao tới, bảy nhát chém lửa, bật nhảy, bổ kết nổ lớn =================
        // mốc clip skill (ArtGen/Spine/inbox/quy_dao_ghichu.md: skill 2,67 s = skill_04_1 + lao tới 0,10–0,28): bảy nhát chém, bật nhảy vọt 1,38, đao
        // giơ trên không 1,46–1,82, rơi bổ cắm đất ở khung trúng (hitTimes skill 1,87, cả hai dạng)
        static readonly float[] DaoChemT = { 0.30f, 0.42f, 0.60f, 0.74f, 0.86f, 0.98f, 1.24f };
        // góc lưỡi chém theo kiểu nhát (độ; 0 = ngang về phía đối thủ, dương = chúc xuống): quét ngang, xoay chém, hất lên, bổ, quét, xoay, đâm
        static readonly float[] DaoChemGoc = { 4, -28, 34, -62, 12, -36, 70 };
        const float DaoBoT = 1.87f, DaoLao = 0.10f, DaoLaoXong = 0.28f, DaoNhay = 1.38f, DaoGio = 1.46f, DaoGiang = 1.80f;

        // manh: dạng 1 0,8, dạng 2 1. Không có lưới shader thì cung chém là dải lưỡi liềm mảng liền (NungCung)
        public float NDaoLien(Vector2 casterFeet, Vector2 foeBody, Vector2 foeFeet, float tH, float lead, float manh = 1)
        {
            float side = foeFeet.x < casterFeet.x ? 1 : -1; // phía con ra chiêu so với đối thủ
            float dir = -side;
            float L = Mathf.Max(0.5f, lead), k = L / DaoBoT; // co giãn mốc theo khung trúng thật của clip
            var xuong = XuongTuong;
            float goc = T;
            string pal = Th.pal;
            var pc = Pal[pal];
            // chỗ đáp cú lao (sân nắn quãng lao của clip tới 72 % quãng, xương move đứng yên sau cú lao): chỗ thật của xương = chỗ đáp + (xương − move)
            var dat = casterFeet + (foeFeet - casterFeet) * 0.72f;
            Vector2? Dao(string bone)
            {
                if (xuong == null) return null;
                var v = xuong(bone, Vector2.zero);
                var mv = xuong("move", Vector2.zero);
                return v.HasValue && mv.HasValue ? dat + v.Value - mv.Value : (Vector2?)null;
            }

            // LAO TỚI: bụi bật sau gót, lửa liếm trên đất theo đường lao, vệt cháy
            NungAt(DaoLao * k, () =>
            {
                Shake?.Invoke(0.14f);
                for (int i = 0; i < 6; i++)
                    Bui(casterFeet + new Vector2(dir * U(-0.1f, 0.15f) * tH, U(-4, 2)), new Vector2(-dir * U(100, 260), -U(10, 60)), U(0.35f, 0.55f), 4, U(10, 15), Back);
                HoaCung(casterFeet + new Vector2(0, 2), 0.08f * tH, 0.55f * tH, 0.32f, Th.ring);
            });
            Every(DaoLao * k, DaoLaoXong * k, 50, x =>
            {
                var p = Vector2.Lerp(casterFeet, dat, x) + new Vector2(U(-6, 6), U(-3, 3));
                HoaLuoi(Flame(p, new Vector2(-dir * U(20, 60), -U(50, 100)), U(0.22f, 0.32f), 5, U(9, 13) * manh, "tron", pal, Back, 2.4f, -200, 1.6f, 0, 0), 1, 0.7f, 0.04f);
                if (U(0, 1) < 0.35f) HoaVetChay(p + new Vector2(0, 2), 0.24f * tH, 1.2f);
            });

            // BẢY NHÁT CHÉM LỬA trên thân đối thủ, đổi chiều xen kẽ; nhát đâm cuối chuỗi có nổ nhỏ + lửa phụt xuyên
            for (int i = 0; i < DaoChemT.Length; i++)
            {
                int ii = i;
                bool cuoi = i == DaoChemT.Length - 1;
                NungAt(DaoChemT[i] * k, () =>
                {
                    float an = (dir > 0 ? 0 : 180) + DaoChemGoc[ii] * dir + U(-5, 5);
                    var d = NHuong(an);
                    var c = foeBody + new Vector2(U(-0.08f, 0.08f), U(-0.1f, 0.06f)) * tH;
                    NungChem(c, d, (cuoi ? 1.55f : 1.3f) * tH, tH, (cuoi ? 1.3f : 1f) * manh, ii % 2 == 1, "chem", 0.94f + 0.03f * ii);
                    if (cuoi)
                    {
                        HoaNo(c, 0.55f * manh, tH, null, Front, dir);
                        NungXuyen(c, d, tH, 1.1f * manh);
                    }
                });
            }

            // BẬT NHẢY: bụi toả ở chỗ đáp, vòng sóng nhỏ
            NungAt(DaoNhay * k, () =>
            {
                Shake?.Invoke(0.15f);
                HoaCung(dat + new Vector2(0, 2), 0.08f * tH, 0.6f * tH, 0.35f, Th.ring);
                for (int i = 0; i < 8; i++)
                {
                    float a = 6.28f * (i + U(-0.3f, 0.3f)) / 8;
                    Bui(dat + new Vector2(Mathf.Cos(a) * 0.1f * tH, Mathf.Sin(a) * 0.04f * tH - 2), new Vector2(Mathf.Cos(a) * U(140, 260), Mathf.Sin(a) * U(30, 70) - U(10, 40)),
                        U(0.4f, 0.6f), 4, U(10, 14), Back);
                }
            });
            // TRÊN KHÔNG: lưỡi đao giơ cao bốc lửa, tàn lửa xoắn vào lưỡi (ô xem tướng: tàn lửa bốc lên quanh đối thủ)
            NungAt(DaoGio * k, () =>
            {
                Nhip?.Invoke("tu", 0.6f, 1.05f);
                Shake?.Invoke(0.08f);
            });
            if (xuong != null)
            {
                Every(DaoGio * k, DaoGiang * k, x => (24 + 24 * x) * manh, x =>
                {
                    var g = Dao("wuqi_03");
                    var m = Dao("mui_dao");
                    if (!g.HasValue || !m.HasValue) return;
                    var p = Vector2.Lerp(g.Value, m.Value, U(0.3f, 1f));
                    HoaLuoi(Flame(p + U2(-4, 4), new Vector2(U(-25, 25), -U(70, 140)), U(0.2f, 0.3f), 5, U(10, 15) * manh * (0.6f + 0.4f * x), "tron", pal, Front, 2.5f,
                        -220, 1.7f, 0, 0), 1, 0.85f, 0.03f);
                });
                Every(DaoGio * k, DaoGiang * k - 0.02f, x => 12 + 18 * x, x =>
                {
                    var tu = foeFeet + new Vector2(U(-0.8f, 0.8f) * tH, -U(0, 0.5f) * tH);
                    HoaHut(_ => Dao("than_dao") ?? foeFeet + new Vector2(0, -1.4f * tH), _ => 0.05f * tH, tu, U(0.28f, 0.38f), U(0, 1) < 0.5f ? pc[1] : pc[2],
                        U(0, 1) < 0.5f ? -1 : 1, goc + DaoGiang * k);
                });
                NungAt(DaoGiang * k, () => NungVetDao(() => Dao("mui_dao"), () => Dao("than_dao"), L - DaoGiang * k + 0.03f, 14 * manh));
            }
            else Every(DaoGio * k, DaoGiang * k, 14, x => Ember(foeFeet + new Vector2(U(-0.6f, 0.6f) * tH, -U(0, 0.4f) * tH), new Vector2(U(-20, 20), -U(90, 160)),
                U(0.5f, 0.8f), 8));

            // NHÁT BỔ KẾT: cung chém dọc khổng lồ + vệt sáng giáng xuống, quả nổ "no", đất nứt toả hình sao, hai cột dung nham, hố, vòng sóng, đá, khói than
            NungAt(L, () =>
            {
                var c = foeBody + new Vector2(0, -0.05f * tH);
                var g0 = foeFeet + new Vector2(-dir * 0.05f * tH, 2);
                Nhip?.Invoke("no", 0.95f, 0.94f);
                Shake?.Invoke(0.95f * manh);
                FlashScreen?.Invoke(new Color(1, 0.86f, 0.62f, manh < 0.9f ? 0.16f : 0.24f));
                HoaTrung?.Invoke(foeBody, 0.9f);
                if (NuocShaderOn)
                {
                    const int pl = HatNuocFx.PalLua;
                    NFbDoan(Front, 6.4f, _ => c, 0.26f, NFb.ChemVong, 0, 9, 1.9f * tH * manh, 2.2f * tH * manh, 180 + U(-6, 6), 0.3f, 0.1f, pal: pl);
                    NFbPhat(Front, 6.45f, c + new Vector2(0, -0.45f * tH), new Vector2(0, 900), 0.16f, NFb.VetSang, 1.8f * tH * manh, 2.1f * tH * manh, 90, 0.3f, 0.3f, 2,
                        pal: pl);
                }
                else NungCung(c, new Vector2(0, 1), 1.9f * tH * manh, dir, 1.4f * manh);
                HoaChop(c, 0.6f * tH * manh, 0.1f);
                HoaNo(c, 1.3f * manh, tH, foeFeet, Front, dir); // quả nổ "no" cao ~1,55 thân (BigBurst cũ 1,43)
                for (int i = 0; i < 5; i++)
                {
                    float a = (i * 72 + U(-18, 18)) * Mathf.Deg2Rad;
                    NungNut(g0, g0 + new Vector2(Mathf.Cos(a) * U(0.55f, 0.85f), Mathf.Sin(a) * U(0.18f, 0.26f)) * tH, 0.12f, 1.8f, 0.045f * tH * manh, tH, i < 2, i < 2 ? 1 : 0);
                }
                NungTrao(foeFeet, foeBody, tH, 1.15f * manh, dir, false, false);
                if (HasFb("lua_lap")) HoaFbLua(foeFeet + new Vector2(0, -2), 1.2f * tH * manh, 0.6f, Back, 24, 0.08f, 0.5f, 1.2f);
            });
            return L;
        }
    }
}

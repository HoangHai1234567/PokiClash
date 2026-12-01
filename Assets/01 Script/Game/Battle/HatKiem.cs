// Bộ của VOỌC TƯỚNG (2026-11-12, voọc kiếm sĩ giáp lá, suất tho_hoang đảo Mộc; rig ArtGen/Spine/kiem_si_rig.py, clip kiem_si_clip.py).
// Người dùng: "chiêu cast mana: cúi xuống hold, rút kiếm chém, trong lúc hold có thể move tới đối thủ"; "chiêu cuối: rút ra 2 kiếm rồi
// biến mất cực nhanh, spawn các ảo ảnh chém tướng địch ở nhiều góc, về lại vị trí ban đầu rồi đóng kiếm; khi đóng kiếm tướng địch bị
// chém liên tục từ các vết trước". Ảo ảnh là mảnh của RIG (xương far / ao_*, sân lái tới đúng đối thủ); lớp này lo vệt chém, sẹo
// chém nằm lại trên đối thủ, loạt chém nổ lại lúc tra kiếm, bụi, gió, lá bị cắt.
// Đi chung đường bộ Thủy / Mộc (HatNuoc.PlayNuoc, mã "n_"): phát lúc clip BẮT ĐẦU kèm lead (giờ trúng của clip), màu lấy từ WThemes.
// Mốc của clip: cast: cúi lead − 0,73, lướt tới lúc giữ thế tới lead − 0,17, nhát rút kiếm = lead (1,03), nhát bổ thứ hai lead + 0,73.
// skill: rút hai kiếm lead − 2,22, biến mất lead − 1,70, TÁM lượt ảo ảnh chém lead − 1,46 … − 0,73 (nhanh dần, bảng AoGio; bản trước bốn
// lượt cách 0,24 s), hiện lại lead − 0,50, chuôi chạm miệng vỏ = lead (2,64), tám vết nổ lại lead + 0,05 … + 0,50 (AoNo), chốt + 0,57.
// Tiếng 2026-12-01 (người dùng: "mỗi nhát nổ phải có tiếng riêng", kiểu ASMR): mỗi cú báo một Nhip có tên đúng lúc nó xảy ra (rut, bien,
// chem ×8, dong, no ×8, chot; bảng SkillSfx "kiem_ao" khai tên=tiếng), cao độ so le / cao dần từng nhát.
// Nâng 2026-11-18 (người dùng: "khói rải rác chưa thành cụm", "hạt lẻ to, đơn lẻ", "màu tươi hơn"): bụi thành cụm tách dần (BuiCum), vòng
// cung dẹt (CungDat), chớp chém nhỏ kem chanh, tia vụn nhỏ theo cụm (TiaVunCum), lá rơi lượn.
// Biến tĩnh ở file này không dùng biến tĩnh của HatLua.cs lúc khởi tạo.
using System;
using System.Collections.Generic;
using UnityEngine;

namespace PokiClash
{
    public sealed partial class HatLua
    {
        static readonly Color KiemC = C(250, 255, 246); // lõi vệt chém: trắng thép ngả lục

        // chiêu mana mà tướng LƯỚT TỚI đối thủ trong clip cast (rig khai lunge cho cast): sân nắn quãng lướt tới đối thủ (StageView.Place)
        public static bool CastLao(string kind) => kind == "n_kiem_rut" || kind == "n_dat_dam" || kind == "n_cua_quat" || kind == "n_cua_quat2";

        // hình lá liễu nhọn hai đầu: hai giọt kim (hat_needle_0, mũi lên) chĩa ngược nhau, bầu chồng lên nhau ở giữa
        void LaLieu(List<Item> buf, int g, float layer, bool muc, Color col, Vector2 tam, Vector2 d, float dai, float day, float alpha)
        {
            if (dai < 3 || day < 0.6f) return;
            float h = dai * 0.5f, hN = h * 1.12f;
            float st = day / (0.24f * hN); // phần hình chiếm ~24 % bề ngang ảnh
            var s = S(muc ? "needles_0" : "needle_0");
            Put(buf, g, layer, s, col, tam + d * (h * 0.5f), hN, st, TipAngle(d), alpha);
            Put(buf, g, layer, s, col, tam - d * (h * 0.5f), hN, st, TipAngle(-d), alpha);
        }

        // VỆT CHÉM: quét dài ra trong 0,05 s (đầu vệt dẫn trước), sáng trắng rồi mảnh dần; seo > 0: hết pha sáng còn lại một SẸO mảnh màu lá
        // nằm trên đối thủ thêm seo giây (chờ loạt chém nổ lại), rồi tắt hẳn
        void DrawVetChem(P q, float k, List<Item> buf)
        {
            float t = k * q.life, sang = q.tb;
            float quet = Mathf.Clamp01(t / 0.05f);
            quet = 1 - (1 - quet) * (1 - quet);
            float dai = q.sz * (0.2f + 0.8f * quet);
            var tam = q.pos - q.aim * (q.sz * 0.5f) + q.aim * (dai * 0.5f);
            float u = Mathf.Clamp01((t - 0.05f) / Mathf.Max(0.02f, sang - 0.05f));
            bool seo = q.life > sang + 0.01f;
            float day, alpha, loi;
            if (t <= sang)
            {
                day = q.wd * (1 - (seo ? 0.74f : 0.8f) * SmoothStep(0.15f, 1, u));
                alpha = seo ? 1 : 1 - SmoothStep(0.55f, 1, u);
                loi = 1 - SmoothStep(0.1f, 0.8f, u);
            }
            else
            {
                float v = (t - sang) / Mathf.Max(0.02f, q.life - sang);
                day = q.wd * (0.26f + 0.05f * Mathf.Sin(q.age * 26 + q.ph)); // sẹo: rung nhẹ như còn âm ỉ
                alpha = 0.92f * (1 - SmoothStep(0.9f, 1, v));
                loi = 0;
            }
            if (alpha < 0.03f) return;
            var w = q.stops ?? W;
            LaLieu(buf, q.group, 46, true, Ink, tam, q.aim, dai + 6, day + 5, alpha);
            LaLieu(buf, q.group, 46.3f, false, Color.Lerp(w[3], w[2], seo && t > sang ? 0.35f : 0), tam, q.aim, dai, day, alpha);
            if (loi > 0.05f) LaLieu(buf, q.group, 46.6f, false, KiemC, tam, q.aim, dai * 0.86f, day * 0.5f * loi + 0.6f, alpha);
        }

        P VetChem(Vector2 c, Vector2 d, float dai, float day, float sang = 0.2f, float seo = 0, int group = Front)
        {
            var p = new P { pos = c, aim = Unit(d), life = sang + seo, tb = sang, sz = dai, wd = day, group = group, stops = W, ph = U(0, 6.28f) };
            p.draw = DrawVetChem;
            return Add(p);
        }

        // vệt kiếm vung: một cung tròn mảnh (hat_arc_0, cung dài ~150 độ) quay bụng về hướng d, nở nhẹ rồi tan
        void CungKiem(Vector2 c, Vector2 d, float R, float life = 0.16f, int group = Front)
        {
            var p = new P { pos = c, aim = Unit(d), life = life, sz = R, group = group, stops = W };
            p.draw = (q, k, buf) =>
            {
                float a = 1 - SmoothStep(0.35f, 1, k);
                if (a < 0.04f) return;
                float r = q.sz * (0.86f + 0.2f * EaseOut(k));
                float ang = VelAng(q.aim) - 284.7f; // giữa cung của ảnh nằm ở góc 284,7 độ
                Put(buf, q.group, 45, S("arcs_0"), Ink, q.pos, 2 * r, 1, ang, a);
                Put(buf, q.group, 45.4f, S("arc_0"), Color.Lerp(KiemC, q.stops[3], k), q.pos, 2 * r, 1, ang, a);
            };
            Add(p);
        }

        // thứ văng ra ở một nhát chém: chớp nổ nhỏ kem chanh ở giữa vệt (1–2 khung), tia vụn nhỏ bắn theo cụm dọc hai đầu vệt, lá bị cắt bay theo
        // hướng chém; đối thủ giật một nhịp (DanhTrung)
        void ChemToe(Vector2 c, Vector2 d, float tH, float manh, int la)
        {
            d = Unit(d);
            var n = new Vector2(-d.y, d.x);
            Chop(c, 0.26f * tH * manh, 0.06f);
            DanhTrung?.Invoke(c, 0.35f * manh);
            var w3 = W[3];
            TiaVunCum(c + d * U(0.15f, 0.35f) * tH * manh, d, 0.35f, 3, U(380, 560) * manh, U(3f, 4f), Front, KiemC, w3);
            TiaVunCum(c - d * U(0.15f, 0.35f) * tH * manh, -d, 0.35f, 3, U(380, 560) * manh, U(3f, 4f), Front, KiemC, w3);
            for (int i = 0; i < la; i++)
            {
                var v = d * U(120, 320) + n * U(-170, 170) + new Vector2(0, -U(20, 120));
                Leaf(c + d * U(-0.3f, 0.3f) * tH + n * U(-6, 6), v * manh, U(0.4f, 0.7f), U(3f, 5f), 560, 1.8f, (i & 1) == 0 ? Front : Back);
            }
        }

        // BẠT KIẾM (chiêu mana): cúi giữ thế: vòng bụi dưới chân; lướt tới: bụi và sợi gió tuột lại sau lưng, lá bị cuốn theo; nhát rút kiếm:
        // cung kiếm quét qua đối thủ, vệt chém chéo lên, lá bị cắt; nhát bổ thứ hai: vệt chéo xuống bắt chéo vệt đầu.
        public float NKiemRut(Vector2 casterFeet, float casterH, Vector2 foeFeet, Vector2 foeBody, float tH, float lead)
        {
            MocSang();
            float L = Mathf.Max(0.4f, lead);
            float dir = foeFeet.x >= casterFeet.x ? 1 : -1;
            var toi = Vector2.Lerp(casterFeet, foeFeet, 0.72f); // sân kéo đỉnh cú lướt tới 72 % quãng tới đối thủ (AolaSticker.Lunge)
            var hg = Unit(toi - casterFeet);
            float t0 = Mathf.Max(0.02f, L - 0.70f), t1 = Mathf.Max(t0 + 0.05f, L - 0.17f);
            At(Mathf.Max(0.01f, L - 0.73f), () => CungDat(casterFeet + new Vector2(0, 2), 0.08f * casterH, 0.46f * casterH, 0.4f, CungC, 0.06f * casterH, 3));
            float goc = T;
            bool kh = HasFb("khoi"); // khung vẽ sẵn (2026-11-19): bụi tuột lại sau lưng là cụm khói nhuộm đất, thưa hơn (cụm to, sống lâu)
            Every(t0, t1, 46, x =>
            {
                float k = Mathf.Clamp01((T - goc - t0) / (t1 - t0));
                var chan = Vector2.Lerp(casterFeet, toi, k * k * (3 - 2 * k));
                float r = U(0, 1);
                if (r < 0.18f)
                {
                    var at = chan + new Vector2(-dir * U(0, 0.25f) * casterH, U(-5, 2));
                    if (!kh) BuiCum(at, -hg * U(60, 160) + new Vector2(0, -U(10, 40)), U(0.06f, 0.09f) * casterH, 0, Back);
                    else if (r < 0.1f) MocKhoiFb(at, U(0.07f, 0.1f) * casterH, -hg * U(60, 140) + new Vector2(0, -U(10, 30)), Back, 3, 1.4f, 0.85f);
                }
                else if (r < 0.65f) SoiGio(chan + new Vector2(-dir * U(0.1f, 0.5f) * casterH, -U(0.15f, 0.6f) * casterH), -hg * U(180, 340), U(0.2f, 0.3f), U(7, 11), Back);
                else Leaf(chan + new Vector2(-dir * U(0, 0.4f) * casterH, -U(0.05f, 0.5f) * casterH), -hg * U(80, 200) + new Vector2(0, -U(30, 110)), U(0.35f, 0.55f), U(3.5f, 5.5f), 360, 1.4f, Back);
            });
            var d1 = Unit(new Vector2(dir * 0.82f, -0.57f)); // nhát rút kiếm: chéo lên về phía sau đối thủ
            var d2 = Unit(new Vector2(dir * 0.78f, 0.62f));  // nhát bổ: chéo xuống
            var tam = foeBody + new Vector2(-dir * 0.06f * tH, 0);
            At(Mathf.Max(0.02f, L - 0.03f), () => CungKiem(Vector2.Lerp(toi + new Vector2(0, -0.45f * casterH), foeBody, 0.45f), d1, 0.62f * Mathf.Max(casterH, tH)));
            At(L, () =>
            {
                // 2026-11-19 (người dùng: "thêm vệt chém không gian vào"): vệt chém xé không gian vẽ sẵn đè lên đối thủ theo hướng nhát chém; khựng
                // mạnh hơn (DanhTrung gọi TRƯỚC ChemToe để bông toé trắng của sân lấy cỡ lớn)
                bool kg = ChemKg(tam, d1, 1.5f * tH);
                Shake?.Invoke(kg ? 0.55f : 0.5f);
                if (kg) DanhTrung?.Invoke(tam, 0.6f);
                VetChem(tam, d1, 1.3f * tH, 0.13f * tH, 0.24f);
                ChemToe(tam, d1, tH, 1, 7);
                WExtra(tam, 3, 260);
                CungDat(foeFeet + new Vector2(0, 2), 0.1f * tH, 0.55f * tH, 0.4f, W[2], 0.06f * tH);
            });
            At(L + 0.70f, () => CungKiem(Vector2.Lerp(toi + new Vector2(0, -0.6f * casterH), foeBody, 0.5f), d2, 0.6f * Mathf.Max(casterH, tH)));
            At(L + 0.73f, () =>
            {
                bool kg = ChemKg(tam, d2, 1.8f * tH); // nhát cuối: vệt to nhất
                Shake?.Invoke(kg ? 0.6f : 0.4f);
                if (kg) DanhTrung?.Invoke(tam, 0.8f);
                VetChem(tam, d2, 1.2f * tH, 0.12f * tH, 0.24f);
                ChemToe(tam, d2, tH, 0.9f, 6);
                WExtra(tam, 2, 220);
            });
            return L;
        }

        // VỆT CHÉM KHÔNG GIAN (2026-11-19, khung chem_kg: vệt chém chéo xé không gian dưới trái → trên phải, lõi trắng viền lục, rãnh lục sẫm, hai
        // vệt phụ, vỡ mảnh; neo tâm). Vệt trong khung nghiêng ~33° (đo trên khung); vệt chém là một đường nên chọn lật hay không sao cho góc xoay
        // nhỏ nhất (khung đứng gần thẳng, các mảnh vỡ không lộn ngược). Bắt đầu ở khung 1 (đường chém mảnh vừa xé), chạy nhanh 1,6 lần. Đè lên
        // đối thủ, dưới vệt chém VetChem. Trả false khi chưa nhập khung.
        bool ChemKg(Vector2 tam, Vector2 d, float h)
        {
            if (!HasFb("chem_kg")) return false;
            const float Goc0 = 33;
            float phi = Mathf.Atan2(-d.y, d.x) * Mathf.Rad2Deg;             // góc đường chém trên màn (y lên)
            float Chuan(float a) { a = Mathf.Repeat(a + 90, 180) - 90; return a; } // góc của một đường: (−90, 90]
            float aKhong = Chuan(phi - Goc0), aLat = Chuan(phi + Goc0);    // không lật: đường khung 33°; lật: −33°
            bool lat = Mathf.Abs(aLat) < Mathf.Abs(aKhong);
            Fb("chem_kg", tam, h, Front, 44, 1.6f, lat ? aLat : aKhong, lat, null, 0.96f, -1, 1);
            return true;
        }

        // TÁM LƯỢT CHÉM của ảo ảnh (2026-12-01, người dùng: "đoạn chém liên tục phải nhanh hơn"; trước: bốn lượt cách nhau 0,24 s), cùng thứ tự,
        // cùng hướng với rig (LUOT trong kiem_si_clip.py: bốn ảnh ảo ảnh, mỗi ảnh lướt hai lượt, lượt thứ hai lật ngang chém từ phía bên kia):
        // ngang →, chéo ↙, chéo ↗, bổ ↓, ngang ←, chéo ↘, chéo ↖, bổ ↓ nghiêng. Hướng: x theo phía trước mặt tướng, y xuống; tâm vết lệch so với
        // thân đối thủ (theo chiều cao đối thủ); AoGio: giây trước lead của nhát chém (rig: t0 + 0,08), cách nhau 0,13 → 0,085 s (nhanh dần)
        static readonly Vector2[] AoHuong =
        {
            new Vector2(1, 0), new Vector2(-0.728f, 0.685f), new Vector2(0.765f, -0.644f), new Vector2(0.04f, 1),
            new Vector2(-1, 0), new Vector2(0.728f, 0.685f), new Vector2(-0.765f, -0.644f), new Vector2(-0.316f, 0.949f)
        };
        static readonly Vector2[] AoTam =
        {
            new Vector2(0, -0.08f), new Vector2(-0.03f, 0.02f), new Vector2(-0.03f, 0.06f), new Vector2(-0.02f, -0.02f),
            new Vector2(0.02f, -0.17f), new Vector2(0.04f, 0), new Vector2(0.03f, 0.09f), new Vector2(0.05f, -0.05f)
        };
        static readonly float[] AoGio = { 1.46f, 1.33f, 1.21f, 1.10f, 1.00f, 0.905f, 0.815f, 0.73f };
        // tám vết nổ lại sau lúc tra kiếm (giây sau lead), theo thứ tự đã chém: dồn nhanh dần rồi ngừng một nhịp trước vết cuối (to nhất)
        static readonly float[] AoNo = { 0.05f, 0.13f, 0.19f, 0.245f, 0.30f, 0.355f, 0.405f, 0.50f };
        // cao độ tiếng chém từng lượt (so le, trầm hơn tiếng nổ lại) và tiếng nổ lại từng vết (cao dần 4 % mỗi vết; vết cuối trầm, to): mỗi nhát
        // một tiếng riêng đúng lúc nó xảy ra (Nhip "chem" / "no"), chuỗi nghe giòn liền nhau mà không dồn thành một tiếng to
        static readonly float[] AoChemCao = { 0.88f, 0.94f, 0.86f, 0.97f, 0.9f, 0.95f, 0.87f, 1f };

        // ẢO ẢNH LOẠN TRẢM (chiêu cuối): rút kiếm: lóe ở tay; biến mất: bụi, lá, sợi gió vút về phía đối thủ; mỗi ảo ảnh chém: vệt chém +
        // SẸO nằm lại trên đối thủ; hiện lại: bụi dưới chân; chuôi chạm miệng vỏ: vòng nhỏ ở hông, rồi các sẹo NỔ LẠI lần lượt thành vệt
        // chém to hơn (thêm hai nhát), lá bị cắt văng, cuối cùng chùm lá vỡ.
        public float NKiemAo(Vector2 casterFeet, float casterH, Vector2 foeFeet, Vector2 foeBody, float tH, float lead)
        {
            MocSang();
            float L = Mathf.Max(1.6f, lead);
            float dir = foeFeet.x >= casterFeet.x ? 1 : -1;
            var hong = casterFeet + new Vector2(dir * 0.1f * casterH, -0.42f * casterH);
            var hg = Unit(foeBody - hong);
            var ng = new Vector2(-hg.y, hg.x);
            Vector2 Huong(int i) => Unit(new Vector2(dir * AoHuong[i].x, AoHuong[i].y));
            Vector2 Tam(int i) => foeBody + new Vector2(dir * AoTam[i].x, AoTam[i].y) * tH;
            int nAo = AoGio.Length, nNo = AoNo.Length;

            // rút hai kiếm: lóe nhỏ ở tay, lá dưới chân bật lên
            At(Mathf.Max(0.02f, L - 2.22f), () =>
            {
                Nhip?.Invoke("rut", 0.6f, 1f);
                Chop(hong + new Vector2(dir * 0.12f * casterH, -0.1f * casterH), 0.22f * casterH, 0.07f);
                for (int i = 0; i < 5; i++)
                    Leaf(casterFeet + new Vector2(U(-0.35f, 0.35f) * casterH, -U(0, 0.1f) * casterH), new Vector2(U(-60, 60), -U(140, 260)), U(0.35f, 0.5f), U(3.5f, 5.5f), 300, 1.4f, Back);
            });
            // biến mất: bụi bật dưới chân, sợi gió và lá vút theo về phía đối thủ
            float tBien = Mathf.Max(0.04f, L - 1.70f);
            At(tBien, () =>
            {
                Nhip?.Invoke("bien", 0.85f, 1f);
                Shake?.Invoke(0.2f);
                CungDat(casterFeet + new Vector2(0, 2), 0.1f * casterH, 0.64f * casterH, 0.4f, CungC, 0.07f * casterH);
                if (HasFb("khoi")) // khung vẽ sẵn (2026-11-19): hai cụm khói nhuộm đất bật ra sau thay ba cụm BuiCum
                    for (int i = 0; i < 2; i++)
                        MocKhoiFb(casterFeet + new Vector2(U(-0.22f, 0.22f) * casterH, U(-4, 2)), U(0.11f, 0.14f) * casterH, new Vector2(-dir * U(60, 180), -U(10, 40)), Back,
                            U(3.5f, 4.5f));
                else
                    for (int i = 0; i < 3; i++)
                        BuiCum(casterFeet + new Vector2(U(-0.25f, 0.25f) * casterH, U(-6, 2)), new Vector2(-dir * U(60, 200), -U(10, 50)), U(0.1f, 0.13f) * casterH, 0, Back);
            });
            Every(tBien - 0.04f, tBien + 0.2f, 70, x =>
            {
                var at = hong + hg * U(0, 0.5f) * casterH + ng * U(-0.4f, 0.4f) * casterH;
                if (U(0, 1) < 0.65f) SoiGio(at, hg * U(700, 1100), U(0.18f, 0.28f), U(8, 13), U(0, 1) < 0.5f ? Back : Front);
                else Leaf(at, hg * U(380, 620) + ng * U(-60, 60), U(0.3f, 0.45f), U(3.5f, 5.5f), 120, 1.6f, Back);
            });
            // tám lượt ảo ảnh chém: vệt + sẹo nằm lại tới lúc nổ; mỗi nhát một tiếng chém. Tám nhát dồn trong 0,73 s nên mỗi nhát rung nhẹ hơn bản
            // bốn nhát (0,28) cho màn khỏi rung bão hoà, toé lá và gió thưa hơn
            for (int i = 0; i < nAo; i++)
            {
                int ii = i;
                float tc = L - AoGio[i];
                if (tc < 0.05f) continue;
                At(tc, () =>
                {
                    Nhip?.Invoke("chem", 0.5f, AoChemCao[ii]);
                    Shake?.Invoke(0.18f);
                    var c = Tam(ii);
                    var d = Huong(ii);
                    VetChem(c, d, 1.15f * tH, 0.1f * tH, 0.2f, L + AoNo[Mathf.Min(ii, nNo - 1)] - tc - 0.2f);
                    ChemToe(c, d, tH, 0.75f, 2);
                    for (int j = 0; j < 3; j++) // gió của cú lướt xuyên qua
                        SoiGio(c + d * U(-0.5f, 0.3f) * tH + new Vector2(-d.y, d.x) * U(-0.25f, 0.25f) * tH, d * U(520, 820), U(0.16f, 0.24f), U(7, 11), Back);
                });
            }
            // hiện lại ở chỗ cũ
            At(Mathf.Max(0.08f, L - 0.50f), () =>
            {
                CungDat(casterFeet + new Vector2(0, 2), 0.08f * casterH, 0.54f * casterH, 0.4f, CungC, 0.06f * casterH);
                // khung vẽ sẵn (2026-11-19): một cụm khói nhuộm đất thay hai cụm BuiCum
                if (MocKhoiFb(casterFeet + new Vector2(U(-0.12f, 0.12f) * casterH, U(-4, 2)), 0.12f * casterH, new Vector2(dir * U(40, 140), -U(10, 30)), Back, 4) == null)
                    for (int i = 0; i < 2; i++)
                        BuiCum(casterFeet + new Vector2(U(-0.2f, 0.2f) * casterH, U(-6, 2)), new Vector2(dir * U(40, 160), -U(10, 40)), U(0.09f, 0.12f) * casterH, 0, Back);
                for (int i = 0; i < 4; i++)
                    Leaf(hong + U2(-0.3f, 0.3f) * casterH, new Vector2(dir * U(40, 160), -U(40, 140)), U(0.4f, 0.6f), U(3.5f, 5.5f), 420, 1.6f, Back);
            });
            // chuôi chạm miệng vỏ: tiếng "cạch" mở chuỗi nổ
            At(L, () =>
            {
                Nhip?.Invoke("dong", 0.7f, 1.22f);
                Shake?.Invoke(0.25f);
                VongVa(hong, 0.05f * casterH, 0.3f * casterH, 0.24f, W[3], Front, 1, 32);
                Chop(hong, 0.16f * casterH, 0.06f);
            });
            // các vết nổ lại lần lượt (theo thứ tự đã chém), mỗi vết một tiếng riêng: cao dần, to nhỏ so le; vết cuối to nhất, trầm
            for (int j = 0; j < nNo; j++)
            {
                int jj = j;
                bool cuoi = j == nNo - 1;
                At(L + AoNo[j], () =>
                {
                    // vết thứ hai to hơn chút: nằm ngay sau tiếng trúng sát thương của sân (vết đầu) nên dễ bị lấp
                    Nhip?.Invoke("no", cuoi ? 0.7f : jj == 1 ? 0.5f : (jj & 1) == 0 ? 0.48f : 0.4f, cuoi ? 0.9f : 0.98f + 0.04f * jj);
                    Shake?.Invoke(cuoi ? 0.85f : 0.32f);
                    var c = Tam(jj % nAo);
                    var d = Huong(jj % nAo);
                    VetChem(c, d, (cuoi ? 1.75f : 1.5f) * tH, (cuoi ? 0.19f : 0.16f) * tH, 0.22f);
                    ChemToe(c, d, tH, cuoi ? 1.25f : 1.05f, cuoi ? 6 : 3);
                    if ((jj & 1) == 0 || cuoi) WExtra(c, 2, 260);
                });
            }
            // chốt: chùm lá vỡ, vòng, bụi dưới chân đối thủ
            float tChot = L + AoNo[nNo - 1] + 0.07f;
            At(tChot, () =>
            {
                Nhip?.Invoke("chot", 0.75f, 1f);
                LaNo(foeBody, foeFeet, tH, 1.25f);
                WExtra(foeBody, 7, 340);
                VetDat(foeFeet + new Vector2(0, 3), 0.42f * tH, 1f);
                if (!MocBuiHaiBen(foeFeet, 0.13f * tH, 0.24f * tH, 150)) // khung vẽ sẵn (2026-11-19): hai cụm khói nhuộm đất thay bốn cụm BuiCum
                    for (int i = 0; i < 4; i++)
                    {
                        float sd = (i & 1) == 0 ? 1 : -1;
                        BuiCum(foeFeet + new Vector2(sd * U(0.08f, 0.32f) * tH, U(-6, 3)), new Vector2(sd * U(100, 220), -U(10, 40)), U(0.1f, 0.14f) * tH, 0, Back);
                    }
            });
            Every(tChot, tChot + 0.45f, 18, x =>
                LaRoi(foeBody + new Vector2(U(-0.5f, 0.5f) * tH, -U(0, 0.5f) * tH), new Vector2(U(-50, 50), U(10, 50)), U(0.55f, 0.85f), U(3.2f, 5.2f), U(0, 1) < 0.5f ? Front : Back));
            return L + AoNo[0]; // sát thương hiện ở vết nổ đầu tiên
        }
    }
}

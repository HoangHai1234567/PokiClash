// Bộ THIẾT VỆ (2026-11-16, chiến binh sắt khiên giáo, suất doc_giac ải 5 đảo Kim; rig ArtGen/Spine/chien_sat_rig.py (rig gốc monster_3348),
// dạng 1 chien_sat_1, dạng 2 chien_sat_2; ghi chú ArtGen/Spine/inbox/chien_sat_ghichu.md).
// Người dùng: đánh thường "dùng giáo đâm đối thủ" (tướng lao tới); chiêu mana bản đầu "ném giáo vào người đối thủ", 2026-12-01 đổi thành
// TRIỆU HỒI (người dùng chê ném giáo: "hold giáo rung rung xong giáo lại lao vào kẻ địch, không có động tác ném"): tướng giơ giáo rồi chỉ
// giáo về đối thủ, giáo luôn trong tay; các thanh giáo mini (lớp này vẽ) hiện ra rồi bay găm vào đối thủ, đuôi kéo vệt xám mờ; chiêu cuối
// "dơ giáo lên triệu hồi các mũi kim sắt sau đó dậm mạnh giáo xuống đất, các mũi kim lao vào người đối thủ (làm animation người thôi, các
// mũi kim code làm)". Đi đường "n_" (StageView.PreFx / AtkFx → PlayNuoc), phát lúc clip BẮT ĐẦU; mốc lấy theo giờ trúng `lead` của clip:
// - n_giao_dam (đòn thường): chỗ mũi giáo chạm thân đối thủ: chớp sắt, tia bạc toé theo hướng đâm, dăm thép, bụi dưới chân đối thủ.
// - n_giao_nem1 / n_giao_nem (chiêu mana, 3 / 5 giáo mini): mũi giáo đang giơ chớp bạc, giáo mini tách ra đứng thành hàng xiên trước – trên
//   đầu tướng; tướng bổ giáo chỉ thì cả hàng quay mũi về đối thủ rồi lần lượt phóng (giáo đầu găm đúng lead), mỗi giáo găm: chớp, tia, dăm;
//   giáo cuối găm thêm vòng sóng, bụi, rung (khối NGiaoNem bên dưới).
// - n_kim_sat1 / n_kim_sat (chiêu cuối, 7 / 11 kim): lúc giơ giáo (`trieu_hoi`, 0,42 / 1,82 lead) kim sắt hiện lần lượt thành vòng cung trên đầu,
//   mũi chĩa vào đối thủ, lơ lửng run dần; giáo dậm đất (`dam_dat`, lead − 0,30): sóng đất ở mũi giáo trước mặt, bụi, rung; `phong_kim` (lead −
//   0,24) kim lần lượt lùi lấy đà rồi lao găm vào thân đối thủ (kim đầu chạm đúng lead); mỗi kim chớp + dăm; kim cuối nổ to hơn.
// Mốc (giây từ đầu clip skill của rig 1,82 s tới trúng): trieu_hoi 0,42; dam_dat 1,52; phong_kim 1,58. Đổi clip thì sửa KIM_*.
// 2026-12-02 (người dùng: "chiêu mana và chiêu cuối các giáo mini và mũi kim nhìn xấu quá và hơi ít fx"; chọn "lấy giáo của tướng" + vệt lướt,
// lấp lánh lúc triệu hồi, nổ trúng to hơn, gai sắt trồi đất): giáo mini = ẢNH CÂY GIÁO của rig, kim sắt = ẢNH LƯỠI GIÁO + đai cổ cắt từ đó
// (Resources/<dạng>/<dạng>_tt_{giao,mui}.png, ArtGen/Spine/chien_sat_tt.py; chưa nhập thì về giáo mảng liền / kim giọt nhọn cũ); vật đang bay
// kéo hai bóng mờ trễ + hai vệt chì sáng (GiaoBong); chỗ hiện: sao bốn cánh, vòng mảnh không viền, mảnh thép hút vào (GiaoLoe); mỗi cú găm thêm
// bông trắng 24 khung (GiaoGam); mũi cuối nổ lớn: bông trắng to, vòng cung trên đất, khói sau lưng (GiaoNoCuoi); chiêu cuối lúc giáo dậm thì
// gai sắt trồi dưới chân đối thủ (GiaoGaiDat: cụm cao SAU lưng, cụm thấp hai bên, không che thân), giữ qua loạt kim găm rồi vỡ.
using System.Collections.Generic;
using UnityEngine;

namespace PokiClash
{
    public sealed partial class HatLua
    {
        const float KimLead = 1.82f, KimTrieu = 0.42f, KimDam = 1.52f, KimPhong = 1.58f;
        static readonly Color GiaoThep = C(170, 174, 184), GiaoBac = C(222, 225, 232), GiaoToi = C(94, 98, 108), GiaoDo = C(191, 47, 58);

        // dăm thép: mảnh kim xám có viền mực, văng, rơi, xoay
        void GiaoDam(Vector2 pos, Vector2 vel, float sz, int group = Front)
        {
            var p = new P
            {
                pos = pos, vel = vel, life = U(0.45f, 0.75f), acc = new Vector2(0, 900), drag = 1.5f, sz = sz, group = group, spin = U(-9, 9),
                ang = U(0, 6.28f), col = rng.Next(3) == 0 ? GiaoBac : GiaoThep
            };
            p.draw = (q, k, buf) =>
            {
                float s2 = q.sz * (1 - SmoothStep(0.7f, 1, k));
                Put(buf, q.group, 44, S("needles_0"), Ink, q.pos, s2 + 4, 0.5f, q.ang * Mathf.Rad2Deg);
                Put(buf, q.group, 44.5f, S("needle_0"), q.col, q.pos, s2, 0.5f, q.ang * Mathf.Rad2Deg);
            };
            Add(p);
        }

        // một cú trúng của mũi thép: chớp, tia bạc theo hướng d, dăm thép
        void GiaoTrung(Vector2 c, Vector2 d, float tH, float manh, int nTia = 6, int nDam = 4)
        {
            KmBong(c - d * 0.04f * tH, -d + new Vector2(0, -0.25f), 0.3f * tH * manh, 0.1f, KmBac);   // bông va chạm toé ngược (2026-11-18)
            SatChop(c, 0.36f * tH * manh);
            for (int i = 0; i < Mathf.RoundToInt(nTia * manh); i++)   // tia bạc bắn nhanh rồi khựng
            {
                var dd = (d * U(0.3f, 1f) + new Vector2(U(-0.6f, 0.6f), U(-0.8f, 0.5f))).normalized;
                KmTiaLua(c, dd, U(420, 740), U(6, 9), (i & 1) == 0 ? KmBac[4] : GiaoBac);
            }
            for (int i = 0; i < Mathf.RoundToInt(nDam * manh); i++)
                GiaoDam(c + U2(-6, 6), (d * U(0.2f, 0.8f) + new Vector2(U(-0.7f, 0.7f), -U(0.3f, 1f))) * U(160, 340) * manh, U(10, 16) * Mathf.Sqrt(manh));
        }

        // ---------- ẢNH GIÁO CỦA RIG + FX DÙNG CHUNG CHO CHIÊU MANA / CHIÊU CUỐI (2026-12-02) ----------
        // ảnh dựng đứng, mũi lên trên: "giao" cả cây (đuôi ở đáy), "mui" lưỡi + đai cổ. Đáy đai cổ ở 0,485 / 0,472 chiều cao ảnh giáo tính từ
        // đuôi (chien_sat_tt.py in ra): giáo găm thì chỉ hiện từ đuôi tới quá đai cổ một chút (lưỡi ngập trong thân)
        static readonly float[] GiaoHienGam = { 0.55f, 0.54f };
        static readonly Color GiaoBongC = C(205, 218, 245), GiaoVetSang = C(240, 243, 250);
        static readonly Dictionary<string, Sprite> giaoAnh = new Dictionary<string, Sprite>();

        // ảnh mảnh rig (AolaImport nhập "<dạng>_tt_<tên>.png" thành sprite; gói tải sau: ContentPacks). Thử dạng đang dùng trước, dạng kia sau.
        // Gọi một lần lúc ra chiêu (không gọi trong hàm vẽ: không tìm lại mỗi khung khi chưa có ảnh)
        static Sprite GiaoAnh(bool d2, string ten)
        {
            for (int i = 0; i < 2; i++)
            {
                string ma = "chien_sat_" + ((i == 0) == d2 ? 2 : 1), key = ma + "_tt_" + ten;
                if (giaoAnh.TryGetValue(key, out var s) && s) return s;
                s = PokiClash.Game.ContentPacks.Get<Sprite>(key);
                if (!s) s = Resources.Load<Sprite>(ma + "/" + key);
                if (s)
                {
                    giaoAnh[key] = s;
                    return s;
                }
            }
            return null;
        }

        // vẽ ảnh giáo / lưỡi: tâm c, hướng chuôi → mũi u, dài L (sân). hien < 1: chỉ hiện phần từ đuôi (giáo găm)
        void GiaoAnhVe(List<Item> buf, Sprite sp, Vector2 c, Vector2 u, float L, float a, float layer, float hien = 1, Color? mau = null)
        {
            float asp = sp.rect.width / Mathf.Max(1, sp.rect.height);
            Put(buf, Front, layer, sp, mau ?? Color.white, c, L, asp, VelAng(u) - 90, a, hien < 0.999f ? 2 : 0, false, hien);
        }

        // VỆT LƯỚT khi bay ("vệt lướt khi bay"): hai bản sao mờ lùi theo vận tốc (0,024 / 0,048 s trước), hai vệt chì sáng thuôn hai bên đuôi
        // (ảnh kr_vet nằm ngang dài 90 % khung, dày 22 %, đầu dày về phía trước), dài theo tốc độ. Chỉ gọi lúc đang bay (lúc lơ lửng thì run)
        void GiaoBong(List<Item> buf, Sprite sp, Vector2 c, Vector2 u, Vector2 vel, float L, float a, float layer)
        {
            float v = vel.magnitude;
            if (v < 40 || a < 0.02f) return;
            if (sp)
                for (int i = 1; i <= 2; i++)
                    GiaoAnhVe(buf, sp, c - vel * (0.024f * i), u, L, a * (i == 1 ? 0.42f : 0.2f), layer - 0.04f * i, 1, GiaoBongC);
            var kv = S("kr_vet_0");
            if (!kv) return;
            var n = new Vector2(-u.y, u.x);
            float len = Mathf.Clamp(v * 0.07f, 0.6f * L, 1.5f * L), w = 0.045f * L, h = w / 0.22f, st = len / (0.9f * h);
            for (int j = -1; j <= 1; j += 2)
                Put(buf, Front, layer - 0.2f, kv, GiaoVetSang, c - u * (0.45f * L + 0.45f * len) + n * (j * 0.15f * L), h, st, VelAng(u), a * 0.75f);
        }

        // SAO BỐN CÁNH loé (ảnh starg có viền mực): bật to rồi co, xoay nhẹ
        void GiaoSao(Vector2 c, float r, float life, float tre = 0)
        {
            At(tre, () =>
            {
                var p = new P { pos = c, life = life, group = Front, sz = r, ang = U(-25, 25) };
                p.draw = (q, k, buf) =>
                {
                    float s = k < 0.3f ? 1.15f * EaseOut(k / 0.3f) : 1.15f * (1 - SmoothStep(0.3f, 1, k));
                    Put(buf, Front, 47, S("starg_0"), Color.white, q.pos, 2 * q.sz * s, 1, q.ang + 50 * k);
                };
                Add(p);
            });
        }

        // LOÉ TRIỆU HỒI ("lấp lánh lúc triệu hồi"): chỗ giáo / kim hiện: sao bốn cánh to + sao nhỏ lệch, vòng mảnh không viền nở (vòng có viền
        // mực thành vòng đen), nManh mảnh thép nhỏ từ ngoài hút vào tâm rồi tan. r: cỡ vùng (sân)
        void GiaoLoe(Vector2 c, float r, int nManh)
        {
            GiaoSao(c, 0.62f * r, 0.26f);
            GiaoSao(c + U2(-0.55f, 0.55f) * r, 0.3f * r, 0.2f, 0.05f);
            var vong = new P { pos = c, life = 0.22f, group = Front, R0 = 0.15f * r, R1 = 1.05f * r };
            vong.draw = (q, k, buf) =>
            {
                float R = q.R0 + (q.R1 - q.R0) * EaseOut(k);
                Put(buf, Front, 31, S("ring"), GiaoBac, q.pos, 2 * R, 1, 0, 0.85f * (1 - k * k));
            };
            Add(vong);
            for (int i = 0; i < nManh; i++)
            {
                float g = U(0, 6.28f);
                var tu = c + new Vector2(Mathf.Cos(g), Mathf.Sin(g)) * (U(0.9f, 1.35f) * r);
                var m = new P { pos = tu, life = U(0.13f, 0.19f), group = Front, sz = U(0.15f, 0.24f) * r, home = tu, aim = c,
                    col = rng.Next(3) == 0 ? GiaoBac : GiaoThep };
                float ang = VelAng(c - tu) - 90;
                m.draw = (q, k, buf) =>
                {
                    var pp = Vector2.Lerp(q.home, q.aim, k * k);
                    float s2 = q.sz * (1 - 0.5f * k), a = 1 - k * k * k;
                    Put(buf, Front, 44, S("needles_0"), Ink, pp, s2 + 3, 0.5f, ang, a);
                    Put(buf, Front, 44.5f, S("needle_0"), q.col, pp, s2, 0.5f, ang, a);
                };
                Add(m);
            }
        }

        // MỘT CÚ GĂM ("nổ trúng to hơn"): chớp, tia, dăm như cũ (GiaoTrung) + bông trắng 24 khung (trung_trang) ở chỗ vào, lật theo hướng đâm.
        // bong: có vẽ bông trắng (loạt kim dày thì chỉ một phần số kim, khỏi trùm kín đối thủ)
        void GiaoGam(Vector2 c, Vector2 d, float tH, float manh, bool cuoi, bool bong)
        {
            GiaoTrung(c, d, tH, (cuoi ? 1.35f : 0.7f) * manh, cuoi ? 10 : 5, cuoi ? 8 : 4);
            if (bong && HasFb("trung_trang"))
                Fb("trung_trang", c - d * (0.03f * tH), (cuoi ? 0.78f : 0.44f) * tH * manh, Front, 33, cuoi ? 1.3f : 1.6f, U(-15, 15), d.x < 0, null, 0.95f);
        }

        // MŨI CUỐI găm: rung, vòng sóng ở thân, bông trắng to, vòng cung dẹt trên đất, bụi, hai cụm khói SAU lưng đối thủ (khói đòn trúng đặt sau
        // tướng) bay lên tách cụm
        void GiaoNoCuoi(Vector2 foeFeet, Vector2 foeBody, float tH, float manh, float rung)
        {
            Shake?.Invoke(rung * manh);
            Ring(foeBody, 0.38f, 0.06f * tH, 0.7f * tH * manh, GiaoThep, 0.5f, Front, 32);
            KmCung(foeFeet + new Vector2(0, 2), 0.1f * tH, 0.95f * tH * manh, 0.4f, GiaoBac, 0.3f, Floor, 30.6f, 0.85f);
            for (int i = 0; i < 5; i++)
                Bui(foeFeet + new Vector2(U(-0.35f, 0.35f) * tH, U(-4, 2)), new Vector2(U(-140, 140), -U(10, 70)), 0, 4, 12, Back);
            for (int i = 0; i < 2; i++)
            {
                float sd = i == 0 ? -1 : 1;
                KmKhoiFb(foeFeet + new Vector2(sd * U(0.18f, 0.3f) * tH, -U(0.05f, 0.2f) * tH), new Vector2(sd * U(30, 70), -U(40, 80)),
                    U(0.13f, 0.17f) * tH * manh, U(0.6f, 0.8f), Back, false, 0);
            }
        }

        // GAI SẮT TRỒI ĐẤT dưới chân đối thủ lúc giáo dậm ("gai sắt trồi đất"): khung "gai_sat" (đất nứt, gai phóng, giữ, vỡ mảnh), giữ qua loạt
        // kim găm rồi vỡ. Không che thân đối thủ (luật: không che con bị trúng; KmGaiVong của Thiết Tinh có cụm cao ngay trước mặt nên không dùng
        // lại): cụm cao 1,2 thân ở SAU lưng (ló trên đầu), hai cụm 0,95 sau hai vai, hai cụm thấp 0,7 TRƯỚC ở hai bên chân (±0,66 thân). Bỏ 3 khung
        // nứt đất đầu. Trả false nếu chưa nhập khung.
        // 2026-12-03 (luật hai skill vfx-petclash, người dùng chê gai sắt xám có bóng sáng không hợp tướng): tờ "gai_thiet_ve" vẽ theo chính
        // Thiết Vệ (mũi giáo thép giáp, tô phẳng); chưa nhập thì gai_sat như cũ
        bool GiaoGaiDat(Vector2 feet, float tH, float manh, float speed)
        {
            string fx = HasFb("gai_thiet_ve") ? "gai_thiet_ve" : "gai_sat";
            if (!HasFb(fx)) return false;
            float s = tH * Mathf.Sqrt(manh);
            Gai(new Vector2(0, -0.12f), 1.2f, Back, 0, false);
            Gai(new Vector2(-0.4f, -0.08f), 0.95f, Back, 0.03f, true);
            Gai(new Vector2(0.4f, -0.08f), 0.95f, Back, 0.04f, false);
            Gai(new Vector2(-0.66f, 0.1f), 0.7f, Front, 0.06f, false);
            Gai(new Vector2(0.66f, 0.1f), 0.7f, Front, 0.07f, true);
            return true;

            // o: lệch so với chân (phần thân, y sân đi xuống: âm = lùi ra sau); cao: phần thân
            void Gai(Vector2 o, float cao, int g, float tre, bool lat)
            {
                var at = feet + o * s;
                float hh = cao * s * U(0.92f, 1.08f), sp = speed * U(0.94f, 1.06f), ang = U(-7, 7);
                At(tre, () => Fb(fx, at, hh, g, 43, sp, ang, lat, null, 1, -1, 3));
            }
        }

        // ĐÒN THƯỜNG: tướng lao tới đâm giáo; lead: giây từ đầu clip attack tới khung đâm trúng.
        public float NGiaoDam(Vector2 casterFeet, Vector2 foeFeet, Vector2 foeBody, float tH, float lead)
        {
            float dir = foeFeet.x >= casterFeet.x ? 1 : -1;
            var c = foeBody + new Vector2(-dir * 0.22f * tH, 0.02f * tH);
            At(Mathf.Max(0.02f, lead), () =>
            {
                Shake?.Invoke(0.24f);
                GiaoTrung(c, new Vector2(dir, 0), tH, 1f, 8, 5);
                for (int i = 0; i < 3; i++)
                {
                    float sd = (i & 1) == 0 ? 1 : -1;
                    Bui(foeFeet + new Vector2(sd * U(6, 0.25f * tH), U(-5, 2)), new Vector2(sd * U(100, 260), -U(10, 50)), 0, 4, 11, Back);
                }
            });
            return Mathf.Max(0.02f, lead);
        }

        // ---------- CHIÊU MANA: TRIỆU HỒI GIÁO MINI (2026-12-01, thay bản ném giáo) ----------
        // Người dùng chê bản ném giáo ("hold giáo rung rung xong giáo lại lao vào kẻ địch, không có động tác ném"): nay tướng GIƠ giáo triệu hồi
        // rồi CHỈ giáo về đối thủ, giáo luôn trong tay (clip cast của rig, ArtGen/Spine/chien_sat_rig.py, mốc C_*); các thanh giáo mini do lớp
        // này vẽ: tách ra từ mũi giáo đang giơ, lướt ra đứng thành hàng xiên phía trước – trên đầu tướng, mũi chĩa lên (như cây giáo đang dựng);
        // lúc tướng bổ giáo xuống chỉ thì cả hàng quay mũi về đối thủ, rồi lần lượt (giáo gần đối thủ trước) lùi lấy đà và phóng tới găm vào thân;
        // khi bay mỗi giáo kéo một vệt xám mờ ở đuôi (nhạt, thuôn, mờ dần); găm thì đầu giáo ngập trong thân, cán + tua đỏ còn thò ra rung
        // vài nhịp rồi tan. Giáo mini dựng bằng mảng liền có viền mực (cán, lưỡi lá, sống bạc) + tua đỏ (ảnh tuft), màu đo trên ảnh giáo của rig.
        // Mốc (giây từ đầu clip cast tới lúc trúng của rig, co theo `lead`): giáo bắt đầu tách 0,31; bổ giáo chỉ 0,58 → 0,69; giáo đầu phóng
        // 0,69, bay 0,20, găm 0,89 = lead (cú trúng chính của StageView); giáo sau cách 0,07. Đổi clip thì sửa Giao* (và C_* bên rig).
        const float GiaoLead = 0.89f, GiaoTrieu = 0.31f, GiaoChi = 0.58f, GiaoPhong = 0.69f, GiaoBay = 0.20f, GiaoCach = 0.07f;
        // mũi giáo của tướng ở dáng giơ (phần chiều cao tướng; x tới trước, y lên; đo trên rig ở 0,40–0,58 s): chỗ giáo mini tách ra
        static readonly Vector2 GiaoMuiGio1 = new Vector2(0.042f, 1.38f), GiaoMuiGio2 = new Vector2(0.05f, 1.51f);
        // màu giáo mini theo dạng (ảnh giáo của rig): dạng 1 lưỡi thép xám lam, cán xám; dạng 2 lưỡi bạc sáng, cán thép sẫm; tua đỏ
        static readonly Color GiaoLuoi1 = C(145, 151, 165), GiaoCan1 = C(114, 116, 125), GiaoSong1 = C(214, 219, 230);
        static readonly Color GiaoLuoi2 = C(193, 194, 200), GiaoCan2 = C(93, 95, 102), GiaoSong2 = C(240, 241, 245);
        static readonly Color GiaoTua = C(204, 60, 56), GiaoVetC = C(232, 236, 244); // tua đỏ; vệt bay bạc sáng (2026-12-02: trước xám nhạt 206, 209, 216)
        // lưỡi lá: (phần dọc lưỡi từ chân lên mũi, phần bề rộng lớn nhất) một bên, bên kia đối xứng
        static readonly Vector2[] GiaoLa =
        {
            new Vector2(0f, 0.30f), new Vector2(0.12f, 0.78f), new Vector2(0.34f, 1f), new Vector2(0.6f, 0.64f), new Vector2(0.84f, 0.26f),
        };

        // một cây giáo mini: B đuôi cán, u hướng chuôi → mũi (sân), L dài, a độ đậm; dau: còn thấy lưỡi (false: lưỡi đã ngập trong thân, chỉ
        // còn cán dài `canL` + tua); d2: màu dạng 2; lop: lớp mảng của cây này (các cây khác nhau thì khác lớp)
        void GiaoVe(List<Item> buf, Vector2 B, Vector2 u, float L, float a, bool dau, float canL, bool d2, float lop)
        {
            if (a < 0.02f || L < 2) return;
            var n = new Vector2(-u.y, u.x);
            float wc = 0.07f * L, ink = Mathf.Clamp(0.03f * L, 1f, 2f);
            float tc = dau ? 0.6f * L : canL;                                   // cán: từ đuôi tới cổ giáo
            int a0 = mp.Count;
            mp.Add(B + n * (0.5f * wc));
            mp.Add(B + u * tc + n * (0.5f * wc));
            mp.Add(B + u * tc - n * (0.5f * wc));
            mp.Add(B - n * (0.5f * wc));
            MSolid(Front, lop, a0, 4, d2 ? GiaoCan2 : GiaoCan1, a, ink);
            // bịt đuôi cán sáng hơn (như chuôi giáo của rig)
            int b0 = mp.Count;
            float wb = 1.35f * wc, lb = 0.07f * L;
            mp.Add(B + n * (0.5f * wb));
            mp.Add(B + u * lb + n * (0.5f * wb));
            mp.Add(B + u * lb - n * (0.5f * wb));
            mp.Add(B - n * (0.5f * wb));
            MSolid(Front, lop + 0.002f, b0, 4, d2 ? GiaoLuoi2 : GiaoLuoi1, a, ink);
            if (dau)
            {
                // lưỡi lá: chân ở 0,56 L, mũi ở L
                float hb = 0.56f * L, hl = 0.44f * L, hw = (d2 ? 0.125f : 0.11f) * L;
                int c0 = mp.Count;
                for (int i = 0; i < GiaoLa.Length; i++) mp.Add(B + u * (hb + GiaoLa[i].x * hl) + n * (GiaoLa[i].y * hw));
                mp.Add(B + u * L);
                for (int i = GiaoLa.Length - 1; i >= 0; i--) mp.Add(B + u * (hb + GiaoLa[i].x * hl) - n * (GiaoLa[i].y * hw));
                int m = 2 * GiaoLa.Length + 1;
                MSolid(Front, lop + 0.004f, c0, m, d2 ? GiaoLuoi2 : GiaoLuoi1, a, ink);
                // sống lưỡi sáng (không viền)
                int s0 = mp.Count;
                float hs = 0.13f * hw;
                mp.Add(B + u * (hb + 0.1f * hl) + n * hs);
                mp.Add(B + u * (hb + 0.86f * hl));
                mp.Add(B + u * (hb + 0.1f * hl) - n * hs);
                MFill(Front, lop + 0.006f, s0, 3, d2 ? GiaoSong2 : GiaoSong1, a, true);
            }
            // tua đỏ ở cổ giáo, chùm tua bay ngược về phía đuôi (ảnh tuft: gốc ở đáy, tua chĩa lên)
            float ts = 0.27f * L;
            var co = B + u * (dau ? 0.58f * L : canL);
            var gTua = co - u * (0.36f * ts);
            float ang = VelAng(-u) - 90;
            Put(buf, Front, 46 + lop * 0.01f, S("tufts_0"), Ink, gTua, ts + 2.4f, 0.9f, ang, a);
            Put(buf, Front, 46.005f + lop * 0.01f, S("tuft_0"), GiaoTua, gTua, ts, 0.9f, ang, a);
        }

        // vệt bay xám mờ sau đuôi giáo: dải thuôn từ đuôi B lùi theo −u dài len, bề rộng w ở đuôi giáo về 0 ở cuối; ba lớp chồng (dài 1 / 0,66 /
        // 0,33) mỗi lớp nhạt nên gần giáo đậm hơn, ra xa nhạt dần (mảng liền không có dải màu)
        void GiaoVet(Vector2 B, Vector2 u, float len, float w, float a, float lop)
        {
            if (len < 3 || a < 0.02f) return;
            var n = new Vector2(-u.y, u.x);
            const int m = 6;
            for (int l = 0; l < 3; l++)
            {
                float ll = len * (1 - 0.34f * l), wl = w * (1 - 0.18f * l);
                int a0 = mp.Count;
                for (int pass = 0; pass < 2; pass++)
                    for (int i = 0; i < m; i++)
                    {
                        float s = i / (m - 1f);
                        float hw = 0.5f * wl * Mathf.Pow(1 - s, 0.7f);
                        mp.Add(B - u * (s * ll) + n * (pass == 0 ? hw : -hw));
                    }
                MRibbon(Front, lop - 0.5f + l * 0.001f, a0, a0 + m, m, GiaoVetC, a * 0.24f);
            }
        }

        // MỘT GIÁO MINI (sinh lúc bắt đầu tách khỏi mũi giáo của tướng, giờ dưới đây tính từ lúc sinh): tách từ `mui`, lướt ra `home` (0,14 s),
        // lơ lửng mũi chĩa theo `len0`; tq0 → tq1 quay mũi về đích (cùng nhịp tướng bổ giáo chỉ); tL lùi lấy đà rồi phóng, tH2 găm ở tgt (điểm
        // vào trên mặt thân đối thủ). L: dài giáo (sân). nhip: sức nhịp trúng phụ (0: cú trúng chính do StageView lo). lop: lớp mảng riêng.
        void GiaoMini(Vector2 mui, Vector2 home, Vector2 len0, Vector2 tgt, float L, bool d2, float tq0, float tq1, float tL, float tH2,
            float tHFoe, float manh, float nhip, bool cuoi, float lop, Sprite sp)
        {
            var aim = Unit(tgt - home);
            float hienGam = GiaoHienGam[d2 ? 1 : 0], lay = 46 + lop * 0.01f;
            float ph = U(0, 6.28f);
            Vector2 Lo(float t) => home + new Vector2(0, Mathf.Sin(t * 4.6f + ph) * 0.03f * L);   // lơ lửng nhấp nhô nhẹ
            var lui = Lo(tL) - aim * (0.12f * L);
            var cuoiBay = tgt - aim * (0.05f * L);       // tâm giáo lúc tới: đuôi cán cách điểm vào 0,55 L, lưỡi đã ngập trong thân
            float tRa = 0.14f;
            var p = new P { pos = mui, life = tH2 + 0.32f, group = Front, sz = L };
            Vector2 Huong(float t)
            {
                if (t >= tH2)                                                            // găm: rung tắt dần quanh điểm vào
                {
                    float g = 7f * Mathf.Exp(-(t - tH2) / 0.07f) * Mathf.Sin(6.2832f * 15f * (t - tH2)) * Mathf.Deg2Rad;
                    return new Vector2(aim.x * Mathf.Cos(g) - aim.y * Mathf.Sin(g), aim.x * Mathf.Sin(g) + aim.y * Mathf.Cos(g));
                }
                return Unit(Vector2.Lerp(len0, aim, SmoothStep(tq0, tq1, t)));
            }
            p.upd = (q, dt, s3) =>
            {
                float t = q.age;
                Vector2 np;
                if (t < tRa) np = Vector2.Lerp(mui, Lo(t), EaseOut(t / tRa));
                else if (t < tL) np = Lo(t);
                else if (t < tH2)
                {
                    float w = (t - tL) / Mathf.Max(0.02f, tH2 - tL);
                    np = w < 0.2f ? Vector2.Lerp(Lo(tL), lui, EaseOut(w / 0.2f)) : Vector2.Lerp(lui, cuoiBay, Mathf.Pow((w - 0.2f) / 0.8f, 1.5f));
                    if (!q.fly && w >= 0.2f)
                    {
                        q.fly = true;                                                    // rời đội hình: vụt gió sau đuôi
                        for (int j = 0; j < 2; j++)
                            s3.Spark(lui - aim * (0.5f * L), -aim + new Vector2(s3.U(-0.5f, 0.5f), s3.U(-0.5f, 0.5f)), s3.U(80, 160), s3.U(0.1f, 0.16f),
                                s3.U(4, 6), 0);
                    }
                }
                else
                {
                    np = cuoiBay;
                    if (!q.hit)
                    {
                        q.hit = true;
                        s3.KmNhip(nhip);
                        s3.GiaoGam(tgt, aim, tHFoe, manh, cuoi, true);
                    }
                }
                q.vel = dt > 1e-5f ? (np - q.pos) / dt : Vector2.zero;
            };
            p.draw = (q, k, buf) =>
            {
                float t = q.age;
                var u = Huong(t);
                if (t < tH2)
                {
                    // hiện: lớn từ 0,3 khi tách khỏi mũi giáo, nảy nhẹ khi tới chỗ đứng
                    float s = t < tRa ? 0.3f + 0.7f * EaseOut(t / tRa) : 1f;
                    s *= 1 + 0.07f * Mathf.Sin(Mathf.PI * Mathf.Clamp01((t - 0.09f) / 0.13f));
                    float a = Mathf.Min(1, t / 0.06f);
                    float Ls = L * s;
                    var B = q.pos - u * (0.5f * Ls);
                    if (q.fly)                                                           // vệt sáng dài theo quãng đã bay (tối đa 1,5 L)
                    {
                        float di = Vector2.Distance(B, lui - aim * (0.5f * L));
                        GiaoVet(B, u, Mathf.Min(di, 1.5f * L), 0.16f * L, 1, lop);
                        GiaoBong(buf, sp, q.pos, u, q.vel, Ls, 1, lay);
                    }
                    if (sp) GiaoAnhVe(buf, sp, q.pos, u, Ls, a, lay);
                    else GiaoVe(buf, B, u, Ls, a, true, 0, d2, lop);
                }
                else
                {
                    // găm: lưỡi ngập trong thân, cán + tua thò ra rung vài nhịp rồi tan; vệt rút về đuôi giáo trong 0,1 s
                    float tg = t - tH2;
                    float a = 1 - SmoothStep(0.17f, 0.3f, tg);
                    var B = tgt - u * (0.55f * L);
                    float rut = 1 - Mathf.Clamp01(tg / 0.1f);
                    if (rut > 0) GiaoVet(B, aim, 1.5f * L * rut, 0.16f * L * (0.5f + 0.5f * rut), rut, lop);
                    if (sp) GiaoAnhVe(buf, sp, B + u * (0.5f * L), u, L, a, lay, hienGam);   // lưỡi ngập trong thân: ảnh hiện từ đuôi tới chỗ vào
                    else GiaoVe(buf, B, u, L, a, false, 0.55f * L, d2, lop);
                }
            };
            Add(p);
        }

        // CHIÊU MANA: triệu hồi giáo mini. hand: mũi giáo của tướng ở khung trúng của clip (StageView.Muzzle = game.muzzle của rig: mũi giáo
        // đang chỉ). manh: 0,85 dạng 1 (3 giáo), 1 dạng 2 (5 giáo, to hơn, lưỡi bạc). Trả giây tới lúc giáo đầu găm (= lead).
        public float NGiaoNem(Vector2 casterFeet, float casterH, Vector2 hand, Vector2 foeFeet, Vector2 foeBody, float tH, float lead, float manh)
        {
            float dir = foeFeet.x >= casterFeet.x ? 1 : -1;
            bool d2 = manh > 0.95f;
            int n = d2 ? 5 : 3;
            float k = Mathf.Max(0.4f, lead) / GiaoLead;
            float tTrieu = GiaoTrieu * k, tChi = GiaoChi * k, tPhong = GiaoPhong * k, tCach = GiaoCach * k;
            float tTrung = Mathf.Max(0.3f, lead);
            var sp = GiaoAnh(d2, "giao");                                                           // ảnh cây giáo của rig (null: giáo mảng liền cũ)
            // dài giáo mini (giáo của tướng ~0,75 chiều cao). Ảnh giáo của rig thon (ngang 0,2 dài) nên to hơn giáo mảng liền cũ mới đọc rõ
            float L = (sp ? (d2 ? 0.6f : 0.56f) : (d2 ? 0.46f : 0.42f)) * casterH;
            var mg = d2 ? GiaoMuiGio2 : GiaoMuiGio1;
            var mui = casterFeet + new Vector2(dir * mg.x * casterH, -mg.y * casterH);            // mũi giáo đang giơ
            float tHien = 0.12f * k / Mathf.Max(1, n - 1);                                           // giáo sau tách cách giáo trước
            // lúc mũi giáo dựng lên: chớp bạc ở mũi (triệu hồi)
            At(tTrieu, () =>
            {
                SatChop(mui, 0.2f * casterH * manh, Front, 0.12f);
                for (int j = 0; j < 3; j++) Spark(mui, new Vector2(U(-1f, 1f), U(-1f, 0.2f)), U(90, 180), U(0.12f, 0.2f), U(4, 6), 100);
            });
            // ĐỘI HÌNH: một hàng xiên phía trước – trên đầu tướng (không đè thân, mũ, cây giáo đang giơ). Hướng hàng ≈ vuông góc hướng bắn (quay
            // mũi về đối thủ thì các giáo song song, cách nhau hơn bề rộng lưỡi, đường bay không cắt nhau) pha thêm chiều ngang (lúc mũi còn chĩa
            // lên các giáo không chồng nhau); giáo giữa nhô về phía đối thủ như mũi tên. Bản vòm ngang đầu tiên: 5 giáo quay về đối thủ thì
            // lưỡi chụm vào nhau, giáo trong cùng quét đuôi qua mũ (soi bằng tờ xem thử 2026-12-01).
            var c0 = casterFeet + new Vector2(dir * (sp ? 0.74f : 0.62f) * casterH, -0.95f * casterH);   // giáo ảnh dài hơn: lùi xa lưỡi giáo đang giơ
            var huong = Unit(foeBody - c0);
            var phap = new Vector2(-huong.y, huong.x);
            if (phap.y > 0) phap = -phap;                                                                // pháp tuyến chĩa lên
            float hx = Mathf.Abs(phap.x) > 0.05f ? Mathf.Sign(phap.x) : -dir;
            var hang = Unit(phap + new Vector2(hx, 0));
            // giáo bằng ảnh (dài hơn): hàng thưa hơn, giáo giữa nhô ít (nhô 0,1 thì gần trùng cột với giáo cạnh: soi tờ xem thử 2026-12-02)
            float cach = (sp ? (d2 ? 0.2f : 0.26f) : (d2 ? 0.17f : 0.22f)) * casterH, nua = 0.5f * (n - 1) * cach, nho = (sp ? 0.04f : 0.1f) * casterH;
            var homes = new Vector2[n];
            var tam = Vector2.zero;
            for (int i = 0; i < n; i++)
            {
                float sv = (i - 0.5f * (n - 1)) * cach;
                homes[i] = c0 + hang * sv + huong * (nho * (1 - Mathf.Abs(sv) / Mathf.Max(1, nua)));
                homes[i].y = Mathf.Max(homes[i].y, 14 + 0.5f * L);                                       // tướng phía trên sân: mũi giáo không ló khỏi mép trên
                tam += homes[i] / n;
            }
            // thứ tự: tách khỏi mũi giáo đang giơ theo khoảng cách tới mũi (gần trước); phóng theo khoảng cách tới đối thủ (gần trước)
            var thuTach = new int[n];
            var thuPhong = new int[n];
            for (int i = 0; i < n; i++)
                for (int j = 0; j < n; j++)
                {
                    if (j == i) continue;
                    float di = (homes[i] - mui).sqrMagnitude, dj = (homes[j] - mui).sqrMagnitude;
                    if (dj < di || dj == di && j < i) thuTach[i]++;
                    float fi = (homes[i] - foeBody).sqrMagnitude, fj = (homes[j] - foeBody).sqrMagnitude;
                    if (fj < fi || fj == fi && j < i) thuPhong[i]++;
                }
            // chỗ găm rải trên mặt thân đối thủ phía người ra chiêu, xếp theo thứ tự các giáo chiếu lên pháp tuyến hướng bắn: đường bay gần như
            // song song, không cắt chéo nhau (ở cả hai phía sân)
            float pMax = 1e-3f;
            for (int i = 0; i < n; i++) pMax = Mathf.Max(pMax, Mathf.Abs(Vector2.Dot(homes[i] - tam, phap)));
            var len0 = Unit(new Vector2(0, -1) + huong * 0.15f);                                         // lúc đứng: mũi chĩa lên, hơi ngả về đối thủ
            for (int i = 0; i < n; i++)
            {
                var home = homes[i];
                float rai = Vector2.Dot(home - tam, phap) / pMax;                                       // −1 … 1
                var tgt = foeBody - huong * (0.13f * tH) + phap * (rai * 0.2f * tH) + U2(-0.025f, 0.025f) * tH;
                int thu = thuPhong[i];
                float sinh = tTrieu + tHien * thuTach[i];
                float tL = tPhong + tCach * thu;                                                          // rời đội hình (lùi lấy đà)
                float tToi = tTrung + tCach * thu;
                bool cuoi = thu == n - 1;
                float nhip = thu == 0 ? 0 : cuoi ? 0.7f : 0.4f;
                int lop = 20 + i;
                At(sinh, () =>
                {
                    GiaoMini(mui, home, len0, tgt, L, d2, tChi - sinh, tPhong - sinh, tL - sinh, tToi - sinh, tH, manh, nhip, cuoi, lop, sp);
                    Spark(mui, home - mui, U(160, 260), U(0.1f, 0.15f), U(4, 6), 0);
                });
                At(sinh + 0.12f, () => GiaoLoe(home, 0.42f * L, 4));                                 // tới chỗ đứng: loé triệu hồi
                float tSao = sinh + 0.24f + U(0, Mathf.Max(0, tL - sinh - 0.36f));                       // lơ lửng: một lần loé ở mũi
                if (tSao < tL - 0.06f) GiaoSao(home + len0 * (0.44f * L), 0.16f * L, 0.22f, tSao);
            }
            // bổ giáo chỉ về đối thủ: chớp bạc + tia ở mũi giáo của tướng (khung ra lệnh)
            At(tPhong - 0.02f * k, () =>
            {
                SatChop(hand, 0.18f * casterH * manh, Front, 0.1f);
                var d = Unit(foeBody - hand);
                for (int j = 0; j < 4; j++) Spark(hand, d + new Vector2(U(-0.5f, 0.5f), U(-0.5f, 0.5f)), U(220, 380), U(0.12f, 0.2f), U(5, 7), 100);
            });
            // giáo đầu găm: rung nhẹ (cú trúng chính: StageView); giáo cuối găm: rung mạnh hơn, vòng sóng ở thân, bụi
            At(tTrung, () => Shake?.Invoke(0.2f * manh));
            float tCuoi = tTrung + tCach * (n - 1);
            At(tCuoi, () => GiaoNoCuoi(foeFeet, foeBody, tH, 0.85f * manh, 0.35f));
            return tTrung;
        }

        // MỘT KIM SẮT: hiện ở home (sân) lúc gọi, mũi chĩa theo `toa` (hướng xoè quạt, sân), lơ lửng run dần; tới tL (giây từ lúc hiện) lùi lấy
        // đà và xoay mũi về đích, rồi lao tới tgt, tới nơi lúc tH2 (giây từ lúc hiện) thì găm: chớp + dăm. L, W: dài, rộng kim (sân).
        // nhip: sức nhịp trúng phụ khi kim găm (0: kim đầu, cú trúng chính do StageView lo)
        // sp: ảnh lưỡi giáo của rig (2026-12-02; null: giọt nhọn needle_0 cũ, W là bề ngang của nó); bong: cú găm có bông trắng
        void KimSat(Vector2 home, Vector2 toa, Vector2 tgt, float L, float W, float tL, float tH2, float tHFoe, float manh, bool cuoi, float nhip, Sprite sp,
            bool bong)
        {
            var aim = (tgt - home).normalized;
            float ph = U(0, 6.28f);
            var p = new P { pos = home, life = tH2, group = Front, sz = L, wd = W, home = home, aim = aim, drift = toa };
            p.upd = (q, dt, s3) =>
            {
                float t = q.age;
                Vector2 np;
                if (t < tL)
                {
                    float run = 0.02f * L * SmoothStep(0, tL, t);                       // run mạnh dần trong lúc chờ
                    np = q.home + new Vector2(0, Mathf.Sin(t * 5.2f + ph) * 0.04f * L) + run * new Vector2(Mathf.Sin(t * 61 + ph), Mathf.Cos(t * 53 + ph));
                }
                else
                {
                    float u = Mathf.Clamp01((t - tL) / Mathf.Max(0.02f, tH2 - tL));
                    var lui = q.home - q.aim * (0.18f * L);
                    np = u < 0.18f ? Vector2.Lerp(q.home, lui, EaseOut(u / 0.18f)) : Vector2.Lerp(lui, tgt, Mathf.Pow((u - 0.18f) / 0.82f, 1.6f));
                    if ((float)q.rng.NextDouble() < (sp ? 0.1f : 0.25f))   // vệt tia sau kim (hàm gọi mỗi bước con 120 Hz: 0,25 ≈ 30 tia/giây mỗi kim, trước 0,6 vượt ngân sách; có bóng mờ + vệt chì thì thưa hơn)
                        Spark(q.pos - q.aim * (0.45f * L), -q.aim * U(60, 140) + U2(-30, 30), U(40, 100), U(0.1f, 0.2f), U(4, 7), 0);
                }
                q.vel = dt > 1e-5f ? (np - q.pos) / dt : Vector2.zero;
            };
            // ảnh needle_0 là giọt nhọn dựng đứng chỉ chiếm 27 % bề ngang khung ảnh: bề ngang khung = bề ngang kim muốn thấy / 0,27
            float st = W / 0.27f / Mathf.Max(1f, L);
            p.draw = (q, k, buf) =>
            {
                float t = k * q.life;
                float s = EaseOut(Mathf.Clamp01(t / 0.12f));
                float hh = q.sz * s;
                if (hh < 2) return;
                // lúc chờ mũi chĩa theo quạt; lúc lùi lấy đà (18 % đầu quãng bay) xoay dần về đích
                float uq = t < tL ? 0 : Mathf.Clamp01((t - tL) / Mathf.Max(0.02f, tH2 - tL));
                var dv = Vector2.Lerp(q.drift, q.aim, SmoothStep(0, 0.2f, uq)).normalized;
                if (sp)
                {
                    if (uq > 0.2f) GiaoBong(buf, sp, q.pos, dv, q.vel, hh, 1, 45.5f);   // đã lấy đà xong, đang lao
                    GiaoAnhVe(buf, sp, q.pos, dv, hh, 1, 45.5f);
                    return;
                }
                float ang = VelAng(dv) - 90;
                Put(buf, q.group, 45, S("needles_0"), Ink, q.pos, hh * 1.07f, st * 1.12f, ang);
                Put(buf, q.group, 45.5f, S("needle_0"), GiaoThep, q.pos, hh, st, ang);
                Put(buf, q.group, 45.6f, S("needle_0"), GiaoBac, q.pos + dv * (0.12f * hh), hh * 0.55f, st * 0.45f, ang);
            };
            p.onDeath = (q, s3) =>
            {
                s3.KmNhip(nhip);
                if (sp) GiaoGam(tgt, aim, tHFoe, (cuoi ? 1.1f : 1f) * manh, cuoi, bong || cuoi);
                else GiaoTrung(tgt, aim, tHFoe, (cuoi ? 1.5f : 0.75f) * manh, cuoi ? 10 : 4, cuoi ? 9 : 3);
            };
            Add(p);
        }

        // CHIÊU CUỐI: n kim (7 dạng 1, 11 dạng 2). lead: giây từ đầu clip skill tới trúng (kim đầu găm). Trả giây tới lúc kim đầu găm.
        public float NKimSat(Vector2 casterFeet, float casterH, Vector2 foeFeet, Vector2 foeBody, float tH, float lead, int n, float manh)
        {
            float dir = foeFeet.x >= casterFeet.x ? 1 : -1;
            float k = Mathf.Max(0.3f, lead) / KimLead;
            float tTrieu = KimTrieu * k, tDam = KimDam * k, tPhong = KimPhong * k, tTrung = Mathf.Max(0.3f, lead);
            var sp = GiaoAnh(manh > 0.95f, "mui");                                                   // ảnh lưỡi giáo của rig (null: giọt nhọn cũ)
            // dài kim (sân): ảnh lưỡi giáo bè (ngang ~0,39 dài) nên ngắn hơn giọt nhọn cũ (0,44, mảnh như kim) cho quạt 11 kim không chồng nhau
            float L = (sp ? (n > 8 ? 0.28f : 0.34f) : 0.44f) * casterH * Mathf.Sqrt(manh), W = 0.064f * casterH * Mathf.Sqrt(manh);
            float tCuoi = tTrung;
            for (int i = 0; i < n; i++)
            {
                // QUẠT KIM xoè toả tròn quanh một tâm sau đầu, cao hơn đỉnh mào, mũi chĩa ra ngoài (như hào quang lưỡi kim). Hai bản trước bị chê
                // khi soi trong trận 2026-11-16: xếp ngang trên đầu mà cùng chĩa về đối thủ thì kim chồng dọc thân nhau thành dải xám như khói;
                // xếp cột dọc sau lưng thì đè lên mũ và mào.
                float f = n == 1 ? 0.5f : i / (n - 1f);
                float th = Mathf.Lerp(n > 8 ? 28f : 36f, n > 8 ? 152f : 144f, f) * Mathf.Deg2Rad; // góc quạt (độ UI, 90 = thẳng lên)
                var toa = new Vector2(Mathf.Cos(th), -Mathf.Sin(th));                       // hướng xoè (sân, y xuống)
                var home = casterFeet + new Vector2(-dir * 0.08f * casterH, -1.05f * casterH) + toa * (0.6f * casterH);
                int thu = Mathf.Abs(i - (n - 1) / 2) * 2 - (i < (n - 1) / 2 ? 1 : 0);      // hiện từ giữa quạt ra hai bên
                thu = Mathf.Clamp(thu, 0, n - 1);
                float tHien = tTrieu + 0.055f * thu;
                // chỗ găm: kim càng cao thì găm càng cao trên thân, hai cánh quạt găm hai bên
                var tgt = foeBody + new Vector2(-dir * U(0.0f, 0.08f) * tH + (f - 0.5f) * 0.16f * tH, (0.12f - 0.4f * Mathf.Sin(th)) * tH + U(-0.03f, 0.03f) * tH);
                bool cuoi = i == n / 2;
                float tBay = tPhong + 0.022f * thu;
                float tToi = (tTrung - tPhong) + tBay;                                     // kim đầu chạm đúng lead
                if (cuoi) tToi = tTrung + 0.022f * n + 0.04f;
                tCuoi = Mathf.Max(tCuoi, tToi);
                float tL = tBay - tHien, tH2 = tToi - tHien;
                bool bong = thu % 3 == 0;                                                  // bông trắng ở một phần ba số kim (khỏi trùm kín đối thủ)
                At(tHien, () =>
                {
                    KimSat(home, toa, tgt, L, W, tL, tH2, tH, manh, cuoi, cuoi ? 0.8f : thu == 0 ? 0 : 0.4f, sp, bong);
                    if (sp) GiaoLoe(home, 0.55f * L, 3);                                         // loé triệu hồi: sao, vòng mảnh, mảnh thép hút vào
                    else
                    {
                        SatChop(home, 0.16f * casterH * manh, Front, 0.12f);
                        for (int j = 0; j < 2; j++) Spark(home, new Vector2(U(-1f, 1f), U(-1f, 0.3f)), U(80, 180), U(0.12f, 0.2f), U(4, 6), 100);
                    }
                });
                float tSao = tHien + 0.2f + U(0, Mathf.Max(0, tBay - tHien - 0.3f));          // lơ lửng: một lần loé ở mũi
                if (sp && tSao < tBay - 0.06f) GiaoSao(home + toa * (0.45f * L), 0.15f * L, 0.2f, tSao);
            }
            // giáo dậm đất: sóng đất ở mũi giáo trước mặt, bụi, rung
            var dat = casterFeet + new Vector2(dir * 0.62f * casterH, 2);
            At(tDam, () =>
            {
                Shake?.Invoke(0.45f * manh);
                KmChop(dat + new Vector2(0, -0.06f * casterH), 0.3f * casterH * manh, 0.07f, KmBac);
                KmCung(dat, 0.08f * casterH, 1.0f * casterH * manh, 0.42f, GiaoBac, 0.3f, Floor, 30.6f, 0.9f);   // vòng cung dẹt không viền (KR5)
                KmCung(dat, 0.04f * casterH, 0.65f * casterH * manh, 0.52f, KmBac[3], 0.3f, Floor, 31, 0.7f);
                for (int i = 0; i < Mathf.RoundToInt(8 * manh); i++)
                {
                    float sd = (i & 1) == 0 ? -1 : 1;
                    Bui(dat + new Vector2(sd * U(0.02f, 0.4f) * casterH, U(-5, 2)), new Vector2(sd * U(120, 300) * manh, -U(10, 80)), U(0.45f, 0.7f), 5,
                        U(10, 16) * manh, (i & 2) == 0 ? Back : Front);
                }
                for (int i = 0; i < Mathf.RoundToInt(4 * manh); i++)
                    Rock(dat + new Vector2(U(-0.2f, 0.2f) * casterH, -6), new Vector2(U(-200, 200), -U(220, 400)), dat.y + U(-4, 6), U(11, 16));
            });
            // sóng dậm truyền tới: gai sắt trồi dưới chân đối thủ, giữ qua loạt kim găm (khung 0,65 s ở tốc 1,35) rồi vỡ; nứt đất, bụi, rung nhẹ
            At(tDam + 0.08f * k, () =>
            {
                if (!GiaoGaiDat(foeFeet, tH, manh, 1.35f)) return;
                Shake?.Invoke(0.22f * manh);
                KmCung(foeFeet + new Vector2(0, 2), 0.06f * tH, 0.75f * tH * manh, 0.36f, GiaoBac, 0.3f, Floor, 30.4f, 0.8f);
                for (int i = 0; i < 4; i++)
                {
                    float sd = (i & 1) == 0 ? -1 : 1;
                    Bui(foeFeet + new Vector2(sd * U(0.3f, 0.7f) * tH, U(-4, 2)), new Vector2(sd * U(80, 200), -U(10, 60)), U(0.4f, 0.6f), 4, 12, Back);
                }
            });
            // kim cuối găm: rung mạnh, vòng sóng ở thân đối thủ, bụi
            At(tCuoi, () => GiaoNoCuoi(foeFeet, foeBody, tH, manh, 0.4f));
            return tTrung;
        }
    }
}

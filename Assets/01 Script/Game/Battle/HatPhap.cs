// Bộ VIÊM SƯ (2026-11-14, pháp sư lửa cầm trượng cầu lửa, suất hong_lien đảo Hỏa; rig ArtGen/Spine/phap_lua_rig.py).
// Người dùng: chiêu mana "giơ trượng lên triệu hồi các mũi kim lửa rồi bắn vào người đối thủ"; chiêu cuối "cầu lửa bay lên phình to, còn bay
// đi đâu do code làm". Rig diễn thân và quả cầu lửa TRÊN TRƯỢNG (chiêu cuối: cầu rời trượng, bay lên, phình 2,4 lần rồi BIẾN MẤT đúng mốc
// `ban_cau`); kim lửa, lửa bị hút về cầu, quả cầu bay tới đối thủ và vụ nổ là việc của lớp hạt này.
// Đi đường "n_" (StageView.PreFx → PlayNuoc: phát từ đầu clip, biết `lead` = giờ tới khung trúng của clip) vì kim phải hiện lúc giơ trượng và
// cầu phải rời chỗ TRƯỚC khung trúng. Màu theo Themes["hong_lien"] (bảng "hoa").
// - n_kim_phap (chiêu mana): MŨI TÊN LỬA hiện lần lượt thành một dải trước đầu trượng đang giơ (mốc `goi_kim`), vụt trượng (`ban_kim`) thì cả
//   loạt phóng đi so le, mũi đầu chạm đối thủ đúng khung trúng.
// - n_cau_phap (chiêu cuối): lửa quanh sân bị hút vào quả cầu của rig đang phình; cầu đầy thì nháy vòng; mốc `ban_cau` quả cầu hạt (cùng chỗ,
//   cùng cỡ với cầu của rig vừa biến mất) lao tới đối thủ, chạm đúng khung trúng, nổ lớn.
// Người dùng thử ở màn thử chiêu 2026-12-01: "chiêu mana các MŨI TÊN LỬA hơi XẤU và hơi NHỎ, chưa có IMPACT va chạm và chưa có TRAIL; ĐOẠN TỤ CẦU
// LỬA này chưa ổn (cầu lửa trên đầu trượng, mảnh lửa nhỏ lơ thơ quanh), có vài animation tụ cầu của đảo Thủy và Mộc nên học hỏi cho đẹp hơn":
// - mũi tên: to gần gấp rưỡi, dày gấp đôi; lõi giáo lửa bốn lớp màu (mũi nhọn đi trước) bọc áo lửa xoắn vẽ sẵn; lơ lửng có lửa liếm; bay kéo
//   VỆT LỬA hai lớp dài theo quãng đã bay + lưỡi lửa, tia văng tuột lại; trúng: mũi găm rồi tan, lửa trúng đích, tia hai đợt, tàn, đối thủ giật;
//   mũi cuối nổ kết + khựng. Vòng xoáy lửa quanh đầu trượng lúc triệu hồi.
// - tụ cầu (học Giác Mộc GiacLoi / GiacHut và Gather của bộ nước): LÕI cầu lửa vẽ sẵn đè đúng quả cầu của rig, mọc từ cỡ cầu rig rồi phình theo
//   cầu, cuộn nhanh dần; NHỊP ĐẬP nhanh dần (0,32 → 0,1 s), mỗi nhịp một vòng sóng, nhịp sau chớp + rung; vệt lửa và LƯỠI LỬA bay xoắn ốc nhanh
//   dần vào lõi (nửa trên sau tướng, nửa dưới trước tướng), tàn lửa từ đất xoắn lên; hai cung xoáy quay nhanh dần quanh cầu; ba vòng co; lấy đà:
//   lõi rung, vòng co sát; nén 1–2 khung rồi chớp lúc bắn.
// Vị trí đầu trượng / tâm cầu theo giây là số đo trên rig đã xuất (phần của chiều cao KHAI cho game 662, x về phía trước, y lên): đổi clip cast / skill
// hay hình thì đo lại bằng đoạn mã trong ArtGen/Spine/inbox/phap_lua_ghichu.md mục 8.
using System;
using System.Collections.Generic;
using UnityEngine;

namespace PokiClash
{
    public sealed partial class HatLua
    {
        // clip cast: giơ trượng `goi_kim` 0,16 s, vụt trượng `ban_kim` 1,05 s, `trung` 1,19 s
        const float PhapGoi = 0.16f, PhapBan = 1.05f, PhapTrung = 1.19f;
        static readonly Vector2 PhapTruong = new Vector2(-0.34f, 1.44f); // đầu trượng lúc giơ (0,16–0,8 s của cast)
        // clip skill: cầu rời trượng 0,66 s, lên tới đỉnh và bắt đầu hút `hut` 1,05 s, đầy 2,05 s, `ban_cau` 2,25 s, `trung` 2,45 s
        const float PhapTach = 0.66f, PhapHut = 1.05f, PhapDay = 2.05f, PhapBanCau = 2.25f, PhapNo = 2.45f;
        const float PhapR0 = 0.124f; // bán kính cầu trên trượng (82 đơn vị rig) theo chiều cao game
        static readonly float[] PhapT = { 0.66f, 1.05f, 2.05f, 2.20f, 2.25f };
        static readonly Vector2[] PhapP =
        {
            new Vector2(0.085f, 0.940f), new Vector2(0.097f, 1.510f), new Vector2(0.096f, 1.501f), new Vector2(0.008f, 1.562f), new Vector2(-0.008f, 1.567f),
        };
        static readonly float[] PhapS = { 1f, 1f, 2.28f, 2.5f, 2.41f }; // tỉ lệ cầu của rig ở các mốc trên
        // DẠNG 1 (Viêm Đồng, pháp sư lửa con; rig phap_lua_non, chiều cao khai 642): trượng ngắn, cầu nhỏ; mốc 0,66 s lệch về sau vì trượng
        // thả rời đứng bên trái mũ. Đo bằng ArtGen/Spine/phap_lua_non.py do
        const float PhapR0Non = 0.095f;
        static readonly Vector2[] PhapPNon =
        {
            new Vector2(-0.629f, 0.755f), new Vector2(0.060f, 1.447f), new Vector2(0.061f, 1.438f), new Vector2(-0.030f, 1.501f), new Vector2(-0.046f, 1.507f),
        };

        static float PhapNoi(float[] v, float tc)
        {
            if (tc <= PhapT[0]) return v[0];
            for (int i = 1; i < PhapT.Length; i++)
                if (tc <= PhapT[i]) return Mathf.Lerp(v[i - 1], v[i], (tc - PhapT[i - 1]) / (PhapT[i] - PhapT[i - 1]));
            return v[v.Length - 1];
        }

        static Vector2 PhapTam(Vector2[] P, float tc)
        {
            if (tc <= PhapT[0]) return P[0];
            for (int i = 1; i < PhapT.Length; i++)
                if (tc <= PhapT[i]) return Vector2.Lerp(P[i - 1], P[i], (tc - PhapT[i - 1]) / (PhapT[i] - PhapT[i - 1]));
            return P[P.Length - 1];
        }

        // ---------- MŨI TÊN LỬA (chiêu mana, 2026-12-01) ----------

        // lõi giáo lửa: ảnh needle (mũi lên; dài 0,913 khung, rộng 0,275 khung, mũi ở 0,469 khung trên tâm), bốn lớp đỏ → cam → vàng → kem từ ngoài
        // vào, lớp trong ngắn, hẹp và lùi về bụng giáo (lõi sáng ở thân, mũi đỏ cam sắc); KHÔNG viền mực (lửa, vfx-petclash 1c)
        static readonly float[] PhapMuiL = { 1, 0.84f, 0.64f, 0.42f }, PhapMuiW = { 1, 0.76f, 0.54f, 0.32f };

        // vẽ một mũi tên lửa: z.pos = mũi, z.off = hướng mũi, z.sz = dài lõi; z.fly / z.hit / z.home (gốc vệt) / z.tb (giờ găm) do MuiTenLua đặt
        void VeMuiTen(P z, List<Item> buf, Sprite[] kimArt)
        {
            float age = z.age, LK = z.sz;
            float sc = age < 0.09f ? 1.22f * EaseOut(age / 0.09f) : 1.22f - 0.22f * Mathf.Min(1, (age - 0.09f) / 0.08f); // bật ra lúc hiện
            float a = 1, tg = z.hit ? T - z.tb : 0;
            if (z.hit) // găm: co lại, tan trong 0,14 s (lửa trúng đích che chỗ găm)
            {
                float e = Mathf.Clamp01(tg / 0.14f);
                sc *= 1 - 0.45f * e;
                a = 1 - e * e;
            }
            if (a < 0.02f) return;
            var pc = Pal[Th.pal];
            var d = z.off;
            float L = LK * sc * (z.fly && !z.hit ? 1.1f : 1), W = 0.26f * L;
            var tip = z.pos;
            // VỆT LỬA (bay; trúng thì co về chỗ găm): đầu tròn trong thân lửa (0,9 lõi sau mũi), đuôi nhọn kéo dài theo quãng đã bay, tối đa 2,2 lõi;
            // lớp ngoài cam (ảnh kr_vet đầu mập), lớp trong vàng (kr_vet mảnh)
            if (z.fly)
            {
                float len = Mathf.Min((tip - z.home).magnitude, 2.2f * LK);
                if (z.hit) len *= 1 - Mathf.Clamp01(tg / 0.12f);
                if (len > 4)
                {
                    var dau = tip - d * (0.9f * L);
                    VetPut(buf, Front, 21.0f, false, pc[1], dau - d * (0.5f * len), d, len, 1.15f * W, 0.8f * a, 2);
                    VetPut(buf, Front, 21.2f, false, pc[2], dau - d * (0.42f * len), d, 0.85f * len, 0.55f * W, 0.85f * a, 0);
                }
            }
            // THÂN LỬA XOẮN vẽ sẵn "kim_lua" (ngọn lửa nhọn: đuôi to ở trái, mũi nhọn ở 0,98 bề ngang, điểm neo 0,691; phần lửa dày 0,61 khung): dày 1,7
            // lõi, dài 1,75 lõi, mũi lùi 0,05 lõi sau mũi giáo nên mũi giáo nhọn ló ra khỏi lửa, phần đuôi to của ngọn lửa thò ra sau lõi
            if (kimArt != null)
            {
                var kd = Fbs["kim_lua"];
                float hj = 1.7f * W / 0.61f;
                float sxj = 1.75f * L / (0.957f * kd.aspect * hj);
                float wj = hj * kd.aspect * sxj;
                FbHuong(d, out float ang, out bool flip);
                DrawFb(buf, kimArt, kd, z.ph + age * kd.fps * 1.3f, tip - d * (0.05f * L + 0.289f * wj), hj, Front, 22, ang, flip, Color.white, a, sxj);
            }
            float tipAng = TipAngle(d);
            var kim = S("needle_0");
            for (int li = 0; li < 4; li++)
            {
                float len = L * PhapMuiL[li], w = W * PhapMuiW[li], h = len / 0.913f;
                var mui = tip - d * (L * (1 - PhapMuiL[li]) * 0.35f);
                Put(buf, Front, 22.5f + 0.1f * li, kim, pc[li], mui - d * (0.469f * h), h, w / (0.275f * h), tipAng, a);
            }
        }

        // một mũi tên lửa: hiện ở `tip` (mũi), lơ lửng chĩa về `aim`, tới giờ sân tuyệt đối `launch` thì phóng THẲNG với tốc độ `speed` (đơn vị sân /
        // giây), mũi tới `aim` thì găm (MuiTenTrung). LK: dài lõi. cuoi: mũi cuối của loạt (nổ kết)
        void MuiTenLua(Vector2 tip, Vector2 aim, int span, float launch, float speed, float LK, float tH, Vector2 foeFeet, bool cuoi, float dir)
        {
            var q = new P { pos = tip, life = 6, home = tip, aim = aim, span = span, launch = launch, sz = LK, seed = rng.Next(4), off = Unit(aim - tip) };
            var kimArt = FbArt("kim_lua");
            q.ph = kimArt != null ? U(0, Fbs["kim_lua"].n) : 0;
            // bùng lửa lúc hiện ở bụng mũi tên
            var bung = tip - q.off * (0.45f * LK);
            HoaChop(bung, 0.42f * LK, 0.08f);
            HoaTan(bung, new Vector2(U(-20, 20), -70), 0, 2);
            q.upd = (z, dt, s) =>
            {
                if (!z.fly)
                {
                    z.pos = z.home + new Vector2(0, 3.5f * Mathf.Sin(z.age * 7 + z.span));
                    z.vel = Vector2.zero;
                    z.off = Unit(z.aim - z.pos);
                    if (s.U(0, 1) < 2.5f * dt) // lưỡi lửa nhỏ liếm lên từ thân (~2,5 lưỡi / giây)
                        s.HoaLuoi(s.Flame(z.pos - z.off * s.U(0.3f, 0.8f) * z.sz + s.U2(-4, 4), new Vector2(s.U(-15, 15), -s.U(50, 90)), s.U(0.2f, 0.28f),
                            0.07f * z.sz, 0.13f * z.sz, "tron", Th.pal, Front, 2, -260, 1.6f, 0, 0), 1, 0.6f, 0);
                    if (s.T >= z.launch)
                    {
                        z.fly = true;
                        z.home = z.pos; // gốc vệt lửa
                        z.vel = z.off * speed;
                        s.Shake?.Invoke(0.04f);
                    }
                }
                else if (!z.hit)
                {
                    if (s.U(0, 1) < 26 * dt) // lưỡi lửa tuột lại sau đuôi thân lửa (ngọn theo hướng tuột); thưa vì cả loạt bay cùng lúc, vệt lửa đã đọc ra đuôi
                        s.HoaLuoi(s.Flame(z.pos - z.off * (s.U(1.1f, 1.7f) * z.sz) + s.U2(-4, 4), -z.off * s.U(60, 150) + new Vector2(0, -s.U(20, 60)),
                            s.U(0.16f, 0.24f), 0.1f * z.sz, 0.19f * z.sz, "tron", Th.pal, Front, 3, -160, 1.5f, 0, 0), 1, 0.25f, 0);
                    if (s.U(0, 1) < 22 * dt)
                        s.Spark(z.pos - z.off * (1.2f * z.sz), -z.off + s.U2(-0.25f, 0.25f), s.U(220, 360), 0.16f, 9, 0, Front, 6);
                    if (Vector2.Dot(z.aim - z.pos, z.vel) <= 0)
                    {
                        z.hit = true;
                        z.pos = z.aim;
                        z.vel = Vector2.zero;
                        z.tb = s.T;
                        z.life = z.age + 0.16f;
                        s.MuiTenTrung(z.aim, z.off, cuoi, tH, foeFeet, dir);
                    }
                }
                else z.vel = Vector2.zero;
            };
            q.draw = (z, k, buf) => VeMuiTen(z, buf, kimArt);
            Add(q);
        }

        // mũi tên lửa găm vào thân: lửa trúng đích "trung_lua" theo hướng mũi tên, tia văng ngược hai đợt, cụm tàn, khói nhỏ, đối thủ chớp và giật;
        // mũi cuối: nổ kết (quả nổ "no"), khựng, vòng cung trên đất, khói cụm và tro muộn một nhịp
        void MuiTenTrung(Vector2 p, Vector2 d, bool cuoi, float tH, Vector2 foeFeet, float dir)
        {
            Shake?.Invoke(cuoi ? 0.42f : 0.16f);
            HoaTrung?.Invoke(p, cuoi ? 0.55f : 0.28f);
            if (cuoi) Khung?.Invoke(0.05f);
            // mũi cuối: nổ kết HoaNo bên dưới đã có lửa trúng đích (0,84 thân) + quả nổ "no", không chồng thêm một lửa trúng đích nữa
            else if (HoaFbTrung(p - d * (0.04f * tH), 0.52f * tH, d, Front, 1.25f) == null) HoaChop(p, 0.3f * tH, 0.08f);
            for (int i = 0; i < 4; i++) Spark(p, -d + U2(-0.9f, 0.9f), U(240, 420), 0, 7);
            At(0.08f, () =>
            {
                for (int i = 0; i < 2; i++) Spark(p, -d + U2(-0.7f, 0.7f), U(200, 340), 0, 6);
            });
            HoaTan(p, -d * U(60, 120) + new Vector2(0, -U(80, 140)), 0, 3);
            if (U(0, 1) < 0.4f) HoaKhoi(p + new Vector2(0, -6), U(9, 12), Back, null, U(0.7f, 0.9f), false);
            Extra(p, 1, 260);
            if (!cuoi) return;
            HoaNo(p, 0.86f, tH, foeFeet, Front, dir);
            HoaCung(foeFeet + new Vector2(0, 2), 0.12f * tH, 0.8f * tH, 0.45f, Th.ring);
            At(0.3f, () =>
            {
                for (int i = 0; i < 2; i++) HoaKhoi(p + new Vector2(U(-25, 25), -U(10, 30)), U(13, 17), Back, null, 0, true, 0.4f);
                for (int i = 0; i < 4; i++) Ash(p + U2(-26, 26));
            });
        }

        // VÒNG XOÁY LỬA quanh đầu trượng lúc triệu hồi: hai cung lửa không viền quay ngược chiều nhau, hiện dần, tắt dần (t0, t1: giây từ lúc gọi)
        void PhapVongTrieu(Vector2 c, float r, float t0, float t1)
        {
            if (t1 - t0 < 0.1f) return;
            var pc = Pal[Th.pal];
            At(t0, () =>
            {
                for (int j = 0; j < 2; j++)
                {
                    int jj = j;
                    float a0 = U(0, 360), w = jj == 0 ? -560 : 720;
                    var p = new P { pos = c, life = t1 - t0, group = Front };
                    p.draw = (q, k, buf) =>
                    {
                        float a = 0.8f * Mathf.Min(1, q.age / 0.12f) * Mathf.Clamp01((q.life - q.age) / 0.12f);
                        Put(buf, Front, 19 + 0.2f * jj, S(jj == 0 ? "arc_0" : "arc_5"), jj == 0 ? pc[1] : pc[3], q.pos, 2.27f * r * (jj == 0 ? 1 : 0.76f), 1,
                            a0 + w * q.age, a);
                    };
                    Add(p);
                }
            });
        }

        // MŨI TÊN LỬA QUANH ĐẦU TRƯỢNG (chiêu mana). lead: giây từ đầu clip cast tới khung trúng. Trả giây tới lúc mũi đầu chạm đối thủ.
        public float NKimPhap(Vector2 casterFeet, float casterH, Vector2 foeFeet, Vector2 foeBody, float tH, float lead)
        {
            const int N = 7;
            const float Gap = 0.045f;                                    // phóng so le
            float L = Mathf.Max(0.5f, lead);
            float dir = foeFeet.x >= casterFeet.x ? 1 : -1;
            float t00 = L - PhapTrung;                                   // giờ (tính từ lúc gọi) của giây 0 clip
            float tGoi = Mathf.Max(0.02f, t00 + PhapGoi), tBan = Mathf.Max(tGoi + 0.2f, t00 + PhapBan);
            float bay = Mathf.Max(0.08f, L - tBan);                      // giây mũi đầu bay: chạm đúng khung trúng
            var A = casterFeet + new Vector2(dir * PhapTruong.x, -PhapTruong.y) * casterH;
            // dài lõi: 0,36 thân người bắn (cả thân lửa ≈ 1,8 lõi ≈ 125 đơn vị sân, dày ≈ 0,45 lõi; bản cũ: kim xoắn dài 87, dày 10)
            float LK = Mathf.Clamp(0.36f * casterH, 52, 76);
            // ĐỘI HÌNH: một dải hơi cong (hai đầu lùi về sau) vuông góc hướng bắn, ở trước đầu trượng; mũi nào cũng chĩa vào điểm của nó trên thân
            var C0 = A + new Vector2(dir * 0.55f * casterH, 0.05f * casterH);
            var ad = Unit(foeBody - C0);
            var nv = new Vector2(-ad.y, ad.x);
            if (nv.y > 0) nv = -nv;
            var tips = new Vector2[N];
            var aims = new Vector2[N];
            float x0 = float.MaxValue, x1 = float.MinValue, y0 = float.MaxValue;
            for (int i = 0; i < N; i++)
            {
                float s = (i - (N - 1) * 0.5f) / ((N - 1) * 0.5f);
                tips[i] = C0 + nv * (s * 0.46f * casterH) - ad * (0.14f * casterH * s * s) + U2(-4, 4);
                aims[i] = foeBody + new Vector2(U(-0.16f, 0.16f) * tH, U(-0.18f, 0.2f) * tH);
                var duoi = tips[i] - Unit(aims[i] - tips[i]) * (1.9f * LK); // đuôi thân lửa
                x0 = Mathf.Min(x0, Mathf.Min(tips[i].x, duoi.x));
                x1 = Mathf.Max(x1, Mathf.Max(tips[i].x, duoi.x));
                y0 = Mathf.Min(y0, Mathf.Min(tips[i].y, duoi.y));
            }
            // giữ cả dải (kể cả đuôi lửa) trong màn: phe trên sát mép trên sân thì hạ xuống, sát mép trái / phải thì dời vào. Chỉ trên sân (StageView.PreFx
            // đặt XuongTuong); ô xem tướng có gốc toạ độ riêng (giữa đáy ô) nên không dời
            if (XuongTuong != null)
            {
                var doi = new Vector2(x0 < 10 ? 10 - x0 : x1 > StageView.SW - 10 ? StageView.SW - 10 - x1 : 0, y0 < 10 ? 10 - y0 : 0);
                for (int i = 0; i < N; i++) tips[i] += doi;
            }
            float speed = (aims[0] - tips[0]).magnitude / bay;
            float cach = Mathf.Min(0.075f, (tBan - tGoi - 0.2f) / N);    // mũi hiện lần lượt, mũi cuối hiện xong trước lúc vụt trượng
            float goc = T;
            for (int i = 0; i < N; i++)
            {
                int ii = i;
                At(tGoi + i * cach, () => MuiTenLua(tips[ii], aims[ii], ii, goc + tBan + ii * Gap, speed, LK, tH, foeFeet, ii == N - 1, dir));
            }
            // đầu trượng: vòng xoáy lửa + tia lửa trong lúc gọi; lúc vụt trượng thì rung nhẹ
            PhapVongTrieu(A, 0.2f * casterH, tGoi, tBan + 0.08f);
            Every(tGoi, tBan - 0.05f, 14, x => Spark(A + U2(-8, 8), new Vector2(dir * U(0.1f, 1f), -U(0.3f, 1f)), U(120, 220), 0, 6));
            At(tBan, () => Shake?.Invoke(0.12f));
            return L;
        }

        // ---------- TỤ CẦU LỬA (chiêu cuối, 2026-12-01) ----------

        // LÕI CẦU LỬA đè đúng quả cầu của rig (khung "cau_lua" lặp, quả cầu bán kính ≈ 1,09 × rt: phủ kín cầu rig), bám tâm tam(T), cỡ theo cầu rig
        // rt(T); nhịp đập (nhip: giờ sân tuyệt đối) phồng 13 % rồi xẹp; cuộn nhanh dần theo tiến độ tụ; lấy đà (sau aDay) thì rung; nén 1–2 khung
        // trước aBan rồi bật (chớp che chỗ đổi sang cầu bay). Hiện dần 0,2 s từ đúng cỡ cầu rig: đọc là chính quả cầu bừng lên. chieu: chiều xoáy của vệt
        // hút (lõi cuộn cùng chiều). false: chưa có khung
        bool PhapLoi(Func<float, Vector2> tam, Func<float, float> rt, float aBan, float aDay, List<float> nhip, float chieu)
        {
            var art = FbArt("cau_lua");
            if (art == null) return false;
            var d = Fbs["cau_lua"];
            float a0 = T, span = Mathf.Max(0.2f, aBan - a0);
            var p = new P { pos = tam(T), life = aBan - T + 0.012f, group = Front, ph = U(0, d.n), ang = U(0, 360), tb = -chieu }; // cuộn cùng chiều xoáy (góc UI)
            p.upd = (q, dt, s) =>
            {
                q.pos = tam(s.T);
                q.vel = Vector2.zero;
            };
            p.draw = (q, k, buf) =>
            {
                float t = T, r = rt(t);
                for (int i = nhip.Count - 1; i >= 0; i--)
                    if (nhip[i] <= t)
                    {
                        r *= 1 + 0.13f * Mathf.Exp(-9 * (t - nhip[i]));
                        break;
                    }
                var jit = Vector2.zero;
                if (t > aDay)
                {
                    r *= 1 + 0.03f * Mathf.Sin(t * 70);
                    jit = new Vector2(Mathf.Sin(t * 83), Mathf.Cos(t * 71)) * (0.035f * r);
                }
                r *= NenNha(t, aBan);
                if (r < 1.5f) return;
                float tien = Mathf.Clamp01((t - a0) / span);
                float rot = q.ang + q.tb * (50 * q.age + 110 * q.age * q.age);
                DrawFb(buf, art, d, q.ph + q.age * d.fps * (1 + 0.8f * tien), q.pos + jit, 4f * r, Front, 34, rot, false, Color.white, Mathf.Min(1, q.age / 0.2f));
            };
            Add(p);
            return true;
        }

        // LƯỠI LỬA BỊ HÚT: lưỡi lửa chữ S (krl) sinh ở `tu`, bay XOẮN ỐC nhanh dần vào tâm tam(T) như vệt HoaHut, ngọn tuột lại sau như sao chổi,
        // nở ra lúc hiện rồi teo dần, chạm vành cầu rt(T) thì nhập vào; quá `het` (giờ sân tuyệt đối: cầu đã rời chỗ) thì tắt
        P PhapLuaHut(Func<float, Vector2> tam, Func<float, float> rt, Vector2 tu, float life, float chieu, float het, int group, float r1)
        {
            var o = tu - tam(T);
            var p = new P
            {
                pos = tu, life = life, group = group, style = "krl", pal = Th.pal, heat = 1.7f, seed = rng.Next(4), r0 = 0.5f * r1, r1 = r1, tip = -1,
                tipUp = 0.12f, R0 = Mathf.Max(8, o.magnitude), ph = Mathf.Atan2(o.y, o.x), hgt = chieu * U(1.6f, 2.5f), launch = het
            };
            p.upd = (q, dt, s) =>
            {
                if (s.T > q.launch)
                {
                    q.dead = true;
                    return;
                }
                float k = Mathf.Clamp01(q.age / q.life), e = k * k * (0.35f + 0.65f * k); // nhanh dần
                float rho = q.R0 * (1 - e), a = q.ph + q.hgt * e;
                var np = tam(s.T + dt) + new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * rho;
                q.vel = (np - q.pos) / Mathf.Max(dt, 1e-5f);
                if (rho <= rt(s.T) * 0.9f) q.dead = true; // nhập vào cầu
            };
            p.sizeFn = (z, k) => z.r1 * (0.45f + 0.55f * Mathf.Min(1, k / 0.2f)) * (1 - 0.55f * k * k);
            p.draw = DrawFlame;
            return Add(p);
        }

        // TAY XOÁY LỬA (học vòng xoáy hút của bộ nước / Giác Mộc, nhưng liền khối cho khỏi "lơ thơ"): n dải lửa liền (mảng HatMang: viền mực, đỏ,
        // cam, vàng; mọi viền vẽ trước mọi màu nên các dải chồng nhau gộp một khối) cuộn xoắn ốc từ vòng ngoài (≤ rMax) vào vành cầu, cả xoáy quay
        // nhanh dần; bề dày có múi phồng chạy dọc dải VÀO tâm (lửa đang bị hút chảy vào cầu); đầu ngoài thon nhọn, đầu trong dày nhất (nấp dưới lõi).
        // Sau tướng (dải đi qua sau thân người bắn). Hiện dần 0,22 s, dày dần theo tiến độ, thu lại 0,07 s cuối. phi0 / chieu dùng chung với vệt hút
        // (PhapTayGoc) để hạt bay dọc theo dải. t0, t1: giây từ lúc gọi
        void PhapTayXoan(Func<float, Vector2> tam, Func<float, float> rt, float t0, float t1, float chieu, int n, float kR, float rMax, float phi0)
        {
            if (t1 - t0 < 0.1f) return;
            var pc = Pal[Th.pal];
            Color[] lop = { Ink, pc[0], pc[1], pc[2] };
            float[] wf = { 1, 1, 0.64f, 0.34f }, grow = { 2.4f, 0, 0, 0 };
            const int M = 18;
            At(t0, () =>
            {
                float life = t1 - t0;
                var p = new P { pos = tam(T), life = life, group = Back };
                p.upd = (q, dt, s) =>
                {
                    q.pos = tam(s.T);
                    q.vel = Vector2.zero;
                };
                p.draw = (q, k, buf) =>
                {
                    float t = q.age, r = rt(T);
                    float W0 = 0.24f * r * kR * (0.45f + 0.55f * k) * SmoothStep(0, 0.22f, t) * (1 - SmoothStep(life - 0.07f, life, t));
                    if (W0 < 0.8f || r < 2) return;
                    float rIn = 0.9f * r, rOut = Mathf.Max(rIn + 20, Mathf.Min(3.0f * r + 24 * kR, rMax));
                    var c0 = q.pos;
                    for (int li = 0; li < 4; li++)
                        for (int j = 0; j < n; j++)
                        {
                            float fj = PhapTayGoc(phi0, j, n, chieu, t, life);
                            int a0 = mp.Count;
                            for (int pass = 0; pass < 2; pass++)
                                for (int i = 0; i < M; i++)
                                {
                                    float sN = i / (M - 1f);
                                    var c = PhapTayDiem(c0, rIn, rOut, fj, chieu, sN);
                                    var tg = Unit(PhapTayDiem(c0, rIn, rOut, fj, chieu, Mathf.Min(1, sN + 0.01f)) - PhapTayDiem(c0, rIn, rOut, fj, chieu,
                                        Mathf.Max(0, sN - 0.01f)));
                                    var nrm = new Vector2(-tg.y, tg.x);
                                    float hw = W0 * (0.06f + 0.94f * Mathf.Pow(sN, 0.8f)) * (1 + 0.32f * Mathf.Sin(9 * sN - 15 * t + j * 2.1f));
                                    mp.Add(c + nrm * ((pass == 0 ? 1 : -1) * (hw * wf[li] + grow[li])));
                                }
                            MRibbon(Back, 9 + li * 0.1f + j * 0.01f, a0, a0 + M, M, lop[li]);
                        }
                };
                Add(p);
            });
        }

        // góc đầu ngoài của dải xoáy thứ j ở giây t (kể từ lúc xoáy hiện), quay nhanh dần
        static float PhapTayGoc(float phi0, int j, int n, float chieu, float t, float life) =>
            phi0 + j * 6.283f / n + chieu * (1.3f * t + 1.6f * t * t / Mathf.Max(0.2f, life));

        // điểm trên đường tâm dải xoáy ở phần sN (0 đầu ngoài → 1 vành cầu): bán kính co mũ, góc cuộn thêm 2,5 rad theo chieu, elip dẹt 0,85
        static Vector2 PhapTayDiem(Vector2 c, float rIn, float rOut, float fj, float chieu, float sN)
        {
            float rho = rIn + (rOut - rIn) * Mathf.Pow(1 - sN, 1.35f);
            float th = fj + chieu * 2.5f * Mathf.Pow(sN, 1.15f);
            return c + new Vector2(Mathf.Cos(th), 0.85f * Mathf.Sin(th)) * rho;
        }

        // HAI CUNG XOÁY quanh cầu đang tụ (cung lửa không viền, một sau tướng một trước tướng): bán kính co dần 1,75 → 1,3 cầu, quay nhanh dần
        // (200 → 1100 độ / giây) theo chiều xoáy của vệt hút. t0, t1: giây từ lúc gọi; chieu: chiều xoáy (±1, cùng dấu với góc xoắn của vệt hút)
        void PhapXoay(Func<float, Vector2> tam, Func<float, float> rt, float t0, float t1, float chieu)
        {
            if (t1 - t0 < 0.1f) return;
            var pc = Pal[Th.pal];
            At(t0, () =>
            {
                float life = t1 - t0;
                for (int j = 0; j < 2; j++)
                {
                    int jj = j;
                    float a0 = U(0, 360) + 180 * jj;
                    var p = new P { pos = tam(T), life = life, group = jj == 0 ? Back : Front };
                    p.upd = (q, dt, s) =>
                    {
                        q.pos = tam(s.T);
                        q.vel = Vector2.zero;
                    };
                    p.draw = (q, k, buf) =>
                    {
                        float R = rt(T) * (1.75f - 0.45f * k) * (jj == 0 ? 1.08f : 1);
                        float a = 0.75f * Mathf.Min(1, q.age / 0.2f) * Mathf.Clamp01((q.life - q.age) / 0.1f);
                        // góc xoắn của vệt hút tăng theo chieu trên toạ độ sân (y xuống) = quay thuận kim khi chieu > 0 = góc UI giảm
                        float ang = a0 - chieu * (200 * q.age + 450 * q.age * q.age / q.life);
                        Put(buf, q.group, 19 + 0.2f * jj, S(jj == 0 ? "arc_9" : "arc_0"), jj == 0 ? pc[2] : pc[1], q.pos, 2.27f * R, 1, ang, a);
                    };
                    Add(p);
                }
            });
        }

        // CẦU LỬA CHIÊU CUỐI. lead: giây từ đầu clip skill tới khung trúng (`trung`). Trả giây tới lúc cầu chạm đối thủ.
        // non: dạng 1 (Viêm Đồng): cầu nhỏ hơn, tụ thưa hơn, vụ nổ nhẹ hơn
        public float NCauPhap(Vector2 casterFeet, float casterH, Vector2 foeFeet, Vector2 foeBody, float tH, float lead, bool non = false)
        {
            var tamP = non ? PhapPNon : PhapP;
            float r0 = non ? PhapR0Non : PhapR0;
            float kR = non ? 0.8f : 1f;                                    // mật độ, cỡ đồ quanh cầu theo dạng
            float L = Mathf.Max(0.8f, lead);
            float dir = foeFeet.x >= casterFeet.x ? 1 : -1;
            float t00 = L - PhapNo, goc = T;                              // t00: giờ (tính từ lúc gọi) của giây 0 clip
            Vector2 Rig(Vector2 p) => casterFeet + new Vector2(dir * p.x, -p.y) * casterH;
            Vector2 Tam(float tc) => Rig(PhapTam(tamP, tc));
            float Rt(float tc) => r0 * casterH * PhapNoi(PhapS, tc);
            float tTach = Mathf.Max(0.02f, t00 + PhapTach);
            float tHut = Mathf.Max(0.02f, t00 + PhapHut), tDay = Mathf.Max(tHut + 0.2f, t00 + PhapDay);
            float tBan = Mathf.Max(tDay + 0.05f, t00 + PhapBanCau);
            float bay = Mathf.Max(0.12f, L - tBan);
            float R = Rt(PhapBanCau);                                     // bán kính cầu lúc rời chỗ (cầu của rig biến mất ở mốc này)
            Vector2 TamT(float t) => Tam(t - goc - t00);                  // theo giờ sân tuyệt đối
            float RtT(float t) => Rt(t - goc - t00);
            var pc = Pal[Th.pal];
            float chieu = -dir;

            // ---- cầu rời trượng, bay lên (0,66 → 1,05): tàn lửa và lưỡi lửa nhỏ tuột lại sau cầu
            Every(tTach, tHut, 16 * kR, x =>
            {
                var c = TamT(T);
                float r = RtT(T);
                if (U(0, 1) < 0.5f) HoaTan(c + U2(-0.5f, 0.5f) * r, new Vector2(U(-40, 40), U(20, 70)), U(0.5f, 0.8f), 2);
                else
                    HoaLuoi(Flame(c + U2(-0.6f, 0.6f) * r, new Vector2(U(-30, 30), U(10, 50)), U(0.18f, 0.26f), 0.25f * r, 0.45f * r, "tron", Th.pal, Front, 3, -160,
                        1.5f, 0, 0), 1, 0.4f, 0);
            });

            // ---- TỤ (tHut → tBan). Nhịp đập nhanh dần 0,32 → 0,1 s tới lúc đầy; mỗi nhịp một vòng sóng nở từ vành cầu, nhịp sau chớp + rung
            var nhip = new List<float>();
            float tb = tHut + 0.1f, gap = 0.32f;
            while (tb < tDay - 0.04f)
            {
                float g = Mathf.Clamp01((tb - tHut) / Mathf.Max(0.2f, tDay - tHut));
                float tt = tb;
                nhip.Add(goc + tt);
                At(tt, () =>
                {
                    var c = TamT(T);
                    float r = RtT(T);
                    NhamVong(TamT, 1.05f * r, (1.9f + 0.4f * g) * r, 0.28f, Th.ring2, 1, 0, Front, 0.65f);
                    for (int j = 0; j < 3; j++)
                    {
                        float a = 6.283f * (j + U(0, 0.7f)) / 3;
                        var o = new Vector2(Mathf.Cos(a), Mathf.Sin(a));
                        Spark(c + o * r, o, U(200, 320), 0, 6, 120);
                    }
                    if (g > 0.4f)
                    {
                        HoaChop(c, (1.0f + 0.6f * g) * r, 0.06f);
                        Shake?.Invoke(0.06f + 0.14f * g);
                    }
                });
                gap = Mathf.Lerp(0.32f, 0.1f, g);
                tb += gap;
            }
            // lõi cầu lửa đè cầu rig (chưa nhập khung thì để cầu của rig, chỉ vẽ phần hút như bản cũ)
            bool loi = HasFb("cau_lua");
            if (loi) At(tHut, () => PhapLoi(TamT, RtT, goc + tBan, goc + tDay, nhip, chieu));
            // TAY XOÁY LỬA: dải lửa liền cuộn xoắn ốc vào lõi (sau tướng), quay nhanh dần; vệt hút và lưỡi lửa sinh ở đầu ngoài các dải, bay dọc theo
            // dải vào lõi (góc cuộn cùng chiều, cùng độ cuộn) nên không còn hạt lẻ "lơ thơ" quanh cầu
            int nTay = non ? 2 : 3;
            float phi0 = U(0, 6.283f), rMax = 0.78f * casterH, songTay = tBan - tHut;
            PhapTayXoan(TamT, RtT, tHut, tBan, chieu, nTay, kR, rMax, phi0);
            Vector2 DauTay(float t, out float a)
            {
                int j = rng.Next(nTay);
                a = PhapTayGoc(phi0, j, nTay, chieu, t - goc - tHut, songTay) + U(-0.22f, 0.22f);
                float r = RtT(t), rho = Mathf.Max(0.9f * r + 20, Mathf.Min(3.0f * r + 24 * kR, rMax)) * U(0.85f, 1.02f);
                return TamT(t) + new Vector2(Mathf.Cos(a), 0.85f * Mathf.Sin(a)) * rho;
            }
            Every(tHut + 0.08f, tBan - 0.05f, x => (12 + 30 * x * x) * kR, x =>
            {
                var tu = DauTay(T, out float a);
                var q = HoaHut(TamT, RtT, tu, U(0.3f, 0.38f), U(0, 1) < 0.5f ? pc[2] : pc[1], chieu, goc + tBan + 0.02f, Mathf.Sin(a) < 0 ? Back : Front);
                q.tip = chieu * 2.5f; // cuộn như dải
            });
            // LƯỠI LỬA bị hút dọc dải
            Every(tHut + 0.12f, tBan - 0.06f, x => (4 + 10 * x) * kR, x =>
            {
                var tu = DauTay(T, out float a);
                var q = PhapLuaHut(TamT, RtT, tu, U(0.36f, 0.44f), chieu, goc + tBan + 0.02f, Mathf.Sin(a) < 0 ? Back : Front, U(11, 15) * kR);
                q.hgt = chieu * 2.5f;
            });
            // tàn lửa xoắn vào: dọc dải xoáy và từ đất dưới chân bốc lên
            Every(tHut, tBan - 0.05f, x => (6 + 6 * x) * kR, x =>
            {
                var tu = U(0, 1) < 0.4f ? casterFeet + new Vector2(U(-0.6f, 0.6f) * casterH, U(-6, 2)) : DauTay(T, out _);
                var q = HoaTanXoan(TamT, RtT, tu, U(0.36f, 0.48f), chieu, goc + tBan + 0.02f);
                q.tip = chieu * 2.5f;
            });
            // hai cung xoáy quay nhanh dần quanh cầu
            PhapXoay(TamT, RtT, tHut + 0.08f, tBan, chieu);
            // ba vòng co về tâm (vòng ngoài bằng đầu ngoài dải xoáy)
            foreach (float f in new[] { 0.35f, 0.62f, 0.85f })
                At(tHut + (tDay - tHut) * f, () =>
                {
                    float r = RtT(T);
                    HoaVongCo(TamT, Mathf.Min(r * 2.7f + 18, rMax), r * 1.05f, 0.22f, Th.ring2);
                });
            // lưỡi lửa liếm lên từ nửa trên thân cầu (thưa: thân cầu đã là lõi cuộn)
            Every(tHut + 0.1f, tBan, x => (4 + 6 * x) * kR, x =>
            {
                float tc = T - goc - t00, r = Rt(tc), a = U(3.4f, 6.0f); // nửa trên (y sân âm)
                var o = new Vector2(Mathf.Cos(a), Mathf.Sin(a));
                HoaLuoi(Flame(Tam(tc) + o * r * 0.8f, o * U(40, 110) + new Vector2(0, -U(60, 140)), U(0.24f, 0.34f), r * 0.3f, r * U(0.42f, 0.56f), "tron",
                    Th.pal, Front, 3, -160, 1.6f, 0, 0), 1, 0.5f, 0);
            });

            // cầu đầy: vòng co sát cầu, vòng sóng nở, chớp, toé tia; giữ tới lúc bắn thì cụm tàn lửa lách tách
            At(tDay, () =>
            {
                Shake?.Invoke(0.2f);
                var c = Tam(PhapDay);
                float r = Rt(PhapDay);
                HoaVongCo(TamT, r * 2.1f, r * 1.05f, 0.2f, Th.ring2);
                NhamVong(TamT, 1.1f * r, 2.6f * r, 0.32f, pc[3], 1, 0, Front, 0.7f);
                HoaChop(c, 1.4f * r, 0.07f);
                for (int j = 0; j < 8; j++)
                {
                    float a = 6.28f * (j + U(0, 0.7f)) / 8;
                    var o = new Vector2(Mathf.Cos(a), Mathf.Sin(a));
                    Spark(c + o * r, o, U(240, 400), 0, 6, 120);
                }
            });
            Every(tDay, tBan, 9, x =>
            {
                float tc = T - goc - t00, a = U(0, 6.28f);
                var o = new Vector2(Mathf.Cos(a), Mathf.Sin(a));
                HoaTan(Tam(tc) + o * Rt(tc) * 1.1f, new Vector2(o.x, o.y - 0.6f) * U(50, 130), U(0.3f, 0.5f), 3);
            });
            // lấy đà: vòng co sát vào lõi ngay trước lúc bắn; lúc bắn chớp to che chỗ cầu rig / lõi đổi sang cầu bay
            At(Mathf.Max(tDay, tBan - 0.16f), () =>
            {
                float r = RtT(T);
                HoaVongCo(TamT, r * 2.6f, r * 1.0f, 0.14f, Th.ring);
            });

            // bắn: quả cầu hạt nhận chỗ của cầu rig, lấy đà rồi lao thẳng vào đối thủ; đuôi lưỡi lửa, khói, tia
            var from = Tam(PhapBanCau);
            var tgt = foeBody + new Vector2(-dir * 0.06f * tH, 0);
            var d0 = Unit(tgt - from);
            Vector2 Bay(float t)
            {
                float x = Mathf.Clamp01((t - goc - tBan) / bay);
                return from + (tgt - from) * (x * (0.35f + 0.65f * x));
            }
            float Rb(float t) => R * (1 - 0.22f * Mathf.Clamp01((t - goc - tBan) / bay)); // co nhẹ lúc lao (nhìn như bị nén)
            At(tBan, () =>
            {
                Shake?.Invoke(0.3f);
                HoaChop(from, 2.4f * R, 0.08f);
                for (int j = 0; j < 8; j++) Spark(from, -d0 + U2(-0.8f, 0.8f), U(240, 440), 0, 6);
                // khối cầu lửa nhận chỗ, nhận cỡ của cầu rig vừa biến mất; khung vẽ sẵn: cầu lửa "cau_lua" (đuôi: vệt "duoi_lua") thay khối nhiều múi
                if (HoaFbCau(Bay, Rb, bay + 0.01f, Front, true, 0, KhoiCo(R, tH)) == null) HoaCau(Bay, Rb, bay + 0.01f);
            });
            if (!HasFb("cau_lua")) // chưa nhập khung: chuỗi lưỡi lửa đuôi như bản cũ
                Every(tBan, L, 60, x =>
                {
                    var q = Flame(Bay(T) - d0 * R * 0.3f + U2(-0.5f, 0.5f) * R, -d0 * U(80, 180) + new Vector2(-d0.y, d0.x) * U(-110, 110) + new Vector2(0, -20),
                        U(0.22f, 0.34f), R * 0.7f, R * 0.7f, "tron", Th.pal, Front, 3, -140, 1.4f, 0, 0);
                    HoaLuoi(q, 1, 0.2f, 0);
                    q.sizeFn = (z, k) => z.r1 * Mathf.Pow(1 - k, 1.1f);
                });
            HoaDuoiKhoi(t => Bay(t) - d0 * R, tBan + 0.03f, L, 13, 17);
            Every(tBan, L, 18, x => Spark(Bay(T), -d0 + U2(-0.6f, 0.6f), U(180, 320), 0, 6));

            // chạm: nổ lớn, khựng, chớp màn (dạng 2), hai vụ nổ phụ, lửa cháy quanh chân + lửa bám thân, khói cụm và tro
            At(L, () =>
            {
                NuocPulse?.Invoke(1f);
                Khung?.Invoke(non ? 0.04f : 0.06f);
                if (!non) FlashScreen?.Invoke(new Color(1f, 0.86f, 0.6f, 0.28f));
                HoaCauNo(tgt, foeFeet, tH, dir, non ? 1.2f : 1.6f);
                foreach (var (ox, hk, g) in new[] { (-0.36f, 0.58f, Back), (0.38f, 0.52f, Back), (-0.66f, 0.42f, Front) })
                    NhamLuaDat(foeFeet + new Vector2(ox * dir * tH, U(-3, 3)), hk * tH * kR, U(0.85f, 1.1f), g);
                HoaLuaBam(foeBody + new Vector2(-dir * 0.22f * tH, 0.18f * tH), 0.11f * tH * kR, 1.0f);
            });
            At(L + 0.12f, () =>
            {
                Shake?.Invoke(0.3f);
                HoaNo(tgt + new Vector2(dir * U(4, 22), U(-30, 6)), non ? 0.55f : 0.8f, tH, null, Front, dir); // khung vẽ sẵn: lật theo hướng cầu lao
            });
            if (!non) At(L + 0.24f, () => HoaNo(tgt + new Vector2(-dir * U(4, 20), U(-12, 14)), 0.55f, tH, null, Front, -dir));
            At(L + 0.36f, () =>
            {
                for (int i = 0; i < 3; i++)
                    HoaKhoi(foeBody + new Vector2(U(-0.3f, 0.3f) * tH, -U(0.15f, 0.5f) * tH), U(0.14f, 0.18f) * tH, Back, null, 0, true, 0.5f);
                for (int i = 0; i < 4; i++) Ash(foeBody + U2(-30, 30));
            });
            return L;
        }
    }
}

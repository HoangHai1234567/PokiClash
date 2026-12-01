// Bộ HỎA CUNG (suất kim_su, quỷ lửa bắn cung; rig ArtGen/Spine/cung_lua_rig.py: dạng 1 cung_lua_1 = kim_su_1, dạng 2 cung_lua_2 = kim_su_2;
// ghi chú ArtGen/Spine/inbox/cung_lua_ghichu.md mục 8).
// Người dùng 2026-12-01 (màn thử chiêu): "đánh thường, chiêu mana và chiêu cuối đều không ổn. Mũi tên bay quá chậm và quá tĩnh, khi đâm vào
// địch thì đứng im rồi biến mất, thêm trail lửa cho mũi tên và hiệu ứng nổ. Chiêu cuối mũi tên lửa chưa đủ cháy, chưa đủ epic... bắn hướng một
// chỗ nhưng tên bay lại chếch chéo, sửa bằng animation".
// → Mũi tên KHÔNG còn là mảnh rig bay (fly_* / far, trước đây trượt thẳng 0,17 s rồi đứng ở đích tới lúc tắt): rig ẩn mũi tên trên dây đúng
//   khung buông, lớp này sinh lại ĐÚNG ẢNH mũi tên của rig (Forms/<dạng>/<dạng>_tt_ten*.png, ArtGen/Spine/cung_lua_tt.py) ở đúng chỗ đó (đọc
//   xương rig ở tư thế vừa vẽ qua XuongTuong; ô xem tướng không đọc được thì dựng lại từ bảng số đo) và lái trọn đường bay: thẳng, rất nhanh
//   (0,1 s), áo lửa xoắn (khung "kim_lua") + vệt "duoi_lua" + bóng nhoè + tàn rơi; tới nơi GĂM vào mặt trước thân (rung tắt dần), nổ lửa
//   ("trung_lua"), rồi cháy sém, tan thành tàn và tro (không đứng im rồi tắt phụt). Hướng cung do game xoay thân trên + cung về phía đối thủ
//   thật (AolaActor.NgamAtomik), nên mũi tên rời cung theo đúng hướng cung chĩa.
// Đi đường "n_" (StageView.AtkFx / PreFx → PlayNuoc): phát từ đầu clip, lead = giờ trúng của clip (= buông + giờ bay, khai trong rig).
//  - n_cung_ban (đòn thường): một mũi tên, nổ nhỏ, lửa bám chỗ găm.
//  - n_cung_tam1 / n_cung_tam (chiêu mana): ba mũi tên xoè buông cùng lúc, găm so le ba nhịp (giữa, trên, dưới), mũi giữa nổ to + vòng cung.
//  - n_cung_hoa1 / n_cung_hoa (chiêu cuối "Hỏa Tiễn Phá Không"): ba mũi tên nhanh → bật nhảy, bụi → TỤ LỬA vào mũi tên lửa trên dây (vệt lửa
//    xoắn hút vào, tàn xoắn, vòng nhiệt co, lưỡi lửa liếm dọc thân tên, vòng lửa loang dưới đất) → buông: chớp màn, rung, vòng sóng ở cung →
//    mũi tên lửa lớn cuộn lửa xoắn, kéo vệt lửa dày (đoạn "tia_lua_doan" đọng lại rồi đứt) + khói → XUYÊN thân: lửa phụt qua lưng, nổ lớn nhiều
//    lớp (nổ "no", cột lửa, hai vòng sóng, chuỗi ba nổ phụ, đá văng, khói cụm, lửa bám). Dạng 1 nhẹ hơn (ít lớp, nhỏ hơn).
// Giờ theo clip của rig (cả hai dạng cùng clip); tiếng: SkillSfx ("ban", "no", "tu", "ban_to", "no_lon" qua Nhip).
using System;
using System.Collections.Generic;
using UnityEngine;

namespace PokiClash
{
    public sealed partial class HatLua
    {
        // ---- mốc clip (giây, cung_lua_rig.py) ----
        // mũi tên thường bay 0,12 s (rig: trúng = buông + BAY_TEN). Giờ trúng game đọc đã làm tròn theo 1/25 s (AolaActor.HitFrame), nên rig chọn
        // buông 0,4 / 1,0 và trúng 0,52 / 1,12 cho buông = lead − CungBay trùng đúng khung rig ẩn mũi tên trên dây
        const float CungBay = 0.12f;
        const float CungBayLua = 4 / 30f;                                      // mũi tên lửa bay 0,133 s (BAY_LUA; buông 62/30, trúng 2,2 = 55/25)
        static readonly float[] CungSkBan = { 9 / 30f, 17 / 30f, 25 / 30f };   // chiêu cuối: ba phát nhanh
        const float CungSkNhay = 1.12f, CungSkTu = 1.36f, CungSkBanTo = 62 / 30f;  // bật nhảy, bắt đầu tụ lửa, buông mũi tên lửa
        const float CungSkTrung = CungSkBanTo + CungBayLua;                        // = 2,2: giờ trúng của clip skill
        const float CungDoc = 0.02f;                                           // đọc mũi tên trên dây chừng này trước lúc buông (dây còn căng; rig giữ dây căng tới sát lúc buông)

        // ---- mốc trên rig (pixel rig) ----
        // trong hệ xương mũi tên đang kéo (bone38): đuôi tì dây, mũi; mũi của hai mũi tên xoè (chiêu mana, ±9° quanh đuôi)
        static readonly Vector2 CungDuoi = new Vector2(-8.84f, -4.23f), CungMui = new Vector2(181.13f, 1.22f);
        static readonly Vector2 CungXoeA = new Vector2(178.06f, 35.64f), CungXoeB = new Vector2(179.53f, -33.34f);
        const float CungLuaDai = 319.82f;                                      // mũi tên lửa (xương ten_3): đuôi tì dây (0, 0) → mũi (dài, 0)
        // dáng mốc lúc buông (phần chiều cao KHAI của dạng, x về phía trước, y lên): đuôi, mũi, eo. Chỉ dùng khi không đọc được xương (ô xem tướng)
        static readonly Vector2[] CungMoc2 =
        {
            new Vector2(-0.4168f, 0.3809f), new Vector2(0.4163f, 0.5467f), new Vector2(-0.1915f, 0.2976f),   // đòn thường
            new Vector2(-0.4153f, 0.382f), new Vector2(0.4181f, 0.5463f), new Vector2(-0.1763f, 0.2974f),    // chiêu mana
            new Vector2(-0.4134f, 0.3836f), new Vector2(0.4205f, 0.5458f), new Vector2(-0.1914f, 0.2976f),   // chiêu cuối, ba phát nhanh
            new Vector2(-0.4168f, 1.0161f), new Vector2(0.7858f, 1.2555f), new Vector2(-0.1915f, 0.9329f),   // chiêu cuối, mũi tên lửa (trên không)
        };
        static readonly Vector2[] CungMoc1 =
        {
            new Vector2(-0.3863f, 0.353f), new Vector2(0.3859f, 0.5067f), new Vector2(-0.1775f, 0.2758f),
            new Vector2(-0.3849f, 0.3541f), new Vector2(0.3875f, 0.5063f), new Vector2(-0.1634f, 0.2756f),
            new Vector2(-0.3831f, 0.3555f), new Vector2(0.3897f, 0.5059f), new Vector2(-0.1773f, 0.2758f),
            new Vector2(-0.3863f, 0.9871f), new Vector2(0.7282f, 1.209f), new Vector2(-0.1775f, 0.91f),
        };
        // ảnh mũi tên lửa: chỗ tì dây ở 21,06 % bề ngang tính từ trái (mũi ở mép phải); tỉ lệ ảnh mũi tên thường / lửa khi chưa nạp được ảnh
        const float CungLuaNock = 0.2106f, CungTenAsp = 292f / 87f, CungLuaAsp = 717f / 210f;
        static readonly Color CungNhoe = C(255, 186, 110), CungSem = C(64, 40, 32);

        // ảnh mảnh rig (AolaImport nhập "<dạng>_tt_<tên>.png" thành sprite; tướng trong gói tải sau: ContentPacks), nạp một lần
        static readonly Dictionary<string, Sprite> cungAnh = new Dictionary<string, Sprite>();

        static Sprite CungSprite(int dang, string ten)
        {
            for (int i = 0; i < 2; i++)
            {
                string ma = "kim_su_" + (i == 0 ? dang : 3 - dang), key = ma + "_tt_" + ten;
                if (cungAnh.TryGetValue(key, out var s) && s) return s;
                s = PokiClash.Game.ContentPacks.Get<Sprite>(key);
                if (!s) s = Resources.Load<Sprite>(ma + "/" + key);
                if (s)
                {
                    cungAnh[key] = s;
                    return s;
                }
            }
            return null;
        }

        static Vector2 CungXoay(Vector2 p, Vector2 tam, float deg)
        {
            float r = deg * Mathf.Deg2Rad, c = Mathf.Cos(r), s = Mathf.Sin(r);
            var v = p - tam;
            return new Vector2(tam.x + c * v.x - s * v.y, tam.y + s * v.x + c * v.y);
        }

        // đuôi, mũi của mũi tên trên dây (toạ độ sân). Sân: đọc xương rig ở tư thế vừa vẽ (đã gồm phần ngắm của game). Ô xem tướng (không đọc được):
        // dáng mốc của bảng xoay quanh eo cho trục đi qua đích. moc: bảng của dạng, i: dòng (0 đòn thường, 1 mana, 2 ba phát nhanh, 3 mũi tên lửa)
        void CungTrenDay(Func<string, Vector2, Vector2?> xuong, string bone, Vector2 dLoc, Vector2 mLoc, Vector2[] moc, int i, Vector2 feet, float casterH,
            float dir, Vector2 dich, out Vector2 duoi, out Vector2 mui)
        {
            var d = xuong?.Invoke(bone, dLoc);
            var m = xuong?.Invoke(bone, mLoc);
            if (d.HasValue && m.HasValue && (m.Value - d.Value).sqrMagnitude > 4)
            {
                duoi = d.Value;
                mui = m.Value;
                return;
            }
            Vector2 S(Vector2 p) => feet + new Vector2(dir * p.x, -p.y) * casterH;
            var A = S(moc[3 * i]);
            var B = S(moc[3 * i + 1]);
            var E = S(moc[3 * i + 2]);
            float th = PokiClash.Game.AolaActor.NgamGoc(A, B, E, E, dich, 1);
            duoi = CungXoay(A, E, th);
            mui = CungXoay(B, E, th);
            if (bone == "bone38" && mLoc != CungMui) // mũi tên xoè: xoay trục giữa quanh đuôi như rig (±9°, lên / xuống trên màn)
                mui = CungXoay(mui, duoi, (mLoc.y > 0 ? 9 : -9) * (dir > 0 ? -1 : 1));
        }

        // vẽ ảnh mũi tên: thường (rong = đuôi → mũi) hoặc lửa (rong = tì dây → mũi, ảnh còn đuôi lửa sau chỗ tì dây); chưa có ảnh: kim lửa vẽ sẵn
        void CungVeTen(List<Item> buf, Sprite sp, bool lua, Vector2 mui, Vector2 d, float rong, int g, float layer, Color col, float a, float day = 1)
        {
            FbHuong(d, out float ang, out bool flip);
            if (sp)
            {
                float asp = sp.rect.width / Mathf.Max(1, sp.rect.height);
                float w = lua ? rong / (1 - CungLuaNock) : rong;
                var c = mui - d * (lua ? w * 0.5f : rong * 0.5f);
                Put(buf, g, layer, sp, col, c, w / asp * day, asp / day, ang, a, 0, flip);
                return;
            }
            var art = FbArt("kim_lua");
            if (art == null) return;
            var kd = Fbs["kim_lua"];
            float wk = rong * 1.25f; // khung kim lửa: mũi ở mép phải, neo 69 % bề ngang → neo lùi 0,309 bề ngang sau mũi
            DrawFb(buf, art, kd, T * kd.fps, mui - d * (0.309f * wk), wk / kd.aspect * day, g, layer, ang, flip, col, a);
        }

        // MỘT MŨI TÊN BAY. duoi0, mui0: chỗ trên dây lúc buông (sân); dich: chỗ MŨI cắm (mặt trước thân); bay: giây bay; lua: mũi tên lửa của chiêu
        // cuối; manh: cỡ áo lửa, vệt; trung(mũi, hướng): lúc cắm. Mũi tên giữ ĐÚNG hướng cung lúc rời dây rồi quay dần theo đường bay trong 30 %
        // quãng đầu, dài lúc kéo căng (ảnh rig bị kéo giãn) co về dài thật trong 25 % đầu (đọc như bị vút đi); tới nơi găm, rung tắt dần, cháy
        // sém rồi tan thành tàn, tro (mũi tên lửa: bùng lửa rồi tan)
        void CungTen(Sprite sp, bool lua, Vector2 duoi0, Vector2 mui0, Vector2 dich, float bay, float manh, Action<Vector2, Vector2> trung)
        {
            var d0 = Unit(mui0 - duoi0);
            var df = Unit(dich - mui0);
            if (Vector2.Dot(d0, df) < 0.2f) d0 = df; // đọc xương hỏng (cung chưa giương): theo đường bay
            float L0 = (mui0 - duoi0).magnitude, L1 = lua ? L0 * 0.85f : L0 / 1.2f;
            float gam = lua ? 0.45f : 0.36f; // giây găm + tan sau lúc cắm
            var p = new P { pos = mui0, life = bay + gam, group = Front, seed = rng.Next(1000) };
            Vector2 Huong(float k) => Unit(Vector2.Lerp(d0, df, SmoothStep(0, 1, k / 0.3f)));
            float Dai(float k) => Mathf.Lerp(L0, L1, SmoothStep(0, 1, k / 0.25f));
            bool cam = false;
            p.upd = (q, dt, s) =>
            {
                float k = Mathf.Clamp01(q.age / bay);
                q.pos = Vector2.LerpUnclamped(mui0, dich, k);
                q.vel = Vector2.zero;
                if (!cam && q.age >= bay)
                {
                    cam = true;
                    trung?.Invoke(dich, df);
                    // tàn lửa, tro rơi từ thân tên lúc tan (mũi tên thường) / lửa bùng dọc thân (mũi tên lửa)
                    At(gam * (lua ? 0.55f : 0.72f), () =>
                    {
                        float Lk = Dai(1);
                        for (int i = 0; i < (lua ? 8 : 5); i++)
                        {
                            var at = dich - df * Lk * U(0.1f, 0.95f);
                            Ember(at + U2(-4, 4), new Vector2(U(-50, 50), U(-80, 30)), U(0.5f, 0.9f), U(4, 7));
                            if (i < 3) Ash(at, new Vector2(U(-40, 40), U(-30, 40)), Front, true);
                        }
                        if (lua) HoaFbLua(dich - df * Lk * 0.45f, 0.42f * Lk, 0.45f, Front, 24, 0.06f, 0.6f, 1.3f);
                        else HoaKhoi(dich - df * Lk * 0.5f + new Vector2(0, -6), 0.16f * Lk, Back, new Vector2(U(-10, 10), -U(30, 50)), 0.8f, false);
                    });
                }
                // lưỡi lửa nhỏ liếm bám đầu mũi lúc bay (mũi tên lửa: dọc cả thân), ngả về sau
                if (!cam && (float)q.rng.NextDouble() < (lua ? 0.9f : 0.5f) * Mathf.Clamp01(dt * 120))
                {
                    var hd = Huong(k);
                    var nr = new Vector2(-hd.y, hd.x);
                    var at = q.pos - hd * Dai(k) * (lua ? U(0.05f, 0.8f) : U(0.02f, 0.25f)) + nr * U(-0.06f, 0.06f) * Dai(k);
                    HoaLuoi(Flame(at, -hd * U(160, 300) + new Vector2(0, -U(40, 90)), U(0.14f, 0.22f), 4 * manh, U(9, 13) * manh * (lua ? 1.5f : 1), "tron",
                        Th.pal, Front, 4, -260, 1.7f, 0, 0), -1, 0.4f, 0);
                }
            };
            p.draw = (q, k, buf) =>
            {
                float t = q.age;
                if (t < bay) // bay: bóng nhoè hai lớp phía sau + áo lửa xoắn ôm thân + ảnh mũi tên
                {
                    float kk = t / bay;
                    var hd = Huong(kk);
                    float Lk = Dai(kk);
                    for (int i = 2; i >= 1; i--)
                        CungVeTen(buf, sp, lua, q.pos - hd * Lk * 0.3f * i, hd, Lk, q.group, 45.4f + 0.1f * (2 - i), CungNhoe, (i == 1 ? 0.42f : 0.2f) * Mathf.Min(1, t / 0.02f));
                    var art = FbArt("kim_lua");
                    if (art != null)
                    {
                        var kd = Fbs["kim_lua"];
                        FbHuong(hd, out float ang, out bool flip);
                        // khung kim lửa mũi ở mép phải (neo 69 % bề ngang): mép phải đặt sát sau đầu mũi tên, thân lửa kéo dài ~1,5 lần mũi tên ra sau
                        // (mũi tên lửa vốn đã dài, ảnh có đuôi lửa: áo lửa mảnh hơn, bắt đầu từ giữa thân)
                        // đuôi áo lửa không lùi quá chỗ đuôi tên lúc buông (vừa rời dây: lửa không trùm lên người bắn, dài dần theo quãng đã bay)
                        float h = (lua ? 0.26f : 0.3f) * Lk * manh, w = h * kd.aspect, lui = (lua ? 0.25f : 0.1f) * Lk;
                        float wv = Mathf.Clamp((q.pos - duoi0).magnitude - lui, 0.35f * Lk, w);
                        var neo = q.pos - hd * (lui + 0.309f * wv);
                        DrawFb(buf, art, kd, (q.seed + t * kd.fps * 1.6f), neo, h, q.group, 45.8f, ang, flip, Color.white, Mathf.Min(1, t / 0.015f), wv / w);
                        if (lua) // mũi tên lửa: lớp lửa xoắn thứ hai lệch pha, lật dọc (xoắn đôi)
                            DrawFb(buf, art, kd, (q.seed + 6 + t * kd.fps * 1.6f), neo - hd * 0.12f * Lk, h * 0.85f, q.group, 45.9f, ang + (flip ? -180 : 180),
                                !flip, C(255, 230, 190), 0.85f, wv / w);
                    }
                    CungVeTen(buf, sp, lua, q.pos, hd, Lk, q.group, 47, Color.white, 1, lua ? 1.12f : 1);
                    return;
                }
                // găm: mũi ở chỗ cắm, thân lún vào 8 %, rung quanh mũi tắt dần; sém dần rồi mờ (thường) / bùng sáng rồi mờ (lửa)
                float u = t - bay;
                float L = Dai(1) * (1 - 0.08f * EaseOut(u / 0.05f));
                float lac = (lua ? 6 : 9) * Mathf.Exp(-u / 0.07f) * Mathf.Sin(u * 58);
                var dd = HoaXoay(df, lac * Mathf.Deg2Rad);
                float sem = SmoothStep(0.1f, 0.26f, u) * (lua ? 0.5f : 1);
                float a = 1 - SmoothStep(gam * 0.62f, gam, u);
                var col = Color.Lerp(Color.white, lua ? C(255, 214, 150) : CungSem, sem);
                CungVeTen(buf, sp, lua, dich, dd, L, q.group, 47, col, a, lua ? 1.12f : 1);
            };
            Add(p);
            // vệt lửa đuôi (cụm lửa đậm nguội thành khói, sau tướng) thả theo quãng đường: đuôi liền dù tên bay rất nhanh
            DuoiLua(() => p.pos - Huong(Mathf.Clamp01(p.age / bay)) * Dai(Mathf.Clamp01(p.age / bay)) * 0.55f, () => !p.dead && p.age < bay,
                (lua ? 0.12f : 0.075f) * L1 * manh + 6, Back, 26, lua ? 1.25f : 1.6f, lua ? 0.5f : 0.95f);
            // tàn lửa rơi dọc đường bay
            Every(0, bay, lua ? 90 : 45, x =>
            {
                var at = Vector2.Lerp(mui0, dich, x) - Huong(x) * Dai(x) * U(0.2f, 0.9f);
                Ember(at + U2(-5, 5), new Vector2(U(-40, 40), U(-30, 40)), U(0.35f, 0.6f), U(3.5f, 6f));
            });
            if (lua) // khói đuôi xám nâu theo quãng (mũi tên lửa lớn)
                HoaKhoiDuoi(() => p.pos - Huong(Mathf.Clamp01(p.age / bay)) * Dai(1) * 0.9f, () => !p.dead && p.age < bay, null, 0.2f * L1, KhoiSam, 0.75f, 0.45f, 0.7f,
                    Back, 25);
        }

        // lúc buông (đầu mũi tên trên dây): chớp nhỏ, tia văng theo hướng bắn, phụt khói nhẹ ở cung; to: vòng sóng, chớp màn (mũi tên lửa)
        void CungBuong(Vector2 duoi, Vector2 mui, float casterH, float to)
        {
            var d = Unit(mui - duoi);
            HoaChop(mui, (0.16f + 0.2f * to) * casterH, 0.07f + 0.04f * to);
            int n = Mathf.RoundToInt(3 + 5 * to);
            for (int i = 0; i < n; i++)
                Spark(mui + U2(-4, 4), HoaXoay(d, U(-0.5f, 0.5f)), U(300, 520) * (1 + 0.4f * to), U(0.18f, 0.3f), U(5, 8), 200);
            HoaKhoi(Vector2.Lerp(duoi, mui, 0.55f), (0.07f + 0.08f * to) * casterH, Back, -d * U(30, 60) + new Vector2(0, -U(20, 40)), U(0.6f, 0.8f), false);
            if (to > 0.5f)
            {
                Ring(mui - d * 0.1f * casterH, 0.26f, 0.06f * casterH, 0.75f * casterH * to, Th.ring2, 1, Front, 36);
                At(0.04f, () => Ring(mui - d * 0.1f * casterH, 0.3f, 0.04f * casterH, 0.5f * casterH * to, Th.ring, 1, Front, 35));
            }
        }

        // MŨI TÊN THƯỜNG găm: nhịp trúng (chớp trắng, nhún, tiếng), lửa trúng đích lật theo hướng tên, tia văng ngược về phía người bắn, lửa bám
        void CungTrungThuong(Vector2 c, Vector2 d, float tH, Vector2 foeFeet, float sc, bool tieng = true)
        {
            Shake?.Invoke(0.18f + 0.22f * sc);
            HoaTrung?.Invoke(c, Mathf.Clamp01(0.3f + 0.5f * sc));
            if (tieng) Nhip?.Invoke("no", 0.55f + 0.3f * sc, U(0.94f, 1.08f));
            HoaNo(c - d * 0.04f * tH, sc, tH, sc >= 0.7f ? foeFeet : (Vector2?)null, Front, d.x >= 0 ? 1 : -1);
            for (int j = 0; j < 4; j++)
                Spark(c, HoaXoay(-d, U(-1.1f, 1.1f)) + new Vector2(0, -0.3f), U(260, 460), U(0.2f, 0.35f), 6);
            HoaLuaBam(c + new Vector2(0, -3), 8 + 5 * sc, 0.55f + 0.3f * sc);
        }

        // ĐÒN THƯỜNG: một mũi tên (rig buông ở lead − CungBay)
        public float NCungBan(Vector2 casterFeet, float casterH, Vector2 foeFeet, Vector2 foeBody, float tH, float lead)
        {
            float L = Mathf.Max(CungBay + CungDoc + 0.02f, lead), tB = L - CungBay;
            float dir = foeFeet.x >= casterFeet.x ? 1 : -1;
            var xuong = XuongTuong;
            var dich = foeBody + new Vector2(-dir * 0.13f * tH, -0.04f * tH); // mặt trước thân
            Vector2 duoi = default, mui = default;
            At(tB - CungDoc, () => CungTrenDay(xuong, "bone38", CungDuoi, CungMui, CungMoc2, 0, casterFeet, casterH, dir, dich, out duoi, out mui));
            At(tB, () =>
            {
                Nhip?.Invoke("ban", 0.7f, U(0.97f, 1.06f));
                CungBuong(duoi, mui, casterH, 0);
                CungTen(CungSprite(2, "ten"), false, duoi, mui, dich, CungBay, 1, (c, d) => CungTrungThuong(c, d, tH, foeFeet, 0.5f));
            });
            return L;
        }

        // CHIÊU MANA: ba mũi tên xoè buông cùng lúc; mũi giữa găm đúng giờ trúng, hai mũi xoè găm sau 0,04 / 0,08 s (ba nhịp so le)
        public float NCungTam(Vector2 casterFeet, float casterH, Vector2 foeFeet, Vector2 foeBody, float tH, float lead, int dang)
        {
            float L = Mathf.Max(CungBay + CungDoc + 0.02f, lead), tB = L - CungBay;
            float dir = foeFeet.x >= casterFeet.x ? 1 : -1, m = dang == 1 ? 0.8f : 1f;
            var xuong = XuongTuong;
            var moc = dang == 1 ? CungMoc1 : CungMoc2;
            var sp = CungSprite(dang, "ten");
            var dich = new[]
            {
                foeBody + new Vector2(-dir * 0.13f * tH, -0.03f * tH),     // giữa
                foeBody + new Vector2(-dir * 0.1f * tH, -0.2f * tH),       // xoè lên (vai)
                foeBody + new Vector2(-dir * 0.11f * tH, 0.15f * tH),      // xoè xuống (hông)
            };
            var tip = new[] { CungMui, CungXoeA, CungXoeB };
            var duoi = new Vector2[3];
            var mui = new Vector2[3];
            At(tB - CungDoc, () =>
            {
                for (int i = 0; i < 3; i++) CungTrenDay(xuong, "bone38", CungDuoi, tip[i], moc, 1, casterFeet, casterH, dir, dich[i], out duoi[i], out mui[i]);
            });
            At(tB, () =>
            {
                Nhip?.Invoke("ban", 0.8f, U(0.92f, 0.98f));
                CungBuong(duoi[0], mui[0], casterH, 0.3f);
                for (int i = 0; i < 3; i++)
                {
                    int ii = i;
                    float sc = (ii == 0 ? 0.72f : 0.42f) * m;
                    CungTen(sp, false, duoi[ii], mui[ii], dich[ii], CungBay + 0.04f * ii, 1.1f * m, (c, d) =>
                    {
                        CungTrungThuong(c, d, tH, foeFeet, sc);
                        if (ii == 0) HoaCung(foeFeet + new Vector2(0, 2), 0.12f * tH, 0.8f * tH * m, 0.42f, Th.ring);
                        if (ii == 2) At(0.12f, () => HoaKhoi(foeBody + new Vector2(0, -0.22f * tH), 0.14f * tH * m, Back, null, 1f));
                    });
                }
            });
            return L;
        }

        // CHIÊU CUỐI "Hỏa Tiễn Phá Không": dang 1 / 2. Giờ theo clip skill (lead = CungSkTrung khi clip không đổi)
        public float NCungHoa(Vector2 casterFeet, float casterH, Vector2 foeFeet, Vector2 foeBody, float tH, float lead, int dang)
        {
            float L = Mathf.Max(1.2f, lead), o = L - CungSkTrung;
            float dir = foeFeet.x >= casterFeet.x ? 1 : -1, m = dang == 1 ? 0.75f : 1f;
            var xuong = XuongTuong;
            var moc = dang == 1 ? CungMoc1 : CungMoc2;
            var sp = CungSprite(dang, "ten");
            var spLua = CungSprite(dang, "ten_lua");
            var pc = Pal[Th.pal];
            // ---- ba mũi tên nhanh
            for (int i = 0; i < 3; i++)
            {
                int ii = i;
                float tB = Mathf.Max(CungDoc, o + CungSkBan[ii]);
                var dich = foeBody + new Vector2(-dir * 0.12f * tH, (ii - 1) * 0.12f * tH);
                Vector2 du = default, mu = default;
                At(tB - CungDoc, () => CungTrenDay(xuong, "bone38", CungDuoi, CungMui, moc, 2, casterFeet, casterH, dir, dich, out du, out mu));
                At(tB, () =>
                {
                    Nhip?.Invoke("ban", 0.65f, U(1.0f, 1.12f));
                    CungBuong(du, mu, casterH, 0);
                    CungTen(sp, false, du, mu, dich, CungBay, 0.9f, (c, d) => CungTrungThuong(c, d, tH, foeFeet, 0.42f));
                });
            }
            // ---- bật nhảy: bụi, khói dưới chân
            At(o + CungSkNhay, () =>
            {
                HoaCung(casterFeet + new Vector2(0, 2), 0.1f * casterH, 0.55f * casterH, 0.4f, C(214, 196, 170));
                for (int i = 0; i < 3; i++)
                    HoaKhoi(casterFeet + new Vector2((i - 1) * 0.22f * casterH, -4), U(0.09f, 0.12f) * casterH, Back, new Vector2((i - 1) * U(40, 70), -U(30, 60)),
                        U(0.6f, 0.8f), false);
            });
            // ---- TỤ LỬA vào mũi tên lửa trên dây (giữa thân tên đọc từ rig mỗi khung; ô xem tướng: dáng mốc trên không)
            float tTu = o + CungSkTu, tBan = o + CungSkBanTo, het = T + tBan + 0.02f;
            Vector2 MocLua(float f)
            {
                var v = xuong?.Invoke("ten_3", new Vector2(f * CungLuaDai, 0));
                if (v.HasValue) return v.Value;
                CungTrenDay(null, "ten_3", Vector2.zero, Vector2.zero, moc, 3, casterFeet, casterH, dir, foeBody, out var a, out var b);
                return Vector2.Lerp(a, b, f);
            }
            // giữa thân mũi tên lửa theo giờ sân tuyệt đối: đọc xương một lần mỗi bước mô phỏng (mọi hạt hút cùng bước dùng chung), sau lúc buông giữ chỗ cũ
            Vector2 last = MocLua(0.55f);
            float lastT = -1;
            Func<float, Vector2> tam = t =>
            {
                if (t != lastT && t <= het)
                {
                    lastT = t;
                    last = MocLua(0.55f);
                }
                return last;
            };
            Func<float, float> rTam = t => 0.08f * casterH;
            float chieu = U(0, 1) < 0.5f ? 1 : -1;
            At(tTu, () =>
            {
                Nhip?.Invoke("tu", 0.8f, 1f);
                tam(T);
            });
            Every(tTu, tBan - 0.04f, x => (24 + 56 * x * x) * m, x =>
            {
                float a = U(0, 6.28f), rho = U(0.45f, 0.8f) * casterH;
                HoaHut(tam, rTam, tam(T) + new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * rho, U(0.24f, 0.34f), U(0, 1) < 0.5f ? pc[2] : pc[1], chieu, het);
            });
            Every(tTu, tBan - 0.05f, x => 8 + 14 * x, x =>
            {
                float a = U(0, 6.28f), rho = U(0.35f, 0.6f) * casterH;
                HoaTanXoan(tam, rTam, tam(T) + new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * rho, U(0.3f, 0.42f), chieu, het);
            });
            foreach (float f in new[] { 0.18f, 0.42f, 0.62f, 0.82f })
                At(tTu + (tBan - tTu) * f, () => HoaVongCo(tam, 0.62f * casterH, 0.1f * casterH, 0.24f, Th.ring2));
            // lưỡi lửa liếm dọc thân mũi tên lửa, dày dần
            Every(tTu, tBan, x => (14 + 30 * x) * m, x =>
            {
                var at = MocLua(U(0.1f, 0.95f));
                HoaLuoi(Flame(at + U2(-4, 4), new Vector2(U(-30, 30), -U(90, 170)), U(0.2f, 0.3f), 4, U(10, 15) * (0.8f + 0.5f * x), "tron", Th.pal, Front, 3, -240,
                    1.7f, 0, 0), 1, 0.5f, 0);
            });
            // vòng lửa loang dưới đất ngay dưới chỗ nhảy (nhiệt toả xuống)
            for (int i = 0; i < 3; i++)
            {
                float R1 = (0.65f + 0.15f * i) * casterH;
                At(tTu + 0.1f + 0.22f * i, () => HoaCung(casterFeet + new Vector2(0, 2), 0.1f * casterH, R1, 0.45f, Th.ring));
            }
            At(tBan - 0.07f, () => HoaVongCo(tam, 0.4f * casterH, 0.05f * casterH, 0.07f, HoaKem)); // nén lại trước lúc buông
            // ---- BUÔNG mũi tên lửa: XUYÊN thân, mũi lòi ra sau lưng 0,3 thân (phe mình nhảy lên ngang tầm đối thủ, mũi tên lửa dài gần bằng quãng
            // giữa hai tướng: dừng ở mặt trước thân thì chỉ trượt vài chục đơn vị, trông chậm và cụt)
            var thanLua = foeBody + new Vector2(0, -0.02f * tH);
            Vector2 dl = default, ml = default;
            At(tBan - CungDoc, () => CungTrenDay(xuong, "ten_3", Vector2.zero, new Vector2(CungLuaDai, 0), moc, 3, casterFeet, casterH, dir, thanLua, out dl, out ml));
            At(tBan, () =>
            {
                var dichLua = thanLua + Unit(thanLua - ml) * 0.3f * tH;
                Nhip?.Invoke("ban_to", 0.95f, 0.92f);
                Shake?.Invoke(0.45f * m);
                FlashScreen?.Invoke(new Color(1, 0.9f, 0.7f, 0.22f * m));
                CungBuong(dl, ml, casterH, m);
                CungTen(spLua, true, dl, ml, dichLua, CungBayLua, 1.15f * m, (c, d) => CungNoLon(thanLua, c, d, foeFeet, foeBody, tH, m));
                CungVetLua(dl, ml, dichLua, casterH * m);
            });
            return L;
        }

        // VỆT LỬA DÀY sau mũi tên lửa: các đoạn lửa xoắn vẽ sẵn ("tia_lua_doan", lặp) đặt nối nhau dọc đường bay đúng lúc mũi tên đi qua, đọng lại như
        // vệt sao chổi, mảnh dần rồi đứt từ gốc (đoạn gần cung tắt trước), tan trong ~0,35 s; chưa có khung thì chỉ còn vệt "duoi_lua" của CungTen
        void CungVetLua(Vector2 duoi, Vector2 mui, Vector2 dich, float casterH)
        {
            var art = FbArt("tia_lua_doan");
            if (art == null) return;
            var kd = Fbs["tia_lua_doan"];
            var d = Unit(dich - mui);
            float day = 0.2f * casterH, h = day / 0.51f, dai = h * kd.aspect;
            float quang = (dich - duoi).magnitude, buoc = 0.42f * dai;
            int n = Mathf.Clamp(Mathf.CeilToInt(quang / buoc), 2, 9);
            FbHuong(d, out float ang, out bool flip);
            for (int i = 0; i < n; i++)
            {
                float f = (i + 0.5f) / n;
                var c = Vector2.Lerp(duoi, dich - d * 0.3f * dai, f);
                float song = 0.26f + 0.12f * f, ph = U(0, kd.n);
                At(CungBayLua * f, () =>
                {
                    var p = new P { pos = c, life = song, group = Front };
                    p.draw = (q, k, buf) =>
                    {
                        float a = Mathf.Min(1, q.age / 0.03f) * (1 - SmoothStep(0.45f, 1, k));
                        float hh = h * (1.1f - 0.6f * SmoothStep(0.2f, 1, k));
                        DrawFb(buf, art, kd, ph + q.age * kd.fps * 1.5f, q.pos, hh, q.group, 44, ang, flip, Color.white, a);
                    };
                    Add(p);
                });
            }
        }

        // NỔ LỚN lúc mũi tên lửa xuyên thân (c: giữa thân, mui: mũi tên đã lòi sau lưng, d: hướng tên): lửa phụt qua lưng theo hướng tên, nổ "no" +
        // "trung_lua", cột lửa ôm thân, hai vòng sóng, chuỗi ba nổ phụ (dạng 1: hai), đá văng, khói cụm bay lên, lửa bám; mỗi cú một nhịp trúng + tiếng
        void CungNoLon(Vector2 c, Vector2 mui, Vector2 d, Vector2 foeFeet, Vector2 foeBody, float tH, float m)
        {
            float huong = d.x >= 0 ? 1 : -1;
            Shake?.Invoke(0.85f * m);
            FlashScreen?.Invoke(new Color(1, 0.86f, 0.62f, 0.3f * m));
            HoaTrung?.Invoke(c, 1f);
            Nhip?.Invoke("no_lon", 1f, U(0.96f, 1.02f));
            // xuyên: lửa phụt ra sau lưng đối thủ (sau tướng), quạt lưỡi lửa + tia theo hướng tên
            HoaFbTrung(mui + d * 0.05f * tH, 1.05f * tH * m, d, Back, 1.2f);
            for (int i = 0; i < 7; i++)
            {
                var v = HoaXoay(d, U(-0.45f, 0.45f));
                HoaLuoi(Flame(mui + v * 0.04f * tH, v * U(320, 560) * m + new Vector2(0, -U(40, 120)), U(0.26f, 0.38f), 7, U(16, 24) * m, "tron", Th.pal, Back, 4, -200,
                    1.7f, 0, 0), 1, 0.25f, 0.1f);
                Spark(mui + v * 0.02f * tH, v, U(420, 700), U(0.25f, 0.4f), 8);
            }
            // nổ chính trước tướng + vệt cháy, cột lửa ôm thân (sau lưng hai bên + trước chân)
            HoaNo(c, 1.5f * m, tH, foeFeet, Front, huong);
            HoaFbLua(foeFeet + new Vector2(-0.22f * tH, -1), 1.15f * tH * m, 0.75f, Back, 26, 0.1f, 0.5f, 1.2f);
            HoaFbLua(foeFeet + new Vector2(0.24f * tH, -1), 1.0f * tH * m, 0.7f, Back, 26, 0.12f, 0.5f, 1.2f);
            HoaFbLua(foeFeet + new Vector2(U(-0.08f, 0.08f) * tH, 4), 0.42f * tH * m, 0.6f, Front, 26, 0.1f, 0.5f, 1.2f);
            Ring(foeFeet + new Vector2(0, 2), 0.42f, 0.2f * tH, 1.75f * tH * m, Th.ring);
            At(0.09f, () => Ring(foeFeet + new Vector2(0, 2), 0.38f, 0.1f * tH, 1.3f * tH * m, Th.ring2));
            HoaCung(foeFeet + new Vector2(0, 2), 0.15f * tH, 1.1f * tH * m, 0.5f, Th.ring);
            for (int i = 0; i < Mathf.RoundToInt(7 * m); i++)
            {
                float a = (-90 + U(-75, 75)) * Mathf.Deg2Rad;
                Rock(c + U2(-10, 10), new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * U(320, 600), foeFeet.y + U(-14, 22), U(12, 18));
            }
            for (int i = 0; i < 12; i++) Spark(c + U2(-12, 12), new Vector2(U(-1, 1), -U(0.2f, 1)), U(320, 580), 0, 7);
            Extra(c, Mathf.RoundToInt(6 * m), 420);
            // chuỗi nổ phụ quanh thân (so le chỗ, to dần)
            int nPhu = m < 0.9f ? 2 : 3;
            for (int i = 0; i < nPhu; i++)
            {
                int ii = i;
                At(0.12f + 0.1f * ii, () =>
                {
                    var at = foeBody + new Vector2(U(-0.24f, 0.24f) * tH, U(-0.3f, 0.12f) * tH);
                    Shake?.Invoke(0.25f * m);
                    HoaTrung?.Invoke(at, 0.4f);
                    Nhip?.Invoke("no", 0.6f, U(0.9f, 1.05f));
                    HoaNo(at, (0.5f + 0.1f * ii) * m, tH, null, Front, U(0, 1) < 0.5f ? -1 : 1);
                });
            }
            // khói cụm bay lên quanh chỗ nổ (sau tướng), tro
            At(0.3f, () =>
            {
                for (int i = 0; i < 5; i++)
                {
                    float a = i / 5f * 6.28f + U(-0.4f, 0.4f);
                    var off = new Vector2(Mathf.Cos(a), 0.5f * Mathf.Sin(a));
                    HoaKhoi(foeFeet + off * 0.35f * tH + new Vector2(0, -0.45f * tH), U(0.16f, 0.22f) * tH * m, Back, off * U(30, 60) + new Vector2(0, -U(60, 100)),
                        U(1.1f, 1.4f), false);
                }
                for (int i = 0; i < 8; i++) Ash(c + U2(-40, 40), new Vector2(U(-80, 80), -U(80, 160)));
            });
            HoaLuaBam(c + new Vector2(0, -4), 14 * m, 1.1f);
        }
    }
}

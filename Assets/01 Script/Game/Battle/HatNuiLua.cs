// Bộ KHỦNG LONG NÚI LỬA (Hỏa Sơn Long, 2026-11-14/15, final boss đảo Hỏa, suất lan_hoa; rig ArtGen/Spine/nui_lua_rig.py trên rig
// monster_3654; ba dạng: 1 = con non chibi nui_lua_non, 2 = thiếu niên (tạm dùng rig dạng 3), 3 = boss hai sừng nui_lua_1).
// Người dùng: đánh thường "lao vào húc đối thủ"; chiêu mana "há mồm ra tụ 1 quả cầu lửa rồi bắn"; chiêu cuối "bẻ các đỉnh núi lửa trên lưng
// theo các hướng khác nhau, bắn ra các viên đạn lửa bay kiểu vòng cung random nhưng vẫn lao vào người đối thủ kiểu homing missile (đạn bay
// thế nào là làm bằng code)"; "final boss, thật đẹp, hoành tráng, impact, thêm fx khói ở đỉnh các núi lửa" (khói đứng nằm trong rig, clip aura).
// Đi đường "n_" (StageView.PreFx / AtkFx → PlayNuoc: phát từ đầu clip, biết `lead` = giờ tới khung trúng của clip).
// - n_nui_huc (đòn thường, tướng lao tới): bụi đá lúc bật khỏi chỗ; đầu húc trúng: chớp toé, tia lửa và dăm đá bazan văng hai bên, giọt dung
//   nham văng, bụi dưới chân đối thủ bị ép ra, rung mạnh.
// - n_nui_cau (chiêu mana): than hồng hút vào mồm từ xa, cầu lửa lớn dần giữa hai hàm trong lúc tướng ngẩng đầu há mồm (clip cast: tu 0,30 →
//   nha 1,05); cầu đầy thì nháy vòng; khung nhả: chớp ở mõm, các ống trên lưng phụt khói theo cú giật; cầu bay có đuôi lửa, khói; nổ lớn,
//   giọt dung nham văng ra rơi xuống đất.
// - n_nui_ten (chiêu cuối): lúc gồng than hồng bốc lên từ các ống dày dần; khung dộng xuống (be 1,52): vòng bụi, dăm đá, rung; rồi 16 phát
//   bắn theo đúng thứ tự và giờ của clip (sự kiện `ban`, cách 0,07 s): mỗi phát miệng ống đó phụt lửa + khói, một ĐẠN TẦM NHIỆT rời miệng ống
//   theo hướng ống, bay đường cong NGẪU NHIÊN (Bézier bậc ba: điểm lái 1 dọc trục ống, điểm lái 2 lệch ngẫu nhiên quanh đích, thêm lắc ngang
//   tắt dần) và tăng tốc lao vào đối thủ; mỗi viên nổ nhỏ, viên cuối nổ lớn. Đường bay là mã, đích cố định lúc phát chiêu.
//   2026-12-01 (người dùng: nổ phía địch TO như Nhật Vương, bắn NHIỀU và LÂU hơn): sân chạy chậm đoạn bắn của clip (NuiTuaClip), mỗi phát
//   hai viên (16 / 24 / 32 viên), cứ ba viên một viên cắm đất quanh đối thủ thành quả nổ Blender "no"; đạn chúa → vụ nổ kết "no" rất to +
//   sáu quả dây chuyền (VmNo của HatVua.cs); giờ trả về = vụ nổ kết.
// Chỗ miệng ống lúc bắn và hướng ống đo trên rig đã xuất (phần của chiều cao game, x về phía trước, y lên; độ, 0 = phía trước, 90 = lên):
// đổi clip skill hay hình thì đo lại bằng ArtGen/Spine/inbox/nui_lua_1/_do_hat.py (dạng 1: NL_DANG=chibi).
using UnityEngine;

namespace PokiClash
{
    public sealed partial class HatLua
    {
        // mốc giờ của clip (nui_lua_rig.py): skill bẻ ống 1,52 s, phát đầu 1,62 s (khung trúng của clip), mỗi phát cách 0,07 s; cast tụ 0,75 s
        const float NuiBe = 1.52f, NuiBan0 = 1.62f, NuiBanCach = 0.07f, NuiTu = 0.75f;
        public const float NuiCauBay = 0.34f; // giây cầu lửa bay từ mồm tới đối thủ
        const float NuiTenBay = 0.62f;        // giây bay ngắn nhất của một đạn tầm nhiệt (mỗi viên cộng thêm 0..0,2 s)

        // miệng ống ở từng phát, theo thứ tự bắn (BAN trong nui_lua_rig.py: 09 14 02 10 13 15 03 09 04 02 14 10 01 13 06 09)
        static readonly Vector2[] NuiOngP =
        {
            new Vector2(-0.534f, 0.609f), new Vector2(0.568f, 0.437f), new Vector2(-0.320f, 0.546f), new Vector2(-0.726f, 0.543f),
            new Vector2(0.608f, 0.141f), new Vector2(0.146f, 0.704f), new Vector2(-0.319f, 0.544f), new Vector2(-0.566f, 0.644f),
            new Vector2(-0.450f, 0.485f), new Vector2(-0.300f, 0.579f), new Vector2(0.588f, 0.435f), new Vector2(-0.716f, 0.571f),
            new Vector2(0.019f, 0.330f), new Vector2(0.614f, 0.214f), new Vector2(-0.469f, 0.503f), new Vector2(-0.500f, 0.711f),
        };
        static readonly float[] NuiOngG = { 140, 27, 126, 153, 1, 80, 120, 143, 116, 122, 18, 152, 38, 3, 109, 134 };
        // miệng tám ống lớn ở dáng đứng (09 10 02 14 15 13 01 03): chỗ than hồng bốc lên lúc gồng, chỗ phụt khói lúc nhả cầu
        static readonly Vector2[] NuiOngDung =
        {
            new Vector2(-0.279f, 0.986f), new Vector2(-0.442f, 0.931f), new Vector2(-0.018f, 0.773f), new Vector2(0.372f, 0.920f),
            new Vector2(0.161f, 0.975f), new Vector2(0.434f, 0.759f), new Vector2(0.012f, 0.448f), new Vector2(-0.315f, 0.664f),
            new Vector2(0.005f, 0.893f),   // miệng núi lửa CHÍNH trên đỉnh lưng (xương ong_cc; thiết kế "sừng", đo trên rig da mình 2026-11-14 17:35)
        };

        // DẠNG 1 (con non chibi, nui_lua_non): 8 phát từ núi lửa chính và ba ống nhỏ (cc 09 14 02 cc 09 14 02); đo lại 2026-11-15 sau khi
        // mỗi tháp ống quay quanh chân của chính nó
        static readonly Vector2[] NuiOngP1 =
        {
            new Vector2(-0.119f, 0.661f), new Vector2(-0.645f, 0.544f), new Vector2(0.235f, 0.708f), new Vector2(-0.477f, 0.332f),
            new Vector2(-0.114f, 0.711f), new Vector2(-0.659f, 0.552f), new Vector2(0.259f, 0.728f), new Vector2(-0.446f, 0.376f),
        };
        static readonly float[] NuiOngG1 = { 87, 145, 62, 162, 86, 151, 57, 155 };
        static readonly Vector2[] NuiOngDung1 =
        {
            new Vector2(-0.115f, 0.966f), new Vector2(-0.444f, 0.774f), new Vector2(-0.260f, 0.622f), new Vector2(0.196f, 0.885f),
        };

        // DẠNG 2 (thiếu niên, nui_lua_2): 12 phát từ núi lửa chính và năm tháp ống (cc 10 14 09 13 02, hai vòng); đo 2026-11-15
        static readonly Vector2[] NuiOngP2 =
        {
            new Vector2(0.061f, 0.629f), new Vector2(-0.753f, 0.682f), new Vector2(0.413f, 0.653f), new Vector2(-0.477f, 0.656f),
            new Vector2(0.630f, 0.509f), new Vector2(-0.397f, 0.393f), new Vector2(0.061f, 0.678f), new Vector2(-0.749f, 0.705f),
            new Vector2(0.463f, 0.653f), new Vector2(-0.495f, 0.685f), new Vector2(0.631f, 0.545f), new Vector2(-0.364f, 0.438f),
        };
        static readonly float[] NuiOngG2 = { 86, 146, 69, 139, 42, 162, 86, 147, 59, 141, 52, 151 };
        static readonly Vector2[] NuiOngDung2 =
        {
            new Vector2(0.059f, 0.908f), new Vector2(-0.455f, 0.954f), new Vector2(-0.249f, 0.890f), new Vector2(-0.216f, 0.648f),
            new Vector2(0.367f, 0.814f), new Vector2(0.530f, 0.703f),
        };

        static readonly Color BazanC = C(112, 93, 104), BazanC2 = C(54, 50, 60); // dăm đá bazan: màu đá của da mình sau khi cân màu (bản "sừng")

        void DaBazan(Vector2 pos, Vector2 vel, float life, float r, int group = Front)
        {
            if (!HasGai)
            {
                Extra(pos, 1, vel.magnitude, group);
                return;
            }
            var q = Shard(pos, vel, life, r, 860, 1.4f, group);
            q.col = (q.seed & 4) != 0 ? BazanC2 : BazanC;
        }

        // lửa phụt ở miệng một ống theo hướng ống + một cụm khói nhỏ (y sân đi xuống); sc: cỡ. 2026-11-18: bớt hạt (16 phát × 6 ống), khói thành cụm
        // khoi false (2026-11-19 chiều): bỏ cụm khói miệng ống khi đạn đã tự nhả vệt khói đuôi từ ngay miệng ống (giữ ngân sách hạt cho 16 viên)
        void OngPhut(Vector2 mieng, Vector2 ax, float sc, bool khoi = true)
        {
            for (int j = 0; j < 2; j++)
                HoaLuoi(Flame(mieng + ax * U(2, 8), ax * U(220, 380) * sc + U2(-40, 40), U(0.16f, 0.24f), 5 * sc, U(10, 14) * sc, "tron", Th.pal, Front,
                    4.5f, -120, 1.5f, 0, 0), 1, 0.1f, 0);
            if (khoi)
                HoaKhoi(mieng + ax * U(4, 12), U(9, 12) * sc, Back, ax * U(60, 120) * sc + new Vector2(U(-15, 15), -U(20, 40)), U(0.55f, 0.8f), false, 0.6f);
            Spark(mieng, ax + U2(-0.5f, 0.5f), U(220, 360), 0, 6);
        }

        // MỘT ĐẠN TẦM NHIỆT: rời `from` theo hướng `ax`, bay D giây theo đường cong ngẫu nhiên, luôn tới đúng `tgt`. r: bán kính đầu đạn.
        // vet > 0 (2026-11-19, người dùng: "tên lửa ... nên thêm trail smoke vào", "trail để lại vệt dài hơn", rồi chê dải liền "phải là khói chứ
        // không phải tô đen"): đạn kéo VỆT KHÓI BÔNG HoaKhoiDuoi từ gốc đuôi lửa: cụm "khoi" xám nâu KhoiSam chồng sát nhau thành vệt mềm liền;
        // vet = chiều cao thân đối thủ × độ mạnh dạng
        void TenNhiet(Vector2 from, Vector2 ax, Vector2 tgt, float D, float r, float vet = 0, float buoc = 1.15f)
        {
            float dist = Mathf.Max(40, (tgt - from).magnitude);
            // điểm lái 1: dọc trục ống (đạn phóng ra theo hướng ống, kể cả khi ống chĩa ngược phía đối thủ)
            var p1 = from + ax * dist * U(0.32f, 0.58f);
            // điểm lái 2: lệch quanh đích, phần lớn ở phía trên (đạn vòng lên rồi cắm xuống), đôi khi quặt ngang
            float a = U(0, 1) < 0.8f ? U(-2.75f, -0.4f) : U(-0.4f, 0.5f) + (U(0, 1) < 0.5f ? Mathf.PI : 0);
            var p2 = tgt + new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * dist * U(0.22f, 0.5f);
            float ph = U(0, 6.28f), amp = U(4, 11), f = U(1.6f, 3.2f);

            Vector2 Pos(float x)
            {
                float s = x * (0.3f + 0.7f * x * x); // rời ống có tốc độ, hãm nhẹ lúc vòng, tăng tốc mạnh lúc lao vào đích
                float u = 1 - s;
                var b = u * u * u * from + 3 * u * u * s * p1 + 3 * u * s * s * p2 + s * s * s * tgt;
                var tg = Unit(3 * u * u * (p1 - from) + 6 * u * s * (p2 - p1) + 3 * s * s * (tgt - p2));
                return b + new Vector2(-tg.y, tg.x) * (amp * Mathf.Sin(ph + f * 6.28f * x) * (1 - x) * Mathf.Min(1, x * 6));
            }

            var h = new P { pos = from, life = D, group = Front, seed = rng.Next(4), r0 = r, pal = Th.pal, aim = ax };
            float dong = 0;
            int dem = 0;
            // khung vẽ sẵn (2026-11-19): đầu + đuôi đạn là cầu lửa "cau_lua" (lặp, mũi theo đường cong, khung cao 4 r) nên bỏ chuỗi lưỡi lửa đuôi và
            // cụm khói đuôi; giữ tia văng thưa
            var cau = FbArt("cau_lua");
            h.ph = U(0, 24);
            h.upd = (z, dt, s) =>
            {
                float x = Mathf.Clamp01(z.age / z.life);
                var now = Pos(x);
                z.aim = Unit(Pos(Mathf.Min(1, x + 0.02f)) - now);
                z.vel = Vector2.zero;
                z.pos = now;
                // đuôi: lưỡi lửa chữ S co dần (đứng tại chỗ, nguội dần), cứ năm lưỡi một cụm khói nhỏ, thỉnh thoảng tia văng (2026-11-18: bớt hạt, 16 viên)
                dong += dt * 22;
                while (dong >= 1)
                {
                    dong -= 1;
                    dem++;
                    if (cau == null)
                    {
                        var q = s.Flame(now - z.aim * z.r0 * 0.5f + s.U2(-0.3f, 0.3f) * z.r0, -z.aim * s.U(40, 110) + new Vector2(0, -20), s.U(0.16f, 0.24f),
                            z.r0 * 0.95f, z.r0 * 0.95f, "tron", z.pal, (dem & 1) == 0 ? Front : Back, 3, -140, 1.4f, 0, 0);
                        s.HoaLuoi(q, 1, 0.2f, 0);
                        q.sizeFn = (w, k) => w.r1 * Mathf.Pow(1 - k, 1.1f);
                    }
                    // khung vẽ sẵn: bỏ luôn cụm khói đuôi (không còn chuỗi lưỡi lửa nối, các cụm đứng lẻ thành "khói rải rác")
                    if (cau == null && dem % 6 == 0)
                        s.HoaKhoi(now - z.aim * z.r0 * 1.4f, z.r0 * 1.3f, Back, new Vector2(s.U(-12, 12), s.U(-34, -14)), s.U(0.45f, 0.65f), false, 0.7f);
                    if (dem % 7 == 0) s.Spark(now, -z.aim + s.U2(-0.6f, 0.6f), s.U(140, 240), 0, 6);
                }
            };
            if (cau != null)
            {
                var fd = Fbs["cau_lua"];
                h.draw = (z, k, buf) =>
                {
                    FbHuong(z.aim, out float ang, out bool flip);
                    float rad = z.r0 * (0.55f + 0.45f * Mathf.Min(1, k / 0.1f));
                    DrawFb(buf, cau, fd, z.ph + z.age * fd.fps * 1.3f, z.pos, 4f * rad, z.group, 27, ang, flip, Color.white, 1);
                };
                Add(h);
                // 2026-11-19 khuya (người dùng chê dải liền màu than "tô đen"; soi ảnh chụp: nhả theo giây thành cụm rời cách quãng): vệt KHÓI THẬT =
                // cụm "khoi" 0,23 thân nhả theo QUÃNG ĐƯỜNG (mỗi 0,33 cỡ cụm: chồng 2/3), sống 0,55 s, nở 15 % về cuối, trôi lên chậm, độ đặc 0,8;
                // nhả từ 0,1 s tới 85 % quãng bay
                // cầu tròn Blender (2026-11-24): viên kéo khói kéo vệt "duoi_lua" (lửa đậm → khói) thưa (bước 0,7 r, tan nhanh: loạt 16 viên)
                // 2026-12-01: bước thành tham số buoc, mặc định 1,15 r (loạt dài gấp đôi, 32 viên: ảnh vệt cùng lúc vẫn ít hơn bản 16 viên bước 0,7 r)
                if (vet > 0 && DuoiLua(() => h.pos, () => !h.dead && h.age < h.life, h.r0, Back, 22, 1.9f, buoc) == null)
                    HoaKhoiDuoi(() => h.pos - h.aim * (2f * h.r0), () => !h.dead && h.age < h.life, () => h.age > 0.1f && h.age < 0.85f * h.life,
                        0.23f * vet, KhoiSam, 0.8f, 0.33f, 0.55f);
                return;
            }
            // đầu đạn: một khối lửa dẹt theo hướng bay, viền mực + bốn lớp màu từ ngoài vào lõi (một hạt); ảnh khối lửa nhiều múi kr_luakhoi đổi dáng mỗi
            // 2 khung khi đã nhập, chưa có thì khối tròn cũ
            h.draw = (z, k, buf) =>
            {
                var cols = Pal.TryGetValue(z.pal, out var pc) ? pc : Pal["lua"];
                float va = VelAng(z.aim), rad = z.r0 * (0.55f + 0.45f * Mathf.Min(1, k / 0.1f));
                int fr = (z.seed + (int)(z.age * 15)) & 3;
                bool kr = S("kr_luakhoi_0");
                Put(buf, z.group, 26, kr ? S("kr_luakhois_" + fr) : S("solid_" + (z.seed & 3)), Ink, z.pos, 2 * rad + (kr ? 3 : 5), 1.5f, va);
                for (int i = 0; i < 4; i++)
                    Put(buf, z.group, 27 + i, kr ? S("kr_luakhoi_" + fr) : S("blob_" + (z.seed & 3)), cols[i], z.pos + z.aim * (rad * 0.14f * i), 2 * rad * LobeF[i + 1],
                        1.5f - 0.12f * i, va);
            };
            Add(h);
        }

        // nổ nhỏ gọn cho loạt đạn tầm nhiệt (16 viên trong khoảng 1 s, giữ ngân sách hạt): chớp, ba lưỡi liềm, hai tia, cụm tàn lửa nhỏ
        // huong (2026-11-19): hướng đạn tới (±1, 0 chưa biết) để lật khung "trung_lua"
        void HoaNoNho(Vector2 c, float tH, float manh, float huong = 0)
        {
            // khung vẽ sẵn (2026-11-19): một "trung_lua" nhỏ (0,55 thân) chạy nhanh, hai tia, cụm tàn lửa nhỏ; thay chớp + ba lưỡi liềm
            if (HoaFbTrung(c, 0.55f * tH * manh, huong == 0 ? Vector2.zero : new Vector2(huong, U(-0.4f, 0.4f)), Front, 1.25f) != null)
            {
                for (int i = 0; i < 2; i++) Spark(c, U2(-1, 1), U(260, 400), 0, 6);
                HoaTan(c, new Vector2(U(-40, 40), -U(80, 130)), 0.45f, 2); // tàn lửa tan nhanh (2026-11-19 khuya: trước sống 0,7–1,2 s; nhường ngân sách cho vệt khói)
                return;
            }
            HoaChop(c, 0.24f * tH * manh, 0.08f);
            for (int i = 0; i < 3; i++)
            {
                float a = 6.28f * (i + U(-0.25f, 0.25f)) / 3;
                var d = new Vector2(Mathf.Cos(a), Mathf.Sin(a) * 0.85f);
                var q = Flame(c + d * 3, d * U(200, 300), U(0.2f, 0.28f), 5, U(10, 13) * manh, "liem", Th.pal, Front, 8, -50, 1.5f, 0, 0);
                q.aim = d;
                q.sizeFn = HoaLiemCo;
            }
            for (int i = 0; i < 2; i++) Spark(c, U2(-1, 1), U(260, 400), 0, 6);
            HoaTan(c, new Vector2(U(-40, 40), -U(80, 130)), 0, 2);
        }

        // LOẠT BẮN DÀI HƠN (2026-12-01, người dùng thử ở màn thử chiêu: "làm VỤ NỔ ở phía địch ở chiêu cuối TO nữa vào, kiểu như tướng final đảo
        // Kim, có thể làm nó BẮN NHIỀU ĐẠN hơn và LÂU hơn nữa"): loạt bắn nằm trong clip rig (sự kiện `ban` cách 0,07 s, mỗi phát một ống giật)
        // nên sân chạy ĐOẠN BẮN của clip skill chậm NuiTuaK lần (TuaClip ở HatChim.cs gọi NuiTuaClip; tư thế giữ bẻ ống của rig gần như đứng yên,
        // ống giật chậm theo): loạt bắn dài gấp đôi và mỗi phát của rig bắn HAI viên (viên sau do code, lệch hướng) → 8 / 12 / 16 thành 16 / 24 /
        // 32 viên trong 1,12 / 1,68 / 2,24 s. Không lặp đoạn clip: tư thế đầu / cuối loạt lệch nhau 0,2–0,3 chiều cao (đo trên .atomik) nên lộ chỗ
        // nối. Ô xem tướng không tua clip (nhận ra bằng XuongTuong == null): hai viên mỗi phát dồn trong nhịp clip gốc.
        const float NuiTuaK = 0.5f, NuiTuaTu = NuiBan0 - 0.04f;
        // cỡ nổ trông thấy (phần thân đối thủ) theo dạng: nổ kết (Nhật Vương chiêu cuối 2,9; chiêu mana 1,45), nổ đất của đạn trúng quanh đối thủ
        const float NuiNoKet = 2.6f, NuiNoDat = 0.95f;

        public static bool NuiTuaClip(string kind, out float tu, out float den, out float k)
        {
            int n = kind == "n_nui_ten" ? 16 : kind == "n_nui_ten2" ? 12 : kind == "n_nui_ten1" ? 8 : 0;
            if (n == 0)
            {
                tu = den = 0;
                k = 1;
                return false;
            }
            tu = NuiTuaTu;
            den = NuiBan0 + n * NuiBanCach;
            k = NuiTuaK;
            return true;
        }

        // NỔ ĐẤT quanh đối thủ (đạn tầm nhiệt cắm đất cạnh nó): quả nổ Blender "no" neo đáy ở `dat`, trông cao `nhin` thân (khung phủ ~0,45 h),
        // lớp theo chỗ đứng (sau lưng đối thủ: Sau tướng; trước: Trước tướng), bỏ nửa khung đầu cho phồng nhanh; vòng cung đất nhỏ, dăm bazan, tàn
        // lửa. Chưa nhập khung thì lửa trúng hạt.
        bool nuiNoLat;
        void NuiNoDatAt(Vector2 dat, float nhin, float tH, int group, float lop)
        {
            nuiNoLat = !nuiNoLat;
            if (Fb("no", dat + new Vector2(0, 2), 2.2f * nhin * tH, group, lop, 1.15f, 0, nuiNoLat, null, 1, -1, 0.5f) == null)
            {
                HoaNo(dat + new Vector2(0, -0.3f * nhin * tH), 0.7f, tH, dat, Front, nuiNoLat ? 1 : -1);
                return;
            }
            HoaCung(dat + new Vector2(0, 2), 0.06f * tH, 0.55f * nhin * tH, 0.36f, Th.ring);
            for (int i = 0; i < 2; i++)
                DaBazan(dat + new Vector2(U(-6, 6), -4), new Vector2(U(-200, 200), -U(220, 380)), U(0.45f, 0.65f), U(3.2f, 4.8f), group);
            HoaTan(dat + new Vector2(0, -0.25f * nhin * tH), new Vector2(U(-50, 50), -U(90, 150)), 0.5f, 2);
        }

        // ĐẠN TẦM NHIỆT TỪ CÁC ỐNG NÚI LỬA (chiêu cuối). lead: giây từ đầu clip skill tới phát bắn đầu (khung trúng của clip).
        // dang: 1 = con non (8 phát của rig), 2 = thiếu niên (12), còn lại = dạng lớn (16); mỗi phát hai viên (bản 2026-12-01).
        // Bản 2 (2026-12-01): đoạn bắn của clip chạy chậm (NuiTuaClip) nên loạt dài gấp đôi, số đạn gấp đôi; đạn trúng: hai viên trúng thân (lửa
        // trúng nhỏ, cứ ba viên một viên to), viên thứ ba cắm ĐẤT quanh đối thủ thành quả nổ Blender "no" (NuiNoDatAt, trông ~1 thân, hai bên luân
        // phiên, sau / trước theo chỗ); viên cuối là ĐẠN CHÚA (to hơn, bay lâu hơn, tới sau cùng) → VỤ NỔ KẾT kiểu Nhật Vương: quả "no" rất to neo
        // đất (VmNo, trông NuiNoKet thân), lửa trúng tạt trên thân, nứt đất, hai vòng sóng, vệt cháy, giọt dung nham, dăm bazan, đá, tia, rồi
        // sáu quả "no" dây chuyền hai vòng quanh đối thủ, khói cụm và tro. Vệt đuôi duoi_lua thưa hơn (bước 1,15 r thay 0,7 r): ảnh vệt cùng lúc
        // ít hơn bản 16 viên cũ dù loạt dài gấp đôi. Mỗi viên phóng / trúng / nổ đất có tiếng riêng (Nhip "ban", "trung", "no").
        // Trả giây tới VỤ NỔ KẾT (cú trúng chính của StageView): giữ nhịp sân chậm tới hết chiêu; trước đó các viên trúng là nhịp phụ (NuocPulse).
        public float NNuiTen(Vector2 casterFeet, float casterH, Vector2 foeFeet, Vector2 foeBody, float tH, float lead, int dang = 3)
        {
            var NuiOngP = dang == 1 ? NuiOngP1 : dang == 2 ? NuiOngP2 : HatLua.NuiOngP;
            var NuiOngG = dang == 1 ? NuiOngG1 : dang == 2 ? NuiOngG2 : HatLua.NuiOngG;
            var NuiOngDung = dang == 1 ? NuiOngDung1 : dang == 2 ? NuiOngDung2 : HatLua.NuiOngDung;
            float manh = dang == 1 ? 0.78f : dang == 2 ? 0.9f : 1f;
            float mk = dang == 1 ? 0.66f : dang == 2 ? 0.82f : 1f; // cỡ nổ theo dạng (dạng 1 < 2 < 3)
            float L = Mathf.Max(0.5f, lead);
            float dir = foeFeet.x >= casterFeet.x ? 1 : -1;
            float t00 = L - NuiBan0; // giờ (tính từ lúc gọi) của giây 0 clip
            Vector2 Rig(Vector2 p) => casterFeet + new Vector2(dir * p.x, -p.y) * casterH;
            int n = NuiOngP.Length;
            float r = Mathf.Clamp(0.05f * casterH, 6, 11);
            // sân chạy chậm đoạn bắn của clip (NuiTuaClip); ô xem tướng không (XuongTuong null)
            float K = XuongTuong != null ? NuiTuaK : 1;
            float den = NuiBan0 + n * NuiBanCach;
            float Gio(float c) => t00 + c + Mathf.Clamp(c - NuiTuaTu, 0, den - NuiTuaTu) * (1 / K - 1); // giờ clip → giờ từ lúc gọi
            float nhip = NuiBanCach / K; // giây sân giữa hai phát của rig

            // gồng: than hồng bốc lên từ miệng các ống, dày dần; khói đậm hơn ở nhịp gồng thứ hai
            float tG0 = Mathf.Max(0.02f, t00 + 0.1f), tBe = Mathf.Max(tG0 + 0.1f, t00 + NuiBe);
            Every(tG0, tBe, x => 4 + 12 * x * x, x =>
            {
                var o = Rig(NuiOngDung[rng.Next(NuiOngDung.Length)]) + new Vector2(0, 0.06f * casterH * x); // thân rạp dần
                HoaTan(o + U2(-6, 6), new Vector2(U(-30, 30), -U(90, 190) * (0.6f + x)), U(0.5f, 0.9f), 3, U(0, 1) < 0.5f ? Back : Front); // cụm tàn lửa
            });
            Every(Mathf.Max(tG0, t00 + 0.75f), tBe, 4, x =>
                HoaKhoi(Rig(NuiOngDung[rng.Next(NuiOngDung.Length)]) + new Vector2(0, 0.08f * casterH), U(11, 15), Back, new Vector2(U(-20, 20), -U(60, 110)),
                    U(0.7f, 1.0f), false, 0.5f));

            // dộng xuống, bẻ ống: vòng bụi, bụi đá hai bên, dăm đá bật lên, rung
            At(tBe, () =>
            {
                Nhip?.Invoke("be", 0.85f, 1f); // tiếng dộng bẻ ống (bảng: be=…); giờ trúng nay là vụ nổ kết nên mốc @f của bảng không bám được nhịp này
                Shake?.Invoke(0.5f);
                BuiDap(casterFeet, casterH, 1.35f * manh, 12);
                for (int i = 0; i < 7; i++)
                    DaBazan(casterFeet + new Vector2(U(-0.45f, 0.45f) * casterH, -4), new Vector2(U(-220, 220), -U(200, 380)), U(0.45f, 0.7f), U(3.4f, 5.4f));
            });

            // vệt đuôi: MỌI viên kéo vệt "duoi_lua" (người dùng 2026-11-28: "có cầu lửa có trail có cái không có, thêm trail vào hết"). Trước đó
            // (2026-11-19 khuya) chỉ 3–4 viên từ ống chĩa ngược được kéo vệt để giữ ngân sách hạt.

            // loạt bắn: phát i của rig (ống giật) bắn viên 2i đúng nhịp clip và viên 2i + 1 nửa nhịp sau (lệch hướng ống ±10°)
            int Q = 2 * n, soDat = 0, soNho = 0;
            float tKet = 0;
            var giua = foeBody + new Vector2(-dir * 0.06f * tH, 0);
            for (int q = 0; q < Q; q++)
            {
                int iq = q, i = q / 2;
                bool phu = (q & 1) == 1, chua = q == Q - 1;
                float ts = Gio(NuiBan0 + i * NuiBanCach) + (phu ? 0.5f * nhip : 0);
                float D = chua ? NuiTenBay + 0.24f : NuiTenBay + U(0, 0.2f);
                float g = (NuiOngG[i] + (phu ? U(-10, 10) : 0)) * Mathf.Deg2Rad;
                var ax = new Vector2(dir * Mathf.Cos(g), -Mathf.Sin(g));
                // chỗ chạm: viên chúa vào giữa thân; cứ ba viên một viên cắm đất quanh đối thủ (hai bên luân phiên); còn lại một chỗ riêng trên thân
                bool dat = !chua && q % 3 == 1;
                float sdDat = 1;
                if (dat) sdDat = (soDat++ & 1) == 0 ? 1 : -1;
                var tgt = chua ? giua
                    : dat ? foeFeet + new Vector2(sdDat * U(0.4f, 0.8f) * tH, U(-0.12f, 0.1f) * tH)
                    : foeBody + new Vector2(-dir * U(0.02f, 0.14f) * tH, U(-0.3f, 0.22f) * tH);
                bool to = !dat && !chua && (soNho++ % 4 == 3);
                At(ts, () =>
                {
                    var m = Rig(NuiOngP[i]);
                    if (iq % 3 == 0) Nhip?.Invoke("ban", 0.42f, U(0.94f, 1.1f));
                    // rung: loạt dài gấp đôi nên mỗi cú nhẹ hơn bản cũ (phóng 0,07 → 0,05 chỉ phát của rig; trúng 0,12 → 0,05; nổ đất 0,12): trauma dồn
                    // dần lên (~0,8 cuối loạt) thay vì đứng ở mức tối đa suốt hai giây, cú nổ kết rung 1
                    if (!phu) Shake?.Invoke(0.05f);
                    bool duoi = HasFb("khoi") && HasFb("cau_lua");
                    OngPhut(m, ax, phu ? 0.8f : 1f, !duoi && !phu);
                    TenNhiet(m + ax * r, ax, tgt, D, chua ? 1.6f * r : r, tH * manh); // mọi viên kéo vệt đuôi (2026-11-28), thưa hơn (2026-12-01)
                });
                float tNo = ts + D;
                if (chua)
                {
                    tKet = tNo;
                    break;
                }
                At(tNo, () =>
                {
                    if (dat)
                    {
                        // cắm đất quanh đối thủ: quả "no" ~1 thân; chỗ sau lưng đối thủ (cao hơn chân trên sân) hoặc sát thân (dưới 0,55 thân) vẽ SAU
                        // tướng cho đối thủ vẫn hiện trên quả nổ, quả xa hẳn sang bên và gần hơn vẽ trước (xem trước Python 2026-12-01: vẽ trước hết thì
                        // bốn quả cùng lúc che gần kín đối thủ)
                        Nhip?.Invoke("no", 0.6f, U(0.92f, 1.08f));
                        Shake?.Invoke(0.12f);
                        NuocPulse?.Invoke(0.45f);
                        bool sau = tgt.y < foeFeet.y - 0.03f * tH || Mathf.Abs(tgt.x - foeFeet.x) < 0.55f * tH;
                        NuiNoDatAt(tgt, NuiNoDat * mk * U(0.88f, 1.08f), tH, sau ? Back : Front, 30 + 0.01f * (tgt.y - foeFeet.y));
                        return;
                    }
                    if (iq % 4 == 0) Nhip?.Invoke("trung", 0.5f, U(0.95f, 1.1f));
                    Shake?.Invoke(to ? 0.16f : 0.05f);
                    NuocPulse?.Invoke(to ? 0.5f : 0.25f);
                    if (to) HoaNo(tgt, 0.55f * manh, tH, null, Front, dir); // khung vẽ sẵn (2026-11-19): lật theo phía bắn
                    else HoaNoNho(tgt, tH, manh, dir);
                    // giọt dung nham văng: một viên trong bốn (2026-11-19 đêm: nhường ngân sách hạt cho vệt khói đuôi dài)
                    if (iq % 4 == 1) LavaDrop(tgt, new Vector2(U(-200, 200), -U(160, 320)), U(3.5f, 5), foeFeet.y, U(0, 1) < 0.5f ? Back : Front);
                });
            }

            // VỤ NỔ KẾT (đạn chúa chạm; cú trúng chính của StageView: khựng, bật lùi, chớp theo rig): quả "no" rất to neo đất dời về phía người ra
            // chiêu, lửa trúng tạt trên thân, nứt đất, hai vòng sóng, vệt cháy, giọt dung nham, dăm bazan, đá, tia; rồi sáu quả "no" dây chuyền
            var datKet = foeFeet + new Vector2(-dir * NoLech * tH, 0);
            At(tKet, () =>
            {
                Shake?.Invoke(1f);
                FlashScreen?.Invoke(new Color(1f, 0.94f, 0.8f, 0.22f)); // rig đã khai chớp ở cú trúng: ở đây chỉ nháy thêm nhẹ
                VmNo(datKet, 2.2f * NuiNoKet * mk * tH, tH, dir, 30.6f); // khung "no" phủ ~0,45 h: trông cao NuiNoKet thân (HatVua.cs)
                if (HoaFbTrung(giua, 1.15f * mk * tH, new Vector2(dir, 0)) == null) HoaCauNo(giua, foeFeet, tH, dir, 1.5f * manh);
                RbNut(foeFeet + new Vector2(0, 2), 2.0f * mk * tH, 1.8f);
                HoaCung(foeFeet + new Vector2(0, 2), 0.15f * tH, 1.7f * mk * tH, 0.5f, Th.ring);
                HoaVetChay(foeFeet + new Vector2(0, 2), 1.3f * mk * tH);
                for (int j = 0; j < 8; j++) LavaDrop(giua + U2(-8, 8), new Vector2(U(-300, 300), -U(240, 460)), U(4, 6), foeFeet.y, j < 5 ? Front : Back);
                for (int j = 0; j < 8; j++)
                {
                    float a = 6.28f * (j + U(0, 0.8f)) / 8;
                    DaBazan(giua, new Vector2(Mathf.Cos(a), Mathf.Sin(a) - 0.35f) * U(260, 480), U(0.5f, 0.8f), U(3.6f, 5.8f));
                }
                for (int j = 0; j < 4; j++)
                {
                    float sd = j % 2 == 0 ? -1 : 1;
                    Rock(foeFeet + new Vector2(sd * U(0.05f, 0.3f) * tH, -8), new Vector2(sd * U(240, 480), -U(380, 620)), foeFeet.y + U(-4, 10), U(11, 16) * mk);
                }
                for (int j = 0; j < 10; j++)
                {
                    float a = 6.28f * (j + U(-0.3f, 0.3f)) / 10;
                    Spark(giua, new Vector2(Mathf.Cos(a), Mathf.Sin(a) - 0.35f), U(560, 880), U(0.24f, 0.36f), U(6, 9), 520, Front, 8.5f);
                }
            });
            At(tKet + 0.1f, () => HoaCung(foeFeet + new Vector2(0, 2), 0.3f * tH, 2.4f * mk * tH, 0.55f, Th.ring2)); // vòng sóng thứ hai, rộng hơn
            // sáu quả "no" dây chuyền hai vòng (như chiêu cuối Nhật Vương): vòng gần ±0,9 thân + hai quả ló trước chân, vòng xa lùi sau (phía người ra
            // chiêu 1,5 thân; phía mép sân sau lưng đối thủ chỉ còn ~1 thân tới mép nên 1,05: bản 1,8 của Nhật Vương nằm hẳn ngoài màn);
            // lệch nhịp ~0,07 s, mỗi quả một tiếng nổ + nhịp rung; quả gần (y dương = dưới sân) xếp lớp trên quả xa
            float[] xs = { -0.9f, 0.85f, -0.35f, -1.5f, 1.05f, 0.45f };
            float[] ys = { 0.05f, 0f, 0.16f, -0.08f, -0.06f, 0.18f };
            float[] tc = { 0.10f, 0.17f, 0.24f, 0.30f, 0.37f, 0.44f };
            float[] hc = { 1.75f, 1.65f, 1.5f, 1.85f, 1.75f, 1.45f };   // trông cao (thân), × mk
            float[] rc = { 0.4f, 0.38f, 0.34f, 0.32f, 0.3f, 0.28f };
            for (int c2 = 0; c2 < xs.Length; c2++)
            {
                float x2 = xs[c2] * dir, y2 = ys[c2], h2 = hc[c2], r2 = rc[c2];
                At(tKet + tc[c2], () =>
                {
                    Nhip?.Invoke("no", 0.55f, U(0.9f, 1.06f));
                    Shake?.Invoke(r2 * mk);
                    VmNo(foeFeet + new Vector2(x2 * tH, y2 * tH + U(-3, 3)), U(0.94f, 1.06f) * 2.2f * h2 * mk * tH, tH, x2 >= 0 ? 1 : -1, 30 + y2);
                });
            }
            At(tKet + 0.5f, () =>
            {
                for (int i = 0; i < 4; i++)
                    HoaKhoi(foeBody + new Vector2(U(-0.4f, 0.4f) * tH, -U(0.15f, 0.55f) * tH), U(0.15f, 0.2f) * tH, Back, null, 0, true, 0.5f);
                for (int i = 0; i < 5; i++) Ash(foeBody + U2(-32, 32));
            });
            return tKet;
        }

        // CẦU LỬA Ở MỒM (chiêu mana). mouth: chỗ nhả ở khung trúng của clip cast (game.muzzle = xương `mieng`). Trả giây tới lúc chạm.
        public float NNuiCau(Vector2 casterFeet, float casterH, Vector2 mouth, Vector2 foeFeet, Vector2 foeBody, float tH, float lead, int dang = 3)
        {
            var NuiOngDung = dang == 1 ? NuiOngDung1 : dang == 2 ? NuiOngDung2 : HatLua.NuiOngDung;
            float L = Mathf.Max(0.3f, lead);
            float dir = foeFeet.x >= casterFeet.x ? 1 : -1;
            float t0 = Mathf.Max(0.02f, L - NuiTu), goc = T;
            float R = Mathf.Clamp(0.16f * casterH, 14, 30);
            Vector2 Rig(Vector2 p) => casterFeet + new Vector2(dir * p.x, -p.y) * casterH;
            var tam = mouth + new Vector2(dir * 0.35f, 0.05f) * R;

            // tụ (2026-11-18, người dùng chê pha hút quanh cầu): vệt lửa xoắn ốc hút vào mồm nhanh dần, hai vòng co, cầu nhiều múi lớn dần giữa hai hàm
            // theo nhịp đập, nén rồi chớp lúc nhả; lưỡi lửa liếm quanh cầu
            // khung vẽ sẵn (2026-11-19): cầu đang tụ và cầu bay là "cau_lua" (HatFbHoa.cs) đã có lửa, nên bỏ lưỡi lửa liếm quanh cầu và chuỗi lưỡi đuôi
            bool fb = HasFb("cau_lua");
            var rt = HoaTuCau(t => tam, R, t0 + 0.04f, L, true, 1.2f, null, dir);
            if (!fb)
                Every(t0 + 0.14f, L, x => 10 + 12 * x, x =>
                {
                    float r = rt(T), a = U(0, 6.28f);
                    var o = new Vector2(Mathf.Cos(a), Mathf.Sin(a));
                    HoaLuoi(Flame(tam + o * r * 0.5f, o * U(20, 70) + new Vector2(0, -U(40, 90)), U(0.18f, 0.28f), r * 0.34f, r * 0.56f, "tron", Th.pal, Front,
                        3, -160, 1.5f, 0, 0), 1, 0.5f, 0);
                });
            // cầu đầy (0,12 s trước khi nhả): toé tia
            At(Mathf.Max(t0 + 0.1f, L - 0.12f), () =>
            {
                Shake?.Invoke(0.1f);
                for (int j = 0; j < 5; j++)
                {
                    float a = 6.28f * (j + U(0, 0.7f)) / 5;
                    var o = new Vector2(Mathf.Cos(a), Mathf.Sin(a));
                    Spark(tam + o * R, o, U(200, 340), 0, 6, 120);
                }
            });

            // nhả: chớp ở mõm (HoaTuCau), các ống trên lưng phụt lửa + khói theo cú giật, bụi dưới chân trượt lùi
            var tgt = foeBody + new Vector2(-dir * 0.06f * tH, 0);
            var d0 = Unit(tgt - tam);
            Vector2 Bay(float t)
            {
                float x = Mathf.Clamp01((t - goc - L) / NuiCauBay);
                return tam + (tgt - tam) * (x * (0.5f + 0.5f * x)) + new Vector2(0, -0.08f * casterH) * Mathf.Sin(Mathf.PI * x);
            }
            At(L, () =>
            {
                Shake?.Invoke(0.3f);
                for (int j = 0; j < 5; j++) Spark(tam, -d0 + U2(-0.8f, 0.8f), U(220, 380), 0, 6);
                for (int i = 0; i < Mathf.Min(6, NuiOngDung.Length); i++)
                    OngPhut(Rig(NuiOngDung[i]), new Vector2(-dir * U(0.05f, 0.35f), -1).normalized, 0.8f);
                for (int i = 0; i < 6; i++)
                    BuiTro(casterFeet + new Vector2(dir * U(-0.1f, 0.4f) * casterH, U(-5, 2)), new Vector2(dir * U(90, 220), -U(10, 60)), U(0.35f, 0.6f), 4,
                        U(8, 12), Back);
                System.Func<float, float> rb = t => R * (1 + 0.06f * Mathf.Sin(t * 40));
                // vệt khói đuôi (2026-11-19 chiều): cụm 0,22–0,35 thân theo cỡ cầu
                // 2026-11-19 đêm: khói sẫm, vệt dài như loạt đạn chiêu cuối (cùng tướng final boss)
                if (!fb || HoaFbCau(Bay, rb, NuiCauBay + 0.01f, Front, true, 0, KhoiCo(R, tH), KhoiSam, 1.1f) == null) HoaCau(Bay, rb, NuiCauBay + 0.01f);
            });
            if (!fb)
                Every(L, L + NuiCauBay, 50, x =>
                {
                    var q = Flame(Bay(T) - d0 * R * 0.3f + U2(-0.4f, 0.4f) * R, -d0 * U(60, 140) + new Vector2(-d0.y, d0.x) * U(-80, 80) + new Vector2(0, -20),
                        U(0.2f, 0.3f), R * 0.8f, R * 0.8f, "tron", Th.pal, Front, 3, -140, 1.4f, 0, 0);
                    HoaLuoi(q, 1, 0.2f, 0);
                    q.sizeFn = (z, k) => z.r1 * Mathf.Pow(1 - k, 1.1f);
                });
            HoaDuoiKhoi(t => Bay(t) - d0 * R, L + 0.03f, L + NuiCauBay, 12, 15);
            Every(L, L + NuiCauBay, 14, x => Spark(Bay(T), -d0 + U2(-0.6f, 0.6f), U(160, 280), 0, 6));

            // chạm: nổ lớn KR5, giọt dung nham văng ra rơi xuống đất, nổ phụ, khói cụm và tro
            float tNo = L + NuiCauBay;
            At(tNo, () =>
            {
                NuocPulse?.Invoke(0.9f);
                HoaCauNo(tgt, foeFeet, tH, dir, 1.2f);
                for (int j = 0; j < 5; j++) LavaDrop(tgt + U2(-8, 8), new Vector2(U(-240, 240), -U(200, 380)), U(3.5f, 5.5f), foeFeet.y, U(0, 1) < 0.5f ? Back : Front);
            });
            At(tNo + 0.13f, () =>
            {
                Shake?.Invoke(0.25f);
                HoaNo(tgt + new Vector2(dir * U(4, 20), U(-26, 6)), 0.6f, tH, null, Front, dir);
            });
            At(tNo + 0.34f, () =>
            {
                for (int i = 0; i < 2; i++)
                    HoaKhoi(foeBody + new Vector2(U(-0.3f, 0.3f) * tH, -U(0.15f, 0.5f) * tH), U(0.13f, 0.17f) * tH, Back, null, 0, true, 0.5f);
                for (int i = 0; i < 3; i++) Ash(foeBody + U2(-28, 28));
            });
            return tNo;
        }

        // HÚC (đòn đánh thường, tướng lao tới; lead = khung trúng của clip attack)
        public float NNuiHuc(Vector2 casterFeet, float casterH, Vector2 foeFeet, Vector2 foeBody, float tH, float lead)
        {
            float L = Mathf.Max(0.2f, lead);
            float dir = foeFeet.x >= casterFeet.x ? 1 : -1;
            // bật khỏi chỗ (hết ghìm, 0,10 s trước khi chạm): vòng cung bụi, bụi đá bắn ra sau
            At(Mathf.Max(0.02f, L - 0.12f), () =>
            {
                HoaCung(casterFeet + new Vector2(0, 2), 0.08f * casterH, 0.5f * casterH, 0.35f, TroC2);
                for (int i = 0; i < 7; i++)
                    BuiTro(casterFeet + new Vector2(U(-0.2f, 0.2f) * casterH, U(-5, 2)), new Vector2(-dir * U(130, 300), -U(20, 90)), U(0.35f, 0.6f), 4,
                        U(9, 14), Back);
            });
            // đầu húc vào mặt trước thân đối thủ, ngang ngực
            var cham = foeBody + new Vector2(-dir * 0.12f * tH, 0.08f * tH);
            At(L, () =>
            {
                Shake?.Invoke(0.45f);
                HoaNo(cham, 0.55f, tH, null, Front, dir); // khung vẽ sẵn (2026-11-19): "trung_lua" lật theo hướng húc
                for (int i = 0; i < 6; i++)
                {
                    float a = (i - 2.5f) * 0.4f + U(-0.1f, 0.1f); // quạt quanh hướng húc, hơi hất lên
                    Spark(cham, new Vector2(dir * Mathf.Cos(a), Mathf.Sin(a) - 0.2f), U(280, 460), 0, 7);
                }
                for (int i = 0; i < 6; i++)
                {
                    float sd = (i & 1) == 0 ? -1 : 1;
                    DaBazan(cham + new Vector2(U(-4, 4), sd * U(4, 14)), new Vector2(dir * U(60, 260), sd * U(60, 200) - U(120, 240)), U(0.45f, 0.7f),
                        U(3.2f, 5));
                }
                for (int i = 0; i < 3; i++) LavaDrop(cham, new Vector2(dir * U(40, 220), -U(160, 300)), U(3, 4.5f), foeFeet.y, i == 0 ? Front : Back);
                HoaCung(foeFeet + new Vector2(0, 2), 0.1f * tH, 0.6f * tH, 0.4f, TroC2);
                for (int i = 0; i < 6; i++)
                    BuiTro(foeFeet + new Vector2(dir * U(0.05f, 0.3f) * tH, U(-5, 2)), new Vector2(dir * U(120, 280), -U(10, 60)), U(0.4f, 0.65f), 4,
                        U(9, 13), Back);
            });
            return L;
        }
    }
}


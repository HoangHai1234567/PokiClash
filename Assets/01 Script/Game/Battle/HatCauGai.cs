// BỤI XƯƠNG RỒNG TRỒI LÊN của Cầu Gai (suất tien_la, tướng khởi đầu đảo Mộc). Đợt "5 tướng khởi đầu đẹp hơn" (2026-11-29, GD_Claude/38):
// người dùng "tướng đảo mộc skill tôi thấy ổn nhưng sẽ phải làm lại fx cây trồi lên ở chiêu mana". Thay khung gai lá vẽ sẵn ("gai_la") ở
// chiêu mana n_gai (HatMoc.NGai) bằng xương rồng dựng từ CHÍNH MẢNH RIG của Cầu Gai (thân tròn có gân, mào gai hồng, gai kem, ụ đất; ảnh
// Resources/tien_la_2/tien_la_2_tt_<vùng>.png cắt bằng scratch moc/cat_manh.py, AolaImport nhập thành sprite vì tên có "_tt_"): nét chì, màu,
// viền khớp đúng tướng. Nhịp giữ nguyên giờ trúng cũ của NGai: hàng bụi nhỏ trồi nối tiếp từ chân Cầu Gai tới đối thủ, đúng khung trúng một
// cây cột lớn ba khúc trồi sau lưng đối thủ (ló cao trên vai) + hai bụi hai bên chân (lớp trước), gai bắn tứ tung, giữ rồi cả hàng rút xuống đất.
// Chưa có ảnh (chưa nhập) thì NGai về khung gai lá cũ.
using System.Collections.Generic;
using UnityEngine;

namespace PokiClash
{
    public sealed partial class HatLua
    {
        static readonly Dictionary<string, Sprite> cgAnh = new Dictionary<string, Sprite>();

        static Sprite CgSprite(string vung)
        {
            string key = "tien_la_2_tt_" + vung;
            if (cgAnh.TryGetValue(key, out var s) && s) return s;
            s = PokiClash.Game.ContentPacks.Get<Sprite>(key);
            if (!s) s = Resources.Load<Sprite>("tien_la_2/" + key);
            cgAnh[key] = s;
            return s;
        }

        static bool CgCo() => CgSprite("than") && CgSprite("mao") && CgSprite("dat") && CgSprite("gaivua") && CgSprite("gaidai");

        static float CgTiLe(Sprite s) => s.rect.width / Mathf.Max(1, s.rect.height);

        // vẽ một ảnh có bề ngang w (sân), tâm c, góc ang (độ UI)
        void CgPut(List<Item> buf, int g, float layer, Sprite s, Vector2 c, float w, float ang = 0, float sy = 1, float alpha = 1)
        {
            float tl = CgTiLe(s);
            Put(buf, g, layer, s, Color.white, c, w / tl * sy, tl / sy, ang, alpha);
        }

        // MỘT BỤI XƯƠNG RỒNG: chân bas (sân), cao H, n khúc tròn chồng (quả dưới to nhất, so le), đỉnh mọc ở giờ tPeak (tính từ lúc gọi), giữ giu
        // giây rồi rút. Mọc 0,12 s bật quá cỡ, kéo dọc rồi nén, lắc tắt dần quanh chân; ụ đất trước chân che phần dưới; rút: co về chân, ụ đất lún.
        void CgCay(Vector2 bas, float H, int n, float tPeak, float giu, int group, float layer, bool lat)
        {
            const float TU = 0.12f, TR = 0.2f;
            var than = CgSprite("than");
            var mao = CgSprite("mao");
            var gai = CgSprite("gaivua");
            var dat = CgSprite("dat");
            float t0 = Mathf.Max(0, tPeak - TU);
            float r0 = H / (n * 1.55f + 0.4f);
            float lech = (lat ? -1 : 1) * 0.1f * r0;
            At(t0, () =>
            {
                // đất bật khi mầm trồi
                for (int i = 0; i < 3; i++)
                    Shard(bas + new Vector2(U(-0.6f, 0.6f) * r0, -4), new Vector2(U(-120, 120), -U(140, 260)), U(0.35f, 0.5f), U(2.4f, 3.6f));
                BuiCum(bas + new Vector2(U(-4, 4), 0), new Vector2(U(-40, 40), -U(15, 35)), 0.5f * r0, 0, Back);
                var p = new P { pos = bas, life = TU + giu + TR, group = group };
                p.draw = (q, k, buf) =>
                {
                    float t = q.age;
                    float g = t < TU ? 1.15f * EaseOut(t / TU) : t < TU + 0.08f ? 1.15f - 0.15f * (t - TU) / 0.08f : 1;
                    float rut = t > TU + giu ? Mathf.Clamp01((t - TU - giu) / TR) : 0;
                    float sc = g * (1 - rut * rut);
                    float sy = t < TU ? 1 + 0.2f * (t / TU) : 1 + 0.2f * Mathf.Max(0, 1 - (t - TU) / 0.1f) - 0.08f * Mathf.Sin(Mathf.Clamp01((t - TU - 0.1f) / 0.12f) * Mathf.PI);
                    float sx = 1 / Mathf.Sqrt(Mathf.Max(0.3f, sy));
                    float wob = Mathf.Sin(t * 26) * 7 * Mathf.Exp(-t * 5) * (lat ? -1 : 1);
                    float ca = Mathf.Cos(wob * Mathf.Deg2Rad), sa = Mathf.Sin(wob * Mathf.Deg2Rad);
                    Vector2 Diem(float u, float v) => q.pos + new Vector2(u * ca - v * sa, -(u * sa + v * ca)); // (u phải, v lên) quay quanh chân
                    if (sc > 0.03f)
                    {
                        float v = 0;
                        for (int j = 0; j < n; j++)
                        {
                            float r = r0 * (1 - 0.13f * j) * sc;
                            float cv = v + r * 0.95f * sy;
                            float cu = ((j & 1) == 1 ? lech : -lech) * sc;
                            // gai vừa hai bên (vẽ dưới thân), mũi chĩa ra ngoài
                            CgPut(buf, q.group, layer, gai, Diem(cu + r * 0.95f * sx, cv - 0.15f * r), 0.75f * r, wob);
                            CgPut(buf, q.group, layer, gai, Diem(cu - r * 0.95f * sx, cv - 0.15f * r), 0.75f * r, wob + 180);
                            CgPut(buf, q.group, layer + 0.01f, than, Diem(cu, cv), 2 * r * sx, wob, sy);
                            if (j == n - 1) CgPut(buf, q.group, layer + 0.02f, mao, Diem(cu, cv + r * 0.67f * sy), 1.6f * r, wob);
                            v = cv + r * 0.4f * sy;
                        }
                    }
                    // ụ đất trước chân: hiện ngay, lún dần lúc rút
                    float dk = Mathf.Min(1, t / 0.05f) * (1 - 0.6f * rut);
                    CgPut(buf, q.group, layer + 0.03f, dat, q.pos + new Vector2(0, -0.1f * r0), 2.6f * r0 * dk, 0, 1, 1 - SmoothStep(0.6f, 1, rut));
                };
                Add(p);
            });
        }

        // GAI BẮN TỨ TUNG từ thân cây lớn: gai dài kem bay xoè, xoay theo hướng bay, rơi, mờ
        void CgGaiBan(Vector2 c, float tH, int n)
        {
            var gd = CgSprite("gaidai");
            for (int i = 0; i < n; i++)
            {
                float a = Mathf.PI * (1.05f + 0.9f * (i + U(0, 0.6f)) / n);            // nửa trên, xoè từ trái sang phải
                var d = new Vector2(Mathf.Cos(a), Mathf.Sin(a));                      // y sân xuống: sin < 0 là bay lên
                var p = new P
                {
                    pos = c + d * 0.15f * tH, vel = d * U(420, 640), acc = new Vector2(0, 900), drag = 1.2f, life = U(0.4f, 0.55f), group = U(0, 1) < 0.5f ? Front : Back
                };
                float w = U(0.36f, 0.5f) * tH;
                p.draw = (q, k, buf) =>
                {
                    float ang = Mathf.Atan2(-q.vel.y, q.vel.x) * Mathf.Rad2Deg;     // mũi theo hướng bay (UI y lên)
                    CgPut(buf, q.group, 44, gd, q.pos, w * (1 - 0.3f * k), ang, 1, 1 - SmoothStep(0.7f, 1, k));
                };
                Add(p);
            }
        }
    }
}

// Chiêu cuối TÍ TÁCH (suất ti_tach, tướng khởi đầu đảo Thủy; rig ti_tach_1 / ti_tach_2). Đợt "5 tướng khởi đầu đẹp hơn" (2026-11-29,
// GD_Claude/38): người dùng "tướng hệ nước chiêu cuối chưa đủ epic". Clip skill (cả hai dạng): bẹp người lấy đà, bật lên, rơi đè lên đối thủ
// ở khung trúng (0,83 s dạng 1, 0,93 s dạng 2). Trước 2026-11-29 cả hai dạng là "n_va" (chỉ toé nước lúc chạm, không có pha báo trước).
// Đi đường "n_" có pha tụ (StageView.PreFx → PlayNuoc, phát từ đầu clip, `lead` = giờ tới khung trúng):
// - n_tach_mua (dạng 1, "Giọt Tách Bão"): lúc Tí Tách bật lên thì mây mưa tụ trên đầu đối thủ (NMua); rơi đè xuống đúng khung trúng: vương miện
//   nước lớn, cột nước phun, toé đất rộng, vũng loang, mưa trút xiên; ngay sau đó một cột thác từ mây dội xuống (nhịp trúng thứ hai), rồi hai
//   mạch phun hai bên.
// - n_tach_song (dạng 2 "Bão Tách"; mã giữ tên cũ cho bảng chiêu, tiếng): bản bão lớn hơn dạng 1, KHÔNG có sóng (người dùng 2026-11-29: "chiêu
//   cuối của tướng nước dạng 2 bỏ cái sóng đi"; trước đó là sóng thần NSong × 1,85 đổ ập): mây tụ, rơi đè thành cột nước cao hơn, mưa dày
//   hơn, thác dội rộng hơn, bốn mạch phun quanh đối thủ, kết bằng lốc nước trùm cuốn đối thủ rồi sụp toé (nhịp trúng thứ ba).
using UnityEngine;

namespace PokiClash
{
    public sealed partial class HatLua
    {
        // mưa xiên rơi nhanh (như NMuaGiong): giọt kéo dài theo vận tốc, toé ở đất
        void TachMuaXien(Vector2 foeFeet, float tH, float yTop, float t0, float t1, float rate)
        {
            EveryW(t0, t1, rate, x =>
            {
                var p = new Vector2(foeFeet.x + U(-1.2f, 1.1f) * tH, yTop + U(0, 22));
                var v = new Vector2(-110, U(900, 1150));
                float rd = U(2.2f, 3.4f);
                NFbPhat(U(0, 1) < 0.55f ? Front : Back, 5.8f, p, v, (foeFeet.y + U(-6, 10) - p.y) / v.y, NFb.Giot, rd * 5.5f, rd * 4.5f, NAng(v), 0.35f, 0.12f, 0,
                    false, 0, 0, 0, 0.32f, null, 0.9f);
            });
        }

        // cú rơi đè: vương miện nước lớn, toé đất rộng, vũng loang, hơi nước; sc: độ lớn
        void TachDe(Vector2 foeBody, Vector2 foeFeet, float tH, float sc)
        {
            Shake?.Invoke(0.75f * sc);
            FlashScreen?.Invoke(FlashW);
            GSplash(foeBody, 1.35f * sc, foeFeet.y, tH, Front, new Vector2(0, 1));
            GToe(foeFeet + new Vector2(0, 2), 1.6f * tH * sc, Front);
            Puddle(foeFeet + new Vector2(0, 3), 34 * sc, 1.8f);
            for (int i = 0; i < 2; i++)
                BotCum(foeBody + U2(-24, 24), new Vector2(U(-60, 60), -U(30, 70)), 13, Back, 0, true);
        }

        // GIỌT TÁCH BÃO (dạng 1). Trả giây tới lúc chạm (= khung trúng của clip).
        public float NTachMua(Vector2 casterFeet, float casterH, Vector2 foeBody, Vector2 foeFeet, float tH, float lead)
            => TachBao(foeBody, foeFeet, tH, lead, false);

        // BÃO TÁCH (dạng 2, mã n_tach_song). Trả giây tới lúc chạm (= khung trúng của clip).
        public float NTachSong(Vector2 casterFeet, float casterH, Vector2 foeBody, Vector2 foeFeet, float tH, float lead)
            => TachBao(foeBody, foeFeet, tH, lead, true);

        // d2: dạng 2 (cột cao hơn, mưa dày hơn, thác rộng hơn, bốn mạch phun thay hai, thêm lốc trùm kết)
        float TachBao(Vector2 foeBody, Vector2 foeFeet, float tH, float lead, bool d2)
        {
            float T0 = Mathf.Max(0.45f, lead);
            if (!NS)
            {
                AtW(T0, () => NVa(foeBody, foeFeet, tH));
                return T0;
            }
            NMua(foeFeet, tH, T0, d2 ? 1.35f : 0.95f);
            var top = foeFeet + new Vector2(0, -1.2f * tH);
            if (top.y < 44) top.y = 44;
            AtW(T0, () =>
            {
                TachDe(foeBody, foeFeet, tH, d2 ? 1.15f : 1);
                GCotPhun(foeFeet, (d2 ? 2.2f : 1.95f) * tH); // cột cao vượt đầu đối thủ và mây (bản 1.45 chỉ ngang thân, bị chữ trúng che)
            });
            // mưa trút xiên từ đáy mây, dày nhất ngay sau cú rơi
            TachMuaXien(foeFeet, tH, top.y, T0 - 0.08f, T0 + (d2 ? 1.4f : 1.1f), d2 ? 60 : 44);
            // cột thác từ mây dội xuống thân đối thủ (lớp sau tướng, toé lớp trước): nhịp trúng thứ hai
            var thac = new Vector2(Mathf.Clamp(foeFeet.x, 24, 536), top.y + 14);
            AtW(T0 + 0.2f - 0.09f, () => ThacDoi(thac, foeFeet.y + 2, (d2 ? 0.32f : 0.26f) * tH, d2 ? 0.4f : 0.34f, Back, () =>
            {
                Shake?.Invoke(d2 ? 0.55f : 0.45f);
                GToe(foeFeet + new Vector2(0, 2), (d2 ? 1.4f : 1.2f) * tH, Front);
                NFbPhat(Front, 3.15f, foeFeet + Len * (0.5f * tH), Vector2.zero, 0.5f, NFb.CotDung, 0.55f * tH, 0.62f * tH, 0, 0.3f, 0.04f, 0, U(0, 1) < 0.5f);
                NuocPulse?.Invoke(0.55f);
            }));
            // mạch phun quanh đối thủ, lần lượt: dạng 1 hai bên; dạng 2 bốn cái, gần rồi xa, trái phải xen kẽ
            int nPhun = d2 ? 4 : 2;
            for (int k = 0; k < nPhun; k++)
            {
                float s = (k & 1) == 0 ? -1 : 1, xa = k < 2 ? 0.62f : 1.05f;
                AtW(T0 + 0.42f + 0.13f * k, () =>
                {
                    var p = foeFeet + new Vector2(s * xa * tH, U(-4, 6) - (xa > 1 ? 8 : 0));
                    p.x = Mathf.Clamp(p.x, 24, 536);
                    GCotPhun(p, (xa > 1 ? 0.95f : 1.15f) * tH);
                    Shake?.Invoke(0.25f);
                    NuocPulse?.Invoke(0.3f);
                });
            }
            if (d2) TachLocKet(foeBody, foeFeet, tH, T0 + 0.95f);
            return T0;
        }

        // dạng 2: lốc nước trùm cuốn đối thủ ~0,6 s rồi sụp thành toé lớn (nhịp trúng thứ ba). Chưa nhập khung lốc thì một cột nước lớn thay
        void TachLocKet(Vector2 foeBody, Vector2 foeFeet, float tH, float t0)
        {
            var Cc = foeFeet + new Vector2(0, 4);
            const float L = 0.62f;
            AtW(t0, () =>
            {
                Shake?.Invoke(0.4f);
                Ripple(Cc, 0.15f * tH, 0.9f * tH);
                bool loc = false;
                if (FbNuoc("loc_nuoc_bao"))
                {
                    float HB = LocBaoCao(Cc.y, tH);
                    System.Func<float, float> caoB = t => HB * EaseOut(t / 0.14f) * (1 - 0.3f * SmoothStep(L - 0.2f, L, t));
                    loc = LocNuocBao(t => Cc + new Vector2(0, LocBaoHa * caoB(t)), caoB, L, 0.5f, 1.8f, LocBaoGian, 0.06f, 0.2f, 16, "loc_nuoc_bao");
                }
                if (!loc) GCotPhun(foeFeet, 2.0f * tH);
                // nước bị cuốn vòng quanh thân
                Every(0, L - 0.1f, 22, x =>
                {
                    var q = Wave(Cc, Vector2.zero, 0.45f, 6, U(10, 14), Front, 1, 0.08f, 0, 0, 0.75f);
                    q.ph = U(0, 6.28f);
                    q.upd = (z, dt, sv) =>
                    {
                        float k = z.age / z.life, a = z.ph + 9f * z.age, R = (0.75f - 0.2f * k) * tH;
                        var np = Cc + new Vector2(R * Mathf.Cos(a), 0.3f * R * Mathf.Sin(a) - (0.2f + 0.9f * k) * tH);
                        z.vel = (np - z.pos) / Mathf.Max(dt, 1e-5f);
                        z.group = Mathf.Sin(a) < 0 ? Back : Front;
                    };
                });
            });
            AtW(t0 + L - 0.04f, () =>
            {
                Shake?.Invoke(0.6f);
                FlashScreen?.Invoke(FlashW);
                GSplash(foeBody, 1.2f, foeFeet.y, tH, Front, new Vector2(0, 1));
                GToe(foeFeet + new Vector2(0, 2), 1.5f * tH, Front);
                Puddle(foeFeet + new Vector2(0, 3), 36, 1.4f);
                NuocPulse?.Invoke(0.6f);
            });
        }
    }
}

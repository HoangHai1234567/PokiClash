// Bộ QUỶ ĐÁ (suất thach_nhan, tướng khởi đầu đảo Thổ; thay hình Thạch Giáp 2026-11-29: người dùng "đổi sang 1 dạng quỷ đá, làm bằng đất đá
// (tách chân tay ra kiểu spirit)", chọn concept A sa thạch cho dạng 1, B cho dạng 2). Rig tự dựng bằng AtomSpine (ArtGen/Spine/quy_da/,
// quy_da_1 / quy_da_2): đầu + thân đá, hai nắm đấm và hai bàn chân BAY RỜI; ghi chú ArtGen/Spine/inbox/quy_da_ghichu.md.
// Khối hạt dùng chung của bộ Thổ (HatTho.cs: To*), màu sa thạch + hổ phách. Đi đường "n_" (StageView.PreFx / AtkFx → PlayNuoc).
// - n_quy_dam1 / n_quy_dam (đòn thường; rig khai stay + far: nắm đấm gần phóng tới đấm như tên lửa rồi bay về): lúc nắm đấm chạm thân
//   (khung trúng) nổ đá, mảnh hổ phách văng theo hướng đấm, vòng bụi (dạng 2 nặng hơn).
// - n_quy_nen1 / n_quy_nen (chiêu mana: hai nắm đấm giơ cao rồi nện đất ở khung trúng): sỏi rơi lả tả lúc giơ; nện: chớp, vòng bụi, hố,
//   SÓNG CHẤN gai đá chạy dọc đất tới đối thủ, hất trúng; dạng 2 thêm mảnh hổ phách và một sóng thứ hai.
// - n_quy_bua1 / n_quy_bua (chiêu cuối: nắm đấm quay vòng dồn lực, chập trên đầu, búa đôi nện đất ở khung trúng): đá vụn, cát, hổ phách
//   bị hút xoắn lên hai nắm đấm, vòng co, rung dần; nện: chớp lớn, vòng bụi, hố, VẾT NỨT chạy tới đối thủ, CỘT SA THẠCH trồi quanh đối
//   thủ rồi cột lớn ngay dưới nó (dạng 1 ba cột, dạng 2 năm cột + mưa đá vụn). Trả giờ cột lớn.
using System;
using UnityEngine;

namespace PokiClash
{
    public sealed partial class HatLua
    {
        const float QuyBuaT = 1.3f; // giờ trúng (búa đôi chạm đất) của clip skill quy_da_1 / quy_da_2

        // ĐÒN THƯỜNG: nắm đấm tên lửa chạm thân
        public float NQuyDam(Vector2 casterFeet, float casterH, Vector2 foeFeet, Vector2 foeBody, float tH, float lead, int dang = 2)
        {
            bool d1 = dang == 1;
            float L = Mathf.Max(0.05f, lead), dir = foeFeet.x >= casterFeet.x ? 1 : -1, sc = tH / 150f;
            At(L, () =>
            {
                var c = foeBody + new Vector2(-dir * 0.16f * tH, 0.04f * tH);
                ToNo(c, foeFeet.y, tH, d1 ? 1.1f : 1.5f, ToSaThach, ToDa2, new Vector2(dir, 0));
                for (int i = 0; i < (d1 ? 2 : 4); i++)
                    ToPhaLe(c, new Vector2(dir * U(140, 280), -U(240, 420)) * sc, U(12, 18) * sc, U(5, 7) * sc, 0.45f);
                ToVong(foeFeet, (d1 ? 60 : 85) * sc);
                Shake?.Invoke(d1 ? 0.18f : 0.28f);
            });
            return L;
        }

        // CHIÊU MANA: nện đất, sóng chấn gai đá. Trả giờ sóng tới đối thủ
        public float NQuyNen(Vector2 casterFeet, float casterH, Vector2 foeFeet, Vector2 foeBody, float tH, float lead, int dang = 2)
        {
            bool d1 = dang == 1;
            float L = Mathf.Max(0.05f, lead), dir = foeFeet.x >= casterFeet.x ? 1 : -1, sc = tH / 150f, sH = casterH / 150f;
            const float Bay = 0.36f;
            var g = casterFeet + new Vector2(dir * 0.18f * casterH, 0);
            // lúc giơ nắm đấm: sỏi rơi lả tả từ trên cao
            Every(Mathf.Max(0, L - 0.5f), Mathf.Max(0.01f, L - 0.05f), 6, x =>
                ToSoi(casterFeet + new Vector2(U(-0.45f, 0.45f) * casterH, -U(0.8f, 1.1f) * casterH), new Vector2(U(-40, 40), 40) * sH, 2.4f * sH, ToDa2,
                    casterFeet.y + 3 * sH));
            At(L, () =>
            {
                ToChop(g + new Vector2(0, -0.08f * casterH), 0.36f * casterH, Front, 0.1f);
                ToVong(g, (d1 ? 90 : 115) * sH, 0.5f);
                ToHo(g, (d1 ? 30 : 38) * sH);
                for (int d = -1; d <= 1; d += 2)
                    ToCum(g + new Vector2(d * 30 * sH, -4 * sH), new Vector2(d * 90, -30) * sH, 12 * sH, 3);
                Shake?.Invoke(d1 ? 0.28f : 0.36f);
                ToSongChan(g + new Vector2(dir * 0.15f * casterH, -2), foeFeet + new Vector2(dir * 0.07f * tH, 2), Bay, sc, () =>
                {
                    ToNo(foeBody + new Vector2(-dir * 0.1f * tH, 14 * sc), foeFeet.y, tH, d1 ? 1.5f : 1.9f, ToDa, ToDa2, new Vector2(dir, 0));
                    if (!d1)
                        for (int i = 0; i < 4; i++)
                            ToPhaLe(foeFeet + new Vector2(U(-0.3f, 0.3f) * tH, -0.3f * tH), new Vector2(U(-200, 200), -U(300, 460)) * sc, U(14, 20) * sc,
                                U(5, 8) * sc, 0.5f);
                });
            });
            if (!d1) // dạng 2: sóng thứ hai nhỏ hơn, lệch nhịp
                At(L + 0.16f, () => ToSongChan(g + new Vector2(dir * 0.15f * casterH, 4), foeFeet + new Vector2(dir * 0.2f * tH, 6), Bay, sc * 0.75f, () =>
                {
                    Shake?.Invoke(0.2f);
                    ToVong(foeFeet, 70 * sc);
                }));
            return L + Bay;
        }

        // CHIÊU CUỐI: dồn lực trên đầu, búa đôi nện đất, vết nứt, cột sa thạch. Trả giờ cột lớn dưới đối thủ
        public float NQuyBua(Vector2 casterFeet, float casterH, Vector2 foeFeet, Vector2 foeBody, float tH, float lead, int dang = 2)
        {
            bool d1 = dang == 1;
            float L = Mathf.Max(0.4f, lead), k = L / QuyBuaT, dir = foeFeet.x >= casterFeet.x ? 1 : -1, sc = tH / 150f, sH = casterH / 150f;
            var tren = casterFeet + new Vector2(dir * 0.05f * casterH, -1.3f * casterH);   // hai nắm đấm chập trên đầu (clip ~0,7–1,15 s)
            if (tren.y < 30) tren.y = 30;
            Func<float, Vector2> dinh = _ => tren;
            Every(0.25f * k, (QuyBuaT - 0.12f) * k, x => 14 + 26 * x, x =>
            {
                float a = U(0, 6.28f);
                var p0 = casterFeet + new Vector2(Mathf.Cos(a) * U(0.5f, 0.9f) * casterH, U(-6, 4));
                float r = U(0, 1);
                ToHut(p0, dinh, U(0.32f, 0.42f), U(2.2f, 3.6f) * sH, r < 0.3f ? ToPhach : r < 0.65f ? ToCat : ToDa2, 2f);
            });
            foreach (float f in new[] { 0.35f, 0.6f, 0.85f })
                At(f * k, () => ToVongCo(dinh, 60 * sH, 0.3f * k, ToCat3));
            At(0.7f * k, () => Shake?.Invoke(0.1f));
            At(1.05f * k, () => Shake?.Invoke(0.14f));
            var nen = casterFeet + new Vector2(dir * 0.22f * casterH, 0);
            var dich = foeFeet + new Vector2(dir * 0.1f * tH, 2);
            const float Lan = 0.2f;
            At(L, () =>
            {
                ToChop(nen + new Vector2(0, -0.1f * casterH), 0.48f * casterH, Front, 0.12f);
                ToVong(nen, (d1 ? 110 : 140) * sH, 0.55f);
                ToHo(nen, (d1 ? 34 : 44) * sH);
                for (int d = -1; d <= 1; d += 2)
                    ToCum(nen + new Vector2(d * 34 * sH, -4 * sH), new Vector2(d * 110, -40) * sH, 14 * sH, 4, Front, 0, FbCatC);
                Shake?.Invoke(d1 ? 0.4f : 0.5f);
                ToNut(nen, dich, Lan, sc);
            });
            // cột sa thạch: hai bên (dạng 2 bốn cột) rồi cột lớn ngay dưới đối thủ; lớp TRƯỚC tướng (cột sau lưng bị che)
            float[] dx = d1 ? new[] { -0.62f, 0.62f, 0f } : new[] { -0.9f, 0.9f, -0.5f, 0.5f, 0f };
            int nc = dx.Length;
            float tTo = L + Lan + 0.3f;
            for (int i = 0; i < nc; i++)
            {
                int j = i;
                bool to = j == nc - 1;
                At(to ? tTo : L + Lan + 0.07f * j, () =>
                {
                    ToCot(foeFeet + new Vector2(dx[j] * tH, (to ? 2 : 4) * sc), (to ? (d1 ? 0.46f : 0.56f) : 0.26f) * tH, (to ? (d1 ? 1.4f : 1.7f) : 0.75f) * tH,
                        to ? 0.6f : 0.35f, Front, sc);
                    if (to)
                    {
                        ToNo(foeBody + new Vector2(0, 10 * sc), foeFeet.y, tH, d1 ? 2.0f : 2.5f, ToSaThach, ToDa2);
                        Shake?.Invoke(d1 ? 0.45f : 0.6f);
                    }
                    else
                    {
                        Shake?.Invoke(0.16f);
                        ToNo(foeFeet + new Vector2(dx[j] * tH, -0.45f * tH), foeFeet.y, tH, 0.65f, ToCat2, ToSaThach);
                    }
                });
            }
            if (!d1) // mưa đá vụn sau cột lớn
                Every(tTo + 0.05f, tTo + 0.6f, 14, x =>
                    ToSoi(foeFeet + new Vector2(U(-0.8f, 0.8f) * tH, -U(1.4f, 1.8f) * tH), new Vector2(U(-40, 40), U(200, 320)) * sc, U(3, 5) * sc,
                        U(0, 1) < 0.3f ? ToPhach : ToDa2, foeFeet.y + U(-6, 8) * sc));
            return tTo;
        }
    }
}

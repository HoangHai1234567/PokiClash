// CHIÊU ĐỔI MÀU từ bộ chiêu nước cho hệ khác (2026-11-25; người dùng: "giờ làm cho cả các hệ khác nữa nhé, phù hợp thì mới làm", chọn bốn
// việc: cầu ma xanh lục cho Mộc, chém lửa cho Viêm Đao, tia lửa năng lượng, cầu ma màu lửa).
//  - cầu ma đổi màu: HatNuocChieu.CauMaTheo (prefab gốc MagicWater_OrbLoop, material theo hệ), gọi từ HatDa (Gạc Đá), HatLoc (Lộc Phong),
//    HatRua (Hỏa Quy);
//  - tia lửa năng lượng: HatNhan.TiaMatFb dùng ELaser bảng lửa (Hỏa Nhãn; Tiểu Quỷ Lava đổi chiêu mana sang "tia_mat" bắn từ mũi giáo);
//  - chém lửa: NDaoLien (2026-12-01 chuyển sang HatDao.cs cùng chiêu mana mới của Viêm Đao, làm lại cho mạnh hơn).
using UnityEngine;

namespace PokiClash
{
    public sealed partial class HatLua
    {
        // VỠ CẦU MA MÀU LỬA (2026-11-25, người dùng xem chiêu cuối Hỏa Quy: "nổ cũng không đúng lắm": cầu xoáy biến mất rồi chỉ có nổ lửa
        // thường, không ăn với quả cầu): cùng bố cục vụ vỡ cầu ma thủy (MaNo) đổi bảng lửa, bỏ phần nước (toé, giọt, vũng): quầng chớp hai lớp,
        // chớp tròn + chớp hướng, vòng sóng nở, ba lưỡi liềm xoáy văng (như dải bay vòng của cầu bị bung), vòng chạm đất. Nổ lửa cũ gọi ngay sau.
        void HoaCauMaNo(Vector2 c, Vector2 foeFeet, float tH, float sc)
        {
            if (!NuocShaderOn) return;
            const int pal = HatNuocFx.PalLua;
            float sd = NSeed();
            // quầng chớp: cả hai lớp tông cam đỏ (tông sáng kem-hổ phách của MaNo thành đĩa đào nhạt trùm đối thủ, lần chụp đầu), lớp trước nhỏ, ngắn
            NP(Front, 0.3f, (q, a) =>
            {
                float k = a / 0.3f;
                NQuang(Back, 5.0f, c, Mathf.Lerp(0.9f, 1.4f, EaseOut(k)) * tH * sc, 0.5f * (1 - k), 1.5f, 1, 0.2f, sd + 20, pal);
                if (a < 0.2f)
                    NQuang(Front, 6.68f, c, Mathf.Lerp(0.4f, 0.8f, EaseOut(a / 0.2f)) * tH * sc, 0.7f * (1 - a / 0.2f), 1.4f, 1, 0.25f, sd + 21, pal);
            });
            NFbPhat(Front, 6.6f, c, Vector2.zero, 0.15f, NFb.ChopTron, 1.1f * tH * sc, 1.8f * tH * sc, U(0, 360), 0.3f, 0.22f, 0, false, 0, 0, 0, 0, null, 0.8f,
                pal);
            NFbPhat(Front, 6.55f, c, Vector2.zero, 0.16f, NFb.ChopHuong, 1.3f * tH * sc, 1.9f * tH * sc, U(0, 360), 0.3f, 0.15f, 0, false, 0, 0, 0, 0, null,
                0.8f, pal);
            NP(Front, 0.4f, (q, a) =>
            {
                float k = a / 0.4f, rr = Mathf.Lerp(0.4f, 1.5f, EaseOut(k)) * tH * sc;
                NFbS(Front, 6.3f, c, 2 * rr, 1.8f * rr, 0, NFb.ChamDat, 2 + 10 * k, 0.3f, 1, sd + 2, 0.3f, 2, false, pal);
            });
            for (int j = 0; j < 3; j++)
                NFbPhat(Front, 6.4f, c, Vector2.zero, U(0.3f, 0.4f), NFb.ChemVong, 0.8f * tH * sc, 1.9f * tH * sc, U(0, 360), 0.3f, 0.1f, 0, U(0, 1) < 0.5f, 0, 0,
                    (U(0, 1) < 0.5f ? -1 : 1) * U(220, 360), 0, null, 0.8f, pal);
            NFbPhat(Floor, 2.1f, foeFeet + new Vector2(0, 2), Vector2.zero, 0.7f, NFb.ChamDat, 0.6f * tH * sc, 2.3f * tH * sc, 0, 0.3f, 0, 1, false, 0, 0, 0,
                0.32f, null, 0.8f, pal);
        }
    }
}

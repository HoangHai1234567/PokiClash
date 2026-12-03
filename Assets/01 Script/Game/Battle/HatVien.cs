// SƠN VIÊN (suất phu_van, ải 20 đảo Thổ; vượn núi đá bốn tay, rig quy_nui_1 cho CẢ HAI DẠNG; ArtGen/Spine/quy_nui_rig.py, ghi chú
// ArtGen/Spine/inbox/quy_nui_ghichu.md mục 5). Bản 2 (2026-12-01), người dùng thử ở màn thử chiêu:
//   - "đánh thường phải NHẢY ra chỗ địch mới đánh": rig attack nay nhún → nhảy tới (quãng lao trên xương move, game nắn đỉnh lao vào 72 %
//     quãng) → đáp → ba cú → nhảy về. Ở đây: bụi lúc bật, đáp (bụi, vòng, rung), ba cú trúng, bụi lúc nhảy về và đáp ở chỗ cũ.
//   - "chiêu mana fx hơi nhỏ chưa đủ đã": nện đất to hơn (chớp, hai vòng sóng, hố, nứt toả, bụi lớn, đá văng), sóng chấn là bức tường GAI
//     ĐÁ cao dần chạy dọc vết nứt tới đối thủ, tới nơi bùng một cụm gai lớn quanh chân nó (dạng 2 thêm dư chấn).
//   - "chiêu cuối không có animation ném đá nhìn hơi cụ, chưa đủ độ epic": rig skill nay ôm tảng → nện đất xé đá hai cú → bốn tay nâng,
//     kéo ra sau đầu, ngả lưng → VỤT qua đỉnh đầu → rời tay ở trước-trên (1,84 s) → quá đà nện đất. Tảng (vẽ ở lớp SAU tướng lúc còn ôm để
//     bàn tay, nắm đấm đè lên vành đá) bám đúng tâm đo trên rig (bảng VnTang), lớn theo nhịp đập; đá xé từ đất bay vồng nhập tảng ở hai cú
//     nện; nén 1–2 khung rồi chớp lúc buông; bay THẲNG, nhanh (~9 chiều cao người ném mỗi giây), vệt khói đuôi; vỡ: nổ đá, dăm lớn, bụi cuộn,
//     hai vòng sóng, hố, nứt toả, gai đá trồi quanh chỗ nện, mưa đá nhỏ.
//   - "dạng 1 và dạng 2 không khác nhau mấy": hai dạng vẫn CHUNG rig quy_nui_1 (hình dạng mới cần người dùng duyệt concept), chỉ khác cỡ
//     (heroes.json 0,71 / 0,91). Hiệu ứng tách theo dạng: mã *1 (dạng 1) nhỏ, ít hơn; dạng 2 tảng to hơn 1,18 lần, sóng chấn chín gai hai
//     hàng cao hơn, cụm gai cuối có dư chấn, vỡ tảng nhiều dăm, mưa đá dày hơn, thêm cụm gai trồi quanh chỗ nện.
// Mã (StageView.ThoFx / ThoAtk → HatNuoc.PlayNuoc): n_vien_dam (đòn thường, cả hai dạng), n_vien_chan1 / n_vien_chan (mana dạng 1 / 2),
// n_vien_tang1 / n_vien_tang (chiêu cuối dạng 1 / 2). Mốc ba cú đánh thường dùng chung HatTho.VienDam (HatLua.ThoNhip đọc để đối thủ chớp
// + giật ở hai cú đầu). Hàm cũ NVienDam / NVienChan / NVienTang ở HatTho.cs giữ nguyên, không còn được gọi.
// DẠNG 1 MỚI (2026-12-01): Sơn Viên Nhi có rig riêng quy_nui_non (vượn đá non HAI tay, con gốc monster_3421; ArtGen/Spine/quy_nui_non_rig.py,
// ghi chú inbox/quy_nui_non_ghichu.md). Ba clip đánh / chiêu dựng CÙNG NHỊP dạng 2 (đòn thường 0,22 / 0,50 / 0,60 / 0,86 / 1,18 / 1,40 / 1,66;
// mana nện 0,72; chiêu cuối tụ 0,15 → 1,10, nện 0,50 / 0,82, nâng 1,02, gồng 1,46 → 1,66, buông 1,84, quá đà 2,04) nên dùng chung mọi mốc giờ;
// chỉ CHỖ khác: dạng 1 dùng VnChan1 (mana), VnTang1 / VnDamR1 / VnDamL1 / VnTayR1 / VnTayL1 (chiêu cuối) đo trên rig quy_nui_non
// (`quy_nui_non_rig.py bang`). Đòn thường n_vien_dam giữ chung (quãng lao rig dạng 1 cũng 0,583 / 0,620 chiều cao; cú 3 hai nắm đấm đập xuống).
// Mọi mốc là giây clip của rig, co giãn theo lead (giờ trúng clip game dùng); điểm trên rig đo bằng `quy_nui_rig.py bang` (đơn vị chiều cao
// game, x về phía đối thủ, y lên, gốc ở chân). Đổi clip thì chạy lại lệnh đó và chép bảng xuống đây.
using System;
using UnityEngine;

namespace PokiClash
{
    public sealed partial class HatLua
    {
        // ---- đòn thường (rig attack): nhún 0 → 0,22, bay 0,22 → 0,50, ba cú HatTho.VienDam, nhảy về 1,40 → 1,66
        const float VnBat = 0.22f, VnDap = 0.50f, VnVe0 = 1.40f, VnVe1 = 1.66f;
        const float VnDapLao = 0.94f;                      // quãng lao lúc đáp / đỉnh lao (rig: move 0,583 / 0,620 chiều cao)
        // ---- chiêu cuối (rig skill)
        const float VnTu0 = 0.15f, VnTu1 = 1.10f, VnNen1 = 0.50f, VnNen2 = 0.82f, VnNang0 = 1.02f, VnGong0 = 1.46f, VnGong1 = 1.66f;
        const float VnSkill = 1.84f, VnDapTay = 2.04f;
        static readonly Vector2 VnDamR = new Vector2(-0.43f, 0f), VnDamL = new Vector2(0.42f, 0f);         // hai nắm đấm trước chống đất (nện xé đá)
        static readonly Vector2 VnTayR = new Vector2(-0.09f, 0f), VnTayL = new Vector2(0.77f, 0f);         // hai nắm đấm nện đất phía trước sau khi buông
        // tâm tảng đá (xương mieng) clip skill, 0,12 → 1,84 s bước 0,04 (44 điểm; điểm cuối = chỗ rời tay)
        static readonly Vector2[] VnTang = { new Vector2(0.093f, 1.042f), new Vector2(0.093f, 1.042f), new Vector2(0.092f, 1.044f), new Vector2(0.088f, 1.047f), new Vector2(0.084f, 1.051f), new Vector2(0.078f, 1.055f), new Vector2(0.073f, 1.059f), new Vector2(0.067f, 1.064f), new Vector2(0.062f, 1.068f), new Vector2(0.061f, 1.071f), new Vector2(0.062f, 1.074f), new Vector2(0.058f, 1.080f), new Vector2(0.055f, 1.086f), new Vector2(0.055f, 1.091f), new Vector2(0.054f, 1.096f), new Vector2(0.054f, 1.101f), new Vector2(0.054f, 1.106f), new Vector2(0.057f, 1.110f), new Vector2(0.059f, 1.114f), new Vector2(0.056f, 1.121f), new Vector2(0.052f, 1.128f), new Vector2(0.051f, 1.134f), new Vector2(0.051f, 1.140f), new Vector2(0.048f, 1.146f), new Vector2(0.033f, 1.154f), new Vector2(0.002f, 1.163f), new Vector2(-0.043f, 1.173f), new Vector2(-0.098f, 1.184f), new Vector2(-0.159f, 1.196f), new Vector2(-0.219f, 1.206f), new Vector2(-0.274f, 1.214f), new Vector2(-0.319f, 1.218f), new Vector2(-0.351f, 1.219f), new Vector2(-0.366f, 1.218f), new Vector2(-0.370f, 1.218f), new Vector2(-0.382f, 1.215f), new Vector2(-0.402f, 1.210f), new Vector2(-0.422f, 1.204f), new Vector2(-0.434f, 1.201f), new Vector2(-0.403f, 1.211f), new Vector2(-0.304f, 1.236f), new Vector2(-0.150f, 1.255f), new Vector2(0.073f, 1.253f), new Vector2(0.381f, 1.211f) };
        const float VnTangT0 = 0.12f, VnTangDt = 0.04f;
        // ---- DẠNG 1 (rig quy_nui_non hai tay): cùng mốc giờ, chỗ đo trên rig dạng 1 (`quy_nui_non_rig.py bang`), x về phía đối thủ, y lên, gốc ở chân
        static readonly Vector2 VnChan1 = new Vector2(0.226f, 0f);                                            // mana: giữa hai nắm đấm nện đất (dạng 2: HatTho.VienNen)
        static readonly Vector2 VnDamR1 = new Vector2(-0.267f, 0f), VnDamL1 = new Vector2(0.234f, 0f);    // chiêu cuối: hai nắm đấm nện xé đá (gần / xa)
        static readonly Vector2 VnTayR1 = new Vector2(0.244f, 0f), VnTayL1 = new Vector2(0.365f, 0f);     // chiêu cuối: hai nắm đấm nện đất sau khi buông
        // tâm tảng đá dạng 1 (xương mieng) clip skill, 0,12 → 1,84 s bước 0,04 (44 điểm; điểm cuối = chỗ rời tay): ngồi trên vương miện lúc tụ, hai tay
        // ôm vành, ngả ra sau đầu, vụt qua đỉnh đầu, rời tay ở trước – trên
        static readonly Vector2[] VnTang1 = { new Vector2(0.059f, 1.045f), new Vector2(0.059f, 1.045f), new Vector2(0.062f, 1.046f), new Vector2(0.068f, 1.046f), new Vector2(0.076f, 1.045f), new Vector2(0.084f, 1.044f), new Vector2(0.091f, 1.044f), new Vector2(0.095f, 1.045f), new Vector2(0.097f, 1.049f), new Vector2(0.104f, 1.039f), new Vector2(0.109f, 1.010f), new Vector2(0.083f, 1.045f), new Vector2(0.076f, 1.060f), new Vector2(0.077f, 1.068f), new Vector2(0.083f, 1.073f), new Vector2(0.091f, 1.074f), new Vector2(0.095f, 1.071f), new Vector2(0.106f, 1.058f), new Vector2(0.108f, 1.073f), new Vector2(0.082f, 1.110f), new Vector2(0.074f, 1.126f), new Vector2(0.068f, 1.141f), new Vector2(0.041f, 1.175f), new Vector2(0.033f, 1.190f), new Vector2(0.024f, 1.202f), new Vector2(0.005f, 1.212f), new Vector2(-0.025f, 1.218f), new Vector2(-0.068f, 1.224f), new Vector2(-0.119f, 1.229f), new Vector2(-0.175f, 1.231f), new Vector2(-0.224f, 1.233f), new Vector2(-0.264f, 1.233f), new Vector2(-0.293f, 1.233f), new Vector2(-0.309f, 1.232f), new Vector2(-0.313f, 1.231f), new Vector2(-0.327f, 1.225f), new Vector2(-0.350f, 1.216f), new Vector2(-0.372f, 1.205f), new Vector2(-0.386f, 1.198f), new Vector2(-0.373f, 1.205f), new Vector2(-0.262f, 1.251f), new Vector2(-0.073f, 1.294f), new Vector2(0.158f, 1.286f), new Vector2(0.400f, 1.200f) };

        // ================= ĐÒN THƯỜNG: nhảy tới, liên hoàn ba đấm, nhảy về =================
        public float NVienNhay(Vector2 casterFeet, float casterH, Vector2 foeFeet, Vector2 foeBody, float tH, float lead)
        {
            float L = Mathf.Max(0.05f, lead), k = L / VienDam[2], dir = foeFeet.x >= casterFeet.x ? 1 : -1, sc = tH / 150f, sH = casterH / 150f;
            var dap = casterFeet + (foeFeet - casterFeet) * (0.72f * VnDapLao);   // chỗ đáp (AolaSticker.Lunge: đỉnh lao ở 72 % quãng)
            At(VnBat * k, () =>                                                  // bật khỏi đất: bụi tung ngược hướng nhảy
            {
                ToVong(casterFeet, 60 * sH, 0.35f);
                for (int d = -1; d <= 1; d += 2)
                    ToCum(casterFeet + new Vector2(d * 0.22f * casterH, -4 * sH), new Vector2(-dir * U(60, 110) + d * 30, -U(20, 40)) * sH, 10 * sH, 3,
                        d < 0 ? Back : Front, 0, FbBuiC);
            });
            At(VnDap * k, () =>                                                  // đáp: nặng, đất rung, bụi bè ra hai bên
            {
                ToVong(dap, 90 * sH, 0.45f);
                ToHo(dap, 28 * sH, 0.5f);
                for (int d = -1; d <= 1; d += 2)
                    ToCum(dap + new Vector2(d * 0.28f * casterH, -4 * sH), new Vector2(d * U(80, 120), -U(25, 45)) * sH, 12 * sH, 3, d < 0 ? Back : Front, 0, FbBuiC);
                for (int i = 0; i < 2; i++)
                    ToSoiCum(dap + new Vector2(U(-0.3f, 0.3f) * casterH, -4 * sH), new Vector2(U(-140, 140), -U(220, 340)) * sH, U(2.6f, 3.6f) * sH, ToDa, ToDa2,
                        dap.y + U(-2, 6) * sH, (i & 1) == 0 ? Front : Back);
                Shake?.Invoke(0.16f);
                Nhip?.Invoke("dap", 0.8f, 1f);
            });
            for (int i = 0; i < 3; i++)
            {
                int j = i;
                At(VienDam[j] * k, () =>
                {
                    if (j < 2)                                                   // cú 1 đấm thẳng, cú 2 móc: chớp + dăm toé theo hướng đấm
                    {
                        ToNo(foeBody + new Vector2(-dir * 0.12f * tH, U(-0.08f, 0.04f) * tH), foeFeet.y, tH, 0.8f + 0.15f * j, ToDa, ToDa2, new Vector2(dir, 0));
                        Shake?.Invoke(0.12f);
                        Nhip?.Invoke("dam", 0.75f, U(0.95f, 1.08f));
                        return;
                    }
                    // cú 3: hai tay phụ đập từ trên xuống: nổ đá chúc xuống, đất dưới chân đối thủ vỡ: vòng sóng, hố, nứt, bụi cuộn sau lưng nó
                    ToNo(foeBody + new Vector2(-dir * 0.08f * tH, -0.06f * tH), foeFeet.y, tH, 1.7f, ToDa, ToPhach, new Vector2(dir, 0.8f));
                    ToVong(foeFeet, 100 * sc, 0.5f);
                    ToHo(foeFeet, 34 * sc);
                    for (int m = -1; m <= 1; m += 2)
                        ToNut(foeFeet + new Vector2(m * 0.12f * tH, 2 * sc), foeFeet + new Vector2(m * 0.75f * tH, U(-6, 8) * sc), 0.12f, sc);
                    if (HasFb("khoi"))
                        FbBui(foeFeet + new Vector2(-dir * 0.1f * tH, 0), new Vector2(-dir * 20, -20) * sc, 0.62f * tH, Back, FbBuiC, 1.3f, 0.92f, 1);
                });
            }
            At(VnVe0 * k, () => ToCum(dap + new Vector2(0, -4 * sH), new Vector2(dir * U(50, 90), -U(20, 40)) * sH, 10 * sH, 3, Back, 0, FbBuiC));
            At(VnVe1 * k, () =>                                                  // đáp ở chỗ cũ
            {
                ToVong(casterFeet, 70 * sH, 0.4f);
                for (int d = -1; d <= 1; d += 2)
                    ToCum(casterFeet + new Vector2(d * 0.25f * casterH, -4 * sH), new Vector2(d * U(60, 90), -U(15, 30)) * sH, 9 * sH, 2, d < 0 ? Back : Front, 0, FbBuiC);
                Nhip?.Invoke("dap", 0.5f, 1.1f);
            });
            return L;
        }

        // ================= CHIÊU MANA: nện đất, sóng chấn gai đá, cụm gai bùng dưới chân đối thủ =================
        // dang: 1 (mã n_vien_chan1) / 2 (n_vien_chan). Trả giây tới lúc trúng (sóng chấn tới đối thủ).
        public float NVienChan2(Vector2 casterFeet, float casterH, Vector2 foeFeet, Vector2 foeBody, float tH, float lead, int dang)
        {
            bool d2 = dang >= 2;
            float L = Mathf.Max(0.05f, lead), k = L / VienCast, dir = foeFeet.x >= casterFeet.x ? 1 : -1, sc = tH / 150f, sH = casterH / 150f;
            float tb = d2 ? 0.40f : 0.36f;
            // gồng (hai nắm đấm quá đầu): đất dưới chân rung, sỏi nảy lên, bụi mỏng
            Every(0.30f * k, L - 0.02f, x => d2 ? 22 : 14, x =>
            {
                var p0 = casterFeet + new Vector2(U(-0.6f, 0.6f) * casterH, U(-3, 5) * sH);
                ToSoi(p0, new Vector2(U(-30, 30), -U(110, 210)) * sH, U(1.6f, 2.8f) * sH, U(0, 1) < 0.5f ? ToDa : ToDa2, p0.y);
            });
            At(0.42f * k, () => ToVong(casterFeet, 70 * sH, 0.4f));
            At(L, () =>
            {
                var m = ToSan(casterFeet, casterH, dir, d2 ? VienNen : VnChan1);
                var g = new Vector2(m.x, casterFeet.y);
                ToChop(new Vector2(m.x, casterFeet.y - 0.1f * casterH), (d2 ? 0.46f : 0.38f) * casterH, Front, 0.12f);
                ToVong(g, (d2 ? 140 : 115) * sH, 0.55f);
                At(0.08f, () => ToVong(g, (d2 ? 200 : 160) * sH, 0.5f));
                ToHo(g, (d2 ? 46 : 38) * sH, 1.1f);
                int nn = d2 ? 4 : 3;
                for (int i = 0; i < nn; i++)                                    // nứt toả quanh chỗ nện
                {
                    float a = (i + 0.5f) / nn * Mathf.PI + U(-0.2f, 0.2f);
                    ToNut(g, g + new Vector2(Mathf.Cos(a) * 0.55f * casterH, Mathf.Sin(a) * 0.08f * casterH), 0.1f, sH);
                }
                for (int d = -1; d <= 1; d += 2)                                // bụi lớn bè hai bên
                {
                    if (HasFb("khoi"))
                        FbBui(g + new Vector2(d * 0.32f * casterH, 0), new Vector2(d * U(60, 100), -U(25, 45)) * sH, (d2 ? 0.55f : 0.45f) * casterH, d < 0 ? Back : Front,
                            FbBuiC, 1.3f, 0.92f, 1);
                    else
                        ToCum(g + new Vector2(d * 30 * sH, -4 * sH), new Vector2(d * 90, -30) * sH, 13 * sH, 3);
                }
                int ns = d2 ? 6 : 4;
                for (int i = 0; i < ns; i++)                                    // đá văng
                    ToSoiCum(g + new Vector2(U(-0.25f, 0.25f) * casterH, -4 * sH), new Vector2(U(-200, 200), -U(320, 520)) * sH, U(3f, 4.4f) * sH, ToDa, ToDa2,
                        casterFeet.y + U(-2, 8) * sH, (i & 1) == 0 ? Front : Back);
                Shake?.Invoke(d2 ? 0.42f : 0.34f);
                var a0 = g + new Vector2(dir * 0.18f * casterH, -2);
                var b0 = foeFeet + new Vector2(-dir * 0.40f * tH, 2);             // tường gai dừng trước mặt đối thủ (gai cao nhất không che chân nó)
                VnSongChan(a0, b0, tb, tH, sc, d2 ? 9 : 7, d2 ? 0.34f : 0.26f, d2 ? 0.80f : 0.58f, d2, () => VnGaiBung(foeFeet, foeBody, tH, dir, sc, d2));
            });
            return L + tb;
        }

        // sóng chấn: n cụm gai đá (khung gai sắt nhuộm đá nâu be) trồi nối nhau dọc vết nứt chạy từ a tới b trong tb giây, cao dần h0 → h1 (theo
        // chiều cao đối thủ), so le hai bên đường, lật xen kẽ; doi: thêm hàng gai nhỏ lệch pha phía sau. Mỗi cụm: bụi, sỏi; tiếng "gai" cách một.
        void VnSongChan(Vector2 a, Vector2 b, float tb, float tH, float sc, int n, float h0, float h1, bool doi, Action toi)
        {
            ToNut(a, b, tb, sc);
            bool fb = HasFb("gai_sat");
            for (int i = 0; i < n; i++)
            {
                float f = (i + 1f) / n;
                int ii = i;
                bool cuoi = i == n - 1;
                At(tb * f, () =>
                {
                    var c = Vector2.Lerp(a, b, f);
                    float so = (ii & 1) == 0 ? -1 : 1, h = Mathf.Lerp(h0, h1, f) * tH * U(0.9f, 1.1f);
                    if (fb)
                    {
                        FbGai(c + new Vector2(U(-5, 5), so * 5) * sc, h, Front, FbDaNau, 0.07f, 0.12f, 0.18f, (ii & 2) == 0, U(-8, 8), to: "gai_vien");
                        if (doi)
                            FbGai(c + new Vector2(U(-10, 10), -so * 7) * sc, 0.58f * h, Back, FbDaNau, 0.07f, 0.1f, 0.16f, (ii & 2) != 0, U(-16, 16), to: "gai_vien");
                    }
                    else
                        VnGaiCu(c, h, 0.4f * h, Front);
                    ToBuiFb(c + new Vector2(0, -3 * sc), new Vector2(U(-30, 30), -40) * sc, 0.45f, 6 * sc, 12 * sc, Back, null, FbBuiC, 0.7f, 1.2f, true);
                    if ((ii & 1) == 1) ToSoi(c, new Vector2(U(-140, 140), -U(220, 340)) * sc, U(2.4f, 3.6f) * sc, ToDa2, c.y + 3 * sc);
                    if ((ii & 1) == 0) Nhip?.Invoke("gai", 0.3f + 0.3f * f, U(0.95f, 1.15f));
                    if (cuoi) toi?.Invoke();
                });
            }
        }

        // cụm gai bùng dưới chân đối thủ khi sóng chấn tới: gai giữa SAU lưng nó (ló lên trên vai), hai gai bên ở lớp TRƯỚC nghiêng ra ngoài (không
        // che giữa thân), dạng 2 thêm hai gai nhỏ xa hơn và dư chấn 0,18 s sau; nổ đá, bụi cuộn, vòng sóng, hố, nứt
        void VnGaiBung(Vector2 foeFeet, Vector2 foeBody, float tH, float dir, float sc, bool d2)
        {
            bool fb = HasFb("gai_sat");
            void Gai(Vector2 chan, float h, int g, float ang, bool lat)
            {
                chan.x = VnTrongSan(chan.x, h);
                if (fb) FbGai(chan, h, g, FbDaNau, 0.08f, d2 ? 0.42f : 0.34f, 0.2f, lat, ang, to: "gai_vien");
                else VnGaiCu(chan, h, 0.36f * h, g);
            }
            Gai(foeFeet + new Vector2(dir * 0.1f * tH, 2 * sc), (d2 ? 1.45f : 1.15f) * tH, Back, dir * 6, dir < 0);
            float ra = d2 ? 0.78f : 0.70f;                                      // khung gai rộng ~1,1 lần cao: mép trong vẫn ngoài thân
            Gai(foeFeet + new Vector2(-ra * tH, 4 * sc), (d2 ? 0.95f : 0.72f) * tH, Front, 18, false);
            Gai(foeFeet + new Vector2(ra * tH, 4 * sc), (d2 ? 0.95f : 0.72f) * tH, Front, -18, true);
            if (d2)
            {
                Gai(foeFeet + new Vector2(-0.98f * tH, 6 * sc), 0.5f * tH, Front, 28, true);
                Gai(foeFeet + new Vector2(0.98f * tH, 6 * sc), 0.5f * tH, Front, -28, false);
            }
            ToNo(foeBody + new Vector2(0, 0.05f * tH), foeFeet.y, tH, d2 ? 2.3f : 1.8f, ToDa, ToPhach, new Vector2(dir, 0));
            if (HasFb("khoi"))
                FbBui(foeFeet + new Vector2(-dir * 0.12f * tH, 0), new Vector2(-dir * 20, -20) * sc, (d2 ? 1.1f : 0.9f) * tH, Back, FbBuiC, 1.1f, 0.92f, 1);
            ToVong(foeFeet, (d2 ? 140 : 115) * sc, 0.6f);
            ToHo(foeFeet, (d2 ? 46 : 38) * sc);
            for (int i = 0; i < (d2 ? 3 : 2); i++)
            {
                float a = (i + 0.5f) / (d2 ? 3 : 2) * Mathf.PI + U(-0.2f, 0.2f);
                ToNut(foeFeet, foeFeet + new Vector2(Mathf.Cos(a) * 0.8f * tH, Mathf.Sin(a) * 0.1f * tH), 0.12f, sc);
            }
            Shake?.Invoke(d2 ? 0.3f : 0.22f);
            if (!d2) return;
            At(0.18f, () =>                                                      // dư chấn
            {
                ToVong(foeFeet, 200 * sc, 0.5f);
                Gai(foeFeet + new Vector2(-0.38f * tH, 1 * sc), 0.72f * tH, Back, 10, true);
                Gai(foeFeet + new Vector2(0.38f * tH, 1 * sc), 0.72f * tH, Back, -10, false);
                ToNo(foeBody + new Vector2(U(-0.1f, 0.1f) * tH, -0.1f * tH), foeFeet.y, tH, 0.8f, ToDa, ToDa2);
                Nhip?.Invoke("gai", 0.6f, 0.9f);
            });
        }

        // chân cụm gai cao h kẹp trong sân (StageView.SW; khung gai rộng ~1,1 lần cao, vẽ quanh chân): đối thủ đứng gần mép thì gai xa không lòi ra
        static float VnTrongSan(float x, float h) => Mathf.Clamp(x, 0.45f * h, StageView.SW - 0.45f * h);

        // gai đá dự phòng (chưa nhập khung gai_sat): mảng liền viền mực, trồi 0,08 s, giữ, lún (như gai sóng chấn cũ)
        void VnGaiCu(Vector2 chan, float h, float w, int group)
        {
            var q = new P { pos = chan, life = 0.5f, group = group, sz = h, wd = 0.5f * w, hgt = U(-0.1f, 0.1f) * w, R0 = U(0.6f, 0.9f), seed = rng.Next(3) };
            q.draw = (z, k, buf) =>
            {
                float g = Mathf.Min(1, k / 0.16f) * (1 - Mathf.Max(0, k - 0.6f) / 0.4f);
                if (g < 0.05f) return;
                int s0 = mp.Count;
                mp.Add(z.pos + new Vector2(-z.wd, 0));
                mp.Add(z.pos + new Vector2(-z.wd * 0.5f, -z.sz * z.R0 * g));
                mp.Add(z.pos + new Vector2(z.hgt, -z.sz * g));
                mp.Add(z.pos + new Vector2(z.wd * 0.6f, -z.sz * 0.7f * g));
                mp.Add(z.pos + new Vector2(z.wd, 0));
                MSolid(z.group, 24, s0, 5, z.seed == 0 ? ToDa2 : z.seed == 1 ? ToDa : ToDa3, 1, 2.2f);
            };
            Add(q);
        }

        // ================= CHIÊU CUỐI: tụ tảng đá khổng lồ, nện xé đá, bốn tay nâng, vụt ném, vỡ =================
        // dang: 1 (n_vien_tang1) / 2 (n_vien_tang). Trả giây tới lúc tảng chạm đối thủ.
        public float NVienTang2(Vector2 casterFeet, float casterH, Vector2 foeFeet, Vector2 foeBody, float tH, float lead, int dang)
        {
            bool d2 = dang >= 2;
            float L = Mathf.Max(0.5f, lead), k = L / VnSkill, dir = foeFeet.x >= casterFeet.x ? 1 : -1, sc = tH / 150f, sH = casterH / 150f;
            float t0 = T, to = d2 ? 1.18f : 1f;
            var bangTang = d2 ? VnTang : VnTang1;                               // dạng 1: rig riêng quy_nui_non (hai tay ôm tảng)
            var damNen = d2 ? new[] { VnDamR, VnDamL } : new[] { VnDamR1, VnDamL1 };
            var tayNen = d2 ? new[] { VnTayR, VnTayL } : new[] { VnTayR1, VnTayL1 };
            // bán kính (tay rig ôm vành tảng dạng 1: 0,12 → 0,34 chiều cao; dạng 2 to hơn nên tay lọt vào trong vành): lớn theo NHỊP ĐẬP, mỗi cú
            // nện phình một nhịp, 0,06 s trước lúc buông NÉN lại (người dùng 2026-11-18: tụ cầu theo nhịp, nén 1–2 khung rồi chớp)
            Func<float, float> rLuc = t =>
            {
                float tc = t / k, u = Mathf.Clamp01((tc - VnTu0) / (VnTu1 - VnTu0));
                float nhip = 1 + 0.05f * Mathf.Sin(u * u * 30) * (1 - 0.4f * u);
                nhip += 0.07f * (Mathf.Exp(-Mathf.Pow((tc - VnNen1 - 0.05f) / 0.06f, 2)) + Mathf.Exp(-Mathf.Pow((tc - VnNen2 - 0.05f) / 0.06f, 2)));
                float nen = t > L - 0.06f && t < L ? 0.86f : 1;
                return (0.12f + 0.22f * Mathf.Pow(u, 1.3f)) * nhip * nen * to * casterH;
            };
            Func<float, Vector2> tam = t =>
            {
                var p = ToSan(casterFeet, casterH, dir, ToDiem(bangTang, VnTangT0, VnTangDt, t / k));
                p.y = Mathf.Max(p.y, rLuc(t) + 6);                              // không vượt mép trên sân
                return p;
            };
            int seed = rng.Next(4);
            At(VnTu0 * k, () =>
            {
                // tảng ở lớp SAU tướng: bàn tay phụ, nắm đấm trước của rig đè lên vành đá (thấy tay ôm đá; vẽ đè lên tay thì mất cảm giác cầm)
                var tang = new P { pos = tam(VnTu0 * k), life = L - VnTu0 * k, group = Back, seed = seed, crust = true, ph = 44 };
                tang.upd = (q, dt, s) =>
                {
                    float t = s.T - t0, tc = t / k;
                    q.sz = rLuc(t);
                    q.pos = tam(t);
                    q.vel = Vector2.zero;
                    float run = tc > VnGong0 && tc < VnGong1 ? 4 * Mathf.Sin(t * 95) : 0;   // gồng giữ trên đỉnh: tảng run
                    q.ang = 8 * Mathf.Sin(t * 3) + run;
                };
                tang.draw = DrawTang;
                Add(tang);
            });
            // đá vụn, bụi từ mặt đất bay vồng lên nhập tảng, dày dần tới lúc tảng đủ lớn; vòng co về tảng theo nhịp
            Every((VnTu0 + 0.05f) * k, VnGong0 * k, x => (14 + 24 * x) * (d2 ? 1.4f : 1f), x =>
            {
                var p0 = casterFeet + new Vector2(dir * U(-0.75f, 0.5f) * casterH, U(-6, 4) * sH);
                ToHut(p0, s => tam(s - t0), U(0.34f, 0.44f), U(3.2f, 6f) * sH, U(0, 1) < 0.5f ? ToDa : ToDa2, 2f, 40 * sH);
                if (U(0, 1) < 0.3f)
                    ToBuiFb(p0, new Vector2(U(-30, 30), -40) * sH, 0.5f, 5 * sH, 10 * sH, Back, null, FbBuiC, 0.4f, 1.3f, true);
            });
            foreach (float f in new[] { 0.3f, 0.6f, 0.9f })
                At((VnTu0 + (VnTu1 - VnTu0) * f) * k, () => ToVongCo(s => tam(s - t0), 1.9f * rLuc(T - t0), 0.34f * k, ToCat3, 0.8f));
            // hai cú nện của nắm đấm trước: đất vỡ dưới hai nắm đấm, tảng đá to bứt khỏi đất bay vồng lên nhập tảng
            foreach (float tn in new[] { VnNen1, VnNen2 })
                At(tn * k, () =>
                {
                    foreach (var u in damNen)
                    {
                        var g = ToSan(casterFeet, casterH, dir, u);
                        ToVong(g, 60 * sH, 0.4f);
                        ToHo(g, 22 * sH, 0.6f);
                        ToCum(g + new Vector2(0, -4 * sH), new Vector2(U(-40, 40), -U(30, 50)) * sH, 10 * sH, 3, Back, 0, FbBuiC);
                        int nc = d2 ? 3 : 2;
                        for (int i = 0; i < nc; i++)
                            ToHut(g + new Vector2(U(-0.1f, 0.1f) * casterH, -4 * sH), s => tam(s - t0), U(0.36f, 0.46f), U(7f, 10f) * sH, i == 0 ? ToDa2 : ToDa, 2f,
                                U(90, 150) * sH);
                    }
                    Shake?.Invoke(0.2f);
                    Nhip?.Invoke("nen", 0.8f, U(0.95f, 1.05f));
                });
            // gồng giữ trên đỉnh: sỏi rơi khỏi đáy tảng
            Every(VnNang0 * k, (VnGong1 + 0.05f) * k, x => d2 ? 10 : 6, x =>
            {
                float t = T - t0, r = rLuc(t);
                var c = tam(t) + new Vector2(U(-0.6f, 0.6f) * r, 0.7f * r);
                ToSoi(c, new Vector2(U(-40, 40), U(20, 80)) * sH, U(1.8f, 3f) * sH, U(0, 1) < 0.5f ? ToDa : ToDa2, casterFeet.y + U(-2, 6) * sH, 0, Back);
            });
            At(VnGong1 * k, () => Nhip?.Invoke("vut", 0.9f, 1f));
            // BUÔNG: chớp ở tảng, vòng gió; tảng bay THẲNG, nhanh tới đối thủ, vỡ
            At(L, () =>
            {
                var rel = tam(L);
                float r0 = rLuc(L - 0.07f);
                var dich = foeBody + new Vector2(-dir * 0.06f * tH, 10 * sc);
                float tb = Mathf.Clamp((dich - rel).magnitude / (9f * casterH), 0.2f, 0.34f);
                ToChop(rel, 0.55f * casterH * to, Front, 0.1f);
                ToVongVa(rel, 1.3f * r0, 0.18f);
                ToTangBay(rel, dich, tb, r0, 20 * sc, true, p => VnTangVo(p, rel, foeFeet, foeBody, tH, dir, sc, d2), 0.9f, seed, d2 ? 8 : 6, foeFeet.y);
            });
            // quá đà: hai nắm đấm nện đất phía trước người ném
            At(VnDapTay * k, () =>
            {
                foreach (var u in tayNen)
                {
                    var g = ToSan(casterFeet, casterH, dir, u);
                    ToVong(g, 55 * sH, 0.35f);
                    ToCum(g + new Vector2(0, -4 * sH), new Vector2(U(-40, 40), -U(20, 40)) * sH, 9 * sH, 2, Front, 0, FbBuiC);
                }
            });
            // giờ trúng: tính như lúc buông (đích, tốc bay) để sân chờ đúng lúc tảng chạm
            var relT = ToSan(casterFeet, casterH, dir, bangTang[bangTang.Length - 1]);
            var dichT = foeBody + new Vector2(-dir * 0.06f * tH, 10 * sc);
            return L + Mathf.Clamp((dichT - relT).magnitude / (9f * casterH), 0.2f, 0.34f);
        }

        // tảng vỡ ở đối thủ: nổ đá lớn, dăm (ToTangBay đã văng khối vỡ), bụi cuộn sau lưng + hai bên, hai vòng sóng, hố, nứt toả, gai đá trồi
        // quanh chỗ nện (dạng 2), mưa đá nhỏ rơi xuống đối thủ
        void VnTangVo(Vector2 p, Vector2 rel, Vector2 foeFeet, Vector2 foeBody, float tH, float dir, float sc, bool d2)
        {
            ToNo(p, foeFeet.y, tH, d2 ? 3.0f : 2.4f, ToDa, ToPhach, p - rel);
            if (HasFb("khoi"))
            {
                FbBui(foeFeet + new Vector2(-dir * 0.12f * tH, 0), new Vector2(-dir * 20, -20) * sc, (d2 ? 1.3f : 1.05f) * tH, Back, FbBuiC, 1.1f, 0.92f, 3);
                if (d2)
                    for (int d = -1; d <= 1; d += 2)
                        FbBui(foeFeet + new Vector2(d * 0.55f * tH, 0), new Vector2(d * U(40, 70), -U(20, 40)) * sc, 0.7f * tH, d < 0 ? Back : Front, FbBuiC, 1.25f, 0.9f, 1);
            }
            ToVong(foeFeet, (d2 ? 150 : 125) * sc, 0.7f);
            At(0.1f, () => ToVong(foeFeet, (d2 ? 215 : 170) * sc, 0.55f));
            ToHo(foeFeet, (d2 ? 52 : 44) * sc);
            int nn = d2 ? 5 : 3;
            for (int i = 0; i < nn; i++)
            {
                float a = (i + 0.5f) / nn * Mathf.PI + U(-0.2f, 0.2f);
                ToNut(foeFeet, foeFeet + new Vector2(Mathf.Cos(a) * 0.95f * tH, Mathf.Sin(a) * 0.1f * tH), 0.14f, sc);
            }
            if (d2 && HasFb("gai_sat"))                                          // đất bị nện vỡ thành gai trồi quanh chỗ nện, hai bên (không che giữa thân)
                for (int d = -1; d <= 1; d += 2)
                {
                    FbGai(new Vector2(VnTrongSan(foeFeet.x + d * 0.78f * tH, 0.62f * tH), foeFeet.y + 5 * sc), 0.62f * tH, Front, FbDaNau, 0.08f, 0.32f, 0.2f, d > 0, -d * 20, to: "gai_vien");
                    FbGai(new Vector2(VnTrongSan(foeFeet.x + d * 1.0f * tH, 0.42f * tH), foeFeet.y + 7 * sc), 0.42f * tH, Front, FbDaNau, 0.08f, 0.26f, 0.2f, d < 0, -d * 30, to: "gai_vien");
                }
            Shake?.Invoke(d2 ? 0.4f : 0.3f);
            int nm = d2 ? 10 : 6;
            for (int i = 0; i < nm; i++)                                         // mưa đá nhỏ (đá văng lên rơi lại xuống đối thủ)
                At(0.08f + 0.05f * i, () =>
                {
                    var dch = foeBody + new Vector2(U(-55, 55), U(-10, 30)) * sc;
                    ToTangBay(foeBody + new Vector2(U(-70, 70) * sc, -270 * sc), dch, 0.26f, U(5, 7.5f) * sc, 10 * sc, false,
                        q =>
                        {
                            ToNo(q, foeFeet.y, tH, 0.5f, ToDa, ToDa2, new Vector2(0, 1));
                            Nhip?.Invoke("mua", 0.35f, U(0.95f, 1.2f));
                        }, 1, -1, 0, foeFeet.y);
                });
        }
    }
}

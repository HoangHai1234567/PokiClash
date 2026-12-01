// ĐẠN NƯỚC CÓ ĐUÔI kiểu Tí Tách cho các tướng Thủy khác, sét và mây đen dùng chung (2026-12-01). Người dùng thử ở màn thử chiêu (SkillLab):
// mẫu chuẩn là chiêu mana Tí Tách (n_lien_dan, NVienDan: cầu shader giãn theo hướng bay + đuôi dải thon liền thân + giọt rớt lại, toé gói lúc
// trúng). Các chiêu dưới đang "lệch kiểu" vì còn vẽ bằng hạt cũ có VIỀN MỰC: viên ngọc / bóng mực / đạn thon + đuôi DuoiNuoc (chuỗi cụm tròn
// viền mực rải theo quãng, sống 0,14 s) bay 0,13–0,2 s, nên cả đường bay nhìn như một tia nước. Nay:
//  - Sò Ngoạm (ha_ba, n_ngoc): cầu nước có đuôi phụt từ miệng, viên ngọc trai nằm trong cầu; trúng thì toé, ngọc bật ra rơi nảy xuống đất.
//  - Bát Trảo (so_ngoc, n_muc): cầu MỰC TÍM có đuôi (bảng shader HatNuocFx.PalMuc). Chiêu cuối tách mã riêng n_muc_bung1 / n_muc_bung (trước
//    dùng chung n_va với ha_ba / lien_kinh): mỗi bạch tuộc con nhảy bổ vào là một cú nổ mực (đúng sự kiện "trung" của rig, cách 0,07 s:
//    dạng 1 ba con, dạng 2 sáu con), kết bằng nổ mực lớn + cột mực + toé đất mực.
//  - Giông Bão (giong_bao, n_dan, đòn thường): viên nước nhỏ có đuôi phóng từ đầu gậy (cầu nước đầu gậy ở đúng chỗ bắn của rig lúc "phun").
//  - Hải Đăng (ca_den, chiêu cuối n_tia "Thủy Pháo"): QUẢ CẦU NƯỚC đi đầu tia lúc tia vươn (tia vươn chậm theo quả cầu), vỡ toé lúc chạm;
//    suốt lúc dội đầu tia là khối nước cuộn + lưỡi liềm quay (đầu tia tròn, không cụt).
//  - Hàn Ngạc (han_ngac, chiêu cuối): mỗi cú quạt cánh của clip skill bắn cầu nước có đuôi từ cánh vào bão (RvCanhCau, gọi từ NBaoXoay).
//  - Sét (SetGiangNuoc, khung set_danh) và mây đen (MayDen, khung khoi nhuộm chì sẫm): Giông Bão, bão Hải Long (HatHaiLongTia.cs).
// Hợp đồng với StageView như mọi chiêu "n_": phát lúc clip bắt đầu kèm lead, trả giây tới cú trúng chính. Không có lưới shader thì về bản cũ.
using System;
using System.Collections.Generic;
using UnityEngine;

namespace PokiClash
{
    public sealed partial class HatLua
    {
        const int PalMuc = HatNuocFx.PalMuc;
        static readonly Color FlashMuc = new Color(0.86f, 0.78f, 1f, 0.26f); // chớp màn tím nhạt lúc nổ mực lớn

        // ================= viên nước có đuôi (khung chung, học NVienDan của Tí Tách) =================
        // a → b trong fly giây (vồng lên theo vong); r: bán kính cầu; pal: bảng shader (0 nước lam như Tí Tách; PalMuc mực tím); giotK: nhân nhịp
        // rớt giọt (loạt nhiều viên thì thưa); ve: vẽ thêm trên cầu (viên ngọc trai...): (buf, nhóm, tâm, hướng bay, bán kính đang vẽ). Tới đích
        // gọi onHit (chạy trong Update: hàm gọi tự bọc InW để đúng bảng nước).
        P NDanDuoi(Vector2 a, Vector2 b, float fly, float r, float vong, int g, Action onHit, int pal = 0, float giotK = 1,
            Action<List<Item>, int, Vector2, Vector2, float> ve = null)
        {
            float sd = NSeed();
            Vector2 Path(float t)
            {
                float x = Mathf.Clamp01(t / fly);
                return Vector2.Lerp(a, b, x) + new Vector2(0, -4 * vong * x * (1 - x));
            }
            var p = new P { pos = a, life = Mathf.Max(0.04f, fly), group = g };
            float lastDrop = 0, gap = 0.035f / Mathf.Max(0.1f, giotK);
            p.upd = (q, dt, s) =>
            {
                q.pos = Path(q.age);
                if (q.age - lastDrop > gap)
                {
                    lastDrop = q.age;
                    var d = Unit(Path(q.age) - Path(Mathf.Max(0, q.age - 0.03f)));
                    s.NGiot(q.pos - d * r + s.U2(-2, 2), -d * s.U(40, 110) + new Vector2(0, -s.U(0, 40)), s.U(0.22f, 0.36f) * r, q.group, s.U(0.25f, 0.4f), 650,
                        float.NaN, -1, pal);
                }
            };
            p.draw = (q, k, buf) =>
            {
                var now = Path(q.age);
                float tl = Mathf.Min(q.age, 0.075f);
                var past = Path(q.age - tl);
                var dv = now - past;
                float rr = r * Mathf.Min(1, 0.5f + q.age / 0.05f);
                if (dv.magnitude > 0.5f * rr)
                {
                    nPts.Clear();
                    nHw.Clear();
                    const int M = 8;
                    for (int j = M; j >= 0; j--)
                    {
                        nPts.Add(Path(q.age - tl * j / M));
                        nHw.Add(rr * 0.72f * Mathf.Pow(1 - j / (float)M, 0.85f) + 0.5f);
                    }
                    NStripFlush(q.group, 5.9f, 1.3f, 0.07f, sd, 1, 0, pal);
                }
                bool bay = dv.sqrMagnitude > 0.01f;
                NBall(q.group, 6, now, rr, 1, 0, 0.06f, 0.4f, sd, bay ? dv : (Vector2?)null, 1.3f, pal);
                ve?.Invoke(buf, q.group, now, bay ? dv.normalized : Vector2.right, rr);
            };
            p.onDeath = (q, s) => onHit?.Invoke();
            return Add(p);
        }

        // phụt ở chỗ nhả (như Tí Tách): toé nhỏ bung chĩa theo hướng bắn
        void PhutDan(Vector2 o, Vector2 u, float r, int pal = 0, float life = 0.2f) =>
            NFbPhat(Front, 5.2f, o + u * (0.8f * r), u * 30, life, NFb.ToeGiuaNho, 2.4f * r, 3.4f * r, NAng(u) - 90, 0.3f, 0.12f, 0, false, 0, 0, 0, 0, null,
                0.8f, pal);

        // ================= Sò Ngoạm: cầu nước ngậm ngọc trai =================
        // viên ngọc trai (lớp chồng như bản cũ, viền mực mảnh 2,5 thay 4: nằm trong cầu nước)
        void VeNgoc(List<Item> buf, int g, Vector2 c, Vector2 d, float rp, int sd, float a = 1)
        {
            if (rp < 1 || a < 0.02f) return;
            float ang = VelAng(d);
            Put(buf, g, 26, S("solid_" + sd), Ink, c, 2 * rp + 2.5f, 1.08f, ang, a);
            Put(buf, g, 27, S("blob_" + sd), NgocA, c, 2 * rp, 1.08f, ang, a);
            Put(buf, g, 28, S("blob_" + ((sd + 1) & 3)), NgocB, c + new Vector2(-rp * 0.2f, rp * 0.28f), 0.9f * rp, 1, 0, a);
        }

        // ngọc bật khỏi cầu vỡ: văng ngược lên, rơi nảy một lần trên đất rồi mờ
        void NgocBat(Vector2 c, Vector2 u, float rp, float gy, int sd)
        {
            var p = new P
            {
                pos = c, vel = new Vector2(-u.x * U(90, 170), -U(230, 330)), acc = new Vector2(0, 1150), life = 1.0f, group = Front, ground = gy + U(2, 10),
                bounce = 0.35f,
            };
            p.draw = (q, k, buf) => VeNgoc(buf, q.group, q.pos, Vector2.right, rp, sd, k < 0.72f ? 1 : 1 - (k - 0.72f) / 0.28f);
            Add(p);
        }

        // chiêu mana n_ngoc: phồng người thì nước xoắn vào cầu nước ở miệng (ngọc hiện dần trong cầu), đúng khung phụt của clip cast thì cầu có
        // đuôi bay tới (như đạn Tí Tách, to bằng viên cuối của Tí Tách), trúng: toé lớn theo hướng bay, toé đất, vũng, ngọc bật ra
        public float NNgocCau(Vector2 casterFeet, float casterH, Vector2 mouth, Vector2 target, Vector2 foeFeet, float tH, float lead)
        {
            if (!NS) return NNgoc(mouth, target, foeFeet, tH, lead);
            float T0 = Mathf.Max(0.05f, lead);
            float tg = Mathf.Max(0.02f, T0 - 0.55f);
            float r = Mathf.Clamp(0.16f * casterH, 13, 22);
            var aim = target + new Vector2(U(-0.06f, 0.06f), U(-0.06f, 0.08f)) * tH;
            float fly = Mathf.Clamp((aim - mouth).magnitude / 1500f, 0.14f, 0.24f);
            int sdN = rng.Next(4);
            var th = wth;
            if (T0 - tg > 0.15f)
            {
                var pulse = new float[1];
                float tl = T0 - tg;
                AtW(tg, () =>
                {
                    Gather(t => mouth, 0, tl - 0.03f, 60, 60, Front, pulse);
                    CauNuoc(t => mouth, tl + 0.02f, a => r * EaseOut(a / tl), pulse, tl);
                    var ng = new P { pos = mouth, life = tl + 0.02f, group = Front };
                    ng.draw = (q, k, buf) => VeNgoc(buf, q.group, mouth, Vector2.right, 0.42f * r * EaseOut(q.age / tl), sdN);
                    Add(ng);
                });
            }
            AtW(T0, () =>
            {
                var u = Unit(aim - mouth);
                Shake?.Invoke(0.2f);
                PhutDan(mouth, u, r);
                for (int i = 0; i < 3; i++) NGiot(mouth + U2(-5, 5), u * U(60, 220) + new Vector2(U(-110, 110), -U(40, 180)), U(2.2f, 3.2f), Front, 0.4f);
                NDanDuoi(mouth + u * (0.5f * r), aim, fly, r, 0.04f * tH, Front, () => InW(th, () =>
                {
                    Shake?.Invoke(0.45f);
                    GSplash(aim, 1.0f, foeFeet.y, tH, Front, u);
                    GToe(foeFeet + new Vector2(0, 2), 0.85f * tH, Front);
                    Puddle(foeFeet + new Vector2(0, 3), 22, 1.4f);
                    NgocBat(aim, u, 0.42f * r, foeFeet.y, sdN);
                }), 0, 1, (buf, g, c, d, rr) => VeNgoc(buf, g, c, d, 0.42f * rr, sdN));
            });
            return T0 + fly;
        }

        // ================= Bát Trảo: bóng mực tím có đuôi, nổ mực =================
        // chiêu mana n_muc: lúc hít phồng, mực xoắn vào (vệt hạt của bảng mực) + cầu mực tím lớn dần ở dưới mép đầu (xương mieng), nén 2 khung;
        // đúng khung "phun" cầu mực có đuôi bay tới; trúng: toé mực (toé gói bảng mực), toé đất mực, vệt mực trên đất
        public float NMucCau(Vector2 casterFeet, float casterH, Vector2 mouth, Vector2 target, Vector2 foeFeet, float tH, float lead)
        {
            if (!NuocShaderOn) return NNgoc(mouth, target, foeFeet, tH, lead, true);
            float T0 = Mathf.Max(0.05f, lead);
            float tg = Mathf.Max(0.02f, T0 - 0.55f);
            float r = Mathf.Clamp(0.19f * casterH, 15, 26); // bóng mực to hơn viên ngọc (như bản cũ 0,13 / 0,085 tH)
            var aim = target + new Vector2(U(-0.06f, 0.06f), U(-0.06f, 0.08f)) * tH;
            float fly = Mathf.Clamp((aim - mouth).magnitude / 1450f, 0.15f, 0.25f);
            var th = wth;
            if (T0 - tg > 0.15f)
            {
                float tl = T0 - tg;
                AtW(tg, () =>
                {
                    Gather(t => mouth, 0, tl - 0.03f, 72, 60, Front, null, PalMuc); // vệt mực shader bảng tím
                    float sd = NSeed();
                    NP(Front, tl + 0.02f, (q, a) =>
                    {
                        float rr = r * EaseOut(a / tl), sx = 1;
                        if (a > tl - 0.07f) // nén 2 khung trước lúc phụt
                        {
                            rr *= 0.8f;
                            sx = 1.14f;
                        }
                        NBall(Front, 6, mouth, rr, 1, 0, 0.08f, 0.3f, sd, null, sx, PalMuc);
                    });
                });
            }
            AtW(T0, () =>
            {
                var u = Unit(aim - mouth);
                Shake?.Invoke(0.22f);
                PhutDan(mouth, u, r, PalMuc);
                for (int i = 0; i < 4; i++)
                    NGiot(mouth + U2(-6, 6), u * U(60, 240) + new Vector2(U(-120, 120), -U(40, 190)), U(2.4f, 3.6f), Front, 0.42f, 900, float.NaN, -1, PalMuc);
                NDanDuoi(mouth + u * (0.5f * r), aim, fly, r, 0.04f * tH, Front, () => InW(th, () =>
                {
                    Shake?.Invoke(0.45f);
                    GSplash(aim, 1.05f, foeFeet.y, tH, Front, u, PalMuc);
                    GToe(foeFeet + new Vector2(0, 2), 0.9f * tH, Front, PalMuc);
                    Puddle(foeFeet + new Vector2(0, 3), 24, 1.6f); // bảng mực không lam: vệt mực phẳng của bộ cũ
                }), PalMuc);
            });
            return T0 + fly;
        }

        // một cú nổ mực ở c (toé gói bảng mực): chớp tròn, toé bung giữa, gai mực bắn toả, khói bọt mực bay lên; sc: độ lớn (R = 0,62 tH × sc)
        void MucNo(Vector2 c, Vector2 foeFeet, float tH, float sc, Vector2? dir)
        {
            float R = 0.62f * tH * sc;
            GSplash(c, sc, foeFeet.y, tH, Front, dir, PalMuc);
            int n = Mathf.RoundToInt(5 + 4 * sc);
            for (int j = 0; j < n; j++)
            {
                float an = 360f * (j + U(0, 0.7f)) / n; // toả đều quanh tâm, không dồn cục
                var d = NHuong(an);
                float w = U(0.5f, 0.85f) * R;
                NFbPhat(Front, 6.0f, c + d * (0.25f * R), d * U(200, 420), U(0.2f, 0.27f), NFb.GaiTrung, w, w * 1.25f, an, 0.32f, -0.1f, 0, false, 0, 3, 0, 0.55f,
                    null, 0.8f, PalMuc);
            }
            for (int j = 0; j < 2; j++)
            {
                float w = U(0.6f, 0.9f) * R;
                NFbPhat(Back, 3.6f, c + new Vector2(U(-0.4f, 0.4f) * R, -U(0.1f, 0.4f) * R), new Vector2(U(-30, 30), -U(30, 70)), U(0.7f, 0.95f), NFb.BotKhoi,
                    w * 0.7f, w, U(-20, 20), 0.3f, 0.2f, 0, U(0, 1) < 0.5f, 0, 0, 0, 0, null, 0.55f, PalMuc);
            }
        }

        // chiêu cuối n_muc_bung1 / n_muc_bung: phát ĐÚNG khung trúng của clip skill (NuocAtHit), lúc bạch tuộc con đầu tiên nhảy bổ vào đối thủ.
        // soCon cú nổ mực cách 0,07 s (sự kiện "trung" của rig: 2,58 / 2,65 / 2,72 ... — dạng 1 ba con, dạng 2 sáu con), lệch nhau quanh thân;
        // con đầu mạnh nhất; 0,16 s sau con cuối: nổ mực lớn kết (chớp màn tím nhạt), toé đất mực, hai / ba cột mực trồi quanh chân, vệt mực.
        // Rung cú giữa 0,3 (< 0,45: bảng tiếng phát "rep"), cú kết 0,75 ("big").
        public float NMucBung(Vector2 casterFeet, Vector2 foeBody, Vector2 foeFeet, float tH, int soCon)
        {
            if (!NuocShaderOn) return NVa(foeBody, foeFeet, tH, new Vector2(Mathf.Sign(foeFeet.x - casterFeet.x), 0));
            float dir = foeFeet.x < casterFeet.x ? -1 : 1;
            bool lon = soCon > 3;
            float k = lon ? 1.12f : 1f;
            for (int i = 0; i < soCon; i++)
            {
                int ii = i;
                var c = foeBody + (i == 0 ? Vector2.zero : new Vector2(U(-0.24f, 0.24f) * tH, U(-0.24f, 0.12f) * tH));
                Action no = () =>
                {
                    bool dau = ii == 0;
                    Shake?.Invoke(dau ? 0.6f : 0.3f);
                    MucNo(c, foeFeet, tH, (dau ? 1.0f : U(0.7f, 0.85f)) * k, new Vector2(dir, 0));
                    if (dau) FlashScreen?.Invoke(FlashMuc);
                    else NuocPulse?.Invoke(0.4f);
                };
                if (i == 0) no();
                else AtW(0.07f * i, no);
            }
            AtW(0.07f * (soCon - 1) + 0.16f, () =>
            {
                Shake?.Invoke(0.75f);
                FlashScreen?.Invoke(FlashMuc);
                MucNo(foeBody + new Vector2(0, 0.05f * tH), foeFeet, tH, (lon ? 1.35f : 1.2f), null);
                GToe(foeFeet + new Vector2(0, 2), (lon ? 1.6f : 1.35f) * tH, Front, PalMuc);
                int nCot = lon ? 3 : 2;
                for (int j = 0; j < nCot; j++)
                {
                    float s = j == 2 ? 0 : (j == 0 ? -1 : 1);
                    var p = foeFeet + new Vector2(s * U(0.55f, 0.7f) * tH, j == 2 ? -8 : U(-2, 6));
                    p.x = Mathf.Clamp(p.x, 24, 536);
                    GCotPhun(p, (j == 2 ? 1.0f : 0.85f) * tH, PalMuc);
                }
                // mưa mực rơi xuống quanh đối thủ
                for (int j = 0; j < (lon ? 18 : 12); j++)
                {
                    var v = new Vector2(U(-260, 260), -U(260, 520));
                    NGiot(foeBody + U2(-0.2f, 0.2f) * tH, v, U(2.6f, 4.4f), U(0, 1) < 0.6f ? Front : Back, U(0.55f, 0.8f), 900, foeFeet.y + U(-6, 16), -1, PalMuc);
                }
                Puddle(foeFeet + new Vector2(0, 3), 34 * k, 2.0f);
                NuocPulse?.Invoke(0.85f);
            });
            return 0;
        }

        // ================= Giông Bão: đạn nước nhỏ từ đầu gậy (đòn thường n_dan) =================
        // cùng hợp đồng giờ với NDan: viên rời đầu gậy DanTravel giây trước khung trúng (= sự kiện "phun" của clip attack, lúc quả cầu đầu gậy
        // vừa chĩa tới đúng chỗ bắn của rig), chạm đúng khung trúng. Nhỏ hơn đạn mana Tí Tách; trúng: toé gói nhỏ theo hướng bay
        public float NDanGay(float casterH, Vector2 mouth, Vector2 target, Vector2 foeFeet, float tH, float lead)
        {
            if (!NS) return NDan(mouth, target, foeFeet, tH, lead);
            float T0 = Mathf.Max(DanTravel + 0.02f, lead);
            float r = Mathf.Clamp(0.1f * casterH, 9, 15);
            var th = wth;
            AtW(T0 - DanTravel, () =>
            {
                var aim = target + new Vector2(U(-0.1f, 0.1f), U(-0.08f, 0.1f)) * tH;
                var u = Unit(aim - mouth);
                PhutDan(mouth, u, 0.85f * r, 0, 0.16f);
                for (int i = 0; i < 2; i++) NGiot(mouth + U2(-4, 4), -u * U(40, 110) + new Vector2(U(-60, 60), -U(30, 100)), U(1.8f, 2.6f), Front, 0.32f);
                NDanDuoi(mouth + u * (0.4f * r), aim, DanTravel, r, 0.02f * tH, Front, () => InW(th, () =>
                {
                    Shake?.Invoke(0.12f);
                    GTrung(aim, 0.6f * tH, u, Front);
                    WExtra(aim, 1, 240);
                }), 0, 0.8f);
            });
            return T0;
        }

        // ================= Hải Đăng: Thủy Pháo có quả cầu đi đầu tia (chiêu cuối n_tia) =================
        // Người dùng: "đầu tia đang cụt, thêm một quả cầu nước ở đầu tia". Cùng gốc tia / bề dày / thời lượng với NTiaNuoc nhánh ca_den (tâm lòng
        // miệng đo trên rig, không tụ, phóng ở khung há, dày 0,36 casterH, dội 1,25 s) và cùng các lớp của NTiaKhung bản shader (tia Water Laser,
        // nhịp đập 0,24 s, giọt lúc tắt, toé cuối). Khác: đầu tia vươn tV = quãng / 1100 (0,2–0,32 s, tia thường 0,07–0,14) theo đường cong mạnh
        // tới cuối (0,65 x + 0,35 (1 − (1 − x)²): không hãm lúc chạm); quả cầu nước (NCauShader, bán kính 0,5 bề dày) hiện ở miệng ngay trước
        // khung há rồi đi ĐÚNG đầu tia (tia mảnh lúc vươn thành đuôi của cầu); chạm: cầu vỡ lấm tấm + chớp tròn, chớp hướng, gai nước bắn ngược,
        // toé ngang, toé lớn; lúc dội: đầu tia là khối nước cuộn (CauVong) + lưỡi liềm quay (ChemVong) ôm chỗ chạm, tắt khi đuôi rời miệng. Trả giờ
        // cầu chạm (muộn hơn tia thường ~0,15 s, StageView dời cảm giác trúng theo).
        public float NThuyPhaoCau(Vector2 casterFeet, float casterH, Vector2 mouth, Vector2 foeBody, Vector2 foeFeet, float tH, float lead)
        {
            if (!NS || !(HasTia(DaTiaNuoc) && FbNuoc("tia_nuoc_doan"))) return NTiaNuoc(true, casterFeet, casterH, mouth, foeBody, foeFeet, tH, lead);
            const float dur = 1.25f;
            float day = Mathf.Clamp(0.36f * casterH, 40, 80);
            float dir = foeFeet.x < casterFeet.x ? -1 : 1, H = Mathf.Max(1, casterH);
            var g = mouth + new Vector2(dir * (CdMiengUlt.x - CdMzR.x) * H, -(CdMiengUlt.y - CdMzR.y) * H);
            var dd = foeBody - g;
            float d0 = dd.magnitude;
            var u = dd / Mathf.Max(1, d0);
            var nrm = new Vector2(-u.y, u.x);
            float rf = Mathf.Clamp(d0 - 70, 0, 0.24f * tH);
            var hitP = foeBody - u * rf; // mặt trước thân đối thủ (như NTiaKhung)
            float dai = Mathf.Max(20, (hitP - g).magnitude);
            float T0 = Mathf.Max(0.14f, lead), T1 = T0 + dur;
            float tV = Mathf.Clamp(dai / 1100f, 0.2f, 0.32f);
            float tHit = T0 + tV, tBan = Mathf.Max(0.2f, T1 - tHit);
            float vChay = Mathf.Max(380, dai / 0.32f), tCut = T1 + dai / vChay;
            float kh = Mathf.Clamp(1 + 0.6f * (day / 36 - 1), 1, 1.5f);
            float rc = 0.5f * day;
            Func<float, float> dauTia = x => 0.65f * x + 0.35f * (1 - (1 - x) * (1 - x));
            float start = T;
            NLaser(() => g, () => hitP, day, T0, tBan, Front, 0, 1, casterFeet.y, foeFeet.y, tV, dauTia);
            AtW(T0, () => Shake?.Invoke(0.25f));
            // quả cầu ở đầu tia: hiện ở miệng 0,06 s trước khung há, phồng đủ trong 0,08 s đầu lúc vươn, đi đúng đầu tia, vỡ lúc chạm
            var pulse = new float[1];
            CauNuoc(t => t <= T0 ? g : g + (hitP - g) * dauTia(Mathf.Clamp01((t - T0) / tV)), tHit,
                t => t < T0 - 0.06f ? 0 : t < T0 ? 0.7f * rc * EaseOut((t - T0 + 0.06f) / 0.06f) : rc * (0.7f + 0.3f * EaseOut((t - T0) / 0.08f)), pulse, -1, Front);
            AtW(T0, () => PhutDan(g, u, 0.6f * rc));
            AtW(tHit, () => // cầu vỡ toé lúc chạm
            {
                Shake?.Invoke(0.55f * kh);
                FlashScreen?.Invoke(FlashW);
                float back = NAng(-u);
                NFbPhat(Front, 6.25f, hitP - u * (0.2f * rc), Vector2.zero, 0.16f, NFb.ChopTron, 2.4f * rc, 3.6f * rc, U(0, 360), 0.3f, 0.2f);
                NFbPhat(Front, 6.15f, hitP, Vector2.zero, 0.15f, NFb.ChopHuong, 3f * rc, 4.2f * rc, NAng(u), 0.3f, 0.12f);
                for (int j = 0; j < 9; j++)
                {
                    float an = back + (U(0, 1) < 0.5f ? -1 : 1) * U(15, 90);
                    var d = NHuong(an);
                    float w = U(1.6f, 2.6f) * rc;
                    NFbPhat(Front, 6.0f, hitP + d * (0.4f * rc), d * U(200, 460), U(0.2f, 0.28f), NFb.GaiTrung, w, w * 1.25f, an, 0.32f, -0.1f, 0, false, 0, 3, 0,
                        0.55f);
                }
                for (int j = 0; j < 2; j++)
                {
                    float an = back + (j == 0 ? 1 : -1) * U(25, 50);
                    var d = NHuong(an);
                    float w = U(3.4f, 4.4f) * rc;
                    NFbPhat(Front, 5.6f, hitP + d * (0.3f * w), d * U(60, 120), U(0.26f, 0.34f), NFb.ToeNgangC, w * 0.8f, w, an + 180, 0.3f, 0.05f);
                }
                GSplash(hitP, 1.1f * kh, foeFeet.y, tH, Front, u);
            });
            // đầu tia lúc dội: khối nước cuộn + lưỡi liềm quay ôm chỗ chạm (tia không cụt), tắt dần khi đuôi rời miệng
            var dN = NuocFbBang.Get(NFb.CauVong);
            var dC = NuocFbBang.Get(NFb.ChemVong);
            float sdC = NSeed();
            AtW(tHit, () => NP(Front, T1 - tHit + 0.2f, (q, a) =>
            {
                float tat = 1 - SmoothStep(T1 - tHit - 0.02f, T1 - tHit + 0.18f, a);
                float w = 1.35f * day * (1 + 0.07f * Mathf.Sin(a * 17)) * (0.6f + 0.4f * EaseOut(a / 0.1f)) * tat;
                if (w < 2) return;
                NFbS(Front, 4.5f, hitP - u * (0.3f * w), w, w * 0.9f, NAng(u), NFb.CauVong, (a * 24) % dN.frames, 0.34f, 1, sdC, 0.08f, 0, true);
                NFbS(Front, 4.55f, hitP - u * (0.08f * w), 1.2f * w, 1.2f * w, a * 300 + sdC * 40, NFb.ChemVong, (a * 20) % dC.frames, 0.32f, 1, sdC + 2, 0.12f);
            }));
            // nhịp đập của dòng nước dội vào thân (như NTiaKhung): vòng gợn, mão chân ở nhịp chẵn, rung, NuocPulse
            int nb = Mathf.Max(1, Mathf.CeilToInt((tCut - tHit) / 0.24f));
            for (int i = 0; i < nb; i++)
            {
                int ii = i;
                AtW(tHit + i * 0.24f, () =>
                {
                    Ripple(foeFeet + new Vector2(0, 2), 0.15f * tH, 0.62f * tH * kh);
                    if ((ii & 1) == 0) Crown(foeFeet + new Vector2(U(-12, 12), 6), 0.5f * tH * kh, 0.5f);
                    if (ii > 0) Shake?.Invoke(0.08f * kh);
                    NuocPulse?.Invoke(ii == 0 ? 1 : 0.45f);
                });
            }
            // hết tia: miệng nhỏ giọt; đoạn cuối bay nốt, rơi giọt dọc đường; tới đích vỡ toé, vệt ướt
            AtW(T1, () =>
            {
                for (int i = 0; i < 4; i++)
                    Drop(g + U2(-5, 5), new Vector2(U(-50, 50), U(-60, 10)) + u * U(20, 80), 0, U(2.2f, 3.4f), 900, Front, casterFeet.y + U(-6, 10));
            });
            float dist = Mathf.Max(20, Vector2.Dot(hitP - g, u));
            EveryW(T1 + 0.02f, tCut, 14, x =>
            {
                float tl = Mathf.Min(dist, vChay * (T - start - T1));
                Drop(g + u * tl + nrm * U(-0.3f, 0.3f) * day, u * U(100, 220) + new Vector2(0, -U(10, 60)), 0, U(2, 3), 900, Front,
                    casterFeet.y + (foeFeet.y - casterFeet.y) * (tl / dist) + U(0, 24));
            });
            AtW(tCut, () =>
            {
                Splash(hitP, 0.9f * kh, foeFeet.y, tH, Front, u);
                Puddle(foeFeet + new Vector2(0, 3), 22 * kh, 1.5f);
            });
            return tHit;
        }

        // ================= Hàn Ngạc: cầu nước bắn ra từ cánh mỗi cú quạt (chiêu cuối) =================
        // Người dùng: "khi tướng QUẠT CÁNH thì làm NHIỀU CẦU NƯỚC bắn ra từ cánh". Mốc quạt đo trên .atomik han_ngac_1 / han_ngac_2 (clip skill
        // 2,33 s, khung trúng 0,7 "gam") bằng ArtGen/Spine/mo_xe/atomik_dang.py: tâm màng cánh gần "canh_g_mang" / xa "canh_x_mang" đạt cực đại x
        // (quạt ra trước) ở 0,53 / 0,70 / 0,86 / 1,03 / 1,16 s (vỗ nhanh) và 1,49–1,72 s (cú quạt lớn). Điểm phóng = giữa tâm màng và mép trước
        // của cánh lúc đó (phần chiều cao game, x tới trước, y lên, gốc chân); lon: viên to của cú quạt lớn. Dạng 1 (rồng non): một cánh mỗi nhịp,
        // 9 viên; dạng 2: hai cánh, 15 viên.
        static readonly Vector2 RvMz1 = new Vector2(0.409f, 0.996f), RvMz2 = new Vector2(0.364f, 1.041f);
        static readonly (float t, Vector2 p, bool lon)[] RvQuat1 =
        {
            (0.53f, new Vector2(0.24f, 0.61f), false), (0.70f, new Vector2(0.30f, 0.69f), false), (0.87f, new Vector2(0.22f, 1.10f), false),
            (1.03f, new Vector2(0.18f, 0.58f), false), (1.16f, new Vector2(0.25f, 0.96f), false),
            (1.57f, new Vector2(0.15f, 0.79f), true), (1.62f, new Vector2(0.18f, 0.82f), true), (1.67f, new Vector2(0.11f, 0.68f), true),
            (1.72f, new Vector2(0.16f, 0.84f), true),
        };
        static readonly (float t, Vector2 p, bool lon)[] RvQuat2 =
        {
            (0.53f, new Vector2(0.39f, 0.47f), false), (0.54f, new Vector2(0.49f, 0.81f), false), (0.70f, new Vector2(0.41f, 0.51f), false),
            (0.70f, new Vector2(0.44f, 0.62f), false), (0.86f, new Vector2(0.35f, 1.10f), false), (1.03f, new Vector2(0.31f, 0.42f), false),
            (1.03f, new Vector2(0.48f, 0.71f), false), (1.16f, new Vector2(0.18f, 0.36f), false), (1.16f, new Vector2(0.41f, 0.92f), false),
            (1.49f, new Vector2(0.39f, 1.02f), true), (1.57f, new Vector2(0.31f, 0.74f), true), (1.60f, new Vector2(0.36f, 0.80f), true),
            (1.67f, new Vector2(0.29f, 0.53f), true), (1.70f, new Vector2(0.25f, 0.50f), true), (1.72f, new Vector2(0.33f, 0.75f), true),
        };

        // HT: chiều cao thân lốc của NVoi (điểm trúng rải trên thân lốc quanh đối thủ; lốc còn đang dựng thì trúng thấp)
        void RvCanhCau(Vector2 casterFeet, float casterH, Vector2 mouth, Vector2 foeFeet, float tH, float lead, bool nhe, float HT)
        {
            var bang = nhe ? RvQuat1 : RvQuat2;
            var mz = nhe ? RvMz1 : RvMz2;
            float kq = Mathf.Max(0.3f, lead) / 0.7f; // khung trúng của clip 0,7 (làm tròn theo khung hình thì co mốc theo)
            float rNho = Mathf.Clamp(0.075f * casterH, 8, 13), rLon = Mathf.Clamp(0.11f * casterH, 11, 18);
            float dir = foeFeet.x < casterFeet.x ? -1 : 1;
            var th = wth;
            for (int i = 0; i < bang.Length; i++)
            {
                var (t, p, lon) = bang[i];
                bool cuoi = i == bang.Length - 1;
                var g = LechRig(mouth, casterFeet, casterH, foeFeet, p, mz);
                float tl = t * kq;
                float hh = tl < 0.8f ? U(0.15f, 0.5f) : U(0.25f, 0.85f);
                var aim = foeFeet + new Vector2(U(-0.24f, 0.24f) * tH - dir * 0.1f * tH, -hh * HT);
                float r = lon ? rLon : rNho;
                float fly = Mathf.Clamp((aim - g).magnitude / 1400f, 0.18f, 0.3f);
                float vong = U(0.03f, 0.09f) * tH;
                AtW(tl, () =>
                {
                    var u = Unit(aim - g);
                    PhutDan(g, u, 0.9f * r, 0, 0.18f);
                    if (lon) NFbPhat(Front, 5.4f, g + u * r, u * 60, 0.24f, NFb.ToeNgangC, 2.4f * r, 3.2f * r, NAng(u) + 180, 0.3f, 0.06f);
                    NDanDuoi(g + u * (0.4f * r), aim, fly, r, vong, Front, () => InW(th, () =>
                    {
                        if (cuoi)
                        {
                            GSplash(aim, 0.85f, foeFeet.y, tH, Front, u);
                            Shake?.Invoke(0.35f);
                            NuocPulse?.Invoke(0.55f);
                        }
                        else
                        {
                            GTrung(aim, (lon ? 0.55f : 0.4f) * tH, u, Front);
                            Shake?.Invoke(lon ? 0.2f : 0.1f);
                            NuocPulse?.Invoke(lon ? 0.4f : 0.25f);
                        }
                    }), 0, lon ? 0.8f : 0.5f);
                });
            }
        }

        // ================= khung vẽ riêng: sét đánh, bông trắng =================
        // "set_danh" (sét từ trời xuống đất, toé tia điện; 24 khung 234 × 260, neo chân) và "trung_trang" (bông toé trắng; 24 khung 240 × 252, neo
        // tâm) đã có ảnh trong lớp hạt (Assets/03 Art/Fx/Hat/hat_fb_*, có trong Battle / ChiTietTuong prefab) nhưng CHƯA có dòng trong HatFlip.Fbs,
        // nên Fb / HasFb của hai tên này luôn null: sét của mưa giông Giông Bão và bão Hải Long cũ (HaiLongBao) chưa từng hiện. Thêm dòng vào Fbs
        // thì bông "trung_trang" của StageView.NhunTrung bật cho MỌI tướng, nên ở đây vẽ thẳng bằng DrawFb với FbDef riêng, chỉ cho các chiêu này.
        static readonly FbDef SetDanhDef = new FbDef(24, 234, 260, 0.5f, 0.008f, false);
        static readonly FbDef TrungTrangDef = new FbDef(24, 240, 252, 0.5f, 0.5f, false);
        Sprite[] setDanhArt, trungTrangArt;
        bool setDanhTim, trungTrangTim;

        Sprite[] KhungRieng(string fx, int n, ref Sprite[] art, ref bool tim)
        {
            if (tim) return art;
            tim = true;
            var a = new Sprite[n];
            for (int i = 0; i < n; i++)
            {
                a[i] = S("fb_" + fx + "_" + i.ToString("00"));
                if (a[i] == null) return art = null;
            }
            return art = a;
        }

        P FbRieng(Sprite[] art, FbDef d, Vector2 pos, float h, int g, float layer, float speed = 1, float ang = 0, bool flip = false, float alpha = 1)
        {
            if (art == null) return null;
            float fps = d.fps * Mathf.Max(0.05f, speed);
            var p = new P { pos = pos, group = g, life = Mathf.Max(0.05f, d.n / fps) };
            p.draw = (q, k, buf) => DrawFb(buf, art, d, q.age * fps, q.pos, h, q.group, layer, ang, flip, Color.white, alpha);
            return Add(p);
        }

        // TIẾNG mỗi tia sét: Nhip "set" (StageViewTieng.NhipSound; bảng của chiêu khai "set=fx_set"), báo sớm SetSomNuoc vì tiếng nổ đoành nằm
        // ~0,1 s sau đầu tệp (như TiengSet của HatRong.cs); t: giây từ lúc gọi tới lúc tia giáng. Tia chính to, trầm; tia phụ nhỏ, cao hơn
        const float SetSomNuoc = 0.08f;

        void SetTieng(float t, float to, float cao) => At(Mathf.Max(0, t - SetSomNuoc), () => Nhip?.Invoke("set", to, cao));

        // một tia sét giáng xuống cham (chân tia: đất, hay chân đối thủ khi đánh trúng): khung set_danh cao hs (sáng nhất 0,09–0,27 s sau khi gọi),
        // bông trắng ở thân / chỗ chạm, rung; flash > 0: chớp màn trắng nhạt (hàm gọi giữ ≤ 3 lần / giây); vaoDich: thêm NuocPulse (đối thủ chớp
        // + giật); chop[0] (nếu có) = giờ sân lúc đánh: mây đen loé sáng theo
        void SetGiangNuoc(Vector2 cham, float hs, Vector2 than, float tH, bool vaoDich, float flash, float rung, int g, float[] chop = null)
        {
            cham.x = Mathf.Clamp(cham.x, 24, 536);
            if (cham.y - hs < -24) hs = cham.y + 24; // đỉnh tia chỉ vượt mép trên sân một chút (khuất sau mây)
            var art = KhungRieng("set_danh", 24, ref setDanhArt, ref setDanhTim);
            FbRieng(art, SetDanhDef, cham, hs, g, 42, 1.4f, 0, U(0, 1) < 0.5f, 0.95f);
            if (chop != null) chop[0] = T;
            if (flash > 0) FlashScreen?.Invoke(new Color(1, 1, 0.93f, flash));
            Shake?.Invoke(rung);
            At(0.06f, () =>
            {
                var tt = KhungRieng("trung_trang", 24, ref trungTrangArt, ref trungTrangTim);
                if (tt != null)
                    FbRieng(tt, TrungTrangDef, vaoDich ? than : cham + new Vector2(0, -0.08f * hs), (vaoDich ? 0.85f : 0.45f) * tH, g, 44, 1.4f, U(-20, 20),
                        U(0, 1) < 0.5f, 0.95f);
                else NFbPhat(g, 6.2f, vaoDich ? than : cham, Vector2.zero, 0.14f, NFb.ChopTron, 0.35f * tH, 0.6f * tH, U(0, 360), 0.3f, 0.2f);
                if (vaoDich) NuocPulse?.Invoke(0.6f);
            });
        }

        // ================= mây đen =================
        // cụm khói vẽ sẵn ("khoi", đoạn phồng hai tông khung 7–10.6) nhuộm xám chì sẫm, chập chờn qua lại tại chỗ (không bay lên, không vỡ), hiện
        // dần rồi tan dần; c = chân cụm (neo đáy khung khoi), h = cao khung; chop[0] = giờ sân tia sét gần nhất: mây loé sáng 0,07 s theo tia
        static readonly Color MayDenC = new Color(0.40f, 0.42f, 0.53f), MayChopC = new Color(0.80f, 0.82f, 0.94f);

        void MayDen(Vector2 c, float h, float life, int g, float layer, float[] chop, float fadeIn = 0.35f, float fadeOut = 0.45f)
        {
            var art = FbArt("khoi");
            if (art == null) return;
            var d = Fbs["khoi"];
            float f0 = U(7, 8.6f), ph = U(0, 6.28f), sp = U(0.7f, 1.1f);
            bool flip = U(0, 1) < 0.5f;
            var p = new P { pos = c, group = g, life = Mathf.Max(0.2f, life) };
            p.draw = (q, k, buf) =>
            {
                float a = Mathf.Min(1, q.age / fadeIn) * Mathf.Clamp01((q.life - q.age) / fadeOut);
                if (a < 0.02f) return;
                float fr = f0 + 1.8f * (0.5f + 0.5f * Mathf.Sin(q.age * sp * 2.2f + ph));
                float s = (0.82f + 0.18f * EaseOut(q.age / fadeIn)) * (1 + 0.03f * Mathf.Sin(q.age * 1.7f + ph));
                float sang = chop != null ? Mathf.Exp(-Mathf.Max(0, T - chop[0]) / 0.07f) : 0;
                var pos = q.pos + new Vector2(6 * Mathf.Sin(q.age * 0.9f + ph), 0);
                DrawFb(buf, art, d, fr, pos, h * s, q.group, layer, 0, flip, Color.Lerp(MayDenC, MayChopC, 0.6f * sang), a * 0.95f);
            };
            Add(p);
        }

        // ================= Giông Bão: sấm sét trong mưa giông (thêm vào NMuaGiong) =================
        // Người dùng: "chiêu cuối gọi thêm SẤM SÉT ... có tiếng sét đúng lúc mỗi tia". Năm tia theo GIỜ CỐ ĐỊNH so với khung dậm gậy T0 (giờ trúng
        // NMuaGiong trả về): GbSet; mỗi tia một tiếng qua Nhip "set" (SetTieng; bảng SkillSfx "mua_giong" khai set=fx_set). Tia 1, 3, 5 đánh vào đối thủ (tia 5
        // to nhất), tia 2 / 4 đánh xuống đất hai bên. Chớp màn ở tia 1, 3, 5 (≤ 3 lần / giây). Thêm 4 cụm mây đen phía sau mây mưa (loé theo tia).
        static readonly float[] GbSet = { 0.16f, 0.4f, 0.62f, 0.86f, 1.1f };

        void GbSamSet(Vector2 foeBody, Vector2 foeFeet, float tH, float T0, float yMay)
        {
            var chop = new float[] { -9 };
            float xa = Mathf.Max(40, foeFeet.x - 1.3f * tH), xb = Mathf.Min(500, foeFeet.x + 1.3f * tH);
            for (int i = 0; i < 4; i++)
            {
                float x = Mathf.Lerp(xa, xb, (i + 0.5f) / 4) + U(-0.1f, 0.1f) * tH;
                var c = new Vector2(Mathf.Clamp(x, 30, 510), yMay + U(0.02f, 0.14f) * tH);
                float h = U(0.62f, 0.8f) * tH, ti = Mathf.Max(0.05f, T0 - 0.75f) + 0.08f * i;
                At(ti, () => MayDen(c, h, Mathf.Max(0.6f, T0 + 1.5f - ti), Back, 8.5f, chop));
            }
            for (int k = 0; k < GbSet.Length; k++)
            {
                int kk = k;
                bool vao = (k & 1) == 0, cuoi = k == GbSet.Length - 1;
                SetTieng(T0 + GbSet[k], cuoi ? 1f : vao ? 0.85f : 0.6f, cuoi ? 0.9f : vao ? 0.97f : 1.1f);
                AtW(T0 + GbSet[k], () =>
                {
                    var cham = vao ? foeFeet + new Vector2(U(-0.06f, 0.06f) * tH, 3)
                        : foeFeet + new Vector2((kk == 1 ? -1 : 1) * U(0.62f, 0.9f) * tH, U(-6, 8));
                    float hs = (cuoi ? 1.75f : vao ? 1.55f : 1.35f) * tH;
                    SetGiangNuoc(cham, hs, foeBody, tH, vao, vao ? (cuoi ? 0.22f : kk == 0 ? 0.2f : 0.14f) : 0, cuoi ? 0.5f : vao ? 0.4f : 0.25f,
                        vao || cham.y >= foeFeet.y ? Front : Back, chop);
                    if (!vao) GToe(new Vector2(Mathf.Clamp(cham.x, 24, 536), cham.y), 0.55f * tH, Front);
                });
            }
        }
    }
}

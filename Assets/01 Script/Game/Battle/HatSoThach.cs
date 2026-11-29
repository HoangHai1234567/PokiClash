// Bộ SỌ THẠCH (suất thach_nhan, tướng khởi đầu đảo Thổ; thay Quỷ Đá 2026-11-29: người dùng "tướng thổ này bạn làm lệch với các tướng khác
// quá và cũng xấu ... nên đổi concept", chọn con gốc Sword x Staff monster_3353 làm dạng 1 "gen lại theo hệ đất", dạng 2 trên monster_3666).
// Khủng long sừng đội mai sọ sa thạch, lưng phủ tinh thể hổ phách. Rig: so_thach_1 / so_thach_2 (ArtGen/Spine/so_thach_rig.py,
// so_thach2_rig.py); ghi chú ArtGen/Spine/inbox/so_thach_ghichu.md. Khối hạt dùng chung của bộ Thổ (HatTho.cs: To*). Đi đường "n_"
// (StageView.PreFx / AtkFx → PlayNuoc).
// - n_so_huc1 / n_so_huc (đòn thường: lùi lấy đà rồi húc mai): chạm thân: sao kem, nổ sa thạch, dăm hổ phách văng theo hướng húc, vòng bụi.
// - n_so_ban1 / n_so_ban (chiêu mana "Tinh Thể Phóng": đâm sừng ở khung trúng): hạt hổ phách + cát xoắn vào mũi sừng, vòng co, viên tinh thể
//   lớn dần quay ở mũi sừng; đâm: chớp, ba (dạng 2 năm) tinh thể hai đầu nhọn bay xoè quạt găm vào đối thủ, mỗi viên vỡ thành dăm.
// - n_so_dia1 / n_so_dia (chiêu cuối "Địa Chấn Tinh Thể", người dùng chọn hướng A 2026-11-29: nhảy lên dập đất, đứng tại chỗ): lấy đà hạt
//   hổ phách bị hút vào gai lưng, sỏi nảy; bật: vòng bụi; rơi: vệt gió dọc; DẬP (khung trúng): chớp lớn, hai vòng chấn, hố, tường bụi, đá văng,
//   VẾT NỨT bò tới đối thủ (dạng 2 ba vết toả quạt), tinh thể nhỏ trồi dọc vết nứt; quanh đối thủ BA ĐỢT cụm tinh thể hổ phách đâm lên (hai
//   bên, sau lưng, rồi cụm khổng lồ ngay dưới nó: trúng), giữ, rung, rồi VỠ cả loạt: chớp, mảnh hổ phách bay tung, bụi; dạng 2 cụm nhiều và
//   to hơn, thêm mưa mảnh hổ phách. Trả giờ cụm khổng lồ trồi.
// Tinh thể là lưới tô phẳng hai tông hổ phách gần nhau, viền mực, cạnh mặt bằng nét chì (không mảng sáng tối, không quầng).
using System;
using System.Collections.Generic;
using UnityEngine;

namespace PokiClash
{
    public sealed partial class HatLua
    {
        const float SoDiaT = 1.10f, SoBatF = 0.455f;   // chiêu cuối dạng 1: giờ dập đất (trúng) của clip skill so_thach_1; phần giờ lúc rời đất
        const float SoDia2RoiF = 0.29f, SoDia2GongF = 0.59f; // dạng 2 (so_thach_2, trúng 1,24 s): phần giờ lúc chân trước rời đất, lúc gồng
        const float SoBanT = 0.93f, SoTuF = 0.17f;     // chiêu mana: giờ đâm sừng (nhả) của clip cast; phần giờ lúc bắt đầu tụ
        // lớp lưới nhân màu với ô vân chì (~0,85) nên chọn tông đậm, ít xanh để ra gần màu gai lưng của tướng (244, 168, 45)
        static readonly Color SoPhach = C(255, 170, 18), SoPhach2 = C(255, 208, 70), SoPhachNet = C(170, 82, 8);

        // ---------- hình tinh thể ----------

        // nét chì mảnh (cạnh mặt tinh thể)
        void SoNet(int g, float lay, Vector2 a, Vector2 b, float w, Color col, float al)
        {
            var d = b - a;
            if (d.sqrMagnitude < 1e-3f) return;
            var nn = new Vector2(-d.y, d.x).normalized * (0.5f * w);
            int s0 = mp.Count;
            mp.Add(a + nn); mp.Add(b + nn); mp.Add(b - nn); mp.Add(a - nn);
            MFill(g, lay, s0, 4, col, al, false);
        }

        // một tinh thể mọc từ đất: chân o, hướng lên u (đơn vị), dài h, rộng w. Thân hổ phách, mặt trái tông sáng hơn chút, sống giữa + đai vai
        // bằng nét chì
        void SoVeTinh(int g, float lay, Vector2 o, Vector2 u, float h, float w, float a)
        {
            if (h < 3 || a < 0.02f) return;
            var n = new Vector2(-u.y, u.x);
            float hw = 0.5f * w;
            Vector2 b0 = o - n * hw, b1 = o + n * hw;
            Vector2 v0 = o - n * hw + u * (0.72f * h), v1 = o + n * (0.9f * hw) + u * (0.68f * h);
            Vector2 tip = o + n * (0.08f * w) + u * h;
            Vector2 r0 = o + n * (0.1f * w), r1 = r0 + u * (0.7f * h);
            int s0 = mp.Count;
            mp.Add(b0); mp.Add(v0); mp.Add(tip); mp.Add(v1); mp.Add(b1);
            MSolid(g, lay, s0, 5, SoPhach, a, Mathf.Clamp(0.03f * h, 1.6f, 2.6f));
            int s1 = mp.Count;
            mp.Add(b0); mp.Add(v0); mp.Add(tip); mp.Add(r1); mp.Add(r0);
            MFill(g, lay + 0.003f, s1, 5, SoPhach2, a, false);
            float lw = Mathf.Clamp(0.016f * h, 1.1f, 2.2f);
            SoNet(g, lay + 0.005f, r0, r1, lw, SoPhachNet, 0.8f * a);
            SoNet(g, lay + 0.005f, r1, tip, lw, SoPhachNet, 0.8f * a);
            SoNet(g, lay + 0.005f, v0, r1, lw, SoPhachNet, 0.65f * a);
            SoNet(g, lay + 0.005f, r1, v1, lw, SoPhachNet, 0.65f * a);
        }

        // tinh thể hai đầu nhọn (viên bay): tâm c, hướng mũi u, dài len, rộng w
        void SoVeTinhDoi(int g, float lay, Vector2 c, Vector2 u, float len, float w, float a)
        {
            if (len < 3 || a < 0.02f) return;
            var n = new Vector2(-u.y, u.x);
            float hl = 0.5f * len, hw = 0.5f * w;
            Vector2 duoi = c - u * hl, mui = c + u * hl;
            Vector2 lb = c - n * hw - u * (0.18f * len), lf = c - n * (0.9f * hw) + u * (0.16f * len);
            Vector2 rb = c + n * hw - u * (0.18f * len), rf = c + n * (0.9f * hw) + u * (0.16f * len);
            Vector2 sb = c - n * (0.1f * w) - u * (0.18f * len), sf = c - n * (0.1f * w) + u * (0.16f * len);
            int s0 = mp.Count;
            mp.Add(duoi); mp.Add(lb); mp.Add(lf); mp.Add(mui); mp.Add(rf); mp.Add(rb);
            MSolid(g, lay, s0, 6, SoPhach, a, Mathf.Clamp(0.04f * len, 1.6f, 2.4f));
            int s1 = mp.Count;
            mp.Add(duoi); mp.Add(lb); mp.Add(lf); mp.Add(mui); mp.Add(sf); mp.Add(sb);
            MFill(g, lay + 0.003f, s1, 6, SoPhach2, a, false);
            float lw = Mathf.Clamp(0.02f * len, 1.1f, 2f);
            SoNet(g, lay + 0.005f, duoi, sb, lw, SoPhachNet, 0.8f * a);
            SoNet(g, lay + 0.005f, sb, sf, lw, SoPhachNet, 0.8f * a);
            SoNet(g, lay + 0.005f, sf, mui, lw, SoPhachNet, 0.8f * a);
            SoNet(g, lay + 0.005f, lb, sb, lw, SoPhachNet, 0.6f * a);
            SoNet(g, lay + 0.005f, lf, sf, lw, SoPhachNet, 0.6f * a);
        }

        // CỤM TINH THỂ trồi từ đất: chân chan, cao h (viên chính), n viên (viên phụ thấp hơn, nghiêng xoè ra hai bên), nghiêng chung ang độ
        // (+ = ngả sang phải); viên chính trồi trong tLen (vượt 1,15 rồi về), viên phụ trễ dần; rung tắt dần; VỠ ở giây tVo kể từ lúc gọi:
        // chớp nhỏ, mảnh hổ phách văng, bụi. Lúc trồi: bụi + sỏi ở chân
        void SoCum(Vector2 chan, float h, int n, float ang, float tLen, float tVo, int group, float sc, float lay = 24, bool vo = true)
        {
            var dx = new float[n];
            var hk = new float[n];
            var ak = new float[n];
            var tre = new float[n];
            for (int j = 0; j < n; j++)
            {
                if (j == 0)
                {
                    hk[j] = 1;
                    ak[j] = ang;
                    continue;
                }
                int s = (j & 1) == 1 ? -1 : 1, r = (j + 1) / 2;
                dx[j] = s * (0.15f + 0.12f * (r - 1) + U(0, 0.05f)) * h;
                hk[j] = U(0.48f, 0.72f) / (0.8f + 0.2f * r);
                ak[j] = ang + s * (16 + 13 * (r - 1) + U(0, 8));
                tre[j] = 0.02f + 0.025f * j;
            }
            var p = new P { pos = chan, life = tVo + 0.05f, group = group };
            p.draw = (q, k, buf) =>
            {
                float t = q.age;
                for (int jj = n - 1; jj >= 0; jj--)
                {
                    float tt = t - tre[jj];
                    if (tt <= 0) continue;
                    float gg = tt < tLen ? 1.15f * EaseOut(tt / tLen) : tt < tLen + 0.06f ? Mathf.Lerp(1.15f, 1f, (tt - tLen) / 0.06f) : 1;
                    float rung = tt > tLen ? 1.8f * Mathf.Sin(46 * tt + 1.7f * jj) * Mathf.Exp(-3.5f * (tt - tLen)) : 0;
                    float a = (ak[jj] + rung) * Mathf.Deg2Rad;
                    var u = new Vector2(Mathf.Sin(a), -Mathf.Cos(a));
                    float hh = h * hk[jj] * gg;
                    SoVeTinh(q.group, lay + 0.02f * (n - jj), q.pos + new Vector2(dx[jj], 0), u, hh, 0.3f * h * hk[jj], 1);
                }
            };
            p.upd = (q, dt, s) =>
            {
                if (q.hit || q.age < tVo) return;
                q.hit = true;
                q.dead = true;
                if (!vo) return;
                for (int jj = 0; jj < n; jj++)
                {
                    float a = ak[jj] * Mathf.Deg2Rad;
                    var u = new Vector2(Mathf.Sin(a), -Mathf.Cos(a));
                    var c = q.pos + new Vector2(dx[jj], 0) + u * (0.5f * h * hk[jj]);
                    int nm = jj == 0 ? 3 : 1;
                    for (int m = 0; m < nm; m++)
                    {
                        float b = s.U(0, 6.28f);
                        s.ToManhPhach(c + u * s.U(-0.2f, 0.3f) * h * hk[jj], new Vector2(Mathf.Cos(b) * s.U(160, 320), -s.U(220, 420)) * sc,
                            s.U(0.16f, 0.24f) * h * hk[jj] + 6 * sc, s.U(5, 8) * sc, chan.y + s.U(-6, 10) * sc);
                    }
                }
                s.ToChop(q.pos + new Vector2(0, -0.5f * h), 0.6f * h, q.group, 0.1f);
                s.ToCum(q.pos + new Vector2(0, -4 * sc), new Vector2(0, -40) * sc, 0.12f * h + 6 * sc, 2, q.group, 0.6f, FbCatC);
            };
            Add(p);
            // lúc trồi: bụi ở chân, sỏi
            ToCum(chan + new Vector2(0, -3 * sc), new Vector2(0, -30) * sc, 0.1f * h + 5 * sc, 2, group, 0.55f, FbCatC);
            for (int m = 0; m < 2; m++)
                ToSoi(chan + new Vector2(U(-0.2f, 0.2f) * h, -4 * sc), new Vector2(U(-120, 120), -U(180, 300)) * sc, U(2.5f, 4) * sc, ToDa2,
                    chan.y + U(-3, 6) * sc);
        }

        // viên tinh thể bay theo đường cong bậc hai a → (điều khiển k) → b trong tb, có hai bóng nhoè phía sau; xoay nhẹ quanh trục bay
        void SoDan(Vector2 a, Vector2 kk, Vector2 b, float tb, float len, float w)
        {
            var p = new P { pos = a, life = tb, group = Front };
            p.draw = (q, k, buf) =>
            {
                for (int j = 2; j >= 0; j--)
                {
                    float u = Mathf.Clamp01(k - 0.07f * j);
                    float iu = 1 - u;
                    var pos = iu * iu * a + 2 * iu * u * kk + u * u * b;
                    var d = Unit(2 * iu * (kk - a) + 2 * u * (b - kk));
                    float co = 0.85f + 0.15f * Mathf.Sin(30 * q.age);
                    if (j == 0) SoVeTinhDoi(Front, 46, pos, d, len, w * co, 1);
                    else Put(buf, Front, 45.5f, S("needle_0"), j == 1 ? SoPhach2 : ToCat3, pos, len * (1.1f - 0.15f * j), 0.22f, TipAngle(d), j == 1 ? 0.5f : 0.28f);
                }
            };
            Add(p);
        }

        // ---------- đòn thường ----------

        // ĐÒN THƯỜNG: húc mai chạm thân
        public float NSoHuc(Vector2 casterFeet, float casterH, Vector2 foeFeet, Vector2 foeBody, float tH, float lead, int dang = 2)
        {
            bool d1 = dang == 1;
            float L = Mathf.Max(0.05f, lead), dir = foeFeet.x >= casterFeet.x ? 1 : -1, sc = tH / 150f;
            At(L, () =>
            {
                var c = foeBody + new Vector2(-dir * 0.18f * tH, 0.03f * tH);
                ToChop(c, (d1 ? 0.42f : 0.55f) * tH, Front, 0.1f);
                ToNo(c, foeFeet.y, tH, d1 ? 1.1f : 1.5f, ToSaThach, ToDa2, new Vector2(dir, 0));
                for (int i = 0; i < (d1 ? 3 : 5); i++)
                    ToManhPhach(c + U2(-6, 6), new Vector2(dir * U(160, 320), -U(200, 380)) * sc, U(14, 20) * sc, U(6, 8) * sc, foeFeet.y + U(-4, 8) * sc);
                ToVong(foeFeet, (d1 ? 60 : 80) * sc);
                Shake?.Invoke(d1 ? 0.18f : 0.26f);
            });
            return L;
        }

        // ---------- chiêu mana ----------

        // CHIÊU MANA "Tinh Thể Phóng": tụ ở mũi sừng, đâm sừng, tinh thể hai đầu nhọn bay xoè quạt găm vào đối thủ. Trả giờ viên đầu trúng
        public float NSoBan(Vector2 casterFeet, float casterH, Vector2 mouth, Vector2 foeFeet, Vector2 foeBody, float tH, float lead, int dang = 2)
        {
            bool d1 = dang == 1;
            float L = Mathf.Max(0.25f, lead), dir = foeFeet.x >= casterFeet.x ? 1 : -1, sc = tH / 150f, sH = casterH / 150f;
            var mo = mouth.sqrMagnitude > 1 ? mouth : casterFeet + new Vector2(dir * 0.75f * casterH, -0.65f * casterH);
            Func<float, Vector2> dinh = _ => mo;
            float t0 = SoTuF * L;
            // TỤ: hạt hổ phách + cát xoắn vào mũi sừng, vòng co
            Every(t0, L - 0.06f, x => 12 + 22 * x, x =>
            {
                float a = U(0, 6.28f);
                var p0 = mo + new Vector2(Mathf.Cos(a), 0.8f * Mathf.Sin(a)) * (U(0.4f, 0.7f) * casterH);
                ToHut(p0, dinh, U(0.26f, 0.36f), U(2f, 3.2f) * sH, U(0, 1) < 0.55f ? SoPhach : ToCat, 2f, 1.2f);
            });
            foreach (float f in new[] { 0.42f, 0.66f, 0.86f })
                At(f * L, () => ToVongCo(dinh, 46 * sH, 0.24f, SoPhach2));
            // viên tinh thể ở mũi sừng: lớn dần, quay nhanh dần; biến mất lúc phóng
            At(t0, () =>
            {
                var pt = new P { pos = mo, life = Mathf.Max(0.05f, L - t0), group = Front };
                pt.draw = (q, kk, buf) =>
                {
                    float g = EaseOut(kk), a = q.age * (3 + 9 * kk);
                    SoVeTinhDoi(Front, 46.5f, q.pos, new Vector2(Mathf.Sin(a), -Mathf.Cos(a)), (d1 ? 0.42f : 0.5f) * casterH * g, (d1 ? 0.19f : 0.23f) * casterH * g, 1);
                };
                Add(pt);
            });
            int nb = d1 ? 3 : 5;
            float dist = Vector2.Distance(mo, foeBody), tb = Mathf.Clamp(dist / 1500f, 0.16f, 0.3f);
            var nrm = new Vector2(-(foeBody - mo).y, (foeBody - mo).x).normalized;
            At(L, () =>
            {
                ToChop(mo, 0.32f * casterH, Front, 0.1f);
                Shake?.Invoke(0.12f);
                for (int m = 0; m < 6; m++)
                    Spark(mo, new Vector2(dir, U(-0.6f, 0.6f)), U(220, 380), U(0.14f, 0.22f), U(5, 8), 0);
            });
            for (int i = 0; i < nb; i++)
            {
                int j = i;
                float lech = j - 0.5f * (nb - 1), tre = 0.055f * j;
                var dich = foeBody + new Vector2(-dir * U(0.05f, 0.15f) * tH, lech * 0.11f * tH);
                var kk = Vector2.Lerp(mo, dich, 0.45f) + nrm * (lech * 0.22f * dist) + new Vector2(0, -0.08f * dist);
                At(L + tre, () => SoDan(mo, kk, dich, tb, (d1 ? 0.5f : 0.56f) * casterH, (d1 ? 0.21f : 0.24f) * casterH));
                At(L + tre + tb, () =>
                {
                    bool cuoi = j == nb - 1;
                    ToNo(dich, foeFeet.y, tH, cuoi ? (d1 ? 1.3f : 1.6f) : 0.85f, SoPhach, ToSaThach, new Vector2(dir, 0));
                    for (int m = 0; m < (cuoi ? 4 : 2); m++)
                        ToManhPhach(dich + U2(-6, 6), new Vector2(dir * U(80, 260), -U(180, 360)) * sc, U(12, 18) * sc, U(5, 7) * sc, foeFeet.y + U(-4, 8) * sc);
                    if (cuoi)
                    {
                        ToChop(dich, 0.45f * tH, Front, 0.1f);
                        ToVong(foeFeet, (d1 ? 70 : 90) * sc);
                    }
                    Shake?.Invoke(cuoi ? 0.2f : 0.1f);
                });
            }
            return L + tb;
        }

        // ---------- chiêu cuối ----------

        // CHIÊU CUỐI "Địa Chấn Tinh Thể": bật lên, dập đất, vết nứt, ba đợt cụm tinh thể quanh đối thủ, vỡ cả loạt. Trả giờ cụm khổng lồ trồi
        public float NSoDia(Vector2 casterFeet, float casterH, Vector2 foeFeet, Vector2 foeBody, float tH, float lead, int dang = 2)
        {
            bool d1 = dang == 1;
            float L = Mathf.Max(0.4f, lead), k = L / SoDiaT, dir = foeFeet.x >= casterFeet.x ? 1 : -1, sc = tH / 150f, sH = casterH / 150f;
            float tBat = (d1 ? SoBatF : SoDia2RoiF) * L;
            // chỗ gai lưng và chỗ dập (dạng 1 mai húc đất trước mặt; dạng 2 hai chân trước to nện xa phía trước)
            var lung = casterFeet + (d1 ? new Vector2(-dir * 0.22f * casterH, -0.7f * casterH) : new Vector2(-dir * 0.05f * casterH, -0.85f * casterH));
            var nen = casterFeet + new Vector2(dir * (d1 ? 0.35f : 0.4f) * casterH, 0);
            // LẤY ĐÀ: hạt hổ phách + cát + sỏi bị hút xoắn vào gai lưng; sỏi quanh chân nảy lên; vòng co trên lưng
            Func<float, Vector2> dinhLung = _ => lung;
            Every(0.02f, Mathf.Max(0.03f, tBat - 0.02f), x => 12 + 20 * x, x =>
            {
                float a = U(0, 6.28f);
                var p0 = casterFeet + new Vector2(Mathf.Cos(a) * U(0.5f, 0.85f) * casterH, U(-8, 4));
                float r = U(0, 1);
                ToHut(p0, dinhLung, U(0.26f, 0.36f), U(2.2f, 3.4f) * sH, r < 0.45f ? SoPhach : r < 0.75f ? ToCat : ToDa2, 2f, 1f);
            });
            Every(0, tBat, d1 ? 10 : 14, x =>
                ToSoi(casterFeet + new Vector2(U(-0.6f, 0.6f) * casterH, -2), new Vector2(U(-30, 30), -U(120, 220)) * sH, U(2, 3.5f) * sH, ToDa2,
                    casterFeet.y + 3 * sH));
            At(0.45f * tBat, () => ToVongCo(dinhLung, 56 * sH, 0.24f, SoPhach2));
            At(0.8f * tBat, () => Shake?.Invoke(0.08f));
            // BẬT: vòng bụi, hai cụm bụi, đá văng
            At(tBat, () =>
            {
                ToVong(casterFeet, 80 * sH, 0.4f);
                for (int d = -1; d <= 1; d += 2)
                    ToCum(casterFeet + new Vector2(d * 0.3f * casterH, -4 * sH), new Vector2(d * 120, -30) * sH, 13 * sH, 3, Front, 0, FbCatC);
                for (int j = 0; j < 3; j++)
                    Rock(casterFeet + new Vector2(U(-0.3f, 0.3f) * casterH, -4), new Vector2(U(-160, 160), -U(240, 360)) * sH, casterFeet.y + U(-4, 6), U(8, 12) * sH);
                Shake?.Invoke(0.12f);
            });
            if (!d1) // GỒNG (dạng 2, chồm đứng giữ): dăm hổ phách bắn khỏi gai lưng, sỏi rơi từ thân, rung nhẹ hai nhịp
            {
                float tG = SoDia2GongF * L;
                Every(tG - 0.1f, L - 0.08f, 22, x =>
                    Spark(lung + U2(-0.35f, 0.35f) * casterH, new Vector2(U(-0.8f, 0.8f), -1), U(260, 420) * sH, U(0.18f, 0.28f), U(5, 8) * sH, 600));
                Every(tG - 0.1f, L - 0.05f, 10, x =>
                    ToSoi(casterFeet + new Vector2(U(-0.4f, 0.5f) * casterH * dir, -U(0.4f, 0.8f) * casterH), new Vector2(U(-40, 40), 60) * sH, U(2.5f, 4) * sH, ToDa2,
                        casterFeet.y + U(-2, 6) * sH));
                At(tG, () => { Shake?.Invoke(0.1f); ToVongCo(dinhLung, 80 * sH, 0.26f, SoPhach2); });
                At(0.5f * (tG + L), () => Shake?.Invoke(0.08f));
            }
            // RƠI: vệt gió dọc quanh thân trong 0,16 s trước khi chạm (dạng 2 chỉ ở nửa trước thân đang giáng xuống)
            Every(Mathf.Max(tBat, L - (d1 ? 0.16f * k : 0.14f)), L, d1 ? 46 : 30, x =>
            {
                var c = casterFeet + (d1 ? new Vector2(U(-0.55f, 0.55f) * casterH, -U(0.35f, 1.25f) * casterH)
                    : new Vector2(dir * U(0.1f, 0.7f) * casterH, -U(0.3f, 1.1f) * casterH));
                float dl = U(0.3f, 0.5f) * casterH;
                var pv = new P { pos = c, vel = new Vector2(0, U(700, 1000)) * sH, life = U(0.1f, 0.15f), group = U(0, 1) < 0.5f ? Front : Back };
                pv.draw = (q, kk, buf) => Put(buf, q.group, 45, S("needle_0"), ToCat3, q.pos, dl, 0.12f, TipAngle(new Vector2(0, 1)), Mathf.Sin(kk * Mathf.PI) * 0.8f);
                Add(pv);
            });
            // DẬP
            var dich = foeFeet + new Vector2(-dir * 0.12f * tH, 2);
            float Lan = d1 ? 0.22f : 0.2f;
            At(L, () =>
            {
                ToChop(nen + new Vector2(0, -0.12f * casterH), (d1 ? 0.55f : 0.68f) * casterH, Front, 0.12f);
                ToVong(nen, (d1 ? 130 : 165) * sH, 0.55f);
                ToHo(nen, (d1 ? 36 : 46) * sH);
                for (int d = -1; d <= 1; d += 2)
                {
                    ToCum(nen + new Vector2(d * 40 * sH, -4 * sH), new Vector2(d * 150, -50) * sH, 16 * sH, d1 ? 4 : 5, Front, 0, FbCatC);
                    ToCum(nen + new Vector2(d * 70 * sH, -10 * sH), new Vector2(d * 90, -70) * sH, 14 * sH, 3, Back, 0, FbCatC);
                }
                for (int j = 0; j < (d1 ? 5 : 8); j++)
                    Rock(nen + new Vector2(U(-0.4f, 0.4f) * casterH, -6), new Vector2(U(-280, 280), -U(300, 520)) * sH, casterFeet.y + U(-4, 8), U(10, 16) * sH);
                for (int j = 0; j < (d1 ? 4 : 6); j++)
                    ToManhPhach(lung + U2(-20, 20) * sH, new Vector2(U(-260, 260), -U(260, 440)) * sH, U(16, 24) * sH, U(6, 9) * sH, casterFeet.y + U(-4, 8) * sH);
                Shake?.Invoke(d1 ? 0.45f : 0.55f);
                ToNut(nen, dich, Lan, sc);
                if (!d1)
                    for (int d = -1; d <= 1; d += 2)
                        ToNut(nen, foeFeet + new Vector2(dir * 0.35f * tH, d * 16 * sc), Lan + 0.05f, sc * 0.8f);
            });
            At(L + 0.12f, () => ToVong(nen, (d1 ? 185 : 235) * sH, 0.5f));
            if (d1) // hai nhịp nảy chạm lại đất (1,32 / 1,62 s của clip): bụi nhỏ, rung nhẹ; gai lưng loé (~1,23 s): dăm hổ phách bắn lên
            {
                foreach (float tn in new[] { 1.32f, 1.62f })
                    At(tn * k, () =>
                    {
                        for (int d = -1; d <= 1; d += 2)
                            ToCum(casterFeet + new Vector2(d * 0.28f * casterH, -3 * sH), new Vector2(d * 80, -20) * sH, 10 * sH, 2, Front, 0.5f, FbCatC);
                        Shake?.Invoke(0.08f);
                    });
                At(1.23f * k, () =>
                {
                    for (int m = 0; m < 6; m++)
                        Spark(lung + U2(-0.2f, 0.2f) * casterH, new Vector2(U(-0.7f, 0.7f), -1), U(240, 380) * sH, U(0.16f, 0.24f), U(5, 7) * sH, 600);
                    ToVongCo(dinhLung, 40 * sH, 0.18f, SoPhach2);
                });
            }
            // tinh thể nhỏ trồi dọc vết nứt, to dần về phía đối thủ, tự vỡ sớm
            int nd = d1 ? 3 : 5;
            for (int i = 1; i <= nd; i++)
            {
                float f = i / (nd + 1f);
                var ch = Vector2.Lerp(nen, dich, f);
                At(L + Lan * f, () => SoCum(ch, Mathf.Lerp(0.3f, 0.5f, f) * tH, 2, U(-10, 10), 0.07f, 0.34f, U(0, 1) < 0.5f ? Front : Back, sc, 23));
            }
            // BA ĐỢT cụm tinh thể quanh đối thủ: hai bên (lớp trước) → sau lưng (lớp sau, cao) → cụm khổng lồ ngay dưới nó (trúng); vỡ cùng lúc
            float tDot = L + Lan, tTo = tDot + 0.24f, tVo = tTo + (d1 ? 0.5f : 0.6f);
            float[] ben = d1 ? new[] { -0.62f, 0.62f } : new[] { -0.62f, 0.62f, -0.98f, 0.98f };
            for (int i = 0; i < ben.Length; i++)
            {
                float x0 = ben[i], t = tDot + (i >= 2 ? 0.05f : 0);
                At(t, () =>
                {
                    SoCum(foeFeet + new Vector2(x0 * tH, 4 * sc), (Mathf.Abs(x0) > 0.8f ? 0.7f : 0.88f) * tH, 3, Mathf.Sign(x0) * 20, 0.08f, tVo - t, Front, sc);
                    ToNo(foeFeet + new Vector2(x0 * tH, -0.2f * tH), foeFeet.y, tH, 0.55f, ToCat2, ToSaThach);
                    Shake?.Invoke(0.14f);
                });
            }
            float[] sau = d1 ? new[] { -0.32f, 0.32f } : new[] { -0.36f, 0.36f, 0f };
            for (int i = 0; i < sau.Length; i++)
            {
                float x0 = sau[i], t = tDot + 0.1f + 0.03f * i;
                At(t, () => SoCum(foeFeet + new Vector2(x0 * tH, -8 * sc), (x0 == 0 ? 1.3f : 1.1f) * tH, 3, x0 * 30, 0.08f, tVo - t, Back, sc));
            }
            At(tTo, () =>
            {
                SoCum(foeFeet + new Vector2(dir * 0.06f * tH, 3 * sc), (d1 ? 1.6f : 2.0f) * tH, d1 ? 4 : 5, dir * 4, 0.09f, tVo - tTo, Front, sc, 25);
                ToChop(foeBody, (d1 ? 0.6f : 0.75f) * tH, Front, 0.12f);
                ToNo(foeBody + new Vector2(0, 10 * sc), foeFeet.y, tH, d1 ? 2.0f : 2.5f, ToSaThach, ToDa2);
                ToVong(foeFeet, (d1 ? 120 : 150) * sc, 0.55f);
                ToHo(foeFeet, (d1 ? 30 : 40) * sc);
                for (int d = -1; d <= 1; d += 2)
                    ToCum(foeFeet + new Vector2(d * 0.4f * tH, -4 * sc), new Vector2(d * 150, -50) * sc, 15 * sc, 4, Front, 0, FbCatC);
                Shake?.Invoke(d1 ? 0.5f : 0.65f);
            });
            // VỠ cả loạt: chớp lớn ở đối thủ, rung, vòng (mảnh từng cụm do SoCum tự văng)
            At(tVo, () =>
            {
                ToChop(foeBody + new Vector2(0, -0.1f * tH), (d1 ? 0.8f : 1f) * tH, Front, 0.14f);
                ToVong(foeFeet, (d1 ? 150 : 190) * sc, 0.5f);
                Shake?.Invoke(d1 ? 0.35f : 0.45f);
            });
            if (!d1) // mưa mảnh hổ phách sau khi vỡ
                Every(tVo + 0.05f, tVo + 0.55f, 18, x =>
                    ToPhaLe(foeFeet + new Vector2(U(-0.9f, 0.9f) * tH, -U(1.5f, 1.9f) * tH), new Vector2(U(-60, 60), U(420, 600)) * sc, U(18, 26) * sc,
                        U(7, 9) * sc, 1.2f, foeFeet.y + U(-6, 8) * sc, null, foeFeet.y));
            return tTo;
        }
    }
}

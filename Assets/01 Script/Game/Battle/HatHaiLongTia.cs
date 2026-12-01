// Hải Long: LOẠT THỦY TIA (2026-11-25, người dùng xem hộp chi tiết tướng: "chiêu mana con này nhìn yếu quá, làm nó bắn thành nhiều laser
// beam đi"). Thay Loạt thủy cầu (NLoatCau, HatNuocChieu.cs — giữ nguyên hàm): mỗi đầu bắn một tia kiểu Water Laser (NLaser, HatNuocGoi.cs)
// đúng lúc đầu đó vươn ra trong clip cast (mốc miệng từng đầu, giờ vươn: HlDau* / HlGio* / HlMz* đo trên .atomik, dùng chung với
// NLoatCau). Dạng 1 một đầu bắn ba tia toả (giữa dày nhất), dạng 2 ba đầu, dạng 3 năm đầu. Các tia hội tụ vào thân đối thủ ở những điểm
// lệch nhau, so le giờ bắn và giờ tắt (không cùng bật cùng tắt); tia đầu chính dày, các đầu phụ mảnh hơn. Không có bộ nước shader thì về
// tia nước cũ. Trả giờ tia đầu tiên chạm.
using System.Collections.Generic;
using UnityEngine;

namespace PokiClash
{
    public sealed partial class HatLua
    {
        // giữ dáng nhả sau giờ trúng (StageView: bảng giữ của mã "n_loat_tia"): đầu chót vươn trễ 0,25 s + tia sống ~0,7 s
        public const float LoatTiaGiu = 0.95f;

        public float NLoatTia(Vector2 casterFeet, float casterH, Vector2 mouth, Vector2 foeBody, Vector2 foeFeet, float tH, float lead)
        {
            if (!NS) return NTiaNuoc(false, casterFeet, casterH, mouth, foeBody, foeFeet, tH, lead);
            float dir = foeFeet.x < casterFeet.x ? -1 : 1, H = Mathf.Max(1, casterH);
            float mzX = (mouth.x - casterFeet.x) * dir / H, mzY = (casterFeet.y - mouth.y) / H;
            int dang = mzX < 0.31f ? 3 : mzY > 0.6f ? 2 : 1;
            var dau = dang == 3 ? HlDau3 : dang == 2 ? HlDau2 : HlDau1;
            var gio = dang == 3 ? HlGio3 : dang == 2 ? HlGio2 : HlGio1;
            var mz = dang == 3 ? HlMz3 : dang == 2 ? HlMz2 : HlMz1;
            float k = Mathf.Max(0.3f, lead) / 1.0f;
            float dayChinh = Mathf.Clamp(0.15f * casterH, 18, 34), dayPhu = Mathf.Clamp(0.105f * casterH, 12, 24);
            // (miệng, giờ vươn, lệch điểm trúng theo thân đối thủ (phần tH), dày)
            var tia = new List<(Vector2 g, float t0, Vector2 lech, float day)>();
            if (dau.Length == 1)
            {
                var g = LechRig(mouth, casterFeet, casterH, foeFeet, dau[0], mz);
                tia.Add((g, gio[0] * k, new Vector2(0, -0.05f), dayChinh * 1.15f));
                tia.Add((g, gio[0] * k + 0.08f, new Vector2(0.06f, -0.3f), dayPhu));
                tia.Add((g, gio[0] * k + 0.15f, new Vector2(-0.04f, 0.18f), dayPhu));
            }
            else
            {
                float[] ly = { -0.05f, -0.3f, 0.16f, -0.18f, 0.06f };
                for (int i = 0; i < dau.Length; i++)
                    tia.Add((LechRig(mouth, casterFeet, casterH, foeFeet, dau[i], mz), gio[i] * k, new Vector2(U(-0.06f, 0.06f), ly[i % ly.Length]),
                        i == 0 ? dayChinh : dayPhu));
            }
            float tHit0 = float.MaxValue;
            for (int i = 0; i < tia.Count; i++)
            {
                var (g, t0, lech, day) = tia[i];
                bool chinh = i == 0;
                var hit = foeBody + new Vector2(-dir * 0.1f * tH + lech.x * tH, lech.y * tH);
                float dai = (hit - g).magnitude;
                float tVuon = Mathf.Clamp(dai / 2600f, 0.07f, 0.14f); // như NTiaKhung / TiaFb
                float tTu = Mathf.Max(0.05f, t0 - 0.06f);            // tia phóng theo cú vươn của đầu
                float tBan = (chinh ? 0.72f : 0.55f) + 0.04f * i;     // tắt so le
                tHit0 = Mathf.Min(tHit0, tTu + tVuon);
                var gg = g;
                var hh = hit;
                NLaser(() => gg, () => hh, day, tTu, tBan, Front, chinh ? 1f : 0.75f, chinh ? 1f : 0.7f, casterFeet.y, foeFeet.y);
                AtW(tTu, () => Shake?.Invoke(chinh ? 0.28f : 0.14f));
                AtW(tTu + tVuon, () => NuocPulse?.Invoke(chinh ? 0.6f : 0.35f));
            }
            return tHit0;
        }

        // ================= BÃO GIÔNG chiêu cuối Hải Long (2026-12-01) =================
        // Người dùng: "chiêu cuối gọi thêm NHIỀU MÂY ĐEN, LỐC XOÁY, SẤM CHỚP (dạng cuối nhiều nhất), tiếng sét mỗi tia; lốc dùng lại hình lốc
        // sẵn có". Thay HaiLongBao (HatFbThuy.cs: lốc phụ + sét giờ ngẫu nhiên; sét khung set_danh chưa từng hiện vì HatFlip.Fbs thiếu dòng) ở
        // cả ba dạng, không đổi giờ trúng / giờ giữ / giờ trả về của chiêu chính:
        //  - mây đen (MayDen, HatNuocDan.cs): dải mây trên đầu đối thủ kéo tới từ tMay (lúc rồng gồng, trước tiếng gầm), loé sáng theo từng tia;
        //    dạng 1 / 2 / 3: 6 / 8 / 11 cụm, dạng 3 dải rộng hơn;
        //  - lốc nước phụ (khung loc_nuoc, như HaiLongBao): 3 / 4 / 5 cột quanh đối thủ, cột i mọc ở t0 + 0,12 i, sống tới t1 (tắt dần 0,35 s
        //    cuối), cột sau lưng đối thủ ở lớp sau tướng, chân mỗi cột toé nước; bảng tiếng lốc dùng giờ này;
        //  - sét (SetGiangNuoc) theo GIỜ CỐ ĐỊNH so với giờ trúng tR mà chiêu trả về (HlSet*), mỗi tia một tiếng qua Nhip "set" (bảng SkillSfx
        //    "hai_long:<mã>" khai set=fx_set): tia gần 0 là tia chính (to nhất, đánh vào đối thủ), tia cuối cũng vào đối thủ, các tia khác đánh xuống chân các cột
        //    lốc / quanh sân; chớp màn chỉ ở tia chính, tia cuối và (dạng 3) tia giữa (≤ 3 lần / giây).
        static readonly float[] HlSet1 = { -0.45f, -0.2f, 0.04f, 0.26f, 0.46f };
        static readonly float[] HlSet2 = { -0.3f, 0, 0.16f, 0.32f, 0.5f, 0.68f, 0.86f };
        static readonly float[] HlSet3 = { -0.15f, 0, 0.14f, 0.3f, 0.46f, 0.62f, 0.8f, 1.0f, 1.22f };
        static readonly Vector2[] HlLocCho =
        {
            new Vector2(-1.05f, -0.12f), new Vector2(1.0f, -0.1f), new Vector2(0.35f, -0.36f), new Vector2(-0.55f, 0.28f), new Vector2(-1.55f, 0.04f),
            new Vector2(1.5f, 0.08f),
        };

        // tMay: giờ mây bắt đầu kéo tới; t0: giờ cột lốc phụ đầu tiên mọc; tR: giờ trúng chiêu trả về (mốc sét); t1: hết bão
        void HlGiong(Vector2 foeFeet, float tH, float tMay, float t0, float tR, float t1, int dang)
        {
            if (WId() != "hai_long") return;
            var set = dang >= 3 ? HlSet3 : dang == 2 ? HlSet2 : HlSet1;
            int soMay = dang >= 3 ? 11 : dang == 2 ? 8 : 6, soLoc = dang >= 3 ? 5 : dang == 2 ? 4 : 3;
            var chop = new float[] { -9 };
            Vector2 Cho(int i)
            {
                var p = foeFeet + HlLocCho[i % HlLocCho.Length] * tH;
                p.x = Mathf.Clamp(p.x, 24, 536);
                return p;
            }
            // ---- mây đen: dải ngang trên đầu đối thủ, cụm giữa to và thấp hơn
            // dải mây cắt theo mép sân trước rồi mới chia đều (đối thủ sát mép thì mây không dồn đống ở mép)
            float rong = dang >= 3 ? 1.95f : dang == 2 ? 1.75f : 1.55f;
            float xa = Mathf.Max(40, foeFeet.x - rong * tH), xb = Mathf.Min(500, foeFeet.x + rong * tH);
            float yMay = Mathf.Max(foeFeet.y - 1.45f * tH, 30);
            for (int i = 0; i < soMay; i++)
            {
                float x = Mathf.Lerp(xa, xb, (i + 0.5f) / soMay) + U(-0.08f, 0.08f) * tH;
                bool giua = Mathf.Abs(x - foeFeet.x) < 0.7f * tH;
                float h = U(0.55f, 0.75f) * tH * (giua ? 1.15f : 1) * (dang >= 3 ? 1.1f : 1);
                var c = new Vector2(Mathf.Clamp(x, 26, 514), yMay + (giua ? 0.06f : 0) * tH + U(-0.06f, 0.1f) * tH + 0.3f * h);
                float ti = tMay + 0.05f * i + U(0, 0.08f);
                float life = Mathf.Max(0.6f, t1 + 0.35f - ti);
                float lay = 8 + 0.01f * (i % 5);
                At(ti, () => MayDen(c, h, life, Back, lay, chop));
            }
            // ---- lốc nước phụ (khung loc_nuoc như HaiLongBao): mọc lệch giờ 0,12 s quanh đối thủ, trôi lắc nhẹ, chân toé nước
            if (FbNuoc("loc_nuoc"))
                for (int i = 0; i < Mathf.Min(soLoc, HlLocCho.Length); i++)
                {
                    float ti = t0 + 0.12f * i, life = Mathf.Max(0.5f, t1 - ti), hl = U(1.1f, 1.4f) * tH, A = 0.08f * tH, ph = U(0, 6.28f);
                    var p0 = Cho(i);
                    bool sau = HlLocCho[i].y < 0;
                    AtW(Mathf.Max(0.02f, ti), () =>
                    {
                        LocNuocFb(t => p0 + new Vector2(A * Mathf.Sin(t * 1.6f + ph), 0.25f * A * Mathf.Cos(t * 1.3f + ph)),
                            t => hl * (0.15f + 0.85f * EaseOut(t / 0.22f)) * (1 - 0.3f * SmoothStep(life - 0.35f, life, t)), life, sau ? Back : Front,
                            sau ? 16 : 19, sau ? 1 : 0.8f, U(0, 1) < 0.5f, U(0, 24), 1.3f, 1.15f, 0.15f, 0.35f, 4);
                        ToeNuoc(p0 + new Vector2(0, 2), 0.7f * tH, 1.5f, sau ? Back : Front, sau ? 17 : 20, 0.85f);
                    });
                }
            // ---- sét theo giờ cố định so với tR
            int chinh = 0;
            for (int k = 1; k < set.Length; k++)
                if (Mathf.Abs(set[k]) < Mathf.Abs(set[chinh])) chinh = k;
            var than = foeFeet + new Vector2(0, -0.55f * tH);
            for (int k = 0; k < set.Length; k++)
            {
                bool laChinh = k == chinh, cuoi = k == set.Length - 1, giua = dang >= 3 && k == 5;
                bool vao = laChinh || cuoi || giua;
                Vector2 cham;
                if (vao) cham = foeFeet + new Vector2(laChinh ? 0 : U(-0.1f, 0.1f) * tH, 3);
                else if ((k & 1) == 1 || k < 2) cham = Cho(k % Mathf.Max(1, soLoc)) + new Vector2(U(-0.08f, 0.08f) * tH, 2); // chân một cột lốc
                else cham = foeFeet + new Vector2((U(0, 1) < 0.5f ? -1 : 1) * U(0.5f, 1.3f) * tH, U(-0.3f, 0.25f) * tH);
                float hs = (laChinh ? 1.95f : vao ? 1.7f : U(1.4f, 1.65f)) * tH;
                float flash = laChinh ? 0.24f : cuoi ? 0.2f : giua ? 0.14f : 0;
                float rung = laChinh ? 0.55f : vao ? 0.42f : 0.3f;
                int g = vao || cham.y >= foeFeet.y ? Front : Back;
                float tk = Mathf.Max(0.02f, tR + set[k]);
                SetTieng(tk, laChinh ? 1f : vao ? 0.85f : 0.6f, laChinh ? 0.9f : vao ? 0.97f : 1.1f); // tiếng mỗi tia (Nhip "set")
                AtW(tk, () => SetGiangNuoc(cham, hs, than, tH, vao, flash, rung, g, chop));
            }
        }

        // chiêu cuối dạng 1 (n_hl_bao): như NHaiLongBao (HatFbThuy.cs; giữ nhịp NSong: T0 = max(0,18; lead), trả T0 + 0,62) nhưng bão là HlGiong
        public float NHlBao(Vector2 casterFeet, float casterH, Vector2 foeFeet, float tH, float lead)
        {
            const float TT = 0.62f, TR = 0.14f;
            float T0 = Mathf.Max(TR + 0.04f, lead);
            At(0.05f, () => Ripple(casterFeet + new Vector2(0, -2), 0.22f * casterH, 0.66f * casterH));
            Gather(t => foeFeet + new Vector2(0, -0.55f * tH), 0, T0, 80, 55);
            HlGiong(foeFeet, tH, 0.3f, T0 - TR, T0 + TT, T0 + TT + 0.55f, 1);
            return T0 + TT;
        }
    }
}

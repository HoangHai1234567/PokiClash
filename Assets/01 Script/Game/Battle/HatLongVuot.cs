// DÂY LEO GAI QUẬT KIỂU XÚC TU (chiêu mana) và NỆN CẦU DÂY LEO, ĐẤT ĐÁ BẮN RA (chiêu cuối) của Long Vuốt (suất long_vuot, dòng người cây
// đầm lầy, rig ArtGen/Spine/nguoi_cay_rig.py → Forms/long_vuot_1, long_vuot_2), 2026-12-01. Người dùng thử ở màn SkillLab:
// - mana: "gen NHIỀU dây leo gai quật LIÊN TỤC, quật kiểu XÚC TU BẠCH TUỘC, nhiều dây vào";
// - chiêu cuối: "cần động tác DẬP XUỐNG MẠNH HƠN và ĐẤT ĐÁ BẮN RA khi va chạm" (động tác sửa ở clip skill của rig: nhảy cao thêm, vung cầu
//   ra sau đầu, quất xuống, cả con nén, khựng 0,1 s; lớp này lo đất đá, bụi, sóng đất, vết nứt, cầu vỡ lá).
// Trước đó mana dùng chung mã n_gai_va với chiêu cuối Cầu Gai (NQuatGai, khung quat_dat), chiêu cuối dùng chung n_la_va với Mầm Ú; nay tách mã
// riêng n_day_quat(1) / n_lv_nen(1) (StageView.MocFx, MocManaDang). Đi đường "n_" của bộ Thủy / Mộc: phát lúc clip BẮT ĐẦU kèm lead.
//
// DÂY LEO GAI = MẢNG LIỀN uốn theo chuỗi LvN đoạn (không phải que cứng): mỗi khung tích phân độ cong dọc dây từ gốc. Độ cong = pha giữa dáng
// "vung" (cong hình dấu hỏi, ngọn quặp về phía đối thủ) và dáng "quất" (gập về đối thủ, độ cong dò sẵn cho ngọn chạm đúng một điểm trên thân
// đối thủ), cộng một sóng chạy từ gốc ra ngọn (uốn lượn như xúc tu bạch tuộc); ngọn trễ LvTre giây so với gốc nên mỗi cú quất có độ vụt
// của roi. Thân tô như ảnh dây gai của rig (ArtGen/Spine/inbox/nguoi_cay_2/manh/gai.png): lục sẫm, hai vân thớ sẫm hơn, viền mực; gai
// kem viền mực mọc so le hai bên (ảnh tien_la_2_tt_gaivua của rig Cầu Gai, cùng kiểu gai kem), hai lá gần ngọn, ụ đất ở gốc
// (tien_la_2_tt_dat). Chưa có ảnh gai / ụ đất thì gai là ảnh gai hat_thorn nhuộm kem, gốc chỉ có vết đất.
// Mốc của clip cast (nguoi_cay_rig.py): tay giơ lead − 0,52, dây của rig nhú lead − 0,40 … − 0,18, quật lead / + 0,20 / + 0,40, siết, nhả
// lead + 1,12 (dạng 2) / lead + 0,76 (dạng 1). Mốc của clip skill: tụ lead − 1,56, cầu đầy − 0,72, rời đất − 0,38, đỉnh nhảy − 0,20, giáng
// − 0,14, chạm = lead (2,02), hết khựng / cầu vỡ + 0,10. Lúc chạm tâm cầu bẹp cách gốc move 0,50 chiều cao về phía đối thủ, nửa bề ngang
// cầu bẹp 0,54 (dạng 2) / 0,38 (dạng 1) chiều cao (đo trên rig).
// Biến tĩnh ở file này không dùng biến tĩnh của HatLua.cs lúc khởi tạo.
using System.Collections.Generic;
using UnityEngine;

namespace PokiClash
{
    public sealed partial class HatLua
    {
        // màu dây gai (đo trên ảnh dây gai của rig): thân lục sẫm, vân thớ sẫm hơn; lá gần ngọn lục non. Đất bùn văng: nâu
        static readonly Color LvThan = C(46, 106, 58), LvVan = C(30, 74, 40), LvLa = C(132, 188, 62);
        static readonly Color LvDat = C(176, 124, 78), LvDat2 = C(126, 90, 58);

        const int LvN = 18;                                                                 // số đoạn dọc một dây
        const float LvXuong = 0.11f, LvGiu = 0.05f, LvTre = 0.07f, LvMoc = 0.2f, LvInk = 2.4f; // giáng, giữ lúc chạm, ngọn trễ, thời gian trồi, viền mực
        static readonly float LvRampTong = LvTinhRamp();

        // bảng dây của chiêu mana (đơn vị chiều cao đối thủ tH): u gốc lệch về phía CON RA CHIÊU, dy gốc lệch xuống (+: gần người xem, lớp trước),
        // nhóm vẽ, dài, nửa bề dày ở gốc, điểm ngọn chạm (cao trên chân, lệch về phía con ra chiêu), giờ cú quất đầu so với lead, chu kỳ quất.
        // Hai dây lớp trước đứng xa hai bên, ngọn quất vào thân dưới; dây lớp sau cao, vươn lên rồi quất qua đầu xuống. Số đã soi bằng bản Python
        // cùng công thức (scratch xem_day.py): ngọn chạm đích lệch dưới 7 đơn vị sân.
        static readonly (float u, float dy, int nhom, float dai, float day, float cao, float lech, float tre, float chu)[] LvBang2 =
        {
            (0.78f, 0.07f, Front, 1.18f, 0.058f, 0.38f, 0.08f, 0.00f, 0.40f),    // dây chính: cú quất đầu đúng khung trúng của clip
            (-0.80f, 0.06f, Front, 1.14f, 0.056f, 0.46f, -0.10f, 0.09f, 0.37f),
            (-0.50f, -0.07f, Back, 1.48f, 0.064f, 0.84f, -0.04f, 0.17f, 0.43f),  // cao sau lưng, quất qua đầu
            (0.56f, -0.08f, Back, 1.40f, 0.062f, 0.72f, 0.06f, 0.26f, 0.39f),
            (-1.05f, -0.03f, Back, 1.42f, 0.056f, 0.58f, -0.14f, 0.05f, 0.45f),
            (1.02f, -0.02f, Back, 1.18f, 0.054f, 0.40f, 0.14f, 0.31f, 0.36f),
        };
        static readonly (float u, float dy, int nhom, float dai, float day, float cao, float lech, float tre, float chu)[] LvBang1 =
        {
            (0.76f, 0.07f, Front, 1.14f, 0.056f, 0.38f, 0.08f, 0.00f, 0.40f),
            (-0.78f, 0.06f, Front, 1.10f, 0.054f, 0.46f, -0.10f, 0.11f, 0.38f),
            (-0.48f, -0.07f, Back, 1.42f, 0.060f, 0.82f, -0.04f, 0.2f, 0.42f),
            (0.56f, -0.08f, Back, 1.34f, 0.058f, 0.70f, 0.06f, 0.29f, 0.39f),
        };

        sealed class LvDay
        {
            public Vector2 goc;                 // gốc trên mặt đất (sân)
            public float sx;                    // +1: đối thủ ở bên phải gốc
            public float L, hw, phiC, phiS, kS, ph, tMoc, tRut, tHet, layer;
            public float[] quat;                // giờ từng cú quất chạm (giây từ lúc gọi)
            public int group, seed, nGai;
            public readonly Vector2[] pts = new Vector2[LvN + 1];
        }

        readonly Vector2[] lvTan = new Vector2[LvN + 1];
        Sprite lvGaiS, lvDatS; // ảnh gai kem, ụ đất (mảnh rig Cầu Gai), lấy một lần mỗi lần ra chiêu (CgSprite nối chuỗi tên: tránh cấp phát mỗi khung)

        static float LvBump(float s, float a, float b) => s <= a || s >= b ? 0 : Mathf.Sin(Mathf.PI * (s - a) / (b - a));
        static float LvRamp(float s) => SmoothStep(0.12f, 0.6f, s) * (0.7f + 0.6f * s);   // dáng quất: gốc đứng như thân, nửa trên gập về đối thủ

        static float LvTinhRamp()
        {
            float t = 0;
            for (int i = 0; i < LvN; i++) t += LvRamp((i + 0.5f) / LvN);
            return t / LvN;
        }

        // dáng của dây ở giờ t (giây từ lúc gọi): 0 = vung (dấu hỏi, lấy đà), 1 = quất (ngọn chạm đối thủ). Giáng nhanh dần, chạm thì quá đà một
        // chút, bật về dáng vung (ra nhanh rồi chậm), giữ đà một nhịp ngắn rồi quất tiếp; cú cuối ghì lại (nhấc bớt về 0,7 cho khỏi vắt ngang
        // mặt đối thủ lâu) tới lúc rút
        static float LvDang(LvDay d, float t)
        {
            var q = d.quat;
            for (int k = 0; k < q.Length; k++)
            {
                float w = q[k];
                if (t < w - LvXuong) return 0;
                if (t < w) return Mathf.Pow((t - (w - LvXuong)) / LvXuong, 2.2f);
                if (t < w + LvGiu) return 1 + 0.08f * Mathf.Sin(Mathf.PI * (t - w) / LvGiu);
                if (k == q.Length - 1) return 1 - 0.3f * EaseOut((t - w - LvGiu) / 0.25f);
                float nd = q[k + 1] - LvXuong, len = nd - 0.04f;
                if (t < len) return 1 - EaseOut((t - w - LvGiu) / Mathf.Max(0.05f, len - w - LvGiu));
                if (t < nd) return 0;
            }
            return 0;
        }

        // dựng điểm dọc dây ở giờ t vào d.pts (gốc → ngọn); trả chiều dài hiện tại (0: chưa trồi / đã rút hết). Trồi: dài ra vọt quá đà 8 %;
        // rút: co về gốc (nhanh dần), dáng thả lỏng
        static float LvChuoi(LvDay d, float t)
        {
            float a = t - d.tMoc;
            if (a <= 0 || t >= d.tHet) return 0;
            float mo = a < LvMoc ? 1.08f * EaseOut(a / LvMoc) : a < LvMoc + 0.08f ? 1.08f - (a - LvMoc) : 1;
            float rut = t > d.tRut ? Mathf.Clamp01((t - d.tRut) / (d.tHet - d.tRut)) : 0;
            float Lc = d.L * mo * (1 - rut * rut);
            if (Lc < 3) return 0;
            float ds = Lc / LvN, phi = 0;
            var p = d.goc;
            d.pts[0] = p;
            for (int i = 1; i <= LvN; i++)
            {
                float s = (i - 0.5f) / LvN;
                float P = Mathf.Lerp(LvDang(d, t - LvTre * s), 0.3f, rut);                  // ngọn trễ hơn gốc: roi quất
                if (i == 1) phi = Mathf.Lerp(d.phiC, d.phiS, Mathf.Clamp01(P));
                float bc = -2.2f * LvBump(s, 0.18f, 0.6f) + 5.0f * LvBump(s, 0.58f, 1f);     // dấu hỏi: giữa ưỡn ra ngoài, ngọn quặp hẳn vào
                float bs = d.kS * LvRamp(s) / LvRampTong;                                     // quất: gập về đối thủ
                float bw = Mathf.Lerp(1.5f, 0.25f, Mathf.Clamp01(P)) * Mathf.Sin(6.2832f * (1.7f * t - 1.25f * s) + d.ph) * (0.4f + s); // sóng xúc tu
                phi -= ((1 - P) * bc + P * bs + bw) / LvN;
                p += new Vector2(d.sx * Mathf.Cos(phi), -Mathf.Sin(phi)) * ds;
                d.pts[i] = p;
            }
            return Lc;
        }

        // ngọn dây ở dáng quất hẳn (không sóng) với tổng độ gập kS (radian)
        static Vector2 LvNgon(LvDay d, float kS)
        {
            float ds = d.L / LvN, phi = d.phiS;
            var p = d.goc;
            for (int i = 1; i <= LvN; i++)
            {
                phi -= kS * LvRamp((i - 0.5f) / LvN) / LvRampTong / LvN;
                p += new Vector2(d.sx * Mathf.Cos(phi), -Mathf.Sin(phi)) * ds;
            }
            return p;
        }

        // dò dáng quất cho ngọn chạm điểm dich: góc gốc lúc quất (62°..118°, đặt vào d.phiS) và tổng độ gập (0,3..4,4 rad, trả về); phạt nhẹ độ
        // gập lớn cho dây khỏi cuộn tròn. Dò thô rồi dò tinh độ gập quanh chỗ tốt nhất. (Chỉ dò độ gập với góc cố định thì dây sau lưng đứng gần
        // đối thủ không với tới đầu nó: lệch 35–60 đơn vị.)
        static float LvDo(LvDay d, Vector2 dich)
        {
            const float K0 = 0.3f, K1 = 4.4f, Phat = 1.5f;
            const int M = 40;
            float bestA = 76 * Mathf.Deg2Rad, bestK = 1, bd = float.MaxValue;
            for (int a = 62; a <= 118; a += 4)
            {
                d.phiS = a * Mathf.Deg2Rad;
                for (int j = 0; j <= M; j++)
                {
                    float k = K0 + (K1 - K0) * j / M, e = (LvNgon(d, k) - dich).magnitude + Phat * k;
                    if (e < bd)
                    {
                        bd = e;
                        bestA = d.phiS;
                        bestK = k;
                    }
                }
            }
            d.phiS = bestA;
            float c0 = bestK, st = (K1 - K0) / M;
            for (int j = -5; j <= 5; j++)
            {
                float k = c0 + st * j / 5f, e = (LvNgon(d, k) - dich).magnitude + Phat * k;
                if (e < bd)
                {
                    bd = e;
                    bestK = k;
                }
            }
            return bestK;
        }

        // nửa bề dày ở điểm thứ i (thuôn tới ngọn nhọn)
        static float LvHw(float hw0, int i) => hw0 * Mathf.Pow(1 - (float)i / LvN, 0.55f);

        // vẽ một dây ở giờ t: mảng liền (mực có mũi nhọn, thân, hai vân thớ lượn), gai kem so le hai bên, hai lá gần ngọn, ụ đất ở gốc
        void LvVe(LvDay d, float t, List<Item> buf)
        {
            float Lc = LvChuoi(d, t);
            if (Lc <= 0) return;
            var c = d.pts;
            int g = d.group;
            float hw0 = d.hw * Mathf.Clamp01(0.55f + 0.45f * Lc / d.L);
            for (int i = 0; i <= LvN; i++)
                lvTan[i] = Unit(i == 0 ? c[1] - c[0] : i == LvN ? c[LvN] - c[LvN - 1] : c[i + 1] - c[i - 1]);
            // viền mực: dải nở thêm LvInk, ngọn kéo thêm một mũi nhọn
            var tip = c[LvN] + lvTan[LvN] * (1.6f * LvInk);
            int a = mp.Count;
            for (int i = 0; i <= LvN; i++) mp.Add(c[i] + new Vector2(-lvTan[i].y, lvTan[i].x) * (LvHw(hw0, i) + LvInk));
            mp.Add(tip);
            int b = mp.Count;
            for (int i = 0; i <= LvN; i++) mp.Add(c[i] - new Vector2(-lvTan[i].y, lvTan[i].x) * (LvHw(hw0, i) + LvInk));
            mp.Add(tip);
            MRibbon(g, d.layer, a, b, LvN + 2, Ink);
            // thân lục sẫm
            a = mp.Count;
            for (int i = 0; i <= LvN; i++) mp.Add(c[i] + new Vector2(-lvTan[i].y, lvTan[i].x) * LvHw(hw0, i));
            b = mp.Count;
            for (int i = 0; i <= LvN; i++) mp.Add(c[i] - new Vector2(-lvTan[i].y, lvTan[i].x) * LvHw(hw0, i));
            MRibbon(g, d.layer + 0.001f, a, b, LvN + 1, LvThan);
            // hai vân thớ sẫm lượn dọc thân (như vân trên ảnh dây gai của rig), bỏ đoạn sát ngọn
            const int i0 = 1, i1 = LvN - 3;
            for (int v = 0; v < 2; v++)
            {
                float sd = v == 0 ? 1 : -1;
                a = mp.Count;
                for (int i = i0; i <= i1; i++)
                {
                    float s = (float)i / LvN, h = LvHw(hw0, i), o = sd * (0.36f + 0.1f * Mathf.Sin(11 * s + d.ph + 2 * v)) * h;
                    float gw = Mathf.Max(0.55f, 0.1f * hw0 * (1 - 0.5f * s));
                    mp.Add(c[i] + new Vector2(-lvTan[i].y, lvTan[i].x) * (o + gw));
                }
                b = mp.Count;
                for (int i = i0; i <= i1; i++)
                {
                    float s = (float)i / LvN, h = LvHw(hw0, i), o = sd * (0.36f + 0.1f * Mathf.Sin(11 * s + d.ph + 2 * v)) * h;
                    float gw = Mathf.Max(0.55f, 0.1f * hw0 * (1 - 0.5f * s));
                    mp.Add(c[i] + new Vector2(-lvTan[i].y, lvTan[i].x) * (o - gw));
                }
                MRibbon(g, d.layer + 0.002f, a, b, i1 - i0 + 1, LvVan);
            }
            // gai kem so le hai bên, mũi chĩa ra ngoài hơi ngả về ngọn; chân gai cắm trong thân
            var gai = lvGaiS;
            for (int j = 0; j < d.nGai; j++)
            {
                float s = 0.12f + 0.74f * j / (d.nGai - 1), f = s * LvN;
                int i = Mathf.Min(LvN - 1, (int)f);
                float u = f - i;
                var pc = Vector2.Lerp(c[i], c[i + 1], u);
                var tg = Unit(Vector2.Lerp(lvTan[i], lvTan[i + 1], u));
                var nn = new Vector2(-tg.y, tg.x) * ((j & 1) == 0 ? 1 : -1);
                float hs = hw0 * Mathf.Pow(1 - s, 0.55f), len = Mathf.Max(5, 1.9f * hs + 2);
                var dir = Unit(nn * 0.94f + tg * 0.32f);
                var ctr = pc + nn * (0.5f * hs) + dir * (0.45f * len);
                if (gai) CgPut(buf, g, 39.5f, gai, ctr, len, VelAng(dir), 1.5f);
                else
                {
                    Put(buf, g, 39.5f, GaiS("thorn", j & 3, true), Ink, ctr, len + 4, (0.5f * len + 4) / (len + 4), TipAngle(dir));
                    Put(buf, g, 39.51f, GaiS("thorn", j & 3, false), GaiC, ctr, len, 0.5f, TipAngle(dir));
                }
            }
            // hai lá gần ngọn (dây gai của rig cũng có hai lá ở ngọn)
            if (Lc > 0.45f * d.L)
                for (int v = 0; v < 2; v++)
                {
                    float f = (0.84f + 0.04f * v) * LvN;
                    int i = Mathf.Min(LvN - 1, (int)f);
                    var pc = Vector2.Lerp(c[i], c[i + 1], f - i);
                    var tg = lvTan[i];
                    var dir = Unit(new Vector2(-tg.y, tg.x) * (v == 0 ? 1 : -1) + tg * 0.55f);
                    float ls = 2.3f * d.hw;
                    int li = (d.seed + v) & 3;
                    var ctr = pc + dir * (0.45f * ls);
                    Put(buf, g, 39.7f, LeafS(li, true), Ink, ctr, ls + 4, (0.55f * ls + 4) / (ls + 4), TipAngle(dir));
                    Put(buf, g, 39.71f, LeafS(li, false), LvLa, ctr, ls, 0.55f, TipAngle(dir));
                }
            // ụ đất ở gốc: hiện ngay lúc trồi, lún dần lúc rút
            var dat = lvDatS;
            if (dat)
            {
                float rut = t > d.tRut ? Mathf.Clamp01((t - d.tRut) / (d.tHet - d.tRut)) : 0;
                float mw = 4.4f * d.hw * Mathf.Min(1, (t - d.tMoc) / 0.06f) * (1 - 0.45f * rut);
                if (mw > 2) CgPut(buf, g, 39.9f, dat, d.goc + new Vector2(0, -0.18f * mw / CgTiLe(dat)), mw, 0, 1, 1 - SmoothStep(0.5f, 1, rut));
            }
        }

        // một cú quất trúng: chớp nhỏ ở chỗ ngọn chạm, tia vụn + dăm gai toé ngược hướng quất, mẩu lá; đối thủ giật một nhịp. Cú chính (cú đầu
        // của dây chính, đúng khung trúng của clip) mạnh hơn: gai gãy văng quanh thân
        void LvTrung(LvDay d, float t, Vector2 foeBody, float tH, bool chinh)
        {
            if (LvChuoi(d, t) <= 0) return;
            var tip = d.pts[LvN];
            var huong = Unit(d.pts[LvN] - d.pts[LvN - 3]);
            Chop(tip, (chinh ? 0.36f : 0.2f) * tH, 0.06f);
            Shake?.Invoke(chinh ? 0.4f : 0.11f);
            DanhTrung?.Invoke(chinh ? foeBody : tip, chinh ? 0.9f : 0.32f);
            TiaVunCum(tip, -huong + new Vector2(0, -0.6f), 1.1f, chinh ? 5 : 2, chinh ? 420 : 320, 3.6f, Front, MocChanh, W[3]);
            int n = chinh ? 6 : 2;
            for (int j = 0; j < n; j++)
                Shard(tip + U2(-4, 4), Unit(-huong * 0.6f + new Vector2(U(-1, 1), -U(0.4f, 1))) * U(160, 320), U(0.35f, 0.55f), U(2.6f, 3.8f));
            if (chinh)
            {
                GaiNo(foeBody, tH, 0.9f, 10);
                WExtra(foeBody, 4, 300);
            }
            else if (U(0, 1) < 0.5f) Leaf(tip, new Vector2(U(-120, 120), -U(80, 200)), U(0.35f, 0.55f), U(3.4f, 4.8f), 640, 2f, U(0, 1) < 0.5f ? Front : Back);
        }

        // ================= CHIÊU MANA: NHIỀU DÂY LEO GAI QUẬT LIÊN TỤC KIỂU XÚC TU =================
        // Lúc tay giơ (lead − 0,5): đất dưới chân đối thủ rung, vết đất, bụi. Các dây lần lượt trồi quanh đối thủ (ụ đất bật, dăm đất, bụi),
        // vươn cong dấu hỏi uốn lượn, rồi quất liên tục so le nhau tới hết pha siết của clip; mỗi cú một chạm nhỏ. Dây chính quất cú đầu đúng
        // khung trúng của clip (giờ hàm trả về). Hết: dây co rút xuống đất, bụi lún. dang: 1 bốn dây, 2 sáu dây (rig vẫn có một / ba dây gai của nó).
        public float NDayQuat(Vector2 casterFeet, float casterH, Vector2 foeFeet, Vector2 foeBody, float tH, float lead, int dang)
        {
            MocSang();
            lvGaiS = CgSprite("gaivua");
            lvDatS = CgSprite("dat");
            float L = Mathf.Max(0.45f, lead);
            float cs = casterFeet.x >= foeFeet.x ? 1 : -1;
            float tQuat = L + (dang >= 2 ? 0.98f : 0.62f), tNha = L + (dang >= 2 ? 1.12f : 0.76f);
            var bang = dang >= 2 ? LvBang2 : LvBang1;
            At(Mathf.Max(0, L - 0.5f), () =>
            {
                Shake?.Invoke(0.08f);
                VetDat(foeFeet + new Vector2(0, 3), 0.6f * tH, 1.6f);
                for (int i = 0; i < 2; i++)
                {
                    float sd = i == 0 ? -1 : 1;
                    BuiCum(foeFeet + new Vector2(sd * U(0.2f, 0.5f) * tH, U(-4, 2)), new Vector2(sd * U(30, 70), -U(15, 30)), U(0.07f, 0.09f) * tH, 0, Back);
                }
            });
            for (int i = 0; i < bang.Length; i++)
            {
                var (u, dy, nhom, dai, day, cao, lech, tre, chu) = bang[i];
                var d = new LvDay
                {
                    goc = foeFeet + new Vector2(cs * u * tH, dy * tH), hw = day * tH, group = nhom, layer = (nhom == Front ? 12 : 11) + 0.01f * i,
                    seed = rng.Next(8), ph = U(0, 6.28f), nGai = dang >= 2 ? 7 : 6, phiC = 108 * Mathf.Deg2Rad, phiS = 76 * Mathf.Deg2Rad
                };
                // dựng thẳng không vượt mép trên sân (đối thủ to: boss); ô xem tướng có gốc toạ độ ở đáy ô (y âm) thì không chặn
                d.L = Mathf.Max(0.6f * dai * tH, Mathf.Min(dai * tH, d.goc.y > 0 ? 0.95f * d.goc.y : float.MaxValue));
                d.sx = foeFeet.x > d.goc.x + 0.5f ? 1 : foeFeet.x < d.goc.x - 0.5f ? -1 : -cs;
                d.kS = LvDo(d, foeFeet + new Vector2(cs * lech * tH, -cao * tH));
                var q = new List<float>(4);
                for (float w = L + tre; w <= tQuat + 1e-3f; w += chu * U(0.9f, 1.1f)) q.Add(w);
                if (q.Count == 0) q.Add(L + tre);
                d.quat = q.ToArray();
                d.tMoc = Mathf.Max(0.02f, Mathf.Min(L - 0.42f + 0.05f * i, d.quat[0] - 0.34f));
                d.tRut = Mathf.Max(d.quat[d.quat.Length - 1] + LvGiu, tNha + 0.03f * i);
                d.tHet = d.tRut + 0.26f;
                Add(new P { pos = d.goc, life = d.tHet + 0.05f, group = nhom, draw = (z, kz, buf) => LvVe(d, z.age, buf) });
                At(d.tMoc, () =>
                {
                    Shake?.Invoke(0.05f);
                    VetDat(d.goc + new Vector2(0, 2), 0.3f * tH, d.tHet - d.tMoc);
                    for (int j = 0; j < 3; j++)
                        DaVun(d.goc + new Vector2(U(-6, 6), -3), new Vector2(U(-130, 130), -U(160, 300)), U(0.35f, 0.55f), U(2.4f, 3.6f), d.group);
                    if (MocKhoiFb(d.goc + new Vector2(0, -2), 0.08f * tH, new Vector2(U(-40, 40), -U(15, 35)), Back, 4, 1.4f) == null)
                        BuiCum(d.goc, new Vector2(U(-40, 40), -U(15, 35)), 0.07f * tH, 0, Back);
                });
                At(d.tRut + 0.1f, () => BuiCum(d.goc + new Vector2(U(-4, 4), 0), new Vector2(U(-30, 30), -U(15, 30)), 0.065f * tH, 0, Back));
                for (int k = 0; k < d.quat.Length; k++)
                {
                    bool chinh = i == 0 && k == 0;
                    float tc = d.quat[k] + 0.6f * LvTre;
                    At(tc, () => LvTrung(d, tc, foeBody, tH, chinh));
                }
            }
            At(tNha, () => // siết xong, nhả: bụi bung quanh chân
            {
                Shake?.Invoke(0.22f);
                if (!MocBuiHaiBen(foeFeet, 0.12f * tH, 0.36f * tH, 110))
                    for (int i = 0; i < 2; i++)
                        BuiCum(foeFeet + new Vector2((i == 0 ? -1 : 1) * U(0.2f, 0.4f) * tH, U(-4, 2)), new Vector2((i == 0 ? -1 : 1) * U(60, 120), -U(15, 35)), 0.1f * tH, 0, Back);
            });
            return L + bang[0].tre;
        }

        // ================= CHIÊU CUỐI: NỆN CẦU DÂY LEO, ĐẤT ĐÁ BẮN RA =================
        // Tụ: lá, gió bị hút xoắn vào quả cầu trên đầu. Rời đất: bụi, dăm đất hất ra sau, vòng cung dẹt dưới chân. Đang rơi: bóng tối báo trước
        // nở dần trên đất ở chỗ cầu sẽ nện (0,3 s, KR5: đòn đánh xuống đất có báo trước). Chạm (= lead): rung mạnh, chớp, tảng đá rêu văng hình
        // quạt rồi nảy, dăm đá + chùm sỏi đất bắn toả nảy một lần, sóng đất + vòng cung dẹt, năm vết nứt toả, hố, hai cụm bụi lớn hai bên. Hết
        // khựng (+ 0,10): quả cầu vỡ tung thành lá + mảnh dây leo, lá rơi lượn. manh: 1 dạng 2, 0,75 dạng 1 (cầu nhỏ hơn).
        public float NLvNen(Vector2 casterFeet, float casterH, Vector2 foeFeet, Vector2 foeBody, float tH, float lead, float manh)
        {
            MocSang();
            float L = Mathf.Max(0.6f, lead);
            float dir = foeFeet.x >= casterFeet.x ? 1 : -1, sc = tH / 150f;
            var G = Vector2.Lerp(casterFeet, foeFeet, 0.72f) + new Vector2(dir * 0.5f * casterH, 0);  // sân kéo đỉnh cú lao tới 72 % quãng (AolaSticker.Lunge)
            float R = (manh >= 1 ? 0.54f : 0.38f) * casterH;                                        // nửa bề ngang cầu bẹp
            float tTu = L - 1.56f, tDay = L - 0.72f;
            if (tTu > 0.05f)
                GatherLa(t => casterFeet + new Vector2(-dir * 0.03f * casterH, -(1.28f + 0.26f * Mathf.Clamp01((t - tTu) / 0.55f)) * casterH), tTu + 0.08f, tDay,
                    0.9f * casterH, 22 * manh);
            At(Mathf.Max(0, L - 0.38f), () => // rời đất
            {
                Shake?.Invoke(0.18f);
                CungDat(casterFeet + new Vector2(0, 2), 0.12f * casterH, 0.62f * casterH, 0.4f, CungC, 0.06f * casterH);
                if (!MocBuiHaiBen(casterFeet, 0.12f * casterH, 0.28f * casterH, 110))
                    for (int i = 0; i < 3; i++)
                        BuiCum(casterFeet + new Vector2(U(-0.3f, 0.3f) * casterH, U(-4, 2)), new Vector2(-dir * U(40, 120), -U(15, 40)), 0.1f * casterH, 0, Back);
                for (int i = 0; i < 4; i++)
                    DaVun(casterFeet + new Vector2(U(-0.2f, 0.2f) * casterH, -3), new Vector2(-dir * U(60, 200), -U(160, 300)), U(0.4f, 0.6f), U(2.6f, 3.8f), Back);
            });
            At(Mathf.Max(0, L - 0.3f), () => // bóng tối báo trước nở dần ở chỗ cầu sẽ nện
            {
                var p = new P { pos = G, life = 0.3f, group = Floor, sz = R };
                p.draw = (z, kz, buf) => Put(buf, Floor, 1.15f, S("ell"), VetC, z.pos, 0.62f * z.sz * (0.45f + 0.55f * EaseOut(kz)), 3.2f, 0, 0.45f * kz * kz);
                Add(p);
            });
            At(L, () => // chạm
            {
                Shake?.Invoke(0.95f * manh);
                DanhTrung?.Invoke(foeBody, 1);
                Chop(G + new Vector2(0, -0.14f * tH), 0.46f * tH * manh, 0.09f);
                BurstFlash(G + new Vector2(0, -0.1f * tH), 0.8f * tH * manh, Back, 0.16f);
                int n = manh >= 1 ? 7 : 5;
                for (int i = 0; i < n; i++) // tảng đá rêu văng hình quạt nửa trên, rơi nảy
                {
                    float a = (-90 + (i - (n - 1) * 0.5f) * 27 + U(-8, 8)) * Mathf.Deg2Rad;
                    var e = new Vector2(Mathf.Cos(a), Mathf.Sin(a));
                    Thach(G + new Vector2(e.x * U(0.2f, 0.7f) * R, -U(2, 10)), new Vector2(e.x * U(220, 440), e.y * U(330, 600)) * manh, U(1.0f, 1.4f),
                        U(0.1f, 0.17f) * tH * manh, G.y + U(-8, 16), (i & 1) == 0 ? Front : Back, (i % 3) == 0);
                }
                int nv = Mathf.RoundToInt(14 * manh);
                for (int i = 0; i < nv; i++) // dăm đá toả nửa trên
                {
                    float a = Mathf.PI * (1.05f + 0.9f * (i + U(0, 0.8f)) / nv);
                    var e = new Vector2(Mathf.Cos(a), Mathf.Sin(a));
                    DaVun(G + new Vector2(e.x * U(0.1f, 0.6f) * R, -U(2, 8)), e * U(240, 520) * manh, U(0.5f, 0.8f), U(3f, 5f), (i & 1) == 0 ? Front : Back);
                }
                for (int i = 0; i < 5; i++) // chùm sỏi đất bùn bắn toả, nảy một lần rồi nằm
                {
                    float sd = (i & 1) == 0 ? -1 : 1;
                    ToSoiCum(G + new Vector2(sd * U(0.1f, 0.6f) * R, -4), new Vector2(sd * U(120, 300), -U(220, 420)) * (sc * manh), U(3.2f, 4.6f) * sc, LvDat, LvDat2,
                        G.y + U(-4, 10), (i & 1) == 0 ? Front : Back);
                }
                ToVong(G, 1.3f * tH * manh, 0.5f); // sóng đất
                CungDat(G + new Vector2(0, 2), 0.16f * tH, 1.1f * tH * manh, 0.45f, CungC, 0.1f * tH * manh);
                for (int i = 0; i < 5; i++) // vết nứt toả ra (dẹt theo phối cảnh)
                {
                    float a = (i * 72 + 18 + U(-16, 16)) * Mathf.Deg2Rad;
                    var e = new Vector2(Mathf.Cos(a), 0.38f * Mathf.Sin(a));
                    ToNut(G + e * (0.35f * R), G + e * (U(0.75f, 1.05f) * tH * manh), 0.12f, sc);
                }
                ToHo(G, 0.85f * R, 1.1f);
                VetDat(G + new Vector2(0, 3), 1.1f * R, 1.2f);
                if (!MocBuiHaiBen(G, 0.17f * tH * manh, 0.9f * R, 170, true))
                    for (int i = 0; i < 4; i++)
                    {
                        float sd = (i & 1) == 0 ? 1 : -1;
                        BuiCum(G + new Vector2(sd * U(0.5f, 1.1f) * R, U(-6, 2)), new Vector2(sd * U(80, 170), -U(15, 45)), U(0.12f, 0.16f) * tH * manh, 0, Back);
                    }
            });
            At(L + 0.06f, () => // hai cụm bụi lớn sau, bốc chậm
            {
                for (int i = 0; i < 2; i++)
                {
                    float sd = i == 0 ? -1 : 1;
                    CvBui(G + new Vector2(sd * 0.55f * R, -2), new Vector2(sd * U(60, 110), -U(30, 50)), 0.14f * tH * manh, Back, true, 1.2f);
                }
            });
            At(L + 0.1f, () => // hết khựng: quả cầu dây leo vỡ tung thành lá + mảnh dây leo
            {
                var B = G + new Vector2(0, -0.2f * casterH * (manh >= 1 ? 1 : 0.72f));
                Shake?.Invoke(0.35f * manh);
                LaNo(B, foeFeet, tH, 1.25f * manh);
                for (int i = 0; i < 10; i++)
                {
                    float a = 6.28f * (i + U(0, 0.8f)) / 10;
                    var e = new Vector2(Mathf.Cos(a), Mathf.Sin(a) * 0.8f - 0.35f);
                    var q = Shard(B + e * U(0.2f, 0.6f) * R, e * U(220, 460) * manh, U(0.5f, 0.8f), U(3.4f, 5.2f), 760, 1.4f, (i & 1) == 0 ? Front : Back);
                    q.col = (i & 1) == 0 ? LvThan : LvLa;
                }
                WExtra(B, 6, 320);
                Every(0.06f, 0.7f, 16 * manh, x => LaRoi(B + new Vector2(U(-1.3f, 1.3f) * R, -U(0.3f, 1.2f) * tH), new Vector2(U(-40, 40), U(10, 50)), U(0.6f, 0.9f),
                    U(3.6f, 5.4f), U(0, 1) < 0.5f ? Back : Front));
            });
            At(L + 0.36f, () => // bụi lắng
            {
                for (int i = 0; i < 2; i++)
                    BuiCum(G + new Vector2(U(-1, 1) * R, U(-4, 2)), new Vector2(U(-50, 50), -U(15, 30)), U(0.08f, 0.11f) * tH, 0, Back);
            });
            return L;
        }
    }
}

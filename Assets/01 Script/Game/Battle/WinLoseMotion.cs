// Diễn thắng / thua của tướng, dùng chung (2026-12-04, người dùng: "phần thắng/thua vẫn chưa rõ ràng về âm thanh và hình ảnh"):
// sân đấu lúc kết trận (bên thắng mừng) và hàng tướng trong hộp kết quả (đội mình mừng, hoặc ủ rũ khi thua).
// - Rig có clip "win" / "lose" (tên chữ trong .atomik; AolaSticker.Show nhận thẳng hai tên này) thì phát clip đó, lặp; thân không diễn
//   thêm (Sample trả dáng đứng yên, thua chỉ nhuộm tối nhẹ).
// - Không có (dạng hình aola, rig chưa làm clip): cả hình diễn bằng mã, xoay / co giãn quanh CHÂN:
//   thắng (WinCycle giây, lặp): nén lấy đà, bật nhảy giãn dọc và ngả ngực ra sau, đáp nén, nảy hai nhịp nhỏ, đứng ưỡn ngực thở;
//   thua: SlumpIn giây đầu lún xuống, bè ra, cúi về phía trước; rồi thở dài (LoseCycle giây, lặp): hít lên nhích đầu, xẹp xuống sâu
//   hơn, run nhẹ một chút, đứng im.
// Số đo theo chiều cao dáng đứng của tướng (offset.y = 0,3 là chân rời đất 0,3 lần chiều cao), y lên trên; rot là độ, dương ngược kim
// đồng hồ; facing +1 khi tướng nhìn sang phải (bên trái sân), -1 khi nhìn sang trái.
using UnityEngine;

namespace PokiClash
{
    public static class WinLoseMotion
    {
        public const string Win = "win", Lose = "lose";
        public const float WinCycle = 2.2f, LoseCycle = 3.2f, SlumpIn = 0.55f;
        // nhân màu khi thua (AolaSticker.Tint): ủ rũ thì tối đi một chút
        public const float LoseTint = 0.82f;

        public struct Pose
        {
            public Vector2 offset; // dời chân, theo chiều cao dáng đứng, y lên
            public Vector2 scale;  // co giãn quanh chân
            public float rot;      // độ, quanh chân, dương ngược kim đồng hồ
            public float tint;     // nhân màu (1: nguyên màu)

            public static Pose Rest => new Pose { scale = Vector2.one, tint = 1 };
        }

        // clip nên phát cho sticker s: rig có clip riêng thì dùng (own = true), không thì dáng đứng (StageView.Idle) và cả hình diễn
        // theo Sample
        public static string ClipFor(AolaSticker s, bool win, out bool own)
        {
            string c = win ? Win : Lose;
            own = s != null && s.HasClip(c);
            return own ? c : StageView.Idle;
        }

        // t: giây kể từ lúc bắt đầu diễn (lệch pha giữa các tướng thì nơi gọi cộng thêm); own: rig đang phát clip riêng
        public static Pose Sample(bool win, float t, float facing, bool own)
        {
            if (t < 0) t = 0;
            if (own)
            {
                var r = Pose.Rest;
                if (!win) r.tint = Mathf.Lerp(1, LoseTint, Smooth(t / SlumpIn));
                return r;
            }
            return win ? WinPose(t, facing) : LosePose(t, facing);
        }

        static Pose WinPose(float t, float facing)
        {
            var p = Pose.Rest;
            float u = Mathf.Repeat(t, WinCycle);
            if (u < 0.16f)
            {
                // nén lấy đà
                float k = OutQuad(u / 0.16f);
                p.scale = new Vector2(1 + 0.12f * k, 1 - 0.14f * k);
            }
            else if (u < 0.66f)
            {
                // bay: cung parabol, giãn dọc lúc rời đất và lúc rơi, tròn lại ở đỉnh; ngả ngực ra sau ở đỉnh
                float k = (u - 0.16f) / 0.5f;
                p.offset.y = 0.34f * 4 * k * (1 - k);
                float st = Mathf.Abs(Mathf.Cos(k * Mathf.PI));
                // nối mượt từ dáng nén (1,12; 0,86) sang giãn trong 0,06 giây đầu
                float fromSquash = 1 - Mathf.Clamp01(k / 0.12f);
                var stretch = new Vector2(1 - 0.1f * st, 1 + 0.14f * st);
                p.scale = Vector2.Lerp(stretch, new Vector2(1.12f, 0.86f), fromSquash * fromSquash);
                p.rot = facing * 8f * Mathf.Sin(k * Mathf.PI);
            }
            else if (u < 0.82f)
            {
                // đáp nén
                float k = (u - 0.66f) / 0.16f;
                float sq = Mathf.Sin(k * Mathf.PI);
                var land = new Vector2(1 + 0.16f * sq, 1 - 0.18f * sq);
                // khung đầu còn giãn của cú rơi: nối mượt
                float fromStretch = 1 - Mathf.Clamp01(k / 0.25f);
                p.scale = Vector2.Lerp(land, new Vector2(0.9f, 1.14f), fromStretch * fromStretch);
            }
            else if (u < 1.30f)
            {
                // hai nhịp nảy nhỏ, nhịp sau thấp hơn; chạm đất nén ngắn
                float k = (u - 0.82f) / 0.24f;
                float ph = k - Mathf.Floor(k);
                float amp = k < 1 ? 0.09f : 0.05f;
                p.offset.y = amp * 4 * ph * (1 - ph);
                float sq = ph < 0.2f ? 1 - ph / 0.2f : 0;
                if (k < 0.2f) sq *= k / 0.2f; // vừa đáp nén xong: không nhảy bậc
                p.scale = new Vector2(1 + 0.06f * sq, 1 - 0.07f * sq);
            }
            else
            {
                // đứng ưỡn ngực, thở một nhịp, về đúng dáng đứng ở cuối vòng (vòng sau nối liền)
                float k = (u - 1.30f) / (WinCycle - 1.30f);
                float b = Mathf.Sin(k * Mathf.PI);
                p.scale = new Vector2(1 - 0.015f * b, 1 + 0.03f * b);
                p.rot = facing * 3f * b;
            }
            return p;
        }

        static Pose LosePose(float t, float facing)
        {
            var p = Pose.Rest;
            // lún xuống, bè ra, cúi về phía trước (đầu chúi theo hướng nhìn = xoay thuận kim khi nhìn sang phải)
            float e = 1 - Cube(1 - Mathf.Clamp01(t / SlumpIn));
            float sy = 1 - 0.09f * e, sx = 1 + 0.05f * e, rot = -facing * 6f * e;
            float dx = 0;
            if (t > SlumpIn)
            {
                float u = Mathf.Repeat(t - SlumpIn, LoseCycle);
                // a: 0 → 1 (hít, 0,9 giây) → −0,6 (thở ra, 0,4 giây) → 0 (1,1 giây) → đứng im tới hết vòng
                float a;
                if (u < 0.9f) a = Smooth(u / 0.9f);
                else if (u < 1.3f) a = Mathf.Lerp(1, -0.6f, Smooth((u - 0.9f) / 0.4f));
                else if (u < 2.4f) a = Mathf.Lerp(-0.6f, 0, Smooth((u - 1.3f) / 1.1f));
                else a = 0;
                sy += 0.035f * a;
                sx -= 0.012f * a;
                rot += facing * 2.2f * a;
                // run nhẹ ngay sau tiếng thở dài
                if (u > 1.3f && u < 1.75f) dx = 0.005f * Mathf.Sin(u * 70f) * (1 - (u - 1.3f) / 0.45f);
            }
            p.scale = new Vector2(sx, sy);
            p.rot = rot;
            p.offset = new Vector2(dx, 0);
            p.tint = Mathf.Lerp(1, LoseTint, e);
            return p;
        }

        static float OutQuad(float k) => 1 - (1 - k) * (1 - k);
        static float Cube(float k) => k * k * k;
        static float Smooth(float k)
        {
            k = Mathf.Clamp01(k);
            return k * k * (3 - 2 * k);
        }
    }
}

// Đoạn kết trận trên sân (2026-12-04, người dùng: "phần thắng/thua vẫn chưa rõ ràng về âm thanh và hình ảnh"). Phần riêng của StageView
// (partial) như StageViewShow.cs; BattleOutro.cs điều phối nhịp, tiếng, rung tay, thoại, chạm để bỏ qua.
// - Thắng: bên thắng diễn WinLoseMotion (rig có clip "win" thì phát clip, không thì cả hình nhảy mừng quanh chân, mỗi lần đáp có bụi), lặp
//   tới khi rời màn (hộp kết quả mở đè, sân vẫn chạy phía sau); chữ "THẮNG!" đập xuống giữa trên sân (1,6 → 0,92 → 1, rung nhẹ) trên sao nổ
//   màu kem, nét mực và bụi bắn ra; pháo giấy (que giấy tô phẳng viền mực, lật mặt khi rơi, có dải dài) bắn từ hai góc trên; sao lấp lánh
//   quanh tướng thắng.
// - Thua: nền sân (ảnh sàn, trời, phần động) tối dần, ngả xám; bên thắng (địch) mừng như khiêu khích; tướng mình còn đứng (thua lúc hết
//   hiệp) thì ủ rũ; chữ "THUA RỒI" xám mực rơi nặng từ trên xuống, nghiêng, nện xuống thì bẹp nảy, bụi xám và vụn mực; tro xám rơi chậm.
// - Hòa (bên thắng ngoài 0, 1): như thua, không bên nào mừng (bên còn đứng đều ủ rũ).
// Mọi hình là mục dùng lại của sân (textFx chữ nổi, burstFx sao nổ, sparkFx que giấy / nét mực) hoặc hạt chồng lớp (HatLua: bụi, tro, sao);
// không sinh đồ vật mới, không đổi prefab. Rung, số hạt, cỡ chữ nhân theo Power của bên thắng như cú đánh. Giờ ở đây là giây sân; suốt đoạn
// kết sân giữ nhịp ×1 (OutroStep) nên giây sân = giây thật (công cụ thử tua nhanh thì nhanh theo).
using PokiClash.Core;
using PokiClash.UI;
using UnityEngine;
using Random = UnityEngine.Random;

namespace PokiClash
{
    public sealed partial class StageView
    {
        // chữ kết đập xuống (thắng) / rơi tới chỗ (thua) trong ...Fall giây sân kể từ lúc hiện; BattleOutro canh tiếng, rung tay theo hai số này
        public const float OutroWinFall = 0.14f, OutroLoseFall = 0.28f;
        // nền tối dần khi thua / hòa: tới DrainMax trong DrainIn giây
        const float DrainIn = 0.9f, DrainMax = 0.62f;
        // giờ đáp đất trong vòng nhảy mừng của WinLoseMotion (phần nhảy bằng mã: bay 0,16 → 0,66 giây mỗi vòng)
        const float WinLand = 0.66f;
        static readonly Color DrainTint = new Color(0.5f, 0.5f, 0.56f, 1f); // nền lúc tối hẳn (nhân màu): xám ngả lam, bớt màu hơn DimTint
        static readonly Color[] ConfettiCols =
        {
            new Color32(255, 93, 93, 255), new Color32(255, 210, 63, 255), new Color32(78, 182, 242, 255), new Color32(124, 211, 107, 255),
            new Color32(255, 143, 192, 255), new Color32(255, 164, 58, 255), new Color32(185, 140, 255, 255), new Color32(255, 246, 214, 255),
        };
        static readonly Color[] GrayDust =
            { new Color32(118, 112, 118, 255), new Color32(148, 143, 148, 255), new Color32(178, 174, 177, 255), new Color32(206, 202, 204, 255) };
        static readonly Color WinGold = new Color32(255, 210, 63, 255);
        static readonly Color LoseInk = new Color32(142, 136, 154, 255);

        bool outroOn;
        float outroT, drainK = -1;
        int outroWinner = -1;

        // đoạn kết đang chạy (menu thử đọc)
        public bool OutroOn => outroOn;

        // độ mạnh của đoạn kết: Power của bên thắng (hòa: độ epic của trận)
        float OutroPower => outroWinner == 0 || outroWinner == 1 ? Power(outroWinner) : Epic;

        // y sân của mép trên vùng sân thấy được (máy dài có phần dôi phía trên khung: âm), như HatLua.SanTren
        float SanTop => -Mathf.Max(0, (fitRoom - ShakePad) / K - SH);

        // giây trộn từ dáng đang đứng sang clip "win" / "lose" của rig (AolaSticker.BlendInto)
        const float OwnBlend = 0.4f;

        // bắt đầu đoạn kết: bên winner mừng, bên kia còn đứng thì ủ rũ (winner ngoài 0, 1: cả hai ủ rũ); giữ nhịp sân ×1 tới khi rời màn
        public void OutroBegin(int winner)
        {
            outroOn = true;
            outroT = 0;
            outroWinner = winner;
            drainK = -1;
            foreach (var a in actors)
            {
                if (a == null) continue;
                a.hop = 0;
                if (a.dead > 0) continue;
                a.outro = 0;
                a.outroWin = a.side == winner;
                // rig có clip riêng: trộn từ dáng đang đứng sang ("lose" bắt đầu ở dáng xìu, "win" ở idle khung 0), khỏi giật
                if (OwnOutro(a)) a.aola.BlendInto(a.outroWin ? WinLoseMotion.Win : WinLoseMotion.Lose, OwnBlend);
            }
            HoldPace(0.5f);
        }

        // mỗi khung (StageView.Update, adt: giờ animation): giờ diễn của từng tướng (chỉ chạy khi clip đòn cuối đã xong, đang đứng), bụi lúc
        // đáp của cú nhảy bằng mã, nền tối dần khi không thắng
        void OutroStep(float adt)
        {
            if (!outroOn) return;
            outroT += adt;
            skillHold = Mathf.Max(skillHold, 0.25f); // nhịp ×1 cả lúc hộp kết quả mở đè: chữ, pháo giấy, sao theo giờ thật
            foreach (var a in actors)
            {
                if (a == null || a.outro < 0 || a.dead > 0 || !a.loop) continue;
                float t0 = a.outro;
                a.outro += adt;
                if (a.outroWin && !OwnOutro(a) &&
                    Mathf.Repeat(t0, WinLoseMotion.WinCycle) < WinLand && Mathf.Repeat(a.outro, WinLoseMotion.WinCycle) >= WinLand)
                    Dust(a.side, 0.45f);
            }
            if (outroWinner != 0) Drain(Mathf.SmoothStep(0, 1, outroT / DrainIn) * DrainMax);
        }

        // rig có clip mừng / ủ rũ riêng
        static bool OwnOutro(Actor a) => a.aola != null && a.aola.HasClip(a.outroWin ? WinLoseMotion.Win : WinLoseMotion.Lose);

        // dáng kết trận của a (gọi từ Place trước khi đặt hình): dời chân (nhảy), xoay quanh chân; trả co giãn quanh chân. Nhuộm tối khi ủ rũ.
        Vector2 OutroPose(Actor a, ref float ox, ref float oy, ref float rot)
        {
            if (a.outro < 0 || a.dead > 0) return Vector2.one;
            var p = WinLoseMotion.Sample(a.outroWin, a.outro, a.side == 1 ? 1 : -1, OwnOutro(a));
            ox += p.offset.x * a.H;
            oy -= p.offset.y * a.H; // dáng y lên, sân y xuống
            rot -= p.rot * Mathf.Deg2Rad; // dáng: độ, ngược kim đồng hồ; sân: radian, thuận kim
            if (a.aola != null) a.aola.Tint = p.tint;
            return p.scale;
        }

        // rig có clip "win" / "lose": phát clip đó (lặp) thay dáng đứng; false thì Place vẽ như thường
        bool OutroShow(Actor a, float alpha)
        {
            if (a.outro < 0 || !a.loop || a.aola == null) return false;
            string clip = WinLoseMotion.ClipFor(a.aola, a.outroWin, out bool own);
            if (!own) return false;
            a.aola.Show(clip, a.outro, true, alpha, false, a.flash);
            return true;
        }

        // nền tối dần, ngả xám (nhân màu ở CanvasRenderer như Dim); tướng, hạt, chữ giữ sáng
        void Drain(float k)
        {
            k = Mathf.Clamp01(k);
            if (Mathf.Abs(k - drainK) < 0.002f) return;
            drainK = k;
            dimK = -1; // Dim (StageViewShow) lần sau đặt lại màu từ đầu
            var c = Color.Lerp(Color.white, DrainTint, k);
            if (bg) bg.canvasRenderer.SetColor(c);
            if (sky) sky.canvasRenderer.SetColor(c);
            if (arena) arena.Dim(c);
        }

        // ---------- chữ kết ----------

        // chữ "THẮNG!" (đập xuống, trái trên: tướng mình đứng phải dưới) hoặc "THUA RỒI" (rơi xuống giữa dưới, chỗ trống của tướng mình đã gục);
        // bên kia còn đứng (hết hiệp) thì lệch khỏi nó. Trả giờ (giây sân) tới lúc chữ chạm.
        public float OutroTitle(bool win)
        {
            if (!textFx) return 0;
            float pw = OutroPower;
            if (win) WinTitle(pw);
            else LoseTitle(pw);
            return win ? OutroWinFall : OutroLoseFall;
        }

        void WinTitle(float pw)
        {
            bool foeUp = actors[1] != null && actors[1].dead <= 0;
            var at = new Vector2(SW * (foeUp ? 0.58f : 0.42f), foeUp ? 108 : 118);
            float size = 64 * (1 + 0.12f * pw);
            var item = FxText(Loc.T("THẮNG!"), WinGold, size);
            item.Rect.anchoredPosition = P(at);
            at = ClearPlates(item, at, size);
            item.Rect.anchoredPosition = P(at);
            item.Rect.localEulerAngles = new Vector3(0, 0, Random.Range(-3f, 3f));
            const float fall = OutroWinFall;
            bool hit = false;
            AddFx(item, textFx, 3.6f, (f, k) =>
            {
                float t = f.t, s;
                if (t < fall) s = Mathf.Lerp(1.6f, 0.92f, t / fall * (t / fall)); // đập xuống: nhanh dần
                else if (t < fall + 0.1f) s = Mathf.Lerp(0.92f, 1.03f, Out01((t - fall) / 0.1f));
                else if (t < fall + 0.22f) s = Mathf.Lerp(1.03f, 1f, Mathf.SmoothStep(0, 1, (t - fall - 0.1f) / 0.12f));
                else s = 1 + 0.015f * Mathf.Sin((t - fall - 0.22f) * 5.5f); // thở nhẹ cho chữ khỏi chết đứng
                float j = t >= fall ? Mathf.Exp(-(t - fall) / 0.08f) : 0; // rung nhẹ sau cú đập, tắt nhanh
                f.rt.localScale = new Vector3(s, s, 1);
                f.rt.anchoredPosition = f.basePos + new Vector2(Mathf.Sin(t * 97) * 6 * j, Mathf.Sin(t * 73 + 1.3f) * 4 * j) * K;
                f.cg.alpha = Mathf.Min(1, t / 0.05f) * (k > 0.9f ? (1 - k) / 0.1f : 1);
                if (!hit && t >= fall)
                {
                    hit = true;
                    WinSlam(item, at, size, pw);
                }
            });
        }

        // chữ thắng chạm: sao nổ kem sau chữ, nét mực bắn ra quanh chữ, bụi kem ở chân chữ, màn giật xuống, rung, khựng ngắn, chớp kem rất nhạt
        void WinSlam(StageFx title, Vector2 at, float size, float pw)
        {
            float w = TitleW(title, size), h = size * 0.9f;
            if (burstFx)
            {
                var b = Take(burstFx);
                if (b.Label) b.Label.text = "";
                if (b.Image) b.Image.color = Theme.Hex("#fff0a8");
                var br = b.Rect;
                br.anchoredPosition = P(at.x, at.y + h * 0.04f);
                br.sizeDelta = new Vector2(w * 1.25f, h * 1.55f) * K;
                float rot0 = Random.Range(-6f, 6f);
                br.localEulerAngles = new Vector3(0, 0, rot0);
                if (title) b.transform.SetSiblingIndex(title.transform.GetSiblingIndex()); // ngay dưới chữ
                AddFx(b, burstFx, 1.4f, (f, k) =>
                {
                    float t = f.t;
                    float s = t < 0.1f ? Mathf.Lerp(0.3f, 1.1f, Out01(t / 0.1f)) : t < 0.22f ? Mathf.Lerp(1.1f, 1f, (t - 0.1f) / 0.12f) : 1 + 0.02f * Mathf.Sin(t * 6);
                    f.rt.localScale = new Vector3(s, s, 1);
                    f.rt.localEulerAngles = new Vector3(0, 0, rot0 + 8 * t);
                    f.cg.alpha = k < 0.7f ? 1 : 1 - (k - 0.7f) / 0.3f;
                });
            }
            InkSpray(at, w * 0.52f, h * 0.6f, Mathf.RoundToInt(Mathf.Lerp(10, 16, pw)), 1 + 0.4f * pw);
            Puffs(at, w * 0.5f, at.y + h * 0.42f, 0.9f, DustStops, 3);
            AddTrauma(Mathf.Lerp(0.28f, 0.5f, pw));
            Jolt(Mathf.Lerp(5, 9, pw));
            Freeze(Mathf.Lerp(0.04f, 0.08f, pw));
            Flash(new Color(1f, 0.96f, 0.8f, 0.22f));
        }

        void LoseTitle(float pw)
        {
            bool mineUp = actors[0] != null && actors[0].dead <= 0;
            var at = new Vector2(SW * (mineUp ? 0.38f : 0.5f), mineUp ? 318 : 304);
            float size = 56 * (1 + 0.1f * pw);
            var item = FxText(Loc.T("Thua rồi").ToUpperInvariant(), LoseInk, size); // chữ con dấu của hộp, viết hoa (en: DEFEAT)
            item.Rect.anchoredPosition = P(at);
            at = ClearPlates(item, at, size);
            item.Rect.anchoredPosition = P(at);
            item.Rect.localEulerAngles = Vector3.zero;
            float drop = at.y - SanTop + size; // rơi từ trên mép sân thấy được
            const float fall = OutroLoseFall, tilt0 = -13f, tilt1 = -5f;
            bool hit = false;
            AddFx(item, textFx, 3.6f, (f, k) =>
            {
                float t = f.t, y, sx = 1, sy = 1, ang;
                if (t < fall)
                {
                    float u = t / fall;
                    y = drop * (1 - u * u); // rơi nhanh dần
                    ang = Mathf.Lerp(tilt0, tilt1, u);
                    sx = 1 - 0.04f * u; // giãn dọc khi lao xuống
                    sy = 1 + 0.08f * u;
                }
                else
                {
                    // nện: bẹp rồi dội tắt dần, nảy lên một chút, đứng nghiêng
                    float v = t - fall;
                    float sq = 0.16f * Mathf.Exp(-v / 0.09f) * Mathf.Cos(v * 30);
                    sx = 1 + 0.7f * sq;
                    sy = 1 - sq;
                    y = v < 0.2f ? 5 * Mathf.Sin(v / 0.2f * Mathf.PI) : 0;
                    ang = tilt1 + 1.5f * Mathf.Exp(-v / 0.1f) * Mathf.Sin(v * 40);
                }
                f.rt.localScale = new Vector3(sx, sy, 1);
                f.rt.localEulerAngles = new Vector3(0, 0, ang);
                f.rt.anchoredPosition = f.basePos + new Vector2(0, y * K);
                f.cg.alpha = Mathf.Min(1, t / 0.04f) * (k > 0.9f ? (1 - k) / 0.1f : 1);
                if (!hit && t >= fall)
                {
                    hit = true;
                    LoseThud(item, at, size, pw);
                }
            });
        }

        // chữ thua nện xuống: bụi xám hai bên chân chữ, vụn mực bật lên rồi rơi, màn giật xuống, rung, khựng ngắn
        void LoseThud(StageFx title, Vector2 at, float size, float pw)
        {
            float w = TitleW(title, size), h = size * 0.9f;
            float foot = at.y + h * 0.42f;
            Puffs(at, w * 0.5f, foot, 1.15f, GrayDust, 4);
            InkCrumbs(at, w * 0.45f, foot, Mathf.RoundToInt(Mathf.Lerp(5, 9, pw)));
            AddTrauma(Mathf.Lerp(0.3f, 0.5f, pw));
            Jolt(Mathf.Lerp(7, 11, pw));
            Freeze(0.05f);
        }

        // bề ngang chữ (đơn vị sân)
        static float TitleW(StageFx title, float size) =>
            title && title.Label ? Mathf.Max(size * 2.4f, title.Label.preferredWidth / K) : size * 3.6f;

        // chữ kết tránh bảng thông tin hai bên (bảng vẽ trên lớp hiệu ứng, đè lên chữ): chạm bảng thì dời dọc ra khỏi bảng, phía dời ít hơn.
        // Đổi góc bảng ra đơn vị sân qua chính chữ vừa đặt ở at (khỏi phụ thuộc neo của lớp hiệu ứng).
        Vector2 ClearPlates(StageFx item, Vector2 at, float size)
        {
            if (!plateLayer || !fxLayer || !item) return at;
            float hw = TitleW(item, size) * 0.5f + 8, hh = size * 0.55f;
            var o = fxLayer.InverseTransformPoint(item.Rect.position);
            var c = new Vector3[4];
            foreach (var pl in plateLayer.GetComponentsInChildren<BattlePlate>())
            {
                if (!pl.isActiveAndEnabled) continue;
                pl.Rect.GetWorldCorners(c);
                Vector2 p0 = Web(c[0], o, at), p2 = Web(c[2], o, at);
                float x0 = Mathf.Min(p0.x, p2.x), x1 = Mathf.Max(p0.x, p2.x), y0 = Mathf.Min(p0.y, p2.y), y1 = Mathf.Max(p0.y, p2.y);
                if (at.x + hw < x0 || at.x - hw > x1 || at.y + hh < y0 || at.y - hh > y1) continue;
                float down = y1 + hh + 6 - at.y, up = at.y - (y0 - hh - 6);
                at.y = down <= up ? at.y + down : at.y - up;
            }
            return at;
        }

        // điểm thế giới → đơn vị sân, biết điểm o (toạ độ lớp hiệu ứng) ứng với điểm sân at
        Vector2 Web(Vector3 world, Vector3 o, Vector2 at)
        {
            var l = fxLayer.InverseTransformPoint(world);
            return at + new Vector2(l.x - o.x, o.y - l.y) / K;
        }

        // giật cả sân xuống down đơn vị sân (cú lớn không bị cú nhỏ cắt), hồi như Bump
        void Jolt(float down)
        {
            var v = new Vector2(0, -down);
            if (v.sqrMagnitude > bump.sqrMagnitude) bump = v;
        }

        // ---------- hạt ----------

        // pháo giấy từ hai góc trên, k nhân số que (loạt sau ít hơn): que giấy ngắn và dải dài, màu tươi tô phẳng viền mực (mục sparkFx),
        // bắn chéo vào giữa rồi khựng, rơi chậm như giấy, lượn ngang, lật mặt (mặt sau sẫm một bậc)
        public void OutroConfetti(float k = 1)
        {
            if (!sparkFx) return;
            float pw = OutroPower, top = SanTop;
            int n = Mathf.RoundToInt(Mathf.Lerp(12, 20, pw) * k);
            for (int side = 0; side < 2; side++)
            {
                float dir = side == 0 ? 1 : -1;
                var from = new Vector2(side == 0 ? -8 : SW + 8, top + 18);
                for (int i = 0; i < n; i++)
                {
                    float ang = Random.Range(-28f, 38f) * Mathf.Deg2Rad; // dương: chúi xuống (sân y xuống)
                    var v0 = new Vector2(Mathf.Cos(ang) * dir, Mathf.Sin(ang)) * Random.Range(380f, 880f);
                    bool ribbon = Random.value < 0.3f;
                    float len = ribbon ? Random.Range(24f, 34f) : Random.Range(12f, 18f);
                    float thin = ribbon ? 0.24f : Random.Range(0.42f, 0.55f);
                    Confetto(from + new Vector2(0, Random.Range(-10f, 10f)), v0, ConfettiCols[Random.Range(0, ConfettiCols.Length)],
                        Random.Range(0f, 0.08f), Random.Range(2.3f, 3.1f), len, thin);
                }
            }
        }

        void Confetto(Vector2 from, Vector2 v0, Color c, float delay, float life, float len, float thin)
        {
            var item = Take(sparkFx);
            item.Rect.localScale = Vector3.one; // mục dùng lại: bỏ co giãn của lần trước
            var img = item.Image;
            img.color = c;
            var back = Color.Lerp(c, Theme.Ink, 0.22f);
            item.Rect.anchoredPosition = P(from);
            float spin = Random.Range(-420f, 420f), flipW = Random.Range(6f, 12f), ph = Random.value * 6.28f, a0 = Random.value * 360;
            float sway = Random.Range(14f, 30f), swayW = Random.Range(2.2f, 3.6f), vT = Random.Range(60f, 105f);
            AddFx(item, sparkFx, delay + life, (f, k) =>
            {
                float t = f.t - delay;
                if (t < 0)
                {
                    f.cg.alpha = 0;
                    return;
                }
                const float drag = 2.8f, lam = 2.4f;
                float e = (1 - Mathf.Exp(-drag * t)) / drag; // bắn rồi khựng
                float fall = vT * (t - (1 - Mathf.Exp(-lam * t)) / lam); // tốc rơi tăng dần tới vT (giấy cản gió)
                var p = from + v0 * e + new Vector2(sway * Mathf.Sin(t * swayW + ph) * Mathf.Min(1, t / 0.5f), fall);
                f.rt.anchoredPosition = P(p);
                float cf = Mathf.Cos(t * flipW + ph); // lật quanh trục dài
                f.rt.sizeDelta = new Vector2(len, len * thin * Mathf.Max(0.12f, Mathf.Abs(cf))) * K;
                f.rt.localEulerAngles = new Vector3(0, 0, a0 + spin * t);
                img.color = cf >= 0 ? c : back;
                f.cg.alpha = Mathf.Min(1, t / 0.04f) * (k > 0.8f ? (1 - k) / 0.2f : 1);
            });
        }

        // sao lấp lánh quanh tướng bên side (hạt chồng lớp, ảnh sao viền mực nhuộm vàng / kem / màu hệ nhạt) trong ~2,6 giây, kèm đốm vàng bay lên
        public void OutroStars(int side)
        {
            var a = side == 0 || side == 1 ? actors[side] : null;
            if (a == null || a.dead > 0) return;
            float pw = OutroPower;
            Motes(side, Color.Lerp(WinGold, Color.white, 0.25f), Mathf.RoundToInt(Mathf.Lerp(6, 10, pw)), 0.8f);
            var h = Hat;
            var star = HatArt("hat_starg_0");
            if (h == null || !star) return;
            var cols = new[] { WinGold, (Color)new Color32(255, 246, 214, 255), Color.Lerp(Theme.Of(a.hero.elem), Color.white, 0.35f) };
            h.Every(0, 2.6f, Mathf.Lerp(5, 8, pw), _ =>
            {
                if (actors[side] != a || a.dead > 0) return;
                float H = a.H, ang = h.U(0, 6.28f);
                var c = BodyNow(a);
                var p = new HatLua.P
                {
                    pos = c + new Vector2(Mathf.Cos(ang) * h.U(0.45f, 0.72f) * H, Mathf.Sin(ang) * h.U(0.4f, 0.66f) * H),
                    vel = new Vector2(h.U(-10, 10), h.U(-34, -16)), life = h.U(0.5f, 0.85f), drag = 1.5f, sz = h.U(8, 13) * (1 + 0.2f * pw),
                    ph = h.U(0, 6.28f), spin = h.U(-2.5f, 2.5f), col = cols[h.rng.Next(cols.Length)], group = HatLua.Front,
                };
                p.draw = (q, k, buf) =>
                {
                    float s = q.sz * Mathf.Min(1, k / 0.15f) * (1 - k * k) * (0.6f + 0.4f * Mathf.Abs(Mathf.Sin(q.age * 13 + q.ph)));
                    buf.Add(new HatLua.Item { group = q.group, layer = 44, sprite = star, color = q.col, pos = q.pos, w = s, h = s, ang = q.ang * Mathf.Rad2Deg, alpha = 1 });
                };
                h.Add(p);
            });
        }

        // tro xám rơi chậm khắp sân từ mép trên (thua / hòa), ~1,8 giây
        public void OutroAsh()
        {
            var h = Hat;
            if (h == null) return;
            float top = SanTop;
            h.Every(0, 1.8f, Mathf.Lerp(9, 14, OutroPower), _ =>
            {
                var p = h.Ash(new Vector2(h.U(10, SW - 10), h.U(top - 30, top + 50)), new Vector2(h.U(-12, 12), h.U(26, 44)), HatLua.Front, h.U(0, 1) < 0.25f);
                p.life = h.U(2.4f, 3.2f);
                p.drag = 0.5f;
                p.acc = new Vector2(0, 10);
                p.sz = h.U(6, 10);
            });
        }

        // nét mực bắn ra từ viền elip quanh c (bán trục rx, ry): que mực "bắn rồi khựng", dài theo tốc độ rồi co
        void InkSpray(Vector2 c, float rx, float ry, int n, float speed)
        {
            if (!sparkFx) return;
            for (int i = 0; i < n; i++)
            {
                float a = (i + Random.Range(0f, 0.7f)) / n * Mathf.PI * 2;
                var dir = new Vector2(Mathf.Cos(a), Mathf.Sin(a));
                var from = c + new Vector2(dir.x * rx, dir.y * ry);
                float v = (300 + Random.value * 300) * speed, s = 8 + Random.value * 9;
                const float drag = 7f;
                var item = Take(sparkFx);
                item.Rect.localScale = Vector3.one;
                item.Image.color = Theme.Ink;
                item.Rect.localEulerAngles = new Vector3(0, 0, -a * Mathf.Rad2Deg); // sân y xuống
                item.Rect.anchoredPosition = P(from);
                AddFx(item, sparkFx, 0.42f, (f, k) =>
                {
                    float d = v * (1 - Mathf.Exp(-drag * f.t)) / drag, vel = v * Mathf.Exp(-drag * f.t);
                    float len = (s + 6) * Mathf.Clamp(vel / 280f, 0.5f, 2.6f);
                    f.rt.sizeDelta = new Vector2(len, 5.5f * (1 - 0.55f * k)) * K;
                    f.rt.anchoredPosition = P(from + dir * d);
                    f.cg.alpha = k < 0.6f ? 1 : 1 - (k - 0.6f) / 0.4f;
                });
            }
        }

        // vụn mực bật lên từ chân chữ rồi rơi, xoay
        void InkCrumbs(Vector2 c, float halfW, float y, int n)
        {
            if (!sparkFx) return;
            for (int i = 0; i < n; i++)
            {
                var from = new Vector2(c.x + Random.Range(-halfW, halfW), y);
                var v0 = new Vector2(Random.Range(-90f, 90f), -Random.Range(60f, 150f));
                float s = Random.Range(5f, 9f), spin = Random.Range(-600f, 600f), a0 = Random.value * 360;
                var item = Take(sparkFx);
                item.Rect.localScale = Vector3.one;
                item.Image.color = Color.Lerp(Theme.Ink, LoseInk, Random.value * 0.6f);
                item.Rect.anchoredPosition = P(from);
                AddFx(item, sparkFx, Random.Range(0.55f, 0.75f), (f, k) =>
                {
                    float t = f.t;
                    f.rt.anchoredPosition = P(from + v0 * t + new Vector2(0, 450 * t * t));
                    f.rt.sizeDelta = new Vector2(s, s * 0.6f) * K;
                    f.rt.localEulerAngles = new Vector3(0, 0, a0 + spin * t);
                    f.cg.alpha = k < 0.7f ? 1 : 1 - (k - 0.7f) / 0.3f;
                });
            }
        }

        // bụi lăn ra hai bên từ chân chữ (hạt khói chồng lớp, dải màu stops), nằm dưới lớp chữ
        void Puffs(Vector2 c, float halfW, float y, float scale, Color[] stops, int perSide)
        {
            var h = Hat;
            if (h == null) return;
            for (int i = 0; i < perSide * 2; i++)
            {
                float dir = i % 2 == 0 ? -1 : 1;
                var at = new Vector2(c.x + dir * Random.Range(0.35f, 1f) * halfW, y + Random.Range(-4f, 4f));
                var p = h.Smoke(at, new Vector2(dir * Random.Range(50f, 120f), -Random.Range(10f, 40f)), Random.Range(0.55f, 0.85f), 5,
                    Random.Range(11f, 17f) * scale, HatLua.Front, "dark", 0);
                p.stops = stops;
            }
        }

        // ảnh hạt theo tên trong bộ ảnh của sân (không có thì gói tải sau đã nạp)
        Sprite HatArt(string name)
        {
            if (hatSprites != null)
                foreach (var s in hatSprites)
                    if (s && s.name == name) return s;
            return PokiClash.Game.ContentPacks.Get<Sprite>(name);
        }
    }
}

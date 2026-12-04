// Chồng thông báo "mọi tướng mạnh lên" khi lên cấp (người dùng 2026-12-04: "lên cấp phải có toast hiện nâng cấp tất cả các tướng hiện
// có, quét kĩ clash of critters"). Học Clash of Critters (bản mổ D:\Ripper\ClashOfCritters):
// - Common/pbui_pet_level_exp + Pet/Upgrade/pbui_upgrade_levelup: ngay dưới thanh cấp (góc trái màn máy bi) là Mask +
//   group_upgrade_notification (VerticalLayoutGroup); lên cấp thú thì mỗi thú một viên pbui_pinball_upgrade_notification rơi vào chồng.
// - Một viên (bản 750 px): 435 x 74, nền bo tròn mờ bắt đầu sau nửa mặt, mặt thú trong khung tròn (viền màu độ hiếm) lấn ra hai mép,
//   ba ô chỉ số 110 px: icon công / máu / thủ 47 px + "+1K" chữ trắng cỡ 30. Không có tên thú.
// - Nhịp (anui_pinball_upgrade_notification_in / in_out / out): bật ra từ mép trái (pivot x = 0) dẹt (0,5; 0,6) → (1,05; 1) → (1,1; 1)
//   → 1 trong 0,167 s; đứng ~0,83 s; rời: (1; 1) → (0,973; 1) → (0,5; 0,6) trong 0,1 s, mờ hết ở 0,133 s, chỗ trống co cao 75 → 0 trong
//   0,167 s cho các viên dưới trượt lên.
// Ở đây: chạy trên lớp "Thong bao" của App (sống qua đổi scene) ở góc trái, ngay dưới vùng thanh trên (lề trên của lớp thông báo), sau
// khi đóng hộp "Lên cấp!" (Dialogs.LevelUp). Mọi tướng đã có, tướng trong đội trước rồi theo lực chiến. Chữ "+số" xanh sáng viền mực trên
// viên tối như các dòng tăng ở hộp chi tiết tướng (PowerGainFx.Tips). Không chặn chạm.
// Nhịp (người dùng 2026-12-04 sau hai lần xem: "hiện nhanh hơn, biến mất lâu hơn, nó chỉ là 1 noti cho người chơi hiểu thôi"; "hiện
// toast liên tục, không hiện vài cái rồi khựng lại đợi"; "hiện nhanh lên và di chuyển lên trên nhanh hơn nữa"): dòng chạy đều, cứ mỗi nhịp
// step giây một viên bật ra ở dưới (ít tướng 0,18 s, nhiều tướng dày tới 0,1 s để cả dòng chạy ~TotalT giây); viên nào cũng đứng đúng
// MaxShown nhịp, nên viên trên cùng bắt đầu rời (co nhẹ, mờ 0,12 s, chỗ trống co 0,15 s cho cả chồng trượt lên) đúng lúc viên mới vào,
// chồng luôn ~MaxShown viên, không đợi cả đợt.
using System.Collections.Generic;
using PokiClash.Core;
using PokiClash.UI;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace PokiClash
{
    public sealed class LevelUpToasts : MonoBehaviour
    {
        // một tướng mạnh lên: phần tăng của công, máu, thủ
        public struct Gain
        {
            public HeroDef hero;
            public double atk, hp, def;
        }

        const int MaxShown = 10;
        const float Left = 12, RowH = 92, Gap = 10, Head = 110, BgH = 80, StatX = 124, StatW = 176, IconS = 54, Font = 40, PadR = 14;
        const float InLen = 0.167f, FoldLen = 0.15f, FadeAt = 0.03f, FadeLen = 0.12f, StepMax = 0.18f, StepMin = 0.1f, TotalT = 5;
        const float RowW = StatX + 3 * StatW + PadR;
        static readonly float[] InT = { 0, 0.067f, 0.1f, 0.167f }, InX = { 0.5f, 1.05f, 1.1f, 1 }, InY = { 0.6f, 1, 1, 1 };
        static readonly float[] OutT = { 0, 0.03f, 0.12f }, OutX = { 1, 0.97f, 0.6f }, OutY = { 1, 1, 0.7f };

        static LevelUpToasts live;

        // vào Play không nạp lại domain: bỏ chồng của lượt trước
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetStatic() => live = null;

        // mỗi tướng một viên theo thứ tự; chồng đang chạy thì nối vào hàng chờ
        public static void Play(IList<Gain> gains)
        {
            if (gains == null || gains.Count == 0 || App.Toasts == null) return;
            if (!live)
            {
                var host = (RectTransform)App.Toasts.transform;
                var vlg = host.GetComponent<VerticalLayoutGroup>(); // ToastService tắt nó lúc chạy, lề trên vẫn đọc được
                float top = vlg ? vlg.padding.top : 160;
                var root = PowerGainFx.Node("tuong_manh_len", host);
                root.anchorMin = root.anchorMax = root.pivot = new Vector2(0, 1);
                root.sizeDelta = new Vector2(RowW, RowH);
                root.anchoredPosition = new Vector2(Left, -top);
                root.gameObject.AddComponent<LayoutElement>().ignoreLayout = true;
                live = root.gameObject.AddComponent<LevelUpToasts>();
            }
            foreach (var g in gains)
                if (g.hero != null)
                    live.wait.Enqueue(g);
            live.step = Mathf.Clamp(TotalT / Mathf.Max(1, live.wait.Count), StepMin, StepMax);
        }

        sealed class Row
        {
            public RectTransform rt;
            public CanvasGroup cg;
            public float t, hold;
        }

        readonly Queue<Gain> wait = new Queue<Gain>();
        readonly List<Row> rows = new List<Row>();
        float sinceSpawn = 99, step = StepMax;

        void Update()
        {
            float dt = PowerGainFx.Dt;
            sinceSpawn += dt;
            if (wait.Count > 0 && sinceSpawn >= step)
            {
                rows.Add(Spawn(wait.Dequeue()));
                sinceSpawn = 0;
            }

            float y = 0;
            for (int i = 0; i < rows.Count; i++)
            {
                var r = rows[i];
                r.t += dt;
                float o = r.t - r.hold; // > 0: đang rời
                r.rt.anchoredPosition = new Vector2(0, y - RowH * 0.5f);
                if (o < 0)
                {
                    r.rt.localScale = new Vector3(PowerGainFx.Key(r.t, InT, InX), PowerGainFx.Key(r.t, InT, InY), 1);
                    r.cg.alpha = 1;
                    y -= RowH + Gap;
                    continue;
                }
                r.rt.localScale = new Vector3(PowerGainFx.Key(o, OutT, OutX), PowerGainFx.Key(o, OutT, OutY), 1);
                r.cg.alpha = 1 - Mathf.Clamp01((o - FadeAt) / FadeLen);
                y -= (RowH + Gap) * (1 - Mathf.Clamp01(o / FoldLen));
                if (o < FoldLen) continue;
                Destroy(r.rt.gameObject);
                rows.RemoveAt(i--);
            }
            if (rows.Count == 0 && wait.Count == 0) Destroy(gameObject);
        }

        void OnDestroy()
        {
            if (live == this) live = null;
        }

        // một viên: nền tối bo tròn, mặt tướng trong khung tròn viền màu độ hiếm, ba ô công / máu / thủ
        Row Spawn(Gain g)
        {
            var rt = PowerGainFx.Node("vien_" + g.hero.id, transform);
            rt.anchorMin = rt.anchorMax = new Vector2(0, 1);
            rt.pivot = new Vector2(0, 0.5f); // bật ra từ mép trái như bản gốc
            rt.sizeDelta = new Vector2(RowW, RowH);
            var cg = rt.gameObject.AddComponent<CanvasGroup>();
            cg.blocksRaycasts = cg.interactable = false;

            var bg = PowerGainFx.Pic(rt, "nen", Sketch.Pill, PowerGainFx.TipBg);
            bg.type = Image.Type.Sliced;
            bg.preserveAspect = false;
            var br = bg.rectTransform;
            br.anchorMin = br.anchorMax = new Vector2(0, 0.5f);
            br.pivot = new Vector2(0, 0.5f);
            br.anchoredPosition = new Vector2(Head * 0.5f, 0);
            br.sizeDelta = new Vector2(RowW - Head * 0.5f, BgH);

            // mặt: viền tròn màu độ hiếm, lòng giấy làm mặt nạ, ảnh mặt (màn VS) hoặc ảnh thẻ cận mặt
            var ring = PowerGainFx.Pic(rt, "vien", Sketch.Dot, Theme.Of(g.hero.rarity));
            var rr = ring.rectTransform;
            rr.anchorMin = rr.anchorMax = new Vector2(0, 0.5f);
            rr.anchoredPosition = new Vector2(Head * 0.5f, 0);
            rr.sizeDelta = new Vector2(Head, Head);
            var disc = PowerGainFx.Pic(rr, "long", Sketch.Dot, Theme.CardFill);
            float inner = Head - 12;
            disc.rectTransform.sizeDelta = new Vector2(inner, inner);
            disc.gameObject.AddComponent<Mask>().showMaskGraphic = true;
            var face = HeroArt.Face(g.hero);
            if (face)
            {
                var f = PowerGainFx.Pic(disc.rectTransform, "mat", face, Color.white);
                f.rectTransform.sizeDelta = new Vector2(inner * 1.12f, inner * 1.12f);
            }
            else
            {
                var card = HeroArt.Card(g.hero);
                if (card)
                {
                    var f = PowerGainFx.Pic(disc.rectTransform, "mat", card, Color.white);
                    f.preserveAspect = false;
                    f.rectTransform.sizeDelta = new Vector2(inner * 1.08f, inner * 1.35f);
                    f.rectTransform.anchoredPosition = new Vector2(0, -inner * 0.1f);
                }
            }

            Stat(rt, 0, "fist", g.atk);
            Stat(rt, 1, "heart", g.hp);
            Stat(rt, 2, "shield", g.def);

            var row = new Row { rt = rt, cg = cg, t = 0, hold = MaxShown * step };
            rt.localScale = new Vector3(InX[0], InY[0], 1);
            return row;
        }

        static void Stat(RectTransform row, int k, string icon, double v)
        {
            float x = StatX + k * StatW;
            var ic = PowerGainFx.Pic(row, "icon_" + icon, App.Art ? App.Art.Icon(icon) : null, Color.white);
            var ir = ic.rectTransform;
            ir.anchorMin = ir.anchorMax = new Vector2(0, 0.5f);
            ir.anchoredPosition = new Vector2(x + IconS * 0.5f, 0);
            ir.sizeDelta = new Vector2(IconS, IconS);
            var t = PowerGainFx.Label(row, PowerGainFx.Plus(System.Math.Max(0, v)), Font, PowerGainFx.Light, 0.22f);
            t.alignment = TextAlignmentOptions.MidlineLeft;
            t.enableAutoSizing = true;
            t.fontSizeMin = 24;
            t.fontSizeMax = Font;
            var tr = t.rectTransform;
            tr.anchorMin = tr.anchorMax = new Vector2(0, 0.5f);
            tr.pivot = new Vector2(0, 0.5f);
            tr.anchoredPosition = new Vector2(x + IconS + 4, 2);
            tr.sizeDelta = new Vector2(StatW - IconS - 8, RowH);
        }
    }
}

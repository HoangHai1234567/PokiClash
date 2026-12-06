// Nút vẽ tay (bộ UI Sa Bàn, GD_Claude/17_BoUI.md): đè thì nền tối và lún (UiMotion.Press), thả thì nảy (UiMotion.Punch) kèm nét mực
// bung quanh chỗ chạm (InkBurst), kêu "click"; bấm khi tắt thì lắc. Nút tròn kiểu sticker có lõi màu (core): màu vai trò tô lõi,
// nền giữ màu giấy làm viền trắng.
// Prefab theo cỡ ở Assets/04 Prefabs/Kit (Nut_To, Nut_Vua, Nut_Nho, Nut_Ti, Nut_Tron). Màu chọn bằng trường Màu trong Inspector:
// đổi là nền, màu chữ và viền chữ đổi theo (Tuỳ chỉnh: giữ màu nền đang đặt trên Image).
using System;
using TMPro;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace PokiClash.UI
{
    public sealed class SketchButton : MonoBehaviour, IPointerDownHandler, IPointerUpHandler, IPointerClickHandler, IPointerExitHandler
    {
        public static Action<string> Sound; // AudioService gắn vào: Sound("click")

        [SerializeField] Image bg;
        [SerializeField] TextMeshProUGUI label;
        [SerializeField] bool round;
        [SerializeField] Sprite normal, pressed;
        [Tooltip("Màu nền theo vai trò; Tuỳ chỉnh thì giữ màu đang đặt trên Image")]
        [SerializeField] BtnColor color = BtnColor.Yellow;
        [SerializeField] Material labelOutlined, labelPlain; // chữ trắng viền mực / chữ mực không viền
        [SerializeField] Color baseColor = Color.white;
        [Tooltip("Lõi màu của nút tròn sticker (để trống: tô thẳng nền)")]
        [SerializeField] Image core;
        [Tooltip("Tắt hiệu ứng lún, nảy, lắc, nét bung (nút tự vẽ hoạt cảnh riêng)")]
        [SerializeField] bool noMotion;
        [Header("Bộ UI mới (Web/sakuga_kit, menu NutV2Menu)")]
        [Tooltip("Nút đã dựng theo bộ UI mới: lún kiểu sakuga, nhả có 3 nêm, khối thu lại khi đè")]
        [SerializeField] bool kieuMoi;
        [Tooltip("Độ cao khối (đơn vị UI): chữ tụt xuống đúng bằng ngần này khi đè")]
        [SerializeField] float lip = 3;
        [Tooltip("Nút chính (Xuất trận, Nhận, Lên cấp…): nhả thì có cú va chạm sao nổ + mây + BAM!")]
        [SerializeField] bool primary;
        [Tooltip("Lớp vẽ đặt ngay trước nút (anh em liền trước) để vẽ sao nổ sau nút chính")]
        [SerializeField] SakugaFx back;
        [Tooltip("Cỡ hiệu ứng theo cỡ nút: to 1, vừa 0,85, nhỏ 0,7, tí 0,6")]
        [SerializeField] float fxScale = 1;

        bool down, interactable = true, locked;
        Action onClick;
        UiMotion motion;
        UiMotion Motion => motion ? motion : (motion = UiMotion.Of(this));

        public TextMeshProUGUI Label => label;
        public RectTransform Rect => (RectTransform)transform;
        public string ClickSound = "click";

        public static Color Fill(BtnColor c)
        {
            switch (c)
            {
                case BtnColor.Red: return Theme.Red;
                case BtnColor.Green: return Theme.Green;
                case BtnColor.Blue: return Theme.Blue;
                case BtnColor.Orange: return Theme.Orange;
                case BtnColor.Purple: return Theme.Purple;
                case BtnColor.Paper: return Theme.Paper;
                default: return Theme.Yellow;
            }
        }

        public static bool DarkLabel(BtnColor c) => c == BtnColor.Paper || c == BtnColor.Yellow;

        // Dùng khi nướng prefab (Editor): gắn các phần đã dựng.
        public void Setup(Image image, TextMeshProUGUI text, bool isRound, Sprite normalSprite, Sprite pressedSprite, Material outlined, Material plain)
        {
            bg = image;
            label = text;
            round = isRound;
            normal = normalSprite;
            pressed = pressedSprite;
            labelOutlined = outlined;
            labelPlain = plain;
            baseColor = bg.color;
        }

        // Đổi màu theo vai trò (nền, màu chữ, viền chữ).
        public void SetRole(BtnColor c)
        {
            color = c;
            ApplyRole();
        }

        // Dùng khi nướng prefab (Editor): nút tròn sticker, màu vai trò tô lõi
        public void SetCore(Image coreImage)
        {
            core = coreImage;
            ApplyRole();
        }

        public Image Core => core;
        public Image Bg => bg;
        public bool IsRound => round;
        public bool KieuMoi => kieuMoi;
        public bool Primary => primary;
        public SakugaFx Back => back;
        public BtnColor Role => color;

        // Dùng khi dựng prefab theo bộ UI mới (Editor, NutV2Menu): sprite có khối bám cạnh cong và bản đè không khối, độ cao khối, nút chính
        public void SetupV2(Sprite normalSprite, Sprite pressedSprite, float lipUnits, bool isPrimary, SakugaFx backLayer, float fxMul)
        {
            normal = normalSprite;
            pressed = pressedSprite;
            if (bg) bg.sprite = normal;
            lip = lipUnits;
            primary = isPrimary;
            back = backLayer;
            fxScale = fxMul;
            kieuMoi = true;
        }

        public bool NoMotion
        {
            get => noMotion;
            set => noMotion = value;
        }

        void ApplyRole()
        {
            if (!bg) return;
            if (color != BtnColor.Custom) baseColor = Fill(color);
            if (core)
            {
                core.color = interactable ? baseColor : Dimmed(baseColor);
                bg.color = interactable ? Theme.CardFill : Dimmed(Theme.CardFill);
            }
            else bg.color = interactable ? baseColor : Dimmed(baseColor);
            if (!label || color == BtnColor.Custom) return;
            bool dark = DarkLabel(color);
            label.color = dark ? Theme.Text : Color.white;
            var m = dark ? labelPlain : labelOutlined;
            if (m) label.fontSharedMaterial = m;
        }

        // nút tròn sticker: bản sao trong prefab khác còn giữ màu nền cũ (màu vai trò), tô lại cho đúng lõi/nền lúc chạy
        void Awake()
        {
            if (core) ApplyRole();
            if (kieuMoi && !noMotion)
            {
                var m = Motion;
                m.sakuga = true;
                m.pressLow = primary ? 0.5f : 0.72f;
                m.pressWide = primary ? 0.24f : 0.3f;
            }
        }

#if UNITY_EDITOR
        void OnValidate() => ApplyRole();
#endif

        public void SetText(string s) => label.text = s.ToUpperInvariant();

        // Bề rộng theo chữ như Ui.Button tự rộng (nướng với width < 0): gọi sau SetText khi chữ đổi lúc chạy.
        public void FitWidth()
        {
            float h = Rect.sizeDelta.y;
            float w = round ? h : Mathf.Max(h * 1.6f, label.text.Length * label.fontSizeMax * 0.62f + 80);
            Rect.sizeDelta = new Vector2(w, h);
            var le = GetComponent<LayoutElement>();
            if (le) le.preferredWidth = w;
        }

        public void SetOnClick(Action click) => onClick = click;

        // công cụ thử bấm hộ (như người chơi chạm)
        public void SimulateClick() => OnPointerClick(null);

        // nút khoá: ngả màu giấy nhưng nền vẫn đặc (bản cũ alpha 0,75: nút khoá trên bản đồ màn Nhà nhìn xuyên thấu, khó đọc; 2026-11-21)
        static Color Dimmed(Color c) => Color.Lerp(c, Theme.Paper3, 0.7f);

        public bool Interactable
        {
            get => interactable;
            set
            {
                interactable = value;
                if (core)
                {
                    core.color = value ? baseColor : Dimmed(baseColor);
                    bg.color = value ? Theme.CardFill : Dimmed(Theme.CardFill);
                }
                else bg.color = value ? baseColor : Dimmed(baseColor);
                if (label) label.alpha = value ? 1 : 0.6f;
            }
        }

        // khoá tạm (máy bi lúc đang thả): cả nút mờ (mọi hình, chữ con), chạm không phản hồi (không lún, không lắc, không tiếng).
        // Mờ bằng alpha của CanvasRenderer, không đụng màu Graphic, nên mở khoá là về y như cũ.
        public const float LockAlpha = 0.45f;

        public bool Locked
        {
            get => locked;
            set
            {
                if (locked == value) return;
                locked = value;
                if (value) Release();
                FadeLock();
            }
        }

        void FadeLock()
        {
            foreach (var g in GetComponentsInChildren<Graphic>(true)) g.canvasRenderer.SetAlpha(locked ? LockAlpha : 1);
        }

        void OnEnable()
        {
            if (locked) FadeLock(); // nút bật lại trong lúc khoá (khay rương hiện thêm loại)
        }

        void OnDisable() => clickPending = false; // tắt giữa lúc chờ việc của nút chính: lần bật sau bấm lại được

        // màu nền riêng (không theo vai trò)
        public void SetColor(Color c)
        {
            color = BtnColor.Custom;
            baseColor = c;
            if (interactable) (core ? core : bg).color = c;
        }

        // đè: nền tối hơn (sprite nhấn), nút lún (UiMotion), chữ lún 3 px; UI không vẽ bóng nên không còn "thân dịch theo bóng"
        static readonly Vector2 PressShift = new Vector2(0, -3);

        // bộ UI mới: chữ tụt đúng bằng độ cao khối (sprite đè không còn khối)
        Vector2 Shift => kieuMoi ? new Vector2(0, -lip) : PressShift;

        public void OnPointerDown(PointerEventData e)
        {
            if (!interactable || locked) return;
            down = true;
            bg.sprite = FrameSkin.Pick(pressed); // bản khung đang chọn (vẽ tay / nét thẳng, FrameSkin)
            if (!noMotion) Motion.Press(true);
            if (label) label.rectTransform.anchoredPosition += Shift;
            if (kieuMoi && primary && !noMotion) PressFx();
        }

        void Release()
        {
            if (!down) return;
            down = false;
            bg.sprite = FrameSkin.Pick(normal);
            if (!noMotion) Motion.Press(false);
            if (label) label.rectTransform.anchoredPosition -= Shift;
        }

        // ---------- hiệu ứng bộ UI mới (số đo, nhịp như nút của repo sakuga-vfx; Web/sakuga_kit/nut/nut.js) ----------
        // toạ độ lớp hiệu ứng (y lên trên); u = 1 px CSS của repo đổi ra đơn vị lớp, nhân cỡ hiệu ứng của nút
        bool FxFrame(out SakugaFx fx, out Vector2 c, out float hw, out float hh, out float u, out float m)
        {
            fx = SakugaFx.For(this);
            c = default;
            hw = hh = u = 0;
            m = fxScale;
            if (!fx) return false;
            float k = fx.ScaleOf(Rect);
            c = fx.At(Rect);
            hw = Rect.rect.width * 0.5f * k;
            hh = Rect.rect.height * 0.5f * k;
            u = SakugaFx.K * k * m;
            m *= k;
            return true;
        }

        // đè nút chính: 3 nêm bên trên, 2 vạch rung hai bên, 3 vạch tốc độ bên dưới
        void PressFx()
        {
            if (!FxFrame(out var fx, out var c, out var hw, out var hh, out var u, out var m)) return;
            fx.Ticks(new Vector2(c.x, c.y + hh + 6 * u), 3, 4 * m, 14 * m, Mathf.PI / 2, 0.4f, 0.5f);
            fx.Wob(new Vector2(c.x - hw - 6 * u, c.y), -1, 10 * m, 0.3f);
            fx.Wob(new Vector2(c.x + hw + 6 * u, c.y), 1, 10 * m, 0.3f);
            fx.Lines(new Vector2(c.x, c.y - hh - 10 * u), 3, 0, 16 * m, 0.1f, 0.25f);
        }

        // nhả nút thường: 3 nêm đỏ cam bay khỏi góc trên phải
        void TickFx()
        {
            if (!FxFrame(out var fx, out var c, out var hw, out var hh, out var u, out var m)) return;
            float x = round ? c.x + hw * 0.72f : c.x + hw, y = round ? c.y + hh * 0.72f : c.y + hh;
            fx.Ticks(new Vector2(x - 8 * u, y + 4 * u), 3, 5 * m, 17 * m, 1.05f, 0.5f, 0.36f);
        }

        // nhả nút chính: khung đảo màu 190 ms, sao nổ sau nút, 11 mảnh, 4 cụm mây, BAM! phía trên; 0,2 giây sau vươn cao + vạch rung + mây bay lên.
        // Số của repo đo từ tâm nút cao ~55 px, rộng ~146 px; chỗ nằm ngoài nút đổi sang đo từ mép gần nhất để BAM! không đè chữ.
        void ImpactFx()
        {
            Motion.Impact();
            StartCoroutine(InvFrame());
            if (!FxFrame(out var fx, out var c, out var hw, out var hh, out var u, out var m)) return;
            const float HY = 27.7f, HX = 73;
            float X(float rx) => c.x + (rx <= -HX ? -hw + (rx + HX) * u : rx >= HX ? hw + (rx - HX) * u : rx * u);
            float Y(float ry) => c.y + (ry <= -HY ? hh - (ry + HY) * u : ry >= HY ? -hh - (ry - HY) * u : -ry * u); // ry theo repo (y xuống)
            if (back) back.Burst(back.At(Rect), 98 * fxScale * back.ScaleOf(Rect), 17, 0.48f);
            fx.Shards(c, 11, 260 * m, 9 * m, 0.95f, Mathf.PI / 2, Mathf.PI * 2, 300 * m);
            foreach (var d in new[] { new Vector2(-1, -0.5f), new Vector2(1, -1), new Vector2(-1, 0.9f), new Vector2(1, 1) })
                fx.Puff(new Vector2(c.x + d.x * (hw + 6 * u), c.y - d.y * 26 * u), 5, UnityEngine.Random.Range(12f, 16f) * m,
                    new Vector2(d.x * 46, -(d.y * 30 - 6)) * m, UnityEngine.Random.Range(0.75f, 1.05f));
            fx.Word(SkWord.Bam, new Vector2(X(10), Y(-100)), 176 * m, 0.12f, 1.05f);
            fx.Ticks(new Vector2(X(-96), Y(-70)), 2, 4 * m, 22 * m, 2.4f, 0.45f);
            fx.Ticks(new Vector2(X(110), Y(-60)), 2, 4 * m, 22 * m, 0.7f, 0.45f);
            fx.Later(0.2f, () =>
            {
                fx.Wob(new Vector2(c.x - hw - 8 * u, c.y), -1, 16 * m);
                fx.Wob(new Vector2(c.x + hw + 8 * u, c.y), 1, 16 * m);
                fx.Puff(new Vector2(X(6), Y(-58)), 4, 10 * m, new Vector2(22, 52) * m, 1.1f);
                fx.Shards(new Vector2(X(-30), Y(30)), 2, 20 * m, 6 * m, 0.75f, -Mathf.PI / 2, 1, 380 * m);
                fx.Shards(new Vector2(X(34), Y(30)), 2, 20 * m, 6 * m, 0.75f, -Mathf.PI / 2, 1, 380 * m);
            });
            fx.Later(0.29f, () => fx.Puff(new Vector2(X(54), Y(-50)), 3, 7 * m, new Vector2(34, 40) * m, 1f));
        }

        // khung va chạm của nút chính: một khung mực, chữ kem (như khung đảo màu của repo), 190 ms
        System.Collections.IEnumerator InvFrame()
        {
            if (!bg) yield break;
            bg.color = Theme.Ink;
            if (label)
            {
                label.color = Theme.CardFill;
                if (labelPlain) label.fontSharedMaterial = labelPlain;
            }
            yield return new WaitForSecondsRealtime(0.19f);
            ApplyRole();
        }

        public void OnPointerUp(PointerEventData e) => Release();

        public void OnPointerExit(PointerEventData e) => Release();

        public void OnPointerClick(PointerEventData e)
        {
            if (locked || clickPending) return;
            if (!interactable)
            {
                Sound?.Invoke("error");
                if (!noMotion) Motion.Shake();
                return;
            }
            if (!noMotion)
            {
                if (kieuMoi)
                {
                    if (primary) ImpactFx();
                    else
                    {
                        Motion.Punch();
                        TickFx();
                    }
                }
                else
                {
                    Motion.Punch();
                    if (e != null) InkBurst.At(this, e);
                }
            }
            // nút chính bộ UI mới kêu tiếng va chạm giấy (ui_bam, gen Magnific, người dùng chọn bản 1 ngày 2026-12-02)
            bool va = kieuMoi && primary && !noMotion;
            string snd = va ? "bam" : ClickSound;
            if (!string.IsNullOrEmpty(snd)) Sound?.Invoke(snd);
            // nút chính: việc của nút chạy sau PrimaryDelay để khung đảo màu + sao nổ kịp hiện trên hộp trước khi hộp đóng / màn đổi
            if (va && PrimaryDelay > 0 && isActiveAndEnabled) StartCoroutine(ClickLater());
            else onClick?.Invoke();
        }

        public static float PrimaryDelay = 0.22f;
        bool clickPending;

        System.Collections.IEnumerator ClickLater()
        {
            clickPending = true;
            yield return new WaitForSecondsRealtime(PrimaryDelay);
            clickPending = false;
            onClick?.Invoke();
        }
    }
}

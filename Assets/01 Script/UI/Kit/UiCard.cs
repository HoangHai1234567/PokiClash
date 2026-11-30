// Thẻ bài vẽ tay (chép cardEl của bản web): dải màu độ hiếm trên đầu, băng keo theo loại thẻ, tên viền mực, ô hình tròn,
// mô tả theo cấp thẻ, dòng độ hiếm, nhãn giá (mana xanh, nộ cam), khoá, vệt sáng chạy cho thẻ Huyền thoại.
// Prefab Assets/04 Prefabs/Kit/The (320 × 464) và TheMini (200 × 292), web 160 × 232 và 100 × 146. Bind gán thẻ.
// Thẻ bấm được: đè ngón thì lún ngay (phản hồi lúc chạm xuống, GameFeel 3.1), kéo ra ngoài hay nhả thì bật về; chọn lúc nhả.
// Tranh thẻ (GD_Claude/36, 2026-11-27): thẻ có ảnh "tranh_<mã>" (ArtLibrary.CardArt, 75 thẻ chung vẽ bằng GPT) thì ô tròn + icon
// nhường chỗ cho ô tranh 16:10 (o_tranh, 272 x 170; viền mực rung nằm sẵn trong ảnh); thẻ chưa có tranh giữ ô tròn như cũ.
using System;
using PokiClash.Core;
using TMPro;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace PokiClash.UI
{
    public sealed class UiCard : MonoBehaviour, IPointerClickHandler, IPointerDownHandler, IPointerUpHandler, IPointerExitHandler
    {
        public static readonly Vector2 NormalSize = new Vector2(320, 464);
        public static readonly Vector2 MiniSize = new Vector2(200, 292);
        // thẻ khoá (người dùng 2026-11-30, Sổ thẻ nền tối: "thẻ nào chưa mở để tối hẳn đi nhưng vẫn thể hiện được rarity"): giấy, hình, chữ
        // nhân LockDark (giấy kem còn ~0,1, gần đen; chữ mực chìm hẳn); tên LockName; dải đầu thẻ giữ màu độ hiếm hơi trầm (LockBand), dòng độ hiếm
        // chữ màu độ hiếm sáng trên giấy tối
        const float LockDark = 0.1f, LockName = 0.3f, LockBand = 0.6f; // lần 2 (2026-11-30 "chưa đủ tối"): 0,2 / 0,5 / 0,8 → tối thêm

        [Serializable]
        public struct Parts
        {
            public Image frame, band, tape, art, icon, cost, shine, lockPanel;
            public Image tranh; // ô tranh thẻ (o_tranh); null ở prefab chưa chạy menu "PokiClash/Thẻ: thêm ô tranh"
            public TextMeshProUGUI name, desc, rarity, costText, lockText;
            public RectMask2D mask;
        }

        [SerializeField] bool mini;
        [SerializeField] Parts p;

        public CardDef Card { get; private set; }
        public bool Mini => mini;
        // ô hình đang hiện: ô tranh 16:10 nếu thẻ có tranh, không thì ô tròn (lớp ánh kim của Sổ thẻ đặt đè lên, lấy A làm mặt nạ)
        public Image ArtImage => p.tranh && p.tranh.gameObject.activeSelf ? p.tranh : p.art;
        [NonSerialized] public string ClickSound = "pick"; // null: chỗ dùng tự phát tiếng (trận leo cao độ theo lần chọn)
        [NonSerialized] public bool PressHaptic; // đè ngón thì rung một tích (thẻ chọn trong trận)
        Action onClick;
        float shineT;
        bool pressed;

        // Dùng khi nướng prefab (Editor).
        public void Setup(bool isMini, Parts parts)
        {
            mini = isMini;
            p = parts;
        }

        // Tạo thẻ từ prefab kit. icon: hình của thẻ (ArtLibrary.Icon(card.icon)); null thì dùng chấm mực.
        public static UiCard Create(Transform parent, CardDef c, int lv, bool mini, Sprite icon, string locked = null, Action onClick = null, bool showKind = false)
        {
            var card = Ui.Spawn(mini ? Theme.Prefabs.cardMini : Theme.Prefabs.card, parent);
            card.Bind(c, lv, icon, locked, onClick, showKind);
            return card;
        }

        public void Bind(CardDef c, int lv, Sprite icon, string locked = null, Action click = null, bool showKind = false)
        {
            Card = c;
            onClick = click;
            name = "the_" + c.id;
            float k = mini ? 0.625f : 1f;
            var rc = Theme.Of(c.rarity);

            p.frame.raycastTarget = click != null;
            p.frame.color = Theme.CardFill;
            p.band.color = rc;
            p.tape.color = c.kind == CardKind.Ult ? Theme.TapePink : c.kind == CardKind.Skill ? Theme.TapeBlue : c.kind == CardKind.Passive ? Theme.TapeGreen : Theme.TapeYellow;
            p.name.text = c.name;
            p.name.color = Color.white;
            p.art.color = new Color(rc.r, rc.g, rc.b, 0.35f);
            Theme.SetSprite(p.icon, icon != null ? icon : Sketch.InkDot);
            p.icon.color = icon != null ? Color.white : Theme.Ink3;
            var tranh = ArtLibrary.Current ? ArtLibrary.Current.CardArt(c.id) : null;
            bool coTranh = tranh && p.tranh;
            p.art.gameObject.SetActive(!coTranh);
            if (p.tranh)
            {
                p.tranh.gameObject.SetActive(coTranh);
                if (coTranh)
                {
                    Theme.SetSprite(p.tranh, tranh);
                    p.tranh.color = Color.white;
                }
            }
            p.desc.text = CardText.Text(c, lv);
            p.desc.color = Theme.Ink;
            string rar = (showKind || c.kind != CardKind.Pool ? Elements.KindName(c.kind) + " · " : "") + Elements.RarityName(c.rarity) + (lv > 1 ? Loc.F(" · cấp {0}", lv) : "");
            p.rarity.text = "<color=#" + ColorUtility.ToHtmlStringRGB(rc) + ">•</color> " + rar.ToUpperInvariant();
            p.rarity.color = Theme.Ink2;

            p.cost.gameObject.SetActive(c.HasCost);
            if (c.HasCost)
            {
                p.cost.color = c.costRage > 0 ? Theme.Rage : Theme.Mana;
                p.costText.text = CardText.CostText(c);
                p.costText.color = Color.white;
                float w = p.costText.GetPreferredValues().x + 28;
                p.cost.rectTransform.sizeDelta = new Vector2(w, 52 * k);
            }

            bool legend = c.rarity == Rarity.Legend;
            p.shine.gameObject.SetActive(legend);
            p.shine.color = new Color(1, 1, 1, 0.45f);
            p.mask.enabled = legend;

            // thẻ khoá tối hẳn (người dùng dặn 2026-11-28, 2026-11-30): giấy, hình, mô tả nhân cùng một hệ số tối, giữ độ đục; tắt vệt sáng.
            // Độ hiếm vẫn đọc được: dải đầu thẻ giữ màu độ hiếm (trầm một chút), dòng độ hiếm tô cả dòng màu độ hiếm. Nhãn khoá (giấy kem,
            // chữ mực) không tối, nổi trên thẻ.
            bool isLocked = !string.IsNullOrEmpty(locked);
            if (isLocked)
            {
                p.shine.gameObject.SetActive(false);
                foreach (var g in new Graphic[] { p.frame, p.tape, p.art, p.icon, p.tranh, p.desc, p.cost, p.costText })
                    Dim(g, LockDark);
                Dim(p.name, LockName);
                p.band.color = new Color(rc.r * LockBand, rc.g * LockBand, rc.b * LockBand, 1);
                p.rarity.text = "• " + rar.ToUpperInvariant();
                p.rarity.color = Color.Lerp(rc, Color.white, 0.12f);
            }
            p.lockPanel.gameObject.SetActive(isLocked);
            if (isLocked) p.lockText.text = locked;
        }

        static void Dim(Graphic g, float k)
        {
            if (g) g.color = new Color(g.color.r * k, g.color.g * k, g.color.b * k, g.color.a);
        }

        void Update()
        {
            if (!p.shine || !p.shine.gameObject.activeSelf) return;
            // vệt sáng chạy chéo mỗi 2,4 giây
            shineT = (shineT + Time.unscaledDeltaTime / 2.4f) % 1f;
            float w = ((RectTransform)transform).rect.width;
            p.shine.rectTransform.anchoredPosition = new Vector2(Mathf.Lerp(-w * 0.4f, w * 1.4f, shineT), 0);
        }

        // gán / bỏ việc bấm sau khi tạo (thẻ chọn trong trận chỉ bấm được khi đã lật xong; null: không bấm được)
        public void SetClick(Action click)
        {
            if (click == null) Release();
            onClick = click;
            p.frame.raycastTarget = click != null;
        }

        // tắt bấm (thẻ không được chọn đang về bộ bài)
        public void SetInteractable(bool on)
        {
            if (!on)
            {
                onClick = null;
                Release();
            }
            p.frame.raycastTarget = on && onClick != null;
        }

        public void OnPointerDown(PointerEventData e)
        {
            if (onClick == null) return;
            pressed = true;
            UiMotion.Of(this).Press(true);
            if (PressHaptic) Haptics.Play(Haptic.CardTap);
        }

        public void OnPointerUp(PointerEventData e) => Release();
        public void OnPointerExit(PointerEventData e) => Release();

        void Release()
        {
            if (!pressed) return;
            pressed = false;
            if (TryGetComponent<UiMotion>(out var m)) m.Press(false);
        }

        public void OnPointerClick(PointerEventData e)
        {
            if (onClick == null) return;
            if (!string.IsNullOrEmpty(ClickSound)) SketchButton.Sound?.Invoke(ClickSound);
            UiMotion.Of(this).Punch(0.8f); // bộ UI Sa Bàn: chạm thẻ thì nảy, nét mực bung
            if (e != null) InkBurst.At(this, e);
            onClick();
        }
    }
}

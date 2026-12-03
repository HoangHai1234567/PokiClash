// Ô thưởng dùng chung (prefab Assets/04 Prefabs/Items/OThuong, dựng bằng menu "PokiClash/Prefab/Hộp thoại và màn/Popup gọn (ô thưởng, đội hình, lực chiến)",
// bản 2 sửa tại chỗ bằng menu "PokiClash/Prefab/Hộp thoại và màn/Ô thưởng bản 2" (Editor/RewardTileMenu.cs)).
// Bản 2 (người dùng dặn 2026-11-28 "các icon này nên có viền và content nhìn đẹp hơn, dễ hiểu hơn"): khung là viền màu độ hiếm kẹp giữa hai
// nét mực như thẻ tướng (Theme.RarityInset; Sử thi, Huyền thoại khung gạch sáp), giấy lót lùi vào pha nhạt màu độ hiếm; món không độ hiếm
// (XP, bi) viền hổ phách. Viên độ hiếm trên mép trên; hình to giữa giấy; vạch tối đáy giấy ghi số trắng (không lòi ra mép như bản 1); thẻ
// riêng: tướng chủ là huy hiệu tròn góc dưới trái (mặt vẽ tay, chưa có thì đầu chân dung trong mặt nạ tròn), không đè hình thẻ; mảnh tướng:
// mặt vẽ tay hoặc chân dung vừa khung, icon mảnh góc trên phải. Nhãn góc trên trái (tỉ lệ rơi, "Lần đầu", "MỚI!") thay chỗ viên độ hiếm.
// Tên dưới khung chữ sáng viền mực: đọc được trên nền tối (máy bi) lẫn nền giấy. Prefab chưa chạy menu bản 2 thì vẽ như bản 1.
// Dùng ở hộp Chuẩn bị trận, mở rương, rương mốc đảo, kết quả trận, máy bi, cửa hàng, chợ đen.
using PokiClash.Core;
using PokiClash.UI;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace PokiClash
{
    public sealed class RewardTile : MonoBehaviour
    {
        // cỡ ô (khung vuông và dòng tên dưới)
        public const float W = 150, Frame = 150, H = 190;
        // bản 2: cao vạch số đáy giấy; lề trái của số khi có huy hiệu tướng chủ
        public const float StripH = 36, OwnerPad = 50;

        [System.Serializable]
        public struct Parts
        {
            public Image frame, band, icon, corner, tagBg;
            public HeroPortrait hero, owner;
            public TextMeshProUGUI bandText, count, tag, caption;
            // bản 2 (Editor/RewardTileMenu): giấy lót, vạch số, khung chân dung mảnh tướng, huy hiệu tướng chủ (mặt nạ tròn, mặt vẽ tay)
            public Image paper, strip, ownerFace;
            public RectTransform heroBox, ownerBadge, ownerMask;
        }

        [SerializeField] Parts p;

        public RectTransform Rect => (RectTransform)transform;

        // viền món không độ hiếm (XP, bi, rương...): hổ phách, nổi trên nền tối lẫn nền giấy
        public static readonly Color ItemRim = Theme.Hex("#d9a54a");

        // loại ô theo hàm vẽ (Item / Hero / Card): ô chứa khi nhận, icon bay
        RewardFly.To dest = RewardFly.To.None;
        bool heroTile;

        // icon bay về ô chứa khi nhận (RewardFly): mảnh tướng bay icon mảnh; còn lại hình chính nếu là icon / thẻ, không thì icon góc
        public Sprite FlyIcon
        {
            get
            {
                bool corner = p.corner && p.corner.gameObject.activeInHierarchy && p.corner.sprite;
                if (heroTile && corner) return p.corner.sprite;
                return p.icon && p.icon.gameObject.activeInHierarchy && p.icon.sprite ? p.icon.sprite : corner ? p.corner.sprite : null;
            }
        }

        public Vector3 FlyFrom => p.frame ? p.frame.rectTransform.TransformPoint(p.frame.rectTransform.rect.center) : transform.position;

        // ô chứa: mảnh / tướng mới → Tướng; thẻ → Sổ thẻ; icon bi, XP, đá theo hình (Item)
        public RewardFly.To Dest => dest;

        // số lượng trên ô ("×12" → 12; không có số thì 1): định số icon bay
        public int Amount
        {
            get
            {
                var t = p.count ? p.count.text : null;
                if (string.IsNullOrEmpty(t)) return 1;
                int n = 0;
                foreach (char c in t)
                    if (c >= '0' && c <= '9') n = n * 10 + (c - '0');
                    else if (n > 0 && c != '.' && c != ',') break;
                return Mathf.Max(1, n);
            }
        }

        // Dùng khi dựng prefab (Editor).
        public void Setup(Parts parts) => p = parts;

        static Sprite Icon(string n) => App.Art ? App.Art.Icon(n) : null;

        // đá tiến hóa (2026-11-17): icon đá tiềm năng ("rock") tô màu tím lam, khung Huyền thoại; chưa có ảnh riêng
        public static readonly Color EvoTint = new Color32(0x9b, 0x7c, 0xff, 0xff);

        public RewardTile EvoStones(int n) => Item(Icon("rock"), $"×{n}", Loc.T("Đá tiến hóa"), Rarity.Legend, EvoTint);

        // bi, XP, đá, rương, huy hiệu: icon, số lượng, tên; rarity null thì viền hổ phách, giấy trơn
        public RewardTile Item(Sprite icon, string count, string caption, Rarity? rarity = null, Color? tint = null)
        {
            Base(rarity, count, caption);
            p.icon.gameObject.SetActive(true);
            Theme.SetSprite(p.icon, icon);
            p.icon.color = tint ?? Color.white;
            dest = ItemDest(icon, p.icon.color);
            return this;
        }

        static RewardFly.To ItemDest(Sprite s, Color tint)
        {
            if (!s) return RewardFly.To.None;
            if (s == Icon("ball")) return RewardFly.To.Balls;
            if (s == Icon("exp")) return RewardFly.To.Level;
            if (s == Icon("rock")) return tint == EvoTint ? RewardFly.To.Heroes : RewardFly.To.Cave;
            if (s == Icon("shard")) return RewardFly.To.Heroes;
            return RewardFly.To.Shop;
        }

        // mảnh tướng / tướng mới: mặt vẽ tay (bản 2) hoặc chân dung theo độ hiếm của tướng, góc trên phải là icon mảnh (shards) hoặc vương miện
        public RewardTile Hero(HeroDef h, string count, bool shards = true)
        {
            Base(h.rarity, count, h.name);
            var face = p.paper ? HeroArt.Face(h) : null;
            if (face)
            {
                p.icon.gameObject.SetActive(true);
                Theme.SetSprite(p.icon, face);
                p.icon.color = Color.white;
            }
            else
            {
                p.hero.gameObject.SetActive(true);
                // bản 2: chân dung vừa trọn khung phía trên vạch số; bản 1: đứng giữa đáy khung
                if (p.heroBox) HeroArt.FitBody(p.hero, h, 0, p.heroBox.rect.size, 0.96f, 2f);
                else p.hero.Bind(h, Frame * 0.92f);
            }
            p.corner.gameObject.SetActive(true);
            Theme.SetSprite(p.corner, Icon(shards ? "shard" : "crown"));
            dest = RewardFly.To.Heroes;
            heroTile = true;
            return this;
        }

        // bản sao thẻ riêng: hình thẻ trên giấy màu độ hiếm, tướng chủ là huy hiệu tròn góc dưới trái (bản 1: chân dung nhỏ góc dưới trái)
        public RewardTile Card(CardDef cd, Sprite icon, HeroDef owner, int n, Rarity rarity)
        {
            Base(rarity, "×" + n, cd.name);
            p.icon.gameObject.SetActive(true);
            Theme.SetSprite(p.icon, icon != null ? icon : Sketch.InkDot);
            p.icon.color = Color.white;
            dest = RewardFly.To.Cards;
            if (owner == null) return this;
            if (p.ownerBadge && p.ownerMask)
            {
                p.ownerBadge.gameObject.SetActive(true);
                var face = HeroArt.Face(owner);
                if (p.ownerFace)
                {
                    p.ownerFace.gameObject.SetActive(face);
                    if (face) Theme.SetSprite(p.ownerFace, face);
                }
                p.owner.gameObject.SetActive(!face || !p.ownerFace);
                if (p.owner.gameObject.activeSelf) HeroArt.FitHead(p.owner, owner, 0, p.ownerMask.rect.size);
                // số dời phải cho khỏi đè huy hiệu
                var cr = p.count.rectTransform;
                cr.offsetMin = new Vector2(OwnerPad, cr.offsetMin.y);
                return this;
            }
            p.owner.gameObject.SetActive(true);
            p.owner.Bind(owner, Frame * 0.6f);
            return this;
        }

        // dòng tên dưới khung: màu khác hoặc ẩn (bản 2 mặc định chữ sáng viền mực)
        public RewardTile Caption(Color c, bool show = true)
        {
            p.caption.color = c;
            p.caption.gameObject.SetActive(show);
            return this;
        }

        // nhãn góc trên trái (tỉ lệ rơi, "Lần đầu", "MỚI!"); bản 2: nhãn bật thì cất viên độ hiếm (cùng chỗ trên mép trên, màu viền vẫn
        // cho biết độ hiếm)
        public RewardTile Tag(string text, Color fill)
        {
            bool on = !string.IsNullOrEmpty(text);
            p.tagBg.gameObject.SetActive(on);
            if (!on) return this;
            if (p.paper) p.band.gameObject.SetActive(false);
            p.tag.text = text; // viên nhãn tự co theo chữ (HorizontalLayoutGroup + ContentSizeFitter trong prefab)
            p.tag.color = fill.grayscale > 0.62f ? Theme.Text : Color.white;
            p.tagBg.color = fill;
            return this;
        }

        void Base(Rarity? rarity, string count, string caption)
        {
            var rc = rarity.HasValue ? Theme.Of(rarity.Value) : Theme.Paper3;
            if (p.paper)
            {
                // khung tô màu độ hiếm (Sử thi, Huyền thoại gạch sáp), giấy lót lùi vào: viền màu kẹp giữa hai nét mực như thẻ tướng
                var r = rarity ?? Rarity.Common;
                var fs = rarity.HasValue && Theme.RarityHatch(r) && Sketch.CardFrame ? Sketch.CardFrame : Sketch.PanelThin;
                if (fs) Theme.SetSprite(p.frame, fs);
                p.frame.color = rarity.HasValue ? rc : ItemRim;
                p.paper.color = rarity.HasValue ? Theme.RarityTint(r, 0.82f) : Theme.CardFill;
                float w = Theme.RarityInset(r, 0.7f, 5);
                var pr = p.paper.rectTransform;
                pr.offsetMin = new Vector2(w, w);
                pr.offsetMax = new Vector2(-w, -w);
                if (p.strip) p.strip.gameObject.SetActive(!string.IsNullOrEmpty(count));
                var cr = p.count.rectTransform;
                cr.offsetMin = new Vector2(8, cr.offsetMin.y);
                if (p.ownerBadge) p.ownerBadge.gameObject.SetActive(false);
                if (p.ownerFace) p.ownerFace.gameObject.SetActive(false);
            }
            else p.frame.color = rarity.HasValue ? Color.Lerp(Theme.CardFill, rc, 0.28f) : Theme.CardFill;
            p.band.gameObject.SetActive(rarity.HasValue);
            p.band.color = rc;
            if (rarity.HasValue) p.bandText.text = Elements.RarityName(rarity.Value).ToUpperInvariant();
            p.icon.gameObject.SetActive(false);
            p.hero.gameObject.SetActive(false);
            p.owner.gameObject.SetActive(false);
            p.corner.gameObject.SetActive(false);
            p.tagBg.gameObject.SetActive(false);
            p.count.gameObject.SetActive(!string.IsNullOrEmpty(count));
            p.count.text = count;
            p.caption.text = caption;
            dest = RewardFly.To.None;
            heroTile = false;
            name = "o_thuong_" + caption;
        }
    }
}

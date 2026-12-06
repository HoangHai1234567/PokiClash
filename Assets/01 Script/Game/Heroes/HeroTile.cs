// Một ô trong lưới Tướng (prefab Assets/04 Prefabs/Items/TheTuong): dải màu hệ, băng keo, sticker (bóng sẫm nếu chưa có), tên,
// nhãn hệ, huy hiệu hệ, độ hiếm, sao hoặc thanh mảnh, nhãn "TRONG ĐỘI" (thẻ tô vàng), chấm đỏ khi có thẻ nâng được hoặc tiến hóa được.
// Tướng đã có: lực chiến (icon kiếm + số gọn 57.6k) cạnh hàng sao bậc (Đồng, Bạc, Vàng, Kim Cương) ở đáy thẻ (menu "PokiClash/Prefab/Popup
// gọn (ô thưởng, đội hình, lực chiến)" thêm).
// Nút tròn icon vòng 5 chấm góc trên phải (menu "PokiClash/Prefab/Hộp thoại và màn/Tương khắc: hộp và icon ô tướng", 2026-11-27): chạm mở
// hộp Tương khắc của hệ tướng này (ElementWheelDialog), không mở chi tiết tướng. Từ 2026-12-02 prefab không còn nút này (người dùng: để ở
// khung đội màn Tướng, không để trong thẻ tướng; TeamLineup.wheel); trường wheel trống thì bỏ qua.
// Độ hiếm (người dùng dặn 2026-11-17, menu "PokiClash/Prefab/Hộp thoại và màn/Màn Tướng: độ hiếm, lọc và xếp" thêm): thẻ là khung ngoài tô màu độ hiếm,
// giấy lót "giay" lùi vào Theme.RarityInset px mang màu trạng thái (kem, vàng khi trong đội, xám khi chưa có); nhãn độ hiếm là viên màu
// chữ trắng; Sử thi, Huyền thoại khung gạch sáp; Huyền thoại khung dày nhất, vương miện thay băng keo. Prefab chưa chạy menu thì như cũ.
using System;
using System.Collections.Generic;
using System.Linq;
using PokiClash.Core;
using PokiClash.UI;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace PokiClash
{
    public sealed class HeroTile : MonoBehaviour
    {
        [Serializable]
        public struct Parts
        {
            public Image card, band, alert;
            public ClickCatcher click;
            public HeroPortrait portrait;
            public TextMeshProUGUI name, rarity, teamText, power;
            public UiElemTag elemTag;
            public BadgeIcon badge;
            public UiStars stars;
            public UiBar shards;
            public GameObject team;
            // độ hiếm (menu Màn Tướng: độ hiếm, lọc và xếp)
            public Image paper, rarityPill;
            public GameObject crown, tape;
        }

        [SerializeField] Parts p;
        [Tooltip("Nút Tương khắc (menu Tương khắc: hộp và icon ô tướng); trống thì thẻ như cũ")]
        [SerializeField] SketchButton wheel;
        // Khung thẻ nét mực DÀY ĐỀU (người dùng 2026-12-06: "line ngoài hơi mỏng, zoom to thì chỗ dày chỗ mỏng, cần đều hơn và dày đều
        // nhau"; menu "PokiClash/Prefab/Hộp thoại và màn/Màn Tướng: khung thẻ nét đều", Editor/HeroTileFrameMenu.cs): TheKhung (khung
        // ngoài, nét 10, bốn góc bo đều) thay sk_Panel / sk_CardFrame (nét ~6, góc phình 14–22 và gãy), TheGiay (giấy lót, nét 5 = đường
        // mực quanh ảnh thẻ) thay sk_Panel x1,3. Ảnh màu thường (vật liệu Plain, mực sẫm Theme.Ink), không phải sprite mã hoá kênh: mực Kit
        // hiện nâu xám nhạt nên nét trông mỏng. Vẽ bằng code: ArtGen/Heroes/the_tuong/ve_khung_the.py. Trống thì như cũ.
        [SerializeField] Sprite frameArt, paperArt;
        // độ lùi của giấy lót trừ dải màu độ hiếm khi dùng khung nét đều: lề 4 + nét 10 của khung − lề 2 của giấy (thay 7 của sk_Panel)
        const float FrameEdge = 12;

        public SketchButton Wheel => wheel;

        // Dùng khi nướng prefab (Editor).
        public void Setup(Parts parts) => p = parts;

        // Dùng khi nướng prefab (Editor): khung thẻ nét đều
        public void SetFrameArt(Sprite frame, Sprite paper)
        {
            frameArt = frame;
            paperArt = paper;
        }

        public void SetupWheel(SketchButton button) => wheel = button;

        // index: vị trí trong lưới (độ nghiêng của thẻ)
        public void Bind(HeroDef hero, SaveData s, GameData d, int index, Action onClick)
        {
            var hp = s.Hero(hero.id);
            bool owned = hp.owned;
            name = "o_" + hero.id;
            p.card.name = "the_" + hero.id;
            // đội thật: tướng đã có trong danh sách đội, chỉ tới số ô đã mở (như khung đội hình, hộp chuẩn bị trận)
            int order = s.team.Where(h => s.Hero(h)?.owned == true).Take(Progress.TeamSlots(s)).ToList().IndexOf(hero.id);
            bool inTeam = owned && order >= 0;
            var fill = inTeam ? Theme.Hex("#ffefb0") : owned ? Theme.CardFill : Theme.Hex("#efe6d2");
            PaintRarity(hero.rarity, owned, fill);
            p.card.rectTransform.localEulerAngles = new Vector3(0, 0, ((index * 37) % 5) - 2);
            p.click.OnClick = () =>
            {
                PokiClash.UI.UiMotion.Of(this).Punch(0.8f); // bộ UI Sa Bàn: chạm ô tướng thì nảy
                onClick?.Invoke();
            };
            var ec = Theme.Of(hero.elem);
            p.band.color = new Color(ec.r, ec.g, ec.b, 0.35f);
            p.portrait.Bind(hero, 224, !owned);
            CompactLayout(hero);
            BindGlow(hero.rarity, owned, owned && Progress.CanEvolve(s, d, hero.id));
            bool art = BindCardArt(hero, owned);
            p.portrait.gameObject.SetActive(!art);
            p.band.enabled = !art;
            p.name.text = hero.name;
            p.elemTag.Set(hero.elem);
            if (wheel) wheel.SetOnClick(() => ElementWheelDialog.Open(hero));

            int badge = Badges.Tier(s, hero.elem);
            p.badge.gameObject.SetActive(badge > 0);
            if (badge > 0)
            {
                p.badge.Bind(hero.elem, badge, 48);
                PlaceBadge();
            }

            p.stars.gameObject.SetActive(owned);
            if (owned)
            {
                p.stars.SetTiered(App.Data.Cfg, hero, hp.star); // bậc theo dạng của tướng (2026-11-19)
                if (flash) flash.Bind(p.stars.Images); // sau khi tô màu: lóe trên màu mới
            }
            p.shards.gameObject.SetActive(!owned);
            if (!owned) p.shards.Set(hp.shards, hero.shards, 0, Loc.F("{0}/{1} mảnh", hp.shards, hero.shards), true);

            if (p.power) p.power.transform.parent.gameObject.SetActive(false); // thẻ gọn: bỏ lực chiến (CompactLayout)

            p.alert.gameObject.SetActive(owned && Progress.HeroAlerts(s, d, hero.id) > 0);
            p.team.SetActive(inTeam);
            if (inTeam) p.teamText.text = Loc.F("TRONG ĐỘI {0}", order + 1);
        }

        // Ảnh thẻ riêng của dạng (người dùng 2026-11-30, lượt thử 5 tướng; HeroArt.Card, ArtGen/Heroes/the_tuong): tướng đã có mà dạng
        // hiện tại có ảnh thì ảnh phủ phần trên tờ giấy, từ mép trên xuống ngay trên nhãn hệ / độ hiếm (tên chữ viền nằm đè mép dưới ảnh),
        // thay chân dung và dải màu hệ. Ảnh 4:5, vùng gần vuông: cắt phủ kín, hụt phần thân dưới nhiều hơn phần đầu. RawImage cắt bằng
        // uvRect (thẻ nghiêng vài độ: RectMask2D chỉ cắt theo khung thẳng). Con cuối của tờ giấy: trên giấy và đường chỉ khâu, dưới tên,
        // nhãn, sao, băng TRONG ĐỘI. Chưa có tướng (bóng sẫm) hoặc dạng chưa có ảnh: như cũ.
        const float ArtPad = 7, ArtCropBottom = 0.65f; // lề trong giấy (ảnh phủ kín tờ giấy); phần cắt lấy ở dưới
        RawImage cardArt;

        // Thẻ gọn kiểu Clash of Critters (người dùng 2026-11-30, hai lượt): bỏ tên, nhãn độ hiếm (khung đã báo độ hiếm), lực chiến và dải
        // giấy dưới ảnh; ảnh phủ kín tờ giấy, 5 sao to vừa bề ngang thẻ đè lên đáy ảnh (sao trống sẫm cho rõ trên ảnh; tướng chưa có: thanh
        // mảnh cùng chỗ, cùng bề ngang). Icon hệ ở góc trên trái, trên băng TRONG ĐỘI: là nút Tương khắc cũ (góc trên phải) dời sang, đổi
        // hình thành icon hệ của tướng, chạm vẫn mở hộp Tương khắc; nhãn chữ hệ ẩn; huy hiệu hệ bên phải icon. Đặt lại bằng code trên
        // prefab cũ (các phần này là con của khung thẻ, không layout).
        // tâm hàng sao (điểm từ đáy thẻ); lề hai bên hàng sao; khung sao / khoảng cách sao (người dùng 2026-11-30 nhiều lần "to hơn", rồi
        // "line ngoài dày quá"): sao vẽ riêng nét mảnh (_sao, ArtGen/Heroes/the_tuong/ve_sao.py; hình sao ~96% khung) thay sk_Star (nét mực
        // ~9% ảnh, phóng to thì nét dày ~9 px), bỏ viền thêm; hình sao ~84 px (~27% bề ngang thẻ), chờm nhau, hai sao ngoài tràn nhẹ ra mép khung
        const float StarY = 44, StarPad = 6, StarScale = 1.55f;
        static Sprite cardStar;
        // tâm icon hệ (từ góc trên trái thẻ) và cỡ: 60 → 76 ngày 2026-12-02 (icon hệ là thứ người chơi nhìn để biết hệ, phải to, dễ hiểu)
        static readonly Vector2 IconAt = new Vector2(46, -48);
        const float IconSize = 76;
        const float IconFill = 0.74f; // hình icon / đĩa
        Image elemDisc, elemIcon;

        // đĩa giấy kem viền mực (Sketch.InkDot) + icon hệ (e_hoa, e_thuy... có nét mực và màu hệ riêng) ở góc trên trái: đĩa giấy cho icon
        // nổi trên ảnh thẻ (thỏi kim loại xám của hệ Kim chìm trên ảnh sẫm nếu đặt trần). Dựng lúc chạy, con của khung thẻ, ngay sau nhãn hệ
        // (cùng lớp vẽ: dưới băng TRONG ĐỘI, huy hiệu hệ)
        void ElemDisc(Elem e)
        {
            if (!elemDisc)
            {
                var go = new GameObject("icon_he", typeof(RectTransform), typeof(Image));
                go.transform.SetParent(p.elemTag.transform.parent, false);
                go.transform.SetSiblingIndex(p.elemTag.transform.GetSiblingIndex() + 1);
                elemDisc = go.GetComponent<Image>();
                elemDisc.raycastTarget = false;
                Theme.SetSprite(elemDisc, Sketch.InkDot);
                var ic = new GameObject("hinh", typeof(RectTransform), typeof(Image));
                ic.transform.SetParent(go.transform, false);
                elemIcon = ic.GetComponent<Image>();
                elemIcon.raycastTarget = false;
                elemIcon.preserveAspect = true;
            }
            elemDisc.gameObject.SetActive(true);
            elemDisc.color = Theme.CardFill;
            var rt = elemDisc.rectTransform;
            Place(rt, new Vector2(0, 1), IconAt);
            rt.sizeDelta = new Vector2(IconSize, IconSize);
            rt.localScale = Vector3.one;
            var irt = elemIcon.rectTransform;
            Place(irt, new Vector2(0.5f, 0.5f), Vector2.zero);
            irt.sizeDelta = new Vector2(IconSize * IconFill, IconSize * IconFill);
            if (App.Art) Theme.SetSprite(elemIcon, App.Art.Icon(ElemIcon(e)));
        }
        static readonly Color StarEmptyOnArt = new Color(0.17f, 0.13f, 0.2f, 0.88f);

        void CompactLayout(HeroDef hero)
        {
            p.name.gameObject.SetActive(false);
            if (p.rarityPill) p.rarityPill.gameObject.SetActive(false);
            else p.rarity.gameObject.SetActive(false);
            if (p.power) p.power.transform.parent.gameObject.SetActive(false);

            // bề ngang tờ giấy: lúc Bind thẻ vừa sinh, lưới chưa đặt cỡ (rect = 0) nên tính theo cỡ ô lưới màn Tướng (CardW, Heroes.prefab
            // cellSize) trừ phần giấy lùi vào theo độ hiếm (PaintRarity); trước đây đọc rect lúc chưa có cỡ: sao rơi về 22 px, gần như không thấy
            float inset = p.paper ? p.paper.rectTransform.offsetMin.x : 15;
            float paperW = CardW - 2 * inset;
            float rowW = paperW - 2 * StarPad;
            // sao to chờm nhau như thẻ Clash of Critters: tâm hai sao cách 1/5 hàng, khung sao StarScale lần khoảng đó; hàng sao đè lên
            // đáy ảnh, chờm ra mép khung
            float step = rowW / 5;
            p.stars.SetLayout(step * StarScale, step);
            p.stars.SetEmpty(StarEmptyOnArt);
            p.stars.SetBright(true);
            p.stars.Rect.localScale = Vector3.one; // prefab thu hàng sao 0,82
            Place(p.stars.Rect, new Vector2(0.5f, 0), new Vector2(0, StarY));
            // sao nét mảnh riêng của thẻ: ảnh thường, ruột trắng nhân màu bậc (Theme.SetSprite chọn vật liệu Plain)
            if (!cardStar) cardStar = Game.PokiArt.LoadSprite("HeroCards/_sao");
            foreach (var img in p.stars.Images)
            {
                if (!img) continue;
                if (cardStar && img.sprite != cardStar) Theme.SetSprite(img, cardStar);
                var ol = img.GetComponent<Outline>(); // viền thêm của bản trước (nếu còn trên thẻ dựng lại trong cùng phiên)
                if (ol) ol.enabled = false;
            }
            if (!flash) flash = p.stars.gameObject.AddComponent<StarFlash>();
            var bar = (RectTransform)p.shards.transform;
            Place(bar, new Vector2(0.5f, 0), new Vector2(0, StarY));
            bar.sizeDelta = new Vector2(rowW, Mathf.Max(bar.sizeDelta.y, 34));

            if (wheel)
            {
                Place(wheel.Rect, new Vector2(0, 1), IconAt);
                wheel.Rect.sizeDelta = new Vector2(IconSize, IconSize);
                var icon = wheel.transform.Find("icon") as RectTransform;
                if (icon)
                {
                    icon.sizeDelta = new Vector2(IconSize * 0.66f, IconSize * 0.66f);
                    var img = icon.GetComponent<Image>();
                    if (img && App.Art) Theme.SetSprite(img, App.Art.Icon(ElemIcon(hero.elem)));
                }
                p.elemTag.gameObject.SetActive(false);
                if (elemDisc) elemDisc.gameObject.SetActive(false);
            }
            else
            {
                // không có nút Tương khắc (prefab từ 2026-12-02 dời nút lên khung đội): icon hệ to trên đĩa giấy thay nhãn chữ "Metal"
                // (người dùng 2026-12-02: "phần hệ này nên để thành icon to cho người chơi nhìn dễ hiểu")
                p.elemTag.gameObject.SetActive(false);
                ElemDisc(hero.elem);
            }

            // băng TRONG ĐỘI ở góc trên phải (người dùng 2026-11-30), ngang hàng icon hệ
            var team = (RectTransform)p.team.transform;
            team.anchorMin = team.anchorMax = new Vector2(1, 1);
            team.pivot = new Vector2(1, 0.5f);
            team.anchoredPosition = new Vector2(-12, IconAt.y);
        }

        const float CardW = 308, CardH = 412; // ô lưới màn Tướng (Screens/Heroes.prefab cellSize 308 x 412) = cỡ thiết kế Items/TheTuong
        StarFlash flash;

        // Quầng sáng nhẹ màu khung cho thẻ Hiếm (khung xanh biển) trở lên (người dùng 2026-11-30: "shader sáng nhẹ màu của thẻ từ thẻ xanh
        // nước biển đổ lên"): PokiClash/UIEdgeGlow (Resources/UIEdgeGlow, viền sáng bám mép như nút x2 màn quà), trộn THƯỜNG (_DstBlend =
        // OneMinusSrcAlpha: nền màn Tướng là giấy sáng, cộng sáng gần như không thấy); màu = màu khung độ hiếm (màu Image). Càng hiếm càng
        // rộng, đậm; Sử thi, Huyền thoại có vệt sáng chạy quanh viền. Image không ảnh đặt NGAY TRƯỚC khung thẻ trong thứ tự vẽ (khung che
        // phần trong), cùng neo kéo giãn và góc nghiêng với thẻ, tràn ra mỗi bên Width px. Tướng chưa có: không quầng.
        static readonly Dictionary<Rarity, Material> glowMats = new Dictionary<Rarity, Material>();
        Image glow;

        static (float width, float alpha, float sweep) GlowOf(Rarity r) => r switch
        {
            Rarity.Legend => (38, 0.85f, 0.55f),
            Rarity.Epic => (30, 0.7f, 0.4f),
            _ => (22, 0.55f, 0f), // Hiếm
        };

        static Material GlowMat(Rarity r)
        {
            if (glowMats.TryGetValue(r, out var m) && m) return m;
            var src = Resources.Load<Material>("UIEdgeGlow");
            if (!src) return null;
            var g = GlowOf(r);
            m = new Material(src) { name = "quang_the_" + r };
            m.SetVector("_Box", new Vector4(CardW / 2 - 6, CardH / 2 - 6, 0, 0)); // mép vẽ của khung lùi vào ~6 px
            m.SetVector("_Size", new Vector4(CardW + 2 * g.width, CardH + 2 * g.width, 0, 0));
            m.SetFloat("_Radius", 20);
            m.SetFloat("_Width", g.width);
            m.SetFloat("_Under", 8);
            m.SetFloat("_Power", 1.8f);
            m.SetFloat("_Sweep", g.sweep);
            m.SetFloat("_SweepLen", 140);
            m.SetFloat("_Speed", 0.18f);
            m.SetColor("_Color", Color.white);
            m.SetFloat("_SrcBlend", (float)UnityEngine.Rendering.BlendMode.SrcAlpha);
            m.SetFloat("_DstBlend", (float)UnityEngine.Rendering.BlendMode.OneMinusSrcAlpha);
            glowMats[r] = m;
            return m;
        }

        // tiến hóa được (hướng A, người dùng 2026-12-03, học Clash of Critters "khung thẻ phát sáng khi thử thách tiến hóa mở"): quầng
        // xanh lá, dùng chung material quầng Huyền thoại (rộng nhất, có vệt sáng chạy) để khỏi sinh material mới; đè quầng độ hiếm
        static readonly Color EvoGlow = Theme.Hex("#7be05a");

        void BindGlow(Rarity r, bool owned, bool evolve = false)
        {
            if (evolve) r = Rarity.Legend;
            var mat = owned && (evolve || r >= Rarity.Rare) ? GlowMat(r) : null;
            if (!mat)
            {
                if (glow) glow.gameObject.SetActive(false);
                return;
            }
            var card = p.card.rectTransform;
            if (!glow)
            {
                var go = new GameObject("quang_hiem", typeof(RectTransform), typeof(Image));
                go.transform.SetParent(card.parent, false);
                glow = go.GetComponent<Image>();
                glow.raycastTarget = false;
                glow.sprite = null;
            }
            glow.gameObject.SetActive(true);
            glow.material = mat;
            var c = evolve ? EvoGlow : Theme.Of(r);
            glow.color = new Color(c.r, c.g, c.b, evolve ? 0.95f : GlowOf(r).alpha);
            var rt = glow.rectTransform;
            float w = GlowOf(r).width;
            rt.anchorMin = card.anchorMin;
            rt.anchorMax = card.anchorMax;
            rt.pivot = card.pivot;
            rt.anchoredPosition = card.anchoredPosition;
            rt.sizeDelta = card.sizeDelta + 2 * w * Vector2.one;
            rt.localEulerAngles = card.localEulerAngles;
            rt.localScale = Vector3.one;
            int ci = card.GetSiblingIndex(); // ngay trước khung thẻ
            if (rt.GetSiblingIndex() != ci - 1) rt.SetSiblingIndex(ci);
        }

        static string ElemIcon(Elem e) => e == Elem.Hoa ? "e_hoa" : e == Elem.Thuy ? "e_thuy" : e == Elem.Moc ? "e_moc" : e == Elem.Kim ? "e_kim" : "e_tho";

        // huy hiệu hệ bên phải icon hệ (gọi sau badge.Bind: Bind đặt lại cỡ huy hiệu)
        void PlaceBadge()
        {
            var badge = (RectTransform)p.badge.transform;
            Place(badge, new Vector2(0, 1), IconAt + new Vector2(IconSize / 2 + 6 + badge.rect.width / 2, 0));
        }

        static void Place(RectTransform rt, Vector2 anchor, Vector2 pos)
        {
            rt.anchorMin = rt.anchorMax = anchor;
            rt.pivot = new Vector2(0.5f, 0.5f);
            rt.anchoredPosition = pos;
        }

        bool BindCardArt(HeroDef hero, bool owned)
        {
            var sp = owned && p.paper ? HeroArt.Card(hero) : null;
            if (!sp)
            {
                if (cardArt) cardArt.gameObject.SetActive(false);
                return false;
            }
            if (!cardArt)
            {
                var go = new GameObject("anh_the", typeof(RectTransform), typeof(RawImage), typeof(Outline));
                go.transform.SetParent(p.paper.transform, false);
                cardArt = go.GetComponent<RawImage>();
                cardArt.raycastTarget = false; // chạm vẫn tới ClickCatcher của thẻ
                var ol = go.GetComponent<Outline>(); // viền mực mảnh quanh ảnh
                ol.effectColor = Theme.Hex("#3a2a1e");
                ol.effectDistance = new Vector2(2.5f, -2.5f);
            }
            cardArt.gameObject.SetActive(true);
            cardArt.transform.SetAsLastSibling();
            var rt = cardArt.rectTransform;
            rt.anchorMin = Vector2.zero;
            rt.anchorMax = Vector2.one;
            rt.offsetMin = new Vector2(ArtPad, ArtPad); // phủ kín tờ giấy (sao đè lên đáy ảnh)
            rt.offsetMax = new Vector2(-ArtPad, -ArtPad);
            var tex = sp.texture;
            var r = sp.textureRect;
            var uv = new Rect(r.x / tex.width, r.y / tex.height, r.width / tex.width, r.height / tex.height);
            var box = rt.rect.size;
            if (box.x > 1 && box.y > 1)
            {
                float want = box.x / box.y, have = r.width / r.height;
                if (have > want)
                {
                    float k = want / have;
                    uv.x += uv.width * (1 - k) / 2;
                    uv.width *= k;
                }
                else
                {
                    float k = have / want;
                    uv.y += uv.height * (1 - k) * ArtCropBottom; // uv gốc dưới trái: cắt thân dưới nhiều hơn đầu
                    uv.height *= k;
                }
            }
            cardArt.texture = tex;
            cardArt.uvRect = uv;
            cardArt.color = Color.white;
            return true;
        }

        // khung, nhãn, vương miện theo độ hiếm; fill: màu giấy theo trạng thái (kem, vàng trong đội, xám chưa có)
        void PaintRarity(Rarity r, bool owned, Color fill)
        {
            var rc = owned ? Theme.Of(r) : Theme.RarityMuted(r);
            if (p.paper)
            {
                p.card.color = rc;
                var frame = frameArt ? frameArt : Theme.RarityHatch(r) ? Sketch.CardFrame : Sketch.Panel;
                if (frame) Theme.SetSprite(p.card, frame);
                if (paperArt && p.paper.sprite != paperArt)
                {
                    Theme.SetSprite(p.paper, paperArt);
                    p.paper.pixelsPerUnitMultiplier = 1; // sprite 2 px / đơn vị (PPU 200) đã đúng cỡ góc, nét
                }
                p.paper.color = fill;
                float w = Theme.RarityInset(r, 1, frameArt ? FrameEdge : 7);
                var pr = p.paper.rectTransform;
                pr.offsetMin = new Vector2(w, w);
                pr.offsetMax = new Vector2(-w, -w);
            }
            else p.card.color = fill;

            if (p.rarityPill)
            {
                p.rarityPill.color = rc;
                p.rarity.text = Theme.RarityLabel(r);
                p.rarity.color = Color.white;
            }
            else
            {
                p.rarity.text = Elements.RarityName(r);
                p.rarity.color = Theme.RarityInk(r);
            }

            bool legend = r == Rarity.Legend;
            if (p.crown) p.crown.SetActive(legend);
            if (p.tape) p.tape.SetActive(!legend || !p.crown);
        }
    }
}

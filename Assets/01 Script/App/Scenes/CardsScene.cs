// Sổ thẻ (chép cardsScreen của Web/src/view/screens/cards.ts): khung "Cách xếp thẻ", thẻ chung (75 thẻ từ 2026-11-17) theo độ hiếm rồi
// cấp mở, cuộn dọc. Chạm thẻ xem chi tiết. Prefab màn hình Assets/04 Prefabs/Screens/Cards, hộp chi tiết Dialogs/ChiTietThe.
// Bản kệ trưng bày (người dùng 2026-11-30: "màu sắc như trong shop ... nền tối", "hiện luôn shader thẻ như trong combat", rồi "thiết kế
// kiểu này chưa đủ ấn tượng" → chọn "Kệ theo độ hiếm" + "Ánh kim Sử thi + HT"; menu "PokiClash/Prefab/Hộp thoại và màn/Sổ thẻ: nền tối,
// viền độ hiếm", Editor/CardsDarkMenu.cs):
// - mỗi độ hiếm một kệ (Items/KeThe, CardShelf), Thường trên cùng, Huyền thoại cuối (càng xuống càng sang): nền mục màu độ hiếm trầm,
//   băng tên + số đã mở, các hàng 3 thẻ đứng trên tấm kệ riêng của bậc (ke_<bậc>: ván gỗ, cành lá, pha lê, nhung tím, bệ vàng), thẻ hơi
//   xoè lệch góc như bày tay;
// - thẻ chưa mở úp mặt (Items/LungThe, CardBack): lưng lung_<bậc> mang màu và dấu độ hiếm, viên "Mở ở cấp n"; chạm thì lắc + toast cấp
//   mở, không mở chi tiết (2026-11-30: thẻ khoá không lộ thông số);
// - thẻ Hiếm trở lên có viền lửa độ hiếm như lúc lật thẻ trong trận (Items/VienHiemThe, material the_aura_<độ hiếm>, shader
//   PokiClash/UICardAura) ở lớp vien_hiem của kệ, sau mọi thẻ và tấm kệ; viền bám theo thẻ (nhún khi chạm). Thẻ úp viền mờ (AuraLocked);
// - thẻ Sử thi, Huyền thoại đã mở có lớp ánh kim trên ô tranh (Items/AnhKimThe, material anh_kim_<độ hiếm>, shader PokiClash/UICardFoil).
// Prefab chưa dựng kệ (thiếu shelfRoot) thì về lưới cũ (luoi).
// Đọc thẻ qua App.Data (GameData): bản build xoá trắng asset CardDb, dữ liệu thật chỉ có sau SecureDb.Open.
using System.Collections.Generic;
using System.Linq;
using PokiClash.Core;
using PokiClash.UI;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace PokiClash
{
    public sealed class CardsScene : SceneRoot
    {
        const float AuraLocked = 0.28f; // độ hiện viền của thẻ úp (2026-11-30 tối thêm: 0,4 → 0,28)
        const int PerRow = 3;

        public override string Title => Loc.T("Sổ thẻ");

        [SerializeField] RectTransform grid;
        [SerializeField] LayoutElement gridLayout;
        [SerializeField] TextMeshProUGUI[] legend; // 5 độ hiếm, Thường → Huyền thoại (lưới cũ)
        [SerializeField] CardDetailDialog detailPrefab;
        [Header("Viền độ hiếm (như trận)")]
        [SerializeField] RectTransform auraLayer; // lưới cũ: vien_hiem con đầu của lưới
        [SerializeField] Image auraPrefab; // Items/VienHiemThe
        [SerializeField] Material[] auraMats = new Material[3]; // the_aura_Rare / _Epic / _Legend
        [Header("Kệ theo độ hiếm")]
        [SerializeField] RectTransform shelfRoot; // ke: con của noi_dung, xếp dọc các kệ
        [SerializeField] CardShelf shelfPrefab; // Items/KeThe
        [SerializeField] RectTransform rowPrefab; // Items/HangKe
        [SerializeField] CardBack backPrefab; // Items/LungThe
        [SerializeField] Sprite[] backs = new Sprite[5]; // lung_<bậc>, Thường → Huyền thoại
        [SerializeField] Sprite[] planks = new Sprite[5]; // ke_<bậc>
        [SerializeField] Image foilPrefab; // Items/AnhKimThe
        [SerializeField] Material[] foilMats = new Material[2]; // anh_kim_Epic / _Legend

        // viền đang hiện, thẻ nó bám theo, lớp chứa viền
        readonly List<(RectTransform aura, RectTransform card, RectTransform layer)> auras = new List<(RectTransform, RectTransform, RectTransform)>();

        // Dùng khi nướng prefab (Editor).
        public void Setup(RectTransform gridRt, TextMeshProUGUI[] legendTexts, CardDetailDialog detail)
        {
            grid = gridRt;
            gridLayout = grid.GetComponent<LayoutElement>();
            legend = legendTexts;
            detailPrefab = detail;
        }

        // Dùng khi nướng prefab (Editor, CardsDarkMenu).
        public void SetupAura(RectTransform layer, Image prefab, Material[] mats)
        {
            auraLayer = layer;
            auraPrefab = prefab;
            auraMats = mats;
        }

        // Dùng khi nướng prefab (Editor, CardsDarkMenu).
        public void SetupShelves(RectTransform root, CardShelf shelf, RectTransform row, CardBack back, Sprite[] backSprites, Sprite[] plankSprites,
            Image foil, Material[] foilMaterials)
        {
            shelfRoot = root;
            shelfPrefab = shelf;
            rowPrefab = row;
            backPrefab = back;
            backs = backSprites;
            planks = plankSprites;
            foilPrefab = foil;
            foilMats = foilMaterials;
        }

        public RectTransform Grid => grid;

        public override void Enter(object args)
        {
            var save = App.Save.Data;
            auras.Clear();
            if (shelfRoot && shelfPrefab && rowPrefab) BuildShelves();
            else BuildGrid();
            // hướng dẫn sau trận 2 (C18–C19, 2026-11-24): vào Sổ thẻ là xong bước ép chạm; để người chơi xem một lúc rồi gợi ý về sảnh
            if (!Tutorial.CoreDone(save) && !Tutorial.Done(save, Tutorial.CardsGo))
            {
                Tutorial.Mark(save, Tutorial.CardsGo);
                App.Save.Save();
            }
            if (!Tutorial.CoreDone(save) && !Tutorial.Done(save, Tutorial.CardsBack)) StartCoroutine(TutorBack());
        }

        void Open(CardDef card) => App.Modals.Open(detailPrefab).Show(card);

        // thẻ chưa mở: chỉ báo cấp mở, không lộ tên / mô tả
        static void LockedTap(CardDef card) => App.Toasts?.Show(Loc.F("Mở ở cấp {0}", card.unlock));

        // ---------- kệ theo độ hiếm ----------

        void BuildShelves()
        {
            var d = App.Data;
            var save = App.Save.Data;
            for (int i = shelfRoot.childCount - 1; i >= 0; i--) Destroy(shelfRoot.GetChild(i).gameObject);
            for (int r = (int)Rarity.Common; r <= (int)Rarity.Legend; r++)
            {
                var rar = (Rarity)r;
                // cấp mở rồi thứ tự dữ liệu (OrderBy giữ thứ tự khi bằng nhau)
                var cards = d.Pool.Where(c => c.rarity == rar).OrderBy(c => c.unlock).ToList();
                if (cards.Count == 0) continue;
                int open = cards.Count(c => c.unlock <= save.level);
                int rowCount = (cards.Count + PerRow - 1) / PerRow;
                var shelf = Ui.Spawn(shelfPrefab, shelfRoot);
                shelf.name = "ke_" + rar;
                shelf.Bind(rar, LegendText(d, rar), open, cards.Count, rowCount);
                var plank = planks != null && r < planks.Length ? planks[r] : null;
                RectTransform slots = null;
                for (int i = 0; i < cards.Count; i++)
                {
                    if (i % PerRow == 0) slots = shelf.AddRow(rowPrefab, plank);
                    var card = cards[i];
                    RectTransform rt;
                    bool locked = card.unlock > save.level;
                    if (locked && backPrefab)
                    {
                        var b = Ui.Spawn(backPrefab, slots);
                        b.name = "lung_" + card.id;
                        b.Bind(backs != null && r < backs.Length ? backs[r] : null, Loc.F("Mở ở cấp {0}", card.unlock), () => LockedTap(card));
                        rt = (RectTransform)b.transform;
                    }
                    else
                    {
                        string lockText = locked ? Loc.F("Mở ở cấp {0}", card.unlock) : null;
                        System.Action tap = locked ? () => LockedTap(card) : () => Open(card);
                        var ui = UiCard.Create(slots, card, 1, false, App.Art.Icon(card.icon), lockText, tap);
                        rt = (RectTransform)ui.transform;
                        if (!locked) AddFoil(ui, rar);
                    }
                    // xoè lệch góc như bày tay (cố định theo mã thẻ, UiMotion giữ góc gốc khi nhún)
                    rt.localEulerAngles = new Vector3(0, 0, Tilt(card.id, i % PerRow));
                    AddAura(rt, rar, locked, shelf.AuraLayer);
                }
            }
            // xếp chỗ ngay (không đợi lượt dựng bố cục cuối khung) để viền đứng đúng chỗ từ khung đầu
            LayoutRebuilder.ForceRebuildLayoutImmediate((RectTransform)shelfRoot.parent);
            FollowAuras();
        }

        // góc lệch nhỏ: thẻ giữa gần thẳng, hai bên ngả ra, thêm chút lệch theo mã thẻ
        static float Tilt(string id, int col)
        {
            int h = 17;
            foreach (char ch in id) h = h * 31 + ch;
            float j = ((h & 0xff) / 255f - 0.5f) * 1.2f;
            return (col == 0 ? 1.3f : col == 2 ? -1.3f : 0) + j;
        }

        // ánh kim trên ô tranh của thẻ Sử thi / Huyền thoại: cùng ảnh với ô tranh (lấy A làm mặt nạ), phủ kín ô
        void AddFoil(UiCard ui, Rarity r)
        {
            int k = (int)r - (int)Rarity.Epic;
            var art = ui.ArtImage;
            if (!foilPrefab || foilMats == null || k < 0 || k >= foilMats.Length || !foilMats[k] || !art || !art.sprite) return;
            var img = Ui.Spawn(foilPrefab, art.transform);
            img.name = "anh_kim";
            img.raycastTarget = false;
            img.sprite = art.sprite;
            img.type = art.type;
            img.preserveAspect = art.preserveAspect;
            img.material = foilMats[k];
            img.color = Color.white;
            var rt = img.rectTransform;
            rt.anchorMin = Vector2.zero;
            rt.anchorMax = Vector2.one;
            rt.pivot = new Vector2(0.5f, 0.5f);
            rt.offsetMin = rt.offsetMax = Vector2.zero;
            rt.localScale = Vector3.one;
            rt.localRotation = Quaternion.identity;
        }

        // ---------- lưới cũ (prefab chưa dựng kệ) ----------

        void BuildGrid()
        {
            var d = App.Data;
            var save = App.Save.Data;
            for (int r = 0; r < legend.Length; r++)
                legend[r].text = LegendText(d, (Rarity)r);
            int rows = (d.Pool.Count + 2) / 3;
            gridLayout.preferredHeight = rows * (UiCard.NormalSize.y + 40);
            for (int i = grid.childCount - 1; i >= 0; i--)
                if (grid.GetChild(i) != auraLayer)
                    Destroy(grid.GetChild(i).gameObject);
            if (auraLayer)
                for (int i = auraLayer.childCount - 1; i >= 0; i--)
                    Destroy(auraLayer.GetChild(i).gameObject);
            foreach (var c in d.Pool.OrderBy(x => x.rarity).ThenBy(x => x.unlock))
            {
                var card = c;
                string locked = c.unlock > save.level ? Loc.F("Mở ở cấp {0}", c.unlock) : null;
                System.Action tap = locked != null ? () => LockedTap(card) : () => Open(card);
                var ui = UiCard.Create(grid, c, 1, false, App.Art.Icon(c.icon), locked, tap);
                AddAura((RectTransform)ui.transform, c.rarity, locked != null, auraLayer);
            }
            if (auras.Count > 0)
            {
                LayoutRebuilder.ForceRebuildLayoutImmediate(grid);
                FollowAuras();
            }
        }

        // ---------- viền lửa độ hiếm ----------

        // viền của thẻ Hiếm trở lên (như DraftDeck.TakeAura): khung DraftDeck.AuraSize, màu đỉnh là dữ liệu cho shader
        // (r = pha bung, 0 là không bung; a = độ hiện)
        void AddAura(RectTransform card, Rarity r, bool locked, RectTransform layer)
        {
            int k = (int)r - (int)Rarity.Rare;
            if (!layer || !auraPrefab || auraMats == null || k < 0 || k >= auraMats.Length || !auraMats[k]) return;
            var img = Ui.Spawn(auraPrefab, layer);
            img.name = "vien_" + card.name;
            img.raycastTarget = false;
            img.material = auraMats[k];
            img.color = new Color(0, 0, 0, locked ? AuraLocked : 1);
            var rt = img.rectTransform;
            rt.anchorMin = rt.anchorMax = rt.pivot = new Vector2(0.5f, 0.5f);
            rt.sizeDelta = DraftDeck.AuraSize;
            auras.Add((rt, card, layer));
        }

        void LateUpdate() => FollowAuras();

        // viền bám tâm, góc, cỡ thẻ (thẻ nhún khi chạm); chỉ ghi khi lệch để canvas không dựng lại mỗi khung
        void FollowAuras()
        {
            foreach (var (aura, card, layer) in auras)
            {
                if (!aura || !card || !layer) continue;
                var lp = (Vector2)layer.InverseTransformPoint(card.TransformPoint(card.rect.center));
                if (((Vector2)aura.localPosition - lp).sqrMagnitude > 1e-4f) aura.localPosition = lp;
                var ls = card.lossyScale;
                var ps = layer.lossyScale;
                var sc = new Vector3(ls.x / Mathf.Max(1e-5f, ps.x), ls.y / Mathf.Max(1e-5f, ps.y), 1);
                if ((aura.localScale - sc).sqrMagnitude > 1e-8f) aura.localScale = sc;
                if (Quaternion.Angle(aura.rotation, card.rotation) > 0.05f) aura.rotation = card.rotation;
            }
        }

        System.Collections.IEnumerator TutorBack()
        {
            yield return new WaitForSecondsRealtime(2.5f);
            while (App.Modals.Count > 0 || !Guide.Idle) yield return null; // đang xem chi tiết một thẻ
            Guide.Hint(Tutorial.CardsBack, "bar.back", Loc.T("Xem xong thì về sảnh."), 8);
        }

        public static string LegendText(GameData d, Rarity r) => Loc.F("{0} · nặng {1}", Elements.RarityName(r), d.Cfg.PoolWeight(r));
    }
}

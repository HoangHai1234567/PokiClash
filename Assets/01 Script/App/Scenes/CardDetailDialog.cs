// Hộp chi tiết thẻ (Sổ thẻ, thẻ riêng trong hộp chi tiết tướng): thẻ lớn ở cấp lv, câu dẫn, cấp mở, ghi chú (thẻ chung không lên cấp,
// ra lại được trong lượt hay không; thẻ riêng ghi cấp và cách lên cấp), kèm luật chi tiết của cơ chế mới (CardText.Note, 2026-11-17).
// Prefab Assets/04 Prefabs/Dialogs/ChiTietThe.
// Thẻ to (người dùng 2026-12-02: "khi click vào thẻ bài trong cardbook phóng to ra chút nữa cho người chơi dễ nhìn rõ thông tin"; trước thẻ
// kit 320 × 464 chỉ chiếm khoảng 1/3 tờ, chữ mô tả nhỏ): phóng thẻ ×CardScale, ô giữ chỗ cao theo, tờ giấy rộng ra, chữ dưới thẻ to thêm.
// Đặt lúc Awake nên prefab (dựng một lần, không còn menu dựng) không phải sửa; số trên prefab lớn hơn thì giữ số prefab.
using PokiClash.Core;
using TMPro;
using UnityEngine;
using UnityEngine.UI;
using PokiClash.UI;

namespace PokiClash
{
    public sealed class CardDetailDialog : Dialog
    {
        // thẻ 320 × 464 → 480 × 696; ô giữ chỗ 480 → 720 (thẻ + 24 chừa viền lửa); tờ 760 → 880 (vẫn chừa lề 100 mỗi bên trên khung 1080,
        // nút đóng nhô 26); chữ câu dẫn 34 → 38, cấp mở 32 → 34, ghi chú 28 → 32
        const float CardScale = 1.5f, HolderPad = 24, SheetW = 880, FlavorSize = 38, UnlockSize = 34, NoteSize = 32;

        [SerializeField] UiCard card;
        [SerializeField] TextMeshProUGUI flavor, unlock, note;

        void Awake() => Enlarge();

        void Enlarge()
        {
            if (card)
            {
                var rt = (RectTransform)card.transform;
                rt.localScale = new Vector3(CardScale, CardScale, 1);
                var holder = rt.parent ? rt.parent.GetComponent<LayoutElement>() : null;
                // chừa cả nhãn giá đeo mép dưới thẻ (UiCard.CostTagOut, thẻ đứng giữa ô nên chừa hai phía)
                if (holder) holder.preferredHeight = Mathf.Max(holder.preferredHeight, (UiCard.NormalSize.y + 2 * UiCard.CostTagOut) * CardScale + HolderPad);
            }
            var view = GetComponent<ModalSheet>();
            var sheet = view ? view.Sheet : null;
            if (sheet) sheet.sizeDelta = new Vector2(Mathf.Max(sheet.sizeDelta.x, SheetW), sheet.sizeDelta.y);
            Grow(flavor, FlavorSize);
            Grow(unlock, UnlockSize);
            Grow(note, NoteSize);
        }

        static void Grow(TextMeshProUGUI t, float size)
        {
            if (t && t.fontSize < size) t.fontSize = size;
        }

        // Dùng khi nướng prefab (Editor).
        public void Setup(UiCard bigCard, TextMeshProUGUI flavorText, TextMeshProUGUI unlockText)
        {
            card = bigCard;
            flavor = flavorText;
            unlock = unlockText;
        }

        public void Show(CardDef c, int lv = 1)
        {
            card.Bind(c, lv, App.Art.Icon(c.icon));
            flavor.gameObject.SetActive(!string.IsNullOrEmpty(c.flavor));
            flavor.text = $"<i>{c.flavor}</i>";
            bool locked = c.unlock > App.Save.Data.level;
            unlock.gameObject.SetActive(locked);
            unlock.text = Loc.F("Vào bộ rút khi người chơi lên cấp {0}.", c.unlock);
            if (note)
            {
                note.text = c.kind == CardKind.Pool
                    ? c.repeat ? Loc.T("Thẻ chung không lên cấp, ra lại được trong lượt.") : Loc.T("Thẻ chung không lên cấp, mỗi lượt chọn một lần.")
                    : Loc.F("Thẻ riêng của tướng, cấp {0}/{1}: đủ bản sao thì lên cấp ở hộp chi tiết tướng.", lv, App.Data.Cfg.cardMax);
                // luật của cơ chế mới (độc, phản đòn, combo, kết liễu, cường hóa, cộng hưởng; 2026-11-17)
                string rule = CardText.Note(c);
                if (rule.Length > 0) note.text += $"\n<size=85%>{rule}</size>";
            }
        }
    }
}

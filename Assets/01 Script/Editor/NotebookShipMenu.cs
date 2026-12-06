// Thêm dòng "Bỏ qua đi tàu" (2026-11-29) vào prefab Screens/Notebook, cuối thẻ "Chơi" (dưới "Gợi ý trong trận"): nhân bản dòng "Giảm nhấp
// nháy" (không có thì "Rung") đã có công tắc sakuga, icon đầu dòng, chữ co; công tắc trong dòng dựng lại từ đúng prefab kit với cùng các
// chỉnh sửa (giữ liên kết kit), bỏ nút Bật/Tắt cũ đang ẩn; thêm gạch chì ngăn dòng; gán NotebookScene.p.shipT. Đã có thì không làm gì.
// Bật thì sảnh / Nhà / đảo Casino chuyển bằng mây khép thường thay chuyến tàu qua mây (settings.skipShip, ShipVoyage.Takes).
// Icon Assets/03 Art/Icons/CaiDat/icon_cd_tau.png (Magnific, ArtGen/Sakuga/cat_icon_tau.py). Chạy lại menu Sakuga Sổ tay vẫn giữ thứ tự
// (SakugaKitMenu.Groups có ("p.shipT", "tau")).
using PokiClash.UI;
using TMPro;
using UnityEditor;
using UnityEngine;
using UnityEngine.UI;

namespace PokiClash.EditorTools
{
    public static class NotebookShipMenu
    {
        const string NotebookPath = "Assets/04 Prefabs/Screens/Notebook.prefab";
        const string IconPath = "Assets/03 Art/Icons/CaiDat/icon_cd_tau.png";
        public const string RowName = "hang_BoQuaDiTau", Label = "Bỏ qua đi tàu";

        [MenuItem("PokiClash/Prefab/Hộp thoại và màn/Sổ tay: thêm dòng Bỏ qua đi tàu", priority = 63)]
        public static void Add()
        {
            var contents = PrefabUtility.LoadPrefabContents(NotebookPath);
            try
            {
                var scene = contents.GetComponentInChildren<NotebookScene>(true);
                var so = new SerializedObject(scene);
                var ship = so.FindProperty("p.shipT");
                if (ship.objectReferenceValue)
                {
                    Debug.Log("[Sổ tay] Đã có dòng Bỏ qua đi tàu");
                    return;
                }
                var src = (SakugaToggle)so.FindProperty("p.flashT").objectReferenceValue ?? (SakugaToggle)so.FindProperty("p.hapticsT").objectReferenceValue;
                if (!src)
                {
                    Debug.LogError("[Sổ tay] Không thấy công tắc sakuga Giảm nhấp nháy / Rung để nhân bản (chạy menu Sakuga ... + Sổ tay trước).");
                    return;
                }
                var row = src.transform.parent;
                var card = row.parent;
                // chèn sau dòng "Gợi ý trong trận" nếu cùng thẻ, không thì ngay sau dòng nguồn
                var hints = so.FindProperty("p.hintsT").objectReferenceValue as Component;
                var after = hints && hints.transform.parent.parent == card ? hints.transform.parent : row;
                var toggle = CloneRow(row, after, RowName, Label, IconPath);
                ship.objectReferenceValue = toggle;
                so.ApplyModifiedPropertiesWithoutUndo();
                PrefabUtility.SaveAsPrefabAsset(contents, NotebookPath);
                Debug.Log($"[Sổ tay] Thêm dòng Bỏ qua đi tàu dưới dòng {after.name} (thẻ {card.name})");
            }
            finally
            {
                PrefabUtility.UnloadPrefabContents(contents);
            }
        }

        // nhân bản một dòng có công tắc sakuga (row) vào cùng thẻ, đặt ngay sau dòng after, kèm gạch chì ngăn dòng; đổi chữ, icon; trả công
        // tắc của dòng mới (tên "cong_tac"). Dùng chung cho dòng Bỏ qua đi tàu và dòng Viền ô nét thẳng (FrameSkinMenu, 2026-12-06).
        public static SakugaToggle CloneRow(Transform row, Transform after, string rowName, string label, string iconPath)
        {
            var card = row.parent;
            var copy = Object.Instantiate(row.gameObject, card, false);
            copy.name = rowName;
            // con là prefab kit: thay bản sao (đã mất liên kết) bằng bản dựng từ prefab nguồn với cùng chỉnh sửa; nút Bật/Tắt cũ (ẩn) bỏ hẳn
            for (int i = row.childCount - 1; i >= 0; i--)
            {
                var orig = row.GetChild(i).gameObject;
                var cloned = copy.transform.GetChild(i).gameObject;
                if (orig.GetComponentInChildren<SketchButton>(true))
                {
                    Object.DestroyImmediate(cloned);
                    continue;
                }
                if (!PrefabUtility.IsAnyPrefabInstanceRoot(orig)) continue;
                var source = PrefabUtility.GetCorrespondingObjectFromSource(orig);
                var fresh = (GameObject)PrefabUtility.InstantiatePrefab(source, copy.transform);
                PrefabUtility.SetPropertyModifications(fresh, PrefabUtility.GetPropertyModifications(orig));
                fresh.transform.SetSiblingIndex(i);
                fresh.name = cloned.name;
                Object.DestroyImmediate(cloned);
            }

            // gạch chì ngăn dòng: nhân bản một gạch có sẵn của thẻ (thẻ chưa xếp thì không có, menu Sakuga sẽ vẽ)
            int at = after.GetSiblingIndex() + 1;
            Transform sep = null;
            foreach (Transform c in card)
                if (c.name.StartsWith("gach_"))
                {
                    sep = c;
                    break;
                }
            if (sep)
            {
                int n = 0;
                foreach (Transform c in card)
                    if (c.name.StartsWith("gach_"))
                        n++;
                var line = Object.Instantiate(sep.gameObject, card, false);
                line.name = "gach_" + n;
                line.transform.SetSiblingIndex(at++);
            }
            copy.transform.SetSiblingIndex(at);
            var tape = card.Find("bang_keo");
            if (tape) tape.SetAsLastSibling();

            foreach (var t in copy.GetComponentsInChildren<TextMeshProUGUI>(true))
                if (!t.GetComponentInParent<SakugaToggle>() && !t.GetComponentInParent<SketchButton>())
                    t.text = label;
            var icon = copy.transform.Find("icon");
            var sprite = AssetDatabase.LoadAssetAtPath<Sprite>(iconPath);
            if (icon && icon.GetComponent<Image>()) icon.GetComponent<Image>().sprite = sprite;
            if (!sprite) Debug.LogWarning("[Sổ tay] Chưa nhập được " + iconPath + " (icon dòng để trống)");

            var toggle = copy.GetComponentInChildren<SakugaToggle>(true);
            toggle.name = "cong_tac";
            return toggle;
        }
    }
}

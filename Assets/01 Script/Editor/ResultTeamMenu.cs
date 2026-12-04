// Hộp kết quả trận: đội mình diễn thắng / thua (2026-12-04, người dùng: "phần thắng/thua vẫn chưa rõ ràng về âm thanh và hình ảnh. Có thể
// thêm animation thắng/thua cho các tướng"). Menu "PokiClash/Prefab/Hộp thoại và màn/Kết quả trận: đội diễn thắng thua" vá
// Dialogs/TranKetQua (chạy lại thì dựng lại; menu "Popup gọn (ô thưởng, đội hình, lực chiến)" cũng gọi Patch):
// - "doi_minh" (ResultTeamRow, bỏ qua layout của tờ): khung 900 × 360 neo mép trên tờ giấy, gốc ở mép; trong đó lớp giấy màu sau đội
//   "hoa_giay_sau", ba chỗ đứng o_1, o_2, o_0 (o_0 = tướng đầu đội vẽ sau cùng; mỗi chỗ: CanvasGroup, bóng chân "bong", "than" gốc ở chân
//   chứa chân dung chờ "chan_dung" và giọt mồ hôi "giot" icon drop), lớp trước "hoa_giay_truoc" (giấy màu + sao icon star);
// - CanvasGroup trên ô con dấu "o_con_dau" (dấu hiện dần lúc đóng);
// - gán BattleResultDialog.teamRow / stampGroup.
// Hình tướng (AolaSticker) dựng lúc chạy vào "than" (AolaSticker.cs được miễn luật PrefabOnly), mọi thứ khác có sẵn ở đây.
using PokiClash.UI;
using TMPro;
using UnityEditor;
using UnityEngine;
using UnityEngine.UI;

namespace PokiClash.EditorTools
{
    public static class ResultTeamMenu
    {
        const string ResultPath = "Assets/04 Prefabs/Dialogs/TranKetQua.prefab";
        // khung đội: rộng bằng tờ, cao đủ con giữa (240) nhảy mừng (+0,34 chiều cao) và giấy màu bung lên
        const float RowW = 900, RowH = 360;
        const int PaperBack = 8, PaperFront = 8, StarCount = 5;

        [MenuItem("PokiClash/Prefab/Hộp thoại và màn/Kết quả trận: đội diễn thắng thua", priority = 67)]
        static void Build()
        {
            var root = PrefabUtility.LoadPrefabContents(ResultPath);
            try
            {
                Patch(root);
                PrefabUtility.SaveAsPrefabAsset(root, ResultPath);
            }
            finally
            {
                PrefabUtility.UnloadPrefabContents(root);
            }
            AssetDatabase.SaveAssets();
            Debug.Log($"[Kết quả trận] Đã dựng khung đội diễn thắng / thua và ô dấu hiện dần trong {ResultPath}.");
        }

        // vá một bản TranKetQua đang mở (LoadPrefabContents); PopupUiMenu.PatchResult gọi lại
        internal static void Patch(GameObject root)
        {
            var assets = Load<UiAssets>();
            if (assets) Theme.Init(assets); // material ảnh thường (Theme.Plain), bóng chân (FootShadow.Mat)
            var kit = assets ? assets.prefabs : null;
            var art = Load<ArtLibrary>();
            var dlg = root.GetComponent<BattleResultDialog>();
            if (!dlg) dlg = root.GetComponentInChildren<BattleResultDialog>(true);
            if (!dlg)
            {
                Debug.LogError("[Kết quả trận] " + ResultPath + " không có BattleResultDialog");
                return;
            }
            var so = new SerializedObject(dlg);
            var tips = (TextMeshProUGUI)so.FindProperty("tips").objectReferenceValue;
            var stamp = (UiStamp)so.FindProperty("stamp").objectReferenceValue;
            var sheet = tips.transform.parent; // tờ giấy (cột dọc tự giãn)

            Remove(sheet, "doi_minh");
            var row = Node(sheet, "doi_minh", typeof(LayoutElement));
            row.GetComponent<LayoutElement>().ignoreLayout = true;
            row.anchorMin = row.anchorMax = new Vector2(0.5f, 1);
            row.pivot = new Vector2(0.5f, 0);
            row.anchoredPosition = Vector2.zero;
            row.sizeDelta = new Vector2(RowW, RowH);
            row.SetAsLastSibling(); // vẽ sau mọi thứ của tờ (băng keo, con dấu)

            var paper = new Image[PaperBack + PaperFront];
            var back = Fill(Node(row, "hoa_giay_sau"));
            for (int i = 0; i < PaperBack; i++) paper[i] = Paper(back, i);

            var spots = new ResultTeamRow.Spot[3];
            foreach (int i in new[] { 1, 2, 0 }) spots[i] = Spot(row, i, kit, art);

            var front = Fill(Node(row, "hoa_giay_truoc"));
            for (int i = 0; i < PaperFront; i++) paper[PaperBack + i] = Paper(front, PaperBack + i);
            var stars = new Image[StarCount];
            var starSp = art ? art.Icon("star") : null;
            for (int i = 0; i < StarCount; i++)
            {
                var s = Img(front, "sao_" + i, starSp, Color.white);
                s.preserveAspect = true;
                Bottom(s.rectTransform, new Vector2(0, 220), Vector2.one * (i % 2 == 0 ? 44 : 34), new Vector2(0.5f, 0.5f));
                s.enabled = false;
                stars[i] = s;
            }

            var team = row.gameObject.AddComponent<ResultTeamRow>();
            team.Setup(spots, paper, stars);

            // ô con dấu (UiFixMenu 4b): dấu hiện dần lúc đóng; prefab cũ dấu nằm thẳng trong tờ thì gắn lên chính dấu (không làm mờ cả tờ)
            CanvasGroup cg = null;
            if (stamp)
            {
                var host = stamp.transform.parent && stamp.transform.parent.name == "o_con_dau" ? stamp.transform.parent.gameObject : stamp.gameObject;
                cg = host.GetComponent<CanvasGroup>();
                if (!cg) cg = host.AddComponent<CanvasGroup>();
                cg.alpha = 1;
                cg.blocksRaycasts = false;
                cg.interactable = false;
            }
            dlg.SetupTeam(team, cg);
            EditorUtility.SetDirty(dlg);
        }

        // chỗ đứng i: gốc ở chân (cỡ 0), dời lúc chạy theo số tướng
        static ResultTeamRow.Spot Spot(RectTransform row, int i, UiKit kit, ArtLibrary art)
        {
            var root = Node(row, "o_" + i, typeof(CanvasGroup));
            Bottom(root, Vector2.zero, Vector2.zero, new Vector2(0.5f, 0));
            var cg = root.GetComponent<CanvasGroup>();
            cg.alpha = 0;
            cg.blocksRaycasts = cg.interactable = false;

            // bóng chân: Image không ảnh, material bóng (lúc chạy FootShadow.Apply gán lại; chưa có material thì ẩn)
            var shadow = Img(root, "bong", null, FootShadow.Tint(1));
            if (FootShadow.Mat) shadow.material = FootShadow.Mat;
            Bottom(shadow.rectTransform, Vector2.zero, new Vector2(190, 190 * FootShadow.Flat), new Vector2(0.5f, 0.5f));

            var body = Node(root, "than");
            Bottom(body, Vector2.zero, Vector2.zero, new Vector2(0.5f, 0));

            HeroPortrait por = null;
            if (kit && kit.portrait)
            {
                por = ((GameObject)PrefabUtility.InstantiatePrefab(kit.portrait.gameObject, body)).GetComponent<HeroPortrait>();
                por.name = "chan_dung";
                por.Rect.anchorMin = por.Rect.anchorMax = por.Rect.pivot = new Vector2(0.5f, 0);
                por.Rect.anchoredPosition = Vector2.zero;
                foreach (var g in por.GetComponentsInChildren<Graphic>(true)) g.raycastTarget = false;
                por.gameObject.SetActive(false);
            }
            else Debug.LogWarning("[Kết quả trận] Không thấy prefab chân dung (UiKit.portrait): tướng chưa có rig sẽ không hiện");

            var sweat = Img(body, "giot", art ? art.Icon("drop") : null, Color.white);
            sweat.preserveAspect = true;
            Bottom(sweat.rectTransform, new Vector2(86, 200), new Vector2(38, 38), new Vector2(0.5f, 0.5f));
            sweat.gameObject.SetActive(false);

            root.gameObject.SetActive(false);
            return new ResultTeamRow.Spot { root = root, body = body, group = cg, portrait = por, shadow = shadow, sweat = sweat };
        }

        // một mảnh giấy màu: ô chữ nhật không ảnh (màu đặt lúc chạy), dọc hoặc ngang
        static Image Paper(RectTransform parent, int i)
        {
            var img = Img(parent, "giay_" + i, null, Color.white);
            Bottom(img.rectTransform, new Vector2(0, 200), i % 3 == 0 ? new Vector2(24, 13) : new Vector2(14, 24), new Vector2(0.5f, 0.5f));
            img.enabled = false;
            return img;
        }

        // ---------- dựng ----------

        static T Load<T>() where T : Object
        {
            var guids = AssetDatabase.FindAssets("t:" + typeof(T).Name);
            return guids.Length > 0 ? AssetDatabase.LoadAssetAtPath<T>(AssetDatabase.GUIDToAssetPath(guids[0])) : null;
        }

        // xoá con tên name (dựng lại thì không nhân đôi)
        static void Remove(Transform parent, string name)
        {
            for (int i = parent.childCount - 1; i >= 0; i--)
                if (parent.GetChild(i).name == name) Object.DestroyImmediate(parent.GetChild(i).gameObject);
        }

        static RectTransform Node(Transform parent, string name, params System.Type[] comps)
        {
            var go = new GameObject(name, typeof(RectTransform));
            foreach (var c in comps) go.AddComponent(c);
            go.transform.SetParent(parent, false);
            go.layer = parent.gameObject.layer;
            return (RectTransform)go.transform;
        }

        static Image Img(Transform parent, string name, Sprite sprite, Color color)
        {
            var img = Node(parent, name, typeof(CanvasRenderer), typeof(Image)).GetComponent<Image>();
            Theme.SetSprite(img, sprite);
            img.color = color;
            img.type = Image.Type.Simple;
            img.raycastTarget = false;
            return img;
        }

        static RectTransform Fill(RectTransform rt)
        {
            rt.anchorMin = Vector2.zero;
            rt.anchorMax = Vector2.one;
            rt.pivot = new Vector2(0.5f, 0.5f);
            rt.offsetMin = rt.offsetMax = Vector2.zero;
            return rt;
        }

        // neo giữa đáy khung cha (đáy khung đội = mép trên tờ giấy)
        static void Bottom(RectTransform rt, Vector2 pos, Vector2 size, Vector2 pivot)
        {
            rt.anchorMin = rt.anchorMax = new Vector2(0.5f, 0);
            rt.pivot = pivot;
            rt.anchoredPosition = pos;
            rt.sizeDelta = size;
        }
    }
}

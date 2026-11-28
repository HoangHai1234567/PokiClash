// Ô thưởng bản 2 (người dùng dặn 2026-11-28 "các icon này nên có viền và content nhìn đẹp hơn, dễ hiểu hơn"; RewardTile ghi luật vẽ).
// Menu "PokiClash/Prefab/Hộp thoại và màn/Ô thưởng bản 2: viền độ hiếm, vạch số, huy hiệu tướng chủ" (hoặc cờ Temp/o_thuong_build.flag)
// sửa TẠI CHỖ prefab Items/OThuong (giữ GUID, fileID của gốc và RewardTile nên mọi chỗ trỏ tới prefab, kể cả bản lồng trong Chợ đen, vẫn
// đúng): thêm giấy lót "giay" trong khung, khung tướng "khung_tuong", vạch số "vach", huy hiệu tướng chủ "huy_hieu" (vòng mực, vòng giấy,
// mặt nạ tròn chứa mặt vẽ tay "mat_chu" và chân dung chủ thẻ), dời hình, số, chân dung vào chỗ mới, viên độ hiếm thành viên tự co trên mép
// trên, tên dưới khung chữ sáng viền mực. Chạy lại không nhân đôi. PopupUiMenu.BuildTile (dựng lại từ đầu) cũng gọi Layout.
using System.IO;
using PokiClash.UI;
using TMPro;
using UnityEditor;
using UnityEngine;
using UnityEngine.UI;

namespace PokiClash.EditorTools
{
    public static class RewardTileMenu
    {
        const string TilePath = "Assets/04 Prefabs/Items/OThuong.prefab";
        // huy hiệu tướng chủ: tâm cách góc dưới trái khung, bán kính mặt nạ / vòng giấy / vòng mực
        static readonly Vector2 BadgeAt = new Vector2(22, 26);
        const float MaskR = 24.5f, PaperR = 28, InkR = 31;

        [MenuItem("PokiClash/Prefab/Hộp thoại và màn/Ô thưởng bản 2: viền độ hiếm, vạch số, huy hiệu tướng chủ", priority = 67)]
        static void Build()
        {
            var guids = AssetDatabase.FindAssets("t:UiAssets");
            if (guids.Length == 0) { Debug.LogError("[Ô thưởng] Không thấy UiAssets"); return; }
            Theme.Init(AssetDatabase.LoadAssetAtPath<UiAssets>(AssetDatabase.GUIDToAssetPath(guids[0]))); // sprite giấy, viền chữ nướng sẵn
            var root = PrefabUtility.LoadPrefabContents(TilePath);
            try
            {
                if (!Layout(root)) return;
                PrefabUtility.SaveAsPrefabAsset(root, TilePath);
                Debug.Log("[Ô thưởng] Đã sửa " + TilePath + " sang bản 2 (viền độ hiếm, vạch số, huy hiệu tướng chủ, tên chữ sáng).");
            }
            finally
            {
                PrefabUtility.UnloadPrefabContents(root);
            }
        }

        // xếp lại cây ô thưởng bản 1 thành bản 2 và gán Parts; false nếu thiếu mảnh bản 1
        public static bool Layout(GameObject root)
        {
            var tile = root.GetComponent<RewardTile>();
            var frame = Find(root.transform, "khung")?.GetComponent<Image>();
            var band = frame ? Find(frame.transform, "dai")?.GetComponent<Image>() : null;
            var bandText = band ? band.transform.Find("chu")?.GetComponent<TextMeshProUGUI>() : null;
            var icon = Find(root.transform, "hinh")?.GetComponent<Image>();
            var hero = Find(root.transform, "tuong")?.GetComponent<HeroPortrait>();
            var owner = Find(root.transform, "chu_the")?.GetComponent<HeroPortrait>();
            var corner = Find(root.transform, "goc")?.GetComponent<Image>();
            var count = Find(root.transform, "so")?.GetComponent<TextMeshProUGUI>();
            var tagBg = root.transform.Find("nhan")?.GetComponent<Image>();
            var tag = tagBg ? tagBg.transform.Find("chu")?.GetComponent<TextMeshProUGUI>() : null;
            var caption = root.transform.Find("ten")?.GetComponent<TextMeshProUGUI>();
            if (!tile || !frame || !band || !bandText || !icon || !hero || !owner || !corner || !count || !tagBg || !tag || !caption)
            {
                Debug.LogError("[Ô thưởng] " + TilePath + " thiếu mảnh bản 1 (khung, dai, hinh, tuong, chu_the, goc, so, nhan, ten): chạy menu Popup gọn trước.");
                return false;
            }
            float inset = Theme.RarityInset(Core.Rarity.Common, 0.7f, 5);

            // khung: viền màu (RewardTile tô theo độ hiếm), giấy lót lùi vào
            Theme.SetSprite(frame, Sketch.PanelThin);
            frame.type = Image.Type.Sliced;
            frame.color = RewardTile.ItemRim;
            var paper = Child(frame.transform, "giay", typeof(CanvasRenderer), typeof(Image)).GetComponent<Image>();
            Theme.SetSprite(paper, Sketch.PanelThin);
            paper.type = Image.Type.Sliced;
            paper.color = Theme.CardFill;
            paper.raycastTarget = false;
            paper.rectTransform.Stretch(inset, inset, inset, inset);
            paper.transform.SetSiblingIndex(0);

            // khung chân dung mảnh tướng: phần giấy trên vạch số (RewardTile.Hero gọi HeroArt.FitBody theo cỡ khung)
            var heroBox = Child(paper.transform, "khung_tuong");
            heroBox.Stretch(4, 2, 4, RewardTile.StripH);
            hero.transform.SetParent(heroBox, false);
            hero.Rect.anchorMin = hero.Rect.anchorMax = new Vector2(0.5f, 0.5f);
            hero.Rect.anchoredPosition = Vector2.zero;

            // hình to giữa giấy, trên vạch số
            icon.transform.SetParent(paper.transform, false);
            icon.rectTransform.Stretch(8, 4, 8, RewardTile.StripH + 2);
            icon.preserveAspect = true;
            icon.transform.SetSiblingIndex(heroBox.GetSiblingIndex() + 1);

            // vạch tối đáy giấy, số trắng giữa vạch (tự co, không lòi ra mép)
            var strip = Child(paper.transform, "vach", typeof(CanvasRenderer), typeof(Image)).GetComponent<Image>();
            Theme.SetSprite(strip, Sketch.BarFill);
            strip.type = Image.Type.Sliced;
            strip.color = new Color32(0x2a, 0x23, 0x40, 0xf0);
            strip.raycastTarget = false;
            var sr = strip.rectTransform;
            sr.anchorMin = Vector2.zero;
            sr.anchorMax = new Vector2(1, 0);
            sr.pivot = new Vector2(0.5f, 0);
            sr.offsetMin = new Vector2(3, 3);
            sr.offsetMax = new Vector2(-3, RewardTile.StripH);
            strip.transform.SetAsLastSibling();
            count.transform.SetParent(strip.transform, false);
            count.rectTransform.Stretch(8, 0, 8, 1);
            count.alignment = TextAlignmentOptions.Center;
            count.color = Color.white;
            count.enableAutoSizing = true;
            count.fontSizeMin = 18;
            count.fontSizeMax = 32;
            count.fontSize = 32;
            count.textWrappingMode = TextWrappingModes.NoWrap;
            count.overflowMode = TextOverflowModes.Overflow;
            var cm = Theme.Outlined(count.font, 0.3f); // cỡ viền đã nướng (như bản 1)
            if (cm) count.fontSharedMaterial = cm;

            // icon góc (mảnh, vương miện): góc trên phải, dưới viên độ hiếm
            corner.rectTransform.Place(new Vector2(1, 1), new Vector2(-6, -14), new Vector2(38, 38), new Vector2(1, 1));
            corner.transform.SetAsLastSibling();

            // viên độ hiếm tự co theo chữ, nằm vắt trên mép trên khung
            Theme.SetSprite(band, Sketch.Pill);
            band.type = Image.Type.Sliced;
            band.rectTransform.Place(new Vector2(0.5f, 1), new Vector2(0, -1), new Vector2(90, 28), new Vector2(0.5f, 0.5f));
            // GetComponent trong Editor trả "null giả" (không dùng ?? được)
            var hl = band.GetComponent<HorizontalLayoutGroup>();
            if (!hl) hl = band.gameObject.AddComponent<HorizontalLayoutGroup>();
            hl.padding = new RectOffset(12, 12, 0, 2);
            hl.childAlignment = TextAnchor.MiddleCenter;
            hl.childControlWidth = hl.childControlHeight = true;
            hl.childForceExpandWidth = hl.childForceExpandHeight = false;
            var fit = band.GetComponent<ContentSizeFitter>();
            if (!fit) fit = band.gameObject.AddComponent<ContentSizeFitter>();
            fit.horizontalFit = ContentSizeFitter.FitMode.PreferredSize;
            fit.verticalFit = ContentSizeFitter.FitMode.Unconstrained;
            bandText.enableAutoSizing = false;
            bandText.fontSize = 17;
            bandText.alignment = TextAlignmentOptions.Center;
            bandText.textWrappingMode = TextWrappingModes.NoWrap;
            band.transform.SetAsLastSibling();

            // huy hiệu tướng chủ thẻ: vòng mực, vòng giấy, mặt nạ tròn (mặt vẽ tay hoặc đầu chân dung)
            var badge = Child(frame.transform, "huy_hieu");
            badge.Place(Vector2.zero, BadgeAt, Vector2.one * InkR * 2, new Vector2(0.5f, 0.5f));
            Circle(badge, "vien_muc", InkR, Theme.Ink);
            Circle(badge, "vien_giay", PaperR, Theme.CardFill);
            var mask = Circle(badge, "mat_na", MaskR, Theme.Hex("#ffe6c2"));
            var m = mask.GetComponent<Mask>();
            if (!m) m = mask.gameObject.AddComponent<Mask>();
            m.showMaskGraphic = true;
            var face = Child(mask.transform, "mat_chu", typeof(CanvasRenderer), typeof(Image)).GetComponent<Image>();
            face.rectTransform.Stretch(1, 1, 1, 1);
            face.preserveAspect = true;
            face.raycastTarget = false;
            face.gameObject.SetActive(false);
            owner.transform.SetParent(mask.transform, false);
            owner.Rect.anchorMin = owner.Rect.anchorMax = new Vector2(0.5f, 0.5f);
            owner.Rect.anchoredPosition = Vector2.zero;
            owner.transform.SetAsLastSibling();
            badge.SetAsLastSibling();
            badge.gameObject.SetActive(false);

            // tên dưới khung: chữ sáng viền mực (đọc được trên nền tối lẫn nền giấy)
            caption.color = Theme.Paper;
            var capM = Theme.Outlined(caption.font, 0.22f);
            if (capM) caption.fontSharedMaterial = capM;

            tile.Setup(new RewardTile.Parts
            {
                frame = frame, band = band, icon = icon, corner = corner, tagBg = tagBg, hero = hero, owner = owner,
                bandText = bandText, count = count, tag = tag, caption = caption,
                paper = paper, strip = strip, ownerFace = face, heroBox = heroBox, ownerBadge = badge, ownerMask = (RectTransform)mask.transform,
            });
            EditorUtility.SetDirty(tile);
            return true;
        }

        static Transform Find(Transform t, string name)
        {
            foreach (var c in t.GetComponentsInChildren<Transform>(true))
                if (c.name == name) return c;
            return null;
        }

        // con trực tiếp tên name (chạy lại thì dùng lại), thiếu thì tạo; thêm các component còn thiếu
        static RectTransform Child(Transform parent, string name, params System.Type[] comps)
        {
            var t = parent.Find(name);
            if (!t)
            {
                var go = new GameObject(name, typeof(RectTransform));
                go.transform.SetParent(parent, false);
                t = go.transform;
            }
            foreach (var c in comps)
                if (!t.GetComponent(c)) t.gameObject.AddComponent(c);
            return (RectTransform)t;
        }

        // hình tròn tô một màu (PolyGraphic 48 đỉnh), tâm giữa cha
        static PolyGraphic Circle(Transform parent, string name, float r, Color color)
        {
            var rt = Child(parent, name, typeof(CanvasRenderer), typeof(PolyGraphic));
            rt.Place(new Vector2(0.5f, 0.5f), Vector2.zero, Vector2.one * r * 2, new Vector2(0.5f, 0.5f));
            var g = rt.GetComponent<PolyGraphic>();
            var pts = new Vector2[48];
            for (int i = 0; i < pts.Length; i++)
            {
                float a = i * Mathf.PI * 2 / pts.Length;
                pts[i] = new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * r;
            }
            g.Points = pts;
            g.color = color;
            g.raycastTarget = false;
            return g;
        }

        static double nextPoll;

        [InitializeOnLoadMethod]
        static void Hook() => EditorApplication.update += Poll;

        static void Poll()
        {
            if (EditorApplication.timeSinceStartup < nextPoll) return;
            nextPoll = EditorApplication.timeSinceStartup + 1;
            if (EditorApplication.isCompiling || EditorApplication.isUpdating || EditorApplication.isPlayingOrWillChangePlaymode) return;
            var flag = Path.GetFullPath(Path.Combine(Application.dataPath, "../Temp/o_thuong_build.flag"));
            if (!File.Exists(flag)) return;
            File.Delete(flag);
            Build();
        }
    }
}

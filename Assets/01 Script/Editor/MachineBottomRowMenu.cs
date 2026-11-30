// Hàng thanh dưới tủ hải trình của máy bi (người dùng 2026-11-30 gửi ảnh: "thanh fill hồng đang lỗi bị stretch không match"; "số bóng bên
// phải lỗi bị to quá, làm thanh to lên căn chỉnh vào giữa"; "phần thưởng nhìn không rõ, làm to hơn rõ ràng hơn"). Menu "PokiClash/Prefab/
// Máy bi: hàng thanh dưới (hải trình)" sửa Screens/Machine tại chỗ, chạy lại được; menu bố cục bản 2 (nhánh hải trình) và menu thanh túi bi
// gọi Apply ở cuối để chạy lại chúng không đè mất.
// - Thanh túi bi: phần tô "tui_bi/lap" là viên thuốc pk_lap_thanh (ArtGen/Pachinko/v4/ve_thanh_duoi.py; trước là sk_Pill viền 36 nhét vào
//   lòng cao 29 nên bị bóp méo) nằm trong lòng rãnh xanh than của pk_v2_dem, cách mép rãnh 3; đầu trái chui dưới vòng lỗ bi (pk_v2_dem_bi
//   đè lên). MachineScene.p.bagFill0 = chỗ vành lỗ bi trong vùng tô (phần tô lộ ra từ đó). Chữ đếm giữa phần rãnh lộ ra, chữ kem viền mực.
// - Thanh mốc quà: khung pk_khung_qua cao bằng khung đếm (9 mảnh ngang, hai đầu giữ tròn; trước 200×46 kéo méo, lòng chỉ 20 mà chữ 33),
//   thanh_Rage nằm trong lòng rãnh từ sau đinh tán trái tới dưới mép ô quà, phần tô cùng viên thuốc, chữ "33/60 bi" vừa lòng rãnh, giữa
//   phần rãnh không bị ô quà che.
// - Ô quà: đĩa đồng 86 (trước 66), icon quà 60% đĩa, số "+120" chữ kem viền mực đè mép dưới đĩa; đặt trên khay rương (đĩa chạm góc khay).
//   Con của ô quà tính theo cỡ gốc 124 rồi thu theo cỡ đĩa (MachineScene nhún ô quà quanh cỡ gốc trong prefab).
using PokiClash.UI;
using TMPro;
using UnityEditor;
using UnityEngine;
using UnityEngine.UI;

namespace PokiClash.EditorTools
{
    public static class MachineBottomRowMenu
    {
        const string MachinePath = "Assets/04 Prefabs/Screens/Machine.prefab";
        const string BlockPath = "Canvas/An toan/Khung/Noi dung/khoi_may";
        const string Dir = "Assets/03 Art/Pachinko/";

        // pk_v2_dem (492×146, điểm ảnh, y xuống): vùng tô (từ dưới vòng lỗ bi tới đầu tròn rãnh, cách mép rãnh 7), mép phải vành lỗ bi, lòng rãnh
        const float FillX0 = 100, FillY0 = 53, FillX1 = 459, FillY1 = 97, PortEdge = 137, ChanX1 = 463, ChanY0 = 46, ChanY1 = 104;
        // pk_khung_qua (500×100): lòng rãnh y 30–71, mép phải đinh tán trái x 54; viền 9 mảnh ngang 60 (gồm đinh tán)
        const float QChanY0 = 30, QChanY1 = 71, QRivet = 54, QBorder = 60, FillPad = 3;
        // khung thanh mốc từ BarX0 tới dưới tâm ô quà; ô quà đường kính DiscD tâm DiscC (toạ độ khối máy, y xuống)
        const float BarX0 = 762, DiscD = 86;
        static readonly Vector2 DiscC = new Vector2(960, 1561);
        const float Inner = 124, IconS = 74, IconY = 9, ChestS = 90, ChestY = 6, CountY = 25, CountFont = 39;
        const float CounterFont = 25, BarFont = 24;
        static readonly Color Cream = new Color32(0xff, 0xf3, 0xc4, 0xff);

        [MenuItem("PokiClash/Prefab/Máy bi: hàng thanh dưới (hải trình)", priority = 68)]
        public static void Build()
        {
            var root = PrefabUtility.LoadPrefabContents(MachinePath);
            try
            {
                if (!Apply(root)) return;
                PrefabUtility.SaveAsPrefabAsset(root, MachinePath);
                Debug.Log("[Máy bi] Đã dựng hàng thanh dưới (thanh túi bi, thanh mốc quà, ô quà) trong " + MachinePath);
            }
            finally
            {
                PrefabUtility.UnloadPrefabContents(root);
            }
        }

        // sửa trên prefab đã nạp; false nếu không phải tủ hải trình (thiếu khung mốc quà / ảnh)
        internal static bool Apply(GameObject root)
        {
            // chữ viền mực cần BakedArt (vật liệu viền), ảnh sketch cần Theme (vật liệu Kit / Plain)
            if (!BakedArt.Current)
            {
                var g = System.Linq.Enumerable.FirstOrDefault(AssetDatabase.FindAssets("t:BakedArt"));
                if (g != null) BakedArt.Current = AssetDatabase.LoadAssetAtPath<BakedArt>(AssetDatabase.GUIDToAssetPath(g));
            }
            if (!Theme.Kit)
            {
                var g = System.Linq.Enumerable.FirstOrDefault(AssetDatabase.FindAssets("t:UiAssets"));
                if (g != null) Theme.Init(AssetDatabase.LoadAssetAtPath<UiAssets>(AssetDatabase.GUIDToAssetPath(g)));
            }
            var block = root.transform.Find(BlockPath) as RectTransform;
            var scene = root.GetComponent<MachineScene>();
            var pill = block ? block.Find("khung_dem") as RectTransform : null;
            var holder = block ? block.Find("tui_bi") as RectTransform : null;
            var lap = holder ? holder.Find("lap") as RectTransform : null;
            var dem = block ? block.Find("dem")?.GetComponent<TextMeshProUGUI>() : null;
            var frame = block ? block.Find("khung_qua") as RectTransform : null;
            var rage = block ? block.Find("thanh_Rage")?.GetComponent<UiBar>() : null;
            var gift = block ? block.Find("o_qua") as RectTransform : null;
            var fillS = Load("pk_lap_thanh", new Vector4(32, 32, 32, 32));
            var portS = Load("pk_v2_dem_bi", Vector4.zero);
            var frameS = Load("pk_khung_qua", new Vector4(QBorder, 0, QBorder, 0));
            var pillS = pill ? pill.GetComponent<Image>()?.sprite : null;
            if (!scene || !pill || !pillS || !holder || !lap || !dem || !frame || !rage || !gift || !fillS || !portS || !frameS)
            {
                Debug.LogError("[Máy bi] Hàng thanh dưới: thiếu khung_dem / tui_bi/lap / dem / khung_qua / thanh_Rage / o_qua trong " + MachinePath
                    + " (chạy menu bố cục bản 2 bản hải trình trước) hoặc thiếu ảnh pk_lap_thanh, pk_v2_dem_bi (ArtGen/Pachinko/v4/ve_thanh_duoi.py --assets)");
                return false;
            }

            // ---- thanh túi bi ----
            float k = pill.sizeDelta.x / pillS.rect.width;
            var o = pill.anchoredPosition; // khung đếm neo + gốc trên trái
            var fsize = new Vector2((FillX1 - FillX0) * k, (FillY1 - FillY0) * k);
            holder.Place(new Vector2(0, 1), o + new Vector2(FillX0 * k, -FillY0 * k), fsize, new Vector2(0, 1));
            var li = lap.GetComponent<Image>();
            Theme.SetSprite(li, fillS);
            li.type = Image.Type.Sliced;
            li.pixelsPerUnitMultiplier = fillS.rect.height / fsize.y; // đầu tròn đúng nửa cao
            li.raycastTarget = false;
            lap.anchorMin = Vector2.zero;
            lap.anchorMax = new Vector2(0.7f, 1);
            lap.pivot = new Vector2(0, 0.5f);
            lap.offsetMin = lap.offsetMax = Vector2.zero;
            var port = Img(block, "khung_dem_bi", portS);
            port.rectTransform.Place(new Vector2(0, 1), o, pill.sizeDelta, new Vector2(0, 1));
            PutAfter(holder, pill);
            PutAfter(port.transform, holder);
            PutAfter(dem.transform, port.transform);
            dem.rectTransform.Place(new Vector2(0, 1), o + new Vector2(PortEdge * k, -ChanY0 * k),
                new Vector2((ChanX1 - PortEdge) * k, (ChanY1 - ChanY0) * k), new Vector2(0, 1));
            Label(dem, CounterFont);
            var so = new SerializedObject(scene);
            var f0 = so.FindProperty("p.bagFill0");
            if (f0 != null) f0.floatValue = (PortEdge - FillX0) / (FillX1 - FillX0);
            else Debug.LogError("[Máy bi] MachineScene thiếu trường p.bagFill0");
            so.ApplyModifiedPropertiesWithoutUndo();

            // ---- thanh mốc quà ----
            float h = pill.sizeDelta.y, top = -o.y, m = frameS.rect.height / h;
            var fi = frame.GetComponent<Image>();
            fi.sprite = frameS;
            fi.type = Image.Type.Sliced;
            fi.pixelsPerUnitMultiplier = m;
            fi.preserveAspect = false;
            frame.Place(new Vector2(0, 1), new Vector2(BarX0, o.y), new Vector2(DiscC.x - BarX0 + 10, h), new Vector2(0, 1));
            var rr = (RectTransform)rage.transform;
            float rx0 = BarX0 + QRivet / m, rx1 = DiscC.x - DiscD / 2 + 12;
            float ry0 = top + QChanY0 / m + FillPad, ry1 = top + QChanY1 / m - FillPad;
            rr.Place(new Vector2(0, 1), new Vector2(rx0, -(ry0 + ry1) / 2), new Vector2(rx1 - rx0, ry1 - ry0), new Vector2(0, 0.5f));
            rr.localScale = Vector3.one;
            var rbg = rr.GetComponent<Image>();
            if (rbg) rbg.color = new Color(1, 1, 1, 0);
            var area = rr.Find("vung") as RectTransform;
            if (area)
            {
                area.Stretch();
                foreach (var n in new[] { "vet", "chinh", "khien" })
                {
                    var img = area.Find(n)?.GetComponent<Image>();
                    if (!img) continue;
                    Theme.SetSprite(img, fillS);
                    img.type = Image.Type.Sliced;
                    img.pixelsPerUnitMultiplier = fillS.rect.height / (ry1 - ry0);
                }
            }
            var lab = rage.Label ? rage.Label : rr.Find("so")?.GetComponent<TextMeshProUGUI>();
            if (lab)
            {
                // cả lòng rãnh (thêm lại phần đệm trên dưới), bỏ đoạn chui dưới ô quà: chữ nằm giữa phần rãnh lộ ra
                lab.rectTransform.Stretch(0, -FillPad, 12, -FillPad);
                Label(lab, BarFont);
            }
            PutAfter(rr, frame);

            // ---- ô quà ----
            gift.Place(new Vector2(0, 1), new Vector2(DiscC.x, -DiscC.y), new Vector2(Inner, Inner), new Vector2(0.5f, 0.5f));
            gift.localScale = Vector3.one * (DiscD / Inner);
            var center = new Vector2(0.5f, 0.5f);
            (gift.Find("icon") as RectTransform)?.Place(center, new Vector2(0, IconY), Vector2.one * IconS, center);
            (gift.Find("ruong") as RectTransform)?.Place(center, new Vector2(0, ChestY), Vector2.one * ChestS, center);
            var cnt = gift.Find("so")?.GetComponent<TextMeshProUGUI>();
            if (cnt)
            {
                cnt.rectTransform.Place(new Vector2(0.5f, 0), new Vector2(0, CountY), new Vector2(190, 56), center);
                cnt.transform.SetAsLastSibling();
                Label(cnt, CountFont);
                cnt.enableAutoSizing = false;
            }
            PutAfter(gift, rr);
            var tray = block.Find("khay_ruong");
            if (tray && gift.GetSiblingIndex() < tray.GetSiblingIndex()) PutAfter(gift, tray);
            return true;
        }

        // chữ kem viền mực, tự co trong khung, một dòng
        static void Label(TextMeshProUGUI t, float max)
        {
            t.enableAutoSizing = true;
            t.fontSizeMin = 14;
            t.fontSizeMax = max;
            t.fontSize = max;
            t.alignment = TextAlignmentOptions.Center;
            t.textWrappingMode = TextWrappingModes.NoWrap;
            t.margin = Vector4.zero;
            t.color = Cream;
            t.raycastTarget = false;
            var ol = Theme.Outlined(t.font, 0.25f);
            if (ol) t.fontSharedMaterial = ol;
        }

        static Sprite Load(string name, Vector4 border)
        {
            string path = Dir + name + ".png";
            var ti = AssetImporter.GetAtPath(path) as TextureImporter;
            if (!ti) return null;
            if (ti.spriteBorder != border)
            {
                ti.spriteBorder = border;
                ti.SaveAndReimport();
            }
            return AssetDatabase.LoadAssetAtPath<Sprite>(path);
        }

        static Image Img(Transform parent, string name, Sprite s)
        {
            var t = parent.Find(name);
            var go = t ? t.gameObject : new GameObject(name, typeof(RectTransform), typeof(CanvasRenderer), typeof(Image));
            if (!t)
            {
                go.layer = parent.gameObject.layer;
                go.transform.SetParent(parent, false);
            }
            var img = go.GetComponent<Image>();
            img.sprite = s;
            img.type = Image.Type.Simple;
            img.preserveAspect = false;
            img.raycastTarget = false;
            img.color = Color.white;
            return img;
        }

        // đặt t ngay sau target trong thứ tự vẽ (chạy lại không đảo)
        static void PutAfter(Transform t, Transform target)
        {
            int i = target.GetSiblingIndex();
            t.SetSiblingIndex(t.GetSiblingIndex() > i ? i + 1 : i);
        }
    }
}

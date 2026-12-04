// Máy bi bản 5: tấm cược, khay rương nằm phẳng trên mặt bàn điều khiển (người dùng 2026-12-04: "phần dưới máy pachinko gen lại bỏ cuộn
// dây và la bàn đi, đẩy phần x1... lên trên nhưng làm cảm giác 3D nằm trên mặt phẳng. Phần ô quà cũng vậy, đẩy lên trên mặt phẳng cùng
// mặt với nút bấm. Khi nhận quà thì rương lơ lửng ở trên kiểu 3D").
// Bàn mới vẽ sẵn tấm cược bầu dục và khay chữ nhật trên mặt bàn (ArtGen/Pachinko/v5, ghép vào pk_than_may_v2 bằng v2/cat_v2.py
// --chi-than-may); số đo px khối ở ArtGen/Pachinko/v5/refs/v5_do.json (ban_block, v5/cat_v5.py ghi).
// - nut_cuoc: đè đúng tấm cược vẽ sẵn, ảnh pk_v5_cuoc (cắt từ bàn; mức cao nhất pk_v5_cuoc_max men đỏ, MachineScene đổi); chữ "×N" nằm
//   phẳng trên lòng tấm (co dọc FlatK);
// - khung_khay: chỉ còn là vùng của khay (ảnh tắt; MachineScene.TrayPoint, rương bay vào đây); bóng elip "bong_ruong" (pk_v5_bong, vẽ bằng
//   mã) trên khay; khay_ruong là hộp phía trên khay, rương chờ cao ChestH lơ lửng trong đó (MachineScene.TrayFloat nhấp nhô, bóng co nhạt);
//   chữ "(trống)" nằm phẳng mờ trên khay.
// Menu bố cục bản 2 gọi Apply ở cuối (sau hàng thanh dưới); menu này chạy lại riêng được.
using System.IO;
using PokiClash.UI;
using TMPro;
using UnityEditor;
using UnityEngine;
using UnityEngine.UI;

namespace PokiClash.EditorTools
{
    public static class MachineV5Menu
    {
        const string MachinePath = "Assets/04 Prefabs/Screens/Machine.prefab";
        const string BlockPath = "Canvas/An toan/Khung/Noi dung/khoi_may";
        const string Dir = "Assets/03 Art/Pachinko/";
        static string DoPath => Path.GetFullPath(Path.Combine(Application.dataPath, "../ArtGen/Pachinko/v5/refs/v5_do.json"));
        // chữ nằm phẳng: co dọc; rương chờ cao ChestH, tâm cao hơn tâm khay ChestLift (đáy rương lơ lửng trên mặt khay)
        const float FlatK = 0.5f, EmptyFont = 46, ChestH = 104, ChestLift = 68;
        // tấm cược to hơn tấm vẽ sẵn (người dùng 2026-12-04 lượt 2: "ô x1 x2.. làm to hơn đi"): phóng BetScale quanh tâm dời phải BetShiftX
        // (ảnh tấm cắt từ bàn nên che kín tấm vẽ; trái còn cách cột, phải còn cách vành nút bấm); chữ "×N" to, co dọc ít hơn cho dễ đọc
        const float BetScale = 1.22f, BetShiftX = 14, BetFlatK = 0.62f, BetFont = 96;
        static readonly Color Cream = new Color32(0xff, 0xf3, 0xc4, 0xff);

        [System.Serializable]
        sealed class BanBlock
        {
            public float[] bet_outer, bet_inner, tray_inner, socket_recess;
        }

        [System.Serializable]
        sealed class Do
        {
            public BanBlock ban_block;
        }

        [MenuItem("PokiClash/Prefab/Máy bi: bàn điều khiển bản 5 (cược, khay trên mặt bàn)", priority = 69)]
        public static void Build()
        {
            var root = PrefabUtility.LoadPrefabContents(MachinePath);
            try
            {
                if (!Apply(root)) return;
                PrefabUtility.SaveAsPrefabAsset(root, MachinePath);
                Debug.Log("[Máy bi] Bản 5: tấm cược, khay rương trên mặt bàn điều khiển trong " + MachinePath);
            }
            finally
            {
                PrefabUtility.UnloadPrefabContents(root);
            }
        }

        internal static bool Apply(GameObject root)
        {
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
            var d = File.Exists(DoPath) ? JsonUtility.FromJson<Do>(File.ReadAllText(DoPath))?.ban_block : null;
            var block = root.transform.Find(BlockPath) as RectTransform;
            var scene = root.GetComponent<MachineScene>();
            var bet = block ? block.Find("nut_cuoc") as RectTransform : null;
            var frame = block ? block.Find("khung_khay")?.GetComponent<Image>() : null;
            var khay = block ? block.Find("khay_ruong") as RectTransform : null;
            Sprite betS = S("pk_v5_cuoc"), shadowS = S("pk_v5_bong");
            if (d == null || d.bet_outer == null || d.tray_inner == null || !scene || !bet || !frame || !khay || !betS || !shadowS)
            {
                Debug.LogError("[Máy bi] Bản 5: thiếu số đo " + DoPath + " (py -3 -I ArtGen/Pachinko/v5/cat_v5.py ban), ảnh pk_v5_cuoc / pk_v5_bong, "
                    + "hoặc nut_cuoc / khung_khay / khay_ruong trong " + MachinePath + " (chạy menu bố cục bản 2 trước)");
                return false;
            }
            var so = new SerializedObject(scene);

            // ---- tấm cược ----
            Rect bo = R(d.bet_outer), bi = R(d.bet_inner);
            var betC = bo.center + new Vector2(BetShiftX, 0);
            bet.Place(new Vector2(0, 1), new Vector2(betC.x, -betC.y), bo.size * BetScale, new Vector2(0.5f, 0.5f));
            bet.localScale = Vector3.one;
            var art = bet.Find("hinh")?.GetComponent<Image>();
            if (art)
            {
                art.rectTransform.Stretch();
                art.sprite = betS;
                art.preserveAspect = false;
                art.color = Color.white;
                art.raycastTarget = true; // vùng chạm của nút là cả tấm
            }
            var lab = bet.Find("nhan")?.GetComponent<TextMeshProUGUI>();
            if (lab) Flat(lab, (bi.center - bo.center) * BetScale, new Vector2(bi.width, bi.height) * BetScale, BetFont, 1, BetFlatK, 1.6f);

            // ---- khay rương ----
            Rect ti = R(d.tray_inner);
            frame.sprite = null;
            frame.color = new Color(1, 1, 1, 0);
            frame.raycastTarget = false;
            frame.rectTransform.Place(new Vector2(0, 1), new Vector2(ti.center.x, -ti.center.y), ti.size, new Vector2(0.5f, 0.5f));
            var sh = block.Find("bong_ruong")?.GetComponent<Image>();
            if (!sh)
            {
                var go = new GameObject("bong_ruong", typeof(RectTransform), typeof(CanvasRenderer), typeof(Image));
                go.layer = block.gameObject.layer;
                go.transform.SetParent(block, false);
                sh = go.GetComponent<Image>();
            }
            sh.sprite = shadowS;
            sh.color = new Color(1, 1, 1, 0.85f);
            sh.raycastTarget = false;
            sh.rectTransform.Place(new Vector2(0, 1), new Vector2(ti.center.x, -(ti.center.y + 3)), new Vector2(ti.width * 0.6f, ti.height * 0.62f),
                new Vector2(0.5f, 0.5f));
            sh.gameObject.SetActive(false); // MachineScene.TrayFloat bật khi khay có rương
            // thứ tự vẽ: khung khay (vùng) → bóng → khay (rương)
            PutAfter(sh.transform, frame.transform);
            if (khay.GetSiblingIndex() < sh.transform.GetSiblingIndex()) PutAfter(khay, sh.transform);

            khay.Place(new Vector2(0, 1), new Vector2(ti.center.x, -(ti.center.y - ChestLift)), new Vector2(ti.width, ChestH * 1.3f),
                new Vector2(0.5f, 0.5f));
            khay.localScale = Vector3.one;
            var empty = so.FindProperty("p.trayEmpty").objectReferenceValue as GameObject;
            foreach (Transform c in khay)
            {
                if (!c.GetComponent<SketchButton>()) continue;
                var cr = (RectTransform)c;
                cr.anchorMin = cr.anchorMax = cr.pivot = new Vector2(0.5f, 0.5f);
                cr.anchoredPosition = new Vector2(0, 6);
                cr.localScale = Vector3.one;
                var ic = c.GetComponentInChildren<ChestIcon>(true);
                // cỡ rương theo hình rương trong nút (ChestIcon vuông theo bề ngang rương): cao ChestH
                float h = ic ? ic.Rect.rect.width * (ic.transform.lossyScale.y / Mathf.Max(1e-4f, c.lossyScale.y)) : cr.rect.height;
                if (h > 1) cr.localScale = Vector3.one * (ChestH / h);
            }
            if (empty)
            {
                var et = empty.GetComponent<TextMeshProUGUI>();
                // chữ "(trống)" nằm phẳng mờ trên khay: con của khay_ruong nên dời về đúng tâm khay
                if (et) Flat(et, new Vector2(0, ChestLift), new Vector2(ti.width, ti.height), EmptyFont, 0.55f);
            }

            SetRef(so, "p.trayShadow", sh);
            so.ApplyModifiedPropertiesWithoutUndo();
            return true;
        }

        // chữ nằm phẳng trên mặt bàn: hộp cao gấp room/k lần lòng tấm, co dọc k; off = tâm lòng so với tâm cha (y xuống). room > 1: hộp cao hơn
        // lòng (dòng chữ TMP cao hơn nét số nhiều) để cỡ tự co không bóp chữ nhỏ lại
        static void Flat(TextMeshProUGUI t, Vector2 off, Vector2 size, float font, float alpha, float k = FlatK, float room = 1)
        {
            var r = t.rectTransform;
            r.anchorMin = r.anchorMax = r.pivot = new Vector2(0.5f, 0.5f);
            r.anchoredPosition = new Vector2(off.x, -off.y);
            r.sizeDelta = new Vector2(size.x * 0.92f, size.y * room / k);
            r.localScale = new Vector3(1, k, 1);
            t.enableAutoSizing = true;
            t.fontSizeMin = font * 0.5f;
            t.fontSizeMax = font;
            t.fontSize = font;
            t.alignment = TextAlignmentOptions.Center;
            t.textWrappingMode = TextWrappingModes.NoWrap;
            t.margin = Vector4.zero;
            t.color = new Color(Cream.r, Cream.g, Cream.b, alpha);
            t.raycastTarget = false;
            var ol = Theme.Outlined(t.font, 0.28f);
            if (ol) t.fontSharedMaterial = ol;
        }

        // [x0, y0, x1, y1] px khối (y xuống) → Rect (x, y = góc trên trái, y xuống)
        static Rect R(float[] a) => new Rect(a[0], a[1], a[2] - a[0], a[3] - a[1]);

        static Sprite S(string name) => AssetDatabase.LoadAssetAtPath<Sprite>(Dir + name + ".png");

        static void SetRef(SerializedObject so, string path, Object v)
        {
            var pr = so.FindProperty(path);
            if (pr != null) pr.objectReferenceValue = v;
            else Debug.LogError("[Máy bi] MachineScene thiếu trường " + path);
        }

        static void PutAfter(Transform t, Transform target)
        {
            int i = target.GetSiblingIndex();
            t.SetSiblingIndex(t.GetSiblingIndex() > i ? i + 1 : i);
        }
    }
}

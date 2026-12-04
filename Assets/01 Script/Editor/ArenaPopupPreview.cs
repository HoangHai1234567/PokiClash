// Chụp xem trước ba hộp Đảo Đấu Trường bản 2 KHÔNG cần Play (người dùng tự test; nhiều phiên chung Unity): dựng bản sao prefab
// Dialogs/DauTruongBangVang, DauTruongQuay, DauTruongBuc dưới canvas + camera tạm trong preview scene, nhân dòng / thẻ mẫu, điền chữ mẫu,
// vẽ ra RenderTexture ở hai tỉ lệ màn. Tướng rig, ô thưởng (dựng lúc chạy) chỉ có khung giữ chỗ.
// Cờ Temp/arena_hop_preview.flag (Unity không Play, không biên dịch) hoặc menu "PokiClash/Thử/Đảo Đấu Trường/Hộp bản 2: chụp xem trước".
// Cờ Temp/arena_hop_build.flag: dựng lại prefab (ArenaPopupMenu.Build) rồi chụp. Ảnh Temp/PokiShots/arena_hop/<hộp>_<w>x<h>.png.
using System;
using System.IO;
using System.Linq;
using PokiClash.Core;
using PokiClash.UI;
using TMPro;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.UI;
using Object = UnityEngine.Object;

namespace PokiClash.EditorTools
{
    public static class ArenaPopupPreview
    {
        static string Dir => Path.GetFullPath(Path.Combine(Application.dataPath, "..", "Temp", "PokiShots", "arena_hop"));
        static readonly Vector2Int[] Sizes = { new Vector2Int(1080, 1920), new Vector2Int(1080, 2340) };
        const string TilePath = "Assets/04 Prefabs/Items/OThuong.prefab";

        static ArtLibrary art;
        static Sprite Emb(int k) => art ? art.Get("arena_hang_" + (k + 1)) : null;

        [MenuItem("PokiClash/Thử/Đảo Đấu Trường/Hộp bản 2: chụp xem trước (không Play)", priority = 170)]
        public static void ShootAll()
        {
            Directory.CreateDirectory(Dir);
            foreach (var f in Directory.GetFiles(Dir, "*.png")) File.Delete(f);
            art = AssetDatabase.FindAssets("t:ArtLibrary").Select(g => AssetDatabase.LoadAssetAtPath<ArtLibrary>(AssetDatabase.GUIDToAssetPath(g))).FirstOrDefault(a => a);
            var ua = AssetDatabase.FindAssets("t:UiAssets").FirstOrDefault();
            if (ua != null) Theme.Init(AssetDatabase.LoadAssetAtPath<UiAssets>(AssetDatabase.GUIDToAssetPath(ua)));
            foreach (var s in Sizes)
            {
                Shoot("DauTruongBangVang", "bang_vang", s, FillHall);
                Shoot("DauTruongQuay", "quay", s, FillShop);
                Shoot("DauTruongBuc", "buc", s, FillPodium);
            }
            Debug.Log("[Hộp Đấu Trường xem trước] " + Dir);
        }

        static Transform Find(Transform root, string name) => root.GetComponentsInChildren<Transform>(true).FirstOrDefault(t => t.name == name);

        static void Label(Transform root, string name, string text)
        {
            var t = Find(root, name)?.GetComponent<TextMeshProUGUI>();
            if (t) t.text = text;
        }

        static void On(Transform root, string name, bool on)
        {
            var t = Find(root, name);
            if (t) t.gameObject.SetActive(on);
        }

        static Sprite[] Faces() =>
            AssetDatabase.FindAssets("t:Sprite", new[] { "Assets/03 Art/HeroCards/Resources/HeroCards" }).Skip(3).Take(12)
                .Select(g => AssetDatabase.LoadAssetAtPath<Sprite>(AssetDatabase.GUIDToAssetPath(g))).Where(s => s).ToArray();

        // khung giữ chỗ tướng (rig chỉ hiện lúc chạy)
        static void Ghost(Transform parent, Vector3 stand)
        {
            var go = new GameObject("_tuong_mau", typeof(RectTransform), typeof(Image));
            go.transform.SetParent(parent, false);
            var rt = (RectTransform)go.transform;
            rt.anchorMin = rt.anchorMax = new Vector2(0.5f, 1);
            rt.pivot = new Vector2(0.5f, 0);
            rt.anchoredPosition = new Vector2(stand.x, stand.y);
            rt.sizeDelta = new Vector2(stand.z * 0.8f, stand.z);
            go.GetComponent<Image>().color = new Color(0.4f, 1f, 0.6f, 0.35f);
        }

        // ô thưởng thô trong prefab còn bật nhãn góc / góc mảnh / huy hiệu chủ; lúc chạy RewardTile.Base tắt chúng, ở đây tắt bằng phản chiếu
        static void Clean(GameObject tile)
        {
            var rt = tile ? tile.GetComponent<RewardTile>() : null;
            var f = typeof(RewardTile).GetField("p", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance);
            if (!rt || f == null) return;
            object parts = f.GetValue(rt);
            foreach (var n in new[] { "tagBg", "corner", "owner", "ownerBadge", "ownerFace", "hero" })
            {
                var g = parts.GetType().GetField(n)?.GetValue(parts) as Component;
                if (g) g.gameObject.SetActive(false);
            }
        }

        static void Tiles(Transform row, int n)
        {
            var tile = AssetDatabase.LoadAssetAtPath<GameObject>(TilePath);
            if (!row || !tile) return;
            for (int i = 0; i < n; i++) Clean(Object.Instantiate(tile, row, false));
        }

        static void FillHall(Transform root)
        {
            Label(root, "ten", "Bảng vàng");
            var zone = Find(root, "buc");
            float[] xs = { 0, -292, 292 }, hs = { 244, 200, 180 }, hh = { 205, 185, 175 };
            for (int i = 0; i < 3; i++)
            {
                Label(root, "ten_" + (i + 1), new[] { "HoangLong99", "Łukasz", "Player90127" }[i]);
                Ghost(zone, new Vector3(xs[i], -600 + hs[i] - 34, hh[i]));
            }
            var faces = Faces();
            var list = Find(root, "danh_sach");
            var tpl = Find(list, "dong_mau");
            string[] names = { "Bank", "Tũn", "Player90127", "Łukasz", "Bạn", "Lupita", "lol", "Ethan W", "HoangLong99" };
            for (int i = 0; i < names.Length; i++)
            {
                var r = Object.Instantiate(tpl.gameObject, list, false).transform;
                r.gameObject.SetActive(true);
                Label(r, "hang", (i + 4).ToString());
                Label(r, "ten", names[i]);
                Label(r, "bac", i < 3 ? "Bạc" : "Đồng");
                Label(r, "cup", (232 - i * 14).ToString());
                var em = Find(r, "huy_hieu")?.GetComponent<Image>();
                if (em) em.sprite = Emb(i < 3 ? 1 : 0);
                var face = Find(r, "mat")?.GetComponent<Image>();
                if (face && faces.Length > 0)
                {
                    face.sprite = faces[i % faces.Length];
                    face.rectTransform.sizeDelta = new Vector2(74, 92.5f);
                    face.rectTransform.anchoredPosition = new Vector2(0, -18.5f * 0.4f);
                }
                On(r, "chan_dung", false);
                bool me = names[i] == "Bạn";
                On(r, "vien_sang", me);
                On(r, "nhan_ban", me);
                var plate = Find(r, "tam")?.GetComponent<Image>();
                if (plate) plate.color = me ? Theme.Hex("#2f6a4e") : i % 2 == 0 ? Theme.Hex("#3a3468") : Theme.Hex("#332e5c");
            }
            var mine = Find(root, "dong_cua_ban");
            if (mine)
            {
                Label(mine, "hang", "8");
                Label(mine, "ten", "Bạn");
                Label(mine, "bac", "Đồng");
                On(mine, "vien_sang", true);
                On(mine, "nhan_ban", true);
                var plate = Find(mine, "tam")?.GetComponent<Image>();
                if (plate) plate.color = Theme.Hex("#2f6a4e");
                var face = Find(mine, "mat")?.GetComponent<Image>();
                if (face && faces.Length > 0)
                {
                    face.sprite = faces[0];
                    face.rectTransform.sizeDelta = new Vector2(74, 92.5f);
                    face.rectTransform.anchoredPosition = new Vector2(0, -18.5f * 0.4f);
                }
                On(mine, "chan_dung", false);
            }
        }

        static void FillShop(Transform root)
        {
            Label(root, "ten", "Quầy đổi xu");
            var grid = root.GetComponentsInChildren<GridLayoutGroup>(true).First(g => g.name == "luoi").transform;
            var tpl = Find(grid, "the_mau");
            var hues = new[] { ShopHue.Grape, ShopHue.Sunset, ShopHue.Sky, ShopHue.Berry, ShopHue.Mint, ShopHue.Sky };
            string[] names = { "Meteoroth", "Kilnguard", "Langurai", "Đá tiến hóa", "Đá tiềm năng", "Đá tinh" };
            string[] prices = { "60", "60", "60", "150", "40", "200" };
            for (int i = 0; i < 6; i++)
            {
                var c = Object.Instantiate(tpl.gameObject, grid, false).transform;
                c.gameObject.SetActive(true);
                bool gone = i == 2;
                var h = gone ? hues[i].Dim() : hues[i];
                var bg = Find(c, "nen")?.GetComponent<Image>();
                if (bg) bg.color = h.fill;
                var rays = Find(c, "sao_no")?.GetComponent<Image>();
                if (rays) rays.color = new Color(h.rays.r, h.rays.g, h.rays.b, gone ? 0.35f : 0.9f);
                Label(c, "ten", names[i]);
                Label(c, "chu", gone ? "HẾT" : "3/4");
                var box = Find(c, "o_mon") as RectTransform;
                var tile = AssetDatabase.LoadAssetAtPath<GameObject>(TilePath);
                if (box && tile)
                {
                    var t = (RectTransform)Object.Instantiate(tile, box, false).transform;
                    Clean(t.gameObject);
                    t.anchorMin = t.anchorMax = t.pivot = new Vector2(0.5f, 0.5f);
                    float k = box.rect.width / RewardTile.Frame;
                    t.localScale = new Vector3(k, k, 1);
                    t.anchoredPosition = new Vector2(0, -(RewardTile.H - RewardTile.Frame) / 2f * k);
                }
                On(c, "het", gone);
                On(c, "hang_moi", gone);
                On(c, "nut_gia", !gone);
                var buy = Find(c, "nut_gia")?.GetComponent<SketchButton>();
                if (buy && buy.Label) buy.Label.text = prices[i];
                if (buy && i == 5)
                {
                    buy.SetColor(Theme.Hex("#8f94ad"));
                    buy.Label.color = Theme.Hex("#ff6b6b");
                }
            }
        }

        static void FillPodium(Transform root)
        {
            Label(root, "ten", "Bục vinh quang");
            var list = Find(root, "danh_sach");
            var claim = Find(list, "qua_mua_truoc");
            if (claim)
            {
                claim.gameObject.SetActive(true);
                Tiles(Find(claim, "o_thuong"), 2);
                var b = Find(claim, "nhan")?.GetComponent<SketchButton>();
                if (b && b.Label) b.Label.text = "NHẬN";
            }
            var tpl = Find(list, "dong_mau");
            var head = Find(list, "dai_thuong_hang");
            string[] names = { "Đồng", "Bạc", "Vàng", "Bạch Kim", "Kim Cương", "Cao Thủ", "Huyền Thoại" };
            int[] pts = { 0, 200, 500, 900, 1400, 2000, 2700 };
            int[] nt = { 1, 2, 2, 3, 4, 4, 4 };
            int tier = 1, n = names.Length;
            for (int k = n - 1; k >= 0; k--)
            {
                var r = Object.Instantiate(tpl.gameObject, list, false).transform;
                r.gameObject.SetActive(true);
                var em = Find(r, "huy_hieu")?.GetComponent<Image>();
                if (em) em.sprite = Emb(k);
                var t = Find(r, "ten")?.GetComponent<TextMeshProUGUI>();
                if (t)
                {
                    t.text = names[k];
                    t.color = ArenaUi.TierColor(k);
                }
                Label(r, "phu", pts[k] >= 1000 ? (pts[k] / 1000f).ToString("0.#") + "k+" : pts[k] + "+");
                On(r, "truc_tren", k < n - 1);
                On(r, "truc_duoi", k > 0);
                var up = Find(r, "truc_tren")?.GetComponent<Image>();
                if (up) up.color = k < tier ? Theme.Hex("#ffd24a") : Theme.Hex("#2a2550");
                var down = Find(r, "truc_duoi")?.GetComponent<Image>();
                if (down) down.color = k <= tier ? Theme.Hex("#ffd24a") : Theme.Hex("#2a2550");
                bool cur = k == tier;
                On(r, "vien_sang", cur);
                On(r, "nhan_ban", cur);
                On(r, "da_qua", k < tier);
                var plate = Find(r, "tam")?.GetComponent<Image>();
                if (plate) plate.color = cur ? Theme.Hex("#4a3f86") : Theme.Hex("#342f5e");
                Tiles(Find(r, "o_thuong"), nt[k]);
            }
            if (head) head.SetAsLastSibling();
            for (int i = 0; i < 3; i++)
            {
                var r = Object.Instantiate(tpl.gameObject, list, false).transform;
                r.gameObject.SetActive(true);
                var em = Find(r, "huy_hieu")?.GetComponent<Image>();
                if (em)
                {
                    em.sprite = art ? art.Icon("trophy") : null;
                    em.color = Color.Lerp(ArenaUi.PlaceColor[i], Color.white, i == 0 ? 0.6f : 0.15f);
                }
                Label(r, "ten", new[] { "Hạng 1 cuối mùa", "Top 3 cuối mùa", "Top 10 cuối mùa" }[i]);
                Label(r, "phu", "Thêm vào quà bậc");
                On(r, "icon_cup", false);
                On(r, "truc_tren", false);
                On(r, "truc_duoi", false);
                On(r, "vien_sang", false);
                On(r, "nhan_ban", false);
                On(r, "da_qua", false);
                Tiles(Find(r, "o_thuong"), 1);
            }
        }

        static void Shoot(string prefabName, string tag, Vector2Int size, Action<Transform> fill)
        {
            var prefab = AssetDatabase.LoadAssetAtPath<GameObject>($"Assets/04 Prefabs/Dialogs/{prefabName}.prefab");
            if (!prefab)
            {
                Debug.LogWarning("[Hộp Đấu Trường xem trước] thiếu prefab " + prefabName);
                return;
            }
            var rt = new RenderTexture(size.x, size.y, 24);
            var scene = EditorSceneManager.NewPreviewScene();
            var holder = new GameObject("_xem_hop_dt");
            SceneManager.MoveGameObjectToScene(holder, scene);
            try
            {
                var cam = new GameObject("cam").AddComponent<Camera>();
                cam.transform.SetParent(holder.transform, false);
                cam.scene = scene;
                cam.orthographic = true;
                cam.orthographicSize = 10;
                cam.nearClipPlane = 0.1f;
                cam.farClipPlane = 1000;
                cam.clearFlags = CameraClearFlags.SolidColor;
                cam.backgroundColor = new Color(0.45f, 0.62f, 0.7f); // giả nền đảo phía sau
                cam.targetTexture = rt;
                cam.cullingMask = ~0;
                var cgo = new GameObject("canvas", typeof(RectTransform), typeof(Canvas), typeof(CanvasScaler));
                cgo.layer = LayerMask.NameToLayer("UI");
                cgo.transform.SetParent(holder.transform, false);
                var canvas = cgo.GetComponent<Canvas>();
                canvas.renderMode = RenderMode.ScreenSpaceCamera;
                canvas.worldCamera = cam;
                canvas.planeDistance = 100;
                var scaler = cgo.GetComponent<CanvasScaler>();
                scaler.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize;
                scaler.referenceResolution = new Vector2(PokiCanvas.RefW, PokiCanvas.RefH);
                scaler.screenMatchMode = CanvasScaler.ScreenMatchMode.MatchWidthOrHeight;
                scaler.matchWidthOrHeight = (float)size.x / size.y > PokiCanvas.RefW / PokiCanvas.RefH + 0.001f ? 1f : 0f;
                var go = Object.Instantiate(prefab, cgo.transform, false);
                foreach (var t in go.GetComponentsInChildren<Transform>(true)) t.gameObject.layer = cgo.layer;
                Canvas.ForceUpdateCanvases();
                fill(go.transform);
                foreach (var lg in go.GetComponentsInChildren<LayoutGroup>(true))
                    LayoutRebuilder.ForceRebuildLayoutImmediate((RectTransform)lg.transform);
                Canvas.ForceUpdateCanvases();
                foreach (var t in go.GetComponentsInChildren<TextMeshProUGUI>(true)) t.ForceMeshUpdate();
                cam.Render();
                var prev = RenderTexture.active;
                RenderTexture.active = rt;
                var tex = new Texture2D(size.x, size.y, TextureFormat.RGB24, false);
                tex.ReadPixels(new Rect(0, 0, size.x, size.y), 0, 0);
                tex.Apply();
                RenderTexture.active = prev;
                File.WriteAllBytes(Path.Combine(Dir, $"{tag}_{size.x}x{size.y}.png"), tex.EncodeToPNG());
                Object.DestroyImmediate(tex);
            }
            catch (Exception e)
            {
                Debug.LogError("[Hộp Đấu Trường xem trước] " + prefabName + ": " + e);
            }
            finally
            {
                Object.DestroyImmediate(holder);
                EditorSceneManager.ClosePreviewScene(scene);
                rt.Release();
                Object.DestroyImmediate(rt);
            }
        }

        static double next;

        [InitializeOnLoadMethod]
        static void Hook() => EditorApplication.update += Poll;

        static void Poll()
        {
            if (EditorApplication.timeSinceStartup < next) return;
            next = EditorApplication.timeSinceStartup + 1;
            if (EditorApplication.isCompiling || EditorApplication.isUpdating || EditorApplication.isPlayingOrWillChangePlaymode) return;
            var build = Path.GetFullPath(Path.Combine(Application.dataPath, "../Temp/arena_hop_build.flag"));
            if (File.Exists(build))
            {
                File.Delete(build);
                ArenaPopupMenu.Build();
                ShootAll();
                return;
            }
            var flag = Path.GetFullPath(Path.Combine(Application.dataPath, "../Temp/arena_hop_preview.flag"));
            if (File.Exists(flag))
            {
                File.Delete(flag);
                ShootAll();
            }
        }
    }
}

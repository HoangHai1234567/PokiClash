// Màn Đảo Đấu Trường (ArenaScene, GD_Claude/40_DaoDauTruong_PvP.md mục 5). Menu "PokiClash/Prefab/Đảo Đấu Trường/Đảo: dựng màn" (chạy lại được):
// - hình: đảo một lớp 03 Art/Arena/arena_dao.png (2048 x 1365, nước trong suốt; ArtGen/Arena/xu_ly.py từ ảnh gen Magnific), khung công
//   trình + chỗ tàu đậu trong arena_art.json (px ảnh, gốc trên trái);
// - Screens/Arena: lần đầu chép từ Screens/Casino (giữ canvas, khung, vùng nội dung), thay CasinoScene bằng ArenaScene; nền: biển chung
//   (SeaWorld.mat, SeaAnchor như sảnh / Nhà / Casino để chuyến tàu nối liền), ảnh đảo bọc lớp kéo (HubPan, kéo + phóng nhẹ), vành mây rời
//   (CloudRing), con tàu ở bến nam (ShipBuild.Pier), sáng tối theo giờ (DayNight), điểm chạm (prefab Items/DiemCasino của đảo Casino) theo
//   khung công trình; giao diện: lớp giao_dien_dao trống (chuyến tàu ẩn / hiện);
// - rồi ArenaIsleMenu.Apply: sóng bờ, ảnh đảo lắc (cờ, dừa, vật treo), lửa đuốc lập loè, hải âu / sóng / lấp lánh, cửa vòm sáng đêm;
// - scene Assets/00 Scenes/Arena.unity và Build Settings.
// Chạy không cần bấm (nhiều phiên chung Unity): Temp/arena_build.flag → biên dịch xong, không Play thì dựng đảo, sân đấu, hộp danh sách,
// vá kệ sảnh (ArenaFightMenu.BuildAll), rồi xoá cờ.
using System.Collections.Generic;
using System.IO;
using System.Linq;
using PokiClash.Core;
using PokiClash.UI;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.UI;

namespace PokiClash.EditorTools
{
    public static class ArenaSceneMenu
    {
        const string ScreenPath = "Assets/04 Prefabs/Screens/Arena.prefab";
        const string BaseScreenPath = "Assets/04 Prefabs/Screens/Casino.prefab";
        const string SpotPath = "Assets/04 Prefabs/Items/DiemCasino.prefab";
        const string ScenePath = "Assets/00 Scenes/Arena.unity";
        const string ArtDir = "Assets/03 Art/Arena/";
        const string BasePath = ArtDir + "arena_dao.png";
        const string ArtJson = ArtDir + "arena_art.json";
        const string SeaMat = "Assets/Resources/SeaWorld.mat";
        const string SeaTile = "Assets/03 Art/Islands/sanh_bien.png";
        const string GlowItemPath = "Assets/04 Prefabs/Items/HinhDong.prefab";
        const float ZoomMin = 0.85f, ZoomMax = 1.3f, ShipScale = 0.9f, ShipSpeed = 520;
        static readonly Color Sea = new Color(8 / 255f, 222 / 255f, 251 / 255f);

        // điểm chạm (thứ tự ArenaScene.Ids) → khung công trình trong arena_art.json
        static readonly string[] Spots = { "dau_truong", "bang_vang", "buc_vinh_quang", "quay_xu", "san_tap" };

        static T Load<T>() where T : Object =>
            AssetDatabase.FindAssets("t:" + typeof(T).Name).Select(g => AssetDatabase.LoadAssetAtPath<T>(AssetDatabase.GUIDToAssetPath(g))).FirstOrDefault(a => a);

        sealed class Art
        {
            public Sprite baseSprite;
            public float w, h;
            public Vector2 dock;
            public Vector2[] south = new Vector2[0];
            public Dictionary<string, Vector4> rects = new Dictionary<string, Vector4>();
        }

        static Sprite LoadSprite(string path, int max)
        {
            AssetDatabase.ImportAsset(path);
            var ti = AssetImporter.GetAtPath(path) as TextureImporter;
            if (ti && (ti.textureType != TextureImporterType.Sprite || ti.maxTextureSize < max))
            {
                ti.textureType = TextureImporterType.Sprite;
                ti.spriteImportMode = SpriteImportMode.Single;
                ti.maxTextureSize = Mathf.Max(ti.maxTextureSize, max);
                ti.SaveAndReimport();
            }
            return AssetDatabase.LoadAssetAtPath<Sprite>(path);
        }

        static Art ImportArt()
        {
            if (!File.Exists(ArtJson) || !File.Exists(BasePath))
            {
                Debug.LogError("[Đảo Đấu Trường] Thiếu " + ArtJson + " hoặc " + BasePath + " (chạy ArtGen/Arena/xu_ly.py).");
                return null;
            }
            var meta = J.Obj(MiniJson.Parse(File.ReadAllText(ArtJson)));
            var art = new Art { baseSprite = LoadSprite(BasePath, 2048), w = (float)J.Num(meta, "w"), h = (float)J.Num(meta, "h") };
            foreach (var kv in J.Obj(meta, "items"))
            {
                var o = J.Obj(kv.Value);
                art.rects[kv.Key] = new Vector4((float)J.Num(o, "x0"), (float)J.Num(o, "y0"), (float)J.Num(o, "x1"), (float)J.Num(o, "y1"));
            }
            var dk = J.Arr(meta, "dock");
            if (dk.Count == 2) art.dock = new Vector2((float)(double)dk[0], (float)(double)dk[1]);
            art.south = J.Arr(meta, "south").Select(x => J.Arr(x)).Where(p => p.Count == 2).Select(p => new Vector2((float)(double)p[0], (float)(double)p[1])).ToArray();
            return art;
        }

        static void Anchor(RectTransform rt, Art art, Vector4 r)
        {
            rt.anchorMin = new Vector2(r.x / art.w, 1 - r.w / art.h);
            rt.anchorMax = new Vector2(r.z / art.w, 1 - r.y / art.h);
            rt.offsetMin = rt.offsetMax = Vector2.zero;
            rt.pivot = new Vector2(0.5f, 0.5f);
        }

        // mây không che công trình (như đảo Casino): đẩy ra xa tâm đảo, đẩy quá xa vẫn đè thì bỏ
        static Image[] KeepClear(Image[] clouds, Art art)
        {
            var blocks = art.rects.Values.Select(r => new Rect(r.x - 24, r.y - 24, r.z - r.x + 48, r.w - r.y + 48)).ToList();
            var center = new Vector2(art.w / 2f, art.h / 2f);
            var kept = new List<Image>();
            foreach (var c in clouds)
            {
                var rt = c.rectTransform;
                var a = rt.anchoredPosition;
                var p = new Vector2(a.x + art.w / 2f, art.h / 2f - a.y);
                var size = rt.sizeDelta * 0.78f;
                var dir = p - center;
                dir = dir.sqrMagnitude < 1 ? Vector2.down : dir.normalized;
                bool Hit(Vector2 q) => blocks.Any(b => b.Overlaps(new Rect(q - size / 2, size)));
                int step = 0;
                while (Hit(p) && step < 45)
                {
                    p += dir * 20;
                    step++;
                }
                if (Hit(p))
                {
                    Object.DestroyImmediate(c.gameObject);
                    continue;
                }
                rt.anchoredPosition = new Vector2(p.x - art.w / 2f, art.h / 2f - p.y);
                kept.Add(c);
            }
            for (int i = 0; i < kept.Count; i++) kept[i].name = "may_" + i;
            return kept.ToArray();
        }

        // dựng lại vành mây (con của layer) không dựng lại cả màn (menu "Mây rìa" / "Mây mềm"): vành dày theo may_ria_dao.json (người dùng
        // 2026-12-04: "làm mây che thêm phần ngoài rìa này"), chưa có thì một hàng như Build. Chỉ đọc arena_art.json, không nhập lại ảnh.
        internal static Image[] RebuildClouds(RectTransform layer)
        {
            var rim = MayMemMenu.IsleRim(layer, "arena");
            if (rim != null) return rim;
            if (!File.Exists(ArtJson))
            {
                Debug.LogError("[Đảo Đấu Trường] Thiếu " + ArtJson + ": không dựng lại được vành mây.");
                return null;
            }
            var meta = J.Obj(MiniJson.Parse(File.ReadAllText(ArtJson)));
            var art = new Art { w = (float)J.Num(meta, "w"), h = (float)J.Num(meta, "h") };
            foreach (var kv in J.Obj(meta, "items"))
            {
                var o = J.Obj(kv.Value);
                art.rects[kv.Key] = new Vector4((float)J.Num(o, "x0"), (float)J.Num(o, "y0"), (float)J.Num(o, "x1"), (float)J.Num(o, "y1"));
            }
            var dk = J.Arr(meta, "dock");
            if (dk.Count == 2) art.dock = new Vector2((float)(double)dk[0], (float)(double)dk[1]);
            return KeepClear(HomeSceneMenu.BuildClouds(layer, new Vector2(art.w, art.h), art.dock.x), art);
        }

        [MenuItem("PokiClash/Prefab/Đảo Đấu Trường/Đảo: dựng màn", priority = 80)]
        public static void Build()
        {
            var assets = Load<UiAssets>();
            if (!assets)
            {
                Debug.LogError("[Đảo Đấu Trường] Không thấy UiAssets.");
                return;
            }
            Theme.Init(assets);
            var art = ImportArt();
            if (art == null) return;
            var spot = AssetDatabase.LoadAssetAtPath<GameObject>(SpotPath)?.GetComponent<CasinoSpot>();
            if (!spot)
            {
                Debug.LogError("[Đảo Đấu Trường] Thiếu " + SpotPath + " (dựng đảo Casino trước).");
                return;
            }
            if (!BuildScreen(art, spot)) return;
            ArenaIsleMenu.Apply(); // sóng bờ, phần động, đèn đêm (dựng lại màn thì gắn lại)
            MakeScene();
            AssetDatabase.SaveAssets();
            Debug.Log("[Đảo Đấu Trường] Đã dựng " + ScreenPath + ", " + ScenePath);
        }

        static bool BuildScreen(Art art, CasinoSpot spotPrefab)
        {
            if (!File.Exists(ScreenPath))
            {
                if (!AssetDatabase.CopyAsset(BaseScreenPath, ScreenPath))
                {
                    Debug.LogError("[Đảo Đấu Trường] Không chép được " + BaseScreenPath + " sang " + ScreenPath);
                    return false;
                }
                AssetDatabase.ImportAsset(ScreenPath);
            }
            var root = PrefabUtility.LoadPrefabContents(ScreenPath);
            try
            {
                root.name = "Arena";
                RectTransform Find(string n) => root.GetComponentsInChildren<RectTransform>(true).FirstOrDefault(t => t.name == n);
                var scene = root.GetComponent<ArenaScene>();
                RectTransform content;
                if (!scene)
                {
                    var old = root.GetComponent<SceneRoot>();
                    PokiCanvas view = null;
                    content = null;
                    if (old)
                    {
                        var so = new SerializedObject(old);
                        view = so.FindProperty("view").objectReferenceValue as PokiCanvas;
                        content = so.FindProperty("content").objectReferenceValue as RectTransform;
                        Object.DestroyImmediate(old);
                    }
                    scene = root.AddComponent<ArenaScene>();
                    scene.SetupView(view ? view : root.GetComponentInChildren<PokiCanvas>(true), content);
                }
                else content = scene.Content;
                var nen = root.transform.Find("Canvas/Nen") as RectTransform;
                var khung = Find("khung_anh");
                var safe = root.transform.Find("Canvas/An toan/Khung") as RectTransform;
                if (!nen || !khung || !safe)
                {
                    Debug.LogError("[Đảo Đấu Trường] Screens/Arena thiếu Canvas/Nen, khung_anh hoặc Canvas/An toan/Khung.");
                    return false;
                }
                foreach (Transform c in nen) c.gameObject.SetActive(c == khung || c.name == "nen_hai_ben");
                if (Find("nen_hai_ben")?.GetComponent<Image>() is Image si)
                {
                    si.sprite = null;
                    si.color = Sea;
                    si.raycastTarget = false;
                }
                if (khung.GetComponent<Image>() is Image ki)
                {
                    ki.sprite = null;
                    ki.color = Sea;
                }

                var frame = Find("anh_nen_arena") ?? Find("anh_nen_casino");
                var keo = Find("keo");
                if (!frame || !keo)
                {
                    Debug.LogError("[Đảo Đấu Trường] Screens/Arena thiếu keo / anh_nen_casino (chép lại từ Screens/Casino: xoá Screens/Arena rồi dựng lại).");
                    return false;
                }
                frame.name = "anh_nen_arena";
                frame.gameObject.SetActive(true);
                HomeSceneMenu.At(frame, new Vector2(0.5f, 1), new Vector2(0, -SceneRoot.BarHeight - art.h / 2), new Vector2(art.w, art.h), new Vector2(0.5f, 0.5f));
                var frameImg = frame.GetComponent<Image>();
                Theme.SetSprite(frameImg, null);
                frameImg.color = new Color(1, 1, 1, 0);
                frameImg.raycastTarget = true;
                foreach (Transform c in frame.Cast<Transform>().ToList()) Object.DestroyImmediate(c.gameObject);

                // biển chung (một mặt nước với sảnh, Nhà, Casino, chuyến tàu) + đảo
                var seaMat = AssetDatabase.LoadAssetAtPath<Material>(SeaMat);
                var seaImg = HomeSceneMenu.Img(frame, "bien", AssetDatabase.LoadAssetAtPath<Sprite>(SeaTile), Color.white);
                seaImg.type = Image.Type.Simple;
                seaImg.raycastTarget = false;
                HomeSceneMenu.Fill(seaImg.rectTransform);
                seaImg.rectTransform.offsetMin = new Vector2(-8000, -8000);
                seaImg.rectTransform.offsetMax = new Vector2(8000, 8000);
                if (seaMat) seaImg.material = seaMat;
                else Debug.LogWarning("[Đảo Đấu Trường] Chưa có " + SeaMat + " (menu Biển chung): biển đảo chưa nối liền chuyến tàu.");
                var landImg = HomeSceneMenu.Img(frame, "dat", art.baseSprite, Color.white);
                HomeSceneMenu.Fill(landImg.rectTransform);

                var pan = khung.GetComponent<HubPan>() ?? khung.gameObject.AddComponent<HubPan>();
                pan.Setup(keo, new Vector2((art.w - 1080) / 2f / 1080f, 0f));
                pan.SetPads(0, 80);
                pan.SetZoom(ZoomMin, ZoomMax);
                var anchor = frame.GetComponent<SeaAnchor>() ?? frame.gameObject.AddComponent<SeaAnchor>();
                anchor.SetMap(keo);

                // mây vành rời, chừa lối ở bến tàu
                var clouds = HomeSceneMenu.Fill(HomeSceneMenu.Node(frame, "may", typeof(CanvasGroup)));
                var cg = clouds.GetComponent<CanvasGroup>();
                cg.blocksRaycasts = false;
                cg.interactable = false;
                Vector2 L(Vector2 px) => new Vector2(px.x - art.w / 2, art.h / 2 - px.y);
                var cloudImgs = MayMemMenu.IsleRim(clouds, "arena") ?? KeepClear(HomeSceneMenu.BuildClouds(clouds, new Vector2(art.w, art.h), art.dock.x), art);
                clouds.gameObject.AddComponent<CloudRing>().Setup(cloudImgs, 290);

                // bến tàu nam
                var south = art.south.Length > 0 ? art.south : new[] { art.dock + new Vector2(0, 160), art.dock + new Vector2(0, 600) };
                var pier = ShipBuild.Pier(frame, L(art.dock), Vector2.up, south.Select(L).ToArray(), null, ShipScale, ShipSpeed);

                // sáng tối theo giờ (lớp nhuộm phủ quá khung như đảo Casino)
                var dayRoot = HomeSceneMenu.Fill(HomeSceneMenu.Node(frame, "sang_toi"));
                dayRoot.offsetMin = new Vector2(-8000, -8000);
                dayRoot.offsetMax = new Vector2(8000, 8000);
                var mul = AssetDatabase.LoadAssetAtPath<Material>("Assets/03 Art/Islands/day_multiply.mat");
                var raysMat = AssetDatabase.LoadAssetAtPath<Material>("Assets/03 Art/Islands/day_rays.mat");
                var tint = HomeSceneMenu.Img(dayRoot, "nhuom", null, Color.white);
                HomeSceneMenu.Fill(tint.rectTransform);
                tint.material = mul;
                var rays = HomeSceneMenu.Img(dayRoot, "nang", null, new Color(1, 1, 1, 0));
                HomeSceneMenu.Fill(rays.rectTransform);
                rays.material = raysMat;
                var lamps = HomeSceneMenu.Fill(HomeSceneMenu.Node(dayRoot, "den_dao"));
                var dn = dayRoot.gameObject.AddComponent<DayNight>();
                dn.Setup(tint, rays, lamps, AssetDatabase.LoadAssetAtPath<GameObject>(GlowItemPath)?.GetComponent<Image>(),
                    AssetDatabase.LoadAssetAtPath<TextAsset>("Assets/03 Art/Islands/island_anim.json"), "arena", new Graphic[] { seaImg }, null);
                var dso = new SerializedObject(dn);
                var cArr = dso.FindProperty("clouds");
                if (cArr != null)
                {
                    cArr.arraySize = cloudImgs.Length;
                    for (int i = 0; i < cloudImgs.Length; i++) cArr.GetArrayElementAtIndex(i).objectReferenceValue = cloudImgs[i];
                    dso.ApplyModifiedPropertiesWithoutUndo();
                }

                // điểm chạm theo khung công trình
                var layer = HomeSceneMenu.Fill(HomeSceneMenu.Node(frame, "diem"));
                layer.SetAsLastSibling();
                var spots = new List<CasinoSpot>();
                foreach (var id in Spots)
                {
                    if (!art.rects.TryGetValue(id, out var r))
                    {
                        Debug.LogWarning("[Đảo Đấu Trường] arena_art.json thiếu khung " + id);
                        continue;
                    }
                    var c = ((GameObject)PrefabUtility.InstantiatePrefab(spotPrefab.gameObject, layer)).GetComponent<CasinoSpot>();
                    c.name = "diem_" + id;
                    c.SetId(id);
                    Anchor(c.Rt, art, r);
                    spots.Add(c);
                }

                foreach (Transform c in safe.Cast<Transform>().ToList())
                    if (c != content) Object.DestroyImmediate(c.gameObject);
                if (content)
                    foreach (Transform c in content.Cast<Transform>().ToList()) Object.DestroyImmediate(c.gameObject);
                var ui = HomeSceneMenu.Fill(HomeSceneMenu.Node(safe, "giao_dien_dao", typeof(CanvasGroup)));

                scene.Setup(spots.ToArray(), pier, pan, ui.GetComponent<CanvasGroup>());
                PrefabUtility.SaveAsPrefabAsset(root, ScreenPath);
                return true;
            }
            finally
            {
                PrefabUtility.UnloadPrefabContents(root);
            }
        }

        internal static void MakeScene(string scenePath, string screenPath, string id)
        {
            if (!File.Exists(scenePath))
            {
                var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Additive);
                var prev = SceneManager.GetActiveScene();
                SceneManager.SetActiveScene(scene);
                var screen = AssetDatabase.LoadAssetAtPath<GameObject>(screenPath);
                ((GameObject)PrefabUtility.InstantiatePrefab(screen)).name = id;
                SceneManager.SetActiveScene(prev);
                EditorSceneManager.SaveScene(scene, scenePath);
                EditorSceneManager.CloseScene(scene, true);
            }
            else
            {
                var scene = EditorSceneManager.OpenScene(scenePath, OpenSceneMode.Additive);
                foreach (var go in scene.GetRootGameObjects())
                    if (PrefabUtility.IsPartOfPrefabInstance(go))
                        PrefabUtility.RevertPrefabInstance(PrefabUtility.GetOutermostPrefabInstanceRoot(go), InteractionMode.AutomatedAction);
                EditorSceneManager.SaveScene(scene);
                EditorSceneManager.CloseScene(scene, true);
            }
            var list = EditorBuildSettings.scenes.ToList();
            if (list.All(x => x.path != scenePath))
            {
                list.Add(new EditorBuildSettingsScene(scenePath, true));
                EditorBuildSettings.scenes = list.ToArray();
            }
        }

        static void MakeScene() => MakeScene(ScenePath, ScreenPath, SceneIds.Arena);

        // ---------- cờ dựng (nhiều phiên chung Unity) ----------

        static string Flag => Path.GetFullPath(Path.Combine(Application.dataPath, "../Temp/arena_build.flag"));
        static double nextPoll;

        [InitializeOnLoadMethod]
        static void Hook() => EditorApplication.update += Poll;

        static void Poll()
        {
            if (EditorApplication.timeSinceStartup < nextPoll) return;
            nextPoll = EditorApplication.timeSinceStartup + 1;
            if (EditorApplication.isCompiling || EditorApplication.isUpdating || EditorApplication.isPlayingOrWillChangePlaymode) return;
            if (!File.Exists(Flag)) return;
            File.Delete(Flag);
            ArenaFightMenu.BuildAll();
        }
    }
}

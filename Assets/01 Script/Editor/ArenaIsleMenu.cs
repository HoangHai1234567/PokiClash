// Đảo Đấu Trường: nước, phần động, đèn đêm (người dùng 2026-11-30: "phần đảo đấu trường chưa có shader nước và nhìn hơi tĩnh, nhớ làm
// cả ngày/đêm như các đảo khác"). Menu "PokiClash/Prefab/Đảo Đấu Trường/Đảo: nước, phần động, đèn đêm" vá tại chỗ Screens/Arena (chạy lại
// được; ArenaSceneMenu.Build gọi lại sau khi dựng màn). Số liệu, ảnh: ArtGen/Arena/dao_dong/lam_dong.py -> 03 Art/Arena/dao/arena_dong.json.
// Trong khung ảnh đảo anh_nen_arena (lớp kéo HubPan), từ dưới lên:
// - bien (biển chung SeaWorld) -> bien_bo: sóng gần bờ như sảnh / Casino (ShoreWaveMenu.Patch, mặt nạ Baked/Shore/arena_bo.png; vật liệu
//   arena_bo.mat ô lát theo thế giới như SeaWorldMenu: _TileWorld 1, _TileTex sanh_bien); đêm tối xa bờ theo _PokiNight;
// - dat (ảnh đảo): vật liệu Baked/Arena/arena_lac.mat, shader PokiClash/UIIslandSway: cờ trên vành đấu trường bay, dừa lắc, băng rôn,
//   đuôi nơ bục, dải cờ, biển quầy, người rơm sân tập lắc (mặt nạ arena_lac.png, ảnh dữ liệu không nén);
// - va_lua: miếng vá nền dưới bốn ngọn đuốc (ngọn lửa thật vẽ ở tu_sang, lập loè không lộ ngọn tĩnh của ảnh gốc);
// - dong: IslandAnim khoá "arena" của arena_dong.json (sóng, lấp lánh trên biển / cúp / xu, gió cuộn, hải âu lượn, thuyền dập dềnh);
// - may, tàu, sang_toi (DayNight: nhuộm theo giờ, nắng, biển tối) như cũ;
// - tu_sang (ngay trên sang_toi, không bị nhuộm): cua (lòng cửa vòm + lòng cổng sáng ấm về đêm, UIIslandEmit dùng home_emit.mat như đèn
//   đêm Casino), hao_<i> (vùng sáng hai bậc quanh đuốc về đêm, UITorch kiểu đèn: màu Image g = 0), lua_<i> (ngọn đuốc, UIIslandFlame:
//   lập loè nhảy khung, đêm sáng thêm; màu Image r = hạt giống lệch nhịp);
// - diem (điểm chạm) vẫn trên cùng.
using System.Collections.Generic;
using System.IO;
using System.Linq;
using PokiClash.Core;
using PokiClash.UI;
using UnityEditor;
using UnityEngine;
using UnityEngine.UI;

namespace PokiClash.EditorTools
{
    public static class ArenaIsleMenu
    {
        const string ScreenPath = "Assets/04 Prefabs/Screens/Arena.prefab";
        const string IslePath = "Assets/03 Art/Arena/arena_dao.png";
        const string Dir = "Assets/03 Art/Arena/dao/";
        const string JsonPath = Dir + "arena_dong.json";
        const string MaskPath = "Assets/03 Art/Baked/Arena/arena_lac.png";
        const string SwayMatPath = "Assets/03 Art/Baked/Arena/arena_lac.mat";
        const string FlameMatPath = Dir + "arena_lua.mat";
        const string TorchMatPath = Dir + "arena_den.mat";
        const string EmitMatPath = "Assets/03 Art/Home/home_emit.mat";
        const string ShoreMatPath = "Assets/03 Art/Baked/Shore/arena_bo.mat";
        const string SeaTilePath = "Assets/03 Art/Islands/sanh_bien.png";
        const string ItemPath = "Assets/04 Prefabs/Items/HinhDong.prefab";
        // vùng sáng đuốc: bề ngang ô UITorch = HaloW lần chiều cao ngọn lửa (bán kính vòng ngoài 0,26 bề ngang), độ sáng (hub_torch 0,36)
        const float HaloW = 4.4f, HaloA = 0.3f, TorchAspect = 1.4f, LampCenter = 0.62f;
        static readonly Color EmitTint = new Color(1f, 0.9f, 0.72f); // phần sáng thêm của cửa vòm: vàng ấm

        static T Load<T>(string path) where T : Object => AssetDatabase.LoadAssetAtPath<T>(path);

        [MenuItem("PokiClash/Prefab/Đảo Đấu Trường/Đảo: nước, phần động, đèn đêm", priority = 81)]
        static void Menu()
        {
            if (Apply()) Debug.Log("[Đảo Đấu Trường] Đã gắn nước, phần động, đèn đêm vào " + ScreenPath);
            AssetDatabase.SaveAssets();
        }

        public static bool Apply()
        {
            var ui = AssetDatabase.FindAssets("t:UiAssets").Select(g => AssetDatabase.LoadAssetAtPath<UiAssets>(AssetDatabase.GUIDToAssetPath(g)))
                .FirstOrDefault(a => a);
            if (ui) Theme.Init(ui);
            AssetDatabase.ImportAsset(JsonPath, ImportAssetOptions.ForceUpdate);
            var json = Load<TextAsset>(JsonPath);
            if (!json)
            {
                Debug.LogError("[Đảo Đấu Trường] Thiếu " + JsonPath + " (chạy ArtGen/Arena/dao_dong/lam_dong.py).");
                return false;
            }
            var meta = J.Obj(MiniJson.Parse(json.text));
            float W = (float)J.Num(meta, "w", 2048), H = (float)J.Num(meta, "h", 1365);

            // ảnh đảo hiện 1:1 (2048): bản nhập cũ ép 1024 trên điện thoại (ArtImporter trước 2026-11-30) thì nhập lại theo luật mới
            if (AssetImporter.GetAtPath(IslePath) is TextureImporter isle && isle.GetPlatformTextureSettings("Android").maxTextureSize < 2048)
                AssetDatabase.ImportAsset(IslePath, ImportAssetOptions.ForceUpdate);

            // sóng gần bờ (lớp bien_bo ngay dưới ảnh đảo), ô lát biển theo thế giới như biển chung
            ShoreWaveMenu.Patch(ScreenPath, "arena_bo", "anh_nen_arena", "bien", "dat");
            var shore = Load<Material>(ShoreMatPath);
            var tile = Load<Texture2D>(SeaTilePath);
            if (shore && tile)
            {
                shore.SetFloat("_TileWorld", 1);
                shore.SetTexture("_TileTex", tile);
                EditorUtility.SetDirty(shore);
                AssetDatabase.SaveAssetIfDirty(shore);
            }
            else Debug.LogWarning("[Đảo Đấu Trường] Không có " + ShoreMatPath + " hoặc " + SeaTilePath + ": sóng bờ chưa nối biển chung.");

            var sway = SwayMat(meta, W, H);
            var flame = FlameMat(meta);
            var torch = TorchMat();
            var emit = Load<Material>(EmitMatPath);
            var item = Load<GameObject>(ItemPath) ? Load<GameObject>(ItemPath).GetComponent<Image>() : null;
            if (!sway || !flame || !torch)
            {
                Debug.LogError("[Đảo Đấu Trường] Thiếu shader PokiClash/UIIslandSway, UIIslandFlame, UITorch hoặc mặt nạ " + MaskPath);
                return false;
            }
            if (!emit) Debug.LogWarning("[Đảo Đấu Trường] Thiếu " + EmitMatPath + " (dựng màn Nhà trước): cửa vòm chưa sáng đêm.");
            if (!item) Debug.LogWarning("[Đảo Đấu Trường] Thiếu " + ItemPath + ": không có hải âu, sóng, lấp lánh.");

            var root = PrefabUtility.LoadPrefabContents(ScreenPath);
            try
            {
                var frame = root.GetComponentsInChildren<RectTransform>(true).FirstOrDefault(t => t.name == "anh_nen_arena");
                var dat = frame ? frame.Find("dat") as RectTransform : null;
                var day = frame ? frame.Find("sang_toi") as RectTransform : null;
                if (!frame || !dat || !day)
                {
                    Debug.LogError("[Đảo Đấu Trường] Screens/Arena thiếu anh_nen_arena / dat / sang_toi (dựng màn đảo trước).");
                    return false;
                }
                foreach (var n in new[] { "va_lua", "dong", "tu_sang" })
                    for (var t = frame.Find(n); t; t = frame.Find(n))
                        Object.DestroyImmediate(t.gameObject);

                var datImg = dat.GetComponent<Image>();
                datImg.material = sway;

                var flames = J.Arr(meta, "flames").Select(o => J.Obj(o)).ToList();

                // miếng vá nền dưới ngọn đuốc
                var va = HomeSceneMenu.Fill(HomeSceneMenu.Node(frame, "va_lua"));
                va.SetSiblingIndex(dat.GetSiblingIndex() + 1);
                foreach (var f in flames)
                {
                    int i = (int)J.Num(f, "i");
                    var sp = LoadSprite(Dir + "arena_va_" + i + ".png");
                    if (!sp) continue;
                    var img = HomeSceneMenu.Img(va, "va_" + i, sp, Color.white);
                    Anchor(img.rectTransform, W, H, Box(f));
                }

                // hải âu, sóng, lấp lánh, gió, thuyền (IslandAnim, khoá "arena")
                var dong = HomeSceneMenu.Fill(HomeSceneMenu.Node(frame, "dong"));
                dong.SetSiblingIndex(va.GetSiblingIndex() + 1);
                if (item) dong.gameObject.AddComponent<IslandAnim>().Setup(json, "arena", item);

                // tự sáng, trên lớp nhuộm theo giờ
                var glow = HomeSceneMenu.Fill(HomeSceneMenu.Node(frame, "tu_sang"));
                glow.SetSiblingIndex(day.GetSiblingIndex() + 1);
                int nEmit = 0;
                if (emit)
                    foreach (var e in J.Arr(meta, "emit").Select(o => J.Obj(o)))
                    {
                        var sp = LoadSprite(Dir + J.Str(e, "name") + ".png");
                        if (!sp) continue;
                        var img = HomeSceneMenu.Img(glow, "cua", sp, EmitTint);
                        img.material = emit;
                        Anchor(img.rectTransform, W, H, Box(e));
                        nEmit++;
                    }
                // vùng sáng (vẽ trước, dưới ngọn lửa)
                foreach (var f in flames)
                {
                    int i = (int)J.Num(f, "i");
                    float cx = (float)J.Num(f, "cx"), cy = (float)J.Num(f, "cy"), bw = HaloW * (float)J.Num(f, "hgt");
                    float bottom = cy + LampCenter * bw, top = bottom - TorchAspect * bw;
                    var img = HomeSceneMenu.Img(glow, "hao_" + i, null, new Color(Seed(i), 0, 1, 1));
                    img.material = torch;
                    Anchor(img.rectTransform, W, H, new Vector4(cx - bw / 2, top, cx + bw / 2, bottom));
                }
                int nFlame = 0;
                foreach (var f in flames)
                {
                    int i = (int)J.Num(f, "i");
                    var sp = LoadSprite(Dir + "arena_lua_" + i + ".png");
                    if (!sp) continue;
                    var img = HomeSceneMenu.Img(glow, "lua_" + i, sp, new Color(Seed(i), 1, 1, 1));
                    img.material = flame;
                    Anchor(img.rectTransform, W, H, Box(f));
                    nFlame++;
                }
                var diem = frame.Find("diem");
                if (diem) diem.SetAsLastSibling();

                PrefabUtility.SaveAsPrefabAsset(root, ScreenPath);
                Debug.Log($"[Đảo Đấu Trường] {ScreenPath}: dat lắc ({MaskPath}), {nFlame} đuốc + vá + vùng sáng, {nEmit} ảnh cửa sáng đêm, " +
                          $"IslandAnim {J.Arr(J.Obj(meta, "arena"), "items").Count} món, sóng bờ arena_bo");
                return true;
            }
            finally
            {
                PrefabUtility.UnloadPrefabContents(root);
            }
        }

        // hạt giống lệch nhịp từng đuốc (trùng lam_dong.py: i * 0,618 mod 1)
        static float Seed(int i) => Mathf.Repeat(i * 0.618f, 1f);

        static Vector4 Box(Dictionary<string, object> o) =>
            new Vector4((float)J.Num(o, "x0"), (float)J.Num(o, "y0"), (float)J.Num(o, "x1"), (float)J.Num(o, "y1"));

        // khung px ảnh đảo (gốc trên trái) -> neo giãn theo khung ảnh (dời, phóng cùng đảo)
        static void Anchor(RectTransform rt, float w, float h, Vector4 r)
        {
            rt.anchorMin = new Vector2(r.x / w, 1 - r.w / h);
            rt.anchorMax = new Vector2(r.z / w, 1 - r.y / h);
            rt.offsetMin = rt.offsetMax = Vector2.zero;
            rt.pivot = new Vector2(0.5f, 0.5f);
        }

        static Sprite LoadSprite(string path)
        {
            if (!File.Exists(path))
            {
                Debug.LogWarning("[Đảo Đấu Trường] Thiếu " + path);
                return null;
            }
            AssetDatabase.ImportAsset(path);
            return Load<Sprite>(path);
        }

        static Material Mat(string path, string shaderName)
        {
            var sh = Shader.Find(shaderName);
            if (!sh) return null;
            var m = Load<Material>(path);
            if (!m)
            {
                m = new Material(sh);
                AssetDatabase.CreateAsset(m, path);
            }
            m.shader = sh;
            return m;
        }

        static Material SwayMat(Dictionary<string, object> meta, float w, float h)
        {
            var mask = DataTex(MaskPath, 1024);
            if (!mask) return null;
            var m = Mat(SwayMatPath, "PokiClash/UIIslandSway");
            if (!m) return null;
            var amp = J.Arr(meta, "amp");
            var spd = J.Arr(meta, "speed");
            float A(List<object> l, int i, float d) => l.Count > i ? System.Convert.ToSingle(l[i]) : d;
            m.SetTexture("_SwayTex", mask);
            m.SetVector("_TexPx", new Vector4(w, h, 0, 0));
            m.SetFloat("_AmpFlag", A(amp, 0, 6));
            m.SetFloat("_AmpPalm", A(amp, 1, 4.2f));
            m.SetFloat("_AmpHang", A(amp, 2, 4));
            m.SetFloat("_SpdFlag", A(spd, 0, 3.2f));
            m.SetFloat("_SpdPalm", A(spd, 1, 1.25f));
            m.SetFloat("_SpdHang", A(spd, 2, 2.1f));
            m.SetFloat("_WavesFlag", (float)J.Num(meta, "waves", 1.6));
            EditorUtility.SetDirty(m);
            return m;
        }

        static Material FlameMat(Dictionary<string, object> meta)
        {
            var m = Mat(FlameMatPath, "PokiClash/UIIslandFlame");
            if (!m) return null;
            var f = J.Obj(meta, "flame");
            var boxes = J.Arr(meta, "flames").Select(o => Box(J.Obj(o))).ToList();
            float meanW = boxes.Count > 0 ? boxes.Average(b => b.z - b.x) : 77;
            m.SetFloat("_Fps", (float)J.Num(f, "fps", 10));
            m.SetFloat("_Base", (float)J.Num(f, "base", 0.28));
            m.SetFloat("_AmpU", (float)J.Num(f, "ampx", 3.5) / Mathf.Max(1, meanW));
            m.SetFloat("_Stretch", (float)J.Num(f, "stretch", 0.13));
            m.SetFloat("_Boost", 0.3f);
            m.SetFloat("_NightGain", 1.6f);
            EditorUtility.SetDirty(m);
            return m;
        }

        static Material TorchMat()
        {
            var m = Mat(TorchMatPath, "PokiClash/UITorch");
            if (!m) return null;
            m.SetFloat("_Aspect", TorchAspect);
            m.SetFloat("_HaloA", HaloA);
            EditorUtility.SetDirty(m);
            return m;
        }

        // ảnh dữ liệu: không sRGB, không mipmap, không nén, kẹp mép (như ShoreWaveMenu.DataTex)
        static Texture2D DataTex(string path, int max)
        {
            if (!File.Exists(path)) return null;
            AssetDatabase.ImportAsset(path);
            var ti = AssetImporter.GetAtPath(path) as TextureImporter;
            if (!ti) return null;
            if (ti.sRGBTexture || ti.mipmapEnabled || ti.textureCompression != TextureImporterCompression.Uncompressed ||
                ti.textureType != TextureImporterType.Default || ti.wrapMode != TextureWrapMode.Clamp || ti.maxTextureSize != max)
            {
                ti.textureType = TextureImporterType.Default;
                ti.sRGBTexture = false;
                ti.mipmapEnabled = false;
                ti.alphaSource = TextureImporterAlphaSource.FromInput;
                ti.wrapMode = TextureWrapMode.Clamp;
                ti.filterMode = FilterMode.Bilinear;
                ti.textureCompression = TextureImporterCompression.Uncompressed;
                ti.maxTextureSize = max;
                ti.SaveAndReimport();
            }
            return Load<Texture2D>(path);
        }
    }
}

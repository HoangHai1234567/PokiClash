// Chụp xem trước màn Bến câu KHÔNG cần Play (người dùng tự test; nhiều phiên chung Unity), theo mẫu CasinoTablesPreview: bản sao prefab
// Screens/CasinoFishing dưới camera tạm vẽ ra RenderTexture ở hai tỉ lệ màn (9:16, 9:19,5). Hai cảnh: thanh đáy bản 2 (giỏ có cá, còn
// 5 mồi) và Sổ Cá với bộ cá bản 2 (20 con đã bắt, 10 con bóng đen). Người câu (rig chạy lúc Play) không hiện.
// Cờ Temp/casino_fish_preview.flag (Unity không Play, không biên dịch). Ảnh Temp/PokiShots/casino_cau_preview/<tên>_<w>x<h>.png.
using System;
using System.IO;
using System.Linq;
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
    public static class CasinoFishingPreview
    {
        static string Dir => Path.GetFullPath(Path.Combine(Application.dataPath, "..", "Temp", "PokiShots", "casino_cau_preview"));
        static readonly Vector2Int[] Sizes = { new Vector2Int(1080, 1920), new Vector2Int(1080, 2340) };
        const string FishDir = "Assets/03 Art/Casino/BenCau/Ca/";
        // thứ tự Sổ Cá = thứ tự trong balance.json (casino.fishing.fish)
        static readonly string[] Dex =
        {
            "ca_thiec", "ca_bon_sat", "ca_hop_dong", "ca_ngua_banh_rang", "ca_map_thep", "ca_rong_vang",
            "ca_la_tre", "ca_reu", "ca_tre_re", "ca_hoa_sen", "ca_tam_co_thu", "ca_linh_chi",
            "ca_moi_bac", "ca_bong_song", "ca_chep_lam", "ca_noc_bong", "ca_duoi_song", "ca_voi_ngoc",
            "ca_ro_lua", "ca_kim_than", "ca_mu_dung_nham", "ca_thoi_lua", "ca_kiem_hoa", "phuong_ngu",
            "ca_soi", "ca_loc_bun", "ca_da_hoa_cuong", "ca_hoa_thach", "ca_nganh_nui", "ca_ky_lan_dat",
        };

        [MenuItem("PokiClash/Thử/Đảo Casino/Bến câu: chụp xem trước (không Play)", priority = 161)]
        public static void ShootAll()
        {
            Directory.CreateDirectory(Dir);
            foreach (var f in Directory.GetFiles(Dir, "*.png")) File.Delete(f);
            foreach (var s in Sizes)
            {
                Shoot("thanh", s, FillBar);
                Shoot("so_ca", s, FillDex);
            }
            Debug.Log("[Bến câu xem trước] " + Dir);
        }

        static Transform Find(Transform root, string name) =>
            root.GetComponentsInChildren<Transform>(true).FirstOrDefault(t => t.name == name);

        static void Text(Transform root, string node, string text)
        {
            var b = Find(root, node)?.GetComponent<SketchButton>();
            if (b && b.Label) b.Label.text = text.ToUpperInvariant();
        }

        static void FillBar(Transform root)
        {
            Text(root, "so_ca", "20/30");
            Text(root, "mua_moi", "60");
            Text(root, "ban_ca", "120");
            Text(root, "nut_cau", "Câu");
            Find(root, "ban_ca")?.gameObject.SetActive(true);
            var chip = Find(root, "so_moi");
            var t = chip ? chip.GetComponentInChildren<TextMeshProUGUI>(true) : null;
            if (t) t.text = "×5";
            var top = Find(root, "moi")?.GetComponent<TextMeshProUGUI>();
            if (top) top.text = "Mồi: 0 miễn phí · 5 mua";
        }

        static void FillDex(Transform root)
        {
            FillBar(root);
            var dex = Find(root, "so_ca_tam");
            if (!dex) return;
            dex.gameObject.SetActive(true);
            var head = Find(dex, "dau")?.GetComponent<TextMeshProUGUI>();
            if (head) head.text = "Đã bắt 20/30 loài · đủ bộ: —";
            for (int i = 0; i < Dex.Length; i++)
            {
                var cell = Find(dex, "o_" + i);
                if (!cell) continue;
                bool known = i % 3 != 2;   // 20 con đã bắt, 10 con bóng đen
                var ring = Find(cell, "vien")?.GetComponent<Image>();
                var dot = Find(cell, "ca")?.GetComponent<Image>();
                var spr = AssetDatabase.LoadAssetAtPath<Sprite>(FishDir + Dex[i] + ".png");
                if (ring) ring.color = new Color(0.85f, 0.8f, 0.7f, 0.6f);
                if (dot && spr)
                {
                    dot.sprite = spr;
                    dot.material = null;
                    dot.preserveAspect = true;
                    dot.color = known ? Color.white : new Color(0.13f, 0.11f, 0.1f, 0.78f);
                }
                var name = Find(cell, "ten")?.GetComponent<TextMeshProUGUI>();
                if (name) name.text = known ? Dex[i] : "???";
                var info = Find(cell, "so")?.GetComponent<TextMeshProUGUI>();
                if (info) info.text = known ? "×1 · 20 cm" : "Hiếm";
            }
        }

        static void Shoot(string tag, Vector2Int size, Action<Transform> fill)
        {
            var prefab = AssetDatabase.LoadAssetAtPath<GameObject>("Assets/04 Prefabs/Screens/CasinoFishing.prefab");
            if (!prefab)
            {
                Debug.LogWarning("[Bến câu xem trước] thiếu prefab CasinoFishing");
                return;
            }
            var rt = new RenderTexture(size.x, size.y, 24);
            var scene = EditorSceneManager.NewPreviewScene();
            var holder = new GameObject("_xem_cau");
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
                cam.backgroundColor = Color.magenta;
                cam.targetTexture = rt;
                cam.cullingMask = ~0;
                var go = Object.Instantiate(prefab, holder.transform, false);
                var canvas = go.GetComponentsInChildren<Canvas>(true).FirstOrDefault(c => c.isRootCanvas);
                if (!canvas) return;
                canvas.renderMode = RenderMode.ScreenSpaceCamera;
                canvas.worldCamera = cam;
                canvas.planeDistance = 100;
                var scaler = canvas.GetComponent<CanvasScaler>();
                if (scaler) scaler.matchWidthOrHeight = (float)size.x / size.y > PokiCanvas.RefW / PokiCanvas.RefH + 0.001f ? 1f : 0f;
                Find(go.transform, "cau_ca")?.gameObject.SetActive(true);
                Canvas.ForceUpdateCanvases();
                fill(go.transform);
                Canvas.ForceUpdateCanvases();
                foreach (var l in go.GetComponentsInChildren<LayoutGroup>(true))
                    LayoutRebuilder.ForceRebuildLayoutImmediate((RectTransform)l.transform);
                foreach (var t in go.GetComponentsInChildren<TextMeshProUGUI>(true)) t.ForceMeshUpdate();
                Canvas.ForceUpdateCanvases();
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
                Debug.LogError("[Bến câu xem trước] " + e);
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
            var flag = Path.GetFullPath(Path.Combine(Application.dataPath, "../Temp/casino_fish_preview.flag"));
            if (!File.Exists(flag)) return;
            File.Delete(flag);
            ShootAll();
        }
    }
}

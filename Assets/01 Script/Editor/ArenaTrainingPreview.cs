// Chụp xem trước màn Sân tập (Screens/ArenaTraining) KHÔNG cần Play (người dùng tự test; nhiều phiên chung Unity): dựng bản sao prefab
// dưới camera tạm vẽ ra RenderTexture ở ba tỉ lệ màn (9:16, 18:9, 9:19,5), điền như ArenaTrainingScene.Render (bảng gỗ, khiên hệ đang
// chọn, băng tên, núm độ mạnh, dải đáy) và đặt chân dung tướng thật vào đúng chỗ đứng hai đội (rig chỉ chạy lúc Play).
// Cờ Temp/arena_tap_build.flag: dựng lại scene (ArenaFightMenu.BuildTraining) rồi chụp; Temp/arena_tap_preview.flag: chỉ chụp.
// Menu "PokiClash/Thử/Đảo Đấu Trường/Sân tập: chụp xem trước (không Play)". Ảnh Temp/PokiShots/arena_tap/<tên>_<w>x<h>.png.
using System;
using System.IO;
using System.Linq;
using System.Reflection;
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
    public static class ArenaTrainingPreview
    {
        static string Dir => Path.GetFullPath(Path.Combine(Application.dataPath, "..", "Temp", "PokiShots", "arena_tap"));
        static readonly Vector2Int[] Sizes = { new Vector2Int(1080, 1920), new Vector2Int(1080, 2160), new Vector2Int(1080, 2340) };
        const string ScreenPath = "Assets/04 Prefabs/Screens/ArenaTraining.prefab";

        // đội mẫu: đội mình (đủ hệ, có con rộng có cánh), đội tập toàn hệ Thủy
        static readonly string[] Mine = { "kim_su_2", "robot_co_2", "nham_than_2" };
        static readonly string[] Partner = { "hai_long_2", "ca_den_2", "so_ngoc_2" };

        [MenuItem("PokiClash/Thử/Đảo Đấu Trường/Sân tập: chụp xem trước (không Play)", priority = 171)]
        public static void ShootAll()
        {
            Directory.CreateDirectory(Dir);
            foreach (var f in Directory.GetFiles(Dir, "*.png")) File.Delete(f);
            var art = AssetDatabase.LoadAssetAtPath<ArtLibrary>("Assets/02 Data/ArtLibrary.asset");
            foreach (var s in Sizes) Shoot("tap", s, r => Fill(r, art, 2, 1, 3, 3, false));
            Shoot("tap_khoa", Sizes[1], r => Fill(r, art, 3, 2, 2, 3, true));   // hệ Kim chưa mở, chọn Hỏa / Mạnh, đội mình 2 con
            Shoot("tap_mot", Sizes[1], r => Fill(r, art, 4, 0, 1, 1, false));   // mỗi đội 1 con, Thổ / Yếu
            Debug.Log("[Sân tập xem trước] " + Dir);
        }

        static Transform Find(Transform root, string name) => root ? root.GetComponentsInChildren<Transform>(true).FirstOrDefault(t => t.name == name) : null;

        static void Label(Transform root, string name, string text)
        {
            var t = Find(root, name)?.GetComponent<TextMeshProUGUI>();
            if (t) t.text = text;
        }

        static Sprite Portrait(string form) =>
            AssetDatabase.LoadAssetAtPath<Sprite>($"Assets/03 Art/Heroes/Resources/{form}/{form}_portrait.png");

        static readonly FieldInfo BodyField = typeof(HeroPortrait).GetField("body", BindingFlags.NonPublic | BindingFlags.Instance);
        static readonly FieldInfo EmblemField = typeof(HeroPortrait).GetField("emblem", BindingFlags.NonPublic | BindingFlags.Instance);

        // như ArenaSquad.Fill khi chưa có rig: chân dung cao z × 1,2 / phần có hình, gốc ở chân
        static void PlaceSquad(ArenaSquad sq, string[] forms, Vector3[] stand, bool faceLeft)
        {
            for (int i = 0; i < 3; i++)
            {
                var root = Find(sq.transform, "cho_" + i) as RectTransform;
                if (!root) continue;
                bool on = i < stand.Length && i < forms.Length;
                root.gameObject.SetActive(on);
                if (!on) continue;
                root.anchoredPosition = new Vector2(stand[i].x, stand[i].y);
                var por = root.GetComponentInChildren<HeroPortrait>(true);
                if (!por) continue;
                por.gameObject.SetActive(true);
                var c = PortraitBoxes.Of(forms[i]);
                float h = stand[i].z * 1.2f / Mathf.Max(0.2f, c.height);
                var pr = por.Rect;
                pr.sizeDelta = new Vector2(h * HeroArt.W / HeroArt.H, h);
                pr.anchorMin = pr.anchorMax = new Vector2(0.5f, 0);
                pr.pivot = new Vector2(c.center.x, c.yMin);
                pr.anchoredPosition = Vector2.zero;
                pr.localScale = new Vector3(faceLeft ? -1 : 1, 1, 1);
                if (BodyField?.GetValue(por) is Image body)
                {
                    body.sprite = Portrait(forms[i]);
                    body.enabled = body.sprite;
                    body.preserveAspect = false;
                    body.color = Color.white;
                }
                if (EmblemField?.GetValue(por) is Image em) em.gameObject.SetActive(false);
            }
        }

        static void Fill(Transform root, ArtLibrary art, int pick, int level, int mineN, int partnerN, bool lockKim)
        {
            Sprite Ic(string n) => art ? art.Icon(n) : null;
            var elems = ArenaTrainingScene.Elems;
            var e = elems[pick];
            // bảng gỗ
            var sign = Find(root, "bang_go");
            var signIc = Find(sign, "icon_he")?.GetComponent<Image>();
            if (signIc) signIc.sprite = Ic(CasinoTableScene.ElemIcon(e));
            Label(sign, "ten", "Đội tập " + Elements.NameVi(e));
            var knobC = Theme.Hex(ArenaTrainingScene.KnobHex[level]);
            var lv = Find(sign, "do_manh");
            if (lv && lv.GetComponent<Image>() is Image lvImg) lvImg.color = knobC;
            Label(lv, "chu", new[] { "Yếu", "Ngang", "Mạnh" }[level]);
            Label(sign, "luc_chien", "657k");
            Label(Find(root, "che_do"), "chu", "Sân tập: không mất vé, không tính cúp, không thưởng");
            // khiên hệ
            float pickX = 0;
            for (int k = 0; k < elems.Length; k++)
            {
                var cr = Find(root, "he_" + k) as RectTransform;
                if (!cr) continue;
                bool open = !(lockKim && k == 0), sel = k == pick;
                var nen = Find(cr, "nen")?.GetComponent<Image>();
                var vanh = Find(cr, "vanh")?.GetComponent<Image>();
                var icon = Find(cr, "icon")?.GetComponent<Image>();
                if (nen) nen.color = !open ? ArenaTrainingScene.DiscLock : sel ? Color.Lerp(Theme.Of(elems[k]), Color.white, 0.5f) : ArenaTrainingScene.DiscIdle;
                if (vanh) vanh.color = !open ? ArenaTrainingScene.RimLock : sel ? ArenaTrainingScene.RimOn : ArenaTrainingScene.RimIdle;
                if (icon)
                {
                    icon.sprite = Ic(open ? CasinoTableScene.ElemIcon(elems[k]) : "lock");
                    icon.color = open ? Color.white : new Color(1, 1, 1, 0.7f);
                }
                float s = sel ? ArenaTrainingScene.SelScale : ArenaTrainingScene.IdleScale;
                cr.localScale = new Vector3(s, s, 1);
                if (sel)
                {
                    cr.anchoredPosition += new Vector2(0, ArenaTrainingScene.Raise);
                    pickX = cr.anchoredPosition.x;
                }
            }
            var ec = Theme.Of(e);
            var rays = Find(root, "tia_chon") as RectTransform;
            if (rays)
            {
                rays.anchoredPosition = new Vector2(pickX, rays.anchoredPosition.y);
                rays.GetComponent<Image>().color = new Color(Mathf.Lerp(ec.r, 1, 0.55f), Mathf.Lerp(ec.g, 1, 0.55f), Mathf.Lerp(ec.b, 1, 0.55f), 0.8f);
            }
            var tag = Find(root, "bang_ten_he") as RectTransform;
            if (tag)
            {
                tag.anchoredPosition = new Vector2(pickX, tag.anchoredPosition.y);
                tag.GetComponent<Image>().color = Color.Lerp(ec, Color.black, 0.12f);
                Label(tag, "chu", Elements.NameVi(e));
            }
            // thanh độ mạnh
            var knob = Find(root, "num_do_manh") as RectTransform;
            for (int k = 0; k < 3; k++)
            {
                var seg = Find(root, "do_manh_" + k) as RectTransform;
                if (!seg) continue;
                var label = Find(seg, "chu")?.GetComponent<TextMeshProUGUI>();
                bool sel = k == level;
                if (label)
                {
                    label.text = new[] { "Yếu", "Ngang", "Mạnh" }[k];
                    label.color = sel ? Color.white : new Color(0.95f, 0.86f, 0.72f, 0.9f);
                    float sc = sel ? 1.08f : 0.94f;
                    label.transform.localScale = new Vector3(sc, sc, 1);
                }
                if (sel && knob)
                {
                    knob.anchoredPosition = new Vector2(seg.anchoredPosition.x, knob.anchoredPosition.y);
                    knob.GetComponent<Image>().color = knobC;
                }
            }
            // hai đội
            foreach (var sq in root.GetComponentsInChildren<ArenaSquad>(true))
            {
                bool partner = sq.name == "doi_tap";
                int n = partner ? partnerN : mineN;
                PlaceSquad(sq, (partner ? Partner : Mine).Take(n).ToArray(), ArenaTrainingScene.Stand(n, partner), partner);
            }
            // dải đáy
            var safe = root.Find("Canvas/An toan/Khung");
            var strip = Find(safe, "doi_minh");
            Label(strip, "luc_chien", "666k");
            for (int k = 0; k < 3; k++)
            {
                var fr = Find(strip, "tuong_" + k);
                fr?.gameObject.SetActive(k < mineN);
                var por = fr ? fr.GetComponentInChildren<HeroPortrait>(true) : null;
                if (!por || k >= mineN) continue;
                var c = PortraitBoxes.Of(Mine[k]);
                float h = 80 / Mathf.Max(0.2f, c.height);
                por.Rect.sizeDelta = new Vector2(h * HeroArt.W / HeroArt.H, h);
                if (BodyField?.GetValue(por) is Image body)
                {
                    body.sprite = Portrait(Mine[k]);
                    body.enabled = body.sprite;
                }
                if (EmblemField?.GetValue(por) is Image em) em.gameObject.SetActive(false);
            }
            Find(strip, "doi_doi")?.GetComponent<SketchButton>()?.SetText("Đổi đội");
            Find(strip, "danh")?.GetComponent<SketchButton>()?.SetText("Đấu tập");
        }

        static void Shoot(string tag, Vector2Int size, Action<Transform> fill)
        {
            var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(ScreenPath);
            if (!prefab)
            {
                Debug.LogWarning("[Sân tập xem trước] thiếu prefab " + ScreenPath);
                return;
            }
            var rt = new RenderTexture(size.x, size.y, 24);
            // scene xem trước riêng: không đụng scene đang mở của các phiên khác, camera chỉ vẽ scene này
            var scene = EditorSceneManager.NewPreviewScene();
            var holder = new GameObject("_xem_san_tap");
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
                cam.backgroundColor = Color.magenta; // lộ hở nền thì thấy ngay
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
                Canvas.ForceUpdateCanvases();
                fill(go.transform);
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
            catch (Exception ex)
            {
                Debug.LogError("[Sân tập xem trước] " + tag + ": " + ex);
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
            var build = Path.GetFullPath(Path.Combine(Application.dataPath, "../Temp/arena_tap_build.flag"));
            if (File.Exists(build))
            {
                File.Delete(build);
                ArenaFightMenu.BuildTraining();
                ShootAll();
            }
            var flag = Path.GetFullPath(Path.Combine(Application.dataPath, "../Temp/arena_tap_preview.flag"));
            if (File.Exists(flag))
            {
                File.Delete(flag);
                ShootAll();
            }
        }
    }
}

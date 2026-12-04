// Chụp xem trước prefab lều Máy Quả KHÔNG cần Play (người dùng tự test; nhiều phiên chung Unity), cùng cách với CasinoTablesPreview:
// bản sao prefab Screens/CasinoSlot dưới camera tạm trong scene xem trước, vẽ ra RenderTexture ở ba tỉ lệ màn; điền HUD bằng số mẫu
// (CasinoTableHud.Render thật), dải kết quả, mở popup Hũ bàn, mở popup Bảng trả (SlotPayTable.Fill thật, số từ balance.json).
// Lão Mực và máy quả sống (rig chạy lúc Play) không hiện.
// Cờ Temp/casino_sl_preview.flag (Unity không Play, không biên dịch). Ảnh Temp/PokiShots/casino_sl_preview/<tên>_<w>x<h>.png.
using System;
using System.Collections.Generic;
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
    public static class CasinoSlotPreview
    {
        static string Dir => Path.GetFullPath(Path.Combine(Application.dataPath, "..", "Temp", "PokiShots", "casino_sl_preview"));
        static readonly Vector2Int[] Sizes = { new Vector2Int(1080, 1920), new Vector2Int(1080, 2160), new Vector2Int(1080, 2340) };

        static GameData data;

        static GameData Data()
        {
            if (GameData.Current != null) return GameData.Current;
            if (data != null) return data;
            string R(string f) => File.ReadAllText(Path.Combine(Application.dataPath, "02 Data", "Json", f));
            return data = GameData.FromJson(R("heroes.json"), R("cards.json"), R("zones.json"), R("stages.json"), R("balance.json"));
        }

        [MenuItem("PokiClash/Thử/Đảo Casino/Lều Máy Quả: chụp xem trước (không Play)", priority = 161)]
        public static void ShootAll()
        {
            Directory.CreateDirectory(Dir);
            foreach (var f in Directory.GetFiles(Dir, "*.png")) File.Delete(f);
            data = null;
            foreach (var s in Sizes)
            {
                Shoot("chinh", s, r => FillMain(r, false));
                Shoot("thang", s, r => FillMain(r, true));
                Shoot("popup", s, r => { FillMain(r, false); OpenPopup(r, "hud_popup"); });
                Shoot("bang_tra", s, r => { FillMain(r, false); FillPayTable(r); });
            }
            Debug.Log("[Máy Quả xem trước] " + Dir);
        }

        static void Call(object o, string method)
        {
            try
            {
                o.GetType().GetMethod(method, System.Reflection.BindingFlags.Instance | System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Public)
                    ?.Invoke(o, null);
            }
            catch (Exception e)
            {
                Debug.LogWarning("[Máy Quả xem trước] " + o.GetType().Name + "." + method + ": " + (e.InnerException ?? e).Message);
            }
        }

        static Transform Find(Transform root, string name) =>
            root.GetComponentsInChildren<Transform>(true).FirstOrDefault(t => t.name == name);

        static void Label(Transform root, string name, string text)
        {
            var b = Find(root, name)?.GetComponent<SketchButton>();
            if (b && b.Label) b.Label.text = text;
        }

        static void FillMain(Transform root, bool win)
        {
            var d = Data();
            var hud = root.GetComponentInChildren<CasinoTableHud>(true);
            var c = d.Cfg.casino.slots;
            if (hud)
            {
                var guest = d.Heroes.FirstOrDefault(h => !h.minion);
                var view = new CasinoTableHud.View
                {
                    title = "Hội Máy Quả",
                    timer = Loc.F("Còn {0}", "2:41:07"),
                    guest = guest,
                    betToday = 1840,
                    wonToday = 2260,
                    left = 7,
                    daily = c.daily,
                    mode = TableMode.Paid,
                    jarFrac = 0.62f,
                    jarItems = new List<CasinoItem>
                    {
                        new CasinoItem { k = "shards", n = 3 }, new CasinoItem { k = "stones", n = 20 },
                        new CasinoItem { k = "evo", n = 2 }, new CasinoItem { k = "crystal", n = 1 },
                    },
                    bet = 120,
                    canMinus = true,
                    canPlus = true,
                    tierCount = c.bets.Length,
                    tierSel = Mathf.Min(1, c.bets.Length - 1),
                    tier = i => i < 2 ? (NumFmt.Short(new[] { 15, 30, 60, 120 }[Mathf.Min(i, 3)]), true) : (Loc.F("Cấp {0}", 10 * i), false),
                };
                try { hud.Render(view); }
                catch (Exception e)
                {
                    Debug.LogWarning("[Máy Quả xem trước] Render có khách mời lỗi, thử không khách mời: " + e.Message);
                    view.guest = null;
                    hud.Render(view);
                }
                if (win) hud.Result("+360 bi", Loc.F("{0}: 3 {1} ×{2}", Loc.T("Đường giữa"), "Sao", 5) + " · " + Loc.F("{0}: 3 {1} ×{2}", Loc.T("Đường trên"), "Bi", 2), CasinoTableHud.Tone.Idle);
                else hud.Result(Loc.T("Bấm Quay để thử vận"), Loc.T("Trượt không mất gì, trúng thì nhận phần lời"));
            }
            Label(root, "quay", Loc.T("Quay"));
            Label(root, "quay_nhanh", Loc.T("Nhanh: tắt"));
            Label(root, "bang_tra", Loc.T("Bảng trả"));
        }

        static void OpenPopup(Transform root, string name)
        {
            var pop = Find(root, name);
            if (!pop) { Debug.LogWarning("[Máy Quả xem trước] thiếu " + name); return; }
            pop.gameObject.SetActive(true);
            pop.SetAsLastSibling();
            foreach (var g in pop.GetComponentsInChildren<CanvasGroup>(true)) g.alpha = 1;
        }

        static void FillPayTable(Transform root)
        {
            var pt = root.GetComponentInChildren<SlotPayTable>(true);
            if (!pt) { Debug.LogWarning("[Máy Quả xem trước] thiếu SlotPayTable"); return; }
            var c = Data().Cfg.casino.slots;
            var e = Slots.Exact(c);
            pt.Fill(c, 120, Loc.F("Hoàn trả {0}% · trúng {1}% số lượt · ra lượt miễn phí {2}%", (e.rtp * 100).ToString("0.0"),
                (e.hit * 100).ToString("0"), (e.freeP * 100).ToString("0.0")));
            OpenPopup(root, pt.name);
        }

        static void Shoot(string tag, Vector2Int size, Action<Transform> fill)
        {
            var prefab = AssetDatabase.LoadAssetAtPath<GameObject>($"Assets/04 Prefabs/Screens/{SceneIds.CasinoSlot}.prefab");
            if (!prefab)
            {
                Debug.LogWarning("[Máy Quả xem trước] thiếu prefab");
                return;
            }
            var rt = new RenderTexture(size.x, size.y, 24);
            var scene = EditorSceneManager.NewPreviewScene();
            var holder = new GameObject("_xem_may_qua");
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
                Canvas.ForceUpdateCanvases();
                var stage = Find(go.transform, "san_khau") as RectTransform;
                if (stage && stage.parent is RectTransform p)
                {
                    float s = Mathf.Max(p.rect.width / SlotScene.StageW, p.rect.height / SlotScene.StageH);
                    stage.localScale = new Vector3(s, s, 1);
                }
                fill(go.transform);
                // rig ở dáng đứng khung 0 (Lão Mực, máy quả; không viền vì viền chỉ chạy lúc Play), ô cuộn bám xương khung cuộn như lúc chạy
                foreach (var r in go.GetComponentsInChildren<DealerRig>(true)) Call(r, "Update");
                foreach (var r in go.GetComponentsInChildren<SlotReels>(true)) Call(r, "LateUpdate");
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
                Debug.LogError("[Máy Quả xem trước] " + tag + ": " + e);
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
            var flag = Path.GetFullPath(Path.Combine(Application.dataPath, "../Temp/casino_sl_preview.flag"));
            if (!File.Exists(flag)) return;
            File.Delete(flag);
            ShootAll();
        }
    }
}

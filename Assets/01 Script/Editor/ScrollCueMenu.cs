// Thanh cuộn cho mọi danh sách (người dùng 2026-12-05, UI/Kit/ScrollCue.cs):
// - menu "PokiClash/Prefab/Thanh cuộn cho mọi danh sách": mọi ScrollRect trong Assets/04 Prefabs (trừ bản đồ kéo: đảo hệ Screens/Zone,
//   trang trại / Nhà có nội dung trang_trai, khung có HubPan / LandView) được gắn ScrollCue + hai hình con thanh_cuon (viên thuốc Kit/
//   ui_cuon_thanh, 9 mảnh) và mui_ten_cuon (Kit/ui_cuon_mui; danh sách ngang xoay 90° chỉ sang phải), không nhận chạm, bỏ qua bố cục.
//   Chạy lại được: chỉ thêm cái còn thiếu, đặt lại hình; số chỉnh trên ScrollCue (bề ngang, chừa đầu, vị trí mũi tên...) giữ nguyên.
//   Hai ảnh vẽ bằng ArtGen/UI/thanh_cuon/ve.py (trắng, viền nâu Ink2 mảnh để còn thấy trên nền giấy).
// - menu "PokiClash/Thử/Giao diện/Thanh cuộn: chụp các danh sách (đang Play)": mở từng màn / hộp có danh sách, chụp lúc thanh hiện sẵn
//   và mũi tên đang nhún, rồi cuộn giữa chừng chụp thêm "_vuot"; ảnh "cuon_<tên>.png" vào Temp/PokiShots/cuon/. Trả bản lưu như cũ.
using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Reflection;
using PokiClash.UI;
using UnityEditor;
using UnityEngine;
using UnityEngine.UI;
using Object = UnityEngine.Object;

namespace PokiClash.EditorTools
{
    public static class ScrollCueMenu
    {
        const string Root = "Assets/04 Prefabs";
        public const string ThumbPath = "Assets/03 Art/Kit/ui_cuon_thanh.png";
        public const string ArrowPath = "Assets/03 Art/Kit/ui_cuon_mui.png";
        const float ThumbPx = 20f; // đường kính đĩa trong ảnh viên thuốc; viền 9 mảnh = nửa
        const string ScrollRectGuid = "1aa08ab6e0800fa44ae55d278d1423e3";

        [MenuItem("PokiClash/Prefab/Thanh cuộn cho mọi danh sách")]
        public static void Run()
        {
            var thumbSp = PrepareSprite(ThumbPath, ThumbPx * 0.5f);
            var arrowSp = PrepareSprite(ArrowPath, 0f);
            if (!thumbSp || !arrowSp)
            {
                Debug.LogError($"[Thanh cuộn] Thiếu ảnh {ThumbPath} hoặc {ArrowPath}");
                return;
            }
            var log = new List<string>();
            int added = 0, prefabs = 0;
            var paths = AssetDatabase.FindAssets("t:Prefab", new[] { Root }).Select(AssetDatabase.GUIDToAssetPath)
                .Where(p => File.ReadAllText(p).Contains(ScrollRectGuid)).OrderBy(p => p).ToList();
            try
            {
                for (int i = 0; i < paths.Count; i++)
                {
                    EditorUtility.DisplayProgressBar("Thanh cuộn", paths[i], (float)i / paths.Count);
                    var root = PrefabUtility.LoadPrefabContents(paths[i]);
                    try
                    {
                        int n = 0;
                        foreach (var sr in root.GetComponentsInChildren<ScrollRect>(true))
                        {
                            string where = $"{Path.GetFileNameWithoutExtension(paths[i])}/{PathOf(sr.transform, root.transform)}";
                            if (PrefabUtility.IsPartOfPrefabInstance(sr))
                            {
                                log.Add($"  bỏ (thuộc prefab lồng, chạy ở prefab gốc): {where}");
                                continue;
                            }
                            if (IsMap(paths[i], sr, out var why))
                            {
                                log.Add($"  bỏ ({why}): {where}");
                                continue;
                            }
                            Attach(sr, thumbSp, arrowSp);
                            log.Add($"  gắn: {where} ({(sr.vertical || !sr.horizontal ? "dọc" : "ngang")})");
                            n++;
                        }
                        if (n > 0)
                        {
                            PrefabUtility.SaveAsPrefabAsset(root, paths[i]);
                            added += n;
                            prefabs++;
                        }
                    }
                    finally
                    {
                        PrefabUtility.UnloadPrefabContents(root);
                    }
                }
            }
            finally
            {
                EditorUtility.ClearProgressBar();
            }
            AssetDatabase.SaveAssets();
            Debug.Log($"[Thanh cuộn] Gắn {added} danh sách ở {prefabs} prefab.\n" + string.Join("\n", log));
        }

        // bản đồ kéo (không phải danh sách): không có thanh cuộn
        static bool IsMap(string path, ScrollRect sr, out string why)
        {
            why = null;
            if (path.EndsWith("/Screens/Zone.prefab")) why = "bản đồ đảo hệ";
            else if (sr.content && sr.content.name == "trang_trai") why = "bản đồ trang trại / Nhà";
            else if (sr.GetComponentInParent<HubPan>(true) || sr.GetComponentInParent<LandView>(true)) why = "khung kéo bản đồ";
            return why != null;
        }

        static void Attach(ScrollRect sr, Sprite thumbSp, Sprite arrowSp)
        {
            bool vert = sr.vertical || !sr.horizontal;
            if (!sr.TryGetComponent<ScrollCue>(out var cue)) cue = sr.gameObject.AddComponent<ScrollCue>();
            var so = new SerializedObject(cue);
            float thick = so.FindProperty("thickness").floatValue;
            if (thick <= 0f) thick = 10f;
            var thumb = Child(sr.transform, "thanh_cuon", thumbSp, vert ? new Vector2(thick, 120f) : new Vector2(120f, thick), true, ThumbPx / thick);
            var arrow = Child(sr.transform, "mui_ten_cuon", arrowSp, new Vector2(34f, 21f), false, 1f);
            arrow.rectTransform.localRotation = vert ? Quaternion.identity : Quaternion.Euler(0f, 0f, 90f);
            // chỗ đứng trong Editor cho dễ thấy (lúc chạy ScrollCue đặt lại theo khung nhìn)
            var rect = ((RectTransform)sr.transform).rect;
            thumb.rectTransform.anchoredPosition = vert
                ? new Vector2(rect.xMax - 8f - thick * 0.5f, rect.yMax - 12f - 60f) - Center(rect)
                : new Vector2(rect.xMin + 12f + 60f, rect.yMin + 8f + thick * 0.5f) - Center(rect);
            arrow.rectTransform.anchoredPosition = vert
                ? new Vector2(rect.center.x, rect.yMin + 30f) - Center(rect)
                : new Vector2(rect.xMax - 30f, rect.center.y) - Center(rect);
            so.FindProperty("scroll").objectReferenceValue = sr;
            so.FindProperty("thumb").objectReferenceValue = thumb;
            so.FindProperty("arrow").objectReferenceValue = arrow;
            so.ApplyModifiedPropertiesWithoutUndo();
        }

        // neo giữa → toạ độ so với tâm khung cha
        static Vector2 Center(Rect r) => r.center;

        static Image Child(Transform parent, string name, Sprite sp, Vector2 size, bool sliced, float ppuMul)
        {
            var t = parent.Find(name);
            GameObject go;
            if (t) go = t.gameObject;
            else
            {
                go = new GameObject(name, typeof(RectTransform), typeof(CanvasRenderer), typeof(Image), typeof(LayoutElement));
                go.layer = parent.gameObject.layer;
                go.transform.SetParent(parent, false);
            }
            var rt = (RectTransform)go.transform;
            rt.anchorMin = rt.anchorMax = rt.pivot = new Vector2(0.5f, 0.5f);
            rt.sizeDelta = size;
            rt.localScale = Vector3.one;
            rt.SetAsLastSibling(); // vẽ trên nội dung
            if (!go.TryGetComponent<Image>(out var img)) img = go.AddComponent<Image>();
            img.sprite = sp;
            img.type = sliced ? Image.Type.Sliced : Image.Type.Simple;
            img.fillCenter = true;
            img.pixelsPerUnitMultiplier = ppuMul;
            img.color = Color.white;
            img.raycastTarget = false;
            img.maskable = true;
            if (!go.TryGetComponent<LayoutElement>(out var le)) le = go.AddComponent<LayoutElement>();
            le.ignoreLayout = true;
            return img;
        }

        // ảnh viên thuốc: viền 9 mảnh = bán kính, lưới cả khung; mũi tên: ảnh thường
        static Sprite PrepareSprite(string path, float border)
        {
            if (!(AssetImporter.GetAtPath(path) is TextureImporter ti)) return null;
            var want = new Vector4(border, border, border, border);
            var st = new TextureImporterSettings();
            ti.ReadTextureSettings(st);
            if (ti.spriteBorder != want || st.spriteMeshType != SpriteMeshType.FullRect)
            {
                ti.spriteBorder = want;
                st.spriteMeshType = SpriteMeshType.FullRect;
                st.spriteBorder = want;
                ti.SetTextureSettings(st);
                ti.SaveAndReimport();
            }
            return AssetDatabase.LoadAssetAtPath<Sprite>(path);
        }

        static string PathOf(Transform t, Transform root)
        {
            var parts = new List<string>();
            for (; t && t != root; t = t.parent) parts.Add(t.name);
            parts.Reverse();
            return string.Join("/", parts);
        }

        // ---------- chụp thử ----------
        static string Dir => Path.Combine(Application.dataPath, "..", "Temp", "PokiShots", "cuon");

        [MenuItem("PokiClash/Thử/Giao diện/Thanh cuộn: chụp các danh sách (đang Play)", priority = 149)]
        static void Tour()
        {
            if (!EditorApplication.isPlaying || App.I == null)
            {
                Debug.LogWarning("[Thanh cuộn] Bấm Play trước");
                return;
            }
            App.I.StartCoroutine(RunTour());
        }

        static IEnumerator RunTour()
        {
            BootTitle.Dismiss();
            App.Modals.CloseAll();
            Directory.CreateDirectory(Dir);
            foreach (var f in Directory.GetFiles(Dir, "cuon_*.png")) File.Delete(f);
            // mở hộp Đấu Trường đánh dấu đã xem, cửa hàng tắt chấm đỏ...: giữ bản lưu như cũ (như PopupTour)
            var path = App.Save.FilePath;
            byte[] backup = File.Exists(path) ? File.ReadAllBytes(path) : null;
            var d = App.Data;
            var s = App.Save.Data;

            foreach (var (scene, shot) in new[] { (SceneIds.Heroes, "m_tuong"), (SceneIds.Cards, "m_so_the"), (SceneIds.Notebook, "m_so_tay") })
            {
                yield return Go(scene);
                yield return Cap(shot);
                yield return Drag(shot);
            }
            yield return HomeBuild();

            yield return Go(SceneIds.Hub);
            var boxes = new List<(string, Action)>
            {
                ("h_banner_dong", () => ShopSheet.OpenBanners()),
                ("h_cua_hang", () => ShopPage.Open()),
                ("h_ho_so", ProfileDialog.Open),
                ("h_so_phep", () => SoPhepDialog.Open()),
                ("h_cach_choi", HowToDialog.Open),
                ("h_chon_doi", () => App.Modals.Open(AssetDatabase.LoadAssetAtPath<TeamPickerDialog>("Assets/04 Prefabs/Dialogs/ChonDoi.prefab")).Show(new List<string>(s.team), PokiClash.Core.Progress.TeamSlots(s), d.Hero(d.Stage(1).enemies[0].hero), null)),
                ("h_dt_bang_vang", ArenaBoardDialog.Open),
                ("h_dt_bac_mua", () => ArenaSeasonDialog.Open()),
                ("h_dt_quay_doi", () => ArenaShopDialog.Open()),
            };
            foreach (var (name, open) in boxes)
            {
                bool ok;
                try
                {
                    open();
                    ok = true;
                }
                catch (Exception e)
                {
                    Debug.LogWarning($"[Thanh cuộn] {name}: {e}");
                    ok = false;
                }
                if (!ok)
                {
                    App.Modals.CloseAll();
                    continue;
                }
                yield return new WaitForSecondsRealtime(1.1f);
                yield return Cap(name);
                yield return Drag(name);
                App.Modals.CloseAll();
                yield return new WaitForSecondsRealtime(0.35f);
            }
            if (backup != null) File.WriteAllBytes(path, backup);
            else if (File.Exists(path)) File.Delete(path);
            App.Save.Load();
            App.Bars.Refresh();
            yield return Go(SceneIds.Hub);
            Debug.Log($"[Thanh cuộn] Xong: ảnh {Path.GetFullPath(Dir)}");
        }

        // cuộn giữa chừng (như vừa vuốt) rồi chụp: thanh ở giữa rãnh, mũi tên đã tắt nếu người chơi đã vuốt
        static IEnumerator Drag(string name)
        {
            // danh sách dài nhất ở hộp trên cùng (hay ở màn, khi không có hộp)
            var top = App.Modals.TopRoot;
            var cue = Object.FindObjectsByType<ScrollCue>(FindObjectsSortMode.None)
                .Where(c => c.isActiveAndEnabled && c.GetComponent<ScrollRect>().content && (!top || c.transform.IsChildOf(top)))
                .OrderByDescending(c => c.GetComponent<ScrollRect>().content.rect.size.magnitude)
                .FirstOrDefault();
            if (!cue) yield break;
            var sr = cue.GetComponent<ScrollRect>();
            cue.OnBeginDrag(null);
            for (int i = 0; i < 12; i++)
            {
                if (sr.vertical || !sr.horizontal) sr.verticalNormalizedPosition = Mathf.Lerp(1f, 0.5f, (i + 1) / 12f);
                else sr.horizontalNormalizedPosition = Mathf.Lerp(0f, 0.5f, (i + 1) / 12f);
                yield return null;
            }
            yield return new WaitForSecondsRealtime(0.15f);
            yield return Cap(name + "_vuot");
        }

        static IEnumerator HomeBuild()
        {
            yield return Go(SceneIds.Home);
            var home = Object.FindFirstObjectByType<HomeScene>();
            if (!home) yield break;
            yield return new WaitForSecondsRealtime(2f);
            var hb = typeof(HomeScene).GetField("hudBuild", BindingFlags.Instance | BindingFlags.NonPublic)?.GetValue(home) as HomeRingButton;
            if (!hb) yield break;
            hb.Button.SimulateClick();
            yield return new WaitForSecondsRealtime(1.1f);
            yield return Cap("m_nha_xay");
            yield return Drag("m_nha_xay");
            hb.Button.SimulateClick();
            yield return new WaitForSecondsRealtime(0.4f);
        }

        static IEnumerator Go(string scene)
        {
            App.Modals.CloseAll();
            App.Router.Go(scene, null);
            float t0 = Time.realtimeSinceStartup;
            yield return null;
            while ((App.Router.Busy || App.Router.Current != scene) && Time.realtimeSinceStartup - t0 < 30) yield return null;
            yield return new WaitForSecondsRealtime(1f);
        }

        static IEnumerator Cap(string name)
        {
            yield return new WaitForEndOfFrame();
            var tex = ScreenCapture.CaptureScreenshotAsTexture();
            File.WriteAllBytes(Path.Combine(Dir, "cuon_" + name + ".png"), tex.EncodeToPNG());
            Object.Destroy(tex);
        }
    }
}

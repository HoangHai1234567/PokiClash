// Hộp chi tiết tướng, hướng A (người dùng chọn 2026-12-03 sau khi đục Clash of Critters: "không cần thể hiện số sao và thanh tiến trình,
// người chơi cứ up tướng, khi nào tướng tiến hóa được sẽ có noti"). Menu "PokiClash/Prefab/Hộp thoại và màn/Hộp chi tiết tướng: bỏ thanh
// tiến hóa, bong bóng Tiến hóa, nút Dạng" (giá trị tuyệt đối, chạy lại được) sửa Dialogs/ChiTietTuong:
// - thanh tiến hóa (EvolutionStrip) rời cột dưới sân khấu vào lớp "lop_dang" phủ kín màn (như lớp thẻ bài): nền đen mờ chạm để đóng,
//   tờ giấy giữa màn chứa tiêu đề "Các dạng" + thanh phóng to ở chế độ bảng dạng (chỉ chân dung + tên bậc: chạm để chọn dạng hiển
//   thị), dòng "Chạm để đóng" dưới tờ; lớp tắt sẵn. Cột mất hàng thanh nên sân khấu cao thêm (HeroDetailDialog.FitStage lấy chỗ thừa);
// - nút "Dạng" (giấy) đứng đầu hàng nút phải (trước Thẻ bài, Chỉ số);
// - bong bóng xanh "Tiến hóa!" (nút thường + Pulse) góc dưới phải sân khấu, ngay trên hàng nút clip; dòng giá đá ngay trên bong bóng.
//   Con cuối của sân khấu: vẽ trên tướng, tờ chỉ số và nhận chạm trước vùng chạm tướng.
// HeroDetailDialog thấy p.evoBubble thì chạy hướng A (ẩn sao, nhãn bậc sao; nút "Nâng cấp"); prefab chưa chạy menu thì như cũ.
using System.Collections;
using PokiClash.Core;
using PokiClash.UI;
using TMPro;
using UnityEditor;
using UnityEngine;
using UnityEngine.UI;
using Progress = PokiClash.Core.Progress;

namespace PokiClash.EditorTools
{
    public static class HeroEvolveBubbleMenu
    {
        const string DetailPath = "Assets/04 Prefabs/Dialogs/ChiTietTuong.prefab";

        // bong bóng: cỡ, lề phải, đáy (trên hàng nút clip ClipY 8 + ClipH 52 của HeroDetailStageMenu); dòng giá trên bong bóng
        const float BubbleW = 270, BubbleH = 96, BubbleRight = 26, BubbleY = 76, CaptionH = 40, CaptionGap = 4;
        // nút Dạng trong hàng nút phải (cao như nút Thẻ bài / Chỉ số)
        const float ToggleH = 60;
        // lớp bảng dạng: tờ giấy giữa màn chứa tiêu đề + thanh phóng (bề ngang thanh hẹp để mốc đầu / cuối không dạt ra mép màn: soi
        // evoA_bang_dang 2026-12-03, bản 900 × 1,4 tràn 1260 > 1080 và chân dung tối chìm vào nền đen); lề trên (chỗ tiêu đề) / dưới
        // của tờ, khoảng dòng gợi ý dưới tờ; nền đen mờ như lớp thẻ bài
        const float GalleryScale = 1.9f, GalleryW = 460, PanelW = 860, PanelTop = 120, PanelBottom = 44, HintGap = 26, DimAlpha = 0.9f;
        // mốc ở bảng dạng (hàng sao ẩn): tên kéo lên sát chân chân dung (tâm tên dưới điểm chân), huy hiệu mắt thu nhỏ
        const float NameDrop = 26, BadgeScale = 0.75f;

        [MenuItem("PokiClash/Prefab/Hộp thoại và màn/Hộp chi tiết tướng: bỏ thanh tiến hóa, bong bóng Tiến hóa, nút Dạng", priority = 66)]
        public static void Build()
        {
            var assets = Load<UiAssets>();
            if (!assets || !assets.prefabs)
            {
                Debug.LogError("[Tiến hóa A] Không thấy UiAssets / UiKit.");
                return;
            }
            Theme.Init(assets);
            var kit = assets.prefabs;
            var root = PrefabUtility.LoadPrefabContents(DetailPath);
            try
            {
                var dlg = root.GetComponentInChildren<HeroDetailDialog>(true);
                if (!dlg)
                {
                    Debug.LogError("[Tiến hóa A] ChiTietTuong thiếu HeroDetailDialog.");
                    return;
                }
                var so = new SerializedObject(dlg);
                Object Ref(string path) => so.FindProperty(path).objectReferenceValue;
                var viewer = (HeroViewer)Ref("p.viewer");
                var stage = (RectTransform)viewer.transform.parent; // o_xem_nen
                var evo = (EvolutionStrip)Ref("p.evolution");
                var btnRow = Find(stage, "hang_nut_phai") as RectTransform;
                if (!evo || !btnRow)
                {
                    Debug.LogError("[Tiến hóa A] Thiếu thanh tiến hóa hoặc hàng nút phải (chạy menu \"Hộp chi tiết tướng: sân khấu, tờ chỉ số, lớp thẻ bài\" trước).");
                    return;
                }
                var sheetRoot = root.GetComponentInChildren<ModalSheet>(true);
                var layerParent = sheetRoot ? sheetRoot.transform : root.transform;

                // ---------- lớp bảng dạng (dựng lại: giữ thanh, xoá phần còn lại) ----------
                var evoRt = (RectTransform)evo.transform;
                float evoH = evoRt.rect.height > 1 ? evoRt.rect.height : 202;
                var le = evo.GetComponent<LayoutElement>();
                if (le && le.preferredHeight > 1) evoH = le.preferredHeight;
                var old = Find(layerParent, "lop_dang");
                if (old)
                {
                    evoRt.SetParent(layerParent, false);
                    Object.DestroyImmediate(old.gameObject);
                }
                var layer = Node(layerParent, "lop_dang", typeof(CanvasGroup));
                layer.anchorMin = Vector2.zero;
                layer.anchorMax = Vector2.one;
                layer.offsetMin = layer.offsetMax = Vector2.zero;
                layer.SetAsLastSibling();
                var lg = layer.GetComponent<CanvasGroup>();
                lg.alpha = 1;
                lg.blocksRaycasts = lg.interactable = false;
                var dim = Node(layer, "nen_den", typeof(Image), typeof(ClickCatcher));
                dim.anchorMin = Vector2.zero;
                dim.anchorMax = Vector2.one;
                dim.offsetMin = dim.offsetMax = Vector2.zero;
                var dimImg = dim.GetComponent<Image>();
                dimImg.sprite = null;
                dimImg.color = new Color(0.05f, 0.035f, 0.025f, DimAlpha);
                dimImg.raycastTarget = true;
                // tờ giấy không nhận chạm: chạm tờ hay nền đều rơi xuống nen_den (đóng); chạm chân dung (ClickCatcher của mốc) thì chọn dạng
                var center = new Vector2(0.5f, 0.5f);
                var panel = HomeSceneMenu.Img(layer, "to_giay", Sketch.Panel, Theme.CardFill, false, true);
                evoRt.SetParent(panel.transform, false);
                evoRt.anchorMin = evoRt.anchorMax = center;
                evoRt.pivot = center;
                evoRt.anchoredPosition = Vector2.zero;
                evoRt.sizeDelta = new Vector2(GalleryW, evoH);
                evoRt.localScale = Vector3.one;
                if (le) le.ignoreLayout = true;
                evo.gameObject.SetActive(true);
                var es = new SerializedObject(evo);
                es.FindProperty("gallery").boolValue = true;
                es.ApplyModifiedPropertiesWithoutUndo();
                // tên sát chân dung, huy hiệu nhỏ; đo phần thấy được (đỉnh chân dung → đáy tên) trong toạ độ thanh để tờ ôm vừa
                var (top, bottom) = GalleryNodes(es, evoRt);
                float ch = (top - bottom) * GalleryScale, ph = ch + PanelTop + PanelBottom;
                Place(panel.rectTransform, center, center, Vector2.zero, new Vector2(PanelW, ph));
                evoRt.localScale = new Vector3(GalleryScale, GalleryScale, 1);
                evoRt.anchoredPosition = new Vector2(0, -ph / 2 + PanelBottom + ch / 2 - GalleryScale * (top + bottom) / 2);
                var title = Text(panel.transform, "tieu_de", Theme.Title, 50, Theme.Text, TextAlignmentOptions.Center);
                Place(title.rectTransform, new Vector2(0.5f, 1), new Vector2(0.5f, 1), new Vector2(0, -30), new Vector2(PanelW - 80, 66));
                title.text = "Các dạng";
                var hint = Text(layer, "goi_y", Theme.Body, 30, new Color(1, 1, 1, 0.75f), TextAlignmentOptions.Center);
                Place(hint.rectTransform, center, new Vector2(0.5f, 1), new Vector2(0, -ph / 2 - HintGap), new Vector2(800, 44));
                hint.text = "Chạm để đóng";
                layer.gameObject.SetActive(false);

                // ---------- nút Dạng: đầu hàng nút phải ----------
                Remove(btnRow, "nut_dang");
                var looks = ((GameObject)PrefabUtility.InstantiatePrefab(kit.buttonTiny.gameObject, btnRow)).GetComponent<SketchButton>();
                looks.name = "nut_dang";
                looks.Rect.sizeDelta = new Vector2(160, ToggleH);
                looks.SetText("Dạng");
                looks.SetRole(BtnColor.Paper);
                looks.FitWidth();
                looks.transform.SetSiblingIndex(0);

                // ---------- bong bóng Tiến hóa + dòng giá ----------
                Remove(stage, "bong_tien_hoa");
                Remove(stage, "gia_tien_hoa");
                var bubble = ((GameObject)PrefabUtility.InstantiatePrefab(kit.buttonNormal.gameObject, stage)).GetComponent<SketchButton>();
                bubble.name = "bong_tien_hoa";
                bubble.SetRole(BtnColor.Green);
                bubble.SetText("Tiến hóa!");
                Place(bubble.Rect, new Vector2(1, 0), new Vector2(1, 0), new Vector2(-BubbleRight, BubbleY), new Vector2(BubbleW, BubbleH));
                var pulse = bubble.gameObject.AddComponent<Pulse>();
                pulse.enabled = false; // Render bật khi đủ đá + cấp
                bubble.gameObject.SetActive(false);
                var caption = Text(stage, "gia_tien_hoa", Theme.Body, 30, Theme.Text, TextAlignmentOptions.Center);
                Place(caption.rectTransform, new Vector2(1, 0), new Vector2(0.5f, 0), new Vector2(-BubbleRight - BubbleW / 2, BubbleY + BubbleH + CaptionGap),
                    new Vector2(BubbleW + 60, CaptionH));
                caption.enableAutoSizing = true;
                caption.fontSizeMax = 30;
                caption.fontSizeMin = 20;
                caption.gameObject.SetActive(false);
                caption.transform.SetAsLastSibling();
                bubble.transform.SetAsLastSibling();

                so.FindProperty("p.evoBubble").objectReferenceValue = bubble;
                so.FindProperty("p.evoPulse").objectReferenceValue = pulse;
                so.FindProperty("p.evoCaption").objectReferenceValue = caption;
                so.FindProperty("p.looksButton").objectReferenceValue = looks;
                so.FindProperty("p.looksLayer").objectReferenceValue = lg;
                so.FindProperty("p.looksClose").objectReferenceValue = dim.GetComponent<ClickCatcher>();
                so.FindProperty("p.looksTitle").objectReferenceValue = title;
                so.ApplyModifiedPropertiesWithoutUndo();
                PrefabUtility.SaveAsPrefabAsset(root, DetailPath);
                Debug.Log($"[Tiến hóa A] {DetailPath}: thanh tiến hóa vào lớp bảng dạng (cao {evoH:0}, phóng {GalleryScale}), nút Dạng, bong bóng Tiến hóa.");
            }
            finally
            {
                PrefabUtility.UnloadPrefabContents(root);
            }
        }

        // ---------- tour thử (đang Play) ----------
        // Đặt tạm tướng đầu đội có nhiều dạng (không có thì tướng nhiều dạng đầu tiên) ở đúng bước tiến hóa, đủ đá + cấp; chụp lưới Tướng
        // (quầng xanh ô tiến hóa được), hộp chi tiết (bong bóng Tiến hóa, không sao / thanh), bảng dạng; lùi một bước lên sao rồi mở lại
        // (không bong bóng, dòng "Nâng cấp"). Xong nạp lại bản lưu từ đĩa. Ảnh: Temp/PokiShots/evoA_*.png.
        [MenuItem("PokiClash/Thử/Tướng/Hộp tướng hướng A: bong bóng Tiến hóa + bảng dạng (đang Play)")]
        static void Try()
        {
            if (!EditorApplication.isPlaying || App.I == null)
            {
                Debug.LogWarning("[Tiến hóa A] Cần đang Play và game đã khởi động xong.");
                return;
            }
            App.I.StartCoroutine(RunTry());
        }

        static IEnumerator RunTry()
        {
            BootTitle.Dismiss();
            var s = App.Save.Data;
            var d = App.Data;
            var cfg = d.Cfg;
            try
            {
                HeroDef hero = null;
                foreach (var id in s.team)
                {
                    var h = d.Hero(id);
                    if (h != null && StarTier.Tiers(h) > 1)
                    {
                        hero = h;
                        break;
                    }
                }
                if (hero == null) hero = d.Heroes.Find(h => StarTier.Tiers(h) > 1);
                if (hero == null)
                {
                    Debug.LogWarning("[Tiến hóa A] Không có tướng nhiều dạng.");
                    yield break;
                }
                var hp = s.Hero(hero.id);
                hp.owned = true;
                hp.star = 1;
                int prev = 1;
                for (int i = 0; i < 40 && Progress.NextStep(s, d, hero.id) == Progress.StarStep.StarUp; i++)
                {
                    prev = hp.star;
                    hp.star = StarTier.NextStop(cfg, hero, hp.star);
                }
                var cost = Progress.EvolveCost(s, d, hero.id);
                s.evoStones = Mathf.Max(s.evoStones, cost.stones);
                if (s.level < cost.level) s.level = cost.level;
                Debug.Log($"[Tiến hóa A] {hero.id}: sao {hp.star}, bước {Progress.NextStep(s, d, hero.id)}, tiến hóa được {Progress.CanEvolve(s, d, hero.id)}");

                App.Router.Go(SceneIds.Hub);
                yield return WaitScene(SceneIds.Hub);
                App.Router.Go(SceneIds.Heroes);
                yield return WaitScene(SceneIds.Heroes);
                yield return new WaitForSecondsRealtime(0.8f);
                yield return Shot("evoA_luoi");

                HeroDetail.Open(hero.id);
                yield return new WaitForSecondsRealtime(1.4f);
                yield return Shot("evoA_chi_tiet");
                var dlg = Object.FindAnyObjectByType<HeroDetailDialog>();
                var looks = FindButton(dlg, "nut_dang");
                if (looks)
                {
                    looks.SimulateClick();
                    yield return new WaitForSecondsRealtime(0.7f);
                    yield return Shot("evoA_bang_dang");
                }
                else Debug.LogWarning("[Tiến hóa A] Không thấy nút Dạng (chưa chạy menu dựng?).");
                App.Modals.CloseAll();
                yield return new WaitForSecondsRealtime(0.4f);

                hp.star = prev; // một bước trước bước tiến hóa: không bong bóng
                HeroDetail.Open(hero.id);
                yield return new WaitForSecondsRealtime(1.2f);
                yield return Shot("evoA_chua_toi");
                App.Modals.CloseAll();
                Debug.Log("[Tiến hóa A] Đã chụp " + PlayTour.ShotDir + "/evoA_*.png");
            }
            finally
            {
                App.Save.Load();
                App.Bars.Refresh();
            }
        }

        static IEnumerator WaitScene(string id)
        {
            float t0 = Time.realtimeSinceStartup;
            while ((App.Router.Busy || App.Router.Current != id) && Time.realtimeSinceStartup - t0 < 30) yield return null;
        }

        static SketchButton FindButton(Component root, string name)
        {
            if (!root) return null;
            foreach (var b in root.GetComponentsInChildren<SketchButton>(true))
                if (b.name == name) return b;
            return null;
        }

        // như HeroDetailStageMenu.Shot: tự vẽ mọi camera vào ảnh tạm (Game view không cần đang hiện)
        static IEnumerator Shot(string name)
        {
            yield return null;
            int w = Screen.width, h = Screen.height;
            var cams = Camera.allCameras;
            System.Array.Sort(cams, (x, y) => x.depth.CompareTo(y.depth));
            foreach (var c in cams)
                if (c.targetTexture) c.Render();
            var rt = RenderTexture.GetTemporary(w, h, 24, RenderTextureFormat.ARGB32);
            var prevRt = RenderTexture.active;
            foreach (var c in cams)
            {
                if (c.targetTexture) continue;
                c.targetTexture = rt;
                c.Render();
                c.targetTexture = null;
            }
            RenderTexture.active = rt;
            var tex = new Texture2D(w, h, TextureFormat.RGB24, false);
            tex.ReadPixels(new Rect(0, 0, w, h), 0, 0);
            tex.Apply();
            RenderTexture.active = prevRt;
            RenderTexture.ReleaseTemporary(rt);
            System.IO.Directory.CreateDirectory(PlayTour.ShotDir);
            System.IO.File.WriteAllBytes(System.IO.Path.Combine(PlayTour.ShotDir, name + ".png"), tex.EncodeToPNG());
            Object.Destroy(tex);
        }

        // ---------- công cụ dựng ----------

        // Mốc của bảng dạng: tên kéo lên ngay dưới chân chân dung, huy hiệu mắt thu nhỏ (giá trị tuyệt đối). Trả đỉnh chân dung và đáy tên
        // trong toạ độ của thanh (chưa phóng) để tờ giấy ôm vừa; mọi mốc cùng hàng nên đo mốc đầu.
        static (float top, float bottom) GalleryNodes(SerializedObject es, RectTransform strip)
        {
            var nodes = es.FindProperty("nodes");
            float ph = es.FindProperty("portraitHeight").floatValue;
            float top = 0, bottom = 0;
            bool measured = false;
            for (int i = 0; i < nodes.arraySize; i++)
            {
                var el = nodes.GetArrayElementAtIndex(i);
                var portrait = el.FindPropertyRelative("portrait").objectReferenceValue as Component;
                var name = el.FindPropertyRelative("name").objectReferenceValue as TextMeshProUGUI;
                var badge = el.FindPropertyRelative("shownBadge").objectReferenceValue as GameObject;
                if (!portrait || !name) continue;
                var prt = (RectTransform)portrait.transform;
                var nrt = name.rectTransform;
                nrt.anchoredPosition = new Vector2(nrt.anchoredPosition.x, prt.anchoredPosition.y - NameDrop);
                if (badge) badge.transform.localScale = new Vector3(BadgeScale, BadgeScale, 1);
                if (measured) continue;
                var rail = es.FindProperty("rail").objectReferenceValue as RectTransform;
                foreach (var rt in new[] { strip, rail, (RectTransform)el.FindPropertyRelative("root").objectReferenceValue, prt, nrt })
                    if (rt) rt.ForceUpdateRectTransforms();
                float h = Mathf.Max(ph, prt.rect.height);
                top = strip.InverseTransformPoint(prt.TransformPoint(new Vector3(0, h * (1 - prt.pivot.y), 0))).y;
                bottom = strip.InverseTransformPoint(nrt.TransformPoint(new Vector3(0, nrt.rect.yMin, 0))).y;
                measured = true;
            }
            if (!measured)
            {
                top = strip.rect.yMax;
                bottom = strip.rect.yMin;
            }
            return (top, bottom);
        }

        static T Load<T>() where T : Object
        {
            var g = AssetDatabase.FindAssets("t:" + typeof(T).Name);
            return g.Length == 0 ? null : AssetDatabase.LoadAssetAtPath<T>(AssetDatabase.GUIDToAssetPath(g[0]));
        }

        static Transform Find(Transform t, string name)
        {
            foreach (Transform c in t)
                if (c.name == name) return c;
            return null;
        }

        static void Remove(Transform parent, string name)
        {
            for (int i = parent.childCount - 1; i >= 0; i--)
                if (parent.GetChild(i).name == name) Object.DestroyImmediate(parent.GetChild(i).gameObject);
        }

        static RectTransform Node(Transform parent, string name, params System.Type[] comps)
        {
            var go = new GameObject(name, typeof(RectTransform));
            foreach (var c in comps) go.AddComponent(c);
            go.transform.SetParent(parent, false);
            return (RectTransform)go.transform;
        }

        static void Place(RectTransform rt, Vector2 anchor, Vector2 pivot, Vector2 pos, Vector2 size)
        {
            rt.anchorMin = rt.anchorMax = anchor;
            rt.pivot = pivot;
            rt.anchoredPosition = pos;
            rt.sizeDelta = size;
        }

        static TextMeshProUGUI Text(Transform parent, string name, TMP_FontAsset font, float size, Color color, TextAlignmentOptions align)
        {
            var t = Node(parent, name, typeof(TextMeshProUGUI)).GetComponent<TextMeshProUGUI>();
            t.font = font;
            t.fontSize = size;
            t.color = color;
            t.alignment = align;
            t.textWrappingMode = TextWrappingModes.NoWrap;
            t.overflowMode = TextOverflowModes.Overflow;
            t.raycastTarget = false;
            t.text = "";
            return t;
        }
    }
}

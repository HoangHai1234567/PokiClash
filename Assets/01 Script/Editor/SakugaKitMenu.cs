// Bộ control sakuga: chuyển động, nhịp, số đo của repo sakuga-vfx (Justin Finkelman, MIT), lớp áo theo theme game (2026-11-28, người
// dùng: "làm các hiệu ứng này sang theme của mình, làm lại setting cho đẹp").
// Menu "PokiClash/Prefab/Giao diện chung/Sakuga: lớp hiệu ứng, công tắc, thanh trượt + Sổ tay" hoặc cờ Temp/sakuga_build.flag (tự chạy
// khi Unity biên dịch xong và không Play). Chạy lại được:
// 1) cách nhập Baked/Sakuga/cong_tac_khung.png (43 khung công tắc của repo, chữ CLICK!; ArtGen/Sakuga/bake_chu.py): ảnh thường, tối đa
//    4096, ASTC 6x6, không mipmap;
// 2) Kit/SakugaLop.prefab: lớp hiệu ứng phủ màn (SakugaFx, material Plain) + 3 ô chữ; ảnh chữ Kit/Resources/Sakuga/chu_*.png;
// 3) Kit/SakugaCongTac.prefab (nút 108 × 54 px CSS × K) và Kit/SakugaThanhTruot.prefab (hộp 230 × 46 × K);
// 4) Screens/Notebook: bốn nút Bật/Tắt thành công tắc (nút cũ ẩn, giữ tham chiếu cho menu cũ), thêm dòng "Nhạc" và "Tiếng động" (thanh
//    trượt âm lượng) dưới "Âm thanh", dòng Ngôn ngữ thành radio, lớp hiệu ứng làm con cuối của canvas màn; rồi xếp các dòng vào 4 thẻ
//    giấy màu có băng keo (Âm thanh / Chơi / Ngôn ngữ / Hướng dẫn), mỗi dòng một icon vẽ tay (03 Art/Icons/CaiDat), gạch chì ngăn dòng;
//    mọi hình sakuga trong Sổ tay dùng material Kit + bảng texel sk_Sakuga (Baked/Sketch);
// 5) thanh tải màn mở game (ChuyenTau, PatchVoyage: lớp hiệu ứng + SakugaProgress trên thanh; ShipBuild gọi lại khi dựng lại bến tàu)
//    và thông báo (App.prefab "Thong bao", PatchToasts: lớp hiệu ứng cho ToastService);
// 6) tờ xem trước trong cảnh preview (không Play): ArtGen/Sakuga/xem/sakuga_xem.png.
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using PokiClash.UI;
using TMPro;
using UnityEditor;
using UnityEngine;
using UnityEngine.UI;
using Object = UnityEngine.Object;

namespace PokiClash.EditorTools
{
    public static class SakugaKitMenu
    {
        const float K = SakugaFx.K;
        const string Kit = "Assets/04 Prefabs/Kit";
        const string LayerPath = Kit + "/SakugaLop.prefab";
        const string TogglePath = Kit + "/SakugaCongTac.prefab";
        const string SliderPath = Kit + "/SakugaThanhTruot.prefab";
        const string NotebookPath = "Assets/04 Prefabs/Screens/Notebook.prefab";
        const string FramesPath = "Assets/03 Art/Baked/Sakuga/cong_tac_khung.png";
        const string WordDir = "Assets/03 Art/Kit/Resources/Sakuga/";
        const string PalettePath = "Assets/03 Art/Baked/Sketch/sk_Sakuga.png";
        const string IconDir = "Assets/03 Art/Icons/CaiDat/";
        static Texture2D pal;
        static readonly string[] WordFiles = { "chu_bam", "chu_click", "chu_pop", "chu_whoosh", "chu_skid", "chu_rumble" }; // theo SkWord
        public const string MusicRow = "hang_Nhac", SfxRow = "hang_TiengDong", MusicLabel = "Nhạc", SfxLabel = "Tiếng động";
        static readonly Vector2 ToggleSize = new Vector2(108, 54) * K;
        static readonly Vector2 SliderBox = new Vector2(230, 46) * K;

        [MenuItem("PokiClash/Prefab/Giao diện chung/Sakuga: lớp hiệu ứng, công tắc, thanh trượt + Sổ tay", priority = 71)]
        public static void Build()
        {
            Init();
            pal = Palette();
            FramesImport();
            BuildLayer();
            BuildToggle();
            BuildSlider();
            AssetDatabase.SaveAssets();
            string nb = Notebook();
            Debug.Log("[Sakuga] Đã dựng Kit/SakugaLop, Kit/SakugaCongTac, Kit/SakugaThanhTruot; Sổ tay: " + nb);
            PatchVoyage();
            PatchToasts();
            Preview();
        }

        static void Init()
        {
            var assets = AssetDatabase.LoadAssetAtPath<UiAssets>(AssetDatabase.GUIDToAssetPath(AssetDatabase.FindAssets("t:UiAssets")[0]));
            Theme.Init(assets);
        }

        // bảng texel mã hoá 4 × 1 cho material Kit: mực (G = 1), tô trơn, vân sáp sáng (B = 1), vân sáp tối (B = 0,5); tuyến tính, lọc điểm
        static Texture2D Palette()
        {
            var tex = new Texture2D(4, 1, TextureFormat.RGBA32, false, true);
            tex.SetPixels32(new[] { new Color32(0, 255, 0, 255), new Color32(255, 0, 0, 255), new Color32(255, 0, 255, 255), new Color32(255, 0, 128, 255) });
            tex.Apply();
            File.WriteAllBytes(Path.GetFullPath(PalettePath), tex.EncodeToPNG());
            Object.DestroyImmediate(tex);
            AssetDatabase.ImportAsset(PalettePath, ImportAssetOptions.ForceUpdate);
            var ti = (TextureImporter)AssetImporter.GetAtPath(PalettePath);
            ti.textureType = TextureImporterType.Default;
            ti.sRGBTexture = false;
            ti.mipmapEnabled = false;
            ti.filterMode = FilterMode.Point;
            ti.wrapMode = TextureWrapMode.Clamp;
            ti.npotScale = TextureImporterNPOTScale.None;
            ti.alphaIsTransparency = false;
            ti.textureCompression = TextureImporterCompression.Uncompressed;
            foreach (var pf in new[] { "Android", "iPhone" })
            {
                var ps = ti.GetPlatformTextureSettings(pf);
                ps.overridden = true;
                ps.format = TextureImporterFormat.RGBA32;
                ps.maxTextureSize = 32;
                ti.SetPlatformTextureSettings(ps);
            }
            ti.SaveAndReimport();
            return AssetDatabase.LoadAssetAtPath<Texture2D>(PalettePath);
        }

        // hình sakuga vẽ bằng material Kit + bảng texel (viền mực nâu, tô vân sáp)
        static T Kitted<T>(T g) where T : Graphic
        {
            g.material = Theme.Kit;
            g.raycastTarget = false;
            if (g is SakugaGraphic sg) sg.SetPalette(pal);
            return g;
        }

        static void FramesImport()
        {
            var ti = (TextureImporter)AssetImporter.GetAtPath(FramesPath);
            if (!ti)
            {
                Debug.LogError("[Sakuga] Thiếu " + FramesPath + " (chạy ArtGen/Sakuga/bake_chu.py)");
                return;
            }
            ti.textureType = TextureImporterType.Default;
            ti.sRGBTexture = true;
            ti.alphaIsTransparency = true;
            ti.mipmapEnabled = false;
            ti.filterMode = FilterMode.Bilinear;
            ti.wrapMode = TextureWrapMode.Clamp;
            ti.npotScale = TextureImporterNPOTScale.None;
            ti.maxTextureSize = 4096;
            ti.textureCompression = TextureImporterCompression.Compressed;
            foreach (var pf in new[] { "Android", "iPhone" })
            {
                var ps = ti.GetPlatformTextureSettings(pf);
                ps.overridden = true;
                ps.maxTextureSize = 4096;
                ps.format = TextureImporterFormat.ASTC_6x6;
                ti.SetPlatformTextureSettings(ps);
            }
            ti.SaveAndReimport();
        }

        // ---------- dựng ----------

        static RectTransform Node(string name, Transform parent, params Type[] comps)
        {
            var go = new GameObject(name, new[] { typeof(RectTransform) }.Concat(comps).ToArray()) { layer = 5 };
            var rt = (RectTransform)go.transform;
            if (parent) rt.SetParent(parent, false);
            rt.anchorMin = rt.anchorMax = rt.pivot = new Vector2(0.5f, 0.5f);
            return rt;
        }

        static void Stretch(RectTransform rt, float inset = 0, float insetY = -1)
        {
            if (insetY < 0) insetY = inset;
            rt.anchorMin = Vector2.zero;
            rt.anchorMax = Vector2.one;
            rt.pivot = new Vector2(0.5f, 0.5f);
            rt.offsetMin = new Vector2(inset, insetY);
            rt.offsetMax = new Vector2(-inset, -insetY);
        }

        static T Plain<T>(T g) where T : Graphic
        {
            g.material = Theme.Plain;
            g.raycastTarget = false;
            return g;
        }

        static Image Hit(RectTransform parent, float padY)
        {
            var img = Node("vung_cham", parent, typeof(CanvasRenderer), typeof(Image)).GetComponent<Image>();
            Stretch(img.rectTransform, 0, -padY);
            img.material = Theme.Plain;
            img.color = new Color(1, 1, 1, 0);
            img.raycastTarget = true;
            img.rectTransform.SetAsFirstSibling();
            return img;
        }

        static void Save(GameObject root, string path)
        {
            try
            {
                PrefabUtility.SaveAsPrefabAsset(root, path);
            }
            finally
            {
                Object.DestroyImmediate(root);
            }
        }

        static void BuildLayer()
        {
            var rt = Node("SakugaLop", null, typeof(CanvasRenderer), typeof(SakugaFx), typeof(LayoutElement));
            Stretch(rt);
            rt.GetComponent<LayoutElement>().ignoreLayout = true;
            var fx = rt.GetComponent<SakugaFx>();
            fx.material = Theme.Kit;
            fx.raycastTarget = false;
            var slots = new Image[4];
            for (int i = 0; i < slots.Length; i++)
            {
                var img = Plain(Node("chu_" + i, rt, typeof(CanvasRenderer), typeof(Image)).GetComponent<Image>());
                img.enabled = false;
                slots[i] = img;
            }
            var sprites = WordFiles.Select(f => AssetDatabase.LoadAssetAtPath<Sprite>(WordDir + f + ".png")).ToArray();
            for (int i = 0; i < sprites.Length; i++)
                if (!sprites[i])
                    Debug.LogWarning("[Sakuga] Thiếu ảnh chữ " + WordDir + WordFiles[i] + ".png");
            fx.Setup(pal, slots, sprites);
            Save(rt.gameObject, LayerPath);
        }

        static void BuildToggle()
        {
            var rt = Node("SakugaCongTac", null, typeof(SakugaToggle));
            rt.sizeDelta = ToggleSize;
            var hit = Hit(rt, 0);
            // tranh 150 × 162,5 px CSS; tâm nút ở 115,6 px tính từ mép trên tranh
            var raw = Plain(Node("khung", rt, typeof(CanvasRenderer), typeof(RawImage)).GetComponent<RawImage>());
            raw.rectTransform.sizeDelta = new Vector2(150, 162.5f) * K;
            raw.rectTransform.pivot = new Vector2(0.5f, 1 - 115.6f / 162.5f);
            raw.rectTransform.anchoredPosition = Vector2.zero;
            raw.texture = AssetDatabase.LoadAssetAtPath<Texture2D>(FramesPath);
            raw.uvRect = new Rect(0, 1 - 1f / SakugaToggle.Rows, 1f / SakugaToggle.Cols, 1f / SakugaToggle.Rows);
            rt.GetComponent<SakugaToggle>().Setup(raw, hit);
            Save(rt.gameObject, TogglePath);
        }

        static void BuildSlider()
        {
            var rt = Node("SakugaThanhTruot", null, typeof(SakugaSlider));
            rt.sizeDelta = SliderBox;
            Hit(rt, 8 * K);
            // rãnh: cao 14, cách đỉnh 16 (giữa hộp 46), viền 3,2, ruột trắng, phần đầy pri
            var trk = Kitted(Node("ranh", rt, typeof(CanvasRenderer), typeof(SakugaCapsule)).GetComponent<SakugaCapsule>());
            trk.rectTransform.anchorMin = new Vector2(0, 0.5f);
            trk.rectTransform.anchorMax = new Vector2(1, 0.5f);
            trk.rectTransform.offsetMin = new Vector2(0, -7 * K);
            trk.rectTransform.offsetMax = new Vector2(0, 7 * K);
            trk.color = SakugaGraphic.Card;
            trk.border = 3.2f * K;
            trk.fillExtra = 6 * K;
            // núm: tròn 28, viền 3,2, ruột trắng
            var th = Kitted(Node("num", rt, typeof(CanvasRenderer), typeof(SakugaCircle)).GetComponent<SakugaCircle>());
            th.rectTransform.sizeDelta = new Vector2(28, 28) * K;
            th.color = SakugaGraphic.Card;
            th.border = 3.2f * K;
            th.dotSize = 0;
            // bong bóng số: cao ~25,5, đỉnh -30 so với đỉnh hộp; gốc xoay 50 % 160 %
            var bub = Kitted(Node("so", rt, typeof(CanvasRenderer), typeof(SakugaBubble)).GetComponent<SakugaBubble>());
            float bh = 25.5f * K;
            bub.rectTransform.sizeDelta = new Vector2(46 * K, bh);
            bub.rectTransform.pivot = new Vector2(0.5f, -0.6f);
            bub.rectTransform.localPosition = new Vector3(0, SliderBox.y * 0.5f - (-30 + 1.6f * 25.5f) * K, 0);
            bub.color = SakugaGraphic.Card;
            bub.border = 2.6f * K;
            bub.radius = 9 * K;
            bub.tipW = 5 * K;
            bub.tipH = 7 * K;
            var txt = Node("chu", bub.rectTransform, typeof(CanvasRenderer), typeof(TextMeshProUGUI)).GetComponent<TextMeshProUGUI>();
            Stretch(txt.rectTransform);
            txt.font = Theme.Bold;
            txt.fontSharedMaterial = Theme.Bold.material;
            txt.fontSize = 13 * K;
            txt.color = SakugaGraphic.Ink;
            txt.alignment = TextAlignmentOptions.Center;
            txt.enableWordWrapping = false;
            txt.raycastTarget = false;
            txt.text = "100%";
            rt.GetComponent<SakugaSlider>().Setup(trk, th, bub.rectTransform, txt);
            Save(rt.gameObject, SliderPath);
        }

        // ---------- Sổ tay ----------

        static string Notebook()
        {
            var togglePrefab = AssetDatabase.LoadAssetAtPath<GameObject>(TogglePath);
            var sliderPrefab = AssetDatabase.LoadAssetAtPath<GameObject>(SliderPath);
            var layerPrefab = AssetDatabase.LoadAssetAtPath<GameObject>(LayerPath);
            var contents = PrefabUtility.LoadPrefabContents(NotebookPath);
            var log = new List<string>();
            try
            {
                var scene = contents.GetComponentInChildren<NotebookScene>(true);
                var so = new SerializedObject(scene);
                foreach (var (oldF, newF) in new[] { ("p.sound", "p.soundT"), ("p.hints", "p.hintsT"), ("p.haptics", "p.hapticsT"), ("p.lowFlash", "p.flashT") })
                {
                    var nw = so.FindProperty(newF);
                    var old = (SketchButton)so.FindProperty(oldF).objectReferenceValue;
                    if (nw.objectReferenceValue || !old) continue;
                    var go = (GameObject)PrefabUtility.InstantiatePrefab(togglePrefab, old.transform.parent);
                    go.name = "cong_tac";
                    go.transform.SetSiblingIndex(old.transform.GetSiblingIndex() + 1);
                    ((RectTransform)go.transform).sizeDelta = ToggleSize;
                    old.gameObject.SetActive(false);
                    nw.objectReferenceValue = go.GetComponent<SakugaToggle>();
                    log.Add("công tắc " + old.transform.parent.name);
                }

                // thanh trượt âm lượng: hai dòng mới dưới "Âm thanh"
                var soundBtn = (SketchButton)so.FindProperty("p.sound").objectReferenceValue;
                TextMeshProUGUI rowLabel = null;
                if (soundBtn)
                {
                    var soundRow = soundBtn.transform.parent;
                    rowLabel = Label(soundRow);
                    int at = soundRow.GetSiblingIndex();
                    foreach (var (field, rowName, label) in new[] { ("p.music", MusicRow, MusicLabel), ("p.sfx", SfxRow, SfxLabel) })
                    {
                        at++;
                        var prop = so.FindProperty(field);
                        if (prop.objectReferenceValue) continue;
                        var row = Object.Instantiate(soundRow.gameObject, soundRow.parent, false);
                        row.name = rowName;
                        row.transform.SetSiblingIndex(at);
                        RectTransform labelRt = null;
                        for (int i = row.transform.childCount - 1; i >= 0; i--)
                        {
                            var c = row.transform.GetChild(i);
                            var tmp = c.GetComponent<TextMeshProUGUI>();
                            if (tmp && !c.GetComponentInChildren<SketchButton>(true) && !c.GetComponentInChildren<SakugaToggle>(true))
                            {
                                tmp.text = label;
                                labelRt = (RectTransform)c;
                                continue;
                            }
                            Object.DestroyImmediate(c.gameObject);
                        }
                        var sl = (GameObject)PrefabUtility.InstantiatePrefab(sliderPrefab, row.transform);
                        sl.name = "thanh_truot";
                        float w = Mathf.Clamp(Avail(soundRow, labelRt), 300, SliderBox.x);
                        ((RectTransform)sl.transform).sizeDelta = new Vector2(w, SliderBox.y);
                        // dòng cao thêm cho bong bóng số nằm trên núm
                        var le = row.GetComponent<LayoutElement>();
                        if (le && le.preferredHeight > 0) le.preferredHeight = Mathf.Max(le.preferredHeight, 150);
                        prop.objectReferenceValue = sl.GetComponent<SakugaSlider>();
                        log.Add($"dòng {label} (thanh {w:0})");
                    }
                }

                // Ngôn ngữ: radio hai lựa chọn xếp ngang
                var langR = so.FindProperty("p.languageR");
                var langBtn = (SketchButton)so.FindProperty("p.language").objectReferenceValue;
                if (!langR.objectReferenceValue && langBtn)
                {
                    var row = langBtn.transform.parent;
                    var lbl = Label(row) ?? rowLabel;
                    var box = Node("chon_ngon_ngu", row, typeof(CanvasRenderer), typeof(Image), typeof(SakugaRadio));
                    box.SetSiblingIndex(langBtn.transform.GetSiblingIndex() + 1);
                    var boxImg = box.GetComponent<Image>(); // vùng bấm chung, trong suốt
                    boxImg.material = Theme.Plain;
                    boxImg.color = new Color(1, 1, 1, 0);
                    float avail = Mathf.Clamp(Avail(row, lbl ? lbl.rectTransform : null), 340, 520);
                    box.sizeDelta = new Vector2(avail, 84);
                    float dot = 32 * K, gap = 12 * K, optW = (avail - 24) / 2;
                    var opts = new RectTransform[2];
                    var dots = new SakugaCircle[2];
                    var texts = new TextMeshProUGUI[2];
                    string[] init = { "Tiếng Việt", "English" };
                    for (int i = 0; i < 2; i++)
                    {
                        var o = Node("lua_chon_" + i, box);
                        o.anchorMin = o.anchorMax = new Vector2(0, 0.5f);
                        o.pivot = new Vector2(0, 0.5f);
                        o.sizeDelta = new Vector2(optW, 84);
                        o.anchoredPosition = new Vector2(i * (optW + 24), 0);
                        var d = Kitted(Node("cham", o, typeof(CanvasRenderer), typeof(SakugaCircle)).GetComponent<SakugaCircle>());
                        d.rectTransform.anchorMin = d.rectTransform.anchorMax = new Vector2(0, 0.5f);
                        d.rectTransform.pivot = new Vector2(0, 0.5f);
                        d.rectTransform.sizeDelta = new Vector2(dot, dot);
                        d.rectTransform.anchoredPosition = Vector2.zero;
                        d.color = SakugaGraphic.Card;
                        d.border = 3.2f * K;
                        d.dotSize = 19f / 32f;
                        d.dotColor = SakugaGraphic.Pri;
                        var t = Node("chu", o, typeof(CanvasRenderer), typeof(TextMeshProUGUI)).GetComponent<TextMeshProUGUI>();
                        t.rectTransform.anchorMin = new Vector2(0, 0);
                        t.rectTransform.anchorMax = new Vector2(1, 1);
                        t.rectTransform.offsetMin = new Vector2(dot + gap, 0);
                        t.rectTransform.offsetMax = Vector2.zero;
                        if (lbl)
                        {
                            t.font = lbl.font;
                            t.fontSharedMaterial = lbl.fontSharedMaterial;
                            t.fontSize = Mathf.Min(lbl.fontSize, 34);
                            t.color = lbl.color;
                        }
                        else
                        {
                            t.font = Theme.Body;
                            t.fontSize = 30;
                            t.color = SakugaGraphic.Ink;
                        }
                        t.alignment = TextAlignmentOptions.MidlineLeft;
                        t.enableWordWrapping = false;
                        t.raycastTarget = false;
                        t.text = init[i];
                        opts[i] = o;
                        dots[i] = d;
                        texts[i] = t;
                    }
                    box.GetComponent<SakugaRadio>().Setup(opts, dots, texts);
                    langBtn.gameObject.SetActive(false);
                    langR.objectReferenceValue = box.GetComponent<SakugaRadio>();
                    log.Add($"ngôn ngữ radio ({avail:0})");
                }
                so.ApplyModifiedPropertiesWithoutUndo();
                if (langR.objectReferenceValue) RadioVertical(((SakugaRadio)langR.objectReferenceValue).transform as RectTransform);
                // hình sakuga dựng thẳng trong Sổ tay (chấm radio): material Kit + bảng texel, chấm trong màu lam
                foreach (var g in contents.GetComponentsInChildren<SakugaGraphic>(true))
                    if (!PrefabUtility.IsPartOfPrefabInstance(g))
                    {
                        Kitted(g);
                        if (g is SakugaCircle c) c.dotColor = SakugaGraphic.Pri;
                    }
                log.Add(Cards(so));

                // lớp hiệu ứng: con cuối của canvas màn (gốc màn là Transform thường)
                var fx = contents.GetComponentInChildren<SakugaFx>(true);
                if (!fx)
                {
                    var cv = scene.GetComponentInChildren<Canvas>(true);
                    var parent = cv ? cv.transform : scene.Content ? (Transform)scene.Content : scene.transform;
                    var go = (GameObject)PrefabUtility.InstantiatePrefab(layerPrefab, parent);
                    go.name = "SakugaLop";
                    Stretch((RectTransform)go.transform);
                    fx = go.GetComponent<SakugaFx>();
                    log.Add("lớp hiệu ứng dưới " + parent.name);
                }
                fx.transform.SetAsLastSibling();
                PrefabUtility.SaveAsPrefabAsset(contents, NotebookPath);
            }
            finally
            {
                PrefabUtility.UnloadPrefabContents(contents);
            }
            return log.Count > 0 ? string.Join(", ", log) : "đã có đủ";
        }

        // radio xếp dọc như repo (.rad: lưới một cột, cách 12 px CSS): mỗi lựa chọn một dòng chấm + chữ; dòng chứa cao thêm cho vừa
        static void RadioVertical(RectTransform box)
        {
            if (!box) return;
            float dot = 32 * K, gap = 12 * K;
            var opts = new List<RectTransform>();
            foreach (Transform c in box)
                if (c.name.StartsWith("lua_chon_"))
                    opts.Add((RectTransform)c);
            float w = box.sizeDelta.x, h = opts.Count * dot + Mathf.Max(0, opts.Count - 1) * gap;
            box.sizeDelta = new Vector2(Mathf.Min(w, 380), h);
            for (int i = 0; i < opts.Count; i++)
            {
                var o = opts[i];
                o.anchorMin = o.anchorMax = new Vector2(0, 1);
                o.pivot = new Vector2(0, 1);
                o.sizeDelta = new Vector2(box.sizeDelta.x, dot);
                o.anchoredPosition = new Vector2(0, -i * (dot + gap));
            }
            var le = box.parent ? box.parent.GetComponent<LayoutElement>() : null;
            if (le && le.preferredHeight > 0) le.preferredHeight = Mathf.Max(le.preferredHeight, h + 44);
        }

        // ---------- thanh tải màn mở game, thông báo ----------

        const string VoyagePath = "Assets/04 Prefabs/Screens/ChuyenTau.prefab";
        const string AppPath = "Assets/04 Prefabs/App/App.prefab";

        static GameObject LayerInto(Transform parent)
        {
            var existing = parent.Cast<Transform>().FirstOrDefault(c => c.GetComponent<SakugaFx>());
            if (existing) return existing.gameObject;
            var go = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(LayerPath), parent);
            go.name = "SakugaLop";
            Stretch((RectTransform)go.transform);
            return go;
        }

        // ChuyenTau: SakugaProgress trên khung thanh tải (lõi "loi", chữ %), lớp hiệu ứng trên màn tải (ngoài CanvasGroup "man_tai" để
        // BAM! không mờ theo); ShipVoyage.sakugaBar. Chạy lại được; ShipBuild gọi sau khi dựng lại ChuyenTau từ đầu.
        public static void PatchVoyage()
        {
            if (!AssetDatabase.LoadAssetAtPath<GameObject>(LayerPath)) return; // chưa dựng bộ sakuga
            Init();
            var contents = PrefabUtility.LoadPrefabContents(VoyagePath);
            try
            {
                var voyage = contents.GetComponentInChildren<ShipVoyage>(true);
                var so = new SerializedObject(voyage);
                var fill = so.FindProperty("barFill").objectReferenceValue as Image;
                var pct = so.FindProperty("pct").objectReferenceValue as TextMeshProUGUI;
                var boot = so.FindProperty("bootUi").objectReferenceValue as CanvasGroup;
                if (!fill || !boot)
                {
                    Debug.LogWarning("[Sakuga] ChuyenTau: không thấy thanh tải / màn tải");
                    return;
                }
                var frame = fill.transform.parent;
                var bar = frame.GetComponent<SakugaProgress>() ?? frame.gameObject.AddComponent<SakugaProgress>();
                bar.Setup(fill.rectTransform, fill, pct);
                voyage.SetSakugaBar(bar);
                var layer = LayerInto(boot.transform.parent);
                layer.transform.SetAsLastSibling();
                PrefabUtility.SaveAsPrefabAsset(contents, VoyagePath);
                Debug.Log("[Sakuga] Thanh tải màn mở game: SakugaProgress trên " + frame.name + ", lớp hiệu ứng dưới " + boot.transform.parent.name);
            }
            finally
            {
                PrefabUtility.UnloadPrefabContents(contents);
            }
        }

        // App.prefab: lớp hiệu ứng làm con của "Thong bao" (ToastService), bỏ qua layout
        public static void PatchToasts()
        {
            var contents = PrefabUtility.LoadPrefabContents(AppPath);
            try
            {
                var ts = contents.GetComponentInChildren<ToastService>(true);
                if (!ts)
                {
                    Debug.LogWarning("[Sakuga] App: không thấy ToastService");
                    return;
                }
                var layer = LayerInto(ts.transform);
                layer.transform.SetAsLastSibling();
                PrefabUtility.SaveAsPrefabAsset(contents, AppPath);
                Debug.Log("[Sakuga] Thông báo: lớp hiệu ứng dưới " + ts.name);
            }
            finally
            {
                PrefabUtility.UnloadPrefabContents(contents);
            }
        }

        // ---------- thẻ nhóm ----------

        struct Group
        {
            public string name;
            public Color tint, tape;
            public (string field, string icon)[] rows;
        }

        static readonly Group[] Groups =
        {
            new Group { name = "the_am_thanh", tint = new Color(0.87f, 0.94f, 0.98f), tape = new Color(0.67f, 0.84f, 1f, 0.85f),
                rows = new[] { ("p.soundT", "loa"), ("p.music", "nhac"), ("p.sfx", "chuong") } },
            new Group { name = "the_choi", tint = new Color(0.9f, 0.96f, 0.86f), tape = new Color(0.75f, 0.93f, 0.67f, 0.85f),
                rows = new[] { ("p.hapticsT", "rung"), ("p.flashT", "mat"), ("p.hintsT", "den") } },
            new Group { name = "the_ngon_ngu", tint = new Color(1f, 0.96f, 0.84f), tape = new Color(1f, 0.92f, 0.62f, 0.85f),
                rows = new[] { ("p.languageR", "ngon_ngu") } },
            new Group { name = "the_huong_dan", tint = new Color(1f, 0.92f, 0.93f), tape = new Color(1f, 0.75f, 0.84f, 0.85f),
                rows = new[] { ("p.howTo", "sach"), ("p.story", "cuon") } },
        };

        const float IconSize = 64, LabelW = 330, RowGap = 16, CardPadX = 24, CardPadY = 12;

        // xếp các dòng vào thẻ giấy màu (chạy lại được: thẻ có rồi thì chỉ canh lại cỡ)
        static string Cards(SerializedObject so)
        {
            var anyRow = RowOf(so, "p.soundT");
            if (!anyRow) return "thẻ: không thấy dòng Âm thanh";
            var container = (RectTransform)anyRow.parent;
            if (container.name.StartsWith("the_")) container = (RectTransform)container.parent;
            var vlg = container.GetComponent<VerticalLayoutGroup>();
            float cw = container.rect.width > 400 ? container.rect.width : 936;
            float inner = cw - (vlg ? vlg.padding.left + vlg.padding.right : 118) - 2 * CardPadX;
            float ctrlW = inner - IconSize - LabelW - 2 * RowGap;
            int at = anyRow.parent == container ? anyRow.GetSiblingIndex() : container.Find(Groups[0].name).GetSiblingIndex();
            int made = 0;
            for (int gi = 0; gi < Groups.Length; gi++)
            {
                var g = Groups[gi];
                var card = container.Find(g.name) as RectTransform;
                if (!card)
                {
                    card = Node(g.name, container, typeof(CanvasRenderer), typeof(Image), typeof(VerticalLayoutGroup));
                    made++;
                }
                card.SetSiblingIndex(Mathf.Min(at + gi, container.childCount - 1));
                var img = card.GetComponent<Image>();
                Theme.SetSprite(img, Sketch.PanelThin);
                img.type = Image.Type.Sliced;
                img.color = g.tint;
                img.raycastTarget = false;
                var cl = card.GetComponent<VerticalLayoutGroup>();
                cl.padding = new RectOffset((int)CardPadX, (int)CardPadX, (int)CardPadY + 8, (int)CardPadY);
                cl.spacing = 0;
                cl.childAlignment = TextAnchor.UpperLeft;
                cl.childControlWidth = cl.childControlHeight = true;
                cl.childForceExpandWidth = true;
                cl.childForceExpandHeight = false;
                Tape(card, g.tape, gi);
                // dòng của nhóm, theo thứ tự, gạch chì giữa hai dòng
                var rows = new List<Transform>();
                foreach (var (field, icon) in g.rows)
                {
                    var row = RowOf(so, field);
                    if (!row) continue;
                    row.SetParent(card, false);
                    Row(row, icon, ctrlW);
                    rows.Add(row);
                }
                foreach (Transform c in card.Cast<Transform>().ToList())
                    if (c.name.StartsWith("gach_"))
                        Object.DestroyImmediate(c.gameObject);
                int idx = 0;
                for (int i = 0; i < rows.Count; i++)
                {
                    rows[i].SetSiblingIndex(idx++);
                    if (i == rows.Count - 1) break;
                    var sep = Node("gach_" + i, card, typeof(CanvasRenderer), typeof(InkPath), typeof(LayoutElement));
                    sep.GetComponent<LayoutElement>().preferredHeight = 6;
                    var ink = sep.GetComponent<InkPath>();
                    ink.Setup(new[] { new Vector2(-inner * 0.5f + 8, 0), new Vector2(inner * 0.5f - 8, 0) }, 3, 13, 10);
                    ink.color = new Color(Theme.Ink.r, Theme.Ink.g, Theme.Ink.b, 0.28f);
                    ink.raycastTarget = false;
                    sep.SetSiblingIndex(idx++);
                }
                var tape = card.Find("bang_keo");
                if (tape) tape.SetAsLastSibling();
            }
            return $"thẻ nhóm: {made} mới, ô điều khiển rộng {ctrlW:0}";
        }

        // dòng của một control trong Parts (công tắc / thanh trượt / radio / nút)
        static Transform RowOf(SerializedObject so, string field)
        {
            var o = so.FindProperty(field)?.objectReferenceValue as Component;
            return o ? o.transform.parent : null;
        }

        static void Tape(RectTransform card, Color c, int i)
        {
            var t = card.Find("bang_keo") as RectTransform;
            if (!t) t = Node("bang_keo", card, typeof(CanvasRenderer), typeof(Image), typeof(LayoutElement));
            t.GetComponent<LayoutElement>().ignoreLayout = true;
            var img = t.GetComponent<Image>();
            Theme.SetSprite(img, Sketch.Tape);
            img.color = c;
            img.raycastTarget = false;
            t.anchorMin = t.anchorMax = new Vector2(i % 2 == 0 ? 0.12f : 0.88f, 1);
            t.pivot = new Vector2(0.5f, 0.5f);
            t.sizeDelta = new Vector2(150, 42);
            t.anchoredPosition = new Vector2(0, -2);
            t.localEulerAngles = new Vector3(0, 0, i % 2 == 0 ? 5 : -6);
        }

        // icon đầu dòng, chữ hẹp lại (tự co chữ), control vừa phần còn lại
        static void Row(Transform row, string icon, float ctrlW)
        {
            var hl = row.GetComponent<HorizontalLayoutGroup>();
            if (hl) hl.spacing = RowGap;
            var ic = row.Find("icon") as RectTransform;
            if (!ic) ic = Node("icon", row, typeof(CanvasRenderer), typeof(Image));
            ic.SetAsFirstSibling();
            ic.sizeDelta = new Vector2(IconSize, IconSize);
            var img = ic.GetComponent<Image>();
            img.sprite = AssetDatabase.LoadAssetAtPath<Sprite>(IconDir + "icon_cd_" + icon + ".png");
            img.material = Theme.Plain;
            img.preserveAspect = true;
            img.raycastTarget = false;
            var lbl = Label(row);
            if (lbl)
            {
                if (!lbl.enableAutoSizing) lbl.fontSizeMax = lbl.fontSize;
                lbl.rectTransform.sizeDelta = new Vector2(LabelW, lbl.rectTransform.sizeDelta.y);
                lbl.enableAutoSizing = true;
                lbl.fontSizeMin = Mathf.Round(lbl.fontSizeMax * 0.72f);
                lbl.enableWordWrapping = false;
            }
            var sl = row.GetComponentInChildren<SakugaSlider>(true);
            if (sl) ((RectTransform)sl.transform).sizeDelta = new Vector2(Mathf.Min(SliderBox.x, ctrlW), SliderBox.y);
            var rd = row.GetComponentInChildren<SakugaRadio>(true);
            if (rd)
            {
                var box = (RectTransform)rd.transform;
                box.sizeDelta = new Vector2(Mathf.Min(380, ctrlW), box.sizeDelta.y);
                foreach (Transform o in box)
                    if (o.name.StartsWith("lua_chon_"))
                        ((RectTransform)o).sizeDelta = new Vector2(box.sizeDelta.x, ((RectTransform)o).sizeDelta.y);
            }
        }

        // chữ của dòng (TMP không nằm trong nút / control)
        static TextMeshProUGUI Label(Transform row)
        {
            foreach (Transform c in row)
            {
                var t = c.GetComponent<TextMeshProUGUI>();
                if (t && !c.GetComponentInChildren<SketchButton>(true) && !c.GetComponentInChildren<SakugaToggle>(true)) return t;
            }
            return null;
        }

        // bề ngang còn lại cho control trong một dòng: rộng khung chứa dòng − chữ − khoảng cách − lề phải
        static float Avail(Transform row, RectTransform label)
        {
            var parent = row.parent as RectTransform;
            float pw = parent ? parent.rect.width : 0;
            var hl = row.GetComponent<HorizontalLayoutGroup>();
            float spacing = hl ? hl.spacing : 18, lw = label ? label.rect.width : 420;
            if (pw < 400) return 420;
            return pw - lw - spacing - 24;
        }

        // ---------- tờ xem trước (không Play): cảnh preview riêng, bước đồng hồ bằng tay, camera chụp vào RenderTexture ----------

        const int FW = 560, FH = 360, Cols = 6;

        [MenuItem("PokiClash/Prefab/Giao diện chung/Sakuga: chụp tờ xem trước (không Play)", priority = 72)]
        public static void Preview()
        {
            Init();
            var scene = UnityEditor.SceneManagement.EditorSceneManager.NewPreviewScene();
            var rtTex = new RenderTexture(FW, FH, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB);
            var frames = new List<(string label, Color32[] px)>();
            var read = new Texture2D(FW, FH, TextureFormat.RGBA32, false);
            try
            {
                var camGo = new GameObject("cam", typeof(Camera));
                UnityEngine.SceneManagement.SceneManager.MoveGameObjectToScene(camGo, scene);
                var cam = camGo.GetComponent<Camera>();
                cam.scene = scene;
                cam.orthographic = true;
                cam.orthographicSize = FH * 0.5f;
                cam.clearFlags = CameraClearFlags.SolidColor;
                cam.backgroundColor = Theme.Paper;
                cam.transform.position = new Vector3(0, 0, -100);
                cam.nearClipPlane = 1;
                cam.farClipPlane = 1000;
                cam.targetTexture = rtTex;
                var cvGo = new GameObject("canvas", typeof(RectTransform), typeof(Canvas));
                UnityEngine.SceneManagement.SceneManager.MoveGameObjectToScene(cvGo, scene);
                var canvas = cvGo.GetComponent<Canvas>();
                canvas.renderMode = RenderMode.WorldSpace;
                canvas.worldCamera = cam;
                var crt = (RectTransform)cvGo.transform;
                crt.sizeDelta = new Vector2(FW, FH);
                crt.position = Vector3.zero;
                GameObject Inst(string path) => (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(path), crt);
                var layer = Inst(LayerPath).GetComponent<SakugaFx>();
                Stretch((RectTransform)layer.transform);
                var tog = Inst(TogglePath).GetComponent<SakugaToggle>();
                ((RectTransform)tog.transform).anchoredPosition = new Vector2(0, -70);
                tog.transform.SetSiblingIndex(0);
                var sl = Inst(SliderPath).GetComponent<SakugaSlider>();
                ((RectTransform)sl.transform).anchoredPosition = new Vector2(0, -80);
                sl.transform.SetSiblingIndex(0);
                sl.gameObject.SetActive(false);

                void Shot(string label)
                {
                    Canvas.ForceUpdateCanvases();
                    cam.Render();
                    var prev = RenderTexture.active;
                    RenderTexture.active = rtTex;
                    read.ReadPixels(new Rect(0, 0, FW, FH), 0, 0);
                    read.Apply();
                    RenderTexture.active = prev;
                    frames.Add((label, read.GetPixels32()));
                }
                void Run(float until, float[] at, string tag, Action<float> step)
                {
                    float t = 0;
                    int k = 0;
                    const float dt = 1 / 60f;
                    while (t <= until + 1e-4f)
                    {
                        if (k < at.Length && t + 1e-4f >= at[k])
                        {
                            Shot($"{tag} {at[k]:0.00}");
                            k++;
                        }
                        step(dt);
                        layer.Step(dt);
                        t += dt;
                    }
                }

                // A. công tắc tắt → bật (43 khung, 1,43 s), B. bật → tắt (12 khung)
                tog.Set(false);
                tog.Flip();
                Run(1.45f, new[] { 0f, 0.1f, 0.2f, 0.3f, 0.45f, 0.6f, 0.75f, 0.9f, 1.05f, 1.2f, 1.42f }, "bat", tog.Step);
                tog.Flip();
                Run(0.42f, new[] { 0f, 0.13f, 0.26f, 0.4f }, "tat", tog.Step);

                // C. thanh trượt: kéo nhanh 0,1 → 0,9 trong 0,25 s rồi thả
                tog.gameObject.SetActive(false);
                sl.gameObject.SetActive(true);
                sl.Set(0.1f);
                float st = 0;
                bool released = false;
                Run(1.2f, new[] { 0f, 0.06f, 0.12f, 0.18f, 0.24f, 0.28f, 0.32f, 0.38f, 0.5f, 0.8f, 1.0f }, "keo", dt =>
                {
                    st += dt;
                    if (st < 0.25f - 1e-4f) sl.DragTo(Mathf.Lerp(0.1f, 0.9f, st / 0.25f));
                    else if (!released)
                    {
                        released = true;
                        sl.DragTo(0.9f);
                        sl.Release();
                    }
                    sl.Step(dt);
                });

                // ép tải (không chụp): kéo qua lại 0 ↔ 1 mỗi 0,18 s trong 3 s, đo số đỉnh lớn nhất của lớp hiệu ứng (trần lưới UI 65 000)
                int maxV = 0, maxLive = 0;
                float tt = 0;
                for (int i = 0; i < 180; i++)
                {
                    tt += 1 / 60f;
                    sl.DragTo(Mathf.PingPong(tt / 0.18f, 1));
                    sl.Step(1 / 60f);
                    layer.Step(1 / 60f);
                    Canvas.ForceUpdateCanvases();
                    maxV = Mathf.Max(maxV, layer.LastVerts);
                    maxLive = Mathf.Max(maxLive, layer.LiveCount);
                }
                sl.Release();
                for (int i = 0; i < 90; i++)
                {
                    sl.Step(1 / 60f);
                    layer.Step(1 / 60f);
                }
                Canvas.ForceUpdateCanvases();
                Debug.Log($"[Sakuga] Ép tải thanh trượt 3 s: tối đa {maxV} đỉnh, {maxLive} hiệu ứng sống (trần lưới 65000)");

                // D. cú nút của repo: sao va chạm + bụi + BAM!
                sl.gameObject.SetActive(false);
                var c = new Vector2(0, -60);
                layer.Burst(c, 44);
                layer.Puff(c + new Vector2(-60, -10) * K, 5, 13, new Vector2(-30, 14));
                layer.Puff(c + new Vector2(60, -10) * K, 5, 13, new Vector2(30, 14));
                layer.Word(SkWord.Bam, c + new Vector2(10, 84) * K, 176, -0.12f, 1.05f);
                layer.Shards(c, 7);
                Run(0.9f, new[] { 0f, 0.04f, 0.08f, 0.14f, 0.2f, 0.3f, 0.45f, 0.6f, 0.8f }, "bam", _ => { });
                // F. thanh tải: đích tăng như màn tải (tới 0,9 trong 2,4 s rồi 1), chụp mây giông, RUMBLE, BAM!
                var pbRt = Node("thanh_thu", crt, typeof(CanvasRenderer), typeof(Image));
                pbRt.sizeDelta = new Vector2(420, 26);
                pbRt.anchoredPosition = new Vector2(0, -120);
                var pbImg = pbRt.GetComponent<Image>();
                pbImg.material = Theme.Plain;
                pbImg.color = Theme.Paper3;
                var fillRt = Node("loi", pbRt, typeof(CanvasRenderer), typeof(Image));
                Stretch(fillRt);
                var fillImg = fillRt.GetComponent<Image>();
                fillImg.material = Theme.Plain;
                fillImg.sprite = Sketch.White;
                fillImg.color = Theme.Orange;
                fillImg.type = Image.Type.Filled;
                fillImg.fillMethod = Image.FillMethod.Horizontal;
                var prog = pbRt.gameObject.AddComponent<SakugaProgress>();
                prog.Setup(fillRt, fillImg, null);
                prog.ResetBar();
                pbRt.SetSiblingIndex(0);
                float pe = 0;
                Run(3.4f, new[] { 0.4f, 0.9f, 1.4f, 1.9f, 2.4f, 2.7f, 2.85f, 3.0f, 3.3f }, "tai", dt =>
                {
                    pe += dt;
                    prog.Set(pe < 2.4f ? Mathf.Min(0.9f, pe / 2.4f) : 1);
                    prog.Step(dt);
                });
                Object.DestroyImmediate(pbRt.gameObject);

                // G. thông báo: lao vào, đáp (SKID!), đứng, co nhỏ
                var host = Node("thong_bao_host", crt, typeof(ToastService));
                Stretch(host);
                host.SetSiblingIndex(0);
                var toastPrefab = AssetDatabase.LoadAssetAtPath<UiToast>("Assets/04 Prefabs/Dialogs/ThongBao.prefab");
                var tsv = host.GetComponent<ToastService>();
                tsv.Setup(toastPrefab);
                if (toastPrefab)
                {
                    tsv.Show("Đã lưu!");
                    Run(2.9f, new[] { 0.05f, 0.12f, 0.2f, 0.3f, 0.45f, 0.8f, 2.4f, 2.5f, 2.6f }, "tb", tsv.Step);
                }
                Object.DestroyImmediate(host.gameObject);

                // E. POP! rỗng, SKID! chấm, RUMBLE
                layer.Word(SkWord.Pop, new Vector2(-150, 60), 86, -0.06f, 0.8f);
                layer.Word(SkWord.Skid, new Vector2(120, 40), 112, 0.12f, 0.8f);
                layer.Word(SkWord.Rumble, new Vector2(0, -90), 150, 0.1f, 0.8f);
                Run(0.3f, new[] { 0.25f }, "chu", _ => { });
            }
            finally
            {
                UnityEditor.SceneManagement.EditorSceneManager.ClosePreviewScene(scene);
                rtTex.Release();
                Object.DestroyImmediate(rtTex);
            }
            Object.DestroyImmediate(read);
            int rows = (frames.Count + Cols - 1) / Cols;
            var sheet = new Texture2D(FW * Cols, FH * rows, TextureFormat.RGBA32, false);
            sheet.SetPixels32(Enumerable.Repeat(new Color32(60, 50, 40, 255), sheet.width * sheet.height).ToArray());
            for (int i = 0; i < frames.Count; i++) sheet.SetPixels32(i % Cols * FW, (rows - 1 - i / Cols) * FH, FW, FH, frames[i].px);
            sheet.Apply();
            string dir = Path.GetFullPath(Path.Combine(Application.dataPath, "../ArtGen/Sakuga/xem"));
            Directory.CreateDirectory(dir);
            File.WriteAllBytes(Path.Combine(dir, "sakuga_xem.png"), sheet.EncodeToPNG());
            File.WriteAllText(Path.Combine(dir, "sakuga_xem.txt"), string.Join("\n", frames.Select((f, i) => i + ": " + f.label)));
            Object.DestroyImmediate(sheet);
            Debug.Log($"[Sakuga] Tờ xem trước {frames.Count} khung: ArtGen/Sakuga/xem/sakuga_xem.png");
        }

        // chụp prefab Sổ tay (canvas đổi tạm sang WorldSpace trong cảnh preview, không chạy Enter) để soát dàn dòng: ArtGen/Sakuga/xem/so_tay.png
        [MenuItem("PokiClash/Prefab/Giao diện chung/Sakuga: chụp prefab Sổ tay (không Play)", priority = 73)]
        public static void PreviewNotebook()
        {
            Init();
            const int W = 1080, H = 2400;
            var scene = UnityEditor.SceneManagement.EditorSceneManager.NewPreviewScene();
            var rtTex = new RenderTexture(W, H, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB);
            var read = new Texture2D(W, H, TextureFormat.RGBA32, false);
            try
            {
                var camGo = new GameObject("cam", typeof(Camera));
                UnityEngine.SceneManagement.SceneManager.MoveGameObjectToScene(camGo, scene);
                var cam = camGo.GetComponent<Camera>();
                cam.scene = scene;
                cam.orthographic = true;
                cam.orthographicSize = H * 0.5f;
                cam.clearFlags = CameraClearFlags.SolidColor;
                cam.backgroundColor = Theme.Desk;
                cam.transform.position = new Vector3(0, 0, -100);
                cam.nearClipPlane = 1;
                cam.farClipPlane = 1000;
                cam.targetTexture = rtTex;
                var go = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(NotebookPath), scene);
                var cv = go.GetComponentInChildren<Canvas>(true);
                cv.renderMode = RenderMode.WorldSpace;
                cv.worldCamera = cam;
                var scaler = cv.GetComponent<CanvasScaler>();
                if (scaler) scaler.enabled = false;
                var crt = (RectTransform)cv.transform;
                crt.localScale = Vector3.one;
                crt.sizeDelta = new Vector2(W, H);
                crt.position = Vector3.zero;
                foreach (var g in go.GetComponentsInChildren<Graphic>(true)) g.SetAllDirty();
                for (int i = 0; i < 3; i++)
                {
                    LayoutRebuilder.ForceRebuildLayoutImmediate(crt);
                    Canvas.ForceUpdateCanvases();
                }
                foreach (var sr in go.GetComponentsInChildren<ScrollRect>(true)) sr.verticalNormalizedPosition = 1;
                Canvas.ForceUpdateCanvases();
                cam.Render();
                var prev = RenderTexture.active;
                RenderTexture.active = rtTex;
                read.ReadPixels(new Rect(0, 0, W, H), 0, 0);
                read.Apply();
                RenderTexture.active = prev;
                string dir = Path.GetFullPath(Path.Combine(Application.dataPath, "../ArtGen/Sakuga/xem"));
                Directory.CreateDirectory(dir);
                File.WriteAllBytes(Path.Combine(dir, "so_tay.png"), read.EncodeToPNG());
                Debug.Log("[Sakuga] Ảnh prefab Sổ tay: ArtGen/Sakuga/xem/so_tay.png");
            }
            finally
            {
                UnityEditor.SceneManagement.EditorSceneManager.ClosePreviewScene(scene);
                rtTex.Release();
                Object.DestroyImmediate(rtTex);
                Object.DestroyImmediate(read);
            }
        }

        static double nextPoll;

        [InitializeOnLoadMethod]
        static void Hook() => EditorApplication.update += Poll;

        static void Poll()
        {
            if (EditorApplication.timeSinceStartup < nextPoll) return;
            nextPoll = EditorApplication.timeSinceStartup + 1;
            if (EditorApplication.isCompiling || EditorApplication.isUpdating || EditorApplication.isPlayingOrWillChangePlaymode) return;
            var flag = Path.GetFullPath(Path.Combine(Application.dataPath, "../Temp/sakuga_build.flag"));
            var shot = Path.GetFullPath(Path.Combine(Application.dataPath, "../Temp/sakuga_sotay.flag"));
            if (File.Exists(shot))
            {
                File.Delete(shot);
                PreviewNotebook();
            }
            if (!File.Exists(flag)) return;
            File.Delete(flag);
            Build();
        }
    }
}

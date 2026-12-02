// Hộp chi tiết tướng (Dialogs/ChiTietTuong): sân khấu nửa hộp + tờ chỉ số + lớp thẻ bài (người dùng dặn 2026-11-29: nửa hộp là hình
// tướng tự diễn animation, chỉ số gói vào một nút bật tắt, chọn phương án "tờ ghi chú trượt"; rồi bỏ hàng 3 thẻ khỏi hộp, nút bấm hiện
// bài, 3 thẻ bay ra trên nền đen mờ). Menu "PokiClash/Prefab/Hộp thoại và màn/Hộp chi tiết tướng: sân khấu, tờ chỉ số, lớp thẻ bài"
// (giá trị tuyệt đối, chạy lại được):
// - hàng "tren" cao StageH (900; lúc chạy HeroDetailDialog.FitStage co giãn theo máy), ô xem đứng ngay trên hàng nút clip;
// - hàng nút clip (chỉ để thử animation trên máy, sau này bỏ) mảnh ở đáy sân khấu, nút hack ngay trên góc trái;
// - khung "chi_so" rời khỏi cột thành tờ ghi chú dán băng keo ở nửa phải sân khấu (to_chi_so): tiêu đề, 3 dòng Máu / Công / Thủ
//   (icon, nhãn, số), dòng cấp / bậc / huy hiệu ở đáy, CanvasGroup để mờ dần; nhóm Tốc (ẩn từ 2026-11-17) xoá hẳn;
// - hàng ngay dưới đầu hộp: viên lực chiến (icon kiếm + số) góc trái; góc phải hàng nút "Thẻ bài" (xanh, có Pulse) + "Chỉ số" (vàng),
//   tờ chỉ số ngay dưới;
// - hàng 3 thẻ ("the_rieng") rời khỏi cột vào lớp "lop_the_bai" phủ kín màn trên tờ giấy (con cuối của gốc hộp): nền đen mờ chạm để
//   đóng, tiêu đề, hàng thẻ phóng 1,45 giữa màn (cột dồn sát, nút / thanh dưới thẻ thu hẹp), dòng "Chạm để đóng"; lớp tắt sẵn;
// - vùng chạm tướng trong suốt (ClickCatcher) phủ sân khấu dưới đầu hộp: chạm thì tướng diễn một đòn;
// - thanh tiến hóa gọn lại (chân dung 100, thanh 28): cao ~202 thay 244.
// Thứ tự con trong sân khấu: dòng tiến hóa, đầu hộp, ô xem (đầu hộp vẽ đè hình), vùng chạm, hàng clip, hack, tờ chỉ số, lực chiến, nút.
// Menu thử (đang Play): mở hộp vài tướng, chụp lúc đứng, tự diễn, mở tờ chỉ số, đánh, mở lớp thẻ bài vào Temp/PokiShots/hdt_*.png.
using System.Collections;
using System.Collections.Generic;
using PokiClash.Core;
using PokiClash.UI;
using TMPro;
using UnityEditor;
using UnityEngine;
using UnityEngine.UI;

namespace PokiClash.EditorTools
{
    public static class HeroDetailStageMenu
    {
        const string DetailPath = "Assets/04 Prefabs/Dialogs/ChiTietTuong.prefab";

        // sân khấu: chiều cao, đáy ô xem, hàng clip, chỗ đầu hộp (vùng chạm bắt đầu dưới đó)
        const float StageH = 900, ViewPad = 160, ViewY = 64, ClipY = 8, ClipH = 52, HeaderH = 210;
        // hàng ngay dưới đầu hộp (tính từ mép trên sân khấu): viên lực chiến góc trái, nút Chỉ số góc phải; lề hai bên
        const float Side = 20, ToggleY = 214, ToggleH = 60;
        // viên lực chiến (người dùng 2026-12-02: "chỗ lực chiến căn chỉnh chưa hợp lý, hơi sát viền, tăng size phần bao quanh lên"): cao 60 → 72,
        // tâm ngang tâm hàng nút; lề trong 12/18 → 24/30 (icon, số không chạm đầu tròn của viên), icon 44 → 52, số 40 → 48, khe 6 → 10
        const float ChipH = 72, ChipY = ToggleY - (ChipH - ToggleH) / 2, ChipIcon = 52, ChipFont = 48, ChipGap = 10;
        const int ChipPadL = 24, ChipPadR = 30;
        // chữ đầu hộp (cùng lời dặn: "thông tin ở đây text hơi nhỏ"): độ hiếm / nhãn bậc 30 → 36, danh hiệu 28 → 34, dòng tiến hóa 24 → 30,
        // nhãn hệ cao 44 → 50 (UiElemTag.SetHeight: chữ 0,62 chiều cao); tên giữ 34–52 tự co
        const float HeadRarity = 36, HeadTitle = 34, HeadLine = 30, HeadElem = 50;
        // tờ chỉ số (ngay dưới nút): rộng, cách mép trên, cao; dòng chỉ số đầu, cao mỗi dòng; chỗ chữ sau icon
        const float NoteW = 430, NoteTop = 286, NoteH = 480, RowTop = 80, RowH = 88, TextX = 106;

        // thanh tiến hóa gọn (cách tính như EvolutionStripMenu, số nhỏ hơn)
        const float EvoTop = 6, EvoPortrait = 100, EvoBar = 28, EvoStar = 28;
        const float EvoTrack = EvoTop + EvoPortrait * (1 - HeroArt.FootY) + 4 + EvoBar / 2; // tâm thanh, tính từ mép trên
        const float EvoStars = EvoTrack + EvoBar / 2 + 4 + EvoStar / 2, EvoName = EvoStars + EvoStar / 2 + 2 + 15, EvoH = EvoName + 15 + 6;

        // lớp thẻ bài: hàng thẻ phóng, cách tâm màn; tiêu đề / dòng gợi ý cách hàng thẻ
        // Phóng 1,45 cho thẻ to giữa màn (1,12 trông nhỏ, chụp thử 2026-11-29): cột dồn sát (tâm cách ColX), nút / thanh dưới thẻ thu
        // hẹp cho khỏi chồng cột bên; cả hàng ~980 px trên màn 1080.
        const float FanScale = 1.45f, FanY = 30, ColX = 228, ColW = 220, SlotW = 206, FanH = 376, FanGap = 64;
        const float FanW = 2 * ColX + ColW;
        // nền đen mờ: màn màu linear nên alpha 0,8 nhìn chỉ như tối một nửa; 0,9 mới ra "đen mờ"
        const float DimAlpha = 0.9f;

        [MenuItem("PokiClash/Prefab/Hộp thoại và màn/Hộp chi tiết tướng: sân khấu, tờ chỉ số, lớp thẻ bài", priority = 65)]
        public static void Build()
        {
            var assets = Load<UiAssets>();
            var art = Load<ArtLibrary>();
            if (!assets || !art || !assets.prefabs)
            {
                Debug.LogError("[Sân khấu] Không thấy UiAssets / ArtLibrary / UiKit.");
                return;
            }
            Theme.Init(assets); // phông, sprite giấy
            var kit = assets.prefabs;
            var root = PrefabUtility.LoadPrefabContents(DetailPath);
            try
            {
                var dlg = root.GetComponentInChildren<HeroDetailDialog>(true);
                if (!dlg)
                {
                    Debug.LogError("[Sân khấu] ChiTietTuong thiếu HeroDetailDialog.");
                    return;
                }
                var so = new SerializedObject(dlg);
                Object Ref(string path) => so.FindProperty(path).objectReferenceValue;
                var viewer = (HeroViewer)Ref("p.viewer");
                var view = (RectTransform)viewer.transform;
                var stage = (RectTransform)view.parent; // o_xem_nen (khung nền tô màu hệ)
                var tren = stage.parent ? stage.parent.GetComponent<LayoutElement>() : null;
                if (!tren)
                {
                    Debug.LogError($"[Sân khấu] Không thấy hàng sân khấu (cha của {stage.name} cần LayoutElement).");
                    return;
                }

                // ---------- sân khấu, ô xem ----------
                tren.preferredHeight = StageH;
                so.FindProperty("p.stage").objectReferenceValue = tren;
                so.FindProperty("viewSize").floatValue = StageH - ViewPad;
                view.anchoredPosition = new Vector2(view.anchoredPosition.x, ViewY);

                // ---------- hàng nút clip (thử), nút hack ----------
                var clips = so.FindProperty("p.clips");
                var row = (RectTransform)((Component)clips.GetArrayElementAtIndex(0).objectReferenceValue).transform.parent;
                row.pivot = new Vector2(0.5f, 0);
                row.anchoredPosition = new Vector2(0, ClipY);
                row.sizeDelta = new Vector2(row.sizeDelta.x, ClipH);
                var hl = row.GetComponent<HorizontalLayoutGroup>();
                if (hl)
                {
                    hl.childControlHeight = true;
                    hl.childForceExpandHeight = true;
                    hl.padding = new RectOffset(hl.padding.left, hl.padding.right, 0, 0);
                }
                var hack = (SketchButton)Ref("p.hackStar");
                if (hack)
                {
                    var h = hack.Rect;
                    h.anchorMin = h.anchorMax = Vector2.zero;
                    h.pivot = Vector2.zero;
                    h.anchoredPosition = new Vector2(16, ClipY + ClipH + 6);
                }

                // ---------- tờ chỉ số ----------
                var stats = so.FindProperty("p.stats");
                var nums = new List<TextMeshProUGUI>();
                for (int i = 0; i < stats.arraySize; i++) nums.Add((TextMeshProUGUI)stats.GetArrayElementAtIndex(i).objectReferenceValue);
                var foot = (TextMeshProUGUI)Ref("p.statNote");
                var note = (RectTransform)nums[0].transform.parent;
                var drop = new List<GameObject>();
                if (nums.Count >= 4)
                {
                    // lần đầu: mỗi chỉ số là icon, nhãn, số chung một mốc neo ngang; đặt tên theo nhóm, nhóm thứ 4 (Tốc) xoá
                    foreach (Transform c in note)
                    {
                        if (foot && c == foot.transform) continue;
                        var rt = (RectTransform)c;
                        int g = nums.FindIndex(n => Mathf.Approximately(n.rectTransform.anchorMin.x, rt.anchorMin.x));
                        if (g < 0) continue;
                        if (g >= 3)
                        {
                            drop.Add(c.gameObject);
                            continue;
                        }
                        c.name = c == nums[g].transform ? "so_" + g : c.GetComponent<Image>() ? "icon_" + g : "nhan_" + g;
                    }
                    stats.arraySize = 3;
                    nums.RemoveRange(3, nums.Count - 3);
                }
                so.ApplyModifiedPropertiesWithoutUndo();
                foreach (var go in drop) Object.DestroyImmediate(go);

                note.SetParent(stage, false);
                note.name = "to_chi_so";
                note.anchorMin = note.anchorMax = new Vector2(1, 1);
                note.pivot = new Vector2(1, 1);
                note.anchoredPosition = new Vector2(-(Side - 4), -NoteTop);
                note.sizeDelta = new Vector2(NoteW, NoteH);
                note.localEulerAngles = new Vector3(0, 0, 0.6f); // dán tay hơi lệch
                var paper = note.GetComponent<Image>();
                if (paper) paper.color = Theme.Hex("#fff1bd"); // giấy ghi chú vàng nhạt
                var noteLe = note.GetComponent<LayoutElement>();
                if (noteLe) noteLe.ignoreLayout = true;
                var cg = note.GetComponent<CanvasGroup>();
                if (!cg) cg = note.gameObject.AddComponent<CanvasGroup>();
                cg.alpha = 1;
                cg.blocksRaycasts = cg.interactable = true;

                Remove(note, "bang_keo");
                var tape = ((GameObject)PrefabUtility.InstantiatePrefab(kit.tape.gameObject, note)).GetComponent<Image>();
                tape.name = "bang_keo";
                Place(tape.rectTransform, new Vector2(0.5f, 1), new Vector2(0.5f, 0.5f), new Vector2(0, 2), new Vector2(170, 46));
                tape.rectTransform.localEulerAngles = new Vector3(0, 0, 4);
                tape.color = Theme.TapeBlue;
                tape.raycastTarget = false;

                Remove(note, "tieu_de");
                var title = Text(note, "tieu_de", Theme.Title, 38, Theme.Ink, TextAlignmentOptions.MidlineLeft);
                Place(title.rectTransform, new Vector2(0, 1), new Vector2(0, 1), new Vector2(28, -24), new Vector2(NoteW - 56, 50));
                title.text = "Chỉ số";

                for (int i = 0; i < nums.Count; i++)
                {
                    float top = -(RowTop + i * RowH);
                    var icon = Find(note, "icon_" + i);
                    var label = Find(note, "nhan_" + i);
                    if (icon) Place((RectTransform)icon, new Vector2(0, 1), new Vector2(0.5f, 0.5f), new Vector2(58, top - RowH / 2), new Vector2(60, 60));
                    if (label)
                    {
                        var lt = label.GetComponent<TextMeshProUGUI>();
                        Place(lt.rectTransform, new Vector2(0, 1), new Vector2(0, 1), new Vector2(TextX, top - 6), new Vector2(NoteW - TextX - 24, 32));
                        lt.fontSize = 24;
                        lt.alignment = TextAlignmentOptions.MidlineLeft;
                    }
                    var nt = nums[i];
                    Place(nt.rectTransform, new Vector2(0, 1), new Vector2(0, 1), new Vector2(TextX, top - 36), new Vector2(NoteW - TextX - 24, 52));
                    nt.enableAutoSizing = false;
                    nt.fontSize = 44;
                    nt.alignment = TextAlignmentOptions.MidlineLeft;
                }
                if (foot)
                {
                    var ft = foot.rectTransform;
                    ft.anchorMin = new Vector2(0, 0);
                    ft.anchorMax = new Vector2(1, 0);
                    ft.pivot = new Vector2(0.5f, 0);
                    ft.anchoredPosition = new Vector2(0, 22);
                    ft.sizeDelta = new Vector2(-56, 88);
                    foot.textWrappingMode = TextWrappingModes.Normal;
                    foot.enableAutoSizing = true;
                    foot.fontSizeMax = 24;
                    foot.fontSizeMin = 16;
                    foot.alignment = TextAlignmentOptions.BottomLeft;
                }

                // ---------- dưới đầu hộp: lực chiến (trái), nút Chỉ số (phải) ----------
                var power = PowerChip(stage, art, out var chip);
                HeadText(so);

                // góc phải: hàng nút Thẻ bài + Chỉ số, dồn phải (nút đổi chữ Chỉ số / Đóng thì nút Thẻ bài tự dời)
                Remove(stage, "nut_chi_so"); // bản trước: nút nằm thẳng trong sân khấu
                Remove(stage, "hang_nut_phai");
                var btnRow = Node(stage, "hang_nut_phai", typeof(HorizontalLayoutGroup));
                Place(btnRow, new Vector2(1, 1), new Vector2(1, 1), new Vector2(-Side, -ToggleY), new Vector2(560, ToggleH));
                var bhl = btnRow.GetComponent<HorizontalLayoutGroup>();
                bhl.childAlignment = TextAnchor.MiddleRight;
                bhl.spacing = 14;
                bhl.childControlWidth = bhl.childControlHeight = false;
                bhl.childForceExpandWidth = bhl.childForceExpandHeight = false;
                SketchButton TinyButton(string name, string text, BtnColor color)
                {
                    var b = ((GameObject)PrefabUtility.InstantiatePrefab(kit.buttonTiny.gameObject, btnRow)).GetComponent<SketchButton>();
                    b.name = name;
                    b.Rect.sizeDelta = new Vector2(200, ToggleH);
                    b.SetText(text);
                    b.SetRole(color);
                    b.FitWidth();
                    return b;
                }
                var cardsBtn = TinyButton("nut_the_bai", "Thẻ bài", BtnColor.Blue);
                var cardsPulse = cardsBtn.gameObject.AddComponent<Pulse>();
                cardsPulse.enabled = false; // Render bật khi có thẻ lên cấp được
                var toggle = TinyButton("nut_chi_so", "Chỉ số", BtnColor.Yellow);

                // ---------- vùng chạm tướng ----------
                Remove(stage, "cham_tuong");
                var tap = Node(stage, "cham_tuong", typeof(Image), typeof(ClickCatcher));
                var hit = tap.GetComponent<Image>();
                hit.sprite = null;
                hit.color = new Color(1, 1, 1, 0);
                hit.raycastTarget = true;
                tap.anchorMin = Vector2.zero;
                tap.anchorMax = Vector2.one;
                tap.pivot = new Vector2(0.5f, 0.5f);
                tap.offsetMin = new Vector2(0, ViewY);
                tap.offsetMax = new Vector2(0, -HeaderH);

                // ---------- thứ tự vẽ / nhận chạm ----------
                var nameText = (TextMeshProUGUI)Ref("p.name");
                var line = (TextMeshProUGUI)Ref("p.line");
                Transform[] order =
                {
                    line ? line.transform : null, ChildOf(stage, nameText ? nameText.transform : null), view, tap, row,
                    hack ? hack.transform : null, note, chip, btnRow,
                };
                int k = 0;
                foreach (var t in order)
                    if (t && t.parent == stage) t.SetSiblingIndex(k++);

                // ---------- thanh tiến hóa gọn ----------
                var evo = (EvolutionStrip)Ref("p.evolution");
                if (evo) CompactStrip(evo);

                // ---------- lớp thẻ bài ----------
                var sheetRoot = root.GetComponentInChildren<ModalSheet>(true);
                var layerParent = sheetRoot ? sheetRoot.transform : root.transform;
                var fan = ((Component)Ref("p.cardRow")).transform as RectTransform;
                var oldLayer = Find(layerParent, "lop_the_bai");
                if (oldLayer)
                {
                    fan.SetParent(layerParent, false); // giữ hàng thẻ, dựng lại phần còn lại của lớp
                    Object.DestroyImmediate(oldLayer.gameObject);
                }
                var layer = Node(layerParent, "lop_the_bai", typeof(CanvasGroup));
                layer.anchorMin = Vector2.zero;
                layer.anchorMax = Vector2.one;
                layer.offsetMin = layer.offsetMax = Vector2.zero;
                layer.SetAsLastSibling();
                var lg = layer.GetComponent<CanvasGroup>();
                lg.alpha = 0;
                lg.blocksRaycasts = lg.interactable = false;
                var dim = Node(layer, "nen_den", typeof(Image), typeof(ClickCatcher));
                dim.anchorMin = Vector2.zero;
                dim.anchorMax = Vector2.one;
                dim.offsetMin = dim.offsetMax = Vector2.zero;
                var dimImg = dim.GetComponent<Image>();
                dimImg.sprite = null;
                dimImg.color = new Color(0.05f, 0.035f, 0.025f, DimAlpha); // đen mờ ngả nâu mực
                dimImg.raycastTarget = true;
                fan.SetParent(layer, false);
                fan.anchorMin = fan.anchorMax = new Vector2(0.5f, 0.5f);
                fan.pivot = new Vector2(0.5f, 0.5f);
                fan.anchoredPosition = new Vector2(0, FanY);
                fan.sizeDelta = new Vector2(FanW, FanH);
                fan.localScale = new Vector3(FanScale, FanScale, 1);
                fan.localEulerAngles = Vector3.zero;
                var cols = so.FindProperty("p.cards");
                for (int i = 0; i < cols.arraySize; i++)
                {
                    var cp = cols.GetArrayElementAtIndex(i);
                    if (cp.FindPropertyRelative("col").objectReferenceValue is RectTransform col)
                    {
                        col.anchoredPosition = new Vector2((i - (cols.arraySize - 1) * 0.5f) * ColX, col.anchoredPosition.y);
                        col.sizeDelta = new Vector2(ColW, col.sizeDelta.y);
                        col.localScale = Vector3.one;
                        col.localEulerAngles = Vector3.zero;
                    }
                    foreach (var slot in new[] { "max", "bar", "up" })
                        if (cp.FindPropertyRelative(slot).objectReferenceValue is Component c)
                        {
                            var r = (RectTransform)c.transform;
                            r.sizeDelta = new Vector2(SlotW, r.sizeDelta.y);
                        }
                }
                var fanLe = fan.GetComponent<LayoutElement>();
                if (fanLe) fanLe.ignoreLayout = true;
                var cardsTitle = Text(layer, "tieu_de", Theme.Title, 52, Color.white, TextAlignmentOptions.Center);
                var outl = Theme.Outlined(Theme.Title, 0.25f);
                if (outl) cardsTitle.fontSharedMaterial = outl;
                Place(cardsTitle.rectTransform, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0), new Vector2(0, FanY + FanH * FanScale / 2 + FanGap - 30),
                    new Vector2(1000, 70));
                cardsTitle.text = "Thẻ bài";
                var hint = Text(layer, "goi_y", Theme.Body, 30, new Color(1, 1, 1, 0.7f), TextAlignmentOptions.Center);
                Place(hint.rectTransform, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 1), new Vector2(0, FanY - FanH * FanScale / 2 - FanGap + 30),
                    new Vector2(800, 44));
                hint.text = "Chạm để đóng";
                layer.gameObject.SetActive(false);

                so.FindProperty("p.cardsLayer").objectReferenceValue = lg;
                so.FindProperty("p.cardsClose").objectReferenceValue = dim.GetComponent<ClickCatcher>();
                so.FindProperty("p.cardsFan").objectReferenceValue = fan;
                so.FindProperty("p.cardsTitle").objectReferenceValue = cardsTitle;
                so.FindProperty("p.cardsButton").objectReferenceValue = cardsBtn;
                so.FindProperty("p.cardsPulse").objectReferenceValue = cardsPulse;
                so.FindProperty("p.note").objectReferenceValue = cg;
                so.FindProperty("p.noteToggle").objectReferenceValue = toggle;
                so.FindProperty("p.power").objectReferenceValue = power;
                so.FindProperty("p.heroTap").objectReferenceValue = tap.GetComponent<ClickCatcher>();
                so.ApplyModifiedPropertiesWithoutUndo();
                PrefabUtility.SaveAsPrefabAsset(root, DetailPath);
                Debug.Log($"[Sân khấu] {DetailPath}: sân khấu {StageH}, tờ chỉ số {nums.Count} dòng ({drop.Count} con nhóm Tốc đã xoá), " +
                          $"thanh tiến hóa {EvoH:0}.");
            }
            finally
            {
                PrefabUtility.UnloadPrefabContents(root);
            }
        }

        static void CompactStrip(EvolutionStrip evo)
        {
            var le = evo.GetComponent<LayoutElement>();
            if (le) le.preferredHeight = EvoH;
            var es = new SerializedObject(evo);
            es.FindProperty("portraitHeight").floatValue = EvoPortrait;
            var bar = es.FindProperty("bar").objectReferenceValue as Component;
            if (bar)
            {
                var b = (RectTransform)bar.transform;
                b.anchoredPosition = new Vector2(b.anchoredPosition.x, -EvoTrack);
                b.sizeDelta = new Vector2(b.sizeDelta.x, EvoBar);
            }
            var rail = es.FindProperty("rail").objectReferenceValue as RectTransform;
            if (rail) rail.anchoredPosition = new Vector2(rail.anchoredPosition.x, -EvoTrack);
            var nodes = es.FindProperty("nodes");
            for (int i = 0; i < nodes.arraySize; i++)
            {
                var n = nodes.GetArrayElementAtIndex(i);
                if (n.FindPropertyRelative("portrait").objectReferenceValue is Component pt)
                {
                    var r = (RectTransform)pt.transform;
                    r.anchoredPosition = new Vector2(0, EvoBar / 2 + 4); // chân (pivot của ChanDung) đứng trên thanh
                    r.sizeDelta = new Vector2(EvoPortrait * HeroArt.W / HeroArt.H, EvoPortrait);
                }
                if (n.FindPropertyRelative("stars").objectReferenceValue is Component st)
                    ((RectTransform)st.transform).anchoredPosition = new Vector2(0, EvoTrack - EvoStars);
                if (n.FindPropertyRelative("name").objectReferenceValue is TextMeshProUGUI nm)
                {
                    nm.rectTransform.anchoredPosition = new Vector2(0, EvoTrack - EvoName);
                    nm.rectTransform.sizeDelta = new Vector2(nm.rectTransform.sizeDelta.x, 30);
                    nm.fontSize = 24;
                }
            }
            if (es.FindProperty("evolveCost").objectReferenceValue is TextMeshProUGUI cost)
            {
                cost.rectTransform.anchoredPosition = new Vector2(cost.rectTransform.anchoredPosition.x, EvoTrack - EvoName);
                cost.fontSize = 22;
            }
            if (es.FindProperty("note").objectReferenceValue is TextMeshProUGUI one)
                one.rectTransform.anchoredPosition = new Vector2(one.rectTransform.anchoredPosition.x, -(EvoStars + EvoName) / 2);
            es.ApplyModifiedPropertiesWithoutUndo();
        }

        // viên lực chiến góc trái hàng dưới đầu hộp (dựng lại thì xoá bản cũ); trả chữ số
        static TextMeshProUGUI PowerChip(RectTransform stage, ArtLibrary art, out RectTransform chip)
        {
            Remove(stage, "luc_chien");
            var power = IconNumber(stage, "luc_chien", art.Icon("sword"), ChipIcon, ChipFont, Theme.RedD, Sketch.Pill, out chip);
            var hl = chip.GetComponent<HorizontalLayoutGroup>();
            hl.padding = new RectOffset(ChipPadL, ChipPadR, 0, 0);
            hl.spacing = ChipGap;
            Place(chip, new Vector2(0, 1), new Vector2(0, 1), new Vector2(Side + 4, -ChipY), new Vector2(180, ChipH));
            return power;
        }

        // cỡ chữ đầu hộp (giá trị tuyệt đối, chạy lại được); nhãn bậc chép từ nhãn độ hiếm nên cùng cỡ
        static void HeadText(SerializedObject so)
        {
            void Size(string path, float size)
            {
                var t = so.FindProperty(path).objectReferenceValue as TextMeshProUGUI;
                if (!t) return;
                t.enableAutoSizing = false;
                t.fontSize = size;
                var rt = t.rectTransform;
                if (rt.anchorMin.y == rt.anchorMax.y && rt.sizeDelta.y < size + 8) rt.sizeDelta = new Vector2(rt.sizeDelta.x, size + 8);
                EditorUtility.SetDirty(t);
            }
            Size("p.rarity", HeadRarity);
            Size("p.tierLabel", HeadRarity);
            Size("p.title", HeadTitle);
            Size("p.line", HeadLine);
            if (so.FindProperty("p.elemTag").objectReferenceValue is UiElemTag tag)
            {
                tag.SetHeight(HeadElem);
                var le = tag.GetComponent<LayoutElement>();
                if (le)
                {
                    le.preferredWidth = HeadElem * 2.4f;
                    le.preferredHeight = HeadElem;
                }
                EditorUtility.SetDirty(tag);
            }
        }

        // Chỉ chỉnh chữ đầu hộp + viên lực chiến (không dựng lại sân khấu, tờ chỉ số, lớp thẻ bài)
        [MenuItem("PokiClash/Prefab/Hộp thoại và màn/Hộp chi tiết tướng: chữ đầu hộp to + viên lực chiến", priority = 66)]
        public static void BuildHead()
        {
            var assets = Load<UiAssets>();
            var art = Load<ArtLibrary>();
            if (!assets || !art)
            {
                Debug.LogError("[Sân khấu] Không thấy UiAssets / ArtLibrary.");
                return;
            }
            Theme.Init(assets);
            var root = PrefabUtility.LoadPrefabContents(DetailPath);
            try
            {
                var dlg = root.GetComponentInChildren<HeroDetailDialog>(true);
                if (!dlg)
                {
                    Debug.LogError("[Sân khấu] ChiTietTuong thiếu HeroDetailDialog.");
                    return;
                }
                var so = new SerializedObject(dlg);
                var stage = (RectTransform)((Component)so.FindProperty("p.viewer").objectReferenceValue).transform.parent;
                var btnRow = Find(stage, "hang_nut_phai");
                var power = PowerChip(stage, art, out var chip);
                if (btnRow) chip.SetSiblingIndex(btnRow.GetSiblingIndex()); // ngay trước hàng nút (như Build)
                so.FindProperty("p.power").objectReferenceValue = power;
                HeadText(so);
                so.ApplyModifiedPropertiesWithoutUndo();
                PrefabUtility.SaveAsPrefabAsset(root, DetailPath);
                Debug.Log($"[Sân khấu] Đầu hộp: độ hiếm {HeadRarity}, danh hiệu {HeadTitle}, dòng tiến hóa {HeadLine}, nhãn hệ {HeadElem}; viên lực chiến cao {ChipH}, lề {ChipPadL}/{ChipPadR}, icon {ChipIcon}, số {ChipFont}.");
            }
            finally
            {
                PrefabUtility.UnloadPrefabContents(root);
            }
        }

        // ---------- công cụ dựng ----------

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

        // con trực tiếp của parent chứa t (t nằm sâu bên trong)
        static Transform ChildOf(Transform parent, Transform t)
        {
            for (var h = t; h; h = h.parent)
                if (h.parent == parent) return h;
            return null;
        }

        // xoá con tên name (dựng lại thì không nhân đôi)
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

        // viên "icon + số" xếp ngang trên nền viên thuốc, tự co theo số (như PopupUiMenu.IconNumber); trả chữ số
        static TextMeshProUGUI IconNumber(Transform parent, string name, Sprite icon, float iconSize, float fontSize, Color color, Sprite bg,
            out RectTransform row)
        {
            row = Node(parent, name, typeof(Image), typeof(HorizontalLayoutGroup), typeof(ContentSizeFitter));
            var img = row.GetComponent<Image>();
            Theme.SetSprite(img, bg);
            img.type = Image.Type.Sliced;
            img.color = Theme.CardFill;
            img.raycastTarget = false;
            var hl = row.GetComponent<HorizontalLayoutGroup>();
            hl.childAlignment = TextAnchor.MiddleCenter;
            hl.spacing = 6;
            hl.padding = new RectOffset(12, 18, 2, 2);
            hl.childControlWidth = hl.childControlHeight = true;
            hl.childForceExpandWidth = hl.childForceExpandHeight = false;
            row.GetComponent<ContentSizeFitter>().horizontalFit = ContentSizeFitter.FitMode.PreferredSize;
            var ic = Node(row, "icon", typeof(Image), typeof(LayoutElement));
            var ici = ic.GetComponent<Image>();
            Theme.SetSprite(ici, icon);
            ici.preserveAspect = true;
            ici.raycastTarget = false;
            var le = ic.GetComponent<LayoutElement>();
            le.preferredWidth = le.preferredHeight = iconSize;
            var t = Text(row, "so", Theme.Title, fontSize, color, TextAlignmentOptions.MidlineLeft);
            t.text = "0";
            return t;
        }

        // ---------- thử (đang Play) ----------

        // Mở hộp chi tiết vài tướng, chụp: vừa mở (đứng), lúc tự diễn (2,8 và 3,15 giây; đòn đầu ở 2,2 giây), mở tờ chỉ số, cất tờ;
        // log ghi clip đang chạy ở mỗi ảnh. Mặc định: tướng trong đội (tối đa 2), Hải Long, và một tướng khác giả "chưa có" (bóng sẫm).
        // Danh sách riêng: Temp/PokiShots/hdt_ids.txt (mỗi dòng "id" hoặc "id an" = coi như chưa có). Chỉ đổi trong bộ nhớ, cuối tour
        // nạp lại bản lưu từ đĩa.
        [MenuItem("PokiClash/Thử/Tướng/Hộp chi tiết tướng: sân khấu nửa hộp + tờ chỉ số (đang Play)", priority = 112)]
        static void Try()
        {
            if (!EditorApplication.isPlaying || App.I == null)
            {
                Debug.LogWarning("[Sân khấu] Cần đang Play và game đã khởi động xong.");
                return;
            }
            var list = System.IO.Path.Combine(PlayTour.ShotDir, "hdt_ids.txt");
            var ids = new List<string>();
            if (System.IO.File.Exists(list))
                foreach (var l in System.IO.File.ReadAllLines(list))
                    if (l.Trim().Length > 0) ids.Add(l.Trim());
            if (ids.Count == 0)
            {
                foreach (var h in App.Save.Data.team)
                    if (ids.Count < 2) ids.Add(h);
                if (!ids.Contains("hai_long") && App.Data.Heroes.Exists(h => h.id == "hai_long")) ids.Add("hai_long");
                var other = App.Data.Heroes.Find(h => !ids.Contains(h.id));
                if (other != null) ids.Add(other.id + " an");
            }
            App.I.StartCoroutine(RunTry(ids));
        }

        static IEnumerator RunTry(List<string> lines)
        {
            BootTitle.Dismiss();
            try
            {
                App.Router.Go(SceneIds.Heroes);
                float t0 = Time.realtimeSinceStartup;
                while ((App.Router.Busy || App.Router.Current != SceneIds.Heroes) && Time.realtimeSinceStartup - t0 < 30) yield return null;
                yield return new WaitForSecondsRealtime(0.5f);
                foreach (var line in lines)
                {
                    var parts = line.Split(' ');
                    string id = parts[0];
                    var hp = App.Save.Data.Hero(id);
                    if (parts.Length > 1 && parts[1] == "an") hp.owned = false;
                    else if (!hp.owned)
                    {
                        hp.owned = true;
                        hp.star = Mathf.Max(1, hp.star);
                    }
                    HeroDetail.Open(id);
                    var dlg = Object.FindAnyObjectByType<HeroDetailDialog>();
                    var viewer = dlg ? dlg.GetComponentInChildren<HeroViewer>(true) : null;
                    string Clip() => viewer ? viewer.Clip : "?";
                    yield return new WaitForSecondsRealtime(1.0f);
                    yield return Shot($"hdt_{id}_0_dung");
                    string c0 = Clip();
                    yield return new WaitForSecondsRealtime(1.8f);
                    yield return Shot($"hdt_{id}_1_dien");
                    string c1 = Clip();
                    yield return new WaitForSecondsRealtime(0.35f);
                    yield return Shot($"hdt_{id}_2_dien");
                    string c2 = Clip();
                    SketchButton toggle = null;
                    if (dlg)
                        foreach (var b in dlg.GetComponentsInChildren<SketchButton>(true))
                            if (b.name == "nut_chi_so") toggle = b;
                    string c3 = "";
                    if (toggle)
                    {
                        toggle.SimulateClick();
                        yield return new WaitForSecondsRealtime(0.5f);
                        yield return Shot($"hdt_{id}_3_chi_so");
                        c3 = Clip();
                        toggle.SimulateClick();
                        yield return new WaitForSecondsRealtime(0.4f);
                    }
                    else Debug.LogWarning($"[Sân khấu] {id}: không thấy nút nut_chi_so (chưa chạy menu dựng?).");
                    if (viewer)
                    {
                        // dáng đánh (neo lệch trái, có tướng lao tới): soi tướng rộng / lao xa có hụt mép không
                        viewer.Play(HeroViewer.Attack);
                        yield return new WaitForSecondsRealtime(0.3f);
                        yield return Shot($"hdt_{id}_4_danh");
                    }
                    // lớp thẻ bài: bấm nút, chụp lúc thẻ đang bay và lúc bay xong, chạm nền đóng
                    var cardsBtn = FindButton(dlg, "nut_the_bai");
                    if (cardsBtn)
                    {
                        cardsBtn.SimulateClick();
                        yield return new WaitForSecondsRealtime(0.14f);
                        yield return Shot($"hdt_{id}_5_bai_bay");
                        yield return new WaitForSecondsRealtime(0.6f);
                        yield return Shot($"hdt_{id}_6_bai");
                        foreach (var cc in dlg.GetComponentsInChildren<ClickCatcher>(true))
                            if (cc.name == "nen_den") cc.OnClick?.Invoke();
                        yield return new WaitForSecondsRealtime(0.35f);
                    }
                    Debug.Log($"[Sân khấu] {id} ({(hp.owned ? "có" : "chưa có")}): clip lúc chụp 0={c0} 1={c1} 2={c2} 3={c3}");
                    App.Modals.CloseAll();
                    yield return new WaitForSecondsRealtime(0.3f);
                }
                // hướng dẫn C10 (nâng Chiêu tướng đồng hành): xoá cờ c10 trong bộ nhớ, cho đủ bản sao, mở hộp; phải thấy bước c10a khoanh
                // nút Thẻ bài, bấm hộ thì thẻ bay ra rồi bước c10 khoanh nút Lên cấp. Không bấm Lên cấp (hàm bấm ghi bản lưu xuống đĩa).
                var s = App.Save.Data;
                if (!string.IsNullOrEmpty(s.starter) && !Tutorial.IsLegacy(s) && s.extra != null && GuideOverlay.I)
                {
                    s.extra.TryGetValue("ftue", out var flags);
                    s.extra["ftue"] = string.Join(",", System.Array.FindAll((flags?.ToString() ?? "").Split(','), f => f.Length > 0 && f != Tutorial.UpCard));
                    var hp = s.Hero(s.starter);
                    hp.owned = true;
                    hp.star = Mathf.Max(1, hp.star);
                    var cp = hp.Card(CardSlot.Skill);
                    cp.lv = 1;
                    cp.copies = PokiClash.Core.Progress.CardReq(App.Data.Cfg, 1);
                    HeroDetail.Open(s.starter);
                    yield return new WaitForSecondsRealtime(1.5f);
                    string g0 = GuideOverlay.I.ShownId;
                    yield return Shot("hdt_c10_0");
                    GuideOverlay.I.DebugTap();
                    yield return new WaitForSecondsRealtime(1.2f);
                    string g1 = GuideOverlay.I.ShownId;
                    yield return Shot("hdt_c10_1");
                    Debug.Log($"[Sân khấu] C10 {s.starter}: bước lúc mở hộp = {g0 ?? "-"} (cần c10a), sau khi bấm nút Thẻ bài = {g1 ?? "-"} (cần c10)");
                    Guide.Cancel(Tutorial.UpCard);
                    App.Modals.CloseAll();
                    yield return new WaitForSecondsRealtime(0.3f);
                }
                else Debug.Log("[Sân khấu] Bỏ thử C10 (bản lưu cũ / chưa có tướng đồng hành / không có lớp hướng dẫn).");
                Debug.Log("[Sân khấu] Xong: " + PlayTour.ShotDir + " (hdt_*.png)");
            }
            finally
            {
                App.Save.Load();
                App.Bars.Refresh();
            }
        }

        static SketchButton FindButton(Component root, string name)
        {
            if (!root) return null;
            foreach (var b in root.GetComponentsInChildren<SketchButton>(true))
                if (b.name == name) return b;
            return null;
        }

        // như HeroDetailClipMenu.Shot: tự vẽ mọi camera vào ảnh tạm (Game view không cần đang hiện)
        static IEnumerator Shot(string name)
        {
            yield return null;
            int w = Screen.width, h = Screen.height;
            var cams = Camera.allCameras;
            System.Array.Sort(cams, (x, y) => x.depth.CompareTo(y.depth));
            foreach (var c in cams)
                if (c.targetTexture) c.Render();
            var rt = RenderTexture.GetTemporary(w, h, 24, RenderTextureFormat.ARGB32);
            var prev = RenderTexture.active;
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
            RenderTexture.active = prev;
            RenderTexture.ReleaseTemporary(rt);
            System.IO.Directory.CreateDirectory(PlayTour.ShotDir);
            System.IO.File.WriteAllBytes(System.IO.Path.Combine(PlayTour.ShotDir, name + ".png"), tex.EncodeToPNG());
            Object.Destroy(tex);
        }
    }
}

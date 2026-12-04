// Popup gọn (người dùng dặn 2026-11-03: popup ít chữ, nhiều hình; thưởng rõ cái gì, bao nhiêu, độ hiếm; lực chiến từng tướng rõ;
// màn Tướng có đội hình 3 con ở trên). Menu "PokiClash/Prefab/Hộp thoại và màn/Popup gọn (ô thưởng, đội hình, lực chiến)" dựng (chạy lại thì dựng lại):
// - Items/OThuong (RewardTile): ô thưởng 150 × 190: khung giấy, dải độ hiếm, hình, góc, số lượng, nhãn, tên;
// - Items/DoiThu: nay dựng ở menu "Hộp chuẩn bị: ô đối thủ trái phải" (PrepStatsMenu), menu này không đụng;
// - Dialogs/ChuanBiTran: dòng "luc_chien" sau khung đối thủ (địch / mức khó / đội bạn), gán ô thưởng;
// - Dialogs/MoRuong, RuongDao: gán ô thưởng (RuongDao: hàng thẻ canh giữa, cao một ô); TranKetQua: hàng "thuong" trước dòng lời khuyên,
//   khung đội diễn thắng / thua trên mép tờ (ResultTeamMenu.Patch, có menu riêng "Kết quả trận: đội diễn thắng thua");
// - Items/TheTuong: viên lực chiến cạnh hàng sao (sao thu nhỏ, dời trái);
// - Screens/Heroes: khung "doi_hinh" (TeamLineup) đầu màn, khung cuộn lưới tướng dời xuống dưới.
// "In cây prefab popup" ghi cây RectTransform của các prefab này vào Temp/PopupDump.txt để soát.
using System.IO;
using System.Text;
using PokiClash.UI;
using TMPro;
using UnityEditor;
using UnityEngine;
using UnityEngine.UI;

namespace PokiClash.EditorTools
{
    public static class PopupUiMenu
    {
        const string TilePath = "Assets/04 Prefabs/Items/OThuong.prefab";
        const string FoePath = "Assets/04 Prefabs/Items/DoiThu.prefab";
        const string PrepPath = "Assets/04 Prefabs/Dialogs/ChuanBiTran.prefab";
        const string ChestPath = "Assets/04 Prefabs/Dialogs/MoRuong.prefab";
        const string ZoneChestPath = "Assets/04 Prefabs/Dialogs/RuongDao.prefab";
        const string ResultPath = "Assets/04 Prefabs/Dialogs/TranKetQua.prefab";
        const string HeroTilePath = "Assets/04 Prefabs/Items/TheTuong.prefab";
        const string HeroesPath = "Assets/04 Prefabs/Screens/Heroes.prefab";

        // chiều cao khung đội hình đầu màn Tướng
        const float LineupH = 790;

        static ArtLibrary art;

        static Sprite Icon(string n) => art ? art.Icon(n) : null;

        [MenuItem("PokiClash/Prefab/Hộp thoại và màn/Popup gọn (ô thưởng, đội hình, lực chiến)", priority = 66)]
        static void Build()
        {
            var assets = Load<UiAssets>();
            art = Load<ArtLibrary>();
            Theme.Init(assets); // phông, sprite giấy, viền chữ nướng sẵn
            var kit = assets.prefabs;
            var tile = BuildTile(kit);
            TeamPickerDialog picker = null;
            Edit(PrepPath, root => picker = PatchPrep(root, tile));
            Edit(ChestPath, root => SetRef(root.GetComponent<ChestDialog>(), "tilePrefab", tile));
            Edit(ZoneChestPath, root => PatchZoneChest(root, tile));
            Edit(ResultPath, root => PatchResult(root, tile));
            Edit(HeroTilePath, PatchHeroTile);
            Edit(HeroesPath, root => PatchHeroes(root, kit, picker));
            AssetDatabase.SaveAssets();
            Debug.Log($"[Popup] Đã dựng {TilePath} và sửa ChuanBiTran, MoRuong, RuongDao, TranKetQua, TheTuong, Heroes.");
        }

        static T Load<T>() where T : Object =>
            AssetDatabase.LoadAssetAtPath<T>(AssetDatabase.GUIDToAssetPath(AssetDatabase.FindAssets("t:" + typeof(T).Name)[0]));

        static void Edit(string path, System.Action<GameObject> patch)
        {
            var root = PrefabUtility.LoadPrefabContents(path);
            try
            {
                patch(root);
                PrefabUtility.SaveAsPrefabAsset(root, path);
            }
            finally
            {
                PrefabUtility.UnloadPrefabContents(root);
            }
        }

        static void SetRef(Object target, string prop, Object value)
        {
            var so = new SerializedObject(target);
            so.FindProperty(prop).objectReferenceValue = value;
            so.ApplyModifiedPropertiesWithoutUndo();
        }

        static Transform Find(Transform t, string name)
        {
            foreach (var c in t.GetComponentsInChildren<Transform>(true))
                if (c.name == name) return c;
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

        static Image Img(Transform parent, string name, Sprite sprite, Color color, bool sliced = false)
        {
            var img = Node(parent, name, typeof(Image)).GetComponent<Image>();
            Theme.SetSprite(img, sprite);
            img.type = sliced ? Image.Type.Sliced : Image.Type.Simple;
            img.preserveAspect = !sliced;
            img.color = color;
            img.raycastTarget = false;
            return img;
        }

        // vùng nhận chạm trong suốt
        static Image Hit(GameObject go)
        {
            var img = go.GetComponent<Image>();
            if (!img) img = go.AddComponent<Image>();
            img.sprite = null;
            img.color = new Color(1, 1, 1, 0);
            img.raycastTarget = true;
            return img;
        }

        // outline: độ dày viền mực (0,2..0,32, theo material nướng sẵn), 0 là không viền
        static TextMeshProUGUI Text(Transform parent, string name, TMP_FontAsset font, float size, Color color, TextAlignmentOptions align,
            float outline = 0)
        {
            var t = Node(parent, name, typeof(TextMeshProUGUI)).GetComponent<TextMeshProUGUI>();
            t.font = font;
            if (outline > 0)
            {
                var m = Theme.Outlined(font, outline);
                if (m) t.fontSharedMaterial = m;
            }
            t.fontSize = size;
            t.color = color;
            t.alignment = align;
            t.textWrappingMode = TextWrappingModes.NoWrap;
            t.overflowMode = TextOverflowModes.Overflow;
            t.raycastTarget = false;
            t.text = "";
            return t;
        }

        static HeroPortrait Portrait(UiKit kit, Transform parent, string name)
        {
            var p = ((GameObject)PrefabUtility.InstantiatePrefab(kit.portrait.gameObject, parent)).GetComponent<HeroPortrait>();
            p.name = name;
            return p;
        }

        // viên "icon + số" xếp ngang, tự co theo số (HorizontalLayoutGroup + ContentSizeFitter); trả chữ số
        static TextMeshProUGUI IconNumber(Transform parent, string name, string icon, float iconSize, float fontSize, Color color, Sprite bg,
            out RectTransform row)
        {
            row = Node(parent, name, typeof(HorizontalLayoutGroup), typeof(ContentSizeFitter));
            if (bg)
            {
                var img = row.gameObject.AddComponent<Image>();
                Theme.SetSprite(img, bg);
                img.type = Image.Type.Sliced;
                img.color = Theme.CardFill;
                img.raycastTarget = false;
            }
            var hl = row.GetComponent<HorizontalLayoutGroup>();
            hl.childAlignment = TextAnchor.MiddleCenter;
            hl.spacing = 6;
            hl.padding = bg ? new RectOffset(10, 16, 2, 2) : new RectOffset(0, 0, 0, 0);
            hl.childControlWidth = hl.childControlHeight = true;
            hl.childForceExpandWidth = hl.childForceExpandHeight = false;
            var fit = row.GetComponent<ContentSizeFitter>();
            fit.horizontalFit = ContentSizeFitter.FitMode.PreferredSize;
            var ic = Img(row, "icon", Icon(icon), Color.white);
            var le = ic.gameObject.AddComponent<LayoutElement>();
            le.preferredWidth = le.preferredHeight = iconSize;
            var t = Text(row, "so", Theme.Title, fontSize, color, TextAlignmentOptions.MidlineLeft);
            t.text = "0";
            return t;
        }

        // ---------- ô thưởng ----------

        static RewardTile BuildTile(UiKit kit)
        {
            var root = new GameObject("o_thuong", typeof(RectTransform), typeof(LayoutElement), typeof(RewardTile));
            try
            {
                var rt = (RectTransform)root.transform;
                rt.sizeDelta = new Vector2(RewardTile.W, RewardTile.H);
                var le = root.GetComponent<LayoutElement>();
                le.preferredWidth = RewardTile.W;
                le.preferredHeight = RewardTile.H;

                var frame = Img(root.transform, "khung", Sketch.PanelThin, Theme.CardFill, true);
                frame.rectTransform.Place(new Vector2(0.5f, 1), Vector2.zero, new Vector2(RewardTile.Frame, RewardTile.Frame), new Vector2(0.5f, 1));
                var band = Img(frame.transform, "dai", Sketch.BarFill, Theme.Paper3, true);
                var br = band.rectTransform;
                br.anchorMin = new Vector2(0, 1);
                br.anchorMax = new Vector2(1, 1);
                br.pivot = new Vector2(0.5f, 1);
                br.anchoredPosition = new Vector2(0, -7);
                br.sizeDelta = new Vector2(-16, 30);
                var bandText = Text(band.transform, "chu", Theme.Title, 18, Color.white, TextAlignmentOptions.Center, 0.22f);
                bandText.rectTransform.Stretch(0, 0, 0, 2);
                var icon = Img(frame.transform, "hinh", Icon("ball"), Color.white);
                icon.rectTransform.Place(new Vector2(0.5f, 0.5f), new Vector2(0, -10), new Vector2(92, 92));
                var hero = Portrait(kit, frame.transform, "tuong");
                hero.Rect.anchorMin = hero.Rect.anchorMax = new Vector2(0.5f, 0);
                hero.Rect.anchoredPosition = new Vector2(0, 4);
                var owner = Portrait(kit, frame.transform, "chu_the");
                owner.Rect.anchorMin = owner.Rect.anchorMax = new Vector2(0, 0);
                owner.Rect.anchoredPosition = new Vector2(30, 2);
                var corner = Img(frame.transform, "goc", Icon("shard"), Color.white);
                corner.rectTransform.Place(new Vector2(1, 1), new Vector2(-6, -40), new Vector2(40, 40), new Vector2(1, 1));
                var count = Text(frame.transform, "so", Theme.Title, 36, Color.white, TextAlignmentOptions.BottomRight, 0.3f);
                count.rectTransform.Place(new Vector2(1, 0), new Vector2(-10, 2), new Vector2(136, 48), new Vector2(1, 0));
                count.text = "×1";

                // nhãn trên mép khung (không che dải độ hiếm), tự co theo chữ
                var tagBg = Img(root.transform, "nhan", Sketch.Pill, Theme.Paper2, true);
                tagBg.rectTransform.Place(new Vector2(0, 1), new Vector2(-8, 24), new Vector2(80, 34), new Vector2(0, 1));
                var thl = tagBg.gameObject.AddComponent<HorizontalLayoutGroup>();
                thl.padding = new RectOffset(12, 12, 0, 2);
                thl.childAlignment = TextAnchor.MiddleCenter;
                thl.childControlWidth = thl.childControlHeight = true;
                thl.childForceExpandWidth = thl.childForceExpandHeight = false;
                tagBg.gameObject.AddComponent<ContentSizeFitter>().horizontalFit = ContentSizeFitter.FitMode.PreferredSize;
                var tag = Text(tagBg.transform, "chu", Theme.Title, 20, Theme.Ink, TextAlignmentOptions.Center);

                var caption = Text(root.transform, "ten", Theme.Title, 24, Theme.Ink, TextAlignmentOptions.Center);
                caption.rectTransform.Place(new Vector2(0.5f, 0), Vector2.zero, new Vector2(RewardTile.W + 16, 36), new Vector2(0.5f, 0));
                caption.enableAutoSizing = true;
                caption.fontSizeMin = 16;
                caption.fontSizeMax = 24;
                caption.overflowMode = TextOverflowModes.Ellipsis;

                root.GetComponent<RewardTile>().Setup(new RewardTile.Parts
                {
                    frame = frame, band = band, icon = icon, corner = corner, tagBg = tagBg, hero = hero, owner = owner,
                    bandText = bandText, count = count, tag = tag, caption = caption,
                });
                // bản 2 (2026-11-28): viền độ hiếm, giấy lót, vạch số, huy hiệu tướng chủ, tên chữ sáng (RewardTileMenu)
                RewardTileMenu.Layout(root);
                // bản 3 (2026-12-04): khung vẽ tay, ô tranh, viên số to (có ảnh Kit/OThuong thì dựng luôn)
                if (AssetDatabase.LoadAssetAtPath<Sprite>("Assets/03 Art/Kit/OThuong/ot_khung.png")) RewardTileMenu.LayoutV3(root);
                return PrefabUtility.SaveAsPrefabAsset(root, TilePath).GetComponent<RewardTile>();
            }
            finally
            {
                Object.DestroyImmediate(root);
            }
        }

        // ---------- hộp Chuẩn bị trận ----------

        // dòng lực chiến sau khung đối thủ: [đầu lâu] số địch · nhãn mức khó · số đội bạn [đội]; gán ô thưởng; trả hộp chọn đội
        static TeamPickerDialog PatchPrep(GameObject root, RewardTile tile)
        {
            var dlg = root.GetComponent<StagePrepDialog>();
            var foes = Find(root.transform, "doi_thu");
            var body = foes.parent;
            Remove(body, "luc_chien");
            var row = Img(body, "luc_chien", Sketch.PanelThin, Theme.Hex("#fff8e8"), true);
            row.transform.SetSiblingIndex(foes.GetSiblingIndex() + 1);
            row.gameObject.AddComponent<LayoutElement>().preferredHeight = 100;

            var skull = Img(row.transform, "dich", Icon("skull"), Color.white);
            skull.rectTransform.Place(new Vector2(0, 0.5f), new Vector2(26, 0), new Vector2(60, 60), new Vector2(0, 0.5f));
            var foe = Text(row.transform, "so_dich", Theme.Title, 48, Theme.RedD, TextAlignmentOptions.MidlineLeft);
            foe.rectTransform.Place(new Vector2(0, 0.5f), new Vector2(96, 2), new Vector2(240, 76), new Vector2(0, 0.5f));
            foe.text = "0";
            var team = Img(row.transform, "doi", Icon("team"), Color.white);
            team.rectTransform.Place(new Vector2(1, 0.5f), new Vector2(-26, 0), new Vector2(60, 60), new Vector2(1, 0.5f));
            var mine = Text(row.transform, "so_doi", Theme.Title, 48, Theme.GreenD, TextAlignmentOptions.MidlineRight);
            mine.rectTransform.Place(new Vector2(1, 0.5f), new Vector2(-96, 2), new Vector2(240, 76), new Vector2(1, 0.5f));
            mine.text = "0";
            var pill = Img(row.transform, "muc_kho", Sketch.Pill, Theme.Yellow, true);
            pill.rectTransform.Place(new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(190, 64));
            var verdict = Text(pill.transform, "chu", Theme.Title, 34, Color.white, TextAlignmentOptions.Center, 0.28f);
            verdict.rectTransform.Stretch(8, 0, 8, 4);
            verdict.text = "Vừa";

            var so = new SerializedObject(dlg);
            so.FindProperty("tilePrefab").objectReferenceValue = tile;
            so.FindProperty("power.root").objectReferenceValue = row.gameObject;
            so.FindProperty("power.foe").objectReferenceValue = foe;
            so.FindProperty("power.mine").objectReferenceValue = mine;
            so.FindProperty("power.verdict").objectReferenceValue = verdict;
            so.FindProperty("power.verdictBg").objectReferenceValue = pill;
            so.ApplyModifiedPropertiesWithoutUndo();
            return (TeamPickerDialog)so.FindProperty("pickerPrefab").objectReferenceValue;
        }

        // ---------- rương mốc đảo, kết quả trận ----------

        static void PatchZoneChest(GameObject root, RewardTile tile)
        {
            var dlg = root.GetComponent<ZoneChestDialog>();
            var so = new SerializedObject(dlg);
            so.FindProperty("tilePrefab").objectReferenceValue = tile;
            so.ApplyModifiedPropertiesWithoutUndo();
            // hàng thẻ: ô canh giữa, không giãn
            var row = (RectTransform)so.FindProperty("cards").objectReferenceValue;
            var hl = row.GetComponent<HorizontalLayoutGroup>();
            hl.spacing = 18;
            hl.childAlignment = TextAnchor.UpperCenter;
            hl.childForceExpandWidth = hl.childForceExpandHeight = false;
            row.GetComponent<LayoutElement>().preferredHeight = RewardTile.H;
        }

        static void PatchResult(GameObject root, RewardTile tile)
        {
            var dlg = root.GetComponent<BattleResultDialog>();
            var so = new SerializedObject(dlg);
            var tips = (TextMeshProUGUI)so.FindProperty("tips").objectReferenceValue;
            var body = tips.transform.parent;
            Remove(body, "thuong");
            var row = Node(body, "thuong", typeof(HorizontalLayoutGroup), typeof(LayoutElement));
            row.SetSiblingIndex(tips.transform.GetSiblingIndex());
            var hl = row.GetComponent<HorizontalLayoutGroup>();
            hl.spacing = 18;
            hl.childAlignment = TextAnchor.MiddleCenter;
            hl.childControlWidth = hl.childControlHeight = false;
            hl.childForceExpandWidth = hl.childForceExpandHeight = false;
            row.GetComponent<LayoutElement>().preferredHeight = RewardTile.H + 10;
            row.gameObject.SetActive(false);
            so.FindProperty("tilePrefab").objectReferenceValue = tile;
            so.FindProperty("tileRow").objectReferenceValue = row;
            so.ApplyModifiedPropertiesWithoutUndo();
            ResultTeamMenu.Patch(root);
        }

        // ---------- thẻ tướng: lực chiến cạnh hàng sao ----------

        static void PatchHeroTile(GameObject root)
        {
            var so = new SerializedObject(root.GetComponent<HeroTile>());
            var stars = (UiStars)so.FindProperty("p.stars").objectReferenceValue;
            var card = stars.transform.parent;
            // sao thu nhỏ, sang trái; lực chiến bên phải cùng hàng (đáy thẻ, y = 30)
            stars.Rect.anchoredPosition = new Vector2(-70, 30);
            stars.transform.localScale = Vector3.one * 0.82f;
            Remove(card, "luc_chien");
            var num = IconNumber(card, "luc_chien", "sword", 30, 30, Theme.RedD, null, out var row);
            TilePowerRow(row);
            so.FindProperty("p.power").objectReferenceValue = num;
            so.ApplyModifiedPropertiesWithoutUndo();
        }

        // dòng lực chiến của thẻ tướng neo mép phải, tự giãn sang trái (bản cũ neo tâm cách giữa 76 px, giãn hai bên: số "566k" lấn ra
        // khung màu độ hiếm, soát ảnh 2026-11-23)
        static void TilePowerRow(RectTransform row)
        {
            row.anchorMin = row.anchorMax = new Vector2(1, 0);
            row.pivot = new Vector2(1, 0);
            row.anchoredPosition = new Vector2(-46, 28); // khung độ hiếm lùi vào ~30 px trong mép thẻ
            row.sizeDelta = new Vector2(130, 40);
        }

        // ---------- màn Tướng: đội hình ----------

        static void PatchHeroes(GameObject root, UiKit kit, TeamPickerDialog picker)
        {
            var content = Find(root.transform, "Noi dung");
            var scroll = (RectTransform)Find(content, "cuon");
            Remove(content, "doi_hinh");
            scroll.Stretch(0, LineupH, 0, 0);

            var lineup = Node(content, "doi_hinh", typeof(TeamLineup));
            lineup.SetSiblingIndex(0);
            lineup.anchorMin = new Vector2(0, 1);
            lineup.anchorMax = new Vector2(1, 1);
            lineup.pivot = new Vector2(0.5f, 1);
            lineup.anchoredPosition = Vector2.zero;
            lineup.sizeDelta = new Vector2(0, LineupH);
            Hit(lineup.gameObject); // vùng vuốt
            var bg = Img(lineup, "nen", Sketch.Panel, Theme.Hex("#f6ead0"), true);
            bg.rectTransform.Stretch(24, 10, 24, 6);
            var tape = Img(lineup, "bang_keo", Sketch.Tape, Theme.TapeYellow);
            tape.rectTransform.Place(new Vector2(0.5f, 1), new Vector2(0, 2), new Vector2(170, 44), new Vector2(0.5f, 1));
            tape.rectTransform.localEulerAngles = new Vector3(0, 0, 357);

            // đầu khung: tên, lực chiến cả đội, nút Đổi đội
            var title = Text(lineup, "tieu_de", Theme.Title, 46, Theme.Ink, TextAlignmentOptions.MidlineLeft, 0);
            title.rectTransform.Place(new Vector2(0, 1), new Vector2(60, -30), new Vector2(280, 64), new Vector2(0, 1));
            title.text = "Đội hình";
            var teamPower = IconNumber(lineup, "luc_chien_doi", "sword", 52, 46, Theme.RedD, Sketch.Pill, out var chip);
            chip.anchorMin = chip.anchorMax = new Vector2(0.5f, 1);
            chip.pivot = new Vector2(0.5f, 1);
            chip.anchoredPosition = new Vector2(30, -26);
            chip.sizeDelta = new Vector2(260, 70);
            var edit = ((GameObject)PrefabUtility.InstantiatePrefab(kit.buttonSmall.gameObject, lineup)).GetComponent<SketchButton>();
            edit.name = "nut_doi_doi";
            edit.Rect.Place(new Vector2(1, 1), new Vector2(-50, -24), new Vector2(210, 76), new Vector2(1, 1));
            edit.SetText("Đổi đội");
            edit.SetRole(BtnColor.Blue);

            // sân: 3 ô, gốc ở đáy giữa sân
            var stage = Node(lineup, "san");
            stage.Place(new Vector2(0.5f, 1), new Vector2(0, -104), new Vector2(1080, 470), new Vector2(0.5f, 1));
            var spots = new TeamLineup.Spot[3];
            for (int i = 0; i < 3; i++) spots[i] = Spot(kit, stage, i);

            // 4 chỉ số của con giữa: tên, Máu, Công, Thủ, Tốc
            var statsRow = Node(lineup, "chi_so");
            statsRow.Place(new Vector2(0.5f, 1), new Vector2(0, -652), new Vector2(1000, 100), new Vector2(0.5f, 1));
            var focus = Text(statsRow, "ten", Theme.Title, 32, Theme.Ink, TextAlignmentOptions.Center);
            focus.rectTransform.Place(new Vector2(0.5f, 1), Vector2.zero, new Vector2(1000, 42), new Vector2(0.5f, 1));
            string[] icons = { "heart", "sword", "shield", "speed" };
            var stats = new TextMeshProUGUI[4];
            for (int i = 0; i < 4; i++)
            {
                var cell = Node(statsRow, "chi_so_" + icons[i]);
                cell.Place(new Vector2(0.5f, 1), new Vector2((i - 1.5f) * 236, -44), new Vector2(220, 56), new Vector2(0.5f, 1));
                var ic = Img(cell, "icon", Icon(icons[i]), Color.white);
                ic.rectTransform.Place(new Vector2(0, 0.5f), new Vector2(8, 0), new Vector2(48, 48), new Vector2(0, 0.5f));
                stats[i] = Text(cell, "so", Theme.Title, 38, Theme.Ink, TextAlignmentOptions.MidlineLeft);
                stats[i].rectTransform.Place(new Vector2(0, 0.5f), new Vector2(64, 2), new Vector2(156, 56), new Vector2(0, 0.5f));
                stats[i].text = "0";
            }

            // chấm vị trí ở đáy khung
            var dotRow = Node(lineup, "cham");
            dotRow.Place(new Vector2(0.5f, 0), new Vector2(0, 28), new Vector2(120, 18), new Vector2(0.5f, 0));
            var dots = new Image[3];
            for (int i = 0; i < 3; i++)
            {
                dots[i] = Img(dotRow, "cham_" + i, Sketch.InkDot, Theme.Paper3);
                dots[i].rectTransform.Place(new Vector2(0.5f, 0.5f), new Vector2((i - 1) * 30, 0), new Vector2(16, 16));
            }

            lineup.GetComponent<TeamLineup>().Setup(new TeamLineup.Parts
            {
                spots = spots, teamPower = teamPower, focusName = focus, stats = stats, dots = dots, edit = edit,
            }, picker);
            SetRef(root.GetComponent<HeroesScene>(), "lineup", lineup.GetComponent<TeamLineup>());
        }

        // bảng tên đội hình (người dùng 2026-11-23: "lực chiến và tên bị nhỏ quá và cố dồn vào 1 ô"): tên một dòng to trên dải màu độ hiếm
        // riêng, lực chiến là viên riêng (icon kiếm + số to) dưới dải tên, số thứ tự to ở góc trên trái dải; tướng đứng cao lên cho khỏi đè
        // bản 2 (người dùng 2026-12-02: "thanh tên tướng và lực chiến bị nhỏ quá, text ở trong quá sát, làm to ra và tách nhau ra chút, ở dưới
        // vẫn còn khoảng trống"): dải 56 cao cũ chỉ còn lòng giấy ~20 px (giấy lót lùi 11–16 px theo độ hiếm + nét mực giấy ~6 px) nên chữ đè
        // viền. Nay dải tên 340 × 80 (lòng giấy ~44 px, chữ tối đa 34 canh giữa theo nét chữ), viên lực chiến 64 cao chữ 50, cách dải tên
        // 14 px, lấn xuống khoảng trống dưới sân: dải tên 34–114, viên lực chiến -44–20, chân tướng 128 (khe 14 px như cũ). Viên ô bên (thu
        // 0,74) chạm dòng tên con giữa (chi_so, đỉnh -652 trong khung) nếu hạ 70 như cũ: TeamLineup.SideDrop 70 → 40.
        const float LineupBodyY = 128, PlateY = 34, PlateH = 80, PlateW = 340, PowerH = 64, PowerY = -44;

        // xếp lại bảng tên của một ô (dựng mới hoặc vá prefab cũ): trả chữ lực chiến mới (viên riêng, con của ô)
        static TextMeshProUGUI LineupPlate(RectTransform root, Image plate, TextMeshProUGUI name, TextMeshProUGUI order, RectTransform body, Image shadow)
        {
            plate.rectTransform.Place(new Vector2(0.5f, 0), new Vector2(0, PlateY), new Vector2(PlateW, PlateH), new Vector2(0.5f, 0));
            var badge = (RectTransform)order.transform.parent;
            // giữa mép trái dải tên, nhô ra trái 26 (nhô lên trên thì chạm chân tướng)
            badge.Place(new Vector2(0, 0.5f), new Vector2(-26, 0), new Vector2(72, 72), new Vector2(0, 0.5f));
            order.fontSize = 40;
            // chữ tên: cách huy hiệu 12 px (mép phải huy hiệu ở 46), cách mép phải 30 (giấy lót + nét mực tới ~22 khung Huyền thoại);
            // Midline canh giữa theo nét chữ thật (chữ có đuôi g, y không lệch xuống viền dưới như canh theo dòng)
            var nr = name.rectTransform;
            nr.anchorMin = Vector2.zero;
            nr.anchorMax = Vector2.one;
            nr.pivot = new Vector2(0.5f, 0.5f);
            nr.offsetMin = new Vector2(58, 4);
            nr.offsetMax = new Vector2(-30, -4);
            name.alignment = TextAlignmentOptions.Midline;
            name.textWrappingMode = TextWrappingModes.NoWrap;
            name.enableAutoSizing = true;
            name.fontSizeMin = 24;
            name.fontSizeMax = 34;
            Remove(plate.transform, "luc_chien"); // bản cũ: lực chiến nằm trong bảng tên
            Remove(root, "luc_chien");
            var power = IconNumber(root, "luc_chien", "sword", 50, 50, Theme.RedD, Sketch.Pill, out var row);
            // lề trong rộng: icon, số không sát đầu tròn của viên
            var hl = row.GetComponent<HorizontalLayoutGroup>();
            hl.padding = new RectOffset(18, 24, 0, 0);
            hl.spacing = 10;
            row.anchorMin = row.anchorMax = new Vector2(0.5f, 0);
            row.pivot = new Vector2(0.5f, 0);
            row.anchoredPosition = new Vector2(0, PowerY);
            row.sizeDelta = new Vector2(220, PowerH);
            row.GetComponent<ContentSizeFitter>().verticalFit = ContentSizeFitter.FitMode.Unconstrained;
            // viên lấn ra dưới vùng chạm của ô: nhận chạm, ClickCatcher của ô (cha) bắt
            row.GetComponent<Image>().raycastTarget = true;
            if (body) body.anchoredPosition = new Vector2(body.anchoredPosition.x, LineupBodyY);
            if (shadow) shadow.rectTransform.anchoredPosition = new Vector2(shadow.rectTransform.anchoredPosition.x, LineupBodyY);
            return power;
        }

        // vá bảng tên 3 ô đội hình của Screens/Heroes có sẵn (không dựng lại cả khung; giữ khung màu độ hiếm, giấy lót, vương miện)
        [MenuItem("PokiClash/Prefab/Hộp thoại và màn/Màn Tướng: bảng tên + lực chiến tách riêng", priority = 67)] // kèm neo phải lực chiến thẻ tướng
        static void PatchLineupPlates()
        {
            var assets = Load<UiAssets>();
            art = Load<ArtLibrary>();
            Theme.Init(assets);
            Edit(HeroesPath, root =>
            {
                var lineup = root.GetComponentInChildren<TeamLineup>(true);
                if (!lineup)
                {
                    Debug.LogError("[Tướng] Heroes chưa có khung đội hình (chạy menu Popup gọn trước).");
                    return;
                }
                var so = new SerializedObject(lineup);
                var spots = so.FindProperty("p.spots");
                for (int i = 0; i < spots.arraySize; i++)
                {
                    var sp = spots.GetArrayElementAtIndex(i);
                    var spotRoot = (RectTransform)sp.FindPropertyRelative("root").objectReferenceValue;
                    var plate = (Image)sp.FindPropertyRelative("plate").objectReferenceValue;
                    var name = (TextMeshProUGUI)sp.FindPropertyRelative("name").objectReferenceValue;
                    var order = (TextMeshProUGUI)sp.FindPropertyRelative("order").objectReferenceValue;
                    if (!spotRoot || !plate || !name || !order) continue;
                    var body = (RectTransform)sp.FindPropertyRelative("body").objectReferenceValue;
                    var shadow = (Image)sp.FindPropertyRelative("shadow").objectReferenceValue;
                    sp.FindPropertyRelative("power").objectReferenceValue = LineupPlate(spotRoot, plate, name, order, body, shadow);
                }
                so.ApplyModifiedPropertiesWithoutUndo();
            });
            // thẻ tướng của lưới: dòng lực chiến neo mép phải
            Edit(HeroTilePath, root =>
            {
                var tile = root.GetComponent<HeroTile>();
                var power = tile ? new SerializedObject(tile).FindProperty("p.power").objectReferenceValue as TextMeshProUGUI : null;
                if (power && power.transform.parent is RectTransform row) TilePowerRow(row);
                else Debug.LogWarning("[Tướng] " + HeroTilePath + " chưa có dòng lực chiến (chạy menu Popup gọn).");
            });
            AssetDatabase.SaveAssets();
            Debug.Log($"[Tướng] Đã tách bảng tên và lực chiến ở đội hình {HeroesPath}, neo phải lực chiến thẻ tướng {HeroTilePath}");
        }

        // một ô đội: vùng chạm, bóng dưới chân, chỗ đứng (tướng aola / chân dung), bảng tên (số thứ tự, tên, lực chiến), ô trống
        static TeamLineup.Spot Spot(UiKit kit, RectTransform stage, int i)
        {
            var root = Node(stage, "o_" + i, typeof(CanvasGroup), typeof(ClickCatcher));
            root.Place(new Vector2(0.5f, 0), new Vector2((i == 0 ? 0 : i == 1 ? 1 : -1) * TeamLineup.Gap, 0), new Vector2(300, 470), new Vector2(0.5f, 0));
            Hit(root.gameObject);
            var shadow = Img(root, "bong", Sketch.InkDot, new Color(Theme.Ink.r, Theme.Ink.g, Theme.Ink.b, 0.16f));
            shadow.preserveAspect = false;
            shadow.rectTransform.Place(new Vector2(0.5f, 0), new Vector2(0, LineupBodyY), new Vector2(230, 46), new Vector2(0.5f, 0.5f));
            var body = Node(root, "dung");
            body.Place(new Vector2(0.5f, 0), new Vector2(0, LineupBodyY), new Vector2(300, 360), new Vector2(0.5f, 0));
            var portrait = Portrait(kit, body, "chan_dung");
            portrait.Rect.anchorMin = portrait.Rect.anchorMax = new Vector2(0.5f, 0);
            portrait.Rect.anchoredPosition = Vector2.zero;

            var plate = Img(root, "bang_ten", Sketch.PanelThin, Theme.CardFill, true);
            var badge = Img(plate.transform, "thu_tu", Sketch.InkDot, Theme.Yellow);
            var order = Text(badge.transform, "chu", Theme.Title, 30, Theme.Ink, TextAlignmentOptions.Center);
            order.rectTransform.Stretch(0, 0, 0, 2);
            order.text = (i + 1).ToString();
            var name = Text(plate.transform, "ten", Theme.Title, 28, Theme.Ink, TextAlignmentOptions.Center);
            var power = LineupPlate(root, plate, name, order, body, shadow);

            var empty = Img(root, "trong", Sketch.PanelThin, new Color(1, 1, 1, 0.55f), true);
            empty.rectTransform.Place(new Vector2(0.5f, 0), new Vector2(0, 70), new Vector2(220, 270), new Vector2(0.5f, 0));
            var emptyText = Text(empty.transform, "chu", Theme.Title, 30, Theme.Ink3, TextAlignmentOptions.Center);
            emptyText.rectTransform.Stretch(8, 8, 8, 8);
            emptyText.textWrappingMode = TextWrappingModes.Normal;
            empty.gameObject.SetActive(false);

            return new TeamLineup.Spot
            {
                root = root, body = body, portrait = portrait, click = root.GetComponent<ClickCatcher>(), plate = plate, shadow = shadow,
                order = order, name = name, power = power, empty = empty.gameObject, emptyText = emptyText,
            };
        }

        // ---------- soát ----------

        static readonly string[] DumpPaths =
        {
            TilePath, FoePath, HeroTilePath, PrepPath, ChestPath, ZoneChestPath, ResultPath, HeroesPath,
            "Assets/04 Prefabs/Kit/ChanDung.prefab", "Assets/04 Prefabs/Kit/KhungMong.prefab", "Assets/04 Prefabs/Kit/Chip.prefab",
        };

        [MenuItem("PokiClash/Prefab/Hộp thoại và màn/In cây prefab popup (Temp∕PopupDump.txt)", priority = 200)]
        static void Dump()
        {
            var sb = new StringBuilder();
            foreach (var path in DumpPaths)
            {
                var go = AssetDatabase.LoadAssetAtPath<GameObject>(path);
                sb.AppendLine("== " + path);
                if (go) DumpNode(go.transform, 0, sb);
            }
            var file = Path.GetFullPath(Path.Combine(Application.dataPath, "../Temp/PopupDump.txt"));
            File.WriteAllText(file, sb.ToString());
            Debug.Log("[Popup] Đã ghi " + file);
        }

        static string V(Vector2 v) => $"({v.x:0.##},{v.y:0.##})";

        static void DumpNode(Transform t, int depth, StringBuilder sb)
        {
            sb.Append(new string(' ', depth * 2)).Append(t.name);
            if (!t.gameObject.activeSelf) sb.Append(" [off]");
            if (t is RectTransform r)
                sb.Append($" a={V(r.anchorMin)}-{V(r.anchorMax)} p={V(r.pivot)} pos={V(r.anchoredPosition)} size={V(r.sizeDelta)}");
            if (t.localScale != Vector3.one) sb.Append($" scale={t.localScale.x:0.##}");
            if (t.localEulerAngles.z != 0) sb.Append($" rot={t.localEulerAngles.z:0.#}");
            var tmp = t.GetComponent<TextMeshProUGUI>();
            if (tmp)
                sb.Append($" TEXT[{tmp.font?.name} {tmp.fontSize} {tmp.alignment} '{tmp.text.Replace("\n", "\\n")}' mat={tmp.fontSharedMaterial?.name}]");
            var img = t.GetComponent<Image>();
            if (img) sb.Append($" IMG[{(img.sprite ? img.sprite.name : "-")} {ColorUtility.ToHtmlStringRGBA(img.color)} {img.type}]");
            foreach (var c in t.GetComponents<MonoBehaviour>())
                if (c && !(c is Graphic) && c.GetType().Namespace != null && c.GetType().Namespace.StartsWith("PokiClash"))
                    sb.Append(" <" + c.GetType().Name + ">");
            var le = t.GetComponent<LayoutElement>();
            if (le) sb.Append($" LE[pw={le.preferredWidth} ph={le.preferredHeight} ign={le.ignoreLayout}]");
            var lg = t.GetComponent<HorizontalOrVerticalLayoutGroup>();
            if (lg) sb.Append($" LG[{lg.GetType().Name} sp={lg.spacing} pad={lg.padding.left},{lg.padding.right},{lg.padding.top},{lg.padding.bottom} ctrl={lg.childControlWidth},{lg.childControlHeight} exp={lg.childForceExpandWidth},{lg.childForceExpandHeight} al={lg.childAlignment}]");
            var gl = t.GetComponent<GridLayoutGroup>();
            if (gl) sb.Append($" GRID[cell={V(gl.cellSize)} sp={V(gl.spacing)} {gl.constraint} {gl.constraintCount} al={gl.childAlignment}]");
            sb.AppendLine();
            foreach (Transform c in t) DumpNode(c, depth + 1, sb);
        }
    }
}

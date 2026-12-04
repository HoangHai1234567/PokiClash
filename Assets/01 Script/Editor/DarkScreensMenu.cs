// Tông tối kiểu Chợ đen / cửa hàng / popup gói cho các màn khác (người dùng 2026-12-04: "phối màu tối như trong chợ đen/shop hoặc trong
// các pop up iap/gói nhìn khá đẹp, bạn thử đổi concept cho các màn khác như vậy ví dụ như trong arena, tướng, racetrack, Inn...").
// Menu "PokiClash/Prefab/Hộp thoại và màn/Tông tối: Tướng, Chọn đội, Quán trọ, Trường đua" vá tại chỗ (chạy lại được, giữ fileID):
// - Screens/Heroes: bàn gỗ thành caro chàm của cửa hàng (như Sổ thẻ), tắt trang giấy; khung Đội hình là tấm to_toi có vành tím, tiêu đề
//   vàng viền mực, viên lực chiến chàm số vàng, chỉ số chữ kem; TeamLineup.dark (chấm vị trí vàng, tên độ hiếm màu sáng).
// - Dialogs/ChonDoi (Đổi đội của màn Tướng, Sân đấu, Sân tập, Hầm đấu, Trường đua), Dialogs/QuanTro: tờ giấy HopThoai thành tấm to_toi,
//   tắt ô kẻ / chỉ khâu / băng keo (chỉ tắt hình, giữ chỗ trong layout); chữ mực thành kem, tiêu đề vàng. Quán trọ: thẻ việc lòng chàm
//   có vành tím (InnDialog tô theo trạng thái bằng màu InnDialog.Card*), quà xanh sáng, đồng hồ lam sáng.
// - Screens/CasinoRace: quầy cược gỗ thành tấm to_toi viền vàng mép trên (như tấm điều khiển lều Casino), ô chữ chàm; bảng kết quả
//   (thưởng, xếp hạng) tối, chữ kem (RaceScene tô dòng của mình vàng).
// Vành: trên nền tối nét mực nâu của khung chìm mất, nên khối có vành tím #6c5bb0: khung vẽ tay vien_o_chuoi của ô cửa hàng đè mép khối
// (con "vien_toi"; Outline của uGUI không dùng được vì nó nhân màu vào ảnh khối vốn tối).
// Bảng màu như Sổ thẻ (CardsDarkMenu): lòng khung #2e2b4f, chữ kem #f3ead6, chữ phụ #aca7c9, tiêu đề vàng #ffd84a.
// - Screens/ArenaFight (Sân đấu, người dùng 2026-12-04 "làm tiếp màn Sân đấu luôn"): viên vé / đồng hồ chàm sẫm, thanh mốc ngày lòng tối,
//   dải đội mình ở đáy và bảng tìm trận là tấm to_toi vành tím, lực chiến vàng; bảng điểm trong tranh sân và bong bóng lời dẫn giữ nguyên.
// Menu dựng lại gọi lại hàm tương ứng: UiRefreshMenu (Heroes), TeamPickerMenu (Picker), CasinoInnMenu (Inn), CasinoRaceMenu (Race),
// ArenaFightMenu.BuildFight (Arena).
// Cờ Temp/dark_apply.flag (vá; Unity không Play, không biên dịch). Chụp xem: DarkScreensPreview (cờ Temp/dark_preview.flag).
using System;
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
    public static class DarkScreensMenu
    {
        const string HeroesPath = "Assets/04 Prefabs/Screens/Heroes.prefab";
        const string PickerPath = "Assets/04 Prefabs/Dialogs/ChonDoi.prefab";
        const string InnPath = "Assets/04 Prefabs/Dialogs/QuanTro.prefab";
        const string RacePath = "Assets/04 Prefabs/Screens/CasinoRace.prefab";
        const string ArenaPath = "Assets/04 Prefabs/Screens/ArenaFight.prefab";

        public static readonly Color PanelBg = Theme.Hex("#2e2b4f"), Cream = Theme.Hex("#f3ead6"), Muted = Theme.Hex("#aca7c9"),
            Gold = Theme.Hex("#ffd84a"), Navy = Theme.Hex("#16142a"), RimC = Theme.Hex("#6c5bb0"), Mint = Theme.Hex("#a6e57a"),
            Sky = Theme.Hex("#8fd3ff");

        static Sprite Dark => ShopPageMenu.V3Sprite("to_toi", new Vector4(44, 44, 44, 44));
        static Sprite Pill => ShopPageMenu.V3Sprite("vien", new Vector4(24, 24, 24, 24));
        static Sprite Caro => ShopPageMenu.V3Sprite("nen_trang", Vector4.zero);
        const string FramePath = "Assets/03 Art/Shop/v3/vien_o_chuoi.png"; // viền 9 mảnh 44 đã đặt sẵn (ô Chuỗi Quà), không đổi

        [MenuItem("PokiClash/Prefab/Hộp thoại và màn/Tông tối: Tướng, Chọn đội, Quán trọ, Trường đua, Sân đấu", priority = 71)]
        public static void ApplyAll()
        {
            Init();
            InPlace(HeroesPath, HeroesFix);
            InPlace(PickerPath, Picker);
            InPlace(InnPath, Inn);
            InPlace(RacePath, Race);
            InPlace(ArenaPath, Arena);
            AssetDatabase.SaveAssets();
            Debug.Log("[Tông tối] Đã vá Screens/Heroes, Dialogs/ChonDoi, Dialogs/QuanTro, Screens/CasinoRace, Screens/ArenaFight.");
        }

        /// <summary>Màn Tướng (UiRefreshMenu gọi sau khi dựng lại trang giấy).</summary>
        public static void Heroes()
        {
            Init();
            InPlace(HeroesPath, HeroesFix);
        }

        static void Init()
        {
            var ua = AssetDatabase.FindAssets("t:UiAssets");
            if (ua.Length > 0) Theme.Init(AssetDatabase.LoadAssetAtPath<UiAssets>(AssetDatabase.GUIDToAssetPath(ua[0])));
        }

        static void InPlace(string path, Action<GameObject> fix)
        {
            if (!File.Exists(path))
            {
                Debug.LogWarning("[Tông tối] Thiếu " + path);
                return;
            }
            var root = PrefabUtility.LoadPrefabContents(path);
            try
            {
                fix(root);
                PrefabUtility.SaveAsPrefabAsset(root, path);
            }
            catch (Exception e)
            {
                Debug.LogError("[Tông tối] " + path + ": " + e);
            }
            finally
            {
                PrefabUtility.UnloadPrefabContents(root);
            }
        }

        // ---------- màn Tướng ----------

        static void HeroesFix(GameObject root)
        {
            var t = root.transform;
            var wood = t.Find("Canvas/Nen/ban_go");
            var caro = Caro;
            if (wood && wood.TryGetComponent<Image>(out var wi) && caro)
            {
                Theme.SetSprite(wi, caro);
                wi.type = Image.Type.Tiled;
                wi.pixelsPerUnitMultiplier = 1;
                wi.preserveAspect = false;
                wi.color = Color.white;
                wood.gameObject.SetActive(true);
            }
            else Debug.LogWarning("[Tông tối] Screens/Heroes: không thấy Canvas/Nen/ban_go.");
            var page = t.Find("Canvas/An toan/Khung/trang");
            if (page) page.gameObject.SetActive(false);

            var team = Find(t, "doi_hinh");
            if (!team)
            {
                Debug.LogWarning("[Tông tối] Screens/Heroes: không thấy khung doi_hinh.");
                return;
            }
            var panel = team.Find("nen") ? team.Find("nen").GetComponent<Image>() : null;
            if (panel)
            {
                Plate(panel);
                Hide(panel.transform.Find("chi_khau"));
                Frame(panel, 5);
            }
            Hide(team.Find("bang_keo"));
            Title(Tmp(team, "tieu_de"));
            // viên lực chiến (cả đội, từng ô): lòng chàm sẫm, số vàng
            foreach (var pill in team.GetComponentsInChildren<Transform>(true).Where(x => x.name == "luc_chien" || x.name == "luc_chien_doi"))
            {
                if (pill.TryGetComponent<Image>(out var pi)) pi.color = Navy;
                var n = pill.Find("so");
                if (n && n.TryGetComponent<TextMeshProUGUI>(out var nt)) nt.color = Gold;
            }
            // ô đội trống: tấm mờ sáng trên nền tối, chữ phụ
            foreach (var empty in team.GetComponentsInChildren<Transform>(true).Where(x => x.name == "trong"))
            {
                if (empty.TryGetComponent<Image>(out var ei)) ei.color = new Color(1, 1, 1, 0.1f);
                foreach (var et in empty.GetComponentsInChildren<TextMeshProUGUI>(true)) et.color = Muted;
            }
            var stats = team.Find("chi_so");
            if (stats)
                foreach (var st in stats.GetComponentsInChildren<TextMeshProUGUI>(true))
                    st.color = Cream;
            if (team.TryGetComponent<TeamLineup>(out var lineup))
            {
                var so = new SerializedObject(lineup);
                var p = so.FindProperty("dark");
                if (p != null)
                {
                    p.boolValue = true;
                    so.ApplyModifiedPropertiesWithoutUndo();
                }
                else Debug.LogWarning("[Tông tối] TeamLineup chưa có trường dark (chấm vị trí, màu tên vẫn kiểu giấy).");
            }
            var none = Tmp(t, "chu_trong");
            if (none) none.color = Muted;
        }

        // ---------- hộp HopThoai ----------

        /// <summary>Hộp chọn đội (TeamPickerMenu gọi trước khi lưu).</summary>
        public static void Picker(GameObject root)
        {
            Sheet(root.transform);
            Title(Tmp(root.transform, "tieu_de"));
            var hint = Tmp(root.transform, "goi_y");
            if (hint) hint.color = Muted;
        }

        /// <summary>Quán trọ (CasinoInnMenu gọi trước khi lưu).</summary>
        public static void Inn(GameObject root)
        {
            Sheet(root.transform);
            var page = Find(root.transform, "noi_dung");
            if (!page) return;
            Title(Tmp(page, "tieu_de"));
            var sub = Tmp(page, "ba_chu");
            if (sub) sub.color = Muted;
            var clock = Tmp(page, "dong_ho");
            if (clock) clock.color = Sky;
            foreach (Transform c in page)
            {
                bool row = c.name.StartsWith("viec_"), all = c.name == "xong_ca_ngay";
                if (!row && !all) continue;
                if (c.TryGetComponent<Image>(out var card))
                {
                    // lòng thẻ phẳng (viên trắng 9 mảnh tô màu: không còn nét mực nâu của tấm giấy lộ trong vành), vành tím đè mép
                    Theme.SetSprite(card, Pill);
                    card.type = Image.Type.Sliced;
                    card.pixelsPerUnitMultiplier = 1;
                    card.color = all ? InnDialog.CardAll : InnDialog.Card;
                    Frame(card);
                }
                // thanh tiến độ: lòng tối, số kem (UiBar chỉ tô phần đầy)
                var bar = c.Find("tien_do");
                if (bar)
                {
                    if (bar.TryGetComponent<Image>(out var bi)) bi.color = Theme.Hex("#1b1834");
                    var num = bar.Find("so");
                    if (num && num.TryGetComponent<TextMeshProUGUI>(out var bt)) bt.color = Cream;
                }
                var name = c.Find("ten");
                if (name && name.TryGetComponent<TextMeshProUGUI>(out var nt)) nt.color = Cream;
                var gift = c.Find("qua");
                if (gift && gift.TryGetComponent<TextMeshProUGUI>(out var gt)) gt.color = Mint;
            }
        }

        // tờ giấy thành tấm tối; ô kẻ, chỉ khâu, băng keo chỉ tắt hình (vẫn giữ chỗ nếu đang là phần tử layout)
        static void Sheet(Transform root)
        {
            var sheet = Find(root, "to_giay");
            if (!sheet)
            {
                Debug.LogWarning("[Tông tối] " + root.name + ": không thấy to_giay.");
                return;
            }
            Plate(sheet.GetComponent<Image>());
            foreach (Transform c in sheet)
                if (c.name == "luoi" || c.name == "chi_khau" || c.name == "bang_keo")
                    Hide(c);
            // nền mờ sau hộp: tím than như popup cửa hàng (ModalService làm hiện dần rồi trả đúng màu prefab)
            var dim = root.Find("nen_toi");
            if (dim && dim.TryGetComponent<Image>(out var di)) di.color = new Color(0.04f, 0.02f, 0.09f, 0.8f);
        }

        // ---------- Trường đua ----------

        /// <summary>Quầy cược + bảng kết quả Trường đua (CasinoRaceMenu gọi trước khi lưu).</summary>
        public static void Race(GameObject root)
        {
            var lobby = Find(root.transform, "sanh");
            var booth = lobby && lobby.Find("quay") ? lobby.Find("quay").GetComponent<Image>() : null;
            if (booth)
            {
                Plate(booth);
                var rt = booth.rectTransform;
                // viền vàng mép trên như tấm điều khiển lều (CasinoTableHudMenu)
                var trimT = booth.transform.Find("vien_vang");
                var trim = trimT ? trimT.GetComponent<Image>() : HomeSceneMenu.Img(booth.transform, "vien_vang", Pill, Color.white, false, true);
                Theme.SetSprite(trim, Pill);
                trim.type = Image.Type.Sliced;
                trim.color = new Color(1f, 0.85f, 0.35f, 0.9f);
                trim.raycastTarget = false;
                HomeSceneMenu.At(trim.rectTransform, new Vector2(0.5f, 1), new Vector2(0, -6), new Vector2(rt.rect.width - 60, 10), new Vector2(0.5f, 1));
                trim.transform.SetAsFirstSibling();
                foreach (var n in new[] { "luot", "cup_tuan", "thuong" })
                {
                    var pl = booth.transform.Find(n);
                    if (pl && pl.TryGetComponent<Image>(out var pi)) pi.color = new Color(0.07f, 0.06f, 0.14f, 0.92f);
                }
            }
            else Debug.LogWarning("[Tông tối] Screens/CasinoRace: không thấy sanh/quay.");
            var res = Find(root.transform, "ket_qua");
            if (res)
                foreach (var n in new[] { "thuong", "bang" })
                {
                    var b = res.Find(n);
                    if (!b || !b.TryGetComponent<Image>(out var bi)) continue;
                    Plate(bi);
                    Frame(bi);
                    foreach (var tx in b.GetComponentsInChildren<TextMeshProUGUI>(true)) tx.color = Cream;
                }
        }

        // ---------- Sân đấu (Đảo Đấu Trường) ----------

        /// <summary>Sân đấu: viên vé, đồng hồ, thanh mốc ngày, dải đội mình ở đáy, bảng tìm trận (ArenaFightMenu.BuildFight gọi trước khi lưu).
        /// Bảng điểm nằm trong tranh sân vận động, bong bóng người dẫn trận là lời thoại: giữ nguyên.</summary>
        public static void Arena(GameObject root)
        {
            var page = Find(root.transform, "dau_truong");
            if (!page)
            {
                Debug.LogWarning("[Tông tối] Screens/ArenaFight: không thấy dau_truong.");
                return;
            }
            var pillC = new Color(0.07f, 0.06f, 0.14f, 0.92f);
            // viên vé (số vé kem) và đồng hồ mùa (lam sáng): lòng chàm sẫm
            var ticket = page.Find("ve");
            if (ticket)
            {
                if (ticket.TryGetComponent<Image>(out var ti)) ti.color = pillC;
                var tt = Tmp(ticket, "chu");
                if (tt) tt.color = Cream;
            }
            var clock = page.Find("dong_ho");
            if (clock)
            {
                if (clock.TryGetComponent<Image>(out var ci)) ci.color = pillC;
                var ct = Tmp(clock, "chu");
                if (ct) ct.color = Sky;
            }
            // thanh mốc thắng ngày: lòng tối, số kem (số dưới quà đã trắng viền mực)
            var day = page.Find("moc_ngay/thanh");
            if (day)
            {
                if (day.TryGetComponent<Image>(out var di)) di.color = Theme.Hex("#1b1834");
                var dn = day.Find("so");
                if (dn && dn.TryGetComponent<TextMeshProUGUI>(out var dt)) dt.color = Cream;
            }
            // dải đội mình: tấm to_toi vành tím, lực chiến vàng viền mực; ô mặt tướng tô theo hệ lúc chạy (giữ)
            var strip = page.Find("doi_minh");
            if (strip && strip.TryGetComponent<Image>(out var si))
            {
                Plate(si);
                Frame(si);
                var pw = strip.Find("luc_chien");
                if (pw && pw.TryGetComponent<TextMeshProUGUI>(out var pt)) Title(pt);
            }
            // bảng đang tìm trận phủ cổng: tấm to_toi vành tím (chữ đã sáng)
            var search = Find(root.transform, "tim_tran");
            if (search && search.TryGetComponent<Image>(out var sch))
            {
                Plate(sch);
                Frame(sch);
            }
        }

        // ---------- dùng chung ----------

        // tấm tối to_toi của popup cửa hàng (9 mảnh, viền 44)
        static void Plate(Image img)
        {
            if (!img) return;
            Theme.SetSprite(img, Dark);
            img.type = Image.Type.Sliced;
            img.pixelsPerUnitMultiplier = 1;
            img.preserveAspect = false;
            img.color = Color.white;
        }

        // khung vẽ tay của ô cửa hàng (Shop/v3/vien_o_chuoi: mực, dải trắng, mực; 9 mảnh viền 44) tô tím, đè mép khối: con đầu tiên của khối
        // (vẽ sau lòng khối, trước nội dung; ẩn theo khối). pixelsPerUnitMultiplier 2: vành ~12 px, dải màu ~6 px; nở ra ngoài mép inset px.
        static void Frame(Image panel, float inset = 4)
        {
            if (!panel) return;
            foreach (var o in panel.GetComponents<Outline>().Where(x => x.GetType() == typeof(Outline)).ToArray()) Object.DestroyImmediate(o);
            var sp = AssetDatabase.LoadAssetAtPath<Sprite>(FramePath);
            if (!sp)
            {
                Debug.LogWarning("[Tông tối] Thiếu " + FramePath);
                return;
            }
            var t = panel.transform.Find("vien_toi");
            var img = t ? t.GetComponent<Image>() : HomeSceneMenu.Img(panel.transform, "vien_toi", sp, RimC, false, true);
            Theme.SetSprite(img, sp);
            img.type = Image.Type.Sliced;
            img.pixelsPerUnitMultiplier = 2;
            img.color = RimC;
            img.raycastTarget = false;
            var rt = img.rectTransform;
            rt.anchorMin = Vector2.zero;
            rt.anchorMax = Vector2.one;
            rt.pivot = new Vector2(0.5f, 0.5f);
            rt.offsetMin = new Vector2(-inset, -inset);
            rt.offsetMax = new Vector2(inset, inset);
            var le = img.GetComponent<LayoutElement>();
            if (!le) le = img.gameObject.AddComponent<LayoutElement>();
            le.ignoreLayout = true;
            img.transform.SetAsFirstSibling();
        }

        static void Hide(Transform t)
        {
            if (!t) return;
            foreach (var g in t.GetComponentsInChildren<Graphic>(true)) g.enabled = false;
        }

        // tiêu đề: vàng viền mực mỏng (không chữ đen đậm làm tiêu đề)
        static void Title(TextMeshProUGUI t)
        {
            if (!t) return;
            t.color = Gold;
            var m = Theme.Outlined(t.font, 0.22f);
            if (m) t.fontSharedMaterial = m;
        }

        static TextMeshProUGUI Tmp(Transform root, string name)
        {
            var t = Find(root, name);
            return t ? t.GetComponent<TextMeshProUGUI>() : null;
        }

        static Transform Find(Transform t, string name)
        {
            if (t.name == name) return t;
            foreach (Transform c in t)
            {
                var r = Find(c, name);
                if (r) return r;
            }
            return null;
        }

        static double next;

        [InitializeOnLoadMethod]
        static void Hook() => EditorApplication.update += Poll;

        static void Poll()
        {
            if (EditorApplication.timeSinceStartup < next) return;
            next = EditorApplication.timeSinceStartup + 1;
            if (EditorApplication.isCompiling || EditorApplication.isUpdating || EditorApplication.isPlayingOrWillChangePlaymode) return;
            var flag = Path.GetFullPath(Path.Combine(Application.dataPath, "../Temp/dark_apply.flag"));
            if (!File.Exists(flag)) return;
            File.Delete(flag);
            ApplyAll();
        }
    }
}

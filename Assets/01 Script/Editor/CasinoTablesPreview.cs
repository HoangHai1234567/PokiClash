// Chụp xem trước prefab hai lều Đêm Bài / Vòng Xoay của đảo Casino KHÔNG cần Play (người dùng tự test; nhiều phiên chung Unity):
// dựng bản sao prefab Screens/<id> dưới camera tạm vẽ ra RenderTexture ở ba tỉ lệ màn (9:16, 18:9, 9:19,5), co sân khấu như
// FitStage lúc chạy, điền chữ mẫu cho nút / dải kết quả, hiện vài lá bài + chip mẫu. Lão Mực (rig chạy lúc Play) không hiện.
// Cờ Temp/casino_leu_preview.flag (Unity không Play, không biên dịch), menu "PokiClash/Thử/Đảo Casino/Lều bài + Vòng Xoay: chụp xem trước".
// Ảnh Temp/PokiShots/casino_leu_preview/<tên>_<w>x<h>.png.
using System;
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
    public static class CasinoTablesPreview
    {
        static string Dir => Path.GetFullPath(Path.Combine(Application.dataPath, "..", "Temp", "PokiShots", "casino_leu_preview"));
        static readonly Vector2Int[] Sizes = { new Vector2Int(1080, 1920), new Vector2Int(1080, 2160), new Vector2Int(1080, 2340) };

        [MenuItem("PokiClash/Thử/Đảo Casino/Lều bài + Vòng Xoay: chụp xem trước (không Play)", priority = 160)]
        public static void ShootAll()
        {
            Directory.CreateDirectory(Dir);
            foreach (var f in Directory.GetFiles(Dir, "*.png"))
                if (!Path.GetFileName(f).StartsWith("cho_")) File.Delete(f);
            var art = AssetDatabase.LoadAssetAtPath<ArtLibrary>("Assets/02 Data/ArtLibrary.asset");
            foreach (var s in Sizes)
            {
                Shoot(SceneIds.CasinoBlackjack, "bj_cho", s, (r, st) => FillBlackjack(r, st, art, false));
                Shoot(SceneIds.CasinoBlackjack, "bj_van", s, (r, st) => FillBlackjack(r, st, art, true));
                Shoot(SceneIds.CasinoRoulette, "rl", s, (r, st) => FillRoulette(r, st));
            }
            Debug.Log("[Lều xem trước] " + Dir);
        }

        // Chợ đen bản sân khấu (2026-12-04): ảnh cho_ngay_* (6 túi hàng, vali khoá + nhãn trăng), cho_dem_* (thêm vali mở 2 món),
        // cho_thu_* (ban ngày, mở tờ thu mua). Cờ Temp/casino_cho_preview.flag. Lão Quạ có xương vẽ ở tư thế đầu idle, lớp thường (viền
        // sticker chỉ có lúc Play).
        [MenuItem("PokiClash/Thử/Đảo Casino/Chợ đen: chụp xem trước (không Play)", priority = 161)]
        public static void ShootMarket()
        {
            Directory.CreateDirectory(Dir);
            foreach (var f in Directory.GetFiles(Dir, "cho_*.png")) File.Delete(f);
            var art = AssetDatabase.LoadAssetAtPath<ArtLibrary>("Assets/02 Data/ArtLibrary.asset");
            foreach (var s in Sizes)
            {
                Shoot(SceneIds.CasinoMarket, "cho_ngay", s, (r, st) => FillMarket(r, art, false, false));
                Shoot(SceneIds.CasinoMarket, "cho_dem", s, (r, st) => FillMarket(r, art, true, false));
            }
            Shoot(SceneIds.CasinoMarket, "cho_thu", Sizes[2], (r, st) => FillMarket(r, art, false, true));
            Shoot(SceneIds.CasinoMarket, "cho_tab", new Vector2Int(1536, 2048), (r, st) => FillMarket(r, art, false, false)); // máy bè
            // tờ mua (2026-12-04): chạm món hiện hình món to + nút [icon bi][giá]; ô 1 túi hàng lậu
            Shoot(SceneIds.CasinoMarket, "cho_mua", Sizes[2], (r, st) =>
            {
                FillMarket(r, art, false, false);
                var pop = Find(r, "to_mua");
                if (!pop) return;
                pop.gameObject.SetActive(true);
                var tile = pop.GetComponentInChildren<RewardTile>(true);
                try
                {
                    if (tile) tile.Item(art ? art.Icon("chest") : null, "?", "Túi hàng lậu", Rarity.Epic).Caption(Color.white, false);
                }
                catch (Exception e) { Debug.LogWarning("[Chợ đen xem trước] tờ mua: " + e.Message); }
                Label(pop, "ten", "Túi hàng lậu");
                var b = Find(pop, "nut_mua")?.GetComponent<SketchButton>();
                if (b && b.Label) b.Label.text = "360";
                foreach (var hl in pop.GetComponentsInChildren<HorizontalLayoutGroup>(true))
                    LayoutRebuilder.ForceRebuildLayoutImmediate((RectTransform)hl.transform);
            });
            // Hầm đấu: hàng chip huy hiệu (2026-12-04 "không để màu, gen 1 icon"): 10 bậc số + Nhà Vô Địch vương miện, chọn bậc 4,
            // bậc 1–2 đã thắng
            Shoot(SceneIds.CasinoUnderground, "ham_chip", Sizes[2], (r, st) => FillPitChips(r));
            Debug.Log("[Chợ đen xem trước] " + Dir);
        }

        static void FillMarket(Transform root, ArtLibrary art, bool night, bool sell)
        {
            Sprite Ic(string n) => art ? art.Icon(n) : null;
            Label(root, "loi", night ? "Vali mở rồi! Hàng này ban ngày không có đâu." : "Hàng mới về! Mảnh tướng biết trước, hơi chát thôi.");
            Label(Find(root, "dong_ho"), "gio", "04:20:20");
            // (icon, số, tên, độ hiếm, giá); ô 2 đã mua, ô 5 thiếu bi
            var items = new (string ic, string n, string name, Rarity? r, string price)[]
            {
                ("cau_moi", "×10", "Mồi câu", Rarity.Common, "120"),
                ("chest", "?", "Túi hàng lậu", Rarity.Epic, "360"),
                ("cards", "×3", "Thẻ Gai Gai", Rarity.Rare, "250"),
                ("shard", "×5", "Gai Rừng", Rarity.Epic, "330"),
                ("rock", "×3", "Đá tiềm năng", Rarity.Epic, "330"),
                ("shard", "×5", "Hỏa Điểu", Rarity.Legend, "980"),
                ("shard", "×2", "Đá tinh", Rarity.Legend, "1.2K"),
                ("rock", "×2", "Đá tiến hóa", Rarity.Legend, "1.5K"),
            };
            for (int i = 0; i < items.Length; i++)
            {
                var it = items[i];
                bool on = i < 6 || night, bought = i == 2;
                var mon = Find(root, "mon_" + i);
                var mat = Find(root, "mat_" + i);
                if (mon) mon.gameObject.SetActive(on && !bought);
                if (mat) mat.gameObject.SetActive(on);
                if (!mon || !mat) continue;
                try
                {
                    var tile = mon.GetComponentInChildren<RewardTile>(true);
                    if (tile) tile.Item(Ic(it.ic) ? Ic(it.ic) : Ic("star"), it.n, it.name, it.r);
                }
                catch (Exception e) { Debug.LogWarning("[Chợ đen xem trước] ô " + i + ": " + e.Message); }
                Label(mat, "so_luong", it.n);
                Find(mat, "so_luong")?.gameObject.SetActive(!bought && it.n != "?");
                var buy = Find(mat, "the_gia")?.GetComponent<SketchButton>();
                if (buy)
                {
                    buy.gameObject.SetActive(!bought);
                    if (buy.Label)
                    {
                        buy.Label.text = it.price;
                        buy.Label.color = i == 5 ? MarketScene.PricePoor : MarketScene.PriceInk;
                    }
                    buy.SetColor(i == 5 ? MarketScene.TagPoor : Color.white);
                }
                Find(mat, "dau_moc")?.gameObject.SetActive(bought);
            }
            Find(root, "vali_mo")?.gameObject.SetActive(night);
            Find(root, "vali_dong")?.gameObject.SetActive(!night);
            Find(root, "vali_mo_truoc")?.gameObject.SetActive(night);
            Find(root, "nhan_trang")?.gameObject.SetActive(!night);
            Label(Find(root, "nhan_trang"), "gio", "05:30:12");
            void Row(string btn, string verb, string num)
            {
                var b = Find(root, btn);
                if (!b) return;
                Label(b, "chu_dong", verb.ToUpperInvariant());
                var ic = Find(b, "icon");
                if (ic) ic.gameObject.SetActive(!string.IsNullOrEmpty(num));
                var sb = b.GetComponent<SketchButton>();
                if (sb && sb.Label) sb.Label.text = num;
            }
            Row("lam_moi", "Làm mới", "60");
            Label(Find(root, "luot"), "so", "4");
            Find(root, "cham")?.gameObject.SetActive(true);
            var pop = Find(root, "to_thu_mua");
            if (pop)
            {
                pop.gameObject.SetActive(sell);
                var ca = Find(pop, "dong_ca");
                var the = Find(pop, "dong_the");
                if (ca) { Label(ca, "chu", "Giỏ cá: 3 con"); Row2(ca, "Bán", "240"); }
                if (the) { Label(the, "chu", "Bản sao thẻ thừa: 45 (20 bản đổi 1 đá tiềm năng)"); Row2(the, "Đổi", "2"); }
                Label(pop, "ten", "Lái buôn thu mua");
            }
            void Row2(Transform line, string verb, string num)
            {
                var b = Find(line, "nut");
                if (!b) return;
                Label(b, "chu_dong", verb.ToUpperInvariant());
                var sb = b.GetComponent<SketchButton>();
                if (sb && sb.Label) sb.Label.text = num;
            }
            foreach (var hl in root.GetComponentsInChildren<HorizontalLayoutGroup>(true))
                LayoutRebuilder.ForceRebuildLayoutImmediate((RectTransform)hl.transform);
        }

        static void FillPitChips(Transform root)
        {
            for (int k = 0; k < 11; k++)
            {
                var c = Find(root, "chip_" + k) as RectTransform;
                if (!c) continue;
                c.gameObject.SetActive(true);
                bool cur = k == 3, champ = k == 10;
                var dot = Find(c, "huy_hieu")?.GetComponent<Image>();
                if (dot) dot.color = cur ? Color.white : new Color(0.72f, 0.72f, 0.74f, 1f);
                var num = Find(c, "so");
                if (num)
                {
                    num.gameObject.SetActive(!champ);
                    var t = num.GetComponent<TextMeshProUGUI>();
                    if (t) t.text = (k + 1).ToString();
                }
                Find(c, "vuong_mien")?.gameObject.SetActive(champ);
                Find(c, "da_thang")?.gameObject.SetActive(k < 2);
                float sc = cur ? UndergroundScene.ChipPick : 1f;
                c.localScale = new Vector3(sc, sc, 1);
            }
        }

        static Transform Find(Transform root, string name) =>
            root.GetComponentsInChildren<Transform>(true).FirstOrDefault(t => t.name == name);

        static void Btn(Transform root, string name, string text, bool on = true)
        {
            var b = Find(root, name)?.GetComponent<SketchButton>();
            if (!b) return;
            b.gameObject.SetActive(on);
            if (b.Label) b.Label.text = text.ToUpperInvariant();
        }

        static void Strip(Transform root, string text)
        {
            var band = Find(root, "dai_ket_qua");
            if (!band) return;
            band.gameObject.SetActive(true);
            var t = band.GetComponentInChildren<TextMeshProUGUI>(true);
            if (t) t.text = text;
        }

        static void Card(Transform stage, string name, Vector2 pos, float scale, string rank, Sprite suit, bool back)
        {
            var c = Find(stage, name) as RectTransform;
            if (!c) return;
            c.gameObject.SetActive(true);
            c.anchoredPosition = pos;
            c.localScale = new Vector3(scale, scale, 1);
            var lung = Find(c, "lung");
            if (lung) lung.gameObject.SetActive(back);
            var h = Find(c, "hang")?.GetComponent<TextMeshProUGUI>();
            if (h)
            {
                h.gameObject.SetActive(!back);
                h.text = rank;
            }
            var ch = Find(c, "chat")?.GetComponent<Image>();
            if (ch)
            {
                ch.gameObject.SetActive(!back);
                if (suit) ch.sprite = suit;
            }
        }

        static void Label(Transform root, string name, string text)
        {
            var t = Find(root, name)?.GetComponent<TextMeshProUGUI>();
            if (t) t.text = text;
        }

        // chữ mẫu HUD chung (CasinoTableHud.Render chỉ chạy lúc Play)
        static void Hud(Transform root, string bet, bool showBet)
        {
            var b = Find(root, "bo_cuoc");
            if (b)
            {
                b.gameObject.SetActive(showBet);
                var o = Find(b, "o_so");
                if (o) Label(o, "so", bet);
            }
            var chip = Find(root, "chip_hu");
            if (chip)
            {
                Label(chip, "phan_tram", "76%");
                Label(chip, "con_van", "Còn 30 ván có thưởng");
                var fill = Find(chip, "day") as RectTransform;
                if (fill) fill.anchorMax = new Vector2(0.76f, 1);
            }
        }

        static void FillBlackjack(Transform root, RectTransform stage, ArtLibrary art, bool playing)
        {
            Hud(root, "120", !playing);
            Btn(root, "chia_bai", "Chia bài", !playing);
            Btn(root, "gap_doi", "Gấp đôi\n<size=60%>+120</size>", playing);
            Btn(root, "rut", "Rút", playing);
            Btn(root, "dan", "Dằn", playing);
            Btn(root, "tach", "Tách\n<size=60%>+120</size>", playing);
            if (!playing)
            {
                Strip(root, "Thắng! +120 bi");
                return;
            }
            Sprite S(string e) => art ? art.Icon(e) : null;
            Card(stage, "la_d_0", BlackjackScene.DealerRow + new Vector2(-BlackjackScene.DealerGap * 0.5f, 0), BlackjackScene.DealerScale, "K", S("e_hoa"), false);
            Card(stage, "la_d_1", BlackjackScene.DealerRow + new Vector2(BlackjackScene.DealerGap * 0.5f, 0), BlackjackScene.DealerScale, "", null, true);
            Card(stage, "la_0_0", new Vector2(-BlackjackScene.HandGap * 0.5f, BlackjackScene.HandY), BlackjackScene.HandScale, "9", S("e_thuy"), false);
            Card(stage, "la_0_1", new Vector2(BlackjackScene.HandGap * 0.5f, BlackjackScene.HandY), BlackjackScene.HandScale, "7", S("e_moc"), false);
            var chip = Find(stage, "chong_cuoc") as RectTransform;
            if (chip)
            {
                chip.gameObject.SetActive(true);
                chip.anchoredPosition = BlackjackScene.BetSpot;
                Label(chip, "so", "120 bi");
            }
            Label(stage, "dealer_tong", "Dealer: 10 + ?");
            if (Find(stage, "dealer_tong") is RectTransform dt && dt.pivot.x > 0.9f)
                dt.anchoredPosition = new Vector2(-(BlackjackScene.DealerGap * 0.5f + BlackjackScene.CardW * BlackjackScene.DealerScale * 0.5f) - 16, BlackjackScene.DealerRow.y);
            var tot = Find(stage, "tong_0") as RectTransform;
            if (tot)
            {
                tot.anchoredPosition = new Vector2(0, BlackjackScene.HandY - 122);
                tot.GetComponent<TextMeshProUGUI>().text = "16 điểm";
            }
            // nhãn gợi ý dán trên nút Rút (như BlackjackScene.DrawHint)
            var tag = Find(root, "goi_y_nhan") as RectTransform;
            var hit = Find(root, "rut");
            if (tag && hit)
            {
                tag.SetParent(hit, false);
                tag.anchorMin = tag.anchorMax = new Vector2(0.5f, 1);
                tag.pivot = new Vector2(0.5f, 0);
                tag.anchoredPosition = new Vector2(0, -6);
                tag.gameObject.SetActive(true);
                var t = tag.GetComponentInChildren<TextMeshProUGUI>(true);
                if (t) t.text = "Gợi ý";
            }
        }

        static void FillRoulette(Transform root, RectTransform stage)
        {
            Hud(root, "15", true);
            Btn(root, "quay", "Quay\n<size=55%>45 bi</size>");
            Btn(root, "bo_chip", "Bỏ chip");
            Strip(root, "Chip 3/8 · mỗi chip 15 bi");
            foreach (var t in root.GetComponentsInChildren<Transform>(true).Where(x => x.name.StartsWith("he_")))
            {
                var l = t.GetComponentInChildren<TextMeshProUGUI>(true);
                if (l) l.text = "×4";
            }
            for (int i = 1; i <= 5; i++)
            {
                var c = Find(root, "so_" + i);
                var l = c ? c.GetComponentInChildren<TextMeshProUGUI>(true) : null;
                if (l) l.text = i + " <size=58%><color=#b8382a>×4</color></size>";
            }
            var star = Find(root, "sao_vang");
            var sl = star ? star.GetComponentInChildren<TextMeshProUGUI>(true) : null;
            if (sl) sl.text = "×24";
            // 3 chip mẫu: cửa Hệ Thuỷ, cửa Số 3, ô đơn 17 (góc trên phải ô như RouletteScene.ChipPos)
            var at = new[] { RouletteScene.CellPos(RlKind.Elem, 1), RouletteScene.CellPos(RlKind.Num, 3), RouletteScene.CellPos(RlKind.Single, 17) };
            var half = new[] { RouletteScene.HeadW * 0.5f, RouletteScene.CellW * 0.5f, RouletteScene.CellW * 0.5f };
            for (int i = 0; i < at.Length; i++)
            {
                var c = Find(stage, "chip_" + i) as RectTransform;
                if (!c) continue;
                c.gameObject.SetActive(true);
                c.anchoredPosition = at[i] + new Vector2(half[i] - 21, 8);
            }
        }

        static void Shoot(string id, string tag, Vector2Int size, Action<Transform, RectTransform> fill)
        {
            var prefab = AssetDatabase.LoadAssetAtPath<GameObject>($"Assets/04 Prefabs/Screens/{id}.prefab");
            if (!prefab)
            {
                Debug.LogWarning("[Lều xem trước] thiếu prefab " + id);
                return;
            }
            var rt = new RenderTexture(size.x, size.y, 24);
            // scene xem trước riêng: không đụng scene đang mở của các phiên khác, camera chỉ vẽ scene này
            var scene = EditorSceneManager.NewPreviewScene();
            var holder = new GameObject("_xem_leu");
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
                cam.backgroundColor = Color.magenta;   // lộ hở nền thì thấy ngay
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
                // sân khấu phủ kín như FitStage lúc chạy
                var stage = Find(go.transform, "san_khau") as RectTransform;
                if (stage && stage.parent is RectTransform p)
                {
                    // Chợ đen bản sân khấu co theo chiều cao màn (MarketScene.StageScale); lều phủ kín
                    float s = go.GetComponent<MarketScene>() ? MarketScene.StageScale(p.rect.size)
                        : Mathf.Max(p.rect.width / BlackjackScene.StageW, p.rect.height / BlackjackScene.StageH);
                    stage.localScale = new Vector3(s, s, 1);
                }
                fill(go.transform, stage);
                // rig vẽ bằng DealerRig (lão Quạ chợ đen): không Play thì Update không chạy, tự nạp + tính tư thế đầu idle, vẽ lớp thường
                foreach (var rig in go.GetComponentsInChildren<DealerRig>(true))
                    if (go.GetComponent<MarketScene>() && rig.Ready())
                    {
                        rig.State.Apply();
                        foreach (var lay in go.GetComponentsInChildren<DealerLayer>(true)) lay.SetVerticesDirty();
                    }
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
                Debug.LogError("[Lều xem trước] " + id + ": " + e);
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
            var flag = Path.GetFullPath(Path.Combine(Application.dataPath, "../Temp/casino_leu_preview.flag"));
            if (File.Exists(flag))
            {
                File.Delete(flag);
                ShootAll();
            }
            var cho = Path.GetFullPath(Path.Combine(Application.dataPath, "../Temp/casino_cho_preview.flag"));
            if (File.Exists(cho))
            {
                File.Delete(cho);
                ShootMarket();
            }
        }
    }
}

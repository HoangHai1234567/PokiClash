// Icon trong chữ (Core/Ico.cs, người dùng 2026-12-05): menu "PokiClash/Prefab/Icon trong chữ (TMP)" gói icon vẽ tay của các món (bi, EXP,
// mảnh, đá, thẻ, rương, xu / vé Đấu Trường, cúp, mồi, gỗ, quặng, bánh, trứng, vé) vào một ảnh 1024 x 512 (Kit/IconChu/chu_icon_atlas.png,
// ô 128 px, có mipmap vì hiện thu nhỏ 2–4 lần) rồi dựng TMP_SpriteAsset "IconChu" trong Kit/Resources/Sprite Assets (TMP nạp theo tên khi
// gặp <sprite="IconChu" name="...">, không đổi TMP Settings). Chạy lại được, giữ GUID của asset. Icon lấy đúng ảnh ArtLibrary.Icon trả
// (icon_<tên> vẽ tay nếu có, không thì Fallback/Icons); đá tiến hóa = đá nhuộm tím như ô thưởng (RewardTile.EvoTint), đá tinh = mảnh nhuộm
// vàng; icon nguồn mờ (mảnh) được đẩy đậm hết cỡ.
// Cỡ: TMP co icon cho cao bằng đường ascent của phông (sprite asset không đặt faceInfo); Scale chỉnh to nhỏ chung, Drop là phần chìm dưới
// đường chân chữ.
using System.Collections.Generic;
using System.IO;
using TMPro;
using UnityEditor;
using UnityEngine;
using UnityEngine.TextCore;

namespace PokiClash.EditorTools
{
    public static class IconChuMenu
    {
        public const string AtlasPath = "Assets/03 Art/Kit/IconChu/chu_icon_atlas.png";
        public const string AssetPath = "Assets/03 Art/Kit/Resources/Sprite Assets/IconChu.asset";
        const int Cell = 128, Cols = 8, Rows = 4, Pad = 6;
        const float Scale = 1.0f; // to nhỏ chung so với chữ
        const float Drop = 0.16f; // phần icon chìm dưới đường chân chữ
        const float Gap = 0.06f; // khoảng trống hai bên (theo bề ngang ô)

        // (tên trong Ico, ảnh nguồn trong 03 Art, màu nhuộm hay null)
        public static readonly (string name, string src, string tint)[] Icons =
        {
            ("bi", "Icons/icon_ball.png", null),
            ("exp", "Icons/icon_exp.png", null),
            ("manh", "Fallback/Icons/shard.png", null),
            ("da_tiem_nang", "Fallback/Icons/rock.png", null),
            ("da_tien_hoa", "Fallback/Icons/rock.png", "#9b7cff"),
            ("da_tinh", "Fallback/Icons/shard.png", "#f6b73c"),
            ("the", "Fallback/Icons/cards.png", null),
            ("ruong", "Fallback/Icons/chest.png", null),
            ("xu", "Fallback/Icons/arena_coin.png", null),
            ("ve_dau_truong", "Fallback/Icons/arena_ticket.png", null),
            ("cup", "Fallback/Icons/trophy.png", null),
            ("nha", "Fallback/Icons/house.png", null),
            ("moi", "Icons/icon_cau_moi.png", null),
            ("go", "Icons/icon_wood.png", null),
            ("quang", "Icons/icon_ore.png", null),
            ("banh", "Icons/icon_bread.png", null),
            ("trung", "Shop/v2/trung2_0.png", null),
            ("ve", "Shop/v2/goi2_ve.png", null),
        };

        [MenuItem("PokiClash/Prefab/Icon trong chữ (TMP)")]
        public static void Build()
        {
            if (Icons.Length > Cols * Rows)
            {
                Debug.LogError("[Icon chữ] Quá nhiều icon cho ảnh gói");
                return;
            }
            int w = Cols * Cell, h = Rows * Cell;
            var px = new Color32[w * h];
            for (int i = 0; i < Icons.Length; i++)
            {
                var (name, src, tint) = Icons[i];
                string path = Path.Combine(Application.dataPath, "03 Art", src);
                if (!File.Exists(path))
                {
                    Debug.LogError($"[Icon chữ] Thiếu ảnh {src} cho {name}");
                    return;
                }
                var icon = LoadTrimmed(path);
                Color? tc = null;
                if (tint != null && ColorUtility.TryParseHtmlString(tint, out var c)) tc = c;
                Blit(icon, px, w, (i % Cols) * Cell, h - (i / Cols + 1) * Cell, tc);
                Object.DestroyImmediate(icon);
            }
            var tex = new Texture2D(w, h, TextureFormat.RGBA32, false);
            tex.SetPixels32(px);
            tex.Apply();
            Directory.CreateDirectory(Path.GetDirectoryName(Full(AtlasPath)));
            File.WriteAllBytes(Full(AtlasPath), tex.EncodeToPNG());
            Object.DestroyImmediate(tex);
            AssetDatabase.ImportAsset(AtlasPath, ImportAssetOptions.ForceUpdate);
            var sheet = AssetDatabase.LoadAssetAtPath<Texture2D>(AtlasPath);
            if (!sheet)
            {
                Debug.LogError("[Icon chữ] Không nạp được ảnh gói " + AtlasPath);
                return;
            }
            BuildAsset(sheet, w, h);
            Debug.Log($"[Icon chữ] {Icons.Length} icon → {AssetPath}");
        }

        static void BuildAsset(Texture2D sheet, int w, int h)
        {
            Directory.CreateDirectory(Path.GetDirectoryName(Full(AssetPath)));
            AssetDatabase.Refresh();
            var asset = AssetDatabase.LoadAssetAtPath<TMP_SpriteAsset>(AssetPath);
            if (!asset)
            {
                asset = ScriptableObject.CreateInstance<TMP_SpriteAsset>();
                AssetDatabase.CreateAsset(asset, AssetPath);
            }
            // phiên bản mới: TMP không chạy bước nâng cấp kiểu cũ (bước đó xoá bảng sprite khi spriteInfoList trống)
            var so = new SerializedObject(asset);
            so.FindProperty("m_Version").stringValue = "1.1.0";
            so.ApplyModifiedPropertiesWithoutUndo();

            asset.hashCode = TMP_TextUtilities.GetSimpleHashCode(asset.name);
            asset.spriteSheet = sheet;
            var mat = asset.material;
            if (!mat)
            {
                mat = new Material(Shader.Find("TextMeshPro/Sprite")) { name = "IconChu Material" };
                AssetDatabase.AddObjectToAsset(mat, asset);
                asset.material = mat;
            }
            mat.SetTexture(ShaderUtilities.ID_MainTex, sheet);

            asset.spriteGlyphTable.Clear();
            asset.spriteCharacterTable.Clear();
            float gap = Cell * Gap;
            for (int i = 0; i < Icons.Length; i++)
            {
                int x = (i % Cols) * Cell, y = h - (i / Cols + 1) * Cell;
                var metrics = new GlyphMetrics(Cell, Cell, gap, Cell * (1f - Drop), Cell + 2f * gap);
                var glyph = new TMP_SpriteGlyph((uint)i, metrics, new GlyphRect(x, y, Cell, Cell), Scale, 0);
                asset.spriteGlyphTable.Add(glyph);
                asset.spriteCharacterTable.Add(new TMP_SpriteCharacter(0xFFFE, glyph) { name = Icons[i].name, scale = 1f });
            }
            asset.UpdateLookupTables();
            EditorUtility.SetDirty(mat);
            EditorUtility.SetDirty(asset);
            AssetDatabase.SaveAssets();
        }

        static string Full(string assetPath) => Path.Combine(Application.dataPath, "..", assetPath);

        // ---------- chụp thử (đang Play): hộp có đủ icon, toast, cửa hàng, máy bi, Chợ đen, Bến câu, sân đấu, khay xây Nhà ----------
        // ảnh "icon_<tên>.png" vào Temp/PokiShots/icon/; trả bản lưu như cũ
        static string ShotDir => Path.Combine(Application.dataPath, "..", "Temp", "PokiShots", "icon");

        [MenuItem("PokiClash/Thử/Giao diện/Icon trong chữ: chụp các màn (đang Play)", priority = 150)]
        static void Tour()
        {
            if (!EditorApplication.isPlaying || App.I == null)
            {
                Debug.LogWarning("[Icon chữ] Bấm Play trước");
                return;
            }
            App.I.StartCoroutine(RunTour());
        }

        static System.Collections.IEnumerator RunTour()
        {
            BootTitle.Dismiss();
            App.Modals.CloseAll();
            Directory.CreateDirectory(ShotDir);
            foreach (var f in Directory.GetFiles(ShotDir, "icon_*.png")) File.Delete(f);
            var path = App.Save.FilePath;
            byte[] backup = File.Exists(path) ? File.ReadAllBytes(path) : null;

            yield return Go(SceneIds.Hub);
            var all = new List<string>();
            foreach (var ic in Icons) all.Add("12 " + PokiClash.Core.Ico.Of(ic.name));
            App.Modals.Confirm("Icon trong chữ", string.Join("  ", all) + "\n" + PokiClash.Core.Ico.Plus(24, PokiClash.Core.Ico.Ball) + " · Vào giỏ, bán ở đây được " +
                                                 PokiClash.Core.Ico.N(2, PokiClash.Core.Ico.Ball), "OK", () => { });
            yield return new WaitForSecondsRealtime(1.1f);
            yield return Cap("hop_tat_ca");
            App.Modals.CloseAll();
            App.Toasts.Show(PokiClash.Core.Ico.Plus(24, PokiClash.Core.Ico.Ball) + " · " + PokiClash.Core.Ico.Plus(3, PokiClash.Core.Ico.Shard) + " · " +
                            PokiClash.Core.Ico.Plus(120, PokiClash.Core.Ico.Exp), App.Art.Icon("ball"));
            yield return new WaitForSecondsRealtime(0.6f);
            yield return Cap("toast");
            ShopPage.Open();
            yield return new WaitForSecondsRealtime(1.2f);
            yield return Cap("cua_hang");
            App.Modals.CloseAll();

            foreach (var (scene, shot) in new[]
                     {
                         (SceneIds.Machine, "may_bi"), (SceneIds.CasinoMarket, "cho_den"), (SceneIds.CasinoFishing, "ben_cau"),
                         (SceneIds.CasinoSlot, "may_qua"), (SceneIds.ArenaFight, "san_dau"), (SceneIds.Zone, "ban_do"),
                     })
            {
                yield return Go(scene);
                yield return new WaitForSecondsRealtime(1f);
                yield return Cap(shot);
            }
            yield return Go(SceneIds.Home);
            var home = Object.FindFirstObjectByType<HomeScene>();
            if (home)
            {
                yield return new WaitForSecondsRealtime(2f);
                var hb = typeof(HomeScene).GetField("hudBuild", System.Reflection.BindingFlags.Instance | System.Reflection.BindingFlags.NonPublic)?.GetValue(home) as HomeRingButton;
                if (hb)
                {
                    hb.Button.SimulateClick();
                    yield return new WaitForSecondsRealtime(1.1f);
                    yield return Cap("nha_xay");
                    hb.Button.SimulateClick();
                }
            }

            if (backup != null) File.WriteAllBytes(path, backup);
            else if (File.Exists(path)) File.Delete(path);
            App.Save.Load();
            App.Bars.Refresh();
            yield return Go(SceneIds.Hub);
            Debug.Log($"[Icon chữ] Xong: ảnh {Path.GetFullPath(ShotDir)}");
        }

        static System.Collections.IEnumerator Go(string scene)
        {
            App.Modals.CloseAll();
            App.Router.Go(scene, null);
            float t0 = Time.realtimeSinceStartup;
            yield return null;
            while ((App.Router.Busy || App.Router.Current != scene) && Time.realtimeSinceStartup - t0 < 30) yield return null;
            yield return new WaitForSecondsRealtime(1f);
        }

        static System.Collections.IEnumerator Cap(string name)
        {
            yield return new WaitForEndOfFrame();
            var tex = ScreenCapture.CaptureScreenshotAsTexture();
            File.WriteAllBytes(Path.Combine(ShotDir, "icon_" + name + ".png"), tex.EncodeToPNG());
            Object.Destroy(tex);
        }

        // nạp ảnh, cắt viền trong suốt; icon nguồn mờ (alpha cao nhất thấp) đẩy alpha lên hết cỡ
        static Texture2D LoadTrimmed(string path)
        {
            var src = new Texture2D(2, 2, TextureFormat.RGBA32, false);
            src.LoadImage(File.ReadAllBytes(path));
            var p = src.GetPixels32();
            int sw = src.width, sh = src.height, x0 = sw, y0 = sh, x1 = -1, y1 = -1, amax = 0;
            for (int y = 0; y < sh; y++)
                for (int x = 0; x < sw; x++)
                {
                    int a = p[y * sw + x].a;
                    if (a > amax) amax = a;
                    if (a < 8) continue;
                    if (x < x0) x0 = x;
                    if (y < y0) y0 = y;
                    if (x > x1) x1 = x;
                    if (y > y1) y1 = y;
                }
            if (x1 < 0) return src;
            float boost = amax > 0 && amax < 250 ? 255f / amax : 1f;
            int tw = x1 - x0 + 1, th = y1 - y0 + 1;
            var outPx = new Color32[tw * th];
            for (int y = 0; y < th; y++)
                for (int x = 0; x < tw; x++)
                {
                    var c = p[(y + y0) * sw + x + x0];
                    if (boost > 1f) c.a = (byte)Mathf.Min(255, Mathf.RoundToInt(c.a * boost));
                    outPx[y * tw + x] = c;
                }
            var t = new Texture2D(tw, th, TextureFormat.RGBA32, false);
            t.SetPixels32(outPx);
            t.Apply();
            Object.DestroyImmediate(src);
            return t;
        }

        // thu icon vào ô (giữ tỉ lệ, căn giữa), lấy mẫu trung bình theo vùng trên màu nhân alpha (không viền tối); nhuộm theo độ sáng
        static void Blit(Texture2D icon, Color32[] dst, int dw, int ox, int oy, Color? tint)
        {
            var sp = icon.GetPixels32();
            int sw = icon.width, sh = icon.height;
            float inner = Cell - 2 * Pad;
            float k = Mathf.Min(inner / sw, inner / sh);
            int tw = Mathf.Max(1, Mathf.RoundToInt(sw * k)), th = Mathf.Max(1, Mathf.RoundToInt(sh * k));
            int bx = ox + (Cell - tw) / 2, by = oy + (Cell - th) / 2;
            for (int y = 0; y < th; y++)
                for (int x = 0; x < tw; x++)
                {
                    float fx0 = x / k, fx1 = (x + 1) / k, fy0 = y / k, fy1 = (y + 1) / k;
                    int ix0 = Mathf.FloorToInt(fx0), ix1 = Mathf.Min(sw, Mathf.CeilToInt(fx1));
                    int iy0 = Mathf.FloorToInt(fy0), iy1 = Mathf.Min(sh, Mathf.CeilToInt(fy1));
                    float r = 0, g = 0, b = 0, a = 0, n = 0;
                    for (int yy = iy0; yy < iy1; yy++)
                        for (int xx = ix0; xx < ix1; xx++)
                        {
                            var c = sp[yy * sw + xx];
                            float al = c.a / 255f;
                            r += c.r / 255f * al;
                            g += c.g / 255f * al;
                            b += c.b / 255f * al;
                            a += al;
                            n++;
                        }
                    if (n <= 0 || a <= 0) continue;
                    var col = new Color(r / a, g / a, b / a, a / n);
                    if (tint is Color tc)
                    {
                        float lum = col.r * 0.3f + col.g * 0.59f + col.b * 0.11f;
                        float m = Mathf.Clamp01(lum * 1.25f);
                        // nét mực tối giữ tối, mặt sáng lấy màu nhuộm
                        col = new Color(tc.r * m, tc.g * m, tc.b * m, col.a);
                    }
                    dst[(by + y) * dw + bx + x] = col;
                }
        }
    }
}

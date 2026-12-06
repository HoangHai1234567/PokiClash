// Bố cục màn máy bi bản 2 (GD_Claude/23; concept 2 + cờ đuôi nheo của concept 1, người dùng chốt 2026-11-20; bố cục, số đèn đo
// theo bản đục máy bi Clash of Critters, hình là của mình: ArtGen/Pachinko/v2). Đọc ArtGen/Pachinko/v2/refs/bo_cuc_v2.json (khối,
// px khối máy: gốc trên trái, y xuống) và v2_do.json (bóng đèn vẽ sẵn trên thân máy), sửa Screens/Machine:
// - nền phòng pk_nen_phong phủ màn, giữ tỉ lệ; bản 4 "hải trình" (2026-11-28, ArtGen/Pachinko/v4): ba nền cầu tàu pk_nen_sang /
//   _chieu / _dem đổi theo giờ (MachineDayBg trên hộp den_long) và hai đèn lồng treo hai bên bảng số; phần động + 5 bí mật cầu tàu
//   (MachinePier trên ban_go/dong_nen, hải âu đậu bảng số ở khoi_may/dong_truoc);
// - than_may_ve: thân máy vòm đỏ pk_than_may_v2 theo vùng vẽ của nó; 90 lớp sáng fx2_den_vang phủ đúng bóng vẽ sẵn (vòm, hai cột,
//   gờ đế; một vòng liền) thành p.bulbs (MachineScene.UpdateBulbs bật/tắt);
// - bàn "May" thu BOARD_SCALE, mặt tĩnh may_tinh_v2 (cam ngoài vòm trong suốt: thân máy hiện ra quanh vòm trời);
// - thanh kinh nghiệm lên trên cùng, nút tỉ lệ ở đầu phải thanh; chỗ bảng số "cho_bang_so" trên đỉnh vòm (p.scoreSlot);
// - nút PUSH vòm sao pk_push_* (không chữ), nút thả liền nhỏ pk_v2_lien có chú thích dưới; viên cược "nut_cuoc" pk_v2_cuoc thay
//   cột cược (p.betCycle, bấm đổi mức); khung khay pk_v2_khay (p.trayFrame) chứa khay rương; thanh đếm bi pk_v2_dem sau chữ đếm;
//   thanh mốc quà + ô quà ở góc dưới phải.
// Chạy lại được (đặt lại theo số đo). Ảnh cắt bằng py -3 -I ArtGen/Pachinko/v2/cat_v2.py.
using System.Collections.Generic;
using System.IO;
using PokiClash.UI;
using TMPro;
using UnityEditor;
using UnityEngine;
using UnityEngine.UI;

namespace PokiClash.EditorTools
{
    public static class MachineV2Menu
    {
        const string MachinePath = "Assets/04 Prefabs/Screens/Machine.prefab";
        const string BlockPath = "Canvas/An toan/Khung/Noi dung/khoi_may";
        const string ArtDir = "Assets/03 Art/Pachinko/";
        const string FacePath = "Assets/03 Art/Baked/Machine/may_tinh_v2.png";
        static string RefDir => Path.GetFullPath(Path.Combine(Application.dataPath, "../ArtGen/Pachinko/v2/refs"));

        // thanh kinh nghiệm: phóng 1,12, mép trên 122 px trên đỉnh khối (sát dưới thanh trên của app ở màn 9:16); nút tỉ lệ ở đầu phải
        const float BarScale = 1.12f, BarX = 100, BarTop = 122, RatesX = 948, RatesY = 60, RatesD = 84;

        static readonly string[] Need =
        {
            "pk_than_may_v2", "pk_bang_so_v2", "pk_push_thuong", "pk_push_lun", "pk_push_het", "pk_push_lon", "pk_v2_cuoc",
            "pk_v2_cuoc_khoa", "pk_v2_khay", "pk_v2_dem", "pk_v2_lien", "pk_v2_lien_bat", "fx2_den_vang", "fx2_den_hong", "fx2_quang",
            "pk_so_0", "pk_so_9", "pk_sao_bang", "fx2_mui_ten",
        };

        // bản 4 "hải trình" (người dùng 2026-11-28, ArtGen/Pachinko/v4): ba nền cầu tàu theo giờ (MachineDayBg) + hai đèn lồng treo trên
        // tay đòn đồng hai bên bảng số. Thiếu ảnh thì dựng như bản casino (một nền phòng, không đèn lồng).
        // lượt 2 (2026-11-28 "gen lại back 3 phần, làm shader nước"): nền 3 lớp dải (ArtGen/Pachinko/v4/cat_lop.py, số đo refs/lop_do.json)
        static readonly string[] DayBgNames =
            { "pk_nen_troi_sang", "pk_nen_troi_chieu", "pk_nen_troi_dem", "pk_nen_bien_ngay", "pk_nen_bien_dem", "pk_nen_cau_ngay", "pk_nen_cau_dem" };
        static string LopPath => Path.GetFullPath(Path.Combine(Application.dataPath, "../ArtGen/Pachinko/v4/refs/lop_do.json"));
        const string SeaMatPath = "Assets/03 Art/Shaders/pk_nuoc_bien.mat"; // vật liệu biển cầu tàu (PokiClash/UIPierSea)

        // phía dưới tủ hải trình (người dùng 2026-11-28: "nút ấn thì lệch, 2 thanh bóng và quà thì lệch ra ngoài, căn chỉnh thì lệch"):
        // cột trái viên cược + thanh túi bi, cột phải khay rương + thanh mốc quà và ô quà. Món vẽ ArtGen/Pachinko/v4/cat_duoi.py (lòng
        // xanh than đo ở refs/duoi_do.json).
        // 2026-11-29 "chỗ gắn nút không có logic ... phần dưới của máy họ làm kiểu giả 3D": phần dưới thân máy thay bằng bàn điều khiển
        // giả 3D (ArtGen/Pachinko/tai_ve/hai_trinh/ban_dieu_khien.png, ghép vào pk_than_may_v2 bằng cat_v2.py --chi-than-may): mặt bàn
        // nhìn từ trên (y ~1320–1414 px khối) có ổ đồng giữa, mép trước lòng ổ ở SocketC; mặt trước ván xanh ngọc y 1432–1583. Nút thả
        // bi là vòm có cổ đồng (v4/cat_nut.py) đứng trong ổ: rộng PushW, mép dưới cổ (trừ 8 px đệm cuối ảnh) đặt ở SocketC; vùng bấm
        // nut_tha_bi là ô PushHitW × (PushHitTop..PushHitBot) quanh vòm và ổ, vòm là con cỡ cố định trong đó. Hai hàng món ở mặt trước.
        static string DuoiPath => Path.GetFullPath(Path.Combine(Application.dataPath, "../ArtGen/Pachinko/v4/refs/duoi_do.json"));
        static readonly Vector2 SocketC = new Vector2(540, 1397), BetC = new Vector2(225, 1476), TrayC = new Vector2(855, 1476);
        // bản 5 (người dùng 2026-12-04, ArtGen/Pachinko/v5, Editor/MachineV5Menu): bàn điều khiển mặt sâu có tấm cược + khay rương nằm phẳng
        // trên mặt bàn (pk_v5_cuoc có mặt là dấu bàn v5); mép trước lòng ổ đo lại (v5/refs/v5_do.json ban_block.socket_recess). Bảng số v5
        // (bảng tên tủ 1024 x 267) rộng ScoreV5W, đáy ở ScoreV5Bottom ngay trên đỉnh vòm (189,5) cho khỏi che phao đỉnh vòm; tay đòn đèn lồng
        // ngang giữa bảng. Hai cột đỡ pk_cot_bang (người dùng 2026-12-04: "nối bản thông báo điểm với máy pachinko đi nhìn tách rời không
        // hợp lý"): tâm dưới tâm trụ đầu bảng (PoleIn từ mép bảng), rộng PoleW, từ giữa bảng xuống PoleBottom; nằm sau thân máy nên chân
        // khuất sau vành vòm (vòm ở x 260 cao ~310), đầu khuất sau bảng. Ghép thử ArtGen/Pachinko/v5/xem_v5.py --bang.
        static readonly Vector2 SocketV5 = new Vector2(537.3f, 1393.7f);
        const float ScoreV5W = 600, ScoreV5Bottom = 168, PoleW = 34, PoleIn = 19.6f, PoleBottom = 360;
        static bool V5 => S("pk_v5_cuoc");
        static Vector2 Sock => V5 ? SocketV5 : SocketC;
        const float PushW = 215, PushHitW = 300, PushHitTop = 1245, PushHitBot = 1440, BetW = 170, TrayW = 170;
        const float CounterX0 = 92, CounterW = 220, RowY = 1551; // thanh túi bi (trái), hàng thanh dưới
        const float GiftX0 = 700, GiftW = 200, GiftH = 46, GiftDiscX = 955, GiftD = 66; // khung thanh mốc quà, ô quà (phải)

        [System.Serializable]
        sealed class DuoiItem
        {
            public float[] size, inner; // cỡ ảnh; lòng (trái, trên, phải, dưới) theo tỉ lệ ảnh
        }

        [System.Serializable]
        sealed class DuoiDo
        {
            public DuoiItem pk_v2_cuoc, pk_v2_khay, pk_v2_dem, pk_khung_qua, pk_dia_qua;
        }

        static float[] RectC(Vector2 c, float w, DuoiItem it)
        {
            float h = w * it.size[1] / it.size[0];
            return new[] { c.x - w / 2, c.y - h / 2, c.x + w / 2, c.y + h / 2 };
        }

        [System.Serializable]
        sealed class LopDo
        {
            public float horizon, deck;
            public float[] lamp, troi, bien, cau; // dải v (trên, dưới) trong ảnh nền 2:3
        }

        // lớp dải ngang con của khung nền: căng hết bề ngang, cao theo dải v (gốc trên)
        static Image Band(Transform parent, string name, Sprite s, float[] band, Material mat = null)
        {
            var img = Img(parent, name, s, false);
            img.material = mat;
            var rt = img.rectTransform;
            rt.anchorMin = new Vector2(0, 1 - band[1]);
            rt.anchorMax = new Vector2(1, 1 - band[0]);
            rt.offsetMin = rt.offsetMax = Vector2.zero;
            rt.pivot = new Vector2(0.5f, 0.5f);
            rt.localScale = Vector3.one;
            rt.localRotation = Quaternion.identity;
            return img;
        }

        static Material SeaMaterial(LopDo lop)
        {
            var sh = Shader.Find("PokiClash/UIPierSea");
            if (!sh)
            {
                Debug.LogError("[Máy bi v2] Không thấy shader PokiClash/UIPierSea (03 Art/Shaders/UIPierSea.shader)");
                return null;
            }
            var mat = AssetDatabase.LoadAssetAtPath<Material>(SeaMatPath);
            if (!mat)
            {
                mat = new Material(sh);
                AssetDatabase.CreateAsset(mat, SeaMatPath);
            }
            mat.shader = sh;
            mat.SetVector("_Band", new Vector4(lop.bien[0], lop.bien[1], lop.horizon, lop.deck));
            EditorUtility.SetDirty(mat);
            AssetDatabase.SaveAssets();
            return mat;
        }
        // đèn lồng (px khối máy), trùng ArtGen/Pachinko/v4/xem_man.py: tay đòn rộng ArmW, thanh ngang ở ArmRodY, lấn ArmIn vào sau bảng
        // số; móc ở 100/120 bề ngang tay đòn, đèn cao LanternH treo dưới móc
        const float ArmW = 92, ArmRodY = 150, ArmIn = 16, LanternH = 150;
        const string ItemPrefabPath = "Assets/04 Prefabs/Items/HinhDong.prefab"; // Image trơn cho phần động cầu tàu (MachinePier)

        [System.Serializable]
        sealed class Layout
        {
            public float board_scale;
            public float[] board, score, push, bet, auto, tray, counter, gift;
        }

        [System.Serializable]
        sealed class UnityDo
        {
            public float[] rect, bulbs; // vùng vẽ thân máy x, y, w, h; bóng x, y, r liền nhau (px khối máy)
            public float core; // lõi bóng trong ảnh sáng (phần còn lại là quầng)
        }

        [System.Serializable]
        sealed class Sao
        {
            public float[] size, anchor; // tâm ngôi sao trong ảnh (tỉ lệ, gốc trên trái)
            public float star_w; // bề ngang ngôi sao / bề ngang ảnh
        }

        [System.Serializable]
        sealed class Do
        {
            public UnityDo unity;
            public Sao sao;
        }

        [System.Serializable]
        sealed class MatV2
        {
            public float ext, bw;
            public float[] entry; // chỗ ống phóng chui vào mặt chơi (đơn vị máy)
        }

        // sao băng: ngôi sao rộng 64 đơn vị máy, nghiêng 15° cho đuôi rủ dọc ống phóng
        const float StarUnits = 64, StarTilt = -15;

        static Sprite S(string name) => AssetDatabase.LoadAssetAtPath<Sprite>(ArtDir + name + ".png");

        static void Box(RectTransform rt, float[] r) =>
            rt.Place(new Vector2(0, 1), new Vector2(r[0], -r[1]), new Vector2(r[2] - r[0], r[3] - r[1]), new Vector2(0, 1));

        static Image Img(Transform parent, string name, Sprite s, bool preserve = true)
        {
            var t = parent.Find(name);
            GameObject go;
            if (t) go = t.gameObject;
            else
            {
                go = new GameObject(name, typeof(RectTransform), typeof(CanvasRenderer), typeof(Image));
                go.transform.SetParent(parent, false);
            }
            var img = go.GetComponent<Image>();
            img.sprite = s;
            img.preserveAspect = preserve;
            img.raycastTarget = false;
            img.color = Color.white;
            img.type = Image.Type.Simple;
            return img;
        }

        static RectTransform Rect(Transform parent, string name)
        {
            var t = parent.Find(name) as RectTransform;
            if (t) return t;
            var go = new GameObject(name, typeof(RectTransform));
            go.transform.SetParent(parent, false);
            return (RectTransform)go.transform;
        }

        // đặt rt ngay trước target trong thứ tự vẽ (chạy lại menu không đảo thứ tự)
        static void PutBefore(Transform rt, Transform target)
        {
            int i = target.GetSiblingIndex();
            rt.SetSiblingIndex(rt.GetSiblingIndex() < i ? i - 1 : i);
        }

        static void SetRef(SerializedObject so, string path, Object value)
        {
            var sp = so.FindProperty(path);
            if (sp == null) Debug.LogError("[Máy bi v2] Không thấy trường " + path);
            else sp.objectReferenceValue = value;
        }

        // mặt bàn tĩnh mới nằm trong Baked/Machine (bộ nhập chỉ ép nén ở đó): tự đặt kiểu Sprite, giữ nét 2048
        static void SetupFace()
        {
            AssetDatabase.ImportAsset(FacePath, ImportAssetOptions.ForceUpdate);
            var ti = AssetImporter.GetAtPath(FacePath) as TextureImporter;
            if (!ti) return;
            if (ti.textureType == TextureImporterType.Sprite && ti.maxTextureSize == 2048) return;
            ti.textureType = TextureImporterType.Sprite;
            ti.spriteImportMode = SpriteImportMode.Single;
            ti.mipmapEnabled = false;
            ti.alphaIsTransparency = true;
            ti.wrapMode = TextureWrapMode.Clamp;
            ti.npotScale = TextureImporterNPOTScale.None;
            ti.maxTextureSize = 2048;
            ti.SaveAndReimport();
        }

        [MenuItem("PokiClash/Prefab/Máy bi/bố cục bản 2 (concept 2)", priority = 66)]
        public static void Build()
        {
            string layPath = Path.Combine(RefDir, "bo_cuc_v2.json"), doPath = Path.Combine(RefDir, "v2_do.json");
            if (!File.Exists(layPath) || !File.Exists(doPath))
            {
                Debug.LogError("[Máy bi v2] Thiếu số đo: chạy py -3 -I ArtGen/Pachinko/v2/make_parts_refs.py rồi cat_v2.py");
                return;
            }
            var lay = JsonUtility.FromJson<Layout>(File.ReadAllText(layPath));
            var doAll = JsonUtility.FromJson<Do>(File.ReadAllText(doPath));
            var dov = doAll.unity;
            AssetDatabase.Refresh();
            SetupFace();
            EditorApplication.ExecuteMenuItem("PokiClash/Dựng lại danh mục ảnh");
            var missing = new List<string>();
            foreach (var n in Need)
                if (!S(n)) missing.Add(n);
            // nền: bản hải trình cần đủ ba nền theo giờ, bản casino cần pk_nen_phong (cat_v2.py bản hải trình xoá pk_nen_phong)
            if (!System.Array.TrueForAll(DayBgNames, n => S(n)) && !S("pk_nen_phong")) missing.Add("pk_nen_phong");
            var face = AssetDatabase.LoadAssetAtPath<Sprite>(FacePath);
            if (!face) missing.Add("may_tinh_v2");
            if (missing.Count > 0)
            {
                Debug.LogError("[Máy bi v2] Chưa có ảnh: " + string.Join(", ", missing) + " (chạy cat_v2.py)");
                return;
            }

            var contents = PrefabUtility.LoadPrefabContents(MachinePath);
            try
            {
                var root = contents.transform;
                var block = root.Find(BlockPath) as RectTransform;
                var scene = contents.GetComponent<MachineScene>();
                if (!block || !scene)
                {
                    Debug.LogError("[Máy bi v2] Không thấy " + BlockPath + " hoặc MachineScene");
                    return;
                }
                var so = new SerializedObject(scene);

                // 1. khung nền ban_go phủ màn, giữ tỉ lệ 2:3 của ảnh nền. Bản hải trình: ảnh khung tắt, nền là 3 lớp dải con (dựng ở 5b);
                // bản casino: ảnh nền phòng pk_nen_phong
                var bg = root.Find("Canvas/Nen/ban_go") as RectTransform;
                bool dayBg = System.Array.TrueForAll(DayBgNames, n => S(n)) && File.Exists(LopPath);
                var lop = dayBg ? JsonUtility.FromJson<LopDo>(File.ReadAllText(LopPath)) : null;
                var duoi = dayBg && File.Exists(DuoiPath) && S("pk_khung_qua") && S("pk_dia_qua") ? JsonUtility.FromJson<DuoiDo>(File.ReadAllText(DuoiPath)) : null;
                var domeSize = Vector2.zero; // bản hải trình: cỡ vòm trong vùng bấm (zero: vòm căng theo nút như bản casino)
                float domePad = 0;
                if (duoi != null)
                {
                    var pushS = S("pk_push_thuong");
                    domeSize = new Vector2(PushW, PushW * pushS.rect.height / pushS.rect.width);
                    domePad = 8f / pushS.rect.height; // cat_nut.py chừa 8 px dưới đáy cổ
                    lay.push = new[] { Sock.x - PushHitW / 2, PushHitTop, Sock.x + PushHitW / 2, PushHitBot };
                    lay.bet = RectC(BetC, BetW, duoi.pk_v2_cuoc);
                    lay.tray = RectC(TrayC, TrayW, duoi.pk_v2_khay);
                    lay.counter = RectC(new Vector2(CounterX0 + CounterW / 2, RowY), CounterW, duoi.pk_v2_dem);
                }
                // bảng số v5: thấp, đáy ngay trên đỉnh vòm (người dùng 2026-12-04 "căn chỉnh không che mất máy")
                var boardS = S("pk_bang_so_v2");
                if (V5 && boardS)
                {
                    float bh = ScoreV5W * boardS.rect.height / boardS.rect.width;
                    lay.score = new[] { 540 - ScoreV5W / 2, ScoreV5Bottom - bh, 540 + ScoreV5W / 2, ScoreV5Bottom };
                }
                if (bg)
                {
                    var bi = bg.GetComponent<Image>();
                    var room = dayBg ? null : S("pk_nen_phong");
                    bi.sprite = room;
                    bi.color = Color.white;
                    bi.type = Image.Type.Simple;
                    bi.preserveAspect = false;
                    bi.enabled = !dayBg;
                    bg.anchorMin = bg.anchorMax = bg.pivot = new Vector2(0.5f, 0.5f);
                    bg.anchoredPosition = Vector2.zero;
                    var fit = bg.GetComponent<AspectRatioFitter>() ?? bg.gameObject.AddComponent<AspectRatioFitter>();
                    fit.aspectMode = AspectRatioFitter.AspectMode.EnvelopeParent;
                    fit.aspectRatio = room ? room.rect.width / room.rect.height : 2f / 3f;
                    var oldLayer = bg.Find("dong_nen"); // lớp động một tầng của lượt 1
                    if (oldLayer) Object.DestroyImmediate(oldLayer.gameObject);
                }

                // 2. thân máy + lớp sáng trên bóng vẽ sẵn
                var cab = block.Find("than_may_ve") as RectTransform;
                var ci = cab.GetComponent<Image>();
                ci.sprite = S("pk_than_may_v2");
                ci.color = Color.white;
                ci.preserveAspect = false;
                var r = dov.rect;
                cab.Place(new Vector2(0, 1), new Vector2(r[0], -r[1]), new Vector2(r[2], r[3]), new Vector2(0, 1));
                foreach (Transform c in cab)
                    if (c.name.StartsWith("den_") && c.name != "den_v2") c.gameObject.SetActive(false); // bóng rời bản cũ
                var lights = Rect(cab, "den_v2");
                lights.gameObject.SetActive(true);
                lights.Stretch();
                for (int i = lights.childCount - 1; i >= 0; i--) Object.DestroyImmediate(lights.GetChild(i).gameObject);
                var lit = S("fx2_den_vang");
                var bulbs = new List<Image>();
                for (int i = 0; i + 2 < dov.bulbs.Length; i += 3)
                {
                    var img = Img(lights, $"d{i / 3:000}", lit);
                    img.color = new Color(1, 1, 1, 0);
                    float d = 2 * dov.bulbs[i + 2] / dov.core;
                    img.rectTransform.Place(new Vector2(0, 1), new Vector2(dov.bulbs[i] - r[0], -(dov.bulbs[i + 1] - r[1])), Vector2.one * d, new Vector2(0.5f, 0.5f));
                    bulbs.Add(img);
                }
                var bp = so.FindProperty("p.bulbs");
                bp.arraySize = bulbs.Count;
                for (int i = 0; i < bulbs.Count; i++) bp.GetArrayElementAtIndex(i).objectReferenceValue = bulbs[i];

                // 3. bàn thu nhỏ, mặt tĩnh có góc trong suốt
                var may = block.Find("May") as RectTransform;
                may.localScale = Vector3.one * lay.board_scale;
                may.anchoredPosition = new Vector2(lay.board[0], -lay.board[1]);
                var tinh = may.Find("anh_tinh")?.GetComponent<Image>();
                if (tinh) tinh.sprite = face;
                // tấm giấy kem sau mặt bàn (KhungMong): bản cũ bị góc cam che, bản 2 góc trong suốt nên nó lộ ra quanh vòm
                var paper = may.Find("mat_may");
                if (paper) paper.gameObject.SetActive(false);
                // mặt bàn bản 3 (ghep_ban_v2.py): ảnh rộng hơn khung bàn EXT đơn vị bên phải (ống vàng ngoài của làn phóng); sao băng che
                // chỗ ống chui vào mặt chơi (như máy tham khảo), sao nhỏ lật gương ở góc trái; nằm trên cùng trong bàn (bi đi dưới sao)
                var mv = File.Exists(Path.Combine(RefDir, "mat_v2.json")) ? JsonUtility.FromJson<MatV2>(File.ReadAllText(Path.Combine(RefDir, "mat_v2.json"))) : null;
                if (tinh && mv != null)
                {
                    var tr = tinh.rectTransform;
                    tr.Stretch();
                    tr.offsetMax = new Vector2(mv.ext * MachineBoard.K, 0);
                }
                var star = S("pk_sao_bang");
                if (mv != null && star && doAll.sao != null && doAll.sao.anchor != null && doAll.sao.anchor.Length == 2)
                {
                    float w = StarUnits / doAll.sao.star_w * MachineBoard.K;
                    var size = new Vector2(w, w * star.rect.height / star.rect.width);
                    var pivot = new Vector2(doAll.sao.anchor[0], 1 - doAll.sao.anchor[1]);
                    var right = Img(may, "sao_bang", star);
                    right.rectTransform.Place(new Vector2(0, 1), new Vector2(mv.entry[0], -mv.entry[1]) * MachineBoard.K, size, pivot);
                    right.rectTransform.localEulerAngles = new Vector3(0, 0, StarTilt);
                    right.rectTransform.localScale = Vector3.one;
                    right.rectTransform.SetAsLastSibling();
                    var left = Img(may, "sao_bang_trai", star);
                    left.rectTransform.Place(new Vector2(0, 1), new Vector2(mv.bw - mv.entry[0] - 22, -(mv.entry[1] - 6)) * MachineBoard.K, size * 0.62f, pivot);
                    left.rectTransform.localEulerAngles = new Vector3(0, 0, -StarTilt);
                    left.rectTransform.localScale = new Vector3(-1, 1, 1);
                    left.rectTransform.SetAsLastSibling();
                }

                // 4. thanh kinh nghiệm trên cùng, nút tỉ lệ ở đầu phải
                var bar = block.Find("thanh_kinh_nghiem") as RectTransform;
                if (bar)
                {
                    bar.localScale = Vector3.one * BarScale;
                    bar.anchorMin = bar.anchorMax = bar.pivot = new Vector2(0, 1);
                    bar.anchoredPosition = new Vector2(BarX, BarTop);
                }
                var rates = block.Find("nut_ti_le") as RectTransform;
                if (rates) rates.Place(new Vector2(0, 1), new Vector2(RatesX, RatesY), Vector2.one * RatesD, new Vector2(0.5f, 0.5f));

                // 5. chỗ bảng số trên đỉnh vòm (bảng dựng lúc vào màn), đứng sau bàn trong thứ tự vẽ (đè lên huy hiệu vòm)
                var slot = Rect(block, "cho_bang_so");
                Box(slot, lay.score);
                PutBefore(slot, may);
                PutBefore(may, slot); // ngay sau bàn
                SetRef(so, "p.scoreSlot", slot);

                // 5a. cột đỡ bảng số bản 5 (sau thân máy); thiếu ảnh hoặc không phải bản 5 thì bỏ cột
                var pole = V5 ? S("pk_cot_bang") : null;
                foreach (int side in new[] { -1, 1 })
                {
                    string pn = side < 0 ? "cot_bang_trai" : "cot_bang_phai";
                    if (!pole)
                    {
                        var old = block.Find(pn);
                        if (old) Object.DestroyImmediate(old.gameObject);
                        continue;
                    }
                    var pi = Img(block, pn, pole, false);
                    pi.color = Color.white;
                    pi.raycastTarget = false;
                    float px = side < 0 ? lay.score[0] + PoleIn : lay.score[2] - PoleIn, py = (lay.score[1] + lay.score[3]) / 2;
                    pi.rectTransform.Place(new Vector2(0, 1), new Vector2(px, -(py + PoleBottom) / 2), new Vector2(PoleW, PoleBottom - py),
                        new Vector2(0.5f, 0.5f));
                    pi.rectTransform.localScale = new Vector3(side, 1, 1); // cột phải lật ngang cho vân đối xứng
                    PutBefore(pi.transform, cab);
                }

                // 5b. bản hải trình: hộp "den_long" (ngay trước bảng số) giữ MachineDayBg (nền theo giờ) và hai đèn lồng trên tay đòn đồng;
                // đầu trong tay đòn khuất sau bảng số. Bản casino (thiếu ảnh) thì bỏ hộp.
                var lanternBox = block.Find("den_long") as RectTransform;
                if (!dayBg)
                {
                    if (lanternBox) Object.DestroyImmediate(lanternBox.gameObject);
                }
                else
                {
                    lanternBox = Rect(block, "den_long");
                    lanternBox.gameObject.SetActive(true);
                    lanternBox.Stretch();
                    for (int i = lanternBox.childCount - 1; i >= 0; i--) Object.DestroyImmediate(lanternBox.GetChild(i).gameObject);
                    PutBefore(lanternBox, slot);
                    var day = lanternBox.GetComponent<MachineDayBg>();
                    if (!day) day = lanternBox.gameObject.AddComponent<MachineDayBg>();
                    // nền 3 lớp con của khung (thứ tự vẽ): trời ngày / chiều / đêm → lớp động trời → biển ngày / đêm (shader nước) → lớp động
                    // biển → cầu tàu ngày / đêm; bản chiều / đêm để trong suốt, MachineDayBg cho hiện dần theo giờ
                    if (bg)
                    {
                        var mat = SeaMaterial(lop);
                        var skyD = Band(bg, "troi_ngay", S("pk_nen_troi_sang"), lop.troi);
                        var skyC = Band(bg, "troi_chieu", S("pk_nen_troi_chieu"), lop.troi);
                        var skyN = Band(bg, "troi_dem", S("pk_nen_troi_dem"), lop.troi);
                        var skyFx = Rect(bg, "dong_troi");
                        var seaD = Band(bg, "bien_ngay", S("pk_nen_bien_ngay"), lop.bien, mat);
                        var seaN = Band(bg, "bien_dem", S("pk_nen_bien_dem"), lop.bien, mat);
                        var seaFx = Rect(bg, "dong_bien");
                        var pierD = Band(bg, "cau_ngay", S("pk_nen_cau_ngay"), lop.cau);
                        var pierN = Band(bg, "cau_dem", S("pk_nen_cau_dem"), lop.cau);
                        var order = new Transform[] { skyD.transform, skyC.transform, skyN.transform, skyFx, seaD.transform, seaN.transform, seaFx, pierD.transform, pierN.transform };
                        for (int i = 0; i < order.Length; i++) order[i].SetSiblingIndex(i);
                        foreach (var fx in new[] { skyFx, seaFx })
                        {
                            fx.Stretch();
                            for (int i = fx.childCount - 1; i >= 0; i--) Object.DestroyImmediate(fx.GetChild(i).gameObject);
                        }
                        foreach (var img in new[] { skyC, skyN, seaN, pierN }) img.color = new Color(1, 1, 1, 0);
                        day.skyDay = skyD;
                        day.skyDusk = skyC;
                        day.skyNight = skyN;
                        day.seaDay = seaD;
                        day.seaNight = seaN;
                        day.pierDay = pierD;
                        day.pierNight = pierN;
                    }
                    Sprite lanOff = S("pk_den_long"), lanOn = S("pk_den_long_sang"), arm = S("pk_moc_den");
                    var lamps = new List<Image>();
                    if (lanOff && lanOn && arm)
                    {
                        float armH = ArmW * arm.rect.height / arm.rect.width;
                        float rod = V5 ? (lay.score[1] + lay.score[3]) / 2 : ArmRodY; // bảng v5 thấp: tay đòn ngang giữa bảng
                        float armTop = rod - armH * 12f / 46f; // thanh ngang ở 12/46 chiều cao ảnh tay đòn
                        float lw = LanternH * lanOff.rect.width / lanOff.rect.height;
                        foreach (int side in new[] { -1, 1 })
                        {
                            float xin = side < 0 ? lay.score[0] + ArmIn : lay.score[2] - ArmIn;
                            float xout = xin + side * ArmW;
                            var a = Img(lanternBox, side < 0 ? "tay_trai" : "tay_phai", arm, false);
                            a.rectTransform.Place(new Vector2(0, 1), new Vector2((xin + xout) / 2, -(armTop + armH / 2)), new Vector2(ArmW, armH), new Vector2(0.5f, 0.5f));
                            a.rectTransform.localScale = new Vector3(side, 1, 1); // ảnh gốc: móc ở đầu phải
                            float hookX = xin + side * ArmW * 100f / 120f, hookY = armTop + armH * 30f / 46f;
                            var l = Img(lanternBox, side < 0 ? "den_trai" : "den_phai", lanOff, true);
                            l.rectTransform.Place(new Vector2(0, 1), new Vector2(hookX, -(hookY - 4)), new Vector2(lw, LanternH), new Vector2(0.5f, 1));
                            l.rectTransform.localScale = Vector3.one;
                            lamps.Add(l);
                        }
                    }
                    day.lanterns = lamps.ToArray();
                    day.lanternOff = lanOff;
                    day.lanternOn = lanOn;
                }

                // 5c. phần động + easter egg cảnh cầu tàu (MachinePier, người dùng 2026-11-28): MachinePier trên lớp động trời "dong_troi"
                // (căng theo khung nền, toạ độ tỉ lệ tranh), lớp động biển "dong_bien" và lớp "dong_truoc" ngay trên bảng số (hải âu đậu)
                // chuyển cú chạm về MachinePier
                var itemPrefab = AssetDatabase.LoadAssetAtPath<Image>(ItemPrefabPath);
                var pierLayer = bg ? bg.Find("dong_troi") as RectTransform : null;
                var pierSea = bg ? bg.Find("dong_bien") as RectTransform : null;
                var pierFront = block.Find("dong_truoc") as RectTransform;
                if (!dayBg || !bg || !itemPrefab || !pierLayer || !pierSea)
                {
                    if (pierLayer) Object.DestroyImmediate(pierLayer.gameObject);
                    if (pierSea) Object.DestroyImmediate(pierSea.gameObject);
                    if (pierFront) Object.DestroyImmediate(pierFront.gameObject);
                    if (dayBg && !itemPrefab) Debug.LogError("[Máy bi v2] Thiếu prefab " + ItemPrefabPath + ": bỏ phần động cầu tàu");
                }
                else
                {
                    var pier = pierLayer.GetComponent<MachinePier>();
                    if (!pier) pier = pierLayer.gameObject.AddComponent<MachinePier>();
                    pierFront = Rect(block, "dong_truoc");
                    pierFront.Stretch();
                    for (int i = pierFront.childCount - 1; i >= 0; i--) Object.DestroyImmediate(pierFront.GetChild(i).gameObject);
                    int si = slot.GetSiblingIndex();
                    pierFront.SetSiblingIndex(pierFront.GetSiblingIndex() < si ? si : si + 1); // ngay sau bảng số
                    var fwd = pierFront.GetComponent<MachinePierTap>();
                    if (!fwd) fwd = pierFront.gameObject.AddComponent<MachinePierTap>();
                    fwd.owner = pier;
                    var seaTap = pierSea.GetComponent<MachinePierTap>();
                    if (!seaTap) seaTap = pierSea.gameObject.AddComponent<MachinePierTap>();
                    seaTap.owner = pier;
                    var pso = new SerializedObject(pier);
                    SetRef(pso, "itemPrefab", itemPrefab);
                    SetRef(pso, "seaFx", pierSea);
                    SetRef(pso, "front", pierFront);
                    SetRef(pso, "score", slot);
                    pso.ApplyModifiedPropertiesWithoutUndo();
                }

                // 6. nút PUSH: vòm sao, không chữ; gốc co giãn ở chân vòm (nhảy, lún từ đế)
                var drop = block.Find("nut_tha_bi") as RectTransform;
                Box(drop, lay.push);
                var vom = drop.Find("vom") as RectTransform;
                if (vom)
                {
                    if (domeSize == Vector2.zero)
                    {
                        vom.Stretch();
                        vom.pivot = new Vector2(0.5f, 0.06f);
                        vom.offsetMin = vom.offsetMax = Vector2.zero;
                    }
                    else
                    {
                        // vòm neo giữa vùng bấm; gốc co giãn ở chân cổ (6 % từ đáy ảnh: lún, nhảy từ ổ); mép dưới cổ ở SocketC
                        float h = domeSize.y, cy = (lay.push[1] + lay.push[3]) / 2, cx = (lay.push[0] + lay.push[2]) / 2;
                        float bottom = Sock.y + domePad * h; // đáy ảnh (px khối, y xuống)
                        vom.anchorMin = vom.anchorMax = new Vector2(0.5f, 0.5f);
                        vom.pivot = new Vector2(0.5f, 0.06f);
                        vom.sizeDelta = domeSize;
                        vom.anchoredPosition = new Vector2(Sock.x - cx, -(bottom - 0.06f * h - cy));
                        vom.localScale = Vector3.one;
                        var ring = drop.Find("vong_giu") as RectTransform; // vòng nhịp lúc giữ: quanh vòm
                        if (ring)
                        {
                            ring.anchorMin = ring.anchorMax = ring.pivot = new Vector2(0.5f, 0.5f);
                            ring.anchoredPosition = new Vector2(Sock.x - cx, -(bottom - 0.5f * h - cy));
                            ring.sizeDelta = Vector2.one * PushW * 1.1f;
                        }
                    }
                    var vi = vom.GetComponent<Image>();
                    vi.sprite = S("pk_push_thuong");
                    vi.preserveAspect = true;
                    vi.color = Color.white;
                }
                var dl = drop.Find("nhan");
                if (dl) dl.gameObject.SetActive(false);

                // 7. nút thả liền: vòm nhỏ có mũi tên vòng, chú thích "LIỀN ×N" dưới nút
                var auto = block.Find("nut_tha_lien") as RectTransform;
                Box(auto, lay.auto);
                var av = auto.Find("vom") as RectTransform;
                if (av)
                {
                    av.Stretch();
                    var ai = av.GetComponent<Image>();
                    ai.sprite = S("pk_v2_lien");
                    ai.preserveAspect = true;
                    ai.color = Color.white;
                }
                var al = auto.Find("nhan")?.GetComponent<TextMeshProUGUI>();
                if (al)
                {
                    al.rectTransform.Place(new Vector2(0.5f, 0), new Vector2(0, 2), new Vector2(200, 40), new Vector2(0.5f, 1));
                    al.enableAutoSizing = false;
                    al.fontSize = 28;
                    al.alignment = TextAlignmentOptions.Center;
                    al.color = Theme.Hex("#fff3c4");
                }

                // 8. viên cược thay cột cược
                var col = block.Find("cot_cuoc");
                RectTransform nut = block.Find("nut_cuoc") as RectTransform;
                if (!nut && col && col.Find("cuoc_x1"))
                {
                    nut = (RectTransform)Object.Instantiate(col.Find("cuoc_x1").gameObject, block).transform;
                    nut.name = "nut_cuoc";
                }
                if (col) col.gameObject.SetActive(false);
                if (nut)
                {
                    nut.gameObject.SetActive(true);
                    nut.SetSiblingIndex(col ? col.GetSiblingIndex() + 1 : nut.GetSiblingIndex());
                    Box(nut, lay.bet);
                    nut.localScale = Vector3.one;
                    var hinh = nut.Find("hinh") as RectTransform;
                    if (hinh)
                    {
                        hinh.Stretch();
                        var hi = hinh.GetComponent<Image>();
                        hi.sprite = S("pk_v2_cuoc");
                        hi.preserveAspect = true;
                        hi.color = Color.white;
                        SetRef(so, "p.betCycleArt", hi);
                    }
                    var nl = nut.Find("nhan")?.GetComponent<TextMeshProUGUI>();
                    if (nl)
                    {
                        nl.rectTransform.Stretch(30, 12, 30, 18);
                        nl.enableAutoSizing = false;
                        nl.fontSize = duoi != null ? 44 : 54;
                        nl.alignment = TextAlignmentOptions.Center;
                        nl.color = Theme.Hex("#fff3c4"); // bản casino: viên cược tím, chữ kem
                    }
                    var cap = nut.Find("cap");
                    if (cap) cap.gameObject.SetActive(false);
                    SetRef(so, "p.betCycle", nut.GetComponent<SketchButton>());
                }

                // 9. khung khay + khay rương trong khung (chỉ một rương hiện, giữa khung)
                var khay = block.Find("khay_ruong") as RectTransform;
                var frame = Img(block, "khung_khay", S("pk_v2_khay"), false);
                Box(frame.rectTransform, lay.tray);
                if (khay)
                {
                    PutBefore(frame.rectTransform, khay);
                    Box(khay, lay.tray);
                    var empty = so.FindProperty("p.trayEmpty").objectReferenceValue as GameObject;
                    foreach (Transform c in khay)
                    {
                        var t = c.GetComponent<TextMeshProUGUI>();
                        if (t && (!empty || c.gameObject != empty)) c.gameObject.SetActive(false); // chữ "Rương chờ"
                        if (c.GetComponent<SketchButton>())
                        {
                            var cr = (RectTransform)c;
                            cr.anchorMin = cr.anchorMax = cr.pivot = new Vector2(0.5f, 0.5f);
                            cr.anchoredPosition = new Vector2(0, 6);
                            cr.localScale = Vector3.one * (duoi != null ? Mathf.Min(1.05f, (lay.tray[3] - lay.tray[1]) * 0.6f / Mathf.Max(1, cr.rect.height)) : 1.05f);
                        }
                    }
                    if (empty)
                    {
                        var er = (RectTransform)empty.transform;
                        er.Place(new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(170, 50), new Vector2(0.5f, 0.5f));
                        var et = empty.GetComponent<TextMeshProUGUI>();
                        if (et) et.color = Theme.Hex("#fff3c4");
                    }
                }
                SetRef(so, "p.trayFrame", frame.rectTransform);

                // 10. thanh đếm bi: ảnh thanh có icon bi ở đầu, chữ đếm phần còn lại
                var dem = block.Find("dem")?.GetComponent<TextMeshProUGUI>();
                var pill = Img(block, "khung_dem", S("pk_v2_dem"), false);
                Box(pill.rectTransform, lay.counter);
                if (dem)
                {
                    PutBefore(pill.rectTransform, dem.rectTransform);
                    var c = lay.counter;
                    float h = c[3] - c[1];
                    dem.rectTransform.Place(new Vector2(0, 1), new Vector2(c[0] + h * 1.25f, -c[1]), new Vector2(c[2] - c[0] - h * 1.6f, h), new Vector2(0, 1));
                    dem.enableAutoSizing = false;
                    dem.fontSize = 40;
                    dem.alignment = TextAlignmentOptions.Center;
                    dem.color = Theme.Hex("#fff3c4"); // bản casino: thanh đếm tím sẫm, chữ kem
                    if (duoi != null)
                    {
                        var c2 = lay.counter;
                        float w2 = c2[2] - c2[0], h2 = c2[3] - c2[1];
                        var inn = duoi.pk_v2_dem.inner;
                        var ipos = new Vector2(c2[0] + inn[0] * w2, -(c2[1] + inn[1] * h2));
                        var isize = new Vector2((inn[2] - inn[0]) * w2, (inn[3] - inn[1]) * h2);
                        dem.rectTransform.Place(new Vector2(0, 1), ipos, isize, new Vector2(0, 1));
                        dem.fontSize = isize.y * 0.78f;
                        var holder = block.Find("tui_bi") as RectTransform;
                        if (holder)
                        {
                            holder.Place(new Vector2(0, 1), ipos, isize, new Vector2(0, 1));
                            PutBefore(holder, dem.rectTransform);
                            PutBefore(pill.rectTransform, holder);
                        }
                    }
                }
                // chữ gợi ý "chạm hoặc giữ để thả bi" nằm trên nền tím của mặt chơi casino: chữ kem
                foreach (var t in root.GetComponentsInChildren<TextMeshProUGUI>(true))
                    if (t.text.Contains("để thả bi")) t.color = Theme.Hex("#fff3c4");

                // 11. thanh mốc quà + ô quà góc dưới phải
                var g = lay.gift;
                float gy = (g[1] + g[3]) / 2;
                var rage = block.Find("thanh_Rage") as RectTransform;
                if (rage) rage.Place(new Vector2(0, 1), new Vector2(g[0], -gy), new Vector2(g[2] - g[0] - 84, 40), new Vector2(0, 0.5f));
                var gift = block.Find("o_qua") as RectTransform;
                if (gift)
                {
                    gift.Place(new Vector2(0, 1), new Vector2(g[2] - 42, -gy), new Vector2(124, 124), new Vector2(0.5f, 0.5f));
                    gift.localScale = Vector3.one * 0.72f;
                }
                var giftFrame = block.Find("khung_qua");
                if (duoi == null)
                {
                    if (giftFrame) Object.DestroyImmediate(giftFrame.gameObject);
                }
                else
                {
                    var fr = Img(block, "khung_qua", S("pk_khung_qua"), false);
                    float fTop = RowY - GiftH / 2;
                    fr.rectTransform.Place(new Vector2(0, 1), new Vector2(GiftX0, -fTop), new Vector2(GiftW, GiftH), new Vector2(0, 1));
                    var inn = duoi.pk_khung_qua.inner;
                    var cream = Theme.Hex("#fff3c4");
                    if (rage)
                    {
                        PutBefore(fr.rectTransform, rage);
                        rage.Place(new Vector2(0, 1), new Vector2(GiftX0 + inn[0] * GiftW, -(fTop + (inn[1] + inn[3]) / 2 * GiftH)),
                            new Vector2((inn[2] - inn[0]) * GiftW, (inn[3] - inn[1]) * GiftH), new Vector2(0, 0.5f));
                        var rbg = rage.GetComponent<Image>();
                        if (rbg) rbg.color = new Color(1, 1, 1, 0); // nền kem của thanh chung: ẩn, khung đồng thay
                        foreach (var lab in rage.GetComponentsInChildren<TextMeshProUGUI>(true)) lab.color = cream;
                    }
                    if (gift)
                    {
                        gift.Place(new Vector2(0, 1), new Vector2(GiftDiscX, -RowY), new Vector2(124, 124), new Vector2(0.5f, 0.5f));
                        gift.localScale = Vector3.one * (GiftD / 124f);
                        var dia = gift.Find("dia")?.GetComponent<Image>();
                        if (dia)
                        {
                            dia.sprite = S("pk_dia_qua");
                            dia.color = Color.white;
                            dia.type = Image.Type.Simple;
                            dia.preserveAspect = true;
                            dia.rectTransform.Stretch();
                        }
                        foreach (var lab in gift.GetComponentsInChildren<TextMeshProUGUI>(true)) lab.color = cream;
                        if (rage && gift.GetSiblingIndex() < rage.GetSiblingIndex()) gift.SetSiblingIndex(rage.GetSiblingIndex());
                    }
                }

                so.ApplyModifiedPropertiesWithoutUndo();
                // tủ hải trình: hàng thanh dưới (phần tô khớp rãnh, thanh mốc quà cao bằng thanh đếm, ô quà to; 2026-11-30)
                if (duoi != null) MachineBottomRowMenu.Apply(contents);
                // bản 5: tấm cược, khay rương lên mặt bàn (rương lơ lửng, bóng elip), chữ nằm phẳng (2026-12-04)
                if (duoi != null && V5) MachineV5Menu.Apply(contents);
                // lớp tối mờ phủ nền sau máy (người dùng 2026-12-06: máy chưa tách hẳn khỏi nền)
                MachineBgDimMenu.Apply(contents);
                PrefabUtility.SaveAsPrefabAsset(contents, MachinePath);
                Debug.Log($"[Máy bi v2] Đã dựng bố cục bản 2: {bulbs.Count} bóng thân máy, bàn ×{lay.board_scale}"
                    + (dayBg ? ", bản hải trình: nền theo giờ + đèn lồng" : ""));
            }
            finally
            {
                PrefabUtility.UnloadPrefabContents(contents);
            }
        }
    }
}

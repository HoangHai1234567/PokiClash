// Ảnh banner hồ sơ ngoài ô banner sảnh / đầu màn hồ sơ (BannerView): ô cửa hàng, popup bộ banner động, popup "Banner mới!", dòng chọn banner.
// - Ready: banner đã có ảnh tĩnh PlayerBanners/<id>.png. Banner khai trong Core/Profile.cs trước khi phiên vẽ chép ảnh vào (4 banner động
//   tướng khởi đầu, 2026-12-02) thì mọi nơi bỏ qua nó cho tới khi có ảnh.
// - Attach: ảnh tĩnh phủ khung (giữ tỉ lệ, mặt nạ cắt mép), banner có rig AtomSpine (BannerDef.atomik, PlayerBanners/<id>.bytes) thì rig
//   chạy "intro" một lần rồi "loop" đè lên, ẩn ảnh tĩnh (ảnh tĩnh có cả nhân vật). Cùng cách dựng rig với BannerView.BuildRig.
using System.Collections.Generic;
using System.Linq;
using PokiClash.Core;
using PokiClash.Game;
using UnityEngine;
using UnityEngine.UI;

namespace PokiClash
{
    public static class BannerArt
    {
        static readonly Dictionary<string, AtomSpine.AtomikAsset> rigs = new Dictionary<string, AtomSpine.AtomikAsset>();

        public static Sprite Sprite(BannerDef b) => b == null ? null : PokiArt.LoadSprite("PlayerBanners/" + b.id);

        public static bool Ready(BannerDef b) => Sprite(b) != null;

        // banner động của tướng khởi đầu (bán / quà khởi đầu) đã có ảnh, theo thứ tự khai
        public static List<BannerDef> Animated() => Profile.Banners.Where(b => b.sold && Ready(b)).ToList();

        public static ShopPack Pack(BannerDef b) => b == null ? null : App.Data?.Cfg.shop.Pack(Profile.PackId(b));

        // banner cần đưa người chơi xem ở ô đại diện cửa hàng: cái chưa có đầu tiên, có hết thì cái đầu
        public static BannerDef Featured(SaveData s)
        {
            var all = Animated();
            return all.FirstOrDefault(b => !Profile.Owned(s, b)) ?? all.FirstOrDefault();
        }

        public static AtomSpine.AtomikAsset Rig(string id)
        {
            if (string.IsNullOrEmpty(id)) return null;
            if (rigs.TryGetValue(id, out var a)) return a;
            var bytes = Resources.Load<TextAsset>("PlayerBanners/" + id);
            if (bytes)
            {
                try { a = AtomSpine.AtomikFile.Load(bytes.bytes); }
                catch (System.Exception e) { Debug.LogWarning("[Banner] Không nạp được rig " + id + ": " + e.Message); }
            }
            rigs[id] = a;
            return a;
        }

        // dựng ảnh banner trong khung (con "banner" của frame, phủ kín frame, cắt mép); dựng lại thì thay cái cũ.
        // intro false: rig vào thẳng "loop" (dòng chọn banner dựng lại mỗi lần mở bảng, chạy lại đoạn mở đầu ở mọi dòng thì rối)
        public static BannerFrame Attach(RectTransform frame, BannerDef b, bool animate = true, bool intro = true)
        {
            if (!frame) return null;
            var old = frame.Find("banner");
            if (old) Object.Destroy(old.gameObject);
            var sp = Sprite(b);
            if (!sp) return null;
            var root = new GameObject("banner", typeof(RectTransform), typeof(RectMask2D), typeof(BannerFrame)).GetComponent<RectTransform>();
            root.SetParent(frame, false);
            root.anchorMin = Vector2.zero;
            root.anchorMax = Vector2.one;
            root.sizeDelta = Vector2.zero;
            root.anchoredPosition = Vector2.zero;
            var img = new GameObject("anh", typeof(RectTransform), typeof(CanvasRenderer), typeof(Image), typeof(AspectRatioFitter)).GetComponent<Image>();
            img.rectTransform.SetParent(root, false);
            img.sprite = sp;
            img.raycastTarget = false;
            var fit = img.GetComponent<AspectRatioFitter>();
            fit.aspectMode = AspectRatioFitter.AspectMode.EnvelopeParent; // phủ kín khung, thừa thì mặt nạ cắt
            fit.aspectRatio = sp.rect.width / sp.rect.height;
            var f = root.GetComponent<BannerFrame>();
            f.Bind(img, animate ? Rig(b.atomik) : null, intro);
            return f;
        }
    }

    // một ảnh banner đã dựng: rig động (nếu có) bám đúng khung ảnh.
    // AtomikGraphic tắt / bật (popup chưa hiện, tờ đóng mở) thì OnDisable xoá trạng thái, OnEnable dựng lại và chạy rig.clip: đặt clip mặc
    // định "loop" (rig banner không có "idle", để mặc định thì đứng hình ở tư thế gốc; phiên làm rig gặp ở BannerView 2026-12-02), intro xong
    // tự sang loop bằng sự kiện (hàng đợi mất khi dựng lại), và chỉ chạy intro khi rig đã hiện (CrossFade lúc đang tắt bị mất)
    public sealed class BannerFrame : MonoBehaviour
    {
        const float RigW = 1152;
        Image art;
        AtomSpine.AtomikGraphic rig;
        bool introPending;

        public bool Animated => rig && rig.asset;

        public void Bind(Image img, AtomSpine.AtomikAsset asset, bool intro = true)
        {
            art = img;
            if (!asset) return;
            var go = new GameObject("rig", typeof(RectTransform), typeof(CanvasRenderer), typeof(AtomSpine.AtomikGraphic));
            var rt = (RectTransform)go.transform;
            rt.SetParent(img.transform, false);
            rt.anchorMin = Vector2.zero;
            rt.anchorMax = Vector2.one;
            rt.sizeDelta = Vector2.zero;
            rt.anchoredPosition = Vector2.zero;
            rt.pivot = Vector2.zero; // gốc rig = góc dưới trái khung ảnh
            rig = go.GetComponent<AtomSpine.AtomikGraphic>();
            rig.raycastTarget = false;
            rig.scaleMode = AtomSpine.AtomikGraphicScale.RigPixels;
            rig.overlayClip = "";
            rig.clip = "loop";
            rig.loop = true;
            rig.playOnEnable = true;
            var g = rig;
            rig.AnimationCompleted += c =>
            {
                if (g && c == "intro" && g.CurrentClip != "loop") g.CrossFade("loop", 0.15f, true);
            };
            rig.asset = asset;
            Fit();
            img.enabled = false; // ảnh tĩnh có cả nhân vật: rig vẽ đủ cảnh nên ẩn ảnh, con (rig) vẫn hiện
            if (intro) Intro(); // không intro: rig.clip "loop" + playOnEnable tự chạy vòng lặp khi hiện
        }

        // chạy lại đoạn mở đầu (vừa mua, vừa nhận); rig đang tắt thì chờ tới khung nó hiện
        public void Intro()
        {
            if (!rig || !rig.asset) return;
            if (!rig.isActiveAndEnabled)
            {
                introPending = true;
                return;
            }
            introPending = false;
            if (rig.asset.FindClip("intro") >= 0)
            {
                rig.CrossFade("intro", 0f, false);
                rig.ClearQueue();
                rig.Queue("loop", true);
            }
            else rig.CrossFade("loop", 0f, true);
        }

        void Fit()
        {
            if (!rig || !art) return;
            float k = art.rectTransform.rect.width / RigW;
            if (k > 0 && Mathf.Abs(rig.pixelScale - k) > 1e-4f) rig.pixelScale = k;
        }

        void LateUpdate()
        {
            Fit();
            if (introPending && rig && rig.isActiveAndEnabled) Intro();
        }
    }
}

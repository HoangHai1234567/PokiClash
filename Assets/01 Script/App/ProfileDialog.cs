// Màn hồ sơ người chơi (người dùng 2026-12-02: chạm banner ở sảnh "hiện ra profile, tướng yêu thích, đảo chinh phục tới đâu, cúp,....
// thiết kế màn profile này thật ấn tượng vào"). Tờ trải kín màn (Dialogs/HoSo, menu "PokiClash/Prefab/Sảnh và đảo/Sảnh bản 4: hồ sơ người
// chơi", Editor/HubHudMenu.cs), là sân khấu chứ không phải danh sách: nền phòng chiến tích vẽ tay (Hud/ho_so_nen, ArtGen/Hud/sanh_v4),
// - đầu màn: banner đang dùng to ngang màn; dải tối riêng dưới banner (tên tách khỏi ảnh như sảnh): huy hiệu cấp, tên người chơi, khiên
//   bậc Đấu Trường, nút bút đổi tên, nút đổi banner;
// - giữa: ĐỘI HÌNH hiện tại đứng động trên bục của nền (người dùng góp ý cùng ngày: "nên để 3 tướng trong team hiện tại của player (3
//   hoặc 2 hoặc 1 tùy vào team hiện tại), lực chiến dựa trên team hiện tại"): 1 con đứng giữa, to; 2 con nhỏ hơn đứng cạnh nhau; 3 con
//   nhỏ nữa, xếp tam giác lùi sâu (đầu đội trước giữa, hai con kia sau hai bên); viên lực chiến đội dưới bục;
// - dưới: 5 ô số (cúp Đấu Trường, lực chiến đội, tướng sưu tầm, bậc huy hiệu, trận thắng) và dải 5 đảo (icon hệ, thanh tiến độ bo tròn
//   giữ dáng, số ải; đảo đã chinh phục: dấu tích xanh, thanh đầy xanh lá);
// - banner hai lớp (BannerView: nền + tướng tiền cảnh động; người dùng 2026-12-02 "làm như họ", "banner động nên lấy luôn các tướng"):
//   mở hồ sơ thì banner chạy đoạn mở đầu (tướng ra sân, nước toé) rồi lặp;
// - bảng chọn banner (giữa màn): hai mục NỀN và TIỀN CẢNH (tướng; "Không có tướng" để bỏ), banner đã mở chạm để dùng, khoá ghi điều kiện;
// - bảng đổi tên: ô nhập (tối đa Profile.NameMax ký tự), Lưu / Thôi.
// Vẽ tướng của người chơi qua HeroArt.FormOf(h) (dạng hiển thị người chơi chọn).
using System;
using System.Collections.Generic;
using System.Linq;
using PokiClash.Core;
using PokiClash.UI;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace PokiClash
{
    public sealed class ProfileDialog : Dialog
    {
        // cao tướng khi đội chỉ 1 con (đơn vị canvas). Người dùng 2026-12-02: "1 tướng thì để to, 2 tướng giảm size đi rồi để chúng đứng
        // cạnh, 3 tướng lại giảm size đi nữa để chúng đứng kiểu tam giác sâu vào trong": 2 con thu Pair, cách giữa PairX; 3 con: đầu đội
        // đứng trước giữa thu Front, hai con kia lùi sâu ra sau (cao hơn TrioBack) hai bên thu Back, cách giữa TrioX
        public const float HeroH = 430, Pair = 0.74f, PairX = 150, Front = 0.66f, Back = 0.56f, TrioX = 165, TrioBack = 92;

        [Serializable]
        public struct Stat
        {
            public TextMeshProUGUI value, label;
        }

        [Serializable]
        public struct Isle
        {
            public Image disk, icon;
            public RectTransform fill; // vạch đầy trong lòng thanh (neo trái, rộng theo phần đã qua)
            public Image fillImg;
            public TextMeshProUGUI text;
            public GameObject check; // dấu tích xanh khi đã chinh phục
        }

        [Serializable]
        public struct Slot
        {
            public RectTransform root; // gốc chân một tướng trên bục
            public HeroPortrait portrait; // chân dung tĩnh lúc chờ dựng sticker
        }

        [Serializable]
        public struct Row
        {
            public RectTransform root;
            public Image art, dim, hero; // hero: ảnh thẻ tướng của dòng tiền cảnh
            public TextMeshProUGUI name, need;
            public GameObject lockIcon, check;
            public ClickCatcher click;
        }

        [Serializable]
        public struct Parts
        {
            public Slot[] slots; // 3 chỗ đứng: giữa, trái, phải
            public TextMeshProUGUI teamPower; // viên lực chiến đội dưới bục
            public Image bannerArt;
            public TextMeshProUGUI name, level;
            public Image rank; // khiên bậc Đấu Trường cạnh tên
            public BannerView bannerView; // banner hai lớp ở đầu màn
            public TextMeshProUGUI sectionTpl; // dòng tiêu đề mục mẫu trong bảng chọn banner (ẩn)
            public SketchButton rename, bannerBtn, bannerTap; // bannerTap: chạm cả banner to cũng mở bảng chọn banner
            public Stat cups, power, heroes, badges, wins;
            public TextMeshProUGUI islesTitle;
            public Isle[] isles; // theo ElementWheelDialog.Order
            public GameObject bannerPanel;
            public TextMeshProUGUI bannerTitle;
            public SketchButton bannerClose;
            public RectTransform bannerList;
            public Row rowTpl;
            public GameObject renamePanel;
            public TextMeshProUGUI renameTitle;
            public TMP_InputField input;
            public SketchButton renameOk, renameCancel;
            public SketchButton close; // nút X góc phải trong vùng an toàn
        }

        [SerializeField] Parts p;

        // Dùng khi dựng prefab (Editor).
        public void Setup(Parts parts) => p = parts;

        public override bool QuickOpen => true;

        static readonly Color Conquered = Theme.Hex("#5fc23a");

        static SaveData S => App.Save.Data;
        static GameData D => App.Data;
        static Sprite Icon(string n) => App.Art ? App.Art.Icon(n) : null;

        // tên hiện của người chơi: tên đã đặt, không thì "Nhà thám hiểm"
        public static string DisplayName(SaveData s)
        {
            var n = s?.profile?.name;
            return string.IsNullOrWhiteSpace(n) ? Loc.T("Nhà thám hiểm") : n;
        }

        public static bool Ready
        {
            get
            {
                var kit = Theme.Prefabs;
                if (!kit || App.Modals == null) return false;
                foreach (var d in kit.dialogs)
                    if (d is ProfileDialog)
                        return true;
                return false;
            }
        }

        public static void Open()
        {
            if (!Ready || S == null) return;
            App.Modals.Open<ProfileDialog>().Show();
        }

        readonly List<Row> rows = new List<Row>();
        readonly AolaSticker[] stickers = new AolaSticker[3];
        readonly string[] ids = new string[3], waitForm = new string[3];
        int bindFrame;
        float t;

        public void Show()
        {
            if (p.close)
            {
                p.close.SetText("X");
                p.close.SetOnClick(Close);
            }
            p.rename.SetOnClick(OpenRename);
            p.bannerBtn.SetOnClick(OpenBanners);
            if (p.bannerTap) p.bannerTap.SetOnClick(OpenBanners);
            p.bannerClose.SetText("X");
            p.renameOk.SetText(Loc.T("Lưu"));
            p.renameCancel.SetText(Loc.T("Thôi"));
            p.bannerClose.SetOnClick(() => p.bannerPanel.SetActive(false));
            p.renameOk.SetOnClick(SaveName);
            p.renameCancel.SetOnClick(() => p.renamePanel.SetActive(false));
            p.bannerPanel.SetActive(false);
            p.renamePanel.SetActive(false);
            if (p.rowTpl.root) p.rowTpl.root.gameObject.SetActive(false);
            if (p.input)
            {
                p.input.characterLimit = Profile.NameMax;
                p.input.onSubmit.RemoveAllListeners();
                p.input.onSubmit.AddListener(_ => SaveName());
            }
            Paint();
            if (p.bannerView) p.bannerView.Show(S, true); // mở hồ sơ: banner chạy đoạn mở đầu
            Team();
        }

        // ---------- vẽ ----------

        void Paint()
        {
            var s = S;
            var d = D;
            if (p.bannerView) p.bannerView.Show(s, false);
            else
            {
                var sp = PokiClash.Game.PokiArt.LoadSprite("PlayerBanners/" + Profile.Current(s).id);
                if (sp) p.bannerArt.sprite = sp;
            }
            p.name.text = DisplayName(s);
            if (p.rank)
            {
                var r = TopBars.ArenaRankIcon(s);
                if (r) p.rank.sprite = r;
            }
            p.level.text = s.level.ToString();
            // ô số
            var arena = s.arena;
            SetStat(p.cups, arena != null ? NumFmt.Short(arena.pts) : "0", arena != null && arena.best > arena.pts
                ? Loc.F("Cúp · cao nhất {0}", NumFmt.Short(arena.best)) : Loc.T("Cúp"));
            SetStat(p.power, NumFmt.Short(Arena.MyPower(s, d)), Loc.T("Lực chiến đội"));
            int owned = d.Heroes.Count(h => s.Hero(h.id)?.owned == true);
            SetStat(p.heroes, owned + "/" + d.Heroes.Count, Loc.T("Tướng"));
            SetStat(p.badges, Profile.BadgeTiers(s) + "/" + (Badges.MaxTier(d.Cfg) * 5), Loc.T("Huy hiệu"));
            SetStat(p.wins, NumFmt.Short(s.stats.wins), Loc.T("Trận thắng"));
            // đảo
            if (p.islesTitle) p.islesTitle.text = Loc.F("Chinh phục {0}/5 đảo", Profile.Conquered(s));
            var order = ElementWheelDialog.Order;
            for (int i = 0; i < p.isles.Length && i < order.Length; i++)
            {
                var e = order[i];
                var isle = p.isles[i];
                int size = Islands.Size(e), done = Mathf.Min(size, s.zones[(int)e]);
                bool conquered = done >= size;
                float k = size > 0 ? (float)done / size : 0;
                if (isle.disk) isle.disk.color = Color.Lerp(Theme.Of(e), Color.white, 0.35f);
                if (isle.icon) isle.icon.sprite = Icon(ElementWheelDialog.IconOf(e));
                if (isle.fill)
                {
                    // vạch bo tròn giữ dáng: đổi bề rộng (tối thiểu một chấm tròn bằng bề cao), không kéo giãn hình
                    var lo = (RectTransform)isle.fill.parent;
                    float w = lo.rect.width, h = lo.rect.height;
                    isle.fill.gameObject.SetActive(k > 0.001f);
                    isle.fill.sizeDelta = new Vector2(Mathf.Max(h, w * k), isle.fill.sizeDelta.y);
                }
                if (isle.fillImg) isle.fillImg.color = conquered ? Conquered : Theme.Of(e);
                if (isle.text)
                {
                    isle.text.text = done + "/" + size;
                    isle.text.color = conquered ? Theme.Hex("#c8f5a8") : Color.white;
                }
                if (isle.check) isle.check.SetActive(conquered);
            }
        }

        static void SetStat(Stat st, string value, string label)
        {
            if (st.value) st.value.text = value;
            if (st.label) st.label.text = label;
        }

        // ---------- đội hình trên bục ----------

        void Team()
        {
            var s = S;
            var d = D;
            var team = s.team.Where(h => s.Hero(h)?.owned == true && d.Hero(h) != null).Take(Mathf.Min(3, Progress.TeamSlots(s))).ToList();
            if (team.Count == 0)
            {
                var fav = Profile.Fav(s, d);
                if (fav != null) team.Add(fav);
            }
            if (p.teamPower) p.teamPower.text = NumFmt.Short(Arena.MyPower(s, d));
            int n = team.Count;
            // chỗ đứng theo số con: 1 con giữa; 2 con hai bên gần giữa; 3 con: đầu đội giữa, hai con kia lùi sau hai bên
            for (int i = 0; i < p.slots.Length && i < 3; i++)
            {
                var slot = p.slots[i];
                ids[i] = i < n ? team[i] : null;
                stickers[i]?.Destroy();
                stickers[i] = null;
                waitForm[i] = null;
                slot.root.gameObject.SetActive(ids[i] != null);
                if (ids[i] == null) continue;
                float x, back, sc;
                if (n == 1) (x, back, sc) = (0, 0, 1);
                else if (n == 2) (x, back, sc) = (i == 0 ? -PairX : PairX, 0, Pair);
                else (x, back, sc) = (i == 0 ? 0 : i == 1 ? -TrioX : TrioX, i == 0 ? 0 : TrioBack, i == 0 ? Front : Back);
                slot.root.anchoredPosition = new Vector2(x, back);
                slot.root.localScale = new Vector3(sc, sc, 1);
                var h = d.Hero(ids[i]);
                // chân dung tĩnh trước; LateUpdate dựng sticker động khi animation đã đọc xong (như khung đội màn Tướng)
                slot.portrait.gameObject.SetActive(true);
                slot.portrait.Bind(h, HeroH / 0.62f);
                string form = HeroArt.FormOf(h).aola;
                if (Game.AolaActor.Find(form, out _, out _))
                {
                    waitForm[i] = form;
                    Game.AolaActor.Ready(form);
                }
            }
            // con ở sau (hai bên) vẽ trước, con giữa vẽ sau cùng
            if (n == 3)
            {
                p.slots[1].root.SetAsFirstSibling();
                p.slots[2].root.SetAsFirstSibling();
                p.slots[0].root.SetAsLastSibling();
            }
            bindFrame = Time.frameCount;
        }

        void Update()
        {
            t += Mathf.Min(0.05f, Time.unscaledDeltaTime);
            for (int i = 0; i < stickers.Length; i++) stickers[i]?.Show(HeroViewer.Idle, t + i * 0.37f, true, 1, false, 0);
        }

        // dựng sticker đang chờ: mỗi khung một con, con giữa trước
        void LateUpdate()
        {
            if (Time.frameCount <= bindFrame || !AolaSticker.CanBuildNow) return;
            for (int i = 0; i < waitForm.Length; i++)
            {
                if (waitForm[i] == null) continue;
                if (!Game.AolaActor.Ready(waitForm[i])) continue;
                var h = ids[i] != null ? D.Hero(ids[i]) : null;
                if (h != null)
                {
                    stickers[i] = AolaSticker.TryCreate(p.slots[i].root, h, waitForm[i], HeroH, false);
                    if (stickers[i] != null) p.slots[i].portrait.gameObject.SetActive(false);
                }
                waitForm[i] = null;
                return;
            }
        }

        void OnDestroy()
        {
            foreach (var st in stickers) st?.Destroy();
        }

        // ---------- banner ----------

        void OpenBanners()
        {
            var shown = Profile.Banners.Where(BannerArt.Ready).ToList(); // banner đã có ảnh (khai trước khi có ảnh thì chưa hiện)
            if (p.bannerTitle) p.bannerTitle.text = Loc.F("Banner {0}/{1}", shown.Count(b => Profile.Owned(S, b)), shown.Count);
            PaintRows();
            p.bannerPanel.SetActive(true);
            UiMotion.Of(p.bannerPanel.transform as RectTransform).Punch(0.4f);
        }

        readonly List<GameObject> built = new List<GameObject>();

        // hai mục: NỀN (mọi banner nền) và TIỀN CẢNH ("Không có tướng" + tướng); dựng lại mỗi lần mở (ít dòng)
        void PaintRows()
        {
            var s = S;
            var tpl = p.rowTpl;
            if (!tpl.root) return;
            foreach (var g in built) if (g) Destroy(g);
            built.Clear();
            rows.Clear();
            var bgNow = Profile.Current(s);
            var fgNow = Profile.CurrentFg(s);
            var bgSprite = PokiClash.Game.PokiArt.LoadSprite("PlayerBanners/" + bgNow.id);
            Section(Loc.T("Nền"));
            foreach (var b in Profile.Layer(BannerLayer.Bg))
            {
                var art = BannerArt.Sprite(b);
                if (!art) continue;
                bool own = Profile.Owned(s, b);
                // chưa có: quà khởi đầu (chưa chọn tướng), mốc quà Máy Bi, bán ở cửa hàng (chạm mở bộ banner động), qua ải đảo
                string need = own ? (b == bgNow ? Loc.T("Đang dùng") : "")
                    : b.gift != null && s.starter == null ? Loc.F("Quà khởi đầu của {0}", D.Hero(b.gift) != null ? Loc.T(D.Hero(b.gift).name) : b.gift)
                    : b.machine > 0 ? Loc.F("Mốc quà Máy Bi thứ {0} ({1}/{0})", b.machine, Mathf.Min(b.machine, s.giftTier))
                    : b.sold ? Loc.T("Mua ở Cửa hàng")
                    : b.elem != null ? Loc.F("Qua {0} ải đảo {1} ({2}/{0})", b.need, Elements.Name(b.elem.Value), Mathf.Min(b.need, s.zones[(int)b.elem.Value]))
                    : Loc.T("Sắp có");
                AddRow(b, art, null, Loc.T(b.name), need, own, b == bgNow);
            }
            // mục tiền cảnh chỉ khi có banner tiền cảnh (banner động như "Tí Tách lướt sóng" là một khung riêng, không phối)
            if (!Profile.Layer(BannerLayer.Fg).Any()) return;
            Section(Loc.T("Tiền cảnh"));
            AddRow(null, bgSprite, null, Loc.T("Không có tướng"), fgNow == null ? Loc.T("Đang dùng") : "", true, fgNow == null);
            foreach (var b in Profile.Layer(BannerLayer.Fg))
            {
                var h = D.Hero(b.hero);
                if (h == null) continue;
                bool own = Profile.Owned(s, b);
                // tiền cảnh vẽ riêng: ảnh tiền cảnh phủ cả dòng trên nền đang dùng; tiền cảnh rig: ảnh thẻ tướng bên trái
                var fgArtSp = !string.IsNullOrEmpty(b.art) ? PokiClash.Game.PokiArt.LoadSprite("PlayerBanners/" + b.art) : null;
                AddRow(b, bgSprite, fgArtSp ? fgArtSp : HeroArt.Card(h), Loc.T(b.name), own ? (b == fgNow ? Loc.T("Đang dùng") : "") : Loc.F("Có tướng {0} để mở", h.name),
                    own, b == fgNow, fgArtSp);
            }
        }

        void Section(string text)
        {
            if (!p.sectionTpl) return;
            var go = Instantiate(p.sectionTpl.gameObject, p.bannerList);
            go.SetActive(true);
            go.GetComponent<TextMeshProUGUI>().text = text;
            built.Add(go);
        }

        void AddRow(BannerDef b, Sprite art, Sprite heroArt, string name, string need, bool own, bool current, bool fullHero = false)
        {
            var go = Instantiate(p.rowTpl.root.gameObject, p.bannerList);
            go.SetActive(true);
            built.Add(go);
            var row = Clone(p.rowTpl, go.transform);
            rows.Add(row);
            if (art)
            {
                row.art.sprite = art;
                var fit = row.art.GetComponent<AspectRatioFitter>();
                if (fit) fit.aspectRatio = art.rect.width / art.rect.height;
            }
            // banner động (rig AtomSpine) chạy động ngay trong dòng như ở sảnh (người dùng 2026-12-03 "các banner động cũng nên để động ở
            // đây"): rig dựng trong mặt nạ xiên, ngay trên ảnh tĩnh (dưới lớp tối, dải tên, ổ khoá), vào thẳng vòng lặp; dòng tiền cảnh
            // (heroArt) giữ ảnh nền tĩnh
            if (b != null && heroArt == null && !string.IsNullOrEmpty(b.atomik) && row.art && row.art.transform.parent is RectTransform mask)
            {
                var f = BannerArt.Attach(mask, b, true, false);
                if (f && f.Animated)
                {
                    f.transform.SetSiblingIndex(row.art.transform.GetSiblingIndex() + 1);
                    row.art.enabled = false;
                }
                else if (f) Destroy(f.gameObject);
            }
            if (row.hero)
            {
                row.hero.gameObject.SetActive(heroArt);
                if (heroArt) row.hero.sprite = heroArt;
                if (fullHero) // tiền cảnh vẽ: cùng khung với ảnh nền
                {
                    var hr = row.hero.rectTransform;
                    hr.anchorMin = Vector2.zero;
                    hr.anchorMax = Vector2.one;
                    hr.sizeDelta = Vector2.zero;
                    hr.anchoredPosition = Vector2.zero;
                    row.hero.preserveAspect = false;
                }
            }
            row.name.text = name;
            row.need.text = need;
            if (row.dim) row.dim.gameObject.SetActive(!own);
            if (row.lockIcon) row.lockIcon.SetActive(!own);
            if (row.check) row.check.SetActive(current);
            var def = b;
            bool ok = own;
            row.click.OnClick = () => PickBanner(def, ok, row.root);
        }

        // bản sao của dòng mẫu: tìm lại các phần theo đường dẫn tương đối như trong dòng mẫu
        static Row Clone(Row tpl, Transform root)
        {
            T Same<T>(Component c) where T : Component
            {
                if (!c) return null;
                var path = Path(tpl.root, c.transform);
                var tr = path == null ? null : path.Length == 0 ? root : root.Find(path);
                return tr ? tr.GetComponent<T>() : null;
            }
            GameObject SameGo(GameObject g) => g ? Same<Transform>(g.transform)?.gameObject : null;
            return new Row
            {
                root = (RectTransform)root, art = Same<Image>(tpl.art), dim = Same<Image>(tpl.dim), hero = Same<Image>(tpl.hero), name = Same<TextMeshProUGUI>(tpl.name),
                need = Same<TextMeshProUGUI>(tpl.need), lockIcon = SameGo(tpl.lockIcon), check = SameGo(tpl.check), click = Same<ClickCatcher>(tpl.click),
            };
        }

        static string Path(Transform root, Transform t)
        {
            if (t == root) return "";
            var parts = new List<string>();
            for (var x = t; x && x != root; x = x.parent) parts.Insert(0, x.name);
            return string.Join("/", parts);
        }

        // b null: bỏ tướng tiền cảnh
        void PickBanner(BannerDef b, bool own, RectTransform row)
        {
            var s = S;
            if (!own && b != null && b.sold && BannerArt.Pack(b) != null)
            {
                // banner bán: mở bộ banner động của cửa hàng (mua xong thì dựng lại bảng)
                App.Audio.Play("click");
                ShopSheet.OpenBanners(() =>
                {
                    if (!this) return;
                    PaintRows();
                    Paint();
                    if (p.bannerView) p.bannerView.Show(S, false);
                });
                return;
            }
            if (!own)
            {
                App.Audio.Play("error");
                UiMotion.Of(row).Shake();
                if (b != null && b.machine > 0)
                    App.Toasts.Show(Loc.F("Thả bi ở Máy Bi: banner này là quà ở mốc quà thứ {0}.", b.machine), App.Art.Icon("ball"));
                return;
            }
            App.Audio.Play("click");
            Profile.SetBanner(s, b?.id);
            App.Save.Save();
            UiMotion.Of(row).Punch(0.4f);
            PaintRows();
            Paint();
            if (p.bannerView) p.bannerView.Show(s, true); // vừa đổi: chạy đoạn mở đầu
            App.Bars?.Refresh();
        }

        // ---------- đổi tên ----------

        void OpenRename()
        {
            if (p.renameTitle) p.renameTitle.text = Loc.T("Đổi tên");
            if (p.input)
            {
                p.input.text = S.profile?.name ?? "";
                if (p.input.placeholder is TextMeshProUGUI ph) ph.text = Loc.T("Nhà thám hiểm");
            }
            p.renamePanel.SetActive(true);
            UiMotion.Of(p.renamePanel.transform as RectTransform).Punch(0.4f);
            if (p.input) p.input.ActivateInputField();
        }

        void SaveName()
        {
            if (!p.renamePanel.activeSelf) return;
            Profile.SetName(S, p.input ? p.input.text : null);
            App.Save.Save();
            p.renamePanel.SetActive(false);
            Paint();
            App.Bars?.Refresh();
        }
    }
}

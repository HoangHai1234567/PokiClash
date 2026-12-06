// Sổ tay: cài đặt (âm thanh, rung máy, gợi ý trong trận, bỏ qua đi tàu) có hiệu lực ngay, mục "Gói hỗ trợ"
// (Thẻ Phiêu Lưu, Bỏ quảng cáo: trạng thái, hạn còn lại) và xoá dữ liệu có xác nhận.
// Bản dev (Editor, Development Build) có thêm Bảng thử, Chỉnh số, Máy tự chơi (App/Dev/NotebookDev.cs). Tờ giấy cuộn dọc.
// Control sakuga (2026-11-28, học repo sakuga-vfx; UI/Kit/Sakuga): công tắc thay nút Bật/Tắt, thanh trượt âm lượng nhạc / tiếng,
// chọn ngôn ngữ một trong hai; hiệu ứng vẽ trên lớp Kit/SakugaLop của màn. Prefab chưa có control sakuga thì dùng nút cũ.
// Prefab màn hình Assets/04 Prefabs/Screens/Notebook; thẻ gói là prefab Items/GoiHoTro (PackCard), sinh theo cấu hình.
using System;
using System.Collections.Generic;
using PokiClash.Core;
using PokiClash.Game;
using PokiClash.UI;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace PokiClash
{
    public sealed class NotebookScene : SceneRoot
    {
        public override string Title => Loc.T("Sổ tay");
        // mở từ nút bánh răng của thanh sảnh chung (args = tên màn đang đứng): ở Nhà / đảo Casino thì quay lại đó; còn lại về sảnh
        public override string BackTo => from == SceneIds.Home || from == SceneIds.Casino ? from : SceneIds.Hub;
        string from;

        [Serializable]
        public struct Parts
        {
            public ScrollRect scroll;
            public SketchButton sound, hints;
            public SketchButton haptics; // dòng "Rung" (thêm bằng menu PokiClash/Prefab/Hộp thoại và màn/Sổ tay: thêm dòng Rung)
            public SketchButton lowFlash; // dòng "Giảm nhấp nháy" (menu PokiClash/Prefab/Hộp thoại và màn/Sổ tay: thêm dòng Giảm nhấp nháy)
            public SketchButton language; // dòng "Ngôn ngữ" (menu PokiClash/Prefab/Hộp thoại và màn/Sổ tay: thêm dòng Ngôn ngữ), 2026-11-21
            public SketchButton howTo; // dòng "Cách chơi" (menu PokiClash/Prefab/Hộp thoại và màn/Hướng dẫn: hộp Cách chơi, dòng Sổ tay), 2026-11-22
            public SketchButton story; // dòng "Cốt truyện mở đầu" (menu PokiClash/Prefab/Hộp thoại và màn/Sổ tay: thêm dòng Cốt truyện), 2026-11-23
            public GameObject packs; // mục "Gói hỗ trợ" (ẩn khi chưa có cửa hàng và chưa có gói)
            public Transform packNote; // dòng "Không bán bi..." trong mục gói: thẻ gói chèn ngay trước
            public GameObject packDevNote; // "Bản thử: cửa hàng giả lập..." (chỉ bản dev)
            public SketchButton reset;
            // control sakuga (menu "PokiClash/Prefab/Giao diện chung/Sakuga: ... + Sổ tay"): có thì thay nút Bật/Tắt cũ (nút cũ ẩn)
            public SakugaToggle soundT, hintsT, hapticsT, flashT;
            // dòng "Bỏ qua đi tàu" (menu PokiClash/Prefab/Hộp thoại và màn/Sổ tay: thêm dòng Bỏ qua đi tàu), 2026-11-29; không có nút Bật/Tắt cũ
            public SakugaToggle shipT;
            // dòng "Khung UI nét thẳng" (menu PokiClash/Prefab/Sảnh và đảo/Khung UI: nét thẳng (so sánh)), 2026-12-06; tạm để so hai bản khung UI
            public SakugaToggle frameT;
            public SakugaSlider music, sfx; // âm lượng nhạc nền / tiếng (settings.music, settings.sfx)
            public SakugaRadio languageR; // Ngôn ngữ: Tiếng Việt | English
            public TextMeshProUGUI version;
            public NotebookDevPanel dev; // phần dev (chỉ bản dev)
        }

        [SerializeField] Parts p;
        [SerializeField] PackCard packPrefab;

        readonly List<PackCard> packCards = new List<PackCard>();
        bool shown;

        // Dùng khi nướng prefab (Editor).
        public void Setup(Parts parts, PackCard pack)
        {
            p = parts;
            packPrefab = pack;
        }

        public override void Enter(object args)
        {
            from = args as string;
            p.reset.SetOnClick(() =>
                App.Modals.Confirm(Loc.T("Xoá dữ liệu?"), Loc.T("Mọi tiến trình mất hết: về cấp 1, 10 bi, chọn lại tướng khởi đầu."), Loc.T("Xoá"), () =>
                {
                    App.Save.Reset();
                    App.Router.Go(SceneIds.Hub);
                }));
            Render();
        }

        void Render()
        {
            float keep = shown ? p.scroll.verticalNormalizedPosition : 1;
            shown = true;

            var st = App.Save.Data.settings;
            Switch(p.soundT, p.sound, st.sound, x => st.sound = x);
            Switch(p.hintsT, p.hints, st.hints, x => st.hints = x);
            // bật rung thì rung thử một cú để người chơi biết máy có rung
            Switch(p.hapticsT, p.haptics, st.haptics, x => st.haptics = x, x => { if (x) Haptics.Play(Haptic.OpenSilver); });
            Switch(p.flashT, p.lowFlash, st.lowFlash, x => st.lowFlash = x);
            // bật thì sảnh / Nhà / đảo Casino chuyển bằng mây khép thường (ShipVoyage.Takes đọc thẳng bản lưu, không cần áp gì thêm)
            Switch(p.shipT, null, st.skipShip, x => st.skipShip = x);
            // ô sảnh (nút ≡, hai cột ô, hồ sơ) đổi viền ngay: App.ApplySettings đặt FrameSkin.Straight khi bản lưu đổi
            Switch(p.frameT, null, st.frameStraight, x => st.frameStraight = x);
            // kéo thì nghe ngay (đổi thẳng AudioService), thả mới lưu; thanh tiếng kêu tách mỗi nấc 10 % để thử độ to
            Volume(p.music, st.music, v => App.Audio.MusicLevel = v, v => st.music = v, false);
            Volume(p.sfx, st.sfx, v => App.Audio.SfxLevel = v, v => st.sfx = v, true);
            if (p.languageR) LanguageRadio(p.languageR);
            else if (p.language) Language(p.language);
            if (p.howTo)
                p.howTo.SetOnClick(() =>
                {
                    App.Audio.Play("click");
                    HowToDialog.Open();
                });
            // xem lại cốt truyện mở đầu (App/StoryIntro, không ghi cờ); App chưa gắn prefab cốt truyện thì ẩn cả dòng
            if (p.story)
            {
                p.story.transform.parent.gameObject.SetActive(App.I && App.I.storyPrefab);
                p.story.SetOnClick(() => StoryIntro.Replay());
            }

            Packs();
            p.version.text = Loc.F("PokiClash · bản lưu v{0} · {1}", App.Data.Cfg.saveVersion, Application.version);

#if UNITY_EDITOR || DEVELOPMENT_BUILD
            p.dev.gameObject.SetActive(true);
            NotebookDev.Bind(p.dev, Render);
#else
            p.dev.gameObject.SetActive(false);
#endif
            Canvas.ForceUpdateCanvases();
            p.scroll.verticalNormalizedPosition = keep;
        }

        // Gói hỗ trợ: chỉ bán quyền lợi, không bán bi, đá tiềm năng hay lượt quay máy bi. Chưa có cửa hàng (bản phát hành chưa gắn SDK)
        // thì ẩn, trừ khi đã có gói.
        void Packs()
        {
            var s = App.Save.Data;
            var products = App.Data.Cfg.ads.products;
            bool show = Store.Ready || s.ent != null;
            p.packs.SetActive(show);
            if (!show) return;
#if UNITY_EDITOR || DEVELOPMENT_BUILD
            p.packDevNote.SetActive(true);
#else
            p.packDevNote.SetActive(false);
#endif
            // thẻ sinh một lần (danh sách gói không đổi lúc chạy), các lần sau chỉ gán lại
            while (packCards.Count < products.Count)
            {
                var c = Ui.Spawn(packPrefab, p.packNote.parent);
                c.transform.SetSiblingIndex(p.packNote.GetSiblingIndex());
                packCards.Add(c);
            }
            double now = SaveService.Now();
            for (int i = 0; i < products.Count; i++)
            {
                var pr = products[i];
                // mua qua cửa hàng (GD_Claude/26): Thẻ Phiêu Lưu, Bỏ quảng cáo là gói của cửa hàng, trao bằng ShopService (kèm quà của gói)
                packCards[i].Bind(pr, s, now, Store.Ready, () => ShopService.BuyPack(pr.id, ok => Render()));
            }
        }

        // after: gọi sau khi đã lưu và áp cài đặt (giá trị mới)
        void Toggle(SketchButton b, bool value, Action<bool> set, Action<bool> after = null)
        {
            b.name = "nut_" + (value ? "Bật" : "Tắt"); // tên vật giữ tiếng Việt (tour thử tìm theo tên)
            b.SetText(value ? Loc.T("Bật") : Loc.T("Tắt"));
            b.SetRole(value ? BtnColor.Green : BtnColor.Paper);
            b.ClickSound = "toggle";
            b.SetOnClick(() =>
            {
                set(!value);
                App.Save.Save(); // App áp cài đặt ngay khi bản lưu đổi
                after?.Invoke(!value);
                Render();
            });
        }

        // công tắc sakuga nếu prefab có, không thì nút Bật/Tắt cũ. Đổi ngay lúc bấm, lưu, rồi núm mới diễn (rung máy lúc núm đập đầu rãnh).
        void Switch(SakugaToggle t, SketchButton old, bool value, Action<bool> set, Action<bool> after = null)
        {
            if (!t)
            {
                if (old) Toggle(old, value, set, after);
                return;
            }
            if (old && old.gameObject.activeSelf) old.gameObject.SetActive(false);
            t.name = "cong_tac_" + (value ? "Bật" : "Tắt"); // tên vật giữ tiếng Việt (tour thử tìm theo tên)
            t.Set(value);
            t.OnSlam = () => Haptics.Play(Haptic.UiToggle);
            t.OnChange = x =>
            {
                set(x);
                App.Save.Save(); // App áp cài đặt ngay khi bản lưu đổi
                after?.Invoke(x);
                if (t) t.name = "cong_tac_" + (x ? "Bật" : "Tắt");
            };
        }

        void Volume(SakugaSlider s, float value, Action<float> live, Action<float> set, bool tick)
        {
            if (!s) return;
            s.Set(value);
            s.OnInput = live;
            s.OnChange = v =>
            {
                live(v);
                set(v);
                App.Save.Save();
            };
            s.OnStep = tick ? () => App.Audio.PlayGap("click", 0.05f, 0.8f) : (Action)null;
        }

        // Ngôn ngữ một trong hai (sakuga): mỗi nút ghi tên ngôn ngữ bằng chính ngôn ngữ đó; chọn thì POP! rồi App.SetLanguage nạp lại màn
        void LanguageRadio(SakugaRadio r)
        {
            var labels = new string[LocService.Langs.Length];
            for (int i = 0; i < labels.Length; i++) labels[i] = LangName(LocService.Langs[i]);
            r.Bind(labels, Array.IndexOf(LocService.Langs, Loc.Lang));
            r.OnChange = i => App.SetLanguage(LocService.Langs[i]);
        }

        // Ngôn ngữ (2026-11-21): nút ghi tên ngôn ngữ đang dùng bằng chính ngôn ngữ đó, bấm thì đổi sang ngôn ngữ kế tiếp
        // (App.SetLanguage dựng lại dữ liệu và nạp lại màn này). Chữ "Ngôn ngữ" của dòng dịch theo bảng như mọi chữ prefab.
        void Language(SketchButton b)
        {
            int i = Array.IndexOf(LocService.Langs, Loc.Lang);
            string next = LocService.Langs[(i + 1) % LocService.Langs.Length];
            b.name = "nut_NgonNgu";
            b.SetText(LangName(Loc.Lang));
            b.SetRole(BtnColor.Blue);
            b.SetOnClick(() => App.SetLanguage(next));
        }

        static string LangName(string lang) => lang == Loc.En ? "English" : "Tiếng Việt";
    }
}

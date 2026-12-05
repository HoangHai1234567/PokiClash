// Hộp chi tiết tướng (prefab Assets/04 Prefabs/Dialogs/ChiTietTuong, mở bằng HeroDetail.Open), từ trên xuống:
// - sân khấu chiếm phần lớn hộp (người dùng dặn 2026-11-29; menu "PokiClash/Prefab/Hộp thoại và màn/Hộp chi tiết tướng: sân khấu,
//   tờ chỉ số, lớp thẻ bài"): tướng to (Items/OXemTuong) tự diễn, đứng vài giây lại diễn một đòn ngẫu nhiên trong các clip dạng đó có,
//   chạm vào tướng thì diễn ngay; khung cắt hình kéo tới mép trên sân khấu (đại đao không bị cắt). Góc trên trái là tên, hệ, sao
//   (5 sao tô màu bậc) và nhãn bậc ("Bạc 3 sao"), huy hiệu, độ hiếm, danh hiệu; góc trên phải là dòng tiến hóa. Hàng dưới đầu hộp:
//   viên lực chiến (trái), nút "Thẻ bài" và "Chỉ số" (phải); Chỉ số bật tắt tờ ghi chú dán băng keo ở nửa phải sân khấu (Máu, Công,
//   Thủ, dòng cấp / bậc / huy hiệu; tướng lùi sang trái, vẫn diễn). Máy dài thì sân khấu cao thêm, phần dưới giữ nguyên (FitStage).
//   Hàng nút clip mảnh ở đáy sân khấu chỉ để thử animation trên máy, sau này bỏ;
// - thanh mốc tiến hóa theo bậc (EvolutionStrip), khung mảnh và nơi rơi (tướng chưa có);
// - 3 thẻ riêng không nằm trong hộp nữa (người dùng dặn 2026-11-29): nút "Thẻ bài" (phồng nhịp khi có thẻ lên cấp được) mở lớp phủ
//   đen mờ, 3 thẻ bay từ nút ra giữa màn; chạm nền thì thẻ bay về. Mỗi thẻ chạm mở ChiTietThe, dưới thẻ là nút "Lên cấp n", thanh bản sao hoặc "Cấp tối đa".
//   Người dùng 2026-12-02: thẻ to hơn, xếp tam giác ngược (Chiêu + Tuyệt kỹ hàng trên, Bị động giữa hàng dưới; LayoutCards tự phóng vừa
//   lớp phủ từng máy), thanh bản sao to, chữ rõ; thẻ Hiếm trở lên có viền lửa độ hiếm như thẻ trong trận (Items/VienHiemThe + the_aura_<độ
//   hiếm>, lớp vien_hiem đầu hàng thẻ; menu "PokiClash/Prefab/Hộp thoại và màn/Hộp chi tiết tướng: viền độ hiếm thẻ bài").
//   Hướng dẫn C10 (nâng Chiêu tướng đồng hành): ép bấm nút Thẻ bài trước (bước "c10a", lặp tới khi C10 xong), thẻ bay ra xong mới
//   khoanh nút Lên cấp;
// - thanh mảnh của lần lên sao kế, dòng điều kiện và hàng nút Tiềm năng, "Lên sao" (chỉ tốn mảnh; bước đi qua mốc bậc cũ cần cấp
//   người chơi), đội. Tiến hóa (đá + cấp, đổi hình) là nút riêng màu xanh lá trên thanh tiến hóa, giữa mốc đang ở và mốc kế
//   (người dùng dặn 2026-11-19: tách rõ lên sao với tiến hóa; tướng có bao nhiêu hình thì bấy nhiêu bậc, StarTier.Stops);
// - nút hack tiến hóa ở góc trái sân khấu, trên hàng nút clip, để thử đổi dạng; hiện cả ở bản build (thử trên máy, người dùng
//   dặn 2026-11-06), nhớ tắt trước khi phát hành.
// - chạm chân dung mốc trên thanh tiến hóa: chọn dạng hiển thị (người dùng dặn 2026-11-30, PickLook): tướng đã tiến hóa vẫn hiện
//   hình bậc trước ở mọi nơi nếu người chơi thích; mốc chưa tới là bóng sẫm, chạm thì báo cần tiến hóa.
// - nút tròn icon vòng 5 chấm cạnh nhãn hệ (menu "PokiClash/Prefab/Hộp thoại và màn/Tương khắc: hộp và icon ô tướng", 2026-11-27): mở hộp
//   Tương khắc của hệ tướng này.
// - Hướng A (người dùng chọn 2026-12-03, học Clash of Critters: "không cần thể hiện số sao và thanh tiến trình, người chơi cứ up tướng,
//   khi nào tiến hóa được sẽ có noti"; menu "PokiClash/Prefab/Hộp thoại và màn/Hộp chi tiết tướng: bỏ thanh tiến hóa, bong bóng Tiến hóa,
//   nút Dạng"): hộp không hiện sao, nhãn bậc sao, thanh tiến hóa; nút "Nâng cấp" (lên sao bằng mảnh, chữ không nhắc sao). Tới bước tiến
//   hóa thì bong bóng xanh "Tiến hóa!" hiện cạnh tướng trên sân khấu (nhún khi đủ đá + cấp, dòng giá đá ngay trên), ô tướng ngoài lưới
//   viền sáng xanh (HeroTile), sảnh báo một lần mỗi tướng mỗi bậc (Tutorial.NextUnlock "h_evo_<mã>_<bậc>"). Chọn dạng hiển thị: nút "Dạng"
//   mở lớp "lop_dang" (thanh tiến hóa ở chế độ bảng dạng: chân dung + tên bậc). Prefab chưa chạy menu (evoBubble null) thì như cũ.
// - Phản hồi tăng sức mạnh (người dùng 2026-12-04, học Clash of Critters; ShowGain + App/PowerGainFx.cs, dựng lúc chạy): mỗi lần Nâng
//   cấp, Lên cấp thẻ, Tiến hóa, đổi Tiềm năng, hack thì viên lực chiến đếm từ số cũ lên số mới, "+chênh" bật ra; dòng Công / Máu / Thủ
//   tăng nảy lên trên đầu tướng; tướng nén rồi bật, chớp trắng. Thay thông báo chữ "+2% chỉ số" / "lên cấp!" ở đầu màn.
// Mọi phần có sẵn trong prefab, Render bật tắt và gán dữ liệu.
using System;
using PokiClash.Core;
using PokiClash.UI;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace PokiClash
{
    public sealed class HeroDetailDialog : Dialog
    {
        // một cột thẻ riêng
        [Serializable]
        public struct CardColumn
        {
            public RectTransform col;
            public UiCard card;
            public TextMeshProUGUI max; // "Cấp tối đa"
            public UiBar bar; // bản sao / cần
            public SketchButton up; // "Lên cấp n" (có Pulse)
        }

        [Serializable]
        public struct Parts
        {
            // ô xem và thông tin
            public Image viewBg;
            public HeroViewer viewer;
            public SketchButton[] clips; // Đứng, Đánh, Chiêu, Trúng
            public TextMeshProUGUI name, title, rarity, line, statNote;
            public UiElemTag elemTag;
            public BadgeIcon badge;
            public UiStars stars;
            public TextMeshProUGUI[] stats; // Máu, Công, Thủ (trên tờ chỉ số)
            public EvolutionStrip evolution; // thanh mốc tiến hóa dưới hàng ô xem (menu Thêm thanh tiến hóa vào ChiTietTuong)
            // tướng chưa có
            public GameObject shardBox;
            public TextMeshProUGUI shardTitle, drops;
            public UiBar shardBar;
            // thẻ riêng
            public LayoutElement cardRow;
            public CardColumn[] cards;
            // dòng điều kiện tiến hóa, hàng nút Tiềm năng, Tiến hóa, đội
            public GameObject teamRow;
            public TextMeshProUGUI evolveNeed;
            public SketchButton potentialButton, evolveButton, team;
            public Pulse potentialPulse, evolvePulse;
            // nút hack tiến hóa để thử (hiện cả ở bản build; menu Thêm nút hack tiến hóa vào ChiTietTuong)
            public SketchButton hackStar;
            // nhãn bậc cạnh hàng sao, thanh mảnh / đá của bước kế và icon của nó (menu "PokiClash/Prefab/Hộp chi tiết tướng: nhãn bậc sao +
            // thanh mảnh, đá"); prefab chưa dựng thì null: nhãn bậc chỉ ở dòng chỉ số, số mảnh / đá chỉ ở dòng điều kiện
            public TextMeshProUGUI tierLabel;
            public UiBar evolveBar;
            public Image evolveIcon;
            // sân khấu nửa hộp (menu "Hộp chi tiết tướng: sân khấu, tờ chỉ số, lớp thẻ bài"): chỗ cao của sân khấu trong cột, tờ chỉ số
            // (CanvasGroup để mờ dần), nút bật tắt, viên lực chiến, vùng chạm tướng. Prefab chưa dựng thì null: hộp chạy như cũ
            public LayoutElement stage;
            public CanvasGroup note;
            public SketchButton noteToggle;
            public TextMeshProUGUI power;
            public ClickCatcher heroTap;
            // lớp thẻ bài (menu "Hộp chi tiết tướng: sân khấu, tờ chỉ số, lớp thẻ bài"): lớp phủ kín màn trên tờ giấy (CanvasGroup), nền đen mờ chạm
            // để đóng, hàng 3 cột thẻ (cardRow cũ dời vào đây), tiêu đề; nút mở và nhịp phồng của nó. Prefab chưa dựng thì null: thẻ
            // nằm trong hộp như cũ
            public CanvasGroup cardsLayer;
            public ClickCatcher cardsClose;
            public RectTransform cardsFan;
            public TextMeshProUGUI cardsTitle;
            public SketchButton cardsButton;
            public Pulse cardsPulse;
            // hướng A (menu "Hộp chi tiết tướng: bỏ thanh tiến hóa, bong bóng Tiến hóa, nút Dạng"): bong bóng Tiến hóa cạnh tướng + nhịp
            // nhún + dòng giá đá; nút Dạng và lớp bảng dạng (nền đen mờ chạm để đóng, tiêu đề). Null: hộp chạy như cũ
            public SketchButton evoBubble;
            public Pulse evoPulse;
            public TextMeshProUGUI evoCaption;
            public SketchButton looksButton;
            public CanvasGroup looksLayer;
            public ClickCatcher looksClose;
            public TextMeshProUGUI looksTitle;
        }

        // hướng A: hộp không hiện sao / thanh tiến hóa (prefab đã chạy menu bong bóng Tiến hóa)
        bool NoStars => p.evoBubble;

        // nút thứ 5 "Mana" (menu "PokiClash/Prefab/Hộp thoại và màn/Hộp chi tiết tướng: hạt lửa + nút Mana"): clip bắn + chiêu mana bằng hạt;
        // nút 6, 7, 8 "Ra sân", "Chết", "Đi" (menu "PokiClash/Prefab/Hộp thoại và màn/Hộp chi tiết tướng: nút Đi, Ra sân, Chết + xếp hàng nút clip"):
        // chỉ hiện khi dạng có clip đó. Thứ tự trên hàng theo thứ tự con trong prefab (nút Đi đứng ngay sau nút Đứng)
        static readonly string[] ClipIds =
        {
            HeroViewer.Idle, HeroViewer.Attack, HeroViewer.Skill, HeroViewer.Hit, HeroViewer.Cast, HeroViewer.Appear, HeroViewer.Die,
            HeroViewer.Walk,
        };
        const int FirstOptional = 5; // từ nút này trở đi: ẩn nếu dạng không có clip

        void Update()
        {
            if (!p.viewer) return;
            if (p.clips != null)
                for (int i = FirstOptional; i < p.clips.Length && i < ClipIds.Length; i++)
                {
                    var b = p.clips[i];
                    bool has = p.viewer.Has(ClipIds[i]);
                    if (b && b.gameObject.activeSelf != has) b.gameObject.SetActive(has);
                }
            Showcase();
            NoteStep(Time.unscaledDeltaTime);
            CardsStep(Time.unscaledDeltaTime);
        }
        // thẻ mini và chỗ nút/thanh dưới thẻ; nhãn giá đeo mép dưới thẻ thò ra TagOut (UiCard.CostTagOut cỡ mini)
        const float CardH = 292, SlotH = 104, TagOut = UiCard.CostTagOut * 0.625f;

        void LateUpdate() => FollowAuras();

        // Dùng khi nướng prefab (Editor, HeroCardsAuraMenu).
        public void SetupAura(RectTransform layer, Image prefab, Material[] mats)
        {
            auraLayer = layer;
            auraPrefab = prefab;
            auraMats = mats;
        }

        // ---------- hàng thẻ tam giác ngược + viền độ hiếm (2026-12-02) ----------
        // Đơn vị trong hàng thẻ (thẻ mini 200 x 292); cả hàng phóng s lần, vừa lớp phủ: chừa lề hai bên (viền lửa tràn ra ~60 đơn vị
        // mỗi bên thẻ) và chỗ tiêu đề + "Chạm để đóng" trên dưới. Thanh bản sao rộng bằng thẻ, cao hơn, chữ to.
        const float FanColW = 210, FanGapX = 30, FanGapY = 40, FanMaxScale = 2.05f, FanMinScale = 1.2f, FanMarginX = 90, FanReserveY = 330;
        const float FanY = 20, FanTitleGap = 34, FanHintGap = 30;
        const float BarW = 200, BarH = 38, BarFont = 23, UpW = 200, UpH = 64;
        readonly RectTransform[] auras = new RectTransform[3];

        void LayoutCards(float rowH)
        {
            if (!p.cardsFan || !p.cardsLayer || p.cards == null || p.cards.Length != 3) return;
            float w = 2 * FanColW + FanGapX, h = 2 * rowH + FanGapY;
            var fan = p.cardsFan;
            fan.sizeDelta = new Vector2(w, h);
            var area = ((RectTransform)p.cardsLayer.transform).rect.size;
            float s = FanMaxScale;
            if (area.x > 1 && area.y > 1)
                s = Mathf.Clamp(Mathf.Min((area.x - 2 * FanMarginX) / w, (area.y - FanReserveY) / h), FanMinScale, FanMaxScale);
            fan.anchorMin = fan.anchorMax = fan.pivot = new Vector2(0.5f, 0.5f);
            fan.anchoredPosition = new Vector2(0, FanY);
            fan.localScale = new Vector3(s, s, 1);
            fan.localEulerAngles = Vector3.zero;
            if (p.cardsTitle) p.cardsTitle.rectTransform.anchoredPosition = new Vector2(0, FanY + h * s / 2 + FanTitleGap);
            var hint = p.cardsLayer.transform.Find("goi_y") as RectTransform;
            if (hint) hint.anchoredPosition = new Vector2(0, FanY - (h + TagOut) * s / 2 - FanHintGap);
            // đang bay ra / về hay lớp đang đóng (cột nằm ở nút): giữ dáng hiện tại, CardsPose đặt theo chỗ mới
            bool keep = cardsT >= 0 || !cardsOpen;
            cardsHome = new Vector3[3];
            cardsCenter = new Vector3[3];
            for (int i = 0; i < 3; i++)
            {
                var c = p.cards[i];
                var col = c.col;
                var pos = col.localPosition;
                var rot = col.localRotation;
                var sc = col.localScale;
                col.anchorMin = col.anchorMax = new Vector2(0.5f, 1);
                col.pivot = new Vector2(0.5f, 1);
                col.sizeDelta = new Vector2(FanColW, rowH);
                // Chiêu trái, Tuyệt kỹ phải hàng trên; Bị động giữa hàng dưới
                float x = i == 2 ? 0 : (i == 0 ? -1 : 1) * (FanColW + FanGapX) / 2;
                float y = i == 2 ? -(rowH + FanGapY) : 0;
                col.anchoredPosition = new Vector2(x, y);
                col.localScale = Vector3.one;
                col.localRotation = Quaternion.identity;
                cardsHome[i] = col.localPosition;
                var card = (RectTransform)c.card.transform;
                cardsCenter[i] = fan.InverseTransformPoint(card.TransformPoint(card.rect.center)) - col.localPosition;
                if (keep)
                {
                    col.localPosition = pos;
                    col.localRotation = rot;
                    col.localScale = sc;
                }
                // nút / thanh / "Cấp tối đa" ở giữa phần dưới nhãn giá
                float slotY = -(CardH + TagOut + (SlotH - TagOut) / 2);
                if (c.up)
                {
                    var ur = (RectTransform)c.up.transform;
                    ur.anchoredPosition = new Vector2(0, slotY);
                    ur.sizeDelta = new Vector2(UpW, UpH);
                }
                if (c.max) c.max.rectTransform.anchoredPosition = new Vector2(c.max.rectTransform.anchoredPosition.x, slotY);
                if (c.bar)
                {
                    var br = (RectTransform)c.bar.transform;
                    br.anchoredPosition = new Vector2(0, slotY);
                    br.sizeDelta = new Vector2(BarW, BarH);
                    if (c.bar.Label)
                    {
                        c.bar.Label.enableAutoSizing = false;
                        c.bar.Label.fontSize = BarFont;
                    }
                }
            }
        }

        // viền lửa sau thẻ Hiếm trở lên (như DraftDeck.TakeAura, CardsScene.AddAura): khung DraftDeck.AuraSize co theo cỡ thẻ mini,
        // màu là dữ liệu cho shader (r = pha bung, 0 là không bung; a = độ hiện)
        void BindAura(int i, CardDef card)
        {
            int k = card != null ? (int)card.rarity - (int)Rarity.Rare : -1;
            bool want = auraLayer && auraPrefab && auraMats != null && k >= 0 && k < auraMats.Length && auraMats[k];
            var a = auras[i];
            if (!want)
            {
                if (a) a.gameObject.SetActive(false);
                return;
            }
            if (!a)
            {
                var img = Ui.Spawn(auraPrefab, auraLayer);
                img.name = "vien_" + i;
                img.raycastTarget = false;
                a = img.rectTransform;
                a.anchorMin = a.anchorMax = a.pivot = new Vector2(0.5f, 0.5f);
                auras[i] = a;
            }
            a.gameObject.SetActive(true);
            var im = a.GetComponent<Image>();
            im.material = auraMats[k];
            im.color = new Color(0, 0, 0, 1);
            var cr = ((RectTransform)p.cards[i].card.transform).rect.size;
            a.sizeDelta = Vector2.Scale(DraftDeck.AuraSize, new Vector2(cr.x / UiCard.NormalSize.x, cr.y / UiCard.NormalSize.y));
            FollowAuras();
        }

        // viền bám tâm, góc, cỡ thẻ (thẻ bay ra, nhún khi chạm); chỉ ghi khi lệch để canvas không dựng lại mỗi khung
        void FollowAuras()
        {
            if (!auraLayer || p.cards == null) return;
            var ps = auraLayer.lossyScale;
            for (int i = 0; i < auras.Length && i < p.cards.Length; i++)
            {
                var a = auras[i];
                if (!a || !a.gameObject.activeSelf || !p.cards[i].card) continue;
                var card = (RectTransform)p.cards[i].card.transform;
                var lp = (Vector2)auraLayer.InverseTransformPoint(card.TransformPoint(card.rect.center));
                if (((Vector2)a.localPosition - lp).sqrMagnitude > 1e-4f) a.localPosition = lp;
                var ls = card.lossyScale;
                var sc = new Vector3(ls.x / Mathf.Max(1e-5f, ps.x), ls.y / Mathf.Max(1e-5f, ps.y), 1);
                if ((a.localScale - sc).sqrMagnitude > 1e-8f) a.localScale = sc;
                if (Quaternion.Angle(a.rotation, card.rotation) > 0.05f) a.rotation = card.rotation;
            }
        }

        [SerializeField] Parts p;
        // viền lửa độ hiếm của 3 thẻ (menu "Hộp chi tiết tướng: viền độ hiếm thẻ bài"): lớp nằm đầu hàng thẻ (sau mọi cột), khung
        // Items/VienHiemThe, material the_aura_Rare / _Epic / _Legend; thiếu thì không có viền
        [SerializeField] RectTransform auraLayer;
        [SerializeField] Image auraPrefab;
        [SerializeField] Material[] auraMats = new Material[3];
        [SerializeField] float viewSize = 740; // cạnh ô xem tướng trên sân khấu (sân khấu nửa hộp: FitStage tính lại theo máy)

        // ---------- sân khấu co giãn theo máy ----------
        // sân khấu chuẩn 900 (máy 16:9 vừa khít tờ giấy); máy dài thêm chỗ thì sân khấu cao thêm, máy ngắn thì thấp đi (phần dưới giữ
        // nguyên, người dùng dặn 2026-11-05). Ô xem cao bằng sân khấu trừ chỗ đầu hộp và hàng nút đáy.
        // Ô xem tối đa 820: tướng rộng (Cầu Gai rộng ~1,05 cạnh ô) ở 900 tràn cắt hai mép sân khấu (chụp thử 2026-11-29); bỏ hàng thẻ
        // khỏi hộp thì sân khấu lên trần 1200 trên mọi máy, đủ chỗ cao cho 820.
        const float StageBase = 900, StageMin = 820, StageMax = 1200, ViewPad = 160, ViewMax = 820, SheetMargin = 36;
        const float MaskGap = 6; // khung cắt hình dừng cách mép trên sân khấu

        void FitStage()
        {
            if (!p.stage) return;
            float h = StageBase;
            p.stage.preferredHeight = h;
            var ms = GetComponentInParent<ModalSheet>();
            var canvas = GetComponentInParent<Canvas>();
            var screen = canvas ? (RectTransform)canvas.rootCanvas.transform : null;
            if (ms && ms.Sheet && screen && screen.rect.height > 100)
            {
                LayoutRebuilder.ForceRebuildLayoutImmediate(ms.Sheet);
                float spare = screen.rect.height - ms.Sheet.rect.height - 2 * SheetMargin;
                h = Mathf.Clamp(StageBase + spare, StageMin, StageMax);
                p.stage.preferredHeight = h;
                LayoutRebuilder.ForceRebuildLayoutImmediate(ms.Sheet);
            }
            viewSize = Mathf.Min(h - ViewPad, ViewMax);
            // sân khấu cao hơn chuẩn (máy dài): nâng ô xem cho tướng (cao ~76% ô) nằm giữa khoảng trống từ đáy ô gốc tới hàng
            // lực chiến; máy 16:9 không thừa nên giữ chỗ gốc
            var box = (RectTransform)p.viewer.transform;
            if (viewY0 < 0) viewY0 = box.anchoredPosition.y;
            float extra = h - HeadZone - viewY0 - 0.76f * viewSize;
            float y = viewY0 + Mathf.Max(0, extra * 0.5f);
            box.anchoredPosition = new Vector2(box.anchoredPosition.x, y);
            // khung cắt kéo lên tới mép trên sân khấu (đại đao, tai, sừng cao không bị cắt ngang; chữ đầu hộp vẽ đè lên hình)
            p.viewer.MaskTop = Mathf.Max(0, h - MaskGap - y - viewSize);
        }

        const float HeadZone = 280; // đầu hộp + hàng lực chiến, nút Chỉ số (tính từ mép trên sân khấu)
        // chỗ neo dáng đánh / chiêu trên ô rộng (HeroViewer.AttackX): 0,32 thì Hải Long (rộng) hụt mép trái, 0,4 thì Cầu Gai lao tới
        // chạm mép phải (chụp thử 2026-11-29)
        const float AttackX = 0.36f;
        float viewY0 = -1; // đáy ô xem theo prefab

        // ---------- tự diễn ----------
        // Đứng vài giây lại diễn một đòn ngẫu nhiên (không lặp đòn vừa diễn) trong các clip dạng đang hiện có; Đi chỉ đi một đoạn rồi
        // đứng lại. Tướng chưa có (bóng sẫm) chỉ diễn Đánh, không bắn hạt chiêu lộ màu. Nút clip thử và chạm tướng diễn ngay.
        static readonly string[] ShowClips = { HeroViewer.Attack, HeroViewer.Skill, HeroViewer.Cast, HeroViewer.Walk };
        static readonly int[] ShowWeight = { 3, 2, 2, 1 };
        const float ShowFirst = 2.2f, ShowGapMin = 3.5f, ShowGapMax = 6.5f, WalkLen = 2.6f;
        float showAt, walkStop = -1;
        bool showBusy; // lần trước thấy tướng đang diễn: về Đứng thì hẹn đòn kế
        string lastShow;

        bool CanShow(string c)
        {
            if (App.Save?.Data == null) return false; // script nạp lại giữa lúc Play: App về null, hộp đang mở đứng yên thay vì lỗi mỗi khung
            if (!App.Save.Data.Hero(id).owned) return c == HeroViewer.Attack;
            return c == HeroViewer.Attack || c == HeroViewer.Skill || p.viewer.Has(c);
        }

        void Showcase()
        {
            var v = p.viewer;
            float now = Time.unscaledTime;
            if (walkStop > 0 && now >= walkStop)
            {
                walkStop = -1;
                if (v.Clip == HeroViewer.Walk) v.Play(HeroViewer.Idle);
            }
            if (!v.Resting)
            {
                showBusy = true;
                return;
            }
            if (showBusy)
            {
                showBusy = false;
                showAt = now + UnityEngine.Random.Range(ShowGapMin, ShowGapMax);
            }
            if (now >= showAt) PlayNext();
        }

        void PlayNext()
        {
            var v = p.viewer;
            if (!v || id == null || !(v.Resting || v.Clip == HeroViewer.Walk)) return;
            int total = 0, can = 0;
            for (int i = 0; i < ShowClips.Length; i++)
                if (CanShow(ShowClips[i])) can++;
            for (int i = 0; i < ShowClips.Length; i++)
                if (CanShow(ShowClips[i]) && (can < 2 || ShowClips[i] != lastShow)) total += ShowWeight[i];
            if (total <= 0) return;
            int r = UnityEngine.Random.Range(0, total);
            string pick = HeroViewer.Attack;
            for (int i = 0; i < ShowClips.Length; i++)
            {
                if (!CanShow(ShowClips[i]) || (can >= 2 && ShowClips[i] == lastShow)) continue;
                r -= ShowWeight[i];
                if (r >= 0) continue;
                pick = ShowClips[i];
                break;
            }
            PlayClip(pick);
            if (pick == HeroViewer.Walk) walkStop = Time.unscaledTime + WalkLen;
        }

        // diễn một clip (tự diễn, nút thử, chạm tướng): Đi bấm tay thì đi mãi tới khi bấm clip khác
        void PlayClip(string c)
        {
            lastShow = c;
            walkStop = -1;
            showBusy = true;
            p.viewer.Play(c);
        }

        // ---------- tờ chỉ số ----------
        // nút "Chỉ số" bật tắt tờ ghi chú ở nửa phải sân khấu: mờ dần và trượt vào 0,18 giây, tướng lùi sang giữa phần trái còn lại.
        // Nhớ đang mở hay cất trong một lần chơi (mở tướng khác vẫn như lần trước).
        static bool noteOpen;
        float noteK = -1; // 0 cất, 1 mở; -1 chưa đặt (Show đặt ngay, không chạy hiệu ứng)
        Vector2 notePos; // chỗ tờ lúc mở (theo prefab)
        bool notePosSet;
        const float NoteTime = 0.18f, NoteSlide = 48, NoteGap = 16, NoteScale = 0.72f; // tướng thu nhỏ khi tờ mở

        void ToggleNote()
        {
            noteOpen = !noteOpen;
            LabelNote();
        }

        void LabelNote()
        {
            if (!p.noteToggle) return;
            p.noteToggle.SetText(noteOpen ? Loc.T("Đóng") : Loc.T("Chỉ số"));
            p.noteToggle.FitWidth();
        }

        void NoteStep(float dt)
        {
            if (!p.note) return;
            float target = noteOpen ? 1 : 0;
            if (noteK == target) return;
            noteK = noteK < 0 ? target : Mathf.MoveTowards(noteK, target, dt / NoteTime);
            var rt = (RectTransform)p.note.transform;
            if (!notePosSet)
            {
                notePos = rt.anchoredPosition;
                notePosSet = true;
            }
            float e = noteK * noteK * (3 - 2 * noteK);
            bool on = e > 0.001f;
            if (p.note.gameObject.activeSelf != on) p.note.gameObject.SetActive(on);
            p.note.alpha = e;
            p.note.blocksRaycasts = p.note.interactable = noteOpen;
            rt.anchoredPosition = notePos + new Vector2((1 - e) * NoteSlide, 0);
            p.viewer.ShiftX = -e * (rt.rect.width + NoteGap) * 0.5f;
            p.viewer.ShiftScale = Mathf.Lerp(1, NoteScale, e);
        }

        // ---------- lớp thẻ bài ----------
        // Bấm "Thẻ bài": nền đen mờ hiện dần, 3 thẻ bay từ nút ra chỗ của mình (so le 0,07 giây, vượt nhẹ rồi về, xoay thẳng lại).
        // Chạm nền: thẻ bay ngược về nút rồi tắt lớp. Chỗ của thẻ là chỗ trong prefab, ghi lại lần mở đầu.
        const float CardsFly = 0.38f, CardsStagger = 0.07f, CardsBack = 0.2f, CardsFade = 0.18f, CardsFrom = 0.2f, CardsTilt = 22;
        bool cardsOpen, cardsShown; // đang mở; đã bay ra xong (bước hướng dẫn nút Lên cấp chờ tới lúc này)
        float cardsT = -1; // giây từ lúc bấm mở / đóng; -1: đứng yên
        Vector3[] cardsHome; // chỗ cột thẻ trong hàng (localPosition)
        Vector3[] cardsCenter; // tâm thẻ so với gốc cột (để thẻ bắt đầu đúng ở nút)
        string upGuide; // lời bước C10 chờ thẻ bay ra xong

        void OpenCards()
        {
            if (!p.cardsLayer || cardsOpen) return;
            Guide.Cancel(Tutorial.UpCard + "a");
            if (cardsHome == null)
            {
                cardsHome = new Vector3[p.cards.Length];
                cardsCenter = new Vector3[p.cards.Length];
                for (int i = 0; i < p.cards.Length; i++)
                {
                    var col = p.cards[i].col;
                    var card = (RectTransform)p.cards[i].card.transform;
                    cardsHome[i] = col.localPosition;
                    cardsCenter[i] = p.cardsFan.InverseTransformPoint(card.TransformPoint(card.rect.center)) - col.localPosition;
                }
            }
            cardsOpen = true;
            cardsShown = false;
            cardsT = 0;
            p.cardsLayer.gameObject.SetActive(true);
            p.cardsLayer.blocksRaycasts = p.cardsLayer.interactable = true;
            App.Audio.Play("whoosh");
            CardsPose();
        }

        void CloseCards()
        {
            if (!cardsOpen) return;
            cardsOpen = false;
            cardsShown = false;
            cardsT = 0;
            p.cardsLayer.blocksRaycasts = p.cardsLayer.interactable = false;
        }

        // tắt ngay (mở hộp, đổi tướng): không chạy hiệu ứng
        void HideCards()
        {
            cardsOpen = cardsShown = false;
            cardsT = -1;
            if (!p.cardsLayer) return;
            p.cardsLayer.gameObject.SetActive(false);
            p.cardsLayer.alpha = 0;
        }

        void CardsStep(float dt)
        {
            if (!p.cardsLayer || cardsT < 0) return;
            cardsT += dt;
            CardsPose();
            if (cardsOpen && !cardsShown && cardsT >= CardsFly + CardsStagger * (p.cards.Length - 1))
            {
                cardsShown = true;
                cardsT = -1;
                FireUpGuide();
            }
            else if (!cardsOpen && cardsT >= CardsBack)
            {
                cardsT = -1;
                p.cardsLayer.gameObject.SetActive(false);
            }
        }

        void CardsPose()
        {
            if (cardsHome == null) return;
            float t = Mathf.Max(0, cardsT);
            p.cardsLayer.alpha = cardsOpen ? Mathf.Clamp01(t / CardsFade) : 1 - Mathf.Clamp01(t / CardsBack);
            Vector3 btn = p.cardsButton ? p.cardsFan.InverseTransformPoint(p.cardsButton.transform.position) : Vector3.zero;
            int n = p.cards.Length;
            for (int i = 0; i < n; i++)
            {
                float u = cardsOpen ? Mathf.Clamp01((t - i * CardsStagger) / CardsFly) : 1 - Mathf.Clamp01(t / CardsBack);
                float e = cardsOpen ? OutBack(u) : u * u * (3 - 2 * u);
                var col = p.cards[i].col;
                var from = btn - cardsCenter[i];
                col.localPosition = Vector3.LerpUnclamped(from, cardsHome[i], e);
                float s = Mathf.LerpUnclamped(CardsFrom, 1, e);
                col.localScale = new Vector3(s, s, 1);
                col.localEulerAngles = new Vector3(0, 0, (1 - e) * CardsTilt * (i - (n - 1) * 0.5f));
            }
        }

        static float OutBack(float u)
        {
            const float c1 = 1.70158f, c3 = c1 + 1;
            float v = u - 1;
            return 1 + c3 * v * v * v + c1 * v * v;
        }

        // bước C10: thẻ đang nằm trong lớp chưa mở thì ép bấm nút Thẻ bài trước (lặp tới khi C10 xong), bay ra xong mới khoanh Lên cấp
        void UpCardGuide(string text)
        {
            if (!p.cardsLayer || !p.cardsButton)
            {
                Guide.Force(Tutorial.UpCard, "hero.up.skill", text);
                return;
            }
            upGuide = text;
            if (cardsShown)
            {
                FireUpGuide();
                return;
            }
            Guide.Mark("hero.cards", p.cardsButton);
            Guide.Force(Tutorial.UpCard + "a", "hero.cards", Loc.T("Mở thẻ bài: Chiêu đủ bản sao để lên cấp."), null, true);
        }

        void FireUpGuide()
        {
            if (upGuide == null) return;
            Guide.Force(Tutorial.UpCard, "hero.up.skill", upGuide);
            upGuide = null;
        }
        [SerializeField] CardDetailDialog cardDetail; // prefab Dialogs/ChiTietThe
        [SerializeField] SketchButton wheel; // nút Tương khắc; từ 2026-12-02 gỡ khỏi prefab (nút ở khung đội màn Tướng), trống thì như cũ

        // Dùng khi dựng nút Tương khắc (Editor).
        public void SetupWheel(SketchButton button) => wheel = button;

        string id;
        Action onChange;

        // Dùng khi nướng prefab (Editor).
        public void Setup(Parts parts) => p = parts;

        static Sprite Icon(string n) => App.Art ? App.Art.Icon(n) : null;

        // chữ đầu hộp (sao, bậc, độ hiếm) vẽ trên hình tướng: hình to hay tràn lên chữ (người dùng dặn 2026-11-19: sao, bậc phải rõ).
        // Đưa nhánh chứa chữ lên sau nhánh chứa ô xem ở cha chung; cha chung có LayoutGroup thì thôi (đổi thứ tự sẽ dời chỗ)
        static void DrawAbove(Transform top, Transform below)
        {
            for (var h = top; h && h.parent; h = h.parent)
            {
                var parent = h.parent;
                Transform b = null;
                for (var v = below; v && v.parent; v = v.parent)
                    if (v.parent == parent)
                    {
                        b = v;
                        break;
                    }
                if (!b) continue;
                if (b == h || parent.GetComponent<LayoutGroup>()) return;
                if (h.GetSiblingIndex() < b.GetSiblingIndex()) h.SetSiblingIndex(b.GetSiblingIndex());
                return;
            }
        }

        public void Show(string heroId, Action changed)
        {
            id = heroId;
            onChange = changed;
            if (p.stars && p.viewer) DrawAbove(p.stars.transform, p.viewer.transform);
            for (int i = 0; i < p.clips.Length && i < ClipIds.Length; i++)
            {
                var clip = ClipIds[i];
                p.clips[i].SetOnClick(() => PlayClip(clip));
            }
            if (p.heroTap) p.heroTap.OnClick = PlayNext;
            if (p.stage) p.viewer.AttackX = AttackX; // prefab cũ (sân khấu nhỏ) giữ 0,32
            if (p.noteToggle) p.noteToggle.SetOnClick(ToggleNote);
            if (p.cardsButton) p.cardsButton.SetOnClick(OpenCards);
            if (p.cardsClose) p.cardsClose.OnClick = CloseCards;
            HideCards();
            ShowLooks(false);
            upGuide = null;
            LabelNote();
            noteK = -1; // đặt tờ chỉ số ngay theo lần trước, không chạy hiệu ứng
            Render(null);
            FitStage(); // sau Render: phần dưới đã đủ hàng (tướng chưa có ít hàng hơn) mới đo được chỗ thừa
            BindViewer();
            NoteStep(0);
            lastShow = null;
            walkStop = -1;
            showBusy = false;
            showAt = Time.unscaledTime + ShowFirst;
            HeroVoice.Play(App.Data.Hero(id), 0, 0.3f); // thoại tướng khi mở chi tiết (sau tiếng mở hộp)
        }

        // dựng lại ô xem theo sao hiện tại (lên sao qua mốc tiến hóa thì đổi dạng; dạng hiển thị đã chọn thì theo nó); evolveClip: đổi
        // dạng thì phát clip tiến hóa của dạng cũ trước
        void BindViewer(bool evolveClip = true) => p.viewer.Bind(App.Data.Hero(id), viewSize, !App.Save.Data.Hero(id).owned, evolveClip);

        // hack thử: chưa có thì nhận tướng 1 sao; có rồi thì lên 1 sao hiện (qua cả mốc tiến hóa), bỏ qua điều kiện; tối đa thì về 1 sao
        void HackStar()
        {
            var s = App.Save.Data;
            var hp = s.Hero(id);
            var hero = App.Data.Hero(id);
            bool unlock = !hp.owned;
            var before = unlock ? default : Measure();
            bool crossed = false; // qua bậc (đổi dạng): chờ clip tiến hóa rồi mới hiện số tăng
            if (unlock)
            {
                Progress.UnlockHero(s, id);
                hp.star = 1;
            }
            else
            {
                int tier0 = StarTier.TierOf(App.Data.Cfg, hero, hp.star);
                hp.star = hp.star < StarTier.MaxStar ? StarTier.NextStop(App.Data.Cfg, hero, hp.star) : 1;
                crossed = StarTier.TierOf(App.Data.Cfg, hero, hp.star) != tier0;
                if (crossed) hp.look = 0; // qua bậc như tiến hóa: về dạng hiển thị mặc định
            }
            App.Save.Save();
            App.Toasts.Show($"Hack: {hero.name} {StarTier.Label(App.Data.Cfg, hero, hp.star)} ({HeroArt.FormOf(hero).name})", Icon("star"));
            onChange?.Invoke();
            if (unlock)
            {
                // vừa có tướng: phần dưới thêm hàng nút, thanh mảnh nên sân khấu đo lại
                Render(null);
                FitStage();
            }
            BindViewer();
            Render(crossed ? HeroViewer.Skill : null);
            // thử phản hồi tăng sức mạnh trên máy: sao lên thì như nút Nâng cấp (về 1 sao thì chỉ đếm lực chiến xuống)
            if (!unlock) ShowGain(before, crossed ? EvolveGainDelay : 0, null, null, !crossed);
        }

        // vẽ lại theo bản lưu; playClip: clip cho ô xem chạy (bản cũ dựng lại ô xem nên clip về Đứng)
        void Render(string playClip)
        {
            var d = App.Data;
            var s = App.Save.Data;
            var cfg = d.Cfg;
            var hero = d.Hero(id);
            var hp = s.Hero(id);
            int badge = Badges.Tier(s, hero.elem);
            var stats = HeroStats.Compute(cfg, hero, s.level, hp.star, false, Potential.Mods(s, d, hero)); // đã gồm huy hiệu và tiềm năng

            // ---------- ô xem và thông tin ----------
            var ec = Theme.Of(hero.elem);
            p.viewBg.color = new Color(ec.r, ec.g, ec.b, 0.22f);
            p.viewer.Play(playClip ?? HeroViewer.Idle);
            p.name.text = hero.name;
            p.title.text = hero.title;
            p.elemTag.Set(hero.elem);
            if (wheel) wheel.SetOnClick(() => ElementWheelDialog.Open(hero));
            p.badge.gameObject.SetActive(badge > 0);
            if (badge > 0) p.badge.Bind(hero.elem, badge, 56); // huy hiệu cạnh nhãn hệ
            p.rarity.text = Elements.RarityName(hero.rarity);
            p.rarity.color = Theme.RarityInk(hero.rarity); // cùng màu chữ độ hiếm với thẻ tướng
            p.stars.gameObject.SetActive(hp.owned && !NoStars);
            if (hp.owned && !NoStars)
            {
                p.stars.SetSize(StarSize); // sao to cho rõ (người dùng dặn 2026-11-19)
                p.stars.SetTiered(cfg, hero, hp.star);
            }
            string tierText = StarTier.Label(cfg, hero, hp.star);
            if (p.tierLabel)
            {
                // chữ viền như tên tướng (ruột màu bậc, viền mực): đọc được cả khi hình tướng tràn lên đầu hộp
                p.tierLabel.gameObject.SetActive(hp.owned && !NoStars);
                p.tierLabel.text = tierText;
                p.tierLabel.fontSharedMaterial = p.name.fontSharedMaterial;
                p.tierLabel.color = UiStars.TierColor(StarTier.TierOf(cfg, hero, hp.star));
                p.rarity.fontSharedMaterial = p.name.fontSharedMaterial;
                p.rarity.color = Theme.Of(hero.rarity);
            }
            p.line.text = hero.line;
            double[] values = { stats.hp, stats.atk, stats.def };
            for (int i = 0; i < p.stats.Length && i < values.Length; i++) p.stats[i].text = NumFmt.Short(values[i]);
            // lực chiến như ô tướng, đội hình (gồm cấp thẻ, 2026-12-04): lên cấp thẻ cũng thấy số tăng
            if (p.power) p.power.text = NumFmt.Short(HeroStats.Power(cfg, hero, Teams.MemberOf(s, id, d)));
            p.statNote.text = Loc.F("Ở cấp {0}", s.level) + (hp.owned && !NoStars ? $", {tierText}" : "") +
                              (badge > 0 ? Loc.F(", huy hiệu {0} +{1:0}%", Badges.TierName(cfg, badge), Badges.Bonus(cfg, badge) * 100) : "");
            if (p.evolution)
            {
                p.evolution.Bind(hero, hp.star, hp.owned, cfg);
                p.evolution.ShowLook(hp.owned ? StarTier.ShownTier(cfg, hero, hp) : -1, PickLook); // dạng hiển thị: chạm chân dung mốc
            }
            // hướng A: nút Dạng mở bảng dạng (tướng đã có, dòng nhiều dạng); bong bóng Tiến hóa tắt tới phần hàng nút bên dưới
            if (p.looksButton)
            {
                p.looksButton.gameObject.SetActive(hp.owned && StarTier.Tiers(hero) > 1);
                p.looksButton.SetText(Loc.T("Dạng"));
                p.looksButton.FitWidth();
                p.looksButton.SetOnClick(() => ShowLooks(true));
            }
            if (p.looksClose) p.looksClose.OnClick = () => ShowLooks(false);
            if (p.looksTitle) p.looksTitle.text = Loc.T("Các dạng");
            if (p.evoBubble)
            {
                p.evoBubble.gameObject.SetActive(false);
                if (p.evoCaption) p.evoCaption.gameObject.SetActive(false);
            }
            if (p.hackStar)
            {
                p.hackStar.gameObject.SetActive(true); // hiện cả ở bản build để thử trên máy (người dùng dặn 2026-11-06)
                p.hackStar.SetText(!hp.owned ? Loc.T("Hack: nhận") : hp.star < StarTier.MaxStar ? $"Hack: {StarTier.Label(cfg, hero, StarTier.NextStop(cfg, hero, hp.star))}" : Loc.T("Hack: 1 sao"));
                p.hackStar.FitWidth();
                p.hackStar.SetOnClick(HackStar);
            }

            // ---------- tướng chưa có: mảnh, nơi rơi ----------
            p.shardBox.SetActive(!hp.owned);
            if (!hp.owned)
            {
                p.shardTitle.text = Loc.F("Chưa có: cần {0}", Ico.N(hero.shards, Ico.Shard));
                p.shardBar.Set(hp.shards, hero.shards, 0, $"{hp.shards}/{hero.shards}", true);
                p.drops.text = HeroDetail.DropSources(d, hero);
            }

            // ---------- 3 thẻ riêng: dưới thẻ là nút lên cấp (đủ bản sao), thanh bản sao hoặc "Cấp tối đa" ----------
            float rowH = hp.owned ? CardH + SlotH : CardH;
            p.cardRow.preferredHeight = rowH;
            LayoutCards(rowH);
            bool anyUp = false;
            if (p.cardsTitle) p.cardsTitle.text = Loc.F("Thẻ bài của {0}", hero.name);
            for (int i = 0; i < p.cards.Length; i++)
            {
                var c = p.cards[i];
                var slot = Progress.Slots[i];
                var card = d.Card(Progress.CardOf(hero, slot));
                var cp = hp.Card(slot);
                c.col.sizeDelta = new Vector2(c.col.sizeDelta.x, rowH);
                int lv = cp.lv;
                c.card.Bind(card, lv, Icon(card.icon), null, () => App.Modals.Open(cardDetail).Show(card, lv));
                if (i < auras.Length) BindAura(i, card);
                bool maxLv = cp.lv >= cfg.cardMax;
                bool canUp = hp.owned && Progress.CanUpCard(s, cfg, id, slot);
                c.max.gameObject.SetActive(hp.owned && maxLv);
                c.bar.gameObject.SetActive(hp.owned && !maxLv && !canUp);
                if (hp.owned && !maxLv)
                {
                    int req = Progress.CardReq(cfg, cp.lv);
                    c.bar.Set(Mathf.Min(cp.copies, req), req, 0, Loc.F("{0}/{1} bản sao", cp.copies, req), true);
                }
                c.up.gameObject.SetActive(canUp);
                anyUp |= canUp;
                if (!canUp) continue;
                // hướng dẫn người mới (C10): nâng Chiêu của tướng đồng hành. Bước ghi xong ngay trong hàm bấm, không chờ lớp phủ thấy cú
                // chạm: nút và lớp phủ cùng nhận một cú chạm mà không có thứ tự chạy cố định, nút chạy trước thì nút ẩn (hết bản sao), lớp
                // phủ coi như không thấy chỗ khoanh và bỏ bước không đánh dấu (lỗi 2026-11-23: thoát ra vẫn bị ép vào nâng tiếp)
                bool tutUp = slot == CardSlot.Skill && id == s.starter && !Tutorial.Done(s, Tutorial.UpCard);
                if (slot == CardSlot.Skill && id == s.starter)
                {
                    Guide.Mark("hero.up.skill", c.up);
                    if (tutUp) UpCardGuide(Loc.F("{0} cấp {1}: mạnh thêm 15%.", card.name, cp.lv + 1));
                }
                string label = Loc.F("Lên cấp {0}", cp.lv + 1);
                c.up.name = "nut_" + label;
                c.up.SetText(label);
                var cardRt = (RectTransform)c.card.transform;
                c.up.SetOnClick(() =>
                {
                    var before = Measure();
                    if (!Progress.UpCard(s, cfg, id, slot)) return;
                    if (tutUp)
                    {
                        Guide.Skip(Tutorial.Heroes, Tutorial.HeroTile, Tutorial.UpCard);
                        Guide.Force(Tutorial.UpCard + "b", "bar.back", Loc.T("Về sảnh xem có gì mới!"));
                    }
                    App.Audio.Play("level");
                    Haptics.Play(Haptic.LevelUp);
                    App.Save.Save();
                    onChange?.Invoke();
                    Render(HeroViewer.Skill);
                    // thẻ nảy, dòng "Cấp n" + lực chiến tăng trôi lên trên thẻ (thay thông báo chữ "lên cấp!" ở đầu màn)
                    ShowGain(before, 0, cardRt, new GainLine(Icon("up"), Loc.F("Cấp {0}", hp.Card(slot).lv)));
                });
            }
            // nút Thẻ bài phồng nhịp khi có thẻ lên cấp được (thẻ không còn nằm sẵn trong hộp để thấy nút Lên cấp)
            if (p.cardsPulse)
            {
                p.cardsPulse.enabled = anyUp;
                if (!anyUp) p.cardsPulse.transform.localScale = Vector3.one;
            }

            // ---------- hàng nút (tướng đã có) ----------
            p.teamRow.SetActive(hp.owned);
            p.evolveNeed.gameObject.SetActive(hp.owned);
            if (p.evolveBar) p.evolveBar.transform.parent.gameObject.SetActive(hp.owned);
            if (!hp.owned) return;

            // tiềm năng: mở hộp khoá ô, khai phá; nhịp phồng khi còn kết quả khai phá chưa chọn
            p.potentialButton.SetOnClick(() =>
            {
                var before = Measure();
                PotentialPanel.Open(id, () =>
                {
                    onChange?.Invoke();
                    Render(null);
                    ShowGain(before); // khoá / đổi dòng tiềm năng làm chỉ số đổi: đếm lại lực chiến, dòng tăng trên đầu tướng
                });
            });
            bool fresh = hp.potentialNew != null;
            p.potentialPulse.enabled = fresh;
            if (!fresh) p.potentialButton.transform.localScale = Vector3.one;

            // lên sao (hàng nút dưới, chỉ mảnh) và tiến hóa (nút xanh lá trên thanh tiến hóa, đá + cấp, đổi hình): hai nút riêng
            var step = Progress.NextStep(s, d, id);
            int next = StarTier.NextStop(cfg, hero, hp.star);
            int tier = StarTier.TierOf(cfg, hero, hp.star), tiers = StarTier.Tiers(hero);
            // dạng của sao kế tiếp (tiến hóa đổi dạng thì phải đọc animation mới): đọc trước ở luồng phụ để bấm không khựng
            if (step != Progress.StarStep.Max) Game.AolaActor.Prewarm(HeroArt.FormOf(hero, next).aola);
            int Gain(int from, int to) => Mathf.RoundToInt((float)((HeroStats.StarMult(cfg, to) / HeroStats.StarMult(cfg, from) - 1) * 100));
            string LvNeed(int lv) => lv <= 0 || s.level >= lv ? "" : Loc.F(" · cần cấp {0} (đang {1})", lv, s.level);

            // hướng A: bong bóng Tiến hóa cạnh tướng chỉ hiện ở bước tiến hóa (chưa tới thì không báo gì); nhún khi đủ đá + cấp; đủ cấp
            // mà thiếu đá vẫn bấm được để chào Gói Tiến Hóa (như nút trên thanh cũ)
            if (NoStars)
            {
                if (tier + 1 < tiers && step == Progress.StarStep.Evolve)
                {
                    int toStar = StarTier.TierStartStar(cfg, hero, tier + 1);
                    var evoCost = Progress.EvolveCost(cfg, hero, StarTier.Tier(toStar));
                    bool can = Progress.CanEvolve(s, d, id);
                    bool shortStones = !can && Offers.EvoShort(s, d, id) > 0;
                    p.evoBubble.gameObject.SetActive(true);
                    p.evoBubble.SetText(Loc.T("Tiến hóa!"));
                    p.evoBubble.Interactable = can || shortStones;
                    p.evoBubble.SetOnClick(() =>
                    {
                        if (Progress.CanEvolve(App.Save.Data, App.Data, id)) DoEvolve(hero);
                        else EvoShortTap();
                    });
                    if (p.evoPulse) p.evoPulse.enabled = can;
                    if (!can) p.evoBubble.transform.localScale = Vector3.one;
                    if (p.evoCaption)
                    {
                        p.evoCaption.gameObject.SetActive(true);
                        p.evoCaption.text = Ico.N(s.evoStones + "/" + evoCost.stones, Ico.Evo) +
                                            (s.level < evoCost.level ? Loc.F(" · cấp {0}", evoCost.level) : "");
                    }
                }
            }
            // nút Tiến hóa trên thanh: sang bậc kế (hiện cả khi chưa tới sao cuối bậc, mờ, để thấy chỗ tiến hóa)
            else if (p.evolution)
            {
                if (tier + 1 < tiers)
                {
                    int toStar = StarTier.TierStartStar(cfg, hero, tier + 1);
                    var evoCost = Progress.EvolveCost(cfg, hero, StarTier.Tier(toStar));
                    bool atGate = step == Progress.StarStep.Evolve;
                    bool can = atGate && Progress.CanEvolve(s, d, id);
                    string caption = atGate
                        ? Ico.N(s.evoStones + "/" + evoCost.stones, Ico.Evo) + (s.level < evoCost.level ? Loc.F(" · cấp {0}", evoCost.level) : "")
                        : Loc.F("cần {0} 5 sao", StarTier.Name(tier));
                    // đủ cấp mà thiếu đá (2026-12-01): nút vẫn bấm được (không nhịp phồng) để chào Gói Tiến Hóa đúng số đá còn thiếu
                    bool shortStones = atGate && !can && Offers.EvoShort(s, d, id) > 0;
                    p.evolution.ShowEvolve(tier + 1, caption, can || shortStones, can, () =>
                    {
                        if (Progress.CanEvolve(App.Save.Data, App.Data, id)) DoEvolve(hero);
                        else EvoShortTap();
                    });
                }
                else p.evolution.ShowEvolve(-1, "", false, false, null);
            }

            bool ok = false;
            if (step == Progress.StarStep.Max)
            {
                p.evolveNeed.text = NoStars ? Loc.T("Đã tối đa: mảnh nhận thêm đổi thành bản sao thẻ")
                    : Loc.F("Đã đạt {0}, tối đa: mảnh nhận thêm đổi thành bản sao thẻ", tierText);
                EvolveBar(Icon("star"), UiStars.TierColor(tiers - 1), 1, 1, Loc.T("Tối đa"));
            }
            else if (step == Progress.StarStep.StarUp)
            {
                var c = Progress.StarUpCost(cfg, hero, hp.star);
                ok = Progress.CanStarUp(s, d, id);
                p.evolveNeed.text = NoStars
                    ? Loc.F("Nâng cấp (+{0}% chỉ số): {1} {2}{3}", Gain(hp.star, next), Ico.N(hp.shards + "/" + c.shards, Ico.Shard), hero.name, LvNeed(c.level))
                    : Loc.F("Lên {0} (+{1}% chỉ số): {2} {3}{4}", StarTier.Label(cfg, hero, next), Gain(hp.star, next), Ico.N(hp.shards + "/" + c.shards, Ico.Shard), hero.name, LvNeed(c.level));
                EvolveBar(Icon("shard"), Color.white, hp.shards, c.shards, Loc.F("{0}/{1} mảnh", hp.shards, c.shards));
            }
            else
            {
                // sao cuối bậc: lên sao dừng, chờ tiến hóa ở nút trên thanh; thanh mảnh tính cho lần lên sao đầu của bậc sau
                var gate = Progress.EvolveCost(s, d, id);
                var after = Progress.StarUpCost(cfg, hero, next);
                string form = HeroArt.FormOf(hero, next).name;
                p.evolveNeed.text = (NoStars
                                        ? Loc.F("Đủ điều kiện tiến hóa: chạm Tiến hóa cạnh tướng để thành {0} (+{1}% chỉ số; ", form, Gain(hp.star, next))
                                        : Loc.F("Đủ {0}: bấm Tiến hóa trên thanh để thành {1} (+{2}% chỉ số; ", tierText, form, Gain(hp.star, next))) +
                                    Ico.N(gate.stones, Ico.Evo) + (gate.level > 0 ? Loc.F(", cấp {0}", gate.level) : "") + ")";
                EvolveBar(Icon("shard"), Color.white, hp.shards, after.shards, Loc.F("{0}/{1} mảnh", hp.shards, after.shards));
            }
            p.evolveButton.gameObject.SetActive(true);
            p.evolveButton.name = "nut_len_sao";
            p.evolveButton.SetText(step == Progress.StarStep.Max ? Loc.T("Tối đa") : NoStars ? Loc.T("Nâng cấp") : Loc.T("Lên sao"));
            p.evolveButton.SetOnClick(() =>
            {
                var st = Progress.NextStep(s, d, id);
                var before = Measure();
                if (!Progress.StarUp(s, d, id))
                {
                    App.Toasts.Show(st == Progress.StarStep.Max ? (NoStars ? Loc.T("Đã tối đa") : Loc.T("Đã tối đa sao"))
                        : st == Progress.StarStep.Evolve
                            ? (NoStars ? Loc.T("Đủ rồi: chạm Tiến hóa cạnh tướng")
                                : Loc.F("Đủ 5 sao {0}: bấm Tiến hóa trên thanh", StarTier.Name(StarTier.TierOf(cfg, hero, s.Hero(id).star))))
                        : Loc.T("Chưa đủ mảnh hoặc cấp"), Icon("info"));
                    return;
                }
                App.Audio.Play("level");
                Haptics.Play(Haptic.LevelUp);
                // hướng A: không còn thông báo chữ "+2% chỉ số" ở đầu màn; tăng bao nhiêu hiện ngay trên tướng và viên lực chiến (ShowGain)
                if (!NoStars) App.Toasts.Show(Loc.F("{0} lên {1}!", hero.name, StarTier.Label(cfg, hero, s.Hero(id).star)), Icon("star"));
                App.Save.Save();
                onChange?.Invoke();
                Render(null);
                ShowGain(before);
            });
            p.evolveButton.Interactable = ok;
            p.evolvePulse.enabled = ok;
            if (!ok) p.evolveButton.transform.localScale = Vector3.one;

            // đội
            bool inTeam = s.team.Contains(id);
            string teamLabel = inTeam ? Loc.T("Bỏ khỏi đội") : Loc.T("Cho vào đội");
            p.team.name = "nut_" + teamLabel;
            p.team.SetText(teamLabel);
            p.team.SetRole(inTeam ? BtnColor.Paper : BtnColor.Blue);
            p.team.SetOnClick(() =>
            {
                if (inTeam) s.team.Remove(id);
                else if (s.team.Count >= Progress.TeamSlots(s))
                {
                    App.Toasts.Show(Loc.F("Đội đã đủ {0} tướng: bỏ bớt một tướng trước", Progress.TeamSlots(s)), Icon("team"));
                    return;
                }
                else s.team.Add(id);
                App.Save.Save();
                onChange?.Invoke();
                Render(null);
            });
        }

        const float StarSize = 44; // cỡ sao cạnh tên tướng

        // bấm Tiến hóa khi đủ cấp mà thiếu đá (người dùng chọn 2026-12-01 sau giả lập 500 người: đá tiến hóa là nút kẹt thật): chào Gói
        // Tiến Hóa đúng số đá còn thiếu (bộ máy ưu đãi: trần popup chung, mỗi ngày một gói mới, còn hạn thì hiện lại); không chào được thì
        // hỏi sang mục Trứng tướng của Cửa hàng (gói đá ngày, gói đá tuần)
        void EvoShortTap()
        {
            var s = App.Save.Data;
            var d = App.Data;
            int need = Offers.EvoShort(s, d, id);
            if (need <= 0) return;
            if (OfferHost.ShowNow(new OfferCtx { e = OfferEvent.EvolveShort, hero = id }, bought =>
                {
                    if (!bought) return;
                    onChange?.Invoke();
                    Render(null);
                }))
                return;
            App.Modals.Confirm(Loc.T("Thiếu đá tiến hóa"), Loc.F("Còn thiếu {0}. Xem gói đá ở Cửa hàng?", Ico.N(need, Ico.Evo)), Loc.T("Cửa hàng"),
                () => ShopPage.Open("eggs"), null, BtnColor.Green);
        }

        // tiến hóa (nút trên thanh tiến hóa): đá + cấp, sang bậc sau, đổi hình
        void DoEvolve(HeroDef hero)
        {
            var s = App.Save.Data;
            var d = App.Data;
            var before = Measure();
            if (!Progress.Evolve(s, d, id))
            {
                App.Toasts.Show(Loc.T("Chưa đủ đá tiến hóa hoặc cấp"), Icon("info"));
                return;
            }
            App.Audio.Play("level");
            Haptics.Play(Haptic.LevelUp);
            int now = s.Hero(id).star;
            App.Toasts.Show(NoStars ? Loc.F("Tiến hóa thành {0}!", HeroArt.FormOf(hero, now).name)
                : Loc.F("{0} tiến hóa: {1}!", HeroArt.FormOf(hero, now).name, StarTier.Label(d.Cfg, hero, now)), Icon("star"));
            App.Save.Save();
            onChange?.Invoke();
            BindViewer(); // qua bậc là đổi dạng
            Render(HeroViewer.Skill);
            ShowGain(before, EvolveGainDelay, null, null, false); // chờ clip tiến hóa khoe dạng mới rồi mới hiện số tăng
        }

        // ---------- phản hồi tăng sức mạnh (người dùng 2026-12-04, học Clash of Critters; PowerGainFx) ----------
        // Mỗi lần nâng (Nâng cấp, Lên cấp thẻ, Tiến hóa, Tiềm năng, hack): viên lực chiến đếm từ số cũ lên số mới rồi nảy, "+chênh" bật ra;
        // các dòng Công / Máu / Thủ tăng nảy lên lần lượt trên đầu tướng và trôi đi; tướng nén xuống rồi bật lên, chớp trắng, vòng sakuga
        // dưới chân + lấp lánh. Lên cấp thẻ: dòng "Cấp n" + lực chiến tăng trôi lên trên chính thẻ đó (lớp thẻ phủ kín sân khấu), thẻ nảy.
        const float EvolveGainDelay = 1.1f;

        struct Snap
        {
            public Stats st;
            public int power;
        }

        Snap Measure()
        {
            var s = App.Save.Data;
            var d = App.Data;
            var h = d.Hero(id);
            return new Snap
            {
                st = HeroStats.Compute(d.Cfg, h, s.level, s.Hero(id).star, false, Potential.Mods(s, d, h)),
                power = HeroStats.Power(d.Cfg, h, Teams.MemberOf(s, id, d)),
            };
        }

        // gọi sau Render; card: thẻ vừa lên cấp (dòng tăng hiện trên thẻ); extra: dòng đầu thêm; boost: tướng bung sức
        void ShowGain(Snap before, float delay = 0, RectTransform card = null, GainLine? extra = null, bool boost = true)
        {
            if (App.Save?.Data == null || !App.Save.Data.Hero(id).owned) return;
            var after = Measure();
            if (p.power && after.power != before.power)
                PowerGainFx.Count(p.power, before.power, after.power, v => NumFmt.Short(v), delay + 0.12f);
            var lines = new System.Collections.Generic.List<GainLine>();
            if (extra.HasValue) lines.Add(extra.Value);
            void Add(string icon, double a, double b)
            {
                if (b - a >= 1) lines.Add(new GainLine(Icon(icon), PowerGainFx.Plus(b - a)));
            }
            if (card)
            {
                Add("sword", before.power, after.power);
                var layer = p.cardsLayer ? (RectTransform)p.cardsLayer.transform : (RectTransform)card.parent;
                var r = card.rect;
                var at = layer.InverseTransformPoint(card.TransformPoint(new Vector3(r.center.x, r.yMax - r.height * 0.3f, 0)));
                PowerGainFx.Tips(layer, at, lines, delay);
                UiMotion.Of(card).Punch(1.4f);
                PowerGainFx.Sparkle(this, card, 4);
                return;
            }
            Add("fist", before.st.atk, after.st.atk);
            Add("heart", before.st.hp, after.st.hp);
            Add("shield", before.st.def, after.st.def);
            if (lines.Count == 0) return;
            var stage = (RectTransform)p.viewer.transform.parent;
            PowerGainFx.Tips(stage, stage.InverseTransformPoint(p.viewer.BodyPoint(0.8f)), lines, delay + 0.08f);
            if (!boost) return;
            p.viewer.Boost();
            var fx = SakugaFx.For(this);
            if (!fx || !fx.isActiveAndEnabled) return;
            var feet = fx.Local(p.viewer.BodyPoint(0));
            fx.Ring(feet, 70, 16, 0.5f, 5);
            for (int i = 0; i < 4; i++)
            {
                var q = fx.Local(p.viewer.BodyPoint(UnityEngine.Random.Range(0.35f, 1f))) +
                        new Vector2(UnityEngine.Random.Range(-1f, 1f) * viewSize * 0.22f * fx.ScaleOf(stage), 0);
                fx.Later(0.1f + i * 0.07f, () => fx.Kira(q, UnityEngine.Random.Range(8f, 12f), 0.6f));
            }
        }

        // dạng hiển thị (người dùng dặn 2026-11-30): chạm chân dung mốc tier trên thanh tiến hóa. Mốc đã tới thì tướng hiện hình đó ở
        // mọi nơi (ô xem, ô tướng, ảnh thẻ, đội, Nhà, trận), chỉ số vẫn theo sao thật; mốc chưa tới (bóng sẫm) thì báo cần tiến hóa.
        // Tiến hóa lên bậc mới thì về hình mới (Progress.Evolve), chọn lại được. true khi chọn được (kể cả chạm mốc đang hiện).
        bool PickLook(int tier)
        {
            var s = App.Save.Data;
            var d = App.Data;
            var hero = d.Hero(id);
            var hp = s.Hero(id);
            if (!hp.owned) return false;
            if (tier > StarTier.TierOf(d.Cfg, hero, hp.star))
            {
                App.Audio.Play("error");
                App.Toasts.Show(NoStars ? Loc.T("Tiến hóa để mở dạng này") : Loc.F("Tiến hóa lên {0} để mở dạng này", StarTier.Name(tier)), Icon("lock"));
                return false;
            }
            if (tier == StarTier.ShownTier(d.Cfg, hero, hp)) return true; // đang hiện rồi
            ShowLooks(false); // bảng dạng: đóng để thấy hình mới trên sân khấu
            if (!Progress.SetLook(s, d, id, tier)) return false;
            App.Save.Save();
            App.Audio.Play("pick");
            App.Toasts.Show(Loc.F("Hiện dạng {0}", HeroArt.FormOf(hero).name), Icon("eye"));
            onChange?.Invoke();
            BindViewer(false); // đổi hình ngay, không phát clip tiến hóa (về dạng nhỏ hơn)
            Render(null);
            HeroVoice.Play(hero, 0, 0.15f);
            lastShow = null;
            showAt = Time.unscaledTime + 1.2f; // dạng mới diễn một đòn sớm
            return true;
        }

        // lớp bảng dạng (hướng A): bật thì phủ đen mờ, thanh dạng nảy lên; chạm nền hoặc chọn được một dạng thì đóng
        void ShowLooks(bool on)
        {
            if (!p.looksLayer) return;
            if (p.looksLayer.gameObject.activeSelf == on) return;
            p.looksLayer.gameObject.SetActive(on);
            p.looksLayer.alpha = 1;
            p.looksLayer.blocksRaycasts = p.looksLayer.interactable = on;
            if (!on) return;
            App.Audio.Play("open");
            if (p.evolution) UiMotion.Of(p.evolution).Punch(0.8f);
        }

        // thanh mảnh của lần lên sao kế (prefab chưa dựng thanh thì bỏ qua)
        void EvolveBar(Sprite icon, Color tint, int have, int need, string text)
        {
            if (p.evolveIcon)
            {
                Theme.SetSprite(p.evolveIcon, icon);
                p.evolveIcon.color = tint;
            }
            if (p.evolveBar) p.evolveBar.Set(Mathf.Min(have, need), need, 0, text, true);
        }
    }
}

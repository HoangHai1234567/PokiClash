// Hộp kết quả trận (prefab Assets/04 Prefabs/Dialogs/TranKetQua, bắt buộc): con dấu Thắng/Thua, tên ải, số hiệp và sát thương,
// hàng ô thưởng (Items/OThuong trong hàng "thuong", menu "PokiClash/Prefab/Hộp thoại và màn/Popup gọn (ô thưởng, đội hình, lực chiến)" dựng) hoặc
// lời khuyên khi thua, tối đa 4 nút (dựng sẵn, bật theo trận: ải thường, Hang, Đền Huy Hiệu).
// Thắng / thua rõ hơn (2026-12-04, người dùng: "phần thắng/thua vẫn chưa rõ ràng về âm thanh và hình ảnh"): đội mình đứng trên mép trên
// tờ giấy diễn mừng / ủ rũ (ResultTeamRow, gọi Team sau Show), con dấu đóng có nhịp (thắng: đỏ đập mạnh, nảy; thua: xám rơi nặng, nghiêng
// thêm). Khung đội và ô dấu hiện dần dựng bằng menu "PokiClash/Prefab/Hộp thoại và màn/Kết quả trận: đội diễn thắng thua"; prefab chưa
// chạy menu thì không có hàng tướng, dấu vẫn đóng (không mờ dần).
using System;
using PokiClash.Core;
using PokiClash.UI;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace PokiClash
{
    public sealed class BattleResultDialog : Dialog
    {
        [SerializeField] UiStamp stamp;
        [SerializeField] TextMeshProUGUI title, stats, tips;
        [SerializeField] SketchButton[] buttons;
        [SerializeField] RewardTile tilePrefab;
        [SerializeField] RectTransform tileRow;
        [SerializeField] SketchButton adButton; // nút quảng cáo riêng dưới lời khuyên (Tiếp sức / Nhận ×2, GD_Claude/26 mục 8.1), menu "PokiClash/Prefab/Hộp thoại và màn/Cửa hàng: dựng hết"
        [SerializeField] ResultTeamRow teamRow; // đội mình trên mép trên tờ giấy (khung "doi_minh"), menu "PokiClash/Prefab/Hộp thoại và màn/Kết quả trận: đội diễn thắng thua"
        [SerializeField] CanvasGroup stampGroup; // ô con dấu "o_con_dau": dấu hiện dần lúc đóng (cùng menu)
        int used;
        bool collected; // icon thưởng đã bay (một lần mỗi hộp)

        // rời hộp: icon từng ô thưởng bay về ô chứa (RewardFly; màn trận không có ô chứa thì bay về hướng chỗ ô chứa rồi mờ)
        void Collect()
        {
            if (collected) return;
            collected = true;
            int i = 0;
            foreach (Transform c in tileRow)
                if (c.gameObject.activeSelf && c.TryGetComponent<RewardTile>(out var t))
                    RewardFly.Send(t.Dest, t.FlyIcon, t.FlyFrom, t.Amount, 0.08f * i++);
        }

        // Dùng khi nướng prefab (Editor).
        public void Setup(UiStamp stampView, TextMeshProUGUI titleText, TextMeshProUGUI statsText, TextMeshProUGUI tipsText, SketchButton[] btns,
            RewardTile tile, RectTransform row)
        {
            stamp = stampView;
            title = titleText;
            stats = statsText;
            tips = tipsText;
            buttons = btns;
            tilePrefab = tile;
            tileRow = row;
        }

        // Dùng khi nướng prefab (Editor): hàng tướng, ô con dấu
        public void SetupTeam(ResultTeamRow row, CanvasGroup stampCell)
        {
            teamRow = row;
            stampGroup = stampCell;
        }

        // titleSize: 40 (ải thường), 38 (Hang, Đền). Sau đó gọi Reward / Tips / Button theo thứ tự hiện.
        public void Show(bool win, string titleText, float titleSize, string statsText)
        {
            stamp.Set(win ? Loc.T("Thắng!") : Loc.T("Thua rồi"), win ? Theme.Red : Theme.Hex("#6f6a7a"));
            title.text = titleText;
            title.fontSize = titleSize;
            stats.text = statsText;
            tips.gameObject.SetActive(false);
            for (int i = tileRow.childCount - 1; i >= 0; i--) Destroy(tileRow.GetChild(i).gameObject);
            tileRow.gameObject.SetActive(false);
            used = 0;
            collected = false;
            foreach (var b in buttons) b.gameObject.SetActive(false);
            if (adButton) adButton.gameObject.SetActive(false);
            if (teamRow) teamRow.Clear(); // hộp gọi Show lại: hàng tướng cũ đi, chờ Team
            StartStamp(win);
        }

        // ---------- con dấu đóng ----------
        // Thắng: dấu đỏ từ to (2,1, xoay thêm -12°) đập xuống giấy, chạm ở StampHit (lún 0,9), nảy 1,06 rồi đứng. Thua: dấu xám rơi từ trên
        // (cao 150) xuống nhanh dần, chạm ở StampHit, nảy thấp một nhịp, đứng nghiêng thêm LoseTilt (−6° → −8,5°: góc dưới vẫn trong khe
        // 20 trên dòng tên ải, xem UiFixMenu 4b). Chạm giấy trùng tiếng "stamp" (nơi gọi phát sau Show 0,12 giây). UiStamp là kit dùng
        // chung nên chỉ dời / xoay / phóng Rect của nó quanh chỗ, góc, cỡ gốc (đọc lần đầu).
        const float StampHit = 0.12f, StampLen = 0.36f, LoseTilt = -2.5f;
        float stampT = -1;
        bool stampWin, stampRead;
        Vector2 stampPos;
        float stampRot;
        Vector3 stampScale;

        void StartStamp(bool win)
        {
            var r = stamp.Rect;
            if (!stampRead)
            {
                stampRead = true;
                stampPos = r.anchoredPosition;
                stampRot = Mathf.DeltaAngle(0, r.localEulerAngles.z);
                stampScale = r.localScale;
            }
            stampWin = win;
            stampT = 0;
            StampPose(0);
        }

        void Update()
        {
            if (stampT < 0) return;
            stampT = Mathf.Min(StampLen, stampT + Mathf.Min(0.05f, Time.unscaledDeltaTime));
            StampPose(stampT);
            if (stampT >= StampLen) stampT = -1;
        }

        void StampPose(float t)
        {
            float s = 1, rot = 0, y = 0, a = 1;
            if (t < StampHit)
            {
                float k = t / StampHit, e = k * k; // nhanh dần tới lúc chạm
                if (stampWin)
                {
                    s = Mathf.Lerp(2.1f, 0.9f, e);
                    rot = Mathf.Lerp(-12, 0, e);
                    a = Mathf.Clamp01(k / 0.4f);
                }
                else
                {
                    y = Mathf.Lerp(150, 0, e);
                    s = Mathf.Lerp(1.12f, 1, e);
                    rot = Mathf.Lerp(3, LoseTilt * 1.5f, e);
                    a = Mathf.Clamp01(k / 0.5f);
                }
            }
            else
            {
                float k = Mathf.Clamp01((t - StampHit) / (StampLen - StampHit));
                if (stampWin)
                {
                    // lún 0,9 → nảy 1,06 (đầu ~1/3) → đứng 1
                    s = k < 0.33f ? Mathf.Lerp(0.9f, 1.06f, 1 - (1 - k / 0.33f) * (1 - k / 0.33f))
                        : Mathf.Lerp(1.06f, 1, Smooth((k - 0.33f) / 0.67f));
                }
                else
                {
                    // nảy thấp một nhịp (cao 10), lắc về góc nghiêng cuối
                    y = 10 * Mathf.Sin(Mathf.Clamp01(k / 0.6f) * Mathf.PI);
                    rot = Mathf.Lerp(LoseTilt * 1.5f, LoseTilt, Smooth(k));
                }
            }
            var r = stamp.Rect;
            r.anchoredPosition = stampPos + new Vector2(0, y);
            r.localScale = stampScale * s;
            r.localEulerAngles = new Vector3(0, 0, stampRot + rot);
            if (stampGroup) stampGroup.alpha = a;
        }

        static float Smooth(float k)
        {
            k = Mathf.Clamp01(k);
            return k * k * (3 - 2 * k);
        }

        // nút quảng cáo thưởng (ghi lượt còn); xem xong thì onOk (hộp vẫn mở nếu keep, không thì đóng rồi gọi)
        public SketchButton AdButton(string label, string placement, bool keep, Action onOk)
        {
            if (!adButton || !Ads.Ready || Ads.Left(placement) <= 0) return null;
            adButton.gameObject.SetActive(true);
            adButton.name = "nut_qc_" + placement;
            adButton.SetRole(BtnColor.Blue);
            Ads.Bind(adButton, label, placement);
            adButton.SetOnClick(() => Ads.Show(placement, ok =>
            {
                if (!ok) return;
                if (keep) adButton.gameObject.SetActive(false);
                else
                {
                    Collect();
                    Close();
                }
                onOk?.Invoke();
            }));
            return adButton;
        }

        // một ô thưởng trong hàng thưởng (trước dòng lời khuyên và hàng nút); người gọi gán nội dung (Item / Hero / Tag)
        public RewardTile Reward()
        {
            tileRow.gameObject.SetActive(true);
            var t = Ui.Spawn(tilePrefab, tileRow);
            App.I.StartCoroutine(ChestBox.Pop(t.Rect, 1.15f));
            return t;
        }

        // đội mình diễn thắng / thua trên hộp (2026-12-04, WinLoseMotion): gọi ngay sau Show ở mọi nơi kết trận. heroIds: mã tướng của đội
        // theo thứ tự đội (dạng hiện theo sao). Prefab chưa có khung đội (chưa chạy menu ở đầu file) thì thôi.
        public void Team(System.Collections.Generic.IList<string> heroIds, bool win)
        {
            if (teamRow) teamRow.Play(heroIds, win);
        }

        public void Tips(string text)
        {
            tips.gameObject.SetActive(true);
            tips.text = text;
        }

        // nút cỡ nhỏ, bề rộng cố định; bấm thì đóng hộp rồi gọi onClick. Trả về nút (hướng dẫn người mới khoanh nút này), hết chỗ thì null
        public SketchButton Button(string label, BtnColor color, float width, Action onClick)
        {
            if (used >= buttons.Length) return null;
            var b = buttons[used++];
            b.gameObject.SetActive(true);
            b.name = "nut_" + label;
            b.SetRole(color);
            b.SetText(label);
            b.Rect.sizeDelta = new Vector2(width, b.Rect.sizeDelta.y);
            var le = b.GetComponent<LayoutElement>();
            if (le) le.preferredWidth = width;
            b.SetOnClick(() =>
            {
                Collect();
                Close();
                onClick?.Invoke();
            });
            if (want == null || want.Length != buttons.Length) want = new float[buttons.Length];
            want[used - 1] = width;
            FitButtons();
            return b;
        }

        float[] want; // bề rộng xin của từng nút đang bật

        // hàng nút vừa tờ giấy: đủ bốn nút (Máy bi, Ải tiếp, Đánh lại, tên đảo) rộng hơn hàng thì co đều theo bề rộng xin
        // (soát UI 2026-11-23: hai nút ngoài lòi khỏi tờ)
        void FitButtons()
        {
            var row = used > 0 ? buttons[0].Rect.parent as RectTransform : null;
            if (!row) return;
            var hl = row.GetComponent<HorizontalOrVerticalLayoutGroup>();
            float gap = hl ? hl.spacing : 0, pad = hl ? hl.padding.horizontal : 0;
            // hàng tự co theo nút (ContentSizeFitter) nên lấy bề ngang tờ giấy, chừa lề 30 mỗi bên
            var paper = row.parent as RectTransform;
            float rowW = paper ? paper.rect.width - 60 : row.rect.width;
            float avail = rowW - pad - gap * (used - 1), total = 0;
            for (int i = 0; i < used; i++) total += want[i];
            float k = total > avail && total > 0 ? avail / total : 1;
            for (int i = 0; i < used; i++)
            {
                var b = buttons[i];
                float w = want[i] * k;
                b.Rect.sizeDelta = new Vector2(w, b.Rect.sizeDelta.y);
                var le = b.GetComponent<LayoutElement>();
                if (le) le.preferredWidth = w;
            }
        }
    }
}

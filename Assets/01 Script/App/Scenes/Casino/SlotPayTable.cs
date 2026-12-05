// Popup Bảng trả của lều Máy Quả (người dùng 2026-12-04: UI lều "không rõ chức năng"; bảng trả cũ là hộp chữ dài). Cùng kiểu popup nền
// tối của CasinoTableHud: năm ô 3 x 3 vẽ năm đường trúng, rồi từng dòng "hình cuộn x3 → ×N cược đường + ghi chú" (Sao, huy hiệu khách
// mời, bi, ngọc hệ gộp một dòng, 2 / 3 Rương), dòng cuối: cược chia đường và hoàn trả tính chính xác. Dựng sẵn trong prefab
// (Editor/CasinoSlotMenu), số lấy từ cấu hình lúc mở nên đổi số ở JSON không phải dựng lại.
using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using PokiClash.Core;
using PokiClash.UI;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace PokiClash
{
    public sealed class SlotPayTable : MonoBehaviour
    {
        [Serializable]
        public struct Row
        {
            public RectTransform root;
            public Image[] icons;
            public TextMeshProUGUI mult, note;
        }

        [SerializeField] RectTransform panel;
        [SerializeField] CanvasGroup group;
        [SerializeField] ClickCatcher dim;
        [SerializeField] SketchButton close;
        [SerializeField] TextMeshProUGUI title, footer;
        [SerializeField] Row[] rows;
        [SerializeField] Sprite[] symbols;
        // chiều cao tấm theo số dòng đang dùng (khớp Editor/CasinoSlotMenu.BuildPayTable): phần đầu (băng tên + 5 ô đường) tới dòng 1,
        // bước dòng, phần cuối (khoảng hở + chú thích + lề đáy)
        [SerializeField] float headH = 334, rowStep = 124, footH = 176;

        Coroutine anim;

        public bool IsOpen => gameObject.activeSelf;

        void Bind()
        {
            if (close) close.SetOnClick(Hide);
            if (dim) dim.OnClick = Hide;
        }

        // rtp: dòng hoàn trả (nơi gọi tính một lần, Slots.Exact)
        public void Show(SlotsConfig c, int bet, string rtp)
        {
            Bind();
            Fill(c, bet, rtp);
            gameObject.SetActive(true);
            transform.SetAsLastSibling();
            App.Audio.Play("click");
            if (anim != null) StopCoroutine(anim);
            anim = StartCoroutine(Pop(true));
        }

        // Điền số (không hiện, không hoạt cảnh): Show gọi, công cụ chụp xem trước prefab (Editor/CasinoSlotPreview) gọi thẳng.
        public void Fill(SlotsConfig c, int bet, string rtp)
        {
            if (title) title.text = Loc.T("Bảng trả");
            var list = new List<(int[] syms, string mult, string note)>();
            list.Add((new[] { Slots.Wild, Slots.Wild, Slots.Wild }, "×" + c.wildPays, Loc.T("Sao thay được mọi hình, trừ Rương")));
            // các hình còn lại theo trả giảm dần; ngọc hệ cùng mức gộp một dòng
            var pays = c.pays.OrderByDescending(p => p.pays).ToList();
            var gems = new List<int>();
            int gemPays = -1;
            foreach (var p in pays)
            {
                if (p.sym >= 0 && p.sym < 5 && (gemPays < 0 || gemPays == p.pays))
                {
                    gems.Add(p.sym);
                    gemPays = p.pays;
                    continue;
                }
                string note = p.sym == Slots.Badge
                    ? (c.badgeShards.Length > 0 ? Loc.F("Thêm {0} tướng khách mời (theo mức cược)", Ico.N(string.Join(" / ", c.badgeShards), Ico.Shard)) : Loc.T("Huy hiệu khách mời"))
                    : p.sym == Slots.BallSym ? Loc.T("Ba viên bi") : Loc.F("Ba {0}", SlotScene.SymName(p.sym));
                list.Add((new[] { p.sym, p.sym, p.sym }, "×" + p.pays, note));
            }
            if (gems.Count > 0) list.Add((gems.ToArray(), "×" + gemPays, Loc.T("Ba ngọc cùng một hệ")));
            list.Add((new[] { Slots.Chest, Slots.Chest }, Loc.F("×{0}", c.scatter2), Loc.T("Hai Rương ở đâu cũng được: × tổng cược")));
            list.Add((new[] { Slots.Chest, Slots.Chest, Slots.Chest }, Loc.F("{0} lượt", c.freeSpins), Loc.T("Ba Rương: lượt quay miễn phí cùng mức cược")));

            if (panel && rows.Length > 0)
                panel.sizeDelta = new Vector2(panel.sizeDelta.x, headH + Mathf.Min(list.Count, rows.Length) * rowStep + footH);
            for (int i = 0; i < rows.Length; i++)
            {
                var r = rows[i];
                bool has = i < list.Count;
                if (r.root) r.root.gameObject.SetActive(has);
                if (!has) continue;
                var (syms, mult, note) = list[i];
                int n = Mathf.Min(syms.Length, r.icons.Length);
                float size = n > 3 ? 50 : 78, step = n > 3 ? 54 : 86, x0 = 34 + size / 2; // 5 ngọc vẫn chừa chỗ cho cột ×N (x 340)
                for (int k = 0; k < r.icons.Length; k++)
                {
                    var img = r.icons[k];
                    if (!img) continue;
                    bool on = k < n;
                    img.gameObject.SetActive(on);
                    if (!on) continue;
                    int sym = syms[k];
                    img.sprite = symbols != null && sym >= 0 && sym < symbols.Length ? symbols[sym] : null;
                    img.preserveAspect = true;
                    var rt = img.rectTransform;
                    rt.anchoredPosition = new Vector2(x0 + k * step, 0);
                    rt.sizeDelta = new Vector2(size, size);
                }
                if (r.mult) r.mult.text = mult;
                if (r.note) r.note.text = note;
            }
            if (footer)
                footer.text = Loc.F("Cược {0} chia 5 đường, mỗi đường {1}: trúng trả × số này", Ico.N(bet, Ico.Ball),
                    Ico.N((bet / (float)Slots.Lines).ToString("0.#"), Ico.Ball)) + (string.IsNullOrEmpty(rtp) ? "" : "\n" + rtp);
        }

        public void Hide()
        {
            if (!gameObject.activeSelf) return;
            if (anim != null) StopCoroutine(anim);
            anim = StartCoroutine(Pop(false));
        }

        IEnumerator Pop(bool open)
        {
            float dur = open ? 0.22f : 0.14f, t = 0;
            while (t < dur)
            {
                t += Time.unscaledDeltaTime;
                float k = Mathf.Clamp01(t / dur);
                if (group) group.alpha = open ? k : 1 - k;
                if (panel)
                {
                    float s = open ? (k < 0.7f ? Mathf.Lerp(0.9f, 1.03f, k / 0.7f) : Mathf.Lerp(1.03f, 1f, (k - 0.7f) / 0.3f)) : Mathf.Lerp(1f, 0.94f, k);
                    panel.localScale = new Vector3(s, s, 1);
                }
                yield return null;
            }
            if (group) group.alpha = open ? 1 : 0;
            if (panel) panel.localScale = Vector3.one;
            anim = null;
            if (!open) gameObject.SetActive(false);
        }
    }
}

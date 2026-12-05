// Hộp Cây bi (công trình "Cây bi" trên sảnh): 5 cây, cây đã mở ghi bi đang có / sức chứa kèm thanh đầy, cây chưa mở ghi điều kiện;
// "Hái" lấy bi mọi cây (giữ phần lẻ), "Hái ×2" qua quảng cáo tree_double (3 lần mỗi ngày). Số liệu tự làm mới mỗi nửa giây.
// Prefab Assets/04 Prefabs/Dialogs/CayBi (hộp dùng chung, mở bằng TreePanel.Open); ô cây là Items/OCay.
using PokiClash.Core;
using PokiClash.Game;
using PokiClash.UI;
using TMPro;
using UnityEngine;

namespace PokiClash
{
    public sealed class TreePanel : Dialog
    {
        [SerializeField] TextMeshProUGUI info;
        [SerializeField] RectTransform row;
        [SerializeField] TreeCell cellPrefab;
        [SerializeField] SketchButton harvestBtn, doubleBtn;

        TreeCell[] trees;
        float timer;
        bool busy;

        static SaveData S => App.Save.Data;
        static GameData D => App.Data;
        static double Now => SaveService.Now();

        // Dùng khi nướng prefab (Editor).
        public void Setup(TextMeshProUGUI infoText, RectTransform treeRow, TreeCell cell, SketchButton harvest, SketchButton dbl)
        {
            info = infoText;
            row = treeRow;
            cellPrefab = cell;
            harvestBtn = harvest;
            doubleBtn = dbl;
        }

        public static void Open() => App.Modals.Open<TreePanel>().Show();

        static string Dec(double v) => v.ToString("0.#", System.Globalization.CultureInfo.InvariantCulture).Replace('.', ',');

        void Show()
        {
            for (int i = row.childCount - 1; i >= 0; i--) Destroy(row.GetChild(i).gameObject);
            var c = D.Cfg.trees;
            int n = c.unlockLevels.Count + 1;
            trees = new TreeCell[n];
            for (int i = 0; i < n; i++)
            {
                var cell = Ui.Spawn(cellPrefab, row);
                cell.name = "cay_" + i;
                cell.Rect.anchoredPosition = new Vector2((i - (n - 1) / 2f) * 158, 0);
                trees[i] = cell;
            }
            harvestBtn.SetOnClick(() => Harvest(1));
            doubleBtn.SetOnClick(Double);
            Refresh();
        }

        void Refresh()
        {
            if (trees == null || Modal == null || !Modal.IsOpen) return;
            var s = S;
            var cfg = D.Cfg;
            double now = Now;
            int stock = Trees.Stock(s, cfg, now);
            double cap = Trees.Cap(s, cfg, now);
            bool pass = AdGate.PassActive(s, now);
            int bag = BallBag.Cap(s, cfg, now);
            bool full = BallBag.Full(s, cfg, now);
            info.text = Loc.F("Mỗi cây {0} bi mỗi giờ, chứa tối đa {1:0} bi; đầy thì ngừng.", Dec(Trees.Rate(s, cfg, now)), cap) + (pass ? Loc.T(" Đang có Thẻ Phiêu Lưu (×1,5).") : "")
                + "\n" + (full ? Loc.F("Túi bi đầy ({0}/{1}): thả bi ở máy bi rồi quay lại hái.", s.balls, bag) : Loc.F("Túi bi: {0}/{1}.", s.balls, bag));
            var st = Trees.Of(s, now).stock;
            for (int i = 0; i < trees.Length; i++)
            {
                if (i < st.Count) trees[i].SetOpen(st[i], cap);
                else trees[i].SetLocked(i == 0 ? Loc.T("Qua ải 1") : Loc.F("Đạt\ncấp {0}", cfg.trees.unlockLevels[i - 1]));
            }
            harvestBtn.SetText(full && stock > 0 ? Loc.T("Túi bi đầy") : stock > 0 ? Loc.F("Hái +{0}", Mathf.Min(stock, BallBag.Room(s, cfg, now))) : Loc.T("Hái"));
            harvestBtn.Interactable = stock > 0 && !full;
            doubleBtn.gameObject.SetActive(Ads.Ready);
            Ads.Bind(doubleBtn, Loc.T("Hái ×2"), Ads.TreeDouble, stock > 0 && !full);
        }

        void Update()
        {
            if (busy) return;
            if ((timer += Time.unscaledDeltaTime) < 0.5f) return;
            timer = 0;
            Refresh();
        }

        void Harvest(int mult)
        {
            int n = Trees.Harvest(S, D.Cfg, Now, mult);
            if (n <= 0) return;
            App.Save.Save();
            App.Audio.Play("coin");
            Haptics.Play(Haptic.Reward);
            App.Toasts.Show(Loc.F("Hái {0}", Ico.N(n, Ico.Ball)) + (mult > 1 ? " (×2)" : ""), App.Art.Icon("ball"));
            App.Bars.Refresh();
            if (App.Router.CurrentRoot) App.Router.CurrentRoot.Refresh();
            Refresh();
        }

        void Double()
        {
            busy = true;
            Ads.Show(Ads.TreeDouble, ok =>
            {
                busy = false;
                if (ok) Harvest(2);
                else Refresh();
            });
        }
    }
}

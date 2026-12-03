// Sân tập của Đảo Đấu Trường (GD_Claude/40 mục 5), scene ArenaTraining, prefab Screens/ArenaTraining (menu "PokiClash/Prefab/Đảo Đấu
// Trường/Sân tập: dựng scene", Editor/ArenaFightMenu.cs). Người dùng 2026-11-30: sân tập phải khác hẳn đấu trường để khỏi nhầm với trận
// xếp hạng, nên màn này có nền riêng (bãi tập trên đồi cỏ: bảng gỗ, cổng gỗ, bù nhìn, bia, vòng dây; 03 Art/Arena/arena_tap.jpg), không
// tìm trận, không vé, không cúp, không bảng tên người chơi.
// - Hai đội đứng đối mặt trên bãi: đội mình bên trái, đội tập bên phải (chạy ra từ cổng gỗ khi đổi). Bảng gỗ: icon hệ, "Đội tập <hệ>",
//   độ mạnh · lực chiến (so với đội mình). Năm chip hệ (đội tập toàn tướng hệ đó) và ba chip Yếu / Ngang / Mạnh (lực chiến × practice);
//   vuốt trên bãi cũng đổi hệ. Đội tập chỉ có tướng người chơi đã biết (mở khoá hoặc gặp ở ải đã đánh tới, Arena.Known; người dùng
//   2026-11-30): hệ chưa biết tướng nào thì chip mờ, icon ổ khoá, chạm báo cách mở. Dải đáy: đội mình, Đổi đội, Đấu tập (vào trận ngay, ArenaRef.practice).
// - Kết trận: "Đấu lại" hoặc "Về Sân tập" (ArenaReturn.practice), giữ hệ / độ mạnh đang chọn trong phiên.
// - Lần đầu vào: gà MC (góc màn) khoanh hàng chip hệ, chip độ mạnh, nút Đấu tập (ArenaGuide.Training).
using System;
using System.Collections;
using System.Linq;
using PokiClash.Core;
using PokiClash.Game;
using PokiClash.UI;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace PokiClash
{
    public sealed class ArenaTrainingScene : SceneRoot
    {
        [Serializable]
        public struct Chip
        {
            public RectTransform root;
            public Image fill, icon;
            public TextMeshProUGUI label;
            public ClickCatcher click;
        }

        public static readonly Elem[] Elems = { Elem.Kim, Elem.Moc, Elem.Thuy, Elem.Hoa, Elem.Tho };

        [Header("Bảng gỗ")]
        [SerializeField] Image signIcon;
        [SerializeField] TextMeshProUGUI signName, signInfo;
        [Header("Bãi tập")]
        [SerializeField] ArenaSquad mine, partner;
        [SerializeField] SwipeArea swipe;
        [SerializeField] Chip[] elems, levels;
        [Header("Khung an toàn")]
        [SerializeField] TextMeshProUGUI mode;
        [SerializeField] ArenaFightScene.Face[] myFaces;
        [SerializeField] TextMeshProUGUI myPower;
        [SerializeField] SketchButton team, fight;
        [SerializeField] TeamPickerDialog pickerPrefab;

        public override string Title => Loc.T("Sân tập");
        public override string BackTo => SceneIds.Arena;

        static SaveData S => App.Save.Data;
        static GameData D => App.Data;
        static double Now => SaveService.Now();

        // chỗ đứng trên bãi (toạ độ sân khấu, arena_tap.json "san" 861..1415): đội mình nửa trái nhìn sang phải, đội tập đối xứng
        static readonly Vector3[][] Left =
        {
            new[] { new Vector3(-260, -1320, 275) },
            new[] { new Vector3(-210, -1330, 255), new Vector3(-400, -1205, 215) },
            new[] { new Vector3(-230, -1335, 245), new Vector3(-420, -1215, 205), new Vector3(-85, -1195, 195) },
        };
        static readonly Vector2 Gate = new Vector2(0, -790); // lối giữa cổng gỗ (arena_tap.json "cong")
        static readonly Vector2 FromLeft = new Vector2(-760, -1350);
        static readonly string[] LevelHex = { "#9fd38a", "#f2d27a", "#f09a7a" };

        static int elemPick = 3, levelPick = 1; // nhớ trong phiên (mặc định Hỏa, Ngang)

        ArenaFoe foe;
        float dragX;
        Coroutine swapCo;

        static Vector3[] Pick(int n) => Left[Mathf.Clamp(n, 1, Left.Length) - 1];

        static Vector3[] Mirror(Vector3[] a) => a.Select(v => new Vector3(-v.x, v.y, v.z)).ToArray();

        public static string LevelName(int k) => k == 0 ? Loc.T("Yếu") : k == 1 ? Loc.T("Ngang") : Loc.T("Mạnh");

        // ---------- dựng prefab (Editor) ----------

        public void SetupSign(Image icon, TextMeshProUGUI nameText, TextMeshProUGUI infoText)
        {
            signIcon = icon; signName = nameText; signInfo = infoText;
        }

        public void SetupYard(ArenaSquad mineSquad, ArenaSquad partnerSquad, SwipeArea swipeArea, Chip[] elemChips, Chip[] levelChips)
        {
            mine = mineSquad; partner = partnerSquad; swipe = swipeArea; elems = elemChips; levels = levelChips;
        }

        public void SetupSafe(TextMeshProUGUI modeText, ArenaFightScene.Face[] faces, TextMeshProUGUI power, SketchButton teamBtn, SketchButton fightBtn,
            TeamPickerDialog picker)
        {
            mode = modeText; myFaces = faces; myPower = power; team = teamBtn; fight = fightBtn; pickerPrefab = picker;
        }

        // ---------- vào / ra ----------

        public override void Enter(object args)
        {
            team.SetOnClick(PickTeam);
            fight.SetOnClick(Fight);
            swipe.Began = () => dragX = 0;
            swipe.Dragged = dv => dragX += dv.x;
            swipe.Ended = () =>
            {
                if (Mathf.Abs(dragX) > Screen.width * 0.06f) Choose(NextOpen(elemPick, dragX < 0 ? 1 : -1), levelPick);
            };
            swipe.Tapped = _ => Detail();
            for (int i = 0; i < elems.Length; i++)
            {
                int k = i;
                elems[i].click.OnClick = () => Choose(k, levelPick);
            }
            for (int i = 0; i < levels.Length; i++)
            {
                int k = i;
                levels[i].click.OnClick = () => Choose(elemPick, k);
            }
            mode.text = Loc.T("Sân tập: không mất vé, không tính cúp, không thưởng");
            if (!Open(elemPick)) elemPick = FirstOpen();
            mine.Fill(ArenaSquad.Of(S, D, Arena.Team(S)), Pick(Arena.Team(S).Count), false);
            StartCoroutine(mine.RunFrom(FromLeft, 0.85f));
            MakeFoe();
            Render();
            swapCo = StartCoroutine(RunPartner());
            Guide.MarkGroup(ArenaGuide.KElems, elems.Select(c => (Component)c.root).ToArray());
            Guide.MarkGroup(ArenaGuide.KLevels, levels.Select(c => (Component)c.root).ToArray());
            Guide.Mark(ArenaGuide.KTrain, fight);
            StartCoroutine(Tutor());
        }

        // lần đầu: chờ hai đội vào chỗ rồi gà MC dẫn
        IEnumerator Tutor()
        {
            for (float u = 0; u < 1f; u += Time.unscaledDeltaTime) yield return null;
            while (App.Router.Busy) yield return null;
            ArenaGuide.Training();
        }

        public override void Exit()
        {
            mine.Clear();
            partner.Clear();
        }

        public override void Refresh() => Render();

        void MakeFoe() => foe = Arena.Practice(S, D, Now, Elems[elemPick], levelPick);

        // hệ có tướng người chơi đã biết
        static bool Open(int k) => k >= 0 && k < Elems.Length && Arena.PracticePool(S, D, Elems[k]).Count > 0;

        // hệ mở đầu tiên, ưu tiên hệ của tướng đầu đội
        static int FirstOpen()
        {
            var lead = Arena.Team(S).Select(h => D.Hero(h)).FirstOrDefault(h => h != null);
            if (lead != null)
            {
                int k = Array.IndexOf(Elems, lead.elem);
                if (Open(k)) return k;
            }
            for (int k = 0; k < Elems.Length; k++)
                if (Open(k)) return k;
            return 0;
        }

        // hệ mở kế tiếp theo hướng dir (vuốt)
        static int NextOpen(int from, int dir)
        {
            for (int i = 1; i <= Elems.Length; i++)
            {
                int k = ((from + dir * i) % Elems.Length + Elems.Length) % Elems.Length;
                if (Open(k)) return k;
            }
            return from;
        }

        // ---------- vẽ ----------

        void Render()
        {
            var s = S;
            var d = D;
            var e = Elems[elemPick];
            int my = Arena.MyPower(s, d);
            Theme.SetSprite(signIcon, App.Art ? App.Art.Icon(CasinoTableScene.ElemIcon(e)) : null);
            signName.text = foe?.name ?? Loc.F("Đội tập {0}", Elements.Name(e));
            signInfo.text = foe == null ? "" : Loc.F("{0} · lực chiến {1} (đội bạn {2})", LevelName(levelPick), NumFmt.Short(foe.power), NumFmt.Short(my));
            for (int k = 0; k < elems.Length; k++)
            {
                bool on = k < Elems.Length;
                elems[k].root.gameObject.SetActive(on);
                if (!on) continue;
                // hệ chưa biết tướng nào: chip mờ, icon ổ khoá
                bool open = Open(k);
                Theme.SetSprite(elems[k].icon, App.Art ? App.Art.Icon(open ? CasinoTableScene.ElemIcon(Elems[k]) : "lock") : null);
                elems[k].icon.color = open ? Color.white : new Color(1, 1, 1, 0.6f);
                elems[k].fill.color = !open ? new Color(0.62f, 0.6f, 0.58f, 0.75f)
                    : k == elemPick ? Color.Lerp(Theme.Of(Elems[k]), Color.white, 0.25f) : new Color(1, 0.98f, 0.92f, 0.9f);
                float sc = k == elemPick ? 1.15f : 0.92f;
                elems[k].root.localScale = new Vector3(sc, sc, 1);
            }
            for (int k = 0; k < levels.Length; k++)
            {
                levels[k].label.text = LevelName(k);
                levels[k].fill.color = k == levelPick ? Theme.Hex(LevelHex[Mathf.Min(k, LevelHex.Length - 1)]) : new Color(1, 0.98f, 0.92f, 0.9f);
                float sc = k == levelPick ? 1.1f : 0.94f;
                levels[k].root.localScale = new Vector3(sc, sc, 1);
                levels[k].label.color = k == levelPick ? Theme.Text : Theme.Ink2;
            }
            var mineTeam = Arena.Team(s);
            for (int k = 0; k < myFaces.Length; k++) ArenaFightScene.BindFace(myFaces[k], k < mineTeam.Count ? d.Hero(mineTeam[k]) : null);
            myPower.text = NumFmt.Short(my);
            team.SetText(Loc.T("Đổi đội"));
            fight.Locked = foe == null || mineTeam.Count == 0;
            fight.SetText(Loc.T("Đấu tập"));
            fight.SetRole(BtnColor.Yellow);
        }

        // ---------- đội tập ----------

        IEnumerator RunPartner()
        {
            var them = ArenaSquad.Of(D, foe);
            partner.Fill(them, Mirror(Pick(them.Count)), true);
            yield return partner.RunFrom(Gate);
            swapCo = null;
        }

        void Choose(int elem, int level)
        {
            if (!Open(elem))
            {
                var e = Elems[Mathf.Clamp(elem, 0, Elems.Length - 1)];
                App.Audio.Play("error");
                App.Toasts.Show(Loc.F("Chưa gặp tướng hệ {0}: đánh ải đảo {0} hoặc mở khoá tướng hệ này", Elements.Name(e)),
                    App.Art ? App.Art.Icon("lock") : null);
                return;
            }
            if (elem == elemPick && level == levelPick) return;
            SketchButton.Sound?.Invoke("pick");
            Haptics.Play(Haptic.UiTap);
            elemPick = elem;
            levelPick = level;
            MakeFoe();
            Render();
            if (swapCo != null) StopCoroutine(swapCo);
            swapCo = StartCoroutine(Swap());
        }

        // đội tập cũ chạy về cổng (mờ dần) rồi đội mới chạy ra
        IEnumerator Swap()
        {
            float a0 = partner.Alpha;
            for (float u = 0; u < 0.12f; u += Time.unscaledDeltaTime)
            {
                partner.Alpha = a0 * (1 - u / 0.12f);
                yield return null;
            }
            yield return RunPartner();
        }

        void Detail()
        {
            if (foe == null) return;
            var d = D;
            var sb = new System.Text.StringBuilder();
            foreach (var m in foe.team)
                sb.AppendLine(Loc.F("{0} cấp {1}, {2} sao", d.Hero(m.hero)?.name ?? m.hero, m.level, m.star));
            sb.AppendLine().Append(Loc.T("Đấu tập không mất vé, không tính cúp, không có thưởng."));
            App.Modals.Alert(foe.name, sb.ToString(), Loc.T("Đóng"));
        }

        void Fight()
        {
            var s = S;
            var mineTeam = Arena.Team(s);
            if (mineTeam.Count == 0)
            {
                PickTeam();
                return;
            }
            if (foe == null) return;
            var r = new ArenaRef { slot = levelPick, practice = true, foe = foe, season = Arena.SeasonNow(Now) };
            App.Router.Go(SceneIds.Battle, new BattleArgs { stageId = 95000 + foe.slot, team = mineTeam, arena = r });
        }

        void PickTeam()
        {
            if (!pickerPrefab) return;
            var s = S;
            var dlg = App.Modals.Open(pickerPrefab);
            dlg.Show(Arena.Team(s), Progress.TeamSlots(s), foe?.hero != null ? D.Hero(foe.hero) : null, list =>
            {
                if (list != null && list.Count > 0)
                {
                    s.team = list;
                    App.Save.Save();
                    mine.Fill(ArenaSquad.Of(s, D, Arena.Team(s)), Pick(Arena.Team(s).Count), false);
                    StartCoroutine(mine.RunFrom(FromLeft, 0.85f));
                    MakeFoe();
                    if (swapCo != null) StopCoroutine(swapCo);
                    swapCo = StartCoroutine(Swap());
                }
                Render();
            });
        }
    }
}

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
// Bản 2 (người dùng 2026-12-04: "tướng đứng díu nhau quá, chọn hệ chưa nổi bật"; sprite ArtGen/Arena/tap/ve_tap.py):
// - Mỗi đội xếp tam giác có chiều sâu: tướng đại diện đứng trước sát giữa, một con lùi sau, một con ở giữa phía ngoài; giữa sân chừa khe
//   giữa hai đội; tướng xa nhỏ hơn.
// - Chọn hệ trên tấm ván đóng đinh: năm khiên tròn (lòng + vành), khiên đang chọn to, nhô lên, nhún nhẹ, lòng màu hệ, vành vàng, vầng
//   tia xoay phía sau, băng rôn tên hệ phía dưới (tia + băng trượt theo khiên đang chọn). Độ mạnh: thanh gỗ ba nấc, núm màu trượt tới nấc chọn.
// - Bảng gỗ: icon hệ, tên đội tập, viên độ mạnh màu + kiếm + lực chiến (không còn dòng chữ dài xuống hàng).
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
            public Image fill, icon, rim; // rim: vành khiên (chip hệ)
            public TextMeshProUGUI label;
            public ClickCatcher click;
        }

        public static readonly Elem[] Elems = { Elem.Kim, Elem.Moc, Elem.Thuy, Elem.Hoa, Elem.Tho };

        [Header("Bảng gỗ")]
        [SerializeField] Image signIcon, signLevelFill;
        [SerializeField] TextMeshProUGUI signName, signLevel, signPower;
        [Header("Bãi tập")]
        [SerializeField] ArenaSquad mine, partner;
        [SerializeField] SwipeArea swipe;
        [SerializeField] Chip[] elems, levels;
        [SerializeField] Image pickRays, pickTag, levelKnob; // vầng tia sau khiên chọn, băng rôn tên hệ, núm độ mạnh
        [SerializeField] TextMeshProUGUI pickName;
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

        // chỗ đứng trên bãi (toạ độ sân khấu, arena_tap.json "san" 861..1415): đội mình nửa trái nhìn sang phải, đội tập đối xứng.
        // Tam giác có chiều sâu (bản 2): chỗ 0 (đại diện, vẽ trước nhất) đứng trước sát giữa, chỗ 1 lùi sau, chỗ 2 giữa phía ngoài; xa thì nhỏ.
        // Khe giữa hai đội ~130 (tướng đại diện cao 225 rộng ~250). Thứ tự vẽ của ArenaSquad: 1, 2, 0 (sau ra trước) khớp chiều sâu.
        static readonly Vector3[][] Left =
        {
            new[] { new Vector3(-250, -1290, 250) },
            new[] { new Vector3(-205, -1315, 232), new Vector3(-385, -1112, 192) },
            new[] { new Vector3(-190, -1325, 225), new Vector3(-232, -1066, 172), new Vector3(-408, -1196, 196) },
        };
        // khiên hệ: cỡ khi chọn / không chọn, độ nhô của khiên chọn; màu
        public const float SelScale = 1.22f, IdleScale = 0.84f, Raise = 12f, EaseLen = 0.24f; // Raise khớp ArenaFightMenu.TRaise
        public static readonly Color RimOn = new Color32(0xff, 0xcf, 0x3f, 0xff), RimIdle = new Color32(0x9a, 0x64, 0x36, 0xff), RimLock = new Color32(0x8b, 0x84, 0x7b, 0xff);
        public static readonly Color DiscIdle = new Color32(0xf6, 0xea, 0xd2, 0xff), DiscLock = new Color32(0xbd, 0xb6, 0xab, 0xff);
        public static readonly string[] KnobHex = { "#8fd65e", "#ffd04a", "#ff7d5c" };
        static readonly Vector2 Gate = new Vector2(0, -790); // lối giữa cổng gỗ (arena_tap.json "cong")
        static readonly Vector2 FromLeft = new Vector2(-760, -1350);

        static int elemPick = 3, levelPick = 1; // nhớ trong phiên (mặc định Hỏa, Ngang)

        ArenaFoe foe;
        float dragX;
        Coroutine swapCo, easeCo, popCo;
        Vector2[] elemBase; // chỗ gốc của khiên hệ (prefab)

        static Vector3[] Pick(int n) => Left[Mathf.Clamp(n, 1, Left.Length) - 1];

        static Vector3[] Mirror(Vector3[] a) => a.Select(v => new Vector3(-v.x, v.y, v.z)).ToArray();

        // chỗ đứng của n tướng (partner: đội tập bên phải); dùng cả ở bản chụp xem trước (Editor/ArenaTrainingPreview)
        public static Vector3[] Stand(int n, bool partner) => partner ? Mirror(Pick(n)) : Pick(n);

        public static string LevelName(int k) => k == 0 ? Loc.T("Yếu") : k == 1 ? Loc.T("Ngang") : Loc.T("Mạnh");

        // ---------- dựng prefab (Editor) ----------

        public void SetupSign(Image icon, TextMeshProUGUI nameText, Image levelFill, TextMeshProUGUI levelText, TextMeshProUGUI powerText)
        {
            signIcon = icon; signName = nameText; signLevelFill = levelFill; signLevel = levelText; signPower = powerText;
        }

        public void SetupYard(ArenaSquad mineSquad, ArenaSquad partnerSquad, SwipeArea swipeArea, Chip[] elemChips, Chip[] levelChips, Image rays, Image tag,
            TextMeshProUGUI tagText, Image knob)
        {
            mine = mineSquad; partner = partnerSquad; swipe = swipeArea; elems = elemChips; levels = levelChips;
            pickRays = rays; pickTag = tag; pickName = tagText; levelKnob = knob;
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
            elemBase = elems.Select(c => c.root.anchoredPosition).ToArray();
            if (!Open(elemPick)) elemPick = FirstOpen();
            mine.Fill(ArenaSquad.Of(S, D, Arena.Team(S)), Pick(Arena.Team(S).Count), false);
            StartCoroutine(mine.RunFrom(FromLeft, 0.85f));
            MakeFoe();
            Render();
            Settle();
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
            var knob = Theme.Hex(KnobHex[Mathf.Clamp(levelPick, 0, KnobHex.Length - 1)]);
            if (signLevel) signLevel.text = LevelName(levelPick);
            if (signLevelFill) signLevelFill.color = knob;
            if (signPower) signPower.text = foe == null ? "" : NumFmt.Short(foe.power);
            for (int k = 0; k < elems.Length; k++)
            {
                bool on = k < Elems.Length;
                elems[k].root.gameObject.SetActive(on);
                if (!on) continue;
                // hệ chưa biết tướng nào: khiên xám, icon ổ khoá
                bool open = Open(k), sel = k == elemPick;
                Theme.SetSprite(elems[k].icon, App.Art ? App.Art.Icon(open ? CasinoTableScene.ElemIcon(Elems[k]) : "lock") : null);
                elems[k].icon.color = open ? Color.white : new Color(1, 1, 1, 0.7f);
                // lòng khiên chọn: màu hệ pha trắng (icon hệ cùng màu vẫn nổi)
                elems[k].fill.color = !open ? DiscLock : sel ? Color.Lerp(Theme.Of(Elems[k]), Color.white, 0.5f) : DiscIdle;
                if (elems[k].rim) elems[k].rim.color = !open ? RimLock : sel ? RimOn : RimIdle;
            }
            var ec = Theme.Of(e);
            if (pickRays) pickRays.color = new Color(Mathf.Lerp(ec.r, 1, 0.55f), Mathf.Lerp(ec.g, 1, 0.55f), Mathf.Lerp(ec.b, 1, 0.55f), 0.8f);
            if (pickTag) pickTag.color = Color.Lerp(ec, Color.black, 0.12f);
            if (pickName) pickName.text = Elements.Name(e);
            if (levelKnob) levelKnob.color = knob;
            for (int k = 0; k < levels.Length; k++)
            {
                levels[k].label.text = LevelName(k);
                bool sel = k == levelPick;
                levels[k].label.color = sel ? Color.white : new Color(0.95f, 0.86f, 0.72f, 0.9f);
                float sc = sel ? 1.08f : 0.94f;
                levels[k].label.transform.localScale = new Vector3(sc, sc, 1);
            }
            var mineTeam = Arena.Team(s);
            for (int k = 0; k < myFaces.Length; k++) ArenaFightScene.BindFace(myFaces[k], k < mineTeam.Count ? d.Hero(mineTeam[k]) : null);
            myPower.text = NumFmt.Short(my);
            team.SetText(Loc.T("Đổi đội"));
            fight.Locked = foe == null || mineTeam.Count == 0;
            fight.SetText(Loc.T("Đấu tập"));
            fight.SetRole(BtnColor.Yellow);
        }

        // khiên đang chọn nhún nhẹ khi không trượt
        void Update()
        {
            if (easeCo != null || elemBase == null || elemPick < 0 || elemPick >= elems.Length) return;
            var b = elemBase[elemPick];
            elems[elemPick].root.anchoredPosition = new Vector2(b.x, b.y + Raise + Mathf.Sin(Time.unscaledTime * 2.6f) * 4f);
        }

        static float BackOut(float a)
        {
            const float c = 1.9f;
            float x = a - 1;
            return 1 + (c + 1) * x * x * x + c * x * x;
        }

        // đặt ngay khiên / tia / băng / núm theo lựa chọn
        void Settle()
        {
            if (easeCo != null) StopCoroutine(easeCo);
            easeCo = null;
            Pose(null, 1);
        }

        void Animate()
        {
            if (elemBase == null) return;
            if (easeCo != null) StopCoroutine(easeCo);
            easeCo = StartCoroutine(Ease());
        }

        // from: cỡ / độ cao / x tia / x núm lúc bắt đầu trượt (null = đặt thẳng chỗ đích)
        void Pose(float[] from, float a)
        {
            if (elemBase == null) return;
            int n = elems.Length;
            float e = 1 - Mathf.Pow(1 - a, 3), back = BackOut(a);
            for (int k = 0; k < n; k++)
            {
                bool sel = k == elemPick;
                float s1 = sel ? SelScale : IdleScale, y1 = elemBase[k].y + (sel ? Raise : 0), w = sel ? back : e;
                float s = from == null ? s1 : Mathf.LerpUnclamped(from[k], s1, w);
                float y = from == null ? y1 : Mathf.LerpUnclamped(from[n + k], y1, w);
                elems[k].root.localScale = new Vector3(s, s, 1);
                elems[k].root.anchoredPosition = new Vector2(elemBase[k].x, y);
            }
            float mx = elemBase[Mathf.Clamp(elemPick, 0, n - 1)].x;
            foreach (var g in new Graphic[] { pickRays, pickTag })
                if (g)
                {
                    var rt = g.rectTransform;
                    rt.anchoredPosition = new Vector2(from == null ? mx : Mathf.LerpUnclamped(from[2 * n], mx, e), rt.anchoredPosition.y);
                }
            if (levelKnob && levelPick >= 0 && levelPick < levels.Length)
            {
                var rt = levelKnob.rectTransform;
                float kx = levels[levelPick].root.anchoredPosition.x;
                rt.anchoredPosition = new Vector2(from == null ? kx : Mathf.LerpUnclamped(from[2 * n + 1], kx, back), rt.anchoredPosition.y);
            }
        }

        IEnumerator Ease()
        {
            int n = elems.Length;
            var from = new float[2 * n + 2];
            for (int k = 0; k < n; k++)
            {
                from[k] = elems[k].root.localScale.x;
                from[n + k] = elems[k].root.anchoredPosition.y;
            }
            from[2 * n] = pickRays ? pickRays.rectTransform.anchoredPosition.x : 0;
            from[2 * n + 1] = levelKnob ? levelKnob.rectTransform.anchoredPosition.x : 0;
            for (float u = 0; u < EaseLen; u += Time.unscaledDeltaTime)
            {
                Pose(from, Mathf.Clamp01(u / EaseLen));
                yield return null;
            }
            Pose(null, 1);
            easeCo = null;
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
            bool newElem = elem != elemPick;
            elemPick = elem;
            levelPick = level;
            MakeFoe();
            Render();
            Animate();
            if (newElem && signIcon)
            {
                if (popCo != null) StopCoroutine(popCo);
                signIcon.transform.localScale = Vector3.one;
                popCo = StartCoroutine(ArenaUi.PopIn(signIcon.transform, 0, 0.26f));
            }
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

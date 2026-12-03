// Màn thử chiêu (scene SkillLab, công cụ Editor; người dùng 2026-12-01: "tạo 1 scene riêng như trong combat thật để chọn tướng và play
// animation tấn công, chiêu mana và chiêu cuối"). Dựng scene bằng menu "PokiClash/Thử/Tướng/Màn thử chiêu: dựng scene"
// (Editor/SkillLabMenu.cs); vào bằng menu "PokiClash/Thử/Tướng/Màn thử chiêu (vào Play)", hoặc mở scene SkillLab rồi bấm Play
// (SceneRoot đưa qua Boot rồi quay lại đây). PokiBuild bỏ scene này khỏi bản build (SkipScenes).
// - Lúc chạy sinh bản sao prefab màn trận Screens/Battle làm con, nên màn luôn y màn trận thật: sân, nền theo ải, bảng hai bên, hàng mặt
//   địch, dải tuyệt kỹ (UltCutIn). Bỏ BattleScene của bản sao, không gọi BattleController.Begin (không màn VS, không chia bài, không hướng dẫn).
// - Đòn chạy qua máy trận thật: mỗi lần bấm dựng một trận mới đủ máu cùng hai tướng (Battle.Create), cho bên đang chọn đủ mana và nộ
//   rồi gọi đúng hàm của trận: đánh thường = Execute với hàng thẻ trống, chiêu mana = UseInnate(Skill), chiêu cuối = UseInnate(Ult) rồi
//   Execute. Sự kiện phát bằng BattlePlayer như trận thật: tiếng, chữ tên chiêu, tia / hiệu ứng, dải tuyệt kỹ, số sát thương, trạng thái.
//   Bên bị đánh không mất máu, không gục (người dùng 2026-12-01: đỡ chờ ra sân lại; KeepFull); bên ra đòn gục vì phản đòn thì ra sân lại.
// - Bảng thử thay phần chức năng của bảng dưới (giữ nền giấy kẻ dòng): thẻ Tướng ta / Đối thủ (bên đang sửa cũng là bên ra đòn), lọc hệ,
//   lưới tướng và lính (ảnh thẻ), dạng 1–3, sàn đấu (ải 1 và mỗi ải thứ 10 của từng đảo, độ epic theo ải như BattleController.EpicOf),
//   Đánh thường / Chiêu mana / Chiêu cuối, Diễn cả 3, Ra sân lại, Hồi máu. Đổi tướng lúc đang diễn thì chờ đòn xong mới đổi.
// - Cấp hai bên = cấp người chơi, cấp thẻ theo cấp như địch (Teams.EnemyCard). Không đụng bản lưu; lựa chọn nhớ trong PlayerPrefs "SkillLab.*".
using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using PokiClash.Core;
using PokiClash.Game;
using PokiClash.UI;
using TMPro;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace PokiClash
{
    public sealed class SkillLabScene : SceneRoot
    {
        public override TopBar Bar => TopBar.None;
        public override string Title => "Thử chiêu";
        public override string BackTo => SceneIds.Hub;
        public override string Music => "tran";

        [SerializeField] GameObject battlePrefab; // Screens/Battle.prefab

        // Dùng khi dựng scene (Editor).
        public void Setup(GameObject battle) => battlePrefab = battle;

        enum Act { Attack, Skill, Ult, All }

        const float Pace = 3f; // nhịp trận như BattleController.Pace
        const string Pref = "SkillLab.";
        const string LabName = "bang_thu_chieu";
        static readonly string[] KeepPaper = { "nen", "dong_ke", "le_do", "vien_muc" }; // nền giấy của bảng dưới, giữ lại

        // lưới tướng (toạ độ trong bảng thử 960 × 842)
        const int Cols = 7;
        const float W = 960, GridY = 84, GridH = 420, Pad = 8, CellW = 128, CellH = 160;

        BattleView view;
        StageView st;
        Battle b;
        BattlePlayer player;
        Snap startSnap;
        bool alive = true, busy;
        int who; // bên đang chọn trong bảng: đổi tướng và ra đòn
        readonly string[] heroId = new string[2];
        readonly int[] form = new int[2];
        readonly bool[] wantSwap = new bool[2];
        bool wantStage, wantRefill, wantReenter;
        Act? wantAct;
        int stageAt;
        Elem? filter;
        List<HeroDef> heroes;
        List<StageDef> stages;

        sealed class Cell
        {
            public HeroDef h;
            public RectTransform rt;
            public Image frame, card;
            public TextMeshProUGUI name;
            public GameObject tag;
            public TextMeshProUGUI tagText;
            public Image tagBg;
        }

        readonly List<Cell> cells = new List<Cell>();
        RectTransform gridContent;
        ScrollRect scroll;
        readonly SketchButton[] tabs = new SketchButton[2];
        readonly SketchButton[] chips = new SketchButton[6]; // 0 = tất cả, 1..5 theo Elements.All
        readonly SketchButton[] formBtns = new SketchButton[3];
        readonly SketchButton[] acts = new SketchButton[6]; // đánh, chiêu, cuối, cả 3, ra sân lại, hồi máu
        TextMeshProUGUI stageLbl;

        static GameData D => App.Data;
        StageDef Stage => stages[stageAt];
        ZoneDef Zone => D.Zone(Stage.zone);
        HeroDef Hero(int side) => D.Hero(heroId[side]);
        int Star(int side) => StarOf(Hero(side), form[side]);

        protected override void Awake()
        {
            if (App.I != null && battlePrefab && !view) Spawn();
            base.Awake();
        }

        // bản sao màn trận làm con (cùng scene, gỡ theo scene); bỏ BattleScene để SceneRouter chỉ thấy màn này
        void Spawn()
        {
            var go = Instantiate(battlePrefab, transform);
            go.name = "Battle";
            var scene = go.GetComponent<BattleScene>();
            var content = scene ? scene.Content : null;
            if (scene) Destroy(scene);
            var ctl = go.GetComponent<BattleController>();
            if (ctl) ctl.enabled = false;
            view = go.GetComponent<BattleView>();
            SetupView(go.GetComponentInChildren<PokiCanvas>(true), content);
        }

        public override void Enter(object args)
        {
            if (!view)
            {
                Debug.LogError("[Thử chiêu] Thiếu prefab màn trận: chạy menu PokiClash/Thử/Tướng/Màn thử chiêu: dựng scene");
                return;
            }
            st = view.Stage;
            int ElemAt(HeroDef h) => Array.IndexOf(Elements.All, h.elem);
            heroes = D.Heroes.Where(h => h.forms != null && h.forms.Length > 0)
                .OrderBy(ElemAt).ThenBy(h => h.rarity).ThenBy(h => h.name, StringComparer.Ordinal)
                .Concat(D.Minions.Where(h => h.forms != null && h.forms.Length > 0).OrderBy(ElemAt).ThenBy(h => h.name, StringComparer.Ordinal))
                .ToList();
            stages = D.Stages.Where(s => s.idx == 1 || s.idx % 10 == 0).ToList();
            if (stages.Count == 0) stages = D.Stages.ToList();
            if (heroes.Count == 0 || stages.Count == 0)
            {
                Debug.LogError("[Thử chiêu] Chưa có dữ liệu tướng / ải");
                return;
            }
            LoadPrefs();
            HideBattleUi();
            BuildPanel();
            StartCoroutine(Run());
        }

        public override void Exit()
        {
            alive = false;
            StopAllCoroutines();
        }

        // ---------- lựa chọn ----------

        void LoadPrefs()
        {
            var s = App.Save.Data;
            stageAt = Mathf.Clamp(PlayerPrefs.GetInt(Pref + "stage", 0), 0, stages.Count - 1);
            string mine = s.team != null && s.team.Count > 0 ? s.team[0] : s.starter;
            heroId[0] = Valid(PlayerPrefs.GetString(Pref + "h0", ""), mine);
            heroId[1] = Valid(PlayerPrefs.GetString(Pref + "h1", ""), Teams.StageLead(Stage, D).hero);
            for (int i = 0; i < 2; i++) form[i] = Mathf.Clamp(PlayerPrefs.GetInt(Pref + "f" + i, 0), 0, Hero(i).forms.Length - 1);
            who = Mathf.Clamp(PlayerPrefs.GetInt(Pref + "who", 0), 0, 1);
        }

        string Valid(string id, string fallback) =>
            heroes.Exists(h => h.id == id) ? id : heroes.Exists(h => h.id == fallback) ? fallback : heroes[0].id;

        void SavePrefs()
        {
            PlayerPrefs.SetInt(Pref + "stage", stageAt);
            for (int i = 0; i < 2; i++)
            {
                PlayerPrefs.SetString(Pref + "h" + i, heroId[i]);
                PlayerPrefs.SetInt(Pref + "f" + i, form[i]);
            }
            PlayerPrefs.SetInt(Pref + "who", who);
        }

        // sao nhỏ nhất ra dạng thứ formIdx của dòng
        static int StarOf(HeroDef h, int formIdx)
        {
            var cfg = D.Cfg;
            for (int s = 1; s <= cfg.maxStar; s++)
                if (h.FormIndex(cfg.formStars, s) == formIdx) return s;
            return 1;
        }

        static bool HasCard(string id) => !string.IsNullOrEmpty(id) && D.Card(id) != null;

        // độ epic của ải trên đảo (chép BattleController.EpicOf, nhánh ải thường)
        static float EpicOf(StageDef stage)
        {
            var zone = D.Zone(stage.zone);
            int n = Mathf.Max(1, D.ZoneStages(stage.zone).Count());
            int islands = Mathf.Max(1, D.Zones.Count);
            float inIsland = n > 1 ? (stage.idx - 1f) / (n - 1) : 0;
            float game = Mathf.Clamp01((zone.order * n + stage.idx - 1f) / Mathf.Max(1f, islands * n - 1f));
            float e = 0.5f * game + 0.35f * inIsland;
            if (stage.enemies.Any(x => x.boss)) e += 0.15f;
            return Mathf.Clamp01(e);
        }

        void PickSide(int s)
        {
            if (who == s) return;
            who = s;
            SavePrefs();
            if (!busy) view.SetTurn(who);
            Redraw();
            ScrollToPick();
        }

        void PickHero(HeroDef h)
        {
            App.Audio?.Play("click");
            if (heroId[who] == h.id) return;
            heroId[who] = h.id;
            form[who] = 0;
            wantSwap[who] = true;
            SavePrefs();
            Redraw();
        }

        void PickForm(int i)
        {
            if (form[who] == i || i >= Hero(who).forms.Length) return;
            form[who] = i;
            wantSwap[who] = true;
            SavePrefs();
            Redraw();
        }

        void PickFilter(int i)
        {
            filter = i <= 0 ? (Elem?)null : Elements.All[i - 1];
            Redraw();
            ScrollToPick();
        }

        void StepStage(int dir)
        {
            stageAt = (stageAt + dir + stages.Count) % stages.Count;
            wantStage = true;
            SavePrefs();
            Redraw();
        }

        void Do(Act k)
        {
            if (!busy) wantAct = k;
        }

        // ---------- vòng chạy ----------

        IEnumerator Run()
        {
            busy = true;
            Redraw();
            yield return Packs();
            NewBattle(false);
            view.Init(b, Zone, Stage);
            HideBattleUi(); // Init dựng lại bộ bài trong bảng dưới
            st.speed = Pace;
            st.fast = 1;
            st.Epic = EpicOf(Stage);
            view.FillPlate(0);
            view.FillPlate(1);
            view.SetRound(1);
            view.SetTurn(who);
            view.SetFoeForm(0, form[1]);
            yield return new WaitForSecondsRealtime(0.45f); // mây mở xong rồi mới ra sân
            if (!alive) yield break;
            // như trận thật (BattleController.EnterBoth): địch trước, ta sau 0,2 giây; thanh máu dâng
            st.SetActor(1, Hero(1), false, true, Star(1));
            yield return new WaitForSecondsRealtime(0.2f);
            st.SetActor(0, Hero(0), false, true, Star(0));
            HeroVoice.Play(Hero(0), Star(0), 0.35f);
            view.ApplySnap(startSnap);
            float t0 = Time.realtimeSinceStartup;
            while (alive && (st.IsEntering(0) || st.IsEntering(1)) && Time.realtimeSinceStartup - t0 < 3.2f) yield return null;
            busy = false;
            Redraw();
            while (alive)
            {
                if (wantStage)
                {
                    wantStage = false;
                    yield return Busy(ChangeStage());
                }
                for (int s = 0; s < 2; s++)
                    if (wantSwap[s])
                    {
                        wantSwap[s] = false;
                        yield return Busy(Swap(s));
                    }
                if (wantRefill)
                {
                    wantRefill = false;
                    yield return Busy(Refill());
                }
                if (wantReenter)
                {
                    wantReenter = false;
                    yield return Busy(Reenter(who));
                }
                if (wantAct.HasValue)
                {
                    var k = wantAct.Value;
                    wantAct = null;
                    yield return Busy(DoAct(k, who));
                }
                yield return null;
            }
        }

        IEnumerator Busy(IEnumerator job)
        {
            busy = true;
            Redraw();
            yield return job;
            busy = false;
            if (alive)
            {
                view.SetTurn(who);
                Redraw();
            }
        }

        // gói tải sau của hai tướng và của đảo (nền trận): chưa nạp thì tướng đứng chân dung tĩnh (ContentGate cho màn trận thật)
        IEnumerator Packs()
        {
            var need = new List<string>();
            void Add(string e)
            {
                if (!string.IsNullOrEmpty(e) && !need.Contains(e)) need.Add(e);
            }
            Add(ContentGate.HeroPack(D, heroId[0]));
            Add(ContentGate.HeroPack(D, heroId[1]));
            Add(Keys.Of(Stage.zone));
            foreach (var e in need) ContentPacks.Request(e, true);
            float t0 = Time.realtimeSinceStartup;
            while (alive && Time.realtimeSinceStartup - t0 < 20 && need.Exists(e =>
                   {
                       var s = ContentPacks.StateOf(e);
                       return s != ContentPacks.State.Ready && s != ContentPacks.State.Failed;
                   }))
                yield return null;
        }

        // trận mới cùng hai tướng đang chọn; keep: giữ máu đang có của bên còn đứng (cùng tướng, cùng dạng)
        void NewBattle(bool keep)
        {
            var old = b;
            int lv = Mathf.Max(1, App.Save.Data.level);
            b = Battle.Create(D, Team(0, lv), Team(1, lv), Rng.RandomSeed());
            if (keep && old != null)
                for (int s = 0; s < 2; s++)
                {
                    Fighter o = old.ActiveOf(s), n = b.ActiveOf(s);
                    if (o.hero == n.hero && o.star == n.star && !o.dead && o.hp > 0) n.hp = Math.Min(n.maxHp, o.hp);
                }
            var evs = b.StartBattle();
            startSnap = evs.Count > 0 ? evs[evs.Count - 1].snap : null;
            player = new BattlePlayer(this, b, view) { Alive = () => alive, UltCut = UltCut };
        }

        TeamSetup Team(int side, int lv)
        {
            var t = new TeamSetup { name = side == 0 ? "Đội bạn" : "Đối thủ", ai = side == 1 };
            int c = Teams.EnemyCard(lv);
            t.members.Add(new Member { heroId = heroId[side], level = lv, star = Star(side), cardSkill = c, cardUlt = c, cardPassive = c });
            return t;
        }

        // dải tuyệt kỹ như BattleController.UltCut
        IEnumerator UltCut(int side, CardDef c)
        {
            var f = b.ActiveOf(side);
            if (view.UltCut) yield return view.UltCut.Play(f.hero, f.Name, Teams.LookStar(b.Data.Cfg, f), c.name, side == 0, (RectTransform)st.transform);
        }

        IEnumerator DoAct(Act k, int side)
        {
            if (k == Act.All)
            {
                foreach (var x in new[] { Act.Attack, Act.Skill, Act.Ult })
                {
                    yield return DoAct(x, side);
                    if (!alive) yield break;
                    yield return new WaitForSecondsRealtime(0.8f);
                }
                yield break;
            }
            var h = Hero(side);
            if (k == Act.Skill && !HasCard(h.skill) || k == Act.Ult && !HasCard(h.ult))
            {
                App.Toasts?.Show($"{h.name} không có {(k == Act.Skill ? "chiêu mana" : "chiêu cuối")}");
                yield break;
            }
            NewBattle(false);
            view.Rebind(b);
            var f = b.ActiveOf(side);
            f.mana = b.Data.Cfg.maxMana;
            f.rage = b.Data.Cfg.maxRage;
            // bên bị đánh không mất máu (người dùng 2026-12-01: đỡ chờ nó gục rồi ra sân lại): trong máy trận cho dư máu để không gục giữa
            // chiêu (sát thương không tính theo máu hiện tại của bên bị đánh nên số vẫn đúng), ảnh chụp của mọi sự kiện vẽ đầy máu (KeepFull)
            var target = b.ActiveOf(1 - side);
            target.hp = target.maxHp * 1000;
            b.turn = new Turn { side = side };
            b.phase = Phase.Picking;
            view.SetTurn(side);
            List<BattleEvent> evs;
            if (k == Act.Attack)
            {
                b.phase = Phase.Ready;
                evs = b.Execute();
            }
            else
            {
                var which = k == Act.Skill ? InnateKind.Skill : InnateKind.Ult;
                string why = b.InnateBlock(which);
                if (why != "")
                {
                    App.Toasts?.Show(why);
                    yield break;
                }
                evs = b.UseInnate(which);
                App.Audio?.Play("buff"); // như lúc bấm nút Chiêu / Tuyệt kỹ trong trận
                if (k == Act.Ult)
                {
                    // trận thật: Tuyệt kỹ bật lúc chọn, ra đòn cuối lượt (Execute) thay cú đánh thường
                    b.phase = Phase.Ready;
                    evs.AddRange(b.Execute());
                }
            }
            KeepFull(evs, 1 - side);
            yield return player.PlayAll(evs);
            if (!alive) yield break;
            yield return Recover();
        }

        // ảnh chụp của các sự kiện: bên side luôn đầy máu, không gục (bảng không tụt máu, BattlePlayer không diễn cú hạ gục)
        static void KeepFull(List<BattleEvent> evs, int side)
        {
            foreach (var e in evs)
            {
                var s = e.snap;
                if (s == null) continue;
                var f = s.f[side][s.active[side]];
                f.hp = f.maxHp;
                f.dead = false;
            }
        }

        // bên gục: chờ clip chết, trận mới đủ máu, bên đó ra sân lại
        IEnumerator Recover()
        {
            var dead = new[] { b.ActiveOf(0).dead, b.ActiveOf(1).dead };
            if (!dead[0] && !dead[1]) yield break;
            for (int s = 0; s < 2; s++)
                if (dead[s])
                    yield return st.WaitDown(s);
            yield return new WaitForSecondsRealtime(0.5f);
            if (!alive) yield break;
            NewBattle(true);
            view.Rebind(b);
            view.ApplySnap(startSnap);
            for (int s = 0; s < 2; s++)
            {
                if (!dead[s]) continue;
                st.SetActor(s, Hero(s), false, true, Star(s));
                view.FillPlate(s);
                view.FillHp(s, startSnap, 0.5f);
            }
            float t0 = Time.realtimeSinceStartup;
            while (alive && (st.IsEntering(0) || st.IsEntering(1)) && Time.realtimeSinceStartup - t0 < 3.2f) yield return null;
        }

        // đổi tướng bên side như sự kiện Swap của trận: tướng cũ lùi khỏi sân, tướng mới diễn clip ra sân, thanh máu dâng
        IEnumerator Swap(int side)
        {
            yield return Packs();
            if (!alive) yield break;
            NewBattle(true);
            view.Rebind(b);
            var h = Hero(side);
            int star = Star(side);
            App.Audio?.Play("swap");
            if (st.Retreat(side) > 0) yield return st.WaitRetreat(side);
            if (!alive) yield break;
            st.SetActor(side, h, false, true, star);
            if (side == 0) HeroVoice.Play(h, star, 0.3f);
            else view.SetFoeForm(0, form[1]);
            view.FillPlate(side);
            view.ApplySnap(startSnap);
            view.FillHp(side, startSnap, 0.5f);
            st.Text(side, side == 0 ? $"{h.name}, ra sân!" : $"{h.name} ra sân", "#fff6c8", 22);
            yield return st.WaitEntered(side);
        }

        IEnumerator Reenter(int side)
        {
            var h = Hero(side);
            int star = Star(side);
            st.SetActor(side, h, false, true, star);
            if (side == 0) HeroVoice.Play(h, star, 0.3f);
            yield return st.WaitEntered(side);
        }

        IEnumerator Refill()
        {
            NewBattle(false);
            view.Rebind(b);
            view.ApplySnap(startSnap);
            App.Audio?.Play("heal");
            for (int s = 0; s < 2; s++)
            {
                view.FillHp(s, startSnap, 0.4f);
                st.Ring(s, "#6cbf4f");
            }
            yield return new WaitForSecondsRealtime(0.4f);
        }

        IEnumerator ChangeStage()
        {
            yield return Packs();
            if (!alive) yield break;
            st.Init(Zone, Stage);
            st.Epic = EpicOf(Stage);
        }

        // ---------- giao diện ----------

        RectTransform panel;

        // tắt phần chức năng của bảng dưới (hàng thẻ, bộ bài, thẻ chọn, hàng đội, nút Chiêu / Tuyệt kỹ), giữ nền giấy; tắt nút Tự chơi,
        // nút tạm dừng về sảnh
        void HideBattleUi()
        {
            if (!panel) panel = view.Offer ? view.Offer.parent as RectTransform : null;
            if (panel)
                foreach (Transform c in panel)
                    if (Array.IndexOf(KeepPaper, c.name) < 0 && c.name != LabName)
                        c.gameObject.SetActive(false);
            if (view.AutoBtn) view.AutoBtn.gameObject.SetActive(false);
            if (view.PauseBtn) view.PauseBtn.SetOnClick(() => App.Router.Go(BackTo));
        }

        static RectTransform Node(string name, Transform parent)
        {
            var rt = (RectTransform)new GameObject(name, typeof(RectTransform)).transform;
            rt.SetParent(parent, false);
            return rt;
        }

        // đặt theo gốc trên trái của cha
        static RectTransform Box(RectTransform rt, float x, float y, float w, float h)
        {
            rt.anchorMin = rt.anchorMax = rt.pivot = new Vector2(0, 1);
            rt.anchoredPosition = new Vector2(x, -y);
            rt.sizeDelta = new Vector2(w, h);
            return rt;
        }

        static RectTransform Fill(RectTransform rt, float inset = 0)
        {
            rt.anchorMin = Vector2.zero;
            rt.anchorMax = Vector2.one;
            rt.pivot = new Vector2(0.5f, 0.5f);
            rt.offsetMin = new Vector2(inset, inset);
            rt.offsetMax = new Vector2(-inset, -inset);
            return rt;
        }

        static Image Img(RectTransform rt, Color c, bool ray = false)
        {
            var im = rt.gameObject.AddComponent<Image>();
            im.color = c;
            im.raycastTarget = ray;
            return im;
        }

        static TextMeshProUGUI Txt(RectTransform rt, string s, float size, Color c, TMP_FontAsset font = null)
        {
            var t = rt.gameObject.AddComponent<TextMeshProUGUI>();
            t.font = font ? font : Theme.Bold;
            t.fontSize = size;
            t.enableAutoSizing = true;
            t.fontSizeMin = Mathf.Min(14, size);
            t.fontSizeMax = size;
            t.color = c;
            t.alignment = TextAlignmentOptions.Center;
            t.textWrappingMode = TextWrappingModes.NoWrap;
            t.overflowMode = TextOverflowModes.Ellipsis;
            t.raycastTarget = false;
            t.text = s;
            return t;
        }

        static SketchButton Btn(Transform parent, BtnSize size, string text, BtnColor color, float x, float y, float w, float h, Action click)
        {
            var btn = Ui.Spawn(Theme.Prefabs.Button(size), parent);
            Box(btn.Rect, x, y, w, h);
            btn.SetRole(color);
            btn.SetText(text);
            var l = btn.Label;
            if (l)
            {
                l.enableAutoSizing = true;
                l.fontSizeMin = 14;
                l.fontSizeMax = Mathf.Max(20, l.fontSize);
                l.textWrappingMode = TextWrappingModes.NoWrap;
            }
            var le = btn.GetComponent<LayoutElement>();
            if (le) le.ignoreLayout = true;
            btn.SetOnClick(click);
            return btn;
        }

        void BuildPanel()
        {
            if (!panel || !Theme.Prefabs)
            {
                Debug.LogError("[Thử chiêu] Không thấy bảng dưới của màn trận hoặc bộ kit");
                return;
            }
            var old = panel.Find(LabName);
            if (old) Destroy(old.gameObject);
            var root = Node(LabName, panel);
            root.anchorMin = Vector2.zero;
            root.anchorMax = Vector2.one;
            root.pivot = new Vector2(0, 1);
            root.offsetMin = new Vector2(96, 16); // chừa lề đỏ của giấy kẻ dòng
            root.offsetMax = new Vector2(-24, -22);

            // hàng 1: bên đang sửa / ra đòn, lọc hệ
            tabs[0] = Btn(root, BtnSize.Small, "Tướng ta", BtnColor.Yellow, 0, 0, 220, 72, () => PickSide(0));
            tabs[1] = Btn(root, BtnSize.Small, "Đối thủ", BtnColor.Paper, 232, 0, 220, 72, () => PickSide(1));
            float cx = 464, allW = 104, gap = 6;
            float cw = (W - cx - allW - gap * Elements.All.Length) / Elements.All.Length;
            chips[0] = Btn(root, BtnSize.Tiny, "Tất cả", BtnColor.Yellow, cx, 6, allW, 60, () => PickFilter(0));
            for (int i = 0; i < Elements.All.Length; i++)
            {
                int k = i + 1;
                chips[k] = Btn(root, BtnSize.Tiny, Elements.NameVi(Elements.All[i]), BtnColor.Paper, cx + allW + gap + i * (cw + gap), 6, cw, 60,
                    () => PickFilter(k));
            }

            // hàng 2: lưới tướng cuộn dọc
            var vp = Box(Node("luoi", root), 0, GridY, W, GridH);
            Img(vp, new Color(Theme.Paper2.r, Theme.Paper2.g, Theme.Paper2.b, 0.7f), true); // nhận kéo ở chỗ trống
            vp.gameObject.AddComponent<RectMask2D>();
            gridContent = Node("o", vp);
            gridContent.anchorMin = new Vector2(0, 1);
            gridContent.anchorMax = new Vector2(1, 1);
            gridContent.pivot = new Vector2(0.5f, 1);
            gridContent.sizeDelta = new Vector2(0, GridH);
            scroll = vp.gameObject.AddComponent<ScrollRect>();
            scroll.horizontal = false;
            scroll.vertical = true;
            scroll.viewport = vp;
            scroll.content = gridContent;
            scroll.movementType = ScrollRect.MovementType.Elastic;
            scroll.scrollSensitivity = 60;
            foreach (var h in heroes) cells.Add(MakeCell(h));

            // hàng 3: dạng trong dòng tiến hóa, sàn đấu
            float fy = GridY + GridH + 12;
            for (int i = 0; i < formBtns.Length; i++)
            {
                int k = i;
                formBtns[i] = Btn(root, BtnSize.Tiny, $"Dạng {i + 1}", BtnColor.Paper, i * 152, fy, 144, 72, () => PickForm(k));
            }
            Btn(root, BtnSize.Tiny, "<", BtnColor.Paper, 460, fy, 64, 72, () => StepStage(-1));
            stageLbl = Txt(Box(Node("san", root), 532, fy, 356, 72), "", 28, Theme.Text);
            Btn(root, BtnSize.Tiny, ">", BtnColor.Paper, 896, fy, 64, 72, () => StepStage(1));

            // hàng 4, 5: ra đòn
            float ay = fy + 84, bw = (W - 2 * 14) / 3;
            acts[0] = Btn(root, BtnSize.Normal, "Đánh thường", BtnColor.Orange, 0, ay, bw, 132, () => Do(Act.Attack));
            acts[1] = Btn(root, BtnSize.Normal, "Chiêu mana", BtnColor.Blue, bw + 14, ay, bw, 132, () => Do(Act.Skill));
            acts[2] = Btn(root, BtnSize.Normal, "Chiêu cuối", BtnColor.Red, 2 * (bw + 14), ay, bw, 132, () => Do(Act.Ult));
            float by = ay + 144;
            acts[3] = Btn(root, BtnSize.Small, "Diễn cả 3", BtnColor.Green, 0, by, bw, 84, () => Do(Act.All));
            acts[4] = Btn(root, BtnSize.Small, "Ra sân lại", BtnColor.Paper, bw + 14, by, bw, 84, () =>
            {
                if (!busy) wantReenter = true;
            });
            acts[5] = Btn(root, BtnSize.Small, "Hồi máu", BtnColor.Paper, 2 * (bw + 14), by, bw, 84, () =>
            {
                if (!busy) wantRefill = true;
            });
            Redraw();
            ScrollToPick();
        }

        Cell MakeCell(HeroDef h)
        {
            var c = new Cell { h = h };
            c.rt = Box(Node("o_" + h.id, gridContent), 0, 0, CellW, CellH);
            c.frame = Img(c.rt, Theme.Paper3, true);
            var inner = Fill(Node("anh", c.rt), 5);
            Img(inner, Theme.Paper);
            var sp = HeroArt.Card(h, StarOf(h, 0));
            if (sp)
            {
                c.card = Img(Fill(Node("the", inner)), Color.white);
                c.card.sprite = sp;
            }
            else
            {
                var p = HeroArt.Portrait(inner, h, CellH - 30, false, StarOf(h, 0));
                p.anchorMin = p.anchorMax = new Vector2(0.5f, 0);
                p.anchoredPosition = new Vector2(0, 26);
                foreach (var g in p.GetComponentsInChildren<Graphic>(true)) g.raycastTarget = false;
            }
            var stripe = Node("he", inner); // dải màu hệ trên đỉnh
            stripe.anchorMin = new Vector2(0, 1);
            stripe.anchorMax = Vector2.one;
            stripe.pivot = new Vector2(0.5f, 1);
            stripe.sizeDelta = new Vector2(0, 8);
            Img(stripe, Theme.Of(h.elem));
            var band = Node("ten", inner);
            band.anchorMin = Vector2.zero;
            band.anchorMax = new Vector2(1, 0);
            band.pivot = new Vector2(0.5f, 0);
            band.sizeDelta = new Vector2(0, 28);
            Img(band, new Color(0.17f, 0.13f, 0.09f, 0.72f));
            c.name = Txt(Fill(Node("chu", band), 2), h.minion ? h.name + " (lính)" : h.name, 18, Color.white, Theme.Body);
            var tag = Node("ben", c.rt); // tướng đang chọn của bên kia
            tag.anchorMin = tag.anchorMax = tag.pivot = new Vector2(1, 1);
            tag.anchoredPosition = new Vector2(-2, -12);
            tag.sizeDelta = new Vector2(64, 26);
            c.tagBg = Img(tag, Theme.Blue);
            c.tagText = Txt(Fill(Node("chu", tag), 1), "", 16, Color.white);
            c.tag = tag.gameObject;
            c.rt.gameObject.AddComponent<SkillLabTap>().OnTap = () => PickHero(h);
            return c;
        }

        void Redraw()
        {
            if (!tabs[0]) return;
            for (int s = 0; s < 2; s++) tabs[s].SetRole(s == who ? BtnColor.Yellow : BtnColor.Paper);
            for (int i = 0; i < chips.Length; i++)
            {
                bool on = i == 0 ? filter == null : filter == Elements.All[i - 1];
                if (!on) chips[i].SetRole(BtnColor.Paper);
                else if (i == 0) chips[i].SetRole(BtnColor.Yellow);
                else
                {
                    chips[i].SetColor(Theme.Of(Elements.All[i - 1]));
                    chips[i].Label.color = Color.white;
                }
            }
            RefreshGrid();
            var h = Hero(who);
            for (int i = 0; i < formBtns.Length; i++)
            {
                bool has = i < h.forms.Length;
                formBtns[i].gameObject.SetActive(has);
                if (has) formBtns[i].SetRole(i == form[who] ? BtnColor.Yellow : BtnColor.Paper);
            }
            var stg = Stage;
            stageLbl.text = $"{Zone.name} · ải {stg.idx}{(stg.enemies.Any(e => e.boss) ? " · boss" : "")}";
            acts[0].Interactable = !busy;
            acts[1].Interactable = !busy && HasCard(h.skill);
            acts[2].Interactable = !busy && HasCard(h.ult);
            for (int i = 3; i < acts.Length; i++) acts[i].Interactable = !busy;
        }

        void RefreshGrid()
        {
            int n = 0;
            foreach (var c in cells)
            {
                bool show = filter == null || c.h.elem == filter.Value;
                c.rt.gameObject.SetActive(show);
                if (!show) continue;
                int col = n % Cols, row = n / Cols;
                c.rt.anchoredPosition = new Vector2(Pad + col * (CellW + Pad), -(Pad + row * (CellH + Pad)));
                bool sel = c.h.id == heroId[who];
                c.frame.color = sel ? Theme.Red : Theme.Paper3;
                int f = sel ? form[who] : 0;
                c.name.text = sel && f < c.h.forms.Length ? c.h.forms[f].name : c.h.minion ? c.h.name + " (lính)" : c.h.name;
                if (c.card)
                {
                    var sp = HeroArt.Card(c.h, StarOf(c.h, f));
                    if (sp) c.card.sprite = sp;
                }
                bool other = c.h.id == heroId[1 - who];
                c.tag.SetActive(other);
                if (other)
                {
                    c.tagText.text = who == 0 ? "ĐỊCH" : "TA";
                    c.tagBg.color = who == 0 ? Theme.Red : Theme.Blue;
                }
                n++;
            }
            int rows = (n + Cols - 1) / Cols;
            gridContent.sizeDelta = new Vector2(0, Mathf.Max(GridH, Pad + rows * (CellH + Pad)));
        }

        // cuộn lưới tới tướng đang chọn của bên đang sửa
        void ScrollToPick()
        {
            if (!gridContent) return;
            var c = cells.Find(x => x.h.id == heroId[who] && x.rt.gameObject.activeSelf);
            if (c == null) return;
            float y = -c.rt.anchoredPosition.y - Pad;
            float max = Mathf.Max(0, gridContent.sizeDelta.y - GridH);
            gridContent.anchoredPosition = new Vector2(0, Mathf.Clamp(y - (GridH - CellH) / 2, 0, max));
            if (scroll) scroll.velocity = Vector2.zero;
        }
    }

    // chạm một ô trong lưới cuộn: bỏ qua cú nhấc tay sau khi kéo (Input System vẫn gửi OnPointerClick, xem HomeTap)
    public sealed class SkillLabTap : MonoBehaviour, IPointerClickHandler
    {
        public Action OnTap;

        public void OnPointerClick(PointerEventData e)
        {
            if (e != null && e.dragging) return;
            OnTap?.Invoke();
        }
    }
}

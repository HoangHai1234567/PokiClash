// Hộp Chuẩn bị trận dùng chung cho ải đảo, Đền Huy Hiệu, Hang Tiềm Năng (prefab Assets/04 Prefabs/Dialogs/ChuanBiTran):
// đầu hộp và nhãn kiểu, cảnh báo quá sức, đối thủ mỗi con một hàng (PrepFoe: ải một địch hàng to Items/DoiThu, ải 2–3 địch hàng gọn
// Items/DoiThuGon; tướng tiến hóa trong trận chỉ hiện dạng đầu, đầu mục ghi luật tiến hóa), dòng so lực chiến địch / đội bạn và mức
// khó, thưởng là ô hình (Items/OThuong: cái gì, bao nhiêu, độ hiếm), 3 ô đội hình dựng sẵn, "Xuất trận!".
// Ải đảo chưa mở cũng mở được để xem địch (chạm chấm hay bệ ải trên màn Đảo): nút Xuất trận khoá, ghi ải cần qua trước.
// Dòng lực chiến, ô thưởng dựng bằng menu "PokiClash/Prefab/Hộp thoại và màn/Popup gọn (ô thưởng, đội hình, lực chiến)". Lực chiến ghi gọn (57.6k).
// Ô đội có tướng: khung tô màu độ hiếm, giấy lót bên trong, vương miện cho Huyền thoại (menu "PokiClash/Prefab/Màn Tướng: độ hiếm, lọc
// và xếp", 2026-11-17).
// Ô đội mở theo tiến trình (Progress.TeamSlots): ô chưa mở hiện khoá và điều kiện; chạm ô đã mở thì mở bể tướng (TeamPickerDialog,
// prefab Dialogs/ChonDoi) chọn một lần đủ đội. Lưới kho tướng cũ trong hộp (kho, dòng gợi ý) để ẩn. Mở qua StagePrep.Open / OpenBadge / OpenCave.
// Ải đảo đã thắng có nút "AFK ải này" cạnh Xuất trận (menu "PokiClash/Prefab/AFK theo ải"): chọn ải cho đội AFK (Afk.SetStage);
// ải đang AFK do người chơi chọn ghi "Đang AFK", chạm mở hộp AFK.
// Đền Huy Hiệu đánh lại trận đã thắng (2026-11-17, sao từng trận): không bi, không rương; ô thưởng thay bằng sao đã có / 3 và 3 điều
// kiện sao (thắng; không tướng nào gục; thắng trong Badges.StarRounds hiệp), đầu mục "Phần thưởng" thành "Sao trận".
// Đầu mục đối thủ ghi luật boss tiến hóa khi gục (CardText.EvoRuleShort).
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
    public sealed class StagePrepDialog : Dialog
    {
        // một ô đội hình: có tướng thì chân dung và tên, trống thì chữ "Trống" (chữ trong empty cũng ghi điều kiện mở ô khoá)
        [Serializable]
        public struct Slot
        {
            public Image bg;
            public ClickCatcher click;
            public HeroPortrait portrait;
            public TextMeshProUGUI name;
            public GameObject empty;
            public UiChip level; // chip cấp góc trên trái (menu "Hộp chuẩn bị: ô đối thủ trái phải")
            public Image paper; // giấy lót trong khung màu độ hiếm (menu "Màn Tướng: độ hiếm, lọc và xếp"); trống thì ô tô màu như cũ
            public GameObject crown; // vương miện Huyền thoại
        }

        [Serializable]
        public struct Parts
        {
            public TextMeshProUGUI title, tagText, sub, warnText, hint;
            public GameObject tag, warn;
            public RectTransform foes, rewards, roster;
            public GridLayoutGroup rewardGrid;
            public LayoutElement rewardLayout, rosterLayout;
            public Slot[] slots;
            public SketchButton go;
        }

        [SerializeField] Parts p;
        [SerializeField] PrepFoe foePrefab;
        [Tooltip("Hàng đối thủ gọn cho ải 2–3 địch (Items/DoiThuGon)")]
        [SerializeField] PrepFoe foeRowPrefab;
        [SerializeField] PrepRosterCell cellPrefab;
        [SerializeField] TeamPickerDialog pickerPrefab; // menu "Hộp chọn đội (ChonDoi)" gán
        [SerializeField] TextMeshProUGUI teamTitle, teamHint; // đầu mục đội hình
        [SerializeField] RewardTile tilePrefab; // ô thưởng (Items/OThuong)
        [SerializeField] PowerRow power;
        [Tooltip("Nút AFK ải này (menu PokiClash/Prefab/AFK theo ải)")]
        [SerializeField] SketchButton afkBtn;
        [Tooltip("Chữ đầu mục \"Đối thủ\" (menu PokiClash/Prefab/Hộp chuẩn bị: chỉ số địch)")]
        [SerializeField] TextMeshProUGUI foeTitle;
        [Tooltip("Chữ đầu mục \"Phần thưởng\" (menu PokiClash/Prefab/Hộp thoại và màn/Màn Tướng: độ hiếm, lọc và xếp gán); trống thì giữ chữ của prefab")]
        [SerializeField] TextMeshProUGUI rewardTitle;

        // dòng so lực chiến: số của địch, số của đội đang chọn, nhãn mức khó (Dễ / Vừa / Khó / Rất khó)
        [Serializable]
        public struct PowerRow
        {
            public GameObject root;
            public TextMeshProUGUI foe, mine, verdict;
            public Image verdictBg;
        }

        StageDef st;
        BadgeRef badge;
        CaveRef cave;
        HeroDef leadEnemy;
        List<string> team;
        bool locked; // ải đảo chưa mở: chỉ xem
        bool badgeReplay; // Đền Huy Hiệu: đánh lại trận đã thắng (chỉ lấy sao)
        int foePower;
        TeamSetup foeTeam; // đội địch (khắc hệ ở dòng lực chiến)
        bool lowLevel; // thiếu cấp so với địch
        string levelWarn; // câu cảnh báo thiếu cấp (null: đủ cấp)
        float wSize0; // cỡ chữ gốc của ô cảnh báo

        const float FoePad = 12, FoeGap = 10; // lề trong khung đối thủ, khe giữa các hàng
        const float FoeTitleH = 40; // cao đầu mục đối thủ một dòng (LayoutElement trong prefab)

        static Sprite Icon(string n) => App.Art ? App.Art.Icon(n) : null;

        // Dùng khi nướng prefab (Editor).
        public void Setup(Parts parts, PrepFoe foe, RewardTile tile, PrepRosterCell cell)
        {
            p = parts;
            foePrefab = foe;
            tilePrefab = tile;
            cellPrefab = cell;
        }

        public void Show(StageDef stage, BadgeRef badgeRef, CaveRef caveRef)
        {
            st = stage;
            badge = badgeRef;
            cave = caveRef;
            var d = App.Data;
            var s = App.Save.Data;
            team = s.team.Where(t => s.Hero(t)?.owned == true).Take(Progress.TeamSlots(s)).ToList();
            var z = d.Zone(st.zone);
            leadEnemy = d.Hero((st.enemies.FirstOrDefault(e => e.boss) ?? st.enemies[0]).hero);
            int maxLv = st.enemies.Max(e => e.level);
            locked = badge == null && cave == null && !Progress.StageOpen(s, st);
            badgeReplay = badge != null && Badges.Won(s, d.Cfg, badge.zone, badge.tier, badge.i);

            p.title.text = cave != null ? Loc.F("Tầng {0}: {1}", cave.tier + 1, d.Cfg.cave.tiers[cave.tier].Name) : badge != null ? Loc.F("Đền Huy Hiệu · {0}", Elements.Name(z.id)) : Loc.F("{0} · Ải {1}", z.name, st.idx);
            // nhãn: boss, mini boss; đảo 70 ải còn ghi kiểu ải (Tướng mới, Bầy lính, Cửa ải…)
            p.tag.SetActive(st.kind != StageKind.Normal || st.tag != StageTag.None);
            p.tagText.text = cave != null ? Loc.T("HANG") : badge != null ? Loc.T("THỬ THÁCH") : st.kind == StageKind.Boss ? Loc.T("BOSS ĐẢO") : st.kind == StageKind.Mini ? "MINI BOSS"
                : ZoneChapterRow.TagText(st).ToUpperInvariant();
            // ải 1 mỗi đảo là tướng khởi đầu cùng hệ: trùng tướng người chơi đã chọn thì đấu với bóng của nó (15_TuongKhoiDau.md)
            bool mirror = cave == null && badge == null && st.idx == 1 && st.enemies.Count == 1 && st.enemies[0].hero == s.starter;
            string mirrorName = mirror ? d.Hero(st.enemies[0].hero).name : null;
            p.sub.text = cave != null ? Loc.F("Boss hệ {0} · thắng mới trừ lượt", Elements.Name(cave.zone))
                : badge != null ? Loc.F("Huy hiệu {0} · Trận {1}/{2}", Badges.TierName(d.Cfg, badge.tier), badge.i, Badges.Count(d.Cfg, badge.tier)) + (badgeReplay ? Loc.T(" · đánh lại lấy sao") : "")
                : mirror ? st.zone == Elem.Thuy ? Loc.F("{0} · Mặt nước in bóng {1} của bạn!", st.name, mirrorName) : Loc.F("{0} · Bóng của {1} chặn đường!", st.name, mirrorName)
                : st.name;

            // cấp địch là cấp người chơi cần có (thang cấp 200, 2026-11-04): thiếu 3 cấp thì cửa ải còn khoảng 1/4 trận thắng,
            // thiếu 6 cấp thì ải khó gần như không qua
            lowLevel = !locked && s.level < maxLv - 2;
            levelWarn = lowLevel ? Loc.F("Địch cấp {0}, bạn cấp {1}: nên lên thêm cấp", maxLv, s.level) : null;
            p.warn.SetActive(lowLevel);
            p.warnText.text = levelWarn ?? "";

            // đối thủ, mỗi con kèm chỉ số khi vào trận; tướng tiến hóa trong trận (ải tướng, boss) chỉ hiện dạng đầu, lực chiến tính cả
            // dòng (như số "Địch" ở dòng lực chiến)
            Clear(p.foes);
            var enemy = Teams.Enemy(st, d);
            foeTeam = enemy;
            foePower = TeamPower.Of(d.Cfg, d, enemy);
            var evo = st.enemies.Any(e => e.evo && d.Hero(e.hero).forms.Length > 1);
            var foes = enemy.members;
            var row = st.enemies.Count > 1 && foeRowPrefab ? foeRowPrefab : foePrefab;
            float y = FoePad;
            for (int i = 0; i < st.enemies.Count; i++)
            {
                var en = st.enemies[i];
                var h = d.Hero(en.hero);
                var f = Ui.Spawn(row, p.foes);
                f.Bind(h, en, HeroStats.InBattle(d.Cfg, h, foes[i]), HeroStats.Power(d.Cfg, h, foes[i]), s.level);
                f.Place(y);
                y += f.Height + FoeGap;
            }
            var foesLayout = p.foes.GetComponent<LayoutElement>();
            if (foesLayout) foesLayout.preferredHeight = y - FoeGap + FoePad;
            // đầu mục đối thủ: luật tiến hóa (thẻ boss_evo) khi địch tiến hóa trong trận; bị động boss của ải (5 mốc cuối, 2026-11-05)
            // ở dòng dưới, đầu mục giãn cao theo chữ
            if (foeTitle)
            {
                // boss tiến hóa khi gục (luật 2026-11-17 của trận, không còn ngưỡng máu): chữ luật lấy từ CardText cho khớp hộp chi tiết thẻ
                string head = evo ? Loc.F("Đối thủ · {0}", CardText.EvoRuleShort(d.Card(Battle.BossEvoCard))) : Loc.T("Đối thủ");
                int ti = st.enemies.FindIndex(e => !string.IsNullOrEmpty(e.trait));
                if (ti >= 0 && d.Card(st.enemies[ti].trait) is CardDef tc)
                    head += $"\n<size=85%><color=#{ColorUtility.ToHtmlStringRGB(Theme.Red)}>{tc.name}:</color> " +
                            $"{CardText.Text(tc, foes[ti].cardPassive, d.Cfg.cardLvStep)}</size>";
                foeTitle.text = head;
                var le = foeTitle.GetComponent<LayoutElement>();
                if (le)
                {
                    // bề rộng như khung đối thủ ngay dưới (khung chữ của đầu mục chưa được bố cục kéo giãn lúc này, còn 200 như prefab)
                    float w = p.foes.rect.width > 300 ? p.foes.rect.width : 880;
                    le.preferredHeight = Mathf.Max(FoeTitleH, Mathf.Ceil(foeTitle.GetPreferredValues(head, w, 0).y) + 4);
                }
            }

            Rewards(d, s);
            p.hint.text = Loc.F("Mũi tên xanh: khắc {0} của {1}. Mũi tên đỏ: bị khắc.", Elements.Name(leadEnemy.elem), leadEnemy.name);
            p.go.SetOnClick(Go);
            if (afkBtn) afkBtn.SetOnClick(PickAfk);
            DrawTeam();
            ShowAfk();
            TutorTips(d, s, maxLv, evo);
        }

        // hướng dẫn người mới (GD_Claude/25_FTUE.md): mỗi lần mở hộp nhiều nhất một bước
        void TutorTips(GameData d, SaveData s, int maxLv, bool evo)
        {
            Guide.Mark("prep.go", p.go);
            Guide.Mark("prep.foes", p.foes);
            Guide.Mark("prep.warn", p.warn ? p.warn.transform : null);
            Guide.Mark("prep.afk", afkBtn);
            if (p.slots != null)
                for (int i = 0; i < p.slots.Length; i++) Guide.Mark("prep.slot" + i, p.slots[i].click);
            if (badge != null || cave != null || locked) return;
            var h = Tutorial.Starter(s, d);
            if (h == null) return;
            // A9: trận gương; C13: trận 2 ở đảo mình khắc
            if (st.idx == 1 && st.zone == h.elem && Progress.TotalCleared(s) == 0)
            {
                Guide.Force(Tutorial.Go, "prep.go", Loc.F("Mặt nước in bóng {0}. Đánh bại bóng của chính mình!", h.name), null, true);
                return;
            }
            if (st.idx == 1 && Tutorial.Done(s, Tutorial.Isles) && !Tutorial.Done(s, Tutorial.CounterGo) && st.zone == Tutorial.CounterIsland(s, d) &&
                s.zones[(int)st.zone] == 0)
            {
                Guide.Force(Tutorial.CounterGo, "prep.go", Loc.F("{0} khắc {1}: đòn của bạn ×1,5. Xuất trận!", Elements.Name(h.elem), Elements.Name(st.zone)), null, true);
                return;
            }
            if (!Tutorial.CoreDone(s)) return;
            // F8: đội 1 ô mà tướng trong đội không khắc địch, trong kho có tướng khắc: gợi ý nên đổi, khoanh ô đội nhưng không ép (người dùng
            // 2026-11-27: "chỉ gợi ý người chơi là nên đổi thôi, không ép họ phải đổi ở FTUE"); người chơi Xuất trận luôn cũng được
            var lead = leadEnemy;
            if (team.Count > 0 && Progress.TeamSlots(s) == 1 && Elements.Beats(d.Hero(team[0]).elem) != lead.elem)
            {
                var better = s.heroes.Where(kv => kv.Value.owned && d.Hero(kv.Key) is HeroDef hd && Elements.Beats(hd.elem) == lead.elem)
                    .Select(kv => d.Hero(kv.Key)).FirstOrDefault();
                if (better != null && Guide.Hint(Tutorial.Swap, "prep.slot0",
                        Loc.F("Địch hệ {0}. {1} hệ {2} khắc {0}, nên cho vào đội: chạm ô đội nếu muốn đổi.", Elements.Name(lead.elem), better.name,
                            Elements.Name(better.elem)), 8))
                    return;
            }
            // D12 (2026-11-27): lần đầu đội có tướng bị tướng chính của địch khắc (tướng đồng hành không tính, nó không chịu thiệt): khoanh ô
            // đó, nói rõ thiệt bao nhiêu và hệ nên đổi sang
            int weak = team.FindIndex(t => t != s.starter && d.Hero(t) is HeroDef hw && Elements.Mult(lead.elem, hw.elem) > 1);
            if (weak >= 0 && p.slots != null && weak < p.slots.Length && Guide.Hint(Tutorial.CounteredTeam, "prep.slot" + weak,
                    Loc.F("{0} bị hệ {1} khắc: đánh ×0,75, chịu đòn ×1,5. Chạm ô để đổi sang tướng hệ {2}.", d.Hero(team[weak]).name,
                        Elements.Name(lead.elem), Elements.Name(Progress.CounterOf(lead.elem))), 8))
                return;
            if (lowLevel && p.warn && p.warn.activeSelf && Guide.Hint(Tutorial.Underlevel, "prep.warn", Loc.T("Lên cấp ở Máy Bi, hoặc đánh ải dễ ở đảo khác.")))
                return;
            if (evo && Guide.Note(Tutorial.EvoFoe, "prep.foes", Loc.T("Địch này tiến hóa khi gục: đánh tiếp tới dạng cuối."), 4.5f))
                return;
            if (st.enemies.Count >= 2 && Guide.Note(Tutorial.MultiFoe, "prep.foes", Loc.F("Đối thủ có {0} con, ra sân từng con. Hạ hết mới thắng.", st.enemies.Count), 4.5f))
                return;
            if (afkBtn && afkBtn.gameObject.activeInHierarchy && st.drops.Any(x => !x.gift))
                Guide.Hint(Tutorial.AfkStage, "prep.afk", Loc.T("Cho AFK ở ải rơi mảnh tướng bạn muốn."));
        }

        // nút AFK: chỉ ải đảo đã thắng; ải người chơi đã chọn cho đội AFK ghi "Đang AFK"
        void ShowAfk()
        {
            if (!afkBtn) return;
            var s = App.Save.Data;
            bool can = badge == null && cave == null && Progress.StageCleared(s, st);
            afkBtn.gameObject.SetActive(can);
            if (!can) return;
            bool on = Afk.Picked(s, st);
            afkBtn.SetText(on ? Loc.T("Đang AFK") : Loc.T("AFK ải này"));
            afkBtn.SetRole(on ? BtnColor.Paper : BtnColor.Blue);
        }

        // chọn ải này cho đội AFK; mảnh các giờ tròn đã dồn ở ải cũ nhận luôn. Ải đang AFK thì mở hộp AFK.
        void PickAfk()
        {
            var d = App.Data;
            var s = App.Save.Data;
            if (Afk.Picked(s, st))
            {
                AfkPanel.Open();
                return;
            }
            var r = Afk.SetStage(s, d, st.id, PokiClash.Game.SaveService.Now(), new Rng(Rng.RandomSeed()));
            if (r == null) return;
            App.Save.Save();
            App.Audio.Play("coin");
            Haptics.Play(Haptic.Reward);
            var pool = Afk.Pool(st);
            App.Toasts.Show(pool.Count > 0 ? Loc.F("Đội AFK ải {0}: rơi mảnh {1}", st.idx, string.Join(", ", pool.Select(x => d.Hero(x.hero).name))) : Loc.F("Đội AFK ải {0}: ải này chỉ ra rương AFK", st.idx), Icon("clock"));
            int n = r.shards.Sum(x => x.n);
            if (n > 0) App.Toasts.Show(Loc.F("Ải cũ: nhặt {0}", Ico.N(n, Ico.Shard)), Icon("shard"));
            foreach (var x in r.shards)
                if (x.unlocked) App.Toasts.Show(Loc.F("Mở khóa {0}!", d.Hero(x.hero).name), Icon("star"));
            ShowAfk();
            if (App.Router.CurrentRoot is ZoneScene zs) zs.PlaceAfkTag();
        }

        static void Clear(Transform t)
        {
            for (int i = t.childCount - 1; i >= 0; i--) Destroy(t.GetChild(i).gameObject);
        }

        // phần thưởng (ô hình): ải đảo (bi, mảnh kèm tỉ lệ, tướng tặng), Đền Huy Hiệu (bi; trận cuối thêm huy hiệu và rương; đánh lại
        // trận đã thắng: chỉ sao), Hang (đá tiềm năng)
        void Rewards(GameData d, SaveData s)
        {
            Clear(p.rewards);
            var cfg = d.Cfg;
            int n = 0;
            if (rewardTitle) rewardTitle.text = badgeReplay ? Loc.T("Sao trận") : Loc.T("Phần thưởng");
            if (badgeReplay)
            {
                // đánh lại (Badges.Win chỉ ghi sao cao hơn): sao đã có, mỗi điều kiện đạt thêm 1 sao (Badges.StarChecks)
                n += 4;
                int have = Badges.Stars(s, cfg, badge.zone, badge.tier, badge.i);
                Tile().Item(Icon("star"), $"{have}/3", Loc.T("Sao đã có")).Tag(Loc.T("Đánh lại"), Theme.Yellow);
                Tile().Item(Icon("check"), "+1", Loc.T("Thắng"));
                Tile().Item(Icon("shield"), "+1", Loc.T("Không ai gục"));
                Tile().Item(Icon("clock"), "+1", Loc.F("Thắng trong {0} hiệp", Badges.StarRounds(cfg, st.enemies.Count)));
            }
            else if (badge != null)
            {
                n++;
                Tile().Item(Icon("ball"), $"×{cfg.badges.ballsBase + cfg.badges.ballsPerTier * badge.tier}", Loc.T("Bi"));
                if (badge.i == Badges.Count(cfg, badge.tier))
                {
                    n += 2;
                    var chest = Pachinko.FromKey(cfg.badges.chest[Mathf.Min(badge.tier, cfg.badges.chest.Count) - 1]); // như Badges.Win
                    Tile().Item(Icon("crown"), "", Loc.F("Huy hiệu {0}", Badges.TierName(cfg, badge.tier)), Rarity.Epic, Theme.Of(badge.zone));
                    Tile().Item(Icon("chest"), "×1", Pachinko.ChestName(chest), ChestRarity(chest));
                    // đá tiến hóa, đá tinh khi xong bậc (như Badges.Win)
                    int evo = badge.tier <= cfg.badges.evo.Length ? cfg.badges.evo[badge.tier - 1] : 0;
                    int cry = badge.tier <= cfg.badges.crystal.Length ? cfg.badges.crystal[badge.tier - 1] : 0;
                    if (evo > 0) { n++; Tile().EvoStones(evo); }
                    if (cry > 0) { n++; PotentialPanel.CrystalTile(Tile(), cry); }
                }
            }
            else if (cave != null)
            {
                n++;
                var ct = cfg.cave.tiers[cave.tier];
                Tile().Item(Icon("rock"), $"×{ct.stones}", Loc.T("Đá tiềm năng"), Rarity.Epic);
                // thưởng lần đầu qua tầng (Potential.WinCave), không cần lượt
                if (Potential.CaveFirst(s, cave.tier))
                {
                    if (ct.firstStones > 0) { n++; Tile().Item(Icon("rock"), $"×{ct.firstStones}", Loc.T("Đá tiềm năng"), Rarity.Epic).Tag(Loc.T("Lần đầu"), Theme.Yellow); }
                    if (ct.firstCrystals > 0) { n++; PotentialPanel.CrystalTile(Tile(), ct.firstCrystals).Tag(Loc.T("Lần đầu"), Theme.Yellow); }
                    if (ct.firstEvo > 0) { n++; Tile().EvoStones(ct.firstEvo).Tag(Loc.T("Lần đầu"), Theme.Yellow); }
                }
            }
            else
            {
                bool first = !Progress.StageCleared(s, st);
                n++;
                var balls = Tile().Item(Icon("ball"), $"×{Progress.StageBalls(d, st, first)}", "Bi");
                if (first) balls.Tag(Loc.T("Lần đầu"), Theme.Yellow);
                foreach (var dr in st.drops)
                {
                    var h = d.Hero(dr.HeroFor(s));
                    if (dr.gift)
                    {
                        if (!first) continue;
                        n++;
                        Tile().Hero(h, "", false).Tag(Loc.T("MỚI!"), Theme.Red);
                        continue;
                    }
                    n++;
                    double ch = first ? dr.chance : dr.chance * (dr.chance >= 1 ? 0.5 : 0.8);
                    Tile().Hero(h, dr.min == dr.max ? $"×{dr.min}" : $"×{dr.min}–{dr.max}").Tag(ch < 1 ? CardText.Pct(ch) : "", Theme.Paper2);
                }
            }
            // ô cỡ RewardTile, một hàng tới 5 ô (đếm n vì Destroy của Clear chưa xong trong khung này)
            int perRow = Mathf.Min(5, Mathf.Max(1, n)), rows = (n + perRow - 1) / perRow;
            p.rewardGrid.cellSize = new Vector2(RewardTile.W, RewardTile.H);
            p.rewardGrid.spacing = new Vector2(18, 28); // chừa chỗ nhãn ô hàng dưới
            p.rewardGrid.constraintCount = perRow;
            p.rewardGrid.childAlignment = TextAnchor.UpperCenter;
            p.rewardLayout.preferredHeight = rows * RewardTile.H + (rows - 1) * 28 + 16;
        }

        RewardTile Tile() => Ui.Spawn(tilePrefab, p.rewards);

        public static Rarity ChestRarity(SlotKind k) => k == SlotKind.ChestGold ? Rarity.Legend : k == SlotKind.ChestSilver ? Rarity.Rare : Rarity.Common;

        // lực chiến đội đang chọn so với địch: nhãn mức khó theo tỉ lệ, có tính khắc hệ (2026-12-02: Kim 50k gặp Hỏa 36k ghi "Dễ" mà máy tự
        // đánh 1 đấu 1 chỉ thắng khoảng 50%; khắc hệ quy ra hệ số lực chiến TeamPower.ElemFactor). Bị khắc thì ô cảnh báo ghi rõ thiệt bao
        // nhiêu và hệ nên mang
        void ShowPower()
        {
            var d = App.Data;
            var s = App.Save.Data;
            var mineTeam = Teams.Player(s, team, d);
            double ef = foeTeam != null && team.Count > 0 ? TeamPower.ElemFactor(d.Cfg, d, mineTeam, foeTeam) : 1;
            ElemWarn(ef);
            if (!power.root) return;
            int mine = TeamPower.Of(d.Cfg, d, mineTeam);
            power.foe.text = NumFmt.Short(foePower);
            power.mine.text = NumFmt.Short(mine);
            double r = foePower > 0 ? mine * ef / foePower : 9;
            var (label, color) = r >= 1.25 ? (Loc.T("Dễ"), Theme.Green) : r >= 0.95 ? (Loc.T("Vừa"), Theme.Yellow) : r >= 0.75 ? (Loc.T("Khó"), Theme.Orange) : (Loc.T("Rất khó"), Theme.Red);
            power.verdict.text = label;
            power.verdictBg.color = color;
            power.mine.color = r >= 0.95 ? Theme.GreenD : Theme.RedD;
        }

        // ô cảnh báo: thiếu cấp (đặt ở Show) và bị khắc hệ (theo đội đang chọn)
        void ElemWarn(double ef)
        {
            if (!p.warn) return;
            string elem = null;
            if (!locked && ef < 0.95 && leadEnemy != null)
                elem = Loc.F("Bị hệ {0} khắc: chịu ×1,5, đánh ×0,75 (như −{1}% lực chiến). Nên mang hệ {2}.",
                    Elements.Name(leadEnemy.elem), Mathf.RoundToInt((float)((1 - ef) * 100)), Elements.Name(Progress.CounterOf(leadEnemy.elem)));
            string text = levelWarn == null ? elem : elem == null ? levelWarn : levelWarn + "\n" + elem;
            p.warn.SetActive(text != null);
            if (!p.warnText) return;
            p.warnText.text = text ?? "";
            // hai câu (thiếu cấp + khắc hệ) thì co chữ cho vừa ô (prefab cỡ 28, không tự co)
            if (wSize0 <= 0) wSize0 = p.warnText.fontSize;
            p.warnText.enableAutoSizing = elem != null;
            p.warnText.fontSizeMax = wSize0;
            p.warnText.fontSizeMin = Mathf.Min(wSize0, 18);
            if (elem == null) p.warnText.fontSize = wSize0;
        }

        // đội hình: ô đã mở chạm để mở bể tướng, ô khoá ghi điều kiện mở
        void DrawTeam()
        {
            var d = App.Data;
            var s = App.Save.Data;
            int open = Progress.TeamSlots(s);
            if (teamTitle) teamTitle.text = Loc.F("Đội của bạn ({0}/{1})", open, p.slots.Length);
            if (teamHint) teamHint.text = Loc.T("chạm ô để đổi");
            for (int i = 0; i < p.slots.Length; i++)
            {
                string hid = i < team.Count ? team[i] : null;
                var slot = p.slots[i];
                bool locked = i >= open, filled = hid != null && !locked;
                slot.bg.color = locked ? Theme.Hex("#e2dccd") : filled ? Theme.Hex("#eaf6df") : Theme.Hex("#f6efdc");
                slot.portrait.gameObject.SetActive(filled);
                slot.name.gameObject.SetActive(filled);
                slot.empty.SetActive(!filled);
                if (slot.paper) slot.paper.gameObject.SetActive(filled);
                if (slot.crown) slot.crown.SetActive(false);
                if (slot.level)
                {
                    slot.level.gameObject.SetActive(filled);
                    slot.level.Value.text = Loc.F("Cấp {0}", s.level);
                    FitChip(slot.level);
                }
                var emptyText = slot.empty.GetComponentInChildren<TextMeshProUGUI>(true);
                if (emptyText) emptyText.text = locked ? Loc.F("Khoá\n<size=70%>{0}</size>", Progress.SlotNeed(i)) : Loc.T("Trống\n<size=70%>chạm để chọn</size>");
                slot.click.enabled = true;
                int k = i;
                slot.click.OnClick = () =>
                {
                    if (k >= Progress.TeamSlots(App.Save.Data))
                    {
                        App.Audio.Play("error");
                        App.Toasts.Show(Loc.F("Ô đội {0} mở khi {1}", k + 1, Progress.SlotNeed(k)), Icon("lock"));
                        return;
                    }
                    App.Audio.Play("click");
                    OpenPicker();
                };
                if (!filled) continue;
                var h = d.Hero(hid);
                PaintRarity(slot, h.rarity);
                slot.portrait.Bind(h, 165);
                slot.name.text = i == 0 ? $"{Loc.T("Ra trước · ").TrimEnd(' ', '·')}\n{h.name}" : h.name;
                FitName(slot.name);
            }

            // lưới kho tướng cũ trong hộp: thay bằng bể tướng
            p.roster.gameObject.SetActive(false);
            p.hint.gameObject.SetActive(false);
            p.go.SetText(locked ? Loc.T("Chưa mở") : Loc.T("Xuất trận!"));
            p.go.Interactable = team.Count > 0 && !locked;
            PokiClash.UI.UiMotion.Of(p.go).breath = p.go.Interactable; // bộ UI Sa Bàn: nút Xuất trận thở mời bấm
            ShowPower();
        }

        // chip cấp góc ô đội giãn vừa chữ ("Cấp 200" tràn khỏi viên giấy, soát UI 2026-11-23)
        static void FitChip(UiChip c)
        {
            var v = c.Value;
            float pad = c.Rect.rect.width - v.rectTransform.rect.width; // phần chừa icon và lề
            float need = v.GetPreferredValues(v.text).x + pad + 6;
            if (need > c.Rect.rect.width + 0.5f) c.Rect.sizeDelta += new Vector2(need - c.Rect.rect.width, 0);
        }

        // tên trong ô đội hai dòng ("Ra trước" / tên tướng) ở đáy ô, chữ không dưới 16 (một dòng co còn 15 px, soát UI 2026-11-23)
        static void FitName(TextMeshProUGUI t)
        {
            t.textWrappingMode = TextWrappingModes.Normal;
            t.enableAutoSizing = true;
            t.fontSizeMax = 24;
            t.fontSizeMin = 16;
            t.lineSpacing = -18;
            t.alignment = TextAlignmentOptions.Bottom;
            var r = t.rectTransform;
            r.anchorMin = new Vector2(0, 0);
            r.anchorMax = new Vector2(1, 0);
            r.pivot = new Vector2(0.5f, 0);
            r.sizeDelta = new Vector2(-52, 58);
            r.anchoredPosition = new Vector2(0, 20); // trên viền dưới của khung màu độ hiếm
        }

        // ô đội có tướng: khung màu độ hiếm, giấy lót xanh nhạt (màu ô có tướng cũ) lùi vào, vương miện Huyền thoại
        static void PaintRarity(Slot slot, Rarity r)
        {
            if (!slot.paper) return;
            slot.paper.color = slot.bg.color;
            slot.bg.color = Theme.Of(r);
            float w = Theme.RarityInset(r, 0.7f, 5);
            var pr = slot.paper.rectTransform;
            pr.offsetMin = new Vector2(w, w);
            pr.offsetMax = new Vector2(-w, -w);
            if (slot.crown) slot.crown.SetActive(r == Rarity.Legend);
        }

        // bể tướng: chọn một lần đủ đội, xong thì vẽ lại ô đội
        void OpenPicker()
        {
            var s = App.Save.Data;
            App.Modals.Open(pickerPrefab).Show(team, Progress.TeamSlots(s), leadEnemy, picked =>
            {
                team = picked;
                DrawTeam();
            });
        }

        void Go()
        {
            if (team.Count == 0 || locked) return;
            var s = App.Save.Data;
            s.team = new List<string>(team);
            App.Save.Save();
            Close();
            App.Router.Go(SceneIds.Battle, new BattleArgs { stageId = st.id, team = new List<string>(team), badge = badge, cave = cave });
        }
    }
}

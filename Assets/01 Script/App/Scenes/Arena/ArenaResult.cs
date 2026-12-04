// Kết trận Đảo Đấu Trường (BattleController gọi khi trận có ArenaRef; GD_Claude/40 mục 3): trận xếp hạng cộng / trừ cúp, xu, mốc thắng
// ngày (Arena.Finish); sân tập không tính gì. Bỏ trận giữa chừng (nút tạm dừng → Bỏ trận) tính thua (Forfeit). Nút: xếp hạng "Về Đấu
// trường" (về sân đấu kèm ArenaReturn); sân tập "Đấu lại" + "Về Sân tập" (màn riêng ArenaTraining). Trận xếp hạng đầu: gà MC khoanh ô cúp,
// nói cúp và xu (ArenaGuide.ResultTip).
using System.Collections;
using System.Collections.Generic;
using PokiClash.Core;
using PokiClash.Game;
using PokiClash.UI;
using UnityEngine;

namespace PokiClash
{
    public static class ArenaResult
    {
        static Sprite Icon(string n) => App.Art ? App.Art.Icon(n) : null;

        // bỏ trận: trận xếp hạng tính thua (vé đã trừ lúc bấm Đánh)
        public static void Forfeit(ArenaRef r)
        {
            if (r == null) return;
            if (!r.practice) Arena.Finish(App.Save.Data, App.Data, r, false, SaveService.Now(), new Rng(Rng.RandomSeed()));
            App.Save.Save();
            App.Router.Go(r.practice ? SceneIds.ArenaTraining : SceneIds.ArenaFight, new ArenaReturn { slot = r.slot, won = false, practice = r.practice });
        }

        public static IEnumerator Run(Battle b, ArenaRef r, StageDef stage, List<string> team, BattleResultDialog resultPrefab)
        {
            var s = App.Save.Data;
            var d = App.Data;
            double now = SaveService.Now();
            bool win = b.winner == 0;
            s.stats.battles++;
            if (win) s.stats.wins++;
            ArenaOutcome o = r.practice ? null : Arena.Finish(s, d, r, win, now, new Rng(Rng.RandomSeed()));
            App.Save.Save();
            // tiếng và rung thắng / thua do đoạn kết trên sân lo (BattleOutro, chạy trước hộp này)
            var m = App.Modals.Open(resultPrefab, mandatory: true);
            string head = r.practice ? Loc.F("Sân tập: {0}", r.foe.name) : Loc.F("Đấu trường: {0}", r.foe.name);
            m.Show(win, head, 38, Loc.F("{0} hiệp · gây {1} sát thương", b.round, b.dmgDealt[0]));
            m.Team(team, win);
            if (o != null)
            {
                var pts = m.Reward().Item(Icon("trophy"), o.delta >= 0 ? $"+{o.delta}" : o.delta.ToString(), Loc.T("Cúp"), Rarity.Epic);
                Guide.Mark(ArenaGuide.KCups, pts);
                if (o.bonus > 0) pts.Tag(Loc.F("Chuỗi {0}", o.streak), Theme.Yellow);
                if (o.coins > 0) m.Reward().Item(Icon("arena_coin"), $"×{o.coins}", Loc.T("Xu đấu trường"), Rarity.Rare);
                foreach (var rw in o.rewards)
                {
                    if (rw.k == RewardKind.Shards && d.Hero(rw.res?.hero ?? rw.hero) is HeroDef h) m.Reward().Hero(h, $"×{rw.res?.n ?? rw.n}").Tag(Loc.T("Mốc ngày"), Theme.Yellow);
                    else if (rw.k == RewardKind.EvoStones) m.Reward().EvoStones(rw.n).Tag(Loc.T("Mốc ngày"), Theme.Yellow);
                    else if (rw.k == RewardKind.Stones) m.Reward().Item(Icon("rock"), $"×{rw.n}", Loc.T("Đá tiềm năng"), Rarity.Epic).Tag(Loc.T("Mốc ngày"), Theme.Yellow);
                    else if (rw.k == RewardKind.Crystal) m.Reward().Item(Icon("shard"), $"×{rw.n}", Loc.T("Đá tinh"), Rarity.Legend).Tag(Loc.T("Mốc ngày"), Theme.Yellow);
                }
                var c = Arena.C(d);
                string tip = o.tierAfter > o.tierBefore ? Loc.F("Lên bậc {0}! Cuối mùa nhận quà theo bậc.", c.tiers[o.tierAfter].Name)
                    : win ? Loc.F("Hạng {0} trên bảng mùa.", o.placeAfter)
                    : o.delta == 0 ? Loc.T("Thua nhưng không tụt bậc: cúp giữ ở mốc bậc.")
                    : Loc.T("Cúp càng cao đối thủ càng mạnh. Nâng cấp, lên sao đội hoặc đổi đội khắc hệ rồi tìm trận lại.");
                m.Tips(tip);
            }
            else m.Tips(Loc.T("Đấu tập không mất vé, không tính cúp, không có thưởng."));
            var rr = r;
            if (r.practice)
                m.Button(Loc.T("Đấu lại"), BtnColor.Yellow, 260, () => App.Router.Go(SceneIds.Battle, new BattleArgs { stageId = stage.id, team = team, arena = rr }));
            m.Button(r.practice ? Loc.T("Về Sân tập") : Loc.T("Về Đấu trường"), win ? BtnColor.Green : BtnColor.Paper, 300,
                () => App.Router.Go(rr.practice ? SceneIds.ArenaTraining : SceneIds.ArenaFight, new ArenaReturn { slot = rr.slot, won = win, practice = rr.practice }));
            yield return new WaitForSecondsRealtime(0.12f);
            App.Audio.Play("stamp");
            Haptics.Play(Haptic.Stamp);
            if (o != null)
            {
                yield return new WaitForSecondsRealtime(0.6f);
                ArenaGuide.ResultTip(o);
            }
        }
    }
}

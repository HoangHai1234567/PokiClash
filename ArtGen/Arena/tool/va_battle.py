# Vá BattleController.cs cho trận xếp hạng Đảo Đấu Trường như PvP thật (đồng hồ lượt, đồng xu, đối thủ suy nghĩ), theo neo, lên bản
# mới nhất trên đĩa. py -3 -I va_battle.py <đường dẫn vào> <đường dẫn ra>
import sys

sys.stdout.reconfigure(encoding="utf-8")
src, dst = sys.argv[1], sys.argv[2]
raw = open(src, "rb").read()
bom = raw.startswith(b"\xef\xbb\xbf")
t = raw.decode("utf-8-sig")
crlf = "\r\n" in t
t = t.replace("\r\n", "\n")
MARK = "ArenaBattleHud hud;"
if MARK in t:
    print("đã vá")
    sys.exit(0)

R = [
    ("""        ArenaRef arena;
""", """        ArenaRef arena;
        ArenaBattleHud hud; // trận xếp hạng Đảo Đấu Trường: đồng hồ lượt, đồng xu (ArenaBattleHud)
        float foeLeft; // giây còn lại trong lượt của đối thủ đấu trường
"""),
    ("""            view.Stage.speed = Pace;
""", """            view.Stage.speed = Pace;
            // đấu trường xếp hạng như PvP thật (2026-11-30): tung đồng xu chọn bên đi trước, bù lượt đầu cho bên đi sau, đồng hồ lượt
            if (arena != null && !arena.practice)
            {
                var ac = Arena.C(d);
                if (ac.randomFirst) b.first = new Rng(seed ^ 0x9E3779B9u).Chance(0.5) ? 1 : 0;
                b.openPicks = ac.openPicks;
                hud = ArenaBattleHud.Spawn(view.Overlay);
            }
"""),
    ("""            int foePower = TeamPower.Of(d.Cfg, d, Teams.Enemy(stage, d));
""", """            int foePower = arena != null ? Arena.Power(d, arena.foe) : TeamPower.Of(d.Cfg, d, Teams.Enemy(stage, d));
"""),
    ("""            yield return view.Intro.Play(Loc.F("{0} · Ải {1}", zone.name, stage.idx), stage.name, Members(0), Members(1), minePower, foePower);""",
     """            string head = arena == null ? Loc.F("{0} · Ải {1}", zone.name, stage.idx)
                : arena.practice ? Loc.T("Sân tập")
                : Loc.F("Đấu trường · {0} · {1} cúp", Arena.Tier(d, arena.foe.pts).Name, NumFmt.Short(arena.foe.pts));
            yield return view.Intro.Play(head, stage.name, Members(0), Members(1), minePower, foePower);"""),
    ("""            startedAt = Time.realtimeSinceStartup;
            yield return player.PlayAll(b.StartBattle());""", """            // đấu trường xếp hạng: tung đồng xu, đối thủ chào
            if (hud)
            {
                yield return hud.Coin(b.first, b.openPicks);
                if (!alive) yield break;
                string hi = ArenaBattleHud.Greeting();
                if (hi != null) view.Stage.Text(1, hi, "#fff2c4", 24);
            }
            startedAt = Time.realtimeSinceStartup;
            yield return player.PlayAll(b.StartBattle());"""),
    ("""            TutorTurn();
            while (alive && waitingPick)
            {
                // bật tự chơi giữa lúc chiêu đang chiếu (hoặc thẻ còn đang bay vào hàng) thì chờ xong
                if (auto && !busy && view.Flying == 0)
                {
                    waitingPick = false;
                    yield return AiPicking();
                    yield break;
                }
                yield return null;
            }
        }""", """            TutorTurn();
            // đấu trường xếp hạng: đồng hồ lượt (chỉ chạy lúc bấm được), hết giờ thì máy chọn nốt lượt
            float left = hud ? Arena.C(App.Data).turnSeconds : 0;
            if (hud) hud.TurnStart(0, left);
            while (alive && waitingPick)
            {
                // bật tự chơi giữa lúc chiêu đang chiếu (hoặc thẻ còn đang bay vào hàng) thì chờ xong
                if (auto && !busy && view.Flying == 0)
                {
                    waitingPick = false;
                    if (hud) hud.TurnEnd();
                    yield return AiPicking();
                    yield break;
                }
                if (hud && WaitingPlayer)
                {
                    left -= Time.unscaledDeltaTime * fast;
                    hud.TurnTick(left);
                    if (left <= 0)
                    {
                        hud.TimeUp();
                        view.Stage.Text(0, Loc.T("Hết giờ! Máy chọn nốt lượt này"), "#ff8a7a", 22);
                        waitingPick = false;
                        yield return AiPicking();
                        hud.TurnEnd();
                        yield break;
                    }
                }
                yield return null;
            }
            if (hud) hud.TurnEnd();
        }"""),
    ("""            if (side == 1) view.RenderFoeThinking();
            else view.RenderOffer(true);
            yield return W(420);
            int sw = BattleAi.SwapChoice(b);
            if (sw >= 0) yield return player.PlayAll(b.Swap(sw));
            while (alive && b.phase == Phase.Picking)
            {
                var inn = BattleAi.Innate(b);""", """            if (side == 1) view.RenderFoeThinking();
            else view.RenderOffer(true);
            // đối thủ đấu trường xếp hạng "suy nghĩ" như người (đồng hồ lượt của nó chạy)
            bool think = side == 1 && hud;
            if (think)
            {
                foeLeft = Arena.C(App.Data).turnSeconds;
                hud.TurnStart(1, foeLeft);
                yield return FoeThink(true);
            }
            yield return W(420);
            int sw = BattleAi.SwapChoice(b);
            if (sw >= 0) yield return player.PlayAll(b.Swap(sw));
            bool firstAct = true;
            while (alive && b.phase == Phase.Picking)
            {
                if (think && !firstAct) yield return FoeThink(false);
                firstAct = false;
                if (!alive || b.phase != Phase.Picking) break;
                var inn = BattleAi.Innate(b);"""),
    ("""            // lá cuối còn bay vào hàng: chờ chạm rồi mới ra đòn
            while (alive && view.Flying > 0) yield return null;
        }
""", """            // lá cuối còn bay vào hàng: chờ chạm rồi mới ra đòn
            while (alive && view.Flying > 0) yield return null;
            if (think) hud.TurnEnd();
        }

        // đối thủ đấu trường nghĩ: đầu lượt thinkMin..thinkMax giây (thỉnh thoảng slowMin..slowMax), mỗi lần chọn pickMin..pickMax; không
        // bao giờ để hết giờ. Thời gian chỉ là nhịp màn hình (UnityEngine.Random), không đụng hạt giống trận.
        IEnumerator FoeThink(bool start)
        {
            var c = Arena.C(App.Data);
            float sec = start
                ? (UnityEngine.Random.value < c.slowChance ? UnityEngine.Random.Range((float)c.slowMin, (float)c.slowMax)
                    : UnityEngine.Random.Range((float)c.thinkMin, (float)c.thinkMax))
                : UnityEngine.Random.Range((float)c.pickMin, (float)c.pickMax);
            sec = Mathf.Min(sec, foeLeft - 2);
            for (float u = 0; u < sec && alive; u += Time.unscaledDeltaTime * fast)
            {
                foeLeft -= Time.unscaledDeltaTime * fast;
                if (hud) hud.TurnTick(foeLeft);
                yield return null;
            }
        }
"""),
]
for a, b2 in R:
    n = t.count(a)
    if n != 1:
        print("KHONG KHOP", n, a[:90])
        sys.exit(1)
    t = t.replace(a, b2)
if crlf:
    t = t.replace("\n", "\r\n")
open(dst, "w", encoding="utf-8-sig" if bom else "utf-8", newline="").write(t)
print("ok ->", dst)

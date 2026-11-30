# Sân đấu bản 2 (2026-11-30): khán giả ArenaCrowd thay PitCrowd, người dẫn trận ArenaAnnouncer. Vá bản nháp overlay ArenaFightScene.cs.
import sys

sys.stdout.reconfigure(encoding="utf-8")


def patch(p, R):
    t = open(p, encoding="utf-8").read()
    for a, b in R:
        if t.count(a) != 1:
            print("KHONG KHOP", p, t.count(a), a[:80])
            sys.exit(1)
        t = t.replace(a, b)
    open(p, "w", encoding="utf-8", newline="\n").write(t)


patch("overlay/App/Scenes/Arena/ArenaFightScene.cs", [
    ("""// - Cổng sắt dưới bảng điểm (song là lớp rời, trượt lên sau vòm đá) mở khi đối thủ chạy ra rồi sập lại; khán giả (PitCrowd, các mảnh cắt
//   từ nền bằng ArtGen/Arena/tach_lop.py) nhún nhẹ suốt, reo lên khi đội mình vào sân, đối thủ ra sân, dấu VS đập xuống; tiếng ồn nền và
//   tiếng reo dùng chung với Hầm đấu (pitCrowd, pitCheer1/2) (người dùng 2026-11-30).""",
     """// - Cổng sắt dưới bảng điểm (song là lớp rời, trượt lên sau vòm đá) mở khi đối thủ chạy ra rồi sập lại; khán giả (ArenaCrowd: ảnh gen
//   riêng xếp lên hàng ghế trống, ArtGen/Arena/tach_lop.py) nhún nhẹ suốt, reo lên khi đội mình vào sân, đối thủ ra sân, dấu VS đập
//   xuống; tiếng ồn nền và tiếng reo dùng chung với Hầm đấu (pitCrowd, pitCheer1/2) (người dùng 2026-11-30).
// - Người dẫn trận (ArenaAnnouncer, gà trống MC ở ban công trái): chào khi vào sân (vừa thắng / thua thì nói khác), hô lúc tìm trận, chỉ
//   đối thủ khi ra cổng, hô bắt đầu + đếm 3-2-1; rảnh thì nói mẹo, chạm vào cũng nói mẹo."""),
    ("""        [SerializeField] PitCrowd crowd;""", """        [SerializeField] ArenaCrowd crowd;
        [SerializeField] ArenaAnnouncer mc;"""),
    ("""        public void SetupGate(RectTransform bars, PitCrowd pitCrowd)
        {
            gateBars = bars; crowd = pitCrowd;
        }""", """        public void SetupGate(RectTransform bars, ArenaCrowd arenaCrowd, ArenaAnnouncer announcer)
        {
            gateBars = bars; crowd = arenaCrowd; mc = announcer;
        }"""),
    ("""        float nextTick, gateY, lastCheer = -10;""", """        float nextTick, gateY, lastCheer = -10, nextChat;"""),
    ("""            App.Audio.Loop("pitCrowd", CrowdHum);
            FillMine(Pick(Lobby, Arena.Team(S).Count));""", """            App.Audio.Loop("pitCrowd", CrowdHum);
            if (mc)
            {
                mc.Tapped = () =>
                {
                    if (phase == Phase.Lobby) mc.Say(Tip(), ArenaAnnouncer.Pose.Point, 3.2f);
                };
                StartCoroutine(Greet(args as ArenaReturn));
            }
            nextChat = Time.unscaledTime + UnityEngine.Random.Range(14f, 20f);
            FillMine(Pick(Lobby, Arena.Team(S).Count));"""),
    ("""        void Update()
        {
            if (Time.unscaledTime < nextTick) return;""", """        void Update()
        {
            // người dẫn trận rảnh thì chen một mẹo
            if (mc && phase == Phase.Lobby && !mc.Talking && Time.unscaledTime > nextChat)
            {
                nextChat = Time.unscaledTime + UnityEngine.Random.Range(14f, 20f);
                mc.Say(Tip(), ArenaAnnouncer.Pose.Idle, 3.2f);
            }
            if (Time.unscaledTime < nextTick) return;"""),
    ("""            phase = Phase.Search;
            Render();
            searchCo = StartCoroutine(Search());""", """            phase = Phase.Search;
            Render();
            if (mc) mc.Say(Loc.T("Đang tìm đối thủ xứng tầm…"), ArenaAnnouncer.Pose.Shout, 0);
            searchCo = StartCoroutine(Search());"""),
    ("""            searchRoot.gameObject.SetActive(false);
            phase = Phase.Lobby;
            Render();
        }

        static string Elapsed""", """            searchRoot.gameObject.SetActive(false);
            phase = Phase.Lobby;
            Render();
            if (mc) mc.Say(Loc.T("Chưa sẵn sàng à? Tôi đợi!"), ArenaAnnouncer.Pose.Idle, 2f);
            nextChat = Time.unscaledTime + UnityEngine.Random.Range(14f, 20f);
        }

        static string Elapsed"""),
    ("""            yield return foe.RunFrom(Gate, 0.3f, OpenGate);""", """            yield return foe.RunFrom(Gate, 0.3f, OpenGate);
            if (mc) mc.Say(Loc.F("Đối thủ đã tới: {0}!", f.name), ArenaAnnouncer.Pose.Point, 0);"""),
    ("""            StartCoroutine(Shake(stage, 14, 0.25f));
            Cheer(1.2f);""", """            StartCoroutine(Shake(stage, 14, 0.25f));
            Cheer(1.2f);
            if (mc) mc.Say(Loc.T("Trận đấu bắt đầu!"), ArenaAnnouncer.Pose.Cheer, 0);"""),
    ("""                fight.SetText(Loc.F("Vào trận sau {0}", k));""", """                fight.SetText(Loc.F("Vào trận sau {0}", k));
                if (mc) mc.Say(Loc.F("{0}!", k), ArenaAnnouncer.Pose.Shout, 0);"""),
    ("""        IEnumerator CheerNow(float secs)""", """        // lời chào khi vào sân (sau khi đội mình chạy vào)
        IEnumerator Greet(ArenaReturn back)
        {
            for (float u = 0; u < 1.1f; u += Time.unscaledDeltaTime) yield return null;
            while (App.Router.Busy) yield return null;
            if (!mc || phase != Phase.Lobby) yield break;
            if (back != null && back.won) mc.Say(Loc.T("Thắng đẹp lắm! Khán giả phát cuồng rồi!"), ArenaAnnouncer.Pose.Cheer, 2.8f);
            else if (back != null) mc.Say(Loc.T("Thua keo này, ta bày keo khác!"), ArenaAnnouncer.Pose.Point, 2.8f);
            else
            {
                string[] hi = { "Chào mừng tới Đấu Trường!", "Khán giả đã đông đủ, ai lên sàn nào?", "Hôm nay ai sẽ leo bậc đây?" };
                mc.Say(Loc.T(hi[UnityEngine.Random.Range(0, hi.Length)]), ArenaAnnouncer.Pose.Shout, 2.8f);
            }
            if (back != null && back.won) Cheer(1.4f);
        }

        // mẹo của người dẫn trận
        static string Tip()
        {
            var c = Arena.C(D);
            int maxWins = c.daily.Count > 0 ? c.daily[c.daily.Count - 1].wins : 5;
            switch (UnityEngine.Random.Range(0, 6))
            {
                case 0: return Loc.F("Mỗi ngày có {0} vé đánh miễn phí!", c.tickets);
                case 1: return Loc.T("Cúp càng cao, đối thủ càng mạnh!");
                case 2: return Loc.F("Thắng {0} trận trong ngày có mảnh tướng nổi bật!", maxWins);
                case 3: return Loc.T("Chạm sân để đổi đội!");
                case 4: return Loc.T("Bảng vàng đang chờ tên bạn!");
                default: return Loc.T("Xu Đấu Trường đổi được đá tiến hóa ở quầy!");
            }
        }

        IEnumerator CheerNow(float secs)"""),
])
print("ok")

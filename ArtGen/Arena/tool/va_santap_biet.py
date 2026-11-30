# Sân tập chỉ dùng tướng người chơi đã biết (người dùng 2026-11-30): vá bản nháp overlay của Arena.cs, ArenaTests.cs, ArenaTrainingScene.cs.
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


patch("overlay/Core/Arena/Arena.cs", [
    ("""// - Sân tập (màn riêng ArenaTraining): đội tập theo hệ (tướng cùng hệ) và độ mạnh (practice: Yếu / Ngang / Mạnh × lực chiến đội mình),
//   không vé, không cúp, không thưởng (ArenaRef.practice).""", """// - Sân tập (màn riêng ArenaTraining): đội tập theo hệ (tướng cùng hệ) và độ mạnh (practice: Yếu / Ngang / Mạnh × lực chiến đội mình),
//   không vé, không cúp, không thưởng (ArenaRef.practice). Chỉ dùng tướng người chơi đã biết (người dùng 2026-11-30): đã mở khoá, hoặc là
//   địch ở ải đã qua / ải đang mở của từng đảo (Known); hệ chưa biết tướng nào thì khoá."""),
    ("""        // đội tập hệ elem, độ mạnh strength (0 Yếu, 1 Ngang, 2 Mạnh): tướng cùng hệ (cố định trong ngày), lực chiến đội mình × practice
        public static ArenaFoe Practice(SaveData s, GameData d, double now, Elem elem, int strength)
        {
            var c = C(d);
            strength = Math.Max(0, Math.Min(c.practice.Length - 1, strength));
            int size = Size(s);
            var team = Team(s);
            var pool = ArenaBots.Pool(d).Where(h => h.elem == elem).ToList();
            if (pool.Count == 0) pool = ArenaBots.Pool(d);""", """        // tướng người chơi đã biết: đã mở khoá, hoặc là địch ở ải đã qua / ải đang mở (StageOpen) của từng đảo
        public static HashSet<string> Known(SaveData s, GameData d)
        {
            var set = new HashSet<string>();
            foreach (var h in ArenaBots.Pool(d))
                if (s.Hero(h.id)?.owned == true) set.Add(h.id);
            foreach (var st in d.Stages)
            {
                int z = (int)st.zone;
                if (z < 0 || z >= s.zones.Length || st.idx > s.zones[z] + 1) continue;
                foreach (var e in st.enemies)
                    if (!string.IsNullOrEmpty(e.hero)) set.Add(e.hero);
            }
            return set;
        }

        // tướng đội tập hệ elem được dùng (rỗng: hệ đó khoá ở sân tập)
        public static List<HeroDef> PracticePool(SaveData s, GameData d, Elem elem)
        {
            var known = Known(s, d);
            return ArenaBots.Pool(d).Where(h => h.elem == elem && known.Contains(h.id)).ToList();
        }

        // đội tập hệ elem, độ mạnh strength (0 Yếu, 1 Ngang, 2 Mạnh): tướng cùng hệ người chơi đã biết (cố định trong ngày), lực chiến
        // đội mình × practice. null: hệ đó chưa biết tướng nào
        public static ArenaFoe Practice(SaveData s, GameData d, double now, Elem elem, int strength)
        {
            var c = C(d);
            strength = Math.Max(0, Math.Min(c.practice.Length - 1, strength));
            int size = Size(s);
            var team = Team(s);
            var pool = PracticePool(s, d, elem);
            if (pool.Count == 0) return null;"""),
])

patch("overlay/Tests/ArenaTests.cs", [
    ("""        [Test]
        public void SanTap_TheoHe_DoManh()
        {
            var s = Save(60);
            double t = At(2026, 12, 2);""", """        static readonly Elem[] Elems5 = { Elem.Kim, Elem.Moc, Elem.Thuy, Elem.Hoa, Elem.Tho };

        [Test]
        public void SanTap_ChiTuongDaBiet()
        {
            var s = Save(60);
            double t = At(2026, 12, 2);
            var known = Arena.Known(s, D);
            Assert.IsTrue(known.Contains(TestData.OldStarter), "tướng đã mở khoá");
            foreach (Elem e in Elems5)
            {
                var f = Arena.Practice(s, D, t, e, 1);
                if (f == null)
                {
                    Assert.IsEmpty(Arena.PracticePool(s, D, e), "hệ khoá khi chưa biết tướng nào");
                    continue;
                }
                Assert.IsTrue(f.team.All(m => known.Contains(m.hero)), "đội tập chỉ có tướng đã biết");
            }
            // qua thêm ải thì biết thêm địch của ải đó
            var z = Elem.Hoa;
            var next = D.ZoneStages(z).OrderBy(x => x.idx).Skip(5).First();
            int before = Arena.Known(s, D).Count;
            s.zones[(int)z] = next.idx;
            var after = Arena.Known(s, D);
            Assert.GreaterOrEqual(after.Count, before);
            Assert.IsTrue(next.enemies.All(en => after.Contains(en.hero)));
        }

        [Test]
        public void SanTap_TheoHe_DoManh()
        {
            var s = Save(60);
            for (int z = 0; z < 5; z++) s.zones[z] = 40; // đã đánh xa: đủ tướng mỗi hệ
            double t = At(2026, 12, 2);"""),
])

patch("overlay/App/Scenes/Arena/ArenaTrainingScene.cs", [
    ("""//   vuốt trên bãi cũng đổi hệ. Dải đáy""", """//   vuốt trên bãi cũng đổi hệ. Đội tập chỉ có tướng người chơi đã biết (mở khoá hoặc gặp ở ải đã đánh tới, Arena.Known; người dùng
//   2026-11-30): hệ chưa biết tướng nào thì chip mờ, icon ổ khoá, chạm báo cách mở. Dải đáy"""),
    ("""            mode.text = Loc.T("Sân tập: không mất vé, không tính cúp, không thưởng");""", """            mode.text = Loc.T("Sân tập: không mất vé, không tính cúp, không thưởng");
            if (!Open(elemPick)) elemPick = FirstOpen();"""),
    ("""        void MakeFoe() => foe = Arena.Practice(S, D, Now, Elems[elemPick], levelPick);""", """        void MakeFoe() => foe = Arena.Practice(S, D, Now, Elems[elemPick], levelPick);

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
        }"""),
    ("""                if (Mathf.Abs(dragX) > Screen.width * 0.06f) Choose((elemPick + (dragX < 0 ? 1 : Elems.Length - 1)) % Elems.Length, levelPick);""",
     """                if (Mathf.Abs(dragX) > Screen.width * 0.06f) Choose(NextOpen(elemPick, dragX < 0 ? 1 : -1), levelPick);"""),
    ("""                Theme.SetSprite(elems[k].icon, App.Art ? App.Art.Icon(CasinoTableScene.ElemIcon(Elems[k])) : null);
                elems[k].fill.color = k == elemPick ? Color.Lerp(Theme.Of(Elems[k]), Color.white, 0.25f) : new Color(1, 0.98f, 0.92f, 0.9f);""",
     """                // hệ chưa biết tướng nào: chip mờ, icon ổ khoá
                bool open = Open(k);
                Theme.SetSprite(elems[k].icon, App.Art ? App.Art.Icon(open ? CasinoTableScene.ElemIcon(Elems[k]) : "lock") : null);
                elems[k].icon.color = open ? Color.white : new Color(1, 1, 1, 0.6f);
                elems[k].fill.color = !open ? new Color(0.62f, 0.6f, 0.58f, 0.75f)
                    : k == elemPick ? Color.Lerp(Theme.Of(Elems[k]), Color.white, 0.25f) : new Color(1, 0.98f, 0.92f, 0.9f);"""),
    ("""        void Choose(int elem, int level)
        {
            if (elem == elemPick && level == levelPick) return;""", """        void Choose(int elem, int level)
        {
            if (!Open(elem))
            {
                var e = Elems[Mathf.Clamp(elem, 0, Elems.Length - 1)];
                App.Audio.Play("error");
                App.Toasts.Show(Loc.F("Chưa gặp tướng hệ {0}: đánh ải đảo {0} hoặc mở khoá tướng hệ này", Elements.Name(e)),
                    App.Art ? App.Art.Icon("lock") : null);
                return;
            }
            if (elem == elemPick && level == levelPick) return;"""),
])
print("ok")

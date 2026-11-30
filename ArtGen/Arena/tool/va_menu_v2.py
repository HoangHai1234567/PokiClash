# Sân đấu bản 2 (2026-11-30): menu dựng lớp mới từ lop/arena_lop.json (khán giả atlas + hàng đầu ArenaCrowd, lớp cờ trước khán giả,
# người dẫn trận + bong bóng). Vá bản nháp overlay Editor/ArenaFightMenu.cs.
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


patch("overlay/Editor/ArenaFightMenu.cs", [
    ("""//   arena_san_dong.jpg, khán giả khán đài (sau mọi thứ) và hàng đầu (trước hai đội) gắn PitCrowd, cổng sắt = khung Mask theo lòng vòm + song.""",
     """//   arena_san_dong.jpg; khán giả (bản 2: ảnh gen riêng xếp lên hàng ghế trống) = các đoạn RawImage cắt từ atlas lop/arena_kg_atlas.png sau
//   lớp cờ (arena_truoc) + hàng đầu trước hai đội, gắn ArenaCrowd (giãn từ mép dưới); cổng sắt = khung Mask theo lòng vòm + song; người
//   dẫn trận (ArenaAnnouncer: 4 tư thế lop/arena_mc_0..3 ở mép ban công trái, bong bóng lời giữa đáy bảng điểm và đỉnh cổng)."""),
    ("""        // biên độ nhún lớn nhất (đơn vị canvas) của khán giả hàng đầu / trên khán đài (PitCrowd)
        const float CrowdNear = 13, CrowdFar = 5;
""", """        // hàng đầu (bóng lớn ở đáy): phần giãn cao nhất lúc reo; người dẫn trận cao (đơn vị canvas, dáng đứng)
        const float CrowdFront = 0.06f, McStand = 300;

        // phần còn lại của arena_lop.json (đoạn khán giả, hàng đầu, người dẫn trận)
        static System.Collections.Generic.Dictionary<string, object> LopJson()
        {
            string path = ArtDir + "lop/arena_lop.json";
            return File.Exists(path) ? J.Obj(MiniJson.Parse(File.ReadAllText(path))) : null;
        }

        static float F(object o) => o is double v ? (float)v : 0;
"""),
    ("""                // khán giả trên khán đài hai bên (nhún): ngay trên nền
                var crowdPieces = new System.Collections.Generic.List<PitCrowd.Piece>();
                foreach (var kv in layers.Where(x => x.Key.StartsWith("arena_kg_xa_")).OrderBy(x => x.Key))
                    crowdPieces.Add(new PitCrowd.Piece { rt = Piece(stage, kv.Key, kv.Value).rectTransform, amp = CrowdFar });
""", """                // khán giả trên các hàng ghế (nhún): đoạn RawImage từ atlas, neo mép dưới; rồi lớp cờ / nguyệt quế / mép cột đè lên
                var lop = LopJson();
                var crowdPieces = new System.Collections.Generic.List<ArenaCrowd.Piece>();
                var atlasSp = File.Exists(ArtDir + "lop/arena_kg_atlas.png") ? Big("lop/arena_kg_atlas.png") : null;
                if (lop != null && atlasSp)
                {
                    var tex = atlasSp.texture;
                    var crowdRoot = N(stage, "khan_gia");
                    At(crowdRoot, Top, Vector2.zero, Vector2.zero, Top);
                    int ci = 0;
                    foreach (var o in J.Arr(lop, "crowd"))
                    {
                        var c = J.Obj(o);
                        var at = J.Arr(c, "atlas");
                        var bx = J.Arr(c, "box");
                        float ax = F(at[0]), ay = F(at[1]), aw = F(at[2]), ah = F(at[3]);
                        float x0 = F(bx[0]), y1 = F(bx[3]), w = F(bx[2]) - F(bx[0]), h = F(bx[3]) - F(bx[1]);
                        var raw = N(crowdRoot, "doan_" + ci++, typeof(RawImage)).GetComponent<RawImage>();
                        raw.texture = tex;
                        raw.uvRect = new Rect(ax / tex.width, 1 - (ay + ah) / tex.height, aw / tex.width, ah / tex.height);
                        raw.raycastTarget = false;
                        At(raw.rectTransform, Top, new Vector2((x0 + w / 2 - ImgW / 2) * K, -y1 * K), new Vector2(w * K, h * K), Bottom);
                        crowdPieces.Add(new ArenaCrowd.Piece { rt = raw.rectTransform, amp = (float)J.Num(c, "amp", 0.06) });
                    }
                }
                if (layers.TryGetValue("arena_truoc", out var fgBox))
                    Piece(stage, "arena_truoc", fgBox).raycastTarget = false;
"""),
    ("""                // sàn cát: chạm đổi đội; hai đội (đối thủ sau, đội mình trước)
                var sandImg = Hit(stage, "cham_san");""", """                // người dẫn trận: mép ban công trái (chân ở mc.place), 4 tư thế cùng khung; chạm vào nói mẹo
                ArenaAnnouncer announcer = null;
                RectTransform mcBody = null;
                Image mcImg = null;
                Sprite[] mcPoses = null;
                ClickCatcher mcTap = null;
                var mcj = lop != null ? J.Obj(lop, "mc") : null;
                if (mcj != null)
                {
                    var names = J.Arr(mcj, "poses");
                    mcPoses = names.Select(n => Big("lop/" + (string)n + ".png")).ToArray();
                    var size = J.Arr(mcj, "size");
                    var foot = J.Arr(mcj, "foot");
                    var place = J.Arr(mcj, "place");
                    float mw = F(size[0]), mh = F(size[1]), s = McStand / Mathf.Max(1, (float)J.Num(mcj, "stand", mh));
                    var holder = N(stage, "dan_tran");
                    At(holder, Top, new Vector2((F(place[0]) - ImgW / 2) * K, -F(place[1]) * K), Vector2.zero, Mid);
                    mcImg = Img(holder, "than", mcPoses.Length > 0 ? mcPoses[0] : null, Color.white, true);
                    mcBody = mcImg.rectTransform;
                    At(mcBody, Mid, Vector2.zero, new Vector2(mw * s, mh * s), new Vector2(F(foot[0]) / mw, 1 - F(foot[1]) / mh));
                    mcTap = mcImg.gameObject.AddComponent<ClickCatcher>();
                    announcer = holder.gameObject.AddComponent<ArenaAnnouncer>();
                }

                // sàn cát: chạm đổi đội; hai đội (đối thủ sau, đội mình trước)
                var sandImg = Hit(stage, "cham_san");"""),
    ("""                // khán giả hàng đầu (nhún): trước hai đội, sau bảng tên / VS
                foreach (var kv in layers.Where(x => x.Key.StartsWith("arena_kg_duoi_")).OrderBy(x => x.Key))
                    crowdPieces.Add(new PitCrowd.Piece { rt = Piece(stage, kv.Key, kv.Value).rectTransform, amp = CrowdNear });
                PitCrowd pitCrowd = null;
                if (crowdPieces.Count > 0)
                {
                    pitCrowd = stage.gameObject.AddComponent<PitCrowd>();
                    pitCrowd.Setup(crowdPieces.ToArray());
                }""", """                // khán giả hàng đầu (nhún, neo mép dưới): trước hai đội, sau bảng tên / VS
                foreach (var kv in layers.Where(x => x.Key.StartsWith("arena_kg_truoc_")).OrderBy(x => x.Key))
                {
                    var img = Piece(stage, kv.Key, kv.Value);
                    img.raycastTarget = false;
                    var rt = img.rectTransform;
                    var b = kv.Value;
                    At(rt, Top, new Vector2((b.center.x - ImgW / 2) * K, -b.yMax * K), new Vector2(b.width * K, b.height * K), Bottom);
                    crowdPieces.Add(new ArenaCrowd.Piece { rt = rt, amp = CrowdFront });
                }
                ArenaCrowd arenaCrowd = null;
                if (crowdPieces.Count > 0)
                {
                    arenaCrowd = stage.gameObject.AddComponent<ArenaCrowd>();
                    arenaCrowd.Setup(crowdPieces.ToArray());
                }"""),
    ("""                stakesBg.gameObject.SetActive(false);
""", """                stakesBg.gameObject.SetActive(false);

                // bong bóng lời người dẫn trận: bên phải đầu, giữa đáy bảng điểm và đỉnh cổng (không đè bảng tìm trận)
                if (announcer)
                {
                    var bub = Img(stage, "loi_dan_tran", Sketch.PanelThin, Paper, false, true);
                    At(bub.rectTransform, Top, new Vector2(-262, -(bb.yMax + 6)), new Vector2(480, 96), new Vector2(0, 1));
                    var bcg = bub.gameObject.AddComponent<CanvasGroup>();
                    bcg.blocksRaycasts = bcg.interactable = false;
                    var tail = Img(bub.transform, "duoi", Sketch.White, Paper);
                    At(tail.rectTransform, new Vector2(0, 0.5f), new Vector2(-6, -14), new Vector2(26, 26), Mid);
                    tail.rectTransform.localRotation = Quaternion.Euler(0, 0, 45);
                    tail.rectTransform.SetAsFirstSibling();
                    var line = Txt(bub.transform, "chu", 28, Theme.Ink);
                    line.textWrappingMode = TextWrappingModes.Normal;
                    line.fontSizeMin = 20;
                    HomeSceneMenu.Fill(line.rectTransform);
                    line.rectTransform.offsetMin = new Vector2(18, 8);
                    line.rectTransform.offsetMax = new Vector2(-18, -8);
                    bub.gameObject.SetActive(false);
                    announcer.Setup(mcBody, mcImg, mcPoses, bub.rectTransform, bcg, line, mcTap);
                }
"""),
    ("""                scene.SetupGate(gateBars, pitCrowd);""", """                scene.SetupGate(gateBars, arenaCrowd, announcer);"""),
])
print("ok")

# -*- coding: utf-8 -*-
# Các bước vá phần App / Game / Editor cho Đảo Đấu Trường (GD_Claude/40); va.py nạp file này. Định dạng: (file, dấu đã vá, [(neo, thay)]).
PATCHES = [
    ("App/SceneIds.cs", "ArenaFight", [
        ("        public const string CasinoSlot = \"CasinoSlot\"; // lều Hội Máy Quả (máy quả 3×3)\n",
         "        public const string CasinoSlot = \"CasinoSlot\"; // lều Hội Máy Quả (máy quả 3×3)\n"
         "        public const string Arena = \"Arena\"; // Đảo Đấu Trường (2026-11-30, GD_Claude/40_DaoDauTruong_PvP.md)\n"
         "        public const string ArenaFight = \"ArenaFight\"; // sân đấu xếp hạng / sân tập của Đảo Đấu Trường\n"),
        ("            CasinoUnderground, CasinoBlackjack, CasinoRoulette, CasinoSlot,\n",
         "            CasinoUnderground, CasinoBlackjack, CasinoRoulette, CasinoSlot, Arena, ArenaFight,\n"),
    ]),
    ("App/ShipVoyage.cs", "SceneIds.Arena", [
        ("        static readonly Vector2 UpLeft = new Vector2(-1, 1).normalized;\n",
         "        static readonly Vector2 UpLeft = new Vector2(-1, 1).normalized;\n"
         "        static readonly Vector2 UpRight = new Vector2(1, 1).normalized; // Đảo Đấu Trường (GD_Claude/40)\n"),
        ("            else if (from == SceneIds.Casino && to == SceneIds.Home) ax = Vector2.right;\n",
         "            else if (from == SceneIds.Casino && to == SceneIds.Home) ax = Vector2.right;\n"
         "            // Đảo Đấu Trường (GD_Claude/40, 2026-11-30): từ sảnh chéo lên phải, từ Nhà / đảo Casino sang phải; về thì ngược lại\n"
         "            else if (from == SceneIds.Hub && to == SceneIds.Arena) ax = UpRight;\n"
         "            else if (from == SceneIds.Arena && to == SceneIds.Hub) ax = -UpRight;\n"
         "            else if ((from == SceneIds.Home || from == SceneIds.Casino) && to == SceneIds.Arena) ax = Vector2.right;\n"
         "            else if (from == SceneIds.Arena && (to == SceneIds.Home || to == SceneIds.Casino)) ax = Vector2.left;\n"),
    ]),
    ("App/Scenes/HubScene.cs", "\"cards\", \"\"", [
        ("            (Loc.T(\"Sổ Phép\"), \"pencil\", Loc.F(\"Đạt cấp {0} để mở Sổ Phép\", 50), -0.27f, 0.155f),\n",
         "            (Loc.T(\"Sổ Phép\"), \"pencil\", Loc.F(\"Đạt cấp {0} để mở Sổ Phép\", 50), -0.27f, 0.155f),\n"
         "            // ô thứ 5 (người dùng 2026-11-30): Sổ thẻ dời từ hàng nút đáy sang cột công trình (ô đó thành Đảo Đấu Trường, GD_Claude/40);\n"
         "            // hình Icons/san_so_the, thẻ the_Sổ thẻ thêm vào App.prefab bằng menu \"PokiClash/Prefab/Đảo Đấu Trường/Sảnh: nút Đấu trường, Sổ thẻ\"\n"
         "            (Loc.T(\"Sổ thẻ\"), \"cards\", \"\", 0f, 0.275f),\n"),
    ]),
    ("App/LobbyDock.cs", "GoArena", [
        ("// - hàng nút đáy kệ gỗ (hang_nut, dựng bằng HubDockMenu): Cửa hàng, Tướng, Máy Bi, Sổ thẻ, Nhà.",
         "// - hàng nút đáy kệ gỗ (hang_nut, dựng bằng HubDockMenu): Cửa hàng, Tướng, Máy Bi, Đấu trường (trước 2026-11-30 là Sổ thẻ), Nhà."),
        ("        bool homeSwapped, centerSwapped;\n",
         "        bool homeSwapped, centerSwapped;\n"
         "        // ô thứ 4 (trước là Sổ thẻ): nút Đảo Đấu Trường (GD_Claude/40), ở đảo đó là \"Đảo chính\"\n"
         "        Image arenaIcon;\n"
         "        TextMeshProUGUI arenaLabel;\n"),
        ("            Apply();\n        }\n\n        void OnDestroy()",
         "            if (bottom.Length > 3 && bottom[3].button)\n"
         "            {\n"
         "                arenaIcon = FindImage(bottom[3].button.transform, \"icon\");\n"
         "                arenaLabel = bottom[3].button.Label;\n"
         "            }\n"
         "            Apply();\n        }\n\n        void OnDestroy()"),
        ("                    book = item.icon == \"pencil\";\n",
         "                    book = item.icon == \"pencil\", cards = item.icon == \"cards\";\n"),
        ("                    book ? Tutorial.HubPart.SoPhep : Tutorial.HubPart.Trees;\n",
         "                    book ? Tutorial.HubPart.SoPhep : cards ? Tutorial.HubPart.Cards : Tutorial.HubPart.Trees;\n"
         "                if (cards) open = true; // Sổ thẻ (dời từ hàng nút đáy 2026-11-30) luôn mở, hiện theo hướng dẫn như cũ\n"),
        ("                if (book) Guide.Mark(\"hub.sophep\", buildings[i]);\n",
         "                if (book) Guide.Mark(\"hub.sophep\", buildings[i]);\n"
         "                if (cards) Guide.Mark(\"hub.cards\", buildings[i]); // hướng dẫn C18 khoanh ô Sổ thẻ ở cột\n"),
        ("                    if ((temple || cave || farm) && open)\n",
         "                    if (cards)\n"
         "                    {\n"
         "                        App.Audio.Play(\"click\");\n"
         "                        App.Router.Go(SceneIds.Cards);\n"
         "                        return;\n"
         "                    }\n"
         "                    if ((temple || cave || farm) && open)\n"),
        ("            bool atHome = cur == SceneIds.Home, atCasino = cur == SceneIds.Casino;\n",
         "            bool atHome = cur == SceneIds.Home, atCasino = cur == SceneIds.Casino, atArena = cur == SceneIds.Arena;\n"),
        ("            MainButton(3, () => App.Router.Go(SceneIds.Cards), 0, \"hub.cards\", Tutorial.Shows(s, d, Tutorial.HubPart.Cards, now));\n",
         "            // ô thứ 4 (người dùng 2026-11-30): Đảo Đấu Trường thay Sổ thẻ (Sổ thẻ dời sang cột công trình); ở đảo đó là \"Đảo chính\";\n"
         "            // chấm \"!\" khi có quà mùa trước chờ nhận. Hiện từ khi xong chuỗi hướng dẫn, chưa tới cấp mở thì chạm báo điều kiện\n"
         "            SwapArena(atArena);\n"
         "            if (atArena)\n"
         "            {\n"
         "                MainButton(3, GoIsland, 0, null, true);\n"
         "                IslandButton = bottom.Length > 3 ? bottom[3].button : null;\n"
         "            }\n"
         "            else MainButton(3, GoArena, Arena.Open(s, d) && s.arena != null && Arena.SeasonPending(s, d, now) ? 1 : 0, \"hub.arena\",\n"
         "                Tutorial.Shows(s, d, Tutorial.HubPart.Next, now), \"!\");\n"),
        ("        void SwapHome(bool island)\n",
         "        // Đảo Đấu Trường (GD_Claude/40); chưa mở thì báo điều kiện\n"
         "        static void GoArena()\n"
         "        {\n"
         "            if (Arena.Open(App.Save.Data, App.Data))\n"
         "            {\n"
         "                App.Router.Go(SceneIds.Arena);\n"
         "                return;\n"
         "            }\n"
         "            App.Audio.Play(\"error\");\n"
         "            App.Toasts.Show(Arena.Need(App.Data), Icon(\"lock\"));\n"
         "        }\n\n"
         "        // ô thứ 4: ở Đảo Đấu Trường là \"Đảo chính\", nơi khác là nút Đấu trường (đặt cả lúc chạy: prefab chưa vá vẫn đúng hình, chữ)\n"
         "        void SwapArena(bool island)\n"
         "        {\n"
         "            if (arenaIcon) Theme.SetSprite(arenaIcon, Icon(island ? \"map\" : \"arena\"));\n"
         "            if (arenaLabel) arenaLabel.text = island ? Loc.T(\"Đảo chính\") : Loc.T(\"Đấu trường\");\n"
         "        }\n\n"
         "        void SwapHome(bool island)\n"),
    ]),
    ("App/RewardFly.cs", "b.name.Contains(\"Sổ thẻ\")", [
        ("                case To.Cards: return Btn(3);\n",
         "                case To.Cards:\n"
         "                    // Sổ thẻ dời từ ô thứ 4 hàng đáy sang cột công trình (2026-11-30, ô đó thành Đảo Đấu Trường)\n"
         "                    if (lobby && dock.Buildings != null)\n"
         "                        foreach (var b in dock.Buildings)\n"
         "                            if (b && b.gameObject.activeInHierarchy && b.name.Contains(\"Sổ thẻ\"))\n"
         "                                return (RectTransform)b.transform;\n"
         "                    return Btn(1);\n"),
    ]),
    ("Game/Battle/BattleController.cs", "ArenaRef arena", [
        ("        public UgRef ug; // trận Đấu trường ngầm của đảo Casino (GD_Claude/29_DaoCasino.md mục 6.5)\n",
         "        public UgRef ug; // trận Đấu trường ngầm của đảo Casino (GD_Claude/29_DaoCasino.md mục 6.5)\n"
         "        public ArenaRef arena; // trận Đảo Đấu Trường, xếp hạng hoặc sân tập (Core/Arena, GD_Claude/40_DaoDauTruong_PvP.md)\n"),
        ("        UgRef ug;\n", "        UgRef ug;\n        ArenaRef arena;\n"),
        ("            if (ug != null && ugEntry == null) ug = null; // dữ liệu đổi: đánh như ải thường\n",
         "            if (ug != null && ugEntry == null) ug = null; // dữ liệu đổi: đánh như ải thường\n"
         "            arena = args.arena?.foe != null && args.arena.foe.team.Count > 0 ? args.arena : null;\n"),
        ("            stage = ug != null ? Underground.Stage(d, ugEntry, ug.tier)\n",
         "            stage = arena != null ? Arena.Stage(d, arena.foe)\n"
         "                : ug != null ? Underground.Stage(d, ugEntry, ug.tier)\n"),
        ("            var foe = ug != null ? Underground.Enemy(d, ugEntry) : Teams.Enemy(stage, d);\n",
         "            var foe = arena != null ? Arena.Enemy(d, arena.foe) : ug != null ? Underground.Enemy(d, ugEntry) : Teams.Enemy(stage, d);\n"),
        ("            if (badge == null && cave == null && ug == null) b.script = Tutorial.BattleFor(save, d, stage);\n",
         "            if (badge == null && cave == null && ug == null && arena == null) b.script = Tutorial.BattleFor(save, d, stage);\n"),
        ("            view.Init(b, zone, badge == null && cave == null && ug == null ? stage : null);\n",
         "            view.Init(b, zone, badge == null && cave == null && ug == null && arena == null ? stage : null);\n"),
        ("            if (ug != null) return Mathf.Clamp01(0.35f + 0.13f * ug.tier);\n",
         "            if (arena != null) return Mathf.Clamp01(0.4f + 0.12f * arena.slot);\n"
         "            if (ug != null) return Mathf.Clamp01(0.35f + 0.13f * ug.tier);\n"),
        ("                else if (ug != null) App.Router.Go(SceneIds.CasinoUnderground);\n",
         "                else if (ug != null) App.Router.Go(SceneIds.CasinoUnderground);\n"
         "                else if (arena != null) ArenaResult.Forfeit(arena); // bỏ trận xếp hạng tính thua, về sân đấu\n"),
        ("            if (ug != null)\n            {\n                yield return UndergroundResult.Run(b, ug, stage, team, resultPrefab);\n",
         "            if (arena != null)\n            {\n                yield return ArenaResult.Run(b, arena, stage, team, resultPrefab);\n                yield break;\n            }\n"
         "            if (ug != null)\n            {\n                yield return UndergroundResult.Run(b, ug, stage, team, resultPrefab);\n"),
    ]),
    ("Core/Tutorial.cs", "h_arena", [
        ("            if (u == null && Progress.BadgesOpen(s))\n",
         "            if (u == null && Arena.Open(s, d))\n"
         "                u = U(\"h_arena\", Loc.T(\"Đảo Đấu Trường đã mở!\"),\n"
         "                    Loc.T(\"Đấu xếp hạng với các nhà thám hiểm khác, leo bậc mỗi tuần, đổi xu lấy đá tiến hóa và mảnh tướng. Chạm nút Đấu trường ở hàng dưới.\"), \"arena\");\n"
         "            if (u == null && Progress.BadgesOpen(s))\n"),
    ]),
    ("Editor/HubDockMenu.cs", "\"Đấu trường\"", [
        ("        static readonly string[] Names = { \"Cửa hàng\", \"Tướng\", \"Máy Bi\", \"Sổ thẻ\", \"Nhà\" };\n",
         "        static readonly string[] Names = { \"Cửa hàng\", \"Tướng\", \"Máy Bi\", \"Đấu trường\", \"Nhà\" }; // ô 4: Đảo Đấu Trường thay Sổ thẻ (2026-11-30)\n"),
        ("        static readonly string[] IconNames = { \"shop\", \"team\", null, \"cards\", \"house\" };",
         "        static readonly string[] IconNames = { \"shop\", \"team\", null, \"arena\", \"house\" };"),
    ]),
    ("Editor/HubTileMenu.cs", "san_so_the", [
        ("(\"pencil\", \"san_so_phep\", ShopHue.Mint.fill),\n",
         "(\"pencil\", \"san_so_phep\", ShopHue.Mint.fill),\n"
         "            (\"cards\", \"san_so_the\", ShopHue.Gold.fill), // Sổ thẻ dời từ hàng nút đáy (2026-11-30, GD_Claude/40)\n"),
    ]),
]

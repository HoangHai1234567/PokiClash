// Bộ NHAM THẦN (2026-11-13, golem lõi lửa, suất nham_than đảo Hỏa; rig ArtGen/Spine/golem_lua_rig.py).
// Người dùng: đánh thường "lao đến dùng tay vả từ trên xuống vào đầu đối thủ"; chiêu cuối "nhảy lên co người thành hình tròn, gai lửa dài
// hơn, xoay thật nhanh rồi lao vào đối thủ; bay vào nảy ra dùng code"; "làm vfx riêng đi" (phần hình là đề xuất của Claude).
// Đi đường "n_" (StageView.PreFx / AtkFx → PlayNuoc: phát từ đầu clip, biết `lead` = giờ tới lúc chạm) vì hiệu ứng phải chạy TRƯỚC lúc chạm
// (vệt lửa theo quả cầu đang lăn tới). Màu theo Themes["nham_than"] (bảng "hoa", mảnh văng đá tro).
// - n_nham_phun / n_nham_phun1 (chiêu mana, 2026-12-01; trước là mã chung "phun" của HatLua.Breath): xem NNhamPhun.
// - n_cau_lan (chiêu cuối): bụi đá lúc bật nhảy và lúc quả cầu rơi lại đất; VỆT LỬA tuột lại sau quả cầu suốt quãng lăn tới (quỹ đạo chép
//   AolaSticker.Jump nhánh Rams); chạm: chớp nổ lớn + lưỡi lửa toé theo hướng tông + đá tro vỡ văng + vòng lửa dưới chân; quả cầu bật về kéo
//   theo than hồng, khói mỏng; bung người đáp đất: vòng bụi + bụi đá hai bên + bụi trượt.
// - n_nham_va (đòn thường, tướng lao tới): bụi lúc bật khỏi chỗ; bàn tay nện xuống đầu đối thủ: chớp toé nhỏ, tia lửa và dăm đá văng hai
//   bên, bụi dưới chân đối thủ bị ép ra. Nhỏ hơn chiêu mana.
// Người dùng thử ở màn thử chiêu 2026-12-01: "mana nên làm PHUN LỬA ẤN TƯỢNG hơn, chiêu cuối phải NHIỀU LỬA hơn, NHIỆT hơn nữa, XOAY NHANH hơn":
// - mana: mã riêng n_nham_phun (tướng khác dùng "phun" không đổi): tụ cầu lửa trong họng → luồng phun vẽ sẵn hai lớp + lưỡi lửa hạt bọc ngoài
//   + vòng sóng nhiệt chạy dọc luồng + nét sóng nhiệt bốc lên + tàn lửa + khói than; chỗ trúng toé lửa liên tục, lửa cháy trên đất, nổ kết.
// - chiêu cuối: cú xoay là clip của rig (6 vòng trong 32/30 s của skill_land) → sân TUA đoạn clip quả cầu xoay (bay vào, đứng, bật về) nhanh
//   NhamXoayK lần (TuaNham, gọi từ HatLua.TuaClip; StageView.Update áp), cả cú lăn tới / bật về của code (AolaSticker.Jump theo giờ clip) nhanh
//   theo; giờ hiệu ứng đổi từ giờ clip qua NhamGio. Thêm bánh xe lửa quay quanh quả cầu (cung lửa + lưỡi lửa văng tiếp tuyến), vệt "duoi_lua"
//   dày, lửa cháy trên đường lăn, chạm: nổ to hơn + chớp màn + khựng + bốn cụm lửa cháy quanh chân đối thủ + lửa bám thân + sóng nhiệt; đáp
//   đất: lửa phụt từ các lỗ.
using System;
using UnityEngine;

namespace PokiClash
{
    public sealed partial class HatLua
    {
        static readonly Color TroC = C(204, 196, 186), TroC2 = C(174, 165, 154);   // bụi đá tro
        static readonly Color DaTroC = C(178, 167, 154), DaTroC2 = C(146, 134, 120); // dăm đá tro (màu thân golem)
        static readonly Color NhamNhietC = C(255, 178, 92);                          // nét sóng nhiệt (cam nhạt, không viền; kem nhạt chìm vào nền cát)

        // quả cầu rời chỗ ở khung trúng của clip skill (hết clip − 1/30 s), chạm đối thủ ở 0,50 s của clip skill_land (golem_lua_rig.py L_HIT)
        public const float CauLanBay = 0.5f + 1f / 30;

        // XOAY NHANH HƠN (2026-12-01): sân chạy đoạn clip quả cầu xoay nhanh NhamXoayK lần (đổi số ở đây; 1 = như rig). Đoạn tua: từ lúc quả cầu rời
        // chỗ (khung trúng clip skill) tới hết quãng xoay SP của skill_land (bay vào 0,5 + đứng 0,16 + bật về 0,42 ≈ 32/30 s, đúng 6 vòng)
        public const float NhamXoayK = 1.5f;
        const float NhamXoaySP = 32f / 30, NhamLandHit = 0.5f;
        // giây tiết kiệm được trước lúc chạm: sân đặt holdUntil = Clock + lead + HoldNuoc, nên HoldNuoc("n_cau_lan") = −NhamTuaBu cho clip khỏi bị
        // ghìm ở khung chạm (lead là giờ clip, tới sớm hơn trên đồng hồ sân)
        public const float NhamTuaBu = CauLanBay * (1 - 1 / NhamXoayK);

        // đoạn clip tua của chiêu Nham Thần (HatLua.TuaClip gọi): false nếu không phải chiêu này
        public static bool TuaNham(string kind, float lead, out float tu, out float den, out float k)
        {
            if (kind == "n_cau_lan")
            {
                tu = lead - CauLanBay;
                den = lead - NhamLandHit + NhamXoaySP;
                k = NhamXoayK;
                return true;
            }
            tu = den = 0;
            k = 1;
            return false;
        }

        // giờ clip c → giây kể từ lúc gọi, khi đoạn clip [tu, den) chạy nhanh k lần
        static float NhamGio(float c, float tu, float den, float k) =>
            c <= tu ? c : c <= den ? tu + (c - tu) / k : tu + (den - tu) / k + (c - den);

        P BuiTro(Vector2 pos, Vector2 vel, float life = 0, float r0 = 4, float r1 = 11, int group = Front)
        {
            var p = Bui(pos, vel, life, r0, r1, group);
            p.col = (p.seed & 4) != 0 ? TroC2 : TroC;
            return p;
        }

        // dăm đá tro: xoay, rơi có trọng lực (máy chưa có ảnh dăm thì dùng mảnh văng của chủ đề)
        void DaTro(Vector2 pos, Vector2 vel, float life, float r, int group = Front)
        {
            if (!HasGai)
            {
                Extra(pos, 1, vel.magnitude, group);
                return;
            }
            var q = Shard(pos, vel, life, r, 860, 1.4f, group);
            q.col = (q.seed & 4) != 0 ? DaTroC2 : DaTroC;
        }

        // vòng bụi + bụi đá toé hai bên ở chân (bật nhảy, rơi xuống, đáp đất); sc: cỡ
        void BuiDap(Vector2 feet, float H, float sc, int n)
        {
            HoaCung(feet + new Vector2(0, 2), 0.08f * H * sc, 0.62f * H * sc, 0.42f, TroC2); // vòng cung bụi dẹt (không viền mực)
            for (int i = 0; i < n; i++)
            {
                float sd = (i & 1) == 0 ? -1 : 1;
                BuiTro(feet + new Vector2(sd * U(0.05f, 0.3f) * H * sc, U(-5, 2)), new Vector2(sd * U(130, 300) * sc, -U(10, 80)), U(0.4f, 0.7f), 4,
                    U(9, 15) * Mathf.Sqrt(sc), (i & 2) == 0 ? Back : Front);
            }
        }

        // ---------- khối dùng chung của bộ Nham Thần (2026-12-01) ----------

        // NÉT SÓNG NHIỆT: nét chì lượn (ảnh kr_songchi dựng đứng, không viền mực) màu cam kem nhạt bốc lên, CHAO NGANG như không khí nóng rung (bề
        // ngang co giãn theo sin, đổi chiều cong mỗi nửa nhịp), nở cao dần, hiện dần rồi mờ. h: cao nét; vel: bốc lên
        P NhamSong(Vector2 at, float h, float life, Vector2 vel, int group = Front, float alpha = 0.6f)
        {
            var p = new P { pos = at, vel = vel, life = life, group = group, sz = h, seed = rng.Next(4), ph = U(0, 6.28f), drag = 0.9f, ang = U(-14, 14) };
            p.draw = (q, k, buf) =>
            {
                float a = alpha * Mathf.Min(1, k / 0.25f) * (1 - SmoothStep(0.55f, 1, k));
                float w = Mathf.Sin(q.age * 13 + q.ph);
                Put(buf, q.group, 43, S("kr_songchi_" + (q.seed & 3)), NhamNhietC, q.pos, q.sz * (0.8f + 0.35f * k), 0.45f + 0.55f * Mathf.Abs(w),
                    q.ang + 8 * w, a, 0, w < 0);
            };
            return Add(p);
        }

        // VÒNG SÓNG NHIỆT: vòng mảnh không viền mực nở ra rồi tan; squash < 1 là elip, ang: góc trục dài (độ, như Put); tam(T) cho vòng chạy theo
        P NhamVong(Func<float, Vector2> tam, float R0, float R1, float life, Color col, float squash = 1, float ang = 0, int group = Front, float alpha = 0.7f)
        {
            var p = new P { pos = tam(T), life = life, group = group, col = col, R0 = R0, R1 = R1, hgt = squash, ph = ang };
            p.upd = (q, dt, s) =>
            {
                q.pos = tam(s.T);
                q.vel = Vector2.zero;
            };
            p.draw = (q, k, buf) =>
            {
                float R = Mathf.Lerp(q.R0, q.R1, EaseOut(k));
                float a = alpha * Mathf.Min(1, k / 0.15f) * (1 - SmoothStep(0.45f, 1, k));
                Put(buf, q.group, 35, S("ring"), q.col, q.pos, 2 * R, q.hgt, q.ph, a);
            };
            return Add(p);
        }

        // KHÓI THAN: cụm khói vẽ sẵn "khoi" nhuộm xám nâu sẫm (KhoiSam, không đen: "phải là khói chứ không phải tô đen"), phồng, bốc lên, tan
        P NhamKhoi(Vector2 pos, float R, Vector2 vel, float life, int group = Back)
        {
            if (!HasFb("khoi")) return HoaKhoi(pos, R, group, vel, life, false, 0.4f);
            var kd = Fbs["khoi"];
            float h = 2.3f * R;
            var f = Fb("khoi", pos + new Vector2(0, (kd.cy + 0.04f) * h), h, group, 12, (kd.n - 2f) / (kd.fps * Mathf.Max(0.2f, life)), U(-10, 10),
                U(0, 1) < 0.5f, KhoiSam, 0.95f, -1, 2);
            if (f != null)
            {
                f.vel = vel;
                f.drag = 1.1f;
                f.acc = new Vector2(0, -22);
            }
            return f;
        }

        // CỤM LỬA CHÁY TRÊN ĐẤT: "lua_lap" vọt lên rồi lụi (chưa nhập khung thì lưỡi lửa hạt bốc lên)
        void NhamLuaDat(Vector2 chan, float h, float life, int group)
        {
            if (HoaFbLua(chan, h, life, group, 22, 0.08f, 0.5f) != null) return;
            for (int i = 0; i < 2; i++)
                HoaLuoi(Flame(chan + new Vector2(U(-6, 6), -4), new Vector2(U(-20, 20), -U(90, 160)), U(0.3f, 0.45f), 0.12f * h, 0.24f * h, "tron", Th.pal, group,
                    2, -200, 1.6f, 0, 0), 1, 0.6f, 0.15f);
        }

        // BÁNH XE LỬA quanh quả cầu đang xoay (chiêu cuối): ba cung lửa (ảnh arc, không viền) quay theo chiều lăn quanh tâm tam(T), hai cung trước
        // tướng một cung sau; lưỡi lửa sinh trên vành văng theo TIẾP TUYẾN chiều quay (đọc là quay rất nhanh dù khung hình thưa). chieu: +1 quay
        // thuận kim đồng hồ trên màn hình (lăn sang phải), −1 ngược lại. t0, t1: giây từ lúc gọi
        void NhamBanhXe(Func<float, Vector2> tam, float R, float t0, float t1, float chieu, float manh = 1)
        {
            if (t1 - t0 < 0.05f) return;
            var pc = Pal[Th.pal];
            At(t0, () =>
            {
                string[] cung = { "arc_0", "arc_5", "arcs_9" }; // cung ngoài đỏ dùng bản đặc (nét dày hơn)
                float[] rk = { 1.02f, 0.84f, 1.14f };
                int[] nhom = { Front, Back, Front };
                Color[] mau = { pc[1], pc[2], pc[0] };
                float life = t1 - t0;
                for (int j = 0; j < 3; j++)
                {
                    int jj = j;
                    float a0 = U(0, 360), w = U(1400, 1700) * (jj == 1 ? 0.85f : 1); // độ / giây: ~4 vòng / giây, 60 khung / giây vẫn mượt
                    var p = new P { pos = tam(T), life = life, group = nhom[jj] };
                    p.upd = (q, dt, s) =>
                    {
                        q.pos = tam(s.T);
                        q.vel = Vector2.zero;
                    };
                    p.draw = (q, k, buf) =>
                    {
                        float a = 0.85f * Mathf.Min(1, q.age / 0.06f) * Mathf.Clamp01((q.life - q.age) / 0.1f);
                        // quay thuận kim đồng hồ trên màn hình = góc UI giảm
                        Put(buf, q.group, 33 + jj * 0.2f, S(cung[jj]), mau[jj], q.pos, 2.27f * R * rk[jj] * manh, 1, a0 - chieu * w * q.age, a);
                    };
                    Add(p);
                }
            });
            Every(t0, t1, 44 * manh, x =>
            {
                var c = tam(T);
                float th = U(0, 6.283f);
                var o = new Vector2(Mathf.Cos(th), Mathf.Sin(th));
                var tt = new Vector2(-o.y, o.x) * chieu; // tiếp tuyến chiều quay (y sân đi xuống)
                var q = Flame(c + o * R * U(0.75f, 0.95f) * manh, tt * U(240, 380) + o * U(30, 90) + new Vector2(0, -U(10, 50)), U(0.15f, 0.23f), 6 * manh,
                    U(12, 17) * manh, "tron", Th.pal, U(0, 1) < 0.6f ? Front : Back, 3.5f, -120, 1.6f, 0, 0);
                HoaLuoi(q, 1, 0.12f, 0);
            });
        }

        // PHUN LỬA của Nham Thần (chiêu mana; mã riêng thay "phun" dùng chung, người dùng 2026-12-01: "PHUN LỬA ẤN TƯỢNG hơn"). lead: giây từ đầu clip
        // cast tới sự kiện `phun` (0,50; rig tự giữ dáng phun tới `het_phun` 1,50 rồi khép hàm tới 1,75). manh: 1 Nham Thần, 0,75 Nham Con.
        // - tụ (0,1 → lead): cầu lửa nhỏ lớn dần trong họng (HoaTuCau: vệt xoắn hút vào, hai vòng co, chớp lúc nhả), nét sóng nhiệt bốc từ thân, rung người.
        // - phun (lead → lead + 1,0): luồng vẽ sẵn "phun" HAI LỚP (lớp sau lệch góc, lệch nhịp cho mép dày, xù), đoạn vươn chạy nhanh (mép đầu chạm thân
        //   đối thủ sau ~0,18 s) rồi đoạn giữ chậm lại cho đủ một giây, đứt khỏi miệng đúng lúc hàm khép; lưỡi lửa hạt (lớp dưới luồng vẽ sẵn: viền mực
        //   ngoài cả khối) bắn dọc luồng, dừng ở mặt trước thân đối thủ rồi dạt quanh thân; vòng sóng nhiệt chạy từ miệng dọc luồng; nét sóng nhiệt bốc
        //   trên luồng; tàn lửa theo cụm; khói than từ mép trên nửa sau luồng.
        // - chỗ trúng: chớp + khựng nhẹ lúc chạm, lửa trúng đích "trung_lua" toé liên tục, đối thủ giật theo nhịp, vết cháy + lửa cháy trên đất quanh chân.
        // - hết: nổ kết, khói than, tro. Trả giây tới lúc mép luồng chạm đối thủ.
        public float NNhamPhun(Vector2 casterFeet, float casterH, Vector2 mouth, Vector2 foeFeet, Vector2 foeBody, float tH, float lead, float manh = 1)
        {
            float L = Mathf.Max(0.3f, lead);
            string pal = Th.pal;
            var pc = Pal[pal];
            var dd = foeBody - mouth;
            float dist = Mathf.Max(60, dd.magnitude);
            var u = dd.sqrMagnitude > 1 ? dd / dd.magnitude : new Vector2(Mathf.Sign(foeFeet.x - casterFeet.x), 0);
            var nrm = new Vector2(-u.y, u.x);
            var up = nrm.y < 0 ? nrm : -nrm;
            float dir = foeFeet.x >= casterFeet.x ? 1 : -1;
            float Hit = Mathf.Max(34, 0.26f * tH);
            var cham = mouth + u * (dist - Hit);
            const float Giu = 1.0f;                                    // giây phun (rig: phun 0,50 → het_phun 1,50)
            float tPhun = L - 0.02f, tEnd = tPhun + Giu;

            // ---- TỤ trong họng
            float rTu = 0.085f * casterH * (0.8f + 0.2f * manh);
            HoaTuCau(t => mouth, rTu, 0.1f, L, true, 0.9f * manh, null, dir);
            Every(0.05f, L, 7 * manh, x =>
                NhamSong(casterFeet + new Vector2(U(-0.35f, 0.35f) * casterH, -U(0.45f, 1.0f) * casterH), U(0.22f, 0.3f) * casterH, U(0.5f, 0.7f),
                    new Vector2(U(-10, 10), -U(50, 90)), Back));
            At(Mathf.Max(0.02f, L - 0.24f), () => Shake?.Invoke(0.08f));
            At(Mathf.Max(0.02f, L - 0.11f), () => Shake?.Invoke(0.12f));

            // ---- LUỒNG VẼ SẴN hai lớp
            float tHit = tPhun + 0.18f;
            var art = FbArt("phun");
            if (art != null)
            {
                var d = Fbs["phun"];
                float Lr = Mathf.Max(60, dist - 0.35f * Hit);               // mép đầu lúc dài nhất
                float hNat = Lr / (0.932f * d.aspect);
                float hT = Mathf.Min(1.6f * hNat, 1.1f * tH) * (0.82f + 0.18f * manh), sx = hNat / hT;
                // khung gốc: vươn 0 → 0,75 s (khung 18), giữ, đứt khỏi miệng 1,27 s (khung 30,5), vỡ mảnh tới hết (47 khung). Bỏ 3 khung đầu (đốm nhỏ),
                // khung 3 → 18 trong 0,24 s; 18 → 30,5 trong phần còn lại của Giu; sau đó vỡ mảnh 26 khung / giây
                const float F0 = 3, FV = 18, FT = 30.5f, TV = 0.24f;
                float Khung(float a) => a < TV ? F0 + (FV - F0) * (a / TV) : a < Giu ? FV + (FT - FV) * ((a - TV) / (Giu - TV)) : FT + (a - Giu) * 26;
                float life = Giu + (d.n - FT) / 26f;
                FbHuong(u, out float ang, out bool flip);
                // lớp sau ngả lên trên màn 5°: khung không lật (luồng sang phải) quay ngược kim (góc UI +), khung lật (luồng sang trái) quay thuận kim
                const float lech = 5;
                At(tPhun, () =>
                {
                    var p = new P { pos = mouth, group = Front, life = life };
                    p.draw = (q, k, buf) => DrawFb(buf, art, d, Khung(q.age), mouth, hT, Front, 36, ang, flip, Color.white, 1, sx);
                    Add(p);
                    var p2 = new P { pos = mouth, group = Front, life = life };
                    p2.draw = (q, k, buf) => DrawFb(buf, art, d, Mathf.Max(F0, Khung(q.age) - 2.5f), mouth + up * (0.06f * hT), 0.84f * hT, Front, 35.5f,
                        ang + (flip ? -lech : lech), flip, Color.white, 0.92f, 0.95f * sx);
                    Add(p2);
                });
            }
            else At(tPhun, () => Breath(mouth, foeBody, tH, false)); // chưa nhập khung: luồng hạt cũ

            // ---- LƯỠI LỬA HẠT bọc ngoài luồng (lớp 20–24, dưới luồng vẽ sẵn 35–36: chỉ lộ ở mép, cả khối một viền mực)
            Every(tPhun, tEnd, x => 46 * manh * (x < 0.1f ? 1.5f : 1f) * Mathf.Min(1, (1 - x) * Giu / 0.14f), x =>
            {
                float a = U(-1, 1) * 11 * Mathf.Deg2Rad;
                var dv = u * Mathf.Cos(a) + nrm * Mathf.Sin(a);
                var p = Flame(mouth + dv * U(0, 8), dv * U(1250, 1450), U(0.36f, 0.46f), U(12, 15) * manh, U(26, 34) * manh, "krl", pal, Front, 1.8f, -300, 1.7f,
                    0, 0);
                p.upd = (q, dt, s) =>
                {
                    float k = q.age / q.life;
                    q.vel += nrm * Mathf.Sin(q.age * 17 + q.spin) * 240 * k * dt;
                    if (!q.hit && Vector2.Dot(q.pos - mouth, u) > dist - Hit)
                    {
                        // chạm mặt trước thân: cắt tốc dọc, dạt ngang quanh viền thân, đời ngắn lại, không nở thêm
                        q.hit = true;
                        float vu = Vector2.Dot(q.vel, u);
                        float side = Vector2.Dot(q.pos - mouth, nrm) >= 0 ? 1 : -1;
                        q.vel += -u * vu * 0.92f + nrm * side * Mathf.Abs(vu) * U(q.rng, 0.2f, 0.38f);
                        float rNow = q.r0 + (q.r1 - q.r0) * Mathf.Pow(EaseOut(k / 0.75f), 0.8f);
                        q.life = Mathf.Min(q.life, q.age + U(q.rng, 0.1f, 0.16f));
                        q.r1 = Mathf.Min(q.r1, rNow * 1.05f);
                        q.r0 = Mathf.Min(q.r0, q.r1);
                        q.acc = Vector2.zero;
                        q.group = q.rng.NextDouble() < 0.55 ? Back : Front;
                    }
                };
            });

            // ---- SÓNG NHIỆT: vòng elip chạy dọc luồng từ miệng (trục dài vuông góc luồng), nét chì lượn bốc trên luồng
            float angU = VelAng(u);
            for (int i = 0; i < 4; i++)
            {
                float t0 = tPhun + 0.05f + i * 0.22f;
                At(t0, () =>
                {
                    float sinh = T;
                    NhamVong(t => mouth + u * (dist * 0.62f * EaseOut(Mathf.Clamp01((t - sinh) / 0.36f))), 0.22f * tH * manh, 0.55f * tH * manh, 0.36f,
                        pc[3], 0.42f, angU, Front, 0.75f);
                });
            }
            Every(tPhun + 0.12f, tEnd + 0.15f, 8 * manh, x =>
                NhamSong(mouth + u * dist * U(0.15f, 0.9f) + up * U(0.28f, 0.5f) * tH, U(0.24f, 0.34f) * tH, U(0.55f, 0.8f),
                    new Vector2(U(-15, 15), -U(60, 100))));

            // ---- TÀN LỬA theo cụm, KHÓI THAN mép trên nửa sau luồng
            Every(tPhun + 0.08f, tEnd, 12 * manh, x =>
            {
                float f = U(0.2f, 0.85f), sd = U(0, 1) < 0.7f ? 1 : -1;
                HoaTan(mouth + u * dist * f + up * sd * U(0.12f, 0.3f) * tH, u * U(60, 160) + up * sd * U(60, 140) + new Vector2(0, -U(30, 80)), U(0.6f, 0.9f), 3,
                    sd > 0 ? Front : Back);
            });
            Every(tPhun + 0.25f, tEnd + 0.1f, 4.5f * manh, x =>
            {
                float f = U(0.45f, 0.9f);
                NhamKhoi(mouth + u * dist * f + up * U(0.25f, 0.4f) * tH, U(0.11f, 0.15f) * tH * (0.8f + 0.2f * manh),
                    new Vector2(U(-20, 20), -U(50, 80)) + u * 18, U(0.9f, 1.2f));
            });
            Every(tPhun + 0.15f, tEnd, 7, x =>
            {
                float f = U(0.25f, 0.8f), sd = U(0, 1) < 0.5f ? -1 : 1;
                Spark(mouth + u * dist * f + nrm * sd * U(0.15f, 0.35f) * tH, u * U(0.5f, 1) + nrm * sd * U(0.4f, 0.9f) + new Vector2(0, -0.3f), U(260, 420), 0, 7);
            });

            // ---- CHỖ TRÚNG
            At(tHit, () =>
            {
                Shake?.Invoke(0.35f * manh + 0.05f);
                Khung?.Invoke(0.045f);
                HoaChop(cham, 0.42f * tH * (0.8f + 0.2f * manh), 0.09f);
                for (int i = 0; i < 5; i++)
                {
                    float a = Mathf.Atan2(-u.y, -u.x) + U(-1.4f, 1.4f);
                    Spark(foeBody + U2(-10, 10), new Vector2(Mathf.Cos(a), Mathf.Sin(a) - 0.5f), U(260, 480), 0, 7);
                }
                Extra(foeBody, 3, 300);
            });
            // lửa trúng đích toé liên tục ở mặt trước thân (lật theo hướng luồng), so le trên dưới
            Every(tHit + 0.02f, tEnd, 6, x =>
                HoaFbTrung(cham + nrm * U(-0.16f, 0.16f) * tH, U(0.5f, 0.66f) * tH * (0.8f + 0.2f * manh), u, Front, U(1.15f, 1.35f)));
            Every(tHit, tEnd, 6, x => HoaTrung?.Invoke(foeBody, 0.3f));
            Every(tHit + 0.1f, tEnd, 4, x => Shake?.Invoke(0.1f * manh));
            // đất dưới chân đối thủ: vết cháy, lửa bén cháy hai bên chân
            At(tHit + 0.15f, () => HoaVetChay(foeFeet + new Vector2(0, 2), 0.75f * tH * manh, Giu + 0.9f));
            Every(tHit + 0.1f, tEnd, 3.2f * manh, x =>
            {
                float sd = U(0, 1) < 0.5f ? -1 : 1, ox = U(0.28f, 0.6f);
                NhamLuaDat(foeFeet + new Vector2(sd * ox * tH, U(-3, 3)), U(0.3f, 0.44f) * tH * manh, U(0.55f, 0.8f), ox > 0.46f ? Front : Back);
            });

            // ---- HẾT: nổ kết, khói than, tro, sóng nhiệt đọng
            At(tEnd + 0.04f, () =>
            {
                Shake?.Invoke(0.5f * manh);
                HoaNo(cham, 0.45f + 0.4f * manh, tH, foeFeet, Front, dir);
                for (int i = 0; i < 2; i++)
                    NhamKhoi(foeBody + new Vector2(U(-0.3f, 0.3f) * tH, -U(0.2f, 0.45f) * tH), U(0.14f, 0.18f) * tH * manh, new Vector2(U(-20, 20), -U(50, 80)),
                        U(1.1f, 1.4f));
                for (int i = 0; i < 5; i++) Ash(foeBody + U2(-30, 30));
            });
            Every(tEnd, tEnd + 0.7f, 6, x =>
                NhamSong(foeFeet + new Vector2(U(-0.5f, 0.5f) * tH, -U(0.15f, 0.8f) * tH), U(0.25f, 0.34f) * tH, U(0.55f, 0.75f), new Vector2(U(-12, 12), -U(60, 90))));
            return tHit;
        }

        // CẦU LỬA LĂN (chiêu cuối). lead: giây CLIP từ đầu clip skill tới lúc quả cầu chạm đối thủ (skill 1,0 s + skill_land 0,5 s).
        public float NCauLan(Vector2 casterFeet, float casterH, Vector2 foeFeet, Vector2 foeBody, float tH, float lead)
        {
            float L = Mathf.Max(CauLanBay + 0.05f, lead);
            // trên sân (StageView.PreFx đặt XuongTuong và tua đoạn clip quả cầu xoay: TuaNham) giờ clip chạy nhanh trong đoạn [tu, den); ô xem tướng
            // (HeroViewer) không tua, không đặt XuongTuong
            bool tua = XuongTuong != null;
            float kT = tua ? NhamXoayK : 1;
            float tu = L - CauLanBay, den = L - NhamLandHit + NhamXoaySP;
            float G(float c) => NhamGio(c, tu, den, kT);               // giờ clip → giây kể từ lúc gọi
            float dir = foeFeet.x >= casterFeet.x ? 1 : -1;
            float R = 0.42f * casterH;
            // chỗ chạm so với chân (StageView: 86 % quãng tới đối thủ, nhấc 6 % chiều cao đối thủ); y của sân đi XUỐNG
            var toi = new Vector2((foeFeet.x - casterFeet.x) * 0.86f, (foeFeet.y - casterFeet.y) * 0.86f - 0.06f * tH);
            // tâm quả cầu lúc lăn tới (u 0..1) và lúc bật về (v 0..1): chép AolaSticker.Jump nhánh Rams
            Vector2 Toi(float u) => casterFeet + toi * (u * u * (0.4f + 0.6f * u)) + new Vector2(0, -0.4f * casterH * u * (1 - u) - R);
            Vector2 Ve(float v) => casterFeet + toi * (1 - v * v * (3 - 2 * v)) + new Vector2(0, -3.4f * casterH * v * (1 - v) - R);
            // rig dời `move` TỚI TRƯỚC lúc bật về (golem_lua_rig.py lui: V_LUI 300 / cao game 543,3) cho con bung người không văng ra ngoài màn: quả cầu
            // thấy được nằm trước đường Ve. tl: giây của clip skill_land
            float Lui(float tl) => 0.552f * casterH * SmoothStep(0, 1, (tl - NhamLandHit - 0.16f) / 0.42f) * (1 - SmoothStep(0, 1, (tl - 1.30f) / 0.65f));
            float tBay = G(tu), tCham = G(L), tVe = G(L + 0.16f), tVe1 = G(L + 0.58f), tXoay = G(den);
            float goc = T;
            // tâm quả cầu theo giây kể từ lúc gọi (từ lúc rời chỗ tới hết bật về)
            Vector2 Tam(float s)
            {
                if (s <= tBay) return Toi(0);
                if (s < tCham) return Toi(Mathf.Clamp01((s - tBay) / Mathf.Max(0.01f, tCham - tBay)));
                if (s < tVe) return Toi(1);
                float v = Mathf.Clamp01((s - tVe) / Mathf.Max(0.01f, tVe1 - tVe));
                return Ve(v) + new Vector2(dir * Lui(NhamLandHit + 0.16f + 0.42f * v), 0);
            }
            Vector2 Huong(float s) => Unit(Tam(s + 0.01f) - Tam(s - 0.01f));

            // ---- LẤY ĐÀ: bật nhảy (clip skill 0,30 s), nét sóng nhiệt bốc từ thân lúc cuộn, quả cầu rơi lại đất (0,92 s): bụi đá + lửa bùng quanh cầu
            if (L - 1.2f > 0.02f) At(G(L - 1.2f), () => BuiDap(casterFeet, casterH, 0.7f, 6));
            Every(G(Mathf.Max(0.05f, L - 1.1f)), tBay, 9, x =>
                NhamSong(casterFeet + new Vector2(U(-0.45f, 0.45f) * casterH, -U(0.3f, 1.0f) * casterH), U(0.26f, 0.36f) * casterH, U(0.5f, 0.7f),
                    new Vector2(U(-12, 12), -U(60, 100)), Back));
            if (L - 0.58f > 0.02f)
                At(G(L - 0.58f), () =>
                {
                    Shake?.Invoke(0.3f);
                    BuiDap(casterFeet, casterH, 1f, 8);
                    for (int i = 0; i < 4; i++)
                        DaTro(casterFeet + new Vector2(U(-0.3f, 0.3f) * casterH, -4), new Vector2(U(-160, 160), -U(180, 320)), U(0.4f, 0.6f), U(3, 4.6f));
                    // lửa bùng: chớp + vành lưỡi lửa toả đều quanh quả cầu + vòng cung lửa trên đất
                    var c0 = Toi(0);
                    HoaChop(c0, 1.1f * R, 0.09f);
                    for (int i = 0; i < 9; i++)
                    {
                        float a = 6.283f * (i + U(-0.2f, 0.2f)) / 9;
                        var o = new Vector2(Mathf.Cos(a), Mathf.Sin(a) * 0.85f - 0.25f);
                        HoaLuoi(Flame(c0 + o * R * 0.7f, o * U(200, 320), U(0.22f, 0.32f), 8, U(18, 24), "tron", Th.pal, Mathf.Sin(a) < 0 ? Back : Front, 4, -200,
                            1.7f, 0, 0), 1, 0.3f, 0.1f);
                    }
                    HoaCung(casterFeet + new Vector2(0, 2), 0.15f * casterH, 0.9f * casterH, 0.4f, Th.ring);
                });

            // ---- LĂN TỚI (nhanh kT lần): lưỡi lửa tuột lại phía sau (ngọn chĩa ngược hướng lăn); than hồng trên đường lăn
            Every(tBay, tCham, x => 26 + 40 * x, x =>
            {
                var c = Tam(T - goc);
                var hg = Huong(T - goc);
                var ng = new Vector2(-hg.y, hg.x);
                // sinh ngay trong nửa sau quả cầu: vệt dính liền cầu, không hở quãng
                var q = Flame(c - hg * R * U(-0.35f, 0.55f) + ng * R * U(-0.85f, 0.85f), -hg * U(40, 150) + new Vector2(0, -U(20, 80)), U(0.24f, 0.36f),
                    U(8, 11), U(19, 28), "tron", Th.pal, U(0, 1) < 0.65f ? Back : Front, 1.8f, -220, 1.4f, 0, 0);
                HoaLuoi(q, 1, 0.25f, 0.04f);
                if (U(0, 1) < 0.25f) Spark(c + new Vector2(0, R * 0.8f), -hg + new Vector2(0, -U(0.2f, 0.8f)), U(220, 380), 0, 6);
            });
            // vệt lửa đậm → khói (khung "duoi_lua") liền sau quả cầu cả lúc lăn tới lẫn lúc bật về; chưa nhập thì vệt khói FbKhoiDuoi / cụm khói hạt
            At(tBay + 0.01f, () =>
            {
                if (DuoiLua(() => Tam(T - goc), () => T < goc + tVe1, 0.55f * R) != null) return;
                if (HasFb("khoi"))
                    FbKhoiDuoi(() => Tam(T - goc) - new Vector2(dir * R * 0.6f, -R * 0.5f), () => T < goc + tCham, KhoiCo(0.5f * R, tH), 20, null, Back, 12);
            });
            if (!HasFb("duoi_lua") && !HasFb("khoi"))
                Every(tBay + 0.05f, tCham, 5, x =>
                    HoaKhoi(Tam(T - goc) - new Vector2(dir * R * 0.6f, -R * 0.5f), U(10, 13), Back, new Vector2(-dir * U(20, 60), -U(30, 60)), U(0.6f, 0.9f), false,
                        0.6f));
            // bánh xe lửa suốt quãng quả cầu xoay; lửa bén cháy trên đường lăn (sau tướng) + vết cháy, tia lửa cào đất. Chỉ trên sân: ô xem tướng cho
            // quả cầu nhảy theo thước riêng của ô (HeroViewer: Jump tới size × 0,34), không trùng đường Toi / Ve nên cung lửa sẽ lệch khỏi quả cầu
            if (tua) NhamBanhXe(t => Tam(t - goc), R, tBay, tXoay, dir);
            if (tua) Every(tBay + 0.03f, tCham, 26, x =>
            {
                var c = Tam(T - goc);
                float ux = Mathf.Abs(toi.x) > 1 ? Mathf.Clamp01((c.x - casterFeet.x) / toi.x) : x;
                var g = new Vector2(c.x, casterFeet.y + (foeFeet.y - casterFeet.y) * 0.86f * ux + U(-3, 3));
                NhamLuaDat(g, U(0.3f, 0.44f) * casterH, U(0.5f, 0.75f), Back);
                if (U(0, 1) < 0.5f) HoaVetChay(g + new Vector2(0, 1), U(0.25f, 0.35f) * casterH, 1.4f);
                if (U(0, 1) < 0.6f) Spark(g + new Vector2(0, -3), new Vector2(-dir * U(0.6f, 1), -U(0.3f, 0.9f)), U(200, 340), 0, 6);
            });

            // ---- CHẠM: chớp màn, khựng, nổ lớn ở mặt trước thân đối thủ, lửa toé theo hướng tông, đá tro vỡ văng, bốn cụm lửa cháy quanh chân, lửa bám
            // thân, vòng sóng nhiệt
            var cham = foeBody + new Vector2(-dir * 0.1f * tH, 0);
            At(tCham, () =>
            {
                Shake?.Invoke(0.75f);
                Khung?.Invoke(0.06f);
                FlashScreen?.Invoke(new Color(1f, 0.84f, 0.58f, 0.3f));
                NuocPulse?.Invoke(1f);
                // nổ "no" + lửa trúng đích "trung_lua" (khung vẽ sẵn) / nổ KR5 hạt; cỡ 1,3 (trước 1,2: quả nổ cao 1,55 thân thay 1,47) — to hơn nữa thì
                // che kín con bị trúng, phần "nhiều lửa hơn" dồn vào lửa cháy quanh chân, lửa bám, lửa toé phụ
                HoaNo(cham, 1.3f, tH, foeFeet, Front, dir);
                if (HasFb("trung_lua"))
                {
                    // hai lửa trúng đích phụ toé chếch lên, chếch xuống theo hướng tông, ở mép trên / dưới chỗ chạm
                    HoaFbTrung(cham + new Vector2(0, -0.22f * tH), 0.62f * tH, new Vector2(dir, -0.45f), Front, 1.15f);
                    HoaFbTrung(cham + new Vector2(0, 0.16f * tH), 0.55f * tH, new Vector2(dir, 0.35f), Front, 1.2f);
                }
                else
                    for (int i = 0; i < 6; i++)
                    {
                        float a = (i - 2.5f) * 0.36f + U(-0.1f, 0.1f); // quạt quanh hướng tông, hơi hất lên
                        var d = new Vector2(dir * Mathf.Cos(a), Mathf.Sin(a) - 0.25f);
                        var q = Flame(cham + d * U(6, 14), d * U(300, 520), U(0.3f, 0.46f), 10, U(20, 28), "tron", Th.pal, i % 3 == 0 ? Front : Back, 4.2f,
                            -160, 1.5f, 0, 0);
                        HoaLuoi(q, 1, 0.12f, 0.12f);
                    }
                for (int i = 0; i < 7; i++)
                {
                    float a = 6.28f * (i + U(0, 0.8f)) / 7; // rải đều góc
                    var d = new Vector2(Mathf.Cos(a), Mathf.Sin(a) - 0.35f);
                    DaTro(cham + d * U(6, 14), d * U(220, 460), U(0.5f, 0.8f), U(3.4f, 5.8f));
                }
                for (int i = 0; i < 6; i++)
                {
                    float a = U(0, 6.28f);
                    Spark(cham, new Vector2(Mathf.Cos(a), Mathf.Sin(a) - 0.3f), U(300, 520), 0, 7);
                }
                for (int i = 0; i < 3; i++) HoaTan(cham + U2(-10, 10), new Vector2(U(-120, 120), -U(120, 220)), U(0.7f, 1f), 4);
                // bốn cụm lửa cháy quanh chân đối thủ: hai cụm trong sau lưng, hai cụm ngoài hai bên (trước tướng nhưng ngoài thân)
                foreach (var (ox, hk, g) in new[] { (-0.32f, 0.7f, Back), (0.34f, 0.62f, Back), (-0.66f, 0.5f, Front), (0.68f, 0.46f, Front) })
                    NhamLuaDat(foeFeet + new Vector2(ox * tH, U(-3, 3)), hk * tH * U(0.9f, 1.1f), U(0.95f, 1.25f), g);
                HoaLuaBam(foeBody + new Vector2(-dir * 0.24f * tH, 0.2f * tH), 0.12f * tH, 1.1f);
                HoaCung(foeFeet + new Vector2(0, 2), 0.15f * tH, 1.05f * tH, 0.5f, Th.ring);
                NhamVong(t => cham, 0.3f * tH, 1.25f * tH, 0.42f, Pal[Th.pal][3], 1, 0, Front, 0.6f);
            });
            At(tCham + 0.13f, () =>
            {
                Shake?.Invoke(0.35f);
                HoaNo(cham + new Vector2(dir * U(4, 20), U(-26, 6)), 0.65f, tH, null, Front, dir);
            });
            At(tCham + 0.26f, () => HoaNo(cham + new Vector2(-dir * U(6, 22), U(-10, 16)), 0.45f, tH, null, Front, -dir));
            At(tCham + 0.34f, () =>
            {
                for (int i = 0; i < 3; i++)
                    NhamKhoi(foeBody + new Vector2(U(-0.3f, 0.3f) * tH, -U(0.15f, 0.5f) * tH), U(0.13f, 0.17f) * tH, new Vector2(U(-20, 20), -U(40, 70)), U(1.1f, 1.4f));
                for (int i = 0; i < 5; i++) Ash(foeBody + U2(-28, 28));
            });
            At(tCham + 0.6f, () =>
            {
                for (int i = 0; i < 2; i++)
                    NhamKhoi(foeFeet + new Vector2((i == 0 ? -1 : 1) * U(0.3f, 0.6f) * tH, -U(0.3f, 0.5f) * tH), U(0.12f, 0.16f) * tH,
                        new Vector2(U(-15, 15), -U(50, 80)), U(1.0f, 1.3f));
            });
            Every(tCham + 0.08f, tCham + 1.3f, 8, x =>
                NhamSong(foeFeet + new Vector2(U(-0.7f, 0.7f) * tH, -U(0.15f, 0.95f) * tH), U(0.26f, 0.36f) * tH, U(0.55f, 0.75f), new Vector2(U(-12, 12), -U(60, 95))));

            // ---- BẬT VỀ (đứng 0,16 s rồi bay vòng cung 0,42 s, nhanh kT lần): than hồng, lưỡi lửa nhỏ và khói mỏng tuột lại
            Every(tVe + 0.01f, tVe1, 22, x =>
            {
                var c = Tam(T - goc) + U2(-0.5f, 0.5f) * R;
                if (U(0, 1) < 0.6f)
                    HoaLuoi(Flame(c, new Vector2(dir * U(30, 90), -U(10, 60)), U(0.22f, 0.32f), 6, U(12, 18), "tron", Th.pal, Back, 2, -200, 1.3f, 0, 0), 1, 0.3f, 0);
                else if (U(0, 1) < 0.6f) HoaTan(c, new Vector2(dir * U(20, 60), -U(60, 110)), 0, 3, Back);
                else HoaKhoi(c, U(8, 11), Back, null, U(0.5f, 0.8f), false, 0.5f);
            });

            // ---- BUNG NGƯỜI, ĐÁP ĐẤT (clip skill_land ~1,57 s), trượt lùi nốt về chỗ: vòng bụi, bụi đá hai bên, dăm đá, bụi trượt phía trước; lửa
            // phụt ra từ các lỗ trên thân lúc bung (vành lưỡi lửa hất lên), tàn lửa, sóng nhiệt
            float tDap = G(L - NhamLandHit + 1.57f);
            var dap = casterFeet + new Vector2(dir * 0.28f * casterH, 0);
            At(tDap, () =>
            {
                Shake?.Invoke(0.3f);
                BuiDap(dap, casterH, 1.1f, 9);
                for (int i = 0; i < 4; i++)
                    DaTro(dap + new Vector2(U(-0.35f, 0.35f) * casterH, -4), new Vector2(U(-180, 180), -U(160, 300)), U(0.4f, 0.6f), U(3, 4.6f));
                var than = dap + new Vector2(0, -0.55f * casterH);
                for (int i = 0; i < 7; i++)
                {
                    float a = Mathf.PI * (1.1f + 0.8f * i / 6f) + U(-0.08f, 0.08f); // quạt hất lên
                    var o = new Vector2(Mathf.Cos(a), Mathf.Sin(a));
                    HoaLuoi(Flame(than + o * 0.25f * casterH, o * U(160, 280), U(0.24f, 0.34f), 7, U(15, 21), "tron", Th.pal, (i & 1) == 0 ? Back : Front, 3.5f, -220,
                        1.6f, 0, 0), 1, 0.35f, 0.1f);
                }
                for (int i = 0; i < 2; i++) HoaTan(than + U2(-12, 12), new Vector2(U(-80, 80), -U(110, 180)), U(0.7f, 1f), 3);
            });
            Every(tDap + 0.03f, tDap + 0.3f, 22, x =>
                BuiTro(casterFeet + new Vector2(dir * U(0.05f, 0.45f) * (1 - 0.6f * x) * casterH, U(-5, 2)), new Vector2(dir * U(60, 180), -U(10, 50)),
                    U(0.35f, 0.55f), 3.5f, U(7, 11), Back));
            Every(tDap, tDap + 0.6f, 6, x =>
                NhamSong(casterFeet + new Vector2(U(-0.4f, 0.4f) * casterH, -U(0.3f, 0.9f) * casterH), U(0.24f, 0.32f) * casterH, U(0.5f, 0.7f),
                    new Vector2(U(-12, 12), -U(60, 90)), Back));
            return tCham;
        }

        // VẢ TỪ TRÊN XUỐNG (đòn đánh thường, tướng lao tới; lead = khung trúng của clip attack)
        public float NNhamVa(Vector2 casterFeet, float casterH, Vector2 foeFeet, Vector2 foeBody, float tH, float lead)
        {
            float L = Mathf.Max(0.2f, lead);
            float dir = foeFeet.x >= casterFeet.x ? 1 : -1;
            float t0 = Mathf.Max(0.02f, L - 0.3f);
            // bật khỏi chỗ: bụi đá bắn ra sau
            At(t0, () =>
            {
                HoaCung(casterFeet + new Vector2(0, 2), 0.06f * casterH, 0.4f * casterH, 0.35f, TroC2);
                for (int i = 0; i < 5; i++)
                    BuiTro(casterFeet + new Vector2(U(-12, 12), U(-5, 2)), new Vector2(-dir * U(110, 260), -U(20, 80)), U(0.35f, 0.6f), 3.5f, U(8, 12), Back);
            });
            // bàn tay nện xuống đầu đối thủ
            var dau = foeBody + new Vector2(-dir * 0.06f * tH, -0.3f * tH);
            At(L, () =>
            {
                Shake?.Invoke(0.3f);
                // khung vẽ sẵn (2026-11-19): lửa trúng đích "trung_lua" 0,7 thân ở đỉnh đầu, xoay cho lửa tạt NGƯỢC LÊN về phía bàn tay nện từ trên
                // xuống (đòn chúc xuống, hơi về trước), thay nổ nhỏ hạt; bỏ ba lưỡi lửa cổ tay
                bool fb = HoaFbTrung(dau + new Vector2(0, -0.08f * tH), 0.7f * tH, new Vector2(dir * 0.3f, 1)) != null;
                if (!fb) HoaNo(dau, 0.42f, tH); // nổ nhỏ màu lửa (BurstFlash là chớp nước, lấy bảng màu nước)
                for (int i = 0; i < 6; i++)
                {
                    float sd = (i & 1) == 0 ? -1 : 1; // văng sang hai bên, hơi chúi xuống theo cú nện
                    Spark(dau + new Vector2(sd * U(4, 12), 0), new Vector2(sd * U(0.6f, 1f), U(-0.35f, 0.45f)), U(260, 420));
                }
                for (int i = 0; i < 5; i++)
                {
                    float sd = (i & 1) == 0 ? -1 : 1;
                    DaTro(dau + new Vector2(sd * U(4, 14), U(-4, 6)), new Vector2(sd * U(140, 300), -U(80, 240)), U(0.45f, 0.7f), U(3, 4.8f));
                }
                for (int i = 0; i < (fb ? 0 : 3); i++) // lửa cổ tay toé theo
                {
                    var q = Flame(dau + U2(-8, 8), new Vector2(-dir * U(40, 160), -U(120, 240)), U(0.24f, 0.34f), 6, U(12, 17), "tron", Th.pal, Front, 3,
                        -180, 1.3f, 0, 0);
                    HoaLuoi(q, 1, 0.2f, 0.1f);
                }
                // bụi dưới chân đối thủ bị ép ra hai bên
                HoaCung(foeFeet + new Vector2(0, 2), 0.1f * tH, 0.5f * tH, 0.4f, TroC2);
                for (int i = 0; i < 6; i++)
                {
                    float sd = (i & 1) == 0 ? -1 : 1;
                    BuiTro(foeFeet + new Vector2(sd * U(0.1f, 0.3f) * tH, U(-5, 2)), new Vector2(sd * U(120, 260), -U(10, 60)), U(0.4f, 0.65f), 4, U(9, 13),
                        Back);
                }
            });
            return L;
        }
    }
}

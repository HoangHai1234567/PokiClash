# Vá Core/Battle/Battle.cs cho trận xếp hạng Đảo Đấu Trường (2026-11-30): bên đi trước (first) và bù lượt đầu cho bên đi sau
# (openPicks). Mặc định 0 = như cũ (người chơi đi trước, đủ lần chọn), nên golden / trận thường không đổi. Vá theo neo lên bản mới nhất.
# py -3 -I va_battle_core.py <vào> <ra>
import sys

sys.stdout.reconfigure(encoding="utf-8")
src, dst = sys.argv[1], sys.argv[2]
raw = open(src, "rb").read()
bom = raw.startswith(b"\xef\xbb\xbf")
t = raw.decode("utf-8-sig")
crlf = "\r\n" in t
t = t.replace("\r\n", "\n")
if "public int openPicks;" in t:
    print("đã vá")
    sys.exit(0)
R = [
    ("""        public int winner = -1;
        public int turns;
""", """        public int winner = -1;
        public int turns;
        // bên đi trước mỗi hiệp: 0 người chơi (chốt 2026-10-31, mọi trận thường); Đảo Đấu Trường xếp hạng tung đồng xu (2026-11-30)
        public int first;
        // bù cho bên đi sau (đấu trường): lượt đầu của bên đi trước chỉ được openPicks lần chọn (0: như thường)
        public int openPicks;
"""),
    ("""                // người chơi luôn đi trước mỗi hiệp (chốt 2026-10-31)
                const int first = 0;
                order = new[] { first, Other(first) };""", """                // người chơi đi trước mỗi hiệp (chốt 2026-10-31), trừ khi trận đặt first (đấu trường tung đồng xu)
                order = new[] { first, Other(first) };"""),
    ("""        void BeginTurn(int s)
        {
            turn = EmptyTurn(s);
            turns++;""", """        void BeginTurn(int s)
        {
            turn = EmptyTurn(s);
            if (openPicks > 0 && round == 1 && s == first) turn.picksTotal = turn.picksLeft = Math.Min(turn.picksTotal, openPicks);
            turns++;"""),
]
for a, b in R:
    n = t.count(a)
    if n != 1:
        print("KHONG KHOP", n, a[:80])
        sys.exit(1)
    t = t.replace(a, b)
if crlf:
    t = t.replace("\n", "\r\n")
open(dst, "w", encoding="utf-8-sig" if bom else "utf-8", newline="").write(t)
print("ok ->", dst)

# Dựng trang nghe thử giọng tướng từ <lượt>/cau.json + <lượt>/chuan/*.ogg.
# Cách chạy: py -3 -I make_nghe_giong.py <thư mục lượt> ; ghi <lượt>/nghe_giong.html
import os, sys, glob, json, re, html
from urllib.parse import quote
import soundfile as sf

sys.stdout.reconfigure(encoding="utf-8")
goc = os.path.abspath(sys.argv[1])
cau = json.load(open(os.path.join(goc, "cau.json"), encoding="utf-8"))
e = html.escape

# chân dung từng dạng tướng (Assets/03 Art/Heroes/Resources/<dạng>/<dạng>_portrait.png), theo mã trong heroes.json
DU_AN = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
HEROES = {h["id"]: h for h in json.load(open(os.path.join(DU_AN, "Assets", "02 Data", "Json", "heroes.json"),
                                                encoding="utf-8"))["heroes"]}


def chan_dung(ma):
    h = HEROES.get(ma)
    if not h:
        return ""
    o = []
    for f in h.get("forms", []):
        p = os.path.join(DU_AN, "Assets", "03 Art", "Heroes", "Resources", f["aola"], f["aola"] + "_portrait.png")
        if os.path.exists(p):
            src = quote(os.path.relpath(p, goc).replace("\\", "/"))
            o.append(f'<figure><img src="{src}" alt="{e(f["name"])}" loading="lazy"><figcaption>{e(f["name"])}</figcaption></figure>')
    return f'<div class="anh">{"".join(o)}</div>' if o else ""

# gom file: tuong -> kieu -> tinh -> [(stem, nhãn, giây)]
nhom = {}
for f in sorted(glob.glob(os.path.join(goc, "chuan", "*.ogg"))):
    stem = os.path.splitext(os.path.basename(f))[0]
    chinh, _, bt = stem.partition("__")
    if chinh in cau.get("bo", []):  # bản người dùng đã loại: giữ file, không hiện
        continue
    p = chinh.split("_")
    tuong, kieu, tinh, so = "_".join(p[:-3]), p[-3], p[-2], p[-1]
    gb = cau["tuong"].get(tuong, {}).get("giong_ban", {}).get(kieu, [])
    if isinstance(gb, dict):  # giọng theo từng câu
        gb = gb.get(tinh, [])
    if kieu == "A":
        nhan = f"bản {so}" + (" · " + cau["bien_the"].get(bt, bt) if bt else "")
    elif gb and int(so) <= len(gb):
        nhan = gb[int(so) - 1] + (" · " + cau["bien_the"].get(bt, bt) if bt else "")
    else:
        nhan = cau["bien_the"].get(bt, bt) if bt else "chuẩn"
    giay = sf.info(f).duration
    nhom.setdefault(tuong, {}).setdefault(kieu, {}).setdefault(tinh, []).append((stem, nhan, giay, bt, chinh))


def to_tag(s):
    return re.sub(r"\[([^\]]+)\]", lambda m: f'<span class="tag">[{e(m.group(1))}]</span>', e(s))


the = []
for tuong, tt in cau["tuong"].items():
    if tuong in cau.get("an_tuong", []):  # tướng đã chốt ở lượt khác: không hiện
        continue
    hang = []
    cot = list(cau["kieu"].keys())
    for tinh, ten_tinh in cau["tinh"].items():
        if not any(tinh in tt["cau"].get(k, {}) for k in cot):
            continue
        o = []
        for kieu in cot:
            ds = nhom.get(tuong, {}).get(kieu, {}).get(tinh, [])
            chu = tt["cau"].get(kieu, {}).get(tinh)
            if chu is None:
                o.append("<td></td>")
                continue
            dong = f'<div class="cau">{to_tag(chu)}</div>' if kieu != "A" else f'<div class="cau prompt">{e(chu)}</div>'
            if kieu == "C" and tt.get("nghia_C", {}).get(tinh):
                dong += f'<div class="nghia">{e(tt["nghia_C"][tinh])}</div>'
            nghe = ""
            for stem, nhan, giay, bt, chinh in ds:
                raw = f"raw/{chinh}.mp3"
                nghe += (f'<label class="ban"><input type="checkbox" value="{e(stem)}">'
                         f'<span class="nhan">{e(nhan)} · {giay:.1f}s</span>'
                         f'<audio controls preload="none" src="chuan/{e(stem)}.ogg"></audio>'
                         + (f'<a class="raw" href="{raw}" title="bản gốc chưa xử lý">gốc</a>' if not bt else "")
                         + '</label>')
            o.append(f'<td>{dong}{nghe}</td>')
        hang.append(f'<tr><th>{e(ten_tinh)}</th>{"".join(o)}</tr>')
    ct = f'<p class="ct"><b>Cốt truyện:</b> {e(tt["cot_truyen"])}</p>' if tt.get("cot_truyen") else ""
    the.append(f'''
<section class="tuong">
 <div class="dau_tuong">{chan_dung(tt.get("id_game", tuong))}<div>
 <h2>{e(tt["ten"])} <small>{e(tt["he"])} · {e(tt["mo_ta"])}</small></h2>
 <p class="meta"><b>Giọng:</b> {e(tt["giong"])}{"" if tt.get("am_B") in (None, "không dùng") else f' &nbsp;·&nbsp; <b>Âm của tiếng riêng (B):</b> {e(tt["am_B"])}'}</p>
 {ct}</div></div>
 <div class="bang"><table>
  <thead><tr><th></th>{"".join(f"<th>{k} · {e(v)}</th>" for k, v in cau["kieu"].items())}</tr></thead>
  <tbody>{"".join(hang)}</tbody>
 </table></div>
</section>''')

trang = f'''<!doctype html>
<html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Giọng tướng thử</title>
<style>
:root{{--nen:#f6f1e7;--giay:#fffdf8;--chu:#2b2420;--mo:#7a6d62;--vien:#d9cdbd;--nhan:#9a4f2a;--tag:#8a7f75}}
@media (prefers-color-scheme:dark){{:root{{--nen:#1d1a17;--giay:#26221e;--chu:#eee6dc;--mo:#a89b8e;--vien:#3d362f;--nhan:#e09a6f;--tag:#8f8478}}}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--nen);color:var(--chu);font:15px/1.5 system-ui,"Segoe UI",sans-serif;padding:20px 16px 120px}}
main{{max-width:1180px;margin:0 auto}}
h1{{font-size:22px;margin:0 0 6px}}
.dau p{{margin:4px 0;color:var(--mo)}}
.tuong{{background:var(--giay);border:1px solid var(--vien);border-radius:10px;padding:14px 16px;margin:18px 0}}
h2{{margin:0 0 4px;font-size:19px}} h2 small{{font-weight:400;color:var(--mo);font-size:14px}}
.meta,.ct{{margin:2px 0 8px;color:var(--mo);font-size:13.5px}}
.dau_tuong{{display:flex;gap:14px;align-items:flex-start;flex-wrap:wrap}}
.anh{{display:flex;gap:6px}}
.anh figure{{margin:0;text-align:center;width:88px}}
.anh img{{width:88px;height:110px;object-fit:contain;background:var(--nen);border:1px solid var(--vien);border-radius:8px}}
.anh figcaption{{font-size:11px;color:var(--mo);line-height:1.2;margin-top:2px}}
.bang{{overflow-x:auto}}
table{{border-collapse:collapse;width:100%;min-width:760px}}
th,td{{border-top:1px solid var(--vien);padding:8px;vertical-align:top;text-align:left}}
thead th{{font-size:13px;color:var(--mo);font-weight:600}}
tbody th{{width:110px;font-size:13.5px}}
td{{width:30%}}
.cau{{font-weight:600;margin-bottom:2px}} .cau.prompt{{font-weight:400;font-size:12.5px;color:var(--mo);font-style:italic}}
.tag{{font-weight:400;color:var(--tag);font-size:12px}}
.nghia{{font-size:12.5px;color:var(--mo);margin-bottom:4px}}
.ban{{display:flex;align-items:center;gap:6px;margin:4px 0;flex-wrap:wrap}}
.nhan{{font-size:12px;color:var(--nhan);min-width:120px}}
audio{{height:30px;width:210px;max-width:100%}}
.raw{{font-size:11px;color:var(--mo)}}
.chot{{position:fixed;left:0;right:0;bottom:0;background:var(--giay);border-top:1px solid var(--vien);padding:10px 16px}}
.chot .trong{{max-width:1180px;margin:0 auto;display:flex;gap:12px;flex-wrap:wrap;align-items:center}}
.chot select,.chot input[type=text]{{font:inherit;padding:4px 6px;background:var(--nen);color:var(--chu);border:1px solid var(--vien);border-radius:6px}}
.chot input[type=text]{{flex:1;min-width:200px}}
button{{font:inherit;padding:6px 14px;border-radius:6px;border:1px solid var(--nhan);background:var(--nhan);color:#fff;cursor:pointer}}
#ra{{width:100%;margin-top:6px;display:none;font:12px monospace;background:var(--nen);color:var(--chu);border:1px solid var(--vien)}}
</style></head><body><main>
<div class="dau">
 <h1>{e(cau.get("tieu_de", "Giọng tướng thử"))}</h1>
 {cau.get("gioi_thieu_html", "")}
 <p>Tick những bản ưng, chọn kiểu chốt ở thanh dưới, rồi bấm <b>Chép lựa chọn</b> và dán vào chat.</p>
</div>
{"".join(the)}
</main>
<div class="chot"><div class="trong">
 <label>Tướng thú dùng kiểu <select id="thu"><option value="">?</option><option>A</option><option>B</option><option>C</option><option value="B+A">B chen gầm A</option></select></label>
 <label>Tướng dạng người <select id="nguoi"><option value="">?</option><option>A</option><option>B</option><option>C</option></select></label>
 <input type="text" id="ghi" placeholder="Ghi chú (giọng nào chưa hợp, câu nào dài...)">
 <button id="chep">Chép lựa chọn</button>
 <textarea id="ra" rows="3" readonly></textarea>
</div></div>
<script>
document.querySelectorAll('audio').forEach(a=>a.addEventListener('play',()=>document.querySelectorAll('audio').forEach(b=>{{if(b!==a)b.pause()}})));
document.getElementById('chep').onclick=async()=>{{
 const chon=[...document.querySelectorAll('input[type=checkbox]:checked')].map(c=>c.value);
 const s='{os.path.basename(goc)} | thu='+document.getElementById('thu').value+' | nguoi='+document.getElementById('nguoi').value+
   ' | chon='+chon.join(',')+' | ghi='+document.getElementById('ghi').value;
 const ra=document.getElementById('ra'); ra.style.display='block'; ra.value=s; ra.select();
 try{{await navigator.clipboard.writeText(s);document.getElementById('chep').textContent='Đã chép';}}catch(e){{document.execCommand('copy');}}
}};
</script></body></html>'''
open(os.path.join(goc, "nghe_giong.html"), "w", encoding="utf-8").write(trang)
print("ghi", os.path.join(goc, "nghe_giong.html"), sum(len(x) for t in nhom.values() for k in t.values() for x in k.values()), "file")

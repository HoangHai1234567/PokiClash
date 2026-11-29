# Cáo hổ phách (`ho_phach`): tướng khởi đầu MỚI của đảo Thổ (thay hình Thạch Giáp, suất ải 1, id `thach_nhan`)

> **ĐÃ BỎ 2026-11-29:** người dùng xem 3 concept: "concept tướng đảo thổ chưa ổn, có thể đổi sang 1 dạng quỷ đá, làm bằng đất đá (tách chân tay ra
> kiểu spirit)". Làm tiếp ở `quy_da_ghichu.md`. Giữ file + ảnh để đối chiếu.

Bắt đầu 2026-11-29 (máy D, đợt "5 tướng khởi đầu đẹp hơn", GD_Claude/38). Người dùng: "tướng hệ thổ nên làm lại 1 con khác đẹp hơn";
duyệt đề xuất của Claude: cáo sa mạc, đuôi + tai có tinh thể hổ phách, mặt quả quyết (đảo Thổ chưa có thú có lông). Giữ id tướng, thẻ, chỉ số.

## 1. Rig con gốc: `monster_3433` (Sword x Staff)

Cáo trắng sáu đuôi, vòng cổ dây thừng đỏ, chuông, dải lụa, vòng chân; 91 xương, 31 slot, 9 clip (idle_01 phất đuôi, run_01, skill_01 vồ
cúi, skill_02 xoè cả chùm đuôi rộng: hợp làm chiêu cuối, block_01, hit_01/02, stun_01, die_01). Quét 2026-11-29: `scan/monster_3433/
info.json`, `att_idle0.json` (một Chrome qua `quai/khoa.py chrome`). Tờ khung clip: scratch `sxs/k3433/*.jpg`. Xương, lưới, chuyển động gốc
của nhà phát hành game tham khảo: chỉ dùng nội bộ, không đăng công khai, không đính ảnh con gốc cho GPT.

Slot: `P_weiba_01..06` (6 đuôi), `P_erduo_01..06` (tai), `P_tou` (đầu), `P_shenti` (thân), `P_zuotui_01..03` / `P_youtui_01..03` (chân sau
xa / gần), `P_zuoshou_01` / `P_youshou_01` (chân trước xa / gần), `P_xiangquan_01..03` (vòng cổ), `P_lingdang` (chuông), `P_piaodai_01`
(dải lụa), `P_tuishi_01..02` (vòng chân), `P_mao_01` (lông ngực).

## 2. Bố cục (`ho_phach_bo_cuc.py` → `ho_phach_1/mau/bo_cuc.png`, `bo_cuc_khung.json`)

Khối phẳng từng part ở khung 0 idle_01 (tô lưới, mờ mép cho tròn góc; uv của bản quét là uv trong vùng nên chưa uốn được alpha atlas), màu
theo thiết kế mình, nền xanh lá #3AE03A, 1,157 px / đơn vị rig.

## 3. Concept lượt 1 (gen thẳng bằng công cụ Magnific trong phiên, GPT 2.6 1k high 95 credit / ảnh, 285 credit; project PokiWar)

Prompt: `gui_gpt/ho_phach_1/luot_1_concept.txt` (ảnh mẫu: bố cục, world_style.png, chân dung Cầu Gai). Dạng 1: cáo con chibi quả quyết.

| Hướng | Ảnh | Nội dung | Ghi chú |
|---|---|---|---|
| A · cáo cát hổ phách | `tai_ve/L1_A.png` | lông vàng cát, ngực kem, chóp sáu đuôi là tinh thể hổ phách, vòng cổ dây bện + hạt đá, mặt dây hổ phách, tua đất nung, hạt thoi hổ phách trên trán | GPT bỏ nền xanh, ra nền đen + quầng sáng quanh con (trái luật); thân tô phẳng |
| B · cáo đất nung đỏ | `tai_ve/L1_B.png` | lông đất nung đỏ cam, tai fennec rất to, chóp đuôi kem cắm cụm tinh thể vàng, vòng hạt đất nung nâu kem, mề đay hổ phách, vạch thoi trên lưng, vòng chân | đúng luật (nền xanh, không quầng); màu cam đỏ dễ lẫn hệ Hỏa |
| C · cáo giáp đá | `tai_ve/L1_C.png` | lông cát nhạt, mũ đá trên trán, giáp vai đá, chụp đá ở gốc đuôi, chóp đuôi hổ phách, vòng đá xếp | nền đen + quầng như A |

Tờ chọn `mau/chon_concept.jpg` (bố cục, A, B, C). Chờ người dùng chọn. Hướng được chọn mà có nền đen / quầng thì gen lại bản "giống hệt,
nền xanh phẳng, bỏ quầng" trước khi làm mảnh.

## 4. Việc sau khi chốt concept

Mảnh theo khung part (skill pokiclash-spine-rig mục 00, 24, 27), rig `ho_phach_rig.py`, clip (idle, walk từ run_01, attack vồ, cast, skill
từ skill_02 xoè đuôi, hit, die, appear, evolve), chiêu + FX hệ Thổ (đuôi tinh thể hổ phách: mana bắn mảnh hổ phách / cát, chiêu cuối xoè sáu
đuôi gọi bão cát + cột hổ phách), dạng 2 (cùng rig, giáp đá + tinh thể to, dữ hơn), `quai/doi_ho_phach.py` vào game.

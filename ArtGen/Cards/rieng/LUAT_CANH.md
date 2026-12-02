# Luật viết cảnh tranh thẻ riêng (canh/<hệ>.json)

Mỗi tướng có 3 thẻ (Chiêu, Tuyệt kỹ, Bị động). Mỗi thẻ một câu cảnh **tiếng Anh** cho GPT vẽ một ô tranh 16:10 (hiện 272 × 170 px trên điện thoại).
`build.py` ghép câu cảnh vào file prompt đã có sẵn luật chung (nét chì sáp, bộ ký hiệu, hình nộm rơm, không bóng). Câu cảnh chỉ cần nói
**ai làm gì, hiệu ứng trông thế nào, ký hiệu nào ở đâu**.

## Dữ liệu

- `_vao/<hệ>.json`: mỗi tướng có `look` (tả hình dạng được vẽ), `portrait` (ảnh chân dung trong game, mở ra xem), `cards` (mỗi thẻ: `id`,
  `kind`, `name_en`, `does` = tác dụng trong game).
- Ghi ra `canh/<hệ>.json`: `{"<mã thẻ>": "<cảnh>", ...}`, đủ 3 thẻ mỗi tướng.

## Luật

1. **Nhìn là đoán được thẻ làm gì.** Đọc `does`, vẽ đúng tác dụng bằng bộ ký hiệu chung (dùng đúng tên này trong câu cảnh):
   - sát thương = đòn trúng **the straw dummy** (hình nộm rơm, luôn là địch, đứng bên phải, nhỏ hơn tướng) + **a big yellow impact star**;
     "huge damage" thì vụ nổ / đòn to hơn hẳn;
   - cháy = small orange flames licking the dummy; choáng = yellow stars circling the dummy's head;
   - giảm thủ địch = a cracked blue shield with a chunky red down-arrow on / beside the dummy;
   - giảm công địch = a snapped sword with a chunky red down-arrow beside the dummy;
   - hồi máu = a red heart + a green plus sign; hồi máu theo lượt = thêm a small hourglass;
   - khiên (shield) = a light-blue bubble dome around the hero;
   - nhận ít sát thương hơn / tăng thủ = a big blue kite shield symbol + chunky green up-arrow, hoặc mũi tên / đòn nảy ra khỏi người tướng;
   - tăng công = a steel sword symbol + chunky green up-arrow; tăng chí mạng = a big jagged yellow impact star + green up-arrow;
   - né (dodge) = hero leaning aside while a projectile whizzes past along a dashed line;
   - nộ = an orange flame (+ green up-arrow); mana = a blue water drop (+ green up-arrow);
   - "at battle start" / "for the whole battle" không cần vẽ; "each time it is hit" = có đòn bay tới tướng; "when health is low" = a short red
     health bar almost empty above the hero.
2. **Tướng làm đòn đó, đúng tên thẻ.** Tên thẻ (`name_en`) là ý chính: "Rocket Barrage" = tên lửa từ pháo vai; "Firespit Spear" = giáo phun lửa.
   Dùng đúng bộ phận, vũ khí có trong `look` / chân dung (pháo vai, giáo, khiên, càng, đuôi, cánh...). Không bịa vũ khí, tay, đồ mới.
   Tướng không có tay thì đừng cho cầm nắm; dùng miệng, đuôi, sừng, phép bay ra.
3. **Bố cục**: thẻ đánh: tướng to bên trái (cao ít nhất nửa ô), quay ba phần tư sang phải, đòn bay sang hình nộm bên phải. Thẻ chỉ giúp
   bản thân (khiên, hồi, tăng chỉ số): không vẽ hình nộm, tướng ở giữa với ký hiệu to bên cạnh.
4. **Tuyệt kỹ** hoành tráng nhất trong 3 ô: dáng lớn (nhảy cao, giáng xuống, vung hết sức), hiệu ứng lớn. Chiêu gọn hơn. Bị động tĩnh hơn.
5. **Mỗi thẻ một ý khác nhau**, ba ô của một tướng không cùng dáng; các tướng cùng hệ đừng lặp cùng một cảnh.
6. Hiệu ứng hệ vẽ phẳng có viền mực: lửa = flat orange-and-yellow flame shapes, nước = flat blue water jets / splashes, đất đá = chunky
   rocks, kim = steel blades / bolts / gears, mộc = leaves / vines / thorns. Không viết "glowing", "light", "shiny", "shadow", "realistic".
7. Không có sinh vật nào khác ngoài tướng và hình nộm. Không chữ. Không máu me.
8. Câu cảnh 40–80 từ, cụ thể (bộ phận nào làm gì, vật gì bay đi đâu, ký hiệu nào ở đâu). Không nhắc lại luật nét vẽ (prompt đã có).
   Gọi tướng bằng danh từ chung theo look ("the robot", "the lava imp", "the crystal sprite"), không dùng tên riêng.

## Mẫu (canh/thu.json, đã viết)

- thiet_phu_skill (Celestial Orb: dmg 150% + giảm thủ địch): "the robot stands on the left and lifts both huge orange-ringed palms overhead,
  holding up a big flat orange-and-yellow sun orb with chunky triangular rays; it hurls the orb down onto the straw dummy on the right: a big
  yellow impact star, straw flying; on the dummy's body sits a cracked blue shield with a chunky red down-arrow beside it (its defense is lowered)"
- thiet_phu_pas (Ancient Plating: nhận ít sát thương hơn): "the robot crouches front-on in the middle, crossing its huge spiked forearms in
  front of its body like a wall, big riveted shoulder plates raised; three small arrows flying at it from the right snap and bounce off its
  plates with small yellow sparks; a big blue kite shield symbol with a chunky green up-arrow floats beside it on the right"
- su_tu_lua_ult (Lava Spear Descent: dmg 220% + cháy): "the imp leaps high at the top-left, both rock fists gripping the spear overhead, flame
  crest blazing, and drives it down like a meteor with a big flat orange flame streak behind the lava blade; the spear point smashes into the
  ground at the straw dummy's feet on the right and a big eruption of flat orange-and-red lava splashes and rocks bursts up around the dummy,
  which is engulfed in orange flames"

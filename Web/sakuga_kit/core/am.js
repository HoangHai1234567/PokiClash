// Âm thanh của bộ UI: mỗi loại thao tác một tiếng cố định (bảng TIENG). Tiếng lấy từ Assets/03 Art/Audio/Sfx (Kenney CC0).
// Tiếng chưa có thì ghi "tam" (đang mượn tiếng khác) để biết chỗ cần gen thêm.
(() => {
'use strict';
if (window.PokiAm) return;
const ROOT = (document.currentScript && document.currentScript.src) ? new URL('..', document.currentScript.src).href : '../';
// tệp: tên trong game (AudioService) -> tệp
// tệp có dấu chấm là đường dẫn đủ trong assets/sfx (bản thử gen trên Magnific), không có là .ogg của game
const TEP = { click: 'ui_click', pick: 'ui_pick', buff: 'ui_buff', error: 'ui_error', card: 'ui_card', open: 'ui_open', close: 'ui_close', toggle: 'ui_toggle', drop: 'ui_drop', pencil: 'ui_but_chi',
  // BAM!: gen Magnific 2026-12-02 (project PokiWar, "con dấu giấy đập xuống bàn gỗ + pop + sột soạt giấy", 1 giây), người dùng chọn bản 1
  // trong 4 bản (các bản thử còn ở thu_bam/)
  bam: 'ui_bam.mp3' };
// bảng tiếng: thao tác -> [tiếng, ghi chú, cờ "tam" nếu chưa chốt]
const TIENG = {
  nut_nhan:   ['click', 'Bấm nút thường / nút tròn, chạm vật trên bản đồ (đảo, công trình, tàu…)'],
  nut_chinh:  ['bam',   'Thả nút chính, thanh đầy, lên cấp (lúc BAM!)'],
  nut_tat:    ['error', 'Bấm nút đang tắt (nút lắc)'],
  hop_mo:     ['open',  'Mở hộp thoại'],
  hop_dong:   ['close', 'Đóng hộp thoại'],
  cong_tac:   ['toggle','Công tắc bật / tắt'],
  doi_tab:    ['card',  'Đổi tab (tab đáp xuống)'],
  chon:       ['pick',  'Chọn radio, sao hiện lần lượt (cao dần), ô thưởng hiện'],
  danh_dau:   ['pencil','Ô đánh dấu: dấu tích tự vẽ'],
  thong_bao:  ['drop',  'Giấy nhớ thông báo đáp xuống'],
  chon_the:   ['card',  'Chọn thẻ bài, chạm ô tướng'],
  tha_the:    ['drop',  'Thả thẻ vào ô'],
  thuong_toi: ['pick',  'Icon thưởng bay tới ô chứa'],
};
const pool = {};
function get(name) { const f = TEP[name]; if (!f) return null; if (!pool[name]) { const a = new Audio(ROOT + 'assets/sfx/' + (f.includes('.') ? f : f + '.ogg')); a.preload = 'auto'; pool[name] = a; } return pool[name]; }
let on = true; try { on = localStorage.getItem('pokikit_am') !== '0'; } catch (e) { /* không có bộ nhớ trình duyệt */ }
const api = window.PokiAm = {
  TEP, TIENG,
  get on() { return on; },
  set on(v) { on = !!v; try { localStorage.setItem('pokikit_am', on ? '1' : '0'); } catch (e) { /* bỏ qua */ } },
  vol: 0.7,
  // phát tiếng của một thao tác (theo bảng) hoặc một tệp (theo tên game)
  // rate: cao độ (1 = gốc), dùng cho chuỗi tiếng cao dần (sao hiện lần lượt, thưởng bay tới)
  play(key, { rate = 1 } = {}) {
    if (!on) return; const name = TIENG[key] ? TIENG[key][0] : key, a = get(name); if (!a) return;
    const c = a.cloneNode(); c.volume = api.vol; if (rate !== 1) { c.preservesPitch = false; c.playbackRate = rate; } c.play().catch(() => {});
  },
};
for (const n of Object.keys(TEP)) get(n);
})();

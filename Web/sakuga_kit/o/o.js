// <poki-the>, <poki-o-tuong>, <poki-o-thuong>: thẻ bài, ô tướng, ô thưởng của bộ UI PokiClash.
// Thẻ và ô tướng bấm được nên theo luật nút: viền mực 6, khối mỏng ở đáy, đè thì lún (lò xo như nút thường), nhả có 3 nêm ở góc.
// Ô thưởng chỉ để xem: viền 4, không khối; hiện ra bằng cách nảy vào có xoay (như sao), bụi nhỏ, lấp lánh, tiếng "chọn" cao dần.
// Cần sao.js (sao trên ô tướng).
//
// <poki-the ten="Đòn Sóng" mo-ta="Gây 120 sát thương" gia="3" hiem="hiem" icon="sword" [mini] [chon] [khoa]></poki-the>
// <poki-o-tuong ten="Tí Tách" hinh="ti_tach" he="thuy" hiem="hiem" sao="2" luc="12.4k" [trong-doi] [chua-co] [cham]></poki-o-tuong>
// <poki-o-thuong icon="ball" so="120" hiem="kha"></poki-o-thuong>; el.hien(trễ giây, thứ tự)
(() => {
const ROOT = new URL('..', document.currentScript.src).href;
const fx = window.SakugaFX;
const { Spring, at, esc, squashy, ticks, puff, kira, later, withScale, S } = fx;
const am = (k, o) => window.PokiAm && window.PokiAm.play(k, o);
const HIEM = { thuong: ['Thường', '#b9b1a3'], kha: ['Khá', '#6cbf4f'], hiem: ['Hiếm', '#4a90d9'], su_thi: ['Sử thi', '#9a6ad6'], huyen_thoai: ['Huyền thoại', '#f39a2d'] };
const HE = { thuy: '#4a90d9', hoa: '#e8553f', moc: '#6cbf4f', kim: '#b8c4cf', tho: '#e2a93b' };
// lún khi đè, nảy khi nhả, 3 nêm ở góc trên phải (như nút thường); tắt thì lắc
function bam(host, el, { mul = 1, tat = () => false, tieng = 'chon_the' } = {}) {
  const sq = squashy(el, { low: 0.86, wide: 0.22, off: tat }), lac = new Spring(0, 900, 14);
  el.addEventListener('click', (e) => {
    if (tat()) { e.stopPropagation(); lac.v += (lac.x > 0 ? -1 : 1) * 520 * S(); am('nut_tat'); return; }
    am(tieng); sq.s.x = Math.min(sq.s.x, 0.86); sq.s.v += 3; const c = at(el, 1, 0), s = S() * mul;
    withScale(mul, () => ticks(c.x - 10 * s, c.y - 2 * s, { dir: -1.05, n: 3, r: 5, len: 17, fan: 0.36, life: 0.5 }));
  });
  return (dt) => { sq.step(dt); const l = lac.step(dt); el.style.translate = Math.abs(l) > 0.05 || Math.abs(lac.v) > 0.5 ? `${l.toFixed(2)}px 0` : ''; };
}

class PokiThe extends fx.Base {
  static css = `
    :host { display: inline-block; --w: 320; --h: 464; }
    :host([mini]) { --w: 200; --h: 292; }
    .the { position: relative; display: flex; flex-direction: column; align-items: center; width: calc(var(--u) * var(--w)); height: calc(var(--u) * var(--h)); padding: 0 0 calc(var(--u) * var(--w) * 0.03);
      border: var(--v-bam) solid var(--muc); border-radius: calc(var(--u) * var(--w) * 0.075); background: var(--kem); box-shadow: inset 0 calc(var(--u) * -10) 0 0 var(--giay3);
      overflow: hidden; cursor: pointer; user-select: none; will-change: transform; }
    .dai { align-self: stretch; display: flex; align-items: center; justify-content: center; height: calc(var(--u) * var(--w) * 0.2); padding: calc(var(--u) * 4) calc(var(--u) * 12) 0 calc(var(--u) * var(--w) * 0.18);
      background: var(--sap), var(--hiem); border-bottom: var(--v-khung) solid var(--muc); font: 800 calc(var(--u) * var(--w) * 0.1)/1 var(--chu-tieu-de); color: #fff;
      -webkit-text-stroke: calc(var(--u) * 8) var(--muc); paint-order: stroke fill; white-space: nowrap; }
    .gia { position: absolute; z-index: 2; left: calc(var(--u) * -4); top: calc(var(--u) * -4); width: calc(var(--u) * var(--w) * 0.22); height: calc(var(--u) * var(--w) * 0.22);
      display: flex; align-items: center; justify-content: center; padding-top: calc(var(--u) * 4); border: var(--v-khung) solid var(--muc); border-radius: 50%; background: var(--sap), #4a9be8;
      font: 800 calc(var(--u) * var(--w) * 0.12)/1 var(--chu-tieu-de); color: #fff; -webkit-text-stroke: calc(var(--u) * 8) var(--muc); paint-order: stroke fill; }
    .hinh { display: grid; place-items: center; width: calc(var(--u) * var(--w) * 0.54); height: calc(var(--u) * var(--w) * 0.54); margin-top: calc(var(--u) * var(--w) * 0.07); border: var(--v-khung) solid var(--muc); border-radius: 50%; background: var(--giay2); }
    .hinh img { width: 72%; height: 72%; object-fit: contain; }
    .mota { flex: 1; display: flex; align-items: center; padding: 0 calc(var(--u) * var(--w) * 0.07); text-align: center; font: calc(var(--u) * var(--w) * 0.085)/1.25 var(--chu-thuong); color: var(--muc2); }
    :host([mini]) .mota { display: none; }
    .dong { font: 700 calc(var(--u) * 24)/1 var(--chu-tieu-de); color: color-mix(in srgb, var(--hiem) 62%, var(--muc)); margin-bottom: calc(var(--u) * 12); }
    :host([mini]) .dong { margin-top: auto; }
    .tich { position: absolute; z-index: 3; right: calc(var(--u) * -12); top: calc(var(--u) * -12); width: calc(var(--u) * 58); height: calc(var(--u) * 58); display: none; place-items: center;
      border: var(--v-khung) solid var(--muc); border-radius: 50%; background: var(--sap), var(--la); }
    .tich svg { width: 64%; fill: none; stroke: #fff; stroke-width: 3.4; stroke-linecap: round; stroke-linejoin: round; overflow: visible; }
    :host([chon]) .tich { display: grid; }
    :host([chon]) .vo { translate: 0 calc(var(--u) * -28); }
    .vo { position: relative; transition: translate .22s cubic-bezier(.3, 1.6, .5, 1); }
    .khoa { position: absolute; inset: calc(var(--u) * var(--w) * 0.2) 0 0; display: none; place-items: center; background: rgba(32,24,18,.86); }
    .khoa img { width: 34%; }
    :host([khoa]) .khoa { display: grid; } :host([khoa]) .dai { filter: brightness(.7); }`;
  render() {
    const h = HIEM[this.getAttribute('hiem')] || HIEM.thuong; this.style.setProperty('--hiem', h[1]);
    const g = (n, d = '') => esc(this.getAttribute(n) ?? d);
    return `<div class="vo"><div class="the" part="the" role="button" tabindex="0" aria-label="${g('ten', 'Thẻ')}">`
      + `<div class="dai">${g('ten', 'Thẻ')}</div><div class="hinh"><img alt="" src="${ROOT}assets/icon/${g('icon', 'sword')}.png"></div>`
      + `<div class="mota">${g('mo-ta')}</div><div class="dong">${h[0]}</div><div class="khoa"><img alt="" src="${ROOT}assets/icon/lock.png"></div></div>`
      + `${this.hasAttribute('gia') ? `<span class="gia">${g('gia')}</span>` : ''}<span class="tich"><svg viewBox="0 0 20 20"><path d="M3.5 10.5l4.5 4.5 8.5-10"/></svg></span></div>`;
  }
  setup() { this.step = bam(this, this.$('.the'), { mul: this.hasAttribute('mini') ? 0.7 : 1, tat: () => this.hasAttribute('khoa') }); }
  frame(dt) { this.step(dt); }
}
fx.define('poki-the', PokiThe);

class PokiOTuong extends fx.Base {
  static css = `
    :host { display: inline-block; }
    .o { position: relative; width: calc(var(--u) * 232); height: calc(var(--u) * 330); padding: calc(var(--u) * 10) calc(var(--u) * 10) calc(var(--u) * 20); border: var(--v-bam) solid var(--muc);
      border-radius: calc(var(--u) * 24) calc(var(--u) * 22) calc(var(--u) * 25) calc(var(--u) * 23); background: var(--hiem); box-shadow: inset 0 calc(var(--u) * -10) 0 0 color-mix(in srgb, var(--hiem) 78%, #000);
      cursor: pointer; user-select: none; will-change: transform; }
    :host([hiem=su_thi]) .o, :host([hiem=huyen_thoai]) .o { background: var(--sap), var(--hiem); }
    .giay { position: relative; height: 100%; display: flex; flex-direction: column; align-items: center; border: var(--v-khung) solid var(--muc); border-radius: calc(var(--u) * 16); background: var(--nen); overflow: hidden; }
    .he { position: absolute; left: calc(var(--u) * 4); top: calc(var(--u) * 4); width: calc(var(--u) * 50); height: calc(var(--u) * 50); }
    .hinh { width: calc(var(--u) * 150); height: calc(var(--u) * 150); margin-top: calc(var(--u) * 12); object-fit: contain;
      filter: drop-shadow(calc(var(--u) * 4) 0 0 #fff) drop-shadow(calc(var(--u) * -4) 0 0 #fff) drop-shadow(0 calc(var(--u) * 4) 0 #fff) drop-shadow(0 calc(var(--u) * -4) 0 #fff); }
    :host([chua-co]) .hinh { filter: brightness(0) opacity(.42); }
    .ten { font: 800 calc(var(--u) * 30)/1.1 var(--chu-tieu-de); color: var(--muc); margin-top: calc(var(--u) * 2); white-space: nowrap; }
    .day { display: flex; flex-direction: column; align-items: center; gap: calc(var(--u) * 4); margin-top: auto; margin-bottom: calc(var(--u) * 6); }
    .luc { display: inline-flex; align-items: center; gap: calc(var(--u) * 4); font: 700 calc(var(--u) * 24)/1 var(--chu-tieu-de); color: var(--muc); }
    .luc img { width: calc(var(--u) * 30); height: calc(var(--u) * 30); }
    .doi { position: absolute; z-index: 2; left: 50%; top: calc(var(--u) * -18); translate: -50% 0; padding: calc(var(--u) * 6) calc(var(--u) * 16) calc(var(--u) * 2); background: var(--keo-vang);
      font: 700 calc(var(--u) * 24)/1.2 var(--chu-tieu-de); color: var(--muc); white-space: nowrap; transform: rotate(-3deg); display: none; }
    :host([trong-doi]) .doi { display: block; }
    .khoa { position: absolute; inset: 0; display: none; place-items: center; } .khoa img { width: calc(var(--u) * 70); margin-top: calc(var(--u) * -60); }
    :host([chua-co]) .khoa { display: grid; } :host([chua-co]) .ten, :host([chua-co]) .luc { color: var(--muc3); }
    .cham { position: absolute; z-index: 3; top: calc(var(--u) * -14); right: calc(var(--u) * -14); width: calc(var(--u) * 40); height: calc(var(--u) * 40); border: var(--v-khung) solid var(--muc);
      border-radius: 50%; background: var(--sap), var(--do); display: none; animation: thoNhanh 1.1s ease-in-out infinite; }
    :host([cham]) .cham { display: block; }
    @keyframes thoNhanh { 50% { scale: 1.12; } }`;
  render() {
    const h = HIEM[this.getAttribute('hiem')] || HIEM.thuong, he = this.getAttribute('he') || 'thuy', g = (n, d = '') => esc(this.getAttribute(n) ?? d);
    this.style.setProperty('--hiem', h[1]);
    this.style.setProperty('--nen', this.hasAttribute('chua-co') ? '#d9cfbd' : this.hasAttribute('trong-doi') ? '#fff1b8' : 'var(--kem)');
    return `<div class="o" part="o" role="button" tabindex="0" aria-label="${g('ten', 'Tướng')}"><div class="giay">`
      + `<img class="he" alt="" src="${ROOT}assets/icon/e_${esc(he)}.png"><img class="hinh" alt="" src="${ROOT}assets/tuong/${g('hinh', 'ti_tach')}.png">`
      + `<div class="ten"${(this.getAttribute('ten') || '').length > 12 ? ' style="font-size:calc(var(--u) * 24)"' : ''}>${g('ten', 'Tướng')}</div>`
      + `<div class="day">${this.hasAttribute('chua-co') ? '' : `<poki-sao co="ti" max="5" value="${g('sao', '1')}"></poki-sao>`}`
      + `${this.hasAttribute('luc') && !this.hasAttribute('chua-co') ? `<span class="luc"><img alt="" src="${ROOT}assets/icon/sword.png">${g('luc')}</span>` : ''}</div>`
      + `<div class="khoa"><img alt="" src="${ROOT}assets/icon/lock.png"></div></div>`
      + `<span class="doi">Trong đội</span><span class="cham"></span></div>`;
  }
  setup() { this.step = bam(this, this.$('.o'), { mul: 0.8, tat: () => this.hasAttribute('chua-co') }); }
  frame(dt) { this.step(dt); }
}
fx.define('poki-o-tuong', PokiOTuong);

class PokiOThuong extends fx.Base {
  static css = `
    :host { display: inline-block; }
    .o { position: relative; display: grid; place-items: center; width: calc(var(--u) * 132); height: calc(var(--u) * 132); border: var(--v-khung) solid var(--muc); border-radius: calc(var(--u) * 20);
      background: color-mix(in srgb, var(--hiem) 32%, #fff); will-change: transform; }
    img { width: calc(var(--u) * 92); height: calc(var(--u) * 92); object-fit: contain; }
    .so { position: absolute; right: calc(var(--u) * 8); bottom: calc(var(--u) * 2); font: 800 calc(var(--u) * 32)/1 var(--chu-tieu-de); color: #fff; -webkit-text-stroke: calc(var(--u) * 8) var(--muc); paint-order: stroke fill; }`;
  render() {
    const h = HIEM[this.getAttribute('hiem')] || HIEM.thuong; this.style.setProperty('--hiem', h[1]);
    return `<div class="o" part="o"><img alt="" src="${ROOT}assets/icon/${esc(this.getAttribute('icon') || 'ball')}.png"><span class="so">${this.hasAttribute('so') ? '×' + esc(this.getAttribute('so')) : ''}</span></div>`;
  }
  setup() { this.o = this.$('.o'); this.s = new Spring(1, 560, 12); }
  // hiện ra sau tre giây; thu: thứ tự trong hàng (tiếng cao dần)
  an() { this.seq = (this.seq || 0) + 1; this.s.x = 0; this.s.v = 0; this.s.to = 0; this.o.style.transform = 'scale(0)'; }
  hien(tre = 0, thu = 0) {
    this.an(); const n = this.seq;
    later(tre * 1000, () => { if (n !== this.seq) return; this.s.to = 1; this.s.x = 0.35; const c = at(this.o), k = S(); am('chon', { rate: 1 + 0.1 * thu }); puff(c.x, c.y + c.h / 2, { size: 6, n: 3, life: 0.45 }); later(220, () => kira(c.x + c.w / 2 - 10 * k, c.y - c.h / 2 + 10 * k, { r: 9 })); });
  }
  frame(dt) { const y = this.s.step(dt); this.o.style.transform = Math.abs(y - 1) < 0.001 ? '' : `scale(${Math.max(0, y)}) rotate(${(1 - y) * -30}deg)`; }
}
fx.define('poki-o-thuong', PokiOThuong);
})();

// <poki-sao>, <poki-nhan>, <poki-cham>: sao, nhãn hệ / độ hiếm, chấm đỏ của bộ UI PokiClash.
// Sao: sao sticker của game (Fallback/Icons/star, starOff). Sáng lần lượt như rating của repo sakuga-vfx (MIT): mỗi sao nảy vào có xoay
// và phụt bụi nhỏ; sao cuối được quạt 9 nêm và chữ POP!; đủ sao thì thêm sao nổ phía sau và mảnh. Tiếng "chọn" cao dần theo từng sao.
// hien(n): kiểu hiện kết quả (mỗi sao cách 0,28 giây); thuộc tính chon: người chơi bấm chọn số sao (cách 0,06 giây như repo).
// Nhãn: viên màu hệ hoặc độ hiếm có vân sáp, viền 4 (không bấm được), icon hệ lấn mép trái, chữ Baloo 26 trắng viền mực 4.
// Chấm đỏ: viền 4, số trắng viền mực, thở nhanh 1 → 1,12 trong 1,1 giây.
//
// <poki-sao value="2" max="3" co="to"></poki-sao>; el.hien(3)
// <poki-nhan he="thuy"></poki-nhan> <poki-nhan hiem="su_thi"></poki-nhan>
// <poki-cham so="3"></poki-cham>
(() => {
const ROOT = new URL('..', document.currentScript.src).href;
const fx = window.SakugaFX;
const { Spring, clamp, later, at, esc, puff, ticks, burst, shards, sfx, kira } = fx;
const am = (k, o) => window.PokiAm && window.PokiAm.play(k, o);
const CO = { to: 84, vua: 60, nho: 40, ti: 30 };

class PokiSao extends fx.Base {
  static observedAttributes = ['value'];
  static css = `
    :host { display: inline-block; }
    .sao { display: flex; gap: calc(var(--u) * var(--gap)); }
    button { position: relative; width: calc(var(--u) * var(--co)); height: calc(var(--u) * var(--co)); padding: 0; border: 0; background: none; cursor: default; will-change: transform; }
    :host([chon]) button { cursor: pointer; }
    img { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: contain; pointer-events: none; }
    img.sang { visibility: hidden; } .lit img.sang { visibility: visible; } .lit img.tat { visibility: hidden; }`;
  get value() { return this.score ?? +(this.getAttribute('value') || 0); }
  set value(n) { if (this.btns) this.set(clamp(Math.round(+n || 0), 0, this.max), true); else this.setAttribute('value', n); }
  attributeChangedCallback(_, __, v) { if (this.btns) this.value = v; }
  render() {
    this.max = +(this.getAttribute('max') || 3); const co = CO[this.getAttribute('co')] || CO.vua;
    this.style.setProperty('--co', co); this.style.setProperty('--gap', Math.round(co * 0.08));
    return `<div class="sao" role="${this.hasAttribute('chon') ? 'radiogroup' : 'img'}" part="sao" aria-label="${this.value}/${this.max} sao">`
      + Array.from({ length: this.max }, (_, i) => `<button type="button" tabindex="-1" aria-label="${i + 1} sao"><img class="tat" alt="" src="${ROOT}assets/icon/starOff.png"><img class="sang" alt="" src="${ROOT}assets/icon/star.png"></button>`).join('') + '</div>';
  }
  // n: số sao sáng; quiet: đặt ngay, không hiệu ứng; nhip: khoảng cách giữa hai sao (giây)
  set(n, quiet, nhip = 0.06) {
    const was = this.score || 0; this.score = n; this.$('.sao').setAttribute('aria-label', `${n}/${this.max} sao`);
    this.btns.forEach((b, i) => {
      if (quiet) { b.classList.toggle('lit', i < n); return; }
      later(Math.max(0, i - was) * nhip * 1000, () => {
        b.classList.toggle('lit', i < n); if (!(i < n && i >= was)) return;
        this.sp[i].x = 0.35; const c = at(b), k = fx.S() * (this.co / 70); am('chon', { rate: 1 + 0.12 * (i - was) });
        fx.withScale(this.co / 70, () => {
          puff(c.x, c.y + 14 * k, { size: 5, n: 2, life: 0.4 });
          if (i !== n - 1) return;
          ticks(c.x, c.y, { dir: -Math.PI / 2, n: 9, r: 20, len: n === this.max ? 26 : 17, fan: 0.698, life: 0.55 });
          if (n === this.max) { burst(c.x, c.y, { r: 46, life: 0.4, layer: this.back }); shards(c.x, c.y, { n: 6, size: 5, arc: 6.28 }); }
          sfx('pon', c.x + 20 * k, c.y - 56 * k, { size: n === this.max ? 120 : 92, rot: 0.08, life: 0.85 }); later(300, () => fx.withScale(this.co / 70, () => kira(c.x - 22 * k, c.y - 30 * k, { r: 8 })));
        });
      });
    });
    if (!quiet) this.dispatchEvent(new Event('change', { bubbles: true }));
  }
  hien(n = this.max) { this.set(0, true); later(200, () => this.set(clamp(n, 0, this.max), false, 0.28)); }
  setup() {
    this.co = CO[this.getAttribute('co')] || CO.vua;
    this.btns = this.$$('button'); this.sp = this.btns.map(() => new Spring(1, 560, 12)); this.back = this.backLayer(); this.score = 0;
    if (this.hasAttribute('chon')) this.btns.forEach((b, i) => b.addEventListener('click', () => this.set(this.score === i + 1 ? 0 : i + 1)));
    this.set(clamp(Math.round(+this.getAttribute('value') || 0), 0, this.max), true);
  }
  frame(dt) { this.btns.forEach((b, i) => { const y = this.sp[i].step(dt); b.style.transform = Math.abs(y - 1) < 0.001 ? '' : `scale(${y}) rotate(${(1 - y) * -34}deg)`; }); }
}
fx.define('poki-sao', PokiSao);

const HE = { thuy: ['Thủy', '#4a90d9'], hoa: ['Hỏa', '#e8553f'], moc: ['Mộc', '#6cbf4f'], kim: ['Kim', '#b8c4cf'], tho: ['Thổ', '#e2a93b'] };
const HIEM = { thuong: ['Thường', '#b9b1a3'], kha: ['Khá', '#6cbf4f'], hiem: ['Hiếm', '#4a90d9'], su_thi: ['Sử thi', '#9a6ad6'], huyen_thoai: ['Huyền thoại', '#f39a2d'] };
class PokiNhan extends fx.Base {
  static css = `
    :host { display: inline-block; }
    .nhan { position: relative; display: inline-flex; align-items: center; height: calc(var(--u) * 50); padding: calc(var(--u) * 4) calc(var(--u) * 22) 0; border: var(--v-khung) solid var(--muc); border-radius: 999px;
      background: var(--sap), var(--mau); font: 700 calc(var(--u) * 26)/1 var(--chu-tieu-de); color: #fff; -webkit-text-stroke: calc(var(--u) * 8) var(--muc); paint-order: stroke fill; white-space: nowrap; }
    :host([he]) .nhan { padding-left: calc(var(--u) * 50); margin-left: calc(var(--u) * 14); }
    img { position: absolute; left: calc(var(--u) * -18); top: 50%; width: calc(var(--u) * 62); height: calc(var(--u) * 62); margin-top: calc(var(--u) * -31); object-fit: contain; }`;
  render() {
    const he = this.getAttribute('he'), hiem = this.getAttribute('hiem'), d = he ? HE[he] : HIEM[hiem] || HIEM.thuong;
    this.style.setProperty('--mau', d[1]);
    return `<span class="nhan" part="nhan">${he ? `<img alt="" src="${ROOT}assets/icon/e_${esc(he)}.png">` : ''}${esc(this.textContent.trim() || d[0])}</span>`;
  }
}
fx.define('poki-nhan', PokiNhan);

class PokiCham extends fx.Base {
  static css = `
    :host { display: inline-block; }
    .cham { display: inline-flex; align-items: center; justify-content: center; min-width: calc(var(--u) * 46); height: calc(var(--u) * 46); padding: calc(var(--u) * 4) calc(var(--u) * 10) 0;
      border: var(--v-khung) solid var(--muc); border-radius: 999px; background: var(--sap), var(--do); font: 800 calc(var(--u) * 28)/1 var(--chu-tieu-de); color: #fff;
      -webkit-text-stroke: calc(var(--u) * 8) var(--muc); paint-order: stroke fill; animation: thoNhanh 1.1s ease-in-out infinite; }
    @keyframes thoNhanh { 50% { scale: 1.12; } }
    @media (prefers-reduced-motion: reduce) { .cham { animation: none; } }`;
  render() { return `<span class="cham" part="cham">${esc(this.getAttribute('so') || '')}</span>`; }
}
fx.define('poki-cham', PokiCham);
})();

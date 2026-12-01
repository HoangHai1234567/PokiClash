// <poki-tab>: hàng tab của bộ UI PokiClash. Chuyển động như tabs của repo sakuga-vfx (MIT): chính cái tab nổi trượt sang tab được chọn,
// giãn ra theo tốc độ, đáp xuống có 3 nêm bên trên, bụi ở phía nó đi tới và vạch tốc độ phía sau.
// Hình: rãnh giấy sẫm viền mực 6 (thứ bấm được), có khối mỏng ở đáy; tab đang chọn là tờ giấy kem nổi lên, viền 6, che mất khối
// (đang "được đè"). Chữ Baloo 32: tab thường mực nhạt, tab chọn mực đậm.
//
// <poki-tab><option>Tướng</option><option>Thẻ</option><option>Đá</option></poki-tab>; el.selected, el.value, sự kiện change.
(() => {
const fx = window.SakugaFX;
const { Spring, later, at, esc, ticks, puff, lines, withScale, S } = fx;
const am = (k) => window.PokiAm && window.PokiAm.play(k);

class PokiTab extends fx.Base {
  static fromChildren = true;
  static observedAttributes = ['selected'];
  static css = `
    :host { display: inline-block; margin-top: calc(var(--u) * 22); max-width: 100%; }
    .tabs { position: relative; display: flex; height: calc(var(--u) * 88); border: var(--v-bam) solid var(--muc); border-radius: calc(var(--u) * 24);
      background: var(--giay2); box-shadow: inset 0 calc(var(--u) * -8) 0 0 var(--giay3); /* khối bám theo cạnh cong */ }
    /* tab nổi: đủ viền 4 cạnh, đáy trùng viền đáy rãnh; nằm sát mép thì phủ luôn viền ngoài của rãnh và bo góc dưới theo rãnh (trồi cả cạnh lên) */
    .ind { position: absolute; top: calc(var(--u) * -20); bottom: calc(var(--v-bam) * -1); left: 0; width: 10px; margin-left: calc(var(--v-bam) * -1);
      border: var(--v-bam) solid var(--muc); border-radius: calc(var(--u) * 24) calc(var(--u) * 22) var(--bp, 0px) var(--bt, 0px); background: var(--kem); will-change: transform, width; }
    button { position: relative; flex: 1 1 auto; padding: 0 calc(var(--u) * 34); border: 0; border-left: var(--v-chi) solid rgba(43,33,24,.35); background: none;
      font: 700 calc(var(--u) * 32)/1 var(--chu-tieu-de); color: var(--muc2); white-space: nowrap; cursor: pointer; transition: translate .18s cubic-bezier(.3, 1.6, .5, 1); }
    button:first-of-type { border-left-color: transparent; }
    button[aria-selected=true] { font-weight: 800; color: var(--muc); translate: 0 calc(var(--u) * -7); border-left-color: transparent; }
    button[aria-selected=true] + button { border-left-color: transparent; }
    .cham { position: absolute; top: calc(var(--u) * 4); right: calc(var(--u) * 8); width: calc(var(--u) * 22); height: calc(var(--u) * 22); border: var(--v-khung) solid var(--muc); border-radius: 50%; background: var(--do); }`;
  get selected() { return this.tabs ? this.tabs.findIndex((t) => t.getAttribute('aria-selected') === 'true') : +(this.getAttribute('selected') || 0); }
  set selected(i) { if (this.tabs) this.go(+i, true); else this.setAttribute('selected', i); }
  get value() { const t = this.tabs?.[this.selected]; return t ? t.dataset.value : ''; }
  attributeChangedCallback(_, __, v) { if (this.tabs && +v !== this.selected) this.go(+v || 0, true); }
  render() {
    const opts = [...this.querySelectorAll('option')].map((o, i) => ({ v: o.value || String(i), t: o.textContent.trim(), cham: o.hasAttribute('data-cham') }));
    if (!opts.length) opts.push(...['Một', 'Hai', 'Ba'].map((t, i) => ({ v: String(i), t })));
    return `<div class="tabs" role="tablist" part="tabs" aria-label="${esc(this.getAttribute('label') || 'Tab')}"><span class="ind" part="indicator"></span>`
      + opts.map((o) => `<button type="button" role="tab" part="tab" aria-selected="false" tabindex="-1" data-value="${esc(o.v)}">${esc(o.t)}${o.cham ? '<span class="cham"></span>' : ''}</button>`).join('') + '</div>';
  }
  go(i, quiet) {
    const tabs = this.tabs; i = Math.max(0, Math.min(tabs.length - 1, i)); if (i === this.selected && !quiet) return;
    tabs.forEach((t, n) => { t.setAttribute('aria-selected', String(n === i)); t.tabIndex = n === i ? 0 : -1; });
    // bề rộng tab nổi: từ vạch ngăn bên trái tới vạch ngăn bên phải; tab cuối thì tới hết mép ngoài của rãnh
    const t = tabs[i], v = this.vien(); this.dir = Math.sign(t.offsetLeft - this.sx.to) || 1; this.sx.to = t.offsetLeft; this.sw.to = t.offsetWidth + (i === tabs.length - 1 ? 2 : 1.5) * v;
    if (quiet) { this.sx.x = this.sx.to; this.sw.x = this.sw.to; this.sx.v = 0; }
    else { this.pending = true; this.up.x = -5 * S(); am('doi_tab'); this.dispatchEvent(new CustomEvent('change', { bubbles: true, detail: { index: i, value: t.dataset.value, label: t.textContent } })); }
  }
  vien() { return parseFloat(getComputedStyle(this.ind).borderLeftWidth) || 0; }
  setup() {
    this.ind = this.$('.ind'); this.tabs = this.$$('button[role=tab]'); this.bar = this.$('.tabs');
    this.sx = new Spring(0, 320, 23); this.sw = new Spring(10, 320, 26); this.up = new Spring(0, 420, 13); this.pending = false; this.dir = 1;
    this.tabs.forEach((t, i) => {
      t.addEventListener('click', () => this.go(i));
      t.addEventListener('keydown', (e) => { const d = { ArrowRight: 1, ArrowLeft: -1, Home: -99, End: 99 }[e.key]; if (!d) return; e.preventDefault(); const n = Math.abs(d) > 1 ? (d < 0 ? 0 : this.tabs.length - 1) : (i + d + this.tabs.length) % this.tabs.length; this.go(n); this.tabs[n].focus(); });
    });
    this.go(+(this.getAttribute('selected') || 0), true);
    new ResizeObserver(() => this.go(this.selected, true)).observe(this.$('.tabs'));
  }
  frame(dt) {
    const sx = this.sx, k = S(), x = sx.step(dt), w = this.sw.step(dt) + Math.min(46 * k, Math.abs(sx.v) * 0.06), u = this.up.step(dt);
    const tx = x - (sx.v < 0 ? 0 : w - this.sw.x);
    this.ind.style.transform = `translate(${tx}px, ${u}px)`; this.ind.style.width = w + 'px';
    // chạm mép ngoài của rãnh thì góc dưới bo theo góc rãnh, không thì vuông (tính theo chỗ đang đứng, nên lúc trượt đi góc đổi đúng lúc rời mép)
    const v = this.vien(), r = parseFloat(getComputedStyle(this.bar).borderTopRightRadius) || 0, trai = tx < 0.5, phai = tx + w - v > this.bar.clientWidth + v - 0.5;
    const bt = (trai ? r : 0) + 'px', bp = (phai ? r : 0) + 'px';
    if (bt !== this._bt) { this._bt = bt; this.ind.style.setProperty('--bt', bt); }
    if (bp !== this._bp) { this._bp = bp; this.ind.style.setProperty('--bp', bp); }
    if (this.pending && Math.abs(x - sx.to) < 3) {   // đã đáp
      this.pending = false; this.up.x = -7 * k; const c = at(this.tabs[this.selected]), dir = this.dir;
      ticks(c.x, c.y - c.h / 2 - 22 * k, { dir: -Math.PI / 2, n: 3, r: 4, len: 15, fan: 0.5, life: 0.5 }); puff(c.x - dir * (c.w / 2 + 12 * k), c.y - 6 * k, { size: 9, n: 4, vx: -dir * 20, vy: -12, life: 0.7 });
      later(90, () => puff(c.x - dir * (c.w / 2 + 20 * k), c.y + 14 * k, { size: 6, n: 3, vx: -dir * 14, life: 0.55 })); lines(c.x - dir * c.w / 2, c.y, { n: 4, dir: dir > 0 ? Math.PI : 0, len: 34, spread: 10 });
    }
  }
}
fx.define('poki-tab', PokiTab);
})();

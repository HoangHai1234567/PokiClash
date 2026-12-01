// <poki-radio> và <poki-danh-dau>: chọn một / đánh dấu của bộ UI PokiClash, chuyển động như radio và checkbox của repo sakuga-vfx (MIT).
// Radio: chấm bật nảy vào, quạt nêm, vạch tốc độ, hai cụm bụi trôi đi, chữ POP!.
// Ô đánh dấu: đánh dấu thì hai lưỡi chém quét quanh ô, mảnh văng, dấu tích tự vẽ, lấp lánh, chữ SKID! chấm lưới; bỏ dấu thì phụt bụi nhỏ.
// Hình: vòng / ô kem viền 6 (thứ bấm được); chấm bật màu #5a9cdd có vân sáp; dấu tích mực; ô có khối mỏng 6 ở đáy. Chữ Pangolin 34.
//
// <poki-radio label="Ngôn ngữ"><option value="vi" selected>Tiếng Việt</option><option value="en">English</option></poki-radio>
// <poki-danh-dau checked>Nhớ lựa chọn</poki-danh-dau>
(() => {
const fx = window.SakugaFX;
const { Spring, later, at, esc, ticks, lines, puff, sfx, slash, shards, kira } = fx;
const am = (k) => window.PokiAm && window.PokiAm.play(k);
let count = 0;

class PokiRadio extends fx.Base {
  static formAssociated = true;
  static fromChildren = true;
  static observedAttributes = ['value', 'disabled'];
  static css = `
    .rad { display: grid; gap: calc(var(--u) * 22); }
    :host([ngang]) .rad { grid-auto-flow: column; justify-content: start; gap: calc(var(--u) * 44); }
    label { display: flex; align-items: center; gap: calc(var(--u) * 18); cursor: pointer; user-select: none; -webkit-user-select: none; font: calc(var(--u) * 34)/1.2 var(--chu-thuong); color: var(--muc); }
    input { position: absolute; opacity: 0; width: 1px; height: 1px; margin: 0; }
    .dot { display: grid; place-items: center; flex: none; width: calc(var(--u) * 54); height: calc(var(--u) * 54); border: var(--v-bam) solid var(--muc); border-radius: 50%; background: var(--kem); will-change: transform; }
    .dot::after { content: ""; width: calc(var(--u) * 28); height: calc(var(--u) * 28); border-radius: 50%; background: var(--sap), var(--bat); outline: var(--v-chi) solid var(--muc); scale: var(--d, 0); }
    input:focus-visible + .dot { outline: calc(var(--u) * 5) solid var(--nhan); outline-offset: calc(var(--u) * 6); }
    :host([disabled]) label { cursor: not-allowed; color: var(--muc3); } :host([disabled]) .dot { background: var(--giay2); }`;
  get value() { return this.rows ? (this.rows.find((r) => r.inp.checked)?.inp.value ?? '') : this.getAttribute('value') || ''; }
  set value(v) { if (!this.rows) { this.setAttribute('value', v); return; } for (const r of this.rows) r.inp.checked = r.inp.value === String(v); this.settle(true); }
  get disabled() { return this.hasAttribute('disabled'); }
  set disabled(v) { this.toggleAttribute('disabled', !!v); }
  attributeChangedCallback(name, _, v) { if (!this.rows) return; if (name === 'value') this.value = v; else for (const r of this.rows) r.inp.disabled = this.disabled; }
  render() {
    const name = 'poki-radio-' + ++count, want = this.getAttribute('value');
    const opts = [...this.querySelectorAll('option')].map((o, i) => ({ v: o.value || String(i), t: o.textContent.trim(), on: want !== null ? (o.value || String(i)) === want : o.selected }));
    if (!opts.length) opts.push({ v: 'a', t: 'Lựa chọn A', on: true }, { v: 'b', t: 'Lựa chọn B', on: false });
    return `<div class="rad" role="radiogroup" part="group" aria-label="${esc(this.getAttribute('label') || 'Lựa chọn')}">${opts.map((o) => `<label part="option"><input type="radio" name="${name}" value="${esc(o.v)}"${o.on ? ' checked' : ''}${this.disabled ? ' disabled' : ''}><span class="dot" part="dot"></span>${esc(o.t)}</label>`).join('')}</div>`;
  }
  settle(quiet) { for (const r of this.rows) { r.s.to = r.inp.checked ? 1 : 0; if (quiet) r.s.x = r.s.to; } this.internals.setFormValue(this.value || null); }
  setup() {
    this.rows = this.$$('label').map((l) => ({ inp: l.querySelector('input'), dot: l.querySelector('.dot'), s: new Spring(0, 520, 14) }));
    this.settle(true);
    for (const r of this.rows) r.inp.addEventListener('change', () => {
      this.settle(); const c = at(r.dot), k = fx.S(); am('chon');
      ticks(c.x, c.y, { dir: -2.3, n: 4, r: 20, len: 15, fan: 0.36, life: 0.5 }); lines(c.x - 26 * k, c.y + 18 * k, { n: 3, dir: 2.6, len: 26, spread: 6 });
      puff(c.x + 26 * k, c.y - 22 * k, { size: 8, n: 3, vx: 16, vy: -14, life: 0.7 }); later(120, () => puff(c.x + 78 * k, c.y + 2 * k, { size: 7, n: 3, vx: 10, vy: -10, life: 0.6 }));
      // repo đặt chữ ở trên phải chấm; ở đây chữ lựa chọn nằm bên phải nên dời sang trên trái để không che chữ
      sfx('pon', c.x - 34 * k, c.y - 62 * k, { size: 76, rot: -0.08, life: 0.8 });
      this.dispatchEvent(new Event('change', { bubbles: true }));
    });
  }
  frame(dt) { for (const r of this.rows) r.dot.style.setProperty('--d', Math.max(0, r.s.step(dt)).toFixed(3)); }
}
fx.define('poki-radio', PokiRadio);

class PokiDanhDau extends fx.Base {
  static delegates = true;
  static formAssociated = true;
  static observedAttributes = ['checked', 'disabled'];
  static css = `
    label { display: flex; align-items: center; gap: calc(var(--u) * 18); cursor: pointer; user-select: none; -webkit-user-select: none; font: calc(var(--u) * 34)/1.2 var(--chu-thuong); color: var(--muc); }
    input { position: absolute; opacity: 0; width: 1px; height: 1px; margin: 0; }
    .box { position: relative; display: grid; place-items: center; flex: none; width: calc(var(--u) * 62); height: calc(var(--u) * 62); border: var(--v-bam) solid var(--muc);
      border-radius: calc(var(--u) * 16) calc(var(--u) * 14) calc(var(--u) * 17) calc(var(--u) * 15); background: var(--kem); box-shadow: inset 0 calc(var(--u) * -6) 0 0 var(--giay3); will-change: transform; }
    svg { width: calc(var(--u) * 46); height: calc(var(--u) * 46); margin-top: calc(var(--u) * -4); fill: none; stroke: var(--muc); stroke-width: 3.4; stroke-linecap: round; stroke-linejoin: round; stroke-dasharray: 30; stroke-dashoffset: 30; overflow: visible;
      transition: stroke-dashoffset .24s cubic-bezier(.2, .9, .3, 1) .08s; }
    input:checked + .box svg { stroke-dashoffset: 0; }
    input:focus-visible + .box { outline: calc(var(--u) * 5) solid var(--nhan); outline-offset: calc(var(--u) * 6); }
    :host([disabled]) label { cursor: not-allowed; color: var(--muc3); } :host([disabled]) .box { background: var(--giay2); }`;
  get checked() { return this.inp ? this.inp.checked : this.hasAttribute('checked'); }
  set checked(v) { if (this.inp) { this.inp.checked = !!v; this.form(); } else this.toggleAttribute('checked', !!v); }
  get disabled() { return this.hasAttribute('disabled'); }
  set disabled(v) { this.toggleAttribute('disabled', !!v); }
  get value() { return this.getAttribute('value') || 'on'; }
  attributeChangedCallback(name) { if (!this.inp) return; if (name === 'checked') this.checked = this.hasAttribute('checked'); else this.inp.disabled = this.disabled; }
  form() { this.internals.setFormValue(this.checked ? this.value : null); }
  render() { return `<label part="label"><input type="checkbox"${this.hasAttribute('checked') ? ' checked' : ''}${this.disabled ? ' disabled' : ''}><span class="box" part="box"><svg viewBox="0 0 20 20" aria-hidden="true"><path d="M3.5 10.5l4.5 4.5 8.5-10"/></svg></span><slot></slot></label>`; }
  setup() {
    const inp = this.inp = this.$('input'), box = this.box = this.$('.box'); this.s = new Spring(1, 600, 13); this.form();
    inp.addEventListener('change', () => {
      this.form(); this.s.x = 0.68; const c = at(box), k = fx.S();
      if (!inp.checked) { am('nut_nhan'); puff(c.x, c.y, { size: 7, n: 3, life: 0.4 }); }
      else {
        am('danh_dau');
        slash(c.x + 8 * k, c.y + 2 * k, { len: 150, ang: -0.42, thick: 13, life: 0.5 }); slash(c.x - 6 * k, c.y + 12 * k, { len: 110, ang: 2.72, thick: 7, life: 0.55 }); lines(c.x - 34 * k, c.y + 26 * k, { n: 6, dir: 2.75, len: 60, spread: 14 });
        shards(c.x, c.y, { n: 6, speed: 190, size: 6, arc: 6.28, grav: 260 }); later(380, () => kira(c.x + 24 * k, c.y - 22 * k, { r: 9 }));
        sfx('zuza', c.x - 26 * k, c.y - 66 * k, { size: 104, rot: -0.12 });   // trên trái ô, không che chữ bên phải
      }
      this.dispatchEvent(new Event('change', { bubbles: true }));
    });
  }
  frame(dt) { const y = this.s.step(dt); this.box.style.transform = Math.abs(y - 1) < 0.001 ? '' : `scale(${y}) rotate(${(1 - y) * 20}deg)`; }
}
fx.define('poki-danh-dau', PokiDanhDau);
})();

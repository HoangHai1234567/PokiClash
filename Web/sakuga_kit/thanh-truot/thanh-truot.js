// <poki-thanh-truot>: thanh trượt của bộ UI PokiClash. Như slider của repo sakuga-vfx (MIT): giá trị nằm trong bong bóng nghiêng theo hướng
// kéo; núm giãn thành giọt nước và trễ trên lò xo. Kéo nhanh thì mây cuộn sau núm, vạch tốc độ, mảnh, chữ WHOOSH!. Thả khi đang nhanh thì
// lưỡi chém bay tiếp về phía trước, sao nổ nhỏ, hai cụm bụi ở lại phía sau. Kéo chậm thì yên.
// Hình: rãnh kem viền 4 (khung chứa), phần đầy màu bật #5a9cdd có vân sáp; núm kem viền 6 (thứ bấm được, núm kéo không có khối);
// bong bóng giá trị chữ Baloo 24 viền 4.
//
// <poki-thanh-truot value="70" label="Nhạc" unit="%"></poki-thanh-truot>; el.value, sự kiện input / change.
(() => {
const fx = window.SakugaFX;
const { Spring, clamp, rnd, later, at, esc, puff, lines, shards, slash, burst, ticks, wob, sfx } = fx;

class PokiThanhTruot extends fx.Base {
  static delegates = true;
  static formAssociated = true;
  static observedAttributes = ['value', 'min', 'max', 'step', 'disabled', 'label', 'unit'];
  static css = `
    :host { margin-top: calc(var(--u) * 50); }
    .sld { position: relative; width: calc(var(--u) * var(--rong, 520)); max-width: 100%; height: calc(var(--u) * 74); }
    .trk { position: absolute; left: 0; right: 0; top: calc(var(--u) * 25); height: calc(var(--u) * 24); border: var(--v-khung) solid var(--muc); border-radius: calc(var(--u) * 12); background: var(--kem); overflow: hidden; }
    .trk i { display: block; height: 100%; width: calc(var(--v, 0) * 100% + var(--u) * 10); max-width: 100%; background: var(--sap), var(--bat); }
    .th { position: absolute; top: calc(var(--u) * 14); left: 0; width: calc(var(--u) * 46); height: calc(var(--u) * 46); border-radius: 50%; background: var(--kem); border: var(--v-bam) solid var(--muc); will-change: transform; }
    .val { position: absolute; top: calc(var(--u) * -50); left: calc(var(--u) * -14); min-width: calc(var(--u) * 74); padding: calc(var(--u) * 6) calc(var(--u) * 8) calc(var(--u) * 3); border: var(--v-khung) solid var(--muc);
      border-radius: calc(var(--u) * 14); background: var(--kem); text-align: center; font: 800 calc(var(--u) * 24)/1 var(--chu-tieu-de); color: var(--muc); white-space: nowrap; transform-origin: 50% 160%; will-change: transform; }
    .val::after { content: ""; position: absolute; left: 50%; top: 100%; margin-left: calc(var(--u) * -8); border: calc(var(--u) * 8) solid transparent; border-top: calc(var(--u) * 11) solid var(--muc); }
    input { position: absolute; inset: calc(var(--u) * -12) 0; width: 100%; height: calc(100% + var(--u) * 24); margin: 0; opacity: 0; cursor: ew-resize; }
    input:disabled { cursor: not-allowed; } :host([disabled]) .sld { filter: grayscale(.85); }
    .sld:has(input:focus-visible) { outline: calc(var(--u) * 5) solid var(--nhan); outline-offset: calc(var(--u) * 10); border-radius: 8px; }`;
  get value() { return this.r ? this.r.value : this.getAttribute('value') || '50'; }
  set value(v) { if (this.r) { this.r.value = v; this.sync(); } else this.setAttribute('value', v); }
  get disabled() { return this.hasAttribute('disabled'); }
  set disabled(v) { this.toggleAttribute('disabled', !!v); }
  attributeChangedCallback(name, _, v) {
    if (!this.r) return;
    if (name === 'value') { this.r.value = v; this.sync(); }
    else if (name === 'label') this.r.setAttribute('aria-label', v || 'Thanh trượt');
    else if (name === 'disabled') this.r.disabled = this.disabled;
    else if (name === 'unit') this.sync();
    else { if (v === null) this.r.removeAttribute(name); else this.r.setAttribute(name, v); this.sync(); }
  }
  render() {
    const a = (n, d) => esc(this.getAttribute(n) ?? d); if (this.hasAttribute('rong')) this.style.setProperty('--rong', +this.getAttribute('rong'));
    return `<div class="sld" part="slider"><div class="trk"><i></i></div><span class="val" aria-hidden="true"></span><span class="th" part="thumb"></span>
      <input type="range" min="${a('min', 0)}" max="${a('max', 100)}" step="${a('step', 1)}" value="${a('value', 50)}" aria-label="${a('label', 'Thanh trượt')}"${this.disabled ? ' disabled' : ''}></div>`;
  }
  frac() { const r = this.r, lo = +r.min || 0, hi = r.max === '' ? 100 : +r.max; return hi > lo ? (+r.value - lo) / (hi - lo) : 0; }
  sync() { this.s.to = this.frac(); this.val.textContent = this.r.value + (this.getAttribute('unit') ?? '%'); this.internals.setFormValue(this.r.value); }
  setup() {
    const box = this.box = this.$('.sld'), r = this.r = this.$('input'); this.th = this.$('.th'); this.val = this.$('.val');
    this.s = new Spring(0, 420, 30); this.sync(); this.s.x = this.s.to; this.acc = 0; this.peak = 0; this.said = 0; this.t = 0;
    r.addEventListener('input', () => this.sync());
    r.addEventListener('change', () => {
      const c = at(this.th), dir = Math.sign(this.peak) || 1, k = fx.S();
      if (Math.abs(this.peak) > 1.3) { slash(c.x + dir * 34 * k, c.y, { len: 150, ang: dir > 0 ? 0 : Math.PI, thick: 12, life: 0.5, col: fx.P.water }); burst(c.x + dir * 4 * k, c.y, { r: 24, spikes: 11, life: 0.28 }); shards(c.x + dir * 10 * k, c.y, { n: 4, size: 4, dir: dir > 0 ? 0 : Math.PI, arc: 2.4 }); ticks(c.x + dir * 52 * k, c.y - 30 * k, { dir: dir > 0 ? -0.6 : -2.5, n: 3, r: 4, len: 10 });
        later(520, () => { puff(c.x - dir * 60 * k, c.y - 34 * k, { size: 11, n: 4, vy: -10, life: 0.8 }); puff(c.x - dir * 22 * k, c.y - 22 * k, { size: 6, n: 3, vy: -8, life: 0.6 }); wob(c.x - dir * 82 * k, c.y - 34 * k, { dir: -1, r: 9 }); }); }
      if (this.frac() >= 1 || this.frac() <= 0) shards(c.x, c.y, { n: 5, dir: dir > 0 ? Math.PI : 0, arc: 2 });
      this.peak = 0; this.dispatchEvent(new Event('change', { bubbles: true }));
    });
  }
  frame(dt) {
    this.t += dt; const thw = this.th.offsetWidth, W = this.box.clientWidth - thw, x = this.s.step(dt), v = this.s.v, st = 1 + Math.min(1.5, Math.abs(v) * 0.3), k = fx.S();
    this.th.style.transformOrigin = v > 0 ? '100% 50%' : '0 50%'; this.th.style.transform = `translateX(${x * W}px) scale(${st}, ${1 / Math.sqrt(st)})`;
    this.val.style.transform = `translateX(${x * W - (this.val.offsetWidth - thw * 1.6) / 2}px) rotate(${clamp(-v * 5, -14, 14)}deg)`; this.box.style.setProperty('--v', clamp(x));
    if (Math.abs(v) > Math.abs(this.peak)) this.peak = v; else this.peak *= 0.96;
    if (Math.abs(v) > 0.35) {   // nhanh: mây cuộn sau núm, vạch tốc độ, mảnh
      this.acc += dt * Math.abs(v) * 20; const c = at(this.th), dir = Math.sign(v), big = Math.min(1, Math.abs(v) / 2.4);
      while (this.acc > 1) { this.acc -= 1; puff(c.x - dir * rnd(14, 30) * k, c.y - (rnd(2, 12) + big * 8) * k, { size: rnd(6, 9) + big * 9, n: 4, vx: -dir * rnd(26, 70), vy: -rnd(22, 58) * (0.5 + big), life: rnd(0.7, 1.15) });
        lines(c.x - dir * 16 * k, c.y + rnd(-4, 12) * k, { n: 1, dir: dir > 0 ? Math.PI : 0, len: 50 + big * 50, spread: 2, life: 0.24 }); if (Math.random() < 0.3) shards(c.x - dir * 20 * k, c.y + 6 * k, { n: 1, size: 3.5, speed: 120, dir: dir > 0 ? Math.PI + 0.5 : -0.5, arc: 1 }); }
      if (Math.abs(v) > 1.5 && this.t - this.said > 1.1) { this.said = this.t; sfx('shu', c.x - dir * 6 * k, c.y - 78 * k, { size: 104, life: 0.75, rot: -0.16 }); }
    }
  }
}
fx.define('poki-thanh-truot', PokiThanhTruot);
})();

// <poki-cong-tac>: công tắc của bộ UI PokiClash. Như toggle của repo sakuga-vfx (MIT): cú lật là một đoạn vẽ tay 43 khung, không phải mô
// phỏng. Bật: núm lướt sang kéo vệt rách, đập vào đầu rãnh, tung vương miện nước, rãnh ngập nước, sóng sánh rồi lắng có lấp lánh.
// Tắt: phát ngược đoạn lướt. 30 khung / giây. Khung đã đổi màu theo game (Assets/03 Art/Baked/Sakuga/cong_tac_khung.png: mực nâu,
// rãnh giấy sẫm, nước xanh #5a9cdd, chữ CLICK! cam).
// Cỡ: nút 173 × 86 đơn vị (repo 108 × 54 px × 1,6); tranh 240 × 260 tràn ra ngoài nút (vương miện nước bắn lên trên), không bắt chạm.
//
// <poki-cong-tac checked label="Âm thanh"></poki-cong-tac>; el.checked, sự kiện change.
(() => {
const ROOT = new URL('..', document.currentScript.src).href;
const fx = window.SakugaFX;
const N = 43, FPS = 30, FW = 300, FH = 325, COLS = 8;
const ON = Array.from({ length: N }, (_, i) => i), OFF = [11, 10, 9, 8, 7, 6, 5, 4, 3, 2, 1, 0];
let sheet = null;
const getSheet = () => sheet || (sheet = Object.assign(new Image(), { src: ROOT + 'assets/khung/cong_tac_khung.png' }));
const am = (k) => window.PokiAm && window.PokiAm.play(k);

class PokiCongTac extends fx.Base {
  static delegates = true;
  static formAssociated = true;
  static observedAttributes = ['checked', 'disabled', 'label'];
  static css = `
    :host { width: calc(var(--u) * 173); height: calc(var(--u) * 86); }
    .tog { position: relative; display: block; width: 100%; height: 100%; padding: 0; border: 0; border-radius: calc(var(--u) * 43); background: none; cursor: pointer; }
    :host([disabled]) .tog { cursor: not-allowed; filter: grayscale(.85) brightness(1.04); }
    canvas { position: absolute; left: 50%; top: 50%; width: calc(var(--u) * 240); height: calc(var(--u) * 260); margin: calc(var(--u) * -185) 0 0 calc(var(--u) * -120); pointer-events: none; }`;
  get checked() { return this.hasAttribute('checked'); }
  set checked(v) { this.toggleAttribute('checked', !!v); }
  get disabled() { return this.hasAttribute('disabled'); }
  set disabled(v) { this.toggleAttribute('disabled', !!v); }
  get value() { return this.getAttribute('value') || 'on'; }
  attributeChangedCallback(name) {
    if (!this.b) return;
    if (name === 'checked') { const on = this.checked; this.b.setAttribute('aria-checked', String(on)); if (!this.flipping) { this.seq = [on ? N - 1 : 0]; this.pos = 0; } this.form(); }
    if (name === 'label') this.b.setAttribute('aria-label', this.getAttribute('label') || 'Công tắc');
  }
  form() { this.internals.setFormValue(this.checked ? this.value : null); }
  render() {
    return `<button class="tog" type="button" role="switch" part="switch" aria-checked="${this.checked}" aria-label="${fx.esc(this.getAttribute('label') || 'Công tắc')}"><canvas width="${FW}" height="${FH}" aria-hidden="true"></canvas></button>`;
  }
  setup() {
    this.b = this.$('.tog'); this.c = this.$('canvas').getContext('2d');
    this.seq = [this.checked ? N - 1 : 0]; this.pos = 0; this.acc = 0; this.shown = -1;
    this.lac = new fx.Spring(0, 900, 14);
    const img = getSheet(); if (!img.complete) img.addEventListener('load', () => this.draw(this.cur()), { once: true });
    this.b.addEventListener('click', () => this.flip());
    this.form();
  }
  flip() {
    if (this.disabled) { this.lac.v += (this.lac.x > 0 ? -1 : 1) * 520 * fx.S(); am('nut_tat'); return; }
    const on = !this.checked; am('cong_tac');
    this.flipping = true; this.checked = on; this.flipping = false;
    this.seq = on ? ON : OFF; this.pos = fx.calm ? this.seq.length - 1 : 0; this.acc = 0; this.draw(this.cur());
    this.dispatchEvent(new Event('change', { bubbles: true }));
  }
  cur() { return this.seq[Math.min(this.seq.length - 1, this.pos)]; }
  draw(i) {
    const img = getSheet(); if (!img.complete || !img.naturalWidth) return;
    this.c.clearRect(0, 0, FW, FH); this.c.drawImage(img, (i % COLS) * FW, Math.floor(i / COLS) * FH, FW, FH, 0, 0, FW, FH); this.shown = i;
  }
  frame(dt) {
    if (this.pos < this.seq.length - 1) { this.acc += dt * FPS; while (this.acc >= 1 && this.pos < this.seq.length - 1) { this.acc -= 1; this.pos++; } }
    if (this.cur() !== this.shown) this.draw(this.cur());
    const l = this.lac.step(dt); this.b.style.translate = Math.abs(l) > 0.05 || Math.abs(this.lac.v) > 0.5 ? `${l.toFixed(2)}px 0` : '';
  }
}
fx.define('poki-cong-tac', PokiCongTac);
})();

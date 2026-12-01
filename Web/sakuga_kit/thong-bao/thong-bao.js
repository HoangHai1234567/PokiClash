// <poki-thong-bao> và <poki-goi-y>: thông báo và gợi ý của bộ UI PokiClash, chuyển động như toast và tooltip của repo sakuga-vfx (MIT).
// Thông báo: tờ giấy nhớ vàng có vân sáp, băng keo hồng, viền 4. Lao vào từ trái thành vệt nhoè có vạch tốc độ, đáp trong đám bụi với chữ
// SKID!, vạch rung, rồi sau 2,6 giây rời đi bằng cách co nhỏ. Chạm vào thì đi luôn.
// Gợi ý: bóng thoại kem viền 4 bật ra từ nút như lò xo, bụi hai bên, vòng trên nút, chữ CLICK!. Hiện khi rê chuột, khi focus, khi chạm;
// Escape đóng. Nút mặc định là <poki-nut tron> "?" cỡ tí (cần nut.js), hoặc bọc bất kỳ thứ gì.
//
// <poki-thong-bao icon="check"></poki-thong-bao>; el.show('Đã lưu!')
// <poki-goi-y text="Hệ Thủy khắc hệ Hỏa"></poki-goi-y>
(() => {
const ROOT = new URL('..', document.currentScript.src).href;
const fx = window.SakugaFX;
const { Spring, rnd, later, at, esc, lines, puff, shards, ticks, sfx, wob, ring } = fx;
const am = (k) => window.PokiAm && window.PokiAm.play(k);

class PokiThongBao extends fx.Base {
  static css = `
    :host { width: calc(var(--u) * 460); height: calc(var(--u) * 104); }
    .tb { position: absolute; left: 0; bottom: 0; display: flex; align-items: center; gap: calc(var(--u) * 18); width: calc(var(--u) * 460); min-height: calc(var(--u) * 104);
      padding: calc(var(--u) * 14) calc(var(--u) * 24); border: var(--v-khung) solid var(--muc); border-radius: calc(var(--u) * 10) calc(var(--u) * 12) calc(var(--u) * 9) calc(var(--u) * 11);
      background: var(--sap), #fbe38b; font: calc(var(--u) * 32)/1.25 var(--chu-thuong); color: var(--muc); visibility: hidden; cursor: pointer; will-change: transform; }
    .tb.on { visibility: visible; }
    .keo { position: absolute; left: 50%; top: calc(var(--u) * -20); width: calc(var(--u) * 120); height: calc(var(--u) * 34); margin-left: calc(var(--u) * -60); background: var(--keo-hong); transform: rotate(-4deg);
      clip-path: polygon(0 10%, 4% 0, 96% 6%, 100% 18%, 97% 40%, 100% 62%, 97% 84%, 100% 100%, 4% 94%, 0 80%, 3% 56%, 0 34%); }
    img { flex: none; width: calc(var(--u) * 60); height: calc(var(--u) * 60); object-fit: contain; }
    .msg { overflow: hidden; text-overflow: ellipsis; }`;
  get open() { return this.state > 0 && this.state < 3; }
  render() {
    const icon = this.getAttribute('icon') || 'check';
    return `<div class="tb" part="thong-bao"><span class="keo"></span><img alt="" src="${ROOT}assets/icon/${esc(icon)}.png"><span class="msg" role="status"></span></div>`;
  }
  setup() {
    this.tb = this.$('.tb'); this.msg = this.$('.msg'); this.sx = new Spring(-280, 280, 18); this.ss = new Spring(1, 420, 26); this.state = 0; this.at0 = 0; this.t = 0;
    this.tb.addEventListener('click', () => this.hide());
  }
  show(text, icon) {
    if (!this.tb) return; this.msg.textContent = text ?? this.getAttribute('message') ?? 'Đã lưu!'; if (icon) this.$('img').src = ROOT + 'assets/icon/' + icon + '.png';
    const k = fx.S(); this.tb.classList.add('on'); this.sx.x = -280 * k; this.sx.v = 1000 * k; this.sx.to = 0; this.ss.x = 1; this.ss.to = 1; this.ss.k = 420; this.state = 1;
    if (fx.calm) { this.sx.x = 0; this.sx.v = 0; }
  }
  hide() { if (!this.open) return; this.state = 3; this.ss.to = 0; this.ss.k = 500; const c = at(this.tb); puff(c.x, c.y, { size: 9, n: 4, life: 0.5 }); }
  frame(dt) {
    this.t += dt; if (!this.state) return; const k = fx.S(), x = this.sx.step(dt), sc = this.ss.step(dt), st = 1 + Math.min(1.5, Math.abs(this.sx.v / k) * 0.0017);
    this.tb.style.transform = `translateX(${x}px) rotate(-1.5deg) scale(${st * sc}, ${sc / Math.sqrt(st)})`;
    if (this.state === 1) { const c = at(this.tb); if (Math.random() < 0.8) lines(c.x - c.w / 2 - 6 * k, c.y + rnd(-14, 14) * k, { n: 1, dir: Math.PI, len: 80, spread: 2, life: 0.22 });
      if (x > -10 * k) { this.state = 2; this.at0 = this.t; am('thong_bao');   // đáp
        lines(c.x - c.w / 2 - 4 * k, c.y, { n: 9, dir: Math.PI, len: 70, spread: 18, life: 0.4 }); for (const u of [-0.5, -0.36, -0.2]) puff(c.x + c.w * u, c.y + c.h / 2 + 4 * k, { size: rnd(8, 12), n: 4, vx: -rnd(10, 30), vy: -8, life: rnd(0.7, 1) });
        puff(c.x + c.w / 2 + 8 * k, c.y + 10 * k, { size: 7, n: 3, vx: 20, life: 0.6 }); shards(c.x - c.w / 2, c.y + 12 * k, { n: 4, size: 4, dir: Math.PI + 0.5, arc: 1.6 }); ticks(c.x + 30 * k, c.y + c.h / 2 + 12 * k, { dir: 0.5, n: 2, r: 4, len: 16 });
        sfx('zuza', c.x - 34 * k, c.y - c.h / 2 - 40 * k, { size: 124, rot: -0.1 }); wob(c.x + c.w / 2 + 6 * k, c.y, { dir: 1 }); } }
    else if (this.state === 2 && this.t - this.at0 > (+this.getAttribute('duration') || 2.6)) this.hide();
    else if (this.state === 3 && (sc < 0.03 || fx.calm)) { this.state = 0; this.tb.classList.remove('on'); this.tb.style.transform = ''; }
  }
}
fx.define('poki-thong-bao', PokiThongBao);

class PokiGoiY extends fx.Base {
  static observedAttributes = ['text'];
  static css = `
    :host { display: inline-block; position: relative; }
    .tip { position: absolute; z-index: 5; left: 50%; bottom: calc(100% + var(--u) * 26); width: max-content; max-width: calc(var(--u) * 440); min-width: calc(var(--u) * 200);
      padding: calc(var(--u) * 18) calc(var(--u) * 24) calc(var(--u) * 14); border: var(--v-khung) solid var(--muc); border-radius: calc(var(--u) * 22); background: var(--kem);
      font: calc(var(--u) * 30)/1.3 var(--chu-thuong); color: var(--muc); text-align: center; translate: -50% 0; transform-origin: 50% 120%; transform: scale(0); will-change: transform; pointer-events: none; }
    .tip::after { content: ""; position: absolute; left: 50%; top: 100%; margin-left: calc(var(--u) * -15); border: calc(var(--u) * 15) solid transparent; border-top: calc(var(--u) * 20) solid var(--muc); }
    .tip::before { content: ""; position: absolute; left: 50%; top: calc(100% - var(--u) * 7); margin-left: calc(var(--u) * -10); border: calc(var(--u) * 10) solid transparent; border-top: calc(var(--u) * 14) solid var(--kem); z-index: 1; }
    .kich { display: inline-block; }`;
  get open() { return !!this.isOpen; }
  attributeChangedCallback(_, __, v) { if (this.tip) this.tip.textContent = v || ''; }
  render() { return `<div class="tip" role="tooltip" part="tip">${esc(this.getAttribute('text') || 'Gợi ý')}</div><span class="kich"><slot><poki-nut tron mau="giay" co="ti">?</poki-nut></slot></span>`; }
  setup() {
    const b = this.b = this.$('.kich'); this.tip = this.$('.tip'); this.s = new Spring(0, 460, 15); this.isOpen = false;
    b.addEventListener('pointerenter', (e) => { if (e.pointerType === 'mouse') this.show(true); }); b.addEventListener('pointerleave', (e) => { if (e.pointerType === 'mouse') this.show(false); });
    b.addEventListener('click', () => this.show(!this.isOpen || this.hoverOpen)); this.hoverOpen = false;
    addEventListener('keydown', (e) => { if (e.key === 'Escape') this.show(false); });
    document.addEventListener('pointerdown', (e) => { if (this.isOpen && !e.composedPath().includes(this)) this.show(false); });
  }
  show(on = true) {
    if (on === this.isOpen) { this.hoverOpen = false; return; } this.isOpen = on; this.hoverOpen = on; this.s.to = on ? 1 : 0; this.s.d = on ? 15 : 34; if (!on) return;
    later(120, () => { if (!this.isOpen) return; const c = at(this.tip), q = at(this.b), k = fx.S();
      puff(c.x - c.w / 2 - 8 * k, c.y - 12 * k, { size: 8, n: 4, vx: -14, vy: -10, life: 0.8 }); puff(c.x + c.w / 2 + 10 * k, c.y + 12 * k, { size: 8, n: 4, vx: 14, vy: -6, life: 0.8 }); puff(c.x - c.w / 2 - 4 * k, c.y + 22 * k, { size: 5, n: 3, vx: -10, life: 0.6 });
      ticks(c.x + c.w / 2 - 2 * k, c.y - c.h / 2 - 6 * k, { dir: -1.0, n: 3, r: 5, len: 16, fan: 0.36, life: 0.5 }); ring(q.x, q.y - q.h / 2 - 3 * k, { rx: 22, ry: 5, life: 0.5, w: 3 }); sfx('kachi', c.x + 6 * k, c.y - c.h / 2 - 34 * k, { size: 96, rot: -0.08, life: 0.8 }); });
  }
  hide() { this.show(false); }
  frame(dt) { const y = Math.max(0, this.s.step(dt)); this.tip.style.transform = `scale(${y}) rotate(${(1 - y) * -10}deg)`; }
}
fx.define('poki-goi-y', PokiGoiY);
})();

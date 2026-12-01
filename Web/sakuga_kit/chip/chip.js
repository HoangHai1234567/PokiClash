// <poki-chip> và <poki-cap>: chip tài nguyên và huy hiệu cấp của bộ UI PokiClash (thanh trên).
// Chip: viên giấy kem viền 4 (khung chứa, không khối), icon sticker to lấn ra mép trái, số Baloo 36. Nhận thêm: số đếm chạy rồi chip nảy
// trên lò xo, chữ "+n" bay lên rồi co nhỏ đi (không mờ dần). Nút "+" (mua thêm) là <poki-nut tron> cỡ tí ở mép phải.
// Huy hiệu cấp: vòng XP (cung màu tím XP có vân sáp trên rãnh giấy sẫm), lõi kem, số cấp. Thêm XP: cung chạy trên lò xo; đầy thì lên cấp:
// số nảy, sao nổ sau huy hiệu, mảnh, lấp lánh, BAM! (cùng tiếng nút chính).
// Cần nut.js nếu dùng nút "+".
//
// <poki-chip icon="ball" so="1250" cong></poki-chip>; el.them(n)
// <poki-cap so="12" xp="0.4"></poki-cap>; el.them(0.3)
(() => {
const ROOT = new URL('..', document.currentScript.src).href;
const fx = window.SakugaFX;
const { Spring, clamp, at, esc, burst, shards, kira, sfx, ticks, puff, later, withScale } = fx;
const am = (k) => window.PokiAm && window.PokiAm.play(k);
const so = (n) => Math.round(n).toLocaleString('vi-VN');

class PokiChip extends fx.Base {
  static css = `
    :host { display: inline-block; margin-left: calc(var(--u) * 26); }
    .chip { position: relative; display: inline-flex; align-items: center; justify-content: center; height: calc(var(--u) * 64); min-width: calc(var(--u) * 210);
      padding: calc(var(--u) * 4) calc(var(--u) * 28) 0 calc(var(--u) * 72); background: var(--kem); border: var(--v-khung) solid var(--muc); border-radius: 999px;
      font: 800 calc(var(--u) * 36)/1 var(--chu-tieu-de); color: var(--muc); white-space: nowrap; will-change: transform; }
    :host([cong]) .chip { padding-right: calc(var(--u) * 56); }
    .ic { position: absolute; left: calc(var(--u) * -26); top: 50%; width: calc(var(--u) * 88); height: calc(var(--u) * 88); margin-top: calc(var(--u) * -44); object-fit: contain; pointer-events: none; }
    poki-nut { position: absolute; right: calc(var(--u) * -26); top: 50%; margin-top: calc(var(--u) * -30); }
    .bay { position: absolute; left: 50%; top: 0; font: 800 calc(var(--u) * 34)/1 var(--chu-tieu-de); color: #fff; -webkit-text-stroke: calc(var(--u) * 8) var(--muc); paint-order: stroke fill;
      white-space: nowrap; pointer-events: none; will-change: transform; }`;
  render() {
    this.val = +(this.getAttribute('so') || 0); const icon = this.getAttribute('icon') || 'ball';
    return `<span class="chip" part="chip"><img class="ic" alt="" src="${ROOT}assets/icon/${esc(icon)}.png"><span class="so">${so(this.val)}</span>`
      + `${this.hasAttribute('cong') ? '<poki-nut tron mau="la" co="ti">+</poki-nut>' : ''}</span>`;
  }
  setup() { this.chip = this.$('.chip'); this.soEl = this.$('.so'); this.n = new Spring(this.val, 70, 16); this.pop = new Spring(1, 500, 13); this.bays = []; this.wasMoving = false; }
  them(d) {
    this.val += d; this.n.to = this.val;
    const b = document.createElement('span'); b.className = 'bay'; b.textContent = (d >= 0 ? '+' : '−') + so(Math.abs(d)); this.chip.append(b);
    this.bays.push({ el: b, t: 0, s: new Spring(0.3, 420, 14) }); this.bays[this.bays.length - 1].s.to = 1;
  }
  frame(dt) {
    const v = this.n.step(dt), moving = Math.abs(v - this.n.to) > 0.5 || Math.abs(this.n.v) > 1;
    this.soEl.textContent = so(moving ? v : this.n.to);
    if (this.wasMoving && !moving) { this.pop.x = 1.18; const c = at(this.chip, 0.62, 0.5); ticks(c.x, c.y - c.h / 2 - 6 * fx.S(), { dir: -Math.PI / 2, n: 3, r: 4, len: 12, fan: 0.5, life: 0.4 }); }   // đếm xong thì nảy
    this.wasMoving = moving;
    const p = this.pop.step(dt); this.chip.style.transform = Math.abs(p - 1) < 0.001 ? '' : `scale(${p})`;
    for (const q of this.bays) {   // "+n" bay lên rồi co nhỏ đi
      q.t += dt; const s = q.s.step(dt) * (q.t > 0.7 ? Math.max(0, 1 - (q.t - 0.7) / 0.25) : 1);
      q.el.style.transform = `translate(-50%, ${(-30 - Math.min(1, q.t / 0.6) * 60) * fx.U()}px) scale(${Math.max(0, s)})`;
    }
    this.bays = this.bays.filter((q) => { if (q.t > 0.95) { q.el.remove(); return false; } return true; });
  }
}
fx.define('poki-chip', PokiChip);

class PokiCap extends fx.Base {
  static css = `
    :host { display: inline-block; }
    .cap { position: relative; width: calc(var(--u) * 132); height: calc(var(--u) * 132); border: var(--v-khung) solid var(--muc); border-radius: 50%;
      background: var(--sap), conic-gradient(#b783e6 calc(var(--xp, 0) * 360deg), var(--giay2) 0); will-change: transform; }
    .loi { position: absolute; inset: calc(var(--u) * 16); display: flex; flex-direction: column; align-items: center; justify-content: center; border: var(--v-khung) solid var(--muc); border-radius: 50%; background: var(--kem); }
    .loi small { font: 700 calc(var(--u) * 20)/1 var(--chu-tieu-de); color: var(--muc2); margin-bottom: calc(var(--u) * -2); }
    .so { font: 800 calc(var(--u) * 46)/1 var(--chu-tieu-de); color: var(--muc); will-change: transform; }`;
  render() {
    this.lv = +(this.getAttribute('so') || 1); this.xp0 = clamp(+(this.getAttribute('xp') || 0));
    return `<div class="cap" part="cap" role="img" aria-label="Cấp ${this.lv}"><div class="loi"><small>Cấp</small><span class="so">${this.lv}</span></div></div>`;
  }
  setup() { this.cap = this.$('.cap'); this.soEl = this.$('.so'); this.back = this.backLayer(); this.x = new Spring(this.xp0, 90, 15); this.du = 0; this.pop = new Spring(1, 520, 12); }
  // thêm XP (phần của một cấp); đầy thì lên cấp, phần dư chạy tiếp
  them(d) { const t = this.x.to + d; if (t >= 1) { this.x.to = 1; this.du += t - 1; } else this.x.to = t; }
  lenCap() {
    this.lv++; this.soEl.textContent = this.lv; this.cap.setAttribute('aria-label', 'Cấp ' + this.lv); this.pop.x = 1.6; const c = at(this.cap), k = fx.S();
    am('nut_chinh'); burst(c.x, c.y, { r: 70, spikes: 15, life: 0.48, layer: this.back }); shards(c.x, c.y, { n: 9, speed: 230, size: 7, life: 0.9, arc: 6.28, grav: 300 });
    sfx('don', c.x + 20 * k, c.y - c.h / 2 - 46 * k, { size: 130, rot: -0.12, life: 1.05 });   // trên đỉnh huy hiệu, không che số cấp later(300, () => kira(c.x + 40 * k, c.y - 30 * k, { r: 12 }));
    puff(c.x - c.w / 2 - 6 * k, c.y + 20 * k, { size: 10, n: 4, vx: -30, life: 0.8 }); puff(c.x + c.w / 2 + 6 * k, c.y + 20 * k, { size: 10, n: 4, vx: 30, life: 0.8 });
    this.x.x = 0; this.x.v = 0; this.x.to = Math.min(0.999, this.du); this.du = 0;
  }
  frame(dt) {
    const x = this.x.step(dt); this.cap.style.setProperty('--xp', clamp(x).toFixed(4));
    if (this.x.to >= 1 && x >= 0.995) this.lenCap();
    const p = this.pop.step(dt); this.soEl.style.transform = Math.abs(p - 1) < 0.001 ? '' : `scale(${p}) rotate(${(1 - p) * 12}deg)`;
  }
}
fx.define('poki-cap', PokiCap);
})();

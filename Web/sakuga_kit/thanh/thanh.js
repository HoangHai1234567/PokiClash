// <poki-tien-do> và <poki-thanh>: thanh của bộ UI PokiClash.
// <poki-tien-do>: thanh tiến độ như progress của repo sakuga-vfx (MIT). Mây giông cưỡi trên mép đầy, to dần theo tiến độ, bị kéo lùi khi
// tăng vọt; mây vụn xé ra phía sau, vạch tốc độ; sỏi trên đường đất nhấc lên khi mép đi qua; chữ RUMBLE khi đang chạy. Đầy: sao nổ sau
// thanh, BAM!, dấu tích, hai cụm mây nhỏ ở lại trên đất. Bỏ hai vệt sáng trắng và bóng lệch của repo (UI không ánh sáng, không bóng).
// <poki-thanh>: thanh chỉ số trong trận (máu, mana, nộ, XP): rãnh kem viền 4, phần đầy có vân sáp. Mất máu: phần đầy lùi nhanh, vệt vàng
// đứng lại 0,35 giây rồi lùi theo; thanh lắc nhẹ. Hồi: phần đầy lên trên lò xo, lấp lánh ở mép. Lúc nghỉ đứng yên.
//
// <poki-tien-do mau="la" label="Đang tải" demo></poki-tien-do>; el.set(0..1), sự kiện sakuga:done
// <poki-thanh loai="mau|mana|no|xp" value="0.8" so="820/1000"></poki-thanh>; el.set(0..1, chữ)
(() => {
const fx = window.SakugaFX;
const { Spring, clamp, lerp, rnd, at, esc, persist, blob, shape, puff, lines, ticks, burst, shards, sfx, kira, withScale, later } = fx;
const am = (k) => window.PokiAm && window.PokiAm.play(k);
const LOBES = [[0, -0.95, 1], [0.78, -0.55, 0.74], [-0.72, -0.78, 0.72], [0.36, -1.7, 0.7], [-0.4, -1.62, 0.62], [1.1, -1.32, 0.52], [-1.18, -0.28, 0.52], [0.62, 0.3, 0.5], [-0.86, 0.5, 0.52], [-1.5, 0.82, 0.38], [-2.05, 1.0, 0.24], [0.16, 0.72, 0.4]];
const MAU = { la: 'var(--la)', bat: 'var(--bat)', tim: 'var(--tim)', cam: 'var(--cam)', vang: 'var(--vang)' };

class PokiTienDo extends fx.Base {
  static observedAttributes = ['value', 'label'];
  static css = `
    :host { display: block; width: calc(var(--u) * var(--rong, 520)); max-width: 100%; }
    .prog { position: relative; padding-top: calc(var(--u) * 112); }
    :host([demo]) .prog { cursor: pointer; }
    .bar { position: relative; height: calc(var(--u) * 60); border: var(--v-khung) solid var(--muc); border-radius: calc(var(--u) * 30); background: var(--kem); overflow: hidden; }
    .bar i { position: relative; display: block; height: 100%; width: calc(var(--v, 0) * 100%); background: var(--sap), var(--mau); }
    .pct { display: table; margin: calc(var(--u) * 100) auto 0; padding: calc(var(--u) * 7) calc(var(--u) * 20) calc(var(--u) * 3); border: var(--v-khung) solid var(--muc); background: var(--kem);
      transform: skewX(-12deg); font: 800 calc(var(--u) * 32)/1.1 var(--chu-tieu-de); color: var(--muc); white-space: nowrap; will-change: transform; }`;
  get value() { return this.goal; }
  get done() { return !!this.doneAt; }
  attributeChangedCallback(name, _, v) { if (!this.box) return; if (name === 'value') this.set(v === null ? 0 : +v); else this.box.setAttribute('aria-label', v || 'Đang tải'); }
  render() {
    this.style.setProperty('--mau', MAU[this.getAttribute('mau')] || MAU.la); if (this.hasAttribute('rong')) this.style.setProperty('--rong', +this.getAttribute('rong'));
    return `<div class="prog" role="progressbar" part="progress" aria-label="${esc(this.getAttribute('label') || 'Đang tải')}" aria-valuemin="0" aria-valuemax="100" aria-valuenow="0"><div class="bar" part="bar"><i></i></div><span class="pct" part="label">0%</span></div>`;
  }
  set(n, instant) {
    n = clamp(+n || 0); if (this.doneAt && n >= 1) return;
    if (n < this.p - 0.001 || instant) { if (n < this.p) this.clear(); this.p = n; }
    this.goal = n;
  }
  reset() { this.clear(); this.p = 0; this.goal = 0; }
  clear() { this.doneAt = 0; this.said = false; }
  setup() {
    this.box = this.$('.prog'); this.bar = this.$('.bar'); this.pct = this.$('.pct'); this.back = this.backLayer();
    this.p = 0; this.goal = clamp(+this.getAttribute('value') || 0); this.doneAt = 0; this.said = false; this.t = 0; this.acc = 0; this.spd = 0; this.lastPct = ''; this.vis = false;
    this.lobes = LOBES.map(([x, y, r], i) => ({ x, y, r, ph: rnd(6.28), w: rnd(1.4, 2.6), i }));
    this.peb = [0.14, 0.31, 0.5, 0.69, 0.87].map((u) => ({ u, s: rnd(3.4, 5.6), ph: rnd(6.28), rot: rnd(-0.5, 0.5), lift: new Spring(0, 70, 7), pts: [[-1, 0.4], [-0.5, -0.8], [0.5, -1], [1, 0.1], [0.3, 0.9]].map(([x, y]) => [x * rnd(0.8, 1.2), y * rnd(0.8, 1.2)]) }));
    this.size = new Spring(0, 90, 13); this.lag = new Spring(0, 120, 16); this.ck = new Spring(0, 260, 13); this.tag = new Spring(1, 500, 13); this.rest = new Spring(0, 160, 14);
    this.box.addEventListener('click', () => { if (this.hasAttribute('demo')) this.reset(); });
  }
  // lớp vẽ liên tục: chỗ thanh đổi mỗi khung nên không phóng quanh một gốc cố định; tự nhân k cho mọi số đo
  connectedCallback() { super.connectedCallback(); if (this.ready && !this.layer) withScale(1 / fx.S(), () => { this.layer = persist((kk, tt, dt) => this.paint(tt, dt)); }); }
  disconnectedCallback() { super.disconnectedCallback(); if (this.layer) { this.layer.dead = true; this.layer = null; } }
  paint(tt, dt) {
    if (!this.vis) return; const g = fx.g, P = fx.P, k = fx.S(), b = at(this.bar), L = b.x - b.w / 2, R = b.x + b.w / 2, p = this.p, done = this.doneAt, lead = L + 4 * k + (b.w - 8 * k) * p, cy = b.y, gy = cy + b.h / 2 + 30 * k;
    const reach = clamp(p * 1.25 + (done ? 1 : 0)), gx1 = lerp(L + 10 * k, R - 10 * k, reach);   // đường đất tự vẽ ra dưới phần đầy
    if (reach > 0.02) { g.strokeStyle = P.line; g.lineWidth = 1.4 * k; g.beginPath(); g.moveTo(L + 10 * k, gy); g.lineTo(gx1, gy); for (let x = L + 26 * k; x < gx1 - 6 * k; x += 37 * k) { g.moveTo(x, gy); g.lineTo(x + 3 * k, gy - 4 * k); g.moveTo(x + 5 * k, gy); g.lineTo(x + 6.5 * k, gy - 2.5 * k); } g.stroke(); }
    for (const q of this.peb) {   // sỏi nhấc lên khi mép đi qua, rơi xuống khi xong
      const px = L + b.w * q.u; q.lift.to = !done && lead > px - 16 * k ? 1 : 0; const up = q.lift.step(dt); if (reach < q.u - 0.04 && up < 0.01) continue;
      const y = gy - (q.s * 0.7 + up * (7 + q.s * 1.5) - Math.sin(tt * 3 + q.ph) * 2 * up) * k, path = new Path2D();
      g.save(); g.translate(px, y); g.rotate(q.rot + up * Math.sin(tt * 2 + q.ph) * 0.5); q.pts.forEach(([x, yy], n) => path[n ? 'lineTo' : 'moveTo'](x * q.s * k, yy * q.s * k)); path.closePath(); shape(path, 1.1 * k, q.s * 0.5 * k); g.restore();
      if (up > 0.15 && up < 0.9 && q.lift.v > 0.6) { g.save(); g.strokeStyle = P.accent; g.lineWidth = 2.4 * k; g.beginPath(); for (const a of [-1.9, -1.57, -1.24]) { g.moveTo(px + Math.cos(a) * (q.s + 5) * k, y + Math.sin(a) * (q.s + 5) * k); g.lineTo(px + Math.cos(a) * (q.s + 11) * k, y + Math.sin(a) * (q.s + 11) * k); } g.stroke(); g.restore(); }
    }
    this.rest.to = done ? 1 : 0; const rs = Math.max(0, this.rest.step(dt));   // hai cụm mây nhỏ ở lại trên đất khi xong
    if (rs > 0.02) for (const [x, d] of [[L + 34 * k, -1], [R - 40 * k, 1]]) { blob([[x, gy - 9 * rs * k, 8 * rs * k], [x + 8 * d * k, gy - 6 * rs * k, 6 * rs * k], [x - 6 * d * k, gy - 5 * rs * k, 5.5 * rs * k], [x + 2 * d * k, gy - 15 * rs * k, 5.5 * rs * k]].map(([cx, cyy, r], n) => [cx, cyy, r * (1 + Math.sin(tt * 3 + n) * 0.06)]), 1.3 * k, true, { lx: 1, arcs: true, shade: P.dust }); g.strokeStyle = P.line; g.lineWidth = 1.4 * k; g.beginPath(); g.moveTo(x + d * 18 * k, gy - 6 * k); g.lineTo(x + d * 25 * k, gy - 6 * k); g.moveTo(x + d * 19 * k, gy - 1.5 * k); g.lineTo(x + d * 23 * k, gy - 1.5 * k); g.stroke(); }
    this.size.to = done || p < 0.015 ? 0 : 10 + 25 * Math.sqrt(p); this.lag.to = this.spd; const S = Math.max(0, this.size.step(dt)) * k, drag = this.lag.step(dt);   // mây giông
    if (S > 0.6) blob(this.lobes.map((l) => { const boil = 1 + 0.16 * Math.sin(tt * l.w + l.ph), roll = 0.82 + 0.22 * Math.sin(tt * 2.6 - l.i * 0.9);
      return [lead + 3 * k + (l.x + Math.cos(tt * l.w * 0.7 + l.ph) * 0.1 - drag * 1.6 * Math.max(0, -l.y) * 0.5) * S, cy - 3 * k + (l.y + Math.sin(tt * l.w * 0.7 + l.ph) * 0.1) * S, l.r * S * boil * roll]; }), 1.6 * k, true, { lx: 1, arcs: true, deep: 1.7, shade: P.dust });
    this.ck.to = done ? 1 : 0; const c = Math.max(0, this.ck.step(dt));   // dấu tích
    if (c > 0.02) { const x = b.x + 4 * k, y = cy - b.h / 2 - 56 * k; g.save(); g.translate(x, y); g.rotate((1 - c) * -0.5); g.scale(c * k, c * k);
      g.save(); g.lineJoin = 'round'; g.lineCap = 'round'; g.strokeStyle = P.line; g.lineWidth = 15; g.beginPath(); g.moveTo(-28, 2); g.lineTo(-8, 22); g.lineTo(30, -26); g.stroke(); g.strokeStyle = P.accent; g.lineWidth = 8; g.stroke();
      g.strokeStyle = P.accent; g.lineWidth = 4; g.beginPath(); for (const [a, d] of [[-2.6, 58], [-2.95, 60], [-0.35, 56], [-0.1, 60]]) { g.moveTo(Math.cos(a) * d, Math.sin(a) * d * 0.7); g.lineTo(Math.cos(a) * (d + 13), Math.sin(a) * (d + 13) * 0.7); } g.stroke(); g.restore();
      const s = 15 * (0.9 + 0.1 * Math.sin(tt * 5)), q = s * 0.14, sp = new Path2D(); g.translate(74, 28); sp.moveTo(0, -s); sp.quadraticCurveTo(q, -q, s * 0.75, 0); sp.quadraticCurveTo(q, q, 0, s); sp.quadraticCurveTo(-q, q, -s * 0.75, 0); sp.quadraticCurveTo(-q, -q, 0, -s); g.fillStyle = P.fill; g.fill(sp); g.strokeStyle = P.ink; g.lineWidth = 2.4; g.stroke(sp); g.restore(); }
  }
  frame(dt) {
    this.t += dt; const r = this.box.getBoundingClientRect(); this.vis = r.bottom > -80 && r.top < innerHeight + 80;
    const demo = this.hasAttribute('demo'), k = fx.S();
    if (demo && !this.doneAt) this.goal = Math.min(1, this.goal + dt * (0.14 + 0.115 * Math.sin(this.t * 2.1) + 0.07 * Math.sin(this.t * 4.7)));   // chạy từng đợt, không đều
    const was = this.p; if (!this.doneAt && this.p < this.goal) this.p = Math.min(this.goal, this.p + dt * clamp((this.goal - this.p) * 3, 0.12, 0.9));
    this.spd = lerp(this.spd, dt > 0 ? (this.p - was) / dt : 0, Math.min(1, dt * 8));
    const b = at(this.bar), L = b.x - b.w / 2, lead = L + 4 * k + (b.w - 8 * k) * this.p, top = b.y - b.h / 2, p = this.p, spd = this.spd;
    if (!this.doneAt && this.vis) {
      if (p > 0.06 && spd > 0.02) { this.acc += dt * (4 + spd * 60);
        while (this.acc > 1) { this.acc -= 1; const S = (10 + 25 * Math.sqrt(p)) * k;
          if (Math.random() < 0.5) puff(lead - S * rnd(0.9, 1.6), top - S * rnd(0.1, 0.9), { size: rnd(3, 5.5) + p * 3, n: 2, vx: -rnd(40, 90), vy: rnd(-12, 4), life: rnd(0.4, 0.7) });
          else lines(lead - S * 1.4, top - S * rnd(0.2, 1.3), { n: 1, dir: Math.PI, len: 30 + spd * 160, spread: 3, life: 0.3 });
          if (Math.random() < 0.16) ticks(lead + S * 1.1, top - S * 1.5, { dir: -0.7, n: 3, r: 4, len: 8, life: 0.35 }); } }
      if (!this.said && p > 0.3 && p < 0.9) { this.said = true; sfx('gogo', b.x - 34 * k, top - 66 * k, { size: 150, rot: -0.1, life: 2.9 }); ticks(b.x + 52 * k, top - 84 * k, { dir: -0.5, n: 2, r: 4, len: 10, life: 0.6 }); ticks(L + 8 * k, top - 40 * k, { dir: Math.PI + 0.3, n: 2, r: 4, len: 10, life: 0.6 }); }
    }
    if (!this.doneAt && p >= 1) {   // đầy: sao nổ sau thanh, BAM!, mây quanh
      this.doneAt = this.t; const R = b.x + b.w / 2;
      if (this.vis) { am('nut_chinh'); burst(R - 74 * k, b.y, { r: 92, spikes: 15, life: 0.5, layer: this.back }); burst(R - 60 * k, b.y, { r: 40, life: 0.3 }); shards(R - 60 * k, b.y, { n: 11, speed: 270, size: 7, life: 0.9, arc: 6.28 });
        for (let i = 0; i < 7; i++) { const a = i / 7 * 6.28 + rnd(0.5); puff(R - 70 * k + Math.cos(a) * 70 * k, b.y + Math.sin(a) * 34 * k, { size: rnd(8, 13), n: 4, vx: Math.cos(a) * 46, vy: Math.sin(a) * 30 - 8, life: rnd(0.6, 1) }); }
        sfx('don', b.x - 26 * k, top - 72 * k, { size: 170, rot: -0.12, life: 1.05 }); }
      this.tag.x = 1.5; this.emit('sakuga:done');
    } else if (demo && this.doneAt && this.t - this.doneAt > 3.6) this.reset();
    const n = this.doneAt ? 100 : Math.floor(p * 100), key = this.doneAt ? (this.getAttribute('done-label') || 'Xong!') : n + '%';
    if (key !== this.lastPct) { this.lastPct = key; this.pct.textContent = key; if (n % 5 === 0 && !this.doneAt) this.tag.x = 1.1; }
    this.pct.style.transform = `skewX(-12deg) scale(${this.tag.step(dt)})`;
    this.box.style.setProperty('--v', p); this.box.setAttribute('aria-valuenow', n);
  }
}
fx.define('poki-tien-do', PokiTienDo);

const LOAI = { mau: '#5cc04a', mana: '#4a9be8', no: '#f2702a', xp: '#b783e6' };
class PokiThanh extends fx.Base {
  static observedAttributes = ['value', 'so'];
  static css = `
    :host { display: block; width: calc(var(--u) * var(--rong, 420)); max-width: 100%; }
    .bar { position: relative; height: calc(var(--u) * var(--cao, 40)); border: var(--v-khung) solid var(--muc); border-radius: 999px; background: #fff8e8; overflow: hidden; will-change: transform; }
    .bar i { position: absolute; left: 0; top: 0; bottom: 0; width: calc(var(--v, 0) * 100%); background: var(--sap), var(--mau); border-right: var(--v-chi) solid var(--muc); }
    .bar i.ma { width: calc(var(--g, 0) * 100%); background: #f7d48a; border-right: 0; }
    :host([value="0"]) .bar i:not(.ma) { border-right: 0; }
    .so { position: absolute; inset: 0; display: flex; align-items: center; justify-content: center; padding-top: calc(var(--u) * 3); font: 800 calc(var(--u) * 24)/1 var(--chu-tieu-de); color: #fff;
      -webkit-text-stroke: calc(var(--u) * 8) var(--muc); paint-order: stroke fill; pointer-events: none; }`;
  attributeChangedCallback(n, _, v) { if (!this.bar) return; if (n === 'value') this.set(+v); else this.so.textContent = v || ''; }
  render() {
    this.style.setProperty('--mau', LOAI[this.getAttribute('loai')] || LOAI.mau);
    if (this.hasAttribute('rong')) this.style.setProperty('--rong', +this.getAttribute('rong')); if (this.hasAttribute('cao')) this.style.setProperty('--cao', +this.getAttribute('cao'));
    return `<div class="bar" part="bar"><i class="ma"></i><i></i><span class="so">${esc(this.getAttribute('so') || '')}</span></div>`;
  }
  setup() {
    this.bar = this.$('.bar'); this.so = this.$('.so'); const v0 = clamp(+(this.getAttribute('value') ?? 1));
    this.f = new Spring(v0, 300, 26); this.g = new Spring(v0, 60, 14); this.lac = new Spring(0, 900, 16); this.hold = 0;
  }
  // đặt giá trị 0..1; chu: chữ số hiện trên thanh
  set(v, chu) {
    v = clamp(+v || 0); if (chu !== undefined) this.so.textContent = chu; const was = this.f.to; this.f.to = v;
    if (v < was) { this.hold = 0.35; this.lac.v += 260 * fx.S(); }                 // mất: vệt vàng đứng lại rồi lùi theo
    else if (v > was) { this.g.to = v; this.g.x = Math.max(this.g.x, v); later(260, () => { const b = at(this.bar); kira(b.x - b.w / 2 + b.w * v, b.y - b.h / 2, { r: 10 }); }); }
  }
  frame(dt) {
    if (this.hold > 0) { this.hold -= dt; if (this.hold <= 0) this.g.to = this.f.to; }
    const f = this.f.step(dt), g = this.g.step(dt), l = this.lac.step(dt);
    this.bar.style.setProperty('--v', clamp(f).toFixed(4)); this.bar.style.setProperty('--g', clamp(Math.max(g, f)).toFixed(4));
    this.bar.style.translate = Math.abs(l) > 0.05 || Math.abs(this.lac.v) > 0.5 ? `${l.toFixed(2)}px 0` : '';
  }
}
fx.define('poki-thanh', PokiThanh);
})();

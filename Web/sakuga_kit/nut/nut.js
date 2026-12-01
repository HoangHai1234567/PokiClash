// <poki-nut>: nút của bộ UI PokiClash. Hình theo quy chuẩn (viền mực 6 đơn vị, bo góc ~30 % chiều cao, khối mỏng trong viền, vân sáp);
// chuyển động và hiệu ứng theo nút của repo sakuga-vfx (button.js, MIT), giữ nguyên số.
//
// Thuộc tính:
//   mau   = la | vang | duong | do | giay | tim | cam      (màu theo vai trò, xem trang Quy chuẩn)
//   co    = to | vua | nho | ti                           (128 / 100 / 76 / 60 đơn vị cao)
//   loai  = chinh | thuong                                 (chinh: nổ sau nút + mây + BAM!; thuong: lún nhỏ + 3 nêm)
//   gia   = số                                             (nút giá: icon bi + số)
//   icon  = tên icon trong assets/icon (gear, close, back…)
//   tron                                                   (nút tròn: viền mực, mặt màu có vân sáp, khối mỏng, icon; không vành giấy)
//   vuong                                                  (nút vuông bo góc chỉ có icon: tạm dừng, âm thanh, đóng…)
//   nhan  = chữ                                            (nhãn băng keo dưới nút tròn)
//   cham  = số hoặc "!"                                    (chấm đỏ góc trên phải, thở nhanh)
//   tho                                                    (thở chậm: nút chính đang chờ bấm)
//   disabled                                               (tắt: bấm thì lắc + tiếng lỗi, không phát click)
// Sự kiện: click thường. done(): dấu tích đáp lên nút chính.
(() => {
const ROOT = new URL('..', document.currentScript.src).href;
const fx = window.SakugaFX;
const { rnd, later, at, esc, squashy, Spring, ticks, wob, lines, burst, shards, puff, sfx, donut, kira, withScale, S } = fx;
const am = (k) => window.PokiAm && window.PokiAm.play(k);

// cỡ theo đơn vị game: cao, cỡ chữ, lề ngang, bo góc, khối, viền chữ, hệ số hiệu ứng
const CO = {
  to:  { h: 128, fs: 56, px: 56, r: 38, kh: 12, vc: 6, m: 1 },
  vua: { h: 100, fs: 40, px: 44, r: 30, kh: 10, vc: 6, m: 0.85 },
  nho: { h: 76,  fs: 30, px: 34, r: 23, kh: 8,  vc: 4, m: 0.7 },
  ti:  { h: 60,  fs: 26, px: 26, r: 18, kh: 6,  vc: 4, m: 0.6 },
};
const MAU = { la: '--la', vang: '--vang', duong: '--duong', do: '--do', giay: '--giay', tim: '--tim', cam: '--cam' };
const CHU_TOI = { vang: 1, giay: 1 }; // nền sáng: chữ mực, không viền

class PokiNut extends fx.Base {
  static delegates = true;
  static observedAttributes = ['disabled', 'cham'];
  static css = `
    :host { text-align: center; }
    .nut { position: relative; display: inline-flex; align-items: flex-start; justify-content: center; height: var(--h); min-width: calc(var(--h) * 1.5); padding: 0; margin: 0;
      border: var(--v-bam) solid var(--muc); border-radius: var(--r) calc(var(--r) * 0.92) var(--r) calc(var(--r) * 1.06) / calc(var(--r) * 1.04) var(--r) calc(var(--r) * 0.96) var(--r);
      background: var(--sap), var(--mat); cursor: pointer; overflow: hidden; touch-action: manipulation; user-select: none; -webkit-user-select: none; will-change: transform; outline-offset: 4px;
      /* khối: chính hình mặt nút dời lên --kh, phần lộ ra ở đáy bám theo cạnh cong (dày nhất giữa đáy, mỏng dần lên hai bên; nút tròn thành
         trăng khuyết), màu mặt tối 22 %, nằm trong viền. Đè (--p → 1) thì khối thu về 0 và chữ tụt xuống đúng độ cao khối. */
      box-shadow: inset 0 calc(var(--kh) * (var(--p, 0) - 1)) 0 0 color-mix(in srgb, var(--mat) 78%, #000); }
    .chu { position: relative; display: flex; align-items: center; justify-content: center; gap: calc(var(--u) * 10); height: calc(var(--h) - 2 * var(--v-bam) - var(--kh)); padding: calc(var(--fs) * 0.1) var(--px) 0;
      font: 800 var(--fs)/1 var(--chu-tieu-de); letter-spacing: .01em; white-space: nowrap; color: var(--chu);
      -webkit-text-stroke: calc(var(--vc) * 2) var(--muc); paint-order: stroke fill; transform: translateY(calc(var(--p, 0) * var(--kh))); }
    :host([data-toi]) .chu { -webkit-text-stroke: 0; }
    .ic { width: var(--ic); height: var(--ic); margin: calc(var(--fs) * -0.1) 0 0; object-fit: contain; pointer-events: none; }
    .gia { display: inline-flex; align-items: center; gap: calc(var(--u) * 6); }
    .gia .ic { width: calc(var(--fs) * 1.05); height: calc(var(--fs) * 1.05); }
    /* khung va chạm của nút chính: một khung mực, chữ kem (như khung đảo màu của repo) */
    .nut.inv { background: var(--muc); box-shadow: none; }
    .nut.inv .chu { color: var(--kem); -webkit-text-stroke: 0; }
    .nut.inv .ic { filter: brightness(0) invert(.97) sepia(.2); }
    /* tắt: màu giấy xám, chữ mực mờ; vẫn giữ viền và khối để hình không đổi */
    :host([disabled]) .nut { --mat: #ddd1b8; cursor: not-allowed; }
    :host([disabled]) .chu { color: var(--muc3); -webkit-text-stroke: 0; }
    :host([disabled]) .ic { filter: grayscale(1) opacity(.55); }
    /* dấu tích (done) */
    .ok { display: inline-block; width: calc(var(--ok, 0) * var(--fs) * 0.9); height: calc(var(--fs) * 0.7); margin-left: calc(var(--ok, 0) * var(--u) * 6); overflow: visible; fill: none;
      stroke-linecap: round; stroke-linejoin: round; transform: scale(var(--ok, 0)); }
    .ok .a { stroke: var(--muc); stroke-width: 7; } .ok .b { stroke: var(--kem); stroke-width: 3.6; }
    /* nút tròn (người dùng 2026-12-02: không vành giấy): viền mực 6, mặt màu có vân sáp, khối mỏng ở đáy như nút chữ nhật, icon giữa */
    :host([tron]) .nut { width: var(--h); min-width: 0; border-radius: 50%; }
    /* nút vuông bo góc chỉ có icon (tạm dừng, âm thanh, đóng…): như nút chữ nhật nhưng rộng bằng cao */
    :host([vuong]) .nut { width: var(--h); min-width: 0; }
    :host([tron]) .chu, :host([vuong]) .chu { padding: 0; width: 100%; }
    :host([tron]) .ic, :host([vuong]) .ic { margin: 0; }
    /* chấm đỏ */
    .cham { position: absolute; z-index: 3; top: calc(var(--u) * -12); right: calc(var(--u) * -12); min-width: calc(var(--u) * 46); height: calc(var(--u) * 46); padding: calc(var(--u) * 4) calc(var(--u) * 10) 0;
      display: flex; align-items: center; justify-content: center; border: var(--v-khung) solid var(--muc); border-radius: 999px; background: var(--sap), var(--do);
      font: 800 calc(var(--u) * 28)/1 var(--chu-tieu-de); color: #fff; -webkit-text-stroke: calc(var(--u) * 8) var(--muc); paint-order: stroke fill; animation: thoNhanh 1.1s ease-in-out infinite; pointer-events: none; }
    .cham[hidden] { display: none; }
    :host([tron]) .cham { top: calc(var(--u) * -6); right: calc(var(--u) * -6); }
    /* nhãn băng keo dưới nút tròn */
    .nhan { position: relative; z-index: 2; display: block; width: max-content; margin: calc(var(--u) * -12) auto 0; padding: calc(var(--u) * 4) calc(var(--u) * 16) 0;
      font: 700 calc(var(--u) * 26)/1.45 var(--chu-tieu-de); color: var(--muc); background: rgba(255,236,170,.88); transform: rotate(-2.5deg); pointer-events: none; }
    :host([tho]) { animation: tho 2.2s ease-in-out infinite; }
    @keyframes tho { 50% { scale: 1.045; } }
    @keyframes thoNhanh { 50% { scale: 1.12; } }
    @media (prefers-reduced-motion: reduce) { :host([tho]), .cham { animation: none; } }`;

  get chinh() { return this.getAttribute('loai') === 'chinh'; }
  get tat() { return this.hasAttribute('disabled'); }
  set disabled(v) { this.toggleAttribute('disabled', !!v); }
  get disabled() { return this.tat; }
  attributeChangedCallback(n) { if (n === 'disabled' && this.b) this.b.setAttribute('aria-disabled', this.tat ? 'true' : 'false'); if (n === 'cham' && this.ready) this.veCham(); }

  render() {
    const co = CO[this.getAttribute('co')] || CO.vua, mau = this.getAttribute('mau') || (this.hasAttribute('tron') ? 'vang' : 'giay');
    const u = (v) => `calc(var(--u) * ${v})`;
    this.style.setProperty('--h', u(co.h)); this.style.setProperty('--fs', u(co.fs)); this.style.setProperty('--px', u(co.px)); this.style.setProperty('--r', u(co.r));
    const chiIcon = this.hasAttribute('tron') || this.hasAttribute('vuong');
    this.style.setProperty('--kh', u(co.kh)); this.style.setProperty('--vc', u(co.vc)); this.style.setProperty('--ic', u(chiIcon ? Math.round(co.h * 0.62) : co.fs * 1.1));
    this.style.setProperty('--mat', `var(${MAU[mau] || '--giay'})`); this.style.setProperty('--chu', CHU_TOI[mau] ? 'var(--muc)' : '#fff');
    if (CHU_TOI[mau]) this.setAttribute('data-toi', ''); this.mul = co.m;
    const icon = this.getAttribute('icon'), gia = this.getAttribute('gia'), tron = chiIcon;
    const img = icon ? `<img class="ic" alt="" src="${ROOT}assets/icon/${esc(icon)}.png">` : '';
    const giaHtml = gia ? `<span class="gia"><img class="ic" alt="" src="${ROOT}assets/icon/ball.png">${esc(gia)}</span>` : '';
    const ok = this.chinh ? '<svg class="ok" viewBox="0 0 24 18" aria-hidden="true"><path class="a" d="M3 9.5l6 6L21 2.5"/><path class="b" d="M3 9.5l6 6L21 2.5"/></svg>' : '';
    const nhan = this.getAttribute('nhan');
    return `<button class="nut" type="button" part="button" aria-disabled="${this.tat}"${tron ? ` aria-label="${esc(nhan || icon || '')}"` : ''}>`
      + `<span class="chu">${img}${tron && img ? '' : '<slot></slot>'}${giaHtml}${ok}</span></button>`
      + `<span class="cham" hidden></span>${nhan ? `<span class="nhan">${esc(nhan)}</span>` : ''}`;
  }
  veCham() { const c = this.$('.cham'), v = this.getAttribute('cham'); if (!c) return; c.hidden = v === null || v === ''; c.textContent = v || ''; }

  setup() {
    const b = this.b = this.$('.nut');
    this.p = new Spring(0, 1400, 40); this.lac = new Spring(0, 900, 14); this.ok = new Spring(0, 420, 14); this.seq = 0; this.veCham();
    b.addEventListener('pointerdown', () => { if (!this.tat) this.p.to = 1; });
    for (const e of ['pointerup', 'pointerleave', 'pointercancel', 'blur']) b.addEventListener(e, () => { this.p.to = 0; });
    // nút tắt: chặn click không cho ra ngoài, lắc + tiếng lỗi
    b.addEventListener('click', (e) => { if (!this.tat) return; e.stopPropagation(); e.preventDefault(); this.lac.v += (this.lac.x > 0 ? -1 : 1) * 520 * S(); am('nut_tat'); }, true);
    const off = () => this.tat;
    if (this.chinh) {
      this.sq = squashy(b, { low: 0.5, wide: 0.24, off }); this.back = this.backLayer();
      b.addEventListener('pointerdown', () => {
        if (this.tat) return; const c = at(b), s = S() * this.mul;
        withScale(this.mul, () => { ticks(c.x, c.y - c.h / 2 - 6 * s, { dir: -Math.PI / 2, n: 3, r: 4, len: 14, fan: 0.5 }); wob(c.x - c.w / 2 - 6 * s, c.y, { dir: -1, r: 10, life: 0.3 }); wob(c.x + c.w / 2 + 6 * s, c.y, { dir: 1, r: 10, life: 0.3 }); lines(c.x, c.y + c.h / 2 + 10 * s, { n: 3, dir: 0, len: 16, spread: 0.1, life: 0.25 }); });
      });
      b.addEventListener('click', () => { if (!this.tat) this.impact(); });
    } else {
      this.sq = squashy(b, { low: 0.72, wide: 0.3, off });
      b.addEventListener('click', () => {
        if (this.tat) return; am('nut_nhan'); this.sq.s.x = Math.min(this.sq.s.x, 0.8); this.sq.s.v += 4;
        const tron = this.hasAttribute('tron'), c = at(b, tron ? 0.86 : 1, tron ? 0.14 : 0), s = S() * this.mul;
        withScale(this.mul, () => ticks(c.x - 8 * s, c.y - 4 * s, { dir: -1.05, n: 3, r: 5, len: 17, fan: 0.36, life: 0.5 }));
      });
    }
  }
  // cú va chạm của nút chính (như repo): lún, khung đảo màu 190 ms, nổ sau nút, mảnh, 4 cụm mây, BAM!, rồi vươn cao + vòng khói
  impact() {
    const b = this.b, sq = this.sq, c = at(b), n = ++this.seq, m = this.mul, s = S() * m; this.ok.to = 0; this.ok.x = 0;
    // số của repo đo từ tâm một nút cao ~55 px, rộng ~146 px. Nút game cao, rộng khác, nên chỗ nằm ngoài nút đổi sang đo từ mép gần nhất
    // (giữ đúng khoảng cách tới mép như repo), để BAM! và vòng khói không đè lên chữ.
    const HY = 27.7, HX = 73;
    const Y = (ry) => c.y + (ry <= -HY ? -c.h / 2 + (ry + HY) * s : ry >= HY ? c.h / 2 + (ry - HY) * s : ry * s);
    const X = (rx) => c.x + (rx <= -HX ? -c.w / 2 + (rx + HX) * s : rx >= HX ? c.w / 2 + (rx - HX) * s : rx * s);
    am('nut_chinh');
    sq.s.x = Math.min(sq.s.x, 0.6); sq.pop.x = 1.24; sq.tilt.x = -5; b.classList.add('inv'); later(190, () => b.classList.remove('inv'));
    withScale(m, () => {
      burst(c.x, c.y, { r: 98, spikes: 17, life: 0.48, layer: this.back }); shards(c.x, c.y, { n: 11, speed: 260, size: 9, life: 0.95, arc: 6.28, grav: 300 });
      for (const [dx, dy] of [[-1, -0.5], [1, -1], [-1, 0.9], [1, 1]]) puff(c.x + dx * (c.w / 2 + 6 * s), c.y + dy * 26 * s, { size: rnd(12, 16), n: 5, vx: dx * 46, vy: dy * 30 - 6, life: rnd(0.75, 1.05) });
      sfx('don', X(10), Y(-100), { size: 176, rot: -0.12, life: 1.05 }); ticks(X(-96), Y(-70), { dir: -2.4, n: 2, r: 4, len: 22, life: 0.45 }); ticks(X(110), Y(-60), { dir: -0.7, n: 2, r: 4, len: 22, life: 0.45 });
    });
    later(200, () => {
      if (n !== this.seq) return; sq.s.x = 1.22;
      withScale(m, () => {
        wob(c.x - c.w / 2 - 8 * s, c.y, { dir: -1 }); wob(c.x + c.w / 2 + 8 * s, c.y, { dir: 1 });
        donut(X(6), Y(-58), { r: 30, vx: 22, vy: -52, life: 1.25 });
        shards(X(-30), Y(30), { n: 2, speed: 20, size: 6, dir: Math.PI / 2, arc: 1, grav: 380 }); shards(X(34), Y(30), { n: 2, speed: 20, size: 6, dir: Math.PI / 2, arc: 1, grav: 380 });
      });
      later(90, () => withScale(m, () => donut(X(54), Y(-50), { r: 18, vx: 34, vy: -40, life: 1.1 })));
      later(170, () => withScale(m, () => donut(X(86), Y(-46), { r: 10, vx: 40, vy: -30, life: 0.95 })));
    });
  }
  // dấu tích đáp lên nút chính kèm lấp lánh, tự đi sau hold giây
  done(hold = 1.8) {
    if (!this.chinh || !this.b) return; const n = this.seq; this.ok.to = 1; const q = at(this.b, 1, 0), s = S() * this.mul;
    withScale(this.mul, () => { kira(q.x - 16 * s, q.y + 2 * s, { r: 15, life: 1 }); ticks(q.x - 2 * s, q.y - 12 * s, { dir: -0.8, n: 2, r: 6, len: 12 }); });
    if (hold > 0) later(hold * 1000, () => { if (n === this.seq) this.ok.to = 0; });
  }
  frame(dt) {
    this.sq.step(dt);
    const p = this.p.step(dt), l = this.lac.step(dt);
    this.b.style.setProperty('--p', Math.max(0, Math.min(1, p)).toFixed(3));
    this.b.style.translate = Math.abs(l) > 0.05 || Math.abs(this.lac.v) > 0.5 ? `${l.toFixed(2)}px 0` : '';
    if (this.chinh) this.b.style.setProperty('--ok', Math.max(0, this.ok.step(dt)).toFixed(3));
  }
}
fx.define('poki-nut', PokiNut);
})();

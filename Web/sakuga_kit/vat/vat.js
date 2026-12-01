// <poki-vat>: vật bấm được trên bản đồ / trong cảnh (đảo, công trình, con tàu, cây, thú…) của bộ UI PokiClash.
// Luật (người dùng 2026-12-02): mọi thứ có chức năng như nút thì cũng có tiếng và nhún nhẹ khi chạm.
// - Đè: lún xuống trên lò xo, gốc ở chân vật (vật đứng trên đất), bẹp theo cỡ vật: lớn (đảo) 2,5 %, vừa (công trình) 4 %, nhỏ (cây, tàu,
//   thú) 6 %; phình ngang bằng nửa độ bẹp. Lò xo k 520, d 15 như nút, nên nhả ra thì nảy quá đà một lần rồi đứng (không rung nhiều nhịp).
// - Nhả (là bấm): tiếng click như nút, lò xo tự nảy quá đà một chút (~0,5 %). Bấm bằng phím thì tự nhún một cái theo cỡ vật.
// - Kéo quá 12 px (kéo bản đồ): huỷ, không tính là bấm, không tiếng.
// - Khoá (chưa mở): không lún, bấm thì lắc ngang + tiếng lỗi, như nút tắt.
// - kieu="cu": bản nhún cũ của đảo sảnh (đã bỏ 2026-11-26: rung kiểu thạch 3 nhịp trong 0,45 giây, bẹp 5,5 %, không tiếng), chỉ để so.
//
// <poki-vat co="lon|vua|nho" [khoa]><img src="…"></poki-vat>
(() => {
const fx = window.SakugaFX;
const { Spring, S } = fx;
const am = (k) => window.PokiAm && window.PokiAm.play(k);
const BIEN_DO = { lon: 0.025, vua: 0.04, nho: 0.06 };

class PokiVat extends fx.Base {
  static css = `
    :host { display: inline-block; touch-action: manipulation; -webkit-user-select: none; user-select: none; }
    .vat { display: block; transform-origin: 50% 100%; cursor: pointer; will-change: transform; }
    :host([khoa]) .vat { cursor: not-allowed; }
    ::slotted(img) { display: block; max-width: 100%; height: auto; pointer-events: none; -webkit-user-drag: none; }`;
  get khoa() { return this.hasAttribute('khoa'); }
  get cu() { return this.getAttribute('kieu') === 'cu'; }
  render() { return `<div class="vat" part="vat" role="button" tabindex="0"><slot></slot></div>`; }
  setup() {
    const v = this.v = this.$('.vat'); this.a = BIEN_DO[this.getAttribute('co')] || BIEN_DO.vua;
    this.s = new Spring(1, 520, 15); this.lac = new Spring(0, 900, 14); this.huy = false; this.x0 = 0; this.y0 = 0; this.thach = 1;
    v.addEventListener('pointerdown', (e) => { this.huy = false; this.daDe = true; this.x0 = e.clientX; this.y0 = e.clientY; if (!this.khoa && !this.cu) this.s.to = 1 - this.a; });
    v.addEventListener('pointermove', (e) => { if (this.s.to < 1 && Math.hypot(e.clientX - this.x0, e.clientY - this.y0) > 12) { this.huy = true; this.s.to = 1; } });
    for (const n of ['pointerup', 'pointerleave', 'pointercancel', 'blur']) v.addEventListener(n, () => { this.s.to = 1; });
    v.addEventListener('click', (e) => {
      if (this.huy) { e.stopPropagation(); this.huy = false; this.daDe = false; return; }
      if (this.khoa) { e.stopPropagation(); this.lac.v += (this.lac.x > 0 ? -1 : 1) * 520 * S(); am('nut_tat'); return; }
      if (this.cu) { this.thach = 0; return; }   // bản cũ: chỉ rung, không tiếng
      am('nut_nhan');
      if (!this.daDe) this.s.v -= this.a * 30;    // bấm bằng phím (không có cú đè): tự nhún một cái theo cỡ vật
      this.daDe = false;
    });
    v.addEventListener('keydown', (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); v.click(); } });
  }
  frame(dt) {
    let sx = 1, sy = 1;
    if (this.cu) {
      if (this.thach < 1) { this.thach = Math.min(1, this.thach + dt / 0.45); const w = Math.sin(this.thach * Math.PI * 3) * (1 - this.thach); sx = 1 + 0.035 * w; sy = 1 - 0.055 * w; }
    } else { const y = this.s.step(dt); sy = y; sx = 1 + (1 - y) * 0.5; }
    const l = this.lac.step(dt), dung = Math.abs(sx - 1) < 0.0005 && Math.abs(sy - 1) < 0.0005 && Math.abs(this.s.v) < 0.01;
    this.v.style.transform = dung ? '' : `scale(${sx.toFixed(4)}, ${sy.toFixed(4)})`;
    this.v.style.translate = Math.abs(l) > 0.05 || Math.abs(this.lac.v) > 0.5 ? `${l.toFixed(2)}px 0` : '';
  }
}
fx.define('poki-vat', PokiVat);
})();

// <poki-khung> và <poki-hop>: khung giấy và hộp thoại của bộ UI PokiClash.
// Khung chứa: viền mực 4, không khối (không bấm được), bo 20, giấy kem hoặc giấy pastel của màn Cài đặt, băng keo đè mép, chỉ khâu tuỳ chọn.
// Hộp thoại: tờ giấy kẻ ô, tiêu đề chữ trắng viền mực trên dải băng keo, nút đóng tròn đỏ ở góc. Mở: tờ nảy lên trên lò xo (từ 0,4, nghiêng
// −4°), chạm đích thì bụi ở hai góc dưới + vạch rung hai bên. Đóng: co nhỏ trên lò xo cứng (như thông báo của repo rời đi), bụi ở giữa.
// Cần nut.js (nút đóng là <poki-nut tron>).
//
// <poki-khung mau="kem|lam|la|vang|hong|giay" keo="vang|lam|hong|la" keo-cho="trai|phai|giua" chi-khau> nội dung </poki-khung>
// <poki-hop tieu-de="Cài đặt" rong="920" dong-ngoai> nội dung <div slot="chan"> nút </div></poki-hop>; el.mo() / el.dong()
(() => {
const fx = window.SakugaFX;
const { Spring, later, at, esc, puff, wob, ticks, withScale, S } = fx;
const am = (k) => window.PokiAm && window.PokiAm.play(k);
const NEN = { kem: 'var(--kem)', lam: 'var(--the-lam)', la: 'var(--the-la)', vang: 'var(--the-vang)', hong: 'var(--the-hong)', giay: 'var(--giay2)' };
const KEO = { vang: 'var(--keo-vang)', lam: 'var(--keo-lam)', hong: 'var(--keo-hong)', la: 'var(--keo-la)' };
// mép xé hai đầu băng keo
const XE = 'polygon(0 8%, 3% 0, 97% 4%, 100% 14%, 98% 30%, 100% 50%, 97% 70%, 100% 88%, 97% 100%, 3% 96%, 0 84%, 2% 66%, 0 48%, 3% 30%)';

class PokiKhung extends fx.Base {
  static css = `
    :host { display: block; position: relative; }
    .khung { position: relative; padding: calc(var(--u) * 26) calc(var(--u) * 30); background: var(--nen); border: var(--v-khung) solid var(--muc);
      border-radius: calc(var(--u) * 20) calc(var(--u) * 18) calc(var(--u) * 21) calc(var(--u) * 19); }
    .chi { position: absolute; inset: calc(var(--u) * 10); border: var(--v-chi) dashed rgba(43,33,24,.35); border-radius: calc(var(--u) * 13); pointer-events: none; }
    .keo { position: absolute; z-index: 2; top: calc(var(--u) * -20); width: calc(var(--u) * 150); height: calc(var(--u) * 38); background: var(--keo); clip-path: ${XE}; pointer-events: none; }
    .keo.trai { left: calc(var(--u) * 26); transform: rotate(-3deg); } .keo.phai { right: calc(var(--u) * 26); transform: rotate(2.5deg); }
    .keo.giua { left: 50%; translate: -50% 0; transform: rotate(-1.5deg); }`;
  render() {
    const mau = this.getAttribute('mau') || 'kem', keo = this.getAttribute('keo'), cho = this.getAttribute('keo-cho') || 'trai';
    this.style.setProperty('--nen', NEN[mau] || NEN.kem); if (keo) this.style.setProperty('--keo', KEO[keo] || KEO.vang);
    return `<div class="khung" part="khung">${this.hasAttribute('chi-khau') ? '<span class="chi"></span>' : ''}<slot></slot></div>${keo ? `<span class="keo ${esc(cho)}"></span>` : ''}`;
  }
}
fx.define('poki-khung', PokiKhung);

class PokiHop extends fx.Base {
  static css = `
    :host { display: contents; }
    .mo { position: fixed; inset: 0; z-index: 1000; display: none; align-items: center; justify-content: center; padding: 16px; background: var(--mo); }
    .mo.on { display: flex; }
    .to { position: relative; width: min(calc(var(--u) * var(--rong)), 100%); max-height: calc(100vh - 60px); padding: calc(var(--u) * 92) calc(var(--u) * 44) calc(var(--u) * 40);
      background-color: var(--kem); background-image: linear-gradient(rgba(74,144,217,.12) 1px, transparent 1px), linear-gradient(90deg, rgba(74,144,217,.12) 1px, transparent 1px);
      background-size: calc(var(--u) * 40) calc(var(--u) * 40); border: var(--v-khung) solid var(--muc); border-radius: calc(var(--u) * 28) calc(var(--u) * 26) calc(var(--u) * 29) calc(var(--u) * 27);
      will-change: transform; }
    .chi { position: absolute; inset: calc(var(--u) * 14); border: var(--v-chi) dashed rgba(43,33,24,.3); border-radius: calc(var(--u) * 18); pointer-events: none; }
    .keo { position: absolute; left: 12%; right: 12%; top: calc(var(--u) * -22); height: calc(var(--u) * 50); background: var(--keo-vang); clip-path: ${XE}; transform: rotate(-1.4deg); }
    h2 { position: absolute; left: 0; right: 0; top: calc(var(--u) * 14); margin: 0; text-align: center; font: 800 calc(var(--u) * 72)/1.1 var(--chu-tieu-de); color: #fff;
      -webkit-text-stroke: calc(var(--u) * 12) var(--muc); paint-order: stroke fill; letter-spacing: .01em; }
    .ruot { position: relative; overflow: auto; max-height: calc(100vh - 60px - var(--u) * 260); font: calc(var(--u) * 34)/1.45 var(--chu-thuong); color: var(--muc); }
    .chan { position: relative; display: flex; flex-wrap: wrap; justify-content: center; gap: calc(var(--u) * 24); margin-top: calc(var(--u) * 36); }
    poki-nut.x { position: absolute; z-index: 3; top: calc(var(--u) * -30); right: calc(var(--u) * -30); }`;
  get dangMo() { return this.state === 1 || this.state === 2; }
  render() {
    this.style.setProperty('--rong', +(this.getAttribute('rong') || 920));
    return `<div class="mo" part="nen"><div class="to" role="dialog" aria-modal="true" aria-label="${esc(this.getAttribute('tieu-de') || '')}" part="to">`
      + `<span class="chi"></span><span class="keo"></span><h2>${esc(this.getAttribute('tieu-de') || '')}</h2>`
      + `<poki-nut class="x" tron icon="close" mau="do" co="nho"></poki-nut>`
      + `<div class="ruot"><slot></slot></div><div class="chan"><slot name="chan"></slot></div></div></div>`;
  }
  setup() {
    this.mo_ = this.$('.mo'); this.to = this.$('.to'); this.state = 0;
    this.s = new Spring(0, 380, 16); this.y = new Spring(0, 300, 18); this.r = new Spring(0, 260, 12);
    this.$('.x').addEventListener('click', () => this.dong());
    const sl = this.$('slot[name=chan]'), upd = () => { this.$('.chan').style.display = sl.assignedElements().length ? '' : 'none'; };
    sl.addEventListener('slotchange', upd); upd();
    this.mo_.addEventListener('click', (e) => { if (e.target === this.mo_ && this.hasAttribute('dong-ngoai')) this.dong(); });
    addEventListener('keydown', (e) => { if (e.key === 'Escape' && this.dangMo) this.dong(); });
  }
  mo() {
    if (this.dangMo) return; this.mo_.classList.add('on'); this.state = 1; this.landed = false;
    this.s.x = 0.4; this.s.v = 0; this.s.to = 1; this.s.k = 380; this.s.d = 16; this.y.x = 80 * fx.U(); this.y.to = 0; this.r.x = -4; this.r.to = 0;
    if (fx.calm) { this.s.x = 1; this.y.x = 0; this.r.x = 0; }
    am('hop_mo'); this.emit('mo');
  }
  dong() {
    if (!this.dangMo) return; this.state = 3; this.s.to = 0; this.s.k = 500; this.s.d = 26; am('hop_dong');
    const c = at(this.to); withScale(1.4, () => puff(c.x, c.y, { size: 12, n: 5, life: 0.5 })); this.emit('dong');
  }
  frame(dt) {
    if (!this.state) return;
    const s = this.s.step(dt), y = this.y.step(dt), r = this.r.step(dt);
    this.to.style.transform = `translateY(${y.toFixed(1)}px) rotate(${r.toFixed(2)}deg) scale(${Math.max(0, s).toFixed(4)})`;
    if (this.state === 1 && !this.landed && s > 0.97 && this.s.v < 0) {   // chạm đích: lần đầu vượt qua 1 rồi quay đầu
      this.landed = true; this.state = 2; const c = at(this.to), k = S();
      withScale(1.3, () => {
        puff(c.x - c.w / 2 + 20 * k, c.y + c.h / 2, { size: 13, n: 5, vx: -40, vy: -10, life: 0.85 }); puff(c.x + c.w / 2 - 20 * k, c.y + c.h / 2, { size: 13, n: 5, vx: 40, vy: -10, life: 0.85 });
        later(70, () => withScale(1.3, () => { puff(c.x - c.w / 2 + 70 * k, c.y + c.h / 2 + 4 * k, { size: 8, n: 3, vx: -20, life: 0.6 }); puff(c.x + c.w / 2 - 70 * k, c.y + c.h / 2 + 4 * k, { size: 8, n: 3, vx: 20, life: 0.6 }); }));
        wob(c.x - c.w / 2 - 6 * k, c.y, { dir: -1, r: 18 }); wob(c.x + c.w / 2 + 6 * k, c.y, { dir: 1, r: 18 });
      });
    }
    if (this.state === 3 && (s < 0.03 || fx.calm)) { this.state = 0; this.mo_.classList.remove('on'); this.to.style.transform = ''; }
  }
}
fx.define('poki-hop', PokiHop);
})();

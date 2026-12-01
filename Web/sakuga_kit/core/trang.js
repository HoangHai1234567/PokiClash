// Khung trang demo: thanh trên (về gallery, quy chuẩn, bật tiếng, chạy chậm để soi, tắt hiệu ứng). Không phải thành phần của bộ UI.
// Trang gọi: <div class="thanh" data-ve="../"></div> rồi nạp file này sau poki-core.js và am.js.
(() => {
const el = document.querySelector('.thanh'); if (!el) return;
const ve = el.dataset.ve || '../';
el.innerHTML = `<a class="ve" href="${ve}">← Bộ UI</a><a href="${ve}quy-chuan/">Quy chuẩn</a><span class="gian"></span>`
  + `<label><input type="checkbox" id="k-am"> Tiếng</label>`
  + `<label title="Mọi lò xo, hiệu ứng chạy chậm 4 lần để soi từng nhịp"><input type="checkbox" id="k-cham"> Chậm ×4</label>`
  + `<label title="Như prefers-reduced-motion: chỉ còn lò xo và đổi trạng thái"><input type="checkbox" id="k-yen"> Tắt hiệu ứng</label>`;
const am = el.querySelector('#k-am'), cham = el.querySelector('#k-cham'), yen = el.querySelector('#k-yen');
if (window.PokiAm) { am.checked = window.PokiAm.on; am.onchange = () => { window.PokiAm.on = am.checked; }; } else am.parentElement.hidden = true;
cham.onchange = () => { window.SakugaFX.speed = cham.checked ? 0.25 : 1; };
yen.onchange = () => { window.SakugaFX.calm = yen.checked; };
const Q = new URLSearchParams(location.search);
if (Q.get('embed') === '1') document.documentElement.classList.add('embed');
})();

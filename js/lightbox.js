/**
 * KONNYX — Lightbox Fullscreen para Catálogos de Diseño Gráfico y Desarrollo Web
 * Se activa automáticamente al hacer clic en cualquier imagen dentro de las vistas
 * de proyecto/galería/carrusel (modales de /, /diseno-grafico y /desarrollo-web).
 */
(function () {
  'use strict';

  var SELECTOR = [
    '#modal-gallery-stack img',
    '#modal-carousels-wrap img',
    '#modal-image-container #modal-img',
    '#hd-gallery-stack img',
    '#hd-carousels-wrap img',
    '#hw-img',
    '[data-lightbox]'
  ].join(',');

  var GROUP_CONTAINERS = [
    '#modal-gallery-stack',
    '#modal-carousels-wrap',
    '#hd-gallery-stack',
    '#hd-carousels-wrap'
  ];

  var overlay = null;
  var lbImg = null;
  var lbCaption = null;
  var lbCounter = null;
  var prevBtn = null;
  var nextBtn = null;
  var items = [];
  var currentIndex = 0;
  var isZoomed = false;

  function ensureStyles() {
    if (document.getElementById('konnyx-lightbox-style')) return;
    var style = document.createElement('style');
    style.id = 'konnyx-lightbox-style';
    style.textContent = [
      SELECTOR.split(',').map(function (s) { return s.trim(); }).join(', ') + ' { cursor: zoom-in; }',
      '#konnyx-lightbox { position: fixed; inset: 0; z-index: 200; background: rgba(2, 6, 23, 0.94); backdrop-filter: blur(10px); -webkit-backdrop-filter: blur(10px); display: flex; flex-direction: column; align-items: center; justify-content: center; padding: 1.25rem; opacity: 0; pointer-events: none; transition: opacity 0.22s ease; }',
      '#konnyx-lightbox.is-open { opacity: 1; pointer-events: auto; }',
      '#konnyx-lightbox img.lb-media { max-width: 92vw; max-height: 82vh; width: auto; height: auto; object-fit: contain; border-radius: 0.75rem; border: 1px solid rgba(255,255,255,0.12); box-shadow: 0 25px 60px -15px rgba(0,0,0,0.85); transition: transform 0.25s ease; cursor: zoom-in; user-select: none; }',
      '#konnyx-lightbox img.lb-media.is-zoomed { transform: scale(1.65); cursor: zoom-out; }',
      '#konnyx-lightbox .lb-stage { position: relative; flex: 1; width: 100%; display: flex; align-items: center; justify-content: center; overflow: auto; }',
      '#konnyx-lightbox .lb-btn { position: absolute; top: 50%; transform: translateY(-50%); width: 2.75rem; height: 2.75rem; border-radius: 9999px; border: 1px solid rgba(255,255,255,0.22); background: rgba(15,23,42,0.88); color: #F8FAFC; display: inline-flex; align-items: center; justify-content: center; cursor: pointer; transition: all 0.2s ease; z-index: 5; }',
      '#konnyx-lightbox .lb-btn:hover { border-color: #22D3EE; color: #22D3EE; background: rgba(15,23,42,1); }',
      '#konnyx-lightbox .lb-prev { left: 0.75rem; }',
      '#konnyx-lightbox .lb-next { right: 0.75rem; }',
      '#konnyx-lightbox .lb-topbar { width: 100%; max-width: 92vw; display: flex; align-items: center; justify-content: space-between; gap: 1rem; margin-bottom: 0.75rem; color: #94A3B8; font-size: 0.8rem; z-index: 5; }',
      '#konnyx-lightbox .lb-close { width: 2.5rem; height: 2.5rem; border-radius: 9999px; border: 1px solid rgba(255,255,255,0.22); background: rgba(15,23,42,0.9); color: #F8FAFC; font-size: 1.4rem; line-height: 1; display: inline-flex; align-items: center; justify-content: center; cursor: pointer; transition: all 0.2s ease; }',
      '#konnyx-lightbox .lb-close:hover { border-color: #22D3EE; color: #22D3EE; }',
      '#konnyx-lightbox .lb-caption { margin-top: 0.75rem; max-width: 90vw; text-align: center; font-size: 0.8rem; color: #CBD5E1; }'
    ].join('\n');
    document.head.appendChild(style);
  }

  function ensureOverlay() {
    if (overlay) return;
    ensureStyles();

    overlay = document.createElement('div');
    overlay.id = 'konnyx-lightbox';
    overlay.setAttribute('role', 'dialog');
    overlay.setAttribute('aria-modal', 'true');
    overlay.setAttribute('aria-label', 'Visor de imagen ampliada');
    overlay.innerHTML = [
      '<div class="lb-topbar">',
      '  <span class="lb-counter" style="font-weight:700;color:#22D3EE;letter-spacing:0.08em;"></span>',
      '  <div style="display:flex;align-items:center;gap:0.5rem;">',
      '    <button type="button" class="lb-close lb-zoom-btn" title="Zoom" aria-label="Zoom" style="font-size:1rem;"><i class="fa-solid fa-magnifying-glass-plus"></i></button>',
      '    <button type="button" class="lb-close lb-close-btn" title="Cerrar (Esc)" aria-label="Cerrar">&times;</button>',
      '  </div>',
      '</div>',
      '<div class="lb-stage">',
      '  <button type="button" class="lb-btn lb-prev" aria-label="Imagen anterior"><i class="fa-solid fa-chevron-left"></i></button>',
      '  <img class="lb-media" src="" alt="" />',
      '  <button type="button" class="lb-btn lb-next" aria-label="Siguiente imagen"><i class="fa-solid fa-chevron-right"></i></button>',
      '</div>',
      '<p class="lb-caption"></p>'
    ].join('');

    document.body.appendChild(overlay);
    lbImg = overlay.querySelector('.lb-media');
    lbCaption = overlay.querySelector('.lb-caption');
    lbCounter = overlay.querySelector('.lb-counter');
    prevBtn = overlay.querySelector('.lb-prev');
    nextBtn = overlay.querySelector('.lb-next');

    overlay.querySelector('.lb-close-btn').addEventListener('click', closeLightbox);
    overlay.querySelector('.lb-zoom-btn').addEventListener('click', toggleZoom);
    prevBtn.addEventListener('click', function (e) { e.stopPropagation(); step(-1); });
    nextBtn.addEventListener('click', function (e) { e.stopPropagation(); step(1); });
    lbImg.addEventListener('click', function (e) { e.stopPropagation(); toggleZoom(); });
    overlay.addEventListener('click', function (e) {
      if (e.target === overlay || e.target.classList.contains('lb-stage')) closeLightbox();
    });
  }

  function toggleZoom() {
    isZoomed = !isZoomed;
    if (lbImg) lbImg.classList.toggle('is-zoomed', isZoomed);
    var icon = overlay ? overlay.querySelector('.lb-zoom-btn i') : null;
    if (icon) {
      icon.className = isZoomed ? 'fa-solid fa-magnifying-glass-minus' : 'fa-solid fa-magnifying-glass-plus';
    }
  }

  function render() {
    if (!items.length || !lbImg) return;
    isZoomed = false;
    lbImg.classList.remove('is-zoomed');
    var icon = overlay.querySelector('.lb-zoom-btn i');
    if (icon) icon.className = 'fa-solid fa-magnifying-glass-plus';

    var cur = items[currentIndex];
    lbImg.src = cur.src;
    lbImg.alt = cur.alt || 'Vista ampliada';
    lbCaption.textContent = cur.alt || '';
    var hasMulti = items.length > 1;
    lbCounter.textContent = hasMulti ? ((currentIndex + 1) + ' / ' + items.length) : '';
    prevBtn.style.display = hasMulti ? 'inline-flex' : 'none';
    nextBtn.style.display = hasMulti ? 'inline-flex' : 'none';
  }

  function step(delta) {
    if (items.length <= 1) return;
    currentIndex = (currentIndex + delta + items.length) % items.length;
    render();
  }

  function openLightbox(imgList, startIndex) {
    ensureOverlay();
    items = imgList;
    currentIndex = startIndex || 0;
    render();
    overlay.classList.add('is-open');
  }

  function closeLightbox() {
    if (!overlay) return;
    overlay.classList.remove('is-open');
    isZoomed = false;
    if (lbImg) lbImg.classList.remove('is-zoomed');
  }

  function isOpen() {
    return !!(overlay && overlay.classList.contains('is-open'));
  }

  document.addEventListener('click', function (e) {
    var img = e.target.closest ? e.target.closest(SELECTOR) : null;
    if (!img || !img.getAttribute('src') || img.classList.contains('hidden')) return;

    e.preventDefault();
    e.stopPropagation();

    var groupEl = null;
    for (var i = 0; i < GROUP_CONTAINERS.length; i++) {
      var found = img.closest(GROUP_CONTAINERS[i]);
      if (found) { groupEl = found; break; }
    }

    var candidates = groupEl
      ? Array.from(groupEl.querySelectorAll('img')).filter(function (el) { return el.getAttribute('src') && !el.classList.contains('hidden'); })
      : [img];

    // Si estamos dentro de un carrusel de web y hay lista de galería en el modal, incluir todas las miniaturas
    if (!groupEl && (img.id === 'modal-img' || img.id === 'hw-img')) {
      var thumbsId = img.id === 'hw-img' ? 'hw-gallery-thumbs' : 'modal-gallery-thumbs';
      var thumbsWrap = document.getElementById(thumbsId);
      if (thumbsWrap) {
        var thumbImgs = Array.from(thumbsWrap.querySelectorAll('img')).filter(function (el) { return el.getAttribute('src'); });
        if (thumbImgs.length > 1) candidates = thumbImgs;
      }
    }

    var targetSrc = img.getAttribute('src');
    var list = candidates.map(function (el) {
      return { src: el.getAttribute('src'), alt: el.getAttribute('alt') || '' };
    });
    var idx = list.findIndex(function (it) { return it.src === targetSrc; });
    openLightbox(list, idx >= 0 ? idx : 0);
  });

  // Capturar teclas antes que los modales subyacentes para que Esc cierre solo el Lightbox
  document.addEventListener('keydown', function (e) {
    if (!isOpen()) return;
    if (e.key === 'Escape') {
      e.preventDefault();
      e.stopImmediatePropagation();
      closeLightbox();
    } else if (e.key === 'ArrowRight') {
      e.preventDefault();
      step(1);
    } else if (e.key === 'ArrowLeft') {
      e.preventDefault();
      step(-1);
    }
  }, true);

  ensureStyles();
  window.KonnyxLightbox = { open: openLightbox, close: closeLightbox, isOpen: isOpen };
})();

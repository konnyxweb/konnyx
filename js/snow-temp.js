/**
 * KONNYX — Efecto temporal de nieve (Navidad / Año Nuevo)
 * Se desactiva automáticamente el 6 de enero de 2027 (00:00 hora local).
 */
(function () {
  'use strict';

  var EXPIRES_AT = new Date(2027, 0, 6, 0, 0, 0); // 6 de enero de 2027
  if (new Date() >= EXPIRES_AT) return;

  if (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
    return;
  }

  function initSnow() {
    if (document.getElementById('konnyx-snow-canvas')) return;

    var canvas = document.createElement('canvas');
    canvas.id = 'konnyx-snow-canvas';
    canvas.setAttribute('aria-hidden', 'true');
    canvas.style.cssText = [
      'position:fixed',
      'inset:0',
      'width:100%',
      'height:100%',
      'pointer-events:none',
      'z-index:60'
    ].join(';');
    document.body.appendChild(canvas);

    var ctx = canvas.getContext('2d');
    if (!ctx) {
      canvas.remove();
      return;
    }

    var width = 0;
    var height = 0;
    var flakes = [];
    var rafId = null;
    var running = true;

    function createFlake(randomY) {
      var isSmall = Math.random() < 0.7;
      return {
        x: Math.random() * width,
        y: randomY ? Math.random() * height : -10,
        r: isSmall ? Math.random() * 1.8 + 0.8 : Math.random() * 2.2 + 2.0,
        speedY: isSmall ? Math.random() * 0.7 + 0.35 : Math.random() * 1.1 + 0.7,
        driftAmp: Math.random() * 0.6 + 0.2,
        driftFreq: Math.random() * 0.015 + 0.005,
        phase: Math.random() * Math.PI * 2,
        opacity: isSmall ? Math.random() * 0.45 + 0.25 : Math.random() * 0.4 + 0.45
      };
    }

    function resize() {
      width = window.innerWidth;
      height = window.innerHeight;
      var dpr = Math.min(window.devicePixelRatio || 1, 2);
      canvas.width = Math.floor(width * dpr);
      canvas.height = Math.floor(height * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

      var targetCount = width < 768 ? 42 : 78;
      while (flakes.length < targetCount) flakes.push(createFlake(true));
      if (flakes.length > targetCount) flakes.length = targetCount;
    }

    function stopAndRemove() {
      running = false;
      if (rafId !== null) cancelAnimationFrame(rafId);
      window.removeEventListener('resize', resize);
      document.removeEventListener('visibilitychange', onVisibility);
      canvas.remove();
    }

    function draw() {
      if (!running) return;
      if (new Date() >= EXPIRES_AT) {
        stopAndRemove();
        return;
      }

      ctx.clearRect(0, 0, width, height);

      for (var i = 0; i < flakes.length; i++) {
        var f = flakes[i];
        f.phase += f.driftFreq;
        f.y += f.speedY;
        f.x += Math.sin(f.phase) * f.driftAmp;

        if (f.y > height + 10) {
          f.y = -10;
          f.x = Math.random() * width;
        }
        if (f.x > width + 10) f.x = -10;
        else if (f.x < -10) f.x = width + 10;

        ctx.beginPath();
        ctx.arc(f.x, f.y, f.r, 0, Math.PI * 2);
        ctx.fillStyle = 'rgba(226, 240, 255, ' + f.opacity.toFixed(2) + ')';
        ctx.fill();
      }

      rafId = requestAnimationFrame(draw);
    }

    function onVisibility() {
      if (document.hidden) {
        if (rafId !== null) {
          cancelAnimationFrame(rafId);
          rafId = null;
        }
      } else if (running && rafId === null) {
        rafId = requestAnimationFrame(draw);
      }
    }

    resize();
    window.addEventListener('resize', resize);
    document.addEventListener('visibilitychange', onVisibility);
    rafId = requestAnimationFrame(draw);
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initSnow);
  } else {
    initSnow();
  }
})();

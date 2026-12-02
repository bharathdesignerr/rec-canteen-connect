/**
 * REC Canteen Connect - Custom Food-Themed Mouse Cursor
 * Smooth desktop-only custom cursor (🍟 default -> 🍔 on interactive hover)
 * Zero interference with clicks, scrolling, forms, or touch devices.
 */
(function () {
  'use strict';

  if (window.__recFoodCursorInitialized) return;
  window.__recFoodCursorInitialized = true;

  var finePointerMQ = window.matchMedia && window.matchMedia('(hover: hover) and (pointer: fine)');
  if (!finePointerMQ || !finePointerMQ.matches) {
    return;
  }

  var INTERACTIVE_SELECTOR = [
    'a',
    'button',
    '.btn',
    '[role="button"]',
    'input[type="submit"]',
    'input[type="button"]',
    'input[type="checkbox"]',
    'input[type="radio"]',
    'select',
    'label[for]',
    '.product-card',
    '.canteen-card',
    '.category-card-item',
    '.nav-link',
    '.nav-dropdown-btn',
    '.mobile-nav-item',
    '.cart-btn',
    '.sidebar-link',
    '.showcase-thumb-item',
    '.showcase-dot',
    '.qty-stepper button',
    '.card[onclick]',
    '[onclick]'
  ].join(',');

  var cursorEl = null;
  var trailEl = null;
  var enabled = false;
  var visible = false;
  var rafId = null;

  var targetX = -100;
  var targetY = -100;
  var currX = -100;
  var currY = -100;
  var trailX = -100;
  var trailY = -100;
  var lastRawX = -100;

  function createElements() {
    if (cursorEl || !document.body) return;

    trailEl = document.createElement('div');
    trailEl.className = 'rec-food-cursor-trail';
    trailEl.setAttribute('aria-hidden', 'true');

    cursorEl = document.createElement('div');
    cursorEl.id = 'rec-food-cursor';
    cursorEl.className = 'rec-food-cursor';
    cursorEl.setAttribute('aria-hidden', 'true');
    cursorEl.innerHTML =
      '<span class="rec-food-cursor-dot"></span>' +
      '<span class="rec-food-cursor-icon">' +
      '  <span class="food-icon-default">&#x1F35F;</span>' +
      '  <span class="food-icon-hover">&#x1F354;</span>' +
      '</span>';

    document.body.appendChild(trailEl);
    document.body.appendChild(cursorEl);
  }

  function enableCursor() {
    if (enabled) return;
    createElements();
    if (!cursorEl) return;
    enabled = true;
    document.documentElement.classList.add('food-cursor-enabled');
  }

  function disableCursor() {
    enabled = false;
    visible = false;
    document.documentElement.classList.remove('food-cursor-enabled');
    if (cursorEl) cursorEl.classList.remove('is-visible', 'is-hover', 'is-pressed');
    if (trailEl) trailEl.classList.remove('is-visible', 'is-hover');
    if (rafId) {
      cancelAnimationFrame(rafId);
      rafId = null;
    }
  }

  function renderFrame() {
    if (!enabled || !cursorEl) {
      rafId = null;
      return;
    }

    currX += (targetX - currX) * 0.42;
    currY += (targetY - currY) * 0.42;
    trailX += (targetX - trailX) * 0.18;
    trailY += (targetY - trailY) * 0.18;

    cursorEl.style.transform = 'translate3d(' + currX.toFixed(2) + 'px, ' + currY.toFixed(2) + 'px, 0)';
    if (trailEl) {
      trailEl.style.transform = 'translate3d(' + trailX.toFixed(2) + 'px, ' + trailY.toFixed(2) + 'px, 0)';
    }

    var settled =
      Math.abs(targetX - currX) < 0.15 &&
      Math.abs(targetY - currY) < 0.15 &&
      Math.abs(targetX - trailX) < 0.2 &&
      Math.abs(targetY - trailY) < 0.2;

    if (settled) {
      currX = targetX;
      currY = targetY;
      trailX = targetX;
      trailY = targetY;
      cursorEl.style.transform = 'translate3d(' + currX + 'px, ' + currY + 'px, 0)';
      if (trailEl) {
        trailEl.style.transform = 'translate3d(' + trailX + 'px, ' + trailY + 'px, 0)';
      }
      cursorEl.style.setProperty('--cursor-tilt', '-8deg');
      rafId = null;
      return;
    }

    rafId = requestAnimationFrame(renderFrame);
  }

  function scheduleRender() {
    if (!rafId) {
      rafId = requestAnimationFrame(renderFrame);
    }
  }

  function updateHoverState(target) {
    if (!cursorEl || !target || target.nodeType !== 1) return;
    var interactive = target.closest(INTERACTIVE_SELECTOR);
    if (interactive) {
      cursorEl.classList.add('is-hover');
      if (trailEl) trailEl.classList.add('is-hover');
    } else {
      cursorEl.classList.remove('is-hover');
      if (trailEl) trailEl.classList.remove('is-hover');
    }
  }

  function init() {
    if (!document.body) return;
    enableCursor();

    document.addEventListener(
      'mousemove',
      function (e) {
        if (!finePointerMQ.matches) {
          disableCursor();
          return;
        }
        if (!enabled) enableCursor();

        var dx = lastRawX < 0 ? 0 : e.clientX - lastRawX;
        lastRawX = e.clientX;
        targetX = e.clientX;
        targetY = e.clientY;

        if (!visible) {
          currX = targetX;
          currY = targetY;
          trailX = targetX;
          trailY = targetY;
          visible = true;
          cursorEl.classList.add('is-visible');
          if (trailEl) trailEl.classList.add('is-visible');
        }

        // Subtle directional tilt while moving
        var tilt = Math.max(-14, Math.min(14, -8 + dx * 0.45));
        cursorEl.style.setProperty('--cursor-tilt', tilt.toFixed(1) + 'deg');

        updateHoverState(e.target);
        scheduleRender();
      },
      { passive: true }
    );

    document.addEventListener(
      'mouseover',
      function (e) {
        if (enabled && visible) updateHoverState(e.target);
      },
      { passive: true }
    );

    document.addEventListener(
      'mousedown',
      function () {
        if (enabled && cursorEl) cursorEl.classList.add('is-pressed');
      },
      { passive: true }
    );

    document.addEventListener(
      'mouseup',
      function () {
        if (enabled && cursorEl) cursorEl.classList.remove('is-pressed');
      },
      { passive: true }
    );

    document.addEventListener('mouseleave', function () {
      visible = false;
      if (cursorEl) cursorEl.classList.remove('is-visible', 'is-pressed');
      if (trailEl) trailEl.classList.remove('is-visible');
    });

    document.addEventListener('mouseenter', function () {
      if (enabled && targetX >= 0) {
        visible = true;
        if (cursorEl) cursorEl.classList.add('is-visible');
        if (trailEl) trailEl.classList.add('is-visible');
      }
    });

    // Respect touch interactions on hybrid devices
    window.addEventListener(
      'touchstart',
      function () {
        disableCursor();
      },
      { passive: true }
    );

    if (typeof finePointerMQ.addEventListener === 'function') {
      finePointerMQ.addEventListener('change', function (evt) {
        if (!evt.matches) disableCursor();
      });
    }
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();

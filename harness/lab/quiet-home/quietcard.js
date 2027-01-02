/* A CARD'S PLAYER, QUIET (a first build, to be pressed on a page: the owner, Jan 2, 4:36 AM, "Should it stay the same or get quiet?" and 4:47, "Ok on the player").
 * The whole screen's own (lib/ownink.js) worn by a card: one line in the drawing's own ink, along the foot of its own paper, as it plays. Nothing comes under the
 * drawing any more, so nothing below it moves. Touched, it waits, and its marks are there; at its end all of it is gone. */
(function () {
  'use strict';
  var doc = document, I = window.SkriblImmersive, UNDER = window.QUIET !== 'on';      // (under the drawing, or on its paper)
  function make(tag, cls, host, label) { var e = doc.createElement(tag); e.className = cls; if (tag === 'button') e.type = 'button'; if (label) e.setAttribute('aria-label', label); if (host) host.appendChild(e); return e; }
  function wear(el) {
    var me = el._skriblInline, line = el._line || el.nextElementSibling, O = window.SkriblOwnInk;
    if (!me || !O || el._quiet || !line || !line.classList.contains('skribl-inline-line')) return;
    var box = UNDER ? make('div', 'qc-under') : el, bar = make('div', 'player-bar qc-bar', box), was = {};
    if (UNDER) { line.parentNode.insertBefore(box, line.nextSibling); box._of = el; box.classList.toggle('is-shaped', el.classList.contains('is-shaped')); box.style.setProperty('--skribl-ar', el.style.getPropertyValue('--skribl-ar') || '1.7778'); }
    // What it reads and presses: the card's own, each by the name the whole screen's band has for it.
    var play = make('button', 'player-btn primary', bar, 'Play'), loop = make('button', 'qc-loop', bar, 'Loop'), L = line.querySelector('.skribl-inline-loop'), M = line.querySelector('.skribl-inline-mute'), F = line.querySelector('.skribl-inline-full');
    play.addEventListener('click', function () { me.toggle(); }); loop.addEventListener('click', function () { L.click(); });
    [line.querySelector('.skribl-inline-scrub'), line.querySelector('.skribl-inline-say'), M].forEach(function (e) { if (e) bar.appendChild(e); });
    function tell() {
      var on = el.classList.contains('is-playing'), l = L && L.getAttribute('aria-pressed') || 'false';
      if (was.on !== on) play.setAttribute('aria-label', (was.on = on) ? 'Pause' : 'Play');
      if (was.l !== l) loop.setAttribute('aria-pressed', was.l = l);
      if (M) M.hidden = el.classList.contains('is-silent');
    }
    tell();
    var had = doc.activeElement;
    el._quiet = O.wear(box, bar, UNDER ? { pages: function () { return me.parts && me.parts().pages; } } : { canvas: function () { var c = el.querySelector('.skribl-inline-canvas'); return c && !c.hidden ? c : null; },
      photo: function () { var p = me.parts && me.parts().page; return !!(p && p.photo); }, pages: function () { return me.parts && me.parts().pages; } });
    if (!el._quiet) return;
    // (The whole screen hands the keys to its Play as it opens. A card takes them from nobody: on an iPhone it stood there with a ring round it.)
    if (doc.activeElement !== had) { if (had && had !== doc.body) had.focus({ preventScroll: true }); else doc.activeElement.blur(); }
    var foot = bar.querySelector('.own-foot'), full = make('button', 'qc-full', foot, 'Full screen');
    full.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path class="own-gap" d="M4.500 9V5.500a1 1 0 0 1 1-1H9M15 4.500h3.500a1 1 0 0 1 1 1V9M19.500 15v3.500a1 1 0 0 1-1 1H15M9 19.500H5.500a1 1 0 0 1-1-1V15"/><path d="M4.500 9V5.500a1 1 0 0 1 1-1H9M15 4.500h3.500a1 1 0 0 1 1 1V9M19.500 15v3.500a1 1 0 0 1-1 1H15M9 19.500H5.500a1 1 0 0 1-1-1V15"/></svg>';
    full.addEventListener('click', function (e) { e.stopPropagation(); F.click(); });
    // (A mouse that only goes over it opens nothing here, where its marks are close by: it opens as it is dragged.)
    foot.addEventListener('pointerenter', function (e) { if (e.target.classList && e.target.classList.contains('own-line')) e.stopImmediatePropagation(); }, true);
    // A press on its marks is theirs, and not the drawing's.
    ['click', 'pointerdown', 'keydown'].forEach(function (k) { foot.addEventListener(k, function (e) { e.stopPropagation(); }); });
    new MutationObserver(function () { tell(); ends(); }).observe(el, { attributes: true, attributeFilter: ['class'] });
    if (L) new MutationObserver(tell).observe(L, { attributes: true });
    function ends() { var s = me.state(), end = s.state !== 'playing' && s.totalMs > 0 && s.elapsedMs >= s.totalMs - 1; if (was.end !== end) { el.classList.toggle('qc-end', was.end = end); if (UNDER) box.classList.toggle('qc-ended', end); } if (UNDER) box.classList.toggle('qc-away', el.classList.contains('is-immersive')); }      // (said on the box itself: the drawing is put in a stage of its own as it has the whole screen, and stays in it)
    ends();
    /* THE ROOM FOR IT OPENS as the drawing is pressed, once, and nothing moves by itself after that: at the end the line goes and the room stays, since a heart is about to be
     * pressed just then. It shuts when nobody can see it. */
    if (UNDER) {
      box.addEventListener('transitionend', function (e) { if (e.target === box && e.propertyName === 'height') box.classList.toggle('is-there', box.classList.contains('is-open')); });
      box.style.height = '0'; void box.offsetWidth; box.classList.add('is-open'); box.style.height = '';
      if (matchMedia('(prefers-reduced-motion: reduce)').matches) box.classList.add('is-there');
      foot.addEventListener('pointerdown', taken, true);
      var drawn = line.querySelector('.rl-drawn'), made = make('span', 'qc-made', foot); made.innerHTML = drawn && !drawn.hidden ? drawn.innerHTML.replace(/<span class="rl-m"> · <\/span>|\s·\s/g, '') : '';
      if (!made.textContent) { var d = JSON.parse(el.getAttribute('data-skribl-line') || '{}'), s = Math.round((d.drawn || 0) / 1000); made.textContent = d.pages > 1 ? d.pages + ' pages' : s ? 'Drawn in ' + (s < 60 ? s + ' sec' : Math.round(s / 60) + ' min') : ''; }
      new IntersectionObserver(function (e) { var out = !e[e.length - 1].isIntersecting && el.classList.contains('qc-end'); if (out) box.classList.remove('is-open'); else if (!el.classList.contains('qc-end')) box.classList.add('is-open'); }, { rootMargin: '200px' }).observe(el);
      new MutationObserver(function () { if (el.classList.contains('is-playing')) box.classList.add('is-open'); }).observe(el, { attributes: true, attributeFilter: ['class'] });
    }
  }
  /* OVER THE DRAWING'S FOOT a tap is the drawing's, as anywhere on it, and a finger that sets off sideways has the line. */
  function taken(e) {
    var l = e.target.closest && e.target.closest('.own-line'), el = l && l.closest('.qc-under')._of, x = e.clientX, y = e.clientY;
    if (!l || e._qc || !el || y >= el.getBoundingClientRect().bottom) return;
    e.stopPropagation(); e.stopImmediatePropagation();
    function done() { removeEventListener('pointermove', go, true); removeEventListener('pointerup', up, true); removeEventListener('pointercancel', done, true); }
    function go(m) { if (m.pointerId !== e.pointerId || Math.abs(m.clientX - x) < 7) return; done(); var d = new PointerEvent('pointerdown', { bubbles: true, cancelable: true, pointerId: e.pointerId, pointerType: e.pointerType, isPrimary: true, button: 0, buttons: 1, clientX: m.clientX, clientY: m.clientY }); d._qc = 1; l.dispatchEvent(d); }
    function up(m) { done(); if (Math.hypot(m.clientX - x, m.clientY - y) < 7) el._skriblInline.toggle(); }
    addEventListener('pointermove', go, true); addEventListener('pointerup', up, true); addEventListener('pointercancel', done, true);
  }
  function begin(el) { if (el._quiet || el._quietly) return; el._quietly = 1; el.classList.add('qc'); I && I.warm(); (function wait(n) { if (window.SkriblOwnInk) wear(el); else if (n) setTimeout(function () { wait(n - 1); }, 40); })(200); }
  new MutationObserver(function (all) { all.forEach(function (m) { var e = m.target; if (e.classList && e.classList.contains('skribl-inline') && !e.classList.contains('is-words') && e.hasAttribute('data-skribl-id') && e.classList.contains('is-playing') && !e.classList.contains('is-immersive')) begin(e); }); })
    .observe(doc.documentElement, { subtree: true, attributes: true, attributeFilter: ['class'] });
  doc.documentElement.classList.add('quiet-cards', UNDER ? 'qc-is-under' : 'qc-is-on');
})();

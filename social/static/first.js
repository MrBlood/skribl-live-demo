/* THE FIRST STEPS (first.html, first.py; the owner's "All yes", Nov 29, to
 * the first-steps mock's A): three short screens after joining.
 *
 * EACH STEP IS ITS OWN ADDRESS (?step=), so Next, Not now and Back are links
 * that work without this file. With it, a step glides into the next: the one
 * leaving fades a little to the side it is left towards, then the next
 * fades in from the other side (KIND, NEVER JUMPY). Under Reduce Motion one
 * takes the other's place where it stands. The browser's Back and the
 * step's own arrow go to the step before, through the history this keeps;
 * focus goes to the step's title, so a screen reader hears where it is.
 *
 * THE DRAWINGS PLAY BY THEMSELVES, one at a time (the player's own rule): the
 * artists' one after another from the top, and Blooby's card; a step left
 * stops its own. Under Reduce Motion nothing starts: each is its finished
 * drawing, a tap away from playing.
 */
(function () {
  'use strict';
  var doc = document;
  var box = doc.querySelector('[data-first]');
  if (!box) return;
  var steps = Array.prototype.slice.call(box.querySelectorAll('[data-fs-step]'));
  var reduced = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
  function still() { return !!(reduced && reduced.matches); }
  var OUT_MS = 180, pushed = 0;

  function stepEl(n) { return box.querySelector('[data-fs-step="' + n + '"]'); }
  function current() { return steps.filter(function (s) { return !s.hidden; })[0] || steps[0]; }
  function numberOf(s) { return +s.getAttribute('data-fs-step'); }
  function fromAddress() {
    var m = /[?&]step=(\d+)/.exec(window.location.search);
    var n = m ? +m[1] : 1;
    return Math.max(1, Math.min(steps.length, n));
  }

  /* ---- the drawings ------------------------------------------------------- */
  function playersIn(s) {
    if (!window.SkriblInline) return [];
    window.SkriblInline.mount(s);
    return Array.prototype.slice.call(s.querySelectorAll('[data-skribl-inline]'))
      .map(function (el) { return el._skriblInline; }).filter(Boolean);
  }
  function stopIn(s) {
    if (!s) return;
    s._fsRun = (s._fsRun || 0) + 1;
    playersIn(s).forEach(function (pl) { if (pl.state().state === 'playing') pl.pause(); });
  }
  /* One after another from the top; a step left, or one played by a tap,
     ends the run (the player plays one drawing at a time). */
  function playIn(s) {
    if (still()) return;
    var list = playersIn(s), run = s._fsRun = (s._fsRun || 0) + 1, i = 0;
    function next() {
      if (s._fsRun !== run || current() !== s || i >= list.length) return;
      /* A post's player fetches its drawing when it is asked to play (as
         Flows asks, watch.js): nothing loads before. */
      /* One wrapped in paper waits for a tap that opens it (Wrap, step 3). */
      var pl = list[i++];
      if (pl.el.classList.contains('is-wrapped')) next(); else pl.play();
    }
    s._fsNext = next;
    next();
  }
  box.addEventListener('skribl:ended', function (e) {
    var s = e.target && e.target.closest ? e.target.closest('[data-fs-step]') : null;
    if (s && s === current() && s._fsNext) s._fsNext();
  });

  /* ---- moving ------------------------------------------------------------- */
  function settle(s) {
    window.scrollTo(0, 0);
    var t = s.querySelector('.fs-title');
    if (t) t.focus({ preventScroll: true });
    playIn(s);
  }
  function show(n) {
    var from = current(), to = stepEl(n);
    if (!to || to === from) return;
    var ahead = numberOf(to) > numberOf(from);
    stopIn(from);
    if (still()) {
      from.hidden = true;
      to.hidden = false;
      settle(to);
      return;
    }
    from.classList.add(ahead ? 'is-out-back' : 'is-out-on');
    var done = false;
    function swap(e) {
      if (done || (e && (e.target !== from || e.propertyName !== 'opacity'))) return;
      done = true;
      from.removeEventListener('transitionend', swap);
      from.hidden = true;
      from.classList.remove('is-out-back', 'is-out-on');
      to.classList.add(ahead ? 'is-in-on' : 'is-in-back');
      to.hidden = false;
      void to.offsetWidth;
      to.classList.remove('is-in-on', 'is-in-back');
      settle(to);
    }
    from.addEventListener('transitionend', swap);
    setTimeout(swap, OUT_MS + 80);
  }
  function go(n, href) {
    var cur = numberOf(current());
    if (n === cur) return;
    /* Back to the step before, where this page came from: the history's own
       step back, so Forward still works. */
    if (n < cur && pushed > 0) { window.history.back(); return; }
    try {
      if (n < cur) window.history.replaceState({ fs: n }, '', href);
      else { window.history.pushState({ fs: n }, '', href); pushed++; }
    } catch (e) { window.location.assign(href); return; }
    show(n);
  }
  box.addEventListener('click', function (e) {
    var a = e.target.closest ? e.target.closest('a[data-fs-go]') : null;
    if (!a || e.defaultPrevented || e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    e.preventDefault();
    go(+a.getAttribute('data-fs-go'), a.getAttribute('href'));
  });
  window.addEventListener('popstate', function (e) {
    var n = (e.state && e.state.fs) || fromAddress();
    if (numberOf(current()) > n && pushed > 0) pushed--;
    else if (numberOf(current()) < n) pushed++;
    show(n);
  });

  try { window.history.replaceState({ fs: numberOf(current()) }, '', window.location.href); } catch (e) { /* the links still go */ }
  playIn(current());
})();

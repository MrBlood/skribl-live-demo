/* What a page says of the face on it, to the rig (App.swift reads window.LAB()): how its eyes are, and everything that has happened since it came, by the page's clock. */
(function () {
  const trail = [], T = () => Math.round(performance.now()), errs = []; let last = '';
  const say = (w) => { trail.push(T() + ' ' + w); if (trail.length > 80) trail.shift(); };
  addEventListener('error', (e) => errs.push(T() + ' ' + e.message + ' @' + (e.filename || '?') + ':' + e.lineno)); document.addEventListener('securitypolicyviolation', (e) => errs.push('csp ' + e.violatedDirective + ' ' + e.blockedURI));
  for (const n of ['pointerdown', 'pointerup', 'pointercancel', 'contextmenu', 'selectstart', 'touchcancel']) addEventListener(n, () => say(n), true);
  try { sessionStorage.setItem('blooby.splash.launch', '1'); localStorage.setItem('blooby.splash.v1', '1'); } catch (e) { /* none */ }
  (function look() { const f = document.querySelector('.prof-face [data-skribl-face]'), b = f && f._skriblBlink, m = b ? b.state().mode : f && f._skriblPlayer ? (f._skriblPlayer.state().state === 'playing' ? 'drawing' : 'drawn') : '-'; if (m !== last) { last = m; say(m); } requestAnimationFrame(look); })();
  window.LAB = () => {
    if (!document.body) return '';      // (asked before the page has one, it threw, and the page was told of it as an error of its own)
    const box = {}, put = (n, s) => { const e = document.querySelector(s); if (!e) return; const r = e.getBoundingClientRect(); if (r.width && r.height && (!e.checkVisibility || e.checkVisibility({ visibilityProperty: true }))) box[n] = [r.left, r.top, r.width, r.height].map((v) => +v.toFixed(1)); };
    put('face', '.prof-face'); put('row', '#faceSheet.is-open [data-step=doors]:not([hidden]) [data-face-blink]'); put('stage', '[data-step=blink]:not([hidden]) [data-blink-stage]'); put('use', '[data-step=blink]:not([hidden]) [data-blink-use]'); put('undo', '[data-step=blink]:not([hidden]) .blink-undo');
    const vv = window.visualViewport || { scale: 1, offsetTop: 0 }, use = document.querySelector('[data-blink-use]');
    return JSON.stringify({ at: location.pathname, mode: last, sel: String(getSelection()), scroll: Math.round((document.scrollingElement || document.body).scrollTop || document.body.scrollTop), zoom: +vv.scale.toFixed(3), top: Math.round(vv.offsetTop), errs, trail: trail.slice(-30).join(' | '), can: !!use && !use.disabled, note: ((document.querySelector('.note') || {}).textContent || '').trim(), box });
  };
})();

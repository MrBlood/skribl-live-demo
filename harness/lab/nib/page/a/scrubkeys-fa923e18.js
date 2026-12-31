
(function (global) {
'use strict';
var STEP = 2;
var PAGE = 10;
function clamp(v) { return v < 0 ? 0 : (v > 100 ? 100 : v); }
function attach(el, opts) {
if (!el || !opts || typeof opts.seek !== 'function') return;
if (el._skriblScrub) return;
el._skriblScrub = true;
el.setAttribute('role', 'slider');
el.setAttribute('tabindex', '0');
if (!el.hasAttribute('aria-valuemin')) el.setAttribute('aria-valuemin', '0');
if (!el.hasAttribute('aria-valuemax')) el.setAttribute('aria-valuemax', '100');
if (!el.getAttribute('aria-label') && !el.getAttribute('aria-labelledby'))
el.setAttribute('aria-label', 'Scrub');
sync(el, typeof opts.frac === 'function' ? opts.frac() : 0);
el.addEventListener('keydown', function (e) {
if (e.altKey || e.ctrlKey || e.metaKey) return;
var now = (typeof opts.frac === 'function' ? opts.frac() : 0) * 100;
var next = null;
switch (e.key) {
case 'ArrowRight': case 'ArrowUp':   next = now + STEP; break;
case 'ArrowLeft':  case 'ArrowDown': next = now - STEP; break;
case 'PageUp':                       next = now + PAGE; break;
case 'PageDown':                     next = now - PAGE; break;
case 'Home':                         next = 0; break;
case 'End':                          next = 100; break;
default: return;
}
e.preventDefault();
next = clamp(next);
opts.seek(next / 100);
sync(el, next / 100);
});
}
function sync(el, frac) {
if (!el) return;
var pct = Math.round(clamp((frac || 0) * 100));
el.setAttribute('aria-valuenow', String(pct));
el.setAttribute('aria-valuetext', pct + '%');
}
global.SkriblScrub = { attach: attach, sync: sync, STEP: STEP };
})(window);

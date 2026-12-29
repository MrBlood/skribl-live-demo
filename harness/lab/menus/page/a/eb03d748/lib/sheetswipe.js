
(function () {
'use strict';
var GRAB_ZONE = 60;
var CLOSE_AT = 80;
var FLICK = 0.5;
var SLOP = 6;
function point(e) {
if (window.SkriblEventPoint) return window.SkriblEventPoint.at(e);
return (e.touches && e.touches[0]) || (e.changedTouches && e.changedTouches[0]) || e;
}
function isBottomSheet(sheet) {
if (!sheet.offsetWidth) return false;
var p = sheet.offsetParent;
var top = (p ? p.getBoundingClientRect().top + p.clientTop : 0) + sheet.offsetTop;
return Math.abs(top + sheet.offsetHeight - window.innerHeight) <= 3;
}
function scrollerFor(target, sheet) {
for (var el = target; el; el = el.parentElement) {
if (el.scrollHeight > el.clientHeight + 1) {
var oy = getComputedStyle(el).overflowY;
if (oy === 'auto' || oy === 'scroll') return el;
}
if (el === sheet) break;
}
return null;
}
var SLIDE_MS = 220;
function settle(sheet) {
if (typeof sheet.getAnimations !== 'function') return;
sheet.getAnimations().forEach(function (a) {
if (typeof CSSTransition === 'undefined' || !(a instanceof CSSTransition)) {
try { a.finish(); } catch (e) {}
}
});
}
function unslide(sheet) {
clearTimeout(sheet._slideT);
sheet._slideT = null;
sheet.style.transition = '';
sheet.style.transform = '';
sheet.style.animation = '';
sheet.style.pointerEvents = '';
sheet._dragDy = 0;
(sheet._slideFades || []).forEach(function (f) {
f.el.style.transition = '';
f.el.style[f.prop] = '';
});
sheet._slideFades = null;
}
function slideOut(sheet, opts) {
opts = opts || {};
var done = opts.done || function () {};
if (!sheet) { done(); return; }
if (sheet._slideT) return;
var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
settle(sheet);
if (reduce || sheet.hidden || !isBottomSheet(sheet)) { unslide(sheet); done(); return; }
var rest = window.innerHeight - sheet.getBoundingClientRect().top + 12;
var cur = getComputedStyle(sheet).transform || 'none';
var m = /^matrix\(([^)]+)\)$/.exec(cur);
if (!m && cur !== 'none') { unslide(sheet); done(); return; }
var v = m ? m[1].split(',').map(parseFloat) : [1, 0, 0, 1, 0, 0];
var mat = function (ty) { return 'matrix(' + [v[0], v[1], v[2], v[3], v[4], ty].join(', ') + ')'; };
sheet.style.animation = 'none';
sheet.style.transition = 'none';
sheet.style.transform = mat(v[5]);
sheet.style.pointerEvents = 'none';
void sheet.offsetHeight;
sheet.style.transition = 'transform ' + SLIDE_MS + 'ms cubic-bezier(.3, .1, .4, 1)';
sheet.style.transform = mat(v[5] + rest);
var fades = [];
(opts.fade || []).forEach(function (el) { if (el) fades.push({ el: el, prop: 'opacity', to: '0' }); });
(opts.fadeBg || []).forEach(function (el) { if (el) fades.push({ el: el, prop: 'backgroundColor', to: 'transparent' }); });
fades.forEach(function (f) {
f.el.style.transition = (f.prop === 'opacity' ? 'opacity ' : 'background-color ') + SLIDE_MS + 'ms ease';
f.el.style[f.prop] = f.to;
});
sheet._slideFades = fades;
sheet._slideT = setTimeout(function () {
sheet._slideT = null;
done();
unslide(sheet);
}, SLIDE_MS);
}
function slideIn(sheet) {
if (!sheet || sheet.hidden || typeof sheet.animate !== 'function') return;
var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
if (reduce || !isBottomSheet(sheet)) return;
var cur = getComputedStyle(sheet).transform || 'none';
var m = /^matrix\(([^)]+)\)$/.exec(cur);
if (!m && cur !== 'none') return;
var v = m ? m[1].split(',').map(parseFloat) : [1, 0, 0, 1, 0, 0];
var h = sheet.getBoundingClientRect().height;
var mat = function (ty) { return 'matrix(' + [v[0], v[1], v[2], v[3], v[4], ty].join(', ') + ')'; };
sheet.animate([{ transform: mat(v[5] + h) }, { transform: mat(v[5]) }],
{ duration: 300, easing: 'cubic-bezier(0.4, 0.0, 0.2, 1.1)' });
}
function attach(sheet, opts) {
if (!sheet || sheet._skriblSheetSwipe) return;
sheet._skriblSheetSwipe = true;
opts = opts || {};
var close = opts.close;
var handle = opts.handle || null;
var canClose = opts.canClose || function () { return true; };
var tracking = false, dragging = false, fromTop = false, scroller = null;
var sx = 0, sy = 0, dy = 0, lastY = 0, lastT = 0, vel = 0, base = '';
function reset() {
tracking = false; dragging = false; dy = 0; vel = 0;
sheet._dragDy = 0;
sheet.style.transition = '';
sheet.style.transform = '';
}
function onTouchStart(e) {
if (dragging) reset();
tracking = false;
if (!e.touches || e.touches.length !== 1 || !canClose() || !isBottomSheet(sheet)) return;
if (e.target.closest && e.target.closest('input, textarea, select')) return;
var p = point(e);
settle(sheet);
tracking = true; dragging = false; dy = 0; vel = 0;
sx = p.clientX; sy = lastY = p.clientY; lastT = e.timeStamp || Date.now();
scroller = scrollerFor(e.target, sheet);
fromTop = (handle && handle.contains(e.target)) ||
(p.clientY - sheet.getBoundingClientRect().top <= GRAB_ZONE &&
!(scroller && scroller.scrollTop > 0));
}
function onTouchMove(e) {
if (!tracking) return;
var p = point(e), d = p.clientY - sy, dx = p.clientX - sx;
if (!dragging) {
var mayDismiss = d > 0 && Math.abs(d) >= Math.abs(dx) &&
(fromTop || !scroller || scroller.scrollTop <= 0);
if (Math.abs(d) < SLOP && Math.abs(dx) < SLOP) {
if (mayDismiss && e.cancelable) e.preventDefault();
return;
}
if (!mayDismiss) { tracking = false; return; }
dragging = true;
settle(sheet);
base = getComputedStyle(sheet).transform;
if (!base || base === 'none') base = '';
sheet.style.transition = 'none';
}
if (e.cancelable) e.preventDefault();
var now = e.timeStamp || Date.now();
vel = (p.clientY - lastY) / Math.max(1, now - lastT);
lastY = p.clientY; lastT = now;
dy = Math.max(0, d);
sheet._dragDy = dy;
sheet.style.transform = (base ? base + ' ' : '') + 'translateY(' + dy + 'px)';
}
function onTouchEnd(e) {
if (!tracking) return;
var still = ((e && e.timeStamp) || Date.now()) - lastT > 100;
var was = dragging, pulled = dy, fast = still ? 0 : vel;
tracking = false; dragging = false;
if (!was) return;
if (pulled > CLOSE_AT || (pulled > 24 && fast > FLICK)) close();
if (sheet._slideT) return;
sheet._dragDy = 0;
sheet.style.transition = '';
sheet.style.transform = '';
}
function onTouchCancel() {
if (!tracking) return;
reset();
}
sheet.addEventListener('touchstart', onTouchStart, { passive: true });
sheet.addEventListener('touchmove', onTouchMove, { passive: false });
sheet.addEventListener('touchend', onTouchEnd);
sheet.addEventListener('touchcancel', onTouchCancel);
if (handle) {
handle.addEventListener('click', function (e) {
e.stopPropagation();
if (canClose()) close();
});
}
}
function overKeys(overlay, sheet) {
var vv = window.visualViewport, on = !overlay.hidden && window.innerWidth <= 640 && !!vv;
overlay.style.top = on ? vv.offsetTop + 'px' : '';
overlay.style.bottom = on ? 'auto' : '';
overlay.style.height = on ? vv.height + 'px' : '';
if (sheet) sheet.style.maxHeight = on ? Math.max(200, vv.height - 12) + 'px' : '';
}
window.SkriblSheetSwipe = { attach: attach, isBottomSheet: isBottomSheet, overKeys: overKeys,
slideIn: slideIn, slideOut: slideOut, cancelSlide: unslide };
}());


(function (global) {
'use strict';
var doc = global.document;
function wire(header, canvas) {
if (!header || !canvas) return;
var queued = false;
function check() {
queued = false;
var a = header.getBoundingClientRect(), b = canvas.getBoundingClientRect();
var scrolled = (global.scrollY || doc.documentElement.scrollTop || 0) > 1;
var over = scrolled || (!doc.body.classList.contains('on-bloob') && a.bottom > b.top + 1 && a.top < b.bottom - 1 && a.right > b.left && a.left < b.right);
header.classList.toggle('over-canvas', over);
doc.documentElement.style.setProperty('--header-foot', Math.round(a.bottom) + 'px');
}
function later() {
if (queued) return;
queued = true;
global.requestAnimationFrame(check);
}
global.addEventListener('scroll', later, { passive: true });
global.addEventListener('resize', later);
doc.addEventListener('transitionend', function (e) { if (e.propertyName === 'transform' && (e.target === header || e.target.contains(canvas))) later(); });
if (global.visualViewport) {
global.visualViewport.addEventListener('scroll', later, { passive: true });
global.visualViewport.addEventListener('resize', later);
}
if (typeof global.ResizeObserver === 'function') {
var ro = new global.ResizeObserver(later);
ro.observe(canvas);
ro.observe(doc.body);
}
check();
}
global.SkriblHeaderGlass = { wire: wire };
})(window);

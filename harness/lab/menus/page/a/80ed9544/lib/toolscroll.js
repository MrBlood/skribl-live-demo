
(function () {
'use strict';
var bar = document.getElementById('toolBar') || document.querySelector('.flip-tools');
if (!bar) return;
var nudged = false;
var timers = [];
function publishTop() {
var r = bar.getBoundingClientRect();
document.documentElement.style.setProperty('--tb-top', Math.round(r.top) + 'px');
}
function fit() {
bar.classList.add('tb-scroll');
var overflows = bar.scrollWidth > bar.clientWidth + 1;
if (!overflows) bar.classList.remove('tb-scroll');
publishTop();
return overflows;
}
function cancel() {
timers.forEach(clearTimeout);
timers = [];
}
function nudge() {
if (nudged) return;
nudged = true;
var still = false;
try { still = window.matchMedia('(prefers-reduced-motion: reduce)').matches; } catch (e) {   }
if (still) return;
timers.push(setTimeout(function () {
bar.scrollTo({ left: bar.scrollWidth - bar.clientWidth, behavior: 'smooth' });
timers.push(setTimeout(function () {
bar.scrollTo({ left: 0, behavior: 'smooth' });
}, 900));
}, 700));
}
['pointerdown', 'wheel', 'touchstart'].forEach(function (k) {
bar.addEventListener(k, cancel, { passive: true });
});
window.addEventListener('resize', function () { fit(); });
window.addEventListener('scroll', publishTop, { passive: true });
function start() {
if (fit()) nudge();
}
if (document.readyState === 'complete') start();
else window.addEventListener('load', start);
})();

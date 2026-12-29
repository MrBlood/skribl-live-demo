
(function (global) {
'use strict';
var BARS = ['.flip-tools', '.toolbar', '#pagebar', '#selbar', '#strip',
'.addcol', '#addTakePill'];
var POPS = ['#toolTray', '#shapePop', '#stampPop'];
var TARGETS = BARS.concat(POPS);
var WARNING = ['failed', 'partial'];
function isWarning(el) {
for (var i = 0; i < WARNING.length; i++)
if (el.classList.contains(WARNING[i])) return true;
return false;
}
var GAP = 8;
function setFlag(el, name, on) {
if (el.classList.contains(name) === on) return;
if (on) el.classList.add(name); else el.classList.remove(name);
}
function setLift(el, px) {
var want = px > 0 ? px + 'px' : '';
if (el.style.getPropertyValue('--pill-lift') === want) return;
if (want) el.style.setProperty('--pill-lift', want);
else el.style.removeProperty('--pill-lift');
}
function hits(el, list, dy) {
list = list || TARGETS;
dy = dy || 0;
var r = el.getBoundingClientRect();
if (!r.width || !r.height) return false;
var rt = r.top - dy, rb = r.bottom - dy;
for (var i = 0; i < list.length; i++) {
var c = global.document.querySelector(list[i]);
if (!c) continue;
var b = c.getBoundingClientRect();
if (!b.width || !b.height) continue;
if (!(r.right <= b.left || r.left >= b.right ||
rb <= b.top || rt >= b.bottom)) return true;
}
return false;
}
function currentLift(el) {
var v = parseFloat(el.style.getPropertyValue('--pill-lift'));
return v > 0 ? v : 0;
}
function wantLift(el, list) {
var r = el.getBoundingClientRect();
if (!r.width || !r.height) return 0;
var lift = currentLift(el);
var unliftedBottom = r.bottom + lift;
var half = (global.innerHeight || 0) / 2;
var top = Infinity;
for (var i = 0; i < list.length; i++) {
var c = global.document.querySelector(list[i]);
if (!c) continue;
var b = c.getBoundingClientRect();
if (!b.width || !b.height) continue;
if (b.bottom < half) continue;
if (r.right <= b.left || r.left >= b.right) continue;
if (b.top < top) top = b.top;
}
if (top === Infinity) return 0;
return Math.max(0, unliftedBottom - (top - GAP));
}
function sync(el) {
if (el.hidden || !el.classList.contains('show')) {
setFlag(el, 'blocked', false);
return;
}
var warning = isWarning(el);
var lift = wantLift(el, warning ? TARGETS : BARS);
var r = el.getBoundingClientRect();
var liftedTop = (r.top + currentLift(el)) - lift;
if (lift > 0 && liftedTop >= GAP) {
if (!warning && hits(el, POPS, lift - currentLift(el))) {
setFlag(el, 'lifted', false);
setLift(el, 0);
setFlag(el, 'blocked', true);
return;
}
setLift(el, lift);
setFlag(el, 'lifted', true);
setFlag(el, 'blocked', false);
return;
}
setFlag(el, 'lifted', false);
setLift(el, 0);
setFlag(el, 'blocked', !warning && hits(el));
}
function watch(el) {
if (!el || el.__pillFit) return;
el.__pillFit = true;
var pending = false;
var soon = function () {
if (pending) return;
pending = true;
global.requestAnimationFrame(function () { pending = false; sync(el); });
};
if (typeof MutationObserver !== 'undefined') {
new MutationObserver(soon).observe(el, {
attributes: true, attributeFilter: ['class', 'hidden']
});
}
global.addEventListener('resize', soon);
global.addEventListener('orientationchange', soon);
global.addEventListener('scroll', soon, true);
if (typeof ResizeObserver !== 'undefined') {
var ro = new ResizeObserver(soon);
for (var i = 0; i < TARGETS.length; i++) {
var c = global.document.querySelector(TARGETS[i]);
if (c) ro.observe(c);
}
}
soon();
}
function init() {
watch(global.document.getElementById('autosaveStatus'));
}
if (global.document.readyState === 'loading')
global.document.addEventListener('DOMContentLoaded', init);
else init();
global.SkriblPillFit = { watch: watch, sync: sync, TARGETS: TARGETS };
})(window);

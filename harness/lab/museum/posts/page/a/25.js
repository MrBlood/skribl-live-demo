
(function (global) {
'use strict';
var ASLEEP = 'chrome-asleep';
var MS = 2500;
var STILL = 3;
function attach(root, o) {
if (!root) return null;
o = o || {};
var ms = o.ms || MS;
var awake = o.awake || function () { return false; };
var on = false, timer = 0, last = null;
function wake() {
root.classList.remove(ASLEEP);
arm();
}
function arm() {
clearTimeout(timer);
if (!on) return;
timer = setTimeout(function () {
if (!on) return;
if (awake()) { arm(); return; }
root.classList.add(ASLEEP);
}, ms);
}
function moved(e) {
if (e.pointerType === 'touch') return;
var p = [e.clientX, e.clientY];
var far = !last || Math.abs(p[0] - last[0]) >= STILL || Math.abs(p[1] - last[1]) >= STILL;
last = p;
if (far) wake();
}
function any() { wake(); }
var swallowTill = 0;
if (o.tapWakes) {
root.addEventListener('pointerdown', function (e) {
swallowTill = 0;
if (!on || e.pointerType === 'mouse' || !root.classList.contains(ASLEEP)) return;
swallowTill = e.timeStamp + 1000;
e.preventDefault();
e.stopPropagation();
}, true);
root.addEventListener('click', function (e) {
if (e.timeStamp > swallowTill) return;
swallowTill = 0;
e.preventDefault();
e.stopPropagation();
}, true);
}
function start() {
if (on) return;
on = true;
last = null;
root.addEventListener('pointermove', moved);
root.addEventListener('pointerdown', any, true);
root.addEventListener('focusin', any);
global.document.addEventListener('keydown', any, true);
wake();
}
function stop() {
on = false;
clearTimeout(timer);
root.removeEventListener('pointermove', moved);
root.removeEventListener('pointerdown', any, true);
root.removeEventListener('focusin', any);
global.document.removeEventListener('keydown', any, true);
root.classList.remove(ASLEEP);
}
return {
start: start,
stop: stop,
poke: function () { if (on) wake(); },
asleep: function () { return root.classList.contains(ASLEEP); }
};
}
global.SkriblChromeFade = { attach: attach, MS: MS };
})(window);

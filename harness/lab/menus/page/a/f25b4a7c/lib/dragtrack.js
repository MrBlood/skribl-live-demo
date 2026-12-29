
(function (global) {
'use strict';
function bind(el, begin) {
if (!el) return;
function onStart(e) {
var g = begin(e);
if (!g) return;
var ended = false;
function move(ev) { g.move(global.SkriblEventPoint.at(ev).clientX, ev); }
function end() {
if (ended) return;
ended = true;
global.removeEventListener('mousemove', move);
global.removeEventListener('mouseup', end);
global.removeEventListener('touchmove', move);
global.removeEventListener('touchend', end);
global.removeEventListener('touchcancel', end);
if (g.end) g.end();
}
global.addEventListener('mousemove', move);
global.addEventListener('mouseup', end);
global.addEventListener('touchmove', move, { passive: false });
global.addEventListener('touchend', end);
global.addEventListener('touchcancel', end);
}
el.addEventListener('mousedown', onStart);
el.addEventListener('touchstart', onStart, { passive: false });
}
global.SkriblDragTrack = { bind: bind };
})(window);

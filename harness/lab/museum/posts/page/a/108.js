
(function () {
'use strict';
var BUDGET = 64 * 1024 * 1024;
var MAX_SHOTS = 16;
var MIN_GAP = 4000;
var RACE_FROM = 8000;
var RACE_MS = 24;
function make(canvas, timeline, opts) {
var n = timeline ? timeline.length : 0;
var source = opts && opts.source, put = opts && opts.put;
var w, h, count, gap, slots, shots;
function size() {
w = canvas.width; h = canvas.height;
count = Math.min(MAX_SHOTS, Math.floor(BUDGET / Math.max(1, w * h * 4)));
gap = Math.max(MIN_GAP, Math.ceil(n / Math.max(1, count + 1)));
slots = {};
shots = [];
}
size();
function valid() {
if (canvas.width === w && canvas.height === h) return true;
size();
return false;
}
function indexAt(ms) {
var lo = 0, hi = n;
while (lo < hi) {
var mid = (lo + hi) >> 1;
if (timeline[mid].playT <= ms) lo = mid + 1; else hi = mid;
}
return lo;
}
function nearest(index) {
if (!valid()) return null;
var best = null;
for (var k = 0; k < shots.length && shots[k].index <= index; k++) best = shots[k];
return best;
}
function restore(shot, ctx) {
if (put) return put(shot.canvas);
ctx.save();
ctx.setTransform(1, 0, 0, 1, 0, 0);
ctx.globalAlpha = 1;
ctx.globalCompositeOperation = 'source-over';
ctx.clearRect(0, 0, w, h);
ctx.drawImage(shot.canvas, 0, 0);
ctx.restore();
}
function start(target, current, ctx) {
if (!valid()) return null;
var shot = nearest(target);
var here = current != null && current > 0 && current <= target;
if (here && (!shot || shot.index <= current)) return { index: current, restored: false };
if (!shot) return null;
restore(shot, ctx);
return { index: shot.index, restored: true };
}
function far(from, to) {
if (to - from <= RACE_FROM) return false;
if (!valid() || !count) return true;
var a = Math.max(1, Math.floor(from / gap)), b = Math.min(count, Math.floor((to - 1) / gap));
for (var k = a; k <= b; k++) if (!slots[k]) return true;
return false;
}
function wants(i) {
if (!count || i <= 0 || i >= n) return false;
var p = timeline[i];
if (!p || !p.start) return false;
var slot = Math.floor(i / gap);
return slot >= 1 && slot <= count && !slots[slot];
}
function take(i) {
if (!valid()) return;
var c = canvas.ownerDocument.createElement('canvas');
c.width = w; c.height = h;
c.getContext('2d').drawImage(source ? source() : canvas, 0, 0);
var shot = { index: i, canvas: c };
slots[Math.floor(i / gap)] = shot;
var k = shots.length;
while (k > 0 && shots[k - 1].index > i) k--;
shots.splice(k, 0, shot);
}
function tap(i, present) {
if (!wants(i)) return;
if (present) present();
take(i);
}
var lastDrawn = 0;
function draw(from, to, point, present) {
lastDrawn = Math.max(0, to - from);
for (var i = from; i < to; i++) {
tap(i, present);
point(i);
}
return to;
}
return { indexAt: indexAt, start: start, draw: draw, tap: tap, far: far,
held: function () { return shots.map(function (s) { return s.index; }); },
drawn: function () { return lastDrawn; },
gap: function () { return gap; }, count: function () { return count; } };
}
function race(from, to, slice, step, done) {
var i = from, per = 1000, live = true;
function tick() {
if (!live) return;
var t = performance.now();
i = slice(i, Math.min(to, i + per));
per = Math.max(200, Math.min(per * 2, Math.round(per * RACE_MS / Math.max(1, performance.now() - t))));
if (i >= to) { live = false; done(i); }
else { step(i); requestAnimationFrame(tick); }
}
requestAnimationFrame(tick);
return { stop: function () { live = false; } };
}
var api = { make: make, race: race, BUDGET: BUDGET, MIN_GAP: MIN_GAP };
if (typeof window !== 'undefined') window.SkriblSeekCache = api;
if (typeof module !== 'undefined' && module.exports) module.exports = api;
})();

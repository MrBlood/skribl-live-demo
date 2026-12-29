
(function () {
'use strict';
var MIN_DIST = 1.5;
var MAX_PER_EVENT = 48;
function extract(e) {
if (!e) return [];
var list = null;
try {
if (typeof e.getCoalescedEvents === 'function') list = e.getCoalescedEvents();
} catch (_) { list = null; }
if (!list || !list.length) return [e];
if (list.length > MAX_PER_EVENT) {
list = Array.prototype.slice.call(list, list.length - MAX_PER_EVENT);
}
return list;
}
function thin(pts, from, minDist) {
var d = (minDist === undefined) ? MIN_DIST : minDist;
var out = [], last = from || null;
for (var i = 0; i < pts.length; i++) {
var p = pts[i];
var isLast = (i === pts.length - 1);
if (last) {
var dx = p.x - last.x, dy = p.y - last.y;
if (!isLast && (dx * dx + dy * dy) < d * d) continue;
}
out.push(p);
last = p;
}
return out;
}
var api = { MIN_DIST: MIN_DIST, MAX_PER_EVENT: MAX_PER_EVENT,
extract: extract, thin: thin };
if (typeof window !== 'undefined') window.SkriblInputSamples = api;
if (typeof module !== 'undefined' && module.exports) module.exports = api;
})();

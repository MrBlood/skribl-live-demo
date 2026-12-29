
(function () {
'use strict';
function rect(a, b) {
if (!a || !b) return null;
return {
x: Math.min(a.x, b.x), y: Math.min(a.y, b.y),
w: Math.abs(b.x - a.x), h: Math.abs(b.y - a.y)
};
}
function inRect(pt, r) {
return pt.x >= r.x && pt.x <= r.x + r.w && pt.y >= r.y && pt.y <= r.y + r.h;
}
function groupsIn(strokes, groups, r) {
if (!r || r.w < 3 || r.h < 3) return [];
var out = [], at = 0;
for (var g = 0; g < groups.length; g++) {
var n = groups[g], hit = false;
for (var i = at; i < at + n && i < strokes.length; i++) {
if (inRect(strokes[i], r)) { hit = true; break; }
}
if (hit) out.push(g);
at += n;
}
return out;
}
function spans(groups, indices) {
var starts = [], at = 0;
for (var g = 0; g < groups.length; g++) { starts[g] = at; at += groups[g]; }
return indices.map(function (g) { return [starts[g], starts[g] + groups[g]]; });
}
function captureOrigin(strokes, ranges) {
var origin = [];
ranges.forEach(function (r) {
for (var i = r[0]; i < r[1] && i < strokes.length; i++) {
origin.push({ i: i, x: strokes[i].x, y: strokes[i].y });
}
});
return origin;
}
function applyOffset(strokes, origin, dx, dy) {
for (var k = 0; k < origin.length; k++) {
var o = origin[k], s = strokes[o.i];
if (!s) continue;
s.x = o.x + dx;
s.y = o.y + dy;
}
}
function bounds(strokes, origin) {
if (!origin || !origin.length) return null;
var minX = Infinity, minY = Infinity, maxX = -Infinity, maxY = -Infinity;
for (var k = 0; k < origin.length; k++) {
var s = strokes[origin[k].i];
if (!s) continue;
if (s.x < minX) minX = s.x;
if (s.y < minY) minY = s.y;
if (s.x > maxX) maxX = s.x;
if (s.y > maxY) maxY = s.y;
}
if (minX === Infinity) return null;
return { x: minX, y: minY, w: maxX - minX, h: maxY - minY };
}
var api = {
rect: rect, inRect: inRect, groupsIn: groupsIn, spans: spans,
captureOrigin: captureOrigin, applyOffset: applyOffset, bounds: bounds
};
if (typeof window !== 'undefined') window.SkriblSelect = api;
if (typeof module !== 'undefined' && module.exports) module.exports = api;
})();

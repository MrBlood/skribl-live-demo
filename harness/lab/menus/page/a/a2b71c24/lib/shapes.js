
(function () {
'use strict';
var KINDS = ['line', 'rect', 'ellipse', 'poly'];
var MIN_SIDES = 3, MAX_SIDES = 12;
var SPACING = 3;
var MAX_POINTS = 900;
function _squared(ax, ay, bx, by) {
var dx = bx - ax, dy = by - ay;
var m = Math.max(Math.abs(dx), Math.abs(dy));
return { x: ax + (dx < 0 ? -m : m), y: ay + (dy < 0 ? -m : m) };
}
var POLY_SNAP = 1.3;
function _nearSquare(ax, ay, bx, by) {
var w = Math.abs(bx - ax), h = Math.abs(by - ay);
var lo = Math.min(w, h), hi = Math.max(w, h);
return lo > 0 && hi <= lo * POLY_SNAP;
}
function _count(len) {
return Math.max(2, Math.min(MAX_POINTS, Math.round(len / SPACING) + 1));
}
function _line(ax, ay, bx, by) {
var n = _count(Math.hypot(bx - ax, by - ay));
var out = [];
for (var i = 0; i < n; i++) {
var t = i / (n - 1);
out.push({ x: ax + (bx - ax) * t, y: ay + (by - ay) * t });
}
return out;
}
function _walk(verts) {
var out = [];
for (var i = 0; i < verts.length - 1; i++) {
var seg = _line(verts[i][0], verts[i][1], verts[i + 1][0], verts[i + 1][1]);
out = out.concat(i === 0 ? seg : seg.slice(1));
if (out.length >= MAX_POINTS) break;
}
return out;
}
function _rounded(verts, r) {
var n = verts.length - 1;
if (!(r > 0) || n < 3) return _walk(verts);
var shortest = Infinity;
for (var i = 0; i < n; i++) {
var d = Math.hypot(verts[i + 1][0] - verts[i][0], verts[i + 1][1] - verts[i][1]);
if (d < shortest) shortest = d;
}
r = Math.min(r, shortest / 2);
if (!(r > 0.5)) return _walk(verts);
var out = [];
for (var k = 0; k < n; k++) {
var prev = verts[(k - 1 + n) % n], cur = verts[k], next = verts[k + 1];
var v1x = prev[0] - cur[0], v1y = prev[1] - cur[1];
var v2x = next[0] - cur[0], v2y = next[1] - cur[1];
var l1 = Math.hypot(v1x, v1y) || 1, l2 = Math.hypot(v2x, v2y) || 1;
var a = { x: cur[0] + (v1x / l1) * r, y: cur[1] + (v1y / l1) * r };
var b = { x: cur[0] + (v2x / l2) * r, y: cur[1] + (v2y / l2) * r };
if (out.length) {
var run = _line(out[out.length - 1].x, out[out.length - 1].y, a.x, a.y);
out = out.concat(run.slice(1));
} else {
out.push(a);
}
var steps = Math.max(3, Math.min(24, Math.round(r / SPACING) + 2));
for (var t = 1; t <= steps; t++) {
var u = t / steps, iu = 1 - u;
out.push({ x: iu * iu * a.x + 2 * iu * u * cur[0] + u * u * b.x,
y: iu * iu * a.y + 2 * iu * u * cur[1] + u * u * b.y });
}
if (out.length >= MAX_POINTS) break;
}
if (out.length > 1) {
var back = _line(out[out.length - 1].x, out[out.length - 1].y, out[0].x, out[0].y);
out = out.concat(back.slice(1));
}
return out.slice(0, MAX_POINTS);
}
function _poly(ax, ay, bx, by, sides) {
var n = Math.max(MIN_SIDES, Math.min(MAX_SIDES, Math.round(sides || 3)));
var cx = (ax + bx) / 2, cy = (ay + by) / 2;
var rx = Math.abs(bx - ax) / 2, ry = Math.abs(by - ay) / 2;
if (rx < 0.5 && ry < 0.5) return [{ x: cx, y: cy }];
var verts = [];
for (var i = 0; i <= n; i++) {
var a = -Math.PI / 2 + (i % n) * (Math.PI * 2 / n);
verts.push([cx + rx * Math.cos(a), cy + ry * Math.sin(a)]);
}
return verts;
}
function _rectVerts(ax, ay, bx, by) {
return [[ax, ay], [bx, ay], [bx, by], [ax, by], [ax, ay]];
}
function _ellipse(ax, ay, bx, by) {
var cx = (ax + bx) / 2, cy = (ay + by) / 2;
var rx = Math.abs(bx - ax) / 2, ry = Math.abs(by - ay) / 2;
if (rx < 0.5 && ry < 0.5) return [{ x: cx, y: cy }];
var h = Math.pow(rx - ry, 2) / Math.pow(rx + ry || 1, 2);
var per = Math.PI * (rx + ry) * (1 + (3 * h) / (10 + Math.sqrt(4 - 3 * h)));
var n = _count(per);
var fine = Math.max(n * 8, 256);
var step = per / (n - 1);
var out = [{ x: cx + rx, y: cy }];
var acc = 0, px = cx + rx, py = cy;
for (var i = 1; i <= fine; i++) {
var a = (i / fine) * Math.PI * 2;
var x = cx + rx * Math.cos(a), y = cy + ry * Math.sin(a);
acc += Math.hypot(x - px, y - py);
px = x; py = y;
if (acc >= step) { out.push({ x: x, y: y }); acc = 0; }
if (out.length >= MAX_POINTS) break;
}
out.push({ x: cx + rx, y: cy });
return out;
}
function points(kind, anchor, current, opts) {
if (!anchor || !current) return [];
opts = opts || {};
var b = current;
var square = opts.square || (kind === 'poly' && _nearSquare(anchor.x, anchor.y, b.x, b.y));
if (square && kind !== 'line') b = _squared(anchor.x, anchor.y, b.x, b.y);
var r = opts.radius || 0;
if (kind === 'rect') {
return _rounded(_rectVerts(anchor.x, anchor.y, b.x, b.y), r);
}
if (kind === 'poly') {
var verts = _poly(anchor.x, anchor.y, b.x, b.y, opts.sides);
if (verts.length && typeof verts[0].x === 'number') return verts;
return _rounded(verts, r);
}
if (kind === 'ellipse') return _ellipse(anchor.x, anchor.y, b.x, b.y);
return _line(anchor.x, anchor.y, b.x, b.y);
}
var KNOBS = { line: [], rect: ['radius'], ellipse: [], poly: ['sides', 'radius'] };
function knobs(kind) {
return (KNOBS[kind] || []).slice();
}
function hasKnob(kind, name) {
return knobs(kind).indexOf(name) !== -1;
}
var api = { KINDS: KINDS.slice(), SPACING: SPACING, MAX_POINTS: MAX_POINTS,
MIN_SIDES: MIN_SIDES, MAX_SIDES: MAX_SIDES, POLY_SNAP: POLY_SNAP,
points: points, knobs: knobs, hasKnob: hasKnob };
if (typeof window !== 'undefined') window.SkriblShapes = api;
if (typeof module !== 'undefined' && module.exports) module.exports = api;
})();

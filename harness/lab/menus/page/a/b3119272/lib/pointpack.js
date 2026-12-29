
(function () {
'use strict';
var V = 1, V_PAINT = 2;
var BASE = 0x0100;
var DIGIT = 1 << 14;
var KEYS = { x: 1, y: 1, size: 1, t: 1, color: 1, start: 1, erase: 1, pen: 1, wc: 1 };
var PEN_FLAG = { ink: 4, pencil: 8, water: 16 };
function zig(v) { return v >= 0 ? v * 2 : -v * 2 - 1; }
function unzig(u) { return u % 2 ? -(u + 1) / 2 : u / 2; }
function fits(points, from, len) {
var p0 = points[from];
if (!p0 || typeof p0.color !== 'string') return false;
var erase = !!p0.erase;
for (var j = 0; j < len; j++) {
var p = points[from + j];
if (!p || typeof p !== 'object') return false;
for (var k in p) {
if (!Object.prototype.hasOwnProperty.call(p, k)) continue;
if (!KEYS[k]) return false;
}
if (!isFinite(p.x) || !isFinite(p.y) || !isFinite(p.size) || !isFinite(p.t)) return false;
if (typeof p.x !== 'number' || typeof p.y !== 'number' || typeof p.size !== 'number' || typeof p.t !== 'number') return false;
if (p.color !== p0.color || !!p.erase !== erase) return false;
if (typeof p.erase !== 'undefined' && typeof p.erase !== 'boolean') return false;
var st = p.start;
if (st === true ? j !== 0 : !(st === undefined || st === false)) return false;
if ('pen' in p && (j !== 0 || !PEN_FLAG[p.pen])) return false;
if ('wc' in p ? j !== 0 || p.pen !== 'water' || !p.wc || typeof p.wc !== 'object' : p.pen === 'water') return false;
}
return true;
}
function pack(points, groups) {
if (!Array.isArray(points) || !Array.isArray(groups)) return null;
var total = 0;
for (var gi = 0; gi < groups.length; gi++) {
var g = groups[gi];
if (typeof g !== 'number' || g < 0 || g !== Math.floor(g)) return null;
total += g;
}
if (total !== points.length) return null;
var units = [], pal = [], palIx = {}, w = [], wIx = {}, at = 0;
function put(v) {
var u = zig(v);
while (u >= DIGIT) { units.push(BASE + DIGIT + (u % DIGIT)); u = Math.floor(u / DIGIT); }
units.push(BASE + u);
}
for (gi = 0; gi < groups.length; gi++) {
var len = groups[gi];
put(len);
if (!len) continue;
if (!fits(points, at, len)) return null;
var p0 = points[at], c = palIx[p0.color];
if (c === undefined) { c = pal.length; pal.push(p0.color); palIx[p0.color] = c; }
put(c);
put((p0.erase ? 1 : 0) | (p0.start === true ? 2 : 0) | (PEN_FLAG[p0.pen] || 0));
if (p0.pen === 'water') {
var paint = JSON.stringify(p0.wc), k0 = wIx[paint];
if (k0 === undefined) { k0 = w.length; w.push(paint); wIx[paint] = k0; }
put(k0);
}
var px = 0, py = 0, ps = 0, pt = 0;
for (var j = 0; j < len; j++, at++) {
var p = points[at];
var X = Math.round(p.x * 100), Y = Math.round(p.y * 100), S = Math.round(p.size * 100), T = Math.round(p.t);
put(X - px); put(Y - py); put(S - ps); put(T - pt);
px = X; py = Y; ps = S; pt = T;
}
}
var s = '';
for (var k = 0; k < units.length; k += 8192) s += String.fromCharCode.apply(null, units.slice(k, k + 8192));
return w.length ? { v: V_PAINT, n: points.length, g: groups.length, pal: pal, w: w, s: s }
: { v: V, n: points.length, g: groups.length, pal: pal, s: s };
}
function unpack(pk) {
if (!pk || (pk.v !== V && pk.v !== V_PAINT) || typeof pk.s !== 'string' || !Array.isArray(pk.pal)
|| (pk.v === V_PAINT && !Array.isArray(pk.w))) throw new Error('not a packed drawing');
var s = pk.s, at = 0, end = s.length;
function get() {
var u = 0, mul = 1, c;
for (;;) {
if (at >= end) throw new Error('packed drawing ends early');
c = s.charCodeAt(at++) - BASE;
if (c < 0 || c >= 2 * DIGIT) throw new Error('packed drawing holds a foreign character');
if (c < DIGIT) break;
u += (c - DIGIT) * mul; mul *= DIGIT;
}
return unzig(u + c * mul);
}
var points = [], groups = [];
for (var gi = 0; gi < pk.g; gi++) {
var len = get();
groups.push(len);
if (!len) continue;
var color = pk.pal[get()], flags = get();
if (typeof color !== 'string') throw new Error('packed drawing names a colour it does not hold');
var paint = null;
if (flags & 16) {
paint = pk.v === V_PAINT ? pk.w[get()] : null;
if (typeof paint !== 'string') throw new Error('packed drawing names a paint it does not hold');
}
var px = 0, py = 0, ps = 0, pt = 0;
for (var j = 0; j < len; j++) {
px += get(); py += get(); ps += get(); pt += get();
var o = { x: px / 100, y: py / 100, color: color, size: ps / 100, t: pt };
if (j === 0 && (flags & 2)) o.start = true;
if (flags & 1) o.erase = true;
if (j === 0 && (flags & 12)) o.pen = flags & 4 ? 'ink' : 'pencil';
if (j === 0 && paint) { o.pen = 'water'; o.wc = JSON.parse(paint); }
points.push(o);
}
}
if (at !== end || points.length !== pk.n) throw new Error('packed drawing does not add up');
return { points: points, groups: groups };
}
var FROM = 4000;
window.SkriblPointPack = { pack: pack, unpack: unpack, V: V, FROM: FROM };
})();

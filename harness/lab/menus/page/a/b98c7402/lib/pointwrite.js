
(function () {
'use strict';
var XY_DP = 2, SIZE_DP = 2;
function round(n, dp) {
if (typeof n !== 'number' || !isFinite(n)) return n;
var f = Math.pow(10, dp);
return Math.round(n * f) / f;
}
function point(p) {
if (!p || typeof p !== 'object') return p;
var o = {}, k;
for (k in p) {
if (!Object.prototype.hasOwnProperty.call(p, k)) continue;
if ((k === 'erase' || k === 'start') && p[k] === false) continue;
if (k === 'x' || k === 'y') o[k] = round(p[k], XY_DP);
else if (k === 'size') o[k] = round(p[k], SIZE_DP);
else if (k === 't') o[k] = round(p[k], 0);
else o[k] = p[k];
}
return o;
}
function frames(list) {
if (!Array.isArray(list)) return list;
return list.map(function (f) {
if (!f || !Array.isArray(f.strokes)) return f;
var o = {}, k;
for (k in f) if (Object.prototype.hasOwnProperty.call(f, k)) o[k] = f[k];
o.strokes = f.strokes.map(point);
return o;
});
}
window.SkriblPointWrite = { point: point, frames: frames, XY_DP: XY_DP, SIZE_DP: SIZE_DP };
})();

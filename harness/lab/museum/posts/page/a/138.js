
(function (global) {
'use strict';
var CELL = 4, HZ = 30, REST = 4;
var SRC = global.document && global.document.currentScript ? global.document.currentScript.src : '';
var PAPERS = {
'':     { seed: 5,  tooth: 0.08, bumps: [2.2, 4.6], shade: 0.02, absorb: 0.6, fibre: 0.5, fibreLen: [3, 10], fibreShow: 0, hold: 1.1, cockle: 0, mottle: 0 },
cold:   { seed: 7,  tooth: 0.35, bumps: [2.6, 5.3], shade: 0.05, absorb: 0.7, fibre: 1, fibreLen: [4, 16], fibreShow: 0, hold: 1, cockle: 0, mottle: 0 },
hot:    { seed: 11, tooth: 0.1, bumps: [1.8, 3.7], shade: 0.012, absorb: 0.45, fibre: 0.5, fibreLen: [3, 10], fibreShow: 0, hold: 1.35, cockle: 0, mottle: 0 },
rough:  { seed: 13, tooth: 0.6, bumps: [3.4, 7.2], shade: 0.09, absorb: 0.7, fibre: 1, fibreLen: [4, 16], fibreShow: 0, hold: 0.85, cockle: 0, mottle: 0 },
hemp:   { seed: 17, tooth: 0.3, bumps: [2.6, 5.3], shade: 0.045, absorb: 1.6, fibre: 2.2, fibreLen: [10, 28], fibreShow: 0.06, hold: 0.9, cockle: 0, mottle: 0 },
sketch: { seed: 19, tooth: 0.2, bumps: [2, 4.4], shade: 0.03, absorb: 2.2, fibre: 0.7, fibreLen: [3, 8], fibreShow: 0, hold: 0.8, cockle: 1, mottle: 0 },
parch:  { seed: 23, tooth: 0.06, bumps: [3, 9], shade: 0.01, absorb: 0.1, fibre: 0, fibreLen: [0, 0], fibreShow: 0, hold: 1.6, cockle: 0, mottle: 0.06 }
};
var PAINTS = [
{ id: 'hansa',    name: 'Hansa yellow',      rw: '#f5c518', o: 0.06, gran: 0,    stain: 0.35, dens: 0.4,  say: 'Bright and clear. Smooth, and it travels well in wet paint.' },
{ id: 'ochre',    name: 'Yellow ochre',      rw: '#c99a3a', o: 0.25, gran: 0.3,  stain: 0.2,  dens: 0.85, say: 'An earth yellow. A little opaque; it settles, and lifts with water.' },
{ id: 'cadred',   name: 'Cadmium red',       rw: '#d6362b', o: 0.3,  gran: 0.1,  stain: 0.3,  dens: 0.95, say: 'A warm, bright red. A little opaque, and heavy: it stays where you put it.' },
{ id: 'rose',     name: 'Quinacridone rose', rw: '#d23c78', o: 0.04, gran: 0.05, stain: 0.8,  dens: 0.35, say: 'A cool pink. It stains: once dry, it won’t wash back out.' },
{ id: 'violet',   name: 'Violet',            rw: '#7452e0', o: 0.04, gran: 0.1,  stain: 0.7,  dens: 0.4,  say: 'The purple you know. Smooth, and it stains.' },
{ id: 'ultra',    name: 'Ultramarine',       rw: '#3a4cc0', o: 0.05, gran: 0.9,  stain: 0.2,  dens: 1.0,  say: 'Settles into the paper’s texture. Heavy, so it stays where you put it, and it lifts with water.' },
{ id: 'phthalo',  name: 'Phthalo blue',      rw: '#0b5e9e', o: 0.03, gran: 0,    stain: 0.95, dens: 0.3,  say: 'Very strong. Light, so it runs far in wet paint, and it stains.' },
{ id: 'cerulean', name: 'Cerulean',          rw: '#4fa3d6', o: 0.35, gran: 0.7,  stain: 0.15, dens: 0.9,  say: 'A little chalky: it scatters light back, so it sits pale over a dark. Settles into the texture.' },
{ id: 'indigo',   name: 'Indigo',            rw: '#2b3352', o: 0.05, gran: 0.15, stain: 0.7,  dens: 0.5,  say: 'A deep night blue. It stains.' },
{ id: 'pgreen',   name: 'Phthalo green',     rw: '#0f7a62', o: 0.03, gran: 0,    stain: 0.95, dens: 0.3,  say: 'A strong, cool green. Light, so it runs far in wet paint, and it stains.' },
{ id: 'sap',      name: 'Sap green',         rw: '#5e8f2e', o: 0.06, gran: 0.15, stain: 0.5,  dens: 0.5,  say: 'A leafy green. Smooth.' },
{ id: 'sienna',   name: 'Burnt sienna',      rw: '#b0532a', o: 0.12, gran: 0.6,  stain: 0.3,  dens: 0.8,  say: 'A warm earth. Settles into the texture, and lifts with water.' },
{ id: 'payne',    name: 'Payne’s grey', rw: '#3d4452', o: 0.08, gran: 0.4,  stain: 0.4,  dens: 0.7,  say: 'For darks. Settles a little.' },
{ id: 'white',    name: 'White gouache',     rw: '#ffffff', o: 0.9,  gran: 0,    stain: 0.1,  dens: 0.9,  say: 'Opaque white. Over dry paint it covers: highlights at the end, the way painters add them.' }
];
var PALETTES = [
{ id: 'nine', name: 'Nine', paints: ['hansa', 'rose', 'violet', 'ultra', 'phthalo', 'cerulean', 'sap', 'sienna', 'payne'], say: 'Nine to play with.' },
{ id: 'land', name: 'Landscape', paints: ['cerulean', 'ultra', 'indigo', 'ochre', 'sap', 'sienna', 'cadred', 'payne'], say: 'Skies, hills and shadows: the blues and the earths.' },
{ id: 'botanic', name: 'Botanical', paints: ['hansa', 'cadred', 'rose', 'violet', 'pgreen', 'sap', 'ultra', 'sienna'], say: 'Petals and leaves: clean, bright colours and the staining greens.' },
{ id: 'triad', name: 'Three primaries', paints: ['hansa', 'rose', 'phthalo'], say: 'Mix every colour from three: a yellow, a red and a blue.' },
{ id: 'urban', name: 'Urban sketching', paints: ['ultra', 'sienna', 'ochre', 'indigo', 'white'], say: 'A small tin for out and about, with white gouache for the highlights.' }
];
var WATER = 'water';
var SETTINGS = {
w: { min: 1, max: 12, v: 5 },
b: { min: 0, max: 100, v: 55 },
g: { min: 10, max: 100, v: 65 },
e: { min: 0, max: 100, v: 45 }
};
var NP = PAINTS.length, AT = {};
PAINTS.forEach(function (pg, p) { AT[pg.id] = p; });
var PI = Math.PI, TAU = 2 * Math.PI, HALF = Math.PI / 2;
function dsin(x) {
x -= TAU * Math.floor((x + PI) / TAU);
if (x > HALF) x = PI - x; else if (x < -HALF) x = -PI - x;
var x2 = x * x;
return x * (1 - x2 / 6 * (1 - x2 / 20 * (1 - x2 / 42 * (1 - x2 / 72 * (1 - x2 / 110)))));
}
function dcos(x) { return dsin(x + HALF); }
function lin(v) { v /= 255; return v <= 0.04045 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }
var TO8 = new Uint8ClampedArray(4096);
for (var q = 0; q < 4096; q++) { var vq = q / 4095; TO8[q] = Math.round(255 * (vq <= 0.0031308 ? vq * 12.92 : 1.055 * Math.pow(vq, 1 / 2.4) - 0.055)); }
function to8(v) { return TO8[v <= 0 ? 0 : v >= 1 ? 4095 : (v * 4095 + 0.5) | 0]; }
function rgb(hex) {
var m = /^#?([0-9a-f]{6})$/i.exec(String(hex || '').trim());
if (!m) return [255, 255, 255];
var n = parseInt(m[1], 16);
return [n >> 16 & 255, n >> 8 & 255, n & 255];
}
function ksOf(rw, rb) {
rw = Math.min(0.97, Math.max(0.004, rw)); rb = Math.min(rw * 0.9, Math.max(0.002, rb));
var a = 0.5 * (rw + (rb - rw + 1) / rb), b = Math.sqrt(a * a - 1);
var x = Math.max(1.0001, (a - 1) * (1 + rw) / (b * (1 - rw)));
var s = 0.5 * Math.log((x + 1) / (x - 1)) / b;
return [s * (a - 1), s];
}
var PK = new Float64Array(NP * 3), PS = new Float64Array(NP * 3);
PAINTS.forEach(function (pg, p) {
var c = rgb(pg.rw).map(lin);
for (var k = 0; k < 3; k++) { var ks = ksOf(c[k], pg.o * c[k]); PK[p * 3 + k] = ks[0]; PS[p * 3 + k] = ks[1]; }
});
function km(k, s, g) {
if (k + s < 1e-7) return g;
s = Math.max(s, 1e-7);
var a = 1 + k / s, b = Math.sqrt(Math.max(1e-12, a * a - 1)), bs = Math.min(40, b * s), e = Math.exp(bs), ie = 1 / e;
var sh = 0.5 * (e - ie), c = a * sh + 0.5 * b * (e + ie), r = sh / c, t = b / c;
return r + t * t * g / (1 - r * g);
}
function hex(list, x) {
if (typeof list === 'string') list = [[list, 1]];
var out = '#';
for (var c = 0; c < 3; c++) {
var k = 0, s = 0;
for (var i = 0; i < list.length; i++) {
var p = AT[list[i][0]];
if (p == null) continue;
k += x * list[i][1] * PK[p * 3 + c]; s += x * list[i][1] * PS[p * 3 + c];
}
var v = to8(km(k, s, 1)).toString(16);
out += v.length < 2 ? '0' + v : v;
}
return out;
}
var CARRY = new Float32Array(NP), MIXR = new Float32Array(NP), SETTLE = new Float32Array(NP),
GR = new Float32Array(NP), LIFT = new Float32Array(NP), SHOWG = new Float32Array(NP);
PAINTS.forEach(function (pg, p) {
CARRY[p] = 1 - 0.25 * pg.dens;
MIXR[p] = 1.3 - 0.6 * pg.dens;
SETTLE[p] = 0.006 * (0.4 + 1.2 * pg.dens);
GR[p] = 0.4 + 2.6 * pg.gran;
LIFT[p] = 0.0015 * (1 - pg.stain);
SHOWG[p] = 0.15 + pg.gran;
});
var WETC = [0.05, 0.32, 1];
function bunion(b, x0, y0, x1, y1) {
if (!b) return { x0: x0, y0: y0, x1: x1, y1: y1 };
if (x0 < b.x0) b.x0 = x0; if (y0 < b.y0) b.y0 = y0; if (x1 > b.x1) b.x1 = x1; if (y1 > b.y1) b.y1 = y1;
return b;
}
function copyBox(b) { return b ? { x0: b.x0, y0: b.y0, x1: b.x1, y1: b.y1 } : null; }
function waterOf(set) {
var lay = 0.3 + 0.12 * set.w, dryb = set.w <= 3;
return { load: lay / 5,
dry: lay / (30 * (set.w + 0.5)),
flow: 0.05 + 0.25 * set.b / 100,
conc: 0.9 * set.g / 100 * (dryb ? 1.6 : 1),
edge: set.e / 100,
skip: dryb ? 0.3 + 0.09 * set.w : 0,
damp: dryb ? 0.3 : 0.6 };
}
function paintsOf(list) {
var out = [];
(list || []).forEach(function (pair) { var p = AT[pair[0]]; if (p != null && pair[1] > 0) out.push([p, pair[1]]); });
return out;
}
function create(w, h, opts) {
opts = opts || {};
var GW = Math.max(8, Math.ceil(w / CELL)), GH = Math.max(8, Math.ceil(h / CELL)), N = GW * GH;
var G = new Float32Array(N), FIB = new Float32Array(N), ZC = new Float32Array(N), SH = new Float32Array(N * 3),
SITE = new Uint8Array(N);
var H = new Float32Array(N), S = new Float32Array(N), FX = new Float32Array(N), FY = new Float32Array(N),
DH = new Float32Array(N), SC = new Float32Array(N), WET = new Uint8Array(N),
R = new Float32Array(N), B = new Float32Array(N), E = new Float32Array(N), RUN = new Uint8Array(N);
var A = new Float32Array(N), PT = new Uint8Array(N);
var P = [], D = [], U = [], DP = [];
for (var p0 = 0; p0 < NP; p0++) { P.push(null); D.push(null); U.push(null); DP.push(null); }
function use(p) {
if (!P[p]) { P[p] = new Float32Array(N); D[p] = new Float32Array(N); U[p] = new Float32Array(N); DP[p] = new Float32Array(N); }
}
var AP = [], box = null, steps = 0, held = 0, pen = null, slope = 0;
var pbox = [], dbox = [], ubox = [];
for (var b0 = 0; b0 < NP; b0++) { pbox.push(null); dbox.push(null); ubox.push(null); }
var rbox = null, full = true, GD = new Uint8Array(N), showWet = false;
var hmax = 0;
var groundHex = opts.ground || '#ffffff', RG = rgb(groundHex).map(lin);
var TOOTH = 0, ABSORB = 0.6, HOLD = 1;
var RL = new Float32Array(N * 3), GND = new Float32Array(N * 3);
var off = global.document ? global.document.createElement('canvas') : null, ox = null, img = null;
if (off) { off.width = GW; off.height = GH; ox = off.getContext('2d'); img = ox.createImageData(GW, GH); }
else img = { data: new Uint8ClampedArray(GW * GH * 4), width: GW, height: GH };
function touch(x0, y0, x1, y1) {
if (!rbox) rbox = { x0: x0, y0: y0, x1: x1, y1: y1 };
else { rbox.x0 = Math.min(rbox.x0, x0); rbox.y0 = Math.min(rbox.y0, y0); rbox.x1 = Math.max(rbox.x1, x1); rbox.y1 = Math.max(rbox.y1, y1); }
}
function grow(x0, y0, x1, y1) {
if (!box) box = { x0: x0, y0: y0, x1: x1, y1: y1 };
else { box.x0 = Math.min(box.x0, x0); box.y0 = Math.min(box.y0, y0); box.x1 = Math.max(box.x1, x1); box.y1 = Math.max(box.y1, y1); }
}
function paper(id) {
var pp = PAPERS[id] || PAPERS[''];
TOOTH = pp.tooth; ABSORB = pp.absorb; HOLD = pp.hold;
var seed = pp.seed;
function rnd() { seed = (seed * 16807) % 2147483647; return seed / 2147483647; }
function noise(cell) {
var nw = Math.ceil(GW / cell) + 3, c = new Float32Array(nw * (Math.ceil(GH / cell) + 3));
for (var i = 0; i < c.length; i++) c[i] = rnd();
function ease(t) { return t * t * (3 - 2 * t); }
return function (x, y) {
var fx = x / cell, fy = y / cell, x0 = Math.floor(fx), y0 = Math.floor(fy), tx = ease(fx - x0), ty = ease(fy - y0);
function at(a, b) { return c[b * nw + a]; }
return (at(x0, y0) * (1 - tx) + at(x0 + 1, y0) * tx) * (1 - ty) + (at(x0, y0 + 1) * (1 - tx) + at(x0 + 1, y0 + 1) * tx) * ty;
};
}
var x, y, i, a = noise(pp.bumps[0]), bn = noise(pp.bumps[1]);
for (y = 0; y < GH; y++) for (x = 0; x < GW; x++) G[y * GW + x] = a(x + 0.37, y + 0.81) * 0.65 + bn(x + 2.9, y + 1.7) * 0.35;
var lo = 1, hi = 0;
for (i = 0; i < N; i++) { lo = Math.min(lo, G[i]); hi = Math.max(hi, G[i]); }
for (i = 0; i < N; i++) G[i] = hi > lo ? (G[i] - lo) / (hi - lo) : 0.5;
FIB.fill(0);
var fn = new Float32Array(N);
if (pp.fibre > 0) {
for (var k = 0; k < N / 3; k++) {
var fx = rnd() * GW, fy = rnd() * GH, an = rnd() * Math.PI,
len = pp.fibreLen[0] + rnd() * (pp.fibreLen[1] - pp.fibreLen[0]), dx = dcos(an), dy = dsin(an);
for (var t = 0; t < len; t++, fx += dx, fy += dy) {
var gi = (((Math.floor(fy) % GH) + GH) % GH) * GW + (((Math.floor(fx) % GW) + GW) % GW);
fn[gi] += 1;
}
}
var m = 0;
for (i = 0; i < N; i++) m = Math.max(m, fn[i]);
for (i = 0; i < N; i++) { fn[i] = Math.min(1, fn[i] / (m * 0.6)); FIB[i] = pp.fibre * (0.35 + 1.3 * fn[i]); }
}
for (y = 0; y < GH; y++) for (x = 0; x < GW; x++) {
i = y * GW + x;
var top = G[i] > 0.6;
for (var d = -12; d <= 12 && top; d++) { var xx = x + d; if (d && xx >= 0 && xx < GW && G[y * GW + xx] > G[i]) top = false; }
SITE[i] = top ? 1 : 0;
}
var cb = noise(34);
for (y = 0; y < GH; y++) for (x = 0; x < GW; x++) ZC[y * GW + x] = pp.cockle ? (cb(x + 1.3, y + 2.1) - 0.5) * 0.8 * pp.cockle : 0;
var m1 = noise(13), m2 = noise(29);
for (y = 0; y < GH; y++) for (x = 0; x < GW; x++) {
i = y * GW + x;
var o = i * 3, ul = G[Math.max(0, y - 1) * GW + Math.max(0, x - 1)], dr = G[Math.min(GH - 1, y + 1) * GW + Math.min(GW - 1, x + 1)];
var sh = 1 + pp.shade * (dr - ul) * 1.6;
if (pp.fibreShow) sh *= 1 - pp.fibreShow * (fn[i] - 0.3);
var mo = pp.mottle ? (0.5 + 1.4 * (0.6 * (m1(x + 4.2, y + 2.4) - 0.5) + 0.4 * (m2(x + 11.8, y + 5.6) - 0.5)) - 0.5) * 2 * pp.mottle : 0;
SH[o] = sh * (1 - 0.6 * mo); SH[o + 1] = sh * (1 - mo); SH[o + 2] = sh * (1 - 1.7 * mo);
}
full = true;
}
function dab(x, y, r, pl, wo, amount, ux, uy, ph) {
ux = ux == null ? 1 : ux; uy = uy || 0; ph = ph || 0;
var cx = x / CELL, cy = y / CELL, cr = Math.max(1.2, r / CELL);
var x0 = Math.max(0, Math.floor(cx - cr - 0.5)), x1 = Math.min(GW - 1, Math.ceil(cx + cr + 0.5));
var y0 = Math.max(0, Math.floor(cy - cr - 0.5)), y1 = Math.min(GH - 1, Math.ceil(cy + cr + 0.5));
if (x0 > x1 || y0 > y1) return;
for (var j = 0; j < pl.length; j++) {
var pj = pl[j][0];
use(pj);
if (AP.indexOf(pj) < 0) AP.push(pj);
pbox[pj] = bunion(pbox[pj], x0, y0, x1, y1);
}
for (var gy = y0; gy <= y1; gy++) for (var gx = x0; gx <= x1; gx++) {
var far = Math.sqrt((gx + 0.5 - cx) * (gx + 0.5 - cx) + (gy + 0.5 - cy) * (gy + 0.5 - cy)), d = far / cr, part = Math.min(1, cr + 0.5 - far);
if (part <= 0) continue;
var i = gy * GW + gx, reach = 1;
if (wo.skip && H[i] <= 1e-4 && S[i] <= 0.5) {
var u = ((gx + 0.5 - cx) * -uy + (gy + 0.5 - cy) * ux) / cr;
var g = 0.6 * G[i] + 0.4 * (0.5 + 0.3 * dsin(u * 6 + ph) + 0.2 * dsin(u * 13 + ph * 1.7));
reach = Math.min(1, (wo.skip + 0.1 - g) / 0.2);
if (reach <= 0) continue;
}
if (part > A[i]) { A[i] = part; PT[i] = part < 1 ? 1 : 0; }
var f = d < 0.6 ? 1 : Math.max(0.05, 1 - (d - 0.6) / 0.4), dw = Math.min(wo.load * f * amount * reach * part, Math.max(0, 6 * A[i] - H[i]));
R[i] = H[i] > 0.05 ? Math.min(R[i], wo.dry) : wo.dry; B[i] = wo.flow; E[i] = wo.edge;
H[i] += dw; S[i] = Math.max(S[i], wo.damp * part); WET[i] = 1;
for (var k = 0; k < pl.length; k++) P[pl[k][0]][i] += wo.conc * dw * pl[k][1];
}
grow(x0, y0, x1, y1); touch(x0, y0, x1, y1);
}
function line(pts, i, brush, at, first) {
first = first || 0;
var on = i > first, pl = paintsOf(brush.p), wo = waterOf(brush), a = on ? pts[i - 1] : pts[i], b = pts[i],
r = (b.size > 0 ? b.size : 40) / 2;
var len = Math.sqrt((b.x - a.x) * (b.x - a.x) + (b.y - a.y) * (b.y - a.y)), n = Math.max(1, Math.ceil(len / Math.max(1.5, r * 0.12)));
var ux = len ? (b.x - a.x) / len : 1, uy = len ? (b.y - a.y) / len : 0, ph = (pts[first].x * 0.37 + pts[first].y * 0.11) % 6.283;
for (var k = on ? 1 : 0; k <= n; k++) {
dab(a.x + (b.x - a.x) * k / n, a.y + (b.y - a.y) * k / n, r, pl, wo, on ? Math.min(1, len / n / (r * 0.3)) : 1, ux, uy, ph);
}
pen = { x: b.x, y: b.y, r: r, pl: pl, wo: wo, at: stepOf(at) };
}
function lift() { pen = null; }
function step(n) {
if (pen && n - pen.at > REST) dab(pen.x, pen.y, pen.r * 0.75, pen.pl, pen.wo, 0.5);
if (!box) return;
var X0 = Math.max(0, box.x0 - 2), Y0 = Math.max(0, box.y0 - 2), X1 = Math.min(GW - 1, box.x1 + 2), Y1 = Math.min(GH - 1, box.y1 + 2);
touch(X0, Y0, X1, Y1);
var NA = AP.length, c = 0.35 * HOLD, dripT = 0.5 + 0.006 / Math.max(slope, 1e-4), x, y, i, a, p, f;
for (var pass = 0; pass < 4; pass++) {
for (y = Y0; y <= Y1; y++) for (x = X0; x <= X1; x++) { i = y * GW + x; WET[i] = H[i] > 1e-4 || S[i] > (PT[i] ? 0.5 * A[i] : 0.5) ? 1 : 0; }
for (y = Y0; y <= Y1; y++) for (x = X0; x <= X1; x++) {
i = y * GW + x;
var fx = 0, fy = 0;
if (WET[i]) {
var j1 = i + 1, jj = i + GW, high = PT[i] ? H[i] / A[i] : H[i];
if (x < X1 && WET[j1]) {
fx = c * (B[i] + B[j1]) * (high - (PT[j1] ? H[j1] / A[j1] : H[j1]) + ZC[i] - ZC[j1]);
if (PT[i] || PT[j1]) fx *= Math.min(A[i] || 1, A[j1] || 1);
}
if (y < Y1) {
if (WET[jj]) {
fy = c * (B[i] + B[jj]) * (high - (PT[jj] ? H[jj] / A[jj] : H[jj]) + ZC[i] - ZC[jj] + slope);
if (PT[i] || PT[jj]) fy *= Math.min(A[i] || 1, A[jj] || 1);
} else if (slope > 0 && (RUN[i] || SITE[i]) && high > (RUN[i] ? 0.35 : dripT)) {
fy = c * 2 * B[i] * (high - (RUN[i] ? 0.35 : dripT)); R[jj] = R[i]; B[jj] = B[i]; E[jj] = E[i]; RUN[jj] = 1;
A[i] = A[jj] = 1; PT[i] = PT[jj] = 0;
}
}
}
FX[i] = fx; FY[i] = fy;
var out = (fx > 0 ? fx : 0) + (fy > 0 ? fy : 0) + (x > X0 && FX[i - 1] < 0 ? -FX[i - 1] : 0) + (y > Y0 && FY[i - GW] < 0 ? -FY[i - GW] : 0);
SC[i] = out > H[i] ? H[i] / out : 1;
}
for (y = Y0; y <= Y1; y++) for (x = X0; x <= X1; x++) {
i = y * GW + x;
f = FX[i];
if (f !== 0) { f *= SC[f > 0 ? i : i + 1]; FX[i] = f; DH[i] -= f; DH[i + 1] += f; }
f = FY[i];
if (f !== 0) { f *= SC[f > 0 ? i : i + GW]; FY[i] = f; DH[i] -= f; DH[i + GW] += f; }
}
for (a = 0; a < NA; a++) {
p = AP[a];
var pb = pbox[p];
if (!pb) continue;
var px0 = Math.max(X0, pb.x0 - 1), py0 = Math.max(Y0, pb.y0 - 1), px1 = Math.min(X1, pb.x1 + 1), py1 = Math.min(Y1, pb.y1 + 1);
if (px0 > px1 || py0 > py1) continue;
var Pp = P[p], Dq = DP[p], carry = CARRY[p], mix = MIXR[p];
for (y = py0; y <= py1; y++) for (x = px0; x <= px1; x++) {
i = y * GW + x;
f = FX[i];
if (f !== 0) { var src = f > 0 ? i : i + 1, hs = H[src]; if (hs > 0) { var qq = Pp[src] * (f / hs) * carry; Dq[i] -= qq; Dq[i + 1] += qq; } }
f = FY[i];
if (f !== 0) { var src2 = f > 0 ? i : i + GW, hs2 = H[src2]; if (hs2 > 0) { var q2 = Pp[src2] * (f / hs2) * carry; Dq[i] -= q2; Dq[i + GW] += q2; } }
var hi = H[i];
if (hi < 0.02) continue;
if (x < X1) { var j1 = i + 1, hj = H[j1]; if (hj >= 0.02) { var q3 = (Pp[j1] / hj - Pp[i] / hi) * Math.min(0.12, 0.4 * (B[i] + B[j1])) * Math.min(hi, hj) * mix; Dq[i] += q3; Dq[j1] -= q3; } }
if (y < Y1) { var j2 = i + GW, hk = H[j2]; if (hk >= 0.02) { var q4 = (Pp[j2] / hk - Pp[i] / hi) * Math.min(0.12, 0.4 * (B[i] + B[j2])) * Math.min(hi, hk) * mix; Dq[i] += q4; Dq[j2] -= q4; } }
}
for (y = py0; y <= py1; y++) for (x = px0; x <= px1; x++) { i = y * GW + x; var v = Pp[i] + Dq[i]; Pp[i] = v > 0 ? v : 0; Dq[i] = 0; }
pbox[p] = { x0: px0, y0: py0, x1: px1, y1: py1 };
}
for (y = Y0; y <= Y1; y++) for (x = X0; x <= X1; x++) { i = y * GW + x; var hv = H[i] + DH[i]; H[i] = hv > 0 ? hv : 0; DH[i] = 0; }
}
for (y = Y0; y <= Y1; y++) for (x = X0; x <= X1; x++) {
i = y * GW + x;
var ab = Math.min(H[i], 0.005 * ABSORB * (PT[i] ? Math.max(0, A[i] - S[i]) : 1 - S[i])); H[i] -= ab; S[i] += ab;
}
for (y = Y0; y <= Y1; y++) for (x = X0; x <= X1; x++) {
i = y * GW + x;
for (var k = 0; k < 2; k++) {
if (k ? y >= Y1 : x >= X1) continue;
var jn = k ? i + GW : i + 1, si = PT[i] ? S[i] / A[i] : S[i], sj = PT[jn] ? S[jn] / A[jn] : S[jn], ds = si - sj;
if (Math.abs(ds) < 0.02) continue;
var up = ds > 0 ? i : jn, dn = ds > 0 ? jn : i;
if ((ds > 0 ? si : sj) < 0.25) continue;
var qf = 0.2 * B[up] * Math.abs(ds) * FIB[dn];
if (qf <= 0) continue;
if (PT[i] || PT[jn]) qf *= Math.min(A[i] || 1, A[jn] || 1);
S[up] -= qf; S[dn] += qf;
if (!WET[dn] && S[dn] > (PT[dn] ? 0.5 * A[dn] : 0.5)) {
R[dn] = R[up]; B[dn] = B[up]; E[dn] = E[up];
if (!A[dn]) { A[up] = A[dn] = 1; PT[up] = 0; }
}
}
}
var alive = false, nx0 = GW, ny0 = GH, nx1 = -1, ny1 = -1;
hmax = 0;
for (y = Y0; y <= Y1; y++) for (x = X0; x <= X1; x++) {
i = y * GW + x;
if (H[i] > hmax) hmax = H[i];
if (H[i] <= 0 && S[i] <= 0.02 && FX[i] === 0 && FY[i] === 0) { S[i] = 0; RUN[i] = 0; A[i] = 0; PT[i] = 0; continue; }
var edge = 0, rr = R[i] || 0.004;
if (WET[i]) {
if ((x > 0 && !WET[i - 1]) || (x < GW - 1 && !WET[i + 1]) || (y > 0 && !WET[i - GW]) || (y < GH - 1 && !WET[i + GW])) edge = 1;
else {
if (x > 0 && PT[i - 1]) edge = 1 - A[i - 1];
if (x < GW - 1 && PT[i + 1]) edge = Math.max(edge, 1 - A[i + 1]);
if (y > 0 && PT[i - GW]) edge = Math.max(edge, 1 - A[i - GW]);
if (y < GH - 1 && PT[i + GW]) edge = Math.max(edge, 1 - A[i + GW]);
}
}
if (PT[i]) rr *= A[i];
if (H[i] > 0) H[i] = Math.max(0, H[i] - rr * (edge ? 1 + 1.5 * E[i] * edge : 1));
S[i] = Math.max(0, S[i] - rr * 0.3);
if (H[i] > 0 || S[i] > 0.02) { alive = true; if (x < nx0) nx0 = x; if (x > nx1) nx1 = x; if (y < ny0) ny0 = y; if (y > ny1) ny1 = y; }
}
for (a = 0; a < NA; a++) {
p = AP[a];
var bp = pbox[p], bd = dbox[p], bu = ubox[p];
if (!bp && !bd && !bu) continue;
var u0 = GW, v0 = GH, u1 = -1, v1 = -1;
[bp, bd, bu].forEach(function (bb) { if (bb) { u0 = Math.min(u0, bb.x0); v0 = Math.min(v0, bb.y0); u1 = Math.max(u1, bb.x1); v1 = Math.max(v1, bb.y1); } });
var sx0 = Math.max(X0, u0), sy0 = Math.max(Y0, v0), sx1 = Math.min(X1, u1), sy1 = Math.min(Y1, v1);
var Pq = P[p], Dp = D[p], Up = U[p], settle = SETTLE[p], gr = GR[p], lf = LIFT[p];
var qx0 = GW, qy0 = GH, qx1 = -1, qy1 = -1;
for (y = sy0; y <= sy1; y++) for (x = sx0; x <= sx1; x++) {
i = y * GW + x;
var hh = PT[i] ? H[i] / A[i] : H[i], sp = Pq[i];
if (hh > 0) {
var dp = Dp[i], upv = Up[i];
if (sp === 0 && ((dp === 0 && upv === 0) || hh <= 0.6)) continue;
var qs = sp * settle * Math.max(0, 1 + TOOTH * (G[i] - 0.5) * gr), qu = 0;
if (hh > 0.6) { qs -= dp * lf; if (upv > 0) { qu = upv * lf; Up[i] = upv - qu; GD[i] = 1; } }
sp = sp - qs + qu;
var nd = dp + qs;
if (sp < 1e-6) { nd += sp; sp = 0; }
Pq[i] = sp; Dp[i] = nd;
if (sp > 0) { if (x < qx0) qx0 = x; if (x > qx1) qx1 = x; if (y < qy0) qy0 = y; if (y > qy1) qy1 = y; }
} else if (sp > 0) { Dp[i] += sp; Pq[i] = 0; }
}
if (bp) dbox[p] = bunion(dbox[p], bp.x0, bp.y0, bp.x1, bp.y1);
pbox[p] = qx1 >= 0 ? { x0: qx0, y0: qy0, x1: qx1, y1: qy1 } : null;
}
box = alive ? { x0: nx0, y0: ny0, x1: nx1, y1: ny1 } : null;
}
function stepOf(ms) { return Math.floor(ms * HZ / 1000) + held; }
function to(ms, until) {
var n = 0, goal = stepOf(ms);
if (!box && !pen && goal - 1 > steps) steps = goal - 1;
while (steps < goal && n < 240) {
steps++; step(steps); n++;
if (until && global.performance && global.performance.now() > until) break;
}
return steps >= goal;
}
function settle(until, max) {
pen = null;
var n = 0, cap = max > 0 ? Math.min(600, max) : 600;
while (box && n < cap) {
steps++; held++; step(steps); n++;
if (until && global.performance && global.performance.now() > until) break;
}
return !box;
}
function earliest() {
var ms = Math.max(0, Math.ceil((steps - held) * 1000 / HZ));
while (ms > 0 && stepOf(ms - 1) >= steps) ms--;
while (stepOf(ms) < steps) ms++;
return ms;
}
function wetAll() {
for (var i = 0; i < N; i++) { H[i] = Math.max(H[i], 0.9); S[i] = Math.max(S[i], 0.6); R[i] = 0.9 / (30 * 7); B[i] = 0.18; E[i] = 0.3; WET[i] = 1; A[i] = 1; PT[i] = 0; }
grow(0, 0, GW - 1, GH - 1); full = true; hmax = Math.max(hmax, 0.9);
}
function dryAll() {
for (var a = 0; a < AP.length; a++) {
var p = AP[a], Pp = P[p], Dp = D[p], Up = U[p];
for (var i = 0; i < N; i++) { var v = Pp[i] + Dp[i]; if (v > 0) { Up[i] += v; Pp[i] = 0; Dp[i] = 0; } }
[pbox[p], dbox[p]].forEach(function (bb) { if (bb) ubox[p] = bunion(ubox[p], bb.x0, bb.y0, bb.x1, bb.y1); });
pbox[p] = dbox[p] = null;
}
H.fill(0); S.fill(0); FX.fill(0); FY.fill(0); WET.fill(0); RUN.fill(0); A.fill(0); PT.fill(0); box = null; pen = null; full = true; hmax = 0;
}
function tilt(deg) { slope = Math.max(0, Math.min(60, +deg || 0)) / 60 * 0.06; }
function draw(ctx) {
if (!ctx || !ox) return;
var b = render();
if (b) ox.putImageData(img, 0, 0, b[0], b[1], b[2] - b[0] + 1, b[3] - b[1] + 1);
lay(ctx);
}
function pixels() { render(); return img.data; }
function patch(all) {
if (all) full = true;
var b = render();
if (!b) return null;
if (ox) ox.putImageData(img, 0, 0, b[0], b[1], b[2] - b[0] + 1, b[3] - b[1] + 1);
var pw = b[2] - b[0] + 1, ph = b[3] - b[1] + 1, px = new Uint8ClampedArray(pw * ph * 4);
for (var y = 0; y < ph; y++) {
var from = ((b[1] + y) * GW + b[0]) * 4;
px.set(img.data.subarray(from, from + pw * 4), y * pw * 4);
}
return { x: b[0], y: b[1], w: pw, h: ph, px: px.buffer };
}
function render() {
var all = full;
if (!all && !rbox) return null;
var X0 = all ? 0 : rbox.x0, Y0 = all ? 0 : rbox.y0, X1 = all ? GW - 1 : rbox.x1, Y1 = all ? GH - 1 : rbox.y1;
full = false; rbox = null;
var NA = AP.length, x, y, i, o, a, p;
for (y = Y0; y <= Y1; y++) for (x = X0; x <= X1; x++) {
i = y * GW + x; o = i * 3;
var tex = TOOTH * (G[i] - 0.5), k0 = 0, k1 = 0, k2 = 0, s0 = 0, s1 = 0, s2 = 0, any = false;
if (all || GD[i]) {
GD[i] = 0;
for (a = 0; a < NA; a++) {
p = AP[a];
var upv = U[p][i];
if (upv <= 0) continue;
var amt = upv * 0.9 * Math.max(0, 1 + tex * SHOWG[p]), qq = p * 3;
k0 += amt * PK[qq]; k1 += amt * PK[qq + 1]; k2 += amt * PK[qq + 2]; s0 += amt * PS[qq]; s1 += amt * PS[qq + 1]; s2 += amt * PS[qq + 2]; any = true;
}
GND[o] = any ? km(k0, s0, RG[0]) : RG[0]; GND[o + 1] = any ? km(k1, s1, RG[1]) : RG[1]; GND[o + 2] = any ? km(k2, s2, RG[2]) : RG[2];
k0 = k1 = k2 = s0 = s1 = s2 = 0; any = false;
}
for (a = 0; a < NA; a++) {
p = AP[a];
var dp = D[p][i], sp = P[p][i];
if (dp <= 0 && sp <= 0) continue;
var am = dp * 0.9 * Math.max(0, 1 + tex * SHOWG[p]) + sp, q3 = p * 3;
k0 += am * PK[q3]; k1 += am * PK[q3 + 1]; k2 += am * PK[q3 + 2]; s0 += am * PS[q3]; s1 += am * PS[q3 + 1]; s2 += am * PS[q3 + 2]; any = true;
}
var r0 = GND[o], r1 = GND[o + 1], r2 = GND[o + 2];
if (any) { r0 = km(k0, s0, r0); r1 = km(k1, s1, r1); r2 = km(k2, s2, r2); }
var wt = Math.min(1, H[i] * 1.5);
r0 *= 1 - 0.05 * wt; r1 *= 1 - 0.065 * wt; r2 *= 1 - 0.1 * wt;
if (showWet) {
var al = Math.min(0.75, 0.6 * Math.min(1, H[i] / 0.4) + 0.25 * Math.min(1, S[i] / 0.6));
r0 += (WETC[0] - r0) * al; r1 += (WETC[1] - r1) * al; r2 += (WETC[2] - r2) * al;
}
RL[o] = r0; RL[o + 1] = r1; RL[o + 2] = r2;
}
var d = img.data, bx0 = Math.max(0, X0 - 1), by0 = Math.max(0, Y0 - 1), bx1 = Math.min(GW - 1, X1 + 1), by1 = Math.min(GH - 1, Y1 + 1);
for (y = by0; y <= by1; y++) for (x = bx0; x <= bx1; x++) {
var a0 = 0, a1 = 0, a2 = 0, sum = 0;
for (var dy = -1; dy <= 1; dy++) {
var yy = y + dy;
if (yy < 0 || yy >= GH) continue;
for (var dx = -1; dx <= 1; dx++) {
var xx = x + dx;
if (xx < 0 || xx >= GW) continue;
var kk = (yy * GW + xx) * 3, ff = (dx ? 1 : 2) * (dy ? 1 : 2);
a0 += RL[kk] * ff; a1 += RL[kk + 1] * ff; a2 += RL[kk + 2] * ff; sum += ff;
}
}
i = y * GW + x;
var j = i * 4, oo = i * 3;
a0 /= sum; a1 /= sum; a2 /= sum;
var cover = Math.min(1, 12 * Math.max(Math.abs(a0 - RG[0]), Math.abs(a1 - RG[1]), Math.abs(a2 - RG[2])));
d[j] = to8(a0 * SH[oo]); d[j + 1] = to8(a1 * SH[oo + 1]); d[j + 2] = to8(a2 * SH[oo + 2]);
d[j + 3] = Math.round(255 * cover);
}
return [bx0, by0, bx1, by1];
}
function lay(ctx) {
ctx.save();
ctx.imageSmoothingEnabled = true;
if ('imageSmoothingQuality' in ctx) ctx.imageSmoothingQuality = 'medium';
ctx.drawImage(off, 0, 0, w, h);
ctx.restore();
}
function snapshot() {
return { H: H.slice(), S: S.slice(), R: R.slice(), B: B.slice(), E: E.slice(), RUN: RUN.slice(), A: A.slice(), PT: PT.slice(),
box: copyBox(box), slope: slope, steps: steps, held: held, hmax: hmax,
paints: AP.map(function (p) { return { p: p, P: P[p].slice(), D: D[p].slice(), U: U[p].slice() }; }) };
}
function scanBoxes() {
for (var p = 0; p < NP; p++) { pbox[p] = dbox[p] = ubox[p] = null; }
AP.forEach(function (p) {
var Pp = P[p], Dp = D[p], Up = U[p];
for (var y = 0; y < GH; y++) for (var x = 0; x < GW; x++) {
var i = y * GW + x;
if (Pp[i] > 0) pbox[p] = bunion(pbox[p], x, y, x, y);
if (Dp[i] > 0) dbox[p] = bunion(dbox[p], x, y, x, y);
if (Up[i] > 0) ubox[p] = bunion(ubox[p], x, y, x, y);
}
});
}
function restore(s) {
H.set(s.H); S.set(s.S); R.set(s.R); B.set(s.B); E.set(s.E); RUN.set(s.RUN); A.set(s.A); PT.set(s.PT); FX.fill(0); FY.fill(0);
AP.forEach(function (p) { P[p].fill(0); D[p].fill(0); U[p].fill(0); });
AP = s.paints.map(function (x) { return x.p; });
s.paints.forEach(function (x) { use(x.p); P[x.p].set(x.P); D[x.p].set(x.D); U[x.p].set(x.U); });
scanBoxes();
box = copyBox(s.box); slope = s.slope; steps = s.steps; held = s.held || 0; pen = null; full = true; hmax = s.hmax || 0;
}
function reset() {
H.fill(0); S.fill(0); FX.fill(0); FY.fill(0); WET.fill(0); R.fill(0); B.fill(0); E.fill(0); RUN.fill(0); A.fill(0); PT.fill(0);
AP.forEach(function (p) { P[p].fill(0); D[p].fill(0); U[p].fill(0); });
for (var p = 0; p < NP; p++) { pbox[p] = dbox[p] = ubox[p] = null; }
AP = []; box = null; steps = 0; held = 0; pen = null; slope = 0; full = true; hmax = 0;
}
paper(opts.paper || '');
return {
line: line, lift: lift, wet: wetAll, dry: dryAll, tilt: tilt, to: to, settle: settle, earliest: earliest, draw: draw, pixels: pixels, patch: patch,
snapshot: snapshot, restore: restore, reset: reset,
wetness: function (on) { showWet = !!on; full = true; },
paper: function (id) { paper(id); },
ground: function (hex) { if (hex === groundHex) return; groundHex = hex; RG = rgb(hex).map(lin); full = true; },
ms: function () { return (steps - held) * 1000 / HZ; },
steps: function () { return steps; },
busy: function () { return !!box; },
level: function () { return hmax; },
moving: function () {
if (!box) return false;
if (pen || hmax > 0.02) return true;
for (var a = 0; a < AP.length; a++) if (pbox[AP[a]]) return true;
return false;
},
size: { w: w, h: h, cols: GW, rows: GH }
};
}
var LINE = 1, MOMENT = 2, LAST = 4, SEAM = 8, DONE = 16, LETDRY = 32;
function track(strokes, opts) {
opts = opts || {};
var n = strokes.length, at = new Float64Array(n), first = new Int32Array(n), flags = new Uint8Array(n);
var sum = 0, prev = null, line0 = -1, any = false;
for (var k = 0; k < n; k++) {
var q = strokes[k] || {}, t = typeof q.t === 'number' && isFinite(q.t) ? q.t : 0;
if (prev != null && t < prev && !opts.page) flags[k] |= SEAM;
sum += prev == null ? 0 : Math.max(0, t - prev);
prev = t; at[k] = sum;
if (k === 0 || q.start === true) {
if (line0 >= 0 && k > 0) flags[k - 1] |= LAST;
line0 = q.pen === 'water' && q.wc && typeof q.wc === 'object' ? k : -1;
if (line0 >= 0) any = true;
}
first[k] = line0;
if (line0 >= 0) flags[k] |= strokes[line0].wc.do ? (strokes[line0].wc.do === 'done' ? MOMENT | DONE : MOMENT) : LINE;
}
if (line0 >= 0 && n) flags[n - 1] |= LAST;
if (!opts.page) for (var j = 0; j + 1 < n; j++) if ((flags[j] & DONE) && !(flags[j + 1] & SEAM)) flags[j] |= LETDRY;
var wc = opts.wc || (any ? create(opts.w, opts.h, opts) : null), next = Math.max(0, Math.min(n, opts.from | 0)), phase = 0, ended = false;
var cps = [], every = 300, KEEP = opts.keep != null ? opts.keep : 8, lastCp = -1e9;
var lap = null;
function lapTo(f, until) {
if (!lap) return true;
if (f < 1) {
var goal = lap.h0 - (lap.h0 - 0.02) * Math.max(0, f);
while (wc.busy() && wc.moving() && wc.level() > goal) {
wc.settle(0, 1);
if (until && global.performance && global.performance.now() > until) return false;
}
if (wc.busy() && wc.moving()) return true;
}
if (!wc.settle(until)) return false;
lap = null;
return true;
}
function moment(d) {
if (d.do === 'wet') wc.wet();
else if (d.do === 'dry') wc.dry();
else if (d.do === 'tilt') wc.tilt(d.a);
}
function reach(k, until) {
if (!wc) { next = Math.max(next, Math.min(k, n)); return true; }
if (k > n) k = n;
while (next < k) {
if (lap && !lapTo(Infinity, until)) return false;
var f = flags[next];
if (phase === 0 && KEEP > 0 && (next === 0 || (strokes[next] && strokes[next].start === true)) &&
wc.steps() - lastCp >= every && !(cps.length && cps[cps.length - 1].k >= next)) {
if (cps.length >= KEEP) { cps = cps.filter(function (c, i) { return i % 2; }); every *= 2; }
cps.push({ k: next, s: wc.snapshot() }); lastCp = wc.steps();
}
if (phase === 0) { if ((f & SEAM) && !wc.settle(until)) return false; phase = 1; }
if (phase === 1) { if (!wc.to(at[next], until)) return false; phase = 2; }
if (phase === 2) {
if (f & LINE) wc.line(strokes, next, strokes[first[next]].wc, at[next], first[next]);
else if (f & MOMENT) moment(strokes[first[next]].wc);
if (f & LETDRY) { lap = { h0: wc.level() }; phase = 4; }
else phase = f & DONE ? 3 : 4;
}
if (phase === 3) { if (!wc.settle(until)) return false; }
if (f & LAST) wc.lift();
next++; phase = 0;
if (until && next < k && global.performance && global.performance.now() > until) return false;
}
return true;
}
function toward(k, f, until) {
if (!wc || next !== k || phase !== 0 || k >= n || k < 1) return true;
if (lap) return lapTo(f, until);
return wc.to(at[k - 1] + (at[k] - at[k - 1]) * Math.max(0, Math.min(1, f)), until);
}
function end(until) {
if (!wc) return true;
if (!reach(n, until)) return false;
if (!wc.settle(until)) return false;
ended = true;
return true;
}
function reset() { next = 0; phase = 0; ended = false; lap = null; if (wc) wc.reset(); }
function seek(k) {
if (!wc || (k >= next && !ended)) return;
var best = null;
for (var i = 0; i < cps.length; i++) if (cps[i].k <= k) best = cps[i];
ended = false; phase = 0; lap = null;
if (best) { wc.restore(best.s); next = best.k; lastCp = wc.steps(); }
else { wc.reset(); next = 0; lastCp = -1e9; }
}
return {
has: any, water: wc, reach: reach, toward: toward, end: end, reset: reset, seek: seek,
flags: flags, first: first,
saved: function () { return cps.length; },
at: function () { return next; }, ended: function () { return ended; },
laid: function () { return true; },
draw: function (ctx) { if (wc) wc.draw(ctx); },
time: function (k) { return k < n ? at[k] : sum; }
};
}
var scratch = null;
function picture(strokes, opts) {
if (!has(strokes)) return null;
var w = opts.w, h = opts.h;
if (!scratch || scratch.size.w !== w || scratch.size.h !== h) scratch = create(w, h, opts);
else { scratch.reset(); scratch.paper(opts.paper || ''); }
scratch.ground(opts.ground || '#ffffff');
var tr = track(strokes, { wc: scratch, page: opts.page !== false }), g;
for (g = 0; g < 1e5 && !tr.reach(strokes.length); g++);
if (opts.dried) for (g = 0; g < 1e5 && !tr.end(); g++);
var cv = still(scratch, w, h);
cv.wet = scratch.moving() ? 'moving' : scratch.busy() ? 'damp' : '';
return cv;
}
function still(wc, w, h) {
var cv = global.document.createElement('canvas');
cv.width = wc.size.cols; cv.height = wc.size.rows;
var x = cv.getContext('2d');
x.setTransform(cv.width / w, 0, 0, cv.height / h, 0, 0);
wc.draw(x);
return cv;
}
var pics = typeof WeakMap !== 'undefined' ? new WeakMap() : null, revs = pics ? new WeakMap() : null;
function mix(h, q) {
h = (h * 31 + ((q.x * 100) | 0) + ((q.y * 100) | 0) * 7 + (q.t | 0) * 3 + ((q.size * 100) | 0)) | 0;
for (var p = q.wc && q.wc.p, i = 0; p && i < p.length; i++) {
for (var s = String(p[i][0]), j = 0; j < s.length; j++) h = (h * 31 + s.charCodeAt(j)) | 0;
h = (h * 31 + ((p[i][1] * 100) | 0)) | 0;
}
return h;
}
function geo(strokes, n) { var h = 0; for (var k = 0; k < n; k++) h = mix(h, strokes[k] || {}); return h; }
function pageKey(strokes, o) { return o.w + 'x' + o.h + ':' + (o.paper || '') + ':' + o.ground + ':' + strokes.length + ':' + geo(strokes, strokes.length); }
function lay2(ctx, cv, o) {
ctx.save(); ctx.imageSmoothingEnabled = true;
if ('imageSmoothingQuality' in ctx) ctx.imageSmoothingQuality = 'medium';
ctx.drawImage(cv, 0, 0, o.w, o.h); ctx.restore();
}
var made = 0;
function pageWater(ctx, strokes, o, only) {
if (!pics || !has(strokes)) return true;
var k = pageKey(strokes, o), e = pics.get(strokes);
if (!e || e.k !== k) {
if (only) return false;
made++;
warm([strokes], o, 0, {});
e = pics.get(strokes);
}
if (e.pic) lay2(ctx, e.pic, o);
return true;
}
var RUN_MS = 33, RUN_MOST = 240, RUN_WHOLE = 40, DRY = 6, RUN_BYTES = 96e6;
var runs = pics ? new WeakMap() : null, selves = pics ? new WeakMap() : null, kept = [], keptBytes = 0, room = RUN_MOST;
function known(frames, o) {
var many = 0;
if (selves) (frames || []).forEach(function (f) {
if (f && f.strokes && has(f.strokes)) { selves.set(f.strokes, f.draw === true); if (f.draw === true) many++; }
});
room = Math.max(24, Math.min(RUN_MOST, Math.floor(3 * RUN_BYTES / Math.max(1, many) / (Math.ceil(o.w / CELL) * Math.ceil(o.h / CELL) * 4))));
}
function dueOf(st) {
var H = global.SkriblHold, f = { strokes: st, draw: true }, i, d, n = 1, out = [1], most;
if (!H || !H.dueCount || !selves || !selves.get(st)) return null;
most = Math.min(room, Math.ceil(H.pageMs(f) / RUN_MS));
for (i = 1; i <= most; i++) if ((d = H.dueCount(f, i / most)) > n) out.push(n = d);
return out;
}
function walk(strokes, wc, due, out) {
var tr = track(strokes, { wc: wc, page: true, keep: 0 }), j = 0, at = 0, dry = 0;
function late(until) { return until && (global.performance ? global.performance.now() : Date.now()) > until; }
function step(n) {
var whole = j % RUN_WHOLE === 0, b = wc.patch(whole);
if (b) { b.n = n; b.whole = whole; out(b); }
j++; at = wc.steps();
}
return function (until) {
while (due && j < due.length) {
if (!tr.reach(due[j], until)) return false;
step(due[j]);
if (late(until)) return false;
}
while (due && wc.busy()) {
wc.settle(until, DRY - (wc.steps() - at));
if (wc.busy() && wc.steps() - at >= DRY) step(strokes.length + ++dry);
if (late(until)) return false;
}
return tr.end(until);
};
}
function newRun(k, wc) { return { k: k, cols: wc.size.cols, rows: wc.size.rows, steps: [], bytes: 0, at: 0, dry: 0, on: false, cv: null }; }
function addStep(run) { return function (b) { run.steps.push(b); run.bytes += b.px.byteLength; }; }
function letGo(run) { var i = kept.indexOf(run); if (i >= 0) { kept.splice(i, 1); keptBytes -= run.bytes; } run.steps = null; }
function keepRun(st, run) {
if (!run || !run.steps.length) return;
if (runs.get(st)) letGo(runs.get(st));
runs.set(st, run); kept.push(run); keptBytes += run.bytes;
while (keptBytes > RUN_BYTES && kept.length > 1) letGo(kept[0]);
}
function layRun(ctx, run, to, o) {
var S = run.steps, x;
if (!run.cv) { run.cv = global.document.createElement('canvas'); run.cv.width = run.cols; run.cv.height = run.rows; run.at = 0; }
x = run.cv.getContext('2d');
if (run.at > 0 && S[run.at - 1].n > to) {
x.clearRect(0, 0, run.cols, run.rows);
for (run.at = 0; run.at < S.length && S[run.at].n <= to; run.at++);
while (run.at > 0 && !S[run.at - 1].whole) run.at--;
if (run.at > 0) run.at--;
}
for (; run.at < S.length && S[run.at].n <= to; run.at++) {
var s = S[run.at];
x.putImageData(new global.ImageData(new Uint8ClampedArray(s.px), s.w, s.h), s.x, s.y);
}
if (run.at) lay2(ctx, run.cv, o);
}
function pageDraws(ctx, strokes, n, o, only, exact) {
if (!revs || !has(strokes)) return true;
var k = pageKey(strokes, o), r = revs.get(strokes), g, until = exact ? 0 : (global.performance ? global.performance.now() : Date.now()) + 8;
var run = exact ? null : runs.get(strokes), len = strokes.length;
selves.set(strokes, true);
if (run && run.steps && run.k === k) {
drew = { n: n, kept: true };
if (n < len) { run.dry = 0; run.on = run.on || n > 0; layRun(ctx, run, n, o); return true; }
if (run.on && run.steps[run.steps.length - 1].n > len + run.dry) { layRun(ctx, run, len + ++run.dry, o); return false; }
run.on = false;
pageWater(ctx, strokes, o, only);
return true;
}
if (r && r.k !== k) r = null;
if (n >= strokes.length && !(r && r.tr && r.tr.at())) { pageWater(ctx, strokes, o, only); return true; }
if (!r) { r = { k: k, wc: create(o.w, o.h, o), tr: null }; revs.set(strokes, r); }
if (!r.tr || n < r.tr.at() || (r.tr.ended() && n < strokes.length)) { r.wc.reset(); r.tr = track(strokes, { wc: r.wc, page: true }); }
var done = n >= strokes.length ? r.tr.end(until) : (r.tr.reach(n, until), true);
if (exact) for (g = 0; g < 1e5 && !(n >= strokes.length ? r.tr.end() : r.tr.reach(n)); g++);
r.tr.draw(ctx);
drew = { n: n, at: r.tr.at(), kept: false };
return exact || done;
}
var drew = null;
function warm(pages, o, until, me) {
if (!pics) return true;
me = me || {};
var k0 = o.w + 'x' + o.h + ':' + (o.paper || '') + ':' + o.ground;
if (me.k0 !== k0) { me.k0 = k0; me.st = null; me.key = ''; me.go = null; me.wc = null; }
for (var i = 0; i < pages.length; i++) {
var st = pages[i];
if (!has(st)) continue;
var k = pageKey(st, o), e = pics.get(st);
if (e && e.k === k) continue;
if (me.st !== st || me.key !== k || !me.go) {
if (!me.wc) me.wc = create(o.w, o.h, o);
else me.wc.reset();
me.st = st; me.key = k;
var due = dueOf(st);
me.run = due ? newRun(k, me.wc) : null;
me.go = walk(st, me.wc, due, me.run && addStep(me.run));
}
while (!me.go(until)) if (until) return false;
pics.set(st, { k: k, pic: still(me.wc, o.w, o.h) });
keepRun(st, me.run);
me.st = me.go = me.run = null;
}
me.wc = null;
return true;
}
var behind = null;
function ahead(frames, first, wo, done, me) {
var list = [], wk = null, h = { on: true, stop: function () { h.on = false; quit(); } }, t = function (ms) { return (global.performance ? global.performance.now() : Date.now()) + ms; };
(first || []).concat(frames.map(function (f, i) { return i; })).forEach(function (i) { if (frames[i] && frames[i].strokes) list.push(frames[i].strokes); });
me = me || {};
function quit() { if (wk) { try { wk.terminate(); } catch (e) {   } wk = null; } }
function loop() {
global.requestAnimationFrame(function step() {
if (!h.on) return;
if (!warm(list, wo(), t(8), me)) { global.requestAnimationFrame(step); return; }
h.on = false; done();
});
}
if (behind) behind.stop();
behind = null;
var o0 = wo();
known(frames, o0);
var all = warm(list, wo(), t(4), me), todo = [], due = [], sent = [], want = 0;
if (SRC && global.document && typeof global.Worker === 'function') {
list.forEach(function (st) {
if (todo.indexOf(st) >= 0 || !has(st)) return;
var e = pics.get(st), key = pageKey(st, o0), r = runs.get(st), bare = !(e && e.k === key);
var steps = r && r.steps && r.k === key ? null : dueOf(st);
if (!bare && !steps) return;
todo.push(st); due.push(steps); sent.push({ k: key, bare: bare }); if (bare) want++;
});
if (todo.length) try { wk = new global.Worker(SRC); } catch (e) { wk = null; }
}
if (!wk && all) return null;
if (wk) {
var n = 0, way = {}, bg = all;
me.st = me.go = me.run = null;
wk.onmessage = function (e) {
var d = e.data || {}, st = todo[d.i];
if (!st || !(h.on || bg)) return;
if (d.t === 'way') { addStep(way[d.i] || (way[d.i] = newRun(sent[d.i].k, { size: d })))(d.b); return; }
if (d.t !== 'page') return;
var key = sent[d.i].k, was = pics.get(st);
if (pageKey(st, o0) === key) {
if (!(was && was.k === key)) {
var cv = global.document.createElement('canvas');
cv.width = d.cols; cv.height = d.rows;
cv.getContext('2d').putImageData(new global.ImageData(new Uint8ClampedArray(d.px), d.cols, d.rows), 0, 0);
pics.set(st, { k: key, pic: cv });
}
keepRun(st, way[d.i]);
}
if (++n === todo.length) quit();
if (sent[d.i].bare && !--want && !bg) { bg = true; if (wk) behind = { stop: quit }; loop(); }
};
wk.onerror = function (e) { if (e && e.preventDefault) e.preventDefault(); quit(); if (h.on && !bg) loop(); };
wk.postMessage({ t: 'pages', pages: todo, due: due, opts: { w: o0.w, h: o0.h, paper: o0.paper, ground: o0.ground } });
if (bg) { h.on = false; behind = { stop: quit }; return null; }
return h;
}
loop();
return h;
}
function has(strokes) {
for (var k = 0; k < (strokes || []).length; k++) {
var q = strokes[k];
if (q && (k === 0 || q.start === true) && q.pen === 'water') return true;
}
return false;
}
function layer(cv, water, lg) {
var el = cv.__water;
if (!water || !cv.parentNode) { if (el) el.style.display = 'none'; return; }
if (!el || el.parentNode !== cv.parentNode) {
el = global.document.createElement('canvas');
el.setAttribute('aria-hidden', 'true');
el.className = 'water-layer';
el.style.cssText = 'position:absolute;z-index:0;pointer-events:none';
el.style.borderRadius = global.getComputedStyle(cv).borderRadius;
cv.parentNode.insertBefore(el, cv);
cv.__water = el;
}
var b = parseFloat(global.getComputedStyle(cv).borderTopWidth) || 0, dpr = Math.max(1, Math.min(3, global.devicePixelRatio || 1));
var cw = Math.max(0, cv.offsetWidth - 2 * b), ch = Math.max(0, cv.offsetHeight - 2 * b);
el.style.left = (cv.offsetLeft + b) + 'px'; el.style.top = (cv.offsetTop + b) + 'px';
el.style.width = cw + 'px'; el.style.height = ch + 'px'; el.style.display = '';
var W = Math.max(1, Math.round(cw * dpr)), H = Math.max(1, Math.round(ch * dpr));
if (el.width !== W || el.height !== H) { el.width = W; el.height = H; }
paint(cv, water, lg);
}
function paint(cv, water, lg) {
var el = cv.__water;
if (!water || !el || el.style.display === 'none') return;
var x = el.getContext('2d');
x.setTransform(1, 0, 0, 1, 0, 0);
x.clearRect(0, 0, el.width, el.height);
x.setTransform(el.width / lg.width, 0, 0, el.height / lg.height, 0, 0);
water.draw(x);
}
function follow(tl, i, ms, exact) {
var w = tl.water;
if (!w) return true;
if (w.helper) return w.want(i, ms);
var g, got = followTo(tl, i, ms, exact ? 0 : (global.performance ? global.performance.now() : Date.now()) + 8);
if (exact) for (g = 0; g < 1e5 && !got; g++) got = followTo(tl, i, ms, 0);
w.got = got; w.gotMs = ms;
return got;
}
function followTo(tl, i, ms, until) {
var w = tl.water, k = i > 0 ? (tl[i - 1].i | 0) + 1 : 0;
w.played = true;
w.seek(k);
var got = w.reach(k, until);
if (got && i > 0 && i < tl.length) {
var a = tl[i - 1].playT, b = tl[i].playT, f = b > a ? (ms - a) / (b - a) : 0;
got = w.toward(tl[i].i | 0, f, until);
}
return got;
}
function hold(tl, ms, rate) {
var w = tl && tl.water;
if (!w) return ms;
if (w.helper) return w.room(ms, rate);
return w.got === false && w.gotMs != null && w.gotMs < ms ? w.gotMs : ms;
}
function dryOver(tl, frac) {
var w = tl && tl.water, g;
if (!w || !w.water) return;
var wc = w.water;
if (!w.dryAt) {
for (g = 0; g < 1e5 && !w.reach(w.flags.length); g++);
var s0 = wc.snapshot(), a = wc.steps();
for (g = 0; g < 1e5 && !wc.settle(); g++);
w.dryAt = { a: a, n: wc.steps() - a };
wc.restore(s0);
}
var goal = w.dryAt.a + Math.ceil(w.dryAt.n * Math.max(0, Math.min(1, frac)));
for (g = 0; g < 1e5 && wc.steps() < goal && wc.busy(); g++) wc.settle(0, goal - wc.steps());
}
function finish(tl) {
if (tl && tl.water && tl.water.helper) return tl.water.finish();
return !tl || !tl.water || tl.water.end((global.performance ? global.performance.now() : Date.now()) + 8);
}
var CAP = 45;
function now() { return global.performance ? global.performance.now() : Date.now(); }
function helper(strokes, opts, tl) {
if (!SRC || typeof global.Worker !== 'function' || !global.document || !tl || !has(strokes)) return null;
var o = { w: opts.w, h: opts.h, paper: opts.paper || '', ground: opts.ground || '#ffffff' };
var cols = Math.max(8, Math.ceil(o.w / CELL)), rows = Math.max(8, Math.ceil(o.h / CELL));
var cv = global.document.createElement('canvas');
cv.width = cols; cv.height = rows;
var cx = cv.getContext('2d'), plan = [], q;
for (q = 0; q < tl.length; q++) plan.push([tl[q].i | 0, tl[q].playT]);
var wk = null, fall = null, ftl = null, gen = 0, pics = [], px = null, fresh = false, k = 0, newest = -1, cur = {},
endIn = false, endShown = false, last = 0, rate = 1, rest = null, restDone = false, restAsked = -2;
function step() { return Math.max(1, 1000 / 60 * rate); }
function post(m, t) { if (wk) try { wk.postMessage(m, t || []); } catch (e) { takeOver(); } }
function start() {
if (wk || fall) return;
if (typeof opts.rate === 'function') rate = opts.rate() || 1;
try { wk = new global.Worker(SRC); } catch (e) { wk = null; takeOver(); return; }
wk.onmessage = got;
wk.onerror = function (e) { if (e && e.preventDefault) e.preventDefault(); takeOver(); };
post({ t: 'init', strokes: strokes, opts: o, plan: plan, rate: rate, cap: CAP, gen: gen, from: last, playing: me.played });
if (restAsked > -2 && !restDone) post({ t: 'rest', k: restAsked });
}
function got(e) {
var d = e.data || {};
if (d.t === 'rest') { rest = d.px; restDone = !d.part; if (!me.played) fresh = true; return; }
if (d.t === 'fail') { takeOver(); return; }
if (d.t !== 'pic' || d.gen !== gen) return;
pics.push(d);
newest = d.ms;
if (d.end) endIn = true;
}
function takeOver() {
if (wk) { try { wk.terminate(); } catch (e) {   } wk = null; }
if (fall) return;
fall = track(strokes, o);
fall.played = me.played;
ftl = tl.slice(); ftl.water = fall;
}
function seekTo(ms) {
gen++; pics = []; newest = -1; endIn = endShown = false;
if (ms <= 0) { px = null; cx.clearRect(0, 0, cols, rows); }
post({ t: 'seek', gen: gen, ms: ms });
}
function lay(ms, dry) {
var took = 0;
while (pics.length && pics[0].ms <= ms) {
var p = pics[0];
if (p.dry && !dry) break;
pics.shift(); took++;
if (p.px) { px = p.px; fresh = true; }
k = p.k; cur = p;
if (p.end) endShown = true;
if (p.dry) break;
}
if (took) post({ t: 'used', gen: gen, n: took });
}
function want(i, ms) {
if (!me.played) { me.played = true; cx.clearRect(0, 0, cols, rows); fresh = !!px; if (fall) fall.played = true; post({ t: 'play' }); }
if (fall) { var g = followTo(ftl, i, ms, now() + 8); fall.got = g; fall.gotMs = ms; return g; }
start();
if (fall) return want(i, ms);
if (ms < last - 0.5 || (ms > newest && ms - last > 8 * step())) seekTo(ms);
last = ms;
lay(ms, false);
return endIn || newest >= ms;
}
function room(ms, r) {
if (r && r !== rate) {
var slower = r < rate;
rate = r;
post({ t: 'rate', r: r });
if (slower && !fall) seekTo(last);
}
if (fall) return fall.got === false && fall.gotMs != null && fall.gotMs < ms ? fall.gotMs : ms;
start();
if (endIn) return ms;
return Math.min(ms, Math.max(newest, last));
}
function finish() {
if (fall) return fall.end(now() + 8);
start();
if (fall) return fall.end(now() + 8);
lay(Infinity, true);
return endShown;
}
function draw(ctx) {
if (fall) { fall.draw(ctx); return; }
var src = me.played ? px : rest;
if (!src) return;
if (fresh) { cx.putImageData(new global.ImageData(new Uint8ClampedArray(src), cols, rows), 0, 0); fresh = false; }
ctx.save();
ctx.imageSmoothingEnabled = true;
if ('imageSmoothingQuality' in ctx) ctx.imageSmoothingQuality = 'medium';
ctx.drawImage(cv, 0, 0, o.w, o.h);
ctx.restore();
}
function restAt(kk, until) {
if (fall) return kk >= 0 ? fall.reach(kk, until) : fall.end(until);
if (restAsked !== kk) { restAsked = kk; restDone = false; start(); post({ t: 'rest', k: kk }); }
return restDone;
}
function sleep() {
if (wk) { try { wk.terminate(); } catch (e) {   } wk = null; }
gen++; pics = []; newest = -1; endIn = endShown = false; last = 0;
if (!restDone) restAsked = -2;
}
var me = {
helper: true, has: true, played: false, water: null, size: { w: o.w, h: o.h, cols: cols, rows: rows },
want: want, room: room, finish: finish, draw: draw, sleep: sleep,
ended: function () { return fall ? fall.ended() : me.played ? endShown : restDone; },
laid: function () { return !!fall || !!(me.played ? px : rest); },
at: function () { return fall ? fall.at() : k; },
level: function () { return fall ? fall.water.level() : cur.lv || 0; },
busy: function () { return fall ? fall.water.busy() : !!cur.bz; },
moving: function () { return fall ? fall.water.moving() : !!cur.mv; },
reach: function (kk, until) { return me.played ? true : restAt(kk, until); },
end: function (until) { return me.played ? finish() : restAt(-1, until); },
toward: function () { return true; }, seek: function () {}, reset: function () {},
saved: function () { return 0; }
};
return me;
}
function worker() {
var TL = null, R = null, strokes = null, o = null, cap = CAP, rate = 1, gen = 0, next = 0, ahead = 0,
pDone = true, dry = false, mark = '', rK = -2, rDone = true, rAt = -1e9, playing = false, busy = false, F = null, fo = null, fi = 0, fwc = null, fgo = null, fdue = null;
function search(ms) {
var lo = 0, hi = TL.length;
while (lo < hi) { var m = (lo + hi) >> 1; if (TL[m].playT <= ms) lo = m + 1; else hi = m; }
return lo;
}
function picture(ms, extra) {
var wc = TL.water.water, m = wc.steps() + ':' + TL.water.at(),
msg = { t: 'pic', gen: gen, ms: ms, k: TL.water.at(), lv: wc.level(), bz: wc.busy(), mv: wc.moving() };
for (var key in extra) msg[key] = extra[key];
if (m === mark && !msg.end) { global.postMessage(msg); return; }
mark = m;
var px = wc.pixels().slice();
msg.px = px.buffer;
global.postMessage(msg, [px.buffer]);
}
function onP(until) {
var total = TL.length ? TL[TL.length - 1].playT : 0;
if (!dry) {
var i = search(next);
if (!followTo(TL, i, next, until)) return false;
if (i < TL.length) { picture(next); ahead++; next += Math.max(1, 1000 / 60 * rate); return true; }
dry = true;
}
var wc = TL.water.water, done = !wc.busy() || wc.settle(until, 6);
picture(total, done ? { dry: true, end: true } : { dry: true });
ahead++;
if (done) pDone = true;
return true;
}
function onF(until) {
if (!fgo) {
fwc = create(fo.w, fo.h, fo);
fgo = walk(F[fi], fwc, fdue && fdue[fi], function (b) { global.postMessage({ t: 'way', i: fi, b: b, cols: fwc.size.cols, rows: fwc.size.rows }, [b.px]); });
}
if (!fgo(until)) return;
var px = fwc.pixels().slice();
global.postMessage({ t: 'page', i: fi, px: px.buffer, cols: fwc.size.cols, rows: fwc.size.rows }, [px.buffer]);
fi++; fgo = fwc = null;
}
function onR(until) {
var done = rK >= 0 ? R.reach(rK, until) : R.end(until);
if (!done && now() - rAt < 200) return;
rAt = now();
if (done) rDone = true;
var px = R.water.pixels().slice();
global.postMessage({ t: 'rest', px: px.buffer, part: !done }, [px.buffer]);
}
function loop() {
busy = false;
var t0 = now(), until = t0 + 40;
while (now() < until) {
if (R && !rDone && !playing) { onR(until); continue; }
if (TL && !pDone && ahead < cap) { if (!onP(until)) break; continue; }
if (R && !rDone) { onR(until); continue; }
if (F && fi < F.length) { onF(until); continue; }
return;
}
if (!busy) { busy = true; global.setTimeout(loop, 0); }
}
global.onmessage = function (e) {
var d = e.data || {};
try {
if (d.t === 'init') {
strokes = d.strokes; o = d.opts; cap = d.cap || CAP; rate = d.rate || 1; gen = d.gen || 0; next = d.from || 0; playing = !!d.playing;
TL = d.plan.map(function (p) { return { i: p[0], playT: p[1] }; });
TL.water = track(strokes, o);
pDone = !TL.water.water; dry = false; ahead = 0; mark = '';
} else if (d.t === 'rest') {
if (!R) R = track(strokes, { w: o.w, h: o.h, paper: o.paper, ground: o.ground, keep: 0 });
if (rK !== d.k) { rK = d.k; rDone = false; rAt = -1e9; }
} else if (d.t === 'seek' && TL) {
gen = d.gen; next = d.ms; ahead = 0; dry = false; mark = ''; pDone = !TL.water.water;
} else if (d.t === 'used') {
if (d.gen === gen) ahead = Math.max(0, ahead - d.n);
} else if (d.t === 'rate') {
rate = d.r || 1;
} else if (d.t === 'play') {
playing = true;
} else if (d.t === 'pages') {
F = d.pages; fo = d.opts; fdue = d.due; fi = 0; fgo = fwc = null;
}
} catch (err) {
global.postMessage({ t: 'fail' });
return;
}
if (!busy) { busy = true; global.setTimeout(loop, 0); }
};
}
if (!global.document && typeof global.importScripts === 'function') worker();
global.SkriblWatercolor = {
create: create, track: track, has: has, picture: picture, pageWater: pageWater, pageDraws: pageDraws, known: known, warm: warm, ahead: ahead, mix: mix, geo: geo,
made: function () { return made; }, drew: function () { return drew; }, steps: function () { return [kept.length, keptBytes]; }, PAINTS: PAINTS, PALETTES: PALETTES, WATER: WATER, SETTINGS: SETTINGS, hex: hex,
CELL: CELL, HZ: HZ, layer: layer, paint: paint, follow: follow, finish: finish, dryOver: dryOver,
helper: helper, hold: hold
};
})(typeof window !== 'undefined' ? window : self);

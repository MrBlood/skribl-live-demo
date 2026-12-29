
(function (global) {
'use strict';
var CELL = 2.4;
var P = {
cold:  [0.05,  2.6, 5.3,  0,     0,      0.35,  0.35],
hot:   [0.012, 1.8, 3.7,  0,     0,      0.1,   0.12],
rough: [0.09,  3.4, 7.2,  0,     0,      0.6,   0.35],
hemp:  [0.045, 2.6, 5.3,  0.06,  0,      0.3,   1.3],
sketch:[0.03,  2,   4.4,  0,     0,      0.2,   1],
parch: [0.01,  3,   9,    0,     0.06,   0.06,  0]
};
function hash(i, j, k) {
var n = Math.imul(i, 73856093) ^ Math.imul(j, 19349663) ^ Math.imul(k + 1, 83492791);
n = Math.imul(n ^ (n >>> 13), 1274126177);
n ^= n >>> 16;
return (n >>> 0) / 4294967296;
}
function noise(x, y, c, k) {
var fx = x / c, fy = y / c, x0 = Math.floor(fx), y0 = Math.floor(fy);
var tx = fx - x0, ty = fy - y0;
tx = tx * tx * (3 - 2 * tx); ty = ty * ty * (3 - 2 * ty);
var a = hash(x0, y0, k), b = hash(x0 + 1, y0, k), c0 = hash(x0, y0 + 1, k), d = hash(x0 + 1, y0 + 1, k);
return (a + (b - a) * tx) * (1 - ty) + (c0 + (d - c0) * tx) * ty;
}
function rgbOf(hex) {
var m = /^#?([0-9a-f]{6})$/i.exec(String(hex || '').trim());
var n = m ? parseInt(m[1], 16) : 0x0d0f14;
return [n >> 16 & 255, n >> 8 & 255, n & 255];
}
var heights = {};
function height(id, w, h) {
var key = [id, Math.round(w), Math.round(h)].join(' ');
if (heights[key]) return heights[key];
var p = P[id], GW = Math.ceil(w / CELL) + 2, GH = Math.ceil(h / CELL) + 2, x, y;
var G = new Float32Array(GW * GH);
for (y = 0; y < GH; y++) for (x = 0; x < GW; x++) {
var v = noise(x + 0.37, y + 0.81, p[1], 1) * 0.65 + noise(x + 2.9, y + 1.7, p[2], 2) * 0.35;
G[y * GW + x] = Math.max(0, Math.min(1, 0.5 + (v - 0.5) * 1.3));
}
var ks = Object.keys(heights);
if (ks.length > 6) delete heights[ks[0]];
return (heights[key] = { G: G, GW: GW, GH: GH });
}
var made = {}, order = [];
function layers(id, w, h, ground, amp) {
var key = [id, Math.round(w), Math.round(h), ground, amp].join(' ');
if (made[key]) return made[key];
var p = P[id], shade = p[0] * amp, fibre = p[3] * amp, mottle = p[4] * amp;
var hm = height(id, w, h), G = hm.G, GW = hm.GW, GH = hm.GH, n = GW * GH, x, y, i;
var F = null;
if (fibre) {
F = new Float32Array(n);
var B = 16;
for (var by = -2; by * B < GH + B; by++) for (var bx = -2; bx * B < GW + B; bx++) {
for (var f = 0; f < 85; f++) {
var fx = (bx + hash(bx, by, 100 + f * 4)) * B, fy = (by + hash(bx, by, 101 + f * 4)) * B;
var an = hash(bx, by, 102 + f * 4) * Math.PI, len = 10 + hash(bx, by, 103 + f * 4) * 18;
var dx = Math.cos(an), dy = Math.sin(an);
for (var t = 0; t < len; t++, fx += dx, fy += dy) {
var ix = Math.floor(fx), iy = Math.floor(fy);
if (ix >= 0 && iy >= 0 && ix < GW && iy < GH) F[iy * GW + ix] += 1;
}
}
}
for (i = 0; i < n; i++) F[i] = Math.min(1, F[i] / 12);
}
var g = rgbOf(ground), dark = (g[0] + g[1] + g[2]) / 3 < 90;
var K = dark ? 2 : 1;
var under = document.createElement('canvas'), over = document.createElement('canvas');
under.width = over.width = GW; under.height = over.height = GH;
var ui = under.getContext('2d').createImageData(GW, GH), oi = over.getContext('2d').createImageData(GW, GH);
var U = ui.data, O = oi.data;
for (y = 0; y < GH; y++) for (x = 0; x < GW; x++) {
i = y * GW + x;
var ul = G[Math.max(0, y - 1) * GW + Math.max(0, x - 1)], dr = G[Math.min(GH - 1, y + 1) * GW + Math.min(GW - 1, x + 1)];
var s = 1 + shade * (dr - ul) * 1.6;
var a = Math.min(0.6, K * Math.max(0, 1 - s));
var sp = F ? s * (1 - fibre * (F[i] - 0.3)) : s;
var m = mottle ? 3 * mottle * (0.45 * (noise(x + 3.7, y + 1.9, 9.7, 3) - 0.5) + 0.35 * (noise(x + 11.3, y + 5.1, 21.3, 4) - 0.5) + 0.2 * (noise(x + 17.9, y + 23.3, 43.1, 5) - 0.5)) : 0;
for (var ch = 0; ch < 3; ch++) {
var sc = sp * (1 - (dark ? [1.7, 1, 0.6] : [0.6, 1, 1.7])[ch] * m);
var want = dark ? g[ch] * sc + (sc - 1) * 170 : g[ch] * sc;
U[i * 4 + ch] = Math.max(0, Math.min(255, want / (1 - a)));
}
U[i * 4 + 3] = 255;
O[i * 4 + 3] = Math.round(a * 255);
}
under.getContext('2d').putImageData(ui, 0, 0);
over.getContext('2d').putImageData(oi, 0, 0);
made[key] = { under: under, over: over };
order.push(key);
if (order.length > 12) delete made[order.shift()];
return made[key];
}
function draw(ctx, id, which, w, h, ground, amp) {
if (!P[id] || !ctx || !(w > 0) || !(h > 0)) return false;
var L = layers(id, w, h, String(ground || '#0d0f14').toLowerCase(), amp || 1)[which];
if (!L) return false;
ctx.save();
ctx.imageSmoothingEnabled = true;
ctx.imageSmoothingQuality = 'high';
ctx.globalAlpha = 1;
ctx.globalCompositeOperation = 'source-over';
ctx.beginPath(); ctx.rect(0, 0, w, h); ctx.clip();
ctx.drawImage(L, 0, 0, L.width * CELL, L.height * CELL);
ctx.restore();
return true;
}
function layer(cv, over, same) {
var key = over ? '__grainOver' : '__grainUnder', el = cv[key];
if (el && el.parentNode === cv.parentNode) return el;
el = document.createElement('canvas');
el.setAttribute('aria-hidden', 'true');
el.className = (same ? cv.className + ' ' : '') + 'grain-layer' + (over ? ' grain-over' : '');
el.style.pointerEvents = 'none';
if (!same) {
el.style.position = 'absolute';
el.style.zIndex = over ? '1' : '0';
var r = getComputedStyle(cv).borderTopLeftRadius;
el.style.borderRadius = r && r !== '0px' ? getComputedStyle(cv).borderRadius : 'var(--r-frame, 14px)';
}
var at = over ? cv.nextSibling : cv, ph = cv.parentNode.querySelector('.photo-bg-img');
if (!over && ph && ph.parentNode === cv.parentNode) at = ph;
cv.parentNode.insertBefore(el, at);
return (cv[key] = el);
}
function lay(cv, id, w, h, ground, opts) {
if (!cv || !cv.parentNode) return;
var on = !!P[id] && w > 0 && h > 0, same = !!(opts && opts.same);
var dpr = Math.max(1, Math.min(3, global.devicePixelRatio || 1));
var b = same ? 0 : parseFloat(getComputedStyle(cv).borderTopWidth) || 0;
[opts && opts.under === false ? null : 'under', 'over'].forEach(function (which) {
if (!which) return;
var el = cv[which === 'over' ? '__grainOver' : '__grainUnder'];
if (!on) { if (el) el.style.display = 'none'; return; }
el = layer(cv, which === 'over', same);
var W, H;
if (same) { W = cv.width; H = cv.height; }
else {
var cw = Math.max(0, cv.offsetWidth - 2 * b), ch = Math.max(0, cv.offsetHeight - 2 * b);
el.style.left = (cv.offsetLeft + b) + 'px';
el.style.top = (cv.offsetTop + b) + 'px';
el.style.width = cw + 'px';
el.style.height = ch + 'px';
W = Math.round(cw * dpr); H = Math.round(ch * dpr);
}
el.style.display = '';
if (which === 'over' && !same && !(opts && opts.under === false)) {
var c = rgbOf(ground), hair = 'calc(1px * var(--hair, 1))';
el.style.outline = hair + ' solid ' + ((0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]) / 255 > 0.6
? 'rgba(0, 0, 0, 0.22)' : 'rgba(var(--wash-rgb, 255, 255, 255), 0.18)');
el.style.outlineOffset = 'calc(-1px * var(--hair, 1))';
}
W = Math.max(1, W); H = Math.max(1, H);
if (el.width !== W || el.height !== H) { el.width = W; el.height = H; }
var x = el.getContext('2d');
x.setTransform(1, 0, 0, 1, 0, 0);
x.clearRect(0, 0, W, H);
x.setTransform(W / w, 0, 0, H / h, 0, 0);
draw(x, id, which, w, h, ground);
});
}
function colourOf(c) {
var m, s = String(c || '').trim();
if ((m = /^#([0-9a-f]{6})([0-9a-f]{2})?$/i.exec(s))) {
var n = parseInt(m[1], 16);
return [n >> 16 & 255, n >> 8 & 255, n & 255, m[2] ? parseInt(m[2], 16) / 255 : 1];
}
if ((m = /^rgba?\(\s*([\d.]+)\s*,\s*([\d.]+)\s*,\s*([\d.]+)\s*(?:,\s*([\d.]+)\s*)?\)$/i.exec(s))) {
return [+m[1], +m[2], +m[3], m[4] == null ? 1 : Math.max(0, Math.min(1, +m[4]))];
}
return null;
}
var masks = {};
function maskOf(id, w, h) {
var key = [id, Math.round(w), Math.round(h)].join(' ');
if (masks[key]) return masks[key];
var hm = height(id, w, h), G = hm.G, tooth = P[id][5] * 2.2;
var cv = document.createElement('canvas');
cv.width = hm.GW; cv.height = hm.GH;
var x = cv.getContext('2d'), im = x.createImageData(hm.GW, hm.GH), d = im.data;
for (var i = 0; i < G.length; i++) {
d[i * 4] = d[i * 4 + 1] = d[i * 4 + 2] = 255;
d[i * 4 + 3] = Math.round(255 * Math.max(0.1, Math.min(1, 1 - tooth * (G[i] - 0.35))));
}
x.putImageData(im, 0, 0);
var ks = Object.keys(masks);
if (ks.length > 6) delete masks[ks[0]];
return (masks[key] = cv);
}
function tooth(ctx, id, w, h) {
var p = P[id];
if (!p || !(p[5] > 0) || !ctx || !(w > 0) || !(h > 0)) return false;
var m = maskOf(id, w, h);
ctx.save();
ctx.globalCompositeOperation = 'destination-in';
ctx.globalAlpha = 1;
ctx.imageSmoothingEnabled = true;
ctx.imageSmoothingQuality = 'high';
ctx.drawImage(m, 0, 0, m.width * CELL, m.height * CELL);
ctx.restore();
return true;
}
var scr = null;
function toothLayer(c2, dpr, id, w, h, src, clip) {
if (src) {
if (!scr) scr = document.createElement('canvas');
if (scr.width !== src.width || scr.height !== src.height) { scr.width = src.width; scr.height = src.height; }
c2 = scr.getContext('2d');
}
c2.save();
c2.setTransform(dpr, 0, 0, dpr, 0, 0);
if (clip) { c2.beginPath(); c2.rect(clip[0], clip[1], clip[2], clip[3]); c2.clip(); }
if (src) {
c2.save(); c2.setTransform(1, 0, 0, 1, 0, 0);
c2.globalCompositeOperation = 'copy'; c2.drawImage(src, 0, 0);
c2.restore();
}
tooth(c2, id, w, h);
c2.restore();
return c2.canvas;
}
var run = null;
function pencilRun(ctx, id, w, h, seg) {
var p = P[id], c = seg && seg[0] && colourOf(seg[0].color), i;
if (!p || !(p[5] > 0) || !ctx || !c || !(w > 0) || !(h > 0) || !ctx.getTransform) return false;
for (i = 1; i < seg.length; i++) if (seg[i].color !== seg[0].color) return false;
var T = ctx.getTransform(), k = Math.max(Math.abs(T.a), 1e-6), j = Math.max(Math.abs(T.d), 1e-6);
var x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity, q;
for (i = 0; i < seg.length; i++) {
q = seg[i]; var r = (q.size || 0) / 2 + 2;
if (q.x - r < x0) x0 = q.x - r; if (q.y - r < y0) y0 = q.y - r;
if (q.x + r > x1) x1 = q.x + r; if (q.y + r > y1) y1 = q.y + r;
}
var X = Math.floor(T.a * x0 + T.e), Y = Math.floor(T.d * y0 + T.f);
var W = Math.ceil(T.a * x1 + T.e) - X, H = Math.ceil(T.d * y1 + T.f) - Y;
if (!(W > 0) || !(H > 0)) return true;
if (!run) run = document.createElement('canvas');
if (run.width < W || run.height < H) { run.width = Math.max(run.width, W); run.height = Math.max(run.height, H); }
var x = run.getContext('2d'), solid = 'rgb(' + c[0] + ',' + c[1] + ',' + c[2] + ')';
x.setTransform(1, 0, 0, 1, 0, 0);
x.globalCompositeOperation = 'source-over';
x.clearRect(0, 0, W, H);
x.setTransform(T.a, 0, 0, T.d, T.e - X, T.f - Y);
x.fillStyle = x.strokeStyle = solid;
x.lineCap = 'round'; x.lineJoin = 'round';
x.beginPath(); x.arc(seg[0].x, seg[0].y, seg[0].size / 2, 0, Math.PI * 2); x.fill();
for (i = 1; i < seg.length; i++) {
x.lineWidth = seg[i].size;
x.beginPath(); x.moveTo(seg[i - 1].x, seg[i - 1].y); x.lineTo(seg[i].x, seg[i].y); x.stroke();
}
x.save(); x.beginPath(); x.rect(x0, y0, x1 - x0, y1 - y0); x.clip();
tooth(x, id, w, h);
x.restore();
ctx.save();
ctx.setTransform(1, 0, 0, 1, 0, 0);
ctx.globalCompositeOperation = 'source-over';
ctx.globalAlpha = c[3];
ctx.drawImage(run, 0, 0, W, H, X, Y, W, H);
ctx.restore();
return true;
}
var teeth = {}, toothOrder = [];
function toothOf(id, w, h, c) {
var key = [id, Math.round(w), Math.round(h), c[0], c[1], c[2]].join(' ');
if (teeth[key]) return teeth[key];
var m = maskOf(id, w, h), cv = document.createElement('canvas');
cv.width = m.width; cv.height = m.height;
var x = cv.getContext('2d');
x.fillStyle = 'rgb(' + c[0] + ',' + c[1] + ',' + c[2] + ')';
x.fillRect(0, 0, cv.width, cv.height);
x.globalCompositeOperation = 'destination-in';
x.drawImage(m, 0, 0);
toothOrder.push(key);
if (toothOrder.length > 8) delete teeth[toothOrder.shift()];
return (teeth[key] = { cv: cv, pats: typeof WeakMap === 'function' ? new WeakMap() : null });
}
function pen(ctx, id, w, h, kind, color, size, x1, y1, x2, y2) {
var p = P[id], c;
if (!p || !ctx || !(w > 0) || !(h > 0) || !(size > 0) || !(c = colourOf(color))) return false;
var dot = x2 == null || (x2 === x1 && y2 === y1), ex = dot ? x1 : x2, ey = dot ? y1 : y2;
if (kind === 'ink') {
var f = p[6] * (1.2 + size * 0.35);
if (f < 0.4) return false;
var rgb = 'rgba(' + c[0] + ',' + c[1] + ',' + c[2] + ',', qx = Math.round(ex * 8), qy = Math.round(ey * 8), qw = Math.round(size * 8) * 16;
ctx.save();
ctx.globalCompositeOperation = 'source-over';
ctx.globalAlpha = 1;
ctx.fillStyle = rgb + (0.07 * c[3]) + ')';
ctx.beginPath(); ctx.arc(ex, ey, size / 2 + f * 0.55, 0, Math.PI * 2); ctx.fill();
ctx.lineWidth = 0.7; ctx.lineCap = 'round';
ctx.strokeStyle = rgb + (0.4 * c[3]) + ')';
ctx.beginPath();
for (var k = 0, n = f > 3 ? 4 : 2; k < n; k++) {
var an = hash(qx, qy, qw + k * 2) * Math.PI * 2, r0 = size * 0.4, len = f * (0.45 + hash(qx, qy, qw + k * 2 + 1) * 0.9);
var dx = Math.cos(an), dy = Math.sin(an);
ctx.moveTo(ex + dx * r0, ey + dy * r0); ctx.lineTo(ex + dx * (r0 + len), ey + dy * (r0 + len));
}
ctx.stroke();
ctx.restore();
return false;
}
if (kind !== 'pencil' || !(p[5] > 0) || typeof DOMMatrix !== 'function') return false;
var t = toothOf(id, w, h, c), pat = t.pats && t.pats.get(ctx);
if (!pat) {
pat = ctx.createPattern(t.cv, 'no-repeat');
if (!pat || !pat.setTransform) return false;
pat.setTransform(new DOMMatrix([CELL, 0, 0, CELL, 0, 0]));
if (t.pats) t.pats.set(ctx, pat);
}
ctx.save();
ctx.globalCompositeOperation = 'source-over';
ctx.globalAlpha = c[3];
ctx.imageSmoothingEnabled = true;
ctx.fillStyle = ctx.strokeStyle = pat;
ctx.beginPath();
if (dot) { ctx.arc(x1, y1, size / 2, 0, Math.PI * 2); ctx.fill(); }
else { ctx.lineWidth = size; ctx.lineCap = 'butt'; ctx.moveTo(x1, y1); ctx.lineTo(x2, y2); ctx.stroke(); }
ctx.restore();
return true;
}
function pens(id) { var p = P[id]; return p ? { tooth: p[5], thirst: p[6] } : null; }
global.SkriblGrain = { draw: draw, lay: lay, pen: pen, pencilRun: pencilRun, tooth: tooth, toothLayer: toothLayer, pens: pens, IDS: Object.keys(P) };
})(window);

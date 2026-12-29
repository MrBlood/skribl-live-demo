
(function (global) {
'use strict';
function geom() {
var SC = global.SkriblShareCard;
return SC || { CARD_W: 1200, CARD_H: 630, FOOTER: 84,
PLATE_R: 18, PLATE_LW: 2,
drawingRect: function (w, h) {
var aw = 1092, ah = 492;
var k = Math.min(aw / w, ah / h);
var dw = Math.round(w * k), dh = Math.round(h * k);
return { x: Math.round((1200 - dw) / 2),
y: Math.round((630 - 84 - dh) / 2), w: dw, h: dh };
} };
}
function roundRect(c, x, y, w, h, r) {
c.beginPath();
c.moveTo(x + r, y);
c.arcTo(x + w, y, x + w, y + h, r);
c.arcTo(x + w, y + h, x, y + h, r);
c.arcTo(x, y + h, x, y, r);
c.arcTo(x, y, x + w, y, r);
c.closePath();
}
var HOST_INK = '#8f74ff', HAND_PX = 1.8, HAND_MID = 13.2;
function hostMark() {
try {
if (typeof document === 'undefined') return null;
var kept = document.getElementById('ownMark');
var svg = document.querySelector('.brand-own > svg') || (kept && kept.content.querySelector('svg'));
var vb = svg && svg.viewBox && svg.viewBox.baseVal;
if (!vb || !(vb.width > 0) || !(vb.height > 0)) return null;
var all = svg.getElementsByTagName('*'), paths = [];
for (var i = 0; i < all.length; i++) {
var tag = all[i].localName;
if (tag === 'path') paths.push(all[i]);
else if (tag !== 'g' && tag !== 'title' && tag !== 'desc') return null;
}
var out = [];
for (var j = 0; j < paths.length; j++) {
var p = paths[j], d = p.getAttribute('d');
if (!d) continue;
var chain = [];
for (var n = p; n && n !== svg; n = n.parentNode) {
var list = n.transform && n.transform.baseVal;
var t = list && list.numberOfItems ? list.consolidate() : null;
if (t) chain.unshift(t.matrix);
}
out.push({ d: d, chain: chain, stroke: paint(p, svg, 'stroke'), fill: paint(p, svg, 'fill'),
width: parseFloat(given(p, svg, 'stroke-width')) || 1,
cap: given(p, svg, 'stroke-linecap') || 'butt',
join: given(p, svg, 'stroke-linejoin') || 'miter' });
}
return out.length ? { vb: vb, paths: out } : null;
} catch (e) {
return null;
}
}
function given(el, svg, name) {
for (var n = el; n; n = n === svg ? null : n.parentNode) {
var v = n.getAttribute && n.getAttribute(name);
if (v) return v.trim();
}
return null;
}
function paint(el, svg, name) {
var v = given(el, svg, name);
if (v === 'none' || (v == null && name === 'stroke')) return null;
if (v == null || v === 'currentColor' || /^(url|var)\(/i.test(v)) return HOST_INK;
return v;
}
function drawHostMark(c, mk, cardW, mid) {
var vb = mk.vb;
c.save();
c.translate(cardW / 2 - (vb.x + vb.width / 2) * HAND_PX, mid - (vb.y + HAND_MID) * HAND_PX);
c.scale(HAND_PX, HAND_PX);
for (var i = 0; i < mk.paths.length; i++) {
var p = mk.paths[i], path = new Path2D(p.d);
c.save();
for (var j = 0; j < p.chain.length; j++) {
var m = p.chain[j];
c.transform(m.a, m.b, m.c, m.d, m.e, m.f);
}
if (p.fill) { c.fillStyle = HOST_INK; c.fillStyle = p.fill; c.fill(path); }
if (p.stroke) {
c.lineWidth = p.width; c.lineCap = p.cap; c.lineJoin = p.join;
c.strokeStyle = HOST_INK; c.strokeStyle = p.stroke;
c.stroke(path);
}
c.restore();
}
c.restore();
}
function build(flat, pair) {
try {
if (typeof document === 'undefined') return null;
var G = geom();
var CARD_W = G.CARD_W, CARD_H = G.CARD_H, FOOTER = G.FOOTER;
var PLATE_R = G.PLATE_R, PLATE_LW = G.PLATE_LW;
var card = document.createElement('canvas');
card.width = CARD_W; card.height = CARD_H;
var c = card.getContext('2d');
c.fillStyle = '#0b0d12';
c.fillRect(0, 0, CARD_W, CARD_H);
var wash = c.createRadialGradient(CARD_W * 0.5, CARD_H * 0.28, 40,
CARD_W * 0.5, CARD_H * 0.28, CARD_W * 0.7);
wash.addColorStop(0, 'rgba(124,92,255,0.16)');
wash.addColorStop(1, 'rgba(124,92,255,0)');
c.fillStyle = wash;
c.fillRect(0, 0, CARD_W, CARD_H);
if (flat && flat.width && flat.height) {
var r = G.drawingRect(flat.width, flat.height);
c.save();
roundRect(c, r.x, r.y, r.w, r.h, PLATE_R);
c.clip();
c.drawImage(flat, r.x, r.y, r.w, r.h);
c.restore();
c.lineWidth = PLATE_LW;
c.strokeStyle = 'rgba(124,92,255,0.45)';
roundRect(c, r.x, r.y, r.w, r.h, PLATE_R);
c.stroke();
}
var host = hostMark();
if (host) {
drawHostMark(c, host, CARD_W, CARD_H - FOOTER / 2);
} else {
var cy = CARD_H - FOOTER / 2 + 6;
var label = 'Skribl Pad';
c.font = '700 30px system-ui, -apple-system, "Segoe UI", Roboto, sans-serif';
c.textBaseline = 'middle';
var tw = c.measureText(label).width;
var starR = 13, gap = 14;
var x = (CARD_W - (starR * 2 + gap + tw)) / 2;
c.save();
c.translate(x + starR, cy);
c.beginPath();
for (var i = 0; i < 12; i++) {
var ang = (Math.PI / 6) * i - Math.PI / 2;
var rr = (i % 2 === 0) ? starR : starR * 0.42;
var px = Math.cos(ang) * rr, py = Math.sin(ang) * rr;
if (i === 0) c.moveTo(px, py); else c.lineTo(px, py);
}
c.closePath();
var sg = c.createLinearGradient(-starR, -starR, starR, starR);
sg.addColorStop(0, '#7c5cff');
sg.addColorStop(1, '#5b8cff');
c.fillStyle = sg;
c.fill();
c.restore();
c.fillStyle = 'rgba(246,247,249,0.94)';
c.textAlign = 'left';
c.fillText(label, x + starR * 2 + gap, cy);
}
var full = smaller(card);
if (!pair) return full;
var small = null;
try {
var s = document.createElement('canvas');
s.width = SMALL_W; s.height = SMALL_H;
var sc = s.getContext('2d');
sc.imageSmoothingEnabled = true;
sc.imageSmoothingQuality = 'high';
sc.drawImage(card, 0, 0, SMALL_W, SMALL_H);
small = smaller(s);
} catch (e2) {
small = null;
}
return { full: full, small: small };
} catch (e) {
return null;
}
}
var SMALL_W = 600, SMALL_H = 315;
function smaller(canvas) {
var png = canvas.toDataURL('image/png');
var jpeg = canvas.toDataURL('image/jpeg', 0.92);
return (jpeg && jpeg.length < png.length) ? jpeg : png;
}
function buildPair(flat) {
return build(flat, true);
}
var TILE_W = 160, TILE_H = 120;
function tile(flat) {
try {
if (typeof document === 'undefined' || !flat || !flat.width || !flat.height) return null;
var w = flat.width, h = flat.height;
var px = flat.getContext('2d').getImageData(0, 0, w, h).data;
var grid = Math.max(1, Math.round(Math.min(w, h) / 60)), counts = {}, best = null, most = 0;
for (var gy = 0; gy < h; gy += grid) {
for (var gx = 0; gx < w; gx += grid) {
var gi = (gy * w + gx) * 4;
var key = (px[gi] >> 3) + ',' + (px[gi + 1] >> 3) + ',' + (px[gi + 2] >> 3);
var e = counts[key] || (counts[key] = [0, 0, 0, 0]);
e[0]++; e[1] += px[gi]; e[2] += px[gi + 1]; e[3] += px[gi + 2];
if (e[0] > most) { most = e[0]; best = e; }
}
}
var pr = Math.round(best[1] / best[0]), pg = Math.round(best[2] / best[0]), pb = Math.round(best[3] / best[0]);
var step = Math.max(1, Math.round(Math.min(w, h) / 400));
var x0 = w, y0 = h, x1 = -1, y1 = -1;
for (var y = 0; y < h; y += step) {
for (var x = 0; x < w; x += step) {
var i = (y * w + x) * 4;
if (Math.abs(px[i] - pr) + Math.abs(px[i + 1] - pg) + Math.abs(px[i + 2] - pb) > 36) {
if (x < x0) x0 = x;
if (x > x1) x1 = x;
if (y < y0) y0 = y;
if (y > y1) y1 = y;
}
}
}
if (x1 < 0) return null;
var bw = x1 - x0 + step, bh = y1 - y0 + step;
var room = Math.max(bw, bh) / 6;
x0 -= room; y0 -= room; bw += 2 * room; bh += 2 * room;
if (bw / bh > TILE_W / TILE_H) { var nh = bw * TILE_H / TILE_W; y0 -= (nh - bh) / 2; bh = nh; }
else { var nw = bh * TILE_W / TILE_H; x0 -= (nw - bw) / 2; bw = nw; }
var k = Math.min(1, w / bw, h / bh);
if (k < 1) { x0 += bw * (1 - k) / 2; y0 += bh * (1 - k) / 2; bw *= k; bh *= k; }
x0 = Math.min(Math.max(0, x0), w - bw);
y0 = Math.min(Math.max(0, y0), h - bh);
var t = document.createElement('canvas');
t.width = TILE_W; t.height = TILE_H;
var c = t.getContext('2d');
c.imageSmoothingEnabled = true;
c.imageSmoothingQuality = 'high';
c.fillStyle = 'rgb(' + pr + ',' + pg + ',' + pb + ')';
c.fillRect(0, 0, TILE_W, TILE_H);
c.drawImage(flat, x0, y0, bw, bh, 0, 0, TILE_W, TILE_H);
return smaller(t);
} catch (e) {
return null;
}
}
var SHARP_MAX = 1600, SHARP_BYTES = 900000, SHARP_Q = 0.86;
function sharp(flat) {
try {
if (typeof document === 'undefined' || !flat || !flat.width || !flat.height) return null;
var long = Math.max(flat.width, flat.height), side = Math.min(SHARP_MAX, long);
for (var tries = 0; tries < 2; tries++, side = Math.round(side * 0.75)) {
var k = side / long, c = flat;
if (k < 1) {
c = document.createElement('canvas');
c.width = Math.max(1, Math.round(flat.width * k));
c.height = Math.max(1, Math.round(flat.height * k));
var g = c.getContext('2d');
g.imageSmoothingEnabled = true;
g.imageSmoothingQuality = 'high';
g.drawImage(flat, 0, 0, c.width, c.height);
}
var url = c.toDataURL('image/webp', SHARP_Q);
if (url.indexOf('data:image/webp') !== 0) url = c.toDataURL('image/jpeg', SHARP_Q);
if (url.indexOf('data:image/') === 0 && url.length * 0.75 <= SHARP_BYTES) return url;
}
return null;
} catch (e) {
return null;
}
}
var api = { build: build, buildPair: buildPair, tile: tile, sharp: sharp, SMALL_W: SMALL_W, SMALL_H: SMALL_H,
TILE_W: TILE_W, TILE_H: TILE_H, SHARP_MAX: SHARP_MAX };
if (typeof window !== 'undefined') window.SkriblPostedCard = api;
if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof window !== 'undefined' ? window : this);

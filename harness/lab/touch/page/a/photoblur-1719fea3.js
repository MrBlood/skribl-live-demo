
(function () {
'use strict';
var kept = typeof WeakMap === 'function' ? new WeakMap() : null, spare = null;
function paint(ctx, img, r, blur, u, w, h) {
var t = ctx.getTransform ? ctx.getTransform() : null;
var s = (t && Math.sqrt(t.a * t.a + t.b * t.b)) || 1;
var px = (Number(blur) > 0 ? Number(blur) : 0) * (u > 0 ? u : 1) * s;
if (!(px > 0) || typeof document === 'undefined') {
ctx.drawImage(img, r.x, r.y, r.w, r.h);
return;
}
if (img.complete === false || img.naturalWidth === 0) return;
var bw = Math.max(1, Math.round(w * s)), bh = Math.max(1, Math.round(h * s));
var key = [r.x, r.y, r.w, r.h, px, bw, bh].join('|'), src = img.src;
var list = kept ? kept.get(img) || [] : [], got = null;
for (var i = 0; i < list.length; i++) if (list[i].key === key && list[i].src === src) got = list[i];
if (!got) {
got = { key: key, src: src, cv: document.createElement('canvas') };
soften(got.cv, img, r, px, s, bw, bh);
list.unshift(got);
if (list.length > 4) list.length = 4;
if (kept) kept.set(img, list);
}
ctx.drawImage(got.cv, 0, 0, w, h);
}
function soften(cv, img, r, px, s, bw, bh) {
var m = Math.ceil(px * 3);
var L = spare || (spare = document.createElement('canvas'));
L.width = bw + 2 * m; L.height = bh + 2 * m;
var g = L.getContext('2d');
g.imageSmoothingQuality = 'high';
var iw = img.naturalWidth || img.width, ih = img.naturalHeight || img.height;
var x0 = m + r.x * s, y0 = m + r.y * s, x1 = m + (r.x + r.w) * s, y1 = m + (r.y + r.h) * s;
var l0 = r.x * s <= 0.5 ? 0 : x0, t0 = r.y * s <= 0.5 ? 0 : y0;
var r1 = (r.x + r.w) * s >= bw - 0.5 ? L.width : x1, b1 = (r.y + r.h) * s >= bh - 0.5 ? L.height : y1;
g.drawImage(img, x0, y0, x1 - x0, y1 - y0);
if (l0 < x0) g.drawImage(img, 0, 0, 1, ih, l0, y0, x0 - l0, y1 - y0);
if (r1 > x1) g.drawImage(img, iw - 1, 0, 1, ih, x1, y0, r1 - x1, y1 - y0);
if (t0 < y0) g.drawImage(img, 0, 0, iw, 1, x0, t0, x1 - x0, y0 - t0);
if (b1 > y1) g.drawImage(img, 0, ih - 1, iw, 1, x0, y1, x1 - x0, b1 - y1);
if (l0 < x0 && t0 < y0) g.drawImage(img, 0, 0, 1, 1, l0, t0, x0 - l0, y0 - t0);
if (r1 > x1 && t0 < y0) g.drawImage(img, iw - 1, 0, 1, 1, x1, t0, r1 - x1, y0 - t0);
if (l0 < x0 && b1 > y1) g.drawImage(img, 0, ih - 1, 1, 1, l0, y1, x0 - l0, b1 - y1);
if (r1 > x1 && b1 > y1) g.drawImage(img, iw - 1, ih - 1, 1, 1, x1, y1, r1 - x1, b1 - y1);
cv.width = bw; cv.height = bh;
var o = cv.getContext('2d');
if ('filter' in o) {
o.filter = 'blur(' + px + 'px)';
o.drawImage(L, -m, -m);
} else byHand(o, L, m, px);
L.width = L.height = 1;
}
function byHand(o, L, m, px) {
var f = Math.max(1, Math.min(px / 2, Math.max(L.width, L.height) / 480));
var w = Math.ceil(L.width / f), h = Math.ceil(L.height / f), t = document.createElement('canvas');
t.width = w; t.height = h;
var g = t.getContext('2d', { willReadFrequently: true }), d, a, b, i, c;
g.imageSmoothingQuality = o.imageSmoothingQuality = 'high';
g.drawImage(L, 0, 0, w, h);
d = g.getImageData(0, 0, w, h);
a = new Float32Array(d.data); b = new Float32Array(a.length);
var q = (px * px / f / f - (f > 1 ? 0.25 : 0)) / 3;
var k = Math.floor((Math.sqrt(12 * q + 1) - 1) / 2);
var e = (2 * k + 1) * (k * (k + 1) - 3 * q) / (6 * (q - (k + 1) * (k + 1)));
function pass(from, to, len, many, step, next) {
for (var j = 0; j < many; j++) for (c = 0; c < 4; c++) {
var at = j * next + c, end = (len - 1) * step, s = 0, x, p;
for (x = -k; x <= k; x++) s += from[at + Math.max(0, Math.min(end, x * step))];
for (x = p = 0; x < len; x++, p += step) {
var hi = from[at + Math.min(end, p + (k + 1) * step)];
to[at + p] = (s + e * (from[at + Math.max(0, p - (k + 1) * step)] + hi)) / (2 * (k + e) + 1);
s += hi - from[at + Math.max(0, p - k * step)];
}
}
}
for (i = 0; i < a.length; i++) if (i % 4 < 3) a[i] *= a[i | 3] / 255;
for (i = 0; i < 3; i++) { pass(a, b, w, h, 4, w * 4); pass(b, a, h, w, w * 4, 4); }
for (i = 0; i < a.length; i++) d.data[i] = i % 4 < 3 && a[i | 3] ? a[i] * 255 / a[i | 3] : a[i];
g.putImageData(d, 0, 0);
o.drawImage(t, -m, -m, L.width, L.height);
}
function screen(img, own, blur) {
var cv = img._soft;
if (!cv) {
cv = img._soft = document.createElement('canvas');
cv.setAttribute('aria-hidden', 'true');
cv.style.cssText = 'position:absolute;inset:0;width:100%;height:100%;pointer-events:none;z-index:0;border-radius:var(--r-frame);display:none';
img.parentNode.insertBefore(cv, img.nextSibling);
var soon = function () {
if (cv._q) return;
cv._q = 1;
requestAnimationFrame(function () { cv._q = 0; drawSoft(img, cv); });
};
if (window.ResizeObserver) new ResizeObserver(soon).observe(img);
if (window.MutationObserver) new MutationObserver(soon).observe(img, { attributes: true, attributeFilter: ['style', 'src'] });
img.addEventListener('load', soon);
}
cv._own = own;
cv._blur = Number(blur) > 0 ? Number(blur) : 0;
drawSoft(img, cv);
}
function drawSoft(img, cv) {
var st = img.style, blur = cv._blur || 0;
var on = blur > 0 && !!st.filter && st.display !== 'none' && !!img.src && img.complete && img.naturalWidth > 0;
if (st.visibility !== (on ? 'hidden' : '')) st.visibility = on ? 'hidden' : '';
cv.style.display = on ? '' : 'none';
if (!on) return;
var W = img.clientWidth, H = img.clientHeight, d = window.devicePixelRatio || 1;
if (!(W > 0 && H > 0)) return;
var own = (cv._own && cv._own()) || W;
var pos = (st.objectPosition || '50% 50%').split(' '), z = /scale\(([\d.]+)/.exec(st.transform || '');
var r = window.SkriblPhotoFit.rect(img.naturalWidth, img.naturalHeight, W, H, {
fit: st.objectFit === 'contain' ? 'contain' : st.objectFit === 'fill' ? 'stretch' : 'cover',
offX: parseFloat(pos[0]) / 100, offY: parseFloat(pos[1] || pos[0]) / 100, zoom: z ? parseFloat(z[1]) : 1 });
var bw = Math.round(W * d), bh = Math.round(H * d);
if (cv.width !== bw || cv.height !== bh) { cv.width = bw; cv.height = bh; }
var c = cv.getContext('2d');
c.setTransform(d, 0, 0, d, 0, 0);
c.clearRect(0, 0, W, H);
paint(c, img, r, blur, W / own, W, H);
cv.style.opacity = st.opacity;
}
window.SkriblPhotoBlur = { paint: paint, screen: screen };
}());

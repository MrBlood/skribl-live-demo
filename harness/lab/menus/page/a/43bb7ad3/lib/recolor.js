
(function () {
'use strict';
var RUN = 380;
var SLOP = 8;
var SLACK = 10;
var STEP = 4;
var HOLD = 330;
var ZOOM = 3;
var LENS_R = 53, RING_W = 5.5;
var TIP = 22, GAP = 14;
var MARGIN = 6;
var GLOW = 'rgba(124, 92, 255, 0.34)';
function tint(old, hex) { return window.SkriblRecolorPlay.tint(old, hex); }
var PAINT_AT = 0.7, nearest = {};
function oklab(h) {
var n = parseInt(h.slice(1), 16), c = [n >> 16 & 255, n >> 8 & 255, n & 255].map(function (v) {
v /= 255; return v <= 0.04045 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4);
});
var l = Math.cbrt(0.4122214708 * c[0] + 0.5363325363 * c[1] + 0.0514459929 * c[2]),
m = Math.cbrt(0.2119034982 * c[0] + 0.6806995451 * c[1] + 0.1073969566 * c[2]),
s = Math.cbrt(0.0883024619 * c[0] + 0.2817188376 * c[1] + 0.6299787005 * c[2]);
return [0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s,
1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s];
}
function paintFor(color) {
var W = window.SkriblWatercolor, P = window.SkriblRecolorPlay, hex = P && P.hexOf(color);
if (!W || !hex) return null;
if (nearest[hex]) return nearest[hex];
var want = oklab(hex), ids = W.PAINTS.map(function (q) { return q.id; }), best = null, bd = Infinity;
function weigh(list) {
var o = oklab(W.hex(list, PAINT_AT)), d = (o[0] - want[0]) * (o[0] - want[0]) + (o[1] - want[1]) * (o[1] - want[1]) + (o[2] - want[2]) * (o[2] - want[2]);
if (d < bd) { bd = d; best = list; }
}
for (var i = 0; i < ids.length; i++) {
weigh([[ids[i], 1]]);
for (var j = i + 1; j < ids.length; j++) for (var k = 1; k < 10; k++) weigh([[ids[i], (10 - k) / 10], [ids[j], k / 10]]);
}
return (nearest[hex] = best);
}
function painted(q, color) {
var W = window.SkriblWatercolor, p = q && q.pen === 'water' && q.wc ? paintFor(color) : null;
if (!p) return null;
var h = W.hex(p, 0.55), soft = 'rgba(' + parseInt(h.slice(1, 3), 16) + ', ' + parseInt(h.slice(3, 5), 16) + ', ' + parseInt(h.slice(5, 7), 16) + ', 0.55)';
var was = q.wc.p || [];
if (q.color === soft && was.length === p.length && p.every(function (e, i) { return was[i][0] === e[0] && was[i][1] === e[1]; })) return false;
return { q: Object.assign({}, q, { wc: Object.assign({}, q.wc, { p: p.map(function (e) { return e.slice(); }) }), color: soft }), color: soft };
}
function changes(pts, a, b, color) {
var w = painted(pts[a], color);
if (w !== null) return !!w;
for (var i = a; i < b; i++) if (tint(pts[i].color, color) !== pts[i].color) return true;
return false;
}
function index(pts, groups) {
var st = [0], box = [], at = 0;
for (var g = 0; g < groups.length; g++) {
var n = groups[g] | 0, x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity, w = 0;
for (var i = at; i < at + n && i < pts.length; i++) {
var p = pts[i];
if (p.x < x0) x0 = p.x; if (p.x > x1) x1 = p.x;
if (p.y < y0) y0 = p.y; if (p.y > y1) y1 = p.y;
if ((p.size || 0) > w) w = p.size || 0;
}
at += n;
st.push(at);
box.push(n ? [x0 - w / 2, y0 - w / 2, x1 + w / 2, y1 + w / 2] : null);
}
return { pts: pts, st: st, box: box };
}
function hit(ix, x, y, slack) {
var pts = ix.pts, st = ix.st, top = null, near = null, nearD = Infinity;
for (var g = 0; g + 1 < st.length; g++) {
var a = st[g], b = Math.min(st[g + 1], pts.length), bx = ix.box[g];
if (b <= a || !bx || pts[a].erase) continue;
if (x < bx[0] - slack || x > bx[2] + slack || y < bx[1] - slack || y > bx[3] + slack) continue;
var best = Infinity, at = a;
if (b - a === 1) {
best = Math.hypot(pts[a].x - x, pts[a].y - y) - (pts[a].size || 1) / 2;
} else {
for (var i = a; i + 1 < b; i++) {
var p = pts[i], q = pts[i + 1], dx = q.x - p.x, dy = q.y - p.y, L = dx * dx + dy * dy, t = 0;
if (L > 0) { t = ((x - p.x) * dx + (y - p.y) * dy) / L; t = t < 0 ? 0 : t > 1 ? 1 : t; }
var ex = p.x + t * dx - x, ey = p.y + t * dy - y;
var d = Math.sqrt(ex * ex + ey * ey) - Math.max(p.size || 1, q.size || 1) / 2;
if (d < best) { best = d; at = t < 0.5 ? i : i + 1; }
}
}
if (best <= 0) top = { g: g, i: at };
else if (best <= slack && best < nearD) { nearD = best; near = { g: g, i: at }; }
}
return top || near;
}
function level(ix, g) {
var pts = ix.pts, a = ix.st[g], b = ix.st[g + 1];
for (var i = a + 1; i < b; i++) if (Math.abs(pts[i].y - pts[a].y) > 0.01) return false;
return b > a;
}
function joined(ix, g) {
var pts = ix.pts, z = pts[ix.st[g + 1] - 1], f = pts[ix.st[g + 1]];
return !!z && !!f && z.color === f.color && Math.abs((f.t - z.t) - 1) < 0.01 && level(ix, g) && level(ix, g + 1);
}
function lineOf(ix, g) {
var g0 = g, g1 = g, last = ix.st.length - 2;
while (g0 > 0 && joined(ix, g0 - 1)) g0--;
while (g1 < last && joined(ix, g1)) g1++;
return [g0, g1];
}
function runner(opts) {
var cv = null, before = null, runs = [], raf = 0;
var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
function layer() {
var c = opts.canvas;
if (!cv) {
cv = document.createElement('canvas');
cv.className = 'recolor-run';
cv.setAttribute('aria-hidden', 'true');
}
if (cv.parentNode !== c.parentNode) c.parentNode.insertBefore(cv, c.nextSibling);
var b = parseFloat(getComputedStyle(c).borderTopWidth) || 0;
var s = cv.style;
s.left = (c.offsetLeft + b) + 'px';
s.top = (c.offsetTop + b) + 'px';
s.width = Math.max(0, c.offsetWidth - 2 * b) + 'px';
s.height = Math.max(0, c.offsetHeight - 2 * b) + 'px';
if (cv.width !== c.width || cv.height !== c.height) { cv.width = c.width; cv.height = c.height; }
return cv;
}
function hold() {
if (reduce || before) return;
try {
var a = opts.art();
before = document.createElement('canvas');
before.width = a.width; before.height = a.height;
before.getContext('2d').drawImage(a, 0, 0);
} catch (e) { before = null; }
}
function add(pts, at) {
if (reduce || !before || !pts.length) return;
var r = window.SkriblRecolorPlay.line(pts, at);
r.t0 = performance.now();
runs.push(r);
if (!raf) raf = requestAnimationFrame(tick);
}
function tick(now) {
raf = 0;
runs = runs.filter(function (r) { return now - r.t0 < RUN; });
var c = cv && cv.getContext('2d');
if (!runs.length || !before) { stop(); return; }
layer();
c = cv.getContext('2d');
var k = opts.unit();
c.setTransform(1, 0, 0, 1, 0, 0);
c.globalCompositeOperation = 'source-over';
c.clearRect(0, 0, cv.width, cv.height);
c.setTransform(k, 0, 0, k, 0, 0);
runs.forEach(function (r) {
window.SkriblRecolorPlay.unreached(c, [r], Math.min(1, (now - r.t0) / RUN), 1 / k);
});
c.setTransform(1, 0, 0, 1, 0, 0);
c.globalCompositeOperation = 'source-in';
c.drawImage(before, 0, 0, cv.width, cv.height);
c.globalCompositeOperation = 'source-over';
raf = requestAnimationFrame(tick);
}
function stop() {
if (raf) { cancelAnimationFrame(raf); raf = 0; }
runs = [];
before = null;
if (cv) {
cv.getContext('2d').clearRect(0, 0, cv.width, cv.height);
if (cv.parentNode) cv.parentNode.removeChild(cv);
}
}
return { hold: hold, add: add, stop: stop, running: function () { return runs.length > 0; } };
}
var UNDO_SVG = '<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M9 14L4 9l5-5"/><path d="M4 9h10a6 6 0 0 1 0 12h-1"/></svg>';
var REDO_SVG = '<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M15 14l5-5-5-5"/><path d="M20 9H10a6 6 0 0 0 0 12h1"/></svg>';
function nameOf(hex) {
var P = window.SkriblPalette && window.SkriblPalette.PEN;
if (P) for (var i = 0; i < P.length; i++) if (P[i].hex.toLowerCase() === String(hex).toLowerCase()) return P[i].name;
return String(hex).toUpperCase();
}
function create(o) {
var armed = false, session = null, ix = null, bar = null, live = null, back = null, shown = null;
var run = runner({ canvas: o.surface, art: o.art, unit: o.unit });
var touchFirst = !!(window.matchMedia && window.matchMedia('(hover: none)').matches);
var hix = null, hoverAt = null, hoverRaf = 0;
var lightCv = null, lit = null, lens = null;
var lightMask = document.createElement('canvas'), lensMask = document.createElement('canvas');
function perCss() {
var r = o.surface.getBoundingClientRect();
return r.width ? (o.surface.width / (o.unit() || 1)) / r.width : 1;
}
function lightLayer() {
var c = o.surface;
if (!lightCv) {
lightCv = document.createElement('canvas');
lightCv.className = 'recolor-light';
lightCv.setAttribute('aria-hidden', 'true');
}
if (lightCv.parentNode !== c.parentNode) c.parentNode.insertBefore(lightCv, c.nextSibling);
var b = parseFloat(getComputedStyle(c).borderTopWidth) || 0, s = lightCv.style;
s.left = (c.offsetLeft + b) + 'px';
s.top = (c.offsetTop + b) + 'px';
s.width = Math.max(0, c.offsetWidth - 2 * b) + 'px';
s.height = Math.max(0, c.offsetHeight - 2 * b) + 'px';
if (lightCv.width !== c.width || lightCv.height !== c.height) { lightCv.width = c.width; lightCv.height = c.height; }
return lightCv;
}
function strokeLine(x, L, g0, g1, extra, colour, each) {
x.strokeStyle = x.fillStyle = colour;
for (var g = g0; g <= g1; g++) {
var a = L.st[g], z = Math.min(L.st[g + 1], L.pts.length), w = 0, i;
if (z - a === 1) {
var p0 = L.pts[a];
x.beginPath(); x.arc(p0.x, p0.y, ((p0.size || 1) + extra) / 2, 0, 2 * Math.PI); x.fill();
continue;
}
if (each) {
for (i = a; i + 1 < z; i++) {
var p = L.pts[i], q = L.pts[i + 1];
x.beginPath(); x.moveTo(p.x, p.y); x.lineTo(q.x, q.y);
x.lineWidth = Math.max(p.size || 1, q.size || 1) + extra;
x.stroke();
}
continue;
}
x.beginPath();
for (i = a; i < z; i++) {
var r = L.pts[i];
if (i === a) x.moveTo(r.x, r.y); else x.lineTo(r.x, r.y);
if ((r.size || 1) > w) w = r.size || 1;
}
x.lineWidth = w + extra;
x.stroke();
}
}
function lightUp(x, L, line, u, art, t, maskCv) {
x.save();
x.setTransform(t[0], 0, 0, t[0], t[1], t[2]);
x.lineCap = x.lineJoin = 'round';
strokeLine(x, L, line[0], line[1], 14 * u, GLOW);
strokeLine(x, L, line[0], line[1], 5 * u, 'rgba(255, 255, 255, 0.9)');
x.restore();
if (!art) return;
if (maskCv.width !== x.canvas.width || maskCv.height !== x.canvas.height) { maskCv.width = x.canvas.width; maskCv.height = x.canvas.height; }
var m = maskCv.getContext('2d');
m.setTransform(1, 0, 0, 1, 0, 0);
m.globalCompositeOperation = 'source-over';
m.clearRect(0, 0, maskCv.width, maskCv.height);
m.setTransform(t[0], 0, 0, t[0], t[1], t[2]);
m.lineCap = m.lineJoin = 'round';
strokeLine(m, L, line[0], line[1], 0, '#000', true);
m.setTransform(1, 0, 0, 1, 0, 0);
m.globalCompositeOperation = 'source-in';
art(m);
m.globalCompositeOperation = 'source-over';
x.save();
x.setTransform(1, 0, 0, 1, 0, 0);
x.drawImage(maskCv, 0, 0);
x.restore();
}
function light(line, L) {
if (line && lit && line[0] === lit[0] && line[1] === lit[1]) return;
lit = line ? [line[0], line[1]] : null;
if (!line) {
if (lightCv) {
lightCv.getContext('2d').clearRect(0, 0, lightCv.width, lightCv.height);
if (lightCv.parentNode) lightCv.parentNode.removeChild(lightCv);
}
return;
}
var cv = lightLayer(), x = cv.getContext('2d');
x.setTransform(1, 0, 0, 1, 0, 0);
x.clearRect(0, 0, cv.width, cv.height);
lightUp(x, L, line, perCss(), function (m) {
try { var a = o.art(); m.drawImage(a, 0, 0, m.canvas.width, m.canvas.height); } catch (e) {}
}, [o.unit(), 0, 0], lightMask);
}
function shownBox() {
var c = o.surface, r = c.getBoundingClientRect(), b = parseFloat(getComputedStyle(c).borderTopWidth) || 0;
var s = c.offsetWidth ? r.width / c.offsetWidth : 1;
return { left: r.left + b * s, top: r.top + b * s, width: r.width - 2 * b * s, height: r.height - 2 * b * s };
}
function blit(x, img, sx, sy, sw, sh, dx, dy, dw, dh) {
if (!img || !img.width) return;
var kx = dw / sw, ky = dh / sh;
var x0 = Math.max(0, sx), y0 = Math.max(0, sy), x1 = Math.min(img.width, sx + sw), y1 = Math.min(img.height, sy + sh);
if (x1 <= x0 || y1 <= y0) return;
x.drawImage(img, x0, y0, x1 - x0, y1 - y0, dx + (x0 - sx) * kx, dy + (y0 - sy) * ky, (x1 - x0) * kx, (y1 - y0) * ky);
}
function lensAt(fx, fy) {
var reach = LENS_R + RING_W, off = reach + TIP + GAP;
var W = window.innerWidth, H = window.innerHeight;
var cx = Math.max(reach + MARGIN, Math.min(W - reach - MARGIN, fx)), cy = fy - off;
if (cy - reach < MARGIN) {
cy = Math.max(reach + MARGIN, Math.min(H - reach - MARGIN, fy));
cx = fx + off + reach <= W - MARGIN ? fx + off : fx - off;
}
return { x: cx, y: cy };
}
function hideLens() { if (lens) lens.hidden = true; }
function drawLens(p, h, art) {
if (!lens) {
lens = el('div', 'recolor-lens');
lens.setAttribute('aria-hidden', 'true');
lens._cv = el('canvas', '', lens);
document.body.appendChild(lens);
}
var reach = LENS_R + RING_W, D = 2 * reach + 2, c0 = D / 2, at = lensAt(p.cx, p.cy);
var dpr = window.devicePixelRatio || 1, cv = lens._cv, n = Math.round(D * dpr);
lens.hidden = false;
lens.style.left = (at.x - c0) + 'px';
lens.style.top = (at.y - c0) + 'px';
lens.style.width = lens.style.height = D + 'px';
if (cv.width !== n) { cv.width = n; cv.height = n; }
var x = cv.getContext('2d');
x.setTransform(dpr, 0, 0, dpr, 0, 0);
x.clearRect(0, 0, D, D);
x.save();
x.beginPath(); x.arc(c0, c0, LENS_R, 0, 2 * Math.PI); x.clip();
x.fillStyle = 'rgb(128, 128, 128)';
x.fillRect(0, 0, D, D);
var B = shownBox(), bx = o.surface.width / (B.width || 1), by = o.surface.height / (B.height || 1), half = LENS_R / ZOOM;
var sx = (p.cx - B.left - half) * bx, sy = (p.cy - B.top - half) * by, sw = 2 * half * bx, sh = 2 * half * by;
blit(x, art, sx, sy, sw, sh, c0 - LENS_R, c0 - LENS_R, 2 * LENS_R, 2 * LENS_R);
var db = window.SkriblDrawBack, under = db && db.under ? db.under() : null;
if (under && under.width && o.surface.width) {
var ux = under.width / o.surface.width, uy = under.height / o.surface.height;
blit(x, under, sx * ux, sy * uy, sw * ux, sh * uy, c0 - LENS_R, c0 - LENS_R, 2 * LENS_R, 2 * LENS_R);
}
if (lit && ix) {
var k = ZOOM / perCss();
lightUp(x, ix, lit, perCss() / ZOOM, function (m) {
m.setTransform(dpr, 0, 0, dpr, 0, 0);
blit(m, art, sx, sy, sw, sh, c0 - LENS_R, c0 - LENS_R, 2 * LENS_R, 2 * LENS_R);
}, [dpr * k, dpr * (c0 - p.x * k), dpr * (c0 - p.y * k)], lensMask);
}
x.restore();
x.lineWidth = 2.5; x.strokeStyle = 'rgba(255, 255, 255, 0.95)';
x.beginPath(); x.arc(c0, c0, 7, 0, 2 * Math.PI); x.stroke();
x.lineWidth = 1.2; x.strokeStyle = 'rgba(31, 27, 46, 0.9)';
x.beginPath(); x.arc(c0, c0, 7, 0, 2 * Math.PI); x.stroke();
var now = h && ix && ix.pts[h.i] ? ix.pts[h.i].color : 'rgb(150, 150, 150)';
x.lineWidth = RING_W;
x.strokeStyle = now;
x.beginPath(); x.arc(c0, c0, LENS_R + RING_W / 2, Math.PI, 2 * Math.PI); x.stroke();
x.strokeStyle = (o.color && o.color()) || '#7c5cff';
x.beginPath(); x.arc(c0, c0, LENS_R + RING_W / 2, 0, Math.PI); x.stroke();
x.lineWidth = 1; x.strokeStyle = 'rgba(0, 0, 0, 0.22)';
x.beginPath(); x.arc(c0, c0, LENS_R + RING_W + 0.5, 0, 2 * Math.PI); x.stroke();
}
function hover(e) {
if (!armed || session || e.pointerType === 'touch' || e.buttons) return;
hoverAt = where(e);
if (!hoverRaf) hoverRaf = requestAnimationFrame(hoverTick);
}
function hoverTick() {
hoverRaf = 0;
if (!armed || session || !hoverAt) return;
if (!hix) { var L = o.lines(); hix = index(L.pts || [], L.groups || []); }
var h = hit(hix, hoverAt.x, hoverAt.y, SLACK * perCss());
light(h ? lineOf(hix, h.g) : null, hix);
}
function unhover() {
hoverAt = null;
if (hoverRaf) { cancelAnimationFrame(hoverRaf); hoverRaf = 0; }
if (!session) light(null);
}
if (o.surface) {
o.surface.addEventListener('pointermove', hover);
o.surface.addEventListener('pointerleave', unhover);
}
function el(tag, cls, parent) {
var e = document.createElement(tag);
if (cls) e.className = cls;
if (parent) parent.appendChild(e);
return e;
}
function build() {
if (bar) return bar;
bar = el('div', 'recolor-bar');
bar.setAttribute('role', 'toolbar');
bar.setAttribute('aria-label', 'Recolor');
bar.inert = true;
var swatch = el('button', 'recolor-swatch', bar);
swatch.type = 'button';
el('span', 'recolor-dot', swatch);
var say = el('span', 'recolor-say', bar);
say.textContent = touchFirst ? 'Tap a line, or hold to aim' : 'Tap a line to recolor';
var undo = el('button', 'recolor-undo', bar);
undo.type = 'button';
undo.title = 'Undo';
undo.setAttribute('aria-label', 'Undo');
undo.innerHTML = UNDO_SVG;
var redo = el('button', 'recolor-redo', bar);
redo.type = 'button';
redo.title = 'Redo';
redo.setAttribute('aria-label', 'Redo');
redo.innerHTML = REDO_SVG;
var done = el('button', 'recolor-done', bar);
done.type = 'button';
done.textContent = 'Done';
swatch.addEventListener('click', function (e) {
e.stopPropagation();
if (o.colorsOpen && o.colorsOpen()) { if (o.closeColors) o.closeColors(); }
else if (o.openColors) o.openColors();
});
undo.addEventListener('click', function (e) {
e.stopPropagation();
run.stop();
if (o.undoButton && !o.undoButton.disabled) o.undoButton.click();
});
redo.addEventListener('click', function (e) {
e.stopPropagation();
run.stop();
if (o.redoButton && !o.redoButton.disabled) o.redoButton.click();
});
if (window.MutationObserver) {
[o.undoButton, o.redoButton].forEach(function (btn) {
if (btn) new MutationObserver(sync).observe(btn, { attributes: true, attributeFilter: ['disabled'] });
});
}
done.addEventListener('click', function (e) { e.stopPropagation(); disarm(); });
live = el('div', 'vis-hidden', bar);
live.setAttribute('role', 'status');
live.setAttribute('aria-live', 'polite');
(o.dock || document.body).appendChild(bar);
bar._swatch = swatch; bar._dot = swatch.firstChild; bar._undo = undo; bar._redo = redo; bar._done = done;
return bar;
}
function say(text) {
if (!live) return;
live.textContent = '';
setTimeout(function () { if (live) live.textContent = text; }, 60);
}
function sync() {
inkButton((o.color && o.color()) || '#7c5cff');
if (!bar) return;
var hex = (o.color && o.color()) || '#7c5cff';
bar._dot.style.background = hex;
bar._swatch.setAttribute('aria-label', 'Color: ' + nameOf(hex) + '. Change it');
bar._swatch.title = 'Change the color';
bar._undo.disabled = !o.undoButton || !!o.undoButton.disabled;
bar._redo.disabled = !o.redoButton || !!o.redoButton.disabled;
if (armed && shown && shown !== hex && o.colorsOpen && o.colorsOpen() && o.closeColors) o.closeColors();
shown = hex;
}
function setArmed(v) {
v = !!v;
if (v === armed) return;
armed = v;
if (session) end(false);
run.stop();
hix = null;
unhover();
hideLens();
build();
if (o.button) {
o.button.classList.toggle('picking', armed);
o.button.setAttribute('aria-pressed', armed ? 'true' : 'false');
}
if (o.dock) o.dock.classList.toggle('is-recoloring', armed);
document.body.classList.toggle('recoloring', armed);
bar.inert = !armed;
if (o.onChange) o.onChange(armed);
shown = null;
sync();
if (armed) {
var a = document.activeElement;
back = (a && a !== document.body) ? a : null;
window.addEventListener('keydown', keys, true);
setTimeout(function () {
if (armed && bar && !bar.contains(document.activeElement)) {
try { bar._done.focus({ preventScroll: true }); } catch (e) {}
}
}, 0);
say(touchFirst ? 'Recolor is on. Tap a line to give it the pen’s color, or hold still to aim at a thin one. Done goes back to the pen.'
: 'Recolor is on. The line under the pointer lights up; click it to give it the pen’s color. Done goes back to the pen.');
} else {
window.removeEventListener('keydown', keys, true);
var had = bar.contains(document.activeElement);
setTimeout(function () {
if (armed || !(had || document.activeElement === document.body)) return;
var to = [back, o.button, o.focusHome && o.focusHome()].filter(function (e) {
return e && e.isConnected && !e.disabled && (e.offsetWidth || e.offsetHeight);
})[0];
if (to) { try { to.focus({ preventScroll: true }); } catch (e) {} }
}, 0);
back = null;
}
}
function arm() { setArmed(true); }
function disarm() { setArmed(false); }
function keys(e) {
if (!armed || e.key !== 'Escape') return;
if (o.colorsOpen && o.colorsOpen()) return;
e.preventDefault();
disarm();
}
function where(e) {
var p = o.point(e);
return { x: p.x, y: p.y, cx: e.clientX, cy: e.clientY };
}
function same(s, e) { return e.pointerId == null || s.id == null || e.pointerId === s.id; }
function press(e) {
if (!armed) return false;
if (e.pointerType === 'mouse' && e.button > 0) return true;
if (session) {
if (!same(session, e)) end(true);
return true;
}
if (o.colorsOpen && o.colorsOpen()) { if (o.closeColors) o.closeColors(); return true; }
var L = o.lines();
ix = index(L.pts || [], L.groups || []);
var at = where(e);
unhover();
session = { id: e.pointerId, from: at, last: at, moved: false, changed: false, touched: {}, aim: null, art: null, hold: 0 };
if (e.pointerType !== 'mouse') session.hold = setTimeout(aimStart, HOLD);
window.addEventListener('pointermove', move, true);
window.addEventListener('pointerup', up, true);
window.addEventListener('pointercancel', cancel, true);
return true;
}
function aimStart() {
var s = session;
if (!s || s.moved || !armed) return;
s.hold = 0;
try {
var a = o.art();
s.art = document.createElement('canvas');
s.art.width = a.width; s.art.height = a.height;
s.art.getContext('2d').drawImage(a, 0, 0);
} catch (e) { s.art = null; }
s.aim = s.last;
aimAt(s.last);
say('Aiming. Lift to recolor the lit line.');
}
function aimAt(p) {
var s = session;
if (!s || !ix) return;
var h = hit(ix, p.x, p.y, SLACK * perCss());
s.aim = p;
light(h ? lineOf(ix, h.g) : null, ix);
drawLens(p, h, s.art);
}
function aimStop() {
hideLens();
light(null);
}
function move(e) {
var s = session;
if (!s || !same(s, e)) return;
if (s.aim) {
s.last = where(e);
aimAt(s.last);
if (e.cancelable) e.preventDefault();
return;
}
if (!s.moved && Math.hypot(e.clientX - s.from.cx, e.clientY - s.from.cy) < SLOP) return;
if (!s.moved) { clearTimeout(s.hold); s.hold = 0; s.moved = true; tryAt(s.from); }
var to = where(e), n = Math.max(1, Math.ceil(Math.hypot(to.cx - s.last.cx, to.cy - s.last.cy) / STEP));
for (var k = 1; k <= n; k++) {
tryAt({ x: s.last.x + (to.x - s.last.x) * k / n, y: s.last.y + (to.y - s.last.y) * k / n });
}
s.last = to;
if (e.cancelable) e.preventDefault();
}
function up(e) {
var s = session;
if (!s || !same(s, e)) return;
clearTimeout(s.hold);
if (s.aim) {
var p = s.aim;
aimStop();
if (!tryAt(p)) theirs(p);
} else if (!s.moved) {
if (!tryAt(s.from)) theirs(s.from);
}
end(false);
}
function theirs(p) {
var db = window.SkriblDrawBack;
if (db && db.hers) db.hers(p, SLACK * perCss());
}
function cancel(e) { if (session && same(session, e)) end(false); }
function end(pinch) {
var s = session;
session = null;
window.removeEventListener('pointermove', move, true);
window.removeEventListener('pointerup', up, true);
window.removeEventListener('pointercancel', cancel, true);
if (!s) return;
clearTimeout(s.hold);
if (s.aim) aimStop();
if (pinch && s.aim) return;
if (pinch && !s.moved) return;
if (s.changed) {
if (o.end) o.end();
sync();
say('Recolored');
}
}
function tryAt(p) {
var s = session;
if (!s || !ix) return false;
var h = hit(ix, p.x, p.y, SLACK * perCss());
if (!h) return false;
var line = lineOf(ix, h.g);
if (s.touched[line[0]]) return true;
var hex = o.color(), pts = ix.pts, a = ix.st[line[0]], b = ix.st[line[1] + 1];
var change = false;
for (var g = line[0]; g <= line[1] && !change; g++) change = changes(pts, ix.st[g], Math.min(ix.st[g + 1], pts.length), hex);
for (g = line[0]; g <= line[1]; g++) s.touched[g] = true;
if (!change) return true;
if (!s.changed && o.begin) o.begin();
run.hold();
if (!o.apply(line[0], line[1], hex, h.i)) return true;
s.changed = true;
hix = null;
ix.pts = o.lines().pts;
o.repaint();
run.add(ix.pts.slice(a, b), h.i - a);
return true;
}
if (o.button) {
o.button.addEventListener('click', function (e) {
e.stopPropagation();
setArmed(!armed);
});
o.button.setAttribute('aria-pressed', 'false');
}
return {
arm: arm,
disarm: disarm,
isArmed: function () { return armed; },
press: press,
sync: sync,
settle: function () { run.stop(); hix = null; if (!session) light(null); },
aimState: function () {
var r = lens && !lens.hidden ? lens.getBoundingClientRect() : null;
return { aiming: !!(session && session.aim), lit: lit ? lit.slice() : null,
lens: r ? { left: r.left, top: r.top, width: r.width, height: r.height } : null };
},
hold: function () { run.hold(); },
ran: function (lines) {
(lines || []).forEach(function (pts) { run.add(pts, pts.length >> 1); });
}
};
}
var lastInk = null;
function rgbOf(str) {
var m = String(str).match(/rgba?\(\s*(\d+)[,\s]+(\d+)[,\s]+(\d+)(?:[,\s/]+([\d.]+))?/);
return m ? { r: +m[1], g: +m[2], b: +m[3], a: m[4] == null ? 1 : +m[4] } : null;
}
function lum(c) {
var f = function (v) { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); };
return 0.2126 * f(c.r) + 0.7152 * f(c.g) + 0.0722 * f(c.b);
}
function groundOf(el) {
for (var n = el; n && n.nodeType === 1; n = n.parentElement) {
var c = rgbOf(getComputedStyle(n).backgroundColor);
if (c && c.a > 0.5) return c;
}
return { r: 255, g: 255, b: 255 };
}
function inkButton(hex) {
if (/^#[0-9a-f]{6}$/i.test(hex || '')) lastInk = hex.toLowerCase();
if (!lastInk) return;
var ink = { r: parseInt(lastInk.slice(1, 3), 16), g: parseInt(lastInk.slice(3, 5), 16), b: parseInt(lastInk.slice(5, 7), 16) };
var drawings = document.querySelectorAll('.rc-inks');
for (var i = 0; i < drawings.length; i++) {
var el = drawings[i], a = lum(ink), b = lum(groundOf(el));
el.style.setProperty('--recolor-ink', lastInk);
el.classList.toggle('rc-pale', (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05) < 3);
}
}
(function () {
var again = function () { requestAnimationFrame(function () { inkButton(null); }); };
if (typeof MutationObserver !== 'undefined') {
new MutationObserver(again).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
}
try { window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', again); } catch (e) {}
document.addEventListener('skribl:help', again);
})();
window.SkriblRecolor = { RUN: RUN, tint: tint, painted: painted, changes: changes, index: index, hit: hit, lineOf: lineOf, runner: runner, create: create };
}());

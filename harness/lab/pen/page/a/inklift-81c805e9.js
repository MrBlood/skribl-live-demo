
(function (global) {
'use strict';
var doc = global.document;
var BAND = 0.42, MOST = 240, STEPS = 14, VIOLET = [124, 92, 255], PALE = [150, 128, 255];
function mix(a, b, s) { return a + (b - a) * s; }
function clamp(v) { return v < 0 ? 0 : v > 1 ? 1 : v; }
function part(s, a, b) { return clamp((s - a) / (b - a)); }
function smooth(x) { return x * x * (3 - 2 * x); }
var pen = null, seen = {};
function rgba(c) {
if (seen[c]) return seen[c];
if (!pen) { pen = doc.createElement('canvas'); pen.width = pen.height = 1; pen = pen.getContext('2d', { willReadFrequently: true }); }
var m = /^#([0-9a-f]{2})([0-9a-f]{2})([0-9a-f]{2})$/i.exec(c), d;
if (m) d = [parseInt(m[1], 16), parseInt(m[2], 16), parseInt(m[3], 16), 1];
else { pen.clearRect(0, 0, 1, 1); pen.fillStyle = '#000'; pen.fillStyle = c; pen.fillRect(0, 0, 1, 1); d = pen.getImageData(0, 0, 1, 1).data; d = [d[0], d[1], d[2], d[3] / 255]; }
return (seen[c] = d);
}
function night(g) { return g[0] * 2 + g[1] * 5 + g[2] < 880; }
function canvas(w, h, into) {
var e = doc.createElement('canvas');
e.width = Math.max(1, Math.round(w)); e.height = Math.max(1, Math.round(h));
if (into) { e.style.cssText = 'position:absolute;inset:0;width:100%;height:100%;max-width:none;max-height:none;transform:none'; into.appendChild(e); }
return e;
}
function lay(c, p, w, h) { if (p) try { c.drawImage(p.of, p.x, p.y, p.w, p.h, 0, 0, w, h); } catch (e) {   } }
function breath(p, size, ground, px) {
var e = canvas(px, px * size[1] / size[0]), c = e.getContext('2d'), dark = night(rgba(ground));
c.fillStyle = ground; c.fillRect(0, 0, e.width, e.height);
lay(c, p, e.width, e.height);
if (covers(e, ground)) { c.globalCompositeOperation = 'color'; c.fillStyle = 'rgb(' + VIOLET.join() + ')'; c.fillRect(0, 0, e.width, e.height); }
c.globalCompositeOperation = dark ? 'darken' : 'lighten';
c.fillStyle = 'rgb(' + (dark ? PALE : VIOLET).join() + ')'; c.fillRect(0, 0, e.width, e.height);
e.alpha = dark ? 0.24 : 0.13;
return e;
}
function covers(e, ground) {
try {
var g = rgba(ground), t = canvas(24, 18), c = t.getContext('2d', { willReadFrequently: true }), d, i, n = 0;
c.drawImage(e, 0, 0, 24, 18); d = c.getImageData(0, 0, 24, 18).data;
for (i = 0; i < d.length; i += 4) if (Math.abs(d[i] - g[0]) + Math.abs(d[i + 1] - g[1]) + Math.abs(d[i + 2] - g[2]) > 60) n++;
return n > 24 * 18 * 0.55;
} catch (x) { return false; }
}
function length(pts) { for (var i = 1, l = 0; i < pts.length; i++) l += Math.hypot(pts[i].x - pts[i - 1].x, pts[i].y - pts[i - 1].y); return l; }
function measured(list) {
var L = 0, out = [];
out.dots = [];
list.forEach(function (s) {
var q = { of: s, col: s.color, x: [], y: [], w: [], l: [], from: L, t0: s.t0, t1: s.t1 };
s.pts.forEach(function (p, i) { if (i) L += Math.hypot(p.x - s.pts[i - 1].x, p.y - s.pts[i - 1].y); q.x.push(p.x); q.y.push(p.y); q.w.push(p.size); q.l.push(L); });
q.to = L;
if (L - q.from > q.w[0] * 0.8) out.push(q);
else { L = q.from; out.dots.push({ q: q, l: L }); }
});
out.long = L;
return out;
}
function on(q, l) {
var a = q.l, i = 0, j = a.length - 1, m, f;
if (l <= a[0]) return [q.x[0], q.y[0], q.w[0]];
if (l >= a[j]) return [q.x[j], q.y[j], q.w[j]];
while (j - i > 1) { m = (i + j) >> 1; if (a[m] <= l) i = m; else j = m; }
f = (l - a[i]) / ((a[j] - a[i]) || 1);
return [mix(q.x[i], q.x[j], f), mix(q.y[i], q.y[j], f), mix(q.w[i], q.w[j], f)];
}
function showing(list, p, size) {
var W = Math.round(size[0]), H = Math.round(size[1]), k, e, d;
if (!p) return list;
k = Math.min(1.5, Math.max(0.5, p.w / W));
try {
e = canvas(W * k, H * k); var c = e.getContext('2d', { willReadFrequently: true });
lay(c, p, e.width, e.height);
d = c.getImageData(0, 0, e.width, e.height).data;
} catch (x) { return list; }
var out = [];
list.forEach(function (s) {
var col = rgba(s.color), run = [], bad = 0;
if (col[3] < 0.9 || s.grain) { out.push(s); return; }
function close() { if (run.length > 1) out.push({ color: s.color, pts: run, t0: s.t0, t1: s.t1 }); run = []; }
s.pts.forEach(function (q) {
var x = Math.round(q.x * k), y = Math.round(q.y * k), i, far;
if (x < 0 || y < 0 || x >= e.width || y >= e.height) return close();
i = (y * e.width + x) * 4;
far = Math.abs(d[i] - col[0]) + Math.abs(d[i + 1] - col[1]) + Math.abs(d[i + 2] - col[2]);
if (far > (q.size < 2.4 ? 330 : 190)) { if (++bad > 2) { run.splice(Math.max(0, run.length - 2)); close(); return; } } else bad = 0;
run.push(q);
});
close();
});
return out;
}
function chosen(list) {
list = list.filter(function (s) { return s.pts.length > 1; });
if (list.length <= MOST) return list;
var l = list.map(function (s, i) { return { i: i, l: length(s.pts) * Math.sqrt(s.pts[s.pts.length >> 1].size || 1) }; }), take = {}, n = 0, k;
l.slice().sort(function (a, b) { return b.l - a.l; }).slice(0, MOST / 3).forEach(function (q) { take[q.i] = 1; n++; });
var rest = l.filter(function (q) { return !take[q.i] && q.l > 8; }), step = rest.length / (MOST - n);
for (k = 0; k < rest.length; k += Math.max(1, step)) take[rest[Math.floor(k)].i] = 1;
return list.filter(function (s, i) { return take[i]; });
}
function threads(D, W, pace) {
var words = [], out = [], F = function (n) { return new Float32Array(n); };
out.dots = W.dots.map(function (d) { return { q: d.q, u: W.long ? d.l / W.long : 0 }; });
if (!D.long || !W.long) return out;
W.forEach(function (q, i) {
if (!i || q.t0 - W[i - 1].t1 > 160 / pace || Math.abs(q.y[0] - W[i - 1].y[0]) > W.high) words.push({ from: q.from, to: q.to, S: [] });
var w = words[words.length - 1]; w.to = q.to; w.S.push(q);
});
words.forEach(function (w) {
var n = Math.max(2, Math.ceil((w.to - w.from) / 9)), L = [], i, k, l;
for (i = 0; i <= n; i++) { l = w.from + (w.to - w.from) * i / n; k = 0; while (k < w.S.length - 1 && l > w.S[k].to) k++; L.push(on(w.S[k], l)); }
w.soft = L.map(function (_, i) {
var x = 0, y = 0, m = 0, j, f;
for (j = Math.max(0, i - 9); j <= Math.min(L.length - 1, i + 9); j++) { f = 10 - Math.abs(i - j); x += L[j][0] * f; y += L[j][1] * f; m += f; }
return [x / m, y / m];
});
});
function under(w, l) { var s = w.soft, f = (l - w.from) / ((w.to - w.from) || 1) * (s.length - 1), i = Math.min(s.length - 2, Math.max(0, Math.floor(f))); return [mix(s[i][0], s[i + 1][0], f - i), mix(s[i][1], s[i + 1][1], f - i)]; }
var first = 0;
D.forEach(function (d) {
var g0 = d.from / D.long * W.long, g1 = d.to / D.long * W.long, fat = d.w.reduce(function (a, b) { return a + b; }, 0) / d.w.length;
while (first < words.length - 1 && words[first].to < g0) first++;
for (var wi = first; wi < words.length && words[wi].from < g1; wi++) {
var w = words[wi], a = Math.max(g0, w.from), b = Math.min(g1, w.to), j, k, was = -1, l, p, r, m;
if (b - a < 1 && (b - a) * D.long < 3 * W.long) continue;
d.flies = true;
var n = Math.max(3, Math.ceil((b - a) / 3.1), Math.ceil((b - a) / W.long * D.long / Math.max(4, Math.min(12, fat * 0.45))));
var T = { n: n, col: rgba(d.col), x0: F(n), y0: F(n), w0: F(n), x1: F(n), y1: F(n), w1: F(n), bx: F(n), by: F(n), u: F(n), gap: new Uint8Array(n), to: new Array(n) };
for (j = 0; j < n; j++) {
l = a + (b - a) * j / (n - 1); p = on(d, l / W.long * D.long);
k = Math.max(0, was); while (k < w.S.length - 1 && l > w.S[k].to + 1e-6) k++;
r = on(w.S[k], l); m = under(w, l);
T.x0[j] = p[0]; T.y0[j] = p[1]; T.w0[j] = p[2]; T.x1[j] = r[0]; T.y1[j] = r[1]; T.w1[j] = r[2]; T.bx[j] = m[0]; T.by[j] = m[1]; T.u[j] = l / W.long; T.to[j] = rgba(w.S[k].col);
if (j && k !== was && Math.hypot(r[0] - T.x1[j - 1], r[1] - T.y1[j - 1]) > 6) T.gap[j] = 1;
was = k;
}
out.push(T);
}
});
return out;
}
function flock(o, more) {
var mine = chosen(showing(o.lines || [], o.picture, o.size)), D = measured(mine), L = o.words, V = o.top || 0, w, list;
if (more) D = measured(mine.concat(more(D.length > 0)));
if (!D.length && o.source) D = measured(o.source(o.size).map(function (l) { return { color: l.color, pts: l.pts, lent: true }; }));
w = measured(L.strokes.filter(function (q) { return q.y > V - 0.2 * L.cap && q.y - 1.2 * L.cap < V + o.size[1] && q.pts[0].t <= o.wrote; }).map(function (q) {
return { color: q.color, t0: q.pts[0].t, t1: q.pts[q.pts.length - 1].t, pts: q.pts.filter(function (p) { return p.t <= o.wrote; }).map(function (p) { return { x: p.x, y: p.y - V, size: p.size }; }) };
}));
w.high = L.cap;
list = threads(D, w, o.pace || 4);
return { list: list, ink: D.filter(function (d) { return d.flies && !d.of.lent; }) };
}
function cut(c, ink, k, by) {
c.save();
c.setTransform(k, 0, 0, k, 0, 0); c.globalCompositeOperation = 'destination-out'; c.lineCap = c.lineJoin = 'round';
ink.forEach(function (d) { for (var q = d.of.pts, i = 1; i < q.length; i++) { c.lineWidth = (q[i].size + q[i - 1].size) / 2 + (by || 0.9); c.beginPath(); c.moveTo(q[i - 1].x, q[i - 1].y); c.lineTo(q[i].x, q[i].y); c.stroke(); } });
c.restore();
}
var shades = {};
function shade(a, b, i) {
var k = a[0] << 16 | a[1] << 8 | a[2], q = b[0] << 16 | b[1] << 8 | b[2], id = k + '|' + q, s = shades[id];
if (!s) { s = shades[id] = []; for (var j = 0; j <= STEPS; j++) s.push('rgb(' + [0, 1, 2].map(function (n) { return Math.round(mix(a[n], b[n], j / STEPS)); }).join() + ')'); }
return s[i];
}
function weave(c, list, s) {
var F = s * (1 + BAND);
c.lineCap = c.lineJoin = 'round';
list.dots.forEach(function (d) {
var q = d.q, k = q.x.length - 1, w = q.w[0] * smooth(part(clamp((F - d.u) / BAND), 0.7, 1));
if (w > 0.2) { c.strokeStyle = q.col; c.lineWidth = w; c.beginPath(); c.moveTo(q.x[0], q.y[0]); c.lineTo(q.x[k] + 0.01, q.y[k]); c.stroke(); }
});
for (var t = 0; t < list.length; t++) {
var T = list[t], px = 0, py = 0, pq = 0, wide = -1, ink = '', open = false;
for (var j = 0; j < T.n; j++) {
var q = smooth(clamp((F - T.u[j]) / BAND)), r = clamp((F - T.u[j]) / BAND), up = smooth(part(r, 0.5, 1)), dx = T.bx[j] - T.x0[j], dy = T.by[j] - T.y0[j], h = 0.17 * Math.sin(Math.PI * q);
var x = T.x0[j] + dx * q + dy * h + (T.x1[j] - T.bx[j]) * up, y = T.y0[j] + dy * q - dx * h + (T.y1[j] - T.by[j]) * up;
if (j) {
var m = (q + pq) / 2, w = mix((T.w0[j] + T.w0[j - 1]) / 2, (T.w1[j] + T.w1[j - 1]) / 2, part(m, 0, 0.55)) * (T.gap[j] ? 1 - part(m, 0.55, 0.95) : 1);
var col = shade(T.col, T.to[j], Math.round(part(m, 0.3, 1) * STEPS)), step = Math.max(0.35, w * 0.09);
if (w < 0.15) { if (open) c.stroke(); open = false; }
else {
if (!open || col !== ink || Math.abs(w - wide) > step) { if (open) c.stroke(); c.strokeStyle = ink = col; c.lineWidth = wide = w; c.beginPath(); c.moveTo(px, py); open = true; }
c.lineTo(x, y);
}
}
px = x; py = y; pq = q;
}
if (open) c.stroke();
}
}
var INK = { ms: 1750, back: 1, stir: 0.085, ease: function (x) { return mix(x, smooth(x), 0.6); }, dress: function (o, stage, px, py) {
var W = o.size[0], list, trace = breath(o.picture, o.size, o.ground, px), was, fly;
trace.style.cssText = 'position:absolute;inset:0;width:100%;height:100%;max-width:none;max-height:none;transform:none;opacity:0';
stage.appendChild(trace);
was = canvas(px, py, stage); lay(was.getContext('2d'), o.picture, px, py);
fly = canvas(px, py, stage);
var f = flock(o);
list = f.list;
cut(was.getContext('2d'), f.ink, px / W);
return { all: [was, trace, fly], empty: !list.length, put: function (s) {
var c = fly.getContext('2d');
c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, px, py); c.setTransform(px / W, 0, 0, px / W, 0, 0);
was.style.opacity = (1 - smooth(part(s, 0, 0.36))).toFixed(3);
trace.style.opacity = (trace.alpha * smooth(part(s, 0, 0.18))).toFixed(4);
if (list.length) weave(c, list, s);
} };
} };
function make(o) {
var W = o.size[0], H = o.size[1], box = o.box, wide = o.wide || box.clientWidth, high = wide * H / W, dpr = Math.min(3, global.devicePixelRatio || 1), way = o.way || INK;
dpr = Math.min(dpr, Math.sqrt(2.6e6 / (wide * high)));
var px = Math.round(wide * dpr), py = Math.round(high * dpr), s = 0, want = 0, clock = 0, raf = 0, last = 0, before = 0, done = null, stage = null, now = null;
function dress(aside) {
stage = doc.createElement('div');
stage.className = o.way ? 'skribl-lift is-way' : 'skribl-lift';
stage.style.cssText = 'position:absolute;inset:0;z-index:12;background:' + o.ground;
stage.setAttribute('aria-hidden', 'true');
if (!aside) box.appendChild(stage);
now = way.dress(o, stage, px, py);
}
function put(v) {
s = v;
now.put(s);
if (o.on) o.on(s);
}
function away() { var old = stage, all = now.all, end = now.end; stage = now = null; return function () { old.remove(); if (end) end(); all.forEach(function (c) { c.width = c.height = 0; }); }; }
function land() {
var f = done, old = stage, gone;
raf = 0; done = null; s = clock = want;
if (box.isConnected) put(want);
if (f) f(want);
gone = away();
if (!old.animate) return gone();
old.style.pointerEvents = 'none';
old.animate([{ opacity: 0.99 }, { opacity: 0 }], { duration: 140, easing: 'ease-out', fill: 'forwards' }).onfinish = gone;
}
function lost() { if (box.isConnected) return false; stirs = false; land(); return true; }
function go(t) {
if (lost()) return;
var d = last ? t - last : 16, most = Math.max(48, before * 1.5);
last = t; before = d; d = Math.min(d, most);
clock = clamp(clock + (want ? d : -d / way.back) * (o.rate ? o.rate() : 1) / (now.ms || way.ms));
if (clock === want) return land();
put(way.ease(clock));
raf = global.requestAnimationFrame(go);
}
function when(v) { for (var a = 0, b = 1, i = 0, m; i < 12; i++) { m = (a + b) / 2; if (way.ease(m) < v) a = m; else b = m; } return a; }
var stirs = false;
return {
to: function (side, then) {
want = side; done = then;
if (raf && !stirs) return;
if (stirs) { global.cancelAnimationFrame(raf); stirs = false; clock = when(s); }
else if (!stage) { dress(); put(clock = 1 - side); }
last = before = 0;
raf = global.requestAnimationFrame(go);
},
hold: function (v) { if (v === 'from') { if (!stage) dress(); v = now.from || 0; } if (raf) global.cancelAnimationFrame(raf); raf = 0; stirs = false; if (!stage) dress(); clock = when(v); put(v); },
drop: function () { if (raf) global.cancelAnimationFrame(raf); raf = 0; stirs = false; done = null; if (stage) away()(); },
stir: function () {
if (raf) return;
dress();
if (now.empty) return away()();
var t0 = 0;
want = 0; stirs = true;
raf = global.requestAnimationFrame(function up(t) {
if (lost()) return;
t0 = t0 || t;
var x = (t - t0) / 1500;
if (x >= 1) { stirs = false; return land(); }
put((now.stir || way.stir) * Math.pow(Math.sin(Math.PI * smooth(x)), 2));
raf = global.requestAnimationFrame(up);
});
},
rest: function () {
var own = !now, c;
if (!o.way) return null;
if (own) dress(true);
c = now.rest();
if (own) away()();
return c;
},
picture: function (v) {
var e = canvas(px, py), c = e.getContext('2d');
dress(true); now.put(v);
c.fillStyle = o.ground; c.fillRect(0, 0, px, py);
[].forEach.call(stage.children, function (l) { c.globalAlpha = l.style.opacity === '' ? 1 : +l.style.opacity; c.drawImage(l, 0, 0, px, py); });
away()();
return e;
},
flying: function () { return !!raf; }
};
}
global.SkriblInkLift = { make: make, breath: breath, own: { mix: mix, clamp: clamp, part: part, smooth: smooth, rgba: rgba, night: night, canvas: canvas, lay: lay, covers: covers, flock: flock, cut: cut, shade: shade, STEPS: STEPS } };
})(window);

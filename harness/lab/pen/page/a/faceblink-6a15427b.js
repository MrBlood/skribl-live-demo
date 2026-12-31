
(function (global) {
'use strict';
var doc = global.document;
var DOWN = 78, SHUT = 70, UP = 135, HELD = 120, LET = 210, FIRST = 650;
function ease(t) { return t < 0.5 ? 2 * t * t : 1 - 2 * (1 - t) * (1 - t); }
function still() { return !!(global.matchMedia && global.matchMedia('(prefers-reduced-motion: reduce)').matches); }
function read(said) {
try { if (typeof said === 'string') said = JSON.parse(said); } catch (e) { return null; }
if (!said || !Array.isArray(said.lines) || !said.lines.length) return null;
var lines = said.lines.map(function (l) {
var at = [0, 0, 0], p = [];
for (var i = 1; i + 2 < l.length; i += 3) p.push({ x: (at[0] += l[i]) / 10, y: (at[1] += l[i + 1]) / 10, w: (at[2] += l[i + 2]) / 10 });
return { c: l[0], p: p };
}).filter(function (l) { return l.p.length; });
return lines.length ? { lines: lines, gone: said.gone || [] } : null;
}
function said(lines, gone) {
return { lines: lines.map(function (l) {
var at = [0, 0, 0], out = [l.c], last = null;
l.p.forEach(function (q, i) {
if (last && i < l.p.length - 1 && Math.hypot(q.x - last.x, q.y - last.y) < 1.5 && Math.abs(q.w - last.w) < 1) return;
last = q;
[q.x, q.y, q.w].forEach(function (v, n) { v = Math.round(v * 10); out.push(v - at[n]); at[n] = v; });
});
return out;
}), gone: gone };
}
function boxOf(p, w) {
var b = [Infinity, Infinity, -Infinity, -Infinity];
p.forEach(function (q) { var r = (q[w] || 0) / 2; b[0] = Math.min(b[0], q.x - r); b[1] = Math.min(b[1], q.y - r); b[2] = Math.max(b[2], q.x + r); b[3] = Math.max(b[3], q.y + r); });
return b;
}
function pen(g, l, at) {
g.strokeStyle = g.fillStyle = l.c; g.lineCap = g.lineJoin = 'round';
var p = l.p, y0 = at ? at(p[0]) : p[0].y;
g.beginPath(); g.arc(p[0].x, y0, p[0].w / 2, 0, 7); g.fill();
for (var i = 1; i < p.length; i++) { var y1 = at ? at(p[i]) : p[i].y; g.lineWidth = p[i].w; g.beginPath(); g.moveTo(p[i - 1].x, y0); g.lineTo(p[i].x, y1); g.stroke(); y0 = y1; }
}
function split(st) { var out = []; st.forEach(function (q, i) { if (q.start || !i) out.push([]); out[out.length - 1].push(q); }); return out; }
function places(all) {
var out = [];
all.forEach(function (u) {
for (var k = 0; k < out.length;) {
var o = out[k];
if (u[0] < o[2] + 6 && u[2] > o[0] - 6 && u[1] < o[3] + 6 && u[3] > o[1] - 6) { u = [Math.min(u[0], o[0]), Math.min(u[1], o[1]), Math.max(u[2], o[2]), Math.max(u[3], o[3])]; out.splice(k, 1); k = 0; } else k++;
}
out.push(u);
});
return out;
}
function lashes(lines, a) {
var f = lines.filter(function (l) { var b = boxOf(l.p, 'w'), w = b[2] - b[0]; return b[0] >= a[0] - 1 && b[2] <= a[2] + 1 && b[1] >= a[1] - 1 && b[3] <= a[3] + 1 && w > 24 && b[3] - b[1] < w / 2 && w > 0.42 * (a[2] - a[0]); });
return f.filter(function (l) { return l.c === f[f.length - 1].c; });
}
function painted(el, drawing, gone, lines, k, then) {
var SI = global.SkriblInline, f0 = (drawing.frames || [])[0] || drawing, off = {}, pts = [], t = 0, frame = {}, copy = {}, box = el.cloneNode(true), waits = 0, key, p;
gone.forEach(function (i) { if (i.length) off[i[0]] = i[1]; else off[i] = 1; });
split(f0.strokes || []).forEach(function (l, i) {
var c = off[i];
if (!c) pts.push.apply(pts, l);
else if (c !== 1 && l[0].pen !== 'water') l.forEach(function (q) { var z = {}, key; for (key in q) z[key] = q[key]; z.color = c; pts.push(z); });
});
if (pts.length) t = pts[pts.length - 1].t || 0;
lines.forEach(function (l) { l.p.forEach(function (q, j) { pts.push({ x: q.x, y: q.y, size: q.w, color: l.c, start: !j, erase: false, t: ++t }); }); });
for (key in f0) if (key !== 'recolors') frame[key] = f0[key];
frame.strokes = pts; frame.strokeGroups = split(pts).map(function (l) { return l.length; });
for (key in drawing) if (key !== 'strokes' && key !== 'thumbnail' && key !== 'recolors') copy[key] = drawing[key];
copy.frames = [frame];
p = SI && SI.attach(box, copy, { ambient: true, dpr: k });
(function look() {
var s = p && p.state();
if (!s || s.failed || ++waits > 400) return then(null);
if (!s.loaded || s.racing) return void global.setTimeout(look, 25);
if (s.elapsedMs < s.totalMs) { p.seek(s.totalMs); return look(); }
then(box.querySelector('.skribl-inline-canvas'));
})();
}
function live(face, player, drawing, said) {
var b = read(said), SI = global.SkriblInline, el = face.querySelector('.skribl-face-draw .skribl-inline'), art = el && el.querySelector('.skribl-inline-canvas');
var f0 = drawing && ((drawing.frames || [])[0] || drawing), size = drawing && drawing.canvasSize, me = {};
if (!b || !SI || !art || !f0 || !Array.isArray(f0.strokes) || !size) return null;
var all = split(f0.strokes), gone = {}, ink = {}, P, k = 1;
b.gone.forEach(function (i) { gone[i.length ? i[0] : i] = 1; });
P = places(b.lines.map(function (l) { return boxOf(l.p, 'w'); }).concat(all.filter(function (l, i) { return gone[i]; }).map(function (l) { return boxOf(l, 'size'); }))).map(function (at) { return { at: at, lash: lashes(b.lines, at) }; });
P.forEach(function (s) { s.lash.forEach(function (l) { ink[b.lines.indexOf(l)] = 1; }); });
var ready = false;
function shut() {
if (ready || !art.width) return;
ready = 'soon'; k = art.width / size.cssWidth;
painted(el, drawing, b.gone, b.lines.filter(function (l, i) { return !ink[i]; }), k, function (c) {
if (!c || mode === 'off') return;
P.forEach(function (s) { s.shut = cut(c, s); });
c.width = c.height = 0; ready = true;
});
}
function room(s) {
var x = Math.max(0, Math.floor((s.at[0] - 2) * k)), y = Math.max(0, Math.floor((s.at[1] - 2) * k));
return [x, y, Math.min(art.width, Math.ceil((s.at[2] + 2) * k)) - x, Math.min(art.height, Math.ceil((s.at[3] + 2) * k)) - y];
}
function cut(from, s) {
var r = room(s), c = doc.createElement('canvas');
c.width = Math.max(1, r[2]); c.height = Math.max(1, r[3]); c.getContext('2d').drawImage(from, -r[0], -r[1]);
return c;
}
var v = 0;
function lid(to) {
var g = art.getContext('2d');
if (to > 0 && !v) P.forEach(function (s) { s.open = cut(art, s); });
v = to;
P.forEach(function (s) {
if (!s.open) return;
var r = room(s), a = s.at, w = a[2] - a[0], h = a[3] - a[1], y = a[1] + h * to, bow = h * 0.34 * (1 - 2 * to);
function edge(q) { var u = (q.x - a[0]) / w; return Math.min(q.y, y + bow * (1 - 4 * u * (1 - u))); }
g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
g.beginPath(); g.rect(r[0], r[1], r[2], r[3]); g.clip();
g.clearRect(r[0], r[1], r[2], r[3]); g.drawImage(to < 1 ? s.open : s.shut, r[0], r[1]);
if (to > 0) {
g.save();
if (to < 1) {
g.setTransform(k, 0, 0, k, 0, 0); g.beginPath(); g.moveTo(a[0] - 9, a[1] - 9); g.lineTo(a[2] + 9, a[1] - 9); g.lineTo(a[2] + 9, y + bow); g.lineTo(a[2], y + bow);
g.quadraticCurveTo(a[0] + w / 2, y - bow, a[0], y + bow); g.lineTo(a[0] - 9, y + bow); g.closePath(); g.clip(); g.setTransform(1, 0, 0, 1, 0, 0);
g.clearRect(r[0], r[1], r[2], r[3]); g.drawImage(s.shut, r[0], r[1]);
}
g.restore(); g.setTransform(k, 0, 0, k, 0, 0);
s.lash.forEach(function (l) { pen(g, l, to < 1 ? edge : null); });
}
g.restore();
if (!to) s.open = null;
});
}
var mode = 'wait', timer = 0, raf = 0, t0 = 0, from = 0, twice = false, held = false, seen = true, long = DOWN;
function later(ms) { global.clearTimeout(timer); timer = global.setTimeout(turn, ms); }
function rest(first) { mode = 'rest'; if (seen) later(first ? FIRST : twice ? 90 : 3200 + Math.random() * 4000); }
function turn() {
if (mode !== 'rest') return;
if (doc.hidden || !seen || still()) return rest();
if (ready !== true) { shut(); return later(120); }
twice = !twice && Math.random() < 0.2; go('down', DOWN);
}
function go(m, ms) { global.clearTimeout(timer); mode = m; long = ms; from = v; t0 = 0; if (!raf) raf = global.requestAnimationFrame(frame); }
function frame(t) {
raf = 0; if (!t0) t0 = t;
var u = Math.min(1, (t - t0) / long);
if (mode === 'down') { lid(from + (1 - from) * ease(u)); if (u >= 1) { mode = 'shut'; if (!held) timer = global.setTimeout(open, SHUT); return; } }
else if (mode === 'up') { lid(from * (1 - ease(u))); if (u >= 1) return rest(); }
else return;
raf = global.requestAnimationFrame(frame);
}
function open() { if (mode === 'shut' && !held) go('up', long === HELD ? LET : UP); }
function press() {
if (held || ready !== true || still() || mode === 'wait' || mode === 'off') return;
held = true; twice = false;
if (mode === 'rest' || mode === 'up') go('down', HELD); else { global.clearTimeout(timer); long = HELD; }
}
function release() { if (!held) return; held = false; if (mode === 'shut') timer = global.setTimeout(open, 60); }
var hand = (face.closest && face.closest('[data-skribl-face-hold]')) || face, io;
function touched(e) { if (!(e.button > 0)) press(); }
function met(e) { if (e.pointerType === 'mouse' && mode === 'rest' && ready === true && !still()) { twice = false; go('down', DOWN); } }
hand.addEventListener('pointerdown', touched); hand.addEventListener('pointerenter', met);
['pointerup', 'pointercancel', 'blur'].forEach(function (n) { global.addEventListener(n, release, true); });
if (global.IntersectionObserver) { io = new global.IntersectionObserver(function (es) { if (!face.isConnected) return stop(); seen = es[es.length - 1].isIntersecting; if (mode === 'rest') { global.clearTimeout(timer); if (seen) rest(true); } }); io.observe(face); }
function wait() {
global.clearTimeout(timer); global.cancelAnimationFrame(raf); raf = 0; held = false; v = 0; mode = 'wait';
P.forEach(function (s) { s.open = null; });
(function look() {
var s = player.state();
if (mode !== 'wait') return;
if (!s.loaded || s.state === 'playing' || s.elapsedMs < s.totalMs) { timer = global.setTimeout(look, 160); return; }
face.classList.add('is-alive'); shut(); rest(true);
})();
}
function stop() {
if (v) lid(0);
global.clearTimeout(timer); global.cancelAnimationFrame(raf); raf = 0; mode = 'off'; face.classList.remove('is-alive');
hand.removeEventListener('pointerdown', touched); hand.removeEventListener('pointerenter', met); ['pointerup', 'pointercancel', 'blur'].forEach(function (n) { global.removeEventListener(n, release, true); });
if (io) io.disconnect();
}
me = { wait: wait, stop: stop, press: press, release: release, state: function () { return { mode: mode, down: v, held: held, ready: ready === true, seen: seen, places: P.map(function (s) { return s.at.map(Math.round).concat(s.lash.length); }) }; } };
if (face._skriblBlink) face._skriblBlink.stop();
face._skriblBlink = me;
wait();
return me;
}
global.SkriblFaceBlink = { live: live, read: read, said: said, pen: pen, painted: painted };
})(typeof window !== 'undefined' ? window : this);


(function (global) {
'use strict';
var SPAN = 1.28, LEAD = 0.09, EASE_MS = 70, ZONE = 28, GROW = 1.4, FADE_MS = 200;
var TAB_ROOM = 12;
var MAGS = [1, 2, 4, 8, 16, 32, 64, 128, 256, 512], PAN = 1.6, WAVE_AT = 64, LINE_AT = 8;
var LANE = 26, GAP = 8, LOCK_PX = 6;
var TALL_MS = 220, TALLEST = 3, WHEEL_STEP = 35;
var LEVELS = [128, 1024, 8192];
function peaksOf(buffer) {
var n = buffer.length, B = LEVELS[0], c, i, k;
var base = new Float32Array(Math.ceil(n / B)), top = 1e-4;
for (c = 0; c < buffer.numberOfChannels; c++) {
var d = buffer.getChannelData(c);
for (k = 0, i = 0; i < n; k++) {
var e = Math.min(n, i + B), m = base[k];
for (; i < e; i++) { var a = d[i]; if (a < 0) a = -a; if (a > m) m = a; }
base[k] = m;
}
}
for (k = 0; k < base.length; k++) if (base[k] > top) top = base[k];
var levels = [base];
for (var l = 1; l < LEVELS.length; l++) {
var f = LEVELS[l] / LEVELS[l - 1], prev = levels[l - 1], next = new Float32Array(Math.ceil(prev.length / f));
for (i = 0; i < prev.length; i++) { k = (i / f) | 0; if (prev[i] > next[k]) next[k] = prev[i]; }
levels.push(next);
}
return { sr: buffer.sampleRate, levels: levels, top: top, buffer: buffer };
}
function peakOf(P, t0, t1) {
var s0 = Math.max(0, t0 * P.sr), s1 = Math.max(s0 + 1, t1 * P.sr), l = 0;
if (s1 - s0 < LEVELS[0]) {
var b0 = P.buffer, j0 = Math.floor(s0), j1 = Math.min(b0.length, Math.ceil(s1)), top = 0;
for (var c = 0; c < b0.numberOfChannels; c++) {
var d = b0.getChannelData(c);
for (var j = j0; j < j1; j++) { var a = d[j] < 0 ? -d[j] : d[j]; if (a > top) top = a; }
}
return top / P.top;
}
while (l + 1 < LEVELS.length && LEVELS[l + 1] <= s1 - s0) l++;
var blk = LEVELS[l], arr = P.levels[l], a = Math.floor(s0 / blk), b = Math.min(arr.length, Math.ceil(s1 / blk)), m = 0;
for (var i = a; i < b; i++) if (arr[i] > m) m = arr[i];
return m / P.top;
}
function edge(x, dpr, off) {
dpr = dpr || 1; off = off || 0;
var w = Math.max(1, Math.round(1.5 * dpr)) / dpr;
return [Math.round((off + x - w / 2) * dpr) / dpr - off, w];
}
function create(root, h) {
if (!root) return null;
var D = global.SkriblDragTrack, EP = global.SkriblEventPoint;
var stage = root.querySelector('.mt-tl-stage'), cv = root.querySelector('.mt-tl-canvas');
var nameEl = root.querySelector('.mt-tl-name'), whole = root.querySelector('.mt-tl-whole'), part = root.querySelector('.mt-tl-part');
var hs = root.querySelector('.mt-tl-handle[data-which="start"]'), he = root.querySelector('.mt-tl-handle[data-which="end"]');
var ph = root.querySelector('.music-playhead');
var view = null, held = null, raf = 0, lastT = 0, peaks = null, lane = null, laneKey = null, laneSecs = 0;
var mag = 1, focus = 'start', beat = null;
var seen = null, seenAt = 0;
var beatIn = 1;
var magOut = root.querySelector('.mt-tl-mag-btn[data-mag="-1"]'), magIn = root.querySelector('.mt-tl-mag-btn[data-mag="1"]');
var magVal = root.querySelector('.mt-tl-mag-val'), nameBox = root.querySelector('.mt-tl-namebox');
var tallBtn = root.querySelector('.mt-tl-tall'), baseH = 0, tallTo = 0, tallRaf = 0;
var gain = 0;
var laneH = LANE;
if (magVal) magVal.setAttribute('data-widest', MAGS[MAGS.length - 1] + '\u00d7');
function rect() { return stage.getBoundingClientRect(); }
function width() { return stage.clientWidth || 0; }
function trim() { return h.trim(); }
var laneGoal = null, laneTo = 0, lanePut = null;
function laneNow() {
var k = h.laneKey ? h.laneKey() : '';
if (lane === null || k !== laneKey) {
laneKey = k;
var was = lane, next = h.lane ? h.lane() : null, secs = next && next.seconds > 0 ? next.seconds : 0;
laneGoal = next; laneTo = secs; lanePut = h.line && h.line.on() ? h.line.marks() : null;
if (h.line && was && next && view && was.marks.length && next.marks.length && !h.still()) {
lane = { seconds: was.seconds, marks: next.marks.map(function (m, i) { var a = was.marks[Math.min(i, was.marks.length - 1)]; return [a[0], a[1], m[2], m[3], m[4]]; }) };
} else { lane = next; laneSecs = secs; }
}
return lane;
}
function laneGlide(dt) {
if (!lane || lane === laneGoal) return false;
var k = 1 - Math.exp(-dt / EASE_MS), near = Math.abs(laneTo - laneSecs) < 0.002;
for (var i = 0; i < lane.marks.length; i++) {
var a = lane.marks[i], b = laneGoal.marks[i], q = held && held.kind === 'line' && held.n === b[4] ? 1 : k;
a[0] += (b[0] - a[0]) * q; a[1] += (b[1] - a[1]) * q;
if (Math.abs(b[0] - a[0]) > 0.002 || Math.abs(b[1] - a[1]) > 0.002) near = false;
}
laneSecs += (laneTo - laneSecs) * k;
if (near) { lane = laneGoal; laneSecs = laneTo; }
return !near;
}
function target() {
var t = trim(), L = Math.max(0.05, t.end - t.start), d = Math.min(laneSecs, 3 * L);
var span = SPAN * Math.max(L, d);
if (mag > 1) {
span /= mag;
var v0 = focused() - span / 2, room = TAB_ROOM / Math.max(1, width()) * span;
if (t.duration > span) v0 = Math.max(-room, Math.min(Math.max(t.duration, focus === 'line' ? t.start + laneSecs : 0) - span + room, v0));
return { v0: v0, span: span };
}
if (t.start < 0.005 && t.end > t.duration - 0.005 && laneSecs <= t.duration && global.SkriblLoopTrim.long(t.duration)) {
var edge = TAB_ROOM / Math.max(1, width()), all = t.duration / (1 - 2 * edge);
return { v0: -edge * all, span: all };
}
return { v0: t.start - LEAD * span, span: span };
}
function focused() {
var t = trim();
if (focus !== 'line') return focus === 'end' ? t.end : t.start;
var m = laneGoal && laneGoal.marks.filter(function (q) { return q[4] === seen; })[0];
if (m) seenAt = m[0];
return t.start + seenAt;
}
function X(t) { return (t - view.v0) / view.span * width(); }
function T(x) { return view.v0 + x / width() * view.span; }
function frame(now) {
raf = 0;
if (!h.hasTrack()) { view = null; paint(); return; }
var goal = target(), dt = Math.min(64, Math.max(0, now - (lastT || now)));
if (!view) view = goal;
else if (held && held.kind === 'slide') view = mag > 1 ? { v0: focused() - held.off, span: view.span }
: { v0: trim().start - LEAD * view.span, span: view.span };
else if (held && held.kind === 'end') widen(now);
else if (held && held.kind === 'line') {   }
else if (h.still()) view = goal;
else {
var k = 1 - Math.exp(-dt / EASE_MS);
view = { v0: view.v0 + (goal.v0 - view.v0) * k, span: view.span + (goal.span - view.span) * k };
if (Math.abs(goal.v0 - view.v0) < goal.span * 1e-4 && Math.abs(goal.span - view.span) < goal.span * 1e-4) view = goal;
}
var gliding = beatTo(dt), filling = fillTo(dt), lines = laneGlide(dt);
lastT = now;
paint();
if (view) root.dataset.view = view.v0.toFixed(6) + ' ' + view.span.toFixed(6);
if ((!held && view !== goal) || (held && held.kind === 'end' && held.zone) || gliding || filling || lines) request();
}
function fillTo(dt) {
var goal = fillGoal();
if (!goal) { gain = 0; return false; }
if (!gain || h.still()) { gain = goal; return false; }
gain += (goal - gain) * (1 - Math.exp(-dt / EASE_MS));
if (Math.abs(gain - goal) <= goal * 0.01) { gain = goal; return false; }
return true;
}
function fillGoal() {
var buf = h.buffer(), w = width();
if (!buf || !peaks || peaks.buffer !== buf || !view || !(w > 0)) return 0;
var sr = peaks.sr;
if (view.span / w * sr >= WAVE_AT) return peaks.top;
var d0 = buf.getChannelData(0), d1 = buf.numberOfChannels > 1 ? buf.getChannelData(1) : null, m = 0;
for (var j = Math.max(0, Math.floor(view.v0 * sr)), j1 = Math.min(buf.length, Math.ceil((view.v0 + view.span) * sr)); j < j1; j++) {
var v = d1 ? (d0[j] + d1[j]) / 2 : d0[j];
if (v < 0) v = -v;
if (v > m) m = v;
}
return Math.max(m * 1.08, peaks.top * 0.02);
}
function beatTo(dt) {
var tp = h.tempo();
if (!tp) { beat = null; return false; }
if (!beat) { beat = { bpm: tp.bpm, phase: tp.phase }; beatIn = h.still() ? 1 : 0; return beatIn < 1; }
if (beatIn < 1) { beatIn = h.still() ? 1 : Math.min(1, beatIn + dt / FADE_MS); if (beatIn < 1) { beat = { bpm: tp.bpm, phase: tp.phase }; return true; } }
var p = 60 / tp.bpm, p0 = 60 / beat.bpm, k = 1 - Math.exp(-dt / EASE_MS);
if (h.still() || Math.abs(p - p0) > p0 / 32 + 1e-5) { beat = { bpm: tp.bpm, phase: tp.phase }; return false; }
if (beat.bpm !== tp.bpm) {
var a0 = beat.phase + Math.round((tp.phase - beat.phase) / p0) * p0, pk = p0 + (p - p0) * k, ak = a0 + (tp.phase - a0) * k;
var far = (Math.abs(tp.phase) + trim().duration) / p + 1;
if (Math.abs(pk - p) * far + Math.abs(ak - tp.phase) < 1e-4) { beat = { bpm: tp.bpm, phase: tp.phase }; return false; }
beat = { bpm: 60 / pk, phase: ak };
return true;
}
var d = tp.phase - beat.phase;
d -= Math.round(d / p) * p;
if (Math.abs(d) < 1e-4) { beat = { bpm: tp.bpm, phase: tp.phase }; return false; }
beat = { bpm: tp.bpm, phase: beat.phase + d * k };
return true;
}
function request() { if (!raf) raf = global.requestAnimationFrame(frame); }
function draw() { words(); if (!raf) { lastT = 0; request(); } }
function words() {
if (!h.hasTrack()) return;
var t = trim();
[[hs, t.start], [he, t.end]].forEach(function (e) {
var bub = e[0] && e[0].querySelector('.trim-bubble');
if (bub) { var s = clock(e[1]); if (bub.textContent !== s) bub.textContent = s; }
});
if (nameEl && h.name) {
laneNow();
var said = h.name(laneSecs);
if (nameEl.textContent !== said) nameEl.textContent = said;
}
fitHead();
}
var head = root.querySelector('.mt-tl-head'), snapBox = root.querySelector('.mt-tl-snapbox'), notName = -1, fitCx = null;
function fitHead() {
if (!head || !snapBox || !nameEl || !nameBox) return;
var w = head.clientWidth, joined = head.classList.contains('joined');
if (!(w > 0)) return;
if (!joined) notName = w - nameBox.clientWidth;
if (notName < 0) return;
var cs = global.getComputedStyle(nameEl);
fitCx = fitCx || document.createElement('canvas').getContext('2d');
fitCx.font = cs.fontStyle + ' ' + cs.fontWeight + ' ' + cs.fontSize + ' ' + cs.fontFamily;
var join = fitCx.measureText(nameEl.textContent).width > w - notName + 0.5;
if (join !== joined) head.classList.toggle('joined', join);
if (!head.classList.contains('fitted')) global.requestAnimationFrame(function () { head.classList.add('fitted'); });
}
function widen(now) {
var w = width(), g = held, dt = Math.min(64, Math.max(0, now - (lastT || now))) / 1000;
if (!g.zone || !(dt > 0)) return;
if (mag > 1) {
var fx = Math.max(0, Math.min(w, g.x - rect().left)), was = view.v0;
view = { v0: was + g.side * PAN * g.zone * dt * view.span, span: view.span };
h.edge(g.which, T(fx));
var tt = trim(), under = (g.which === 'end' ? tt.end : tt.start) - fx / w * view.span;
view = { v0: Math.max(Math.min(was, view.v0), Math.min(Math.max(was, view.v0), under)), span: view.span };
return;
}
var t = trim(), most = SPAN * Math.max(t.duration, 1);
if (g.which === 'end' ? view.v0 + view.span >= t.duration : view.v0 <= 0) return;
var grow = 1 + GROW * g.zone * dt, span = Math.min(most, view.span * grow);
if (span === view.span) return;
view = g.which === 'end' ? { v0: view.v0, span: span } : { v0: view.v0 + view.span - span, span: span };
h.edge(g.which, T(Math.max(0, Math.min(w, g.x - rect().left))));
}
var inkMemo = {}, inkLane = '';
function rgb(c) {
var p = document.createElement('i');
p.style.color = c; p.style.display = 'none'; root.appendChild(p);
var said = global.getComputedStyle(p).color, n = (said.match(/[\d.]+/g) || [0, 0, 0]).slice(0, 3).map(Number);
root.removeChild(p);
return /^color\(/.test(said) ? n.map(function (v) { return v * 255; }) : n;
}
function lum(c) {
return c.reduce(function (s, v, k) { v /= 255; v = v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); return s + [0.2126, 0.7152, 0.0722][k] * v; }, 0);
}
function contrast(a, b) { var p = lum(a), q = lum(b); return (Math.max(p, q) + 0.05) / (Math.min(p, q) + 0.05); }
function crisp(v, dpr) { return (Math.round(v * dpr - dpr / 2) + dpr / 2) / dpr; }
function hsl(c) {
var r = c[0] / 255, g = c[1] / 255, b = c[2] / 255, hi = Math.max(r, g, b), lo = Math.min(r, g, b), d = hi - lo, l = (hi + lo) / 2, hu = 0;
if (d) { hu = hi === r ? (g - b) / d : hi === g ? (b - r) / d + 2 : (r - g) / d + 4; hu = (hu * 60 + 360) % 360; }
return [hu, d ? d / (1 - Math.abs(2 * l - 1)) : 0, l];
}
function fromHsl(hu, sa, l) {
var c = (1 - Math.abs(2 * l - 1)) * sa, q = c * (1 - Math.abs((hu / 60) % 2 - 1)), m = l - c / 2;
return [[c, q, 0], [q, c, 0], [0, c, q], [0, q, c], [q, 0, c], [c, 0, q]][Math.floor(hu / 60) % 6].map(function (v) { return Math.round((v + m) * 255); });
}
function laneInk(c, card, words) {
if (card + '|' + words !== inkLane) { inkLane = card + '|' + words; inkMemo = { lane: rgb(card), words: rgb(words) }; }
var key = 'k' + c;
if (!inkMemo[key]) {
var from = rgb(c), out = from, f = hsl(from), way = lum(inkMemo.words) < lum(inkMemo.lane) ? -1 : 1;
for (var k = 1; k <= 50 && contrast(out, inkMemo.lane) < 3; k++) out = fromHsl(f[0], f[1], Math.max(0, Math.min(1, f[2] + way * k / 50)));
inkMemo[key] = 'rgb(' + out.join(', ') + ')';
}
return inkMemo[key];
}
function paint() {
var w = width(), hh = stage.clientHeight || 0, ok = h.hasTrack() && view;
root.classList.toggle('empty', !ok);
if (!(w > 0) || !(hh > 0)) return;
var lh = h.laneHeight ? Math.round(h.laneHeight(hh, base() || hh)) : LANE;
if (lh !== laneH || !root.style.getPropertyValue('--tl-lane')) { laneH = lh; root.style.setProperty('--tl-lane', lh + 'px'); }
var dpr = global.devicePixelRatio || 1, W = Math.round(w * dpr), H = Math.round(hh * dpr);
if (cv.width !== W || cv.height !== H) { cv.width = W; cv.height = H; }
var x = cv.getContext('2d');
x.setTransform(dpr, 0, 0, dpr, 0, 0);
x.clearRect(0, 0, w, hh);
if (!ok) return;
var drawn = root._painted = { marks: [], lines: [], beats: [], boxes: [], turns: 0, beatIn: beatIn, lane: laneH, art: 0, tile: 0 };
var st = getComputedStyle(root), tok = function (n) { return st.getPropertyValue(n).trim(); };
var acc = tok('--accent'), ink = tok('--accent-ink'), fill = tok('--accent-fill') || acc;
var card = tok('--menu-card'), line = tok('--menu-card-line'), paper = tok('--menu-paper') || card, strong = tok('--text-strong');
var t = trim(), s0 = t.start, s1 = t.end, L = s1 - s0, xf = Math.min(h.crossfade() / 1000, L / 2), hl = L - xf;
var dur = t.duration, ln = laneNow(), Dd = laneSecs, sTop = laneH + GAP, sH = hh - sTop;
function rr(a, b, c, d, r) { x.beginPath(); if (x.roundRect) x.roundRect(a, b, c, d, r); else x.rect(a, b, c, d); }
function wave(sr, spp, mid, room) {
var d0 = buf.getChannelData(0), d1 = buf.numberOfChannels > 1 ? buf.getChannelData(1) : null, n = buf.length, top = gain || peaks.top;
var at = function (j) { return d1 ? (d0[j] + d1[j]) / 2 : d0[j]; };
var xs0 = X(s0), xs1 = X(s1), j;
drawn.song = spp < LINE_AT ? 'samples' : 'wave'; drawn.zero = +mid.toFixed(2); drawn.top = +top.toFixed(6);
x.save();
x.fillStyle = ink; x.globalAlpha = 0.65; x.fillRect(0, mid - 0.5, w, 1);
x.fillStyle = acc;
if (spp >= LINE_AT) {
for (var px = 0; px < w; px++) {
var u0 = T(px), u1 = T(px + 1);
if (u1 < 0 || u0 > dur) continue;
var j0 = Math.max(0, Math.floor(u0 * sr)), j1 = Math.min(n, Math.ceil(u1 * sr)), lo = Infinity, hi = -Infinity;
for (j = j0; j < j1; j++) { var v = at(j); if (v < lo) lo = v; if (v > hi) hi = v; }
if (!(hi >= lo)) continue;
x.globalAlpha = u1 > s0 && u0 < s1 ? 1 : 0.3;
x.fillRect(px, mid - hi / top * room, 1, Math.max(1, (hi - lo) / top * room));
}
} else {
var ja = Math.max(0, Math.floor(T(0) * sr) - 1), jb = Math.min(n - 1, Math.ceil(T(w) * sr) + 1);
var path = function () {
x.beginPath();
for (var k = ja; k <= jb; k++) { if (k === ja) x.moveTo(X(k / sr), mid - at(k) / top * room); else x.lineTo(X(k / sr), mid - at(k) / top * room); }
x.stroke();
};
x.strokeStyle = acc; x.lineWidth = 1.5; x.lineJoin = 'round';
x.globalAlpha = 0.3; path();
x.save(); x.beginPath(); x.rect(xs0, sTop, xs1 - xs0, sH); x.clip(); x.globalAlpha = 1; path(); x.restore();
if (1 / spp >= 6) for (j = ja; j <= jb; j++) {
var dx = X(j / sr);
x.globalAlpha = dx >= xs0 && dx <= xs1 ? 1 : 0.3;
x.beginPath(); x.arc(dx, mid - at(j) / top * room, 1.6, 0, 7); x.fill();
}
}
x.restore();
}
var a0 = X(s0), a1 = Dd > 0 ? X(s0 + Dd) : a0;
x.lineWidth = 1;
var laneBox = function (l, r) {
var bl = Math.max(0.5, l), br = Math.min(w - 0.5, r);
if (br - bl < 2) return null;
rr(bl, 0.5, br - bl, laneH - 1, 8); x.fillStyle = card; x.fill(); x.strokeStyle = line; x.stroke();
drawn.boxes.push([+bl.toFixed(2), +br.toFixed(2)]);
return [bl, br];
};
if (laneH > 0 && Dd > 0) {
var hand = h.line && h.line.on(), put = hand ? lanePut : null, picked = hand ? h.line.picked() : null;
var inHand = held && held.kind === 'line' && held.shown ? held.n : null, stems = [];
var first = laneBox(a0, Math.max(a1, a0 + 8));
var marks = ln && ln.marks || [], again = ln && ln.again, numbered = marks.length && marks[0][2] != null;
var turns = [[0, 0, Infinity]];
if (again && again.period > 0) {
for (var c = 1, o = Dd; s0 + o < s0 + hl - 0.02 && c < 64; c++, o += again.period) turns.push([c, o - again.from, s0 + hl]);
}
turns.forEach(function (tn) {
var c2 = tn[0], off = tn[1], stop = tn[2], lastX = -1, box = first, end = a1;
drawn.turns = c2 + 1;
if (c2) {
var b0 = X(s0 + off + again.from), b1 = Math.min(X(s0 + off + again.from + again.period), X(stop));
if (b1 - b0 < 2) return;
box = laneBox(b0, b1); end = b1;
}
if (!box) return;
x.save(); rr(box[0], 0.5, box[1] - box[0], laneH - 1, 8); x.clip();
for (var i = 0; i < marks.length; i++) {
var m = marks[i];
if (c2 && m[0] < again.from - 1e-9) continue;
var A = X(s0 + off + m[0]), B = X(Math.min(s0 + off + m[1], stop));
if (B <= A + 0.25 && c2) continue;
var over = Math.max(B, A + (numbered ? 6 : 3)) - end;
if (over > 0) { A -= over; B -= over; }
if (A > w + 2) break;
if (B < -2) continue;
if (!numbered && A < lastX + 1) { A = lastX + 1; if (B < A) continue; }
x.globalAlpha = c2 ? 0.45 : inHand != null && m[4] !== inHand ? 0.4 : 1;
var art = numbered && h.pageArt ? h.pageArt(m[2]) : null;
var py = 4;
if (art && art.width && art.height) {
var pl = A + 1.5, pw = Math.max(3, B - A - 3), ph = laneH - 8, tw = ph * art.width / art.height, sh = ph;
if (pw >= tw) {
var tx = pl + (pw - tw) / 2; tx -= Math.ceil((tx - pl) / tw) * tw;
x.save(); rr(pl, 4, pw, ph, 4); x.clip();
for (; tx < pl + pw; tx += tw) x.drawImage(art, tx, 4, tw, ph);
x.restore();
} else {
sh = pw * art.height / art.width; py = 4 + (ph - sh) / 2;
x.save(); rr(pl, py, pw, sh, Math.min(3, Math.max(0, (sh - 2 / dpr) / 2))); x.clip(); x.drawImage(art, pl, py, pw, sh); x.restore();
}
var fl = crisp(pl, dpr), ft = crisp(py, dpr), fh = crisp(py + sh, dpr) - ft;
rr(fl, ft, crisp(pl + pw, dpr) - fl, fh, Math.min(sh < ph ? 3 : 4, Math.max(0, (fh - 2 / dpr) / 2))); x.strokeStyle = ink; x.stroke();
drawn.art++; drawn.tile = +tw.toFixed(2);
} else {
x.fillStyle = numbered ? fill : m[3] ? laneInk(m[3], card, strong) : acc;
rr(A + (numbered ? 1.5 : 0), numbered ? 4 : 6, Math.max(3, B - A - (numbered ? 3 : 0)), laneH - (numbered ? 8 : 12), numbered ? 4 : 3);
x.fill();
}
drawn.marks.push([+A.toFixed(2), +B.toFixed(2), c2]);
lastX = B;
if (put && m[4] != null && put[m[4]] != null) stems.push(A);
if (picked != null && m[4] === picked) { x.globalAlpha = 1; rr(A - 1.5, 3.5, Math.max(3, B - A) + 3, laneH - 7, 4.5); x.strokeStyle = ink; x.lineWidth = 1.5; x.stroke(); x.lineWidth = 1; }
if (numbered && !c2 && (art ? pw >= tw : B - A > 18)) {
x.globalAlpha = 1; x.textBaseline = 'middle';
if (art) {
x.font = '650 10px ' + st.fontFamily;
var nb = x.measureText(String(m[2])).width + 8;
rr(A + 3.5, 6.5, nb, 13, 6.5); x.fillStyle = fill; x.fill();
x.fillStyle = '#fff'; x.fillText(String(m[2]), A + 7.5, 13.5);
} else {
x.font = '650 11px ' + st.fontFamily; x.fillStyle = '#fff'; x.fillText(String(m[2]), A + 6, laneH / 2 + 0.5);
}
}
}
x.restore();
x.globalAlpha = 1;
});
drawn.stems = stems.map(function (v) { return +v.toFixed(2); });
var lines = 0;
if (hl > 0) for (var k = 1; s0 + k * hl < s0 + Dd - 0.02 && lines < 64; k++) {
var rx = X(s0 + k * hl);
if (rx > w) break;
if (hl / view.span * w < 4) break;
x.strokeStyle = ink; x.globalAlpha = 0.8; x.setLineDash([3, 3]); x.lineWidth = 1.5;
x.beginPath(); x.moveTo(rx, 0); x.lineTo(rx, hh); x.stroke(); x.setLineDash([]); x.globalAlpha = 1; lines++;
drawn.lines.push(+rx.toFixed(2));
}
} else if (laneH > 0) {
x.setLineDash([4, 4]); rr(a0, 0.5, Math.max(40, w * 0.25), laneH - 1, 8); x.strokeStyle = line; x.stroke(); x.setLineDash([]);
}
x.lineWidth = 1;
rr(0.5, sTop + 0.5, w - 1, sH - 1, 10); x.fillStyle = card; x.fill(); x.strokeStyle = line; x.stroke();
x.save(); rr(0, sTop, w, sH, 10); x.clip();
x.fillStyle = acc; x.globalAlpha = 0.14; x.fillRect(X(s0), sTop, X(s1) - X(s0), sH); x.globalAlpha = 1;
var buf = h.buffer();
if (buf && (!peaks || peaks.buffer !== buf)) peaks = peaksOf(buf);
if (peaks && peaks.buffer === buf) {
var mid = sTop + sH / 2 + 3, room = sH / 2 - 10;
x.fillStyle = acc;
var sr = peaks.sr, spp = view.span / w * sr;
if (spp < WAVE_AT) wave(sr, spp, mid, room);
else {
drawn.song = 'loudness';
for (var px = 0; px < w; px += 2) {
var u0 = T(px), u1 = T(px + 2);
if (u1 < 0 || u0 > dur) continue;
var v = peakOf(peaks, Math.max(0, u0), Math.min(dur, u1)), hgt = Math.max(1, v * room), inside = u1 > s0 && u0 < s1;
x.globalAlpha = inside ? 1 : 0.3;
x.fillRect(px, mid - hgt, 1.5, hgt * 2);
}
}
x.globalAlpha = 1;
}
var tp = beat;
if (tp) {
var p = 60 / tp.bpm, ppb = p / view.span * w, k0 = Math.round((s0 - tp.phase) / p), nb = (h.tempo() || {}).bar === 3 ? 3 : 4;
for (var kb = Math.ceil((Math.max(0, view.v0) - tp.phase) / p); tp.phase + kb * p <= Math.min(dur, view.v0 + view.span); kb++) {
var bar = ((kb - k0) % nb + nb) % nb === 0;
if (ppb < 6 && !bar) continue;
if (ppb * nb < 6 && ((kb - k0) % (4 * nb) + 4 * nb) % (4 * nb)) continue;
x.fillStyle = ink; x.globalAlpha = (bar ? 0.9 : 0.75) * beatIn;
x.beginPath(); x.arc(X(tp.phase + kb * p), sTop + 8, bar ? 2.4 : 1.7, 0, 7); x.fill();
drawn.beats.push([+X(tp.phase + kb * p).toFixed(2), bar, +(tp.phase + kb * p).toFixed(4)]);
}
x.globalAlpha = 1;
}
if (xf > 0) {
var gx = X(s1 - xf), g = x.createLinearGradient(gx, 0, X(s1), 0);
g.addColorStop(0, 'rgba(124, 92, 255, 0)'); g.addColorStop(1, 'rgba(124, 92, 255, .38)');
x.fillStyle = g; x.fillRect(gx, sTop, X(s1) - gx, sH);
}
x.fillStyle = paper;
if (view.v0 < 0) { x.globalAlpha = 0.75; x.fillRect(0, sTop, X(0), sH); }
if (view.v0 + view.span > dur) { x.globalAlpha = 0.8; x.fillRect(X(dur), sTop, w - X(dur), sH); }
x.globalAlpha = 1;
x.restore();
x.fillStyle = acc;
drawn.edges = [s0, s1].map(function (s) {
var ln = edge(X(s), dpr, 0);
if (ln[0] + ln[1] > 0 && ln[0] < w) x.fillRect(ln[0], sTop, ln[1], sH);
return ln;
});
(drawn.stems || []).forEach(function (sx) {
var at = crisp(sx + 0.75, dpr);
x.globalAlpha = 1; x.setLineDash([]); x.strokeStyle = x.fillStyle = ink; x.lineWidth = 1.5;
x.beginPath(); x.moveTo(at, laneH - 1); x.lineTo(at, sTop + 8); x.stroke();
x.beginPath(); x.arc(at, sTop + 8, 4.5, 0, 7); x.fill(); x.lineWidth = 1;
});
words();
[[hs, s0], [he, s1]].forEach(function (e) {
if (!e[0]) return;
var at = X(e[1]);
e[0].style.transform = 'translateX(' + at.toFixed(2) + 'px)';
e[0].classList.toggle('off', at < -12 || at > w + 12);
});
if (nameEl) nameEl.style.transform = 'translateX(' + Math.max(0, Math.min((nameBox ? nameBox.clientWidth : w) - nameEl.offsetWidth, a0)).toFixed(2) + 'px)';
if (part && dur > 0) {
part.style.left = (s0 / dur * 100).toFixed(3) + '%';
part.style.width = 'max(4px, ' + (L / dur * 100).toFixed(3) + '%)';
}
}
function clock(s) {
var c = Math.round(s * 100), hu = c % 100, w = (c - hu) / 100;
return Math.floor(w / 60) + ':' + ('0' + (w % 60)).slice(-2) + '.' + ('0' + hu).slice(-2);
}
function nearer(hd, x) {
var o = hd === hs ? he : hd === he ? hs : null;
if (!o || o.classList.contains('off')) return hd;
var a = hd.getBoundingClientRect(), b = o.getBoundingClientRect();
return Math.abs(b.left + b.width / 2 - x) < Math.abs(a.left + a.width / 2 - x) ? o : hd;
}
function grab(e) {
if (!h.hasTrack() || !view) return null;
if (e.touches && e.touches.length > 1) return pinch(e);
var pt = EP.at(e), r = rect(), y = pt.clientY - r.top, hd = e.target.closest && e.target.closest('.mt-tl-handle');
if (!hd && y < laneH + GAP / 2) return holdLine(e, pt.clientX, pt.clientY);
if (hd) hd = nearer(hd, pt.clientX);
var touch = e.type === 'touchstart';
if (hd || !touch) e.preventDefault();
var g = { kind: hd ? 'end' : 'slide', which: hd ? hd.dataset.which : null, x: pt.clientX, y0: pt.clientY,
x0: pt.clientX, locked: !!hd || !touch, zone: 0, from: trim().start, off: focused() - view.v0 };
if (hd) {
hd.classList.add('dragging'); focus = hd.dataset.which;
var hb = hd.getBoundingClientRect();
g.dx = hb.left + hb.width / 2 - pt.clientX;
}
held = g;
root.classList.add('holding');
return {
move: function (cx, ev) {
g.x = cx;
if (!g.locked) {
var q = EP.at(ev), dx = cx - g.x0, dy = q.clientY - g.y0;
if (Math.abs(dy) > LOCK_PX && Math.abs(dy) > Math.abs(dx)) { g.dead = true; }
if (Math.abs(dx) > LOCK_PX && !g.dead) g.locked = true;
if (!g.locked) return;
}
if (g.dead) return;
if (ev && ev.cancelable && ev.type === 'touchmove') ev.preventDefault();
g.moved = true;
var w = width(), lx = cx - rect().left;
if (g.kind === 'end') {
g.zone = g.which === 'end' ? Math.max(0, Math.min(1, (lx - (w - ZONE)) / ZONE)) : Math.max(0, Math.min(1, (ZONE - lx) / ZONE));
g.side = g.which === 'end' ? 1 : -1;
if (mag > 1) {
var zr = Math.max(0, Math.min(1, (lx - (w - ZONE)) / ZONE)), zl = Math.max(0, Math.min(1, (ZONE - lx) / ZONE));
g.zone = Math.max(zr, zl); g.side = zr >= zl ? 1 : -1;
}
h.edge(g.which, T(Math.max(0, Math.min(w, lx + (g.dx || 0)))));
if (g.zone) request();
} else {
var t = trim(), len = t.end - t.start;
h.slide(Math.max(0, Math.min(t.duration - len, g.from - (cx - g.x0) / w * view.span)));
}
},
end: function () {
if (hd) hd.classList.remove('dragging');
held = null;
root.classList.remove('holding');
if (g.moved) h.letGo(g.kind, g.which, mag > 1);
draw();
}
};
}
var HAND = 20, SNAP = 9, THIN = 12;
function holdLine(e, cx, cy) {
if (!h.line || !h.line.on() || !lane) return null;
var r = rect(), x0 = cx - r.left, s0 = trim().start, best = null, far = HAND, per = h.line.perTurn();
lane.marks.forEach(function (m) {
if (m[4] == null || m[4] % per === 0) return;
var A = X(s0 + m[0]), B = Math.max(A + 3, X(s0 + m[1])), d = x0 < A ? A - x0 : x0 > B ? x0 - B : 0;
d += Math.abs((A + B) / 2 - x0) * 0.01;
if (d < far) { far = d; best = { n: m[4], x: A, w: B - A }; }
});
if (!best) return null;
var touch = e.type === 'touchstart', tapped = best.n, was = h.line.picked();
var kept = was != null && was % per && was !== best.n && best.w < THIN && lane.marks.filter(function (m) { return m[4] === was; })[0];
if (kept) {
var ka = X(s0 + kept[0]), kb = Math.max(ka + 3, X(s0 + kept[1]));
if (Math.max(ka - x0, x0 - kb, 0) < (touch ? HAND : 6)) best = { n: was, x: ka };
}
var g = { kind: 'line', n: best.n, dx: best.x - x0, x0: cx, y0: cy, locked: !touch, shown: !touch, dead: false };
if (!touch) e.preventDefault();
held = g;
root.classList.add('holding');
var rest = touch ? setTimeout(function () { if (held === g && !g.dead) { g.shown = true; tip(g.n); draw(); } }, 160) : 0;
if (g.shown) tip(g.n);
draw();
return {
move: function (mx, ev) {
if (!g.locked) {
var q = EP.at(ev), dx = Math.abs(mx - g.x0), dy = Math.abs(q.clientY - g.y0);
if (dy > LOCK_PX && dy > dx) { g.dead = true; g.shown = false; tip(null); draw(); }
if (dx > LOCK_PX && !g.dead) g.locked = g.shown = true;
if (!g.locked) return;
}
if (g.dead) return;
if (ev && ev.cancelable && ev.type === 'touchmove') ev.preventDefault();
if (!g.moved && Math.abs(mx - g.x0) < 3) return;
g.moved = true;
var t = T(mx - rect().left + g.dx) - trim().start, places = h.line.places(), px = view.span / Math.max(1, width()), near = SNAP * px;
(places || []).forEach(function (p) { if (Math.abs(p - t) < near) { near = Math.abs(p - t); g.on = p; } });
t = near < SNAP * px ? g.on : t;
h.line.put(g.n, Math.max(0.05, Math.min(laneTo - 0.05, t)));
tip(g.n);
},
end: function () {
clearTimeout(rest);
held = null;
root.classList.remove('holding');
tip(null);
if (!g.dead) h.line.pick(g.moved ? g.n : tapped);
if (g.moved) h.line.done();
draw();
}
};
}
var tipEl = null, tipCv = null, tipSay = null, tipN = null, tipOff = 0;
function tip(n, ms) {
clearTimeout(tipOff);
if (n == null) { if (tipEl) tipEl.classList.remove('on'); tipN = null; return; }
if (!tipEl) {
tipEl = document.createElement('span'); tipEl.className = 'mt-tl-held'; tipEl.setAttribute('aria-hidden', 'true');
tipCv = document.createElement('canvas'); tipSay = document.createElement('b');
tipEl.appendChild(tipCv); tipEl.appendChild(tipSay); stage.appendChild(tipEl);
}
if (n !== tipN) {
var a = h.line.art(n);
tipCv.width = a.width; tipCv.height = a.height; tipCv.style.width = a.width / 2 + 'px'; tipCv.style.height = a.height / 2 + 'px';
tipCv.getContext('2d').drawImage(a, 0, 0);
tipN = n;
}
laneNow();
var m = laneGoal && laneGoal.marks.filter(function (q) { return q[4] === n; })[0];
if (!m || !view) return;
tipSay.textContent = h.line.says(m[0]);
var half = tipCv.width / 4 + 6, at = X(trim().start + m[0]);
tipEl.style.left = Math.max(half, Math.min(width() - half, at)).toFixed(1) + 'px';
tipEl.classList.add('on');
if (ms) tipOff = setTimeout(function () { tip(null); }, ms);
}
function spread(ev) {
var a = ev.touches[0], b = ev.touches[1];
return [Math.max(20, Math.abs(a.clientX - b.clientX)), Math.max(20, Math.abs(a.clientY - b.clientY))];
}
function pinch(e) {
if (held) { held.dead = true; held = null; root.classList.remove('holding'); }
e.preventDefault();
var s0 = spread(e), i0 = MAGS.indexOf(mag), h0 = stage.getBoundingClientRect().height, axis = null;
return {
move: function (cx, ev) {
if (!ev || !ev.touches || ev.touches.length < 2) return;
if (ev.cancelable) ev.preventDefault();
var s = spread(ev), rx = s[0] / s0[0], ry = s[1] / s0[1];
if (!axis && (Math.abs(rx - 1) > 0.08 || Math.abs(ry - 1) > 0.08)) axis = Math.abs(rx - 1) >= Math.abs(ry - 1) ? 'x' : 'y';
if (axis === 'x') {
var i = Math.max(0, Math.min(MAGS.length - 1, i0 + Math.round(Math.log(rx) / Math.LN2)));
if (MAGS[i] !== mag) { mag = MAGS[i]; syncMag(); draw(); }
} else if (axis === 'y') tall(h0 * ry, false);
},
end: function () { draw(); }
};
}
if (D && stage) D.bind(stage, grab);
var wheelSum = 0, wheelAt = -1e9;
if (stage) stage.addEventListener('wheel', function (e) {
if (!e.ctrlKey || !h.hasTrack() || !view) return;
e.preventDefault();
if (e.timeStamp - wheelAt > 300) wheelSum = 0;
wheelAt = e.timeStamp;
wheelSum += e.deltaY * (e.deltaMode === 1 ? 16 : e.deltaMode === 2 ? 400 : 1);
if (Math.abs(wheelSum) >= WHEEL_STEP) { step(wheelSum < 0 ? 1 : -1); wheelSum = 0; }
}, { passive: false });
if (D && whole) D.bind(whole, function (e) {
if (!h.hasTrack()) return null;
e.preventDefault();
var g = { kind: 'slide', moved: false, x0: EP.at(e).clientX, off: view ? focused() - view.v0 : 0 };
held = g;
root.classList.add('holding');
function at(cx) {
var r = whole.getBoundingClientRect(), t = trim(), len = t.end - t.start;
return Math.max(0, Math.min(t.duration - len, (cx - r.left) / r.width * t.duration - len / 2));
}
h.jump(at(g.x0));
return {
move: function (cx) {
if (!g.moved && Math.abs(cx - g.x0) < 2) return;
g.moved = true;
h.slide(at(cx));
},
end: function () { held = null; root.classList.remove('holding'); if (g.moved) h.letGo('slide', null, mag > 1); draw(); }
};
});
function syncMag() {
var i = MAGS.indexOf(mag);
if (magVal) { var w = mag + '\u00d7'; if (magVal.textContent !== w) magVal.textContent = w; }
if (magOut) magOut.disabled = i <= 0 || !h.hasTrack();
if (magIn) magIn.disabled = i >= MAGS.length - 1 || !h.hasTrack();
}
function step(dir) {
var i = Math.max(0, Math.min(MAGS.length - 1, MAGS.indexOf(mag) + dir));
if (MAGS[i] === mag) return;
mag = MAGS[i];
syncMag();
draw();
}
[magOut, magIn].forEach(function (b) {
if (b) b.addEventListener('click', function () { if (!b.disabled) step(+b.dataset.mag); });
});
syncMag();
function base() {
if (!baseH && !stage.style.height) baseH = stage.getBoundingClientRect().height;
return baseH;
}
function heightNow() { return stage.getBoundingClientRect().height; }
function syncTall() {
if (!tallBtn) return;
var b = base(), on = b > 0 && (tallTo || heightNow()) > b + 0.5;
if (tallBtn.getAttribute('aria-pressed') !== String(on)) tallBtn.setAttribute('aria-pressed', String(on));
tallBtn.disabled = !h.hasTrack();
}
function tall(to, glide) {
var b = base();
if (!(b > 0)) return;
to = Math.round(Math.max(b, Math.min(TALLEST * b, to)));
if (tallRaf) global.cancelAnimationFrame(tallRaf);
var from = Math.round(heightNow()), D = glide && !h.still() ? TALL_MS : 0, start = null;
var anchor = glide && h.anchor ? h.anchor() : null;
tallTo = to;
syncTall();
function frameTall(now) {
tallRaf = 0;
if (start === null) start = now;
var f = D ? Math.min(1, (now - start) / D) : 1, e = 1 - Math.pow(1 - f, 3);
var hh = Math.round(from + (to - from) * e);
if (hh !== Math.round(heightNow())) {
var y0 = anchor && anchor.offsetParent !== null ? anchor.getBoundingClientRect().top : null, top0 = root.getBoundingClientRect().top;
stage.style.height = hh === b ? '' : hh + 'px';
if (y0 !== null) {
var dy = anchor.getBoundingClientRect().top - y0;
if (dy > 0) dy = Math.min(dy, Math.max(0, Math.floor(top0 - (h.ceiling ? h.ceiling() : 0) - 4)));
if (dy) global.scrollBy(0, dy);
}
}
if (f < 1) tallRaf = global.requestAnimationFrame(frameTall);
else { tallTo = 0; syncTall(); }
}
tallRaf = global.requestAnimationFrame(frameTall);
}
if (tallBtn) tallBtn.addEventListener('click', function () {
var b = base();
if (tallBtn.disabled || !(b > 0)) return;
tall((tallTo || heightNow()) > b + 0.5 ? b : 2 * b, true);
});
syncTall();
function playhead(t) {
if (!ph) return;
var w = width(), at = view && t != null ? X(t) : -1;
ph.hidden = !(at >= 0 && at <= w);
if (!ph.hidden) ph.style.transform = 'translateX(' + at.toFixed(2) + 'px)';
}
var lit = null;
function pulse(t, bar) {
if (!view || !stage) return;
var w = width(), at = X(t);
if (!(at >= -6 && at <= w + 6)) return;
if (!lit) { lit = document.createElement('span'); lit.className = 'mt-tl-lit'; lit.setAttribute('aria-hidden', 'true'); stage.appendChild(lit); }
lit.classList.toggle('bar', !!bar);
lit.style.left = at.toFixed(2) + 'px';
lit.style.top = (laneH + GAP + 8) + 'px';
if (lit.getAnimations) lit.getAnimations().forEach(function (a) { a.cancel(); });
var still = h.still && h.still();
if (lit.animate) {
lit.animate(still ? [{ opacity: 1 }, { opacity: 0 }]
: [{ opacity: 1, transform: 'scale(1.5)' }, { opacity: 0.85, offset: 0.6 }, { opacity: 0, transform: 'scale(1)' }],
{ duration: 450, easing: still ? 'linear' : 'cubic-bezier(.2, .8, .2, 1)' });
}
var was = root._lit;
root._lit = { n: (was ? was.n : 0) + 1, x: +at.toFixed(2), bar: !!bar, t: +t.toFixed(4), at: global.performance ? global.performance.now() : 0 };
}
if (global.ResizeObserver && stage) new global.ResizeObserver(function () { if (view) { words(); paint(); } else draw(); }).observe(stage);
if (global.matchMedia) {
var mq = global.matchMedia('(prefers-color-scheme: dark)');
if (mq.addEventListener) mq.addEventListener('change', draw);
}
if (global.MutationObserver) new MutationObserver(draw).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
return {
draw: function () { syncMag(); syncTall(); draw(); },
reset: function () { lane = laneGoal = null; view = null; mag = 1; focus = 'start'; beat = null; syncMag(); draw(); },
focus: function (which) { if ((which === 'start' || which === 'end') && which !== focus) { focus = which; draw(); } },
playhead: playhead,
pulse: pulse,
showLine: function (n) { if (h.line && h.line.on()) tip(n, 1400); },
seeLine: function (n) { seen = n; focus = 'line'; draw(); },
x: function (t) { return view ? X(t) : null; },
view: function () { return view ? { v0: view.v0, span: view.span } : null; },
held: function () { return held ? held.kind : null; },
peaks: function () { return peaks; }
};
}
global.SkriblMusicTimeline = { create: create, peaksOf: peaksOf, peakOf: peakOf, edge: edge };
})(window);

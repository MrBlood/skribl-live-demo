
(function () {
'use strict';
var MAX_HOLD = 8;
function holdOf(frame) {
var h = Math.round(Number(frame && frame.hold));
return (isFinite(h) && h >= 1) ? Math.min(h, MAX_HOLD) : 1;
}
function drawOf(frame) {
return !!(frame && frame.draw === true);
}
var DRAW_MIN = 320, DRAW_MAX = 8000;
var GAP_MAX = 250;
function playTimes(p) {
for (var t = [0], a = 0, i = 1, g; i < p.length; i++) t.push(a += (g = p[i].t - p[i - 1].t) > 0 ? Math.min(g, GAP_MAX) : 0);
if (!a) for (i = 1; i < p.length; i++) t[i] = i * 16;
return untie(t, p);
}
function untie(t, p) {
var o = !p, n = t.length, j = 0, k, m, s, q, T = function (i) { return o ? t[i].playT : t[i]; };
for (p = p || t; j < n; j = k + 1) {
for (k = j; k + 1 < n && T(k + 1) === T(j) && !p[k + 1].start;) k++;
m = k - j + 1;
s = j && m > 1 ? Math.min(T(j) - T(j - 1), 34) : 0;
for (q = 0; s > 0 && q < m; q++) o ? t[j + q].playT = T(k) - s + s * (q + 1) / m : t[j + q] = T(k) - s + s * (q + 1) / m;
}
return t;
}
var MAX_TURNS = 99, MAX_LAID = 200000;
function lay(tl, f) {
var at = f && f.at, ms = f && +f.ms, n = tl ? tl.length : 0, m = at ? at.length / 2 : 0, L = [], N, T, one, i, k, b, q, r, z = 0;
for (i = 0; i < n; i++) if (!tl[i].rc && (!i || tl[i].start)) L.push(i);
N = L.length;
if (!n || !(ms > 0) || (at && (!m || m % N || m / N > MAX_TURNS || (m > N && m / N * n > MAX_LAID)))) return tl;
q = tl[n - 1];
function rest() {
if (ms > q.playT) { tl.push({ x: q.x, y: q.y, color: q.color, size: q.size, pen: q.pen, i: q.i, playT: ms, rest: true }); tl.thru = true; }
return tl;
}
if (!at) return rest();
T = tl.map(function (p) { return p.playT; });
one = tl.slice();
function run(i, e, a, b, y, y1) {
for (; i <= e; i++) tl[z + i].playT = y + (T[b] > T[a] ? (y1 - y) * (T[i] - T[a]) / (T[b] - T[a]) : 0);
}
for (r = 0; r < m; r += N) {
if (r) {
(tl.turns = tl.turns || []).push({ i: tl.length, t: at[2 * r] });
tl.push({ x: q.x, y: q.y, color: q.color, size: q.size, i: q.i, playT: at[2 * r], rest: true, fresh: true });
z = tl.length;
one.forEach(function (p, j) {
var o = {}, w;
for (w in p) o[w] = p[w];
if (!j) o.start = true;
if (p.rc) o.rcPos = z + j;
tl.push(o);
});
}
for (k = 0; k < N; k++) {
for (b = (k + 1 < N ? L[k + 1] : n) - 1; one[b].rc;) b--;
run(L[k], b, L[k], b, at[2 * (r + k)], at[2 * (r + k) + 1]);
if (k + 1 < N) run(b + 1, L[k + 1] - 1, b, L[k + 1], at[2 * (r + k) + 1], at[2 * (r + k) + 2]);
}
for (i = b + 1; i < n; i++) tl[z + i].playT = at[2 * (r + N) - 1] + T[i] - T[b];
}
q = tl[tl.length - 1];
tl.follows = tl.thru = true;
return rest();
}
var AWAY = 400;
function ink(tl, ms) {
var a = 1;
(tl.turns || []).forEach(function (q) { if (q.t > ms && q.t - ms < AWAY) a = (q.t - ms) / AWAY; });
return a;
}
function turnAt(tl, i) {
var a = 0;
(tl.turns || []).forEach(function (q) { if (q.i < i) a = q.i; });
return a;
}
function songAt(b) {
var x = b.getChannelData(0), r = b.sampleRate, k = 0, all = 0, s = 0, e = 0, i, w;
if (b.duration < 20) return 0;
for (i = 1; i < r / 4; i++) if (Math.abs(x[i]) > Math.abs(x[k])) k = i;
for (i = 0; i < k + r / 4; i++) {
all += x[i] * x[i];
w = (i - k) / r * 1000;
if (Math.abs(w) < 1) s += x[i] * (w = Math.pow(Math.cos(Math.PI / 2 * w), 2) * Math.cos(6 * Math.PI * w)), e += w * w;
}
return s * s > e * all / 2 ? k / r + 0.4 : 0;
}
function spanMs(frame) {
var p = frame && frame.strokes;
if (!p || p.length < 2) return DRAW_MIN;
return Math.max(DRAW_MIN, Math.min(DRAW_MAX, playTimes(p)[p.length - 1]));
}
function pageMs(frame, fps) {
if (drawOf(frame)) return spanMs(frame);
return (1000 / fpsOf(fps)) * holdOf(frame);
}
function msTable(frames, fps) {
var out = [], i, n = frames && frames.length ? frames.length : 0;
for (i = 0; i < n; i++) out.push(pageMs(frames[i], fps));
return out;
}
function dueCount(frame, prog) {
var p = frame && frame.strokes, q = Number(prog), n = 0;
if (!p || !p.length || !(q > 0)) return 0;
if (q >= 1) return p.length;
var t = playTimes(p), due = q * t[p.length - 1];
while (n < p.length && t[n] <= due) n++;
return n;
}
var MAX_LOOP_TIMES = 8, LOOP_MS_MIN = 500, LOOP_MS_MAX = 30000;
var LOOP_KINDS = { times: [2, MAX_LOOP_TIMES], ms: [LOOP_MS_MIN, LOOP_MS_MAX], forever: 0 };
function isInt(v) { return typeof v === 'number' && v === Math.floor(v); }
function loopOf(raw, n) {
if (!raw || typeof raw !== 'object' || !(n > 0)) return null;
var from = raw.from, to = raw.to, kind = null, k, v, b;
if (!isInt(from) || !isInt(to) || from < 0 || to < from || to >= n) return null;
for (k in raw) {
if (!Object.prototype.hasOwnProperty.call(raw, k) || k === 'from' || k === 'to') continue;
if (kind || !Object.prototype.hasOwnProperty.call(LOOP_KINDS, k)) return null;
kind = k;
}
if (!kind) return null;
v = raw[kind]; b = LOOP_KINDS[kind];
if (b ? !(isInt(v) && v >= b[0] && v <= b[1]) : v !== true) return null;
var out = { from: from, to: to }; out[kind] = v;
return out;
}
function underOf(raw, n) {
if (!raw || typeof raw !== 'object' || !(n > 0)) return null;
for (var k in raw) {
if (Object.prototype.hasOwnProperty.call(raw, k) && k !== 'page' && k !== 'from' && k !== 'to') return null;
}
var p = raw.page, a = raw.from, b = raw.to;
if (!isInt(p) || !isInt(a) || !isInt(b) || p < 0 || p >= n || a < 0 || b < a || b >= n) return null;
if (p >= a && p <= b) return null;
return { page: p, from: a, to: b };
}
function posterOf(frames, raw) {
var u = underOf(raw, frames.length), ink = function (f) { return f && f.strokes && f.strokes.length; };
var k = u ? frames.slice(u.from, u.to + 1).findIndex(ink) : -1;
if (k >= 0) return u.from + k;
k = frames.findIndex(ink);
return k < 0 ? 0 : k;
}
function plan(frames, fps, rawLoop) {
var ms = msTable(frames, fps), n = ms.length, lp = loopOf(rawLoop, n);
var slots = [], i, r;
if (!lp) { for (i = 0; i < n; i++) slots.push(i); }
else {
var stretch = 0;
for (i = lp.from; i <= lp.to; i++) stretch += ms[i];
var reps = lp.forever ? 1 : lp.times ? lp.times
: Math.max(1, Math.round(lp.ms / Math.max(1, stretch)));
for (i = 0; i < lp.from; i++) slots.push(i);
for (r = 0; r < reps; r++) for (i = lp.from; i <= lp.to; i++) slots.push(i);
if (!lp.forever) for (i = lp.to + 1; i < n; i++) slots.push(i);
}
var starts = [], acc = 0;
for (i = 0; i < slots.length; i++) { starts.push(acc); acc += ms[slots[i]]; }
var introMs = 0;
if (lp) for (i = 0; i < lp.from; i++) introMs += ms[i];
return { ms: ms, loop: lp, slots: slots, starts: starts, cycle: Math.max(1, acc),
forever: !!(lp && lp.forever), introMs: introMs,
stretchMs: Math.max(1, acc - introMs) };
}
function wrapMs(p, elapsedMs) {
var e = Number(elapsedMs);
if (!(e >= 0)) e = 0;
if (p.forever && e >= p.introMs) return p.introMs + ((e - p.introMs) % p.stretchMs);
return e % p.cycle;
}
function slotAt(p, t) {
var lo = 0, hi = p.slots.length - 1;
while (lo < hi) { var mid = (lo + hi + 1) >> 1; if (p.starts[mid] <= t) lo = mid; else hi = mid - 1; }
return lo;
}
function displayAt(p, frames, elapsedMs, last) {
var t = wrapMs(p, elapsedMs), s = slotAt(p, t), i = p.slots[s] | 0;
if (last && last.slot !== s && last.slot >= 0 && last.progress < 1
&& drawOf(frames && frames[last.index])) {
return { slot: last.slot, index: last.index, progress: 1 };
}
var prog = 0;
if (drawOf(frames && frames[i])) {
var into = t - p.starts[s], span = p.ms[i] || 1;
prog = into > 0 ? Math.max(0, Math.min(1, into / span)) : 0;
}
return { slot: s, index: i, progress: prog };
}
function fpsOf(fps) {
var f = Number(fps);
return (isFinite(f) && f > 0) ? f : 12;
}
function songClock() {
var a = null, last = 0, free = 0;
return {
began: function (c, ms, rate, t) { a = c ? { c: c, t: t || c.currentTime, ms: ms, rate: rate, wait: true, lead: 0 } : null; last = free = ms; },
ended: function () { a = null; },
when: function (ms) { return a ? a.t + (ms - a.ms) / 1000 / a.rate : 0; },
at: function (wall) {
free += wall - last;
if (a && a.c.state === 'running') a.on = true;
if (!a || !a.on) return (last = free = wall);
var heard = a.c.currentTime - a.t - (a.c.baseLatency || 0) - (a.c.outputLatency || 0),
s = a.ms + Math.max(0, heard) * 1000 * a.rate, k = a.rate;
if (a.gone != null) {
if (s > a.gone) { a.ms += wall - s; a.gone = null; }
return (last = free = wall);
}
if (a.wait) {
if (s > last) { a.wait = false; a.lead = 0; return (last = free = s); }
if (free - last > 1000 * k) { a.gone = s; return (last = free = free - 1000 * k); }
return last;
}
var g = wall - s, d = wall - last;
if (g > 50 * k) { a.wait = true; return last; }
a.lead = Math.min(g, a.lead + k);
return (last = free = wall - Math.max(-d, Math.min(d, a.lead)) / 10);
}
};
}
var api = {
MAX_HOLD: MAX_HOLD,
holdOf: holdOf,
DRAW_MIN: DRAW_MIN,
DRAW_MAX: DRAW_MAX,
drawOf: drawOf,
spanMs: spanMs,
pageMs: pageMs,
msTable: msTable,
dueCount: dueCount,
MAX_LOOP_TIMES: MAX_LOOP_TIMES,
loopOf: loopOf,
underOf: underOf,
posterOf: posterOf,
plan: plan,
wrapMs: wrapMs,
displayAt: displayAt,
untie: untie,
lay: lay,
ink: ink,
turnAt: turnAt,
MAX_TURNS: MAX_TURNS,
MAX_LAID: MAX_LAID,
songAt: songAt,
songClock: songClock
};
if (typeof window !== 'undefined') window.SkriblHold = api;
if (typeof module !== 'undefined' && module.exports) module.exports = api;
})();

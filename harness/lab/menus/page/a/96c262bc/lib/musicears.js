
(function (global) {
'use strict';
var N = 1024, HOP = 256, EDGE_HZ = 150;
var MAX_SECONDS = 120;
var SLICE_MS = 8;
var LAG = -0.22;
var SURE = 3.5, HITS = 0.5, MIN_HITS = 8;
var WIDE = 64;
var COUNTS = [4, 8, 16, 32];
var THREE_AT = 0.6, THREE_OVER = 2;
var SIX_OVER = 1.5;
var TIE = 0.03;
function makeFFT(n) {
var bits = Math.round(Math.log(n) / Math.LN2), rev = new Uint32Array(n), i, b;
for (i = 0; i < n; i++) { var r = 0; for (b = 0; b < bits; b++) r |= ((i >> b) & 1) << (bits - 1 - b); rev[i] = r; }
var cs = new Float64Array(n / 2), sn = new Float64Array(n / 2);
for (i = 0; i < n / 2; i++) { cs[i] = Math.cos(2 * Math.PI * i / n); sn[i] = -Math.sin(2 * Math.PI * i / n); }
return function (re, im) {
var i, j, t;
for (i = 0; i < n; i++) { j = rev[i]; if (j > i) { t = re[i]; re[i] = re[j]; re[j] = t; t = im[i]; im[i] = im[j]; im[j] = t; } }
for (var size = 2; size <= n; size <<= 1) {
var half = size >> 1, step = n / size;
for (var s0 = 0; s0 < n; s0 += size) {
for (var k = 0; k < half; k++) {
var wr = cs[k * step], wi = sn[k * step], a = s0 + k, c = a + half;
var xr = re[c] * wr - im[c] * wi, xi = re[c] * wi + im[c] * wr;
re[c] = re[a] - xr; im[c] = im[a] - xi; re[a] += xr; im[a] += xi;
}
}
}
};
}
function mono(channels, rate) {
var r = Math.max(1, rate / 22050), len = Math.min(channels[0].length, Math.round(MAX_SECONDS * rate));
var y = new Float32Array(Math.floor(len / r)), nc = channels.length;
for (var i = 0; i < y.length; i++) {
var a = i * r, b = a + r, j0 = Math.floor(a), j1 = Math.min(len, Math.ceil(b)), s = 0;
for (var c = 0; c < nc; c++) {
var ch = channels[c];
for (var j = j0; j < j1; j++) s += (Math.min(j + 1, b) - Math.max(j, a)) * ch[j];
}
y[i] = s / (r * nc);
}
return { x: y, rate: r > 1 ? 22050 : rate };
}
function framer(x, rate) {
var fft = makeFFT(N), win = new Float64Array(N), i, k;
for (i = 0; i < N; i++) win[i] = 0.5 - 0.5 * Math.cos(2 * Math.PI * i / N);
var nF = Math.floor(x.length / HOP) + 1, bins = N / 2;
var F = { n: nF, hop: HOP / rate, lag: LAG * N / rate, flux: new Float32Array(nF), low: new Float32Array(nF), rms: new Float32Array(nF),
wide: new Uint16Array(nF), bands: new Float32Array(nF * 12), chroma: new Float32Array(nF * 12) };
var lowBin = Math.max(1, Math.round(EDGE_HZ * N / rate));
var bandOf = new Int8Array(bins), pcOf = new Int8Array(bins);
for (k = 0; k < bins; k++) {
var f = k * rate / N;
bandOf[k] = f < 40 ? -1 : Math.min(11, Math.floor(12 * Math.log(f / 40) / Math.log(8000 / 40)));
pcOf[k] = f < 65 || f > 2100 ? -1 : ((Math.round(12 * Math.log(f / 261.6256) / Math.LN2) % 12) + 12) % 12;
}
var re = new Float64Array(N), im = new Float64Array(N), prev = new Float64Array(bins), cur = new Float64Array(bins);
var lin = new Float64Array(lowBin + 1), n = 0;
F.step = function (budget) {
var t0 = Date.now();
while (n < nF) {
var c0 = n * HOP - N / 2, e = 0, j;
for (j = 0; j < N; j++) { var v = x[c0 + j] || 0; re[j] = v * win[j]; im[j] = 0; e += v * v; }
F.rms[n] = Math.sqrt(e / N);
fft(re, im);
var fl = 0, lw = 0, wd = 0;
for (k = 1; k < bins; k++) {
var m = Math.sqrt(re[k] * re[k] + im[k] * im[k]);
cur[k] = Math.log(1 + 10 * m);
var d = cur[k] - prev[k];
if (d > 0) { fl += d; if (d > 0.3) wd++; }
if (k <= lowBin) { if (m > lin[k]) lw += m - lin[k]; lin[k] = m; }
if (bandOf[k] >= 0) F.bands[n * 12 + bandOf[k]] += m * m;
if (pcOf[k] >= 0) F.chroma[n * 12 + pcOf[k]] += m;
}
for (k = 0; k < 12; k++) F.bands[n * 12 + k] = Math.log(1e-6 + F.bands[n * 12 + k]);
F.flux[n] = fl; F.low[n] = lw; F.wide[n] = wd;
var t = prev; prev = cur; cur = t;
n++;
if (budget && (n & 15) === 0 && Date.now() - t0 >= budget) break;
}
return n >= nF;
};
return F;
}
function onsets(fl, hop) {
var w = Math.round(0.25 / hop), edge = Math.round(0.3 / hop), n = fl.length, i;
var raw = new Float32Array(n), o = new Float32Array(n), c = new Float64Array(n + 1);
for (i = 0; i < n; i++) c[i + 1] = c[i] + fl[i];
for (i = edge; i < n - edge; i++) {
var a = Math.max(0, i - w), b = Math.min(n, i + w + 1);
raw[i] = Math.max(0, fl[i] - (c[b] - c[a]) / (b - a));
}
var pos = [];
for (i = 0; i < n; i++) if (raw[i] > 0) pos.push(raw[i]);
pos.sort(function (x, y) { return x - y; });
var cap = pos.length ? pos[Math.min(pos.length - 1, Math.floor(pos.length * 0.98))] : 0, s = 0;
for (i = 0; i < n; i++) { o[i] = Math.min(raw[i], cap); s += o[i]; }
var mean = s / n;
if (mean > 0) for (i = 0; i < n; i++) o[i] /= mean;
return { raw: raw, o: o };
}
function circle(o, hop, bpm) {
var P = 60 / bpm / hop, H = new Float64Array(96), tot = 0, n, i;
for (n = 0; n < o.length; n++) {
if (!o[n]) continue;
var ph = n / P; ph -= Math.floor(ph);
var x = ph * 96, i0 = Math.floor(x) % 96, fr = x - Math.floor(x);
H[i0] += o[n] * (1 - fr); H[(i0 + 1) % 96] += o[n] * fr; tot += o[n];
}
var best = 0, at = 0, S = new Float64Array(96);
for (i = 0; i < 96; i++) {
S[i] = 0.25 * H[(i + 95) % 96] + 0.5 * H[i] + 0.25 * H[(i + 1) % 96];
if (S[i] > best) { best = S[i]; at = i; }
}
var l = S[(at + 95) % 96], r = S[(at + 1) % 96], den = l - 2 * best + r;
var off = den < 0 ? 0.5 * (l - r) / den : 0;
return { peak: tot ? best / (tot / 96) : 0, phase: ((at + off) / 96 + 1) % 1 * P * hop };
}
function refine(o, hop, bpm, spread) {
var top = { peak: -1 }, q, c, steps = [[bpm * (1 - spread), bpm * (1 + spread), 0.1], [0, 0, 0.01], [0, 0, 0.001]];
for (var s = 0; s < steps.length; s++) {
var lo = s ? top.bpm - steps[s - 1][2] : steps[0][0], hi = s ? top.bpm + steps[s - 1][2] : steps[0][1];
for (q = lo; q <= hi + 1e-9; q += steps[s][2]) { c = circle(o, hop, q); if (c.peak > top.peak) top = { bpm: q, peak: c.peak, phase: c.phase }; }
}
return top;
}
function tempoOf(o, hop) {
var lo = Math.floor(60 / 240 / hop), hi = Math.ceil(60 / 40 / hop), ac = [], best = -1, bl = lo, l, n;
for (l = lo; l <= hi; l++) {
var s = 0;
for (n = 0; n + l < o.length; n++) s += o[n] * o[n + l];
s /= Math.max(1, o.length - l);
var w = Math.exp(-0.5 * Math.pow(Math.log(60 / (l * hop) / 120) / Math.LN2 / 0.9, 2));
ac.push(s);
if (s * w > best) { best = s * w; bl = l; }
}
var i = bl - lo, a = ac[i - 1], b = ac[i], c = ac[i + 1];
var off = (a != null && c != null && a - 2 * b + c < 0) ? 0.5 * (a - c) / (a - 2 * b + c) : 0;
return whole(o, hop, refine(o, hop, 60 / ((bl + off) * hop), 0.03));
}
function whole(o, hop, top) {
var w = Math.round(top.bpm), cw = circle(o, hop, w);
return Math.abs(w - top.bpm) < 0.06 && cw.peak >= top.peak * 0.99 ? { bpm: w, peak: cw.peak, phase: cw.phase } : top;
}
function unit(v) { var s = 0, i; for (i = 0; i < v.length; i++) s += v[i] * v[i]; s = Math.sqrt(s) || 1; for (i = 0; i < v.length; i++) v[i] /= s; return v; }
function dot(a, b) { var s = 0; for (var i = 0; i < a.length; i++) s += a[i] * b[i]; return s; }
function beatsOn(H, g, t0, t1) {
var F = H.F, hop = H.hop, p = g.period, out = [], k, n;
var t = g.phase + Math.ceil((t0 - g.phase) / p - 1e-9) * p;
for (; t + p <= t1 + 1e-6; t += p) {
var a = Math.max(0, Math.round(t / hop)), b = Math.min(F.n, Math.round((t + p) / hop));
var bands = new Float64Array(12), ch = new Float64Array(12);
for (n = a; n < b; n++) for (k = 0; k < 12; k++) { bands[k] += F.bands[n * 12 + k]; ch[k] += F.chroma[n * 12 + k]; }
var cnt = Math.max(1, b - a);
for (k = 0; k < 12; k++) bands[k] = (bands[k] / cnt - H.mu[k]) / H.sd[k];
var kick = 0;
for (n = Math.max(0, a - 2); n <= Math.min(F.n - 1, a + 2); n++) kick = Math.max(kick, F.low[n]);
out.push({ t: t, z: bands, chroma: unit(ch), kick: kick });
}
return out;
}
function scores(B) {
var km = 0, s = [], j;
for (j = 0; j < B.length; j++) km += B[j].kick / B.length;
km = km || 1;
for (j = 1; j < B.length; j++) s.push(B[j].kick / km + 4 * (1 - dot(B[j - 1].chroma, B[j].chroma)));
return s;
}
function barOf(B, m) {
var s = scores(B), sc = [], cn = [], j, bar = 0;
for (j = 0; j < m; j++) { sc.push(0); cn.push(0); }
for (j = 1; j < B.length; j++) { sc[j % m] += s[j - 1]; cn[j % m]++; }
for (j = 1; j < m; j++) if (sc[j] / (cn[j] || 1) > sc[bar] / (cn[bar] || 1)) bar = j;
return bar;
}
function gather(s, m) {
var sum = [], cn = [], n = s.length, all = 0, sq = 0, j;
for (j = 0; j < m; j++) { sum.push(0); cn.push(0); }
for (j = 0; j < n; j++) { sum[(j + 1) % m] += s[j]; cn[(j + 1) % m]++; all += s[j]; sq += s[j] * s[j]; }
var mean = all / n, sd = Math.sqrt(Math.max(1e-12, sq / n - mean * mean)), top = -Infinity, at = 0, rest = 0, rn = 0;
for (j = 0; j < m; j++) if (cn[j] && sum[j] / cn[j] > top) { top = sum[j] / cn[j]; at = j; }
for (j = 0; j < m; j++) if (j !== at) { rest += sum[j]; rn += cn[j]; }
return (top - rest / (rn || 1)) / sd;
}
function meterOf(H) {
var d = H.duration, g3 = 0, g4 = 0, g6 = 0, n = 0;
for (var w0 = 0; w0 + 8 <= d; w0 += 8) {
var w1 = Math.min(d, w0 + 16), g = local(H, w0, w1);
if (!(g.sure >= SURE)) continue;
var B = beatsOn(H, g, w0, w1);
if (B.length < 13) continue;
var s = scores(B);
g3 += gather(s, 3) * s.length; g4 += gather(s, 4) * s.length; g6 += gather(s, 6) * s.length; n += s.length;
}
var G = H.gathers = { three: n ? g3 / n : 0, four: n ? g4 / n : 0, six: n ? g6 / n : 0 };
var over = function (g) { return g >= THREE_AT && g >= THREE_OVER * G.four; };
if (over(G.six) && G.six >= SIX_OVER * G.three) return 6;
return over(G.three) ? 3 : 4;
}
function peaksOf(x) {
var v = [];
for (var n = 1; n < x.length - 1; n++) if (x[n] > 0 && x[n] >= x[n - 1] && x[n] >= x[n + 1]) v.push(x[n]);
return v.sort(function (a, b) { return b - a; });
}
function midTop(v, k) { var top = v.slice(0, Math.max(1, k)); return top[Math.floor(top.length / 2)] || 0; }
function played(H, at) {
var F = H.F, out = [];
for (var t = H.phase + H.lag; t + at * H.period < H.duration; t += H.period) {
var c = Math.round(t / H.hop);
if (c >= 0 && c < F.n && F.rms[c] >= 0.25 * H.loud) out.push(Math.round((t + at * H.period) / H.hop));
}
return out;
}
function hitAt(H, c, floor, kick) {
var raw = H.raw, low = H.low, F = H.F, reach = Math.ceil(0.035 / H.hop);
for (var m = Math.max(1, c - reach); m <= Math.min(raw.length - 2, c + reach); m++) {
if (raw[m] >= floor && raw[m] >= raw[m - 1] && raw[m] >= raw[m + 1]
&& Math.max(F.wide[m - 1], F.wide[m], F.wide[m + 1]) >= WIDE) return true;
if (low[m] > 0 && low[m] >= kick && low[m] >= low[m - 1] && low[m] >= low[m + 1]) return true;
}
return false;
}
function hitsOf(H, at) {
var beats = played(H, 0), n = beats.length, pts = at ? played(H, at) : beats;
var floor = Math.max(1, 0.25 * midTop(H.peaks, n)), kick = Math.max(20 * H.loud, 0.5 * midTop(H.lowPeaks, Math.floor(n / 4)));
return { hits: pts.filter(function (c) { return hitAt(H, c, floor, kick); }).length, beats: pts.length };
}
function beat(H, T) {
var p = 60 / T.bpm, hb;
H.bpm = T.bpm; H.period = p; H.phase = ((T.phase - H.lag) % p + p) % p; H.sure = T.peak;
hb = hitsOf(H, 0); H.hits = hb.hits; H.beatsPlayed = hb.beats;
}
function finish(F, duration) {
var hop = F.hop, k, n, on = onsets(F.flux, hop), low = onsets(F.low, hop).raw, T = tempoOf(on.o, hop);
var mu = new Float64Array(12), sd = new Float64Array(12);
for (n = 0; n < F.n; n++) for (k = 0; k < 12; k++) mu[k] += F.bands[n * 12 + k] / F.n;
for (n = 0; n < F.n; n++) for (k = 0; k < 12; k++) sd[k] += Math.pow(F.bands[n * 12 + k] - mu[k], 2) / F.n;
for (k = 0; k < 12; k++) sd[k] = Math.sqrt(sd[k]) || 1;
var loud = Array.prototype.slice.call(F.rms).sort(function (a, b) { return a - b; });
var H = { F: F, o: on.o, raw: on.raw, low: low, peaks: peaksOf(on.raw), lowPeaks: peaksOf(low), hop: hop, lag: F.lag,
mu: mu, sd: sd, duration: Math.min(duration, F.n * hop), loud: loud[Math.floor(loud.length * 0.9)] || 0 };
beat(H, T);
var was = T;
if (H.bpm < 120 / Math.SQRT2 && steady(H)) {
var hm = hitsOf(H, 0.5);
if (hm.hits >= HITS * hm.beats) {
var c2 = circle(H.o, hop, 2 * T.bpm), T2 = whole(H.o, hop, { bpm: 2 * T.bpm, peak: c2.peak, phase: c2.phase });
beat(H, T2);
if (!steady(H)) beat(H, T); else was = T2;
}
}
H.bar = meterOf(H);
if (H.bar === 6) {
var half = H.bpm / 2, c3 = half >= 40 ? circle(H.o, hop, half) : null;
if (c3) beat(H, whole(H.o, hop, { bpm: half, peak: c3.peak, phase: c3.phase }));
if (c3 && steady(H) && meterOf(H) === 3) H.bar = 3;
else { beat(H, was); meterOf(H); H.bar = 4; }
}
return H;
}
function steady(H) {
return !!H && H.sure >= SURE && H.hits >= MIN_HITS && H.hits >= HITS * H.beatsPlayed;
}
function hear(samples, rate) {
var m = mono([samples], rate), F = framer(m.x, m.rate);
F.step(0);
return finish(F, samples.length / rate);
}
var SELF = typeof document !== 'undefined' && document.currentScript ? document.currentScript.src : null;
function listen(buffer, done) {
var stopped = false, began = Date.now(), w = null, here = null, c;
var len = Math.min(buffer.length, Math.round(MAX_SECONDS * buffer.sampleRate));
function fallback() { if (w) { w.terminate(); w = null; } if (!stopped && !here) here = listenHere(buffer, done, began); }
try { if (SELF && typeof global.Worker === 'function') w = new global.Worker(SELF); } catch (e) { w = null; }
if (!w) return listenHere(buffer, done, began);
w.onmessage = function (e) {
var H = e.data && e.data.H;
w.terminate(); w = null;
if (stopped) return;
if (!H) { fallback(); return; }
H.ms = Date.now() - began;
done(H);
};
w.onerror = function (e) { if (e && e.preventDefault) e.preventDefault(); fallback(); };
var chans = [];
for (c = 0; c < buffer.numberOfChannels; c++) chans.push(buffer.getChannelData(c).slice(0, len));
try {
w.postMessage({ chans: chans, rate: buffer.sampleRate, duration: buffer.duration }, chans.map(function (x) { return x.buffer; }));
} catch (e) { fallback(); }
return { cancel: function () { stopped = true; if (w) { w.terminate(); w = null; } if (here) here.cancel(); } };
}
function listenHere(buffer, done, began) {
var stopped = false, chans = [], c;
for (c = 0; c < buffer.numberOfChannels; c++) chans.push(buffer.getChannelData(c));
var m = mono(chans, buffer.sampleRate), F = framer(m.x, m.rate);
function go() {
if (stopped) return;
if (!F.step(SLICE_MS)) { setTimeout(go, 0); return; }
var H = finish(F, buffer.duration);
H.ms = Date.now() - began;
if (!stopped) done(H);
}
setTimeout(go, 0);
return { cancel: function () { stopped = true; } };
}
if (typeof document === 'undefined' && typeof global.importScripts === 'function') {
global.onmessage = function (e) {
var d = e.data, m = mono(d.chans, d.rate), F = framer(m.x, m.rate);
F.step(0);
var H = finish(F, d.duration);
delete F.step;
if (steady(H)) warm(H);
global.postMessage({ H: H });
};
}
function local(H, t0, t1) {
var a = Math.max(0, Math.floor(t0 / H.hop)), b = Math.min(H.o.length, Math.ceil(t1 / H.hop));
var key = a + ':' + b + ':' + H.bpm, memo = H.stretches || (H.stretches = {});
if (memo[key]) return memo[key];
var top = refine(H.o.subarray(a, b), H.hop, H.bpm, 0.04), p = 60 / top.bpm, ph = a * H.hop + top.phase - H.lag;
return (memo[key] = { bpm: top.bpm, period: p, phase: ((ph % p) + p) % p, sure: top.peak });
}
function warm(H) {
for (var w0 = 0; w0 < H.duration; w0 += 4) {
var w1 = Math.min(H.duration, w0 + 24);
if (w1 - w0 < 6) break;
local(H, w0, w1);
}
}
function alike(B, i, j, n) {
var s = 0;
for (var q = 0; q < n; q++) {
var a = B[i + q], b = B[j + q];
if (!a || !b) return null;
var d = 0;
for (var k = 0; k < 12; k++) d += Math.pow(a.z[k] - b.z[k], 2);
s += 0.5 * dot(a.chroma, b.chroma) + 0.5 * Math.exp(-d / 12 / 0.5);
}
return s / n;
}
function overlay(H, s, L) {
var o = H.o, hop = H.hop, sum = 0;
for (var x = -0.6; x <= 0.6; x += hop) {
var a = (s + x) / hop, b = (s + L + x) / hop, ia = Math.floor(a), ib = Math.floor(b);
if (ia < 0 || ib + 1 >= o.length) continue;
sum += (o[ia] + (a - ia) * (o[ia + 1] - o[ia])) * (o[ib] + (b - ib) * (o[ib + 1] - o[ib]));
}
return sum;
}
function pick(H, o) {
if (!steady(H)) return null;
var fade = Math.max(0, o.fadeMs || 0) / 1000, all = [], k = 0, d = Math.min(o.duration, H.duration);
var m = o.bar === 3 || o.bar === 4 ? o.bar : H.bar || 4;
COUNTS.forEach(function (c4) {
var c = c4 / 4 * m;
var sel = c * H.period + fade;
if (sel > o.maxLoop + 1e-6 || sel < o.minLoop || sel > d) return;
if (!k || Math.abs(c * H.period - o.target) < Math.abs(k * H.period - o.target)) k = c;
});
if (!k) return null;
var span = k * H.period + fade, W = Math.max(24, span + 8), same = H.period / 4;
var lo = o.from != null ? o.from - same : -Infinity, hi = o.to != null ? o.to + same : Infinity;
for (var w0 = 0; w0 < d && w0 <= hi; w0 += 4) {
var w1 = Math.min(d, w0 + W);
if (w1 - w0 < span + 2) break;
if (w1 < lo) continue;
var g = local(H, w0, w1);
if (!(g.sure >= SURE)) continue;
var B = beatsOn(H, g, w0, w1), bar = barOf(B, m), p = g.period;
for (var i = 0; i < B.length; i++) {
if ((i - bar) % m !== 0) continue;
var s = B[i].t;
if (s + k * p + fade > d - 0.05 || i + k + 2 > B.length) break;
if (s < lo || s > hi) continue;
var post = alike(B, i, i + k, 2), pre = i >= 2 ? alike(B, i - 2, i + k - 2, 2) : null;
all.push({ start: s, beats: k, join: Math.max(post == null ? 0 : post, pre == null ? 0 : pre), bpm: g.bpm });
}
}
if (!all.length) return null;
var J = Math.max.apply(null, all.map(function (c) { return c.join; }));
var by = o.near == null ? function (c) { return c.start; } : function (c) { return Math.abs(c.start - o.near); };
var best = all.filter(function (c) { return c.join >= J - TIE; }).sort(function (a, b) { return by(a) - by(b); })[0];
var start = Math.max(0, o.near != null && Math.abs(best.start - o.near) <= same ? o.near : best.start);
var L0 = 60 / best.bpm * best.beats, L = L0, top = -1;
for (var dL = -0.03; dL <= 0.03 + 1e-9; dL += 0.0005) { var v = overlay(H, start, L0 + dL); if (v > top) { top = v; L = L0 + dL; } }
var end = start + L + fade;
if (end > d) return null;
return { start: start, end: end, beats: best.beats, bar: m, heard: L, bpm: 60 * best.beats / L, phase: start, join: best.join };
}
global.SkriblEars = { listen: listen, hear: hear, pick: pick, steady: steady, COUNTS: COUNTS, MAX_SECONDS: MAX_SECONDS };
}(typeof window !== 'undefined' ? window : globalThis));

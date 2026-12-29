
(function (global) {
'use strict';
function downmixToMono(channels, frames) {
var n = channels.length;
if (n === 1) return channels[0];
var out = new Float32Array(frames);
for (var i = 0; i < frames; i++) {
var sum = 0;
for (var c = 0; c < n; c++) sum += channels[c][i] || 0;
out[i] = sum / n;
}
return out;
}
function buildPostedLoopWav(state) {
var AL = global.SkriblAudioLoop;
var lc = AL.loopChannels(state);
if (!lc) return null;
var mono = downmixToMono(lc.channels, lc.frames);
return { dataUrl: AL.encodeWavFromChannels([mono], lc.sampleRate),
duration: mono.length / lc.sampleRate };
}
var MARK = 0.1, FROM = 0.4, EDGE = 0.1, BITS = 128000;
var MOST = 12000000;
var ANYWHERE = /^data:audio\/(mpeg|mp3|mp4|m4a|x-m4a|aac)[;,]/i;
var kept = null;
function near(a, b) { return Math.abs(a - b) < 0.002; }
function isLong(st) {
var T = global.SkriblLoopTrim;
return !!(T && st && st.currentAudioBuffer && T.long(Math.min(st.currentAudioBuffer.duration, st.trimEnd) - st.trimStart));
}
function same(k, st) {
return !!k && k.buffer === st.currentAudioBuffer && near(k.start, st.trimStart) && near(k.end, Math.min(st.trimEnd, k.buffer.duration)) && k.fade === st.loopCrossfadeMs && k.cut === !!st.cut;
}
function small(file) { return typeof file === 'string' && (file.length - file.indexOf(',') - 1) * 3 / 4 <= MOST; }
async function codecFor(rate, n, file) {
if (typeof AudioEncoder === 'undefined' || !AudioEncoder.isConfigSupported) return null;
var ways = [['aac', 'mp4a.40.2']];
if (!(ANYWHERE.test(file || '') && small(file))) ways.push(['opus', 'opus']);
for (var i = 0; i < ways.length; i++) {
try {
var c = { codec: ways[i][1], sampleRate: rate, numberOfChannels: n, bitrate: BITS }, r = await AudioEncoder.isConfigSupported(c);
if (r && r.supported) return { name: ways[i][0], config: c };
} catch (e) {}
}
return null;
}
async function squeeze(st) {
var lc = global.SkriblAudioLoop.loopChannels(st);
if (!lc) return null;
var rate = lc.sampleRate, N = lc.frames, n = Math.min(2, lc.channels.length);
var c = await codecFor(rate, n, st.file);
if (!c) return null;
await global.skriblLoadVendor('mp4muxer');
var MM = global.Mp4Muxer, wrong = null;
var mux = new MM.Muxer({ target: new MM.ArrayBufferTarget(), audio: { codec: c.name, numberOfChannels: n, sampleRate: rate }, fastStart: 'in-memory' });
var enc = new AudioEncoder({ output: function (chunk, meta) {
try { mux.addAudioChunk(chunk, c.name === 'aac' ? global.SkriblMp4.aacConfig(meta) : meta); } catch (e) { wrong = wrong || e; }
}, error: function (e) { wrong = wrong || e; } });
try {
enc.configure(c.config);
var mid = Math.round(MARK * rate), head = mid + Math.round(FROM * rate), edge = Math.min(Math.round(EDGE * rate), N), all = head + N + edge, soft = rate / 100, BLOCK = 8192;
for (var p = 0; p < all; p += BLOCK) {
var m = Math.min(BLOCK, all - p), d = new Float32Array(m * n);
for (var k = 0; k < n; k++) {
var x = lc.channels[k], o = k * m;
for (var i = 0; i < m; i++) {
var q = p + i - head, w = (p + i - mid) / rate * 1000;
if (q >= 0) d[o + i] = x[q < N ? q : q - N];
else if (q >= -edge) d[o + i] = x[N + q] * Math.min(1, (q + edge) / soft);
else if (w > -1 && w < 1) d[o + i] = 0.9 * Math.pow(Math.cos(Math.PI / 2 * w), 2) * Math.cos(6 * Math.PI * w);
}
}
var ad = new AudioData({ format: 'f32-planar', sampleRate: rate, numberOfFrames: m, numberOfChannels: n, timestamp: Math.round(p / rate * 1e6), data: d });
enc.encode(ad); ad.close();
if (wrong) throw wrong;
if (enc.encodeQueueSize > 24) await new Promise(function (r) { setTimeout(r, 0); });
}
await enc.flush();
if (wrong) throw wrong;
mux.finalize();
} finally { try { enc.close(); } catch (e) {} }
var url = await new Promise(function (ok, no) {
var r = new FileReader();
r.onload = function () { ok(String(r.result)); };
r.onerror = function () { no(r.error || new Error('the song could not be read back')); };
r.readAsDataURL(new Blob([mux.target.buffer], { type: 'audio/mp4' }));
});
return { dataUrl: url, duration: N / rate };
}
function ready(st) {
if (!isLong(st)) return Promise.resolve(null);
if (same(kept, st)) return kept.going;
var k = kept = { buffer: st.currentAudioBuffer, start: st.trimStart, end: Math.min(st.trimEnd, st.currentAudioBuffer.duration), fade: st.loopCrossfadeMs, cut: !!st.cut, out: null };
k.going = squeeze(st).catch(function (e) {
console.warn('skribl: the song could not be made small', e);
return null;
}).then(function (out) {
k.out = out;
if (!out && kept === k) kept = null;
return out;
});
return k.going;
}
function posted(st) {
return isLong(st) ? same(kept, st) ? kept.out : null : buildPostedLoopWav(st);
}
function opened(b, m) {
var H = global.SkriblHold, at = H ? H.songAt(b) : 0, rate = b.sampleRate, i = Math.round(at * rate), n = b.length - i - Math.round(EDGE * rate), end = m && +m.trimEnd;
if (!at || !(n > 0) || typeof AudioBuffer === 'undefined') return b;
var whole = end > 0 && Math.abs(n / rate - end) < 0.1;
if (whole) n = Math.min(b.length - i, Math.round(end * rate));
var out = new AudioBuffer({ length: n, numberOfChannels: b.numberOfChannels, sampleRate: rate });
for (var c = 0; c < b.numberOfChannels; c++) out.copyToChannel(b.getChannelData(c).subarray(i, i + n), c);
if (whole && !(m.trimStart > 0) && !m.crossfadeMs) {
kept = { buffer: out, start: 0, end: out.duration, fade: 0, cut: false, out: { dataUrl: m.data, duration: end } };
kept.going = Promise.resolve(kept.out);
}
return out;
}
var api = {
downmixToMono: downmixToMono,
buildPostedLoopWav: buildPostedLoopWav,
isLong: isLong, ready: ready, posted: posted, opened: opened, small: small
};
if (typeof window !== 'undefined') window.SkriblPostedAudio = api;
if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof window !== 'undefined' ? window : this);

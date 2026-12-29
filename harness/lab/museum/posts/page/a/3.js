
(function (global) {
'use strict';
function buildLoopChannels(buffer, startFrame, frames, xfadeFrames) {
const numCh = buffer.numberOfChannels;
const outLen = frames - xfadeFrames;
const channels = [];
for (let c = 0; c < numCh; c++) {
const src = buffer.getChannelData(c);
const o = new Float32Array(outLen);
for (let i = 0; i < outLen; i++) {
let s = src[startFrame + i] || 0;
if (i < xfadeFrames) {
const t = i / xfadeFrames;
const wIn = Math.sin(t * Math.PI / 2);
const wOut = Math.cos(t * Math.PI / 2);
const tail = src[startFrame + i + outLen] || 0;
s = s * wIn + tail * wOut;
}
o[i] = s;
}
channels.push(o);
}
return { channels, frames: outLen };
}
function buildLoopAudioBuffer(state) {
const audioCtx = state.audioCtx;
if (!state.currentAudioBuffer || !audioCtx) return null;
const lc = loopChannels(state);
if (!lc) return null;
const out = audioCtx.createBuffer(lc.channels.length, lc.frames, lc.sampleRate);
for (let c = 0; c < lc.channels.length; c++) out.getChannelData(c).set(lc.channels[c]);
return out;
}
function loopSource(state) {
const w = state.audioCtx && loopWindow(state);
if (w && w.frames > 20.01 * w.sr && !w.xfadeFrames) return { buffer: w.buffer, from: w.startFrame / w.sr, to: (w.startFrame + w.frames) / w.sr };
const b = buildLoopAudioBuffer(state);
return b && { buffer: b, from: 0, to: b.duration };
}
const CUT_MS = 5, NEAR = 1.25;
function cutFrames(buffer, startFrame, frames) {
const n = buffer.length, m = Math.round(CUT_MS / 1000 * buffer.sampleRate), chans = [];
for (let c = 0; c < buffer.numberOfChannels; c++) chans.push(buffer.getChannelData(c));
const tried = [];
let least = Infinity;
for (let k = 0; k <= m; k++) {
for (let side = 0; side < (k ? 2 : 1); side++) {
const d = side ? -k : k, s = startFrame + d, e = s + frames;
if (s < 0 || e + 3 > n) continue;
let cost = 0;
for (let c = 0; c < chans.length; c++) {
const x = chans[c];
cost += Math.abs(x[s] - x[e]) + Math.abs(x[s + 1] - x[e + 1]) + Math.abs(x[s + 2] - x[e + 2]);
}
tried.push(d, cost);
if (cost < least) least = cost;
}
}
for (let i = 0; i < tried.length; i += 2) if (tried[i + 1] <= least * NEAR + 1e-12) return tried[i];
return 0;
}
function loopWindow(state) {
const buffer = state.currentAudioBuffer;
if (!buffer) return null;
const sr = buffer.sampleRate;
const ls = Math.max(0, state.trimStart || 0);
const le = Math.min(buffer.duration, (state.trimEnd != null ? state.trimEnd : buffer.duration));
if (le - ls < 0.05) return null;
let startFrame = Math.floor(ls * sr);
const endFrame = Math.min(buffer.length, Math.floor(le * sr));
const frames = endFrame - startFrame;
if (frames <= 0) return null;
const xfadeFrames = state.loopCrossfadeMs > 0 ? Math.min(Math.floor((state.loopCrossfadeMs / 1000) * sr), Math.floor(frames / 2)) : 0;
if (state.cut && !(xfadeFrames > 0)) startFrame += cutFrames(buffer, startFrame, frames);
return { buffer: buffer, sr: sr, startFrame: startFrame, frames: frames, xfadeFrames: xfadeFrames };
}
function cutSeconds(state) {
const w = state && state.cut ? loopWindow(state) : null;
if (!w || w.xfadeFrames > 0) return 0;
return (w.startFrame - Math.floor(Math.max(0, state.trimStart || 0) * w.sr)) / w.sr;
}
function audioBufferToWavDataURL(buffer, startFrame, frames) {
const numCh = buffer.numberOfChannels;
const sampleRate = buffer.sampleRate;
startFrame = startFrame || 0;
frames = frames != null ? frames : buffer.length - startFrame;
const blockAlign = numCh * 2;
const dataSize = frames * blockAlign;
const ab = new ArrayBuffer(44 + dataSize);
const view = new DataView(ab);
let p = 0;
const wStr = (s) => { for (let i = 0; i < s.length; i++) view.setUint8(p++, s.charCodeAt(i)); };
const wU32 = (v) => { view.setUint32(p, v, true); p += 4; };
const wU16 = (v) => { view.setUint16(p, v, true); p += 2; };
wStr('RIFF'); wU32(36 + dataSize); wStr('WAVE');
wStr('fmt '); wU32(16); wU16(1); wU16(numCh);
wU32(sampleRate); wU32(sampleRate * blockAlign); wU16(blockAlign); wU16(16);
wStr('data'); wU32(dataSize);
const chans = [];
for (let c = 0; c < numCh; c++) chans.push(buffer.getChannelData(c));
for (let i = 0; i < frames; i++) {
const idx = startFrame + i;
for (let c = 0; c < numCh; c++) {
let s = Math.max(-1, Math.min(1, chans[c][idx] || 0));
s = s < 0 ? s * 0x8000 : s * 0x7FFF;
view.setInt16(p, s, true); p += 2;
}
}
const bytes = new Uint8Array(ab);
let binary = '';
const CHUNK = 0x8000;
for (let i = 0; i < bytes.length; i += CHUNK) {
binary += String.fromCharCode.apply(null, bytes.subarray(i, i + CHUNK));
}
return 'data:audio/wav;base64,' + btoa(binary);
}
function encodeWavFromChannels(channels, sampleRate) {
const numCh = channels.length;
const frames = channels[0] ? channels[0].length : 0;
const blockAlign = numCh * 2;
const dataSize = frames * blockAlign;
const ab = new ArrayBuffer(44 + dataSize);
const view = new DataView(ab);
let p = 0;
const wStr = (s) => { for (let i = 0; i < s.length; i++) view.setUint8(p++, s.charCodeAt(i)); };
const wU32 = (v) => { view.setUint32(p, v, true); p += 4; };
const wU16 = (v) => { view.setUint16(p, v, true); p += 2; };
wStr('RIFF'); wU32(36 + dataSize); wStr('WAVE');
wStr('fmt '); wU32(16); wU16(1); wU16(numCh);
wU32(sampleRate); wU32(sampleRate * blockAlign); wU16(blockAlign); wU16(16);
wStr('data'); wU32(dataSize);
for (let i = 0; i < frames; i++) {
for (let c = 0; c < numCh; c++) {
let s = Math.max(-1, Math.min(1, channels[c][i] || 0));
s = s < 0 ? s * 0x8000 : s * 0x7FFF;
view.setInt16(p, s, true); p += 2;
}
}
const bytes = new Uint8Array(ab);
let binary = '';
const CHUNK = 0x8000;
for (let i = 0; i < bytes.length; i += CHUNK) {
binary += String.fromCharCode.apply(null, bytes.subarray(i, i + CHUNK));
}
return 'data:audio/wav;base64,' + btoa(binary);
}
function loopChannels(state) {
const w = loopWindow(state);
if (!w) return null;
if (w.xfadeFrames > 0) {
const built = buildLoopChannels(w.buffer, w.startFrame, w.frames, w.xfadeFrames);
return { channels: built.channels, frames: built.frames, sampleRate: w.sr };
}
const channels = [];
for (let c = 0; c < w.buffer.numberOfChannels; c++) {
channels.push(w.buffer.getChannelData(c).subarray(w.startFrame, w.startFrame + w.frames));
}
return { channels: channels, frames: w.frames, sampleRate: w.sr };
}
function buildTrimmedLoopWav(state) {
const lc = loopChannels(state);
if (!lc) return null;
return { dataUrl: encodeWavFromChannels(lc.channels, lc.sampleRate),
duration: lc.frames / lc.sampleRate };
}
var FADE_MS = 5, LEAD = 0.03;
function at(p, t) {
var g = p._glide;
return !g ? p.value : t >= g.t1 ? g.v1 : t <= g.t0 ? g.v0 : g.v0 + (g.v1 - g.v0) * (t - g.t0) / (g.t1 - g.t0);
}
function glide(ctx, p, to, t) {
if (t == null) t = ctx.currentTime + LEAD;
var g = p._glide, end = t + FADE_MS / 1000, v = at(p, t);
p.cancelScheduledValues(t);
if (g && t > g.t0 && t < g.t1) p.linearRampToValueAtTime(v, t); else p.setValueAtTime(v, t);
p.linearRampToValueAtTime(to, end);
p._glide = { v0: v, t0: t, v1: to, t1: end };
return end;
}
function fadeIn(ctx, src, out, to) {
var g = ctx.createGain();
g.gain.value = 0; g.at = ctx.currentTime + LEAD;
glide(ctx, g.gain, to == null ? 1 : to, g.at);
src.connect(g); g.connect(out);
return g;
}
function fadeOut(src, g, by) {
var end = glide(src.context, g.gain, 0, by && by - FADE_MS / 1000);
src.onended = function () { src.disconnect(); g.disconnect(); };
try { src.stop(end); } catch (e) { src.onended(); }
}
function engine(o) {
var source = null, fade = null, startCtx = 0, from = 0, duration = 0, gen = 0, pendingUnlock = null;
function unlock() {
var ctx = o.ctx();
if (!ctx || ctx.state !== 'suspended') return null;
try { var p = ctx.resume(); return (pendingUnlock = (p && p.then) ? p : null); }
catch (e) { console.warn('skribl: resume threw', e); return null; }
}
function stop() {
gen++;
pendingUnlock = null;
if (source) { fadeOut(source, fade); source = fade = null; }
}
function start(onFail, offset) {
var ctx = o.ctx();
if (!ctx) return false;
var win = o.build();
if (!win) return false;
var span = win.to - win.from;
var pending = pendingUnlock;
stop();
var mine = ++gen;
function go() {
var c = o.ctx();
if (mine !== gen || !c || c.state !== 'running') return false;
var src = c.createBufferSource();
src.buffer = win.buffer; src.loop = true; src.loopStart = win.from; src.loopEnd = win.to;
try { src.playbackRate.value = o.rate ? o.rate() : 1; } catch (e) {}
var g = fadeIn(c, src, c.destination);
var off = (offset || 0) % span;
try { src.start(g.at, win.from + (off + LEAD * src.playbackRate.value) % span); } catch (e) { g.disconnect(); return false; }
source = src; fade = g; from = off; startCtx = g.at - LEAD - off; duration = span;
return true;
}
function fail(why) {
if (mine !== gen) return;
gen++;
if (onFail) { var f = onFail; onFail = null; console.warn('skribl: web audio unavailable — ' + why); f(); }
}
if (ctx.state === 'running') return go();
var p = pending || unlock();
pendingUnlock = null;
if (p && p.then) {
var settled = false;
p.then(function () { settled = true; if (!go()) fail('context not running after resume'); },
function (e) { settled = true; fail('resume rejected: ' + ((e && e.message) || e)); });
setTimeout(function () { if (!settled && !source) fail('resume never settled'); }, 600);
} else if (p) {
if (!go()) fail('synchronous resume did not reach running');
} else {
fail('no AudioContext resume available');
return false;
}
return true;
}
return {
start: start, stop: stop, unlock: unlock,
playing: function () { return !!source; },
source: function () { return source; },
duration: function () { return duration; },
began: function () { return { t: startCtx + from, off: from }; },
ends: function (t) { if (source) fadeOut(source, fade, t); },
elapsed: function () {
var c = o.ctx();
if (!c || duration <= 0) return 0;
return (c.currentTime - startCtx) % duration;
},
latency: function () {
var c = o.ctx();
return c ? (c.baseLatency || 0) + (c.outputLatency || 0) : 0;
}
};
}
global.SkriblAudioLoop = {
engine: engine,
buildLoopChannels: buildLoopChannels,
buildLoopAudioBuffer: buildLoopAudioBuffer,
loopSource: loopSource,
audioBufferToWavDataURL: audioBufferToWavDataURL,
encodeWavFromChannels: encodeWavFromChannels,
loopChannels: loopChannels,
buildTrimmedLoopWav: buildTrimmedLoopWav,
cutSeconds: cutSeconds,
CUT_MS: CUT_MS,
glide: glide, fadeIn: fadeIn, fadeOut: fadeOut,
FADE_MS: FADE_MS, LEAD: LEAD
};
})(typeof window !== 'undefined' ? window : this);

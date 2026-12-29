
(function (global) {
'use strict';
var SOUND = ['video/webm;codecs=vp9,opus', 'video/webm;codecs=vp8,opus'];
var TYPES = ['video/webm;codecs=vp9', 'video/webm;codecs=vp8', 'video/webm', 'video/mp4'];
function capture(canvas, fps) {
var s = canvas.captureStream(0), t = s.getVideoTracks()[0];
var by = t && typeof t.requestFrame === 'function' ? t : typeof s.requestFrame === 'function' ? s : null;
if (t && by) {
return { stream: s, manual: true, push: function () { try { by.requestFrame(); } catch (e) {} } };
}
if (t) t.stop();
return { stream: canvas.captureStream(fps), manual: false, push: function () {} };
}
function music(buffer, stream, fade, once) {
if (!buffer) return null;
var g = null;
var AC = global.AudioContext || global.webkitAudioContext;
if (!AC) return null;
var ctx, dest, src;
try {
ctx = new AC();
dest = ctx.createMediaStreamDestination();
dest.stream.getAudioTracks().forEach(function (t) { stream.addTrack(t); });
} catch (e) { return null; }
return {
start: function () {
try {
if (ctx.state === 'suspended') ctx.resume();
src = ctx.createBufferSource();
src.buffer = buffer; src.loop = !once;
var into = dest;
if (fade) {
g = ctx.createGain();
g.gain.value = 1;
g.connect(dest);
into = g;
}
src.connect(into);
src.start();
} catch (e) {}
},
level: function (v, secs) {
if (!g || !ctx) return;
try {
var now = ctx.currentTime;
g.gain.cancelScheduledValues(now);
g.gain.setValueAtTime(g.gain.value, now);
g.gain.linearRampToValueAtTime(v, now + secs);
} catch (e) {}
},
stop: function () {
if (!ctx) return;
try { if (src) src.stop(); } catch (e) {}
var c = ctx; ctx = null;
try { var p = c.close(); if (p && p.catch) p.catch(function () {}); } catch (e) {}
}
};
}
function looksLike(bytes, mime) {
if (/mp4/.test(mime)) return bytes[4] === 0x66 && bytes[5] === 0x74 && bytes[6] === 0x79 && bytes[7] === 0x70;
return bytes[0] === 0x1a && bytes[1] === 0x45 && bytes[2] === 0xdf && bytes[3] === 0xa3;
}
var SCAN = 4 * 1024 * 1024;
function vint(b, i, marker) {
if (i >= b.length) return null;
var first = b[i], mask = 0x80, n = 1;
while (n <= 8 && !(first & mask)) { mask >>= 1; n++; }
if (n > 8 || i + n > b.length) return null;
var v = marker ? first : first & (mask - 1);
for (var k = 1; k < n; k++) v = v * 256 + b[i + k];
return { v: v, n: n };
}
var ENTER = { 0x18538067: 1, 0x1F43B675: 1, 0x1654AE6B: 1, 0xA0: 1 };
function webmVideoBlocks(b) {
var types = {}, blocks = {}, num = null, type = null, i = 0, n = 0, tn;
function keep() { if (num !== null) types[num] = type; num = type = null; }
while (i < b.length - 2) {
var id = vint(b, i, true), sz = id && vint(b, i + id.n, false);
if (!sz) break;
var body = i + id.n + sz.n;
if (ENTER[id.v]) { i = body; continue; }
if (id.v === 0xAE) { keep(); i = body; continue; }
if (id.v === 0xD7 || id.v === 0x83) {
var x = 0;
for (var k = 0; k < sz.v && body + k < b.length; k++) x = x * 256 + b[body + k];
if (id.v === 0xD7) num = x; else type = x;
} else if (id.v === 0xA3 || id.v === 0xA1) {
keep();
var t = vint(b, body, false);
if (t) blocks[t.v] = (blocks[t.v] || 0) + 1;
}
i = body + sz.v;
}
keep();
for (tn in blocks) if (types[tn] === 1) n += blocks[tn];
return n;
}
function mp4HasSamples(b) {
var i = 0;
while (i + 8 <= b.length) {
var size = b[i] * 16777216 + (b[i + 1] << 16) + (b[i + 2] << 8) + b[i + 3], head = 8;
var type = String.fromCharCode(b[i + 4], b[i + 5], b[i + 6], b[i + 7]);
if (size === 1 && i + 16 <= b.length) {
size = (b[i + 8] * 16777216 + (b[i + 9] << 16) + (b[i + 10] << 8) + b[i + 11]) * 4294967296
+ b[i + 12] * 16777216 + (b[i + 13] << 16) + (b[i + 14] << 8) + b[i + 15];
head = 16;
} else if (size === 0) size = b.length - i;
if (type === 'mdat') return size > head;
if (size < head) return false;
i += size;
}
return false;
}
function hasFrame(bytes, mime) {
return /mp4/.test(mime) ? mp4HasSamples(bytes) : webmVideoBlocks(bytes) > 0;
}
function recordVideo(o) {
if (typeof MediaRecorder === 'undefined' || !o.canvas.captureStream) { o.fail('start'); return false; }
var fade = o.fade && o.fade.from < o.frames ? o.fade : null;
var cap = capture(o.canvas, o.fps), bed = music(o.music, cap.stream, fade, o.once);
var mime = (cap.stream.getAudioTracks().length ? SOUND.concat(TYPES) : TYPES)
.filter(function (t) { return MediaRecorder.isTypeSupported(t); })[0];
var chunks = [], error = null, rec, iv = null, wait = null, over = false, k = 0;
var end = function () { if (iv) clearInterval(iv); iv = null; if (bed) bed.stop(); };
var finish = function (then) { if (over) return; over = true; if (wait) clearInterval(wait); wait = null; then(); };
var refuse = function () { end(); cap.stream.getTracks().forEach(function (t) { t.stop(); }); o.fail('start'); return false; };
if (!mime) return refuse();
try { rec = new MediaRecorder(cap.stream, { mimeType: mime }); }
catch (e) { return refuse(); }
rec.ondataavailable = function (e) { if (e.data && e.data.size) chunks.push(e.data); };
rec.onerror = function (e) { error = (e && e.error && e.error.name) || 'error'; };
rec.onstop = function () {
end();
finish(function () {
if (o.cancelled && o.cancelled()) { o.cancel(); return; }
var type = mime.split(';')[0], blob = new Blob(chunks, { type: type });
if (error) { o.fail(error); return; }
if (!chunks.length || !blob.size) { o.fail('empty'); return; }
blob.slice(0, SCAN).arrayBuffer().then(function (ab) {
var head = new Uint8Array(ab);
if (!looksLike(head, mime)) { o.fail('unreadable'); return; }
if (blob.size <= SCAN && !hasFrame(head, mime)) { o.fail('empty'); return; }
o.done(blob, /mp4/.test(type) ? 'mp4' : 'webm', { withoutMusic: !!o.music && !bed });
}, function () { o.fail('unreadable'); });
});
};
var stop = function () {
end();
try { rec.stop(); } catch (e) { finish(function () { o.fail('error'); }); return; }
var t0 = Date.now(), limit = Math.max(15000, 1000 * o.frames / o.fps);
wait = setInterval(function () {
if (o.cancelled && o.cancelled()) finish(o.cancel);
else if (Date.now() - t0 > limit) finish(function () { o.fail('stalled'); });
}, 200);
};
var tick = function () {
o.draw(k);
cap.push();
if (bed && fade && k >= fade.from) bed.level(fade.gain((k - fade.from + 1) * 1000 / o.fps), 1 / o.fps);
k++;
if (o.progress) o.progress(k / o.frames);
};
if (!cap.manual) o.draw(0);
rec.start();
if (bed) bed.start();
tick();
iv = setInterval(function () {
if (o.cancelled && o.cancelled()) { stop(); return; }
if (k >= o.frames) { stop(); return; }
tick();
}, 1000 / o.fps);
return true;
}
global.SkriblVideoRecord = { recordVideo: recordVideo };
})(window);

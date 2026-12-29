
(function (global) {
'use strict';
var doc = global.document;
if (global.SKRIBL_PAPER) {
global.addEventListener('message', function (e) {
if (e.origin !== global.location.origin) return;
var d = e.data;
if (d && d.type === 'skribl:paper:gone') {
if (typeof recording !== 'undefined' && recording && typeof endRecordingTake === 'function') endRecordingTake(true);
return;
}
if (!d || d.type !== 'skribl:compose:guide' || !d.file) return;
var input = doc.getElementById('photoInput');
if (!input) return;
try {
var dt = new DataTransfer();
dt.items.add(d.file instanceof File ? d.file : new File([d.file], 'paper', { type: d.file.type || 'image/webp' }));
input.files = dt.files;
} catch (er) { return; }
input.dispatchEvent(new Event('change', { bubbles: true }));
});
return;
}
if (global.SKRIBL_TUNE) {
global.SkriblComposeLoad = function (p) {
var t = p && p.tune, input = doc.getElementById('musicInput');
var src = t && (typeof t.song === 'string' ? t.song : t.data);
if (!input || typeof src !== 'string' || src.indexOf('data:audio/') !== 0) return;
fetch(src).then(function (r) { return r.blob(); }).then(function (b) {
var whole = typeof t.song === 'string', name = t.name || 'Your tune';
if (typeof pendingMusicMeta !== 'undefined') pendingMusicMeta = {
name: name, enabled: true, crossfadeMs: 0, cut: false,
trimStart: whole ? +t.start || 0 : 0, trimEnd: whole ? +t.end || 0 : +t.seconds || 0,
tempo: whole && t.tempo ? t.tempo : null };
var dt = new DataTransfer();
dt.items.add(new File([b], name, { type: b.type || 'audio/wav' }));
input.files = dt.files;
input.dispatchEvent(new Event('change', { bubbles: true }));
}, function () {});
};
var up = function () { if (typeof openDrawer === 'function') openDrawer('music'); };
if (doc.readyState === 'complete') up();
else global.addEventListener('load', up);
return;
}
var me = doc.currentScript;
var KINDS = {
paper: { src: (me && me.getAttribute('data-pad')) || '', label: 'Draw your wrapping paper' },
tune: { src: (me && me.getAttribute('data-tune')) || '', label: 'Choose your gift\u2019s music' }
};
var SRC = KINDS.paper.src;
var layer = null, frame = null, host = null, cb = null, back = null, kind = null;
function make(k) {
var K = KINDS[k];
kind = k;
if (K.layer) { layer = K.layer; frame = K.frame; host = K.host; return; }
layer = K.layer = doc.createElement('div');
layer.className = 'drawpaper-layer';
layer.setAttribute('role', 'dialog');
layer.setAttribute('aria-modal', 'true');
layer.setAttribute('aria-label', K.label);
layer.hidden = true;
frame = K.frame = doc.createElement('iframe');
frame.className = 'drawpaper-frame';
frame.title = K.label;
frame.setAttribute('allow', 'clipboard-write');
layer.appendChild(frame);
doc.body.appendChild(layer);
var H = host = K.host = global.SkriblComposeHost.create({
frame: frame,
src: K.src,
onDone: function (payload, preview) {
var f = cb;
if (k === 'tune') {
var to = f && payload && payload.tune && payload.tune.data ? f(payload.tune) : null;
if (to && to.focus) back = to;
shut();
return;
}
shut();
if (f && preview) { f({ picture: preview, drawing: recordingOf(payload) }); H.forget(); }
},
onCancel: function () { shut(); }
});
}
function still() { return !!(global.matchMedia && global.matchMedia('(prefers-reduced-motion: reduce)').matches); }
function shut() {
cb = null;
if (!layer || layer.hidden) return;
layer.style.transition = still() ? 'none' : '';
layer.classList.remove('is-up');
var L = layer, F = frame, H = host, k = kind;
var gone = function () {
L.hidden = true;
if (back && back.focus) back.focus();
back = null;
if (k === 'tune') { H.clear(); return; }
try { F.contentWindow.postMessage({ type: 'skribl:paper:gone' }, global.location.origin); } catch (e) {}
};
if (still()) gone();
else setTimeout(gone, 220);
doc.documentElement.classList.remove('drawpaper-open');
}
function fileOf(src) {
return fetch(src).then(function (r) { return r.blob(); })
.then(function (b) { return new File([b], 'paper', { type: b.type || 'image/webp' }); });
}
function recordingOf(p) {
if (!p || typeof p !== 'object') return null;
var q = {};
for (var k in p) if (Object.prototype.hasOwnProperty.call(p, k) && k.indexOf('thumbnail') !== 0 && k !== 'music') q[k] = p[k];
if (Array.isArray(p.frames)) q.frames = p.frames.map(function (f) {
var g = {};
for (var j in f) if (Object.prototype.hasOwnProperty.call(f, j) && j !== 'music') g[j] = f[j];
return g;
});
return q;
}
function lines(p) {
var q = {};
for (var k in p) if (Object.prototype.hasOwnProperty.call(p, k) && k !== 'photo' && k !== 'music') q[k] = p[k];
if (Array.isArray(p.frames)) q.frames = p.frames.map(function (f) {
var g = {};
for (var j in f) if (Object.prototype.hasOwnProperty.call(f, j) && j !== 'photo' && j !== 'music') g[j] = f[j];
return g;
});
return q;
}
function doorOf(under, from) {
var f = (under.frames || [])[0] || {}, a = (f.strokes || []).slice(0, 12), h = 5381;
var on = from ? from.picture || '' : '';
var t = a.map(function (p) { return [p.x, p.y, p.t].join(','); }).join(';') + '|' + on.length + on.slice(-200);
for (var i = 0; i < t.length; i++) h = (h * 33 ^ t.charCodeAt(i)) >>> 0;
return 'paper/' + h.toString(36);
}
function open(o) {
if (!SRC || !global.SkriblComposeHost || !o || !o.under) return false;
make('paper');
cb = o.done || null;
back = doc.activeElement;
var from = o.from || null, door = doorOf(o.under, from), begun = null;
host.keep(door);
try { begun = global.localStorage.getItem('skribl_kept:' + door + '/pad'); } catch (e) {   }
host.say({ button: 'Use this paper', lead: 'Wrapping paper' });
host.underlay({ payload: lines(o.under), own: true, paper: true });
if (from && from.drawing) host.setPayload(from.drawing, 'pad');
else if (from && from.picture && !begun) fileOf(from.picture).then(function (f) { host.guide(f); }, function () {});
layer.style.transition = still() ? 'none' : '';
layer.hidden = false;
doc.documentElement.classList.add('drawpaper-open');
global.requestAnimationFrame(function () { layer.classList.add('is-up'); });
return true;
}
function tune(o) {
if (!KINDS.tune.src || !global.SkriblComposeHost || !o) return false;
make('tune');
cb = o.done || null;
back = doc.activeElement;
host.clear();
host.say({ button: 'Use this tune' });
host.setPayload(o.from && o.from.data ? { tune: o.from } : null, 'pad');
host.open();
layer.style.transition = still() ? 'none' : '';
layer.hidden = false;
doc.documentElement.classList.add('drawpaper-open');
global.requestAnimationFrame(function () { layer.classList.add('is-up'); });
return true;
}
global.SkriblDrawPaper = { open: open, tune: tune, close: shut,
can: function () { return !!(SRC && global.SkriblComposeHost); },
canTune: function () { return !!(KINDS.tune.src && global.SkriblComposeHost); } };
})(window);

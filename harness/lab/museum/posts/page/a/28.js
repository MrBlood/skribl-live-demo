
(function (global) {
'use strict';
var PREFIX = 'skribl:compose:';
function create(opts) {
opts = opts || {};
var frame = opts.frame, src = opts.src;
if (!frame || !src) {
throw new Error('SkriblComposeHost.create needs {frame, src}');
}
var origin = opts.origin || global.location.origin;
var payload = null,
payloadEditor = 'pad', frameEditor = 'pad', loaded = false, open_ = false,
guideFile = null,
under = null,
words = null,
offer = null,
current = null,
door = '', inside = '', payloadAt = 0, wait = 0, NOTE = 'skribl_kept:';
function noted(ed) {
try { return door && JSON.parse(global.localStorage.getItem(NOTE + door + '/' + ed)); } catch (e) { return null; }
}
function coming() {
var ed = opts.editor || 'pad', c = payload && payloadEditor === ed ? payload.canvasSize : null, n = noted(ed);
return c ? [c.cssWidth, c.cssHeight, (payload.frames || []).length].join('x') : n ? n.shape : '';
}
function risen() {
clearTimeout(wait);
wait = 0;
sendGuide();
if (opts.onReady) opts.onReady();
}
function post(type, data) {
var msg = { type: PREFIX + type };
if (data) for (var k in data) if (data.hasOwnProperty(k)) msg[k] = data[k];
try { frame.contentWindow.postMessage(msg, origin); } catch (e) {   }
}
function onMessage(e) {
if (e.origin !== origin) return;
if (frame.contentWindow && e.source !== frame.contentWindow) return;
var d = e.data;
if (!d || typeof d.type !== 'string' || d.type.indexOf(PREFIX) !== 0) return;
var kind = d.type.slice(PREFIX.length);
if (kind === 'ready') {
loaded = true;
frameEditor = d.editor || 'pad';
if (under) post('underlay', under);
if (words) post('say', words);
if (offer) post('art', offer);
var mine = payload && payloadEditor === frameEditor;
if (mine) post('load', { payload: payload });
if (door) {
post('keep', { key: door, since: mine ? payloadAt : 0 });
if (noted(frameEditor)) { clearTimeout(wait); wait = setTimeout(risen, 4500); return; }
}
risen();
} else if (kind === 'laid') {
if (wait) risen();
} else if (kind === 'done') {
if (d.as === 'art' && offer) { opts.onArt(d.payload, d.preview, d.title || '', frameEditor); return; }
payload = d.payload;
payloadEditor = d.editor || 'pad';
payloadAt = Date.now();
close();
if (opts.onDone) opts.onDone(d.payload, d.preview, d.hasAudio, d.lines || null);
} else if (kind === 'cancel') {
close();
if (opts.onCancel) opts.onCancel();
}
}
global.addEventListener('message', onMessage);
function shown() {
open_ = true;
if (opts.onOpen) opts.onOpen();
}
function open() {
if (!current || frame.getAttribute('src') !== current || inside !== door) {
load(home());
} else if (loaded && payload && payloadEditor === frameEditor) {
post('load', { payload: payload, again: true });
}
shown();
}
function home() { return opts.bloob && !under ? src + (src.indexOf('?') >= 0 ? '&' : '?') + 'bloob=1' : src; }
var loads = 0;
function load(at) {
loads++;
loaded = false;
inside = door;
var shape = coming();
if (shape) frame.setAttribute('data-skribl-coming', shape); else frame.removeAttribute('data-skribl-coming');
current = at;
frame.setAttribute('src', at);
}
function keep(k) {
k = k && origin === global.location.origin ? String(k) : '';
if (k === door) return;
door = k;
payload = guideFile = under = null;
payloadEditor = 'pad';
payloadAt = 0;
}
function forget(k, ed) {
(ed ? [ed] : ['pad', 'flip']).forEach(function (e) {
var s = (k || door) + '/' + e, S, n;
try { if (frame.contentWindow.SkriblKeep.forget(s)) return; } catch (x) {   }
try {
S = global.localStorage;
if ((n = JSON.parse(S.getItem(NOTE + s))) && (!n.by || n.h)) S.removeItem(NOTE + s);
S.setItem('skribl_gone:' + s, Date.now());
} catch (x) {   }
});
}
function sendGuide() {
if (!guideFile || !loaded) return;
post('guide', { file: guideFile });
guideFile = null;
}
function guide(file) {
guideFile = file || null;
if (!open_) open();
sendGuide();
}
function underlay(o) {
under = o && o.payload ? { payload: o.payload, first: o.first || '', own: !!o.own, paper: !!o.paper, lines: !!o.lines } : null;
payload = guideFile = null;
payloadEditor = frameEditor = 'pad';
load(home());
shown();
}
function say(o) {
words = o ? { button: o.button || '', lead: o.lead || '', rest: o.rest || '', aside: o.aside || null } : null;
if (loaded && words) post('say', words);
}
function art(o) {
offer = o && opts.onArt ? o : null;
if (loaded) post('art', offer || {});
}
function close() {
if (!open_) return;
open_ = false;
if (opts.onClose) opts.onClose();
}
function openDraft(id) {
if (!id) return;
payload = guideFile = null;
var at = home();
load(at + (at.indexOf('?') >= 0 ? '&' : '?') + 'draft=' + encodeURIComponent(String(id)));
shown();
}
function clear() {
payload = guideFile = under = words = offer = current = null;
payloadEditor = frameEditor = 'pad';
loaded = false;
inside = '';
frame.setAttribute('src', 'about:blank');
}
return {
open: open,
guide: guide,
openDraft: openDraft,
underlay: underlay,
say: say,
art: art,
refuse: function (w) { post('refused', { words: String(w || '') }); },
kept: function () { post('kept', {}); },
close: close,
clear: clear,
keep: keep,
forget: forget,
fresh: function () { return loads; },
isOpen: function () { return open_; },
payload: function () { return payload; },
editor: function () { return payloadEditor; },
setPayload: function (p, editor, at) { payload = p || null; payloadEditor = editor || 'pad'; payloadAt = at || 0; },
destroy: function () {
global.removeEventListener('message', onMessage);
clear();
}
};
}
global.SkriblComposeHost = { create: create };
})(window);


(function (global) {
'use strict';
var errors = [];
function note(kind, msg, where) {
if (errors.length >= 5) return;
errors.push(kind + ': ' + msg + (where ? '  @ ' + where : ''));
}
global.addEventListener('error', function (e) {
var where = e.filename
? String(e.filename).split('/').pop() + ':' + e.lineno + ':' + e.colno
: '';
note('Error', (e.message || 'unknown'), where);
});
['error', 'warn'].forEach(function (level) {
var orig = global.console && global.console[level];
if (!orig) return;
global.console[level] = function () {
try {
var parts = [];
for (var i = 0; i < arguments.length; i++) parts.push(String(arguments[i]));
var msg = parts.join(' ');
if (msg.indexOf('[skribl]') === 0 || level === 'error') note('console.' + level, msg.slice(0, 200), '');
} catch (e) {   }
return orig.apply(global.console, arguments);
};
});
global.addEventListener('unhandledrejection', function (e) {
var r = e.reason;
note('Unhandled promise', (r && (r.message || r)) || 'unknown', '');
});
function safe(fn, fallback) {
try {
var v = fn();
return (v === undefined || v === null) ? fallback : v;
} catch (e) {
return fallback;
}
}
function lex(name) {
return safe(function () { return Function('return typeof ' + name +
" === 'undefined' ? null : " + name)(); }, null);
}
function num(v) {
return (typeof v === 'number' && isFinite(v)) ? v : null;
}
function collect() {
var mode = safe(function () { return global.SKRIBL_MODE; }, 'unknown');
var version = safe(function () {
var el = document.querySelector('.menu-version');
return el ? el.textContent.trim() : null;
}, null);
var lines = [
version || 'Skribl (unknown version)',
'Surface: ' + mode,
'Page: ' + safe(function () { return location.pathname; }, '?'),
'Browser: ' + safe(function () { return navigator.userAgent; }, '?'),
'Media store: ' + safe(function () {
return (typeof indexedDB === 'undefined' ? 'no IndexedDB; ' : '')
+ (global.skriblMediaStoreState ? global.skriblMediaStoreState() : 'n/a')
+ (global.SkriblDraftStore && global.SkriblDraftStore.state ? '; ' + global.SkriblDraftStore.state() : '');
}, '?'),
'Screen: ' + safe(function () { return global.innerWidth + 'x' + global.innerHeight; }, '?')
+ ' @ ' + safe(function () { return global.devicePixelRatio || 1; }, 1) + 'x',
'Viewport: ' + safe(function () {
var w = safe(function () { return global.top.document ? global.top : global; }, global);
var v = w.visualViewport;
var seen = !v ? 'no visual viewport'
: Math.round(v.height) + ' of ' + w.innerHeight + ' seen, offset ' + Math.round(v.offsetTop)
+ (Math.abs((v.scale || 1) - 1) > 0.01 ? ', zoom ' + Math.round(v.scale * 100) / 100 : '');
var app = w.navigator.standalone === true
|| !!(w.matchMedia && w.matchMedia('(display-mode: standalone)').matches);
return seen + ', scrolled ' + Math.round(w.scrollY || 0)
+ (app ? ', Home Screen app' : ', browser tab') + (w !== global ? ', in a frame' : '');
}, '?')
];
var typed = safe(function () { return global.SkriblText && global.SkriblText.trail ? global.SkriblText.trail() : ''; }, '');
if (typed) typed.split('\n').forEach(function (t) { lines.push('Text: ' + t); });
var backs = safe(function () { return global.SkriblSides ? global.SkriblSides.trail() : ''; }, '');
if (backs) backs.split('\n').forEach(function (t) { lines.push('Bloob: ' + t); });
var cw = num(lex('CW')), ch = num(lex('CH'));
if (cw && ch) lines.push('Canvas: ' + Math.round(cw) + 'x' + Math.round(ch));
var aw = num(lex('authoredW')), ah = num(lex('authoredH'));
if (aw && ah) lines.push('Canvas: ' + Math.round(aw) + 'x' + Math.round(ah));
var frameList = lex('frames');
if (frameList && typeof frameList.length === 'number' && Array.isArray(frameList)) {
lines.push('Pages: ' + frameList.length);
}
var rate = num(lex('fps'));
if (rate) lines.push('fps: ' + rate);
var points = safe(function () {
if (Array.isArray(frameList)) {
return frameList.reduce(function (n, f) {
return n + ((f && f.strokes && f.strokes.length) || 0);
}, 0);
}
var flat = lex('strokes');
return Array.isArray(flat) ? flat.length : null;
}, null);
if (points !== null) lines.push('Points: ' + points);
lines.push('Has music: ' + !!(lex('musicData') || lex('musicBuffer')));
lines.push('Has image: ' + !!lex('bgImage'));
lines.push('Saved Skribls: ' + safe(function () {
return global.SkriblPosted ? global.SkriblPosted.list().length : 0;
}, 0));
if (errors.length) {
lines.push('');
lines.push('--- JS errors (' + errors.length + ') ---');
for (var i = 0; i < errors.length; i++) lines.push(errors[i]);
} else {
lines.push('JS errors: none');
}
return lines.join('\n');
}
function init(opts) {
opts = opts || {};
var sheet = document.getElementById(opts.sheetId || 'reportSheet');
var overlay = document.getElementById(opts.overlayId || 'reportOverlay');
var body = document.getElementById('reportDetails');
var copyBtn = document.getElementById('reportCopy');
var closeBtn = document.getElementById('reportClose');
var openers = [].slice.call(document.querySelectorAll('[data-skribl-report]'));
if (!overlay || !body) return null;
var form = document.getElementById('reportForm'), words = document.getElementById('reportWords'), say = document.getElementById('reportSay'),
sendBtn = document.getElementById('reportSend'), sent = document.getElementById('reportSent'), going = false, Swipe = global.SkriblSheetSwipe;
function overKeys() { if (form && Swipe && Swipe.overKeys) Swipe.overKeys(overlay, sheet); }
var SAYS = { nothing: 'Tell us what happened first.', limited: 'That\u2019s a few today already. Try again tomorrow?', no: 'That didn\u2019t go. Your words are still here; try again in a moment.' };
function tell(why) { say.textContent = SAYS[why] || SAYS.no; say.hidden = false; }
if (form) {
words.addEventListener('input', function () { say.hidden = true; });
if (/Mobi/.test(navigator.userAgent)) sheet.querySelector('[data-what]').textContent = 'Your phone';
form.addEventListener('submit', function (e) {
e.preventDefault();
if (going) return;
if (!words.value.trim()) { tell('nothing'); words.focus(); return; }
going = true; say.hidden = true; sendBtn.textContent = 'Sending\u2026';
var stop = global.AbortController ? new AbortController() : null, late = setTimeout(function () { if (stop) stop.abort(); }, 20000);
var done = function () { going = false; sendBtn.textContent = 'Send'; clearTimeout(late); };
fetch(sheet.getAttribute('data-tell'), { method: 'POST', credentials: 'same-origin', headers: { 'Content-Type': 'application/json' }, signal: stop ? stop.signal : undefined,
body: JSON.stringify({ words: words.value, details: body.textContent, place: global.SKRIBL_MODE === 'flip' ? 'flip' : 'pad' }) })
.then(function (r) { return r.json().catch(function () { return {}; }); })
.then(function (d) {
done();
if (!d.ok) return tell(d.error);
words.value = ''; form.hidden = true; sent.hidden = false;
var named = sent.querySelector('[data-named]'); if (named) named.hidden = !d.named;
sent.focus();
}, function () { done(); tell('no'); });
});
document.getElementById('reportDone').addEventListener('click', close);
words.addEventListener('focus', function () { setTimeout(overKeys, 100); });
if (global.visualViewport) ['resize', 'scroll'].forEach(function (t) { global.visualViewport.addEventListener(t, overKeys); });
}
function open() {
body.textContent = collect();
if (form) { form.hidden = false; sent.hidden = true; if (!words.value.trim()) say.hidden = true; }
if (sheet && window.SkriblSheetSwipe) window.SkriblSheetSwipe.cancelSlide(sheet);
overlay.hidden = false;
overKeys();
overlay.classList.add('open');
if (window.SkriblModal) window.SkriblModal.open(sheet);
if (form) sheet.focus({ preventScroll: true });
}
function close() {
overlay.classList.remove('open');
if (window.SkriblModal) window.SkriblModal.close(sheet);
var gone = function () { overlay.hidden = true; };
if (sheet && window.SkriblSheetSwipe) window.SkriblSheetSwipe.slideOut(sheet, { done: gone });
else gone();
}
openers.forEach(function (b) {
b.addEventListener('click', function (e) { e.preventDefault(); open(); });
});
if (closeBtn) closeBtn.addEventListener('click', close);
overlay.addEventListener('click', function (e) { if (e.target === overlay) close(); });
if (sheet && window.SkriblSheetSwipe) window.SkriblSheetSwipe.attach(sheet, { handle: sheet.querySelector('.menu-handle'), close: close });
document.addEventListener('keydown', function (e) {
if (e.key === 'Escape' && !overlay.hidden) close();
});
if (copyBtn) {
copyBtn.addEventListener('click', function () {
var text = body.textContent;
var done = function () {
copyBtn.textContent = 'Copied';
clearTimeout(copyBtn._t);
copyBtn._t = setTimeout(function () { copyBtn.textContent = 'Copy details'; }, 1600);
};
if (navigator.clipboard && navigator.clipboard.writeText) {
navigator.clipboard.writeText(text).then(done, function () { selectFallback(); });
} else {
selectFallback();
}
function selectFallback() {
var r = document.createRange();
r.selectNodeContents(body);
var sel = global.getSelection();
sel.removeAllRanges();
sel.addRange(r);
try { document.execCommand('copy'); done(); }
catch (e) { copyBtn.textContent = 'Select and copy'; }
}
});
}
return { open: open, close: close, collect: collect };
}
global.SkriblReport = { init: init, collect: collect };
})(window);


(function (global) {
'use strict';
var doc = global.document;
var MAX = 900;
var STALL_MS = 120;
function asked() {
try { return /[?&#]inputlog\b/.test(global.location.search + global.location.hash); } catch (e) { return false; }
}
var active = asked();
var lines = [], dropped = 0, t0 = 0, opts = null, surf = null, ui = null;
function now() { return (global.performance && performance.now) ? performance.now() : Date.now(); }
function stamp() { var s = (now() - t0) / 1000; return (s < 10 ? '  ' : s < 100 ? ' ' : '') + s.toFixed(3); }
function push(s) {
lines.push(stamp() + ' ' + s);
if (lines.length > MAX) { lines.splice(0, 100); dropped += 100; }
}
function where(el) {
if (!el || el === global || el === doc) return 'page';
if (surf && (el === surf || (surf.contains && surf.contains(el)))) return el === surf ? 'DRAWING' : 'DRAWING>' + (el.id || el.tagName.toLowerCase());
if (el.id) return '#' + el.id;
var c = typeof el.className === 'string' ? el.className.split(/\s+/)[0] : '';
return el.tagName ? el.tagName.toLowerCase() + (c ? '.' + c : '') : '?';
}
function state() {
var s = null;
try { s = opts && opts.state ? opts.state() : null; } catch (e) { return ' | state threw ' + e.message; }
if (!s) return '';
var out = [];
for (var k in s) {
if (!Object.prototype.hasOwnProperty.call(s, k)) continue;
var v = s[k];
out.push(k + (v === true ? '1' : v === false ? '0' : v == null ? '-' : typeof v === 'string' ? '=' + v : String(v)));
}
return ' | ' + out.join(' ');
}
function screenLine() {
var v = global.visualViewport, d = doc.documentElement;
var r = function (n) { return Math.round(n * 10) / 10; };
var s = 'window ' + global.innerWidth + 'x' + global.innerHeight + ', page ' + (d ? d.clientWidth + 'x' + d.clientHeight : '?')
+ ' scrolled ' + Math.round(global.scrollX || 0) + ',' + Math.round(global.scrollY || 0);
if (!v) return s + ', no visual viewport';
s += ', seen ' + r(v.width) + 'x' + r(v.height) + ' from ' + r(v.offsetLeft) + ',' + r(v.offsetTop) + ' at scale ' + r(v.scale);
var a = doc.activeElement, typing = !!a && (/^(INPUT|TEXTAREA|SELECT)$/.test(a.tagName) || a.isContentEditable);
var how = Math.abs(v.scale - 1) > 0.01 ? 'PINCHED'
: (v.offsetTop > 1 || v.offsetLeft > 1) ? 'SET OFF'
: (global.innerHeight - v.height > 1 || global.innerWidth - v.width > 1) ? 'SHORT' : '';
if (how === 'PINCHED') s += '   (pinched)';
else if (how) s += typing ? '   (' + how.toLowerCase() + ': a field has the keyboard)' : '   <-- ' + how + ', and no field has the keyboard';
return s;
}
var lastScreen = '';
function screenNow(why) {
var s = screenLine();
if (!why && s === lastScreen) return;
lastScreen = s;
push('-- ' + (why || 'screen') + ': ' + s);
}
var pending = null;
function judge() {
if (!pending) return;
var p = pending, i = p.n - dropped, s = null;
pending = null;
if (i < 0) return;
try { s = opts.state(); } catch (e) { return; }
if (s && !s.d) lines[i] += '   <-- NO STROKE';
else if (s && s.id != null && s.id !== p.id) lines[i] += '   <-- REFUSED, stroke ' + s.id + ' still down';
}
var moves = {};
function onPointer(e) {
if (e.type === 'pointermove') { moves[e.pointerId] = (moves[e.pointerId] || 0) + 1; return; }
judge();
if (e.type === 'pointerdown') screenNow();
var short = { pointerdown: 'down', pointerup: 'up', pointercancel: 'CANCEL',
gotpointercapture: 'got-capture', lostpointercapture: 'lost-capture' }[e.type] || e.type;
var m = '';
if ((e.type === 'pointerup' || e.type === 'pointercancel') && moves[e.pointerId]) {
m = ' moves ' + moves[e.pointerId]; delete moves[e.pointerId];
}
push('ptr ' + short + ' #' + e.pointerId + ' ' + (e.pointerType || '?') + (e.isPrimary ? '' : ' (not primary)')
+ ' at ' + Math.round(e.clientX) + ',' + Math.round(e.clientY) + ' on ' + where(e.target) + m + state());
if (e.type === 'pointerdown' && surf && (e.target === surf || (surf.contains && surf.contains(e.target)))) {
pending = { n: dropped + lines.length - 1, id: e.pointerId };
}
}
var tmoves = 0;
function onTouch(e) {
if (e.type === 'touchmove') { tmoves++; return; }
judge();
var ch = [], all = [];
for (var i = 0; i < e.changedTouches.length; i++) ch.push(e.changedTouches[i].identifier);
for (var j = 0; j < e.touches.length; j++) {
var t = e.touches[j];
all.push(t.identifier + ':' + where(t.target));
}
var short = { touchstart: 'start', touchend: 'end', touchcancel: 'CANCEL' }[e.type];
var m = (e.type !== 'touchstart' && tmoves) ? ' moves ' + tmoves : '';
if (e.type !== 'touchstart') tmoves = 0;
push('touch ' + short + ' [' + ch.join(',') + '] on screen ' + e.touches.length
+ (all.length ? ' (' + all.join(' ') + ')' : '') + m + state());
}
function onOther(e) {
judge();
var what = e.type === 'visibilitychange' ? (doc.hidden ? 'page hidden' : 'page shown') : e.type === 'blur' ? 'page lost focus'
: e.type === 'focus' ? 'page has focus' : e.type === 'pagehide' ? 'pagehide' : e.type === 'pageshow' ? 'pageshow'
: e.type === 'resize' ? 'resize ' + global.innerWidth + 'x' + global.innerHeight : e.type;
push('-- ' + what + state());
if (e.type === 'resize') screenNow();
}
function onTurn() {
var o = global.screen && global.screen.orientation, at = o && typeof o.angle === 'number' ? o.angle : global.orientation;
judge();
screenNow('the phone turned' + (at == null ? '' : ' (' + at + ')'));
}
function onSeen() { judge(); screenNow(); }
var errs = 0;
function onError(e) {
if (errs++ >= 10) return;
var msg = e.type === 'error' ? (e.message || 'error') : ('promise: ' + ((e.reason && e.reason.message) || e.reason));
push('!! ' + String(msg).slice(0, 160));
}
var last = 0;
function frame(t) {
if (last && !doc.hidden && t - last > STALL_MS) push('.. frame late by ' + Math.round(t - last) + ' ms' + state());
last = doc.hidden ? 0 : t;
global.requestAnimationFrame(frame);
}
function header() {
var build = '';
try { var b = doc.querySelector('script[data-build]'); build = b ? b.getAttribute('data-build') : ''; } catch (e) {}
var standalone = false;
try { standalone = global.navigator.standalone === true || global.matchMedia('(display-mode: standalone)').matches; } catch (e) {}
return [
'Skribl input log · ' + ((opts && opts.editor) || '?') + ' · build ' + (build || '?'),
new Date().toISOString() + ' · ' + global.navigator.userAgent,
'the screen now: ' + screenLine(),
'screen ' + global.innerWidth + 'x' + global.innerHeight + ' · dpr ' + (global.devicePixelRatio || 1)
+ ' · ' + (standalone ? 'Home Screen app' : 'browser tab') + ' · ' + (lines.length + dropped) + ' lines'
+ (dropped ? ' (the first ' + dropped + ' dropped)' : ''),
'state keys: d drawing, id the stroke\'s pointer, pin pinching, play playing, g strokes kept',
''
].join('\n');
}
function text() { judge(); return header() + lines.join('\n') + '\n'; }
function button(label, fn) {
var b = doc.createElement('button');
b.type = 'button';
b.textContent = label;
var s = b.style;
s.font = '600 14px/1 -apple-system, system-ui, sans-serif'; s.color = '#fff';
s.background = 'rgba(255,255,255,.16)'; s.border = '0'; s.borderRadius = '14px';
s.minHeight = '36px'; s.padding = '0 11px'; s.cursor = 'pointer';
b.addEventListener('click', fn);
return b;
}
function showText(t) {
var box = doc.createElement('div');
var s = box.style;
s.position = 'fixed'; s.inset = '12px'; s.zIndex = '2147483000'; s.display = 'flex'; s.flexDirection = 'column';
s.gap = '8px'; s.padding = '12px'; s.borderRadius = '16px'; s.background = 'rgba(20,14,36,.96)';
var area = doc.createElement('textarea');
area.value = t;
area.setAttribute('aria-label', 'The input log');
area.readOnly = true;
var a = area.style;
a.flex = '1'; a.font = '400 16px/1.35 ui-monospace, Menlo, monospace'; a.color = '#fff';
a.background = 'rgba(255,255,255,.08)'; a.border = '0'; a.borderRadius = '10px'; a.padding = '8px';
box.appendChild(area);
box.appendChild(button('Done', function () { box.remove(); }));
doc.body.appendChild(box);
area.focus(); area.select();
}
function copy(btn) {
var t = text();
function said(w) { btn.textContent = w; setTimeout(function () { btn.textContent = 'Copy log'; }, 2000); }
try {
if (global.navigator.clipboard && global.navigator.clipboard.writeText) {
global.navigator.clipboard.writeText(t).then(function () { said('Copied'); }, function () { showText(t); });
return;
}
} catch (e) {}
showText(t);
}
function pill() {
var box = doc.createElement('div');
box.id = 'skriblInputLog';
box.setAttribute('role', 'group');
box.setAttribute('aria-label', 'Input log');
var s = box.style;
s.position = 'fixed'; s.left = '8px'; s.top = 'calc(env(safe-area-inset-top, 0px) + 4px)'; s.zIndex = '2147483000';
s.display = 'flex'; s.alignItems = 'center'; s.gap = '6px'; s.padding = '3px 3px 3px 12px';
s.borderRadius = '18px'; s.background = 'rgba(20,14,36,.88)'; s.color = '#fff';
s.font = '600 13px/1 -apple-system, system-ui, sans-serif'; s.boxShadow = '0 4px 14px rgba(0,0,0,.3)';
var dot = doc.createElement('span');
dot.setAttribute('aria-hidden', 'true');
dot.style.cssText = 'width:8px;height:8px;border-radius:4px;background:#ff5a5f';
var copyBtn = button('Copy log', function () { copy(copyBtn); });
var clear = button('Clear', function () { lines = []; dropped = 0; moves = {}; tmoves = 0; pending = null; t0 = now(); push('-- cleared' + state()); });
box.appendChild(dot); box.appendChild(copyBtn); box.appendChild(clear);
doc.body.appendChild(box);
return { box: box };
}
function watch(surface, o) {
if (!active || !surface || surf) return;
surf = surface; opts = o || {};
t0 = now();
var cap = { capture: true, passive: true };
['pointerdown', 'pointermove', 'pointerup', 'pointercancel', 'gotpointercapture', 'lostpointercapture'].forEach(function (k) {
global.addEventListener(k, onPointer, cap);
});
['touchstart', 'touchmove', 'touchend', 'touchcancel'].forEach(function (k) { global.addEventListener(k, onTouch, cap); });
['blur', 'focus', 'pagehide', 'pageshow', 'resize'].forEach(function (k) { global.addEventListener(k, onOther, cap); });
doc.addEventListener('visibilitychange', onOther, cap);
global.addEventListener('orientationchange', onTurn, cap);
if (global.visualViewport && global.visualViewport.addEventListener) {
global.visualViewport.addEventListener('resize', onSeen, { passive: true });
global.visualViewport.addEventListener('scroll', onSeen, { passive: true });
}
global.addEventListener('error', onError, cap);
global.addEventListener('unhandledrejection', onError, cap);
function start() { ui = pill(); push('-- recording' + state()); screenNow(); global.requestAnimationFrame(frame); }
if (doc.body) start(); else doc.addEventListener('DOMContentLoaded', start);
}
var api = { watch: watch, on: function () { return active && !!surf; }, text: text };
global.SkriblInputLog = api;
})(window);

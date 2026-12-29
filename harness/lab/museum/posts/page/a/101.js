
(function (global) {
'use strict';
var doc = global.document, root = doc.documentElement;
var mark = doc.querySelector('[data-pull]');
if (!mark || mark.__skriblPull) return;
if (!root.classList.contains('is-app') && !root.hasAttribute('data-skribl-app')) return;
try { if (global.top !== global) return; } catch (e) { return; }
var kind = mark.getAttribute('data-pull') === 'app' ? 'app' : 'page';
var ring = mark.querySelector('.pull-ring');
var fromSel = mark.getAttribute('data-pull-from') || '';
var moves = kind === 'app' ? doc.querySelector(mark.getAttribute('data-pull-moves') || '.app') : null;
if (kind === 'app' && !moves) return;
mark.__skriblPull = true;
var READY = 64, MAX = 96, SLOP = 8, RATE = 0.5, GLIDE = 420, CATCH = 160, ASK_MS = 5000;
var AGAIN = 12, TICK = 15;
var askUrl = mark.getAttribute('data-pull-ask') || '';
var sx = 0, sy = 0, tracking = false, pulling = false, still = false, gone = false, depth = 0, deepest = 0, endT = 0;
var caught = false;
function top() {
if (kind === 'page' && global.SocialScroll) return global.SocialScroll.y();
return Math.max(global.scrollY || 0, root.scrollTop || 0);
}
function reduced() {
try { return global.matchMedia('(prefers-reduced-motion: reduce)').matches; } catch (e) { return false; }
}
function typing() {
var a = doc.activeElement;
if (!a || a === doc.body) return false;
if (a.isContentEditable) return true;
if (a.tagName === 'TEXTAREA' || a.tagName === 'SELECT') return true;
return a.tagName === 'INPUT' && !/^(button|checkbox|radio|range|submit|reset|file|color|image)$/.test(a.type || '');
}
function mayStart(t) {
if (gone || !t || !t.closest) return false;
var bare = kind === 'page' && (t === doc.body || t === root);
if (fromSel && !bare && !t.closest(fromSel)) return false;
if (top() > 0) return false;
var c = root.classList, b = doc.body.classList;
if (c.contains('skribl-sheet') || c.contains('skribl-immersive') || c.contains('skribl-fullscreen')) return false;
if (b.contains('facepad-open') || b.contains('stroking')) return false;
if (doc.fullscreenElement || doc.webkitFullscreenElement) return false;
if (global.visualViewport && global.visualViewport.scale > 1.01) return false;
if (typing()) return false;
for (var el = t; el && el !== doc.body && el !== root; el = el.parentElement) {
var cs = global.getComputedStyle(el), ta = cs.touchAction || 'auto';
if (ta === 'none' || (ta.indexOf('pan-x') >= 0 && ta.indexOf('pan-y') < 0)) return false;
if ((cs.overflowY === 'auto' || cs.overflowY === 'scroll') && el.scrollHeight > el.clientHeight + 1 && el.scrollTop > 0) return false;
}
return true;
}
function catches() {
if (askUrl && global.navigator.onLine === false) return;
try { if (global.navigator.vibrate) global.navigator.vibrate(TICK); } catch (e) {   }
if (still || !ring || !ring.animate) return;
ring.animate([{ translate: '0 0' }, { translate: '0 -5px', offset: 0.38 }, { translate: '0 1px', offset: 0.72 }, { translate: '0 0' }],
{ duration: 380, easing: 'cubic-bezier(.3,.7,.4,1)' });
}
function show(d) {
depth = d;
if (d > deepest) deepest = d;
mark.style.setProperty('--pull', Math.min(1, d / READY).toFixed(3));
mark.classList.toggle('is-ready', d >= READY);
if (d >= READY && !caught) { caught = true; catches(); }
else if (d < READY - AGAIN) caught = false;
if (still) return;
var h = kind === 'page' ? Math.max(0, d + Math.min(0, top())) : d;
mark.style.height = h + 'px';
if (moves) {
moves.style.translate = h ? '0 ' + h + 'px' : '';
moves.style.backgroundPositionY = h ? (-h) + 'px' : '';
}
}
function calm() {
if (ring && ring.getAnimations) ring.getAnimations().forEach(function (a) { a.cancel(); });
}
function begin() {
pulling = true; deepest = 0; caught = false;
clearTimeout(endT);
calm();
still = reduced();
mark.classList.remove('is-back', 'is-ready', 'is-busy');
if (moves) moves.classList.remove('pull-back');
mark.classList.toggle('is-still', still);
if (still && kind === 'app') {
var bar = fromSel ? doc.querySelector(fromSel) : null;
mark.style.setProperty('--pull-at', Math.round((bar ? bar.getBoundingClientRect().bottom : 64) + 8) + 'px');
}
mark.hidden = false;
mark.classList.add('is-pulling');
root.classList.add('pull-on');
}
function rest() {
clearTimeout(endT);
mark.hidden = true;
calm();
mark.classList.remove('is-back', 'is-ready', 'is-busy', 'is-pulling', 'is-still');
mark.style.height = '';
mark.style.removeProperty('--pull');
if (moves) { moves.classList.remove('pull-back'); moves.style.translate = ''; moves.style.backgroundPositionY = ''; }
root.classList.remove('pull-on');
depth = 0;
}
function quiet() {
if (deepest < 6) return;
function eat(e) { e.preventDefault(); e.stopPropagation(); }
global.addEventListener('click', eat, true);
setTimeout(function () { global.removeEventListener('click', eat, true); }, 400);
}
function say(name, cancelable) {
var ev;
try { ev = new global.CustomEvent(name, { bubbles: true, cancelable: cancelable }); }
catch (e) { ev = doc.createEvent('Event'); ev.initEvent(name, true, cancelable); }
return mark.dispatchEvent(ev);
}
function reach(done) {
if (!askUrl || !global.fetch) return done(true);
var over = false, ctl = null, t = 0;
function end(ok) { if (over) return; over = true; clearTimeout(t); done(ok); }
try { ctl = new global.AbortController(); } catch (e) { ctl = null; }
t = setTimeout(function () { if (ctl) ctl.abort(); end(false); }, ASK_MS);
try {
global.fetch(askUrl, { method: 'HEAD', cache: 'no-store', signal: ctl ? ctl.signal : undefined })
.then(function (r) { end(!!r && r.ok); }, function () { end(false); });
} catch (e) { end(false); }
}
function shut() {
show(0);
endT = setTimeout(rest, still ? 260 : GLIDE);
}
function settle(go) {
pulling = false; tracking = false;
mark.classList.remove('is-pulling');
quiet();
if (go) go = say('skribl:pull', true);
var deaf = go && !!askUrl && global.navigator.onLine === false;
if (deaf) go = false;
mark.classList.add('is-back');
if (moves) moves.classList.add('pull-back');
if (go) {
gone = true;
mark.classList.add('is-busy');
if (!still && ring && ring.animate) {
ring.animate([{ transform: 'rotate(0deg)' }, { transform: 'rotate(360deg)' }], { duration: 800, iterations: Infinity });
}
show(READY);
var since = Date.now();
reach(function (ok) {
if (ok) {
setTimeout(function () { global.location.reload(); }, Math.max(0, CATCH - (Date.now() - since)));
return;
}
gone = false;
shut();
say('skribl:pull-no', false);
});
return;
}
shut();
if (deaf) say('skribl:pull-no', false);
}
function onStart(e) {
if (pulling) { if (e.touches.length !== 1) settle(false); return; }
tracking = e.touches.length === 1 && mayStart(e.target);
if (tracking) { sx = e.touches[0].clientX; sy = e.touches[0].clientY; }
}
function onMove(e) {
if (!tracking) return;
if (e.touches.length !== 1) { if (pulling) settle(false); tracking = false; return; }
var dx = e.touches[0].clientX - sx, dy = e.touches[0].clientY - sy;
if (!pulling) {
if (Math.abs(dx) < SLOP && Math.abs(dy) < SLOP) return;
if (dy < SLOP || Math.abs(dx) > dy) { tracking = false; return; }
begin();
}
show(Math.max(0, Math.min(MAX, Math.round((dy - SLOP) * RATE))));
}
function onEnd(e) {
if (!tracking) return;
tracking = false;
if (pulling) settle(e.type === 'touchend' && depth >= READY);
}
var quietly = { passive: true };
global.addEventListener('touchstart', onStart, quietly);
global.addEventListener('touchmove', onMove, quietly);
global.addEventListener('touchend', onEnd, quietly);
global.addEventListener('touchcancel', onEnd, quietly);
global.addEventListener('pageshow', function (e) { if (e.persisted) { gone = false; rest(); } });
if (kind === 'page') {
var atTop = null, syncT = 0;
var sync = function () {
var now = top() <= 0;
if (now !== atTop) { atTop = now; root.classList.toggle('pull-top', now); }
};
var later = function () { clearTimeout(syncT); syncT = setTimeout(sync, 160); };
if (global.SocialScroll) global.SocialScroll.on(later);
else global.addEventListener('scroll', later, quietly);
sync();
}
})(window);

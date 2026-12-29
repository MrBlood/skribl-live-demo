
(function () {
'use strict';
function viewH() {
return (window.visualViewport && window.visualViewport.height)
? window.visualViewport.height : window.innerHeight;
}
function stuckBottom() {
var h = document.querySelector('.header');
if (!h) return 0;
var cs = getComputedStyle(h);
if (cs.position !== 'sticky' && cs.position !== 'fixed') return 0;
return (parseFloat(cs.top) || 0) + h.getBoundingClientRect().height;
}
var revealGen = 0;
function sideBox(el) {
return el && el.closest && document.body.classList.contains('drawers-beside') ? el.closest('.drawer-side') : null;
}
function revealPanelEnd(panel, behavior, dock, keep, atLeast) {
var mine = ++revealGen;
if (sideBox(panel)) {
if ((window.scrollY || 0) > 0) window.scrollTo({ top: 0, behavior: behavior || 'smooth' });
sideBox(panel).scrollTop = 0;
return;
}
function target() {
var r = panel.getBoundingClientRect();
var scroller = document.scrollingElement || document.documentElement;
var top = scroller.scrollTop;
var want = top + r.bottom - viewH() + 8;
var lid = dock && dock.offsetParent !== null ? dock.getBoundingClientRect().top - 4 : r.top - 8;
want = Math.min(want, top + lid - stuckBottom());
if (keep && !keep.hidden) {
var kr = keep.getBoundingClientRect(), kc = keep.firstElementChild;
var kTop = kc ? Math.min(kr.top, kc.getBoundingClientRect().top) : kr.top;
if (kr.height) {
var cap = want;
want = Math.min(want, top + kTop - stuckBottom() - 8);
if (atLeast) want = Math.max(want, Math.min(cap, top + atLeast.getBoundingClientRect().bottom - viewH() + 8));
}
}
var max = scroller.scrollHeight - window.innerHeight;
return Math.max(0, Math.min(want, max));
}
var acted = false;
function act() { acted = true; }
panel.addEventListener('pointerdown', act);
panel.addEventListener('keydown', act);
window.addEventListener('wheel', act, { passive: true });
setTimeout(function () {
panel.removeEventListener('pointerdown', act); panel.removeEventListener('keydown', act);
window.removeEventListener('wheel', act, { passive: true });
}, 2300);
requestAnimationFrame(function () {
if (mine !== revealGen) return;
window.scrollTo({ top: target(), behavior: behavior || 'smooth' });
});
[300, 700, 1200].forEach(function (ms) {
setTimeout(function () {
whenStill(function () {
if (mine !== revealGen || acted || panel.hidden || panel.classList.contains('eyedropper-veiled')) return;
var scroller = document.scrollingElement || document.documentElement, t = target();
if (Math.abs(t - scroller.scrollTop) > 2) scroller.scrollTop = t;
});
}, ms);
});
}
function whenStill(fn) {
var scroller = document.scrollingElement || document.documentElement;
var last = scroller.scrollTop, calm = 0, t0 = Date.now();
(function look() {
requestAnimationFrame(function () {
var y = scroller.scrollTop;
calm = Math.abs(y - last) <= 0.5 ? calm + 1 : 0;
last = y;
if (calm >= 2) { fn(); return; }
if (Date.now() - t0 < 1000) look();
});
})();
}
function hush() { revealGen++; }
function showOpened(el, o) {
if (!el) return;
o = o || {};
var mine = ++revealGen;
requestAnimationFrame(function () {
if (mine !== revealGen || el.hidden || !el.getClientRects().length) return;
var box = sideBox(el);
if (box) {
var br = box.getBoundingClientRect(), er = el.getBoundingClientRect(), at = box.scrollTop;
var tile = box.querySelector('.dp-tile[aria-expanded="true"]') || el;
var end = at + er.top + el.offsetHeight - br.bottom + 12;
var cap = at + tile.getBoundingClientRect().top - br.top - 8;
var go = Math.min(end, cap, box.scrollHeight - box.clientHeight);
if (go <= at + 1) return;
var calm = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
box.scrollTo({ top: go, behavior: calm ? 'auto' : 'smooth' });
return;
}
var scroller = document.scrollingElement || document.documentElement;
var top = scroller.scrollTop, stuck = stuckBottom();
var want = top + el.getBoundingClientRect().top + el.offsetHeight - viewH() + 12;
var dock = o.dock && o.dock.offsetParent !== null ? o.dock : null;
var lid = dock ? dock.getBoundingClientRect().top - 4 : (o.panel ? o.panel.getBoundingClientRect().top - 8 : null);
if (lid != null) want = Math.min(want, top + lid - stuck);
var keep = o.keep;
if (keep && !keep.hidden && keep.getClientRects().length) {
var kr = keep.getBoundingClientRect(), kc = keep.firstElementChild;
var kTop = kc ? Math.min(kr.top, kc.getBoundingClientRect().top) : kr.top;
if (kTop >= stuck - 1) want = Math.min(want, top + kTop - stuck - 8);
}
want = Math.min(want, scroller.scrollHeight - window.innerHeight);
if (want <= top + 1) return;
var still = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
window.scrollTo({ top: want, behavior: still ? 'auto' : 'smooth' });
});
}
function revealTop(el, behavior) {
revealGen++;
if (!el) return;
var r = el.getBoundingClientRect();
if (r.top >= stuckBottom() - 1 && r.bottom <= viewH() + 1) return;
var still = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
window.scrollTo({ top: 0, behavior: behavior || (still ? 'auto' : 'smooth') });
}
var veiledAt = null;
function veil(panel, on) {
if (!panel) return;
if (on && sideBox(panel)) return;
var scroller = document.scrollingElement || document.documentElement;
if (on) {
if (!panel.classList.contains('eyedropper-veiled')) veiledAt = scroller.scrollTop;
panel.classList.add('eyedropper-veiled');
window.scrollTo({ top: 0, behavior: 'auto' });
return;
}
if (!panel.classList.contains('eyedropper-veiled')) return;
panel.classList.remove('eyedropper-veiled');
var back = veiledAt; veiledAt = null;
requestAnimationFrame(function () {
if (panel.hidden || back == null) return;
window.scrollTo({ top: back, behavior: 'auto' });
var r = panel.getBoundingClientRect(), under = r.bottom + 8 - viewH();
var go = Math.min(under, r.top - stuckBottom() - 8);
if (go > 0) window.scrollTo({ top: back + go, behavior: 'auto' });
});
}
function attach(panel, opts) {
if (!panel) return;
opts = opts || {};
var handle = panel.querySelector('.drawer-detent-handle');
if (!handle) return;
var close = typeof opts.close === 'function' ? opts.close : null;
var dock = opts.dock || null;
function reveal() {
var b = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches
? 'auto' : 'smooth';
revealPanelEnd(panel, b);
[750, 1300].forEach(function (ms) {
setTimeout(function () {
if (!isFull() || panel.hidden || panel.classList.contains('eyedropper-veiled')) return;
var under = ceiling() - panel.getBoundingClientRect().top;
if (under > 0) (document.scrollingElement || document.documentElement).scrollTop -= under;
}, ms);
});
}
function ceiling() {
var top = stuckBottom();
if (dock && dock.offsetParent !== null) {
top += panel.getBoundingClientRect().top - dock.getBoundingClientRect().top;
}
return top + 4;
}
function fit() {
panel.classList.remove('detent-fit');
panel.style.removeProperty('--detent-room');
if (!isFull() || panel.hidden || handle.offsetParent === null) return;
var room = Math.floor(viewH() - ceiling() - 10);
if (panel.getBoundingClientRect().height <= room) return;
panel.style.setProperty('--detent-room', room + 'px');
panel.classList.add('detent-fit');
}
function isFull() { return panel.classList.contains('detent-full'); }
function setFull(v) {
v = !!v;
if (v === isFull()) return;
panel.classList.toggle('detent-full', v);
fit();
if (v) reveal();
}
(window.visualViewport || window).addEventListener('resize', function () { if (isFull()) fit(); });
panel.addEventListener('drawtile', function (e) {
if (handle.offsetParent === null) {
if (e.detail && e.detail.open && e.detail.el) showOpened(e.detail.el, { dock: dock, panel: panel, keep: e.detail.keep });
return;
}
if (!(e.detail && e.detail.open)) { requestAnimationFrame(fit); return; }
if (!isFull()) { setFull(true); return; }
fit();
reveal();
});
function tap() { if (close) close(); else setFull(!isFull()); }
var sy = null, pid = null, acted = false;
handle.addEventListener('pointerdown', function (e) {
e.preventDefault();
e.stopPropagation();
sy = e.clientY; pid = e.pointerId; acted = false;
try { handle.setPointerCapture(e.pointerId); } catch (err) {}
});
handle.addEventListener('pointermove', function (e) {
if (sy == null || e.pointerId !== pid || acted) return;
var dy = e.clientY - sy;
if (Math.abs(dy) <= 24) return;
acted = true;
if (dy < 0) setFull(true);
else if (isFull()) setFull(false);
else if (close) close();
});
handle.addEventListener('pointerup', function (e) {
if (e.pointerId !== pid) return;
if (sy != null && !acted) tap();
sy = null; pid = null;
});
handle.addEventListener('pointercancel', function (e) {
if (e.pointerId === pid) { sy = null; pid = null; }
});
handle.addEventListener('keydown', function (e) {
if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); tap(); }
});
new MutationObserver(function () {
if (panel.hidden) { panel.classList.remove('detent-full'); fit(); }
}).observe(panel, { attributes: true, attributeFilter: ['hidden'] });
}
function shrinkGently(box, change) {
var scroller = document.scrollingElement || document.documentElement;
var root = document.documentElement;
var before = box.getBoundingClientRect().height;
var held = scroller.scrollHeight;
root.style.minHeight = held + 'px';
change();
var lost = before - box.getBoundingClientRect().height;
var from = scroller.scrollTop;
var to = Math.max(0, Math.min(from, held - lost - window.innerHeight));
if (lost <= 0 || to >= from - 1) { root.style.minHeight = ''; return; }
window.scrollTo({ top: to, behavior: 'smooth' });
var t0 = Date.now();
(function wait() {
if (Math.abs(scroller.scrollTop - to) < 2 || Date.now() - t0 > 900) { root.style.minHeight = ''; return; }
requestAnimationFrame(wait);
}());
}
function holdThrough(box, change, ms) {
var scroller = document.scrollingElement || document.documentElement;
var root = document.documentElement;
if (root.style.minHeight) { change(); return; }
var before = box.getBoundingClientRect().height;
var held = scroller.scrollHeight;
root.style.minHeight = held + 'px';
change();
setTimeout(function () {
var lost = before - box.getBoundingClientRect().height;
var from = scroller.scrollTop;
var to = Math.max(0, Math.min(from, held - lost - window.innerHeight));
if (lost <= 0 || to >= from - 1) { root.style.minHeight = ''; return; }
var still = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
window.scrollTo({ top: to, behavior: still ? 'auto' : 'smooth' });
var t0 = Date.now();
(function wait() {
if (Math.abs(scroller.scrollTop - to) < 2 || Date.now() - t0 > 900) { root.style.minHeight = ''; return; }
requestAnimationFrame(wait);
}());
}, ms || 0);
}
var DRIFT = 24;
var ACTS = ['wheel', 'touchstart', 'pointerdown', 'keydown'];
function followGrowth(card, o) {
if (!card || typeof ResizeObserver === 'undefined') return;
var dock = o.dock || null, lastH = 0, gen = 0;
var landing = ['#musicBeatsRow', '#musicBarRow'].map(function (s) { return card.querySelector(s); });
function height() {
var share = 0;
landing.forEach(function (r) {
if (r && !r.hidden && r.getClientRects().length) {
share += r.getBoundingClientRect().height + (parseFloat(window.getComputedStyle(r.parentElement).rowGap) || 0);
}
});
return card.getBoundingClientRect().height - share;
}
function target() {
var scroller = document.scrollingElement || document.documentElement;
var top = scroller.scrollTop;
var want = top + card.getBoundingClientRect().bottom - viewH() + 8;
if (dock && dock.offsetParent !== null) {
want = Math.min(want, top + dock.getBoundingClientRect().top - stuckBottom() - 4);
}
return Math.max(top, Math.min(want, scroller.scrollHeight - window.innerHeight));
}
function reveal() {
var mine = ++gen;
revealGen++;
function act() { if (mine === gen) gen++; }
var opts = { capture: true, passive: true };
ACTS.forEach(function (n) { window.addEventListener(n, act, opts); });
setTimeout(function () { ACTS.forEach(function (n) { window.removeEventListener(n, act, opts); }); }, 2300);
var b = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches
? 'auto' : 'smooth';
requestAnimationFrame(function () { window.scrollTo({ top: target(), behavior: b }); });
[300, 700, 1200].forEach(function (ms) {
setTimeout(function () {
whenStill(function () {
if (mine !== gen || card.offsetParent === null) return;
var scroller = document.scrollingElement || document.documentElement;
var t = target();
if (t > scroller.scrollTop + 1) { scroller.scrollTop = t; return; }
if (!dock || dock.offsetParent === null) return;
var over = stuckBottom() + 4 - dock.getBoundingClientRect().top;
if (over > 1 && over <= DRIFT) scroller.scrollTop -= over;
});
}, ms);
});
}
var moves = new MutationObserver(function () { lastH = height(); gen++; });
[].forEach.call(card.querySelectorAll('#photoPanel, #musicPanel'), function (m) {
moves.observe(m, { attributes: true, attributeFilter: ['hidden'] });
});
var lv = card.querySelector('#musicDetail');
if (lv) moves.observe(lv, { attributes: true, attributeFilter: ['data-door'] });
var tall = card.querySelector('#musicTlStage');
if (tall) moves.observe(tall, { attributes: true, attributeFilter: ['style'] });
['#musicInTimeLine', '#musicInTimeHint'].forEach(function (s) {
var row = card.querySelector(s);
if (row) moves.observe(row, { attributes: true, attributeFilter: ['hidden'] });
});
new ResizeObserver(function () {
var held = !!document.documentElement.style.minHeight;
var h = height(), grew = !!o.current() && lastH > 0 && h > lastH + 1 && !held;
lastH = h;
if (grew) reveal();
}).observe(card);
}
window.SkriblDrawerDetent = { attach: attach, revealPanelEnd: revealPanelEnd, revealTop: revealTop, veil: veil, hush: hush, sideBox: sideBox,
showOpened: showOpened, shrinkGently: shrinkGently, holdThrough: holdThrough, followGrowth: followGrowth, stuckBottom: stuckBottom };
}());

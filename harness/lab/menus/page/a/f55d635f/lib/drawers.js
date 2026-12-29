
(function () {
'use strict';
function _el(ref) {
if (!ref) return null;
return typeof ref === 'string' ? document.getElementById(ref) : ref;
}
var machines = [];
var heldBy = null;
function holdHeight() {
var root = document.documentElement;
if (!(window.scrollY > 0) || heldBy) return;
if (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
root.style.minHeight = root.scrollHeight + 'px';
var release = function () {
clearTimeout(heldBy); heldBy = null;
window.removeEventListener('scroll', check);
root.style.minHeight = '';
};
var check = function () { if (window.scrollY <= 0) release(); };
window.addEventListener('scroll', check, { passive: true });
heldBy = setTimeout(release, 800);
}
var SIDE_W = 392, SIDE_EDGE = 16, SIDE_MS = 280, SIDE_EASE = 'cubic-bezier(.22,.8,.24,1)';
var SIDE_TAB = 24;
var tabsOn = false;
function askTabs(side) {
var CF = window.SkriblChromeFit, paper = side.glide ? document.querySelector(side.glide) : null, m = movers(side);
tabsOn = !!(CF && CF.tabs && paper && CF.tabs(paper, rowOf(side), m.length ? -(parseFloat(getComputedStyle(m[0]).left) || 0) : 0));
return tabsOn;
}
function flank() {
if (!tabsOn) return { right: SIDE_EDGE, left: SIDE_TAB };
return { right: (parseFloat(document.documentElement.style.getPropertyValue('--tabs-r')) || 0) + window.SkriblChromeFit.SIDE.tabs, left: 0 };
}
var selfResize = false;
function still() { return !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches); }
function sideBoxOf(panel) { return (panel.closest && panel.closest('.media-card')) || panel; }
function movers(side) { return side.move ? Array.prototype.slice.call(document.querySelectorAll(side.move)) : []; }
function fixedRight() {
var p = document.createElement('div');
p.style.cssText = 'position:fixed;top:0;right:0;width:0;height:0;visibility:hidden;pointer-events:none';
document.body.appendChild(p);
var x = p.getBoundingClientRect().left;
p.remove();
return x;
}
function sideFit(side) {
var cv = _el(side.canvas), m = movers(side);
if (!cv || !cv.getClientRects().length) return null;
var off = m.length ? (parseFloat(getComputedStyle(m[0]).left) || 0) : 0;
var r = cv.getBoundingClientRect(), W = fixedRight();
var left = r.left - off, right = W - (r.right - off), by = flank();
var shift = Math.max(0, by.right + SIDE_W + by.left + SIDE_EDGE - right);
if (shift > left - SIDE_EDGE) return null;
var edge = W - by.right - SIDE_W - SIDE_EDGE, under = false, more = shift;
clears(side).forEach(function (el) {
var b = el.getBoundingClientRect(), own = b.width;
clearNow.forEach(function (u) { if (u[0] === el) own = u[1]; });
var want = (b.left - off + own) - edge, most = Math.min(b.left - off, left) - SIDE_EDGE;
if (want > most) under = true; else more = Math.max(more, want);
});
if (!under) shift = more;
var top = tabsOn ? parseFloat(document.documentElement.style.getPropertyValue('--tabs-top')) || 0 : Math.max(SIDE_EDGE, r.top + (window.scrollY || 0));
return { shift: Math.ceil(shift), top: Math.round(top), under: under };
}
function clears(side) { return side.clear ? Array.prototype.slice.call(document.querySelectorAll(side.clear)) : []; }
var SIDE_MIN = 0.72;
var room = 0, roomPad = null, glidingTill = 0, glideSize = '';
function rowOf(side) { return side.row ? document.querySelector(side.row) : null; }
function setRoom(side, px) {
var row = rowOf(side);
if (!row || px === room) return;
if (px > 0) {
if (roomPad == null) { var cs = getComputedStyle(row); roomPad = [parseFloat(cs.paddingLeft) || 0, parseFloat(cs.paddingRight) || 0]; }
row.style.paddingLeft = (roomPad[0] + px / 2) + 'px';
row.style.paddingRight = (roomPad[1] + px / 2) + 'px';
} else {
row.style.paddingLeft = '';
row.style.paddingRight = '';
roomPad = null;
}
room = px;
if (side.fit) side.fit();
if (window.SkriblSidePill) window.SkriblSidePill.whole();
}
function roomNeed(side) {
var cv = _el(side.canvas), row = rowOf(side);
if (!cv || !cv.getClientRects().length || !row) return 0;
var w = cv.getBoundingClientRect().width, by = flank(), most = fixedRight() - by.right - SIDE_W - by.left - 2 * SIDE_EDGE;
if (w <= most) return 0;
if (most < SIDE_MIN * w) return null;
var cs = getComputedStyle(row);
var inside = row.clientWidth - (parseFloat(cs.paddingLeft) || 0) - (parseFloat(cs.paddingRight) || 0);
return Math.max(0, Math.ceil(inside - most)) + 2;
}
function inRow(side) {
var g = side.glide ? document.querySelector(side.glide) : null, row = rowOf(side);
if (!g || !row || !g.getClientRects().length) return null;
var a = g.getBoundingClientRect(), b = row.getBoundingClientRect();
return { el: g, x: a.left - b.left + a.width / 2, y: a.top - b.top + a.height / 2, w: a.width };
}
function glideRoom(from, to) {
if (!from || !to || !to.w || !to.el.animate || still()) return;
var s = from.w / to.w, dx = from.x - to.x, dy = from.y - to.y;
if (Math.abs(s - 1) < 0.002 && Math.abs(dx) < 0.5 && Math.abs(dy) < 0.5) return;
to.el.animate([{ transform: 'translate(' + dx + 'px,' + dy + 'px) scale(' + s + ')' }, { transform: 'none' }],
{ duration: SIDE_MS, easing: SIDE_EASE, composite: 'add' });
}
var clearNow = [];
function clearApply(side, box, fit, glide) {
var els = clears(side);
if (!els.length) return;
var was = clearNow;
clearNow = [];
els.forEach(function (el) {
el.getAnimations && el.getAnimations().forEach(function (a) { if (a.id === 'clear') a.cancel(); });
el.style.width = ''; el.style.maxWidth = ''; el.style.marginRight = '';
});
document.documentElement.style.removeProperty('--side-max');
if (fit && box && fit.under) {
var W = fixedRight(), top = Infinity;
els.forEach(function (el) {
var r = el.getBoundingClientRect(), now = parseFloat(getComputedStyle(el).left) || 0;
var reach = Math.max(0, Math.floor(W - flank().right - (r.right - now - fit.shift)));
was.forEach(function (u) { if (!glide && u[0] === el && Math.abs(u[2] - reach) <= 1) reach = u[2]; });
top = Math.min(top, r.top + (window.scrollY || 0));
if (reach < 1) return;
el.style.maxWidth = 'none';
el.style.width = (r.width + reach) + 'px';
el.style.marginRight = (-reach) + 'px';
clearNow.push([el, r.width, reach]);
});
if (top < Infinity) document.documentElement.style.setProperty('--side-max', Math.max(120, Math.floor(top - fit.top - 12)) + 'px');
}
if (!glide || still()) return;
els.forEach(function (el) {
var a = null, b = null;
was.forEach(function (u) { if (u[0] === el) a = u; });
clearNow.forEach(function (u) { if (u[0] === el) b = u; });
if (!el.animate || (!a && !b)) return;
var own = (b || a)[1];
var at = function (u) { return u ? { width: (u[1] + u[2]) + 'px', marginRight: (-u[2]) + 'px' } : { width: own + 'px', marginRight: '0px' }; };
if (!b) el.style.maxWidth = 'none';
var go = el.animate([at(a), at(b)], { duration: SIDE_MS, easing: SIDE_EASE, id: 'clear' });
if (!b) go.onfinish = function () { if (!clearNow.some(function (u) { return u[0] === el; })) el.style.maxWidth = ''; };
});
}
var leaving = null;
function sideNow(panel) {
var box = panel ? sideBoxOf(panel) : null;
if (!box || !box.classList.contains('drawer-side')) return null;
var inner = panel !== box ? panel : null;
return { box: box, inner: inner, show: getComputedStyle(box).display, showInner: inner ? getComputedStyle(inner).display : '',
h: box.getBoundingClientRect().height, top: box.scrollTop, inert: box.inert };
}
var SIDE_OUT = [{ opacity: 1, transform: 'none' }, { opacity: 0, transform: 'translateX(24px)' }];
function leave(g, tab) {
var box = g.box, l = { g: g, tab: tab, anims: [] };
box.classList.add('drawer-leaving');
box.style.setProperty('display', g.show, 'important');
if (g.inner) g.inner.style.setProperty('display', g.showInner, 'important');
box.style.height = g.h + 'px';
box.scrollTop = g.top;
box.inert = true;
l.anims.push(box.animate(SIDE_OUT, { duration: SIDE_MS, easing: SIDE_EASE, fill: 'forwards' }));
if (tab) {
tab.hidden = false;
tab.inert = true;
l.anims.push(tab.animate(SIDE_OUT, { duration: SIDE_MS, easing: SIDE_EASE, fill: 'forwards' }));
}
leaving = l;
l.anims[0].onfinish = function () { if (leaving === l) stopLeaving(); };
}
function stopLeaving() {
var l = leaving;
if (!l) return;
leaving = null;
l.anims.forEach(function (a) { a.cancel(); });
var box = l.g.box;
box.classList.remove('drawer-leaving');
box.style.removeProperty('display');
if (l.g.inner) l.g.inner.style.removeProperty('display');
box.style.height = '';
box.inert = l.g.inert;
if (l.tab) { l.tab.inert = false; l.tab.hidden = true; }
}
function sideApply(side, panel, glide, going) {
var body = document.body, root = document.documentElement;
stopLeaving();
var was = document.querySelector('.drawer-side');
var box = panel ? sideBoxOf(panel) : null, tab = side.tab || null;
if (glide && !still()) { glidingTill = Date.now() + SIDE_MS; glideSize = window.innerWidth + 'x' + window.innerHeight; }
var lifted = box && !box.classList.contains('drawer-side') ? box : null;
if (lifted) lifted.style.setProperty('position', 'absolute', 'important');
var from = glide ? inRow(side) : null, roomWas = room;
setRoom(side, 0);
askTabs(side);
var need = box ? roomNeed(side) : null;
if (!glide && need && roomWas && Math.abs(need - roomWas) <= 2) need = roomWas;
if (need) setRoom(side, need);
var fit = box && need != null ? sideFit(side) : null;
if (!fit) setRoom(side, 0);
if (lifted) lifted.style.removeProperty('position');
var prev = body.classList.contains('drawers-beside') ? (parseFloat(root.style.getPropertyValue('--side-shift')) || 0) : 0;
var next = fit ? fit.shift : 0;
if (fit && !glide && prev && Math.abs(next - prev) <= 1) next = fit.shift = prev;
if (was && (!fit || was !== box)) was.classList.remove('drawer-side');
if (fit) {
root.style.setProperty('--side-shift', next + 'px');
root.style.setProperty('--side-top', fit.top + 'px');
root.style.setProperty('--side-w', SIDE_W + 'px');
if (tab) {
if (tab.nextSibling !== box) box.parentNode.insertBefore(tab, box);
tab.hidden = tabsOn;
}
if (!box.classList.contains('drawer-side')) {
box.classList.add('drawer-side');
box.scrollTop = 0;
if (glide && !still() && box.animate) {
var into = [{ opacity: 0, transform: 'translateX(24px)' }, { opacity: 1, transform: 'none' }];
box.animate(into, { duration: SIDE_MS, easing: SIDE_EASE });
if (tab && tab.animate) tab.animate(into, { duration: SIDE_MS, easing: SIDE_EASE });
}
}
body.classList.add('drawers-beside');
} else {
if (tab) tab.hidden = true;
body.classList.remove('drawers-beside');
root.style.removeProperty('--side-shift');
}
if (room !== roomWas) glideRoom(from, inRow(side));
clearApply(side, fit ? box : null, fit, glide);
if (prev !== next) slide(side, prev, next, glide);
if (!fit && going && glide && !still() && going.box.animate) leave(going, tabsOn ? null : tab);
beside = fit ? box : null;
if (side.told) side.told();
}
var beside = null;
function slide(side, from, to, glide) {
var m = movers(side);
if (tabsOn && side.over) m = m.concat(Array.prototype.slice.call(document.querySelectorAll(side.over)));
function done() {
selfResize = true;
try { window.dispatchEvent(new Event('resize')); } finally { selfResize = false; }
}
if (!glide || still() || !m.length || !m[0].animate) { done(); return; }
var last = null;
m.forEach(function (el) {
last = el.animate([{ left: (-from) + 'px' }, { left: (-to) + 'px' }], { duration: SIDE_MS, easing: SIDE_EASE });
});
last.onfinish = done;
}
function skriblDrawers(cfg) {
homeOnSettle();
var panels = {};
var order = [];
Object.keys(cfg.panels || {}).forEach(function (name) {
var d = cfg.panels[name];
var panel = _el(d.panel);
if (!panel) return;
panels[name] = {
panel: panel,
button: _el(d.button),
openClass: d.openClass || null,
aria: !!d.aria,
onOpen: d.onOpen || null,
onClose: d.onClose || null
};
order.push(name);
});
var currentName = null;
function _set(name, open) {
var d = panels[name];
d.panel.hidden = !open;
if (d.button) {
if (d.openClass) d.button.classList.toggle(d.openClass, open);
if (d.aria) d.button.setAttribute('aria-expanded', String(open));
}
var hook = open ? d.onOpen : d.onClose;
if (hook) hook();
}
function open(name) {
if (name != null && !panels[name]) name = null;
var prev = currentName;
if (prev === name) {
if (name != null && cfg.reveal) cfg.reveal(panels[name].panel, name);
return;
}
currentName = name;
if (name == null && prev != null) holdHeight();
var going = side && prev != null ? sideNow(panels[prev].panel) : null;
if (prev != null) _set(prev, false);
if (name != null) _set(name, true);
if (side) sideApply(side, name != null && name !== 'tools' ? panels[name].panel : null, true, going);
if (cfg.reveal) cfg.reveal(name != null ? panels[name].panel : null, name);
}
var side = null;
var later = null, tab = null;
function makeTab() {
var t = document.createElement('button');
t.type = 'button';
t.className = 'drawer-tab';
t.setAttribute('aria-label', 'Close the drawer');
t.title = 'Close the drawer';
t.hidden = true;
var mark = window.SkriblMarks && window.SkriblMarks.get('chev');
if (mark) t.appendChild(mark); else t.textContent = '›';
t.addEventListener('click', function (e) {
var d = currentName != null ? panels[currentName] : null;
var keys = e.detail === 0 && document.activeElement === t;
open(null);
if (keys && d && d.button && d.button.focus) d.button.focus({ preventScroll: true });
});
document.body.appendChild(t);
return t;
}
function sideOn(s) {
if (!tab) tab = makeTab();
s.tab = tab;
if (!side) {
var again = function () {
if (currentName != null && currentName !== 'tools' && panels[currentName]) sideApply(side, panels[currentName].panel, false);
};
var rest = function () { if (side && (currentName == null || currentName === 'tools') && !room) { var was = tabsOn; if (askTabs(side) !== was && side.told) side.told(); } };
var paper = s.glide ? document.querySelector(s.glide) : null;
if (paper && window.ResizeObserver) new ResizeObserver(rest).observe(paper);
window.addEventListener('resize', function () {
if (!selfResize) rest();
if (selfResize || currentName == null || currentName === 'tools') return;
var wait = glidingTill - Date.now();
clearTimeout(later);
if (wait > 0) later = setTimeout(function () { if (window.innerWidth + 'x' + window.innerHeight !== glideSize) again(); }, wait + 20);
else requestAnimationFrame(again);
});
}
side = s;
}
var api = {
open: open,
toggle: function (name) { open(currentName === name ? null : name); },
current: function () { return currentName; },
isOpen: function (name) { return currentName === name; },
add: function (name, d) {
var panel = _el(d && d.panel);
if (!panel || panels[name]) return;
panels[name] = { panel: panel, button: _el(d.button), openClass: d.openClass || null, aria: !!d.aria,
onOpen: d.onOpen || null, onClose: d.onClose || null };
order.push(name);
},
side: sideOn,
watch: function (fn) { if (side) { side.told = function () { fn({ name: currentName, box: beside, tabs: tabsOn }); }; side.told(); } }
};
machines.push(api);
return api;
}
var touches = 0, settle = null;
function somethingOpen() {
for (var i = 0; i < machines.length; i++) if (machines[i].current() != null) return true;
var a = document.activeElement;
if (a && (/^(INPUT|TEXTAREA|SELECT)$/.test(a.tagName) || a.isContentEditable)) return true;
var shown = document.querySelectorAll('[aria-modal="true"], .menu-overlay.open, .flip-menu, .tune-shell.open');
for (var j = 0; j < shown.length; j++) {
var el = shown[j];
if (!el.hidden && el.getClientRects().length && getComputedStyle(el).visibility !== 'hidden') return true;
}
return false;
}
function goHome() {
settle = null;
if (touches || !window.matchMedia('(max-width: 640px)').matches || somethingOpen()) return;
var vv = window.visualViewport;
if ((window.scrollY || 0) > 0 || (vv && vv.offsetTop > 0)) window.scrollTo(0, 0);
}
var homeWired = false;
function homeOnSettle() {
if (homeWired || typeof window === 'undefined') return;
homeWired = true;
var later = function () { clearTimeout(settle); settle = setTimeout(goHome, 250); };
window.addEventListener('scroll', later, { passive: true });
if (window.visualViewport) window.visualViewport.addEventListener('scroll', later, { passive: true });
window.addEventListener('touchstart', function (e) { touches = e.touches.length; clearTimeout(settle); }, { passive: true });
var lift = function (e) { touches = e.touches.length; if (!touches) later(); };
window.addEventListener('touchend', lift, { passive: true });
window.addEventListener('touchcancel', lift, { passive: true });
}
skriblDrawers.anyOpen = function () { return machines.some(function (m) { return m.current() != null; }); };
skriblDrawers.beside = function () { return !!document.querySelector('body.drawers-beside .drawer-side'); };
if (typeof window !== 'undefined') window.skriblDrawers = skriblDrawers;
if (typeof module !== 'undefined' && module.exports) module.exports = { skriblDrawers: skriblDrawers };
})();


(function () {
'use strict';
var doc = document;
var inFrame = doc.documentElement.classList.contains('is-app');
function scroller() { return inFrame ? doc.body : window; }
window.SocialScroll = {
frame: inFrame,
y: function () { return inFrame ? doc.body.scrollTop : (window.scrollY || window.pageYOffset || 0); },
to: function (y, how) {
try { scroller().scrollTo({ top: y, behavior: how || 'auto' }); }
catch (e) { if (inFrame) doc.body.scrollTop = y; else window.scrollTo(0, y); }
},
by: function (dy, how) {
try { scroller().scrollBy({ top: dy, behavior: how || 'auto' }); }
catch (e) { if (inFrame) doc.body.scrollTop += dy; else window.scrollBy(0, dy); }
},
on: function (fn) { scroller().addEventListener('scroll', fn, { passive: true }); },
height: function () { return inFrame ? doc.body.scrollHeight : doc.documentElement.scrollHeight; },
view: function () { return inFrame ? doc.body.clientHeight : window.innerHeight; }
};
(function pull() {
if (!inFrame) return;
var at = doc.querySelector('[data-pull][data-pull-src]');
if (!at) return;
at.addEventListener('skribl:pull-no', function () {
var said = at.getAttribute('data-pull-nosignal');
if (said && window.SocialToast) window.SocialToast.rise(said, { plain: true });
});
var s = doc.createElement('script');
s.src = at.getAttribute('data-pull-src');
doc.head.appendChild(s);
})();
(function keepPlace() {
if (!inFrame) return;
var key = 'blooby.place:' + window.location.pathname + window.location.search, t = 0;
function save() { try { window.sessionStorage.setItem(key, String(Math.round(doc.body.scrollTop))); } catch (e) {   } }
window.SocialScroll.on(function () { clearTimeout(t); t = setTimeout(save, 120); });
window.addEventListener('pagehide', save);
var how = '';
try { how = (window.performance.getEntriesByType('navigation')[0] || {}).type || ''; } catch (e) {   }
if (how !== 'back_forward') return;
var y = 0;
try { y = +window.sessionStorage.getItem(key) || 0; } catch (e) {   }
if (!y) return;
var tries = 0;
(function put() {
if (doc.body.scrollHeight - doc.body.clientHeight >= y || ++tries > 20) doc.body.scrollTop = y;
else setTimeout(put, 50);
})();
})();
(function homeToTop() {
doc.addEventListener('click', function (e) {
var a = e.target.closest && e.target.closest('a[data-tab-home][aria-current="page"]');
if (!a || e.defaultPrevented || e.button > 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
var feed = doc.querySelector('[data-feed]');
if (!inFrame && !(feed && window.SocialHomeNew)) return;
e.preventDefault();
if (window.SocialScroll.y() <= 2 && window.SocialHomeNew) { window.SocialHomeNew.look(); return; }
var still = false;
try { still = window.matchMedia('(prefers-reduced-motion: reduce)').matches; } catch (err) {   }
window.SocialScroll.to(0, still ? 'auto' : 'smooth');
});
})();
(function siteCopied() {
var btn = null, name = '', timer = 0;
function words(b) { return b.querySelector('.mu-words b') || b.querySelector('span') || b; }
function back() {
if (!btn) return;
clearTimeout(timer);
words(btn).textContent = name;
btn.classList.remove('is-copied');
btn = null;
}
window.SocialCopied = function (b, said, spoken) {
back();
btn = b;
name = words(b).textContent;
words(b).textContent = said;
b.classList.add('is-copied');
timer = setTimeout(back, 2000);
var room = b.closest('[role=dialog]') || doc.body, line = room.querySelector('[data-copied-spoken]');
if (!line) {
line = doc.createElement('p');
line.className = 'sr';
line.setAttribute('role', 'status');
line.setAttribute('data-copied-spoken', '');
room.appendChild(line);
}
line.textContent = '';
setTimeout(function () { line.textContent = spoken || said; }, 60);
};
window.SocialCopied.back = back;
})();
(function siteToast() {
var UNDO_MS = 7000, SAY_MS = 2800;
var box = doc.querySelector('[data-site-toasts]');
var toast = box ? box.querySelector('.mu-toast') : null;
var said = toast ? toast.querySelector('[data-mute-said]') : null;
var undo = toast ? toast.querySelector('[data-mute-undo]') : null;
var holdT = 0, goneT = 0, againT = 0, onUndo = null, clearOf = null;
var LIFT_GAP = 12;
function under(sel, top, bottom, left, right) {
var hi = null;
Array.prototype.forEach.call(doc.querySelectorAll(sel), function (el) {
if (!el.getClientRects().length) return;
var r = el.getBoundingClientRect();
if (r.bottom <= 0 || r.top >= window.innerHeight) return;
if (r.bottom <= top || r.top >= bottom || r.right <= left || r.left >= right) return;
if (hi === null || r.top < hi) hi = r.top;
});
return hi;
}
function place(sel) {
box.style.setProperty('--mu-lift', '0px');
if (!sel) return;
var b = box.getBoundingClientRect(), t = toast.getBoundingClientRect(), lift = 0;
for (var i = 0; i < 6; i++) {
var hi = under(sel, b.top - lift - LIFT_GAP, b.bottom - lift + LIFT_GAP, t.left, t.right);
if (hi === null) break;
lift = b.bottom - hi + LIFT_GAP;
}
box.style.setProperty('--mu-lift', Math.round(lift) + 'px');
}
var watchT = 0;
function watch() {
if (watchT) return;
watchT = requestAnimationFrame(function () {
watchT = 0;
if (!clearOf || toast.hidden || !toast.classList.contains('is-up')) return;
var r = toast.getBoundingClientRect();
if (under(clearOf, r.top, r.bottom, r.left, r.right) !== null) fall();
});
}
window.SocialScroll.on(watch);
window.addEventListener('resize', watch);
function rise(text, then, wait, o) {
if (!toast) return;
o = o || {};
clearTimeout(holdT);
clearTimeout(goneT);
clearTimeout(againT);
wait = Math.max(0, wait || 0);
var up = !toast.hidden && toast.classList.contains('is-up');
if (up && o.clear) {
var r = toast.getBoundingClientRect();
if (under(o.clear, r.top, r.bottom, r.left, r.right) !== null) {
fall();
againT = setTimeout(function () { rise(text, then, 0, o); }, 280);
return;
}
}
onUndo = then || null;
clearOf = o.clear || null;
toast.classList.toggle('is-plain', !!o.plain);
toast.classList.toggle('is-mark', o.icon === 'mark');
toast.classList.remove('is-going');
if (!up) {
toast.classList.remove('is-up');
toast.style.setProperty('--mu-wait', (wait / 1000).toFixed(3) + 's');
toast.hidden = false;
}
said.textContent = text;
undo.hidden = !then;
if (!up) {
void toast.offsetHeight;
place(clearOf);
}
toast.classList.add('is-up');
if (then && o.focusUndo) undo.focus({ preventScroll: true });
holdT = setTimeout(fall, (then ? UNDO_MS : SAY_MS) + (up ? 0 : wait));
}
function fall() {
if (!toast || toast.hidden) return;
clearTimeout(holdT);
onUndo = null;
clearOf = null;
var had = doc.activeElement === undo;
toast.classList.add('is-going');
toast.classList.remove('is-up');
goneT = setTimeout(function () {
toast.hidden = true;
toast.classList.remove('is-going');
if (had && doc.activeElement === undo) undo.blur();
}, 260);
}
if (undo) {
undo.addEventListener('click', function () {
var then = onUndo;
onUndo = null;
if (then) then();
});
}
window.SocialToast = {
rise: function (text, o) { o = o || {}; rise(text, o.undo || null, o.wait || 0, o); },
fall: fall
};
window.SocialSay = function (line, text, near) {
if (!line) return;
if (!text) { line.textContent = ''; line.hidden = true; return; }
line.textContent = text;
line.hidden = false;
var r = line.getBoundingClientRect(), x = r.left + r.width / 2;
var painted = function (y) { var at = doc.elementFromPoint(x, y); return !!at && (at === line || line.contains(at)); };
var seen = r.height > 4 && painted(r.top + 2) && painted(r.bottom - 2);
if (seen || !toast) return;
line.textContent = '';
line.hidden = true;
rise(text, null, 0, { plain: true, clear: near || null });
};
var now = document.querySelector('[data-toast-now]');
if (now && now.textContent.trim()) {
window.SocialToast.rise(now.textContent.trim());
try {
var u = new URL(window.location.href);
if (u.searchParams.has('note')) {
u.searchParams.delete('note');
window.history.replaceState(window.history.state, '', u.pathname + u.search + u.hash);
}
} catch (e) {   }
}
})();
var desk = window.matchMedia ? window.matchMedia('(min-width: 900px)') : null;
var SETTLE_MS = 450;
function shown(el) { return !!el && el.getClientRects().length > 0; }
var RING = { phone: { rx: 20.5, ry: 4, drop: 2, gap: 2, w: 2.1 },
desk: { rx: 16.5, ry: 3.3, drop: 1.6, gap: 1.6, w: 1.7 } };
var SVGNS = 'http://www.w3.org/2000/svg';
var ringN = 0;
function ringFit(svg) {
if (!shown(svg)) return;
var ic = svg.parentNode, icon = null, i;
for (i = 0; i < ic.children.length; i++) if (ic.children[i] !== svg) { icon = ic.children[i]; break; }
if (!icon) return;
var C = desk && desk.matches ? RING.desk : RING.phone;
var R = svg.getBoundingClientRect(), r = icon.getBoundingClientRect();
var ix = r.left - R.left, iy = r.top - R.top, inkL, inkR, inkB, covered, probe = null;
if (icon.tagName.toLowerCase() === 'svg') {
var vb = icon.viewBox.baseVal, s = r.width / vb.width, grow = (C.gap + C.w / 2) / s;
var mine = icon.querySelectorAll('*'), minX = Infinity, maxX = -Infinity, maxY = -Infinity;
probe = icon.cloneNode(true);
probe.removeAttribute('class');
probe.setAttribute('style', 'position:absolute;left:-9999px;top:0;visibility:hidden;width:' + r.width + 'px;height:' + r.height + 'px');
var copies = probe.querySelectorAll('*');
for (i = 0; i < mine.length; i++) {
var cs = getComputedStyle(mine[i]), off = cs.display === 'none' || cs.visibility === 'hidden';
var sw = cs.stroke !== 'none' ? (parseFloat(cs.strokeWidth) || 0) : 0;
copies[i].removeAttribute('class');
copies[i].setAttribute('style', off ? 'display:none' : 'fill:#000;stroke:#000;stroke-linejoin:round;stroke-linecap:round;stroke-width:' + (sw + 2 * grow));
if (!off && mine[i].getBBox && !/^(g|defs|title|desc)$/i.test(mine[i].tagName)) {
try {
var bb = mine[i].getBBox();
if (bb.width || bb.height) {
minX = Math.min(minX, bb.x - sw / 2); maxX = Math.max(maxX, bb.x + bb.width + sw / 2);
maxY = Math.max(maxY, bb.y + bb.height + sw / 2);
}
} catch (e) {   }
}
}
if (!isFinite(maxY)) return;
doc.body.appendChild(probe);
inkL = ix + (minX - vb.x) * s; inkR = ix + (maxX - vb.x) * s; inkB = iy + (maxY - vb.y) * s;
var shapes = [];
copies = probe.querySelectorAll('*');
for (i = 0; i < copies.length; i++) {
if (typeof copies[i].isPointInFill === 'function' && copies[i].getAttribute('style') !== 'display:none') shapes.push(copies[i]);
}
covered = function (x, y) {
var p = probe.createSVGPoint();
p.x = vb.x + (x - ix) / s; p.y = vb.y + (y - iy) / s;
for (var k = 0; k < shapes.length; k++) if (shapes[k].isPointInFill(p) || shapes[k].isPointInStroke(p)) return true;
return false;
};
} else {
var fr = r.width / 2, fcx = ix + fr, fcy = iy + r.height / 2;
inkL = ix; inkR = ix + r.width; inkB = iy + r.height;
covered = function (x, y) { return Math.hypot(x - fcx, y - fcy) < fr + C.gap + C.w / 2; };
}
var cx = (inkL + inkR) / 2, cy = inkB + C.drop, rx = C.rx, ry = C.ry;
function at(f) { return [cx + rx * Math.cos(f), cy + ry * Math.sin(f)]; }
var N = 360, f1 = null, f2 = null, n;
for (n = 1; n < N; n++) {
var f = Math.PI + Math.PI * n / N, q = at(f);
if (covered(q[0], q[1])) { if (f1 === null) f1 = f; f2 = f; }
}
if (probe) probe.remove();
var a0 = f1 === null ? Math.PI : f1 - Math.PI / N, a1 = f1 === null ? -Math.PI : f2 + Math.PI / N - 2 * Math.PI;
var M = 160, line = [], outer = [], inner = [];
function smooth(x) { var t = Math.max(0, Math.min(1, x / 0.3)); return t * t * (3 - 2 * t); }
for (n = 0; n <= M; n++) {
var u = n / M, ph = a0 + (a1 - a0) * u, p2 = at(ph);
var nx = Math.cos(ph) / rx, ny = Math.sin(ph) / ry, nl = Math.hypot(nx, ny);
var h = (C.w / 2) * (0.2 + 0.8 * smooth(u) * smooth(1 - u));
line.push(p2[0].toFixed(2) + ' ' + p2[1].toFixed(2));
outer.push((p2[0] + h * nx / nl).toFixed(2) + ' ' + (p2[1] + h * ny / nl).toFixed(2));
inner.push((p2[0] - h * nx / nl).toFixed(2) + ' ' + (p2[1] - h * ny / nl).toFixed(2));
}
var id = svg.getAttribute('data-ring-cut') || ('ring-cut-' + (++ringN));
var cut = doc.getElementById(id);
if (!cut) {
var defs = doc.createElementNS(SVGNS, 'defs');
cut = doc.createElementNS(SVGNS, 'clipPath');
cut.setAttribute('id', id);
cut.appendChild(doc.createElementNS(SVGNS, 'path'));
defs.appendChild(cut);
svg.insertBefore(defs, svg.firstChild);
svg.setAttribute('data-ring-cut', id);
}
cut.firstChild.setAttribute('d', 'M' + outer.join('L') + 'L' + inner.reverse().join('L') + 'Z');
svg.setAttribute('viewBox', '0 0 ' + R.width + ' ' + R.height);
var pen = svg.querySelector('.ring-pen');
pen.setAttribute('d', 'M' + line.join('L'));
pen.setAttribute('clip-path', 'url(#' + id + ')');
svg.classList.add('is-fit');
}
function rings() {
var all = doc.querySelectorAll('.nav .ring');
for (var i = 0; i < all.length; i++) ringFit(all[i]);
}
rings();
[desk, window.matchMedia ? window.matchMedia('(prefers-color-scheme: dark)') : null].forEach(function (q) {
if (q && q.addEventListener) q.addEventListener('change', rings);
});
if (window.MutationObserver) new MutationObserver(rings).observe(doc.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
var ROOMS = doc.querySelector('a.top-back[data-within]'), OUT = 'blooby.within.from';
var WITHIN = ROOMS ? ROOMS.getAttribute('data-within') : null;
function ours(u) { return u.indexOf(window.location.origin + '/') === 0 ? u.slice(window.location.origin.length).split(/[?#]/)[0] : null; }
function inIt(p) { return !!p && (p === WITHIN || p.indexOf(WITHIN + '/') === 0); }
if (ROOMS && !inIt(ours(doc.referrer || ''))) {
try { window.sessionStorage.setItem(OUT, ours(doc.referrer || '') ? doc.referrer : ''); } catch (e) {   }
}
doc.addEventListener('click', function (e) {
var a = e.target && e.target.closest ? e.target.closest('a.top-back') : null;
if (!a || e.defaultPrevented || e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
var from = ours(doc.referrer || ''), out = null;
e.preventDefault();
if (a === ROOMS && window.location.pathname !== WITHIN) {
if (from === WITHIN && window.history.length > 1) window.history.back(); else window.location.replace(a.href);
return;
}
if (a === ROOMS && inIt(from)) {
try { out = window.sessionStorage.getItem(OUT); } catch (x) {   }
window.location.href = out || a.href;
return;
}
if (!from || window.history.length < 2) { window.location.replace(a.href); return; }
window.history.back();
});
var OPEN = [];
function sheetFor(wrap, o) {
o = o || {};
var sheet = wrap.querySelector('.make-sheet');
var scrim = wrap.querySelector('.make-scrim');
var openers = o.openers || [];
var behind = [doc.querySelector('body > .top'), doc.querySelector('body > .nav'), doc.getElementById('main')];
var isOpen = false, from = null, timer = 0, drag = null;
var self = {};
function mark(on) {
for (var i = 0; i < openers.length; i++) {
if (openers[i].tagName !== 'SPAN') openers[i].setAttribute('aria-expanded', on ? 'true' : 'false');
}
for (var j = 0; j < behind.length; j++) {
if (!behind[j]) continue;
if (on) behind[j].setAttribute('inert', ''); else if (!OPEN.length) behind[j].removeAttribute('inert');
}
}
function open(opener) {
if (isOpen) return;
isOpen = true;
OPEN.push(self);
from = opener || null;
clearTimeout(timer);
wrap.classList.remove('is-closing', 'is-dragging');
sheet.style.transform = '';
wrap.hidden = false;
void sheet.offsetHeight;
wrap.classList.add('is-open');
mark(true);
if (o.onOpen) o.onOpen();
var first = o.first ? o.first() : sheet.querySelector('.make-door');
if (first) first.focus({ preventScroll: true });
}
function settle() {
if (isOpen) return;
clearTimeout(timer);
var was = !wrap.hidden;
wrap.hidden = true;
wrap.classList.remove('is-closing', 'is-dragging');
sheet.style.transform = '';
if (was && o.onSettled) o.onSettled();
}
function close(quiet) {
if (!isOpen) return;
isOpen = false;
if (OPEN.indexOf(self) >= 0) OPEN.splice(OPEN.indexOf(self), 1);
drag = null;
wrap.classList.add('is-closing');
wrap.classList.remove('is-open', 'is-dragging');
sheet.style.transform = '';
mark(false);
var back = !quiet && shown(from) ? from : null;
from = null;
if (back) back.focus({ preventScroll: true });
clearTimeout(timer);
timer = setTimeout(settle, SETTLE_MS);
}
scrim.addEventListener('transitionend', function (e) {
if (e.target === scrim && !isOpen) settle();
});
wrap.addEventListener('click', function (e) {
if (e.target.closest('[data-make-close]')) { close(); return; }
if (o.doorCloses !== false && e.target.closest('.make-door')) close();
});
doc.addEventListener('keydown', function (e) {
if (!isOpen || e.defaultPrevented || OPEN[OPEN.length - 1] !== self) return;
if (e.key === 'Escape') { e.preventDefault(); close(); return; }
if (e.key !== 'Tab') return;
var stops = Array.prototype.filter.call(
sheet.querySelectorAll('a[href], button:not([disabled]), input:not([disabled]):not([type=hidden]), textarea:not([disabled]), select:not([disabled]), [tabindex="0"]'), shown);
if (!stops.length) return;
var first = stops[0], last = stops[stops.length - 1], at = doc.activeElement;
if (e.shiftKey && (at === first || !sheet.contains(at))) { e.preventDefault(); last.focus(); }
else if (!e.shiftKey && (at === last || !sheet.contains(at))) { e.preventDefault(); first.focus(); }
});
window.addEventListener('pageshow', function (e) { if (e.persisted && !isOpen) settle(); });
sheet.addEventListener('touchstart', function (e) {
if (!isOpen || (desk && desk.matches) || e.touches.length !== 1 || sheet.scrollTop > 0 ||
(o.ownTouch && e.target.closest && e.target.closest(o.ownTouch))) { drag = null; return; }
drag = { y: e.touches[0].clientY, t: e.timeStamp, dy: 0, h: sheet.offsetHeight, on: false };
}, { passive: true });
sheet.addEventListener('touchmove', function (e) {
if (!drag) return;
var dy = e.touches[0].clientY - drag.y;
if (!drag.on && dy < 6) return;
if (!drag.on) { drag.on = true; drag.y += 6; dy -= 6; wrap.classList.add('is-dragging'); }
drag.dy = Math.max(0, dy);
sheet.style.transform = 'translateY(' + drag.dy + 'px)';
}, { passive: true });
function letGo(e, cancelled) {
var d = drag;
drag = null;
if (!d || !d.on) return;
var flick = d.dy > 24 && e.timeStamp - d.t < 250;
if (!cancelled && (d.dy > d.h / 4 || flick)) { close(); return; }
wrap.classList.remove('is-dragging');
sheet.style.transform = '';
}
sheet.addEventListener('touchend', function (e) { letGo(e, false); });
sheet.addEventListener('touchcancel', function (e) { letGo(e, true); });
self.open = open;
self.close = close;
self.isOpen = function () { return isOpen; };
self.sheet = sheet;
return self;
}
window.SocialSheet = sheetFor;
var REREAD_MS = 1500;
function keyboardFor(wrap, name, isOpen) {
var vv = window.visualViewport, raf = 0, until = 0, said = -1, late = [], page = window.innerHeight;
function read() {
var kb = 0, now = window.innerHeight, moved = now !== page;
page = now;
if (vv && isOpen() && Math.abs((vv.scale || 1) - 1) < 0.01) {
kb = Math.max(0, Math.round(now - vv.height - vv.offsetTop));
}
if (kb === said) return;
said = kb;
if (moved) wrap.classList.add('kb-now');
if (kb) wrap.style.setProperty('--' + name, kb + 'px');
else wrap.style.removeProperty('--' + name);
if (moved) {
void wrap.offsetHeight;
var done = function () { wrap.classList.remove('kb-now'); };
requestAnimationFrame(done);
setTimeout(done, 100);
}
}
function frame() {
raf = 0;
read();
if (Date.now() < until) raf = requestAnimationFrame(frame);
}
function watch() {
read();
until = Date.now() + REREAD_MS;
if (!raf) raf = requestAnimationFrame(frame);
while (late.length) clearTimeout(late.pop());
[250, 700, REREAD_MS + 500].forEach(function (ms) { late.push(setTimeout(read, ms)); });
}
if (vv) {
vv.addEventListener('resize', watch);
vv.addEventListener('scroll', watch);
}
window.addEventListener('resize', watch);
wrap.addEventListener('focusin', watch);
wrap.addEventListener('focusout', watch);
return { watch: watch, read: read };
}
window.SocialKeyboard = keyboardFor;
window.SocialKept = (function () {
var DAYS = 14, WAIT = 1500, made = doc.getElementById('composeSheet'), who = (made && made.getAttribute('data-keep')) || '';
var db = null;
var me = Math.random().toString(36).slice(2) + Date.now().toString(36);
var SIGN = 'blooby_kept:', seen = {}, took = {}, beside = {};
function signed(k) { try { return JSON.parse(window.localStorage.getItem(SIGN + k) || 'null'); } catch (e) { return null; } }
var NOTE_MAX = 16000;
function noted(rec) {
var out = {}, left = [];
Object.keys(rec).forEach(function (f) {
var j;
try { j = JSON.stringify(rec[f]); } catch (e) { j = null; }
if (j === undefined) return;
if (j !== null && j.length <= NOTE_MAX) out[f] = rec[f]; else left.push(f);
});
if (left.length) out['~left'] = left;
return out;
}
function sign(k, at, rec) {
var bare = JSON.stringify({ tab: me, at: at }), full = bare;
if (rec) {
try {
var j = JSON.stringify({ tab: me, at: at, last: noted(rec) });
if (j.length <= 2 * NOTE_MAX) full = j;
} catch (e) {   }
}
try { window.localStorage.setItem(SIGN + k, full); return true; } catch (e) {
try { if (full !== bare) { window.localStorage.setItem(SIGN + k, bare); return false; } } catch (e2) {   }
}
return false;
}
var ENTRY = 'bloobyKept';
function entry(k) {
try { var st = window.history.state; return (st && st[ENTRY] && st[ENTRY][k]) || null; } catch (e) { return null; }
}
function held(state) {
var out = {}, st = null;
try { st = window.history.state; } catch (e) { st = null; }
if (state && typeof state === 'object') Object.keys(state).forEach(function (f) { out[f] = state[f]; });
if (st && st[ENTRY] && !out[ENTRY]) out[ENTRY] = st[ENTRY];
return out;
}
function toEntry(k, val) {
try {
if (!val && !entry(k)) return;
var out = held(window.history.state), all = {};
Object.keys(out[ENTRY] || {}).forEach(function (f) { all[f] = out[ENTRY][f]; });
if (val) all[k] = val; else delete all[k];
if (Object.keys(all).length) out[ENTRY] = all; else delete out[ENTRY];
window.history.replaceState(out, '');
} catch (e) {   }
}
function fromEntry(k) {
var e = entry(k), out = {};
if (!e || !e.last || !(e.at > Date.now() - DAYS * 864e5)) return null;
Object.keys(e.last).forEach(function (f) { if (f !== '~left') out[f] = e.last[f]; });
(e.last['~left'] || []).forEach(function (f) { out[f] = null; });
out.at = e.at;
return out;
}
function newest(rec, n) {
if (!n || !n.last || (rec && rec.at >= n.at)) return rec;
var out = {}, left = n.last['~left'] || [];
Object.keys(n.last).forEach(function (f) { if (f !== '~left') out[f] = n.last[f]; });
left.forEach(function (f) { out[f] = rec && rec[f] !== undefined ? rec[f] : null; });
out.at = n.at;
return out;
}
function unsign(k) { try { window.localStorage.removeItem(SIGN + k); } catch (e) {   } }
function mine(k) { var n = signed(k); return !n || n.tab === me || seen[k] === n.tab + '/' + n.at; }
function waiting(k) {
var out = [], pre = SIGN + k + '~';
try {
for (var i = 0; i < window.localStorage.length; i++) {
var x = window.localStorage.key(i);
if (x && x.indexOf(pre) === 0 && x !== pre + me) out.push(x.slice(SIGN.length));
}
} catch (e) {   }
return out;
}
function join(base, others) {
others.forEach(function (o) {
if (!base) { base = o; return; }
var a = base.words || '', b = o.words || '';
if (b.trim() && a.indexOf(b) < 0) base.words = a + (a.trim() ? '\n' : '') + b;
['att', 'drawing', 'quoted'].forEach(function (f) { if (!base[f] && o[f]) base[f] = o[f]; });
});
return base;
}
function shelf(go, none) {
function on(d) {
var os;
try { os = d.transaction('kept', 'readwrite').objectStore('kept'); } catch (e) { return false; }
go(os);
return true;
}
if (!who || !window.indexedDB) { none(); return; }
if (db && on(db)) return;
db = null;
try {
var r = window.indexedDB.open('blooby-compose', 1);
r.onupgradeneeded = function () { r.result.createObjectStore('kept'); };
r.onsuccess = function () {
var d = db = r.result;
d.onversionchange = function () { d.close(); if (db === d) db = null; };
d.onclose = function () { if (db === d) db = null; };
if (!on(d)) none();
};
r.onerror = none;
} catch (e) { none(); }
}
function nothing() {   }
function key(what, as) { return (as || who) + (what ? '/' + what : ''); }
function now(os) { try { if (os.transaction.commit) os.transaction.commit(); } catch (e) {   } }
shelf(nothing, nothing);
return {
put: function (what, rec) {
rec.at = Date.now();
var k = key(what), own = k + '~' + me, at = rec.at;
var to = typeof rec.words !== 'string' || mine(k) ? k : own;
var let_ = to === k ? (took[k] || []).concat(beside[k] ? [own] : []) : [];
var noteTook = false, storeRefused = false;
function refused() { storeRefused = true; if (!noteTook) toEntry(to, { at: at, last: noted(rec) }); }
shelf(function (os) {
var tx = os.transaction;
try {
os.put(rec, to);
let_.forEach(function (x) { os.delete(x); });
} catch (e) { refused(); return; }
tx.addEventListener('abort', refused);
tx.addEventListener('complete', function () { toEntry(to, null); });
now(os);
}, refused);
noteTook = sign(to, at, rec);
if (noteTook) toEntry(to, null);
else if (storeRefused) toEntry(to, { at: at, last: noted(rec) });
if (to === k) {
seen[k] = me + '/' + at;
let_.forEach(unsign);
took[k] = [];
beside[k] = false;
} else beside[k] = true;
},
drop: function (what, as) {
var k = key(what, as), own = k + '~' + me, all = !!as || mine(k);
var let_ = (all ? [k].concat(took[k] || []) : []).concat([own]);
shelf(function (os) { let_.forEach(function (x) { os.delete(x); }); now(os); }, nothing);
let_.forEach(unsign);
let_.forEach(function (x) { toEntry(x, null); });
if (all) { took[k] = []; delete seen[k]; }
beside[k] = false;
},
get: function (what, as, late) {
return new Promise(function (ok) {
var k = key(what, as), gone = false, t = setTimeout(function () { gone = true; ok(fromEntry(k)); }, WAIT);
function say(rec) {
clearTimeout(t);
if (!rec && !gone) rec = fromEntry(k);
if (!gone) ok(rec);
else if (rec && late) late(rec);
}
function fresh(rec) { return !!rec && rec.at > Date.now() - DAYS * 864e5; }
shelf(function (os) {
var g = os.get(k);
g.onsuccess = function () {
var n = signed(k), rec = newest(g.result || null, n), names = waiting(k), left = names.length, found = [];
if (rec && !fresh(rec)) { os.delete(k); unsign(k); rec = null; }
seen[k] = n ? n.tab + '/' + n.at : '';
took[k] = [];
if (!left) { say(rec); return; }
names.forEach(function (x) {
var a = os.get(x);
a.onsuccess = a.onerror = function (e) {
if (e && e.type === 'error') e.preventDefault();
var r = newest(e && e.type === 'error' ? null : a.result || null, signed(x));
if (fresh(r) && typeof r.words === 'string') found.push({ k: x, rec: r });
else { os.delete(x); unsign(x); }
if (--left) return;
found.sort(function (p, q) { return p.rec.at - q.rec.at; });
took[k] = found.map(function (f) { return f.k; });
say(join(rec, found.map(function (f) { return f.rec; })));
};
});
};
g.onerror = function () { say(null); };
}, function () { say(null); });
});
},
held: held,
once: function (kept, typed) {
kept = kept || '';
typed = typed || '';
var k = kept.trim(), t = typed.trim();
if (!t) return kept;
if (!k) return typed;
if (k.indexOf(t) >= 0) return kept;
if (t.indexOf(k) === 0) return typed;
return kept + '\n' + typed;
}
};
})();
function padOver(wrap, o) {
o = o || {};
if (!wrap || !window.SkriblComposeHost) return null;
var frame = wrap.querySelector('.facepad-frame');
var scrim = wrap.querySelector('.facepad-scrim');
var openers = o.openers || [];
var behind = [doc.querySelector('body > .top'), doc.querySelector('body > .nav'), doc.getElementById('main')];
var from = null, timer = 0, open = false, was = [];
var heard = false, wantHelp = false, wantSheet = false, sheetOn = null;
var paceAt = 0, paceSeen = true;
function paceFrom() {
var P = window.SocialPace;
paceAt = 0;
if (!P) return;
var now = P.clock(), tap = P.tap();
paceAt = tap && now - tap >= 0 && now - tap < 1500 ? tap : now;
paceSeen = doc.visibilityState === 'visible';
}
doc.addEventListener('visibilitychange', function () { if (doc.visibilityState !== 'visible') paceSeen = false; });
function paceCount() {
var P = window.SocialPace, from = paceAt, p = null, nav = null;
paceAt = 0;
if (!P || !from || !paceSeen) return;
try { p = frame.contentWindow.performance; nav = p.getEntriesByType('navigation')[0]; } catch (e) { return; }
if (!nav || nav.type !== 'navigate' || !p.timeOrigin) return;
P.send(o.editor === 'flip' ? 'flip' : 'pad', p.timeOrigin - from, nav.responseStart, p.now());
}
function askHelp() {
wantHelp = false;
try { frame.contentWindow.postMessage({ type: 'skribl:compose:help' }, window.location.origin); }
catch (e) {   }
}
function askSheet() {
wantSheet = false;
try { frame.contentWindow.postMessage({ type: 'skribl:compose:sheet', on: sheetOn }, window.location.origin); }
catch (e) {   }
}
function moved(go) {
var was = pad.fresh();
go();
if (pad.fresh() !== was) { heard = false; wrap.classList.remove('is-ready'); paceFrom(); if (open) watch(); }
}
function forWhom(what) {
var made = doc.getElementById('composeSheet'), who = made ? made.getAttribute('data-keep') : '';
return who && what ? who + '/' + what : '';
}
function mark(on) {
for (var i = 0; i < openers.length; i++) {
if (openers[i].hasAttribute('aria-expanded')) openers[i].setAttribute('aria-expanded', on && !(o.apart && from && from !== openers[i]) ? 'true' : 'false');
}
for (var j = 0; j < behind.length; j++) {
if (!behind[j]) continue;
if (on) { was[j] = behind[j].hasAttribute('inert'); behind[j].setAttribute('inert', ''); }
else if (!was[j]) behind[j].removeAttribute('inert');
}
}
var held = null;
function hold() {
if (held !== null) return;
held = window.SocialScroll.y();
if (!window.SocialScroll.frame) doc.body.style.setProperty('--facepad-held', (-held) + 'px');
doc.body.classList.add('facepad-open');
}
function letGo() {
doc.body.classList.remove('facepad-open');
doc.body.style.removeProperty('--facepad-held');
if (held === null) return;
var y = held;
held = null;
if (window.SocialScroll.frame) { if (Math.abs(doc.body.scrollTop - y) > 1) doc.body.scrollTop = y; return; }
try { window.scrollTo({ top: y, behavior: 'instant' }); } catch (e) { window.scrollTo(0, y); }
}
function settle() {
if (open) return;
clearTimeout(timer);
wrap.hidden = true;
wrap.classList.remove('is-closing');
letGo();
}
var LATE_MS = 6000, SLOW_MS = 12000, AGAIN_MS = 2000, late = 0, back = null, since = 0;
var ours = false;
try { ours = new URL(wrap.getAttribute('data-compose') || '', window.location.href).origin === window.location.origin; }
catch (e) {   }
function inside() {
var w;
try {
w = frame.contentWindow;
if (!w || !w.location || w.location.href === 'about:blank') return 'none';
if (w.SKRIBL_COMPOSE || w.document.readyState !== 'complete') return 'coming';
return 'other';
} catch (e) { return ours ? 'lost' : 'coming'; }
}
function unwatch() {
clearTimeout(late);
late = 0;
wrap.classList.remove('is-late');
}
function away(say) {
var words = wrap.getAttribute('data-lost');
unwatch();
if (!open) return;
pad.close();
try { frame.setAttribute('src', 'about:blank'); } catch (e) {   }
if (o.onAway) o.onAway();
if (!say || !words) return;
if (o.onLost) o.onLost(words);
else if (window.SocialToast) window.SocialToast.rise(words, { plain: true });
}
function look(loaded) {
var is;
if (!open || heard) { unwatch(); return; }
is = inside();
if (is === 'lost' || is === 'other') { away(true); return; }
if (!loaded) {
wrap.classList.toggle('is-late', is === 'none' || Date.now() - since >= SLOW_MS);
late = setTimeout(look, AGAIN_MS);
}
}
function watch() {
unwatch();
if (heard) return;
since = Date.now();
late = setTimeout(look, LATE_MS);
}
frame.addEventListener('load', function () { look(true); });
(function () {
var sheet = wrap.querySelector('.facepad-sheet'), word = wrap.getAttribute('data-back');
if (!sheet || !word) return;
back = doc.createElement('button');
back.type = 'button';
back.className = 'btn facepad-back';
back.textContent = word;
back.addEventListener('click', function () { away(false); });
sheet.appendChild(back);
})();
var sheetEl = wrap.querySelector('.facepad-sheet'), waitEl = wrap.querySelector('.facepad-wait'), named = sheetEl && sheetEl.getAttribute('aria-label'), waits = waitEl && waitEl.textContent;
function saysFor(side) {
if (sheetEl && named) sheetEl.setAttribute('aria-label', wrap.getAttribute('data-name-' + side) || named);
if (waitEl) waitEl.textContent = wrap.getAttribute('data-wait-' + side) || waits;
}
var pad = window.SkriblComposeHost.create({
editor: o.editor,
bloob: wrap.hasAttribute('data-bloob'),
frame: frame,
src: wrap.getAttribute('data-compose'),
onOpen: function () {
if (open) return;
open = true;
clearTimeout(timer);
wrap.classList.remove('is-closing');
wrap.hidden = false;
hold();
void wrap.offsetHeight;
wrap.classList.add('is-open');
mark(true);
try { frame.focus({ preventScroll: true }); } catch (e) {   }
watch();
},
onClose: function () {
if (!open) return;
open = false;
unwatch();
wrap.classList.add('is-closing');
wrap.classList.remove('is-open');
mark(false);
if (from && from.getClientRects().length && from.focus) from.focus({ preventScroll: true });
from = null;
clearTimeout(timer);
timer = setTimeout(settle, SETTLE_MS);
},
onReady: function () {
heard = true;
unwatch();
wrap.classList.add('is-ready');
paceCount();
if (wantHelp) askHelp();
if (wantSheet) askSheet();
if (o.onReady) o.onReady();
},
onDone: function (payload, preview, hasAudio, lines) { if (o.onDone) o.onDone(payload, preview, hasAudio, lines); },
onArt: o.onArt ? function (payload, preview, title, made) { o.onArt(payload, preview, title, made); } : null,
onCancel: function () { if (o.onAway) o.onAway(); }
});
if (scrim) {
scrim.addEventListener('transitionend', function (e) { if (e.target === scrim && !open) settle(); });
scrim.addEventListener('click', function () {
var up = open;
pad.close();
if (up && o.onAway) o.onAway();
});
}
function begins(back, side) { from = back || null; wantHelp = false; pad.side(side); saysFor(side); }
return {
pad: pad,
open: function (back, side) {
begins(back, side);
moved(function () { pad.open(); });
},
guide: function (file, back) { begins(back); moved(function () { pad.guide(file); }); },
openDraft: function (id, back) {
begins(back); heard = false;
wrap.classList.remove('is-ready');
paceFrom();
pad.openDraft(id);
},
underlay: function (o, back) {
begins(back); heard = false;
wrap.classList.remove('is-ready');
paceFrom();
pad.underlay(o);
},
help: function (back) {
begins(back);
wantHelp = true;
moved(function () { pad.open(); });
if (heard) askHelp();
},
sheet: function (back, on) {
begins(back);
wantSheet = true;
sheetOn = /^(speed|wrap|paper|words)$/.test(on) ? on : null;
moved(function () { pad.open(); });
if (heard) askSheet();
},
art: function (x) { pad.art(x); },
refuse: function (words) { pad.refuse(words); },
keep: function (what) { pad.keep(forWhom(what)); },
forget: function (what, made) { var k = forWhom(what); if (k) pad.forget(k, made); },
kept: function () { pad.kept(); },
close: function () { pad.close(); },
isOpen: function () { return open; }
};
}
window.SocialPadOverlay = padOver;
function place(seg, now) {
var pill = seg.querySelector('.fo-slider'), btn = seg.querySelector('button[aria-pressed="true"]');
var g = seg.getBoundingClientRect(), b = btn ? btn.getBoundingClientRect() : null;
if (!pill || !b || !b.width || !g.width) { seg.removeAttribute('data-pill'); return; }
var x = Math.round((b.left - g.left - seg.clientLeft - (parseFloat(getComputedStyle(pill).left) || 0)) * 100) / 100;
var w = Math.round(b.width * 100) / 100;
var first = now || !seg.hasAttribute('data-pill');
if (first) pill.style.transition = 'none';
pill.style.transform = 'translateX(' + x + 'px)';
pill.style.width = w + 'px';
if (first) {
seg.setAttribute('data-pill', '');
void pill.offsetWidth;
pill.style.transition = '';
}
}
function choose(seg, btn) {
Array.prototype.forEach.call(seg.querySelectorAll('button'), function (b) {
b.setAttribute('aria-pressed', b === btn ? 'true' : 'false');
});
place(seg, false);
}
window.SocialPill = { choose: choose, place: place };
Array.prototype.forEach.call(doc.querySelectorAll('.fo-seg'), function (seg) {
var wide = 0;
function again() {
var w = seg.getBoundingClientRect().width;
place(seg, !wide || !w);
wide = w;
}
if (window.ResizeObserver) new ResizeObserver(again).observe(seg);
again();
if (doc.fonts && doc.fonts.ready) doc.fonts.ready.then(again);
});
function swPlace(sw, first) {
var pill = sw.querySelector('.theme-pill');
var on = sw.querySelector('button[aria-pressed="true"]');
var g = sw.getBoundingClientRect(), b = on ? on.getBoundingClientRect() : null;
if (!pill || !b || !b.width || !g.width) { sw.removeAttribute('data-pill'); return; }
var x = Math.round((b.left - g.left - sw.clientLeft - (parseFloat(getComputedStyle(pill).left) || 0)) * 100) / 100;
if (first) pill.style.transition = 'opacity 0.18s ease';
pill.style.transform = 'translateX(' + x + 'px)';
pill.style.width = (Math.round(b.width * 100) / 100) + 'px';
if (first) {
sw.setAttribute('data-pill', '');
void pill.offsetWidth;
pill.style.transition = '';
}
}
function swPress(sw, choice, first) {
Array.prototype.forEach.call(sw.querySelectorAll('button[data-choice]'), function (b) {
b.setAttribute('aria-pressed', b.getAttribute('data-choice') === choice ? 'true' : 'false');
});
swPlace(sw, first || !sw.hasAttribute('data-pill'));
}
function swSays(line, choice) {
if (line) line.textContent = line.getAttribute('data-says-' + choice) || '';
}
function swWatch(sw) {
if (!window.ResizeObserver) return;
var wide = 0;
new ResizeObserver(function () {
var w = sw.getBoundingClientRect().width;
if (w && (sw.hasAttribute('data-pill') ? wide && w !== wide : true)) swPlace(sw, true);
wide = w;
}).observe(sw);
}
window.SocialSwitch = { place: swPlace, press: swPress, says: swSays, watch: swWatch };
window.SocialGround = function (wrap, player) {
if (!wrap) return;
var g = player && typeof player.ground === 'function' ? player.ground() : null;
if (typeof g === 'string' && /^#(?:[0-9a-f]{3}|[0-9a-f]{6})$/i.test(g)) wrap.style.setProperty('--plate-ground', g.toLowerCase());
else wrap.style.removeProperty('--plate-ground');
};
function word(key) {
var w = doc.querySelector('[data-word="' + key + '"]');
return w ? w.textContent : '';
}
var WRITERS = {};
function said_(kind, o, d) { return (WRITERS[kind] = WRITERS[kind] || new Intl.DateTimeFormat(undefined, o)).format(d); }
window.SocialWhen = function (root) {
var now = Date.now(), year = new Date(now).getFullYear();
function day(d) {
return d.getFullYear() === year ? said_('day', { month: 'short', day: 'numeric' }, d)
: said_('year', { month: 'short', day: 'numeric', year: 'numeric' }, d);
}
Array.prototype.forEach.call((root || doc).querySelectorAll('time[data-when]'), function (t) {
var d = new Date(t.getAttribute('datetime'));
if (isNaN(d)) return;
if (t.getAttribute('data-when') === 'at') {
t.textContent = word('at').split('{day}').join(day(d))
.split('{time}').join(said_('time', { hour: 'numeric', minute: '2-digit' }, d));
return;
}
var mins = Math.floor((now - d) / 60000);
t.textContent = mins < 1 ? word('now') : mins < 60 ? mins + 'm' : mins < 1440 ? Math.floor(mins / 60) + 'h'
: mins < 10080 ? Math.floor(mins / 1440) + 'd' : day(d);
});
};
window.addEventListener('pageshow', function (e) {
var T = window.SkriblTheme;
if (e.persisted && T) T.apply(T.get());
});
var STUCK_REST_MS = 150, STUCK_TRIES = 3, STUCK_BACK_MS = 50;
function typing(el) {
if (!el || el === doc.body || el === doc.documentElement) return false;
var tag = el.tagName;
if (tag === 'TEXTAREA' || tag === 'IFRAME' || el.isContentEditable) return true;
return tag === 'INPUT' && !/^(?:button|checkbox|color|file|hidden|image|radio|range|reset|submit)$/i.test(el.type || '');
}
function viewportStuck() {
var vv = window.visualViewport;
if (!vv || Math.abs((vv.scale || 1) - 1) > 0.01) return false;
return vv.offsetTop > 0.5 || window.innerHeight - vv.height > 1;
}
function dropKeyboard() {
var a = doc.activeElement;
if (a && a.tagName !== 'IFRAME' && typing(a) && a.blur) a.blur();
}
(function watchViewport() {
var rest = 0, back = 0, tries = 0, fingers = 0, how = '';
function settle() {
rest = 0;
var byFinger = false;
try { byFinger = window.matchMedia('(pointer: coarse)').matches; } catch (e) {   }
if (!byFinger) return;
if (!viewportStuck()) { tries = 0; how = ''; return; }
var vv = window.visualViewport;
var now = Math.round(vv.offsetTop) + '/' + Math.round(window.innerHeight - vv.height);
if (now !== how) { how = now; tries = 0; }
if (tries >= STUCK_TRIES || fingers || typing(doc.activeElement)) return;
var page = doc.scrollingElement || doc.documentElement;
if (page.scrollHeight - window.innerHeight < 2) return;
tries++;
var step = window.scrollY > 0 ? -1 : 1;
window.scrollBy(0, step);
clearTimeout(back);
back = setTimeout(function () { window.scrollBy(0, -step); }, STUCK_BACK_MS);
}
function wait() { clearTimeout(rest); rest = setTimeout(settle, STUCK_REST_MS); }
function anew() { tries = 0; wait(); }
function touched(e) { fingers = e.touches ? e.touches.length : 0; wait(); }
var vv = window.visualViewport, quiet = { passive: true, capture: true };
if (vv) {
vv.addEventListener('resize', wait);
vv.addEventListener('scroll', wait);
}
window.addEventListener('scroll', wait, { passive: true });
window.addEventListener('pageshow', anew);
doc.addEventListener('visibilitychange', anew);
doc.addEventListener('focusout', anew, true);
doc.addEventListener('touchstart', touched, quiet);
doc.addEventListener('touchend', touched, quiet);
doc.addEventListener('touchcancel', touched, quiet);
wait();
})();
doc.addEventListener('touchstart', function () {}, { passive: true });
doc.addEventListener('submit', function (e) { if (!e.defaultPrevented) dropKeyboard(); });
window.addEventListener('pagehide', dropKeyboard);
window.SocialViewport = { stuck: viewportStuck, drop: dropKeyboard };
doc.addEventListener('click', function (e) {
var a = e.target && e.target.closest ? e.target.closest('a[data-activity]') : null;
if (a) a.classList.add('is-seen');
});
var siteMenu = doc.getElementById('siteMenu');
var menuBtn = doc.querySelector('[data-site-menu]');
if (siteMenu && menuBtn) {
var menuApi = sheetFor(siteMenu, {
openers: [menuBtn], doorCloses: false,
first: function () { return siteMenu.querySelector('.post-act'); }
});
menuBtn.addEventListener('click', function (e) {
e.preventDefault();
menuApi.open(menuBtn);
});
siteMenu.addEventListener('click', function (e) {
if (e.target.closest('a.post-act, button.post-act[type="submit"]')) menuApi.close(true);
});
homeScreen(siteMenu, menuApi, menuBtn);
}
function homeScreen(menu, menuApi, menuBtn) {
var add = doc.getElementById('siteAddHome');
var reload = doc.getElementById('siteReload');
var steps = doc.getElementById('homeSteps');
if (!add || !reload) return;
var nav = window.navigator;
var installed = nav.standalone === true;
try { installed = installed || window.matchMedia('(display-mode: standalone)').matches; } catch (e) {   }
var apple = /iP(hone|od|ad)/.test(nav.userAgent || '') || (nav.platform === 'MacIntel' && nav.maxTouchPoints > 1);
if (installed) {
reload.hidden = false;
reload.addEventListener('click', function () {
menuApi.close(true);
window.location.reload();
});
return;
}
if (apple && steps) {
var stepsApi = sheetFor(steps, { first: function () { return steps.querySelector('.btn-primary'); } });
add.hidden = false;
add.addEventListener('click', function () {
menuApi.close(true);
var icon = steps.querySelector('img');
if (icon) icon.loading = 'eager';
stepsApi.open(menuBtn);
});
return;
}
var offer = null;
window.addEventListener('beforeinstallprompt', function (e) {
e.preventDefault();
offer = e;
add.hidden = false;
});
window.addEventListener('appinstalled', function () { offer = null; add.hidden = true; });
add.addEventListener('click', function () {
if (!offer) return;
menuApi.close(true);
offer.prompt();
offer = null;
add.hidden = true;
});
}
var make = doc.getElementById('makeSheet');
if (!make) return;
var openers = doc.querySelectorAll('[data-make]');
var api = sheetFor(make, { openers: openers });
for (var i = 0; i < openers.length; i++) {
openers[i].addEventListener('click', function (e) {
e.preventDefault();
api.open(e.currentTarget);
});
}
})();
(function () {
'use strict';
var doc = document;
function still() {
try { return window.matchMedia('(prefers-reduced-motion: reduce)').matches; } catch (err) { return false; }
}
Array.prototype.forEach.call(doc.querySelectorAll('[data-row-arrows]'), function (pair) {
var row = doc.getElementById(pair.getAttribute('data-row-arrows'));
var back = pair.querySelector('[data-row-prev]'), on = pair.querySelector('[data-row-next]');
if (!row || !back || !on) return;
function off(btn, gone) {
if (gone === btn.hasAttribute('data-off')) return;
if (gone) {
btn.setAttribute('data-off', '');
var other = btn === back ? on : back;
if (doc.activeElement === btn && !other.hasAttribute('data-off')) other.focus();
} else {
btn.removeAttribute('data-off');
}
}
function read() {
var end = row.scrollWidth - row.clientWidth;
off(back, row.scrollLeft <= 1);
off(on, row.scrollLeft >= end - 1);
}
function step(dir) {
var first = row.firstElementChild;
var gap = parseFloat(getComputedStyle(row).columnGap) || 0;
var each = first ? first.getBoundingClientRect().width + gap : row.clientWidth;
var by = Math.max(each, Math.floor((row.clientWidth - each / 2) / each) * each);
row.scrollBy({ left: dir * by, behavior: still() ? 'auto' : 'smooth' });
}
back.addEventListener('click', function () { step(-1); });
on.addEventListener('click', function () { step(1); });
row.addEventListener('scroll', read, { passive: true });
window.addEventListener('resize', read);
read();
});
})();
if (window.SkriblTooltip) window.SkriblTooltip.init();
(function () {
'use strict';
var doc = document;
function lines(root) {
if (root.nodeType !== 1) return [];
var out = Array.prototype.slice.call(root.querySelectorAll('.gal-line[data-fold]'));
if (root.matches('.gal-line[data-fold]')) out.push(root);
return out;
}
if (!window.ResizeObserver || !window.MutationObserver) {
lines(doc.body).forEach(function (l) { l.setAttribute('data-fold', 'one'); });
return;
}
function fold(tiles) {
var read = [];
tiles.forEach(function (t) {
var l = t.querySelector(':scope > .gal-line[data-fold]'), said = l && l.querySelector(':scope > .gal-said');
if (said && t.clientWidth) read.push([l, said]);
});
read.forEach(function (r) { r[0].setAttribute('data-fold', ''); });
var two = read.map(function (r) { return r[1].scrollWidth > r[1].clientWidth + 0.5; });
read.forEach(function (r, i) { r[0].setAttribute('data-fold', two[i] ? 'two' : 'one'); });
}
var watch = new ResizeObserver(function (seen) {
fold(seen.map(function (e) { return e.target; }));
});
lines(doc.body).forEach(function (l) { watch.observe(l.parentNode); });
new MutationObserver(function (changes) {
changes.forEach(function (c) {
Array.prototype.forEach.call(c.addedNodes, function (n) {
lines(n).forEach(function (l) { if (l.parentNode) watch.observe(l.parentNode); });
});
Array.prototype.forEach.call(c.removedNodes, function (n) {
lines(n).forEach(function (l) { if (l.parentNode) watch.unobserve(l.parentNode); });
});
});
}).observe(doc.body, { childList: true, subtree: true });
if (doc.fonts && doc.fonts.ready) {
doc.fonts.ready.then(function () { fold(lines(doc.body).map(function (l) { return l.parentNode; })); });
}
})();
(function () {
'use strict';
var doc = document, tip = doc.querySelector('[data-tv-tip]');
var tv = tip && doc.querySelector('header.top .top-tv');
if (!tip || !tv) return;
var KEY = 'blooby.tvTip', SHOW_MS = 6000;
try { if (window.localStorage.getItem(KEY) === '1') return; } catch (e) { return; }
var root = doc.documentElement, upT = 0, goneT = 0, shown = false;
function seen() { var r = tv.getBoundingClientRect(); return r.width > 0 && r.height > 0 && getComputedStyle(tv).visibility !== 'hidden'; }
function go() {
if (!shown) return;
shown = false;
clearTimeout(goneT);
['pointerdown', 'keydown', 'scroll'].forEach(function (t) { window.removeEventListener(t, go, true); });
tip.classList.remove('is-up');
setTimeout(function () { tip.hidden = true; }, 260);
}
function show() {
if (shown || !seen() || root.classList.contains('is-splashing')) return;
try { window.localStorage.setItem(KEY, '1'); } catch (e) { return; }
shown = true;
tip.hidden = false;
requestAnimationFrame(function () { requestAnimationFrame(function () { tip.classList.add('is-up'); }); });
['pointerdown', 'keydown', 'scroll'].forEach(function (t) { window.addEventListener(t, go, { capture: true, passive: true }); });
goneT = setTimeout(go, SHOW_MS);
}
function soon() { clearTimeout(upT); upT = setTimeout(show, 700); }
if (root.classList.contains('is-splashing') && window.MutationObserver) {
var mo = new MutationObserver(function () {
if (!root.classList.contains('is-splashing')) { mo.disconnect(); soon(); }
});
mo.observe(root, { attributes: true, attributeFilter: ['class'] });
} else {
soon();
}
})();
(function stopwatch() {
'use strict';
var doc = document, at = doc.querySelector('meta[name="social-pace"]');
var tokenMeta = doc.querySelector('meta[name="social-csrf"]');
var perf = window.performance;
if (!at || !tokenMeta || !perf || !perf.getEntriesByType || !window.fetch) return;
if (!(window.matchMedia && window.matchMedia('(pointer: coarse)').matches)) return;
var KEY = 'blooby.tap', TAP_MOST = 15000;
var launch = doc.documentElement.classList.contains('is-splashing');
var unseen = doc.visibilityState !== 'visible';
doc.addEventListener('visibilitychange', function () { if (doc.visibilityState !== 'visible') unseen = true; });
function clock() { return perf.timeOrigin ? perf.timeOrigin + perf.now() : Date.now(); }
function send(page, lead, first, shown) {
if (lead < 0 && lead > -50) lead = 0;
if (!(lead >= 0 && lead <= TAP_MOST && first >= 0 && shown > 0 && first <= shown)) return;
try {
window.fetch(at.getAttribute('content'), {
method: 'POST', credentials: 'same-origin', keepalive: true,
headers: { 'Content-Type': 'application/json', 'X-Social-CSRF': tokenMeta.getAttribute('content') },
body: JSON.stringify({ page: page, lead: Math.round(lead), first: Math.round(first), shown: Math.round(shown) })
}).catch(function () {   });
} catch (err) {   }
}
var tapped = 0;
window.SocialPace = { clock: clock, tap: function () { return tapped; }, send: send };
doc.addEventListener('click', function (e) {
tapped = clock();
var a = e.target && e.target.closest ? e.target.closest('a[href]') : null;
if (!a || e.button > 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
if (a.target && a.target !== '_self') return;
if (a.origin !== window.location.origin || a.hasAttribute('download')) return;
try { window.sessionStorage.setItem(KEY, JSON.stringify({ t: clock(), to: a.pathname })); } catch (err) {   }
}, true);
var rec = null;
try { rec = JSON.parse(window.sessionStorage.getItem(KEY) || 'null'); window.sessionStorage.removeItem(KEY); } catch (err) { rec = null; }
if (launch || !rec || rec.to !== window.location.pathname) return;
function count(paint) {
var nav = perf.getEntriesByType('navigation')[0];
if (unseen || !nav || nav.type !== 'navigate' || !perf.timeOrigin) return;
send(at.getAttribute('data-page'), perf.timeOrigin - rec.t, nav.responseStart, paint.startTime);
}
function painted(then) {
var got = perf.getEntriesByName ? perf.getEntriesByName('first-contentful-paint')[0] : null;
if (got) { then(got); return; }
if (!window.PerformanceObserver) return;
try {
var t = 0, po = new window.PerformanceObserver(function (list) {
var e = list.getEntriesByName('first-contentful-paint')[0];
if (!e) return;
po.disconnect();
clearTimeout(t);
then(e);
});
po.observe({ type: 'paint', buffered: true });
t = setTimeout(function () { po.disconnect(); }, 10000);
} catch (err) {   }
}
function soon() {
painted(function (paint) {
if (window.requestIdleCallback) window.requestIdleCallback(function () { count(paint); }, { timeout: 4000 });
else setTimeout(function () { count(paint); }, 1200);
});
}
if (doc.readyState === 'complete') soon();
else window.addEventListener('load', function () { setTimeout(soon, 0); });
})();
(function () {
'use strict';
var at = document.querySelector('meta[name="social-no-signal"]');
if (!at || !('serviceWorker' in navigator)) return;
var app = navigator.standalone === true;
try { app = app || window.matchMedia('(display-mode: standalone)').matches; } catch (e) {   }
if (!app) return;
function ask() {
try { navigator.serviceWorker.register(at.getAttribute('content'), { scope: at.getAttribute('data-scope') || '/' }).catch(function () {}); }
catch (e) {   }
}
if (document.readyState === 'complete') ask();
else window.addEventListener('load', ask);
})();


(function (global) {
'use strict';
var doc = global.document;
if (!doc || !global.SkriblFullBar || !global.SkriblImmersive) return;
doc.documentElement.classList.add('skribl-postfull');
function stageOf(box) {
var st = box.parentNode;
if (st && st.classList && st.classList.contains('skribl-post-stage')) return st;
st = doc.createElement('div');
st.className = 'skribl-post-stage';
box.parentNode.insertBefore(st, box);
var two = st.previousElementSibling;
if (two && two.matches('[data-skribl-two], [data-skribl-name]')) st.appendChild(two);
st.appendChild(box);
return st;
}
function boxOf(btn) {
var line = btn.closest('.skribl-inline-line'), p = line && line.previousElementSibling;
if (p && p.classList.contains('skribl-inline-line')) p = p.previousElementSibling;
if (!p) return null;
return p.matches('[data-skribl-inline]') ? p : p.querySelector('[data-skribl-inline]');
}
function meta(box) {
try { return JSON.parse(box.getAttribute('data-skribl-full') || 'null') || {}; } catch (e) { return {}; }
}
function traps(s) {
return s.zIndex !== 'auto' || s.isolation === 'isolate' || +s.opacity < 1 || s.transform !== 'none'
|| s.filter !== 'none' || (s.backdropFilter || s.webkitBackdropFilter || 'none') !== 'none'
|| s.willChange !== 'auto' || (s.contain || 'none') !== 'none' || s.mixBlendMode !== 'normal'
|| s.perspective !== 'none' || s.clipPath !== 'none' || (s.maskImage || s.webkitMaskImage || 'none') !== 'none'
|| (s.contentVisibility || 'visible') !== 'visible';
}
function lift(st, on) {
for (var a = st.parentElement; a && a !== doc.body; a = a.parentElement) {
if (!on) a.classList.remove('skribl-unstack');
else if (traps(global.getComputedStyle(a))) a.classList.add('skribl-unstack');
}
}
function make(st, box, pl) {
var big = false, m = meta(box), it = {};
function now() { return pl.up ? pl.up() : pl; }
it.bar = global.SkriblFullBar.attach(st, {
player: function () { return big ? now() : null; },
meta: function () { return m; },
onExit: function () { it.imm.close(); }
});
st.addEventListener('skribl:leavefull', function () { if (it.imm.isOn()) it.imm.close(); });
if (typeof m.next === 'string' && /^\/(?!\/)/.test(m.next)) {
var down = null;
st.addEventListener('pointerdown', function (e) {
down = big && e.isPrimary && !(e.target.closest && e.target.closest('.skfull-band, .skfull-btn, button, [role="slider"]'))
? { x: e.clientX, y: e.clientY, t: Date.now() } : null;
}, { passive: true });
st.addEventListener('pointerup', function (e) {
var d = down; down = null;
if (!d || !big) return;
var dx = e.clientX - d.x, dy = e.clientY - d.y;
if (dy <= -70 && Math.abs(dx) < Math.abs(dy) * 0.6 && Date.now() - d.t < 700) global.location.assign(m.next);
}, { passive: true });
doc.addEventListener('keydown', function (e) {
if (big && e.key === 'ArrowDown' && !e.altKey && !e.ctrlKey && !e.metaKey) { e.preventDefault(); global.location.assign(m.next); }
});
}
it.imm = global.SkriblImmersive.attach(st, { onChange: function (on) {
big = !!on;
lift(st, big && st.classList.contains('is-immersive-page'));
box.classList.toggle('is-immersive', big);
box.classList.toggle('is-bare', big);
if (big) {
if (now() === pl && !pl.state().loaded) pl.play();
it.bar.running(true);
var go = it.bar.el.querySelector('.player-btn.primary');
if (go) { try { go.focus({ preventScroll: true }); } catch (e) {} }
return;
}
it.bar.running(false);
it.bar.sync();
if (pl.unband) pl.unband();
(it.at || []).forEach(function (q) { if (q[0].scrollTop !== q[1]) q[0].scrollTo({ top: q[1], behavior: 'instant' }); });
if (it.from && it.from.isConnected) {
try { it.from.focus({ preventScroll: true }); } catch (e) {}
}
} });
return it;
}
function where(el) {
var out = [], all = doc.scrollingElement, a;
for (a = el; a; a = a.parentElement) if (a.scrollTop > 0) out.push([a, a.scrollTop]);
if (all && all.scrollTop > 0 && !out.some(function (q) { return q[0] === all; })) out.push([all, all.scrollTop]);
return out;
}
function open(btn) {
var box = boxOf(btn), pl = box && box._skriblInline;
if (!pl) return;
var at = where(btn), st = stageOf(box);
if (!st._skFull) st._skFull = make(st, box, pl);
st._skFull.from = btn;
if (!st._skFull.imm.isOn()) st._skFull.at = at;
if (!st._skFull.imm.isOn()) st._skFull.imm.toggle();
}
doc.addEventListener('click', function (e) {
var b = e.target && e.target.closest && e.target.closest('.skribl-inline-full');
if (!b) return;
e.preventDefault();
open(b);
}, true);
})(window);

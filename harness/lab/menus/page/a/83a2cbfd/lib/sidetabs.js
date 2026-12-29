
(function (global) {
'use strict';
var doc = global.document, el = doc.getElementById('sideTabs');
if (!el) return;
var root = doc.documentElement, tabs = [].slice.call(el.querySelectorAll('.sd-tab')), ctl = null, box = null, seen = null;
function shown() { return root.classList.contains('side-tabs-on'); }
function named(name) { return tabs.filter(function (t) { return t.getAttribute('data-drawer') === name; })[0] || null; }
function measure() {
if (!box) return;
var h = box.offsetHeight, own = el.offsetHeight;
el.style.setProperty('--sd-join', Math.min(h, own) + 'px');
root.style.setProperty('--sd-foot', h > own ? '16px' : '0px');
el.classList.toggle('is-short', h >= own);
}
function told(s) {
var t = s.name && named(s.name), was = el.classList.contains('has-open');
tabs.forEach(function (x) { x.setAttribute('aria-expanded', String(x === t)); });
el.classList.toggle('sd-glide', !!(t && was));
if (t) el.style.setProperty('--sd-at', String([].indexOf.call(t.parentNode.children, t)));
el.classList.toggle('has-open', !!t);
if (s.box !== box) {
if (seen && box) seen.unobserve(box);
box = s.tabs ? s.box : null;
if (seen && box) seen.observe(box);
}
el.classList.toggle('is-out', !!box);
measure();
}
function press(t) {
var name = t.getAttribute('data-drawer');
if (ctl.isOpen(name)) { ctl.open(null); return; }
var text = doc.querySelector('#shapeSeg [data-shape="text"]');
if (name === 'text' && text) { text.click(); return; }
if (name === 'draw') {
var on = doc.querySelector('#toolGroup > .tool-btn.active'), kind = on && on.getAttribute('data-tool'), pen = doc.getElementById('penToolBtn');
if (pen && kind && kind !== 'pen' && kind !== 'fill' && !(kind === 'shape' && !(text && text.classList.contains('active')))) pen.click();
}
ctl.open(name);
}
function level(e) {
if (e.clientX < global.innerWidth - 16 || !shown() || (e.target !== root && e.target.closest && e.target.closest('button, a, input, canvas, .side-tabs, [role="dialog"], [role="region"]'))) return null;
var r = el.getBoundingClientRect();
if (e.clientX < r.right || e.clientY < r.top || e.clientY > r.bottom) return null;
return tabs.filter(function (t) { var b = t.getBoundingClientRect(); return getComputedStyle(t.parentNode).visibility !== 'hidden' && e.clientY >= b.top - 1 && e.clientY <= b.bottom + 1; })[0] || null;
}
function mirror(out) {
var src = doc.getElementById(out.getAttribute('data-mirrors'));
if (!src) return;
var go = function () { out.hidden = src.hidden; out.classList.toggle('pending', src.classList.contains('pending')); };
new MutationObserver(go).observe(src, { attributes: true, attributeFilter: ['hidden', 'class'] });
go();
}
function icons() {
[['blstyle', 'blStyleBtn'], ['blsize', 'blSizeBtn'], ['blink', 'blInkBtn']].forEach(function (p) {
var t = named(p[0]), b = doc.getElementById(p[1]), svg = b && b.querySelector('svg');
if (t && svg && !t.querySelector('svg')) t.insertBefore(svg.cloneNode(true), t.firstChild);
});
}
function attach(o) {
if (ctl || !o || !o.ctl || !o.ctl.watch) return;
ctl = o.ctl;
if (global.ResizeObserver) { seen = new ResizeObserver(measure); seen.observe(el); }
ctl.watch(told);
el.addEventListener('click', function (e) { var t = e.target.closest('.sd-tab'); if (t) press(t); });
el.addEventListener('mousedown', function (e) { var a = doc.activeElement; if (a && a.tagName === 'TEXTAREA' && doc.body.classList.contains('on-bloob')) e.preventDefault(); });
doc.addEventListener('click', function (e) { var t = level(e); if (t) t.click(); });
root.addEventListener('pointermove', function (e) { var on = !!level(e); if (on !== (root.style.cursor === 'pointer')) root.style.cursor = on ? 'pointer' : ''; }, { passive: true });
[].forEach.call(el.querySelectorAll('[data-mirrors]'), mirror);
new MutationObserver(function () { if (doc.body.classList.contains('on-bloob')) icons(); }).observe(doc.body, { attributes: true, attributeFilter: ['class'] });
if (el.sdEarly) { var go = function () { var t = el.sdEarly; el.sdEarly = null; if (t) press(t); }; if (doc.readyState === 'loading' || doc.readyState === 'interactive') doc.addEventListener('DOMContentLoaded', go, { once: true }); else go(); }
}
global.SkriblSideTabs = { attach: attach };
})(window);


(function () {
'use strict';
var SLOP = 6;
function preset(name) {
var B = window.SkriblBrush;
if (B && B.PRESETS && B.PRESETS[name]) return B.PRESETS[name];
return { width: 1, alpha: 1, taper: 0 };
}
var NIB = 'M -3.9 -7 L 3.9 -7 L 5.3 0.8 C 4.6 5.4 2.3 9.8 0 14.4 C -2.3 9.8 -4.6 5.4 -5.3 0.8 Z';
var COLLAR = 'M -4.4 -10.6 L 4.4 -10.6 L 4.4 -8.3 L -4.4 -8.3 Z';
var TIP = 14.4;
var CLEAR_WATER = '#8db4ec';
function paint(c, s) {
if (!c || !c.getContext) return;
var dpr = window.devicePixelRatio || 1;
var w = c.clientWidth || 50, h = c.clientHeight || 36;
if (c.width !== Math.round(w * dpr) || c.height !== Math.round(h * dpr)) {
c.width = Math.round(w * dpr); c.height = Math.round(h * dpr);
}
var x = c.getContext('2d');
x.setTransform(dpr, 0, 0, dpr, 0, 0);
x.clearRect(0, 0, w, h);
var ink = s.color || '#ffffff';
var W = window.SkriblWatercolor, B = window.SkriblBrush, wet = s.brush === 'watercolor' && W && B && B.water;
if (wet) { var paints = B.water().p; ink = paints.length ? W.hex(paints, 0.7) : CLEAR_WATER; }
var nibInk = '';
try { nibInk = getComputedStyle(c).getPropertyValue('--pen-nib').trim(); } catch (e) {}
var p = preset(s.brush || 'pen');
var op = typeof s.opacity === 'number' && !wet ? s.opacity : 1;
var cx = w * 0.64, cy = h * 0.40;
var tx = cx - TIP / Math.SQRT2, ty = cy + TIP / Math.SQRT2;
var width = Math.max(1.2, Math.min((s.size || 5) * p.width * 0.4, 4));
x.save();
x.globalAlpha = Math.max(0.15, op * p.alpha);
x.strokeStyle = ink; x.lineCap = 'round'; x.lineJoin = 'round'; x.lineWidth = width;
if ((s.brush || '') === 'airbrush') { x.shadowColor = ink; x.shadowBlur = Math.min(width * 1.6, 8); x.globalAlpha = Math.max(0.3, op * 0.6); }
if ((s.brush || '') === 'pencil') x.setLineDash([2.2, 1.3]);
x.beginPath(); x.moveTo(tx, ty);
x.bezierCurveTo(tx - 6, ty + 3, tx - 10, ty - 3, tx - 17, ty);
x.stroke();
x.restore();
var body = new Path2D(NIB), collar = new Path2D(COLLAR);
x.save();
x.translate(cx, cy); x.rotate(Math.PI / 4);
x.fillStyle = nibInk || '#f1f2f6';
x.fill(body); x.fill(collar);
x.save(); x.clip(body);
x.fillStyle = ink; x.fillRect(-7, 9.6, 14, 6);
x.strokeStyle = ink; x.lineWidth = 1.25; x.lineCap = 'butt';
x.beginPath(); x.moveTo(0, 2.6); x.lineTo(0, TIP + 1); x.stroke();
x.restore();
x.fillStyle = ink;
x.beginPath(); x.arc(0, 1.6, 1.75, 0, Math.PI * 2); x.fill();
x.restore();
}
var bubble = null;
function readout(btn, text) {
if (!bubble) {
bubble = document.createElement('div');
bubble.className = 'swoosh-readout';
bubble.setAttribute('aria-hidden', 'true');
document.body.appendChild(bubble);
}
if (text == null) { bubble.classList.remove('on'); return; }
var r = btn.getBoundingClientRect();
bubble.textContent = text;
bubble.style.left = (r.left + r.width / 2) + 'px';
bubble.style.top = (r.top - 10) + 'px';
bubble.classList.add('on');
}
function scrub(btn, o) {
if (!btn || btn._swooshScrub) return;
btn._swooshScrub = true;
var st = null, swallow = false;
btn.addEventListener('pointerdown', function (e) {
if (e.button !== undefined && e.button > 0) return;
st = { x0: e.clientX, v0: o.get(), id: e.pointerId, moved: false };
});
window.addEventListener('pointermove', function (e) {
if (!st || e.pointerId !== st.id) return;
var dx = e.clientX - st.x0;
if (!st.moved && Math.abs(dx) < SLOP) return;
if (!st.moved) { st.moved = true; try { btn.setPointerCapture(st.id); } catch (_) {} }
var v = Math.max(o.min, Math.min(o.max, Math.round(st.v0 + dx / o.pxPerStep)));
if (v !== o.get()) o.set(v);
readout(btn, o.label ? o.label(o.get()) : String(o.get()));
e.preventDefault();
}, { passive: false });
function end(e) {
if (!st || (e && e.pointerId !== st.id)) return;
if (st.moved) swallow = true;
st = null;
readout(btn, null);
}
window.addEventListener('pointerup', end);
window.addEventListener('pointercancel', end);
btn.addEventListener('click', function (e) {
if (!swallow) return;
swallow = false;
e.stopImmediatePropagation(); e.preventDefault();
}, true);
}
function wire(o) {
var byId = function (x) { return typeof x === 'string' ? document.getElementById(x) : x; };
var canvas = byId(o.canvas), button = byId(o.button), range = byId(o.range);
var frame = 0;
function repaint() {
if (frame) return;
frame = requestAnimationFrame(function () { frame = 0; paint(canvas, o.state()); });
}
['input', 'click', 'change'].forEach(function (ev) {
document.addEventListener(ev, function (e) {
if (e.target && e.target.closest && e.target.closest(o.scope)) repaint();
});
});
['skribl:brush', 'skribl:paint'].forEach(function (ev) { document.addEventListener(ev, repaint); });
window.addEventListener('resize', repaint);
if (typeof MutationObserver !== 'undefined') {
new MutationObserver(repaint).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme', 'class'] });
if (button) new MutationObserver(repaint).observe(button, { attributes: true, attributeFilter: ['class'] });
}
try { window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', repaint); } catch (e) {}
if (button && range) scrub(button, {
get: function () { return +range.value; },
min: +range.min || 1, max: +range.max || 30, pxPerStep: 6,
set: function (v) { range.value = v; range.dispatchEvent(new Event('input', { bubbles: true })); repaint(); },
label: function (v) { return 'Size ' + v; }
});
repaint();
return repaint;
}
var WAIT = 1000;
function hop() {
var b = document.getElementById('penToolBtn');
if (!b || !b.animate) return;
if (navigator.webdriver && window.__skriblHopForce !== true) return;
var wait = typeof window.__skriblHopWait === 'number' ? window.__skriblHopWait : WAIT;
if (performance.now() <= wait) return;
if (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
if (document.documentElement.hasAttribute('data-hello-comes') && document.getElementById('skriblHello')) return;
if (document.body && document.body.classList.contains('stroking')) return;
b.animate([{ translate: '0 0' }, { translate: '0 -5px', offset: 0.38 }, { translate: '0 1px', offset: 0.72 }, { translate: '0 0' }],
{ duration: 380, easing: 'cubic-bezier(.3,.7,.4,1)' });
}
if (document.readyState !== 'complete') document.addEventListener('DOMContentLoaded', hop, { once: true });
window.SkriblPenSwoosh = { paint: paint, scrub: scrub, wire: wire };
})();

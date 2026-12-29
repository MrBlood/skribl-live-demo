
(function () {
'use strict';
var group = document.getElementById('grainGroup');
var seg = document.getElementById('grainSeg');
var spec = document.getElementById('grainSpec');
var say = document.getElementById('grainSay');
var pens = document.getElementById('grainPens');
function attach(o) {
if (!group || !seg || !o) return { show: function () {}, paint: function () {} };
var buttons = Array.prototype.slice.call(seg.querySelectorAll('[data-grain]'));
var current = '';
function light(id) {
buttons.forEach(function (b) {
var on = (b.getAttribute('data-grain') || '') === id;
b.classList.toggle('active', on);
b.setAttribute('aria-pressed', String(on));
if (on) {
if (spec) spec.textContent = b.getAttribute('data-spec') || '';
if (say) say.textContent = (b.getAttribute('data-say') || '') + ' Any colour above, Dark too.';
if (pens) { pens.textContent = b.getAttribute('data-pens') || ''; pens.hidden = !pens.textContent; }
}
});
}
function paint() {
var G = window.SkriblGrain;
if (!G || group.hidden) return;
var ground = String(o.ground() || '#0d0f14');
var dpr = Math.max(1, Math.min(3, window.devicePixelRatio || 1)), k = 0.7;
buttons.forEach(function (b) {
var c = b.querySelector('canvas.dp-art');
if (!c || !c.clientWidth) return;
var w = c.clientWidth, h = c.clientHeight;
c.width = Math.round(w * dpr); c.height = Math.round(h * dpr);
var x = c.getContext('2d');
x.setTransform(dpr, 0, 0, dpr, 0, 0);
x.fillStyle = ground; x.fillRect(0, 0, w, h);
var id = b.getAttribute('data-grain') || '';
x.setTransform(dpr * k, 0, 0, dpr * k, 0, 0);
G.draw(x, id, 'under', w / k, h / k, ground, 2.2);
G.draw(x, id, 'over', w / k, h / k, ground, 2.2);
});
}
seg.addEventListener('click', function (e) {
var b = e.target.closest ? e.target.closest('[data-grain]') : null;
if (!b || !seg.contains(b)) return;
current = b.getAttribute('data-grain') || '';
light(current);
o.pick(current);
});
var soon = function () { requestAnimationFrame(paint); };
document.addEventListener('click', function (e) {
if (e.target && e.target.closest && e.target.closest('.bg-swatch[data-bg], [data-paper]')) soon();
}, true);
document.addEventListener('input', function (e) {
if (e.target && e.target.id === 'customBgInput') soon();
}, true);
if (typeof MutationObserver !== 'undefined') {
var mo = new MutationObserver(soon);
mo.observe(group, { attributes: true, attributeFilter: ['hidden'] });
var panel = document.getElementById('drawPanel');
if (panel) mo.observe(panel, { attributes: true, attributeFilter: ['hidden'] });
new MutationObserver(soon).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
}
window.addEventListener('resize', soon);
light(current);
return {
show: function (id) {
current = (window.SkriblGrain && window.SkriblGrain.IDS.indexOf(id) >= 0) ? id : '';
light(current);
soon();
},
paint: paint
};
}
window.SkriblGrainRow = { attach: attach };
})();

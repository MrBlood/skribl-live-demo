
(function (global) {
'use strict';
var SAY = {
moving: 'The paint is still moving. Let it dry',
damp: 'The paper is still damp. Let it dry'
};
var TIP = 'Wet paint keeps moving until it dries.';
function create(o) {
var btn = o.button, letDry = o.letDry, panel = o.panel, state = null, shown = null, breath = null, tipped = false;
var still = global.matchMedia ? global.matchMedia('(prefers-reduced-motion: reduce)') : { matches: false };
var can = !!(btn && btn.animate && typeof global.KeyframeEffect !== 'undefined' && 'pseudoElement' in global.KeyframeEffect.prototype);
function breathe() {
var on = can && shown === 'moving' && !still.matches;
if (on && !breath) {
breath = btn.animate([
{ transform: 'scale(0.636)', opacity: 0.533, easing: 'ease-in-out' },
{ transform: 'scale(1)', opacity: 1, easing: 'ease-in-out' },
{ transform: 'scale(0.636)', opacity: 0.533 }
], { duration: 2400, iterations: Infinity, pseudoElement: '::before' });
} else if (!on && breath) { breath.cancel(); breath = null; }
}
var fto = 0;
function fold(s) {
clearTimeout(fto);
var g = parseFloat(global.getComputedStyle(btn.parentElement).columnGap) || 0;
btn.style.setProperty('--wet-gap', g + 'px');
if (s) {
if (btn.hidden) {
btn.setAttribute('data-state', '');
btn.hidden = false;
if (!still.matches) void btn.offsetWidth;
}
btn.setAttribute('data-state', s);
return;
}
btn.setAttribute('data-state', '');
if (still.matches || btn.hidden) { btn.hidden = true; return; }
fto = global.setTimeout(function () { if (!shown) btn.hidden = true; }, 280);
}
function update(s, room) {
s = s === 'moving' || s === 'damp' ? s : '';
var v = room === false ? '' : s;
if (s === state && v === shown) return;
state = s;
if (letDry) letDry.disabled = !s;
if (v !== shown) {
shown = v;
if (btn) { fold(v); btn.setAttribute('aria-label', SAY[v] || 'Let it dry'); }
breathe();
if (!v && global.SkriblHints) global.SkriblHints.hide('wet-paint');
}
}
function tip() {
var H = global.SkriblHints;
if (tipped || !shown || !H || !btn || btn.offsetParent === null) return;
if (global.navigator && global.navigator.webdriver && global.__skriblWetHintForce !== true) return;
if (H.showing && H.showing()) return;
tipped = true;
H.show('wet-paint', TIP, { under: btn });
}
function toLetDry() {
if (global.SkriblHints) global.SkriblHints.hide('wet-paint');
if (o.open) o.open();
var B = global.SkriblBrush, dp = letDry && letDry.closest ? letDry.closest('.dp') : null;
if (B && B.showPaper) B.showPaper(true);
if (dp && dp.__dp) {
if (dp.__dp.open() !== 'brush') dp.__dp.show('brush');
else if (panel) {
var bp = global.document.getElementById('dpBrush');
panel.dispatchEvent(new global.CustomEvent('drawtile', { detail: { open: 'brush', el: bp } }));
}
}
if (letDry && !letDry.disabled) { try { letDry.focus({ preventScroll: true }); } catch (e) {} }
global.requestAnimationFrame(inView);
global.setTimeout(inView, 450);
}
function inView() {
if (!letDry || !letDry.closest || !letDry.getClientRects().length) return;
var D = global.SkriblDrawerDetent, how = still.matches ? 'auto' : 'smooth', r = letDry.getBoundingClientRect();
var box = letDry.closest('.detent-fit') || (D && D.sideBox ? D.sideBox(letDry) : null);
if (box) {
var d = r.bottom + 12 - box.getBoundingClientRect().bottom;
if (d > 1) box.scrollTo({ top: box.scrollTop + d, behavior: how });
return;
}
var vh = global.visualViewport ? global.visualViewport.height : global.innerHeight;
var go = Math.min(r.bottom + 12 - vh, r.top - (D && D.stuckBottom ? D.stuckBottom() : 0) - 8);
if (go > 1) { if (D && D.hush) D.hush(); global.scrollBy({ top: go, behavior: how }); }
}
if (btn) btn.addEventListener('click', toLetDry);
if (panel && typeof global.MutationObserver !== 'undefined') {
new global.MutationObserver(function () {
var B = global.SkriblBrush;
if (panel.hidden && B && B.showPaper) B.showPaper(false);
}).observe(panel, { attributes: true, attributeFilter: ['hidden'] });
}
if (still.addEventListener) still.addEventListener('change', breathe);
update('');
return { update: update, tip: tip, state: function () { return state; }, shown: function () { return shown; } };
}
var HZ = 30;
function lapse(wc) {
var t0 = null, last = 0, h1 = 0, s1 = 0, r = 0, owe = 0;
return {
run: function (until) {
if (!wc.busy()) return true;
if (!wc.moving()) return wc.settle(until);
var now = global.performance.now(), h = wc.level(), s = wc.steps();
if (t0 == null) t0 = last = now;
else if (s > s1 && h1 > h) { var f = (h1 - h) / (s - s1); r = r ? (r + f) / 2 : f; }
var e = now - t0, dt = now - last;
var left = Math.max(0, h - 0.02) / Math.max(r || 0.0075, 0.002) + 1;
owe += Math.max(left * dt / Math.max(dt, 1000 - e), HZ * dt / 1000);
last = now; h1 = h; s1 = s;
var n = Math.min(240, Math.floor(owe));
if (n < 1) return false;
wc.settle(until, n);
owe -= wc.steps() - s;
return !wc.busy();
}
};
}
var DROP = '<svg viewBox="0 0 12 16" aria-hidden="true"><path d="M6 1.2C6 1.2 1.4 6.9 1.4 10.1A4.6 4.6 0 0 0 10.6 10.1C10.6 6.9 6 1.2 6 1.2Z"/></svg>';
function tile(el, s, label) {
if (!el) return;
var box = el.querySelector(':scope > .tilemarks'), t = box ? box.querySelector(':scope > .tilewet') : null;
if (s !== 'moving' && s !== 'damp') {
if (t) { t.remove(); if (!box.children.length) box.remove(); }
return;
}
if (!t) {
if (!box) {
box = global.document.createElement('span');
box.className = 'tilemarks';
el.insertBefore(box, el.querySelector(':scope > canvas'));
}
t = global.document.createElement('span');
t.className = 'tilewet';
t.setAttribute('role', 'img');
t.innerHTML = DROP;
box.appendChild(t);
}
if (t.getAttribute('data-state') !== s) t.setAttribute('data-state', s);
var say = label + (s === 'moving' ? ': its paint is still wet' : ': its paper is still damp');
if (t.getAttribute('aria-label') !== say) t.setAttribute('aria-label', say);
}
global.SkriblWetSign = { create: create, lapse: lapse, tile: tile, TIP: TIP };
})(window);

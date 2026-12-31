
(function (global) {
'use strict';
var GAP = 8;
var DELAY = 380;
var el = null, timer = null, current = null, seq = 0;
var home = null;
function mine(n) { return !home || home.contains(n); }
function coarse() {
return global.matchMedia && global.matchMedia('(pointer: coarse)').matches;
}
function keyed(n) {
var how = document.documentElement.getAttribute('data-input');
if (how) return how === 'key';
try { return n.matches(':focus-visible'); } catch (e) { return true; }
}
function ensure() {
if (el) return el;
el = document.createElement('div');
el.className = 'skribl-tip';
el.setAttribute('role', 'tooltip');
el.hidden = true;
(home || document.body).appendChild(el);
return el;
}
function place(target) {
var tip = ensure();
var r = target.getBoundingClientRect();
var t = tip.getBoundingClientRect();
var top = r.top - t.height - GAP;
var below = false;
if (top < 4) { top = r.bottom + GAP; below = true; }
var left = r.left + (r.width - t.width) / 2;
left = Math.max(6, Math.min(left, global.innerWidth - t.width - 6));
tip.style.top = Math.round(top) + 'px';
tip.style.left = Math.round(left) + 'px';
tip.classList.toggle('below', below);
}
function show(target) {
var text = target.getAttribute('data-tip');
if (!text) return;
var tip = ensure();
tip.textContent = text;
tip.hidden = false;
tip.classList.remove('in');
place(target);
global.requestAnimationFrame(function () {
global.requestAnimationFrame(function () { tip.classList.add('in'); });
});
current = target;
if (!target.getAttribute('aria-label') && !target.getAttribute('aria-describedby')) {
tip.id = tip.id || 'skribl-tip-' + (++seq);
target.setAttribute('aria-describedby', tip.id);
}
}
function hide() {
clearTimeout(timer);
if (current) {
if (el && current.getAttribute('aria-describedby') === el.id) {
current.removeAttribute('aria-describedby');
}
current = null;
}
if (el) { el.classList.remove('in'); el.hidden = true; }
}
function namedOtherwise(n) {
if (n.getAttribute('aria-label')) return true;
if (n.getAttribute('aria-labelledby')) return true;
return !!(n.textContent || '').trim();
}
function adopt(root) {
var found = (root || document).querySelectorAll('[title]');
var nodes = [];
if (root && root.nodeType === 1 && root.hasAttribute && root.hasAttribute('title')) {
nodes.push(root);
}
for (var k = 0; k < found.length; k++) nodes.push(found[k]);
for (var i = 0; i < nodes.length; i++) {
var n = nodes[i];
var t = n.getAttribute('title');
if (!t) continue;
if (!namedOtherwise(n)) n.setAttribute('aria-label', t);
n.setAttribute('data-tip', t);
n.removeAttribute('title');
}
}
function init(root) {
if (coarse()) return null;
home = root && root.nodeType === 1 ? root : null;
adopt(home || document);
document.addEventListener('mouseover', function (e) {
var t = e.target.closest && e.target.closest('[data-tip]');
if (!t || t === current || !mine(t)) return;
clearTimeout(timer);
timer = setTimeout(function () { show(t); }, DELAY);
});
document.addEventListener('mouseout', function (e) {
var t = e.target.closest && e.target.closest('[data-tip]');
if (t && mine(t)) hide();
});
document.addEventListener('focusin', function (e) {
var t = e.target.closest && e.target.closest('[data-tip]');
if (t && mine(t) && keyed(e.target)) show(t);
});
document.addEventListener('focusout', hide);
['scroll', 'resize', 'wheel'].forEach(function (ev) {
global.addEventListener(ev, hide, true);
});
document.addEventListener('click', hide, true);
document.addEventListener('keydown', function (e) {
if (e.key === 'Escape') hide();
});
if (typeof MutationObserver !== 'undefined') {
new MutationObserver(function (muts) {
for (var i = 0; i < muts.length; i++) {
if (muts[i].type === 'attributes') {
if (muts[i].target.nodeType === 1) adopt(muts[i].target);
continue;
}
var added = muts[i].addedNodes;
for (var j = 0; j < added.length; j++) {
if (added[j].nodeType === 1) adopt(added[j]);
}
}
}).observe(home || document.body, { childList: true, subtree: true,
attributes: true, attributeFilter: ['title'] });
}
return { show: show, hide: hide, adopt: adopt };
}
global.SkriblTooltip = { init: init, adopt: adopt, hide: hide };
})(window);

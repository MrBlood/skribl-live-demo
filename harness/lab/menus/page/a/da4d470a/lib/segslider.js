
(function (global) {
'use strict';
var scope = document.currentScript && document.currentScript.getAttribute('data-skribl-scope');
var SEGS = '.seg, .smooth-seg, .gif-seg, .photo-fit-group';
var TRACKS = SEGS + ', .seg-track, .media-tabs';
var PICKS = SEGS + ', .dp-choices';
var PILLS = ':scope > .seg-slider, :scope > .photo-fit-slider, :scope > .tool-slider';
function selected(group) {
var b = group.querySelector(':scope > button.on, :scope > button.active');
if (b || group.matches(SEGS)) return b;
return group.querySelector(':scope > button[aria-pressed="true"], :scope > button[aria-selected="true"]');
}
function pillOf(group, make) {
var p = group.querySelector(PILLS);
if (!p && make) {
p = document.createElement('span');
p.className = 'seg-slider';
p.setAttribute('aria-hidden', 'true');
group.insertBefore(p, group.firstChild);
}
return p;
}
function place(group) {
if (!group) return;
var pill = pillOf(group, false);
if (!pill) return;
var btn = selected(group);
var g = group.getBoundingClientRect();
var b = btn ? btn.getBoundingClientRect() : null;
if (!b || !b.width || !g.width) { group.removeAttribute('data-pill'); return; }
var s = (group.offsetWidth && Math.abs(g.width - group.offsetWidth) > 1) ? g.width / group.offsetWidth : 1;
var x = (b.left - g.left) / s - group.clientLeft - (parseFloat(getComputedStyle(pill).left) || 0);
var w = b.width / s;
x = Math.round(x * 100) / 100;
w = Math.round(w * 100) / 100;
var first = !group.hasAttribute('data-pill');
if (first) pill.style.transition = 'none';
if (pill.__x !== x) { pill.style.transform = 'translateX(' + x + 'px)'; pill.__x = x; }
if (pill.__w !== w) { pill.style.width = w + 'px'; pill.__w = w; }
if (first) {
group.setAttribute('data-pill', '');
void pill.offsetWidth;
pill.style.transition = '';
}
}
var PICTURE = 'svg, img, canvas, video, i';
function words(group) {
var kids = group.children;
for (var i = 0; i < kids.length; i++) {
var b = kids[i];
if (b.tagName !== 'BUTTON') continue;
var w = b.querySelector(PICTURE) ? '' : (b.innerText || b.textContent || '').replace(/\s+/g, ' ').trim();
if (w) { if (b.getAttribute('data-bold') !== w) b.setAttribute('data-bold', w); }
else if (b.hasAttribute('data-bold')) b.removeAttribute('data-bold');
}
}
function track(group) {
if (!group || group.__segTracked) return;
group.__segTracked = true;
pillOf(group, true);
var reflow = function () { words(group); place(group); };
var ro = typeof ResizeObserver !== 'undefined' ? new ResizeObserver(reflow) : null;
var watch = function (el) { if (ro && el && el.tagName === 'BUTTON' && el.parentNode === group) ro.observe(el); };
if (ro) {
ro.observe(group);
[].forEach.call(group.children, watch);
}
if (typeof MutationObserver !== 'undefined') {
new MutationObserver(function (muts) {
for (var i = 0; i < muts.length; i++) [].forEach.call(muts[i].addedNodes || [], watch);
reflow();
}).observe(group, {
subtree: true, childList: true, characterData: true, attributes: true,
attributeFilter: ['class', 'hidden', 'aria-pressed', 'aria-selected']
});
}
global.addEventListener('resize', reflow);
if (document.fonts && document.fonts.ready) document.fonts.ready.then(reflow);
reflow();
global.requestAnimationFrame(function () {
reflow();
global.requestAnimationFrame(reflow);
});
}
function trackAll(root) {
var groups = (root || document).querySelectorAll(TRACKS);
for (var i = 0; i < groups.length; i++) track(groups[i]);
}
function lit(b) { return b.classList.contains('on') || b.classList.contains('active'); }
function syncPressed(group) {
var btns = group.querySelectorAll('button');
var stop = -1;
for (var i = 0; i < btns.length; i++) {
var want = lit(btns[i]) ? 'true' : 'false';
if (btns[i].getAttribute('aria-pressed') !== want) btns[i].setAttribute('aria-pressed', want);
if (stop < 0 && want === 'true' && !btns[i].disabled) stop = i;
}
if (stop < 0) for (var k = 0; k < btns.length; k++) if (!btns[k].disabled) { stop = k; break; }
for (var j = 0; j < btns.length; j++) {
var ti = j === stop ? '0' : '-1';
if (btns[j].getAttribute('tabindex') !== ti) btns[j].setAttribute('tabindex', ti);
}
}
function onSegKey(e) {
var b = e.target;
if (!b || b.tagName !== 'BUTTON' || !b.closest) return;
var g = b.closest(PICKS);
if (!g || (scope && !b.closest(scope))) return;
var all = [].slice.call(g.querySelectorAll('button'));
var btns = [];
for (var i = 0; i < all.length; i++) if (!all[i].disabled) btns.push(all[i]);
var at = btns.indexOf(b);
if (at < 0 || btns.length < 2) return;
var to = -1;
if (e.key === 'ArrowRight' || e.key === 'ArrowDown') to = (at + 1) % btns.length;
else if (e.key === 'ArrowLeft' || e.key === 'ArrowUp') to = (at - 1 + btns.length) % btns.length;
else if (e.key === 'Home') to = 0;
else if (e.key === 'End') to = btns.length - 1;
if (to < 0) return;
e.preventDefault();
btns[to].focus();
btns[to].click();
}
function syncAll(root) {
var gs = (root || document).querySelectorAll(PICKS);
for (var i = 0; i < gs.length; i++) syncPressed(gs[i]);
}
function watchDocument() {
if (global.__skriblSegPressed) return;
global.__skriblSegPressed = true;
var roots = scope ? [].slice.call(document.querySelectorAll(scope)) : [null];
roots.forEach(watchRoot);
}
function watchRoot(root) {
syncAll(root);
trackAll(root);
if (typeof MutationObserver === 'undefined') return;
new MutationObserver(function (muts) {
for (var i = 0; i < muts.length; i++) {
var m = muts[i], t = m.target;
if (!t || t.nodeType !== 1) continue;
if (m.type === 'attributes') {
var g = t.closest ? t.closest(PICKS) : null;
if (g) syncPressed(g);
} else {
for (var j = 0; j < m.addedNodes.length; j++) {
var n = m.addedNodes[j];
if (n.nodeType !== 1) continue;
if (n.matches && n.matches(PICKS)) syncPressed(n);
else if (n.closest && n.closest(PICKS)) syncPressed(n.closest(PICKS));
if (n.querySelectorAll) syncAll(n);
if (n.matches && n.matches(TRACKS)) track(n);
if (n.querySelectorAll) trackAll(n);
}
}
}
}).observe(root || document.documentElement, { subtree: true, childList: true, attributes: true, attributeFilter: ['class'] });
}
if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', watchDocument);
else watchDocument();
document.addEventListener('keydown', onSegKey);
global.SkriblSegSlider = { track: track, trackAll: trackAll, place: place, attach: track,
syncPressed: syncPressed, syncAll: syncAll, words: words };
})(window);

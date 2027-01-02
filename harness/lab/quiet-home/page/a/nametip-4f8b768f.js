
(function () {
'use strict';
var doc = document, root = doc.documentElement, tip = doc.querySelector('[data-name-tip]'), KEY = 'blooby.nameTip';
if (!tip) return;
try { if (window.localStorage.getItem(KEY) === '1') return; } catch (e) { return; }
var REST = 1500, READ = 4000, HOLD = 4200, STILL = 6000;
var still = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches, HANDS = ['pointerdown', 'keydown', 'click', 'wheel', 'touchmove', 'scroll'];
var on = null, over = false, t = 0;
function later(f, ms) { clearTimeout(t); t = setTimeout(f, ms); }
function known() { try { window.localStorage.setItem(KEY, '1'); return true; } catch (e) { return false; } }
function end() {
if (over) return;
over = true; clearTimeout(t);
HANDS.forEach(function (k) { window.removeEventListener(k, hand, true); });
tip.classList.remove('is-up'); setTimeout(function () { tip.hidden = true; }, 260);
}
function hand(e) {
if (e.type === 'scroll' && e.target !== doc && e.target !== doc.body) return;
var name = e.target.closest && e.target.closest('.skribl-name');
if (e.type === 'click' && !(name && e.isTrusted)) return;
if (name && /^(pointerdown|click)$/.test(e.type)) { known(); return end(); }
if (on) return end();
later(look, REST);
}
HANDS.forEach(function (k) { window.addEventListener(k, hand, { capture: true, passive: true }); });
function met() {
var bar = doc.querySelector('body > .nav'), foot = bar ? bar.getBoundingClientRect().top : 0;
if (!(foot > window.innerHeight / 2)) foot = window.innerHeight;
return [].filter.call(doc.querySelectorAll('.post-card .skribl-name'), function (n) {
var el = n.nextElementSibling, r = el && el.getBoundingClientRect(), a = n.getBoundingClientRect();
return r && r.top >= 0 && r.bottom <= foot && a.bottom + 58 <= foot && !n.hidden && n._two && n._two.side() === 'skribl' && !el.classList.contains('is-wrapped');
})[0];
}
function look() {
if (over || on) return;
if (root.classList.contains('is-splashing') || doc.hidden || doc.querySelector('.make.is-open, .tv-tip:not([hidden])')) return later(look, REST);
var n = met();
if (!n) return;
if (n.classList.contains('is-away') || n.nextElementSibling.classList.contains('is-playing')) return later(look, REST);
show(n);
}
function show(n) {
if (!known()) return end();
on = n;
var a = n.getBoundingClientRect(), card = n.closest('.post-card'), b = card.getBoundingClientRect(), x;
tip.textContent = tip.getAttribute(window.matchMedia && window.matchMedia('(hover: hover) and (pointer: fine)').matches ? 'data-click' : 'data-touch');
card.appendChild(tip); tip.hidden = false;
x = Math.max(0, Math.min(b.width - tip.offsetWidth, a.right - b.left - tip.offsetWidth + 6));
tip.style.left = x + 'px'; tip.style.top = a.bottom - b.top + 9 + 'px'; tip.style.setProperty('--point', a.left + a.width / 2 - b.left - x + 'px');
requestAnimationFrame(function () { requestAnimationFrame(function () { if (!over) tip.classList.add('is-up'); }); });
if (still) return later(end, STILL);
later(function () { n.click(); reads(60); }, 900);
}
function reads(tries) {
if (on._two.side() === 'bloob') return later(function () { on.click(); later(end, HOLD); }, READ);
if (tries) later(function () { reads(tries - !on.nextElementSibling.querySelector('.skribl-lift')); }, 120); else end();
}
later(look, REST);
})();

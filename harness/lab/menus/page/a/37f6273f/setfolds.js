
(function () {
'use strict';
var doc = document, all = [].slice.call(doc.querySelectorAll('[data-set]')), still = matchMedia('(prefers-reduced-motion: reduce)').matches, EASE = { duration: 320, easing: 'cubic-bezier(.2,.7,.2,1)' };
function set(b, open) {
var f = doc.getElementById(b.getAttribute('aria-controls')), h;
if (open === (b.getAttribute('aria-expanded') === 'true')) return;
b.setAttribute('aria-expanded', String(open));
if (open) f.hidden = false;
if (open && window.SocialSwitch) [].forEach.call(f.querySelectorAll('.theme-switch'), function (s) { var on = s.querySelector('[aria-pressed="true"]'); if (on) window.SocialSwitch.press(s, on.getAttribute('data-choice'), true); });
h = f.scrollHeight;
if (still || !f.animate) { f.hidden = !open; return; }
f.animate(open ? [{ height: 0, opacity: 0 }, { height: h + 'px', opacity: 1 }] : [{ height: h + 'px', opacity: 1 }, { height: 0, opacity: 0 }], EASE).onfinish = function () { f.hidden = b.getAttribute('aria-expanded') !== 'true'; };
}
all.forEach(function (b) { b.addEventListener('click', function () { var open = b.getAttribute('aria-expanded') !== 'true'; all.forEach(function (o) { set(o, o === b && open); }); if (open) setTimeout(function () { var s = doc.documentElement.classList.contains('is-app') ? doc.body : doc.scrollingElement; s.scrollBy({ top: b.getBoundingClientRect().top - 62, behavior: still ? 'auto' : 'smooth' }); }, 330); }); });
})();

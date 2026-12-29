
(function () {
'use strict';
var doc = document;
var PHONE = '(max-width: 899.98px)';
var LEAST = 0.7;
var CLEAR = 8;
var FOOT = ['.nav', '.ans-bar', '.pp-peek'];
var wide = null;
function footTop() {
var top = window.innerHeight;
FOOT.forEach(function (sel) {
var el = doc.querySelector(sel);
if (!el) return;
var cs = window.getComputedStyle(el);
if (cs.display === 'none' || cs.position !== 'fixed') return;
var r = el.getBoundingClientRect();
if (r.height > 0 && r.top < top) top = r.top;
});
return top;
}
function fit() {
var page = doc.querySelector('.post-page');
var box = page ? page.querySelector(':scope > .post-art .skribl-inline.is-shaped') : null;
if (!box || box.classList.contains('is-immersive')) return;
page.style.removeProperty('--page-tall');
if (!window.matchMedia || !window.matchMedia(PHONE).matches) return;
if (window.innerWidth >= window.innerHeight) return;
var r = box.getBoundingClientRect();
var tall = r.height;
var gone = window.SocialScroll ? window.SocialScroll.y() : (window.pageYOffset || 0);
var room = footTop() - CLEAR - (r.top + gone);
if (!(tall > 0) || tall <= room + 0.5) return;
page.style.setProperty('--page-tall', (Math.floor(Math.max(room, tall * LEAST) * 10) / 10) + 'px');
}
function again() {
if (window.innerWidth === wide) return;
wide = window.innerWidth;
fit();
}
wide = window.innerWidth;
fit();
window.addEventListener('resize', again);
window.SocialPostFit = fit;
})();

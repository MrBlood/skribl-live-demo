
(function () {
'use strict';
var GLIDE = 280;
var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
function wire() {
var seg = document.querySelector('.menu-editor-seg');
if (!seg) return;
var link = seg.querySelector('a.menu-editor');
var here = seg.querySelector('button.menu-editor');
if (!link || !here) return;
window.addEventListener('click', function (e) {
if (!e.target.closest || e.target.closest('a.menu-editor') !== link) return;
if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
e.preventDefault();
var pill = seg.querySelector('.seg-slider'), a = link.getBoundingClientRect(), h = here.getBoundingClientRect();
var s = seg.offsetWidth ? seg.getBoundingClientRect().width / seg.offsetWidth : 1;
if (pill) {
pill.style.transform = 'translateX(' + ((pill.__x || 0) + (a.left - h.left) / s) + 'px)';
pill.style.width = a.width / s + 'px';
}
seg.setAttribute('data-going', '');
link.setAttribute('aria-busy', 'true');
var href = link.href;
setTimeout(function () { window.location.assign(href); }, reduce ? 0 : GLIDE);
});
window.addEventListener('pageshow', function (e) {
if (!e.persisted) return;
seg.removeAttribute('data-going');
link.removeAttribute('aria-busy');
var pill = seg.querySelector('.seg-slider');
if (pill) {
pill.style.transform = 'translateX(' + (pill.__x || 0) + 'px)';
pill.style.width = (pill.__w || here.getBoundingClientRect().width) + 'px';
}
});
var ahead = function () {
if (document.querySelector('link[rel="prefetch"][data-editor-ahead]')) return;
var l = document.createElement('link');
l.rel = 'prefetch';
l.href = link.href;
l.setAttribute('data-editor-ahead', '');
document.head.appendChild(l);
};
var idle = function () {
if ('requestIdleCallback' in window) window.requestIdleCallback(ahead, { timeout: 6000 });
else setTimeout(ahead, 3000);
};
if (document.readyState === 'complete') idle();
else window.addEventListener('load', idle, { once: true });
}
if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', wire);
else wire();
}());

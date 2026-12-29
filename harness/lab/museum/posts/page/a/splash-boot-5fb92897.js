
(function () {
'use strict';
var LONGEST = 9000;
var me = document.currentScript;
var root = document.documentElement, nav = window.navigator;
function ask(href, as) {
if (!href) return;
var l = document.createElement('link');
l.rel = 'preload'; l.as = as; l.href = href;
if (as === 'fetch') l.crossOrigin = 'anonymous';
document.head.appendChild(l);
}
function pictures() {
if (me) { ask(me.getAttribute('data-word'), 'fetch'); ask(me.getAttribute('data-jump'), 'image'); }
}
var installed = nav.standalone === true;
try { installed = installed || window.matchMedia('(display-mode: standalone)').matches; } catch (e) {   }
if (root.classList.contains('is-splash-rest')) {
if (installed) root.classList.add('is-app');
root.classList.add('is-splash-playing');
pictures();
return;
}
var app = installed || window.__bloobySplashForce === true;
var again = false;
try { again = /[?&]splash=again(&|$)/.test(window.location.search); } catch (e) {   }
var desk = false;
if (!app && !again && me && me.hasAttribute('data-home') && (!nav.webdriver || window.__bloobySplashDesk === true)) {
try {
desk = window.matchMedia('(hover: hover) and (pointer: fine)').matches
&& !window.localStorage.getItem('blooby.splash.v1');
} catch (e) { desk = false; }
}
if (!app && !again && !desk) return;
if (app) root.classList.add('is-app');
try {
var launched = window.sessionStorage.getItem('blooby.splash.launch');
window.sessionStorage.setItem('blooby.splash.launch', '1');
if (launched && !again) return;
} catch (e) { if (!again) return; }
var first = true;
if (!again) {
try { first = !window.localStorage.getItem('blooby.splash.v1'); } catch (e) {   }
}
root.classList.add('is-splashing');
if (first) root.classList.add('is-splash-first');
pictures();
var NIGHT = '#0f1218';
var metas = document.querySelectorAll('meta[name="theme-color"]');
for (var i = 0; i < metas.length; i++) {
metas[i].setAttribute('data-splash-light', metas[i].getAttribute('data-light') || '');
metas[i].setAttribute('data-splash-dark', metas[i].getAttribute('data-dark') || '');
metas[i].setAttribute('data-light', NIGHT);
metas[i].setAttribute('data-dark', NIGHT);
metas[i].setAttribute('content', NIGHT);
}
window.setTimeout(function () {
if (window.BloobySplash) window.BloobySplash.leave();
else root.classList.remove('is-splashing', 'is-splash-first');
}, LONGEST);
})();

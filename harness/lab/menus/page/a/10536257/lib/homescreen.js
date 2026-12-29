
(function (global) {
'use strict';
var doc = global.document;
var SEEN_KEY = 'skribl_homescreen_hint_v1';
var SHOW_AFTER_MS = 1200;
var ICON_WAIT_MS = 400;
function read(k) { try { return global.localStorage.getItem(k); } catch (e) { return null; } }
function write(k, v) { try { global.localStorage.setItem(k, v); } catch (e) {   } }
function standalone() {
if (global.navigator.standalone === true) return true;
try { return global.matchMedia('(display-mode: standalone)').matches; } catch (e) { return false; }
}
function icons() { return doc.querySelectorAll('#homeScreenBanner img, #homeScreenSteps img'); }
function fetchIcons() {
var all = icons();
for (var i = 0; i < all.length; i++) all[i].loading = 'eager';
}
function iconReady(img, wait) {
if (!img) return Promise.resolve();
img.loading = 'eager';
var decoded = img.decode ? img.decode().catch(function () {}) : Promise.resolve();
return Promise.race([decoded, new Promise(function (done) { global.setTimeout(done, wait); })]);
}
function afterHello(fn) {
var h = doc.getElementById('skriblHello');
var go = function () { if (doc.readyState === 'complete') fn(); else global.addEventListener('load', fn, { once: true }); };
if (!h || !doc.documentElement.hasAttribute('data-hello-comes')) { go(); return; }
var watch = new MutationObserver(function () {
if (doc.getElementById('skriblHello')) return;
watch.disconnect();
go();
});
watch.observe(h.parentNode, { childList: true });
}
function apple() {
var n = global.navigator;
return /iP(hone|od|ad)/.test(n.userAgent || '')
|| (n.platform === 'MacIntel' && n.maxTouchPoints > 1);
}
function init() {
if (standalone()) doc.documentElement.setAttribute('data-skribl-app', '');
var row = doc.getElementById('homeScreenItem');
var banner = doc.getElementById('homeScreenBanner');
var scrim = doc.getElementById('homeScreenScrim');
var sheet = doc.getElementById('homeScreenSteps');
if (!scrim || !sheet || standalone()) return;
var settled = function () {
if ('requestIdleCallback' in global) global.requestIdleCallback(fetchIcons, { timeout: 3000 });
else global.setTimeout(fetchIcons, 1000);
};
if (doc.readyState === 'complete') settled();
else global.addEventListener('load', settled, { once: true });
var Modal = global.SkriblModal;
var ios = apple();
api.open = function () { openSteps(); };
var installEvent = null;
function menuButton() { return doc.getElementById('menuBtn') || doc.getElementById('moreBtn'); }
function openSteps(opener) {
if (installEvent) {
var ev = installEvent;
installEvent = null;
ev.prompt();
return;
}
iconReady(sheet.querySelector('img'), 0);
scrim.hidden = false;
if (Modal) Modal.open(sheet, opener || menuButton());
}
function closeSteps() {
if (scrim.hidden) return;
scrim.hidden = true;
if (Modal) Modal.close(sheet);
}
doc.getElementById('homeScreenDone').addEventListener('click', closeSteps);
scrim.addEventListener('click', function (e) { if (e.target === scrim) closeSteps(); });
doc.addEventListener('keydown', function (e) {
if (e.key === 'Escape' && !scrim.hidden) { e.preventDefault(); closeSteps(); }
});
var q = new URLSearchParams(global.location.search);
if (q.get('homescreen') === '1') {
q.delete('homescreen');
var rest = q.toString();
try {
global.history.replaceState(global.history.state, '', global.location.pathname + (rest ? '?' + rest : '') + global.location.hash);
} catch (e) {   }
if (ios) {
write(SEEN_KEY, '1');
afterHello(function () { openSteps(); });
}
}
if (row) {
row.hidden = !ios;
row.addEventListener('click', function () {
if (typeof global.closeMenu === 'function') { try { global.closeMenu(true); } catch (e) {} }
openSteps(menuButton());
});
global.addEventListener('beforeinstallprompt', function (e) {
e.preventDefault();
installEvent = e;
row.hidden = false;
});
global.addEventListener('appinstalled', function () { row.hidden = true; installEvent = null; });
}
if (!banner || !ios || read(SEEN_KEY)) return;
function place() {
var tools = doc.getElementById('toolBar');
var r = tools && tools.getBoundingClientRect();
var lift = r && r.height ? Math.max(0, global.innerHeight - r.top) + 12 : 96;
banner.style.bottom = Math.round(lift) + 'px';
}
function putAway() {
if (banner.hidden) return;
banner.hidden = true;
write(SEEN_KEY, '1');
global.removeEventListener('resize', place);
}
doc.getElementById('homeScreenBannerClose').addEventListener('click', putAway);
doc.getElementById('homeScreenBannerOpen').addEventListener('click', function () {
putAway();
openSteps();
});
var canvas = doc.getElementById('canvas');
if (canvas) canvas.addEventListener('pointerdown', putAway, { once: true });
global.setTimeout(function () {
iconReady(banner.querySelector('img'), ICON_WAIT_MS).then(function () {
if (read(SEEN_KEY) || doc.body.classList.contains('stroking')) return;
place();
banner.hidden = false;
global.addEventListener('resize', place);
});
}, SHOW_AFTER_MS);
}
var api = { init: init, isStandalone: standalone, open: function () {} };
global.SkriblHomeScreen = api;
if (doc.readyState === 'loading') doc.addEventListener('DOMContentLoaded', init);
else init();
})(window);

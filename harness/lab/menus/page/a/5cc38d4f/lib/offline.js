
(function (global) {
'use strict';
var doc = global.document;
var me = doc.currentScript;
var nav = global.navigator;
if (!me) return;
var installed = nav.standalone === true;
try { installed = installed || global.matchMedia('(display-mode: standalone)').matches; } catch (e) {}
if (!installed) return;
function reload() { global.location.reload(); }
var swUrl = me.getAttribute('data-sw');
var scopes = (me.getAttribute('data-scope') || '').split(' ').filter(Boolean);
function register() {
if (!nav.serviceWorker || !swUrl) return;
scopes.forEach(function (scope) {
nav.serviceWorker.register(swUrl, { scope: scope }).catch(function () {
});
});
}
var mine = me.getAttribute('data-build');
var buildUrl = me.getAttribute('data-build-url');
var offered = false, asking = false;
function offer() {
if (offered || !doc.querySelector('.header')) return;
offered = true;
var node = doc.createElement('div');
node.className = 'skribl-hint skribl-update';
node.id = 'skriblUpdate';
node.setAttribute('role', 'status');
var ic = doc.createElement('span');
ic.className = 'skribl-hint-ic';
ic.setAttribute('aria-hidden', 'true');
ic.innerHTML = '<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12a9 9 0 1 1-9-9c2.52 0 4.93 1 6.74 2.74L21 8"/><path d="M21 3v5h-5"/></svg>';
var text = doc.createElement('span');
text.className = 'skribl-hint-text';
text.textContent = 'A new version of ' + ((window.SKRIBL_WORDS || {}).app || 'Skribl') + ' is ready';
var go = doc.createElement('button');
go.type = 'button';
go.className = 'skribl-hint-action';
go.textContent = 'Reload';
go.addEventListener('click', function (e) { e.stopPropagation(); reload(); });
node.appendChild(ic); node.appendChild(text); node.appendChild(go);
doc.body.appendChild(node);
global.requestAnimationFrame(function () { node.classList.add('in'); });
global.setTimeout(function () { node.classList.remove('in'); }, 15000);
}
function check() {
if (offered || asking || !mine || !buildUrl || doc.visibilityState !== 'visible') return;
asking = true;
global.fetch(buildUrl, { cache: 'no-store', credentials: 'same-origin' })
.then(function (r) { return r.ok ? r.json() : null; })
.then(function (j) { asking = false; if (j && j.build && j.build !== mine) offer(); },
function () { asking = false; });
}
function wireRow() {
var row = doc.getElementById('reloadAppItem');
if (!row) return;
row.hidden = false;
row.addEventListener('click', reload);
}
function wirePull() {
var bar = doc.getElementById('pullRefresh');
if (!bar) return;
var label = bar.querySelector('.pull-refresh-label');
var READY = 64, startY = null, depth = 0;
doc.documentElement.classList.add('has-pull');
function set(h) {
depth = h;
bar.style.height = h + 'px';
bar.classList.toggle('is-ready', h >= READY);
if (label) label.textContent = h >= READY ? 'Release to refresh' : 'Pull to refresh';
}
global.addEventListener('touchstart', function (e) {
startY = (e.touches.length === 1 && global.scrollY <= 0) ? e.touches[0].clientY : null;
if (startY !== null) bar.classList.add('is-pulling');
}, { passive: true });
global.addEventListener('touchmove', function (e) {
if (startY === null) return;
var dy = e.touches[0].clientY - startY;
if (dy <= 0 || global.scrollY > 0) { set(0); return; }
set(Math.min(Math.round(dy * 0.5), 88));
}, { passive: true });
function release() {
bar.classList.remove('is-pulling');
if (startY === null) return;
startY = null;
if (depth >= READY) {
set(READY);
bar.classList.add('is-busy');
if (label) label.textContent = 'Refreshing…';
reload();
} else {
set(0);
}
}
global.addEventListener('touchend', release, { passive: true });
global.addEventListener('touchcancel', release, { passive: true });
}
function fetchPull() {
var at = doc.querySelector('[data-pull][data-pull-src]');
if (!at) return;
var s = doc.createElement('script');
s.src = at.getAttribute('data-pull-src');
doc.head.appendChild(s);
}
function start() {
register();
wireRow();
wirePull();
fetchPull();
check();
}
doc.addEventListener('visibilitychange', check);
global.addEventListener('online', check);
if (doc.readyState === 'complete') start();
else global.addEventListener('load', start);
})(window);


(function (global) {
'use strict';
var SEEN_KEY = 'skribl_hints_seen_v1';
var OFF_KEY = 'skribl_hints_off_v1';
var DURATION = 6200;
var el = null, timer = null;
function read(key) {
try { return global.localStorage.getItem(key); } catch (e) { return null; }
}
function write(key, val) {
try { global.localStorage.setItem(key, val); return true; } catch (e) { return false; }
}
function seen() {
var raw = read(SEEN_KEY);
if (!raw) return {};
try {
var o = JSON.parse(raw);
return (o && typeof o === 'object') ? o : {};
} catch (e) { return {}; }
}
function isEnabled() { return read(OFF_KEY) !== '1'; }
function setEnabled(on) {
write(OFF_KEY, on ? '0' : '1');
if (!on) hide();
return on;
}
function reset() {
write(SEEN_KEY, '{}');
write(OFF_KEY, '0');
}
function ensure() {
if (el) return el;
el = document.createElement('div');
el.className = 'skribl-hint';
el.setAttribute('role', 'status');
el.hidden = true;
document.body.appendChild(el);
return el;
}
var onHide = null;
var currentKey = null;
function hide(key) {
if (key && key !== currentKey) return;
currentKey = null;
clearTimeout(timer);
var cb = onHide; onHide = null;
if (cb) { try { cb(); } catch (e) {} }
if (el) { el.classList.remove('in'); }
setTimeout(function () { if (el && !el.classList.contains('in')) el.hidden = true; }, 220);
}
function show(key, text, opts) {
if (!key || !text || !isEnabled()) return false;
var s = seen();
if (s[key]) return false;
s[key] = 1;
write(SEEN_KEY, JSON.stringify(s));
var action = opts && opts.action;
onHide = (opts && typeof opts.onHide === 'function') ? opts.onHide : null;
var node = ensure(), home = (opts && opts.into) || document.body;
if (node.parentNode !== home) home.appendChild(node);
node.classList.remove('skribl-hint-panel');
var anchored = !!(opts && opts.anchor === 'top-right');
node.classList.toggle('skribl-hint--anchored', anchored);
var under = (opts && opts.under && opts.under.getBoundingClientRect) ? opts.under : null;
node.classList.toggle('skribl-hint--under', !!under);
node.style.left = ''; node.style.top = '';
node.style.removeProperty('--hint-caret-x');
node.style.right = '';
if (anchored) {
var hdr = document.querySelector('.header');
if (hdr) {
var hr = hdr.getBoundingClientRect();
if (hr.width) node.style.right = Math.max(14, Math.round(global.innerWidth - hr.right + 14)) + 'px';
}
}
currentKey = key;
clearTimeout(timer);
node.textContent = '';
if (opts && opts.icon) {
var ic = document.createElement('span');
ic.className = 'skribl-hint-ic';
ic.setAttribute('aria-hidden', 'true');
ic.innerHTML = opts.icon;
node.appendChild(ic);
}
var span = document.createElement('span');
span.className = 'skribl-hint-text';
span.textContent = text;
node.appendChild(span);
if (action && action.label && typeof action.onClick === 'function') {
var a = document.createElement('button');
a.type = 'button';
a.className = 'skribl-hint-action';
a.textContent = action.label;
a.onclick = function (e) { e.stopPropagation(); hide(); action.onClick(); };
node.appendChild(a);
}
node.onclick = function () { hide(); };
node.hidden = false;
if (under) {
node.style.left = '0px'; node.style.top = '0px';
var r0 = node.getBoundingClientRect(), tf = global.getComputedStyle(node).transform;
var m = (tf && tf !== 'none' && global.DOMMatrix) ? new global.DOMMatrix(tf) : { m41: 0, m42: 0 };
var ox = r0.left - m.m41, oy = r0.top - m.m42;
var u = under.getBoundingClientRect(), w = node.offsetWidth, mid = u.left + u.width / 2;
var left = Math.round(Math.max(16, Math.min(global.innerWidth - 16 - w, mid - w / 2)));
node.style.left = (left - ox) + 'px';
node.style.top = Math.round(u.bottom + 12 - oy) + 'px';
node.style.setProperty('--hint-caret-x', Math.round(mid - left) + 'px');
}
global.requestAnimationFrame(function () { if (currentKey === key) node.classList.add('in'); });
justShown = true;
setTimeout(function () { justShown = false; }, 0);
timer = setTimeout(hide, action ? DURATION * 2 : DURATION);
return true;
}
global.addEventListener('storage', function (e) {
if (e && (e.key === OFF_KEY || e.key === SEEN_KEY)) {
if (typeof global._skriblSyncHintToggle === 'function') global._skriblSyncHintToggle();
}
});
var root = document.documentElement;
function opened() {
return root.classList.contains('skribl-covered') || root.classList.contains('skribl-sheet');
}
var wasOpen = opened();
var justShown = false;
if (global.MutationObserver) {
new MutationObserver(function () {
var now = opened();
if (now && !wasOpen && currentKey && !justShown) hide(currentKey);
wasOpen = now;
}).observe(root, { attributes: true, attributeFilter: ['class'] });
}
global.SkriblHints = {
show: show, hide: hide, reset: reset,
isEnabled: isEnabled, setEnabled: setEnabled,
showing: function () { return currentKey; }
};
})(window);


(function (global) {
'use strict';
var FOCUSABLE = [
'a[href]:not([tabindex="-1"])', 'button:not([disabled]):not([tabindex="-1"])',
'input:not([disabled]):not([tabindex="-1"])', 'select:not([disabled]):not([tabindex="-1"])',
'textarea:not([disabled]):not([tabindex="-1"])', '[tabindex]:not([tabindex="-1"])'
].join(',');
function usable(dialog) {
var all = dialog.querySelectorAll(FOCUSABLE);
var out = [];
for (var i = 0; i < all.length; i++) {
if (all[i].offsetParent !== null || all[i] === global.document.activeElement) {
out.push(all[i]);
}
}
return out;
}
function onKeydown(e) {
if (e.key !== 'Tab') return;
if (e._skriblTrapped) return;
e._skriblTrapped = true;
var dialog = e.currentTarget;
var items = usable(dialog);
if (!items.length) { e.preventDefault(); return; }
var first = items[0], last = items[items.length - 1];
var active = global.document.activeElement;
if (e.shiftKey && (active === first || !dialog.contains(active))) {
e.preventDefault(); last.focus();
} else if (!e.shiftKey && active === last) {
e.preventDefault(); first.focus();
}
}
function focusable(el) {
return !!(el && el.isConnected && typeof el.focus === 'function' &&
el.offsetParent !== null);
}
function open(dialog, opener) {
if (!dialog) return;
dialog._skriblOpener = opener || global.document.activeElement || null;
dialog._skriblFallback = global.document.activeElement || null;
if (!dialog._skriblTrap) {
dialog._skriblTrap = onKeydown;
dialog.addEventListener('keydown', onKeydown);
}
if (!dialog.hasAttribute('tabindex')) dialog.setAttribute('tabindex', '-1');
var items = usable(dialog);
(items.length ? items[0] : dialog).focus({ preventScroll: true });
}
function close(dialog) {
if (!dialog) return;
var opener = dialog._skriblOpener;
var fallback = dialog._skriblFallback;
dialog._skriblOpener = null;
dialog._skriblFallback = null;
if (focusable(opener)) { opener.focus(); return; }
if (focusable(fallback)) { fallback.focus(); }
}
var doc = global.document, root = doc.documentElement;
function mark(how) { if (root.getAttribute('data-input') !== how) root.setAttribute('data-input', how); }
doc.addEventListener('pointerdown', function () { mark('pointer'); }, true);
doc.addEventListener('keydown', function (e) {
if (e.metaKey || e.ctrlKey || e.altKey) return;
mark('key');
}, true);
global.SkriblModal = { open: open, close: close };
})(window);

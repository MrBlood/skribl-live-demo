
(function () {
'use strict';
function computeDefault() {
try {
var d = new Date();
var day = d.toLocaleDateString(undefined, { month: 'short', day: 'numeric' });
var tm = d.toLocaleTimeString(undefined, { hour: 'numeric', minute: '2-digit' });
return ((window.SKRIBL_WORDS || {}).Piece || 'Skribl') + ' · ' + day + ' ' + tm;
} catch (e) { return (window.SKRIBL_WORDS || {}).untitled || 'Untitled Skribl'; }
}
var sub = null;
function inputEl() { return document.getElementById('skriblName'); }
function syncLabel() {
var el = inputEl();
if (!el || !sub) return;
var v = el.value.trim();
sub.textContent = v || 'Untitled';
sub.classList.toggle('empty', !v);
}
var API = {
get: function () {
var el = inputEl();
var v = el && el.value ? el.value.trim() : '';
return v || computeDefault();
},
set: function (t) {
var el = inputEl();
if (el && typeof t === 'string') { el.value = t; syncLabel(); }
},
reset: function () {
var el = inputEl(), exp = document.getElementById('exportName');
var prev = { title: el ? el.value : '',
exportName: exp ? exp.value : '', dirty: !!(exp && exp._skriblDirty) };
if (el) { el.value = ''; syncLabel(); }
if (exp) { exp.value = ''; exp._skriblDirty = false; }
return prev;
},
restore: function (prev) {
if (!prev) return;
if (typeof prev === 'string') { API.set(prev); return; }
API.set(prev.title || '');
var exp = document.getElementById('exportName');
if (exp) { exp.value = prev.exportName || ''; exp._skriblDirty = !!prev.dirty; }
},
filename: function (t, ext) {
var base = String(t || API.get()).toLowerCase()
.replace(/[^a-z0-9]+/g, '-')
.replace(/^-+|-+$/g, '')
.slice(0, 60);
return (base || 'skribl') + '.' + (ext || 'skribl');
},
exportBase: function () {
var el = document.getElementById('exportName');
var typed = el && el.value ? el.value.trim() : '';
return typed || API.get();
},
exportName: function (ext, suffix) {
return API.filename(API.exportBase() + (suffix || ''), ext);
},
seedExport: function () {
var el = document.getElementById('exportName');
if (!el || el._skriblDirty) return;
var typed = inputEl();
el.value = (typed && typed.value) ? typed.value.trim() : '';
},
isAuto: function (t) {
return typeof t === 'string' && /^(Skribl|Drawing|Flip) \u00b7 .+\d{1,2}[:.]\d{2}(\s?[AaPp]\.?\s?[Mm]\.?)?$/.test(t.trim());
},
open: function (opts) { API._open(opts || {}); }
};
function closeAnyMenu() {
if (typeof window.closeMenu === 'function') { try { window.closeMenu(true); } catch (e) {} }
var more = document.getElementById('moreMenu');
if (more && !more.hidden) {
more.hidden = true;
var mb = document.getElementById('moreBtn');
if (mb) mb.setAttribute('aria-expanded', 'false');
}
}
function init() {
var item = document.getElementById('nameItem');
var shell = document.getElementById('nameShell');
var el = inputEl();
var done = document.getElementById('nameDone');
sub = document.getElementById('nameItemSub');
if (!item || !shell || !el) return;
el.placeholder = computeDefault();
var pending = null;
var focusTimer = null;
function setOpen(open) {
shell.classList.toggle('open', open);
shell.setAttribute('aria-hidden', String(!open));
shell.inert = !open;
clearTimeout(focusTimer);
if (open) {
var ts = document.getElementById('tuneShell');
if (ts && ts.classList.contains('open')) {
ts.classList.remove('open'); ts.setAttribute('aria-hidden', 'true'); ts.inert = true;
var tb = document.getElementById('tuneBtn');
if (tb) { tb.classList.remove('open'); tb.setAttribute('aria-expanded', 'false'); }
}
focusTimer = setTimeout(function () {
focusTimer = null;
if (!shell.classList.contains('open')) return;
el.focus(); el.select();
}, 160);
}
}
API._setOpen = setOpen;
API._open = function (opts) {
pending = typeof opts.onConfirm === 'function' ? opts.onConfirm : null;
if (done) done.textContent = opts.label || 'Done';
closeAnyMenu();
setTimeout(function () { setOpen(true); }, 40);
};
function confirm() {
var cb = pending;
pending = null;
if (done) done.textContent = 'Done';
setOpen(false);
if (cb) { try { cb(); } catch (e) {} }
}
function cancel() { pending = null; if (done) done.textContent = 'Done'; setOpen(false); }
item.addEventListener('click', function (e) {
e.preventDefault();
e.stopPropagation();
API._open({});
});
el.addEventListener('input', syncLabel);
var exp = document.getElementById('exportName');
if (exp) {
exp.addEventListener('input', function () { exp._skriblDirty = true; });
}
el.addEventListener('keydown', function (e) {
if (e.key === 'Enter') { e.preventDefault(); confirm(); }
else if (e.key === 'Escape') { cancel(); }
});
if (done) done.addEventListener('click', confirm);
document.addEventListener('click', function (e) {
if (shell.classList.contains('open') && !shell.contains(e.target)) cancel();
});
syncLabel();
}
API._setOpen = function () {};
API._open = function () {};
window.SkriblName = API;
if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
else init();
})();

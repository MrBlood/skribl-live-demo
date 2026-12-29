
(function () {
'use strict';
var KEY = 'skribl_recent_colors';
var LIMIT = 6;
var HEX = /^#[0-9a-f]{6}$/;
function normalise(hex) {
hex = String(hex == null ? '' : hex).trim().toLowerCase();
return HEX.test(hex) ? hex : null;
}
function load() {
try {
var raw = JSON.parse(localStorage.getItem(KEY) || '[]');
if (!Array.isArray(raw)) return [];
var out = [];
for (var i = 0; i < raw.length; i++) {
var c = normalise(raw[i]);
if (c && out.indexOf(c) === -1) out.push(c);
}
return out.slice(0, LIMIT);
} catch (e) {
return [];
}
}
function save(list) {
try { localStorage.setItem(KEY, JSON.stringify(list)); } catch (e) {}
}
function create(opts) {
opts = opts || {};
var wrap = opts.wrap || null;
var row = opts.row || null;
var onPick = typeof opts.onPick === 'function' ? opts.onPick : function () {};
var onChange = typeof opts.onChange === 'function' ? opts.onChange : function () {};
var list = load();
function render() {
if (!wrap) return;
wrap.innerHTML = '';
for (var i = 0; i < list.length; i++) {
(function (hex) {
var b = document.createElement('button');
b.type = 'button';
b.className = 'recent-swatch';
b.style.background = hex;
b.setAttribute('aria-label', 'Use colour ' + hex);
b.title = hex;
b.addEventListener('click', function () { onPick(hex); });
wrap.appendChild(b);
}(list[i]));
}
if (row) row.hidden = list.length === 0;
}
function add(hex) {
var c = normalise(hex);
if (!c) return false;
var next = [c];
for (var i = 0; i < list.length; i++) {
if (list[i] !== c) next.push(list[i]);
}
list = next.slice(0, LIMIT);
save(list);
render();
onChange(list.slice());
return true;
}
render();
onChange(list.slice());
return {
add: add,
render: render,
list: function () { return list.slice(); },
clear: function () { list = []; save(list); render(); onChange([]); }
};
}
window.SkriblRecentColors = { create: create, LIMIT: LIMIT };
}());

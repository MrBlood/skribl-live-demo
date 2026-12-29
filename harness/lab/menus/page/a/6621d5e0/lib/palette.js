
(function (global) {
'use strict';
var PEN = [
{ hex: '#7c5cff', name: ((window.SKRIBL_WORDS || {}).app || 'Skribl') + ' purple' },
{ hex: '#ffffff', name: 'Paper white' },
{ hex: '#ff48b0', name: 'Fluoro pink' },
{ hex: '#ff6c2f', name: 'Hot orange' },
{ hex: '#ffe800', name: 'Acid yellow' },
{ hex: '#00a95c', name: 'Ink green' },
{ hex: '#0078bf', name: 'Ink blue' },
{ hex: '#141414', name: 'Toner black', dark: true }
];
function mount(group, opts) {
if (!group) return [];
opts = opts || {};
var before = opts.before
|| group.querySelector('.color-custom-wrap')
|| group.firstChild;
var made = [];
PEN.forEach(function (c, i) {
var b = global.document.createElement('button');
b.type = 'button';
b.className = 'color-dot' + (i === 0 && opts.selectFirst ? ' active' : '');
b.style.background = c.hex;
b.dataset.color = c.hex;
if (c.dark) b.dataset.ink = 'dark';
b.setAttribute('aria-label', c.name);
if (typeof opts.onPick === 'function') {
b.addEventListener('click', function () { opts.onPick(c.hex, b); });
}
group.insertBefore(b, before);
made.push(b);
});
return made;
}
global.SkriblPalette = { PEN: PEN, hexes: PEN.map(function (c) { return c.hex; }),
mount: mount };
})(window);

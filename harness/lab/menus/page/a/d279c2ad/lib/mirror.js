
(function () {
'use strict';
var MODES = ['off', 'vertical', 'horizontal', 'both'];
var KEY = 'skribl_mirror';
var mode = 'off';
try {
var saved = localStorage.getItem(KEY);
if (MODES.indexOf(saved) !== -1) mode = saved;
} catch (e) {}
function getMode() { return mode; }
function setMode(m) {
if (MODES.indexOf(m) === -1) return mode;
mode = m;
try { localStorage.setItem(KEY, mode); } catch (e) {}
return mode;
}
function active() { return mode !== 'off'; }
function reflect(pt, w, h) {
if (mode === 'off' || !pt) return [];
var out = [];
if (mode === 'vertical' || mode === 'both') out.push({ x: w - pt.x, y: pt.y });
if (mode === 'horizontal' || mode === 'both') out.push({ x: pt.x, y: h - pt.y });
if (mode === 'both') out.push({ x: w - pt.x, y: h - pt.y });
return out;
}
function count() {
return mode === 'off' ? 0 : (mode === 'both' ? 3 : 1);
}
function create(opts) {
opts = opts || {};
var seg = opts.seg || null;
var onChange = typeof opts.onChange === 'function' ? opts.onChange : function () {};
if (!seg) return null;
function render() {
var btns = seg.querySelectorAll('[data-mirror]');
for (var i = 0; i < btns.length; i++) {
var on = btns[i].getAttribute('data-mirror') === mode;
btns[i].classList.toggle('active', on);
btns[i].classList.toggle('on', on);
btns[i].setAttribute('aria-pressed', String(on));
}
}
seg.addEventListener('click', function (e) {
var b = e.target.closest ? e.target.closest('[data-mirror]') : null;
if (!b || !seg.contains(b)) return;
setMode(b.getAttribute('data-mirror'));
render();
onChange(mode);
});
render();
return { render: render, mode: getMode };
}
var api = {
MODES: MODES.slice(),
mode: getMode, setMode: setMode, active: active,
reflect: reflect, count: count, create: create
};
if (typeof window !== 'undefined') window.SkriblMirror = api;
if (typeof module !== 'undefined' && module.exports) module.exports = api;
})();

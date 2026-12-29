
(function () {
'use strict';
var KEY = 'skribl_eraser_mult';
var ALLOWED = [2, 3, 5];
var DEFAULT = 3;
var mult = DEFAULT;
try {
var raw = parseFloat(localStorage.getItem(KEY));
if (ALLOWED.indexOf(raw) !== -1) mult = raw;
} catch (e) {}
function eraserMult() { return mult; }
function setEraserMult(n) {
n = parseFloat(n);
if (ALLOWED.indexOf(n) === -1) return mult;
mult = n;
try { localStorage.setItem(KEY, String(mult)); } catch (e) {}
return mult;
}
function sizeFor(size, erase) {
return erase ? size * mult : size;
}
function create(opts) {
opts = opts || {};
var seg = opts.seg || null;
var onChange = typeof opts.onChange === 'function' ? opts.onChange : function () {};
if (!seg) return null;
function render() {
var buttons = seg.querySelectorAll('[data-eraser]');
for (var i = 0; i < buttons.length; i++) {
var on = parseFloat(buttons[i].getAttribute('data-eraser')) === mult;
buttons[i].classList.toggle('active', on);
buttons[i].classList.toggle('on', on);
buttons[i].setAttribute('aria-pressed', String(on));
}
}
seg.addEventListener('click', function (e) {
var btn = e.target.closest ? e.target.closest('[data-eraser]') : null;
if (!btn || !seg.contains(btn)) return;
setEraserMult(btn.getAttribute('data-eraser'));
render();
onChange(mult);
});
render();
return { render: render, value: eraserMult };
}
var api = {
DEFAULT: DEFAULT,
ALLOWED: ALLOWED.slice(),
eraserMult: eraserMult,
setEraserMult: setEraserMult,
sizeFor: sizeFor,
create: create
};
if (typeof window !== 'undefined') window.SkriblEraser = api;
if (typeof module !== 'undefined' && module.exports) module.exports = api;
})();


(function () {
'use strict';
var ALPHA = { off: 1, low: 0.5, high: 0.25 };
function alphaFor(level) {
return Object.prototype.hasOwnProperty.call(ALPHA, level) ? ALPHA[level] : 1;
}
function create(opts) {
opts = opts || {};
var seg = opts.seg || null;
var onChange = typeof opts.onChange === 'function' ? opts.onChange : function () {};
var onRender = typeof opts.onRender === 'function' ? opts.onRender : function () {};
if (!seg) return null;
function select(btn) {
var buttons = seg.querySelectorAll('[data-smooth]');
for (var i = 0; i < buttons.length; i++) {
var _sel = buttons[i] === btn;
buttons[i].classList.toggle('active', _sel);
buttons[i].setAttribute('aria-pressed', String(_sel));
}
onChange(alphaFor(btn && btn.dataset ? btn.dataset.smooth : 'off'));
onRender();
}
seg.addEventListener('click', function (e) {
var btn = e.target.closest ? e.target.closest('[data-smooth]') : null;
if (!btn) return;
select(btn);
});
return {
alphaFor: alphaFor,
current: function () {
var on = seg.querySelector('[data-smooth].active');
return alphaFor(on && on.dataset ? on.dataset.smooth : 'off');
}
};
}
window.SkriblSmoothing = { create: create, alphaFor: alphaFor, ALPHA: ALPHA };
}());

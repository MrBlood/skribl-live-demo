
function addSliderNudgers(input, opts) {
opts = opts || {};
if (!input || input.dataset.nudged) return;
input.dataset.nudged = '1';
var parent = input.parentNode;
var wrap = document.createElement('div');
wrap.className = 'slider-nudge-wrap';
parent.insertBefore(wrap, input);
var minus = document.createElement('button');
var plus = document.createElement('button');
minus.type = plus.type = 'button';
minus.className = plus.className = 'slider-nudge-btn';
var M = window.SkriblMarks;
if (M) { M.into(minus, 'minus', '−'); M.into(plus, 'plus', '+'); }
else { minus.textContent = '−'; plus.textContent = '+'; }
minus.setAttribute('aria-label', 'Decrease');
plus.setAttribute('aria-label', 'Increase');
wrap.appendChild(minus);
wrap.appendChild(input);
wrap.appendChild(plus);
var step = opts.step != null ? opts.step : (parseFloat(input.step) || 1);
function apply(dir) {
if (opts.nudgeFn) { opts.nudgeFn(dir); return; }
var min = parseFloat(input.min) || 0;
var maxRaw = parseFloat(input.max);
var max = isFinite(maxRaw) ? maxRaw : Infinity;
var next = (parseFloat(input.value) || 0) + dir * step;
next = Math.max(min, Math.min(next, max));
next = Math.round(next / step) * step;
input.value = next;
input.dispatchEvent(new Event('input', { bubbles: true }));
}
function bind(btn, dir) {
var holdTimer = null, repeat = null;
var start = function (e) {
e.preventDefault();
apply(dir);
holdTimer = setTimeout(function () { repeat = setInterval(function () { apply(dir); }, 90); }, 350);
};
var end = function () { clearTimeout(holdTimer); if (repeat) clearInterval(repeat); repeat = null; };
btn.addEventListener('mousedown', start);
btn.addEventListener('touchstart', start, { passive: false });
btn.addEventListener('mouseup', end);
btn.addEventListener('mouseleave', end);
btn.addEventListener('touchend', end);
btn.addEventListener('touchcancel', end);
btn.addEventListener('click', function (e) { if (e.detail === 0) apply(dir); });
}
bind(minus, -1);
bind(plus, 1);
}

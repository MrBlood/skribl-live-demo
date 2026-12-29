
(function () {
'use strict';
var KEY = 'skribl_pressure';
var PRESSURE_MIN = 0.35;
var enabled = true;
try { enabled = localStorage.getItem(KEY) !== 'off'; } catch (e) {}
function isEnabled() { return enabled; }
function setEnabled(on) {
enabled = !!on;
try { localStorage.setItem(KEY, enabled ? 'on' : 'off'); } catch (e) {}
return enabled;
}
function sizeFrom(base, raw) {
if (!enabled) return base;
if (!(raw > 0)) return base;
return base * (PRESSURE_MIN + (1 - PRESSURE_MIN) * Math.min(1, raw));
}
function create(opts) {
opts = opts || {};
var seg = opts.seg || null;
var onChange = typeof opts.onChange === 'function' ? opts.onChange : function () {};
if (!seg) return null;
function render() {
var btns = seg.querySelectorAll('[data-pressure]');
for (var i = 0; i < btns.length; i++) {
var on = (btns[i].getAttribute('data-pressure') === 'on') === enabled;
btns[i].classList.toggle('active', on);
btns[i].classList.toggle('on', on);
btns[i].setAttribute('aria-pressed', String(on));
}
}
seg.addEventListener('click', function (e) {
var b = e.target.closest ? e.target.closest('[data-pressure]') : null;
if (!b || !seg.contains(b)) return;
setEnabled(b.getAttribute('data-pressure') === 'on');
render();
onChange(enabled);
});
render();
return { render: render };
}
var api = {
PRESSURE_MIN: PRESSURE_MIN,
enabled: isEnabled,
setEnabled: setEnabled,
sizeFrom: sizeFrom,
create: create
};
if (typeof window !== 'undefined') window.SkriblPressure = api;
if (typeof module !== 'undefined' && module.exports) module.exports = api;
})();

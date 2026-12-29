
(function () {
'use strict';
var pick = document.querySelector('[data-paper-pick]');
var group = document.getElementById('bgGroup');
if (!pick || !group) return;
var opts = Array.prototype.slice.call(pick.querySelectorAll('[data-paper]'));
var any = pick.querySelector('[data-paper-any]'), anyIn = any && any.querySelector('input[type="color"]');
var anyDot = any && any.querySelector('.paper-dot');
var custom = document.getElementById('customBgInput'), customBtn = document.getElementById('customBgBtn');
function lit() {
var on = group.querySelector('.bg-swatch.active[data-bg]');
var hex = on ? String(on.getAttribute('data-bg')).toLowerCase() : '';
opts.forEach(function (b) {
b.setAttribute('aria-pressed', String(String(b.getAttribute('data-paper')).toLowerCase() === hex));
});
if (any) {
var mine = !!(customBtn && customBtn.classList.contains('active')), c = customBtn && customBtn.style.getPropertyValue('--custom-color');
any.classList.toggle('is-on', mine);
anyDot.classList.toggle('has-color', !!(mine && c));
if (mine && c) anyDot.style.setProperty('--custom-color', c);
}
}
var SLOP = 6;
var press = null, handed = false;
function canvasOf() { return document.getElementById('canvas') || document.getElementById('pad'); }
function again(type, e, x, y) {
return new PointerEvent(type, {
bubbles: true, cancelable: true, composed: true,
pointerId: e.pointerId, pointerType: e.pointerType, isPrimary: e.isPrimary,
clientX: x, clientY: y, screenX: e.screenX + (x - e.clientX), screenY: e.screenY + (y - e.clientY),
pressure: e.pressure, tangentialPressure: e.tangentialPressure, tiltX: e.tiltX, tiltY: e.tiltY,
twist: e.twist, width: e.width, height: e.height,
button: type === 'pointerdown' ? 0 : -1, buttons: 1
});
}
pick.addEventListener('pointerdown', function (e) {
if (!e.target.closest('[data-paper], [data-paper-any]') || (e.button != null && e.button !== 0)) return;
press = e;
handed = false;
});
document.addEventListener('pointermove', function (e) {
if (!press || handed || e.pointerId !== press.pointerId) return;
if (Math.hypot(e.clientX - press.clientX, e.clientY - press.clientY) < SLOP) return;
var c = canvasOf();
if (!c) return;
handed = true;
c.dispatchEvent(again('pointerdown', press, press.clientX, press.clientY));
c.dispatchEvent(again('pointermove', e, e.clientX, e.clientY));
}, true);
function lift(e) { if (press && e.pointerId === press.pointerId) press = null; }
document.addEventListener('pointerup', lift, true);
document.addEventListener('pointercancel', lift, true);
pick.addEventListener('touchmove', function (e) { if (e.cancelable) e.preventDefault(); }, { passive: false });
pick.addEventListener('click', function (e) {
var b = e.target && e.target.closest && e.target.closest('[data-paper]');
if (!b) return;
var hex = String(b.getAttribute('data-paper')).toLowerCase();
var sw = Array.prototype.find.call(group.querySelectorAll('.bg-swatch[data-bg]'), function (s) {
return String(s.getAttribute('data-bg')).toLowerCase() === hex;
});
if (sw) sw.click();
lit();
chosen();
});
if (anyIn && custom) {
anyIn.value = custom.value;
anyIn.addEventListener('input', function () {
custom.value = anyIn.value;
custom.dispatchEvent(new Event('input', { bubbles: true }));
});
anyIn.addEventListener('change', function () {
custom.value = anyIn.value;
custom.dispatchEvent(new Event('change', { bubbles: true }));
chosen();
});
} else if (any) {
any.hidden = true;
}
var hint = pick.closest('.canvas-empty-hint');
function chosen() { if (hint) hint.classList.add('is-picked'); }
if (hint) {
var wasHidden = hint.classList.contains('hidden');
new MutationObserver(function () {
var h = hint.classList.contains('hidden');
if (wasHidden && !h) hint.classList.remove('is-picked');
wasHidden = h;
}).observe(hint, { attributes: true, attributeFilter: ['class'] });
}
new MutationObserver(lit).observe(group, { subtree: true, attributes: true, attributeFilter: ['class'] });
lit();
var pen = document.getElementById('penToolBtn');
var photo = document.getElementById('photoUploadBtn');
function aside() {
var b = document.body.classList;
pick.classList.toggle('is-aside', !!((pen && !pen.classList.contains('active'))
|| (photo && photo.classList.contains('loaded'))
|| b.contains('text-open') || b.contains('text-placing') || b.contains('text-writing') || b.contains('recoloring')
|| b.contains('eyedropping')));
}
if (pen) new MutationObserver(aside).observe(pen, { attributes: true, attributeFilter: ['class'] });
if (photo) new MutationObserver(aside).observe(photo, { attributes: true, attributeFilter: ['class'] });
new MutationObserver(aside).observe(document.body, { attributes: true, attributeFilter: ['class'] });
aside();
})();


const _paintSwoosh = (window.SkriblPenSwoosh && window.SkriblPenSwoosh.wire)
? window.SkriblPenSwoosh.wire({
canvas: 'penSwoosh', button: 'penToolBtn', range: 'brushSizeRange', scope: '#drawPanel, #toolBar',
state: () => ({ brush: window.SkriblBrush ? window.SkriblBrush.name() : 'pen',
size: size, color: color, opacity: strokeOpacity, bg: bgColor })
})
: () => {};
function paintPenSwoosh() {
_paintSwoosh();
if (window.SkriblPadRecolor) window.SkriblPadRecolor.sync();
}
const _mediaTabs = (window.SkriblMediaTabs && _padDrawerCtl) ? window.SkriblMediaTabs.attach({
ctl: _padDrawerCtl, button: 'mediaOpenBtn', strip: 'mediaTabs',
dot: 'mediaTabDot', sources: ['photoTabDot', 'musicTabDot']
}) : null;
function syncMediaTabs(name) {
if (_mediaTabs) _mediaTabs.sync(name);
if (name !== 'music') padLinesDown();
}
if (_padDrawerCtl) _padDrawerCtl.side({ canvas: 'canvas', move: '.canvas-area, #toolBar', row: '.canvas-area',
glide: '.canvas-wrap', over: '.tune-shell', fit: () => layoutEditorCanvas() });
if (_padDrawerCtl && window.SkriblSideTabs) window.SkriblSideTabs.attach({ ctl: _padDrawerCtl });
if (window.SkriblPendingCards && window.SkriblPendingCards.bindDrops && _padDrawerCtl) {
window.SkriblPendingCards.bindDrops({
card: 'mediaCard', current: () => _padDrawerCtl.current(),
inputs: { photo: 'photoInput', music: 'musicInput' },
say: (msg, anchor) => showToast(msg, anchor)
});
}
window._skriblDrawersAside = () => {
const tune = document.getElementById('tuneShell');
const h = tune && getComputedStyle(tune).position === 'static' ? tune.offsetHeight : 0;
const open = ['mediaCard', 'drawPanel'].map((id) => document.getElementById(id))
.filter((el) => el && el.offsetHeight > 0 && getComputedStyle(el).position === 'static');
const was = open.map((el) => [el.style.getPropertyValue('position'), el.style.getPropertyPriority('position')]);
open.forEach((el) => el.style.setProperty('position', 'absolute', 'important'));
return { h: h, back: () => open.forEach((el, i) => {
if (was[i][0]) el.style.setProperty('position', was[i][0], was[i][1]);
else el.style.removeProperty('position');
}) };
};
if (window.SkriblChromeFit) {
window.SkriblChromeFit.watch({
chrome: [document.querySelector('.header'), document.getElementById('toolBar')],
target: canvas, fit: resizeCanvas
});
}
if (window.SkriblDrawerDetent && window.SkriblDrawerDetent.followGrowth && _padDrawerCtl) {
window.SkriblDrawerDetent.followGrowth(document.getElementById('mediaCard'), {
current: () => { const c = _padDrawerCtl.current(); return c === 'photo' || c === 'music' ? c : null; },
dock: document.getElementById('toolBar')
});
}
function showTakeHint() {
if (!recording || !window.SkriblHints || !recordBtn || recordBtn.hidden) return;
if (navigator.webdriver && window.__skriblTakeHintForce !== true) return;
const touch = !!(window.matchMedia && window.matchMedia('(hover: none)').matches);
window.SkriblHints.show('take-done',
'You’re recording. ' + (touch ? 'Tap' : 'Click') + ' Done when you’re finished.', { under: recordBtn });
}
(function () {
const dot = document.querySelector('#recIndicator .dot');
const still = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : { matches: false };
const can = !!(dot && dot.animate && typeof KeyframeEffect !== 'undefined' && 'pseudoElement' in KeyframeEffect.prototype);
let breath = null, was = false;
function sync() {
const rec = document.body.classList.contains('recording');
if (was && !rec && window.SkriblHints) window.SkriblHints.hide('take-done');
was = rec;
const on = can && rec && !still.matches;
if (on && !breath) {
breath = dot.animate([
{ transform: 'scale(0.636)', opacity: 0.533, easing: 'ease-in-out' },
{ transform: 'scale(1)', opacity: 1, easing: 'ease-in-out' },
{ transform: 'scale(0.636)', opacity: 0.533 }
], { duration: 2400, iterations: Infinity, pseudoElement: '::before' });
} else if (!on && breath) { breath.cancel(); breath = null; }
}
new MutationObserver(sync).observe(document.body, { attributes: true, attributeFilter: ['class'] });
if (still.addEventListener) still.addEventListener('change', sync);
sync();
})();

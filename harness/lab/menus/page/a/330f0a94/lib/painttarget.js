
(function () {
'use strict';
var seg = document.getElementById('paintTargetSeg');
if (seg) {
seg.addEventListener('click', function (e) {
var btn = e.target.closest('button[data-target]');
if (!btn) return;
var target = btn.dataset.target;
seg.querySelectorAll('button').forEach(function (b) {
var on = b === btn;
b.classList.toggle('active', on);
b.setAttribute('aria-pressed', String(on));
});
['colorGroup', 'colorTools', 'bgGroup', 'grainGroup', 'paintGroup', 'paintMore'].forEach(function (id) {
var g = document.getElementById(id);
if (g) g.hidden = g.dataset.target !== target;
});
var recent = document.getElementById('recentRow');
if (recent) {
var swatches = document.getElementById('recentColors');
var has = !!(swatches && swatches.children.length);
recent.hidden = (target !== 'stroke') || !has;
}
});
}
})();

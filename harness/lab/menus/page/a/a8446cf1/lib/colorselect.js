
(function () {
'use strict';
var HEX = /^#[0-9a-f]{6}$/;
function normalise(hex) {
hex = String(hex == null ? '' : hex).trim().toLowerCase();
return HEX.test(hex) ? hex : null;
}
function apply(group, hex) {
var c = normalise(hex);
if (!c) return null;
var matched = null;
if (group) {
var dots = group.querySelectorAll('.color-dot');
for (var i = 0; i < dots.length; i++) {
var d = dots[i];
var isMatch = !!(d.dataset && d.dataset.color
&& d.dataset.color.toLowerCase() === c);
if (isMatch) matched = d;
d.classList.toggle('active', isMatch);
}
}
return { hex: c, matched: matched };
}
window.SkriblColorSelect = { apply: apply, normalise: normalise };
}());

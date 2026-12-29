
(function () {
'use strict';
function el(x) { return typeof x === 'string' ? document.getElementById(x) : x; }
function attach(o) {
var ctl = o.ctl, button = el(o.button), strip = el(o.strip), out = el(o.dot);
var last = 'photo';
var tabs = strip ? strip.querySelectorAll('[data-media-tab]') : [];
function sync(name) {
if (name) last = name;
var cur = ctl ? ctl.current() : null;
var on = cur === 'photo' || cur === 'music' ? cur : null;
if (strip) strip.hidden = !on;
for (var i = 0; i < tabs.length; i++) {
tabs[i].setAttribute('aria-selected', String(tabs[i].getAttribute('data-media-tab') === on));
}
}
if (button && ctl) button.addEventListener('click', function (e) {
e.stopPropagation();
var cur = ctl.current();
ctl.open(cur === 'photo' || cur === 'music' ? null : last);
});
for (var i = 0; i < tabs.length; i++) {
tabs[i].addEventListener('click', function (e) {
e.stopPropagation();
if (ctl) ctl.open(this.getAttribute('data-media-tab'));
});
}
var src = (o.sources || []).map(el).filter(Boolean);
if (out && src.length) {
var mirror = function () {
var shown = src.filter(function (d) { return !d.hidden; });
out.hidden = !shown.length;
out.classList.toggle('pending', shown.some(function (d) { return d.classList.contains('pending'); }));
};
src.forEach(function (d) {
new MutationObserver(mirror).observe(d, { attributes: true, attributeFilter: ['hidden', 'class'] });
});
mirror();
}
return { sync: sync };
}
window.SkriblMediaTabs = { attach: attach };
})();

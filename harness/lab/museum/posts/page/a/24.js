
(function (global) {
'use strict';
var GLIDE = 'height 0.24s cubic-bezier(0.2, 0.7, 0.2, 1)';
var still = global.matchMedia && global.matchMedia('(prefers-reduced-motion: reduce)');
function sync(tc) {
var btn = tc._more;
if (!btn) return false;
var cs = getComputedStyle(tc);
var line = parseFloat(cs.lineHeight) || 21;
var words = tc.scrollHeight - (parseFloat(cs.paddingTop) || 0) - (parseFloat(cs.paddingBottom) || 0);
var over = words > line * 2 + 1, was = !btn.hidden;
if (was !== over) btn.hidden = !over;
if (tc.parentNode) tc.parentNode.classList.toggle('cap-more', over);
return was !== over;
}
function toggle(tc) {
var btn = tc._more, open = !tc._open;
tc._open = open;
var from = tc.getBoundingClientRect().height;
tc.style.transition = 'none';
tc.style.height = '';
tc.classList.toggle('is-open', open);
var to = tc.getBoundingClientRect().height;
tc._shut = open ? from : to;
btn.textContent = open ? 'less' : 'more';
btn.setAttribute('aria-expanded', open ? 'true' : 'false');
btn.setAttribute('aria-label', open ? 'Show less of the caption' : 'Read more of the caption');
var g = tc._glide = {};
if ((still && still.matches) || Math.abs(to - from) < 1) { tc.style.transition = ''; return; }
tc.classList.add('is-open');
tc.style.height = from + 'px';
void tc.offsetHeight;
tc.style.transition = GLIDE;
tc.style.height = to + 'px';
var done = function (e) {
if (e && (e.target !== tc || e.propertyName !== 'height')) return;
tc.removeEventListener('transitionend', done);
if (tc._glide !== g) return;
tc._glide = null;
tc.style.transition = '';
tc.style.height = '';
tc.classList.toggle('is-open', tc._open);
};
tc.addEventListener('transitionend', done);
setTimeout(done, 420);
}
function attach(tc, btn) {
if (tc._more === btn) return;
tc._more = btn;
btn.textContent = 'more';
btn.setAttribute('aria-expanded', 'false');
btn.setAttribute('aria-label', 'Read more of the caption');
btn.addEventListener('click', function () { toggle(tc); });
}
function watcher(then) {
return global.ResizeObserver ? new ResizeObserver(function (rows) {
for (var i = 0; i < rows.length; i++) if (sync(rows[i].target) && then) then(rows[i].target);
}) : null;
}
global.SkriblCapMore = { attach: attach, sync: sync, toggle: toggle, watcher: watcher };
})(window);

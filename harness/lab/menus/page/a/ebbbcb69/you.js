
(function () {
'use strict';
var doc = document;
var day = null, dayYear = null, hour = null;
try {
day = new Intl.DateTimeFormat(undefined, { month: 'short', day: 'numeric' });
dayYear = new Intl.DateTimeFormat(undefined, { month: 'short', day: 'numeric', year: 'numeric' });
hour = new Intl.DateTimeFormat(undefined, { month: 'short', day: 'numeric', hour: 'numeric', minute: '2-digit' });
} catch (e) {   }
if (day) {
var thisYear = new Date().getFullYear();
Array.prototype.forEach.call(doc.querySelectorAll('time[datetime]:not([data-ago])'), function (t) {
var d = new Date(t.getAttribute('datetime'));
if (isNaN(d.getTime())) return;
t.textContent = (t.hasAttribute('data-time') ? hour : d.getFullYear() === thisYear ? day : dayYear).format(d);
});
}
Array.prototype.forEach.call(doc.querySelectorAll('[data-copy]'), function (btn) {
var field = doc.getElementById(btn.getAttribute('data-copy'));
if (!field) return;
var label = btn.textContent, timer = 0;
btn.addEventListener('click', function () {
function done() {
btn.textContent = btn.getAttribute('data-copied') || label;
clearTimeout(timer);
timer = setTimeout(function () { btn.textContent = label; }, 2000);
}
function byHand() { field.focus(); field.select(); }
if (navigator.clipboard && navigator.clipboard.writeText) {
navigator.clipboard.writeText(field.value).then(done, byHand);
} else {
byHand();
}
});
});
(function newPosts() {
var panel = doc.querySelector('[data-new-posts]'), SW = window.SocialSwitch;
if (!panel || !SW) return;
var tokenMeta = doc.querySelector('meta[name="social-csrf"]');
var sayEl = panel.querySelector('[data-np-say]');
Array.prototype.forEach.call(panel.querySelectorAll('[data-np]'), function (blk) {
var which = blk.getAttribute('data-np');
var sw = blk.querySelector('[data-who-switch], [data-quote-switch], [data-comment-switch]'),
says = blk.querySelector('[data-who-say], [data-quote-say], [data-comment-say]');
var on = panel.getAttribute('data-np-' + which) || 'everyone';
SW.watch(sw);
SW.press(sw, on, true);
SW.says(says, on);
sw.addEventListener('click', function (e) {
var c = e.target.closest('[data-choice]');
if (!c) return;
var want = c.getAttribute('data-choice'), was = on;
if (want === was) return;
on = want;
SW.press(sw, want, false);
SW.says(says, want);
sayEl.hidden = true;
fetch(panel.getAttribute('data-new-posts'), { method: 'POST', credentials: 'same-origin',
headers: { 'Content-Type': 'application/json', 'X-Social-CSRF': tokenMeta ? tokenMeta.getAttribute('content') : '' },
body: JSON.stringify({ which: which, by: want }) })
.then(function (r) { return r.ok ? r.json() : Promise.reject(new Error(String(r.status))); })
.then(function () { panel.setAttribute('data-np-' + which, want); }, function () {
on = was;
SW.press(sw, was, false);
SW.says(says, was);
sayEl.textContent = sayEl.getAttribute('data-network') || '';
sayEl.hidden = false;
});
});
});
})();
(function movingOver() {
var panel = doc.querySelector('[data-moving-over]'), SW = window.SocialSwitch;
if (!panel || !SW) return;
var tokenMeta = doc.querySelector('meta[name="social-csrf"]');
var sw = panel.querySelector('[data-mv-switch]'), says = panel.querySelector('[data-mv-say]');
var failEl = panel.querySelector('[data-mv-fail]');
var on = panel.getAttribute('data-mv-over') || 'all';
SW.watch(sw);
SW.press(sw, on, true);
SW.says(says, on);
sw.addEventListener('click', function (e) {
var c = e.target.closest('[data-choice]');
if (!c) return;
var want = c.getAttribute('data-choice'), was = on;
if (want === was) return;
on = want;
SW.press(sw, want, false);
SW.says(says, want);
failEl.hidden = true;
fetch(panel.getAttribute('data-moving-over'), { method: 'POST', credentials: 'same-origin',
headers: { 'Content-Type': 'application/json', 'X-Social-CSRF': tokenMeta ? tokenMeta.getAttribute('content') : '' },
body: JSON.stringify({ over: want }) })
.then(function (r) { return r.ok ? r.json() : Promise.reject(new Error(String(r.status))); })
.then(function () { panel.setAttribute('data-mv-over', want); }, function () {
on = was;
SW.press(sw, was, false);
SW.says(says, was);
failEl.textContent = failEl.getAttribute('data-network') || '';
failEl.hidden = false;
});
});
})();
(function watching() {
var panel = doc.querySelector('[data-watching]'), SW = window.SocialSwitch;
if (!panel || !SW) return;
var tokenMeta = doc.querySelector('meta[name="social-csrf"]');
var failEl = panel.querySelector('[data-wt-fail]');
var FIRST = { start: 'artist', sound: 'off', self: 'open', signed: 'tabs' };
Array.prototype.forEach.call(panel.querySelectorAll('[data-wt-switch]'), function (sw) {
var which = sw.getAttribute('data-wt-switch');
var says = sw.parentNode.querySelector('[data-wt-say]');
var pressed = sw.querySelector('button[aria-pressed="true"]');
var on = pressed ? pressed.getAttribute('data-choice') : FIRST[which];
SW.watch(sw);
SW.press(sw, on, true);
SW.says(says, on);
function say(to) {
if (to === FIRST[which]) doc.documentElement.removeAttribute('data-watch-' + which);
else doc.documentElement.setAttribute('data-watch-' + which, to);
}
sw.addEventListener('click', function (e) {
var c = e.target.closest('[data-choice]');
if (!c) return;
var want = c.getAttribute('data-choice'), was = on;
if (want === was) return;
on = want;
SW.press(sw, want, false);
SW.says(says, want);
say(want);
failEl.hidden = true;
fetch(panel.getAttribute('data-watching'), { method: 'POST', credentials: 'same-origin',
headers: { 'Content-Type': 'application/json', 'X-Social-CSRF': tokenMeta ? tokenMeta.getAttribute('content') : '' },
body: JSON.stringify({ which: which, to: want }) })
.then(function (r) { return r.ok ? r.json() : Promise.reject(new Error(String(r.status))); })
.then(null, function () {
on = was;
SW.press(sw, was, false);
SW.says(says, was);
say(was);
failEl.textContent = failEl.getAttribute('data-network') || '';
failEl.hidden = false;
});
});
});
})();
var T = window.SkriblTheme, sw = doc.querySelector('[data-theme-switch]');
if (!T || !sw) return;
var pill = sw.querySelector('.theme-pill');
var opts = Array.prototype.slice.call(sw.querySelectorAll('button[data-choice]'));
var fading = null, waiting = null;
function place(first) {
var on = sw.querySelector('button[aria-pressed="true"]');
var g = sw.getBoundingClientRect(), b = on ? on.getBoundingClientRect() : null;
if (!pill || !b || !b.width || !g.width) { sw.removeAttribute('data-pill'); return; }
var x = Math.round((b.left - g.left - sw.clientLeft - (parseFloat(getComputedStyle(pill).left) || 0)) * 100) / 100;
if (first) pill.style.transition = 'opacity 0.18s ease';
pill.style.transform = 'translateX(' + x + 'px)';
pill.style.width = (Math.round(b.width * 100) / 100) + 'px';
if (first) {
sw.setAttribute('data-pill', '');
void pill.offsetWidth;
pill.style.transition = '';
}
}
function show(choice, first) {
opts.forEach(function (b) { b.setAttribute('aria-pressed', b.getAttribute('data-choice') === choice ? 'true' : 'false'); });
place(first);
}
function choose(choice) {
if (fading) { waiting = choice; return; }
if (choice === T.mode()) return;
var go = function () { T.set(choice); show(T.mode(), false); };
if (!doc.startViewTransition) { go(); return; }
var vt = doc.startViewTransition(go);
fading = vt;
var done = function () {
fading = null;
var next = waiting;
waiting = null;
if (next) choose(next);
};
vt.finished.then(done, done);
}
show(T.mode(), true);
T.onChange(function () { if (!fading) show(T.mode(), false); });
sw.addEventListener('click', function (e) {
var b = e.target.closest ? e.target.closest('button[data-choice]') : null;
if (b) choose(b.getAttribute('data-choice'));
});
doc.addEventListener('click', function (e) {
if (!fading || e.target !== doc.documentElement) return;
for (var i = 0; i < opts.length; i++) {
var r = opts[i].getBoundingClientRect();
if (e.clientX >= r.left && e.clientX < r.right && e.clientY >= r.top && e.clientY < r.bottom) {
choose(opts[i].getAttribute('data-choice'));
return;
}
}
});
window.addEventListener('pageshow', function (e) { if (e.persisted) show(T.mode(), true); });
})();

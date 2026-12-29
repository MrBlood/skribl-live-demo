
(function (global) {
'use strict';
var doc = global.document, el = doc.getElementById('sidePill');
if (!el) return;
var card = el.querySelector('.sp-card'), said = el.querySelector('.sp-said'), sides = [].slice.call(el.querySelectorAll('.sp-side'));
var still = global.matchMedia ? global.matchMedia('(prefers-reduced-motion: reduce)') : { matches: false };
var MS = 340, STEPS = 24, at = 0, side = 0, run = null;
function settle(x) { return (1 - (1 + 7.5 * x) * Math.exp(-7.5 * x)) / (1 - 8.5 * Math.exp(-7.5)); }
function glide(e, ms, f) {
var list = [];
for (var i = 0; i <= STEPS; i++) list.push(f(settle(i / STEPS)));
return e.animate(list, { duration: ms, easing: 'linear', fill: 'both' });
}
function card_(x) { return 'translateX(' + (100 * x).toFixed(3) + '%)'; }
function said_(x) { return 'translateX(' + (-50 * x).toFixed(3) + '%)'; }
function put(x) {
if (run) { run.all.forEach(function (a) { a.cancel(); }); run = null; }
at = x; card.style.transform = x ? card_(x) : ''; said.style.transform = x ? said_(x) : '';
}
function now() {
if (!run) return at;
var t = run.all[0].currentTime;
return run.way(settle(Math.max(0, Math.min(1, (t == null ? run.ms : t) / run.ms))));
}
function move(ms, way, then) {
if (still.matches || !card.animate) { put(way(1)); if (then) then(); return; }
put(now());
var r = run = { ms: ms, way: way, all: [glide(card, ms, function (e) { return { transform: card_(way(e)) }; }), glide(said, ms, function (e) { return { transform: said_(way(e)) }; })] };
r.all[1].onfinish = function () { if (run !== r) return; put(way(1)); if (then) then(); };
}
function to(k) {
side = k;
sides.forEach(function (b, i) { b.setAttribute('aria-pressed', String(i === k)); });
if (run && run.to === k) return;
var from = now();
if (Math.abs(from - k) < .001) return put(k);
move(MS * (.35 + .65 * Math.abs(k - from)), function (e) { return from + (k - from) * e; });
if (run) run.to = k;
}
function nudge() {
if (run || still.matches) return;
var k = side;
move(MS, function (e) { var d = .13 * Math.sin(Math.PI * e) * (1 - .35 * e); return k ? 1 - d : d; });
}
var f = null, pushed = false;
function sidesOf() { return global.SkriblSides; }
function ask(k) {
to(k);
return Promise.resolve(global.skriblSide ? global.skriblSide(k ? 'bloob' : 'skribl') : false).then(function (went) {
var S = sidesOf();
if (went === false && side === k && !(S && S.moving())) to(S && S.side() === 'bloob' ? 1 : 0);
return went;
});
}
el.addEventListener('pointerdown', function (e) {
if (e.button || !e.isPrimary) return;
pushed = false;
f = { id: e.pointerId, x0: e.clientX, x: e.clientX, t: e.timeStamp, v: 0, k: side ? 0 : 1, half: card.getBoundingClientRect().width || 1, far: 0, on: null };
if (!sidesOf() && global.skriblLoadSides) global.skriblLoadSides().catch(function () {   });
});
el.addEventListener('pointermove', function (e) {
if (!f || e.pointerId !== f.id) return;
var way = f.k ? 1 : -1, d = (e.clientX - f.x0) * way;
if (!pushed) {
if (Math.abs(e.clientX - f.x0) < 4 || run) return;
pushed = true;
f.x0 += (d < 0 ? -4 : 4) * way; d = (e.clientX - f.x0) * way;
try { el.setPointerCapture(e.pointerId); } catch (x) {   }
}
if (e.timeStamp > f.t) f.v = .6 * (e.clientX - f.x) * way / (e.timeStamp - f.t) + .4 * f.v;
f.x = e.clientX; f.t = e.timeStamp;
f.far = Math.max(0, Math.min(1, d / f.half));
put(f.k ? f.far : 1 - f.far);
goes(f);
});
function goes(p) {
if (p.on) return p.on.at(p.far);
if (p.on === false) return;
var S = sidesOf();
if (S) { p.on = S.push(p.k ? 'bloob' : 'skribl') || false; if (p.on) p.on.at(p.far); }
else if (!p.asked && global.skriblLoadSides) { p.asked = true; global.skriblLoadSides().then(function () { if (f === p) goes(p); }, function () {   }); }
}
function up(e, off) {
if (!f || e.pointerId !== f.id) return;
var p = f; f = null;
if (!pushed) return;
setTimeout(function () { pushed = false; }, 0);
var goesOn = !off && p.on !== false && (p.far > .5 || p.v > .25);
if (!goesOn) { to(side); if (p.on) p.on.back(); return; }
if (p.on) { to(p.k); p.on.go(); } else ask(p.k);
}
el.addEventListener('pointerup', function (e) { up(e, false); });
el.addEventListener('pointercancel', function (e) { up(e, true); });
el.addEventListener('mousedown', function (e) { e.preventDefault(); });
el.addEventListener('click', function (e) {
var b = e.target.closest && e.target.closest('.sp-side'), k = sides.indexOf(b);
if (k < 0 || pushed) return;
var S = sidesOf();
if (k === side && !(S && S.moving())) return nudge();
ask(k);
});
var frame = doc.querySelector('.canvas-wrap, .flip-wrap'), host = frame && frame.parentNode, calm = 0;
function whole() { return !!(frame && global.SkriblChromeFit) && !global.scrollY && global.getComputedStyle(host).transform === 'none' && global.SkriblChromeFit.whole(frame); }
function rests() {
clearTimeout(calm);
calm = setTimeout(function () {
if ([host, frame].some(function (e) { return e.getAnimations && e.getAnimations().length; })) rests(); else whole();
}, 160);
}
if (frame && global.SkriblChromeFit && typeof global.ResizeObserver !== 'undefined') {
var ro = new global.ResizeObserver(rests);
ro.observe(frame); ro.observe(host); ro.observe(doc.querySelector('.header'));
global.addEventListener('resize', rests);
doc.addEventListener('transitionend', function (e) { if (/^(transform|left)$/.test(e.propertyName) && e.target.contains(frame)) rests(); });
}
global.SkriblSidePill = { to: to, glide: glide, MS: MS, now: now, el: el, whole: whole };
})(window);

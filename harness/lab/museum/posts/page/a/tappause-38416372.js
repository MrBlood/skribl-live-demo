
(function (global) {
'use strict';
var TAP_MS = 500;
var TAP_SLOP = 10;
var MS_PER_PX = 10;
var FAST = [[2000, 16], [1000, 8], [0, 4]];
var PLAY = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M8 5v14l11-7z"/></svg>';
function attach(o) {
if (!o || !o.surface || !o.host) return null;
var glyph = document.createElement('div');
glyph.className = 'tap-paused';
glyph.setAttribute('aria-hidden', 'true');
glyph.innerHTML = '<span class="tap-paused-disc">' + PLAY + '</span>';
o.host.appendChild(glyph);
var down = null;
o.surface.addEventListener('pointerdown', function (e) {
if (down || !o.playing() || !e.isPrimary || (e.button != null && e.button > 0)) { down = null; return; }
down = { id: e.pointerId, x: e.clientX, y: e.clientY, t: e.timeStamp };
});
o.surface.addEventListener('pointermove', function (e) {
if (down && e.pointerId === down.id &&
(Math.abs(e.clientX - down.x) > TAP_SLOP || Math.abs(e.clientY - down.y) > TAP_SLOP)) down = null;
});
o.surface.addEventListener('pointerup', function (e) {
var d = down;
down = null;
if (!d || e.pointerId !== d.id || !o.playing()) return;
if (e.timeStamp - d.t > TAP_MS) return;
if (Math.abs(e.clientX - d.x) > TAP_SLOP || Math.abs(e.clientY - d.y) > TAP_SLOP) return;
if (o.paused()) o.resume(); else o.pause();
});
o.surface.addEventListener('pointercancel', function () { down = null; });
return { glyph: glyph };
}
function scratch(surface, o) {
var down = null, on = null, quiet = 0;
function len() { return Math.max(1, o.total() || 0); }
function hold() {
var d = down;
down = null;
if (!d) return;
on = { id: d.id, at: performance.now(), f: o.frac(), e: d.e };
on.last = on.at;
o.start();
(function run(now) {
if (!on || on.x != null) return;
var held = now - on.at, r = 4;
FAST.some(function (p) { return held >= p[0] && (r = p[1]); });
on.f = Math.min(1, on.f + Math.min(100, Math.max(0, now - on.last)) * r / len());
on.last = now;
o.seek(on.f, r, on.e);
if (on.f < 1) on.raf = requestAnimationFrame(run);
})(on.at);
}
surface.addEventListener('pointerdown', function (e) {
if (down) { clearTimeout(down.t); down = null; return; }
if (on || e.button > 0 || !o.on() || (e.target.closest && e.target.closest('button, a, input, select'))) return;
down = { id: e.pointerId, x: e.clientX, y: e.clientY, e: e, t: setTimeout(hold, TAP_MS) };
});
function slide(e) {
on.f = Math.max(0, Math.min(1, on.f + (e.clientX - on.x) * MS_PER_PX / len()));
on.x = e.clientX;
o.seek(on.f, 0, e);
}
surface.addEventListener('pointermove', function (e) {
if (on && on.x != null && e.pointerId === on.id) return slide(e);
if (!down || e.pointerId !== down.id) return;
var dx = Math.abs(e.clientX - down.x), dy = Math.abs(e.clientY - down.y);
if (dx <= TAP_SLOP && dy <= TAP_SLOP) return;
clearTimeout(down.t);
var d = down;
down = null;
if (dx <= TAP_SLOP || dx < dy) return;
try { surface.setPointerCapture(e.pointerId); } catch (_) {}
on = { id: d.id, x: d.x, f: o.frac() };
o.start();
slide(e);
});
function lift(e) {
if (down && e.pointerId === down.id) { clearTimeout(down.t); down = null; }
if (!on || e.pointerId !== on.id) return;
cancelAnimationFrame(on.raf);
on = null;
quiet = Date.now() + 400;
o.end();
}
surface.addEventListener('pointerup', lift);
surface.addEventListener('pointercancel', lift);
surface.addEventListener('click', function (e) {
if (Date.now() < quiet) { e.stopImmediatePropagation(); e.preventDefault(); }
}, true);
surface.addEventListener('contextmenu', function (e) { if (on || down) e.preventDefault(); });
}
global.SkriblTapPause = { attach: attach, scratch: scratch, TAP_MS: TAP_MS, TAP_SLOP: TAP_SLOP, MS_PER_PX: MS_PER_PX };
})(window);

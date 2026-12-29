
(function (global) {
'use strict';
function watch(opts) {
if (typeof global.ResizeObserver !== 'function' || !opts || !opts.target) return null;
var target = opts.target, fit = opts.fit;
var queued = false, lastBox = null;
var ro = new global.ResizeObserver(function () {
if (queued) return;
queued = true;
global.requestAnimationFrame(function () {
queued = false;
fit();
var r = target.getBoundingClientRect();
var box = r.left + ',' + r.top + ',' + r.width + ',' + r.height;
if (lastBox !== null && box !== lastBox) global.dispatchEvent(new Event('resize'));
lastBox = box;
});
});
(opts.chrome || []).forEach(function (el) { if (el) ro.observe(el, { box: 'border-box' }); });
return ro;
}
function columnWidth(row) {
var col = row && row.parentElement;
if (!col) return 0;
var cs = global.getComputedStyle(col);
return col.clientWidth - (parseFloat(cs.paddingLeft) || 0) - (parseFloat(cs.paddingRight) || 0);
}
function reach(row) {
var col = row && row.parentElement, body = global.document.body;
if (!col || !body) return 0;
var r = Math.max(0, (body.clientWidth - columnWidth(row)) / 2);
return r < 0.5 ? 0 : r;
}
function roomOf(row) {
var r = row.getBoundingClientRect(), cs = global.getComputedStyle(row);
var px = (parseFloat(cs.paddingLeft) || 0) + (parseFloat(cs.paddingRight) || 0), col = columnWidth(row);
return { col: Math.min(r.width, col) - px, row: col + 2 * reach(row) - px,
h: r.height - (parseFloat(cs.paddingTop) || 0) - (parseFloat(cs.paddingBottom) || 0) };
}
var HEAD = 34;
function asItWas(h) {
var el = global.document.querySelector('.has-sides');
return el ? h - Math.max(0, HEAD - (parseFloat(global.getComputedStyle(el).paddingTop) || 0)) : h;
}
function startShape(col, row, h) {
var t = global.SkriblCanvasSizes, mm = global.matchMedia;
h = asItWas(h);
if (!t || !t.bestFor || !(col > 50 && h > 50)) return null;
var sq = t.byId && t.byId('square');
if (sq && row >= sq.w && h >= sq.h && mm && mm('(pointer: coarse) and (orientation: portrait)').matches) return sq;
return t.bestFor(col, h);
}
function padShape(row, fresh) {
var t = global.SkriblCanvasSizes, asked = global.SKRIBL_SHAPE && t && t.byId ? t.byId(global.SKRIBL_SHAPE) : null;
if (asked) return asked;
var room = roomOf(row);
return (!fresh && noted('pad')) || startShape(room.col, room.row, room.h);
}
function span(row) {
var body = global.document.body;
if (!row || !row.parentElement || !body) return 0;
var r = reach(row);
var m = r ? -r + 'px' : '';
if (row.style.marginLeft !== m) { row.style.marginLeft = m; row.style.marginRight = m; }
body.classList.toggle('canvas-wide', r > 0);
return r;
}
var SIDE = { drawer: 392, tabs: 64, air: 10, gap: 16, least: 0.72 }, asked = null;
function tabs(paper, row, off) {
var root = global.document.documentElement, W = root.getBoundingClientRect().right, on = false;
if (global.document.getElementById('sideTabs') && paper && row && paper.offsetWidth) {
var r = row.getBoundingClientRect(), left = r.left + (off || 0), w = paper.offsetWidth, x = 0;
for (var e = paper; e && e !== row && row.contains(e); e = e.offsetParent) x += e.offsetLeft;
var air = Math.max(1, SIDE.air - (global.innerWidth - W)), dots = global.devicePixelRatio || 1, over = (W - air) * dots;
air += (over - Math.floor(over + 0.01)) / dots;
var edge = W - air - SIDE.tabs, right = left + x + w;
on = global.innerWidth >= 900 && global.innerHeight >= 520 && right + SIDE.gap <= edge && edge - SIDE.drawer - 2 * SIDE.gap >= SIDE.least * w;
var win = global.innerWidth + 'x' + global.innerHeight;
if (asked && asked.win === win && Math.abs(asked.w - w) <= 2 && Math.abs(asked.right - right) <= 2) on = asked.on;
asked = { win: win, w: w, right: right, on: on };
if (on) {
var top = r.top + (global.pageYOffset || 0) + (parseFloat(global.getComputedStyle(row).paddingTop) || 0);
for (var s = row.previousElementSibling; s && !s.matches('.header'); s = s.previousElementSibling) if (/^(static|relative)$/.test(global.getComputedStyle(s).position)) top -= s.getBoundingClientRect().height;
root.style.setProperty('--tabs-r', +air.toFixed(4) + 'px');
root.style.setProperty('--tabs-top', Math.round(top) + 'px');
}
}
root.classList.toggle('side-tabs-on', on);
return on;
}
function whole(frame) {
var d = global.devicePixelRatio || 1, u = d % 1 ? d : 1, moved = false;
['left', 'top'].forEach(function (s) {
var had = parseFloat(frame.style[s]) || 0, own = frame.getBoundingClientRect()[s] - had;
var to = Math.round((Math.ceil(own * u - 0.5) / u - own) * 64) / 64;
if (Math.abs(to) < .02) to = 0;
if (Math.abs(to - had) >= .01) { frame.style[s] = to ? to + 'px' : ''; moved = true; }
});
return moved;
}
var NOTE = 'skribl.shape.v1.';
function note(kind, shape) {
try {
if (shape) global.localStorage.setItem(NOTE + kind, JSON.stringify(shape));
else global.localStorage.removeItem(NOTE + kind);
} catch (e) {}
}
function coming() {
var f = null, m;
try { f = global.frameElement; } catch (e) {   }
m = f && /^(\d+)x(\d+)x(\d+)$/.exec(f.getAttribute('data-skribl-coming') || '');
return m && +m[1] && +m[2] && +m[1] <= 4096 && +m[2] <= 4096 ? { w: +m[1], h: +m[2], pages: +m[3], ink: true } : null;
}
function hold() {
var c = coming();
if (c) { global.document.documentElement.classList.add('skribl-coming'); setTimeout(arrived, 5000); }
return c;
}
function arrived() { global.document.documentElement.classList.remove('skribl-coming'); }
function noted(kind) {
if (global.SKRIBL_COMPOSE) return coming();
if (global.SKRIBL_LETTERS) return null;
var n = null;
try { n = JSON.parse(global.localStorage.getItem(NOTE + kind) || 'null'); } catch (e) { return null; }
var px = function (v) { return v === Math.round(v) && v > 0 && v <= 4096; };
return n && px(n.w) && px(n.h) ? n : null;
}
global.SkriblChromeFit = { watch: watch, span: span, SIDE: SIDE, tabs: tabs, whole: whole, columnWidth: columnWidth, reach: reach, roomOf: roomOf, startShape: startShape,
padShape: padShape, note: note, noted: noted, coming: coming, hold: hold, arrived: arrived };
})(window);

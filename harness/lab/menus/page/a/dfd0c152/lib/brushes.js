
(function () {
'use strict';
var KEY = 'skribl_brush';
var PRESETS = {
pen:      { width: 1.0,  alpha: 1.0,  taper: 0 },
marker:   { width: 1.55, alpha: 0.72, taper: 0 },
pencil:   { width: 0.62, alpha: 0.9,  taper: 0.55 },
airbrush: { width: 2.6,  alpha: 0.22, taper: 0.15 },
ink:      { width: 1.0,  alpha: 1.0,  taper: 0 },
watercolor: { width: 3.0, alpha: 1.0, taper: 0 }
};
var NAMES = ['pen', 'marker', 'pencil', 'airbrush', 'ink', 'watercolor'];
var PENS = { ink: 1, pencil: 1, watercolor: 'water' };
var current = 'pen';
try {
var saved = localStorage.getItem(KEY);
if (NAMES.indexOf(saved) !== -1) current = saved;
} catch (e) {}
var INK_KEY = 'skribl_ink';
var INK_DEFAULTS = { swell: 55, rate: 60, pool: 36, deepen: 45 };
var INK_RANGE = { swell: [0, 100], rate: [0, 100], pool: [10, 50], deepen: [0, 100] };
var ink = {};
(function () {
var got = null;
try { got = JSON.parse(localStorage.getItem(INK_KEY) || 'null'); } catch (e) {}
for (var k in INK_DEFAULTS) {
var v = got && typeof got[k] === 'number' ? got[k] : INK_DEFAULTS[k];
ink[k] = Math.max(INK_RANGE[k][0], Math.min(INK_RANGE[k][1], Math.round(v)));
}
})();
function inkSettings() { return { swell: ink.swell, rate: ink.rate, pool: ink.pool, deepen: ink.deepen }; }
function setInk(k, v) {
if (!(k in INK_DEFAULTS) || typeof v !== 'number' || isNaN(v)) return inkSettings();
ink[k] = Math.max(INK_RANGE[k][0], Math.min(INK_RANGE[k][1], Math.round(v)));
try { localStorage.setItem(INK_KEY, JSON.stringify(ink)); } catch (e) {}
return inkSettings();
}
function tau(rate) { return 6 * Math.pow(0.4 / 6, rate / 100); }
var WC_KEY = 'skribl_watercolor';
var WC_DEFAULTS = { w: 5, b: 55, g: 65, e: 45 };
var WC_RANGE = { w: [1, 12], b: [0, 100], g: [10, 100], e: [0, 100] };
var wc = { pal: 'nine', paint: 'cerulean', mix: '', share: 30, last: 'cerulean' };
(function () {
var got = null;
try { got = JSON.parse(localStorage.getItem(WC_KEY) || 'null'); } catch (e) {}
for (var k in WC_DEFAULTS) {
var v = got && typeof got[k] === 'number' ? got[k] : WC_DEFAULTS[k];
wc[k] = Math.max(WC_RANGE[k][0], Math.min(WC_RANGE[k][1], Math.round(v)));
}
if (got && typeof got.pal === 'string') wc.pal = got.pal;
if (got && typeof got.paint === 'string') wc.paint = got.paint;
if (got && typeof got.mix === 'string') wc.mix = got.mix;
if (got && typeof got.share === 'number') wc.share = Math.max(10, Math.min(90, Math.round(got.share)));
if (wc.paint && wc.paint !== 'water') wc.last = wc.paint;
else if (got && typeof got.last === 'string' && got.last !== 'water') wc.last = got.last;
})();
fresh();
function fresh() {
if (wc.paint !== 'water') return false;
wc.paint = wc.last; wc.mix = '';
saveWater();
return true;
}
function saveWater() { try { localStorage.setItem(WC_KEY, JSON.stringify(wc)); } catch (e) {} }
function water() {
var p = [];
if (wc.paint && wc.paint !== 'water') {
if (wc.mix && wc.mix !== wc.paint) p = [[wc.paint, (100 - wc.share) / 100], [wc.mix, wc.share / 100]];
else p = [[wc.paint, 1]];
}
return { p: p, w: wc.w, b: wc.b, g: wc.g, e: wc.e };
}
function waterState() { return { pal: wc.pal, paint: wc.paint, mix: wc.mix, share: wc.share, w: wc.w, b: wc.b, g: wc.g, e: wc.e, last: wc.last }; }
function setWater(k, v) {
if (k in WC_DEFAULTS) {
if (typeof v !== 'number' || isNaN(v)) return waterState();
wc[k] = Math.max(WC_RANGE[k][0], Math.min(WC_RANGE[k][1], Math.round(v)));
} else if (k === 'share') {
if (typeof v !== 'number' || isNaN(v)) return waterState();
wc.share = Math.max(10, Math.min(90, Math.round(v)));
} else if (k === 'pal' || k === 'paint' || k === 'mix') {
wc[k] = String(v || '');
if (k === 'paint' && wc.paint && wc.paint !== 'water') wc.last = wc.paint;
} else if (k === 'last') {
if (v && v !== 'water') wc.last = String(v);
} else return waterState();
saveWater();
return waterState();
}
var MOVES = [1.8, 2.2, 2.6, 3, 3.3, 3.7, 4.1, 4.5, 4.8];
function waterSay(w) { return w <= 3 ? 'a dry brush' : 'moves for about ' + MOVES[Math.max(0, Math.min(8, Math.round(w) - 4))] + ' s'; }
function halfSpread(rate) { return tau(rate) * Math.LN2; }
var inkW = 0;
var inkBase = 0;
function name() { return current; }
function penNote() { var n = PENS[current]; return n ? (typeof n === 'string' ? n : current) : ''; }
function preset() { return PRESETS[current] || PRESETS.pen; }
function setBrush(n) {
if (NAMES.indexOf(n) === -1) return current;
current = n;
try { localStorage.setItem(KEY, current); } catch (e) {}
return current;
}
function shape(base, speedPx) {
if (current === 'ink') {
inkBase = base;
var sw = ink.swell / 100;
var fast = speedPx > 0 ? Math.min(1, speedPx / (Math.max(0.5, base) * 1.6)) : 0;
var target = base * Math.max(0.3, 1 + sw * 0.6 - sw * 1.25 * fast);
inkW = (speedPx == null || !(inkW > 0)) ? target : inkW + (target - inkW) * 0.35;
return Math.max(0.5, inkW);
}
var p = preset();
var w = base * p.width;
if (p.taper > 0 && speedPx > 0) {
var fast = Math.min(1, speedPx / 28);
w *= (1 - p.taper * fast);
}
return Math.max(0.5, w);
}
function inkFollow(w) { if (w > 0) inkW = w; }
function inkRest(lastW) { return Math.max(lastW || 0, inkBase || 0); }
function alphaFor(strokeOpacity) {
var a = (typeof strokeOpacity === 'number' ? strokeOpacity : 1) * preset().alpha;
return Math.max(0.02, Math.min(1, a));
}
function colorFor(hex, strokeOpacity) {
var a = alphaFor(strokeOpacity);
if (a >= 1) return hex;
var h = (hex || '#ffffff').replace('#', '');
var r = parseInt(h.slice(0, 2), 16),
g = parseInt(h.slice(2, 4), 16),
b = parseInt(h.slice(4, 6), 16);
return 'rgba(' + r + ', ' + g + ', ' + b + ', ' + a + ')';
}
var paperOut = false;
function paperRow() {
var w = document.getElementById('wcSets');
if (!w) return;
var only = current !== 'watercolor' && paperOut;
w.hidden = current !== 'watercolor' && !only;
w.classList.toggle('dp-paper-only', only);
}
function showPaper(on) { paperOut = !!on; paperRow(); }
function create(opts) {
opts = opts || {};
var seg = opts.seg || null;
var onChange = typeof opts.onChange === 'function' ? opts.onChange : function () {};
if (!seg) return null;
var sets = document.getElementById('inkSets');
function say(k) {
var v = ink[k];
return k === 'rate' ? halfSpread(v).toFixed(1) + ' s'
: k === 'pool' ? (v / 10).toFixed(1) + '×' : v + '%';
}
function fill(input) {
var lo = +input.min, hi = +input.max;
input.style.setProperty('--slider-fill', (hi > lo ? (+input.value - lo) / (hi - lo) * 100 : 0) + '%');
}
if (sets) {
Object.keys(INK_DEFAULTS).forEach(function (k) {
var id = 'ink' + k.charAt(0).toUpperCase() + k.slice(1);
var input = document.getElementById(id), out = document.getElementById(id + 'Val');
if (!input) return;
input.value = String(ink[k]);
fill(input);
if (out) out.textContent = say(k);
input.addEventListener('input', function () {
setInk(k, parseFloat(input.value));
fill(input);
if (out) out.textContent = say(k);
});
});
}
var wsets = document.getElementById('wcSets');
if (wsets) {
Object.keys(WC_DEFAULTS).forEach(function (k) {
var id = 'wc' + k.toUpperCase();
var input = document.getElementById(id), out = document.getElementById(id + 'Val');
if (!input) return;
var says = function () { return k === 'w' ? waterSay(wc.w) : wc[k] + '%'; };
input.value = String(wc[k]);
fill(input);
if (out) out.textContent = says();
input.addEventListener('input', function () {
setWater(k, parseFloat(input.value));
fill(input);
if (out) out.textContent = says();
});
});
}
if (!seg.querySelector('[data-brush="' + current + '"]')) current = 'pen';
function render() {
var btns = seg.querySelectorAll('[data-brush]');
for (var i = 0; i < btns.length; i++) {
var on = btns[i].getAttribute('data-brush') === current;
btns[i].classList.toggle('active', on);
btns[i].classList.toggle('on', on);
btns[i].setAttribute('aria-pressed', String(on));
}
if (sets) sets.hidden = current !== 'ink';
paperRow();
document.body.classList.toggle('brush-water', current === 'watercolor');
try { document.dispatchEvent(new CustomEvent('skribl:brush', { detail: current })); } catch (e) {}
}
seg.addEventListener('click', function (e) {
var b = e.target.closest ? e.target.closest('[data-brush]') : null;
if (!b || !seg.contains(b)) return;
setBrush(b.getAttribute('data-brush'));
render();
onChange(current);
});
render();
return { render: render, name: name };
}
var api = {
NAMES: NAMES.slice(), PRESETS: PRESETS,
name: name, setBrush: setBrush, preset: preset, PENS: PENS, penNote: penNote,
shape: shape, alphaFor: alphaFor, colorFor: colorFor, create: create,
ink: inkSettings, setInk: setInk, inkFollow: inkFollow, inkRest: inkRest, tau: tau, halfSpread: halfSpread,
INK_DEFAULTS: INK_DEFAULTS,
water: water, waterState: waterState, setWater: setWater, fresh: fresh, waterSay: waterSay, WC_DEFAULTS: WC_DEFAULTS,
showPaper: showPaper
};
if (typeof window !== 'undefined') window.SkriblBrush = api;
if (typeof module !== 'undefined' && module.exports) module.exports = api;
})();

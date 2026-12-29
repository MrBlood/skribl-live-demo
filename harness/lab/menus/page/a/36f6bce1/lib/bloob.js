
(function () {
'use strict';
var T = window.SkriblText;
if (!T || !T.layoutLine) return;
var CAP = 0.7;
var UP = 1.48, DOWN = 0.77;
var LINE = UP + DOWN;
var EDGE = 0.08;
var LEAST = 16.5;
var MOST = 5000;
var TILE = 340;
var FACE = ', system-ui, -apple-system, "Segoe UI", Roboto, "Noto Sans", sans-serif';
var Q = T.QUOTES;
function widths(family, wide, boxes) {
var U = 1000, codes = Object.keys(wide).map(function (c) { return c.charCodeAt(0); }).sort(function (a, b) { return a - b; });
var n = codes.length + 1, adv = [500].concat(codes.map(function (c) { return Math.round(wide[String.fromCharCode(c)] * CAP * U); }));
function table(fill) {
var b = [], t = { b: b, s: function () { for (var i = 0; i < arguments.length; i++) b.push(arguments[i] >> 8 & 255, arguments[i] & 255); return t; },
l: function () { for (var i = 0; i < arguments.length; i++) t.s(arguments[i] >>> 16, arguments[i] & 65535); return t; },
w: function (s) { for (var i = 0; i < s.length; i++) b.push(s.charCodeAt(i) & 255); return t; } };
fill(t); return b;
}
var up = Math.round(UP * CAP * U), down = Math.round(DOWN * CAP * U), most = Math.max.apply(null, adv), loca = [0], glyf = [], side = [];
adv.forEach(function (a, i) {
side[i] = 0;
if (!i || (boxes && codes[i - 1] !== 32 && codes[i - 1] !== 160)) {
var x0 = i ? Math.round(a / 4) : 0, x1 = i ? Math.round(a * 3 / 4) : 1, y1 = i ? CAP * U : 1; side[i] = x0;
glyf = glyf.concat(table(function (t) { t.s(1, x0, 0, x1, y1, 3, 0); t.b.push(1, 1, 1, 1); t.s(x0, 0, x1 - x0, 0, 0, y1, 0, -y1); while (t.b.length % 4) t.b.push(0); }));
}
loca.push(glyf.length / 2);
});
var seg = codes.length + 1, near = Math.pow(2, Math.floor(Math.log2(seg))), names = [family, 'Regular', family + ' 1', family, 'Version 1', family.replace(/[^\w-]/g, '')];
var made = {
'OS/2': table(function (t) { t.s(4, 500, 400, 5, 0, 650, 600, 0, 75, 650, 600, 0, 350, 50, 300, 0, 0, 0, 0, 0, 0).l(1, 0, 0, 0).w('NONE').s(0xC0, codes[0], codes[codes.length - 1], up, -down, 0, up, down).l(1, 0).s(500, CAP * U, 0, 32, 0); }),
'cmap': table(function (t) {
t.s(0, 1, 3, 1).l(12).s(4, 16 + 8 * seg, 0, 2 * seg, 2 * near, Math.log2(near), 2 * (seg - near));
codes.forEach(function (c) { t.s(c); }); t.s(65535, 0); codes.forEach(function (c) { t.s(c); }); t.s(65535);
codes.forEach(function (c, i) { t.s(i + 1 - c); }); t.s(1); for (var i = 0; i < seg; i++) t.s(0);
}),
'glyf': glyf,
'head': table(function (t) { t.l(0x10000, 0x10000, 0, 0x5F0F3CF5).s(3, U).l(0, 0, 0, 0).s(0, 0, most, up, 0, 6, 2, 0, 0); }),
'hhea': table(function (t) { t.l(0x10000).s(up, -down, 0, most, 0, 0, most, 1, 0, 0, 0, 0, 0, 0, 0, n); }),
'hmtx': table(function (t) { adv.forEach(function (a, i) { t.s(a, side[i]); }); }),
'loca': table(function (t) { loca.forEach(function (v) { t.s(v); }); }),
'maxp': table(function (t) { t.l(0x10000).s(n, 4, 1, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0); }),
'name': table(function (t) { var at = 0; t.s(0, names.length, 6 + 12 * names.length); names.forEach(function (s, i) { t.s(3, 1, 0x409, i + 1, 2 * s.length, at); at += 2 * s.length; }); names.forEach(function (s) { for (var i = 0; i < s.length; i++) t.s(s.charCodeAt(i)); }); }),
'post': table(function (t) { t.l(0x30000, 0).s(-100, 50).l(0, 0, 0, 0, 0); })
};
var tags = Object.keys(made).sort(), m = tags.length, at = 12 + 16 * m, body = [], whole = 0;
function sum(b) { var s = 0; for (var i = 0; i < b.length; i += 4) s = (s + ((b[i] << 24 | (b[i + 1] || 0) << 16 | (b[i + 2] || 0) << 8 | (b[i + 3] || 0)) >>> 0)) >>> 0; return s; }
var head = table(function (t) {
t.l(0x10000).s(m, 128, 3, 16 * m - 128);
tags.forEach(function (g) { var b = made[g]; t.w(g).l(sum(b), at + body.length, b.length); if (g === 'head') whole = at + body.length; body = body.concat(b); while (body.length % 4) body.push(0); });
});
var file = new Uint8Array(head.concat(body)), fix = (0xB1B0AFBA - sum(file)) >>> 0;
new DataView(file.buffer).setUint32(whole + 8, fix);
return file.buffer;
}
var made = 0;
function moved(glyphs, dx) {
return glyphs.map(function (g) {
return { ch: g.ch, timed: g.timed, lines: g.lines.map(function (l) { var m = l.map(function (p) { return [p[0] + dx, p[1], p[2], p[3]]; }); if (l.as) m.as = l.as; return m; }) };
});
}
var NONE = { kind: 'font', name: 'none', adv: 0.6, g: {} };
function faceOf(style, faces, load) {
return Promise.all([style ? load(style) : NONE, T.load('print')]).then(function (both) {
var f = both[0], print = style ? both[1] : null;
if (!f) return null;
var key = style === 'yours' ? style + localStorage.getItem('skribl.letters.v1').length : style;
if (faces[key]) return faces[key];
var chars = {}, letters = {}, wide = {};
[f.g, print ? print.g : {}].forEach(function (g) { Object.keys(g).forEach(function (c) { if (c.length === 1) chars[c] = 1; }); });
('áéóúýàèòùäëöüÿãñõçÁÉÓÚÝÀÈÒÙÄËÖÜÃÑÕÇ \u00a0' + Object.keys(Q).join('')).split('').forEach(function (c) { chars[c] = 1; });
Object.keys(chars).forEach(function (c) {
var s = Q[c] != null ? Q[c] : c === '\u00a0' ? ' ' : c, one = T.layoutLine(s, f, print), w1 = one.width, l;
if (one.skipped || !(w1 > 0)) return;
if (s === ' ') l = { wide: w1 };
else {
var two = T.layoutLine(s + s, f, print), w2 = two.width - w1, w = Math.round((w1 + w2) / 2 * CAP * 1000) / CAP / 1000;
l = { wide: w, tries: [moved(one.glyphs, (w - w1) / 2), moved(two.glyphs.slice(one.glyphs.length), (w - w2) / 2 - w1)] };
}
letters[c] = l; wide[c] = l.wide;
});
var me = { key: key, style: style, font: f, print: print, letters: letters, wide: wide, family: 'bl-' + (style || 'none') + '-' + (++made) };
var ff;
try { ff = new FontFace(me.family, widths(me.family, wide, window.SKRIBL_BLOOB_BOXES)); } catch (e) { return (faces[key] = me); }
return ff.load().then(function () { document.fonts.add(ff); return (faces[key] = me); }, function () { me.bare = true; return (faces[key] = me); });
});
}
function mount(paper, hooks) {
var doc = document, face = null, faces = {}, load = hooks.load || T.load;
var look = {};
function plain() { return { style: 'skribl', size: 0.05, weight: 4, speed: 4, ink: null, align: 'left', his: { line: null, edge: null }, rim: { line: null, edge: null } }; }
function wear(to) {
Object.keys(look).forEach(function (k) { delete look[k]; });
Object.assign(look, plain(), JSON.parse(JSON.stringify(to || {})));
['his', 'rim'].forEach(function (k) { if (!look[k] || typeof look[k] !== 'object') look[k] = plain()[k]; });
}
wear();
function el(tag, cls, into) { var e = doc.createElement(tag); e.className = cls; if (into) into.appendChild(e); return e; }
var view = el('div', 'bl-view', paper), page = el('div', 'bl-page', view), ink = el('div', 'bl-ink', page), caret = el('i', 'bl-caret', page), set = el('div', 'bl-set', page);
var mirror = el('div', 'bl-mirror', set), field = el('textarea', 'bl-field', set), quiet = el('p', 'bl-quiet', paper);
caret.setAttribute('aria-hidden', 'true'); mirror.setAttribute('aria-hidden', 'true'); quiet.setAttribute('aria-hidden', 'true');
quiet.textContent = hooks.quiet || 'Write what it means to you';
field.setAttribute('aria-label', hooks.label || 'Bloob, the words on the back of your drawing');
field.maxLength = MOST; field.rows = 1; field.spellcheck = true;
[['autocapitalize', 'sentences'], ['autocorrect', 'on'], ['autocomplete', 'off'], ['writingsuggestions', 'false'], ['enterkeyhint', 'enter'], ['data-gramm', 'false']].forEach(function (a) { field.setAttribute(a[0], a[1]); });
var W = 0, H = 0, k = 1, f = 1, cap = 0, inner = null;
var rows = [], cache = {}, tiles = {}, tall = 0, padTop = 0, now = null;
var still = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : { matches: false };
function inkNow() {
if (look.ink) return look.ink;
if (look.style === 'blooby') return '#7c5cff';
var m = /^#?([0-9a-f]{2})([0-9a-f]{2})([0-9a-f]{2})$/i.exec(hooks.paper ? hooks.paper() || '' : '');
return m && 0.3 * parseInt(m[1], 16) + 0.59 * parseInt(m[2], 16) + 0.11 * parseInt(m[3], 16) < 110 ? '#f6f2ea' : '#1f1b2e';
}
function innerOf() {
if (inner != null) return inner;
var p = el('textarea', 'bl-field bl-probe', set), one = face.wide.M || 0.8, size = 40, w = (8 * one + face.wide[' ']) * CAP * size, h;
p.rows = 1; p.value = 'MMMM MMMM'; p.style.cssText = 'box-sizing:content-box;padding:0;height:0;font:400 ' + size + 'px/' + size + 'px "' + face.family + '"' + FACE;
for (inner = 0; inner < 16; inner++) { p.style.width = (w + inner + 0.1) + 'px'; h = p.scrollHeight; if (h < size * 1.5) break; }
p.remove();
if (inner > 15) inner = 0;
return inner;
}
var range = doc.createRange();
function box(node, i, j) {
range.setStart(node, i); range.setEnd(node, j);
var q = range.getClientRects(), n = q.length;
while (n > 1 && !q[n - 1].width) n--;
return n ? q[n - 1] : range.getBoundingClientRect();
}
function measure(e, s, half) {
var node = e.firstChild, n = s.length, out = [], a = 0, lo, hi, m, t;
if (!n) return [{ a: 0, b: 0 }];
function top(i) { var c = s.charCodeAt(i); return box(node, c >= 0xDC00 && c < 0xE000 && i ? i - 1 : i, i + 1).top; }
while (a < n) {
t = top(a) + half; lo = a; hi = n - 1;
if (top(hi) < t) { out.push({ a: a, b: n }); break; }
while (hi - lo > 1) { m = (lo + hi) >> 1; if (top(m) < t) lo = m; else hi = m; }
out.push({ a: a, b: hi }); a = hi;
}
return out;
}
function walk(s, e, a) {
var x = 0, seen = {}, glyphs = [], at = [], type = [], i, c, l, n, own = !face.bare, unit = cap * k, from;
for (i = 0; own && i < s.length; i++) if (!face.letters[s[i]] && s[i] !== '\t') own = false;
if (!own && s.length) from = box(e.firstChild, a, a + 1).left;
for (i = 0; i < s.length; i++) {
c = s[i]; l = face.letters[c];
var q = own ? null : box(e.firstChild, a + i, a + i + 1);
if (q && (q.width || q.left)) x = (q.left - from) / unit;
at.push(x);
if (l) {
var wide = q && face.bare ? q.width / unit : l.wide;
if (l.tries) { n = seen[c] || 0; seen[c] = n + 1; glyphs = glyphs.concat(moved(l.tries[n % 2], x + (wide - l.wide) / 2)); } else glyphs.push({ space: true });
x += wide;
} else {
if (type.length && type[type.length - 1].b === i) { type[type.length - 1].s += c; type[type.length - 1].b = i + 1; } else type.push({ s: c, x: x, b: i + 1, after: glyphs.length });
x += q ? q.width / unit : 0.5;
}
}
at.push(x);
return { glyphs: glyphs, width: x, at: at, type: type, skipped: 0 };
}
var laidKey = '';
function lay() {
if (!face || !W) return;
var text = field.value, pars = text.split('\n'), short = Math.min(W, H), n = 0;
cap = Math.max(6, look.size * short); f = Math.max(1, LEAST * CAP / cap);
var edge = EDGE * W, step = LINE * cap, key = [face.key, cap, f, W, look.align].join('|');
var fresh = key !== laidKey, dress = [look.weight, inkNow(), look.speed, JSON.stringify([look.his, look.rim]), hooks.paper ? hooks.paper() : ''].join('|');
if (fresh) {
laidKey = key;
var css = '400 ' + (cap * f / CAP) + 'px/' + (step * f) + 'px "' + face.family + '"' + FACE, room = (W - 2 * edge) * f, p = innerOf();
[field, mirror].forEach(function (e) { e.style.font = css; e.style.textAlign = look.align; });
mirror.style.width = room + 'px';
field.style.width = W * f + 'px';
field.style.paddingLeft = field.style.paddingRight = (edge * f - p / 2) + 'px';
}
set.style.transform = 'scale(' + (k / f) + ')';
var was = rows, wasTop = padTop, wasTall = tall, half = step * k / 2, used = {}, left = null;
rows = [];
pars.forEach(function (s, i) {
var e = mirror.children[i];
if (!e) { e = el('div', '', mirror); e._s = null; }
if (e._s !== s) { e.textContent = s; e._s = s; e._rows = null; }
});
while (mirror.children.length > pars.length) mirror.lastChild.remove();
pars.forEach(function (s, i) {
var e = mirror.children[i];
if (fresh || !e._rows) e._rows = measure(e, s, half);
e._rows.forEach(function (r) {
var line = s.slice(r.a, r.b), id = [key, dress, line].join('|'), x = 0;
if (look.align !== 'left') {
if (left == null) left = mirror.getBoundingClientRect().left;
x = line ? (box(e.firstChild, r.a, r.a + 1).left - left) / k : (W - 2 * edge) / (look.align === 'center' ? 2 : 1);
}
var one = used[id] || cache[id];
if (!one) one = walk(line, e, r.a);
used[id] = one;
rows.push({ a: n + r.a, b: n + r.b, last: r.b === s.length, x: edge + x, one: one, id: id });
});
n += s.length + 1;
});
cache = used;
padTop = Math.max(edge, (H - rows.length * step) / 2);
tall = Math.max(H, 2 * padTop + rows.length * step);
rows.forEach(function (r, i) { r.y = padTop + (i * LINE + UP) * cap; });
var foot = tall > H ? tall * k : Math.min(tall * k, paper.clientHeight || Infinity);
field.style.paddingTop = padTop * f + 'px'; field.style.height = foot / k * f + 'px';
mirror.style.top = padTop * f + 'px'; mirror.style.left = edge * f + 'px';
page.style.height = foot + 'px';
quiet.style.opacity = text ? '0' : '';
return { from: was.length ? (wasTop - padTop) * k : 0, taller: tall !== wasTall };
}
function strokesOf(one) {
if (!one.strokes) {
var p = one.glyphs.length ? T.makePlan({ laid: [{ glyphs: one.glyphs, width: one.width, skipped: 0, x: 0, y: 0 }], font: face.font, print: face.print, size: look.size, speed: look.speed,
canvas: { width: W, height: H }, pen: { color: inkNow(), size: look.weight }, paper: hooks.paper && hooks.paper(), rim: hooks.rim && hooks.rim() }) : { strokes: [], ms: 0 };
one.strokes = p.strokes; one.ms = p.ms;
p.strokes.forEach(function (s) { s.even = s.every(function (q) { return q.size === s[0].size; }); });
}
return one.strokes;
}
function stroke(c, pts, from, to) {
c.strokeStyle = pts[0].color;
if (pts.even && !from && to === pts.length - 1) {
c.lineWidth = pts[0].size; c.beginPath(); c.moveTo(pts[0].x, pts[0].y);
for (var j = 1; j <= to; j++) c.lineTo(pts[j].x, pts[j].y);
if (pts.length === 2 && pts[0].x === pts[1].x && pts[0].y === pts[1].y) c.lineTo(pts[0].x + 0.01, pts[0].y);
return c.stroke();
}
for (var i = Math.max(1, from); i <= to; i++) { c.lineWidth = pts[i].size; c.beginPath(); c.moveTo(pts[i - 1].x, pts[i - 1].y); c.lineTo(pts[i].x + 0.01, pts[i].y); c.stroke(); }
}
function row(c, r) {
c.save(); c.translate(r.x, r.y);
strokesOf(r.one).forEach(function (s) { stroke(c, s, 0, s.length - 1); });
r.one.type.forEach(function (t) { c.font = '400 ' + cap / CAP + 'px ' + FACE.slice(2); c.fillStyle = inkNow(); c.fillText(t.s, t.x * cap, 0); });
c.restore();
}
function paint(all) {
if (!face) return;
var th = TILE / k, d = Math.min(3, window.devicePixelRatio || 1), top = view.scrollTop / k, seen = view.clientHeight / k || H, on = {}, i;
for (i = Math.max(0, Math.floor((top - seen / 2) / th)); i * th < Math.min(tall, top + seen * 1.5); i++) on[i] = 1;
Object.keys(tiles).forEach(function (j) { if (!on[j]) { tiles[j].remove(); delete tiles[j]; } });
Object.keys(on).forEach(function (j) {
var t = tiles[j], y = j * th, high = Math.max(1, Math.min(TILE, Math.floor(tall * k - j * TILE))), w = Math.round(W * k * d), h = Math.round(high * d);
if (!t) { t = tiles[j] = el('canvas', 'bl-tile', ink); t.style.top = j * TILE + 'px'; }
if (t.width !== w || t.height !== h) { t.width = w; t.height = h; t.style.width = W * k + 'px'; t.style.height = high + 'px'; t._had = null; }
var here = rows.filter(function (r) { return r.y + cap > y && r.y - 1.6 * cap < y + th; }), had = t._had, c = t.getContext('2d');
var a = 0, b = here.length, m = had ? had.length : 0;
function same(p, q) { return p && q && p.id === q.id && p.x === q.x && p.y === q.y; }
if (had && !all) { while (a < b && same(here[a], had[a])) a++; if (a === b && a === m) return; if (b === m) while (b > a && same(here[b - 1], had[b - 1])) b--; else b = Infinity; }
t._had = here.map(function (r) { return { id: r.id, x: r.x, y: r.y }; });
c.setTransform(1, 0, 0, 1, 0, 0); c.save();
c.setTransform(d * k, 0, 0, d * k, 0, -y * d * k);
c.lineCap = c.lineJoin = 'round';
var y0 = had && !all && a < Math.max(here.length, m) ? Math.min(here[a] ? here[a].y : Infinity, had[a] ? had[a].y : Infinity) - 1.45 * cap : y, y1 = had && !all && b !== Infinity ? here[b - 1].y + 0.75 * cap : y + th;
c.beginPath(); c.rect(0, y0, W, y1 - y0); c.clip(); c.clearRect(0, y0, W, y1 - y0);
here.forEach(function (r) { if (r.y + cap > y0 && r.y - 1.6 * cap < y1) row(c, r); });
c.restore();
});
}
function place(i) {
var j = rows.length - 1;
while (j > 0 && rows[j].a > i) j--;
var r = rows[j];
if (!r) return null;
return { x: Math.min(W - 2, r.x + r.one.at[Math.min(i - r.a, r.one.at.length - 1)] * cap), y: r.y, row: j };
}
var said = '';
function point() {
var on = doc.activeElement === field, a = field.selectionStart, b = field.selectionEnd, p = on && a === b ? place(a) : null;
caret.style.opacity = p ? '' : '0';
field.classList.toggle('bl-range', on && a !== b);
caret.classList.toggle('on', !!p);
now = place(b);
if (p) {
var key = [p.x, p.y, k, cap].join();
caret.style.height = 1.5 * cap * k + 'px';
caret.style.transform = 'translate(' + (p.x * k - 1).toFixed(2) + 'px,' + ((p.y - 1.24 * cap) * k).toFixed(2) + 'px)';
if (key !== said) { said = key; if (caret.getAnimations) caret.getAnimations().forEach(function (q) { q.currentTime = 0; }); }
}
return now;
}
function glide(by, ms) {
if (Math.abs(by) > 1 && !still.matches && page.animate) page.animate([{ transform: 'translateY(' + by + 'px)' }, { transform: 'none' }], { duration: ms, easing: 'cubic-bezier(.2,.85,.25,1)' });
}
function seen(px) {
var y = view.scrollTop, tallest = paper.clientHeight, to = px != null && px < tallest ? Math.max(60, px) + 'px' : '';
if (view.style.height === to) return;
view.style.height = to;
point(); follow(true); paint();
glide(view.scrollTop - y, 360);
}
function follow(any) {
if (!now || (!any && doc.activeElement !== field)) return;
var h = view.clientHeight, top = (now.y - 1.6 * cap) * k, foot = (now.y + 0.9 * cap) * k, y = view.scrollTop, room = Math.min(LINE * cap * k, Math.max(0, (h - (foot - top)) / 2));
var to = Math.max(0, Math.min(tall * k - h, top - room < y ? top - room : foot + room > y + h ? foot + room - h : y));
if (Math.abs(to - y) > 0.5) view.scrollTop = to;
}
var past = [], ahead = [], last = null, lastAt = 0, lastWhy = '';
function state() { return { text: field.value, a: field.selectionStart, b: field.selectionEnd, look: JSON.stringify(look) }; }
function note(why) {
var t = Date.now(), s = last;
if (s && (why !== lastWhy || why === 'other' || t - lastAt > 1200)) { past.push(s); if (past.length > 200) past.shift(); }
ahead = []; lastWhy = why; lastAt = t;
}
function back(from, to) {
var s = from.pop();
if (!s) return;
to.push(state()); lastWhy = '';
field.value = s.text; wear(JSON.parse(s.look));
try { field.setSelectionRange(s.a, s.b); } catch (e) {}
last = state(); refresh('back');
}
function looked(was, run) {
var t = Date.now();
if (!run || lastWhy !== run || t - lastAt > 1200) { past.push(was); if (past.length > 200) past.shift(); }
ahead = []; lastWhy = run || ''; lastAt = t; last = state();
if (hooks.changed) hooks.changed('look');
return refresh('look');
}
var late = false;
function refresh(why) {
var st = look.style;
return faceOf(st, faces, load).then(function (g) {
return g || (st === 'skribl' ? null : faceOf('skribl', faces, load));
}).then(function (g) { return g || faceOf('', faces, load); }).then(function (g) {
if (st !== look.style) return;
late = g.style !== st && st !== 'yours';
face = g; draw(why);
});
}
window.addEventListener('online', function () { if (late) refresh('late'); });
function draw(why) {
var y = view.scrollTop, move = lay();
if (!move) return;
paint(); point(); follow();
var by = move.from + (view.scrollTop - y);
if (why === 'typed') glide(by, 200);
if (hooks.caret && now) hooks.caret((now.y - 1.3 * cap) * k - view.scrollTop, (now.y + 0.6 * cap) * k - view.scrollTop);
}
field.addEventListener('beforeinput', function (e) {
if (e.inputType === 'historyUndo' || e.inputType === 'historyRedo') { e.preventDefault(); if (e.inputType === 'historyUndo') back(past, ahead); else back(ahead, past); return; }
last = last || state();
});
field.addEventListener('input', function (e) {
var kind = e.inputType || '', typed = /^insert(Text|CompositionText)$/.test(kind);
note(typed ? 'type' : /^delete/.test(kind) ? 'delete' : 'other');
if (typed && /\s$/.test(e.data || '')) lastWhy = 'a word';
last = state();
draw('typed');
if (field.value.length >= MOST && hooks.full) hooks.full(MOST);
if (hooks.changed) hooks.changed('words');
});
function moveOn() { if (doc.activeElement === field) { if (last) { last.a = field.selectionStart; last.b = field.selectionEnd; } point(); follow(); } }
doc.addEventListener('selectionchange', moveOn); field.addEventListener('selectionchange', moveOn); field.addEventListener('select', moveOn); field.addEventListener('keyup', moveOn);
field.addEventListener('focus', function () { last = state(); point(); });
field.addEventListener('blur', function () { point(); });
view.addEventListener('scroll', function () { paint(); }, { passive: true });
var tap = null;
view.addEventListener('touchstart', function (e) { var t = e.touches[0]; tap = e.touches.length === 1 && doc.activeElement !== field ? { x: t.clientX, y: t.clientY, at: Date.now() } : null; }, { passive: true });
view.addEventListener('touchmove', function (e) { var t = e.touches[0]; if (tap && Math.hypot(t.clientX - tap.x, t.clientY - tap.y) > 10) tap = null; }, { passive: true });
view.addEventListener('touchcancel', function () { tap = null; });
view.addEventListener('touchend', function (e) {
var was = tap; tap = null;
if (!was || Date.now() - was.at > 450) return;
e.preventDefault();
start(was.x, was.y);
});
function indexAt(x, y) {
var b = view.getBoundingClientRect(), px = (x - b.left) / k, py = (y - b.top + view.scrollTop) / k, text = field.value, r, i, j, near;
if (!rows.length || py > rows[rows.length - 1].y + DOWN * cap) return text.length;
r = rows[0]; rows.forEach(function (q) { if (py > q.y - UP * cap) r = q; });
var s = text.slice(r.a, r.b), at = r.one.at, u = (px - r.x) / cap;
for (i = 0; i < s.length && at[i + 1] < u; i++);
if (i >= s.length) return r.a + (r.last ? s.length : s.replace(/\s+$/, '').length);
if (/\s/.test(s[i])) return r.a + i;
for (j = i; j > 0 && !/\s/.test(s[j - 1]); j--);
for (near = i; near < s.length && !/\s/.test(s[near]); near++);
return r.a + (u - at[j] < at[near] - u ? j : near);
}
function start(x, y) {
var i = x == null ? field.value.length : indexAt(x, y);
try { field.focus({ preventScroll: true }); } catch (e) { field.focus(); }
field.setSelectionRange(i, i);
point(); follow();
}
function fit() {
var s = hooks.size(), w = paper.clientWidth;
if (!w || !s.width) return;
var was = k;
W = s.width; H = s.height; k = w / W;
if (k !== was) Object.keys(tiles).forEach(function (j) { tiles[j].remove(); delete tiles[j]; });
if (face) draw('fit'); else refresh('fit');
}
var job = null;
function stop() {
if (!job) return;
cancelAnimationFrame(job.raf); job = null; paper.classList.remove('bl-writing');
Object.keys(tiles).forEach(function (j) { tiles[j]._had = null; }); paint(true); point();
if (hooks.played) hooks.played(false);
}
function play(rate) {
if (!face || !field.value.trim()) return;
stop();
var j = job = { r: 0, s: 0, p: 0, t: 0, from: 0 };
field.blur(); view.scrollTop = 0; paint(true); paper.classList.add('bl-writing');
Object.keys(tiles).forEach(function (q) { var c = tiles[q].getContext('2d'); c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, tiles[q].width, tiles[q].height); });
if (hooks.played) hooks.played(true);
rows.forEach(function (r) { strokesOf(r.one); r.at = j.t; j.t += r.one.ms + (r.one.ms ? 320 : 0); });
function on(r, paintIt) {
var d = Math.min(3, window.devicePixelRatio || 1), th = TILE / k;
Object.keys(tiles).forEach(function (q) {
var y = q * th; if (r.y + cap < y || r.y - 1.6 * cap > y + th) return;
var c = tiles[q].getContext('2d'); c.setTransform(d * k, 0, 0, d * k, r.x * d * k, (r.y - y) * d * k); c.lineCap = c.lineJoin = 'round'; paintIt(c);
});
}
j.raf = requestAnimationFrame(function tick(at) {
if (job !== j) return;
j.from = j.from || at;
var t = (at - j.from) * (rate || 1);
while (j.r < rows.length) {
var r = rows[j.r], list = r.one.strokes, u = t - r.at;
if (u < 0) break;
if (!r.typed && r.one.type.length) { r.typed = true; on(r, function (c) { r.one.type.forEach(function (q) { c.font = '400 ' + cap / CAP + 'px ' + FACE.slice(2); c.fillStyle = inkNow(); c.fillText(q.s, q.x * cap, 0); }); }); }
while (j.s < list.length) {
var pts = list[j.s], e = j.p;
while (e < pts.length && pts[e].t <= u) e++;
if (e > j.p) { (function (a, b) { on(r, function (c) { stroke(c, pts, a, b); }); })(j.p, e - 1); j.p = e; }
if (j.p < pts.length) break;
j.s++; j.p = 0;
}
if (j.s < list.length) break;
delete r.typed; j.r++; j.s = 0; j.p = 0;
}
if (j.r >= rows.length) return stop();
j.raf = requestAnimationFrame(tick);
});
}
function writing() {
if (!face || !field.value.trim()) return null;
var pens = [], letters = [], had = {}, P = T.PACE, dress = { pen: { color: inkNow(), size: look.weight }, paper: hooks.paper && hooks.paper() };
var own = face.font.own ? face.font.own(dress, cap) : null, rim = !own && hooks.rim ? hooks.rim() : null;
function near(v, by) { return Math.round(v * by); }
function pen(color, wide, more) {
var p = [color, near(wide, 100) / 100, near(more || 0, 100) / 100], s = p.join(), i = pens.map(function (q) { return q.join(); }).indexOf(s);
return i < 0 ? pens.push(p) - 1 : i;
}
if (!own) { pen(dress.pen.color, look.weight); if (rim) pens.push([rim.color, near(look.weight, 100) / 100, near(2 * rim.wide, 100) / 100]); }
function letter(c, n) {
var k = c + n, m = had[k];
if (m) return m;
var end = 0, lines = [];
face.letters[c].tries[n].forEach(function (g, i) {
var one = T.timed(g, i ? end + P.next : 0);
end = one.end;
one.lines.forEach(function (l) {
var as = own && l.as ? own(l) : null, out = [as ? pen(as.color, as.size) : 0], was = [0, 0, 0, 0];
l.forEach(function (p) { [near(p[0], 1000), near(p[1], 1000), Math.round(p[2]), near(p[3], 100)].forEach(function (v, j) { out.push(v - was[j]); was[j] = v; }); });
lines.push(out);
});
});
return (had[k] = { id: letters.push(lines) - 1, took: end });
}
var lines = rows.map(function (r) {
var s = field.value.slice(r.a, r.b), at = r.one.at, seen = {}, t = 0, word = 0, put = [], marks = [], i, c, l, n, m, wide;
for (i = 0; i < s.length; i++) {
c = s[i]; l = face.letters[c];
if (!l) continue;
if (!l.tries) { t += P.word - P.next; word++; continue; }
n = seen[c] || 0; seen[c] = n + 1; m = letter(c, n % 2);
wide = face.bare ? at[i + 1] - at[i] : l.wide;
put.push([m.id, near(at[i] + (wide - l.wide) / 2, 1000), t]);
marks.push([{ x: 0, y: 0, t: t, w: 1 }, { x: 0, y: 0, t: t + m.took, w: 1 }]); marks[marks.length - 1].word = word;
t += m.took + P.next;
}
var out = { at: [r.a, r.b], x: near(r.x, 100) / 100, y: near(r.y, 100) / 100, put: [] };
if (rim && put.length) {
out.over = []; n = 0;
var laid = rim.lay(marks, look.weight, dress.pen.color);
for (i = 0; i < put.length;) {
for (m = i; m < put.length && marks[m].word === marks[i].word; m++);
for (c = i; c < m; c++) out.over.push(Math.round(laid[n++][0].t));
for (; i < m; i++) put[i][2] = laid[n++][0].t;
}
}
put.forEach(function (p) { out.put.push(p[0], p[1], Math.round(p[2])); });
if (r.one.type.length) out.type = r.one.type.map(function (q) { return [q.s, near(q.x, 1000), near(at[q.b] - at[q.b - q.s.length], 1000)]; });
return out;
});
return { page: [W, H], cap: near(cap, 100) / 100, pace: T.SPEEDS[look.speed] || 1, pens: pens, letters: letters, lines: lines };
}
function length() {
if (!face) return 0;
return rows.reduce(function (t, r) { strokesOf(r.one); return t + r.one.ms + (r.one.ms ? 320 : 0); }, 0);
}
return {
field: field, view: view, fit: fit, play: play, stop: stop, start: start, isPlaying: function () { return !!job; }, length: length, ink: inkNow,
get: function () { return { text: field.value, look: JSON.parse(JSON.stringify(look)) }; }, writing: writing,
put: function (b) { stop(); wear(b && b.look); field.value = b && b.text || ''; past = []; ahead = []; lastWhy = ''; last = state(); if (view.scrollTop) view.scrollTop = 0; return refresh('put'); },
look: function (more, run) { if (!more) return look; var was = state(); Object.assign(look, more); return looked(was, run); },
touched: function (run) { return looked(last || state(), run); }, refresh: refresh,
undo: function () { if (lastWhy && last) { lastWhy = ''; } back(past, ahead); if (hooks.changed) hooks.changed('words'); },
redo: function () { back(ahead, past); if (hooks.changed) hooks.changed('words'); },
can: function () { return { undo: past.length > 0, redo: ahead.length > 0 }; },
seen: seen,
picture: function (x) { if (face) { x.lineCap = x.lineJoin = 'round'; rows.forEach(function (r) { if (r.y - 1.6 * cap < H) row(x, r); }); } },
now: function () { return { rows: rows.map(function (r) { return { a: r.a, b: r.b, x: r.x, y: r.y, at: r.one.at, type: r.one.type.length }; }), cap: cap, k: k, f: f, tall: tall, padTop: padTop, inner: inner, bare: !!(face && face.bare), caret: now, tiles: Object.keys(tiles).length }; }
};
}
function room(o) {
var out = T.outer ? T.outer() : { w: window, off: 0 }, W = out.w, framed = W !== window;
var KEY = 'skribl.keys', AIR = 8, LEAST = 120, up = false, tray = null, keys = 0, tall = 0, wide = 0, late = 0, v = W.visualViewport, sheet = o.bloob.view.parentNode, field = o.bloob.field;
try { var kept = JSON.parse(localStorage.getItem(KEY) || 'null'); if (kept && kept.w === W.innerWidth) keys = kept.h; } catch (e) {}
function seen() {
if (!v) return { top: 0, foot: window.innerHeight, keys: 0 };
if (framed) out = T.outer();
return { top: v.offsetTop - out.off, foot: v.offsetTop - out.off + v.height, keys: tall - v.height };
}
function laid(e) { var p = e.offsetParent || document.body; return p.getBoundingClientRect().top + p.clientTop - (p === document.body ? 0 : p.scrollTop) + e.offsetTop; }
function within(e, into) { var y = 0; while (e && e !== into) { y += e.offsetTop; e = e.offsetParent; } return y; }
function to(e, y, gone) { if (!e) return; e.style.transform = y ? 'translateY(' + y + 'px)' : ''; e.classList.toggle('bl-away', !!gone); }
var home = 0;
function hold() {
if (!up) return;
if (window.scrollY) window.scrollTo(0, 0);
if (v && (v.offsetTop || framed && W.scrollY !== home)) W.scrollTo(0, home);
}
function set(foot, keys, top0) {
var c = document.body.classList, at = within(sheet, o.stage), h = sheet.offsetHeight, y = top0 || 0;
var bar = laid(o.bar) + o.bar.offsetHeight, floor = foot - o.dock.offsetHeight - AIR, away = keys && floor - y - bar < LEAST;
c.toggle('bl-typing', keys); c.toggle('bl-tray', !keys);
if (away) to(o.bar, -(bar + AIR), true); else to(o.bar, y);
var lid = y + (away ? AIR : Math.min(bar + AIR, Math.max(bar, laid(o.stage) + at)));
var top = keys || h > floor - lid ? lid : Math.round(lid + (floor - lid - h) / 2);
to(o.stage, top - at - laid(o.stage)); to(o.dock, foot - laid(o.dock) - o.dock.offsetHeight);
c.toggle('bl-under', top + h > floor + AIR); o.dock.style.setProperty('--bl-below', Math.max(0, tall - foot + o.dock.offsetHeight) + 'px'); o.dock.style.setProperty('--bl-out', -Math.round(o.dock.getBoundingClientRect().left) + 'px');
o.bloob.seen(floor + AIR - top);
}
function rest() {
document.body.classList.remove('bl-typing', 'bl-tray', 'bl-under');
to(o.bar, 0); to(o.stage, 0); to(o.dock, 0); o.bloob.seen(null);
}
function go(why) {
if (v && W.innerWidth !== wide) { wide = W.innerWidth; tall = 0; }
if (v) tall = Math.max(tall, W.innerHeight, v.height);
var s = seen(), on = document.activeElement === field, here = s.keys > 80;
if (on && here) { if (Math.abs(keys - s.keys) > 1) { keys = s.keys; try { localStorage.setItem(KEY, JSON.stringify({ w: W.innerWidth, h: keys })); } catch (e) {} } }
var was = up || tray;
up = on && (here || (late && keys > 0));
tray = !up && o.tray ? o.tray() : null;
if (up) { set(!here ? tall - keys - out.off : framed ? s.foot : s.foot - (s.top || 0), true, framed ? Math.max(0, s.top) : 0); hold(); }
else if (tray) set(laid(tray) - AIR, false);
else if (was) rest();
if (o.note) o.note(why + ' seen ' + Math.round(s.foot - s.top) + '@' + Math.round(s.top) + ' of ' + tall + ' page ' + Math.round(window.scrollY) + (on ? ' writing' : '') + (up ? ' up' : ''));
}
field.addEventListener('focus', function () {
if (framed && !up) home = W.scrollY;
clearTimeout(late); late = setTimeout(function () { late = 0; if (seen().keys < 80) keys = 0; go('no keys'); }, 2200); go('focus');
});
field.addEventListener('blur', function () { clearTimeout(late); late = 0; setTimeout(function () { go('blur'); }, 0); });
function resized() { go('resize'); }
function moved() { hold(); go('scroll'); }
function hear(on) {
var f = on ? 'addEventListener' : 'removeEventListener';
v[f]('resize', resized); v[f]('scroll', moved);
if (framed) W[f]('scroll', hold);
}
if (v) { hear(true); if (framed) { window.addEventListener('pagehide', function () { try { hear(false); } catch (e) {} }); window.addEventListener('pageshow', function (e) { if (e.persisted) hear(true); }); } }
window.addEventListener('scroll', hold, { passive: true });
go('begin');
return { isUp: function () { return up; }, go: go, rest: rest };
}
window.SkriblBloob = { mount: mount, room: room, widths: widths, MOST: MOST };
})();

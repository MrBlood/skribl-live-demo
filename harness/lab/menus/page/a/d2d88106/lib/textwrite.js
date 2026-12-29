/* TEXT: words that write themselves (FUTURE.md 6ab). One module for both
 * editors: the Pad (editor_text.js) and Flip (flip.js) each hand it a few
 * hooks, and everything a person meets is here, so the two cannot drift.
 *
 * WHAT A PERSON MEETS. Text is the fifth kind in Shape's picker. Pick it and
 * Text's drawer opens under the tools, as the pen's does (the owner:
 * "Shouldn't text be a drawer? Not a popup?", then yes to A3 compact): the
 * words and Write it in one row, a Style (Yours, or + Make yours; Skribl;
 * Print; Script, each written in itself), and three tiles, Size, Thickness
 * and Speed, each saying what it holds and opening its slider under it (the
 * letters' height, kept a share of the drawing and said in its px; the
 * line's width, in the pen's own px and for the words alone; 1/4x to 16x,
 * where 1x is the hand's own pace, and how long the words will take). The
 * words show in the middle of the drawing that can be seen, inside a dashed
 * box that says Drag to move, and only a drag moves them. Write it
 * puts them in: the drawer goes and the words write themselves on the
 * canvas, a stroke at a time, at the speed chosen.
 *
 * INK, NOT TYPE. Each letter becomes pen strokes, each point with its time,
 * through the same step the pen and Shape use to add a line. So the replay,
 * a posted link and every export write the words out letter by letter with
 * the code they already have; the player never learns that text exists, and
 * a viewer never needs the font. Once written the words are ink: Undo takes
 * the whole line back, the Eraser rubs it like any line, and Mirror leaves
 * it alone (mirrored words read backwards).
 *
 * HONEST TIME. The words are written in real time on the editor's own
 * clock, so the take records exactly what the person watched. Anything they
 * do while the words are writing (a press anywhere, a key) finishes the
 * words at once, each stroke keeping the time it was due, and the editor is
 * told how far ahead of its clock they ended (`skip`), so what comes next
 * comes after them.
 *
 * THE STYLES. Print and Script are single-line plotter fonts (EMS
 * Readability and EMS Allure, SIL Open Font License; fonts/OFL.txt), timed
 * as a steady hand. Skribl is the owner's own hand and Yours is the
 * person's (Your hand, editor_letters.js, kept on this device): each letter
 * at the pace it was drawn, with a pause inside a letter held to HOLD as
 * Your hand's own line holds it. A letter a hand has not drawn yet comes in
 * Print. The lettering files are loaded the first time the drawer opens
 * (harness/tools/make_textfonts.py makes them).
 *
 * BLOOBY'S LETTERS (Dec 26; the owner: "I want it to BE blooby") bring their
 * own inks and widths, where every other style is one line in the pen's: his
 * lettering (lib/textlook.js) lays out its own words, says what each line is
 * drawn in, and keeps a thickness and a colour of its own for his outline.
 *
 * THE HOOKS (attach):
 *   canvas         the element the words are written on (its box on screen)
 *   logical()      the drawing's own size, { width, height }
 *   pen()          { color, size }: the ink as the pen would lay it
 *   paper()        the drawing's ground, for an ink that has to show on it
 *   begin()        the words are about to be written: one Undo step, the
 *                  take armed; returns the clock's time now, in ms
 *   draw(pts, from, to)   paint points from..to of the stroke being written
 *   stroke(pts, t0)       keep one finished stroke; each point's t is from
 *                  the start of the words, so the editor's own is t0 + t
 *   end(strokes, ms, hurried)   every stroke is kept; hurried when a press
 *                  or a key finished them early (the person is already at
 *                  the next thing)
 *   skip(ms)       the words were finished early, ms ahead of the clock
 *   say(words)     a short line to the person (the editor's own toast)
 *   drawer(open)   open or close Text's drawer through the editor's own
 *                  drawers (lib/drawers.js), so it is one of them: one open
 *                  at a time, the page scrolled to show it and home after;
 *                  the editor tells the module when its drawers closed it
 *                  (SkriblText.closed)
 *   dock()         the bar right above the drawers (the drawers' grabber
 *                  and reveal keep it under the header)
 *   active()       Text is still the tool: picking another closes the drawer
 *   changed()      words were typed in the box: the editor saves, since its
 *                  save carries them (WORDS_KEY is this tab's alone, and goes
 *                  with the app when a phone puts it away)
 */
(function () {
'use strict';
var STYLES = ['yours', 'skribl', 'blooby', 'print', 'script'];
var LABEL = { yours: 'Yours', skribl: 'Skribl', blooby: 'Blooby', print: 'Print', script: 'Script' };
var SIZES = { S: 0.045, M: 0.065, L: 0.095 };
var SIZE_MIN = 0.025, SIZE_MAX = 0.2;
var WEIGHT_MIN = 1, WEIGHT_MAX = 34;
var SPEEDS = [0.25, 1 / 3, 0.5, 2 / 3, 1, 1.5, 2, 3, 4, 6, 8, 12, 16];
var SPEED_TEXT = ['¼×', '⅓×', '½×', '⅔×', '1×', '1½×', '2×', '3×', '4×', '6×', '8×', '12×', '16×'];
var HAND_KEY = 'skribl.letters.v1';
var PREFS_KEY = 'skribl.text.v1';
var WORDS_KEY = 'skribl.text.words';
var MAX_CHARS = 200;
var HAND_OF = 92;
var SIDE = 0.09, SPACE = 0.36;
var LINE = 1.7;
var WRAP = 0.9;
var DESC = 0.32;
var HOLD = 250;
var PEN = 7.5;
var LIFT = 60;
var NEXT = 110;
var WORD = 210;
var GAP_LINE = 320;
var ACCENT = { '´': 'áéóúý', '`': 'àèòù', '¨': 'äëöüÿ', '~': 'ãñõ', '¸': 'ç' };
var BARE = { 'á': 'a', 'à': 'a', 'ä': 'a', 'ã': 'a', 'é': 'e', 'è': 'e', 'ë': 'e',
'ó': 'o', 'ò': 'o', 'ö': 'o', 'õ': 'o', 'ú': 'u', 'ù': 'u', 'ü': 'u',
'ý': 'y', 'ÿ': 'y', 'ñ': 'n', 'ç': 'c' };
var AGAIN = 'etaoinsrh';
var QUOTES = { '‘': "'", '’': "'", '‚': "'", '„': '"', '″': '"', '′': "'", '…': '...' };
var editor = null;
var files = {};
var loading = {};
var state = { style: null, size: SIZES.M, weight: null, his: {}, rim: {}, speed: 4 };
var anchor = null;
var want = null;
var plan = null;
var job = null;
function sheetEl() { return document.getElementById('txSheet'); }
function urlOf(style) {
var s = sheetEl();
return s ? s.getAttribute('data-' + style) : null;
}
function undelta(a, w) {
var out = [], prev = [], i, j;
for (j = 0; j < w; j++) prev.push(0);
for (i = 0; i + w <= a.length; i += w) {
var row = [];
for (j = 0; j < w; j++) row.push(a[i + j] + prev[j]);
out.push(row);
prev = row;
}
return out;
}
function decode(doc) {
var u = doc.u || 1000, g = {}, k;
for (k in doc.g) {
if (!Object.prototype.hasOwnProperty.call(doc.g, k)) continue;
var raw = doc.g[k], lines = [], adv = null, start = 0;
if (doc.kind === 'font') { adv = raw[0] / u; start = 1; }
for (var i = start; i < raw.length; i++) {
var pts = undelta(raw[i], doc.kind === 'hand' ? 3 : 2).map(function (p) {
return [p[0] / u, p[1] / u, doc.kind === 'hand' ? p[2] : null, 1];
});
if (pts.length) lines.push(pts);
}
g[k] = { lines: lines, adv: adv, timed: doc.kind === 'hand' };
}
return { kind: doc.kind, name: doc.name, x: (doc.x || 0.7 * u) / u, adv: (doc.adv || 0) / u, g: g };
}
function load(style) {
if (style === 'yours') return Promise.resolve(readHand());
if (files[style]) return Promise.resolve(files[style]);
if (loading[style]) return loading[style];
var url = urlOf(style);
if (!url || typeof fetch !== 'function') return Promise.resolve(null);
loading[style] = (style === 'blooby' ? withLook() : Promise.resolve()).then(function () { return fetch(url); }).then(function (r) {
if (!r.ok) throw new Error('HTTP ' + r.status);
return r.json();
}).then(function (doc) {
files[style] = doc.kind === 'drawn' ? look.font(doc) : decode(doc);
return files[style];
}).catch(function () {
delete loading[style];
return null;
});
return loading[style];
}
function readHand() {
var s = null;
try { s = JSON.parse(localStorage.getItem(HAND_KEY) || 'null'); } catch (e) { s = null; }
if (!s || s.v !== 1 || !s.g || typeof s.g !== 'object') return null;
var g = {}, n = 0, widths = [], k;
for (k in s.g) {
if (!Object.prototype.hasOwnProperty.call(s.g, k)) continue;
var L = s.g[k];
if (!L || !L.p || !L.n || !L.b || !L.l || !L.p.length) continue;
var cap = (L.l[2] - L.l[0]) * L.b[3], base = L.b[1] + L.l[2] * L.b[3];
if (!(cap > 0)) continue;
var lo = Infinity, hi = -Infinity, i, j, q = 0;
for (i = 0; i < L.p.length; i++) { lo = Math.min(lo, L.p[i][0]); hi = Math.max(hi, L.p[i][0]); }
var mid = (lo + hi) / 2, lines = [];
for (i = 0; i < L.n.length; i++) {
var line = [];
for (j = 0; j < L.n[i] && q < L.p.length; j++, q++) {
var p = L.p[q];
line.push([(p[0] - mid) / cap, (base - p[1]) / cap, p[3], p[2] / cap]);
widths.push(p[2] / cap);
}
if (line.length) lines.push(line);
}
if (lines.length) { g[k] = { lines: lines, adv: null, timed: true }; n++; }
}
if (!n) return null;
widths.sort(function (a, b) { return a - b; });
var w0 = widths[widths.length >> 1] || 1;
for (k in g) g[k].lines.forEach(function (line) {
line.forEach(function (p) { p[3] = w0 > 0 ? Math.max(0.35, Math.min(1.8, p[3] / w0)) : 1; });
});
var lines0 = s.l || [0.16, 0.334, 0.74, 0.94];
return { kind: 'hand', name: 'Yours', count: n,
x: (0.74 - 0.334) / (0.74 - 0.16), adv: 0, g: g, lines: lines0 };
}
function handCount() {
var h = readHand();
return h ? h.count : 0;
}
function bounds(lines) {
var lo = Infinity, hi = -Infinity;
lines.forEach(function (l) { l.forEach(function (p) { lo = Math.min(lo, p[0]); hi = Math.max(hi, p[0]); }); });
return lo <= hi ? { lo: lo, hi: hi } : { lo: 0, hi: 0 };
}
function shifted(lines, dx, dy, dt) {
return lines.map(function (l) {
return l.map(function (p) { return [p[0] + dx, p[1] + dy, p[2] == null ? null : p[2] + (dt || 0), p[3]]; });
});
}
function handGlyph(font, ch, n) {
var g = font.g, id = ch;
if (AGAIN.indexOf(ch) >= 0 && n % 2 === 1 && g[ch + '2']) id = ch + '2';
if (g[id]) return { lines: g[id].lines, timed: true };
var lower = ch.toLowerCase(), bare = BARE[lower];
if (!bare) return null;
var accent = null, a;
for (a in ACCENT) if (ACCENT[a].indexOf(lower) >= 0) accent = a;
var base = ch === lower ? bare : bare.toUpperCase();
if (!g[base] || !accent || !g[accent]) return null;
var up = (ch !== lower && accent !== '¸') ? 1 - font.x : 0;
var b = g[base].lines, ab = bounds(g[accent].lines);
var lastT = 0;
b.forEach(function (l) { l.forEach(function (p) { if (p[2] != null) lastT = Math.max(lastT, p[2]); }); });
var acc = shifted(g[accent].lines, -(ab.lo + ab.hi) / 2, up, lastT + LIFT);
return { lines: b.concat(acc), timed: true };
}
function fontGlyph(font, ch) {
var g = font.g[ch];
return g ? { lines: g.lines, adv: g.adv, timed: false } : null;
}
function layoutLine(text, font, print) {
if (font.lay) return font.lay(text, print);
var x = 0, out = [], seen = {}, skipped = 0;
var hand = font.kind === 'hand';
for (var i = 0; i < text.length; i++) {
var ch = text[i];
if (ch === ' ') { x += hand ? SPACE : (fontGlyph(font, ' ') || { adv: font.adv }).adv; out.push({ space: true }); continue; }
var n = seen[ch] || 0;
seen[ch] = n + 1;
var gl = hand ? handGlyph(font, ch, n) : fontGlyph(font, ch);
var fromPrint = false;
if (!gl && hand && print) { gl = fontGlyph(print, ch); fromPrint = !!gl; }
if (!gl) { skipped++; continue; }
if (hand) {
var b = bounds(gl.lines);
if (!gl.lines.length) b = { lo: 0, hi: 0.3 };
x += SIDE;
out.push({ ch: ch, lines: shifted(gl.lines, x - b.lo, 0, 0), timed: gl.timed && !fromPrint });
x += (b.hi - b.lo) + SIDE;
} else {
out.push({ ch: ch, lines: shifted(gl.lines, x, 0, 0), timed: false });
x += gl.adv;
}
}
return { glyphs: out, width: x, skipped: skipped };
}
function wrap(text, font, print, maxW) {
var words = text.split(' '), lines = [], cur = '';
function fits(s) { return layoutLine(s, font, print).width <= maxW; }
words.forEach(function (w) {
var tryLine = cur ? cur + ' ' + w : w;
if (!cur || fits(tryLine)) { cur = tryLine; }
else { lines.push(cur); cur = w; }
while (cur.length > 1 && !fits(cur) && cur.indexOf(' ') < 0) {
var k = cur.length - 1;
while (k > 1 && !fits(cur.slice(0, k))) k--;
lines.push(cur.slice(0, k));
cur = cur.slice(k);
}
});
if (cur || !lines.length) lines.push(cur);
return lines;
}
function clean(text) {
var out = '';
for (var i = 0; i < text.length; i++) {
var c = text[i];
out += QUOTES[c] != null ? QUOTES[c] : (c === '\t' || c === '\n' ? ' ' : c);
}
return out.replace(/ +/g, ' ').trim();
}
var EASE = (function () {
var n = 64, s = [];
for (var i = 0; i <= n; i++) {
var u = i / n;
s.push(0.5 * u + 0.5 * (1 - Math.cos(Math.PI * u)) / 2);
}
return function (f) {
if (f <= 0) return 0;
if (f >= 1) return 1;
var k = 1;
while (k < n && s[k] < f) k++;
var a = s[k - 1], b = s[k];
return (k - 1 + (b > a ? (f - a) / (b - a) : 0)) / n;
};
})();
function lineLen(l) {
var L = 0;
for (var i = 1; i < l.length; i++) L += Math.hypot(l[i][0] - l[i - 1][0], l[i][1] - l[i - 1][1]);
return L;
}
function as(line, l) { line.as = l.as; return line; }
function timeGlyph(gl, T) {
var out = [], t = T, prevEnd = null;
if (gl.timed) {
var last = null, play = T;
gl.lines.forEach(function (l) {
var line = [];
l.forEach(function (p) {
var raw = p[2] == null ? 0 : p[2];
if (last != null) play += Math.min(HOLD, Math.max(0, raw - last));
last = raw;
line.push([p[0], p[1], play, p[3]]);
});
out.push(as(line, l));
});
return { lines: out, end: play };
}
gl.lines.forEach(function (l, i) {
if (i) t += LIFT + (prevEnd ? Math.hypot(l[0][0] - prevEnd[0], l[0][1] - prevEnd[1]) / (PEN * 2) * 1000 : 0);
var L = lineLen(l), dur = L / PEN * 1000 + 30, acc = 0, line = [];
l.forEach(function (p, k) {
if (k) acc += Math.hypot(p[0] - l[k - 1][0], p[1] - l[k - 1][1]);
line.push([p[0], p[1], t + dur * (L > 0 ? EASE(acc / L) : 0), p[3]]);
});
t += dur;
prevEnd = l[l.length - 1];
out.push(as(line, l));
});
return { lines: out, end: t };
}
function densify(pts, step) {
var out = [pts[0]];
for (var i = 1; i < pts.length; i++) {
var a = pts[i - 1], b = pts[i], d = Math.hypot(b.x - a.x, b.y - a.y);
var n = Math.floor(d / step);
for (var k = 1; k <= n; k++) {
var f = k / (n + 1);
out.push({ x: a.x + (b.x - a.x) * f, y: a.y + (b.y - a.y) * f,
t: a.t + (b.t - a.t) * f, w: a.w + (b.w - a.w) * f });
}
out.push(b);
}
return out;
}
function shareOf(size) {
var v = typeof size === 'number' ? size : (SIZES[size] || SIZES.M);
return Math.max(SIZE_MIN, Math.min(SIZE_MAX, v));
}
function weightOf(w) { return Math.max(WEIGHT_MIN, Math.min(WEIGHT_MAX, Math.round(w) || WEIGHT_MIN)); }
function makePlan(o) {
var font = o.font, print = o.print || null;
if (!font) return null;
var text = clean(o.text || '').slice(0, MAX_CHARS), given = o.laid;
var short = Math.min(o.canvas.width, o.canvas.height);
var cap = Math.max(6, shareOf(o.size) * short);
var maxW = (WRAP * o.canvas.width) / cap;
var rows = given || (text ? wrap(text, font, print, maxW) : []);
var speed = SPEEDS[o.speed] || 1;
var strokes = [], T = 0, skipped = 0, top = -1, bottom = (rows.length - 1) * LINE + DESC;
var widest = 0;
var laid = rows.map(function (row) { var r = given ? row : layoutLine(row, font, print); widest = Math.max(widest, r.width); skipped += r.skipped; return r; });
var midY = (top + bottom) / 2;
var word = 0, step = Math.max(1.2, cap * 0.035), own = font.own ? font.own(o, cap) : null;
laid.forEach(function (r, li) {
if (li) T += GAP_LINE;
word++;
var y0 = given ? r.y : li * LINE - midY, x0 = given ? r.x : -r.width / 2;
r.glyphs.forEach(function (gl, gi) {
if (gl.space) { T += WORD - NEXT; word++; return; }
var timed = timeGlyph(gl, T);
timed.lines.forEach(function (l) {
var pts = l.map(function (p) {
return { x: (x0 + p[0]) * cap, y: (y0 - p[1]) * cap, t: p[2], w: p[3] };
});
if (pts.length === 1) pts.push({ x: pts[0].x, y: pts[0].y, t: pts[0].t, w: pts[0].w });
var o1 = own && l.as ? own(l) : null;
pts = densify(pts, o1 ? o1.step : step);
pts.own = o1;
pts.word = word;
strokes.push(pts);
});
T = timed.end + NEXT;
});
});
var size = o.pen ? o.pen.size : 4, color = o.pen ? o.pen.color : '#000';
if (o.rim && !own) strokes = o.rim.lay(strokes, size, color);
var box = { x0: Infinity, y0: Infinity, x1: -Infinity, y1: -Infinity }, end = 0;
strokes = strokes.map(function (pts) {
var o1 = pts.own, wide = o1 ? o1.size : size, half = o1 ? wide / 2 : 0;
return pts.map(function (p) {
var t = Math.round(p.t / speed);
end = Math.max(end, t);
box.x0 = Math.min(box.x0, p.x - half); box.x1 = Math.max(box.x1, p.x + half);
box.y0 = Math.min(box.y0, p.y - half); box.y1 = Math.max(box.y1, p.y + half);
return { x: p.x, y: p.y, t: t, size: Math.round(wide * p.w * 100) / 100, color: o1 ? o1.color : color };
});
});
var half = widest * cap / 2, pad = own || o.rim ? 3 : size / 2 + 2;
var lineBox = { x0: -half - pad, x1: half + pad, y0: (top - midY) * cap - pad, y1: (bottom - midY) * cap + pad };
if (strokes.length) {
lineBox.x0 = Math.min(lineBox.x0, box.x0 - pad); lineBox.x1 = Math.max(lineBox.x1, box.x1 + pad);
lineBox.y0 = Math.min(lineBox.y0, box.y0 - pad); lineBox.y1 = Math.max(lineBox.y1, box.y1 + pad);
}
return { text: text, strokes: strokes, ms: end, cap: cap, box: lineBox, skipped: skipped, own: !!(own || o.rim),
points: strokes.reduce(function (a, s) { return a + s.length; }, 0) };
}
function write(p, at) {
if (!editor || !p || !p.strokes.length) return null;
var t0 = editor.begin();
var strokes = p.strokes.map(function (s) {
return s.map(function (q) { return { x: q.x + at.x, y: q.y + at.y, t: q.t, size: q.size, color: q.color }; });
});
var j = { si: 0, pi: 0, start: performance.now(), raf: 0, done: false };
function advance(e) {
while (j.si < strokes.length) {
var pts = strokes[j.si], k = j.pi;
while (k < pts.length && pts[k].t <= e) k++;
if (k > j.pi) { editor.draw(pts, j.pi, k - 1); j.pi = k; }
if (j.pi < pts.length) return;
editor.stroke(pts, t0);
j.si++; j.pi = 0;
}
}
function done(hurried) {
if (j.done) return;
j.done = true;
cancelAnimationFrame(j.raf);
unguard();
job = null;
document.body.classList.remove('text-writing');
editor.end(strokes.length, p.ms, !!hurried);
}
function tick(now) {
if (j.done) return;
advance(now - j.start);
if (j.si >= strokes.length) done(false);
else j.raf = requestAnimationFrame(tick);
}
j.finish = function () {
if (j.done) return;
var ahead = p.ms - (performance.now() - j.start);
advance(Infinity);
if (ahead > 0 && editor.skip) editor.skip(Math.round(ahead));
done(true);
};
job = j;
document.body.classList.add('text-writing');
guard();
j.raf = requestAnimationFrame(tick);
return j;
}
function onAnything() { if (job) job.finish(); }
function guard() {
document.addEventListener('pointerdown', onAnything, true);
document.addEventListener('keydown', onAnything, true);
}
function unguard() {
document.removeEventListener('pointerdown', onAnything, true);
document.removeEventListener('keydown', onAnything, true);
}
function screenBox() {
var c = editor && editor.canvas;
if (!c) return null;
var r = c.getBoundingClientRect(), lg = editor.logical();
if (!r.width || !lg || !lg.width) return null;
var cs = getComputedStyle(c), k0 = c.offsetWidth ? r.width / c.offsetWidth : 1;
var bl = (parseFloat(cs.borderLeftWidth) || 0) * k0, bt = (parseFloat(cs.borderTopWidth) || 0) * k0;
var w = r.width - bl - (parseFloat(cs.borderRightWidth) || 0) * k0;
var h = r.height - bt - (parseFloat(cs.borderBottomWidth) || 0) * k0;
return { left: r.left + bl, top: r.top + bt, k: w / lg.width, ky: h / lg.height, lg: lg };
}
function clampAnchor(a) {
var lg = editor.logical(), b = plan ? plan.box : { x0: 0, x1: 0, y0: 0, y1: 0 };
var x = a.x, y = a.y;
var minX = -b.x0, maxX = lg.width - b.x1, minY = -b.y0, maxY = lg.height - b.y1;
x = minX > maxX ? lg.width / 2 : Math.max(minX, Math.min(maxX, x));
var sb = screenBox(), sh = sheetEl();
if (sb && sh && !sh.hidden && sh.classList.contains('typing')) {
var limit = (layoutTop(sh) - 12 - sb.top) / sb.ky - b.y1;
if (limit < maxY) maxY = Math.max(minY, limit);
var v = seen(), D = window.SkriblDrawerDetent;
var lid = Math.max(v ? v.top : 0, D && D.stuckBottom ? D.stuckBottom() : 0);
var floor = (lid + 12 - sb.top) / sb.ky - b.y0;
if (floor > minY) minY = Math.min(floor, maxY);
}
y = minY > maxY ? Math.max(lg.height / 2, minY) : Math.max(minY, Math.min(maxY, y));
return { x: x, y: y };
}
function layoutTop(s) {
var op = s.offsetParent;
return (op ? op.getBoundingClientRect().top + op.clientTop : 0) + s.offsetTop;
}
var veiled = false;
function still() {
return !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
}
function veil(on) {
var s = els && els.sheet, D = window.SkriblDrawerDetent;
if (!s || on === veiled) return;
veiled = on;
s.classList.toggle('tx-veiled', on);
var how = still() ? 'auto' : 'smooth';
if (on) {
if (document.activeElement === els.field) els.field.blur();
if (D && D.revealTop) D.revealTop(editor && editor.canvas, how);
else window.scrollTo({ top: 0, behavior: how });
return;
}
if (isOpen()) comeBack(how);
}
function comeBack(how) {
var s = els && els.sheet, D = window.SkriblDrawerDetent;
if (!s || !D || !D.revealPanelEnd) return;
var dock = editor && editor.dock ? editor.dock() : null;
D.revealPanelEnd(s, how || (still() ? 'auto' : 'smooth'), dock, els.place.hidden ? null : els.place, s.querySelector('.tx-top'));
}
var $ = function (id) { return document.getElementById(id); };
var els = null;
var drag = null;
function bind() {
if (els) return els;
var s = sheetEl();
if (!s) return null;
els = { sheet: s, field: $('txField'), styles: $('txStyles'), under: $('txUnder'),
note: $('txNote'), edit: $('txEdit'), size: $('txSize'), sizeOut: $('txSizeOut'),
weight: $('txWeight'), weightOut: $('txWeightOut'), speed: $('txSpeed'),
speedOut: $('txSpeedOut'), hint: $('txSpeedHint'), go: $('txGo'),
skip: $('txSkip'), place: $('txPlace'), preview: $('txPreview'), spacer: $('txSpacer'),
tiles: $('txTiles'), sizeTile: $('txSizeTile'), weightTile: $('txWeightTile'), speedTile: $('txSpeedTile') };
readPrefs();
els.field.setAttribute('maxlength', String(MAX_CHARS));
els.field.addEventListener('input', function () {
try { sessionStorage.setItem(WORDS_KEY, els.field.value); } catch (e) {}
if (editor && editor.changed) editor.changed();
refresh();
note('letter');
});
window.addEventListener('scroll', keepHeld, { passive: true });
els.field.addEventListener('keydown', function (e) {
if (e.key !== 'Enter') return;
e.preventDefault();
if (touchFirst()) els.field.blur(); else go();
});
var tapFrom = null;
els.field.addEventListener('touchstart', function (e) {
var t = e.touches && e.touches[0];
tapFrom = (t && e.touches.length === 1 && document.activeElement !== els.field) ? { x: t.clientX, y: t.clientY } : null;
}, { passive: true });
els.field.addEventListener('touchend', function (e) {
var t = e.changedTouches && e.changedTouches[0], from = tapFrom;
tapFrom = null;
if (!from || !t || document.activeElement === els.field) return;
if (Math.abs(t.clientX - from.x) > 10 || Math.abs(t.clientY - from.y) > 10) return;
e.preventDefault();
try { els.field.focus({ preventScroll: true }); } catch (err) { els.field.focus(); }
var n = els.field.value.length;
try { els.field.setSelectionRange(n, n); } catch (err) {}
});
els.field.addEventListener('touchcancel', function () { tapFrom = null; });
els.field.addEventListener('focus', function () { fitKeyboard(); setTimeout(fitKeyboard, 120); });
els.field.addEventListener('blur', function () { fitKeyboard(); setTimeout(fitKeyboard, 120); });
if (window.visualViewport) {
window.visualViewport.addEventListener('resize', fitKeyboard);
window.visualViewport.addEventListener('scroll', fitKeyboard);
}
watchOuter(true);
window.addEventListener('pagehide', function () { watchOuter(false); });
window.addEventListener('pageshow', function (e) { if (e.persisted) watchOuter(true); });
s.addEventListener('keydown', function (e) {
if (e.key === 'Escape') { e.preventDefault(); close(); }
});
els.styles.addEventListener('click', function (e) {
var b = e.target.closest('[data-style]');
if (!b) return;
var st = b.getAttribute('data-style');
if (st === 'yours' && !handCount()) { toHand(); return; }
state.style = st;
keepPrefs();
syncStyles();
refresh();
});
if (els.edit) els.edit.addEventListener('click', function (e) { e.preventDefault(); toHand(); });
els.size.addEventListener('input', function () {
state.size = shareOf((parseInt(els.size.value, 10) || 0) / 1000);
keepPrefs();
refresh();
});
els.weight.addEventListener('input', function () {
var f = ownWeight(), w = weightOf(parseInt(els.weight.value, 10));
if (f) f.weight(w); else state.weight = w;
keepPrefs();
refresh();
});
els.speed.addEventListener('input', function () {
state.speed = Math.max(0, Math.min(SPEEDS.length - 1, parseInt(els.speed.value, 10) || 0));
keepPrefs();
refresh();
});
if (typeof window.addSliderNudgers === 'function') {
window.addSliderNudgers(els.size, { step: 5 });
window.addSliderNudgers(els.weight, { step: 1 });
window.addSliderNudgers(els.speed, { step: 1 });
}
if (els.tiles) {
Array.prototype.forEach.call(els.tiles.querySelectorAll('.dp-tile'), function (t) {
t.addEventListener('click', function () { showTile(t.getAttribute('data-dp')); });
});
}
els.go.addEventListener('click', go);
els.go.addEventListener('mousedown', function (e) { if (document.activeElement === els.field) e.preventDefault(); });
els.styles.addEventListener('mousedown', function (e) {
if (document.activeElement === els.field && e.target.closest('[data-style]')) e.preventDefault();
});
if (window.SkriblDrawerDetent) {
window.SkriblDrawerDetent.attach(s, { close: close, dock: editor && editor.dock ? editor.dock() : null });
}
els.place.addEventListener('pointerdown', grab);
window.addEventListener('pointermove', function (e) {
if (!drag || e.pointerId !== drag.id) return;
if (!drag.moved) {
if (Math.hypot(e.clientX - drag.x, e.clientY - drag.y) < 4) return;
drag.moved = true;
if (!(els.sheet && els.sheet.classList.contains('typing'))) veil(true);
}
drag.px = e.clientX; drag.py = e.clientY;
dragTo();
}, true);
var endDrag = function (e) {
if (!drag || (e && e.pointerId !== drag.id)) return;
var was = drag;
drag = null;
els.place.classList.remove('dragging');
if (was.moved) veil(false);
};
window.addEventListener('pointerup', endDrag, true);
window.addEventListener('pointercancel', endDrag, true);
window.addEventListener('resize', function () { fitKeyboard(); if (isOpen() && want) { anchor = clampAnchor(want); position(); } });
window.addEventListener('resize', function () { paintTiles(); });
var themed = function () { paintTiles(true); setTimeout(function () { paintTiles(true); }, 220); };
try { window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', themed); } catch (e) {}
if (typeof MutationObserver !== 'undefined') {
new MutationObserver(themed).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
}
return els;
}
function grab(e) {
var sb = screenBox();
if (!anchor || !sb || !els) return false;
e.preventDefault();
try { els.place.setPointerCapture(e.pointerId); } catch (_) {}
drag = { id: e.pointerId, x: e.clientX, y: e.clientY, px: e.clientX, py: e.clientY, moved: false, leant: !!(look && look.lean()),
dx: (e.clientX - sb.left) / sb.k - anchor.x, dy: (e.clientY - sb.top - (look ? look.lean() : 0)) / sb.ky - anchor.y };
els.place.classList.add('dragging');
return true;
}
function onWords(pos) {
if (!anchor || !plan || !plan.strokes.length || !els || els.place.hidden || !isOpen()) return false;
var b = plan.box, sb = look && look.lean() ? screenBox() : null, y = anchor.y + (sb ? look.lean() / sb.ky : 0);
return pos.x >= anchor.x + b.x0 && pos.x <= anchor.x + b.x1 &&
pos.y >= y + b.y0 && pos.y <= y + b.y1;
}
function showing() { return !!(els && !els.place.hidden && plan && plan.strokes.length && isOpen()); }
function press(e, pos) {
if (!editor || !bind()) return;
if (e && onWords(pos) && grab(e)) return;
if (showing()) return;
place(pos);
}
function dragTo() {
var sb = screenBox();
if (!drag || !sb) return;
want = { x: (drag.px - sb.left) / sb.k - drag.dx, y: (drag.py - sb.top) / sb.ky - drag.dy };
anchor = clampAnchor(want);
if (drag.leant) drag.leant = look.hold((want.y - anchor.y) * sb.ky);
position();
}
function tileSet(of) {
var tileOpen = null, folding = null, els = null;
function panelOf(k) { return k && els.tiles ? els.tiles.querySelector('.dp-panel[data-dp="' + k + '"]') : null; }
function finishFold() {
if (!folding) return;
var p = folding; folding = null;
clearTimeout(p.__foldT);
p.classList.remove('dp-folding');
if (p.getAnimations) p.getAnimations().forEach(function (a) { a.cancel(); });
var drop = function () {
p.hidden = true;
if (tileOpen !== p.getAttribute('data-dp')) {
var t = els.tiles.querySelector('.dp-tile[data-dp="' + p.getAttribute('data-dp') + '"]');
if (t) t.classList.remove('dp-open');
}
if (!tileOpen) els.tiles.removeAttribute('data-col');
};
var D = window.SkriblDrawerDetent;
if (D && D.shrinkGently && !still()) D.shrinkGently(els.sheet, drop); else drop();
}
function show(k, instant) {
els = of();
if (!els || !els.tiles) return;
var was = tileOpen;
if (was === k) k = null;
tileOpen = k;
if (folding) finishFold();
var tiles = els.tiles.querySelectorAll('.dp-tile'), old = panelOf(was), now = panelOf(k);
Array.prototype.forEach.call(tiles, function (t, i) {
var on = t.getAttribute('data-dp') === k;
t.setAttribute('aria-expanded', String(on));
if (on) { t.classList.add('dp-open'); els.tiles.setAttribute('data-col', String(i)); }
else if (t.getAttribute('data-dp') !== was || k) t.classList.remove('dp-open');
});
var swap = function () {
if (old && k) old.hidden = true;
if (now) now.hidden = false;
};
var D = window.SkriblDrawerDetent;
if (old && now && !instant && !still() && D && D.shrinkGently) D.shrinkGently(els.sheet, swap); else swap();
if (now) {
if (!instant && !still() && now.animate) {
now.animate([{ opacity: 0, transform: 'scaleY(.92)' }, { opacity: 1, transform: 'none' }],
{ duration: 220, easing: 'cubic-bezier(.2, .8, .2, 1)' });
}
}
if (old && !k) {
folding = old;
if (instant || still() || !old.animate) finishFold();
else {
old.classList.add('dp-folding');
old.animate([{ opacity: 1, transform: 'none' }, { opacity: 0, transform: 'scaleY(.94)' }],
{ duration: 180, easing: 'ease-in', fill: 'forwards' });
old.__foldT = setTimeout(finishFold, 200);
}
}
if (!instant) els.sheet.dispatchEvent(new CustomEvent('drawtile', { detail: { open: k, el: now, keep: els.place && !els.place.hidden ? els.place : null } }));
}
return { show: show, now: function () { return tileOpen; } };
}
var tiles = tileSet(function () { return els; }), showTile = tiles.show;
function readPrefs() {
try {
var p = JSON.parse(localStorage.getItem(PREFS_KEY) || 'null');
if (p && STYLES.indexOf(p.style) >= 0) state.style = p.style;
if (p && typeof p.size === 'string' && SIZES[p.size]) state.size = SIZES[p.size];
else if (p && typeof p.size === 'number' && p.size >= SIZE_MIN && p.size <= SIZE_MAX) state.size = p.size;
if (p && p.weight === (p.weight | 0) && p.weight >= WEIGHT_MIN && p.weight <= WEIGHT_MAX) state.weight = p.weight;
['his', 'rim'].forEach(function (k) {
var q = p && p[k];
if (q) state[k] = { line: q.line > 0 ? q.line | 0 : null, edge: /^#[0-9a-f]{6}$/i.test(q.edge) ? q.edge : null };
});
if (p && p.speed >= 0 && p.speed < SPEEDS.length) state.speed = p.speed | 0;
} catch (e) {}
}
function keepPrefs() {
try { localStorage.setItem(PREFS_KEY, JSON.stringify({ style: state.style, size: state.size, weight: state.weight, his: state.his, rim: state.rim, speed: state.speed })); }
catch (e) {}
}
function styleNow() {
var made = handCount() > 0;
if (state.style === 'yours' && !made) return 'skribl';
if (state.style) return state.style;
return made ? 'yours' : 'skribl';
}
var SVGNS = 'http://www.w3.org/2000/svg';
function labelSVG(word, font, print) {
var r = layoutLine(word, font, print);
if (!r.glyphs.length) return null;
if (font.label) return font.label(r);
var d = '', lo = Infinity, hi = -Infinity, top = Infinity, bot = -Infinity;
r.glyphs.forEach(function (g) {
if (g.space) return;
g.lines.forEach(function (l) {
l.forEach(function (p, i) {
d += (i ? 'L' : 'M') + p[0].toFixed(3) + ' ' + (-p[1]).toFixed(3);
lo = Math.min(lo, p[0]); hi = Math.max(hi, p[0]); top = Math.min(top, -p[1]); bot = Math.max(bot, -p[1]);
});
if (l.length === 1) d += 'l0.001 0';
});
});
var svg = document.createElementNS(SVGNS, 'svg');
var pad = 0.08, y0 = Math.min(top, -1) - pad, y1 = Math.max(bot, 0.25) + pad;
svg.setAttribute('viewBox', (lo - pad).toFixed(3) + ' ' + y0.toFixed(3) + ' ' + (hi - lo + 2 * pad).toFixed(3) + ' ' + (y1 - y0).toFixed(3));
svg.setAttribute('aria-hidden', 'true');
svg.setAttribute('focusable', 'false');
var path = document.createElementNS(SVGNS, 'path');
path.setAttribute('d', d);
path.setAttribute('fill', 'none');
path.setAttribute('stroke', 'currentColor');
path.setAttribute('stroke-width', '1.7');
path.setAttribute('vector-effect', 'non-scaling-stroke');
path.setAttribute('stroke-linecap', 'round');
path.setAttribute('stroke-linejoin', 'round');
svg.appendChild(path);
return svg;
}
function syncStyles() { hands(els, chips(els.styles, styleNow(), files), styleNow()); }
function chips(box, cur, files) {
var made = handCount(), print = files.print || null;
Array.prototype.forEach.call(box.querySelectorAll('[data-style]'), function (b) {
var st = b.getAttribute('data-style'), on = st === cur;
var font = st === 'yours' ? (made ? readHand() : null) : files[st];
var face = st === 'yours' && !made ? 'make' : (font ? 'drawn' : 'word');
b.classList.toggle('on', on);
if (face === 'make') b.removeAttribute('aria-pressed');
else b.setAttribute('aria-pressed', String(on));
if (b.getAttribute('data-face') === face && face !== 'drawn') return;
b.setAttribute('data-face', face);
b.textContent = '';
if (face === 'make') {
b.setAttribute('aria-label', 'Make your own hand');
b.title = 'Make your own hand in about 10 minutes';
b.innerHTML = '<span class="tx-make"><b aria-hidden="true">+</b>Make yours</span>';
return;
}
b.removeAttribute('title');
b.setAttribute('aria-label', LABEL[st]);
var svg = font ? labelSVG(LABEL[st], font, print) : null;
if (svg) b.appendChild(svg);
else { var w = document.createElement('span'); w.className = 'tx-word'; w.textContent = LABEL[st]; b.appendChild(w); }
});
return made;
}
function hands(els, made, cur) {
els.under.hidden = !made;
els.note.textContent = made ? 'Your hand, ' + made + ' of ' + HAND_OF + ' letters' : '';
els.hint.textContent = cur === 'yours' ? '1× is your own speed'
: cur === 'skribl' || cur === 'blooby' ? '1× is ' + LABEL[cur] + '’s speed' : '1× is a steady hand';
}
function ownWeight() { var f = files[styleNow()]; return f && f.weight ? f : null; }
function thickness() {
var f = ownWeight();
if (f) return f.weight();
if (state.weight != null) return state.weight;
var pen = editor ? editor.pen() : null;
return weightOf(pen ? pen.size : 4);
}
function syncSize() {
var lg = editor ? editor.logical() : null, short = lg ? Math.min(lg.width, lg.height) : 0;
var px = Math.round(state.size * short), w = thickness();
els.size.value = String(Math.round(state.size * 1000));
els.size.setAttribute('aria-valuetext', px + ' pixels tall');
if (els.sizeOut) els.sizeOut.textContent = px + 'px';
var f = ownWeight();
els.weight.max = String(f ? f.most() : WEIGHT_MAX);
els.weight.value = String(w);
els.weight.setAttribute('aria-valuetext', w + ' pixels');
if (els.weightOut) els.weightOut.textContent = w + 'px';
if (els.sizeTile) els.sizeTile.textContent = px + 'px';
if (els.weightTile) els.weightTile.textContent = w + 'px';
if (els.speedTile) els.speedTile.textContent = SPEED_TEXT[state.speed];
if (look) look.sync();
paintTiles();
}
var look = null, looking = null;
function withLook() {
if (look) return Promise.resolve(look);
if (!looking) {
looking = (window.skriblLoadVendor ? window.skriblLoadVendor('textlook') : Promise.reject(new Error('no loader'))).then(function () {
look = window.SkriblTextLook({ state: state, files: files, els: function () { return els; }, editor: function () { return editor; },
styleNow: styleNow, readHand: readHand, thickness: thickness, makePlan: makePlan, undelta: undelta, printed: fontGlyph, weightOf: weightOf,
keepPrefs: keepPrefs, refresh: refresh, still: still, tile: tiles.now, SIZE_MIN: SIZE_MIN, SIZE_MAX: SIZE_MAX, SPEEDS: SPEEDS });
if (els) { if (isOpen()) refresh(); else syncSize(); }
return look;
}).catch(function (e) {
if (window.SkriblTextLook) console.error('[skribl] Text\'s look', e);
looking = null; throw e;
});
}
return looking;
}
window.addEventListener('load', function () {
var come = function () { withLook().catch(function () {   }); };
if (window.requestIdleCallback) window.requestIdleCallback(come, { timeout: 5000 }); else setTimeout(come, 1500);
});
function paintTiles(again) { if (look) look.paint(again); }
function seconds(ms) {
var s = Math.max(1, Math.round(ms / 1000));
if (s < 60) return s + ' s';
var m = Math.floor(s / 60), r = s % 60;
return m + ' min' + (r ? ' ' + r + ' s' : '');
}
function refresh() {
if (!els || !editor) return;
var st = styleNow();
var font = st === 'yours' ? readHand() : files[st];
els.speed.value = String(state.speed);
els.speed.setAttribute('aria-valuetext', SPEED_TEXT[state.speed]);
syncSize();
if (!font) {
plan = null;
els.speedOut.textContent = SPEED_TEXT[state.speed];
els.go.disabled = true;
position();
load(st).then(function (f) { if (f && isOpen()) { syncStyles(); refresh(); } });
return;
}
var pen = editor.pen();
plan = makePlan({ text: els.field.value, font: font, print: files.print, size: state.size,
speed: state.speed, canvas: editor.logical(), pen: { color: pen.color, size: thickness() }, paper: editor.paper && editor.paper(), rim: look && look.rim() });
els.go.disabled = !plan || !plan.strokes.length;
els.speedOut.textContent = SPEED_TEXT[state.speed] + (plan && plan.strokes.length ? ' · ' + seconds(plan.ms) : '');
if (els.skip) els.skip.hidden = !(plan && plan.skipped);
if (want) anchor = clampAnchor(want);
position();
}
function placing(on) { document.body.classList.toggle('text-placing', !!on); }
function position() {
var place = els && els.place;
if (!place) return;
var sb = screenBox();
if (!plan || !plan.strokes.length || !anchor || !sb || !isOpen()) { place.hidden = true; placing(false); return; }
var b = plan.box;
var left = sb.left + (anchor.x + b.x0) * sb.k, top = sb.top + (anchor.y + b.y0) * sb.ky + (look ? look.lean() : 0);
var w = (b.x1 - b.x0) * sb.k, h = (b.y1 - b.y0) * sb.ky;
place.hidden = false;
placing(true);
place.style.left = left + 'px';
place.style.top = top + 'px';
place.style.width = w + 'px';
place.style.height = h + 'px';
var c = els.preview, dpr = Math.max(1, Math.min(3, window.devicePixelRatio || 1));
var W = Math.max(1, Math.round(w * dpr)), H = Math.max(1, Math.round(h * dpr));
if (c.width !== W || c.height !== H || c._for !== plan || c._k !== sb.k) {
c.width = W; c.height = H; c._for = plan; c._k = sb.k;
var x = c.getContext('2d');
x.setTransform(dpr * sb.k, 0, 0, dpr * sb.ky, -b.x0 * dpr * sb.k, -b.y0 * dpr * sb.ky);
x.clearRect(b.x0, b.y0, b.x1 - b.x0, b.y1 - b.y0);
x.lineCap = 'round'; x.lineJoin = 'round';
plan.strokes.forEach(function (pts) {
x.strokeStyle = pts[0].color;
for (var i = 1; i < pts.length; i++) {
x.lineWidth = pts[i].size;
x.beginPath(); x.moveTo(pts[i - 1].x, pts[i - 1].y); x.lineTo(pts[i].x, pts[i].y); x.stroke();
}
if (pts.length === 1 || (pts.length === 2 && pts[0].x === pts[1].x && pts[0].y === pts[1].y)) {
x.fillStyle = pts[0].color;
x.beginPath(); x.arc(pts[0].x, pts[0].y, pts[0].size / 2, 0, Math.PI * 2); x.fill();
}
});
}
}
var follow = 0, lastBox = '', lastPen = '';
function followLoop() {
if (!isOpen()) { follow = 0; return; }
if (editor && editor.active && !editor.active()) { follow = 0; close(); return; }
var pen = editor ? editor.pen() : null, penKey = pen ? pen.color + '/' + pen.size + '/' + (editor.paper ? editor.paper() : '') : '';
if (penKey !== lastPen) { var was = lastPen; lastPen = penKey; if (was) refresh(); }
var sb = screenBox(), key = sb ? [sb.left, sb.top, sb.k].map(function (v) { return Math.round(v * 10); }).join(',') : '';
var leaned = look && !(drag && drag.leant) && look.peek(sb && anchor && plan && !(drag && drag.moved)
? { top: sb.top + (anchor.y + plan.box.y0) * sb.ky, bottom: sb.top + (anchor.y + plan.box.y1) * sb.ky, foot: sb.top + sb.lg.height * sb.ky } : null);
if (key !== lastBox) { lastBox = key; if (drag && drag.moved) dragTo(); else position(); } else if (leaned) position();
follow = requestAnimationFrame(followLoop);
}
function isOpen() { var s = sheetEl(); return !!(s && !s.hidden && s.classList.contains('open')); }
function touchFirst() { return !!(window.matchMedia && window.matchMedia('(hover: none)').matches); }
function outer() {
var w = window, off = 0;
try {
while (w.frameElement && w.parent && w.parent !== w) {
var f = w.frameElement, r = f.getBoundingClientRect();
off += r.top + f.clientTop + (parseFloat(w.parent.getComputedStyle(f).paddingTop) || 0);
w = w.parent;
}
} catch (e) {}
return { w: w, off: off };
}
function seen() {
var o = outer(), v = o.w.visualViewport;
return v ? { top: v.offsetTop - o.off, bottom: v.offsetTop + v.height - o.off, kb: o.w.innerHeight - v.height,
h: v.height, ih: o.w.innerHeight, iw: o.w.innerWidth, framed: o.w !== window } : null;
}
var watching = null;
function watchOuter(on) {
var o = on ? outer() : null, v = o && o.w !== window ? o.w.visualViewport : null;
if (watching && watching !== v) {
try { watching.removeEventListener('resize', fitKeyboard); watching.removeEventListener('scroll', fitKeyboard); } catch (e) {}
watching = null;
}
if (v && !watching) {
v.addEventListener('resize', fitKeyboard);
v.addEventListener('scroll', fitKeyboard);
watching = v;
}
}
var tall = 0, tallW = 0;
var heldY = null;
function holdPage(on) {
if (!on) { heldY = null; return; }
if (heldY !== null) return;
heldY = window.scrollY || window.pageYOffset || 0;
var D = window.SkriblDrawerDetent;
if (D && D.hush) D.hush();
}
function keepHeld() {
if (heldY === null || drag) return;
var y = window.scrollY || window.pageYOffset || 0;
if (Math.abs(y - heldY) < 0.5) return;
note('held ' + Math.round(y) + '>' + Math.round(heldY));
try { window.scrollTo({ top: heldY, behavior: 'instant' }); } catch (e) { window.scrollTo(0, heldY); }
}
var trail = [], trail0 = 0, lastSaid = '';
function note(what) {
if (!els || !isOpen()) return;
var now = (window.performance && performance.now) ? performance.now() : Date.now();
if (!trail.length) trail0 = now;
var v = seen(), s = els.sheet;
var said = what
+ (v ? ' seen ' + Math.round(v.h) + '/' + v.ih + '@' + Math.round(v.top) : '')
+ ' page ' + Math.round(window.scrollY || 0) + '/' + window.innerHeight
+ (document.activeElement === els.field ? ' focus' : '')
+ (s.classList.contains('typing') ? ' typing ' + (s.style.bottom || '0px') : '');
if (said === lastSaid && what.indexOf('fit') === 0) return;
lastSaid = said;
trail.push('+' + Math.round(now - trail0) + 'ms ' + said);
if (trail.length > 24) trail.shift();
}
function fitKeyboard() {
var s = els && els.sheet;
if (!s) return;
var v = seen(), phone = window.innerWidth <= 640;
if (v && v.iw !== tallW) { tallW = v.iw; tall = 0; }
if (v) tall = Math.max(tall, v.ih);
var lift = (phone && v && !s.hidden) ? Math.max(0, Math.round(window.innerHeight - v.bottom)) : 0;
var kept = s.classList.contains('typing') && !!v && tall - v.h > 80;
var typing = phone && !!v && (v.kb > 80 || kept) && document.activeElement === els.field && !s.hidden;
holdPage(typing && !!v && v.framed);
if (typing !== s.classList.contains('typing') && els.spacer) {
if (typing) {
var cs = getComputedStyle(s);
els.spacer.style.height = (s.offsetHeight + (parseFloat(cs.marginTop) || 0) + (parseFloat(cs.marginBottom) || 0)) + 'px';
}
els.spacer.hidden = !typing;
}
var was = s.classList.contains('typing');
s.classList.toggle('typing', typing);
s.style.bottom = typing ? lift + 'px' : '';
s.style.maxHeight = typing ? Math.max(160, Math.round(v.bottom - v.top - 12)) + 'px' : '';
if (want && isOpen()) { anchor = clampAnchor(want); position(); }
note(kept && v.kb <= 80 ? 'fit, kept' : 'fit');
if (was && !typing && isOpen()) comeBack();
}
function start() {
if (!editor || !bind()) return;
open();
var sb = screenBox(), lg = editor.logical(), x = lg.width / 2, y = lg.height / 2;
if (sb) {
var D = window.SkriblDrawerDetent, stuck = D && D.stuckBottom ? D.stuckBottom() : 0;
var v = window.visualViewport, vh = v && v.height ? v.height : window.innerHeight;
var top = sb.top - revealShift();
var l = Math.max(sb.left, 0), r = Math.min(sb.left + lg.width * sb.k, window.innerWidth);
var t = Math.max(top, stuck, 0), b = Math.min(top + lg.height * sb.ky, vh);
if (r > l) x = ((l + r) / 2 - sb.left) / sb.k;
if (b > t) y = ((t + b) / 2 - top) / sb.ky;
}
place({ x: x, y: y }, true);
}
function revealShift() {
var s = els && els.sheet;
if (!s || s.hidden) return 0;
var v = window.visualViewport, viewH = v && v.height ? v.height : window.innerHeight;
var scroller = document.scrollingElement || document.documentElement;
var r = s.getBoundingClientRect(), want = r.bottom - viewH + 8;
var dock = editor && editor.dock ? editor.dock() : null, D = window.SkriblDrawerDetent;
var stuck = D && D.stuckBottom ? D.stuckBottom() : 0;
var lid = dock && dock.offsetParent !== null ? dock.getBoundingClientRect().top - 4 : r.top - 8;
want = Math.min(want, lid - stuck);
var max = scroller.scrollHeight - window.innerHeight - scroller.scrollTop;
return Math.max(-scroller.scrollTop, Math.min(want, max));
}
function place(pos, opening) {
if (!editor || !bind()) return;
if (job) job.finish();
var D = window.SkriblDrawerDetent;
if (!opening && D && D.hush) D.hush();
want = { x: pos.x, y: pos.y };
anchor = clampAnchor(want);
open();
}
var closing = false;
function open() {
var s = els.sheet;
if (isOpen()) { if (want) anchor = clampAnchor(want); position(); return; }
veiled = false;
trail = []; lastSaid = '';
s.classList.remove('tx-veiled', 'typing');
if (!els.field.value) { try { els.field.value = sessionStorage.getItem(WORDS_KEY) || ''; } catch (e) {} }
syncStyles();
syncSize();
showTile(null, true);
s.classList.add('open');
document.body.classList.add('text-open');
if (editor.drawer) editor.drawer(true); else s.hidden = false;
var st = styleNow();
load(st === 'yours' ? 'print' : st).then(function () {
load('print').then(function () { if (isOpen()) { syncStyles(); refresh(); } });
});
withLook().catch(function () {   });
['skribl', 'print', 'script', 'blooby'].forEach(function (k) {
load(k).then(function () { if (isOpen()) syncStyles(); });
});
refresh();
requestAnimationFrame(function () { if (want) { anchor = clampAnchor(want); position(); } });
lastPen = '';
if (!follow) follow = requestAnimationFrame(followLoop);
if (!touchFirst()) { try { els.field.focus({ preventScroll: true }); } catch (e) { els.field.focus(); } }
}
function tidy() {
if (look) look.peek(null);
var s = els && els.sheet;
if (!s) return;
els.place.hidden = true;
placing(false);
document.body.classList.remove('text-open');
if (document.activeElement === els.field) els.field.blur();
s.classList.remove('open', 'typing', 'tx-veiled');
veiled = false;
drag = null;
holdPage(false);
s.style.bottom = ''; s.style.maxHeight = '';
if (els.spacer) els.spacer.hidden = true;
showTile(null, true);
}
function hide(then) {
var s = els && els.sheet;
if (!s || !s.classList.contains('open')) { if (then) then(); return; }
tidy();
closing = true;
try { if (editor && editor.drawer) editor.drawer(false); else s.hidden = true; }
finally { closing = false; }
if (then) then();
}
function close() {
if (!els) return;
anchor = null; want = null;
hide(null);
}
function closed() {
if (closing || !els || !els.sheet.classList.contains('open')) return;
anchor = null; want = null;
tidy();
}
function words() {
if (els) return els.field.value;
try { return sessionStorage.getItem(WORDS_KEY) || ''; } catch (e) { return ''; }
}
function forget() {
var had = words();
try { sessionStorage.removeItem(WORDS_KEY); } catch (e) {}
if (els) { els.field.value = ''; if (isOpen()) refresh(); }
return had;
}
function restore(w) {
if (!w) return;
try { sessionStorage.setItem(WORDS_KEY, w); } catch (e) {}
if (els) { els.field.value = w; if (isOpen()) refresh(); }
}
function go() {
if (!els || !plan || !plan.strokes.length || !anchor) return;
var p = plan, at = { x: anchor.x, y: anchor.y };
anchor = null; want = null;
els.place.hidden = true;
hide(null);
write(p, at);
}
function toHand() {
var s = sheetEl(), url = s && s.getAttribute('data-hand');
if (!url) return;
close();
if (window.SkriblHandOver && window.SkriblHandOver.open(url, again)) return;
window.location.href = url;
}
function resume() {
var q, to = 'skribl.bloob.hand', back = '';
try { back = sessionStorage.getItem(to); sessionStorage.removeItem(to); } catch (e) {}
try { q = new URLSearchParams(window.location.search); } catch (e) { return; }
if (q.get('text') !== '1') return;
q.delete('text');
var rest = q.toString();
try { history.replaceState(history.state, '', window.location.pathname + (rest ? '?' + rest : '') + window.location.hash); }
catch (e) {}
if (back && window.skriblSide) { try { sessionStorage.setItem(to, 'back'); } catch (e) {} window.skriblSide('bloob'); return; }
again();
}
function again() {
if (handCount() > 0) { readPrefs(); state.style = 'yours'; keepPrefs(); }
setTimeout(function () {
var b = document.querySelector('#shapeSeg [data-shape="text"]');
if (b) b.click();
}, 0);
}
window.SkriblText = {
STYLES: STYLES.slice(), SIZES: SIZES, SPEEDS: SPEEDS.slice(), MAX_CHARS: MAX_CHARS,
SIZE_RANGE: [SIZE_MIN, SIZE_MAX], WEIGHT_RANGE: [WEIGHT_MIN, WEIGHT_MAX],
dials: function () { return { size: state.size, weight: thickness(), own: ownWeight() ? !!state.his.line : state.weight != null }; },
attach: function (hooks) { editor = hooks; resume(); },
place: function (pos) { place(pos); },
press: function (e, pos) { press(e, pos); },
outer: outer,
trail: function () { return trail.join('\n'); },
start: start,
close: close,
closed: closed,
words: words,
forget: forget,
restore: restore,
isOpen: isOpen,
isWriting: function () { return !!job; },
finish: function () { if (job) job.finish(); },
load: load,
plan: function () { return plan; },
anchor: function () { return anchor ? { x: anchor.x, y: anchor.y } : null; },
makePlan: makePlan,
readHand: readHand,
layoutLine: layoutLine, QUOTES: QUOTES,
timed: timeGlyph, PACE: { next: NEXT, word: WORD, line: GAP_LINE },
SPEED_TEXT: SPEED_TEXT, printed: fontGlyph, undelta: undelta, weightOf: weightOf, shareOf: shareOf, urlOf: urlOf, seconds: seconds,
tileSet: tileSet, chips: chips, hands: hands, handCount: handCount,
};
})();

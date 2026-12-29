
(function (global) {
'use strict';
var doc = global.document, MOST = 12e6;
var still = global.matchMedia ? global.matchMedia('(prefers-reduced-motion: reduce)') : { matches: false };
function make(tag, cls, into) { var e = doc.createElement(tag); if (cls) e.className = cls; into.appendChild(e); return e; }
function rgb(c) { return /(\d+)\D+(\d+)\D+(\d+)/.exec(c); }
function card(el, me, tabs, line, o) {
var T = global.SkriblPaperTabs, I = global.SkriblInkLift, name = tabs.classList.contains('skribl-name'), bloob = name ? tabs : tabs.querySelector('[data-side="bloob"]'), stays = o && o.stays || [];
if (!T || !line || tabs._two || name && !I) return;
if (!name) tabs.classList.toggle('is-in', !!(o && o.inside));
var up = 0, want = 0, going = false, B = null, coming = null, seen = false, ran = [false, false], fill, ink, edge, fit = null;
var at = /^(\d+)-(\d+)$/.exec(tabs.getAttribute('data-at'));
tabs._two = { side: function () { return up ? 'bloob' : 'skribl'; }, words: function () { return B; } };
function dress() {
if (name) return ground();
var cs = global.getComputedStyle(el), c = rgb(cs.backgroundColor), line = /rgba?\([^)]+\)/.exec(edge = cs.boxShadow), wide = /0px 0px 0px ([\d.]+)px/.exec(edge), s = tabs.style;
if (!s.getPropertyValue('--tab-fill') && c) s.setProperty('--tab-fill', 'rgb(' + c.slice(1).join(', ') + ')');
c = rgb(global.getComputedStyle(tabs.querySelector('.ms-join')).fill) || [0, 246, 242, 234];
fill = 'rgb(' + [c[1], c[2], c[3]].join(', ') + ')';
ink = T.ink([+c[1], +c[2], +c[3]]);
s.setProperty('--tab-ink', ink);
s.setProperty('--tab-line', line ? line[0] : cs.borderTopColor);
T.cut(tabs, wide ? +wide[1] : 0);
}
function place() {
if (name) return stand();
var on = tabs.offsetParent;
el.style.top = '';
var f = el.getBoundingClientRect(), y = f.top + global.pageYOffset, off = Math.round(y) - y;
if (!on || !f.width) return;
if (Math.abs(off) > .01) el.style.top = off.toFixed(3) + 'px';
var wide = tabs.offsetWidth, room = (f.width - wide) / 2;
el.style.setProperty('--two-room', Math.max(10, Math.floor(room)) + 'px');
el.style.setProperty('--two-wide', wide + 28 + 'px');
tabs.style.transform = room < 10 ? 'scale(' + Math.max(.6, (f.width - 20) / wide).toFixed(3) + ')' : '';
var h = on.getBoundingClientRect(), out = o && o.inside ? 0 : parseFloat(global.getComputedStyle(tabs.querySelector('.ms-line')).strokeWidth) || 1;
tabs.style.left = Math.round(f.left + f.width / 2 - tabs.offsetWidth / 2) - h.left - on.clientLeft + on.scrollLeft + 'px';
tabs.style.top = f.top + off - tabs.offsetHeight - out - h.top - on.clientTop + on.scrollTop + 'px';
}
function show() {
if ((name || tabs.hidden) && el.classList.contains('is-wrapped')) return;
var first = tabs.hidden || name && !tabs.classList.contains('is-placed');
tabs.hidden = false;
if (first || edge !== global.getComputedStyle(el).boxShadow) dress();
place();
}
function ask() {
return coming || (coming = Promise.all([global.fetch(tabs.getAttribute('data-skribl-two'), { credentials: 'same-origin' }), o && o.need && o.need()]).then(function (r) {
r = r[0];
if (r.ok) return r.json();
return r.status === 404 ? { not: 'There’s nothing on the back anymore.' } : Promise.reject();
}).catch(function () { coming = null; return { not: 'The words didn’t reach us. Check your connection and try again.' }; }));
}
function lay(d) {
var t = tabs.querySelector('template').content.cloneNode(true), box = t.querySelector('.is-words'), row = t.querySelector('.skribl-inline-line');
var view = box.querySelector('.skribl-words-view'), page = box.querySelector('.skribl-words-page'), press = box.querySelector('.skribl-words-play'), W = global.SkriblBloobWatch, L = d.as && W ? W.lay(d.as, .11) : null;
B = { box: box, row: row, view: view, not: !!d.not, player: null, laid: L, as: d.as, text: d.text };
box.hidden = row.hidden = true;
box.querySelector('.bw-said').textContent = d.text || d.not;
if (name) box.style.background = fill;
el.appendChild(box);
line.parentNode.insertBefore(row, line.nextSibling);
box.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') e.stopPropagation(); });
['skribl:ended', 'skribl:mark'].forEach(function (k) { box.addEventListener(k, function (e) { e.stopPropagation(); }); });
if (!L) {
page.textContent = '';
box.classList.add('is-plain-words');
press.hidden = true;
make('p', 'bw-plain', page).textContent = d.text || d.not;
page.lastChild.style.color = ink;
box.addEventListener('click', function (e) { e.stopPropagation(); });
return;
}
var w = L.page[0], S = [];
page.style.aspectRatio = w + ' / ' + L.tall;
box.classList.toggle('is-whole', L.tall <= L.page[1] + .5);
lines(d.text, L, page.querySelector('.skribl-words-lines'));
L.strokes.forEach(function (s) { s.pts.forEach(function (p, i) { S.push({ x: p.x, y: p.y, t: p.t, color: s.color, size: p.size, start: !i }); }); });
box._line = row;
box.setAttribute('data-skribl-line', JSON.stringify({ play: L.ms, drawn: L.ms, speed: 1, sound: false, wrote: true }));
var sharp = el.clientWidth / w * Math.min(3, global.devicePixelRatio || 1);
box.hidden = false;
B.player = global.SkriblInline.attach(box, { version: 2, playbackMode: 'replay', pauseMode: 'keep', playSpeed: 1, canvasSize: { cssWidth: w, cssHeight: L.tall }, background: name ? null : { color: fill }, frames: [{ strokes: S }] },
{ dpr: Math.max(.5, Math.min(Math.max(1, sharp), Math.sqrt(MOST / (w * L.tall)))) });
box.hidden = true;
if (B.player) { B.player.ground = me.ground; B.player.back = me; me.back = B.player; }
var had = false;
function chosen() { var s = global.getSelection(); return !s.isCollapsed && box.contains(s.anchorNode); }
box.addEventListener('pointerdown', function () { had = chosen(); }, true);
box.addEventListener('click', function (e) {
if (!e.detail || !had && !chosen()) return;
e.stopPropagation(); e.preventDefault();
if (had) global.getSelection().removeAllRanges();
}, true);
['wheel', 'touchmove'].forEach(function (k) { view.addEventListener(k, function () { B.hand = true; }, { passive: true }); });
new global.MutationObserver(function () {
var on = box.classList.contains('is-playing');
press.textContent = on ? 'Pause' : 'Write it out';
if (on || box.classList.contains('is-paused')) dark();
if (on) follow();
}).observe(box, { attributes: true, attributeFilter: ['class'] });
}
function lines(text, L, into) {
var w = L.page[0], at = [];
function span(cls, s, x, r, more) {
var e = make('span', cls, into);
e.textContent = s;
e.style.cssText = 'left:' + x / w * 100 + '%;top:' + r.y / L.tall * 100 + '%;font-size:' + L.cap / .7 / w * 100 + 'cqw' + more;
return e;
}
L.lines.forEach(function (r) {
var e = span('skribl-words-line', text.slice(r.at[0], r.at[1]), r.x, r, '');
e._at = r.at[0]; e._wide = r.wide;
at.push(e);
r.type.forEach(function (q) { span('skribl-words-type', q[0], r.x + q[1] / 1000 * L.cap, r, ';color:' + L.ink)._from = r.from; });
});
function where(n, o) { n = n && (n.nodeType === 3 ? n.parentNode : n); return n && n._at != null ? n._at + o : null; }
into.addEventListener('copy', function (e) {
var s = global.getSelection(), i = where(s.anchorNode, s.anchorOffset), j = where(s.focusNode, s.focusOffset);
if (i == null || j == null || i === j || !e.clipboardData) return;
e.clipboardData.setData('text/plain', text.slice(Math.min(i, j), Math.max(i, j)));
e.preventDefault();
});
fit = function () {
var k = into.clientWidth / w;
at.forEach(function (e) { e.style.transform = ''; });
at.map(function (e) { return e.offsetWidth; }).forEach(function (r, i) { if (r && at[i]._wide) at[i].style.transform = 'translateY(-1em) scaleX(' + (at[i]._wide * k / r).toFixed(4) + ')'; });
};
}
function light(i, j) {
var page = B.view.firstElementChild, L = B.laid, all = page.getBoundingClientRect(), at = [];
if (L) at = global.SkriblBloobWatch.spot(B.as, B.text, i, j).map(function (q) { return [q.x - .13 * L.cap, q.y - 1.4 * L.cap, q.wide + .26 * L.cap, 1.95 * L.cap].map(function (v, k) { return v / (k % 2 ? L.tall : L.page[0]); }); });
else {
var r = doc.createRange(), n = page.lastChild.firstChild;
r.setStart(n, Math.min(i, n.length)); r.setEnd(n, Math.min(j, n.length));
at = i < j ? [].map.call(r.getClientRects(), function (c) { return [(c.left - all.left) / all.width, (c.top - all.top) / all.height, c.width / all.width, c.height / all.height]; }) : [];
}
at.forEach(function (q) {
var m = make('i', 'skribl-words-lit', page);
['left', 'top', 'width', 'height'].forEach(function (n, k) { m.style[n] = (q[k] * 100).toFixed(3) + '%'; });
});
if (at[0]) B.view.scrollTop = at[0][1] * page.offsetHeight - B.view.clientHeight / 3;
}
function dark() { [].forEach.call(B.view.querySelectorAll('.skribl-words-lit'), function (e) { e.remove(); }); }
function follow() {
var L = B.laid, v = B.view, types = B.box.querySelectorAll('.skribl-words-type');
B.hand = false;
if (B.player.playhead().ms < 100 * B.player.rate()) v.scrollTop = 0;
if (B.follow) return;
B.follow = true;
global.requestAnimationFrame(function go() {
var on = B.box.classList.contains('is-playing'), at = B.player.playhead().ms, k = v.firstElementChild.clientWidth / L.page[0], n = 0, i;
for (i = 0; i < types.length; i++) types[i].style.visibility = on && types[i]._from > at ? 'hidden' : '';
if (!on) { B.follow = false; return; }
global.requestAnimationFrame(go);
if (B.hand) return;
for (i = 0; i < L.lines.length && L.lines[i].from <= at; i++) n = i;
var r = L.lines[n], room = v.clientHeight, foot = (r.y + 1.9 * L.cap) * k, top = (r.y - 1.9 * L.cap) * k, y = v.scrollTop, to = top < y ? top : foot > y + room ? foot - room : y;
to = Math.max(0, Math.min(v.scrollHeight - room, to));
v.scrollTop = still.matches || Math.abs(to - y) < 1 ? to : y + (to - y) * (1 - Math.pow(.84, Math.max(1, B.player.rate())));
});
}
function turn(k) {
want = k;
if (going || up === k) return;
going = true;
var slow = global.setTimeout(function () { bloob.setAttribute('aria-busy', 'true'); }, 200);
(k && !B ? ask() : Promise.resolve()).then(function (d) { return name && k ? lines().then(function () { return d; }) : d; }).then(function (d) {
global.clearTimeout(slow);
bloob.removeAttribute('aria-busy');
if (d) lay(d);
if (want !== k) { going = false; if (want !== up) turn(want); return; }
var from = k ? me : B.player, to = k ? B.player : me, write;
ran[1 - k] = !!from && from.state().state === 'playing';
if (from) from.pause();
write = !!to && !still.matches && (k && name ? false : k && !B.been ? seen : ran[k]);
B.box.hidden = false;
if (name && k) el.classList.add('is-worded');
if (k) {
if (!B.been) { B.view.scrollTop = 0; if (write) to.seek(0); }
if (fit) fit();
if (!B.been && !B.not && at) light(+at[1], +at[2]);
B.been = true;
}
lineTo(k);
function done() {
going = false; up = k;
if (name) tabs.setAttribute('aria-label', said + (k ? '. Skribl, the drawing' : '. Bloob, its words')); else T.set(tabs, k);
reach(k);
if (!k) {
el.classList.remove('is-worded');
B.box.hidden = true;
if (B.not) { B.box.remove(); B.row.remove(); B = fit = coming = null; }
}
if (want !== k) { turn(want); return; }
if (write) to.play();
el.dispatchEvent(new CustomEvent('skribl:turned', { bubbles: true, detail: { side: k ? 'bloob' : 'skribl' } }));
}
if (name) raise(k, done);
else T.glide({ tabs: tabs, frame: el, sides: [el.querySelector('canvas') || el.firstElementChild, B.box], still: still.matches }, up, k, done);
});
}
var said = tabs.getAttribute('data-say') || '', lift = null, put = (tabs.getAttribute('data-place') || '').split(' ').map(Number), paper = null, away = false, room = 0, over = 0;
function ground() {
var c = tabs.style.getPropertyValue('--tab-fill') || global.getComputedStyle(el).backgroundColor;
paper = I.rgba(c); fill = 'rgb(' + paper.slice(0, 3).join(', ') + ')'; ink = T.ink(paper.slice(0, 3)); edge = global.getComputedStyle(el).boxShadow;
shade();
}
function shade() {
if (!paper) return;
var q = over ? null : under(), g = q ? q.ground : paper, c = tabs.classList, dark = q ? q.dark : I.night(fill);
c.toggle('on-dark', dark);
tabs.style.setProperty('--name-edge', 'rgb(' + g.slice(0, 3).map(Math.round).join() + ')');
}
function lum(d, i) { return [0.2126, 0.7152, 0.0722].reduce(function (t, w, n) { var v = d[i + n] / 255; return t + w * (v <= 0.04045 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4)); }, 0); }
function under() {
var p = me.now && me.now().picture, f, a, e, c, d, i, l = [], W, m, k;
if (!p) return null;
try {
f = el.getBoundingClientRect(); a = tabs.getBoundingClientRect(); e = doc.createElement('canvas'); e.width = 24; e.height = 12; W = p.w / f.width;
c = e.getContext('2d', { willReadFrequently: true }); c.fillStyle = fill; c.fillRect(0, 0, 24, 12);
c.drawImage(p.of, p.x + (a.left - f.left) * W, p.y + (a.top - f.top) * W, a.width * W, a.height * W, 0, 0, 24, 12);
d = c.getImageData(0, 0, 24, 12).data;
for (i = 0; i < d.length; i += 4) l.push([lum(d, i), d[i], d[i + 1], d[i + 2]]);
l.sort(function (x, y) { return x[0] - y[0]; }); m = l[l.length >> 1];
k = (Math.max(m[0], 0.0929) + 0.05) / (Math.min(m[0], 0.0929) + 0.05) < (0.708) / (m[0] + 0.05);
c = k ? 0.62 : 1;
return { dark: k, ground: [1, 2, 3].map(function (n) { return k ? m[n] * c : m[n] + (paper[n - 1] - m[n]) * 0.5; }) };
} catch (x) { return null; }
}
function stand() {
var on = tabs.offsetParent, f = el.getBoundingClientRect();
if (!on || !f.width) return;
var cap = Math.max(14.5, Math.min(26, f.width * 0.0445)), w = tabs.getAttribute('data-wide') * cap / 73.44, h = tabs.getAttribute('data-high') * cap / 73.44, s = tabs.style;
if (w > f.width * 0.46) { h *= f.width * 0.46 / w; w = f.width * 0.46; }
s.width = w.toFixed(1) + 'px'; s.height = h.toFixed(1) + 'px';
var W = tabs.offsetWidth, H = tabs.offsetHeight, x = f.width - W - 3, y = f.height - H - 2, r = on.getBoundingClientRect();
if (put.length > 1) { x = Math.max(0, Math.min(f.width - W, put[0] * f.width - W / 2)); y = Math.max(0, Math.min(f.height - H, put[1] * f.height - H / 2)); }
s.left = f.left + x - r.left - on.clientLeft + on.scrollLeft + 'px'; s.top = f.top + y - r.top - on.clientTop + on.scrollTop + 'px';
var low = y + H > f.height - 58, left = x + W / 2 < f.width / 2;
el.classList.toggle('name-left', low && left);
if (room !== (low ? W : 0)) el.style.setProperty('--name-room', (room = low ? left ? x + W - 4 : f.width - x - 4 : 0) + 'px');
el.style.setProperty('--name-high', H + 'px');
tabs.classList.add('is-placed');
clear();
}
var host = null;
function clear() {
var st = el.classList.contains('is-immersive') && el.closest('.skribl-post-stage'), bar = st && st.querySelector('.player-bar'), up_ = 0, a, b;
if (st && st !== host) { host = st; new global.MutationObserver(clear).observe(st, { attributes: true, attributeFilter: ['class'] }); }
if (bar && !st.classList.contains('chrome-asleep') && bar.getClientRects().length) {
b = (bar.querySelector('.player-progress:not([hidden])') || bar).getBoundingClientRect(); a = el.getBoundingClientRect();
up_ = Math.min(0, b.top - 6 - (a.bottom - 2));
if (put.length > 1) up_ = Math.min(0, b.top - 6 - (a.top + parseFloat(tabs.style.top) - parseFloat(el.offsetTop) + tabs.offsetHeight));
}
tabs.style.transform = up_ ? 'translateY(' + up_.toFixed(1) + 'px)' : '';
}
function lines() {
if (!me.load) return Promise.resolve();
return Promise.race([me.load(), new Promise(function (ok) { global.setTimeout(ok, 2600); })]);
}
function strokes(q) {
var out = [], s = null, n = Math.min(q.strokes.length, q.upto), i, p;
for (i = 0; i < n; i++) {
p = q.strokes[i];
if (p.start || !i) { s = p.erase || p.pen === 'water' ? null : { color: p.color, grain: !!p.pen, t0: p.t, pts: [] }; if (s) out.push(s); }
if (s) { s.pts.push(p); s.t1 = p.t; }
}
return out;
}
function own(size) {
var f = el.getBoundingClientRect(), k = size[0] / f.width, out = [];
[].forEach.call(tabs.querySelectorAll('svg > path'), function (e) {
var m = e.getScreenCTM(), n = Math.max(2, Math.round(e.getTotalLength() / 6)), pts = [], i, p;
for (i = 0; i <= n; i++) { p = e.getPointAtLength(e.getTotalLength() * i / n).matrixTransform(m); pts.push({ x: (p.x - f.left) * k, y: (p.y - f.top) * k, size: parseFloat(e.getAttribute('stroke-width')) * m.a * k }); }
out.push({ color: I.night(fill) ? '#d9ccff' : '#5d3ce0', pts: pts });
});
return out;
}
function raise(k, done) {
var q = me.now ? me.now() : { strokes: [], upto: 0 }, L = B.laid, size = L ? L.page : q.size, was = B.box.querySelector('.skribl-words-trace'), dpr = Math.min(3, global.devicePixelRatio || 1);
if (k) {
if (was) was.remove();
if (size) { was = I.breath(q.picture, size, fill, el.clientWidth * Math.min(2, dpr)); was.className = 'skribl-words-trace'; was.style.opacity = was.alpha; B.box.insertBefore(was, B.box.firstChild); }
}
if (!L || still.matches || !size) return fade(k, done);
lift = lifter(q);
lift.to(k, function () { over = k; shade(); done(); });
}
function fade(k, done) {
over = k; shade();
if (!B.box.animate) return done();
B.box.animate([{ opacity: k ? 0 : 1 }, { opacity: k ? 1 : 0 }], { duration: 260, easing: 'ease' }).onfinish = done;
}
function edged() {
var v = tabs.querySelector('svg'), g = doc.createElementNS(v.namespaceURI, 'g');
g.setAttribute('class', 'edge');
[].forEach.call(v.children, function (e) { e = e.cloneNode(); e.setAttribute('stroke-width', +e.getAttribute('stroke-width') + 13); g.appendChild(e); });
v.insertBefore(g, v.firstChild);
}
function signing() {
var on = el.classList.contains('is-playing') && !up, s;
if (on === away || me.state().kind === 'flip' || tabs.hasAttribute('data-always')) return;
away = on;
tabs.classList.toggle('is-away', on);
if (on) return;
s = me.state();
shade();
write(s.elapsedMs >= s.totalMs ? 900 : 360);
if (s.elapsedMs >= s.totalMs) global.setTimeout(stir, 1500);
}
var stirred = false;
function stir() {
if (stirred || over || up || going || away || still.matches || !B || !B.laid || !me.now || el.classList.contains('is-playing') || !el.isConnected) return;
stirred = true;
lifter(me.now()).stir();
}
function lifter(q) {
var L = B.laid, size = L.page;
return I.make({ box: el, size: size, ground: fill, picture: q.picture, lines: strokes(q), source: own(size), words: L, top: B.view.firstElementChild.clientWidth ? B.view.scrollTop / (B.view.firstElementChild.clientWidth / L.page[0]) : 0, pace: B.as.pace,
on: function (s) { var d = s > 0.14 ? 1 : 0; if (d !== over) { over = d; shade(); } } });
}
function write(ms) {
var all = [].slice.call(tabs.querySelectorAll('svg > path')), L = all.map(function (e) { return e.getTotalLength(); }), T0 = 0, sum = L.reduce(function (a, b) { return a + b; }, 0) || 1;
if (still.matches || !tabs.animate) return;
var g = tabs.querySelector('.edge');
g.animate([{ opacity: 0 }, { opacity: 1 }], { duration: ms, easing: 'ease-in' });
all.forEach(function (e, i) {
var d = Math.max(20, ms * L[i] / sum), l = L[i] + 1;
e.style.strokeDasharray = l + ' ' + (l + 20);
e.animate([{ strokeDashoffset: l + 8 }, { strokeDashoffset: 0 }], { duration: d, delay: T0, fill: 'backwards', easing: 'linear' }).onfinish = function () { e.style.strokeDasharray = ''; };
T0 += d;
});
}
function lineTo(k) {
var a = k ? line : B.row, b = k ? B.row : line, to = k ? B.player : me;
if (!a.classList.contains('is-waiting')) { if (to) to.open(); else b.classList.remove('is-waiting'); }
a.hidden = true; b.hidden = false;
if (!still.matches && b.animate) b.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 240, easing: 'ease-out' });
}
var kept = {};
function reach(k) {
[].forEach.call(el.children, function (c) { if (c !== B.box && stays.indexOf(c) < 0) c.inert = !!k; });
['role', 'tabindex', 'aria-label'].forEach(function (n) {
if (k) { kept[n] = el.getAttribute(n); el.removeAttribute(n); } else if (kept[n] != null) el.setAttribute(n, kept[n]);
});
}
me.up = function () { return up ? B.player : me; };
if (!name) me.ground = function () { var c = global.getComputedStyle(doc.body).backgroundColor; return /, 0\)$|^transparent$/.test(c) ? null : c; };
tabs.addEventListener('pointerdown', function (e) { if (!B && bloob.contains(e.target)) ask(); }, { passive: true });
global.addEventListener('pointerdown', function (e) { if (tabs.contains(e.target) && tabs.closest('.chrome-asleep')) e.stopPropagation(); }, true);
tabs.addEventListener('click', function (e) {
if (name) { e.stopPropagation(); return turn(want ? 0 : 1); }
var b = e.target.closest && e.target.closest('.mode-side');
if (b) turn(b === bloob ? 1 : 0);
});
if (name) {
tabs.addEventListener('pointerdown', function () { if (me.load) me.load(); }, { passive: true });
edged();
tabs.addEventListener('skribl:name', function (e) {
var m = e.detail, v = tabs.querySelector('svg');
v.textContent = ''; v.setAttribute('viewBox', m.box);
m.d.forEach(function (p) { var n = doc.createElementNS(v.namespaceURI, 'path'); n.setAttribute('d', p[0]); n.setAttribute('stroke-width', p[1]); v.appendChild(n); });
tabs.setAttribute('data-wide', m.wide); tabs.setAttribute('data-high', m.high);
edged(); stand(); shade(); if (!m.still) write(1000);
});
var pic = el.querySelector('.skribl-inline-poster');
if (pic) pic.addEventListener('load', shade);
}
function watched() {
show();
if (name) signing();
if (seen || !el.classList.contains('is-playing')) return;
seen = true;
global.setTimeout(function () { if (!B) ask(); }, 700);
}
watched();
if (at && !tabs.hidden) turn(1);
new global.MutationObserver(watched).observe(el, { attributes: true, attributeFilter: ['class'] });
el.addEventListener('transitionend', function (e) { if (e.target === el) show(); });
if (global.ResizeObserver) { var ro = new global.ResizeObserver(show); ro.observe(el); ro.observe(el.parentNode); }
function again() { if (!tabs.hidden) { dress(); place(); } }
global.addEventListener('resize', again);
new global.MutationObserver(again).observe(doc.documentElement, { attributes: true, attributeFilter: ['data-theme', 'class'] });
}
global.SkriblTwoSides = { card: card };
})(window);

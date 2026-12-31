
(function (global) {
'use strict';
var doc = global.document, MOST = 12e6;
var still = global.matchMedia ? global.matchMedia('(prefers-reduced-motion: reduce)') : { matches: false };
function make(tag, cls, into) { var e = doc.createElement(tag); if (cls) e.className = cls; into.appendChild(e); return e; }
function rgb(c) { return /(\d+)\D+(\d+)\D+(\d+)/.exec(c); }
function card(el, me, tabs, line, o) {
var T = global.SkriblPaperTabs, named = tabs.hasAttribute('data-skribl-name'), bloob = named ? tabs : tabs.querySelector('[data-side="bloob"]'), stays = o && o.stays || [];
if (!T || !line || tabs._two || named && !global.SkriblSignedName) return;
if (!named) tabs.classList.toggle('is-in', !!(o && o.inside));
var single = false, up = 0, want = 0, going = false, B = null, coming = null, seen = false, ran = [false, false], fill, ink, edge, fit = null;
var at = /^(\d+)-(\d+)$/.exec(tabs.getAttribute('data-at'));
tabs._two = { side: function () { return up ? 'bloob' : 'skribl'; }, words: function () { return B; },
by: function (s) { if (!B || !B.laid) return false; if (!going) { going = true; B.box.hidden = false; if (fit) fit(); B.been = true; write = false; } want = 1; N.by(s, landed); return true; },
on: function () { want = 1; N.turn(1, landed); },
back: function () { if (!going && !up) return; N.drop(); want = 0; going = false; if (up) { up = 0; N.say(0); reach(0); } B.box.hidden = true; } };
var N = named && global.SkriblSignedName.on({ el: el, me: me, name: tabs, side: function () { return up; }, busy: function () { return going; }, words: function () { return B; }, go: function () { turn(1); }, bring: function () {
return B ? Promise.resolve(B) : ask().then(function (d) { if (!B && !d.not) lay(d); return B; });
} });
function dress() {
if (N) { fill = N.dress(); ink = T.ink(fill); fill = 'rgb(' + fill.join(', ') + ')'; edge = global.getComputedStyle(el).boxShadow; return; }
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
if (N) return N.place();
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
if (tabs.hidden && el.classList.contains('is-wrapped')) return;
var first = tabs.hidden;
tabs.hidden = false;
if (first || edge !== global.getComputedStyle(el).boxShadow) dress();
place();
}
function ask() {
return coming || (coming = Promise.all([global.fetch(tabs.getAttribute(named ? 'data-skribl-name' : 'data-skribl-two'), { credentials: 'same-origin' }), o && o.need && o.need()]).then(function (r) {
r = r[0];
if (r.ok) return N ? r.json().then(N.comes) : r.json();
return r.status === 404 ? { not: 'There’s nothing on the back anymore.' } : Promise.reject();
}).catch(function () { coming = null; return { not: 'The words didn’t reach us. Check your connection and try again.' }; }));
}
function lay(d) {
var t = tabs.querySelector('template').content.cloneNode(true), box = t.querySelector('.is-words'), row = t.querySelector('.skribl-inline-line');
var view = box.querySelector('.skribl-words-view'), page = box.querySelector('.skribl-words-page'), press = box.querySelector('.skribl-words-play'), W = global.SkriblBloobWatch, L = d.as && W ? W.lay(d.as, .11) : null, own = N && N.laid(L);
B = { box: box, row: row, view: view, not: !!d.not, player: null, laid: L, as: d.as, text: d.text };
box.hidden = row.hidden = true;
box.querySelector('.bw-said').textContent = d.text || d.not;
if (N) box.style.background = fill;
el.appendChild(box);
line.parentNode.insertBefore(row, line.nextSibling);
box.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') e.stopPropagation(); });
['skribl:ended', 'skribl:mark'].forEach(function (k) { box.addEventListener(k, function (e) { e.stopPropagation(); }); });
if (!L) {
page.textContent = '';
box.classList.add('is-plain-words');
press.hidden = true;
make('p', 'bw-plain', page).textContent = d.text || d.not;
page.lastChild.style.color = own || ink;
box.addEventListener('click', function (e) { e.stopPropagation(); });
return;
}
var w = L.page[0], S = [];
page.style.aspectRatio = w + ' / ' + L.tall;
box.classList.toggle('is-whole', L.tall <= L.page[1] + .5);
lines(d.text, L, page.querySelector('.skribl-words-lines'));
L.strokes.forEach(function (s) { s.pts.forEach(function (p, i) { S.push({ x: p.x, y: p.y, t: p.t, color: s.color, size: p.size, start: !i }); }); });
if (N && N.one(tabs._two, line)) { single = true; box.addEventListener('click', function (e) { if (e.detail && !chosen() && !had) { e.stopPropagation(); e.preventDefault(); tabs._two.by('from'); tabs._two.on(); } }, true); }
box._line = row;
box.setAttribute('data-skribl-line', JSON.stringify({ play: L.ms, drawn: L.ms, speed: 1, sound: false, wrote: true }));
var sharp = el.clientWidth / w * Math.min(3, global.devicePixelRatio || 1);
box.hidden = false;
B.player = global.SkriblInline.attach(box, { version: 2, playbackMode: 'replay', pauseMode: 'keep', playSpeed: 1, canvasSize: { cssWidth: w, cssHeight: L.tall }, background: N ? null : { color: fill }, frames: [{ strokes: S }] },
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
var write = false;
function turn(k) {
want = k;
if (N && N.flying()) return N.turn(k, landed);
if (going || up === k) return;
going = true;
var slow = global.setTimeout(function () { bloob.setAttribute('aria-busy', 'true'); }, 200);
Promise.all([k && !B ? ask() : null, k && N && N.ready()]).then(function (d) {
d = d[0];
global.clearTimeout(slow);
bloob.removeAttribute('aria-busy');
if (d && !B) lay(d);
if (want !== k) { going = false; if (want !== up) turn(want); return; }
var from = k ? me : B.player, to = k ? B.player : me;
ran[1 - k] = !!from && from.state().state === 'playing';
if (from) from.pause();
write = !!to && !still.matches && (k && N ? false : k && !B.been ? seen : ran[k]);
B.box.hidden = false;
if (k) {
if (!B.been) { B.view.scrollTop = 0; if (write) to.seek(0); }
if (fit) fit();
if (!B.been && !B.not && at) light(+at[1], +at[2]);
B.been = true;
}
lineTo(k);
if (N) N.turn(k, landed);
else T.glide({ tabs: tabs, frame: el, sides: [el.querySelector('canvas') || el.firstElementChild, B.box], still: still.matches }, up, k, function () { landed(k); });
});
}
function landed(k) {
var back = up === k;
going = false; up = k;
if (N) N.say(k); else T.set(tabs, k);
if (back) { lineTo(k); write = ran[k] && !still.matches; } else reach(k);
if (!k) {
B.box.hidden = true;
if (B.not) { B.box.remove(); B.row.remove(); B = fit = coming = null; }
}
if (want !== k) { turn(want); return; }
if (write) (k ? B.player : me).play();
if (!back) el.dispatchEvent(new CustomEvent('skribl:turned', { bubbles: true, detail: { side: k ? 'bloob' : 'skribl' } }));
}
function says(l) { return l.querySelector('.skribl-inline-say') || l.querySelector('#playerLine') || l; }
function lineTo(k) {
if (single) return;
var a = k ? line : B.row, b = k ? B.row : line, to = k ? B.player : me, tall = says(a).getBoundingClientRect().height;
if (!a.classList.contains('is-waiting')) { if (to) to.open(); else b.classList.remove('is-waiting'); }
if (tall) says(b).style.minHeight = tall.toFixed(2) + 'px';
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
if (N) me.ground = N.ground(me.ground); else me.ground = function () { var c = global.getComputedStyle(doc.body).backgroundColor; return /, 0\)$|^transparent$/.test(c) ? null : c; };
tabs.addEventListener('pointerdown', function (e) { if (!B && bloob.contains(e.target)) ask(); }, { passive: true });
global.addEventListener('pointerdown', function (e) { if (tabs.contains(e.target) && tabs.closest('.chrome-asleep')) e.stopPropagation(); }, true);
tabs.addEventListener('click', function (e) {
if (N) return turn(want ? 0 : 1);
var b = e.target.closest && e.target.closest('.mode-side');
if (b) turn(b === bloob ? 1 : 0);
});
function watched() {
show();
if (N && !tabs.hidden) N.watch();
if (seen || !el.classList.contains('is-playing')) return;
seen = true;
global.setTimeout(function () { if (!B) ask().then(function (d) { if (N && N.goes() && !B && !d.not) lay(d); }); }, 700);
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

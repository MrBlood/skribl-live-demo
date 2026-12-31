
(function (global) {
'use strict';
var doc = global.document;
function mmss(ms) {
if (!(ms > 0)) return '0:00';
var t = Math.round(ms / 1000);
return Math.floor(t / 60) + ':' + ('0' + (t % 60)).slice(-2);
}
function svg(paths, fill) {
return '<svg viewBox="0 0 24 24" aria-hidden="true" fill="' + (fill || 'none')
+ '" stroke="' + (fill ? 'none' : 'currentColor')
+ '" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
+ paths + '</svg>';
}
var ICON = {
restart: svg('<path d="M3 12a9 9 0 1 0 3-6.7L3 8"/><path d="M3 3v5h5"/>'),
play: svg('<path d="M8 5v14l11-7z"/>', 'currentColor'),
pause: svg('<rect x="6" y="5" width="4" height="14" rx="1"/>'
+ '<rect x="14" y="5" width="4" height="14" rx="1"/>', 'currentColor'),
loop: svg('<path d="M12 12c-2-2.67-4-4-6-4a4 4 0 1 0 0 8c2 0 4-1.33 6-4Zm0 0c2 2.67 4 4 6 4a4 4 0 0 0 0-8c-2 0-4 1.33-6 4Z"/>'),
sound: svg('<path d="M11 5 6 9H2v6h4l5 4z"/><path d="M15.5 8.5a5 5 0 0 1 0 7"/>'
+ '<path d="M19 5a9 9 0 0 1 0 14"/>'),
muted: svg('<path d="M11 5 6 9H2v6h4l5 4z"/><path d="m16 9 5 6"/><path d="m21 9-5 6"/>'),
full: svg('<path d="M8 3H5a2 2 0 0 0-2 2v3"/><path d="M16 3h3a2 2 0 0 1 2 2v3"/>'
+ '<path d="M8 21H5a2 2 0 0 1-2-2v-3"/><path d="M16 21h3a2 2 0 0 0 2-2v-3"/>'),
exit: svg('<path d="M8 8H5a2 2 0 0 1-2-2V3"/><path d="M16 8h3a2 2 0 0 0 2-2V3"/>'
+ '<path d="M8 16H5a2 2 0 0 0-2 2v3"/><path d="M16 16h3a2 2 0 0 1 2 2v3"/>')
};
function btn(cls, label, html) {
var b = doc.createElement('button');
b.type = 'button';
b.className = 'skfull-btn ' + cls;
b.setAttribute('aria-label', label);
b.title = label;
b.innerHTML = html;
return b;
}
function setHTML(el, html) {
if (el._skHTML === html) return;
el._skHTML = html;
el.innerHTML = html;
}
function setText(el, txt) { if (el.textContent !== txt) el.textContent = txt; }
function attr(el, name, val) {
if (el.getAttribute(name) !== val) el.setAttribute(name, val);
}
function title(el, txt) {
if (el._skTitle === txt) return;
el._skTitle = txt;
if (el.hasAttribute('data-tip')) el.setAttribute('data-tip', txt);
else el.title = txt;
}
function label(el, txt) { title(el, txt); attr(el, 'aria-label', txt); }
function listed(pl) {
var box = pl && pl.el;
if (!box) return null;
if (box._skSound === undefined) {
var info = null;
try { info = JSON.parse(box.getAttribute('data-skribl-line') || 'null'); } catch (e) { info = null; }
box._skSound = info && typeof info.sound === 'boolean' ? info.sound : null;
}
return box._skSound;
}
function attach(wrap, opts) {
opts = opts || {};
if (opts.variant !== 'skfull-card') return band(wrap, opts);
var getPlayer = opts.player || function () { return null; };
var want = opts.controls || ['play', 'loop', 'mute', 'full'];
var bar = doc.createElement('div');
bar.className = 'skfull' + (opts.variant ? ' ' + opts.variant : '');
var track = doc.createElement('div');
track.className = 'skfull-track';
track.setAttribute('aria-label', 'Scrub');
var fill = doc.createElement('div');
fill.className = 'skfull-fill';
track.appendChild(fill);
var dur = doc.createElement('span');
dur.className = 'skfull-time skfull-dur';
dur.textContent = '0:00';
var row = doc.createElement('div');
row.className = 'skfull-row';
var made = {};
made.play = btn('skfull-play', 'Play', ICON.play);
made.loop = btn('skfull-loop', 'Loop', ICON.loop);
made.mute = btn('skfull-mute', 'Mute', ICON.sound);
made.full = btn('skfull-full', 'Full screen', ICON.full);
var bPlay = made.play, bLoop = made.loop;
var bMute = made.mute;
for (var i = 0; i < want.length; i++) {
if (made[want[i]]) row.appendChild(made[want[i]]);
}
row.appendChild(track);
row.appendChild(dur);
bar.appendChild(row);
wrap.appendChild(bar);
function player() { return getPlayer(); }
var S = global.SkriblSmartFade;
var smart = smartFade();
function smartFade() {
var box = null, cv = null, img = null, cols = null, from = '', asked = false, ro = null, mo = null, unwatch = null,
on = false, was;
function off() { bar.classList.remove('is-smart'); }
function ground(pl) {
if (!S) return null;
return cv && !cv.hidden ? S.foot(cv) : S.medians(pl.read(0.01, 0.875, 0.98, 0.115, 96, 12));
}
function area(pl) {
var b = box.getBoundingClientRect(), cs = getComputedStyle(box), bw = parseFloat(cs.borderBottomWidth) || 0,
R = Math.max(0, (parseFloat(cs.borderBottomLeftRadius) || 0) - bw), r, f, rad = 0;
if (cv && !cv.hidden) r = f = cv.getBoundingClientRect();
else if (img && img._d && img.naturalWidth && pl.card) {
var p = img.getBoundingClientRect(), s = p.width / pl.card[0], d = img._d, i = pl.card[2];
r = { left: p.left + (d[0] + i) * s, right: p.left + (d[0] + d[2] - i) * s,
top: p.top + (d[1] + i) * s, bottom: p.top + (d[1] + d[3] - i) * s };
f = { left: p.left + d[0] * s, right: p.left + (d[0] + d[2]) * s };
rad = (pl.card[1] - i) * s;
} else return null;
var x0 = Math.max(r.left, b.left + bw), x1 = Math.min(r.right, b.right - bw), y1 = Math.min(r.bottom, b.bottom - bw);
function round(x, edge) { return Math.abs(x - edge) < 1.5 && Math.abs(y1 - b.bottom + bw) < 1.5 ? Math.max(R, rad) : rad; }
return { left: x0, right: x1, top: Math.max(r.top, b.top + bw), bottom: y1,
rl: round(x0, b.left + bw), rr: round(x1, b.right - bw),
fl: Math.max(f.left, b.left + bw), fr: Math.min(f.right, b.right - bw) };
}
function update() {
var pl = player();
if (!S || !pl || !pl.read || !wrap.isConnected) return off();
if (pl.el !== box) {
box = pl.el; cv = box.querySelector('.skribl-inline-canvas'); img = box.querySelector('.skribl-inline-poster');
cols = null; asked = false;
if (mo) mo.disconnect();
if (cv && global.MutationObserver) {
mo = new MutationObserver(update);
mo.observe(cv, { attributes: true, attributeFilter: ['hidden'] });
}
if (ro) ro.observe(box);
}
var src = cv && !cv.hidden ? 'canvas' : 'card';
if (src !== from) { from = src; cols = null; asked = false; }
if (!cols && !asked) {
asked = true;
cols = ground(pl);
if (cols) asked = false;
else if (src === 'card' && img && !img.naturalWidth) {
img.addEventListener('load', function () { asked = false; update(); }, { once: true });
}
}
if (!cols) return off();
var a = area(pl), b = bar.getBoundingClientRect();
if (!a || !b.width || a.right - a.left < 8) return off();
var n = cols.length, w = a.right - a.left, m = S.ground(box), s = bar.style;
s.setProperty('--fx-l', (a.left - b.left).toFixed(1) + 'px');
s.setProperty('--fx-r', (b.right - a.right).toFixed(1) + 'px');
s.setProperty('--fx-b', Math.max(0, b.bottom - a.bottom).toFixed(1) + 'px');
s.setProperty('--fx-rl', a.rl.toFixed(1) + 'px');
s.setProperty('--fx-rr', a.rr.toFixed(1) + 'px');
s.setProperty('--fade-x', S.gradient(cols));
var need = 0, shown = 0, kids = row.children, gap = parseFloat(getComputedStyle(row).columnGap) || 0;
for (var i = 0; i < kids.length; i++) {
if (!kids[i].getClientRects().length) continue;
need += kids[i] === track ? 48 : kids[i].getBoundingClientRect().width;
shown++;
}
var fits = a.fr - a.fl - 8 >= need + gap * Math.max(0, shown - 1);
s.setProperty('--row-l', fits ? (a.fl - b.left + 4).toFixed(1) + 'px' : '0px');
s.setProperty('--row-r', fits ? (b.right - a.fr + 4).toFixed(1) + 'px' : '0px');
bar.classList.add('is-smart');
function under(x, y) {
if (x < a.left || x > a.right || y < a.top || y > a.bottom) return m;
return cols[Math.max(0, Math.min(n - 1, Math.floor((x - a.left) / w * n)))];
}
var glass = [made.loop, made.mute, made.full, track, dur];
for (var j = 0; j < glass.length; j++) {
if (glass[j] && glass[j].isConnected) S.tone(glass[j], under, false);
}
}
return {
start: function (state) {
if (on && state !== was) { was = state; cols = null; asked = false; update(); }
if (on || !player()) return;
on = true;
was = state;
if (global.ResizeObserver) { ro = new ResizeObserver(update); ro.observe(wrap); }
if (S) unwatch = S.watchTheme(wrap, update);
update();
},
relayout: function () { if (on) update(); },
stop: function () {
if (ro) ro.disconnect();
if (mo) mo.disconnect();
if (unwatch) unwatch();
ro = mo = unwatch = null;
}
};
}
function seekTo(e) {
var pl = player();
if (!pl) return;
var st = pl.state();
if (!st.totalMs) return;
var r = track.getBoundingClientRect();
var f = Math.max(0, Math.min(1, (e.clientX - r.left) / r.width));
pl.seek(st.totalMs * f);
sync();
}
track.addEventListener('click', seekTo);
if (global.SkriblScrub) global.SkriblScrub.attach(track, {
seek: function (f) { var pl = player(), st = pl && pl.state(); if (st && st.totalMs) { pl.seek(st.totalMs * f); sync(); } },
frac: function () { var pl = player(), st = pl && pl.state(); return st && st.totalMs ? Math.min(1, st.elapsedMs / st.totalMs) : 0; }
});
if (made.full) made.full.addEventListener('click', function (e) {
e.stopPropagation();
if (opts.onFull) opts.onFull();
});
bPlay.addEventListener('click', function () {
var pl = player();
if (pl) { pl.toggle(); sync(); }
});
bLoop.addEventListener('click', function () {
var pl = player();
if (!pl) return;
pl.setLoop(!pl.looping());
sync();
});
bMute.addEventListener('click', function () {
var SI = global.SkriblInline;
if (!SI) return;
SI.setSoundOn(!SI.soundOn());
sync();
});
function sync() {
var pl = player();
var st = pl ? pl.state() : null;
if (smart && pl) smart.start(st && st.state);
var playing = !!st && st.state === 'playing';
if (wrap._skPlaying !== playing) {
wrap._skPlaying = playing;
wrap.classList.toggle('is-playing', playing);
}
setHTML(bPlay, playing ? ICON.pause : ICON.play);
label(bPlay, playing ? 'Pause' : 'Play');
var loop = !!(pl && pl.looping());
bLoop.classList.toggle('on', loop);
attr(bLoop, 'aria-pressed', String(loop));
title(bLoop, loop ? 'Repeating' : 'Plays once');
var SI = global.SkriblInline;
var on = !!(SI && SI.soundOn());
var has = st && st.loaded ? !!st.hasAudio : listed(pl) === true;
var silent = st && st.loaded ? !has : listed(pl) === false;
if (bMute.hidden !== silent) {
bMute.hidden = silent;
if (smart) smart.relayout();
}
setHTML(bMute, on ? ICON.sound : ICON.muted);
if (bMute.disabled !== !has) bMute.disabled = !has;
title(bMute, !has ? 'This ' + ((window.SKRIBL_WORDS || {}).piece || 'Skribl') + ' has no sound' : (on ? 'Sound is on' : 'Sound is off'));
attr(bMute, 'aria-label', !has ? 'This ' + ((window.SKRIBL_WORDS || {}).piece || 'Skribl') + ' has no sound' : (on ? 'Mute' : 'Unmute'));
attr(bMute, 'aria-pressed', String(!on));
var total = (st && st.totalMs) || 0;
var el = (st && st.elapsedMs) || 0;
var w = (total ? Math.min(1, el / total) * 100 : 0) + '%';
if (fill.style.width !== w) fill.style.width = w;
setText(dur, playing || el > 0 ? mmss(el) + ' / ' + mmss(total) : mmss(total));
if (global.SkriblScrub) global.SkriblScrub.sync(track, total ? el / total : 0);
else attr(track, 'aria-valuenow', String(Math.round(total ? el / total * 100 : 0)));
if (made.full) {
var big = !!(opts.isFull && opts.isFull());
attr(made.full, 'aria-pressed', String(big));
label(made.full, big ? 'Leave full screen' : 'Full screen');
}
}
var IDLE_MS = 250;
var raf = null, tick = null, hosted = false;
function beat() {
if (wrap) {
if (wrap.isConnected) hosted = true;
else if (hosted) { running(false); if (smart) smart.stop(); return; }
}
sync();
var pl = player();
var st = pl ? pl.state() : null;
if (st && st.state === 'playing') {
tick = null;
raf = global.requestAnimationFrame(beat);
} else {
raf = null;
tick = global.setTimeout(beat, IDLE_MS);
}
}
function running(on) {
if (on) { if (!raf && !tick) beat(); return; }
if (raf) global.cancelAnimationFrame(raf);
if (tick) global.clearTimeout(tick);
raf = null;
tick = null;
}
sync();
return { el: bar, sync: sync, running: running };
}
var CLOSE = svg('<path d="M18 6 6 18"/><path d="m6 6 12 12"/>');
function pbtn(cls, name, html) {
var b = doc.createElement('button');
b.type = 'button';
b.className = 'player-btn' + (cls ? ' ' + cls : '');
b.setAttribute('aria-label', name);
b.innerHTML = html;
return b;
}
function band(wrap, opts) {
var getPlayer = opts.player || function () { return null; };
var getMeta = opts.meta || function () { return null; };
function player() { return getPlayer(); }
var S = global.SkriblSmartFade, RL = global.SkriblReplayLine;
wrap.classList.add('watch-full', 'skfull-host');
var bar = doc.createElement('div');
bar.className = 'player-bar';
bar.hidden = true;
var time = doc.createElement('div');
time.className = 'player-time';
time.setAttribute('aria-hidden', 'true');
var at = doc.createElement('span'), dur = doc.createElement('span');
at.textContent = dur.textContent = '0:00';
time.appendChild(at);
time.appendChild(dur);
var row = doc.createElement('div');
row.className = 'player-controls';
var bRestart = pbtn('', 'Restart', ICON.restart), bPlay = pbtn('primary', 'Play', ICON.play),
bLoop = pbtn('active', 'Loop', ICON.loop), bMute = pbtn('', 'Mute', ICON.sound),
bFull = pbtn('', 'Leave full screen', ICON.full);
bLoop.setAttribute('aria-pressed', 'true');
bMute.setAttribute('aria-pressed', 'false');
bMute.hidden = true;
bFull.setAttribute('aria-pressed', 'true');
[bRestart, bPlay, bLoop, bMute, bFull].forEach(function (b) { row.appendChild(b); });
bar.appendChild(time);
bar.appendChild(row);
var x = pbtn('full-exit', 'Leave full screen', CLOSE);
var who = doc.createElement('div');
who.className = 'fb-who';
who.hidden = true;
var wTitle = doc.createElement('b'), wBy = doc.createElement('span');
who.appendChild(wTitle);
who.appendChild(wBy);
wrap.appendChild(bar);
wrap.appendChild(x);
wrap.appendChild(who);
var prog = null, words = null, wired = null;
function wire(pl) {
if (pl === wired) return;
if (wired && wired.unband) wired.unband();
wired = pl;
if (!pl) return;
if (prog) prog.remove();
if (words) words.remove();
prog = doc.createElement('div');
prog.className = 'player-progress';
prog.setAttribute('aria-label', 'Scrub');
prog.innerHTML = '<div class="player-progress-fill"></div>';
words = doc.createElement('div');
bar.insertBefore(prog, time);
bar.insertBefore(words, row);
if (!(pl.band && pl.band(prog, words))) prog.hidden = words.hidden = true;
}
bRestart.addEventListener('click', function () {
var pl = player();
if (!pl) return;
pl.seek(0);
pl.play();
sync();
});
bPlay.addEventListener('click', function () {
var pl = player();
if (pl) { pl.toggle(); sync(); }
});
bLoop.addEventListener('click', function () {
var pl = player();
if (pl) { pl.setLoop(!pl.looping()); sync(); }
});
bMute.addEventListener('click', function () {
var SI = global.SkriblInline;
if (SI) { SI.setSoundOn(!SI.soundOn()); sync(); }
});
[bFull, x].forEach(function (b) {
b.addEventListener('click', function (e) {
e.stopPropagation();
if (opts.onExit) opts.onExit();
});
});
var fade = global.SkriblChromeFade ? global.SkriblChromeFade.attach(wrap, { tapWakes: true, awake: function () {
var st = player() && player().state();
return !st || (st.state !== 'playing' && !(st.totalMs && st.elapsedMs >= st.totalMs))
|| !!bar.querySelector('[aria-expanded="true"]');
} }) : null, fadePlaying = null;
var smart = S ? S.full(bar, {
canvas: function () {
var pl = player(), c = pl && pl.el && pl.el.querySelector('.skribl-inline-canvas');
return c && !c.hidden ? c : null;
},
contain: true,
on: wrap,
glass: '.player-btn:not(.primary), .rl-speed',
words: '.player-time > span, .rl-drawn, .rl-m, .rl-skip',
also: [x]
}) : null, smartWas = null;
var groundWas;
function ground(g) {
if (g === groundWas) return;
groundWas = g;
wrap.style.backgroundColor = g || '';
var v = g && S ? S.ground(wrap) : null;
var light = !!v && 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2] >= 115;
who.classList.toggle('t-light', light);
who.classList.toggle('t-dark', !light);
}
var on = false;
function sync() {
var pl = player();
wire(pl);
var st = pl ? pl.state() : null;
var playing = !!st && st.state === 'playing';
if (wrap._skPlaying !== playing) {
wrap._skPlaying = playing;
wrap.classList.toggle('is-playing', playing);
}
setHTML(bPlay, playing ? ICON.pause : ICON.play);
attr(bPlay, 'aria-label', playing ? 'Pause' : 'Play');
if (fade && fadePlaying !== playing) { fadePlaying = playing; fade.poke(); }
if (smart && on && st && st.state !== smartWas) { smartWas = st.state; smart.read(); }
var loop = !!(pl && pl.looping());
bLoop.classList.toggle('active', loop);
attr(bLoop, 'aria-pressed', String(loop));
var SI = global.SkriblInline, muted = !(SI && SI.soundOn()), has = !!(st && st.hasAudio);
var silent = st && st.loaded ? !has : listed(pl) !== true;
if (bMute.hidden !== silent) bMute.hidden = silent;
setHTML(bMute, muted ? ICON.muted : ICON.sound);
attr(bMute, 'aria-label', muted ? 'Unmute' : 'Mute');
attr(bMute, 'aria-pressed', String(muted));
var c = pl && pl.clock ? pl.clock() : null;
if (c && RL) {
setText(at, RL.clock(c.at));
setText(dur, RL.clock(c.dur));
}
if (on) ground(pl && pl.ground ? pl.ground() : null);
var m = getMeta() || {};
setText(wTitle, !m.title || m.title === 'Untitled Skribl' ? (window.SKRIBL_WORDS || {}).untitled || 'Untitled Skribl' : m.title);
setText(wBy, m.name ? (m.handle ? m.name + ' · ' + m.handle : m.name) : (m.handle || ''));
if (wBy.hidden !== !wBy.textContent) wBy.hidden = !wBy.textContent;
}
var raf = null, tick = null;
function beat() {
if (!wrap.isConnected) { running(false); return; }
sync();
var st = player() && player().state();
if (st && st.state === 'playing') {
tick = null;
raf = global.requestAnimationFrame(beat);
} else {
raf = null;
tick = global.setTimeout(beat, 250);
}
}
function running(want) {
on = !!want;
bar.hidden = who.hidden = !on;
if (fade) fade[on ? 'start' : 'stop']();
if (smart) { smartWas = null; smart[on ? 'start' : 'stop'](); }
if (on) { if (!raf && !tick) beat(); return; }
ground(null);
if (raf) global.cancelAnimationFrame(raf);
if (tick) global.clearTimeout(tick);
raf = tick = null;
}
sync();
return { el: bar, sync: sync, running: running };
}
global.SkriblFullBar = { attach: attach };
})(window);

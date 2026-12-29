
(function (global) {
'use strict';
var SEAM = 1.25;
var PICK_FADE_MS = 250;
var STEPS = 100;
var EPS = 0.0005;
var TAP_IDLE_MS = 2000;
var SNAP_PX = 8;
var BARS = [1, 2, 4, 8];
var GLIDE_MS = 200;
function fill(el) {
var mn = +el.min, mx = +el.max;
el.style.setProperty('--slider-fill', (mx > mn ? (+el.value - mn) / (mx - mn) * 100 : 0) + '%');
}
function near(a, b) { return Math.abs(a - b) < EPS; }
function heard(t, ms) {
var len = t.end - t.start;
return len - Math.min(Math.max(0, ms) / 1000, len / 2);
}
function says(s) {
s = Math.round(s * 100) / 100;
if (s >= 59.95) {
var m = Math.floor(Math.round(s) / 60), r = Math.round(s) % 60;
return m + ':' + (r < 10 ? '0' : '') + r;
}
var t = Math.round(s * 10 + 1e-9) / 10;
return Math.abs(t - Math.round(t)) < 0.05 ? String(Math.round(t)) : t.toFixed(1);
}
function tempoFrom(t) {
var bpm = t ? +t.bpm : NaN, ph = t ? +t.phase : NaN;
if (!(bpm >= 30 && bpm <= 300 && isFinite(ph))) return null;
var out = { bpm: bpm, phase: ph };
if (t.snap === false) out.snap = false;
if (t.heard === true) out.heard = true;
if (t.by === 'end') out.by = 'end';
if (t.bar === 3) out.bar = 3;
if (t.barBy === 'you') out.barBy = 'you';
return out;
}
function inBar(tp) { return tp && tp.bar === 3 ? 3 : 4; }
function copyOf(tp) { var o = {}; for (var key in tp) o[key] = tp[key]; return o; }
function bpmSays(tp) { return tp.by === 'end' ? (Math.round(tp.bpm * 10) / 10).toFixed(1) : String(Math.round(tp.bpm)); }
function bpmFrom(tp) { return tp.by === 'end' ? 'by hand' : tp.heard ? 'heard' : 'tapped'; }
function lasts(s) { var w = says(s); return w.indexOf(':') < 0 ? w + 's' : w; }
function clock(s) { s = Math.round(s); return Math.floor(s / 60) + ':' + (s % 60 < 10 ? '0' : '') + s % 60; }
function isSong(t) { return global.SkriblLoopTrim.long(t.end - t.start); }
function isWhole(t) { return global.SkriblLoopTrim.long(t.duration) && t.start < 0.005 && t.end > t.duration - 0.005; }
function songOf(t) { return t.duration > 0 ? isWhole(t) ? 'whole' : isSong(t) ? 'piece' : null : null; }
function beatWords(n) {
var w = Math.abs(n - Math.round(n)) < 0.05 ? String(Math.round(n)) : n.toFixed(1);
return w + (w === '1' ? ' beat' : ' beats');
}
function median(xs) {
if (!xs.length) return 0;
var v = xs.slice().sort(function (a, b) { return a - b; }), m = v.length >> 1;
return v.length % 2 ? v[m] : (v[m - 1] + v[m]) / 2;
}
function twoLines(el, k, v) {
if (!el) return;
var a = el.querySelector('.tp-k'), b = el.querySelector('.tp-v');
if (a && a.textContent !== k) a.textContent = k;
if (b && b.textContent !== v) b.textContent = v;
}
function parseTime(v) {
var s = String(v == null ? '' : v).trim().replace(/s$/i, '').replace(',', '.');
var m = /^(\d+):(\d+(?:\.\d*)?)$/.exec(s);
var n = m ? (+m[1]) * 60 + parseFloat(m[2]) : (/^\d*\.?\d+$|^\d+\.$/.test(s) ? parseFloat(s) : NaN);
return isFinite(n) ? n : null;
}
function setOn(el, on, attr) {
if (!el) return;
el.classList.toggle('on', on);
el.setAttribute(attr || 'aria-checked', String(on));
}
function wire(h) {
var $ = function (id) { return document.getElementById(id); };
var T = global.SkriblLoopTrim, nudgers = global.addSliderNudgers;
var detail = $('musicDetail');
var panel = $('musicPanel'), work = (panel && panel.dataset.work) || 'drawing';
var once = !!(panel && panel.hasAttribute('data-once'));
var doorsRoot = $('musicDoors');
var tiles = doorsRoot ? [].slice.call(doorsRoot.querySelectorAll('.dp-tile[data-dp]')) : [];
var door = {};
tiles.forEach(function (t) { door[t.dataset.dp] = { tile: t, panel: $(t.getAttribute('aria-controls')) }; });
var open = null, folding = null, foldT = null;
function still() { return !!(global.matchMedia && global.matchMedia('(prefers-reduced-motion: reduce)').matches); }
function glideIn(el, axis) {
if (!el || still() || !el.animate || !el.offsetParent) return;
var cs = global.getComputedStyle(el), from = { opacity: 0 }, to = { opacity: 1 };
(axis === 'x' ? ['width', 'minWidth', 'paddingLeft', 'paddingRight'] : ['height', 'paddingTop', 'paddingBottom'])
.forEach(function (k) { from[k] = '0px'; to[k] = cs[k]; });
el.style.overflow = 'hidden';
var an = el.animate([from, to], { duration: 240, easing: 'cubic-bezier(.2, .8, .2, 1)' });
an.onfinish = an.oncancel = function () { el.style.overflow = ''; };
}
function showDoors() {
if (detail) detail.dataset.door = open || 'none';
tiles.forEach(function (t) {
var k = t.dataset.dp, p = door[k].panel;
t.setAttribute('aria-expanded', String(k === open));
t.classList.toggle('dp-open', k === open || k === folding);
if (p && k !== folding) p.hidden = k !== open;
});
var at = open || folding;
if (doorsRoot) {
if (at) doorsRoot.setAttribute('data-col', String(tiles.indexOf(door[at].tile)));
else doorsRoot.removeAttribute('data-col');
}
doorWords();
}
function stopFold(p) {
clearTimeout(foldT);
if (!p) return;
p.classList.remove('dp-folding');
if (p.getAnimations) p.getAnimations().forEach(function (a) { a.cancel(); });
}
function finishFold() {
if (!folding) return;
stopFold(door[folding].panel);
var drop = function () { folding = null; showDoors(); sync(); };
var det = global.SkriblDrawerDetent;
if (det && det.shrinkGently && detail) det.shrinkGently(detail, drop); else drop();
}
function setDoor(k) {
if (k === open) return;
if (folding) finishFold();
var was = open, det = global.SkriblDrawerDetent;
open = k;
if (!k) {
folding = was;
showDoors();
var old = door[was].panel;
if (!old || still() || !old.animate) { finishFold(); return; }
old.classList.add('dp-folding');
old.animate([{ opacity: 1, transform: 'none' }, { opacity: 0, transform: 'scaleY(.94)' }],
{ duration: 180, easing: 'ease-in', fill: 'forwards' });
foldT = setTimeout(finishFold, 200);
return;
}
if (was && det && det.shrinkGently && detail) det.shrinkGently(detail, showDoors); else showDoors();
sync();
var body = door[k].panel, tile = door[k].tile;
if (body && !still() && body.animate) {
body.animate([{ opacity: 0, transform: 'scaleY(.92)' }, { opacity: 1, transform: 'none' }],
{ duration: 220, easing: 'cubic-bezier(.2, .8, .2, 1)' });
}
requestAnimationFrame(function () {
h.refresh();
if (rv) rv.draw();
if (!body || !tile || open !== k) return;
var box = det && det.sideBox ? det.sideBox(body) : null;
if (box) {
var bx = box.getBoundingClientRect();
var inside = Math.min(body.getBoundingClientRect().top + body.offsetHeight - bx.bottom + 12,
tile.getBoundingClientRect().top - bx.top - 8);
if (inside > 0) box.scrollBy({ top: inside, behavior: still() ? 'auto' : 'smooth' });
return;
}
var vh = global.visualViewport ? global.visualViewport.height : global.innerHeight;
var top = det && det.stuckBottom ? det.stuckBottom() : 0;
var need = body.getBoundingClientRect().top + body.offsetHeight - vh + 12;
var room = tile.getBoundingClientRect().top - top - 8;
if (need > 0 && follow && tlRoot && tlRoot.offsetParent !== null && h.hasTrack()
&& tlRoot.getBoundingClientRect().bottom - Math.min(need, room) < top + 4) room -= follow.offsetHeight;
var over = Math.min(need, room);
if (over > 0) global.scrollBy({ top: over, behavior: still() ? 'auto' : 'smooth' });
});
}
tiles.forEach(function (t) {
t.addEventListener('click', function () { setDoor(open === t.dataset.dp ? null : t.dataset.dp); });
});
if (panel && global.MutationObserver) new global.MutationObserver(function () {
if (!panel.hidden || !(open || folding)) return;
stopFold(door[folding || open].panel);
open = folding = null;
showDoors();
}).observe(panel, { attributes: true, attributeFilter: ['hidden'] });
var NAMES = { length: 'Length', beat: 'Beat', restart: 'Restart', exact: 'Exact times' };
var lengthSpark = $('musicLengthSpark'), tileRoom = {}, fitsMemo = {};
function room(tile) {
var w = tile.clientWidth, cs = global.getComputedStyle(tile);
return w - (parseFloat(cs.paddingLeft) || 0) - (parseFloat(cs.paddingRight) || 0);
}
function roomOfTile(tile) {
var k = tile.dataset.dp;
if (!(tileRoom[k] > 0)) tileRoom[k] = room(tile);
return tileRoom[k];
}
function fitsIn(v, s, r) {
var key = s.replace(/\d/g, '0') + '@' + Math.round(r);
if (!(key in fitsMemo)) {
var was = v.textContent;
v.textContent = s;
fitsMemo[key] = v.scrollWidth <= r + 0.5;
v.textContent = was;
}
return fitsMemo[key];
}
function timesFor(v, tile, a, b) {
var r = roomOfTile(tile), s = '';
if (isSong({ start: a, end: b })) {
s = clock(a) + '\u2013' + clock(b);
return !(r > 0) || a >= 0.5 || fitsIn(v, s, r) ? s : '0\u2013' + clock(b);
}
for (var d = 2; d >= 0; d--) {
s = a.toFixed(d) + '\u2013' + b.toFixed(d);
if (!(r > 0) || fitsIn(v, s, r)) break;
}
return s;
}
function tempoFor(v, tile, tp) {
var r = roomOfTile(tile), n = bpmSays(tp);
var all = [n + ' \u00b7 ' + bpmFrom(tp), n + ' bpm'];
for (var i = 0; i < all.length; i++) if (!(r > 0) || fitsIn(v, all[i], r)) return all[i];
return n;
}
global.addEventListener('resize', function () { tileRoom = {}; fitsMemo = {}; });
var listening = false, breath = null, listenT0 = null, listenAnims = [], listenEnd = null;
var METER = [1150, 980, 1270, 1060];
function onClock(a) { if (listenT0 != null) a.startTime = listenT0; return a; }
function listenStill() {
listenAnims.forEach(function (a) { try { a.cancel(); } catch (e) {} });
listenAnims = [];
clearTimeout(listenEnd); listenEnd = null;
}
function listenMotion(on) {
if (on === listening || !panel) return;
listening = on;
if (on) {
listenStill();
if (still()) return;
var tl = global.document.timeline;
listenT0 = tl && tl.currentTime != null ? tl.currentTime : null;
[].forEach.call(panel.querySelectorAll('.mt-beat-meter line'), function (el, i) {
if (!el.animate) return;
listenAnims.push(onClock(el.animate([{ transform: 'scaleY(1)' }, { transform: 'scaleY(18)', offset: 0.3 },
{ transform: 'scaleY(5)', offset: 0.55 }, { transform: 'scaleY(13)', offset: 0.78 }, { transform: 'scaleY(1)' }],
{ duration: METER[i % 4], delay: 140 * i, iterations: Infinity, easing: 'ease-in-out', fill: 'backwards' })));
});
var band = panel.querySelector('.mt-tl-listen i');
if (band && band.animate) listenAnims.push(onClock(band.animate([{ transform: 'translateX(-100%)' }, { transform: 'translateX(240%)' }],
{ duration: 1600, iterations: Infinity, easing: 'ease-in-out' })));
if (snapSw && snapSw.animate) {
var ink = global.getComputedStyle(snapSw).getPropertyValue('--accent-ink').trim() || 'currentColor';
breath = onClock(snapSw.animate([{ opacity: 0.35, easing: 'ease-in-out' }, { opacity: 0.85, color: ink, easing: 'ease-in-out' },
{ opacity: 0.35 }], { duration: 2800, iterations: Infinity }));
}
panel.classList.add('listen-moving');
} else {
panel.classList.remove('listen-moving');
listenEnd = setTimeout(listenStill, 300);
if (breath) {
var cs = global.getComputedStyle(snapSw), from = { offset: 0, opacity: cs.opacity, color: cs.color };
breath.cancel(); breath = null;
try { snapSw.animate([from], { duration: 250, easing: 'ease-out' }); } catch (e) {}
}
listenT0 = null;
}
}
function doorWords() {
if (!tiles.length) return;
var ok = h.hasTrack(), t = h.trim(), tp = tempo(), lit = lengthLit(), spark = ok && lit === 'pick';
if (lengthSpark && lengthSpark.hidden !== !spark) lengthSpark.hidden = !spark;
tiles.forEach(function (tile) {
var k = tile.dataset.dp, v = tile.querySelector('.dp-v'), w = '';
if (!v) return;
if (ok && k === 'length') w = spark && pickSub ? pickSub.textContent : lengthOf(loopNow(), h.crossfade(), tp);
else if (ok && k === 'beat') w = tp ? tempoFor(v, tile, tp) : ears ? 'Listening…' : 'Tap it';
if (k === 'beat') { tile.classList.toggle('listening', ok && !tp && !!ears); listenMotion(ok && !tp && !!ears); }
else if (ok && k === 'restart') w = h.crossfade() > 0 ? 'Smooth' : 'Clean cut';
else if (ok && k === 'exact') w = timesFor(v, tile, t.start, t.end);
if (v.textContent !== w) v.textContent = w;
var said = ok && k === 'beat' && tp ? bpmSays(tp) + ' beats a minute, ' + bpmFrom(tp) : w;
var name = NAMES[k] + (k === 'length' && spark ? ', ' + ((window.SKRIBL_WORDS || {}).app || 'Skribl') + "'s pick" : '') + (said ? ', ' + said : '') + (open === k ? '. Tap to close' : '');
if (tile.getAttribute('aria-label') !== name) tile.setAttribute('aria-label', name);
});
}
function resetView() {
if (tl) tl.reset();
forgetSteps();
stepPick = null;
taps = [];
clearTimeout(tapT);
tapT = null;
tapNote = '';
}
var locked = false, glideRaf = 0, aim = null;
function stopGlide() {
if (glideRaf) { global.cancelAnimationFrame(glideRaf); glideRaf = 0; }
if (aim && pending && pending === gliding) {
var landed = loopStep();
gliding = null;
keep(pending, landed);
pending = quiet ? null : landed;
}
aim = null;
}
function loopNow() { var t = h.trim(); return aim ? { start: aim[0], end: aim[1], duration: t.duration } : t; }
function setEdge(which, time, mode) {
var t = loopNow(), n;
stopGlide();
if (tl && tl.focus) tl.focus(which);
if (locked) {
var len = t.end - t.start, s = Math.max(0, Math.min(t.duration - len, t.start + time - (which === 'start' ? t.start : t.end)));
n = { start: s, end: s + len };
} else n = T.setHandle({ start: t.start, end: t.end, duration: t.duration }, which, time, mode);
setTrim(n.start, n.end);
touched();
h.refresh();
}
function slideTo(start) {
var t = loopNow(), len = t.end - t.start, s = Math.max(0, Math.min(t.duration - len, start));
stopGlide();
setTrim(s, s + len);
touched();
h.refresh();
}
function glideTo(s1, e1, then, auto) {
stopGlide();
if (auto) pending = null;
else { before(); gliding = pending; }
var t = h.trim(), s0 = t.start, e0 = t.end, t0 = global.performance.now();
aim = [s1, e1];
function step(now) {
var k = still() ? 1 : Math.min(1, Math.max(0, now - t0) / GLIDE_MS), q = 1 - Math.pow(1 - k, 3);
h.setTrim(s0 + (s1 - s0) * q, e0 + (e1 - e0) * q);
h.refresh();
if (k < 1) { glideRaf = global.requestAnimationFrame(step); return; }
glideRaf = 0;
touched();
changed();
if (then) then();
}
step(t0);
}
function snapOn() { var tp = tempo(); return !!tp && tp.snap !== false; }
var QUIET = 0.01, HUSH = 0.15, STEP = 0.01;
function soundAt(t, on, tp) {
var MT = global.SkriblMusicTimeline, buf = h.buffer && h.buffer();
if (!MT || !buf) return null;
var P = (tl && tl.peaks && tl.peaks()) || null;
if (!P || P.buffer !== buf) P = MT.peaksOf(buf);
var sr = buf.sampleRate, n = buf.length, dur = buf.duration, p = 60 / tp.bpm, low = QUIET * P.top, ch = [], o = null, b, j;
for (j = 0; j < buf.numberOfChannels; j++) ch.push(buf.getChannelData(j));
var hit = function (i) { for (var c = 0; c < ch.length; c++) if (ch[c][i] >= low || ch[c][i] <= -low) return true; return false; };
var loud = function (x) {
for (var i = Math.max(0, Math.floor(x * sr)), e = Math.min(n, Math.ceil((x + STEP) * sr)); i < e; i++) if (hit(i)) return true;
return false;
};
var hush = function (x) {
x = Math.max(0, x);
if (loud(x)) return null;
var a = x, e = x;
while (e < dur && !loud(e)) e += STEP;
while (a > 0 && !loud(a - STEP)) a -= STEP;
return e < dur && (a <= 0 || e - a >= HUSH) ? e : null;
};
var mine = hush(t);
if (mine != null && Math.abs(mine - t) < Math.abs(on - t)) o = mine;
else if (loud(t)) {
for (b = t; b > 0 && t - b <= p / 2 && loud(b - STEP); b -= STEP);
if (t - b <= p / 2 && (b <= 0 || hush(b - STEP) != null)) o = b;
}
if (o == null) o = hush(on);
if (o == null) return null;
for (j = Math.max(0, Math.floor(o * sr)); j < n && !hit(j); j++);
o = j / sr;
var q = tp.phase + Math.round((o - tp.phase) / p) * p;
return Math.abs(o - q) <= p / 8 && q >= 0 ? q : o;
}
function beatsFor(len, room) {
var top = Math.min(T.MAX_LOOP_SECONDS, room) + EPS, k = Math.max(1, Math.round(len / beatSecs()));
while (k > 1 && lenFor(k) > top) k--;
while (lenFor(k) < T.MIN_LOOP_SECONDS - EPS) k++;
return lenFor(k) <= top ? k : 0;
}
function snap(which, pxPerSec, zoomed) {
if (!snapOn() || locked || !h.hasTrack()) return;
var tp = tempo(), p = beatSecs(), t = h.trim(), n, k;
var state = { start: t.start, end: t.end, duration: t.duration };
if (!pxPerSec && which === 'start') {
var on = tp.phase + Math.round((t.start - tp.phase) / p) * p, first = zoomed ? null : soundAt(t.start, on, tp);
var s = zoomed ? t.start : first != null ? first : on;
if (s < -EPS) s += p;
s = Math.max(0, s);
if (zoomed && h.setTempo && Math.abs(t.start - on) <= p / 8) {
var ns = copyOf(tp);
ns.phase = Math.round(s * 10000) / 10000;
setTempo(ns);
}
k = beatsFor(heard({ start: s, end: t.end }, h.crossfade()), t.duration - s);
n = k ? { start: s, end: s + lenFor(k) } : T.setHandle(state, 'start', s, 'constrain');
} else if (!pxPerSec) {
var hz = heard(t, h.crossfade()), kz = 0;
if (zoomed && h.setTempo) counts().forEach(function (c) { if (Math.abs(hz - c * p) <= p / 8) kz = c; });
var bpm = kz ? Math.round(60 * kz / hz * 1000) / 1000 : 0;
if (kz && Math.abs(hz - kz * p) > EPS && bpm >= 30 && bpm <= 300) {
var nt = copyOf(tp);
nt.bpm = bpm; nt.phase = t.start; nt.by = 'end'; delete nt.heard;
setTempo(nt);
h.refresh();
endSaid(tp, nt, kz);
return;
}
k = beatsFor(hz, t.duration - t.start);
if (!k) return;
n = T.setHandle(state, 'end', t.start + lenFor(k), 'constrain');
} else {
var fold = Math.min(h.crossfade() / 1000, (t.end - t.start) / 2);
var at = which === 'start' ? t.start : t.end - fold;
var beat = tp.phase + Math.round((at - tp.phase) / p) * p;
if (!(Math.abs(beat - at) * pxPerSec <= SNAP_PX)) return;
n = T.setHandle(state, which, which === 'start' ? beat : beat + fold, 'slide');
}
if (near(n.start, t.start) && near(n.end, t.end)) return;
glideTo(n.start, n.end);
}
function endSaid(was, now, k) {
if (!h.say) return;
h.say('The beat fits your loop now: ' + bpmSays(now) + ' a minute, ' + k + ' beats.', {
label: 'Undo',
onClick: function () {
var cur = tempo();
if (!cur || cur.bpm !== now.bpm || cur.phase !== now.phase) return;
setTempo(was);
h.refresh();
changed();
}
});
}
function beatFor(start, len) {
var tp = tempo(), p = beatSecs(), d = h.trim().duration;
if (!snapOn()) return start;
var beat = tp.phase + Math.round((start - tp.phase) / p) * p;
if (beat + len > d + EPS) beat -= p;
if (beat < -EPS) beat += p;
return beat < -EPS || beat + len > d + EPS ? start : Math.max(0, beat);
}
function onBeat() {
if (!h.hasTrack()) return;
var t = h.trim(), len = t.end - t.start, beat = beatFor(t.start, len);
if (Math.abs(beat - t.start) < EPS) return;
glideTo(beat, beat + len);
}
function laneName(secs) { return 'Your ' + work + ' \u00b7 ' + (secs > 0 ? lasts(secs) : 'nothing drawn yet'); }
var tl = global.SkriblMusicTimeline ? global.SkriblMusicTimeline.create($('musicTimeline'), {
trim: h.trim, buffer: h.buffer, hasTrack: h.hasTrack, crossfade: h.crossfade, tempo: tempo,
lane: h.lane, laneKey: h.laneKey, pageArt: h.pageArt, laneHeight: h.laneHeight,
name: once ? function () { return ''; } : laneName, still: still,
edge: function (which, t) { setEdge(which, t, 'constrain'); },
slide: slideTo,
jump: function (start) {
var t = h.trim(), len = t.end - t.start, s0 = beatFor(Math.max(0, Math.min(t.duration - len, start)), len);
glideTo(s0, s0 + len);
},
letGo: function (kind, which, zoomed) { if (kind === 'end') snap(which, 0, zoomed); else onBeat(); changed(); },
line: h.follow ? { on: function () { return !!following(); }, art: h.lineArt, says: moment, perTurn: perTurn, marks: marksNow, put: markLine, places: placesNow,
pick: function (n) { takeLine(n); if (tl) tl.showLine(n); }, picked: function () { return inHand; },
done: function () { changed(); sync(); } } : null,
anchor: function () { return $('previewLoopBtn'); },
ceiling: function () { return headerFoot(); }
}) : null;
var rv = global.SkriblMusicRestart ? global.SkriblMusicRestart.create($('musicRestart'), {
trim: h.trim, buffer: h.buffer, hasTrack: h.hasTrack, crossfade: h.crossfade, tempo: tempo,
cut: cutNow,
edge: function (which, t) { setEdge(which, t, 'slide'); },
blend: function (ms) { setFade(ms); touched(); h.refresh(); },
letGo: function (what) {
if (what === 'blend') { changed(); rejoin(); return; }
snap(what, rv.half() / rv.window);
changed();
}
}) : null;
var follow = $('musicFollow'), fwWords = $('musicFollowWords'), fwCv = $('musicFollowCanvas'), tlRoot = $('musicTimeline');
var fwOn = false, fwView = null, fwRaf = 0, fwLast = 0, fwPeaks = null;
if (follow && follow.parentNode !== document.body) document.body.appendChild(follow);
function headerFoot() { var D = global.SkriblDrawerDetent; return D && D.stuckBottom ? D.stuckBottom() : 0; }
function fwFrame(t, p) {
var m = Math.max((t.end - t.start) / 7, p || 0.5), v0 = Math.max(0, t.start - m), v1 = Math.min(t.duration, t.end + m);
return [v0, Math.max(0.01, v1 - v0)];
}
function fwDraw(dt) {
var t = h.trim(), tp = tempo(), p = tp ? 60 / tp.bpm : 0, len = heard(t, h.crossfade());
var html = '<b>' + (isSong(t) ? lasts(len) : len.toFixed(2) + 's') + '</b>' + (isWhole(t) ? ' · the whole song' : p > 0 ? ' · ' + beatWords(len / p) : '');
if (fwWords && fwWords._html !== html) { fwWords.innerHTML = html; fwWords._html = html; }
var w = fwCv ? fwCv.clientWidth : 0, hh = fwCv ? fwCv.clientHeight : 0, dpr = global.devicePixelRatio || 1;
if (!(w > 0) || !(hh > 0)) return false;
if (fwCv.width !== Math.round(w * dpr) || fwCv.height !== Math.round(hh * dpr)) { fwCv.width = Math.round(w * dpr); fwCv.height = Math.round(hh * dpr); }
var want = fwFrame(t, p);
if (!fwView || still()) fwView = want.slice();
else { var e = 1 - Math.exp(-(dt || 16) / 110); fwView[0] += (want[0] - fwView[0]) * e; fwView[1] += (want[1] - fwView[1]) * e; }
var easing = Math.abs(want[0] - fwView[0]) > 1e-4 || Math.abs(want[1] - fwView[1]) > 1e-4;
if (!easing) fwView = want.slice();
var v0 = fwView[0], span = fwView[1], X = function (s) { return (s - v0) / span * w; };
var st = global.getComputedStyle(follow), tok = function (n) { return st.getPropertyValue(n).trim(); };
var acc = tok('--accent'), ink = tok('--accent-ink'), line = tok('--menu-card-line'), paper = tok('--menu-paper');
var x = fwCv.getContext('2d');
function rr(a, b, c, d, r) { x.beginPath(); if (x.roundRect) x.roundRect(a, b, c, d, r); else x.rect(a, b, c, d); }
x.setTransform(dpr, 0, 0, dpr, 0, 0);
x.clearRect(0, 0, w, hh);
rr(0.5, 0.5, w - 1, hh - 1, 10); x.fillStyle = paper; x.fill(); x.strokeStyle = line; x.lineWidth = 1; x.stroke();
x.save(); rr(0, 0, w, hh, 10); x.clip();
x.fillStyle = acc; x.globalAlpha = 0.16; x.fillRect(X(t.start), 0, X(t.end) - X(t.start), hh); x.globalAlpha = 1;
var MT = global.SkriblMusicTimeline, buf = h.buffer && h.buffer(), P = (tl && tl.peaks && tl.peaks()) || fwPeaks;
if (MT && buf && (!P || P.buffer !== buf)) P = fwPeaks = MT.peaksOf(buf);
if (P) {
for (var px = 0; px < w; px += 2) {
var u0 = v0 + px / w * span, u1 = v0 + (px + 2) / w * span;
if (u1 < 0 || u0 > t.duration) continue;
var v = MT.peakOf(P, Math.max(0, u0), Math.min(t.duration, u1)), hg = Math.max(1, v * (hh / 2 - 12));
x.globalAlpha = u1 > t.start && u0 < t.end ? 1 : 0.3;
x.fillRect(px, hh / 2 + 2 - hg, 1.5, hg * 2);
}
}
if (p > 0) {
var k0 = Math.round((t.start - tp.phase) / p), nb = inBar(tp);
x.fillStyle = ink;
var ppb = p / span * w;
for (var kb = Math.ceil((v0 - tp.phase) / p); tp.phase + kb * p <= v0 + span; kb++) {
var bar = ((kb - k0) % nb + nb) % nb === 0;
if (ppb < 6 && !bar || ppb * nb < 6 && (kb - k0) % (4 * nb)) continue;
x.globalAlpha = bar ? 0.9 : 0.6;
x.beginPath(); x.arc(X(tp.phase + kb * p), 8, bar ? 2.6 : 1.8, 0, 7); x.fill();
}
}
x.globalAlpha = 1; x.fillStyle = acc;
var edges = [t.start, t.end].map(function (s) {
var ln = MT && MT.edge ? MT.edge(X(s), dpr, 0) : [Math.round(X(s)) - 1, 2], mid = ln[0] + ln[1] / 2;
x.fillRect(ln[0], 0, ln[1], hh);
rr(mid - 7, hh - 10, 14, 10, 4); x.fill();
return ln;
});
x.restore();
follow._painted = { view: [v0, span], start: X(t.start), end: X(t.end), edges: edges, width: w, words: fwWords ? fwWords.textContent : '' };
return easing;
}
function fwStep(now) {
fwRaf = 0;
if (!fwOn) return;
var dt = fwLast ? Math.min(64, now - fwLast) : 16;
fwLast = now;
if (fwDraw(dt)) fwRaf = global.requestAnimationFrame(fwStep);
}
function fwPlace() {
if (!follow || !tlRoot) return;
var foot = headerFoot(), r = tlRoot.getBoundingClientRect();
var want = !!h.hasTrack() && tlRoot.offsetParent !== null && r.height > 0 && r.bottom < foot + 4;
if (want) {
var card = tlRoot.closest('.media-card') || tlRoot.parentElement, c = card.getBoundingClientRect();
var gutter = follow.getBoundingClientRect().left - (parseFloat(global.getComputedStyle(follow).left) || 0);
follow.style.left = (c.left - gutter) + 'px'; follow.style.width = c.width + 'px'; follow.style.top = foot + 'px';
}
if (want !== fwOn) {
fwOn = want;
if (want) fwView = null;
follow.classList.toggle('on', want);
}
if (fwOn && !fwRaf) { fwLast = 0; fwRaf = global.requestAnimationFrame(fwStep); }
}
if (follow && tlRoot) {
follow.addEventListener('click', function () { tlRoot.scrollIntoView({ block: 'center', behavior: still() ? 'auto' : 'smooth' }); });
document.addEventListener('scroll', fwPlace, { passive: true, capture: true });
global.addEventListener('resize', fwPlace);
if (global.visualViewport) global.visualViewport.addEventListener('resize', fwPlace);
if (global.ResizeObserver) {
var fwRo = new global.ResizeObserver(fwPlace);
fwRo.observe(tlRoot);
if (tlRoot.closest('.media-card')) fwRo.observe(tlRoot.closest('.media-card'));
}
}
var nudges = [].slice.call(document.querySelectorAll('.nudge-btn[data-which]'));
var stepSeg = $('musicStepSeg'), stepBtns = stepSeg ? [].slice.call(stepSeg.querySelectorAll('button[data-step]')) : [];
var stepPick = null;
function stepKey() {
if (stepPick === '0.01' || stepPick === '0.1') return stepPick;
if (stepPick === 'bar') return beatSecs() > 0 ? 'bar' : '0.1';
return snapOn() ? 'bar' : '0.1';
}
function stepNow() { var k = stepKey(); return k === 'bar' ? inBar(tempo()) * beatSecs() : parseFloat(k); }
function syncSteps() {
var p = beatSecs(), k = stepKey();
nudges.forEach(function (b) {
var w = (b.dataset.which === 'start' ? 'Start' : 'End') + ' of loop, ' + (k === 'bar' ? 'a bar' : k + 's') + ' '
+ (parseFloat(b.dataset.amount) > 0 ? 'later' : 'earlier');
if (b.getAttribute('aria-label') !== w) b.setAttribute('aria-label', w);
});
stepBtns.forEach(function (b) {
var on = b.dataset.step === k, gone = b.dataset.step === 'bar' && !(p > 0);
if (b.classList.contains('on') !== on) b.classList.toggle('on', on);
if (b.hidden !== gone) { b.hidden = b.disabled = gone; if (!gone) glideIn(b, 'x'); }
var t = b.dataset.step === 'bar' && !gone ? 'A bar, ' + (inBar(tempo()) * p).toFixed(2) + 's' : '';
if ((b.getAttribute('title') || '') !== t) { if (t) b.setAttribute('title', t); else b.removeAttribute('title'); }
});
}
stepBtns.forEach(function (b) {
b.addEventListener('click', function () {
if (b.disabled) return;
stepPick = b.dataset.step;
syncSteps();
});
});
nudges.forEach(function (b) {
b.addEventListener('click', function () {
var which = b.dataset.which, dir = parseFloat(b.dataset.amount);
if (!h.hasTrack() || (which !== 'start' && which !== 'end') || !isFinite(dir)) return;
var t = loopNow();
setEdge(which, (which === 'start' ? t.start : t.end) + dir * stepNow(), 'slide');
changed();
});
});
var times = [].slice.call(document.querySelectorAll('#musicDetail .mt-time'));
function syncTimes(force) {
var t = h.trim(), ok = h.hasTrack();
times.forEach(function (inp) {
if (!force && document.activeElement === inp) return;
inp.value = ok ? (inp.dataset.edge === 'start' ? t.start : t.end).toFixed(3) : '';
});
}
times.forEach(function (inp) {
inp.addEventListener('change', function () {
var v = parseTime(inp.value);
if (h.hasTrack() && v != null) { setEdge(inp.dataset.edge, v, 'slide'); changed(); }
syncTimes(true);
});
inp.addEventListener('keydown', function (e) { if (e.key === 'Enter') { e.preventDefault(); inp.blur(); } });
});
var lock = $('musicLock'), lockSub = $('musicLockSub');
function syncLock() {
setOn(lock, locked);
if (lockSub) lockSub.textContent = locked
? 'On: moving one end moves the other, so the loop stays ' + (h.trim().end - h.trim().start).toFixed(3) + 's.'
: 'When on, moving one end moves the other.';
}
if (lock) lock.addEventListener('click', function () { locked = !locked; syncLock(); });
function fadeFor(len) { return Math.max(0, Math.min(PICK_FADE_MS, Math.floor(len * 1000 / 4 / 5) * 5)); }
var ears = null, earsFor = null, earsHeard = null, earsKey = '', earsPick = null, pickedNew = null, beatsPick = null;
function earsCome() {
if (global.SkriblEars || !global.skriblLoadVendor || !(global.SKRIBL_VENDOR || {}).ears) return Promise.resolve();
return global.skriblLoadVendor('ears').catch(function () {});
}
function listenTo(buf) {
if (!buf || buf === earsFor) return;
if (ears) ears.cancel();
earsFor = buf; earsHeard = null; earsKey = ''; beatsPick = null;
function listen() {
ears = global.SkriblEars.listen(buf, function (H) {
ears = null;
if (earsFor !== buf) return;
earsHeard = global.SkriblEars.steady(H) ? H : false;
heardIt();
});
}
if (global.SkriblEars) listen();
else {
var off = false, p = pickedNew;
ears = { cancel: function () { off = true; } };
earsCome().then(function () {
if (off || earsFor !== buf) return;
if (global.SkriblEars) { listen(); return; }
ears = null;
if (p && p === pickedNew && p.fits && isPick(p) && h.fitted) h.fitted();
sync();
});
}
syncTap();
}
(function () {
function idle() { if (global.requestIdleCallback) global.requestIdleCallback(earsCome, { timeout: 4000 }); else setTimeout(earsCome, 1200); }
if (document.readyState === 'complete') idle(); else global.addEventListener('load', idle, { once: true });
}());
function forgetEars() {
if (ears) ears.cancel();
ears = null; earsFor = null; earsHeard = null; earsKey = ''; earsPick = null; pickedNew = null; beatsPick = null;
}
function earsPickFor(secs, d) {
if (!earsHeard) return null;
var tp = tempo(), bar = tp ? inBar(tp) : earsHeard.bar, key = secs.toFixed(3) + '|' + d.toFixed(3) + '|' + bar;
if (key !== earsKey) {
earsKey = key;
earsPick = global.SkriblEars.pick(earsHeard, { duration: d, target: secs > 0 ? secs : T.LOOP_SECONDS,
maxLoop: T.LOOP_SECONDS, minLoop: T.MIN_LOOP_SECONDS, fadeMs: PICK_FADE_MS, bar: bar });
}
return earsPick;
}
function heardTempo(H) {
var tp = { bpm: Math.round(H.bpm * 1000) / 1000, phase: Math.round(H.phase * 10000) / 10000, heard: true };
if (H.bar === 3) tp.bar = 3;
return tp;
}
function fromEars(P, secs) {
var tp = { bpm: Math.round(P.bpm * 1000) / 1000, phase: Math.round(P.phase * 10000) / 10000, heard: true }, was = tempo();
if (P.bar === 3) tp.bar = 3;
if (was && was.barBy === 'you' && inBar(was) === (P.bar || 4)) tp.barBy = 'you';
return { start: P.start, end: P.end, ms: PICK_FADE_MS, fits: secs > 0 && near(P.heard, secs), tempo: tp };
}
function pickNow(drawing) {
var d = h.trim().duration;
if (!(d > 0)) return null;
var secs = !h.fitsByDefault ? 0 : drawing != null ? drawing : h.drawingSeconds(), ms, end;
var P = earsPickFor(secs, d);
if (P) return fromEars(P, secs);
if (secs > 0) { ms = fadeFor(secs); end = Math.min(T.LOOP_SECONDS, T.loopLength(secs + ms / 1000, d)); }
else { end = Math.min(d, T.LOOP_SECONDS); ms = fadeFor(end); }
return { start: 0, end: end, ms: ms, fits: secs > 0 && near(heard({ start: 0, end: end }, ms), secs) };
}
function countOf() {
var p = beatSecs();
if (!(p > 0) || !h.hasTrack()) return 0;
var n = heard(loopNow(), h.crossfade()) / p, c = Math.round(n);
return counts().indexOf(c) >= 0 && Math.abs(n - c) < 0.01 ? c : 0;
}
function isPick(p) {
var t = loopNow();
return !!p && near(t.start, p.start) && near(t.end, p.end) && h.crossfade() === p.ms;
}
function setPick(p) {
var was = h.crossfade();
stopGlide();
setTrim(p.start, p.end);
setFade(p.ms);
if (p.tempo && h.setTempo) setTempo(p.tempo);
h.refresh();
changed();
if (was !== p.ms) rejoin();
}
function applyPick() {
forgetEars();
var p = pickNow();
if (!p || !h.hasTrack()) return null;
quietly(function () { setPick(p); });
pickedNew = p;
if (h.buffer && h.buffer()) listenTo(h.buffer());
return { start: p.start, end: p.end, ms: p.ms, fits: false };
}
function heardIt() {
var tp = tempo(), p = pickedNew && isPick(pickedNew) && !(tp && !tp.heard) ? pickNow() : null;
if (p && p.tempo) {
pickedNew = p;
quietly(function () {
if (h.setTempo) setTempo(p.tempo);
setFade(p.ms);
});
glideTo(p.start, p.end, null, true);
} else if (!tp && earsHeard && h.hasTrack()) {
quietly(function () { if (h.setTempo) setTempo(heardTempo(earsHeard)); });
if (h.refresh) h.refresh();
if (h.changed) h.changed();
}
if (p && p.fits && h.fitted) h.fitted();
sync();
}
function touched() { stopGlide(); retime(); }
var pickLine = $('musicPickLine'), pickText = $('musicPickText');
function against(len, secs) {
if (!(secs > 0)) return '';
if (following()) { var n = timesNow(len, secs); return 'your ' + work + (n > 1 ? ' lasts ' + n + ' times round' : ' lasts as long'); }
if (isSong(h.trim()) && len > secs && !near(len, secs)) return h.follow ? 'plays on after your ' + work : 'your ' + work + ' goes round under it';
if (near(len, secs)) return 'fits your ' + work;
return (len < secs ? 'shorter' : 'longer') + ' than your ' + work;
}
function syncLine(secs) {
if (!pickLine) return;
pickLine.hidden = !h.hasTrack();
if (pickLine.hidden) return;
var len = heard(h.trim(), h.crossfade()), p = beatSecs(), song = isSong(h.trim()), beats = p > 0 ? beatWords(len / p) : '', vs = against(len, secs);
var listen = !beats && !tempo() && !!ears ? '<span class="mt-pick-listen">listening'
+ '<span class="mt-pick-long"> for the beat</span><span class="mt-pick-short">\u2026</span></span>' : '';
if (!listen && isWhole(h.trim())) beats = 'the whole song';
var html = '<b>' + (song ? lasts(len) : len.toFixed(2) + 's') + '</b>' + (beats ? ' · ' + beats : listen ? ' · ' + listen : '')
+ (vs ? '<span class="mt-pick-vs"><span class="mt-pick-sep"> · </span>' + vs + '</span>' : beats || listen || song ? '' : once ? ' · plays once' : ' loop');
if (pickText && pickText._html !== html) { pickText.innerHTML = html; pickText._html = html; }
}
var pickCard = $('musicPickCard'), pickSub = $('musicPickSub');
var fit = $('matchDrawingBtn'), fitSub = $('musicFitSub');
var whole = $('musicWholeBtn'), wholeName = $('musicWholeName'), wholeSub = $('musicWholeSub');
var litNow = null, chosen = null, chosenFor = null;
function lengthLit() { return litNow; }
function choose(k) { chosen = k; chosenFor = h.buffer ? h.buffer() : null; }
function lengthOf(t, ms, tp) {
var len = heard(t, ms);
return tp && tp.bpm > 0 && !isSong(t) ? beatWords(len * tp.bpm / 60) : lasts(len);
}
function lit(el, on) {
if (!el) return;
if (el.classList.contains('active') !== on) el.classList.toggle('active', on);
el.setAttribute('aria-pressed', String(on));
}
var rowSays = null;
function syncLength(secs) {
var t = h.trim(), ok = h.hasTrack(), d = t.duration, ms = h.crossfade(), row = ok ? songOf(t) : null;
if (row !== rowSays) { rowSays = row; if (ok) h.syncRow(); }
if (secs == null) secs = ok ? h.drawingSeconds() : 0;
syncLine(secs);
var longest = Math.min(d, T.MAX_LOOP_SECONDS), P = ok ? pickNow(secs) : null, hold = !!ears && !pickedNew;
var is = { pick: !hold && (isPick(P) || isPick(beatsPick)), fit: secs > 0 && near(heard(t, ms), secs),
whole: near(t.start, 0) && near(t.end, longest) };
var c = chosen && chosenFor === (h.buffer ? h.buffer() : null) ? chosen : null;
litNow = !ok ? null : c && is[c] ? c
: is.pick ? 'pick' : is.fit ? 'fit' : is.whole ? 'whole' : null;
if (pickCard) {
pickCard.disabled = !ok || hold || !P;
lit(pickCard, litNow === 'pick');
var tp = tempo(), w = !ok ? '' : hold ? 'Listening\u2026'
: litNow === 'pick' ? lengthOf(loopNow(), ms, tp && tp.heard ? tp : null)
: P ? lengthOf(P, P.ms, P.tempo || null) : '';
if (pickSub && pickSub.textContent !== w) pickSub.textContent = w;
}
if (fit) {
fit.disabled = !ok || !(secs > 0);
lit(fit, litNow === 'fit');
if (fitSub) fitSub.textContent = secs > 0 ? lasts(secs) : "once you've drawn";
}
if (whole) {
whole.disabled = !ok;
lit(whole, litNow === 'whole');
var all = ok && d <= T.MAX_LOOP_SECONDS + EPS;
if (wholeName) wholeName.textContent = all || !ok ? 'Whole song' : 'Longest piece';
if (wholeSub) wholeSub.textContent = !ok ? '' : all ? lasts(d) : 'the first ' + lasts(longest);
}
}
if (pickCard) pickCard.addEventListener('click', function () {
if (pickCard.disabled || litNow === 'pick') return;
var p = h.hasTrack() ? pickNow() : null;
if (!p) return;
choose('pick');
if (isPick(p) || isPick(beatsPick)) { sync(); return; }
setPick(p);
sync();
});
var past = [], ahead = [], pending = null, gliding = null, holding = false, quiet = 0;
var undoBtn = $('musicUndo'), redoBtn = $('musicRedo');
function loopStep() {
var t = loopNow(), tp = h.tempo ? h.tempo() : null, o = tp ? copyOf(tp) : null;
if (o) delete o.snap;
return { start: t.start, end: t.end, ms: h.crossfade(), cut: !!(h.cut && h.cut()), tempo: o, follow: followOf(), pick: beatsPick, chosen: chosen };
}
function sameTempo(a, b) {
if (!a || !b) return !a && !b;
return a.bpm === b.bpm && a.phase === b.phase && !!a.heard === !!b.heard && a.by === b.by && a.bar === b.bar && a.barBy === b.barBy;
}
function followOf() { var f = h.follow ? h.follow() : null; return f ? { near: f.near, times: f.times, turns: f.turns, marks: (f.marks || []).slice(), off: !!f.off } : null; }
function sameFollow(a, b) { return JSON.stringify(a && !a.off ? a : null) === JSON.stringify(b && !b.off ? b : null); }
function sameStep(a, b) { return near(a.start, b.start) && near(a.end, b.end) && a.ms === b.ms && a.cut === b.cut && sameTempo(a.tempo, b.tempo) && sameFollow(a.follow, b.follow); }
function before() { if (!quiet && !pending && h.hasTrack()) pending = loopStep(); }
function setTrim(s, e) { before(); h.setTrim(s, e); }
function setTempo(tp) { before(); h.setTempo(tp); }
function setCut(on) { before(); h.setCut(on); }
function quietly(fn) { quiet++; try { return fn(); } finally { quiet--; } }
function keep(was, now) {
if (!h.hasTrack() || sameStep(now, was)) return;
past.push(was);
if (past.length > STEPS) past.shift();
ahead = [];
}
function commit() {
if (holding || aim || !pending) { syncUndo(); return; }
var was = pending;
pending = null;
gliding = null;
keep(was, loopStep());
syncUndo();
}
function changed() { commit(); h.changed(); }
function forgetSteps() { past = []; ahead = []; pending = null; gliding = null; syncUndo(); }
function syncUndo() {
var ok = h.hasTrack(), u = !(ok && past.length > 0), r = !(ok && ahead.length > 0);
if (undoBtn && undoBtn.disabled !== u) undoBtn.disabled = u;
if (redoBtn && redoBtn.disabled !== r) redoBtn.disabled = r;
}
function putStep(st) {
var was = h.crossfade(), cutWas = !!(h.cut && h.cut());
stopGlide();
quietly(function () {
h.setTrim(st.start, st.end);
setFade(st.ms);
if (h.setCut && cutWas !== st.cut) h.setCut(st.cut);
if (h.setTempo) {
var cur = h.tempo ? h.tempo() : null, tp = st.tempo ? copyOf(st.tempo) : null;
if (tp && cur && cur.snap === false) tp.snap = false;
if (!sameTempo(cur, tp)) h.setTempo(tp);
}
if (h.setFollow && !sameFollow(followOf(), st.follow)) h.setFollow(tidy(st.follow));
});
beatsPick = st.pick;
chosen = st.chosen;
h.refresh();
h.changed();
if (was !== st.ms || cutWas !== st.cut) rejoin();
sync();
}
function land() {
if (!aim) return;
var a = aim;
stopGlide();
h.setTrim(a[0], a[1]);
h.refresh();
changed();
}
function undoStep() { land(); if (!past.length || !h.hasTrack()) return; ahead.push(loopStep()); putStep(past.pop()); }
function redoStep() { land(); if (!ahead.length || !h.hasTrack()) return; past.push(loopStep()); putStep(ahead.pop()); }
[[undoBtn, undoStep, redoBtn], [redoBtn, redoStep, undoBtn]].forEach(function (pr) {
if (pr[0]) pr[0].addEventListener('click', function () {
if (pr[0].disabled) return;
pr[1]();
if (pr[0].disabled && pr[2] && !pr[2].disabled) pr[2].focus();
});
});
if (detail) detail.addEventListener('pointerdown', function () { holding = true; }, true);
function lift() { if (!holding) return; holding = false; setTimeout(commit, 0); }
document.addEventListener('pointerup', lift, true);
document.addEventListener('pointercancel', lift, true);
global.addEventListener('blur', lift);
function binned(song) {
if (!song || !h.say) return;
var kp = past, ka = ahead;
past = []; ahead = []; pending = null;
syncUndo();
h.say('Song removed', { label: 'Undo', onClick: function () {
var ok = !h.hasTrack();
if (ok) { song.put(); ok = h.hasTrack(); }
if (!ok) { h.say('Couldn’t restore that'); return; }
past = kp; ahead = ka; pending = null;
sync();
h.say('Song restored', { label: 'Redo', onClick: function () { if (h.hasTrack()) song.drop(); } });
} });
}
function matchDrawing() {
var secs = h.drawingSeconds();
if (!h.hasTrack() || !(secs > 0)) return false;
var t = h.trim(), len = T.loopLength(secs + h.crossfade() / 1000, t.duration), s = t.start, e = s + len;
if (e > t.duration) { e = t.duration; s = Math.max(0, e - len); }
setTrim(s, e);
touched();
h.refresh();
changed();
return true;
}
if (fit) fit.addEventListener('click', function () { if (matchDrawing()) { choose('fit'); sync(); } });
if (whole) whole.addEventListener('click', function () {
if (!h.hasTrack()) return;
choose('whole');
setTrim(0, Math.min(h.trim().duration, T.MAX_LOOP_SECONDS));
if (isSong(h.trim())) {
if (h.crossfade() > 0) setFade(0);
var f = followOf();
if (h.follow && FT && !(f && f.off)) setFollow({ times: 0 });
}
touched();
h.refresh();
changed();
});
var previewBtn = $('previewLoopBtn'), seamBtn = $('testSeamBtn');
var pv = { on: false, mode: null, engine: null, el: null, tick: null, backstop: null };
var clickBtn = $('musicClickBtn'), clickOn = false, beatDone = {}, beatClip = null, beatsSet = [];
function showAt(song) {
if (!(h.trim().duration > 0)) return;
if (tl) tl.playhead(song);
if (rv) rv.playhead(song);
}
function every(fn) { if (pv.tick) clearInterval(pv.tick); pv.tick = setInterval(function () { if (pv.on) fn(); }, 30); }
function stopPreview() {
pv.on = false;
clearTimeout(retimeT);
retimeT = null;
h.setPreviewing(false);
if (pv.tick) clearInterval(pv.tick);
if (pv.backstop) clearTimeout(pv.backstop);
pv.tick = pv.backstop = null;
if (pv.el) { try { pv.el.pause(); } catch (e) {} pv.el = null; }
if (!h.playing()) {
h.loop.stop();
var a = h.audio();
if (a) { try { a.pause(); } catch (e) {} }
if (global.SkriblAudioSession) global.SkriblAudioSession.release();
}
pv.mode = pv.engine = null;
beatsOff();
beatsSet = [];
pv.from = null;
beatDone = {};
if (tl) tl.playhead(null);
if (rv) rv.playhead(null);
syncHear();
}
function begin(mode) {
stopPreview();
if (global.SkriblAudioSession) global.SkriblAudioSession.claim();
pv.on = true;
pv.mode = mode;
h.setPreviewing(true);
syncHear();
}
function syncHear(secs) {
var looping = pv.on && pv.mode === 'loop';
if (previewBtn) {
twoLines(previewBtn, looping ? 'Stop' : 'Hear', once ? 'the tune' : h.hasTrack() && isSong(h.trim()) ? 'the song' : 'the loop');
previewBtn.classList.toggle('playing', looping);
previewBtn.disabled = !h.hasTrack();
}
if (seamBtn) seamBtn.textContent = pv.on && pv.mode === 'seam' ? 'Stop' : 'Hear the restart';
syncClick();
syncPlay(secs);
}
var retimeT = null;
function retime() {
if (!pv.on || pv.mode !== 'loop' || pv.engine !== 'wa' || !h.loop.playing()) return;
var dur = h.loop.duration ? h.loop.duration() : 0;
if (!(dur > 0)) return;
clearTimeout(retimeT);
retimeT = setTimeout(function () {
retimeT = null;
if (pv.on && pv.mode === 'loop' && pv.engine === 'wa') { h.loop.start(function () { if (pv.on) loopNative(); }, 0); beatsAgain(0); }
}, Math.max(0, (dur - h.loop.elapsed()) * 1000 - 10));
}
function baked() { return h.buffer() ? h.clip() : null; }
function clipElement(c, at) {
var a = new Audio(c.dataUrl);
a.loop = !once;
if (once) a.addEventListener('ended', function () { if (pv.el === a) stopPreview(); });
if (at > 0) { try { a.currentTime = at; } catch (e) {} }
a.play().catch(function () {});
pv.el = a;
pv.engine = 'clip';
return a;
}
function loopNative() {
if (!pv.on) return;
var c = baked();
if (c) {
var el = clipElement(c, 0);
every(function () { showAt(h.trim().start + el.currentTime); });
return;
}
var a = h.audio();
if (!a) { stopPreview(); return; }
pv.engine = 'track';
try { a.muted = false; a.currentTime = h.trim().start; } catch (e) {}
a.play().catch(function () {});
every(function () {
var t = h.trim();
if (a.currentTime >= t.end - 0.05) {
if (once) { stopPreview(); return; }
a.currentTime = t.start; a.play().catch(function () {});
}
showAt(a.currentTime);
});
}
function startLoop(offset) {
if (!h.hasTrack()) return;
begin('loop');
var handedOff = false;
var fallback = function () {
if (handedOff || !pv.on || pv.mode !== 'loop') return;
handedOff = true;
loopNative();
};
if (h.loop.start(fallback, offset || 0)) {
pv.engine = 'wa';
var was = -1;
every(function () {
if (!h.loop.playing()) return;
var e = h.loop.elapsed(), d = h.loop.duration ? h.loop.duration() : 0;
if (once && d > 0 && (e > d - 0.06 || e + 0.25 < was)) { stopPreview(); return; }
was = e;
showAt(h.trim().start + e); beats();
});
beatsAgain(offset);
return;
}
fallback();
}
function startSeam() {
if (!h.hasTrack()) return;
begin('seam');
var t = h.trim(), c = baked();
var lead = Math.min(SEAM, c ? c.duration : t.end - t.start);
var wrapped = false, last = -1;
pv.backstop = setTimeout(stopPreview, (2 * lead + 3) * 1000);
if (c) {
var el = clipElement(c, Math.max(0, c.duration - lead));
every(function () {
var now = el.currentTime;
if (now + 0.25 < last) wrapped = true;
last = now;
showAt(h.trim().start + now);
if (wrapped && now >= lead) stopPreview();
});
return;
}
var a = h.audio();
if (!a) { stopPreview(); return; }
pv.engine = 'track';
try { a.muted = false; a.currentTime = Math.max(t.start, t.end - lead); } catch (e) {}
a.play().catch(function () {});
every(function () {
var tr = h.trim();
if (!wrapped && a.currentTime >= tr.end - 0.05) { wrapped = true; a.currentTime = tr.start; }
showAt(a.currentTime);
if (wrapped && a.currentTime >= tr.start + lead) stopPreview();
});
}
if (previewBtn) previewBtn.addEventListener('click', function () {
if (pv.on && pv.mode === 'loop') stopPreview(); else startLoop(0);
});
if (seamBtn) seamBtn.addEventListener('click', function () {
if (pv.on && pv.mode === 'seam') stopPreview(); else startSeam();
});
function syncClick() {
if (!clickBtn) return;
var can = h.hasTrack() && !!tempo();
if (clickBtn.disabled !== !can) clickBtn.disabled = !can;
var on = String(clickOn);
if (clickBtn.getAttribute('aria-pressed') !== on) clickBtn.setAttribute('aria-pressed', on);
}
if (clickBtn) clickBtn.addEventListener('click', function () {
clickOn = !clickOn;
var c = h.loop.ctx ? h.loop.ctx() : null;
if (!clickOn) beatsOff(true);
else if (c && c.state === 'running') beatsSet.forEach(function (x) { if (!x.tick && x.when > c.currentTime + 0.005) x.tick = tick(c, x.when, x.bar); });
syncClick();
if (c && c.state === 'suspended' && c.resume) { try { c.resume(); } catch (e) {} }
});
function tick(c, at, bar) {
try {
var o = c.createOscillator(), g = c.createGain();
o.type = 'sine';
o.frequency.setValueAtTime(bar ? 1568 : 1175, at);
g.gain.setValueAtTime(0.0001, at);
g.gain.exponentialRampToValueAtTime(bar ? 0.3 : 0.2, at + 0.002);
g.gain.exponentialRampToValueAtTime(0.0001, at + 0.055);
o.connect(g); g.connect(c.destination);
o.start(at); o.stop(at + 0.07);
return { o: o, g: g, at: at };
} catch (e) { return null; }
}
function beatsOff(keepLights) {
var c = h.loop.ctx ? h.loop.ctx() : null, now = c ? c.currentTime : 0;
beatsSet = beatsSet.filter(function (x) {
if (x.when <= now) return true;
if (x.tick) { try { x.tick.g.disconnect(); x.tick.o.stop(0); } catch (e) {} x.tick = null; }
if (!keepLights && x.lit) { clearTimeout(x.lit); x.lit = null; }
return !!x.lit;
});
}
function beatsAgain(off) { beatsOff(); beatDone = {}; beatClip = null; pv.from = null; pv.off = off || 0; beats(); }
var BEAT_AHEAD = 0.5;
function beats() {
var c = h.loop.ctx ? h.loop.ctx() : null, tp = tempo();
if (!pv.on || pv.mode !== 'loop' || pv.engine !== 'wa' || !c || c.state !== 'running' || !tp || !h.loop.playing()) return;
var dur = h.loop.duration ? h.loop.duration() : 0;
if (!(dur > 0)) return;
var t = h.trim(), key = t.start + '|' + t.end + '|' + h.crossfade() + '|' + !!(h.cut && h.cut());
if (!beatClip || beatClip.key !== key) beatClip = { key: key, start: t.start + cutNow() };
var now = c.currentTime, el = h.loop.elapsed();
for (var again = 0; again < 3 && c.currentTime !== now; again++) { now = c.currentTime; el = h.loop.elapsed(); }
var p = 60 / tp.bpm, nb = inBar(tp), clip0 = beatClip.start, base = now - el;
var lead = (global.SkriblAudioLoop && global.SkriblAudioLoop.LEAD) || 0.03;
if (pv.from == null) pv.from = base + (pv.off || 0) + lead;
var s0 = pv.from;
if (clickBtn) clickBtn._soundFrom = s0;
var k0 = Math.round((t.start - tp.phase) / p), k1 = Math.ceil((clip0 - tp.phase) / p - 1e-6);
beatsSet = beatsSet.filter(function (x) { return x.when > now - 0.5; });
var last = beatsSet.length ? beatsSet[beatsSet.length - 1].when : -1;
for (var pass = 0; pass < 2; pass++) {
for (var k = k1; k < k1 + 4096; k++) {
var u = tp.phase + k * p - clip0;
if (u >= dur - 1e-4) break;
var at = base + pass * dur + u, when = at;
if (at < s0 && at > s0 - lead - 0.004) {
if (now > s0 + 0.004) continue;
when = Math.max(s0, now);
if (when - last < 0.6 * p) continue;
}
if (when < now - 0.004 || when > now + BEAT_AHEAD || when - last < 0.1) continue;
var id = Math.round(at * 1000);
if (beatDone[id] || beatDone[id - 1] || beatDone[id + 1]) continue;
beatDone[id] = 1;
var bar = ((k - k0) % nb + nb) % nb === 0, set = { when: when, bar: bar, tick: null, lit: null };
if (clickOn) set.tick = tick(c, when, bar);
if (tl && tl.pulse) light(set, tp.phase + k * p, bar, heardIn(c, when, now));
beatsSet.push(set); last = when;
}
}
var old = Math.round((now - 2) * 1000);
for (var kk in beatDone) if (+kk < old) delete beatDone[kk];
}
function heardIn(c, at, now) {
var ts = c.getOutputTimestamp ? c.getOutputTimestamp() : null, perf = global.performance;
if (ts && ts.contextTime > 0 && ts.performanceTime > 0 && perf) return Math.max(0, ts.performanceTime + (at - ts.contextTime) * 1000 - perf.now());
return Math.max(0, (at + (h.loop.latency ? h.loop.latency() : 0) - now) * 1000);
}
function light(x, song, bar, ms) {
var tries = 0;
x.lit = setTimeout(function due() {
if (!(pv.on && pv.mode === 'loop')) return;
var c = h.loop.ctx ? h.loop.ctx() : null, left = c ? heardIn(c, x.when, c.currentTime) : 0;
if (left > 3 && tries++ < 2) { x.lit = setTimeout(due, left); return; }
x.lit = null;
tl.pulse(song, bar);
}, ms);
}
var play = $('musicPlayBtn');
function drawn(secs) {
var b = h.playButton ? h.playButton() : null;
return b && !b.disabled && (secs != null ? secs : h.drawingSeconds()) > 0 ? b : null;
}
function syncPlay(secs) {
if (!play) return;
var b = drawn(secs), on = h.playing();
play.disabled = !h.hasTrack() || (!b && !on);
play.classList.toggle('playing', on);
twoLines(play, on ? 'Stop' : 'Play', (on ? 'the ' : 'with my ') + work);
}
if (play) play.addEventListener('click', function () {
var b = drawn();
if (h.playing()) { var pb = h.playButton && h.playButton(); if (pb) pb.click(); }
else if (b) { if (pv.on) stopPreview(); b.click(); }
syncPlay();
});
var pb0 = h.playButton ? h.playButton() : null;
if (pb0 && global.MutationObserver) new MutationObserver(function () { syncPlay(); }).observe(pb0, { attributes: true, attributeFilter: ['class', 'disabled'] });
if (panel && global.MutationObserver) new MutationObserver(function () { if (!panel.hidden) sync(); })
.observe(panel, { attributes: true, attributeFilter: ['hidden'] });
var tapBtn = $('musicTapBtn'), tapWords = $('musicTapWords'), tempoLine = $('musicTempo');
var taps = [], tapT = null, tapNote = '';
function tempo() { return tempoFrom(h.tempo ? h.tempo() : null); }
function beatSecs() { var tp = tempo(); return tp ? 60 / tp.bpm : 0; }
function counts() { var n = inBar(tempo()); return BARS.map(function (k) { return k * n; }); }
function lenFor(n) { var want = n * beatSecs(), xf = h.crossfade() / 1000; return xf <= want ? want + xf : 2 * want; }
function songNow() {
if (!pv.on || pv.mode !== 'loop') return null;
var t = h.trim(), a = h.audio();
if (pv.engine === 'wa' && h.loop.playing()) return t.start + h.loop.elapsed() - (h.loop.latency ? h.loop.latency() : 0);
if (pv.engine === 'clip' && pv.el) return t.start + pv.el.currentTime;
if (pv.engine === 'track' && a) return a.currentTime;
return null;
}
function gapsOf(ts) {
var g = [];
for (var i = 1; i < ts.length; i++) {
var d = (ts[i].at - ts[i - 1].at) / 1000;
if (d >= 0.2 && d <= 2) g.push(d);
}
return g;
}
function beatOf(ts) {
var g = gapsOf(ts), m = median(g), near = g.filter(function (d) { return d >= m * 0.8 && d <= m * 1.25; });
return near.length ? near.reduce(function (a, d) { return a + d; }, 0) / near.length : m;
}
function settle() {
tapT = null;
var m = beatOf(taps);
if (taps.length >= 4 && m > 0) {
var bpm = Math.round(60 / m), p = 60 / bpm, x = 0, y = 0, n = 0, run = [];
taps.forEach(function (tp) {
if (tp.song == null) return;
if (run.length && tp.song < run[run.length - 1].song) run = [];
run.push(tp);
});
run.forEach(function (tp) { var a = 2 * Math.PI * tp.song / p; x += Math.cos(a); y += Math.sin(a); n++; });
var ph = n ? ((Math.atan2(y, x) / (2 * Math.PI)) * p + p) % p : 0;
var next = { bpm: bpm, phase: Math.round(ph * 10000) / 10000 }, was = tempo();
if (was && !snapOn()) next.snap = false;
if ((was ? inBar(was) : earsHeard ? earsHeard.bar : 4) === 3) next.bar = 3;
if (was && was.barBy) next.barBy = was.barBy;
if (h.setTempo) setTempo(next);
tapNote = '';
changed();
} else tapNote = taps.length ? 'Four taps or more, in time with the music.' : '';
taps = [];
sync();
}
function syncTap() {
if (!tapBtn) return;
var listening = !!tapT, tp = tempo(), m = beatOf(taps);
tapBtn.classList.toggle('tapping', listening);
tapBtn.disabled = !h.hasTrack();
if (tapWords) tapWords.textContent = listening ? 'Keep tapping' : 'Tap the beat';
if (!tempoLine) return;
var html = listening
? (taps.length >= 2 && m > 0 ? taps.length + ' taps, about <b>' + Math.round(60 / m) + '</b> a minute' : 'Keep tapping along with the beat.')
: tapNote || (tp ? '<b>' + bpmSays(tp) + ' beats a minute</b>'
+ (tp.by === 'end' ? ', set by the loop\u2019s end\u00a0\u00b7 tap to change it'
: tp.heard ? ', heard by ' + ((window.SKRIBL_WORDS || {}).app || 'Skribl') + '\u00a0\u00b7 tap to change it' : '\u00a0\u00b7 tap again to change it')
: ears ? 'Listening for the beat\u2026'
: earsHeard === false ? ((window.SKRIBL_WORDS || {}).app || 'Skribl') + ' didn\u2019t hear a steady beat. Tap along with the music to count one.'
: 'Tap along with the music to count its beats.');
if (tempoLine._html !== html) { tempoLine.innerHTML = html; tempoLine._html = html; }
}
if (tapBtn) tapBtn.addEventListener('click', function () {
if (!h.hasTrack()) return;
clearTimeout(tapT);
tapT = setTimeout(settle, TAP_IDLE_MS);
tapNote = '';
if (!(pv.on && pv.mode === 'loop')) {
if (h.playing()) { var pb = h.playButton && h.playButton(); if (pb) pb.click(); }
taps = [];
startLoop(0);
} else taps.push({ at: global.performance.now(), song: songNow() });
syncTap();
});
var beatsRow = $('musicBeatsRow'), beatsSeg = $('musicBeatsSeg');
function ours() {
var tp = tempo();
return !!earsHeard && !!tp && !!tp.heard && (isPick(pickNow()) || isPick(beatsPick));
}
function repick(c, t) {
var now = heard(t, h.crossfade()), want = c * earsHeard.period, a = t.start + now - want;
var P = global.SkriblEars.pick(earsHeard, { duration: t.duration, target: want, maxLoop: T.LOOP_SECONDS,
minLoop: T.MIN_LOOP_SECONDS, fadeMs: PICK_FADE_MS, from: Math.max(0, Math.min(t.start, a)), to: Math.max(t.start, a), near: t.start,
bar: inBar(tempo()) });
return P && P.beats === c ? fromEars(P, 0) : null;
}
function roomFor(c) {
var p = beatSecs(), xf = h.crossfade() / 1000;
return p > 0 && c * p + xf <= Math.min(T.LOOP_SECONDS, h.trim().duration) + EPS;
}
function syncBeats() {
if (!beatsRow || !beatsSeg) return;
var tp = h.hasTrack() ? tempo() : null, c = countOf(), any = false, btns = beatsSeg.querySelectorAll('button'), cs = counts();
for (var i = 0; i < btns.length; i++) {
var n = cs[i], fit = !!tp && roomFor(n);
if (+btns[i].dataset.beats !== n) { btns[i].dataset.beats = String(n); btns[i].textContent = String(n); }
if (btns[i].hidden !== !fit) btns[i].hidden = btns[i].disabled = !fit;
any = any || fit;
btns[i].classList.toggle('on', fit && n === c);
}
if (beatsRow.hidden !== !any) { beatsRow.hidden = !any; if (any) glideIn(beatsRow, 'y'); }
}
if (beatsSeg) beatsSeg.addEventListener('click', function (ev) {
var b = ev.target && ev.target.closest && ev.target.closest('button[data-beats]'), c = b ? +b.dataset.beats : 0;
if (!b || b.disabled || !h.hasTrack() || !tempo() || c === countOf()) return;
var t = loopNow(), P = ours() ? repick(c, t) : null, s, e;
if (P) {
if (h.crossfade() !== P.ms) { setFade(P.ms); rejoin(); }
if (h.setTempo) setTempo(P.tempo);
s = P.start; e = P.end;
beatsPick = { start: s, end: e, ms: P.ms };
choose('pick');
} else {
var p = beatSecs(), len = lenFor(c);
s = t.start;
if (s + len > t.duration + EPS) s = Math.max(0, s - Math.ceil((s + len - t.duration) / p - 1e-9) * p);
e = s + len;
}
glideTo(s, e);
});
var snapSw = $('musicSnap');
var SNAP_SAYS = { on: 'Snap to the beat: on. A dragged end lands on the nearest beat.',
off: 'Snap to the beat: off. Ends stay where you let them go.',
none: 'Snap to the beat, once there is a beat' };
function syncSnap() {
if (!snapSw) return;
var tp = tempo(), lit = String(!!tp && snapOn()), w = !tp ? SNAP_SAYS.none : lit === 'true' ? SNAP_SAYS.on : SNAP_SAYS.off;
if (snapSw.disabled !== !tp) snapSw.disabled = !tp;
if (snapSw.getAttribute('aria-pressed') !== lit) snapSw.setAttribute('aria-pressed', lit);
if (snapSw._skTitle !== w) {
snapSw._skTitle = w;
if (snapSw.hasAttribute('data-tip')) snapSw.setAttribute('data-tip', w); else snapSw.title = w;
}
}
if (snapSw) snapSw.addEventListener('click', function () {
var tp = tempo();
if (!tp || !h.setTempo) return;
var n = copyOf(tp);
if (tp.snap !== false) n.snap = false; else delete n.snap;
setTempo(n);
changed();
sync();
});
var barRow = $('musicBarRow'), barSeg = $('musicBarSeg'), barSays = $('musicBarSays');
function barWords(tp) {
if (tp.barBy === 'you') return 'set by you';
return inBar(tp) === 3 || tp.heard || (earsHeard && earsHeard.bar === inBar(tp)) ? 'heard by ' + ((window.SKRIBL_WORDS || {}).app || 'Skribl') : '';
}
function syncBar() {
if (!barRow) return;
var tp = h.hasTrack() ? tempo() : null;
if (barRow.hidden !== !tp) { barRow.hidden = !tp; if (tp) glideIn(barRow, 'y'); }
if (!tp) return;
if (barSeg) [].forEach.call(barSeg.querySelectorAll('button[data-bar]'), function (b) {
var on = +b.dataset.bar === inBar(tp);
if (b.classList.contains('on') !== on) b.classList.toggle('on', on);
});
var w = barWords(tp);
if (barSays && barSays.textContent !== w) barSays.textContent = w;
}
if (barSeg) barSeg.addEventListener('click', function (ev) {
var b = ev.target && ev.target.closest && ev.target.closest('button[data-bar]'), tp = tempo(), k = b ? +b.dataset.bar : 0;
if (!b || !tp || !h.setTempo || (k !== 3 && k !== 4) || k === inBar(tp)) return;
var n = copyOf(tp);
if (k === 3) n.bar = 3; else delete n.bar;
if (earsHeard && earsHeard.bar === k) delete n.barBy; else n.barBy = 'you';
setTempo(n);
h.refresh();
changed();
sync();
});
var cf = $('crossfadeSlider'), cfVal = $('crossfadeVal');
var smooth = $('musicSmooth'), smoothSub = $('musicSmoothSub'), lastFade = PICK_FADE_MS;
function setFade(ms) {
before();
h.setCrossfade(ms);
if (ms > 0) lastFade = ms;
syncCrossfade();
}
function syncCrossfade() {
var ms = h.crossfade(), s = (ms / 1000).toFixed(2) + 's';
if (cf) { cf.value = ms; fill(cf); }
if (cfVal) cfVal.textContent = ms > 0 ? s : 'Off';
setOn(smooth, ms > 0);
if (smoothSub) smoothSub.textContent = ms > 0
? 'The end fades into the start over ' + s + ', which makes the loop ' + s + ' shorter.'
: 'A clean cut back to the start.';
}
function rejoin() {
clearTimeout(retimeT);
retimeT = null;
if (pv.on) {
if (pv.mode === 'seam') startSeam();
else if (pv.engine === 'wa' && h.loop.playing()) { var at = h.loop.elapsed(); h.loop.start(function () { if (pv.on) loopNative(); }, at); beatsAgain(at); }
else startLoop(0);
} else if (h.loop.playing()) h.loop.start(null, h.loop.elapsed());
}
function fadeTo(ms) {
setFade(ms);
touched();
h.refresh();
changed();
rejoin();
}
if (cf) {
cf.addEventListener('input', function () { fadeTo(parseInt(cf.value, 10) || 0); });
if (nudgers) nudgers(cf, { step: 5 });
}
if (smooth) smooth.addEventListener('click', function () {
if (h.hasTrack()) fadeTo(h.crossfade() > 0 ? 0 : lastFade);
});
syncCrossfade();
var FT = global.SkriblMusicFit, ftCard = $('musicInTime'), ftOn = $('musicInTimeOn'), ftSub = $('musicInTimeSub'), ftMore = $('musicInTimeMore');
var ftNear = $('musicInTimeNear'), ftVal = $('musicInTimeVal'), ftNearRow = $('musicInTimeNearRow'), ftHint = $('musicInTimeHint');
var ftTimes = $('musicInTimeTimes'), ftTimesLbl = $('musicInTimeTimesLbl'), ftTimesRow = $('musicInTimeTimesRow'), ftFewer = $('musicInTimeFewer'), ftRound = $('musicInTimeAgain');
var inHand = null, ftLine = $('musicInTimeLine'), ftAt = $('musicInTimeAt'), ftEarlier = $('musicInTimeEarlier'), ftLater = $('musicInTimeLater'), ftFree = $('musicInTimeFree'), ftPick = $('musicInTimePick');
function following() { var f = h.follow ? h.follow() : null; return f && !f.off && !!FT && h.enabled() ? f : null; }
function timesNow(len, secs) { var f = following(); return f ? Math.min(FT.most(len), f.times || FT.timesFor(secs, len)) : 1; }
function songFit() { var o = loopIs(); o.tempo = tempo(); o.points = h.points ? h.points() : 0; return o; }
var turnsKey = null, turnsWere = null;
function turnsOf(secs) {
var f = following(), o = songFit(), tp = o.tempo || {}, k;
if (!f || !isSong(h.trim())) return { n: 1, most: 1, may: false };
if (secs == null) secs = h.drawingSeconds();
k = [secs, o.len, o.start, tp.bpm, tp.phase, tp.bar, o.points, f.turns].join();
if (k !== turnsKey) { turnsKey = k; turnsWere = { n: FT.turns(secs, o, f.turns), most: FT.turnsMost(secs, o), may: FT.turnsFor(secs, o) > 1 }; }
return turnsWere;
}
function turnsNow() { return turnsOf().n; }
function perTurn() { return lineCount() / turnsNow(); }
function starts(n) { return n % perTurn() === 0; }
function turnSeen() {
var n = turnsNow(), v = tl && tl.view(), o = loopIs(), b, k = 0;
if (n < 2) return 0;
if (inHand != null) return Math.floor(inHand / perTurn());
if (!v || v.span > o.len * 0.9) return 0;
b = FT.begins(songFit(), n);
while (k + 1 < n && b[k + 1] <= v.v0 + v.span / 2 - o.start) k++;
return k;
}
function tidy(f) {
if (!f) return null;
var o = { near: f.near == null ? 100 : f.near };
if (f.times) o.times = f.times;
if (f.turns) o.turns = f.turns;
if (f.marks && f.marks.length) o.marks = f.marks;
if (f.off) o.off = true;
return o;
}
function setFollow(ch) {
var f = followOf() || { near: 100 };
for (var k in ch) f[k] = ch[k];
before();
h.setFollow(tidy(f));
h.refresh();
}
function followed(ch) { setFollow(ch); changed(); sync(); }
function loopIs() { return { len: heard(h.trim(), h.crossfade()), start: h.trim().start }; }
function markLine(n, t) {
var f = followOf();
if (!f) return;
var turns = turnsNow(), per = lineCount() / turns, turn = Math.floor(n / per);
var m = f.marks.filter(function (x) { return x[0] !== n - turn * per || (x[3] || 0) !== turn; }), put = t != null ? marksNow() : null;
if (put) {
var own = turns > 1 ? FT.stretch(songFit(), turns, turn) : null;
t = Math.max(own ? own.from : 0, own ? Math.min(t, own.from + own.len - 0.06) : t);
t = Math.max(t, (own ? own.from : 0) + FT.room(n - turn * per));
for (var k in put) {
if (+k < n) t = Math.max(t, put[k] + FT.room(n - k));
else if (+k > n) t = Math.min(t, put[k] - FT.room(k - n));
}
m.push(FT.mark(n - turn * per, t, loopIs(), turn));
}
m.sort(function (a, b) { return (a[3] || 0) - (b[3] || 0) || a[0] - b[0]; });
setFollow({ marks: m });
if (tl) tl.draw();
syncInTime(h.drawingSeconds());
}
function marksNow() { return following() && h.linesPut ? h.linesPut() : {}; }
function placesNow() {
if (!snapOn()) return null;
var o = loopIs(), S = FT.slots({ len: o.len, start: o.start, tempo: tempo() }, timesNow(o.len, h.drawingSeconds()));
return S ? S.filter(function (s) { return s.w < 2; }).map(function (s) { return s.t; }) : null;
}
function moment(t) {
if (!isSong(h.trim())) return t.toFixed(2) + 's';
var c = Math.round(t * 100), s = c % 6000;
return Math.floor(c / 6000) + ':' + (s < 1000 ? '0' : '') + (s / 100).toFixed(2);
}
var laneIs = null, laneWas = null;
function laneNow() {
var k = h.laneKey ? h.laneKey() : null;
if (!laneIs || k == null || k !== laneWas) { laneWas = k; laneIs = h.lane(); }
return laneIs;
}
function lineAt(n) {
var m = laneNow().marks.filter(function (q) { return q[4] === n; })[0];
return m ? m[0] : null;
}
function lineCount() { return laneNow().marks.reduce(function (k, q) { return q[4] != null ? Math.max(k, q[4] + 1) : k; }, 0); }
function takeLine(n) {
if (n != null && !following()) return;
inHand = n;
syncInTime(h.drawingSeconds());
if (tl) { if (inHand != null) tl.seeLine(inHand); else tl.draw(); }
}
function nudgeLine(dir) {
var t = inHand != null && !starts(inHand) ? lineAt(inHand) : null, P = placesNow(), step = stepNow(), to;
if (t == null) return;
if (P) to = dir > 0 ? P.filter(function (p) { return p > t + 0.004; })[0] : P.filter(function (p) { return p < t - 0.004; }).pop();
else to = t + dir * (step > 0 && step < 2 ? step : 0.1);
if (to == null || !(to > 0.04) || !(to < laneNow().seconds - 0.05)) return;
markLine(inHand, to);
changed();
sync();
if (tl) { tl.seeLine(inHand); tl.showLine(inHand); }
}
function chooseLine(n, way) {
var c = lineCount();
if (!following() || perTurn() < 2) return;
n = (n + c) % c;
inHand = starts(n) ? (n + (way < 0 ? c - 1 : 1)) % c : n;
sync();
if (tl) { tl.seeLine(inHand); tl.showLine(inHand); }
}
var folded = false;
function foldMore() {
if (folded) return;
if (still() || !ftMore.animate || !ftMore.offsetParent) { ftMore.hidden = true; return; }
folded = true;
ftMore.style.overflow = 'hidden';
var an = ftMore.animate([{ height: global.getComputedStyle(ftMore).height, opacity: 1 }, { height: '0px', opacity: 0 }], { duration: 200, easing: 'cubic-bezier(.4, 0, .2, 1)' });
an.onfinish = function () { ftMore.style.overflow = ''; if (folded) { folded = false; ftMore.hidden = true; } };
an.oncancel = function () { ftMore.style.overflow = ''; };
}
function syncInTime(secs) {
if (!ftCard) return;
var show = !!FT && !!h.follow && h.hasTrack() && h.enabled() && secs > 0, f = show ? following() : null, len = show ? heard(h.trim(), h.crossfade()) : 0;
if (ftCard.hidden === show) ftCard.hidden = !show;
if (!f) inHand = null;
if (!show) { if (h.lineLit) h.lineLit(null); return; }
setOn(ftOn, !!f);
var beat = !!tempo(), put = f && f.marks ? marksNow() : {}, marks = Object.keys(put).length;
var says = !f ? 'Your ' + work + ' keeps its own pace' + (isSong(h.trim()) && len > secs ? ', then rests while the song plays on.' : '.') : !beat ? 'It lasts as long as the music.'
: f.near ? 'It lasts as long, and its lines start on the beat.' : 'It lasts as long, at your own timing.';
if (ftSub.textContent !== says) ftSub.textContent = says;
if (!f) { if (h.lineLit) h.lineLit(null); if (!ftMore.hidden) foldMore(); return; }
if (ftMore.hidden || folded) { folded = false; if (ftMore.getAnimations) ftMore.getAnimations().forEach(function (a) { a.cancel(); }); ftMore.hidden = false; glideIn(ftMore, 'y'); }
if (ftNearRow.hidden === beat) ftNearRow.hidden = !beat;
if (+ftNear.value !== f.near) ftNear.value = f.near;
fill(ftNear);
if (ftVal.textContent !== f.near + '%') ftVal.textContent = f.near + '%';
var turns = turnsOf(secs), again = turns.may, n = again ? turns.n : timesNow(len, secs), many = again || !!f.times || secs >= 1.5 * len, lbl = again ? 'Draws itself' : 'Goes round';
if (ftTimesRow.hidden === many) ftTimesRow.hidden = !many;
if (ftTimesLbl.textContent !== lbl) ftTimesLbl.textContent = lbl;
if (ftTimes.textContent !== n + (n === 1 ? ' time' : ' times')) ftTimes.textContent = n + (n === 1 ? ' time' : ' times');
ftFewer.disabled = n <= 1;
ftRound.disabled = n >= (again ? turns.most : FT.most(len));
var at = inHand != null ? lineAt(inHand) : null, first = at != null && starts(inHand);
if (at == null) inHand = null;
if (h.lineLit) h.lineLit(inHand);
if (ftLine.hidden === (at != null)) ftLine.hidden = at == null;
if (at != null) {
var name = 'Line ' + (inHand + 1) + ' \u00b7 ' + moment(at), placed = put[inHand] != null;
if (ftAt.textContent !== name) ftAt.textContent = name;
ftFree.disabled = !placed;
ftEarlier.disabled = ftLater.disabled = first;
}
var hint = at != null ? first ? again && n > 1 ? 'Your first line starts each time, so it stays.' : 'Your first line starts the music, so it stays.' : '' : marks ? marks === 1 ? 'One line is where you put it.' : marks + ' lines are where you put them.'
: 'Want a line at a certain moment? ' + (h.lineTap && h.lineTap() ? 'Tap it on your ' + work + '.' : 'Drag it there, in the strip above.');
if (ftHint.textContent !== hint) { ftHint.textContent = hint; }
if (ftHint.hidden === !!hint) ftHint.hidden = !hint;
}
if (ftEarlier) ftEarlier.addEventListener('click', function () { nudgeLine(-1); });
if (ftLater) ftLater.addEventListener('click', function () { nudgeLine(1); });
if (ftFree) ftFree.addEventListener('click', function () { if (inHand != null) { var n = inHand; inHand = null; markLine(n, null); changed(); sync(); if (ftPick) ftPick.focus(); } });
if (ftPick) {
ftPick.addEventListener('click', function () { chooseLine((inHand || 0) + 1); });
ftPick.addEventListener('keydown', function (e) {
var d = e.key === 'ArrowRight' || e.key === 'ArrowDown' ? 1 : e.key === 'ArrowLeft' || e.key === 'ArrowUp' ? -1 : 0;
if (d) { e.preventDefault(); chooseLine((inHand || 0) + d, d); }
});
}
if (ftOn) ftOn.addEventListener('click', function () { if (h.hasTrack()) followed({ off: !!following() }); });
if (ftNear) {
ftNear.addEventListener('input', function () { followed({ near: parseInt(ftNear.value, 10) || 0 }); });
if (nudgers) nudgers(ftNear, { step: 5 });
}
[[ftFewer, -1], [ftRound, 1]].forEach(function (pr) {
if (pr[0]) pr[0].addEventListener('click', function () {
var len = heard(h.trim(), h.crossfade()), secs = h.drawingSeconds(), turns = turnsOf(secs), n = (turns.may ? turns.n : timesNow(len, secs)) + pr[1];
if (following() && n >= 1 && n <= (turns.may ? turns.most : FT.most(len))) followed(turns.may ? { turns: n } : { times: n });
});
});
var cutSw = $('musicCut'), cutSub = $('musicCutSub');
function cutNow() {
var AL = global.SkriblAudioLoop, t = h.trim();
if (!AL || !AL.cutSeconds || !h.cut || !h.cut() || !h.buffer()) return 0;
return AL.cutSeconds({ currentAudioBuffer: h.buffer(), trimStart: t.start, trimEnd: t.end, loopCrossfadeMs: h.crossfade(), cut: true });
}
function syncCut() {
if (!cutSw) return;
var on = !!(h.cut && h.cut()), d = on ? cutNow() : 0, words;
setOn(cutSw, on);
cutSw.disabled = !h.hasTrack();
if (!on) words = 'Each end cuts exactly where it is set.';
else if (h.crossfade() > 0) words = 'For a clean cut: with Smooth restart on, the restart is already smooth.';
else if (!h.buffer()) words = 'The two ends move together to where the loop joins without a click.';
else if (d === 0) words = 'The end already runs into the start without a click.';
else words = 'Both ends move ' + (Math.abs(d) < EPS ? 'under a thousandth of a second' : Math.abs(d).toFixed(3) + 's') + ' '
+ (d > 0 ? 'later' : 'earlier') + ', to where the end runs into the start without a click.';
if (cutSub && cutSub.textContent !== words) cutSub.textContent = words;
}
if (cutSw) cutSw.addEventListener('click', function () {
if (!h.hasTrack() || !h.setCut) return;
setCut(!h.cut());
touched();
h.refresh();
changed();
rejoin();
});
var sw = $('musicToggle');
if (sw) sw.addEventListener('click', function (e) {
e.stopPropagation();
var on = !h.enabled();
h.setEnabled(on);
if (!on) { stopPreview(); h.musicOff(); }
else if (h.playing()) h.musicOn();
h.syncRow();
h.changed();
});
var rvHint = $('musicRvHint');
function syncRvHint() {
if (!rvHint) return;
var w = (tempo() ? 'Line the beats up across the middle: drag either side.' : 'Drag either side to line the music up across the middle.')
+ ' Pull the dot to blend them.';
if (rvHint.textContent !== w) rvHint.textContent = w;
}
var hadBeat = false;
function sync() {
var secs = h.hasTrack() ? h.drawingSeconds() : 0;
if (!h.hasTrack()) { if (earsFor || pickedNew) forgetEars(); }
else if (h.buffer) {
var buf = h.buffer(), kept = tempo();
if (buf && buf !== earsFor && (pickedNew || !kept || kept.heard)) listenTo(buf);
}
var hasBeat = !!(h.hasTrack() && tempo()), det = global.SkriblDrawerDetent;
var turn = hasBeat !== hadBeat && det && det.holdThrough && detail && detail.offsetParent !== null;
hadBeat = hasBeat;
var writes = function () {
syncCrossfade();
syncTimes(false);
syncSteps();
syncLock();
syncLength(secs);
syncBeats();
syncHear(secs);
syncTap();
syncSnap();
syncBar();
syncInTime(secs);
};
if (turn) det.holdThrough(detail, writes, 320); else writes();
syncCut();
syncRvHint();
syncUndo();
doorWords();
if (tl) tl.draw();
if (rv) rv.draw();
fwPlace();
}
sync();
return {
sync: sync, syncCrossfade: syncCrossfade, resetView: resetView,
matchDrawing: matchDrawing, applyPick: applyPick, stopPreview: stopPreview,
playhead: function (t) { if (t == null) { if (tl) tl.playhead(null); if (rv) rv.playhead(null); } else showAt(t); },
previewing: function () { return pv.on; },
door: function () { return open; },
tempo: tempo,
lines: function () { return following() ? perTurn() : 0; },
turnSeen: turnSeen,
line: function () { return inHand; },
takeLine: takeLine,
binned: binned
};
}
global.SkriblMusicDrawer = { wire: wire, tempoFrom: tempoFrom, heard: heard, songOf: songOf };
})(window);

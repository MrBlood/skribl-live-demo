
(function (global) {
'use strict';
var doc = global.document;
var players = [];
var audioCtx = null;
var FADE_MS = 5, LEAD = 0.03;
function at(p, t) {
var g = p._glide;
return !g ? p.value : t >= g.t1 ? g.v1 : t <= g.t0 ? g.v0 : g.v0 + (g.v1 - g.v0) * (t - g.t0) / (g.t1 - g.t0);
}
function glide(ctx, p, to, t) {
if (t == null) t = ctx.currentTime + LEAD;
var g = p._glide, end = t + FADE_MS / 1000, v = at(p, t);
p.cancelScheduledValues(t);
if (g && t > g.t0 && t < g.t1) p.linearRampToValueAtTime(v, t); else p.setValueAtTime(v, t);
p.linearRampToValueAtTime(to, end);
p._glide = { v0: v, t0: t, v1: to, t1: end };
return end;
}
function fadeIn(ctx, src, out, to) {
var g = ctx.createGain();
g.gain.value = 0; g.at = ctx.currentTime + LEAD;
glide(ctx, g.gain, to == null ? 1 : to, g.at);
src.connect(g); g.connect(out);
return g;
}
function fadeOut(src, g, by) {
var end = glide(src.context, g.gain, 0, by && by - FADE_MS / 1000);
src.onended = function () { src.disconnect(); g.disconnect(); };
try { src.stop(end); } catch (e) { src.onended(); }
}
var SOUND_KEY = 'skribl.inline.sound';
function hostWatch(k) {
var d = global.document && global.document.documentElement;
return d ? d.getAttribute('data-watch-' + k) : null;
}
function viewerStart(choice, isFlip) {
if (isFlip) return choice;
var w = hostWatch('start');
return w === 'fit' ? 'fit' : w === 'drawn' ? 1 : choice;
}
function soundOn() {
var kept = null;
try { kept = global.sessionStorage.getItem(SOUND_KEY); }
catch (e) {}
return kept === '1' || (kept !== '0' && hostWatch('sound') === 'on');
}
function setSoundOn(on) {
try { global.sessionStorage.setItem(SOUND_KEY, on ? '1' : '0'); } catch (e) {}
if (global.SkriblAudioSession) {
if (on) global.SkriblAudioSession.claim();
else global.SkriblAudioSession.release();
}
for (var i = 0; i < players.length; i++) players[i].applySound();
}
if (global.addEventListener) {
global.addEventListener('pointerdown', function first() {
global.removeEventListener('pointerdown', first, true);
if (global.SkriblAudioSession && hostWatch('sound') === 'on' && soundOn()) global.SkriblAudioSession.claim();
}, true);
}
function framesOf(payload) {
if (payload && Array.isArray(payload.frames) && payload.frames.length) return payload.frames;
return [{
strokes: (payload && payload.strokes) || [],
background: (payload && payload.background) || null,
photo: (payload && payload.photo) || null,
baseSnapshot: (payload && payload.baseSnapshot) || null,
music: (payload && payload.music) || null
}];
}
function isFlip(payload, frames) {
if (payload && payload.playbackMode) return payload.playbackMode === 'flip';
return frames.length > 1;
}
function logicalSize(payload) {
var cs = payload && payload.canvasSize;
if (cs && cs.cssWidth > 0 && cs.cssHeight > 0) {
return { w: cs.cssWidth, h: cs.cssHeight };
}
var CS = global.SkriblCanvasSizes;
if (CS && CS.DEFAULT) return { w: CS.DEFAULT.w, h: CS.DEFAULT.h };
return { w: 816, h: 612 };
}
var PAUSE_CAPS = { keep: Infinity, trim: 250, tight: 50 };
var LET_DRY_MS = 1000;
function letDry(q) { return !!(q && q.start && q.pen === 'water' && q.wc && q.wc.do === 'done'); }
var CUR = doc && doc.currentScript, NAMED = CUR && CUR.dataset || {};
var RECOLOR_SRC = NAMED.recolorplay;
var WRAP_SRC = NAMED.wrapopen;
var giftLoad = null;
var BLUR_SRC = NAMED.photoblur;
var GRAIN_SRC = NAMED.grain;
var WATER_SRC = NAMED.watercolor;
var TWO_SRC = NAMED.two, NAME_SRC = NAMED.name;
var AWAKE_SRC = NAMED.awake;
function hasWater(st) {
for (var k = 0; k < (st || []).length; k++) if ((k === 0 || st[k].start) && st[k].pen === 'water') return true;
return false;
}
function anyWater(p) {
var fs = framesOf(p || {});
for (var k = 0; k < fs.length; k++) if (hasWater((fs[k] || {}).strokes)) return true;
return false;
}
function grainOf(p, f) {
var g = (f.background && f.background.grain) || ((p || {}).background || {}).grain;
return typeof g === 'string' ? g : '';
}
function needs(p) {
var f = framesOf(p || {})[0] || {},
w = [!global.SkriblRecolorPlay && RECOLOR_SRC && Array.isArray(f.recolors) && f.recolors.length && need(RECOLOR_SRC),
!global.SkriblPhotoBlur && BLUR_SRC && (f.photo || {}).blur > 0 && need(BLUR_SRC),
!global.SkriblGrain && GRAIN_SRC && grainOf(p, f) && need(GRAIN_SRC),
!global.SkriblWatercolor && WATER_SRC && anyWater(p) && need(WATER_SRC),
!global.SkriblBloobWatch && TWO_SRC && wordsOf(p) && need(TWO_SRC.split(' ')[1])].filter(Boolean);
return w.length > 1 ? Promise.all(w) : w[0];
}
function wordsOf(p) { var b = (p || {}).bloob; return b && b.front === 'bloob' && b.as; }
function asMet(p) {
var as = wordsOf(p), W = global.SkriblBloobWatch, f = framesOf(p || {})[0] || {};
return as && W ? W.played(W.lay(W.front(as), .11), as.page, { background: f.background, music: f.music }) : p;
}
var loads = {};
function need(src) {
return loads[src] || (loads[src] = new Promise(function (done) {
var sc = doc.createElement('script');
sc.src = src;
sc.onload = done;
sc.onerror = function () { loads[src] = null; done(); };
doc.head.appendChild(sc);
}));
}
function buildTimeline(strokes, pauseMode) {
if (!strokes || !strokes.length) return [];
var cap = Object.prototype.hasOwnProperty.call(PAUSE_CAPS, pauseMode)
? PAUSE_CAPS[pauseMode] : PAUSE_CAPS.tight;
var playT = 0;
var s0 = strokes[0], pen = s0.pen;
var out = [{ x: s0.x, y: s0.y, color: s0.color, size: s0.size,
erase: s0.erase, start: s0.start, pen: pen, playT: 0, i: 0 }];
for (var i = 1; i < strokes.length; i++) {
var gap = strokes[i].t - strokes[i - 1].t;
if (gap > 0) playT += Math.min(gap, letDry(strokes[i - 1]) ? Math.max(cap, LET_DRY_MS) : cap);
var s = strokes[i];
if (s.start) pen = s.pen;
out.push({ x: s.x, y: s.y, color: s.color, size: s.size,
erase: s.erase, start: s.start, pen: pen, playT: playT, i: i });
}
if (global.SkriblHold) global.SkriblHold.untie(out);
return out;
}
function penOn(c2, pen, color, size, x1, y1, x2, y2) {
var pp = pen && c2 && c2.__paper;
return !!(pp && global.SkriblGrain && global.SkriblGrain.pen(c2, pp.id, pp.w, pp.h, pen, color, size, x1, y1, x2, y2));
}
function penTooth(c2, pen) { return pen === 'pencil' && !!(c2 && c2.__paper) && !!global.SkriblGrain; }
function toothOn(c2, dpr, pp, src) { return global.SkriblGrain.toothLayer(c2, dpr, pp.id, pp.w, pp.h, src); }
function drawDot(ctx, x, y, color, size, erase, pen) {
if (!erase && penOn(ctx, pen, color, size, x, y)) return;
ctx.globalCompositeOperation = erase ? 'destination-out' : 'source-over';
ctx.beginPath();
ctx.arc(x, y, size / 2, 0, Math.PI * 2);
ctx.fillStyle = erase ? 'rgba(0,0,0,1)' : color;
ctx.fill();
ctx.globalCompositeOperation = 'source-over';
}
function drawLine(ctx, x1, y1, x2, y2, color, size, erase, pen) {
if (!erase && penOn(ctx, pen, color, size, x1, y1, x2, y2)) return;
ctx.globalCompositeOperation = erase ? 'destination-out' : 'source-over';
ctx.beginPath();
ctx.moveTo(x1, y1);
ctx.lineTo(x2, y2);
ctx.strokeStyle = erase ? 'rgba(0,0,0,1)' : color;
ctx.lineWidth = size;
ctx.lineCap = 'round';
ctx.lineJoin = 'round';
ctx.stroke();
ctx.globalCompositeOperation = 'source-over';
}
function parseStrokeAlpha(c) {
if (typeof c !== 'string') return 1;
var m = c.match(/^rgba\(\s*[\d.]+\s*,\s*[\d.]+\s*,\s*[\d.]+\s*,\s*([\d.]+)\s*\)$/i);
return m ? Math.max(0, Math.min(1, parseFloat(m[1]))) : 1;
}
function anyStrokeAlpha(c) {
var h = typeof c === 'string' && /^#[0-9a-f]{6}([0-9a-f]{2})$/i.exec(c.trim());
return h ? parseInt(h[1], 16) / 255 : parseStrokeAlpha(c);
}
function solidStrokeColor(c) {
if (typeof c !== 'string') return c;
var m = c.match(/^rgba\(\s*([\d.]+)\s*,\s*([\d.]+)\s*,\s*([\d.]+)\s*,\s*[\d.]+\s*\)$/i);
return m ? 'rgb(' + m[1] + ', ' + m[2] + ', ' + m[3] + ')' : c;
}
function makeCompositor(visCtx, visCanvas, strokes, ratio) {
var any = !!strokes.water || !!strokes.turns;
for (var i = 0; i < strokes.length && !any; i++) {
if (strokes[i].erase || parseStrokeAlpha(strokes[i].color) < 1) {
any = true;
break;
}
}
if (!any) return null;
var dpr = ratio || (visCanvas.width / (visCanvas.clientWidth || visCanvas.width)) || 1;
var base = document.createElement('canvas');
var dry = document.createElement('canvas');
var wet = document.createElement('canvas');
base.width = dry.width = wet.width = visCanvas.width;
base.height = dry.height = wet.height = visCanvas.height;
var dctx = dry.getContext('2d');
var wctx = wet.getContext('2d');
dctx.__paper = wctx.__paper = visCtx.__paper;
base.getContext('2d').drawImage(visCanvas, 0, 0);
dctx.setTransform(1, 0, 0, 1, 0, 0);
dctx.scale(dpr, dpr);
wctx.setTransform(1, 0, 0, 1, 0, 0);
wctx.scale(dpr, dpr);
var lgW = visCanvas.width / dpr, lgH = visCanvas.height / dpr;
var wetActive = false, wetAlpha = 1, wetTooth = false;
function bakeWet() {
if (wetTooth) toothOn(wctx, dpr, visCtx.__paper);
dctx.save();
dctx.setTransform(1, 0, 0, 1, 0, 0);
dctx.globalAlpha = wetAlpha;
dctx.drawImage(wet, 0, 0);
dctx.restore();
wctx.clearRect(0, 0, lgW, lgH);
wetActive = false;
wetAlpha = 1;
wetTooth = false;
}
return {
dot: function (x, y, color, size, erase, pen) {
if (wetActive) bakeWet();
if (!erase && pen === 'ink') penOn(dctx, pen, color, size, x, y);
var a = erase ? 1 : parseStrokeAlpha(color), t = !erase && penTooth(visCtx, pen);
if (!erase && (a < 1 || t)) {
wetActive = true;
wetAlpha = a;
wetTooth = t;
wctx.clearRect(0, 0, lgW, lgH);
drawDot(wctx, x, y, solidStrokeColor(color), size, false);
} else {
drawDot(dctx, x, y, color, size, erase);
}
},
line: function (x1, y1, x2, y2, color, size, erase, pen) {
if (!erase && pen === 'ink') penOn(dctx, pen, color, size, x1, y1, x2, y2);
if (wetActive) {
drawLine(wctx, x1, y1, x2, y2, solidStrokeColor(color), size, false);
} else {
drawLine(dctx, x1, y1, x2, y2, color, size, erase);
}
},
a: 1,
present: function () {
visCtx.save();
visCtx.setTransform(1, 0, 0, 1, 0, 0);
visCtx.globalAlpha = 1;
visCtx.clearRect(0, 0, visCanvas.width, visCanvas.height);
visCtx.drawImage(base, 0, 0);
visCtx.globalAlpha = this.a;
if (strokes.water) { visCtx.setTransform(ratio, 0, 0, ratio, 0, 0); strokes.water.draw(visCtx); visCtx.setTransform(1, 0, 0, 1, 0, 0); }
visCtx.drawImage(dry, 0, 0);
if (wetActive) {
visCtx.globalAlpha = wetAlpha * this.a;
visCtx.drawImage(wetTooth ? toothOn(null, dpr, visCtx.__paper, wet) : wet, 0, 0);
}
visCtx.restore();
},
finish: function () { if (wetActive) bakeWet(); },
penRun: function (seg) {
if (wetActive) bakeWet();
var pp = visCtx.__paper;
return global.SkriblGrain.pencilRun(dctx, pp.id, pp.w, pp.h, seg);
},
dry: dry,
seed: function (copy) {
dctx.save();
dctx.setTransform(1, 0, 0, 1, 0, 0);
dctx.drawImage(copy, 0, 0);
dctx.restore();
},
};
}
function replayTo(ctx, timeline, from, elapsed, comp, cache) {
var i = from;
while (i < timeline.length && timeline[i].playT <= elapsed) {
if (cache) cache.tap(i, comp && comp.finish);
var p = timeline[i];
if (p.rest) { if (p.fresh) timeline.wipe(comp); i++; continue; }
if (p.rc) { if (timeline.rc) timeline.rc.on(p, comp); i++; continue; }
if (p.pen === 'water' && timeline.water) { i++; continue; }
var prev = i > 0 ? timeline[i - 1] : null;
var st = p.start || i === 0;
if (comp) {
if (st) comp.dot(p.x, p.y, p.color, p.size, p.erase, p.pen);
else comp.line(prev.x, prev.y, p.x, p.y, p.color, p.size, p.erase, p.pen);
} else if (st) {
drawDot(ctx, p.x, p.y, p.color, p.size, p.erase, p.pen);
} else {
drawLine(ctx, prev.x, prev.y, p.x, p.y, p.color, p.size, p.erase, p.pen);
}
i++;
}
if (timeline.water) { global.SkriblWatercolor.follow(timeline, i, elapsed); if (i >= timeline.length) global.SkriblWatercolor.finish(timeline); }
if (comp) { comp.a = timeline.turns ? global.SkriblHold.ink(timeline, elapsed) : 1; comp.present(); }
return i;
}
function uniformRun(seg, alphaFn) {
var p = seg[0], a, i, q;
if (seg.length < 2 || p.erase || !((a = alphaFn(p.color)) < 1)) return 0;
for (i = 1; i < seg.length; i++) { q = seg[i];
if (q.erase || q.color !== p.color || q.size !== p.size) return 0; }
return a;
}
function paintStatic(ctx, strokes, canvas, ratio) {
var comp = canvas ? makeCompositor(ctx, canvas, strokes, ratio) : null;
var fn = (typeof window !== 'undefined' && window.SkriblStrokeLayers
&& window.SkriblStrokeLayers.uniformRun)
? window.SkriblStrokeLayers.uniformRun : uniformRun;
var i = 0, j, k, seg, p, prev, pen;
while (i < strokes.length) {
j = i + 1;
while (j < strokes.length && !strokes[j].start) j++;
seg = strokes.slice(i, j);
p = seg[0];
if (p.pen === 'water' && global.SkriblWatercolor) { i = j; continue; }
pen = ctx.__paper ? p.pen : null;
if (!p.erase && penTooth(ctx, pen) && (comp ? comp.penRun(seg)
: global.SkriblGrain.pencilRun(ctx, ctx.__paper.id, ctx.__paper.w, ctx.__paper.h, seg))) {
i = j;
continue;
}
if (!comp && !pen && fn(seg, anyStrokeAlpha)) {
ctx.strokeStyle = p.color; ctx.lineWidth = p.size;
ctx.lineCap = 'round'; ctx.lineJoin = 'round';
ctx.beginPath(); ctx.moveTo(p.x, p.y);
for (k = 1; k < seg.length; k++) ctx.lineTo(seg[k].x, seg[k].y);
ctx.stroke();
} else for (k = i; k < j; k++) {
p = strokes[k];
prev = strokes[k - 1];
if (p.start || k === 0) {
if (comp) comp.dot(p.x, p.y, p.color, p.size, p.erase, pen);
else drawDot(ctx, p.x, p.y, p.color, p.size, p.erase, pen);
} else if (comp) comp.line(prev.x, prev.y, p.x, p.y, p.color, p.size, p.erase, pen);
else drawLine(ctx, prev.x, prev.y, p.x, p.y, p.color, p.size, p.erase, pen);
}
i = j;
}
if (comp) { comp.finish(); comp.present(); }
}
function shapeOf(t) {
if (typeof t !== 'string' || !/^[0-9a-z]+$/.test(t)) return null;
return t.split('').map(function (c) { return parseInt(c, 36) / 35; });
}
function fmt(ms) {
var s = Math.max(0, Math.round(ms / 1000));
return Math.floor(s / 60) + ':' + ('0' + (s % 60)).slice(-2);
}
var CARD_W = 1200, CARD_H = 630, AREA_W = 1092, AREA_H = 492, FOOT = 84;
var BOX_A = 16 / 9, PLATE_R = 18, PLATE_IN = 2;
function fitPoster(img, w, h, boxA) {
if(/whole/.test(img.className))return img._d=[0,0,CARD_W,CARD_W*h/w];
var sc = Math.min(AREA_W / w, AREA_H / h);
var dw = Math.round(w * sc), dh = Math.round(h * sc);
if (!(dw > 0 && dh > 0)) return;
var dx = Math.round((CARD_W - dw) / 2), dy = Math.round((CARD_H - FOOT - dh) / 2);
var A = boxA || BOX_A, a = dw / dh, cw = Math.min(a, A), ch = cw / a;
var k = cw / dw, st = img.style, i = PLATE_IN;
function p(n, of) { return n / of * 100 + '%'; }
st.width = p(CARD_W * k, A);
st.height = p(CARD_H * k, 1);
st.left = p((A - cw) / 2 - dx * k, A);
st.top = p((1 - ch) / 2 - dy * k, 1);
st.transform = 'none';
st.maxWidth = 'none';
img._d = [dx, dy, dw, dh];
var bx = img.parentNode.style;
bx.setProperty('--sx', p((A - cw) / 2, A)); bx.setProperty('--sy', p((1 - ch) / 2, 1));
st.clipPath = 'inset(' + p(dy + i, CARD_H) + ' ' + p(CARD_W - dx - dw + i, CARD_W)
+ ' ' + p(CARD_H - dy - dh + i, CARD_H) + ' ' + p(dx + i, CARD_W)
+ ' round ' + p(PLATE_R - i, CARD_W) + '/' + p(PLATE_R - i, CARD_H) + ')';
}
function attach(el, far) {
if (el._skriblInline) return el._skriblInline;
var id = el.getAttribute('data-skribl-id');
var api = (el.getAttribute('data-skribl-api') || '').replace(/\/+$/, '');
var canvas = el.querySelector('.skribl-inline-canvas');
var poster = el.querySelector('.skribl-inline-poster');
var prog = el.querySelector('.skribl-inline-prog');
var nib = el.querySelector('.skribl-inline-nib');
var durEl = el.querySelector('.skribl-inline-dur');
var durText = el.querySelector('.skribl-inline-dur-text');
var playEl = el.querySelector('.skribl-inline-play');
var line = el._line || el.nextElementSibling;
if (!line || !line.classList.contains('skribl-inline-line')) line = null;
var waits = !!line && line.classList.contains('is-waiting');
function q(sel) { return el.querySelector(sel) || (line && line.querySelector(sel)); }
var muteBtn = q('.skribl-inline-mute');
var loopBtn = q('.skribl-inline-loop');
var errEl = el.querySelector('.skribl-inline-err');
if (!canvas || !prog || !nib) return null;
var ctx = canvas.getContext('2d');
var hasPoster = !!poster;
var payload = null, loading = false, failed = false, arriving = null, handed = null;
var timeline, flipFrames, flipFps = 12, flipPlan;
var totalMs = 0, size = null, under = null;
var underPage, underPageCv;
var pixelRatio = 1;
var rate = 1;
var choice = 1, picked = false, songPick = null;
var RL = global.SkriblReplayLine, lineUI = null, scrubUI = null, bar = null, sayEl = null, lent = null;
var info = null, wrote, pagesN = 0, shapeCols = null, drawnMs = null, follows = false, held = false, pendingF = null;
var thru = 0;
var gift = null, giftSrc = null, musicAt = 0, musicXf = 0, musicT = 0;
var clockFn = null;
var marks = [], dots = [], layer, markW, markAt, markWall;
var state = 'idle';
var elapsed = 0, t0 = 0, raf = null, drawn = 0, lap = 0;
var songClk = global.SkriblHold ? global.SkriblHold.songClock() : null, led = false;
var lastShown;
var comp = null;
var seekCache = null, drewFrom = 0;
var racer = null, queued = false, warming = null;
var buffer = null, srcNode = null, gainNode = null, decoding = false;
var music = null;
var looping = false, loopSet;
var me = {
el: el,
settle: settle,
applySound: applySound,
water: function () { return timeline ? timeline.water || null : null; },
adopt: function (p) {
var w = handed = needs(p);
if (w) handed = w = w.then(function () { if (handed === w) { handed = null; adopt(asMet(p)); } return handed || payload; }); else adopt(asMet(p));
},
play: play,
pause: pause,
open: function () { if (waits) openLine(1); },
hush: giftOff,
want: want,
toggle: function () { if (state === 'playing' || queued) pause(); else play(); },
setLoop: function (on) { setLooping(on); },
looping: function () { return looping; },
setRate: function (r) {
r = +r;
if (!(r > 0)) return rate;
choice = r; picked = true;
if (lineUI) lineUI.update();
return applyRate(r);
},
rate: function () { return rate; },
state: function () {
return { id: id, state: queued ? 'playing' : state, totalMs: totalMs, racing: !!racer,
elapsedMs: state === 'playing' ? elapsed + segElapsed() : elapsed,
kind: flipFrames ? 'flip' : 'replay', hasAudio: !!music,
muted: !soundOn(), loaded: !!payload, failed: !!failed,
copies: seekCache ? seekCache.held().length : 0,
drawnLast: drawn - drewFrom,
stretch: seekCache ? seekCache.gap() : 0 };
},
seek: function (ms) {
if (!payload) return false;
pause();
elapsed = Math.max(0, Math.min(ms, totalMs)); lap = 0;
render(elapsed, true, true);
return true;
},
read: readCard,
card: [CARD_W, PLATE_R, PLATE_IN],
band: function (scrubEl, wordsEl) {
if (!RL) return false;
if (line && !lent) lent = [bar, sayEl, scrubUI, lineUI];
wire(scrubEl, wordsEl);
paintLine();
return true;
},
unband: function () {
if (lent) { bar = lent[0]; sayEl = lent[1]; scrubUI = lent[2]; lineUI = lent[3]; lent = null; lineUI.update(); paintLine(); }
},
clock: function () {
var T = payload ? totalMs : info ? info.play || 0 : 0;
return { at: clockFn ? clockFn(curMs()) : curMs(), dur: clockFn ? clockFn(T) : T };
},
playhead: function () { return { ms: Math.min(curMs(), totalMs), playing: state === 'playing' }; },
marks: function (list) { if (list) { marks = [].concat(list); markW = -1; paintLine(); } return marks.slice(); },
ground: function () { return under ? under.color : null; },
load: function () { return (loading ? arriving : load()).then(function () { if (state === 'idle' && hasPoster) canvas.hidden = true; return payload; }); },
bare: function () { if (poster) poster.remove(); poster = null; hasPoster = canvas.hidden = false; renderIdle(); tell(); },
lost: function (no) { if (no) fail('retry'); else if (failed === 'retry') unfail(); },
parts: function () {
var at = lastShown || 0;
return { rest: state === 'idle', still: hasPoster && poster, ink: canvas, size: size, next: timeline && timeline[drawn], flip: flipFrames && at, pages: flipFrames, page: flipFrames ? flipFrames[at.index || 0] : payload && framesOf(payload)[0] };
}
};
players.push(me);
el._skriblInline = me;
function now() { return global.performance ? performance.now() : Date.now(); }
function applyRate(r) {
if (state === 'playing') { elapsed += segElapsed(); t0 = now(); }
rate = r;
if (state === 'playing') { try { startAudio(); } catch (e) {} }
return rate;
}
function busy(on) {
if (playEl) playEl.classList.toggle('is-busy', !!on);
}
var label = el.getAttribute('aria-label'), told = el.getAttribute('data-skribl-told');
var sealed = el.hasAttribute('data-skribl-wrap');
if (told && !sealed) label = label.slice(told.length + 1);
function name(on) {
el.setAttribute('aria-label', (told && !sealed ? told + ' ' : '') + (on ? label.replace(/^Play/, 'Pause') : label) + (me.says && (!told || me.shared) ? ', ' + me.says[0] : ''));
}
el.addEventListener('skribl:told', function (e) {
told = e.detail.told;
label = sealed ? e.detail.label.replace(/^Play/, 'Open') : e.detail.label;
if (!failed) name(state === 'playing');
});
var FAIL_WORDS = { gone: ['This drawing isn’t here anymore.'],
retry: ['Couldn’t load this drawing.', 'Tap to try again.'],
unwired: ['This Skribl is not wired up.'] };
function fail(kind) {
failed = kind;
busy(false);
var words = FAIL_WORDS[kind];
el.classList.add('is-failed');
el.classList.toggle('is-retry', kind === 'retry');
if (line) line.classList.add('is-failed');
el.setAttribute('aria-label', words.join(' '));
if (errEl) {
errEl.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 20c2.5-.5 4-2 6-4.5"/>' +
'<path d="M14.5 5.5l4 4L10 18l-4.5.5.5-4.5z"/><path d="M13 7l4 4"/></svg>';
for (var i = 0; i < words.length; i++) {
var s = document.createElement('span'); s.textContent = words[i]; errEl.appendChild(s);
}
errEl.hidden = false;
}
}
function unfail() {
failed = false;
el.classList.remove('is-failed', 'is-retry');
if (line) line.classList.remove('is-failed');
name();
if (errEl) { errEl.hidden = true; errEl.textContent = ''; }
}
function load() {
if (handed) return handed;
if (payload || loading || failed) return Promise.resolve(payload);
if (!api) {
fail('unwired');
return Promise.resolve(null);
}
loading = true;
busy(true);
return arriving = global.fetch(api + '/' + encodeURIComponent(id),
{ credentials: 'same-origin' })
.then(function (r) {
if (!r.ok) { var e = new Error('HTTP ' + r.status); e.status = r.status; throw e; }
return r.json();
})
.then(function (body) {
var p = (body && (body.skribl || body.payload)) || body, w = needs(p);
return w ? w.then(function () { return p; }) : p;
})
.then(function (p) {
adopt(p);
loading = false;
busy(false);
return payload;
})
.catch(function (e) {
loading = false;
fail(e && (e.status === 404 || e.status === 410) ? 'gone' : 'retry');
return null;
});
}
function adopt(p) {
payload = p || {};
seekCache = null;
var frames = framesOf(payload);
size = logicalSize(payload);
if (el.classList.contains('is-preview')) me.shape(1, size.w, size.h);
var g = Math.max(1, Math.min(el.clientWidth / size.w, el.clientHeight / size.h));
var dpr = me.dpr || Math.min((global.devicePixelRatio || 1) * g, Math.max(2, g));
pixelRatio = dpr;
canvas.width = Math.round(size.w * dpr);
canvas.height = Math.round(size.h * dpr);
ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
canvas.hidden = false;
var f0 = frames[0] || {};
music = (f0.music && f0.music.data) ? f0.music : (payload.music || null);
if (music && !music.data) music = null;
mark('is-silent', !music && !giftSrc);
drawnMs = clockFn = null; follows = false; thru = 0;
under = { color: (f0.background && f0.background.color) || (payload.background || {}).color || null,
image: null, fit: null, offX: 0.5, offY: 0.5, zoom: 1, op: 1, bl: 0 };
under.grain = under.color ? grainOf(payload, f0) : '';
if (global.SkriblGrain) global.SkriblGrain.lay(canvas, under.grain, size.w, size.h, under.color, { under: false, same: true });
ctx.__paper = under.grain ? { id: under.grain, w: size.w, h: size.h } : null;
var ph = f0.photo || null;
if (ph && ph.data) {
under.fit = ph.fit;
var off = ph.offset || {};
if (off.x != null) under.offX = off.x;
if (off.y != null) under.offY = off.y;
if (ph.zoom != null) under.zoom = ph.zoom;
if (ph.opacity != null) under.op = ph.opacity;
if (ph.blur != null) under.bl = ph.blur;
}
var src = (ph && ph.data) || f0.baseSnapshot || payload.baseSnapshot || null;
if (src) {
var img = new global.Image();
img.onload = function () {
under.image = img;
seekCache = null;
if (state === 'idle') renderIdle(); else render(elapsed, true);
if (me.onphoto) me.onphoto();
};
img.src = src;
}
if (warming) warming.stop();
flipFrames = flipPlan = underPage = underPageCv = lastShown = warming = null;
if (isFlip(payload, frames)) {
flipFrames = frames;
flipFps = payload.fps || 12;
var H = global.SkriblHold;
flipPlan = (H && H.plan) ? H.plan(frames, flipFps, payload.loop) : null;
totalMs = flipPlan ? flipPlan.cycle : Math.max(1, (frames.length / flipFps) * 1000);
thru = music && music.follow && music.follow.ms || 0;
if (!picked || choice === 'fit') choice = 1;
rate = choice;
underPage = (H && H.underOf) ? H.underOf(payload.under, frames.length) : null;
var WC = global.SkriblWatercolor;
if (WC && WC.ahead) warming = WC.ahead(frames, (underPage ? [underPage.page] : []).concat(flipPlan ? flipPlan.slots : []), pageWo, function () {
warming = underPageCv = null;
if (queued && !racer) { queued = false; play(); }
else if (state !== 'playing') { if (state === 'idle') renderIdle(); else render(elapsed, true); }
});
} else {
timeline = buildTimeline(f0.strokes || [], payload.pauseMode);
var RCP = global.SkriblRecolorPlay, placed = RCP ? RCP.place(timeline, f0.strokes || [], f0.strokeGroups, f0.recolors) : timeline;
if (placed !== timeline) {
placed.rc = RCP.player({ canvas: canvas, unit: function () { return pixelRatio; }, repaint: recolorRepaint });
timeline = placed;
}
var song = f0.music || payload.music;
if (song && song.follow && global.SkriblHold) follows = !!global.SkriblHold.lay(timeline, song.follow).follows;
totalMs = timeline.length ? timeline[timeline.length - 1].playT : 0;
if (timeline.thru) thru = totalMs;
timeline.wipe = function (c) { recolorRepaint([], c); };
var WO = { w: Math.round(size.w), h: Math.round(size.h), paper: grainOf(payload, f0), rate: function () { return rate; },
ground: (f0.background && f0.background.color) || (payload.background || {}).color || '#ffffff' };
timeline.water = global.SkriblWatercolor && global.SkriblWatercolor.has(f0.strokes || [])
? global.SkriblWatercolor.helper(f0.strokes, WO, timeline) || global.SkriblWatercolor.track(f0.strokes, WO) : null;
var ps = payload.playSpeed, st = f0.strokes || [], dm = 0;
for (var k = 1; k < st.length; k++) if (st[k].t > st[k - 1].t) dm += st[k].t - st[k - 1].t;
drawnMs = dm;
if (RL && timeline.length > 1) clockFn = RL.clockMap(timeline, st);
if (!picked) choice = viewerStart(ps === 'fit' || (ps === 'auto' && dm > 60000 && !thru) ? 'fit'
: [0.25, 0.5, 1, 2, 4, 8, 16].indexOf(ps) >= 0 ? ps : 1, !!flipFrames);
rate = choice === 'fit' ? Math.max(1, totalMs / 30000) : choice;
}
if (!loopSet) looping = !!payload.playLoop, applyLoop();
if (durText) durText.textContent = fmt(totalMs);
if (durEl) durEl.hidden = false;
if (lineUI) {
lineUI.update();
var fitB = sayEl.querySelector('[data-r="fit"]');
if (fitB) fitB.hidden = !!flipFrames;
}
if (scrubUI) scrubUI.reset();
markW = -1;
renderIdle();
}
function renderIdle() {
render(hasPoster ? 0 : totalMs, true);
prog.style.width = '0';
}
function pageWo() {
return { w: Math.round(size.w), h: Math.round(size.h), paper: (under && under.grain) || '', ground: (under && under.color) || '#ffffff' };
}
function clear() {
ctx.save();
ctx.setTransform(1, 0, 0, 1, 0, 0);
ctx.clearRect(0, 0, canvas.width, canvas.height);
ctx.restore();
if (under && under.color) {
ctx.fillStyle = under.color;
ctx.fillRect(0, 0, size.w, size.h);
if (under.grain && global.SkriblGrain) global.SkriblGrain.draw(ctx, under.grain, 'under', size.w, size.h, under.color);
}
if (under && under.image) {
var iw = under.image.naturalWidth || size.w, ih = under.image.naturalHeight || size.h;
var PF = global.SkriblPhotoFit;
if (!PF && !global.__skriblPhotoFitWarned && global.console) {
global.__skriblPhotoFitWarned = true;
console.warn('skribl: lib/photofit.js is not loaded; a photo is centred and cropped, not fitted.');
}
ctx.globalAlpha = under.op;
var PB = global.SkriblPhotoBlur;
if (under.bl > 0 && !PB) ctx.filter = 'blur(' + under.bl + 'px)';
if (PF) {
var r = PF.rect(iw, ih, size.w, size.h,
{ fit: under.fit, offX: under.offX,
offY: under.offY, zoom: under.zoom });
if (PB) PB.paint(ctx, under.image, r, under.bl, 1, size.w, size.h);
else ctx.drawImage(under.image, r.x, r.y, r.w, r.h);
} else {
var k = Math.max(size.w / iw, size.h / ih);
var dw = iw * k, dh = ih * k;
ctx.drawImage(under.image, (size.w - dw) / 2, (size.h - dh) / 2, dw, dh);
}
ctx.globalAlpha = 1;
ctx.filter = 'none';
}
}
function seekSource() { return comp ? comp.dry : canvas; }
function seekPut(copy) {
clear();
comp = makeCompositor(ctx, canvas, timeline, pixelRatio);
if (comp) { comp.seed(copy); return; }
ctx.save();
ctx.setTransform(1, 0, 0, 1, 0, 0);
ctx.clearRect(0, 0, canvas.width, canvas.height);
ctx.drawImage(copy, 0, 0);
ctx.restore();
}
function recolorRepaint(pts, c) {
if (!c) { clear(); paintStatic(ctx, pts, canvas, pixelRatio); return; }
c.finish();
var ink = doc.createElement('canvas');
ink.width = canvas.width; ink.height = canvas.height;
var ictx = ink.getContext('2d');
ictx.__paper = ctx.__paper;
ictx.setTransform(pixelRatio, 0, 0, pixelRatio, 0, 0);
paintStatic(ictx, pts, ink, pixelRatio);
var d = c.dry.getContext('2d');
d.save(); d.setTransform(1, 0, 0, 1, 0, 0); d.clearRect(0, 0, c.dry.width, c.dry.height); d.restore();
c.seed(ink);
c.present();
}
function render(at, full, jump) {
if (!payload) return;
if (racer) { racer.stop(); racer = null; }
if (flipFrames) {
var H = global.SkriblHold;
var P = flipPlan, end = P && !P.forever && at >= totalMs ? P.slots.length - 1 : -1;
var shown = end >= 0 ? { slot: end, index: P.slots[end], progress: 1 }
: P ? H.displayAt(P, flipFrames, at, jump ? null : lastShown)
: { index: Math.min(flipFrames.length - 1,
Math.floor(at / Math.max(1, totalMs) * flipFrames.length)),
progress: 0 };
lastShown = shown;
var idx = shown.index;
clear();
if (underPage && idx >= underPage.from && idx <= underPage.to) {
if (!underPageCv) {
var fu = flipFrames[underPage.page];
underPageCv = doc.createElement('canvas');
underPageCv.width = canvas.width; underPageCv.height = canvas.height;
var uctx = underPageCv.getContext('2d');
uctx.__paper = ctx.__paper;
uctx.setTransform(pixelRatio, 0, 0, pixelRatio, 0, 0);
if (fu && fu.strokes && fu.strokes.length) {
if (global.SkriblWatercolor) global.SkriblWatercolor.pageWater(uctx, fu.strokes, pageWo(), !!warming);
paintStatic(uctx, fu.strokes, underPageCv, pixelRatio);
}
}
ctx.save();
ctx.setTransform(1, 0, 0, 1, 0, 0);
ctx.drawImage(underPageCv, 0, 0);
ctx.restore();
}
var fr = flipFrames[idx];
var flipTip = null;
if (fr && fr.strokes && fr.strokes.length) {
var WC = global.SkriblWatercolor;
if (H && H.drawOf(fr)) {
var n = H.dueCount(fr, shown.progress);
if (WC && !WC.pageDraws(ctx, fr.strokes, n, pageWo(), !!warming) && state !== 'playing' && !pumping) { pumping = true; global.requestAnimationFrame(pumpPage); }
if (n) paintStatic(ctx, fr.strokes.slice(0, n), canvas, pixelRatio);
if (state === 'playing' && n > 0 && n < fr.strokes.length) flipTip = fr.strokes[n - 1];
} else {
if (WC) WC.pageWater(ctx, fr.strokes, pageWo(), !!warming);
paintStatic(ctx, fr.strokes, canvas, pixelRatio);
}
}
setNib(flipTip);
} else {
if (full) {
var SC = global.SkriblSeekCache;
if (SC && !seekCache && timeline.length && !(wrote && state === 'idle')) seekCache = SC.make(canvas, timeline, { source: seekSource, put: seekPut });
var s = seekCache && seekCache.start(seekCache.indexAt(at), jump && drawn > 0 ? drawn : null, ctx);
if (s) drawn = s.index;
else { clear(); drawn = seekCache && timeline.turns ? global.SkriblHold.turnAt(timeline, seekCache.indexAt(at)) : 0; comp = makeCompositor(ctx, canvas, timeline, pixelRatio); }
if (timeline.rc) timeline.rc.from(drawn);
drewFrom = drawn;
var to = jump && seekCache ? seekCache.indexAt(at) : 0;
if (to && seekCache.far(drawn, to)) {
racer = SC.race(drawn, to, function (i, j) {
return (drawn = replayTo(ctx, timeline, i, j < to ? timeline[j - 1].playT : at, comp, seekCache));
}, function () {}, landed);
}
}
if (!racer) {
drawn = replayTo(ctx, timeline, drawn, at, comp, seekCache);
if (comp && drawn >= timeline.length) comp.finish();
if (timeline.water && drawn >= timeline.length && !timeline.water.ended() && !pumping) { pumping = true; global.requestAnimationFrame(pumpWater); }
}
if (timeline.rc) timeline.rc.tick(at);
setNib(state === 'playing' && drawn > 0 && drawn < timeline.length && !timeline[drawn].rest
? timeline[drawn - 1] : null);
}
prog.style.width = (totalMs ? Math.min(1, at / totalMs) * 100 : 0) + '%';
paintLine();
}
var pumping = false;
function pumpPage() {
pumping = false;
if (!flipFrames || state === 'playing') return;
if (state === 'idle') renderIdle(); else render(elapsed, true);
}
function pumpWater() {
pumping = false;
if (!timeline || !timeline.water || drawn < timeline.length || state === 'playing') return;
timeline.water.end((global.performance ? global.performance.now() : Date.now()) + 8);
if (comp) comp.present();
if (!timeline.water.ended()) { pumping = true; global.requestAnimationFrame(pumpWater); }
}
function landed() {
racer = null;
if (queued) { queued = false; play(); }
}
function look(on) {
if (size) canvas.hidden = false;
if (on && waits) openLine();
el.classList.toggle('is-playing', on);
el.classList.toggle('is-paused', !on);
if (label && !failed) name(on);
}
function openLine(now) {
var s = line.style, c = line.classList, h;
waits = false;
if (says) { me.says = says = ''; playEl.removeChild(playEl.lastChild); mark('is-says', false); }
if (now) { c.remove('is-waiting'); return; }
s.height = 'auto'; h = line.getBoundingClientRect().height; s.height = '0px';
c.add('is-opening'); c.remove('is-waiting'); void line.offsetWidth; s.height = h + 'px';
line.addEventListener('transitionend', function end(e) {
if (e.target == line && /^(height|opacity)$/.test(e.propertyName)) { line.removeEventListener('transitionend', end); s.height = ''; c.remove('is-opening'); }
});
}
function paintLine() {
if (!scrubUI || waits && !lent) return;
var f = frac();
scrubUI.paint(f);
if (global.SkriblScrub) global.SkriblScrub.sync(bar, f);
if (!lent && marks.length + dots.length && bar.clientWidth !== markW) placeMarks();
}
function placeMarks() {
var W = markW = bar.clientWidth, g = [], was = {}, i, e;
if (!layer) (layer = bar.appendChild(doc.createElement('span'))).className = 'skribl-inline-marks';
dots.forEach(function (d) { was[d.k] = d.e; });
marks.forEach(function (m) {
var f = W && m && m.ms >= 0 ? where(m.ms) : null;
if (f != null) g.push({ f: f, ms: +m.ms, n: +m.n || 1, k: +m.ms });
});
g.sort(function (p, q) { return p.f - q.f; });
dots = [];
g.forEach(function (d) {
var l = dots[dots.length - 1], n;
if (l && (d.f - l.f) * W < 5) { n = l.n + d.n; l.f = (l.f * l.n + d.f * d.n) / n; l.ms = (l.ms * l.n + d.ms * d.n) / n; l.n = n; }
else dots.push(d);
});
dots.forEach(function (d) {
e = d.e = was[d.k] || layer.appendChild(doc.createElement('i'));
delete was[d.k];
e.style.left = d.f * 100 + '%';
e.dataset.n = d.n > 2 ? 3 : d.n;
});
for (i in was) { e = was[i]; e.style.opacity = 0; setTimeout(e.remove.bind(e), 250); }
}
function where(ms) {
return payload ? totalMs && fracAt(ms) : info && info.play > 0 ? Math.min(1, ms / info.play) : null;
}
function reach(t) {
var w = now();
if (w - markWall < 250) dots.forEach(function (d) {
if (d.ms > markAt && d.ms <= t) d.e.dispatchEvent(new CustomEvent('skribl:mark', { bubbles: true, detail: { ms: d.ms, n: d.n } }));
});
markWall = w;
markAt = Math.max(markAt, t);
}
function curMs() { return state === 'playing' ? elapsed + segElapsed() : elapsed; }
function frac() { return payload && totalMs ? fracAt(curMs()) : 0; }
function fracAt(t) {
if (!flipFrames || !flipPlan) return Math.max(0, Math.min(1, t / totalMs));
var P = flipPlan, n = flipFrames.length;
if (P.forever && t >= P.introMs) t = P.introMs + ((t - P.introMs) % P.stretchMs);
else if (t >= P.cycle) return 1;
var lo = 0, hi = P.slots.length - 1;
while (lo < hi) { var mid = (lo + hi + 1) >> 1; if (P.starts[mid] <= t) lo = mid; else hi = mid - 1; }
var i = P.slots[lo] | 0;
return Math.max(0, Math.min(1, (i + Math.min(1, (t - P.starts[lo]) / (P.ms[i] || 1))) / n));
}
function msAt(f) {
f = Math.max(0, Math.min(1, f));
if (!flipFrames || !flipPlan) return f * totalMs;
var P = flipPlan, n = flipFrames.length, pg = Math.min(n - 1, Math.floor(f * n));
var s = P.slots.indexOf(pg), into = f * n - pg;
if (s < 0) { for (s = P.slots.length - 1; s > 0 && P.slots[s] > pg; s--); into = 1; }
return Math.min(P.starts[s] + into * (P.ms[P.slots[s]] || 0), Math.max(0, totalMs - 1));
}
function scrubStart() {
held = state === 'playing' || queued;
if (held) pause();
if (!payload) load().then(function (p) { if (p && pendingF != null) scrubTo(pendingF); });
}
function scrubTo(f) {
if (!payload) { pendingF = f; return; }
pendingF = null;
unwrap(1);
giftOff();
if (state === 'playing') pause();
if (state === 'idle') { state = 'paused'; el.classList.add('is-paused'); }
elapsed = msAt(f); lap = 0;
render(elapsed, true, true);
}
function scrubEnd() {
if (held) { held = false; play(); }
}
function pageCount() { return flipFrames ? flipFrames.length : payload ? 0 : pagesN; }
function drawPages(x, f, W, H, dpr) {
var n = pageCount();
if (!n) return false;
var at = f * W, g = Math.min(3 * dpr, W / n * 0.25), sw = (W - g * (n - 1)) / n,
h = Math.round(H * 0.44), y = (H - h) / 2, r = Math.min(3 * dpr, sw / 2, h / 2);
function seg(sx, a) {
x.globalAlpha = a;
x.beginPath();
if (x.roundRect) x.roundRect(sx, y, sw, h, r); else x.rect(sx, y, sw, h);
x.fill();
}
for (var p = 0; p < n; p++) {
var sx = p * (sw + g), fill = Math.max(0, Math.min(sw, at - sx));
seg(sx, 0.36);
if (fill > 0) { x.save(); x.beginPath(); x.rect(sx, 0, fill, H); x.clip(); seg(sx, 1); x.restore(); }
}
}
function pick(c) {
choice = c; picked = true;
applyRate(c === 'fit' ? Math.max(1, (payload ? totalMs : info && info.play || 0) / 30000) : +c || 1);
}
var nibAt = -1;
function nibSize(w) {
if (w === nibAt) return;
nibAt = w;
nib.style.setProperty('--nb', Math.max(4, Math.min(64, 1.4 * w)) + 'px');
}
function setNib(p) {
var st = nib.style;
if (!p) { st.opacity = '0'; return; }
var cr = canvas.getBoundingClientRect(), br = el.getBoundingClientRect();
if (!cr.width || !cr.height) { st.opacity = '0'; return; }
var s = Math.min(cr.width / size.w, cr.height / size.h);
nibSize((p.size || 8) * s);
st.setProperty('--nib-c', (!p.erase && p.color) || '#fff');
st.left = cr.left - br.left + (cr.width - size.w * s) / 2 + p.x * s + 'px';
st.top = cr.top - br.top + (cr.height - size.h * s) / 2 + p.y * s + 'px';
st.opacity = '1';
}
function ensureCtx() {
if (audioCtx) return audioCtx;
var AC = global.AudioContext || global.webkitAudioContext;
if (!AC) return null;
try { audioCtx = new AC(); } catch (e) { audioCtx = null; }
return audioCtx;
}
function startAudio() {
if (!music || !music.data) return;
var ac = ensureCtx();
if (!ac) return;
if (ac.state === 'suspended' && ac.resume) ac.resume();
if (!buffer) {
if (decoding) return;
decoding = true;
global.fetch(music.data)
.then(function (r) { return r.arrayBuffer(); })
.then(function (ab) { return ac.decodeAudioData(ab); })
.then(function (b) {
decoding = false;
buffer = b;
if (state === 'playing') startAudio(); else if (state === 'idle') shed();
})
.catch(function () { decoding = false; });
return;
}
if (musicAt && now() < musicAt) {
if (!musicT) musicT = global.setTimeout(function () { musicT = 0; if (state === 'playing') startAudio(); }, musicAt - now());
return;
}
stopAudio();
srcNode = ac.createBufferSource();
srcNode.buffer = buffer;
srcNode.loop = true;
var sr = RL ? RL.songRate(rate, songPick) : rate;
try { srcNode.playbackRate.value = sr; } catch (e) {}
gainNode = fadeIn(ac, srcNode, ac.destination, soundOn() ? 1 : 0);
if (musicXf && global.SkriblGiftTune) { global.SkriblGiftTune.rise(gainNode, musicXf); musicXf = 0; }
var D = buffer.duration;
var ts = music.trimStart || 0, L = music.trimEnd - ts, A = 0;
if (L > 0 && D - L > 0.05) {
srcNode.loopStart = A = ts + (global.SkriblHold ? global.SkriblHold.songAt(buffer) : 0);
srcNode.loopEnd = A + (D = L);
}
var from = lap + elapsed + (state === 'playing' ? segElapsed() : 0);
srcNode.start(gainNode.at, A + (D > 0 ? (from / rate * sr / 1000 + LEAD * sr) % D : 0));
if (songClk && sr === rate) songClk.began(ac, from, rate, gainNode.at - LEAD);
led = sr === rate;
}
function shed() { if (buffer && buffer.duration > 45) buffer = null; }
function stopAudio() {
if (srcNode) fadeOut(srcNode, gainNode);
srcNode = gainNode = null; led = false;
if (songClk) songClk.ended();
}
function mark(c, on) {
el.classList.toggle(c, on);
if (line) line.classList.toggle(c, on);
}
function applyLoop() {
mark('is-noloop', !looping);
if (!loopBtn) return;
loopBtn.setAttribute('aria-pressed', looping ? 'true' : 'false');
loopBtn.setAttribute('aria-label', looping ? 'Stop repeating' : 'Repeat');
loopBtn.title = looping ? 'Repeating' : 'Plays once';
}
function setLooping(on) {
looping = !!on;
loopSet = true;
applyLoop();
if (looping && state !== 'playing' && elapsed >= totalMs && totalMs) {
elapsed = lap = 0;
play();
}
}
function applySound() {
var on = soundOn();
mark('is-muted', !on);
if (muteBtn) {
muteBtn.setAttribute('aria-pressed', on ? 'false' : 'true');
muteBtn.setAttribute('aria-label', on ? 'Mute' : 'Unmute');
muteBtn.title = on ? 'Sound is on' : 'Sound is off';
}
if (gainNode) glide(gainNode.context, gainNode.gain, on ? 1 : 0);
if (gift) gift.mute(!on);
}
function segElapsed() { return (now() - t0) * rate; }
function songDone() { return !thru || Math.floor((lap + totalMs * 1.01) / thru) > Math.floor((lap + totalMs * 0.01) / thru); }
function frame() {
var at = elapsed + segElapsed();
if (songClk) { var t = songClk.at(lap + at) - lap; elapsed += t - at; at = t; }
var end = thru && Math.ceil((lap + at) / thru) * thru;
if (end && led && !looping && !srcNode.over && end - lap - at < 500 * rate) fadeOut(srcNode, gainNode, songClk.when(end)), srcNode.over = 1;
if (!led && timeline && timeline.water) { var hw = global.SkriblWatercolor.hold(timeline, at, rate); if (hw < at) { t0 += (at - hw) / rate; at = hw; } }
reach(Math.min(at, totalMs));
if (flipPlan && flipPlan.forever && at >= totalMs) {
elapsed = flipPlan.introMs + ((at - flipPlan.introMs) % flipPlan.stretchMs);
lap += at - elapsed;
t0 = now();
render(elapsed, false);
markAt = flipPlan.introMs - 1e-9;
reach(elapsed);
raf = global.requestAnimationFrame(frame);
return;
}
if (at >= totalMs) {
if (!looping && songDone()) {
render(totalMs, false);
var g = gift; gift = null;
pause();
gift = g;
elapsed = totalMs;
el.dispatchEvent(new CustomEvent('skribl:ended',{bubbles:true,detail:{id:id}}));
return;
}
elapsed = (at - totalMs) % totalMs;
lap += at - elapsed;
t0 = now();
if (srcNode && srcNode.over) startAudio();
render(elapsed, true);
markAt = -1;
reach(elapsed);
raf = global.requestAnimationFrame(frame);
return;
}
render(at, false);
raf = global.requestAnimationFrame(frame);
}
function play() {
if (failed === 'retry') unfail();
if (failed || me.off) return;
if (!me.ambient && global.SkriblAwake) global.SkriblAwake(me);
if (!payload || handed) {
want();
load().then(function (p) { if (p) play(); });
return;
}
if (state === 'playing') return;
if (elapsed >= totalMs && totalMs) giftOff();
var l = unwrap();
if (l) { look(true); global.setTimeout(play, l); return; }
if (!me.ambient) for (var i = 0; i < players.length; i++) if (players[i] !== me && players[i] !== me.back && !players[i].ambient) players[i].settle();
if (racer || warming) {
queued = true;
if (state === 'idle') state = 'paused';
look(true);
if (music) { var ac = ensureCtx(); if (ac && ac.resume) ac.resume(); }
return;
}
if (elapsed >= totalMs) elapsed = lap = 0;
if (elapsed === 0) render(0, true);
state = 'playing';
look(true);
markAt = elapsed || -1;
markWall = t0 = now();
raf = global.requestAnimationFrame(frame);
startAudio();
}
function unwrap(q) {
var o = me.opening;
if (!o) return 0;
if (poster) poster.remove();
me.opening = poster = null;
hasPoster = false;
el.classList.remove('is-wrapped');
sealed = false;
if (label) { label = label.replace(/^Open/, 'Play'); name(); }
var l = o(q, payload.wrap);
if (!q && giftSrc && soundOn() && global.SkriblGiftTune) {
gift = global.SkriblGiftTune.start({ ctx: ensureCtx(), src: giftSrc, on: true, music: !!music,
ms: o.took || 0,
fade: payload.wrap && payload.wrap.paper ? payload.wrap.paper.fade : null });
if (gift && gift.at) { musicAt = gift.at; musicXf = gift.xf; }
}
return l;
}
function pause() {
if (queued) { queued = false; look(false); }
if (state !== 'playing') return;
elapsed += segElapsed();
if (raf) global.cancelAnimationFrame(raf);
raf = null;
state = 'paused';
look(false);
setNib(null);
stopAudio();
giftOff();
}
function want() {
if (giftSrc && soundOn()) giftLoad.then(function () { if (global.SkriblGiftTune) global.SkriblGiftTune.ask(giftSrc); });
}
function giftOff() {
if (gift) gift.stop();
gift = null;
musicAt = musicXf = 0;
if (musicT) { global.clearTimeout(musicT); musicT = 0; }
}
function settle() {
giftOff();
if (state === 'idle') return;
pause();
shed();
state = 'idle';
elapsed = lap = 0;
el.classList.remove('is-paused');
prog.style.width = '0';
if (hasPoster) canvas.hidden = true;
if (timeline && timeline.water && timeline.water.sleep) timeline.water.sleep();
if (payload) renderIdle();
}
el.addEventListener('click', function (e) {
e.stopPropagation();
if (muteBtn && muteBtn.contains(e.target)) return;
me.toggle();
});
el.addEventListener('keydown', function (e) {
if (e.key !== 'Enter' && e.key !== ' ' && e.key !== 'Spacebar') return;
e.preventDefault();
me.toggle();
});
if (muteBtn) {
muteBtn.addEventListener('click', function (e) {
e.stopPropagation();
setSoundOn(!soundOn());
want();
});
}
if (loopBtn) {
loopBtn.addEventListener('click', function (e) {
e.stopPropagation();
setLooping(!looping);
});
}
var pw = +el.getAttribute('data-skribl-w');
var ph = +el.getAttribute('data-skribl-h');
me.shape = function (on, w, h) {
if (w) { pw = w; ph = h; }
var s = el.style, ok = pw > 0 && ph > 0;
on = !!on && ok;
s.aspectRatio = on ? pw + '/' + ph : '';
s.setProperty('--skribl-ar', on ? (pw / ph).toFixed(5) : '');
el.classList.toggle('is-shaped', on);
if (poster && ok) fitPoster(poster, pw, ph, on ? pw / ph : 0);
};
if (poster) poster.addEventListener('error', function () { poster.hidden = true; });
me.shape(line);
try { info = JSON.parse(el.getAttribute('data-skribl-line') || 'null'); } catch (e) { info = null; }
if (!info || typeof info !== 'object') info = null;
wrote = info && info.wrote;
try {
var gw = JSON.parse(el.getAttribute('data-skribl-wrap') || 'null');
if (gw && gw.tune === true && gw.gift && gw.src) { giftSrc = gw.src + '/tune'; giftLoad = need(gw.gift); }
} catch (e) {}
var brief = RL && info && !(info.pages > 1) && info.drawn > 0 ? RL.words(info.drawn) : '';
var ps = brief && Array.isArray(info.parts) ? info.parts : [];
var hands = wrote ? brief : ps.length > 3 ? brief + (info.people > 1 ? ' by ' + info.people + ' people' : '') : ps[0] ? ps.map(RL.words).join(' + ') : '';
var says = (!line || waits) && RL && info && playEl && (info.pages > 1 ? info.pages + ' pages' : brief ? (info.by ? info.by + ' \u00b7 ' : 'drawn in ') + brief : '');
var bare = brief || says;
var made = says && !info.by && RL.madeOver ? RL.madeOver(info.over) : '';
if (made) says += ', ' + made;
var its = [says, bare], first = info && playEl && info.says;
if (first) says = bare = first;
function tell() {
if (first) setTimeout(function () {
if (says !== first) return;
says = its[0]; bare = its[1]; me.says = says && its;
if (says) { fitSays(); tone(); } else { playEl.removeChild(playEl.lastChild); mark('is-says', false); }
}, 240);
}
me.says = says && [says, bare];
if (says) {
playEl.appendChild(document.createElement('span')).textContent = says;
mark('is-says', true);
label = label || 'Play this Skribl';
me.shared = !!(info.by || (info.parts && info.parts.length));
name();
if (global.ResizeObserver) new global.ResizeObserver(fitSays).observe(playEl.parentNode); else fitSays();
if (far) later(tone); else tone();
}
function fitSays() {
if (!says) return;
var sp = playEl.lastChild, w = playEl.parentNode.clientWidth - 24;
if (w <= 0) return;
if (sp.textContent !== says) sp.textContent = says;
if (playEl.offsetWidth > w && bare) sp.textContent = bare;
}
function tone() {
if (!poster && !first) return;
if (poster && !poster.naturalWidth) { poster.addEventListener('load', function () { if (far) later(tone); else tone(); }, { once: true }); return; }
var px = readCard(0.2, 0.78, 0.6, 0.22, 8, 4), L = 0, dk = 99, lt = 99, j, g;
if (!px) return;
for (j = 0; j < px.length; j += 4) {
L += 0.2126 * px[j] + 0.7152 * px[j + 1] + 0.0722 * px[j + 2];
g = lum(px, j, 0.14); dk = Math.min(dk, 1.05 / (g + 0.05));
g = lum(px, j, 0.68); lt = Math.min(lt, (g + 0.05) / 0.1);
}
var dark = L / 32 < 115;
if ((dark ? dk : lt) < 5 && (dark ? lt : dk) > (dark ? dk : lt)) dark = !dark;
mark('is-says-dark', dark);
}
function lum(px, j, a) {
var s = 0, w = [0.2126, 0.7152, 0.0722];
for (var i = 0; i < 3; i++) {
var c = (px[j + i] * (1 - a) + 255 * a) / 255;
s += w[i] * (c <= 0.04045 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4));
}
return s;
}
function readCard(x, y, w, h, cw, ch) {
var of = poster || first && canvas, w0 = of && (of.naturalWidth || of.width);
if (!w0) return null;
try {
var d = poster ? poster._d || [0, 0, CARD_W, CARD_H] : [0, 0, w0, of.height], k = poster ? w0 / CARD_W : 1, c = doc.createElement('canvas'), g, px, i;
c.width = cw; c.height = ch;
g = c.getContext('2d', { willReadFrequently: true });
g.drawImage(of, (d[0] + d[2] * x) * k, (d[1] + d[3] * y) * k, d[2] * w * k, d[3] * h * k, 0, 0, cw, ch);
for (px = g.getImageData(0, 0, cw, ch).data, i = 3; i < px.length && !px[i]; i += 4);
if (i >= px.length && poster) return null;
g.globalCompositeOperation = 'destination-over';
g.fillStyle = !poster && under && under.color || '#fff'; g.fillRect(0, 0, cw, ch);
return g.getImageData(0, 0, cw, ch).data;
} catch (e) { return null; }
}
if (line && RL) {
pagesN = info && info.pages > 1 ? info.pages | 0 : 0;
shapeCols = info && shapeOf(info.shape);
if (info && typeof info.sound === 'boolean') mark('is-silent', !info.sound && !giftSrc);
if (info) { choice = viewerStart(RL.fromPost(info.speed, info.drawn, info.intime), pagesN > 1); rate = RL.rate(choice, info.play); }
try { marks = [].concat(JSON.parse(el.getAttribute('data-skribl-marks')) || []); } catch (e) {}
wire(line.querySelector('.skribl-inline-scrub'), line.querySelector('.skribl-inline-say'));
line.addEventListener('click', function (e) { e.stopPropagation(); });
line.classList.add('is-on');
paintLine();
}
function wire(scrubEl, wordsEl) {
bar = scrubEl;
sayEl = wordsEl;
if (bar) {
scrubUI = RL.scrub(bar, {
points: function () { return (!flipFrames && timeline) || []; },
total: function () { return payload ? totalMs : info ? info.play : 0; },
map: function () { return clockFn; },
frac: frac, seek: scrubTo, start: scrubStart, end: scrubEnd,
shape: function () { return shapeCols; },
sittings: function () { var b = info && info.begins, T = info && info.play; return b && T ? b.map(function (v) { return v / T; }) : null; },
draw: drawPages,
tip: function (f) { var n = pageCount(); return n ? 'Page ' + Math.min(n, Math.floor(f * n) + 1) + ' of ' + n : ''; }
});
if (global.SkriblScrub) global.SkriblScrub.attach(bar, { seek: function (f) { scrubStart(); scrubTo(f); scrubEnd(); }, frac: frac });
scrubUI.drag(el, function () { return !wrote && !me.off; });
if (global.ResizeObserver) new global.ResizeObserver(function () { paintLine(); }).observe(bar);
}
if (sayEl) {
lineUI = RL.attach(sayEl, {
choice: function () { return choice; },
pick: pick,
song: function () { return !!music; },
songPick: function () { return songPick; },
pickSong: function (p) { songPick = p; applyRate(rate); },
playMs: function () { return payload ? totalMs : info ? info.play : 0; },
inTime: function () { return payload ? follows : !!(info && info.intime); },
drawnMs: function () { return hands ? null : payload ? drawnMs : info ? info.drawn : null; },
madeMs: function () { return hands || !info ? 0 : info.over; },
lead: function () {
var n = flipFrames ? flipFrames.length : payload ? 0 : pagesN;
return n > 1 ? '<b>' + n + ' pages</b><span class="rl-m"> · </span>'
: hands ? '<span class="rl-m">' + (wrote ? 'Written' : 'Drawn') + ' in </span><b>' + hands + '</b><span class="rl-m"> · </span>' : '';
}
});
var fit0 = sayEl.querySelector('[data-r="fit"]');
if (fit0) fit0.hidden = pagesN > 1 || !!flipFrames;
}
}
var wr = el.getAttribute('data-skribl-wrap');
if (wr) {
me.opening = function () { return 0; };
if (WRAP_SRC) need(WRAP_SRC).then(function () { if (global.SkriblWrapOpen) global.SkriblWrapOpen.card(el, me, wr); });
}
var two = el.previousElementSibling;
var ways = !two ? null : two.matches('[data-skribl-two], [data-skribl-words]') ? TWO_SRC : two.hasAttribute('data-skribl-name') ? TWO_SRC + ' ' + NAME_SRC : null;
if (ways) {
var here = Promise.all(ways.split(' ').map(need)).then(function () { if (global.SkriblTwoSides) global.SkriblTwoSides.card(el, me, two, line); });
if (two.matches('[data-front], [data-skribl-words]')) {
me.off = 1; me.ours = { play: me.play, toggle: me.toggle };
me.play = me.toggle = function () { var was = me.play; here.then(function () { if (me.play !== was) me.play(); }); };
}
}
applySound();
applyLoop();
return me;
}
var io = null;
if (global.IntersectionObserver) {
io = new global.IntersectionObserver(function (entries) {
for (var i = 0; i < entries.length; i++) {
var p = entries[i].target._skriblInline;
if (!p) continue;
if (!entries[i].isIntersecting) {
if (p.state().state === 'playing') { p.pause(); p.away = 1; }
else p.hush();
} else {
p.want();
if (p.away) {
p.away = 0;
if (p.state().state === 'paused') p.play();
}
}
}
}, { threshold: 0.1 });
}
var due = [], idle = global.requestIdleCallback || function (f) { setTimeout(f, 60); };
function later(f) { if (due.push(f) < 2) idle(turn, { timeout: 500 }); }
function turn() { var f = due.shift(); if (due.length) idle(turn, { timeout: 500 }); f(); }
function mount(root) {
var scope = root || doc;
var found = scope.querySelectorAll('[data-skribl-inline][data-skribl-id]');
var out = [], H = global.innerHeight;
var far = [].map.call(found, function (e) { var r = e.getBoundingClientRect(); return r.top > 2 * H || r.bottom < -H; });
for (var i = 0; i < found.length; i++) {
var p = attach(found[i], far[i]);
if (p) { out.push(p); if (io) io.observe(found[i]); }
}
if (AWAKE_SRC) idle(function () { need(AWAKE_SRC); });
return out;
}
var api = {
mount: mount,
attach: function (el, payload, opts) {
el.setAttribute('data-skribl-inline', '');
el.removeAttribute('data-skribl-id');
var poster = el.querySelector('.skribl-inline-poster');
if (poster) poster.parentNode.removeChild(poster);
var p = attach(el);
if (p) { p.ambient = !!(opts && opts.ambient); p.dpr = (opts && opts.dpr) || 0; if (io) io.observe(el); p.adopt(payload); }
return p;
},
stopAll: function () { for (var i = 0; i < players.length; i++) players[i].settle(); },
engine: { timeline: buildTimeline, comp: makeCompositor, replay: replayTo },
soundOn: soundOn,
setSoundOn: setSoundOn,
players: function () { return players; },
find: function (id) {
if (!id) return null;
for (var i = 0; i < players.length; i++) {
if (players[i].state().id === id) return players[i];
}
return null;
}
};
global.SkriblInline = api;
if (doc) {
if (doc.readyState === 'loading') {
doc.addEventListener('DOMContentLoaded', function () { mount(); });
} else {
mount();
}
}
})(typeof window !== 'undefined' ? window : this);

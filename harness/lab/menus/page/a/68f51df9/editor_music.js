
let padDrawer = null;
let _litCv = null, _litKey = '';
const _giftTune = !!window.SKRIBL_TUNE;
if (window.SkriblMusicDrawer) padDrawer = window.SkriblMusicDrawer.wire({
trim: () => ({ start: trimStart, end: trimEnd, duration: audioDuration }),
setTrim: (start, end) => { trimStart = start; trimEnd = end; },
crossfade: () => loopCrossfadeMs,
setCrossfade: (ms) => { loopCrossfadeMs = _giftTune ? 0 : ms; },
cut: () => loopCutOnSilence,
setCut: (on) => { loopCutOnSilence = !_giftTune && !!on; },
laneHeight: _giftTune ? () => 0 : undefined,
hasTrack: () => !!audioEl && Number.isFinite(audioDuration) && audioDuration > 0,
refresh: () => { updateTrimUI(); if (musicFollow) padFollowSaid(); },
dock: () => document.getElementById('toolBar'),
lane: () => {
if (!strokes.length) return { seconds: 0, marks: [] };
const tl = buildPlaybackTimeline(), marks = [];
let cur = null, n = -1;
tl.forEach((p) => {
if (p.rest) return;
if (p.start || !cur) { if (cur) marks.push(cur); if (!p.rc) n++; cur = [p.playT, p.playT, p.erase ? null : p.color, p.rc ? null : n]; }
else cur[1] = p.playT;
});
if (cur) marks.push(cur);
return { seconds: getPlaybackDuration() / 1000, marks: marks.map((m) => [m[0] / 1000, Math.max(m[1], m[0] + 60) / 1000, null, m[2] || null, m[3]]) };
},
laneKey: () => strokes.length + ':' + (strokes.length ? getPlaybackDuration() : 0) + ':' + (typeof recolors !== 'undefined' ? recolors.length : 0) + ':' + padFollowKey(),
follow: _giftTune ? undefined : () => musicFollow,
setFollow: (f) => { musicFollow = f; padFollowSaid(); },
linesPut: () => { const f = padFollowOn() ? padFollow(buildPlaybackTimeline(true)) : null; return (f && f.put) || {}; },
lineArt: (n) => padLineArt(n),
points: () => strokes.length,
lineTap: () => finishedRecording && !recording,
lineLit: (n) => padLineLit(n),
changed: () => { if (typeof scheduleAutosave === 'function') scheduleAutosave(); },
drawingSeconds: () => strokes.length ? getPlaybackDuration(true) / 1000 : 0,
fitsByDefault: !_giftTune,
fitted: () => showToast('Loop set to your drawing length', document.getElementById('musicUploadBtn')),
playButton: () => playBtn,
audio: () => audioEl,
buffer: () => currentAudioBuffer,
loop: { start: startWebAudioLoop, stop: stopWebAudioLoop,
playing: () => _waLoop.playing(), elapsed: () => _waLoop.elapsed(), duration: () => _waLoop.duration(),
latency: () => _waLoop.latency(), ctx: () => audioCtx },
clip: buildTrimmedLoopWav,
playing: () => playing,
setPreviewing: (on) => { previewingLoop = on; },
enabled: () => musicEnabled,
setEnabled: (on) => { musicEnabled = on; },
musicOn: padMusicOn,
musicOff: padMusicOff,
syncRow: () => { syncLayerToggle(document.getElementById('musicToggle'), musicEnabled); padMusicRow(); },
tempo: () => musicTempo,
setTempo: (t) => { musicTempo = t; },
say: (words, action) => showToast(words, null, action),
});
function padFollowOn() { return !!(musicFollow && !musicFollow.off && musicEnabled && strokes.length && window.SkriblMusicFit); }
function padSongMs() {
const s = musicEnabled && strokes.length && !padFollowOn() ? padFollowSong() : null;
return s && SkriblLoopTrim.long(s.len) ? Math.round(s.len * 1000) : 0;
}
function padFollowSong() {
if (!audioEl || !(audioDuration > 0) || !(trimEnd > trimStart)) return null;
return { len: SkriblMusicDrawer.heard({ start: trimStart, end: trimEnd }, loopCrossfadeMs), start: trimStart, tempo: SkriblMusicDrawer.tempoFrom(musicTempo) };
}
function padFollowMs(own) {
if (!padFollowOn()) return Math.max(own, padSongMs());
const s = padFollowSong();
return s ? Math.round(s.len * Math.min(SkriblMusicFit.most(s.len), musicFollow.times || SkriblMusicFit.timesFor(own / 1000, s.len)) * 1000) : musicFollow.ms || 0;
}
function padFollowKey() {
if (!padFollowOn()) return '';
const s = padFollowSong(), t = s && s.tempo;
return [s ? s.len.toFixed(4) + '@' + s.start.toFixed(4) : 'kept', t ? t.bpm + '/' + t.phase + '/' + (t.bar || 4) : '', musicFollow.near, musicFollow.times || 0, musicFollow.turns || 0, JSON.stringify(musicFollow.marks || 0)].join(' ');
}
let _followed = null, _followedKey = null;
function padFollow(tl) {
if (!padFollowOn()) return padSongMs() ? { ms: padSongMs() } : null;
const s = padFollowSong();
if (!s) return musicFollow.at ? musicFollow : null;
const end = tl[tl.length - 1], key = [tl.length, end.playT, end.x, end.y, padFollowKey()].join(' ');
if (key !== _followedKey) {
const o = { len: s.len, start: s.start, tempo: s.tempo, points: strokes.length, times: musicFollow.times, near: musicFollow.near / 100, marks: musicFollow.marks };
if (SkriblLoopTrim.long(s.len)) o.turns = SkriblMusicFit.turns(getPlaybackDuration(true) / 1000, o, musicFollow.turns);
_followed = SkriblMusicFit.fit(SkriblMusicFit.lines(tl, strokes), o);
_followedKey = key;
}
return _followed;
}
function padFollowKept() {
if (!musicFollow) return {};
const f = { near: musicFollow.near };
if (musicFollow.times) f.times = musicFollow.times;
if (musicFollow.turns) f.turns = musicFollow.turns;
if (musicFollow.marks && musicFollow.marks.length) f.marks = musicFollow.marks;
if (musicFollow.off) f.off = true;
const got = padFollowOn() ? padFollow(buildPlaybackTimeline(true)) : null;
if (got && got.at) { f.at = got.at; f.ms = got.ms; }
return { follow: f };
}
function padFollowPosted(by, len) {
if (padFollowOn()) return SkriblMusicFit.moved(padFollowKept().follow, -by, len);
return padSongMs() ? { off: true, ms: padSongMs() } : null;
}
const padSong = window.SkriblHold ? SkriblHold.songClock() : null;
let padSongSrc = null, padSongAt = 0, padSongWall = 0;
window.padInTime = (at) => {
if (!padSong || !_waLoop.playing() || musicRate() !== replayRate) { padSongSrc = null; if (padSong) padSong.ended(); return at; }
const now = performance.now(), len = _waLoop.duration() * 1000, off = () => _waLoop.began().off * 1000;
const place = () => off() + Math.round((at - off()) / len) * len;
const away = _waLoop.source() === padSongSrc ? Math.abs(at - padSongAt - (now - padSongWall) * replayRate) > 40 : Math.abs(place() - at) > 60;
if (away) startWebAudioLoop(null, (at % len) / 1000);
const src = _waLoop.source();
if (!src) return at;
if (src !== padSongSrc) {
padSongSrc = src;
padSong.began(audioCtx, place(), replayRate, _waLoop.began().t);
}
const t = padSong.at(at);
playStart -= (t - at) / replayRate;
padSongAt = t; padSongWall = now;
if (!padRepeat && !padSongSrc.over && playTotal - t < 500 * replayRate) { padSongSrc.over = 1; _waLoop.ends(padSong.when(playTotal)); }
return t;
};
function padFollowSaid() { if (durationBadge && !playing) { const t = formatDuration(getPlaybackDuration()); if (durationBadge.textContent !== t) durationBadge.textContent = t; } }
let _artKey = null, _artAll = null;
function padLineArt(n) {
const lg = getCanvasLogicalSize(), W = 168, H = Math.max(60, Math.round(W * lg.height / lg.width)), k = W / lg.width, key = [strokes.length, W, H, bgColor].join(' ');
const line = (x, a, b) => {
const p = strokes[a];
x.strokeStyle = x.fillStyle = p.color; x.lineCap = x.lineJoin = 'round';
x.beginPath(); x.arc(p.x, p.y, p.size / 2, 0, 7); x.fill();
for (let i = a + 1; i < b; i++) { const q = strokes[i - 1], r = strokes[i]; x.lineWidth = Math.max(r.size, 1 / k); x.beginPath(); x.moveTo(q.x, q.y); x.lineTo(r.x, r.y); x.stroke(); }
};
const at = []; strokes.forEach((p, i) => { if (!i || p.start) at.push(i); }); at.push(strokes.length);
const fresh = () => { const c = document.createElement('canvas'); c.width = W; c.height = H; const x = c.getContext('2d'); x.scale(k, k); return [c, x]; };
if (key !== _artKey) {
const [c, x] = fresh();
x.fillStyle = bgColor; x.fillRect(0, 0, lg.width, lg.height);
for (let i = 0; i + 1 < at.length; i++) if (!strokes[at[i]].erase) line(x, at[i], at[i + 1]);
x.globalAlpha = 0.8; x.fillStyle = bgColor; x.fillRect(0, 0, lg.width, lg.height);
_artAll = c; _artKey = key;
}
const [c, x] = fresh();
x.save(); x.setTransform(1, 0, 0, 1, 0, 0); x.drawImage(_artAll, 0, 0); x.restore();
n %= at.length - 1;
line(x, at[n], at[n + 1]);
return c;
}
const LINE_REACH = 14;
function padLineAt(i) { let n = -1; for (let k = 0; k <= i; k++) if (!k || strokes[k].start) n++; return n; }
let _linePress = null;
function padLinePress(e) {
const before = _linePress;
if (before) before.end();
if (!padDrawer || !window.SkriblRecolor || !finishedRecording || recording || !_padDrawerCtl.isOpen('music')) return false;
if (padDrawer.lines() < 2) return false;
const ix = SkriblRecolor.index(strokes, strokeGroups), turn = padDrawer.lines() * padDrawer.turnSeen();
const reach = LINE_REACH * getCanvasLogicalSize().width / (canvas.getBoundingClientRect().width || 1);
const under = (ev) => { const p = getPos(ev), got = SkriblRecolor.hit(ix, p.x, p.y, reach); return got ? turn + padLineAt(got.i) : null; };
let n = under(e);
if (n == null && padDrawer.line() == null) return false;
const press = _linePress = { had: before ? before.had : padDrawer.line(), end: () => {
_linePress = null;
window.removeEventListener('pointermove', move, true);
window.removeEventListener('pointerup', up, true);
window.removeEventListener('pointercancel', up, true);
} };
const move = (ev) => {
if (pinching) { press.end(); padDrawer.takeLine(press.had); return; }
if (ev.pointerId !== e.pointerId) return;
if (ev.cancelable) ev.preventDefault();
const m = under(ev);
if (m != null && m !== n) padDrawer.takeLine(n = m);
};
const up = (ev) => {
if (ev.pointerId !== e.pointerId) return;
press.end();
if (n == null) padDrawer.takeLine(null);
};
window.addEventListener('pointermove', move, true);
window.addEventListener('pointerup', up, true);
window.addEventListener('pointercancel', up, true);
if (n != null) padDrawer.takeLine(n);
return true;
}
function padLineLit(n) {
const open = !!_padDrawerCtl && _padDrawerCtl.isOpen('music'), at = [];
canvasWrap.classList.toggle('line-tap', open && padFollowOn());
if (n != null && open) { strokes.forEach((p, i) => { if (!i || p.start) at.push(i); }); n %= at.length; at.push(strokes.length); }
const key = n + 1 < at.length ? [n, strokes.length, recolors.length, canvas.width, canvas.height, canvas.offsetWidth, canvas.offsetHeight, canvas.offsetLeft, canvas.offsetTop, bgColor].join(' ') : '';
if (key === _litKey) return;
_litKey = key;
if (!key) { if (_litCv) _litCv.classList.remove('on'); return; }
if (!_litCv) { _litCv = document.createElement('canvas'); _litCv.className = 'line-lit'; _litCv.setAttribute('aria-hidden', 'true'); canvas.after(_litCv); void _litCv.offsetWidth; }
_litCv.classList.toggle('is-still', window.matchMedia('(prefers-reduced-motion: reduce)').matches);
const b = parseFloat(getComputedStyle(canvas).borderTopWidth) || 0, W = canvas.width, H = canvas.height, k = W / getCanvasLogicalSize().width;
Object.assign(_litCv.style, { left: canvas.offsetLeft + b + 'px', top: canvas.offsetTop + b + 'px', width: canvas.offsetWidth - 2 * b + 'px', height: canvas.offsetHeight - 2 * b + 'px' });
const cut = document.createElement('canvas'), y = cut.getContext('2d'), x = _litCv.getContext('2d');
cut.width = _litCv.width = W; cut.height = _litCv.height = H;
y.scale(k, k); y.lineCap = y.lineJoin = 'round';
y.beginPath(); y.arc(strokes[at[n]].x, strokes[at[n]].y, strokes[at[n]].size / 2, 0, 7); y.fill();
for (let i = at[n] + 1; i < at[n + 1]; i++) { const p = strokes[i - 1], q = strokes[i]; y.lineWidth = Math.max(p.size, q.size, 1 / k); y.beginPath(); y.moveTo(p.x, p.y); y.lineTo(q.x, q.y); y.stroke(); }
y.setTransform(1, 0, 0, 1, 0, 0); y.globalCompositeOperation = 'source-in'; y.drawImage(padArtwork(), 0, 0, W, H);
x.globalAlpha = 0.76; x.fillStyle = bgColor; x.fillRect(0, 0, W, H);
x.globalAlpha = 1; x.drawImage(cut, 0, 0);
cut.width = cut.height = 0;
_litCv.classList.add('on');
}
function padLinesDown() { if (padDrawer && padDrawer.line() != null) padDrawer.takeLine(null); padLineLit(null); }
if (window.ResizeObserver) new ResizeObserver(() => { if (_litKey) padLineLit(padDrawer.line()); }).observe(canvas);
function stopLoopPreview() { if (padDrawer) padDrawer.stopPreview(); }
function setCrossfadeUI() { if (padDrawer) padDrawer.syncCrossfade(); }
function syncMusicDrawer() { if (padDrawer) padDrawer.sync(); }
function resetMusicView() { if (padDrawer) padDrawer.resetView(); }
function padMusicRow() {
if (!window.SkriblPendingCards || !window.SkriblPendingCards.renderRow) return;
window.SkriblPendingCards.renderRow('music', {
name: audioEl && audioEl._fileName, dur: audioDuration, on: musicEnabled,
song: SkriblMusicDrawer.songOf({ start: trimStart, end: trimEnd, duration: audioDuration })
});
}
musicUploadBtn.addEventListener('click', (e) => {
if (e.target.closest('.dropzone-remove')) return;
if (!musicUploadBtn.classList.contains('loaded')) {
musicInput.click();
}
});
musicInput.addEventListener('change', async (e) => {
const file = e.target.files[0];
const seq = ++musicSelectionSeq;
const refused = () => { if (typeof padPickRefused === 'function') padPickRefused('music', file); };
const err = validateMusicFile(file);
if (err) { if (seq === musicSelectionSeq) showToast(err, musicUploadBtn); refused(); return; }
const decodeErr = await skriblDecodeCheckAudio(file);
if (seq !== musicSelectionSeq) return;
if (decodeErr) { showToast(decodeErr, musicUploadBtn); musicInput.value = ''; refused(); return; }
if (typeof padPickTaken === 'function') padPickTaken('music', file);
forgetBinned();
if (audioEl && audioEl._objectUrl) URL.revokeObjectURL(audioEl._objectUrl);
const url = URL.createObjectURL(file);
audioEl = new Audio(url);
audioEl._objectUrl = url;
const thisAudio = audioEl;
beginMediaRead();
const songText = window.SkriblSongText ? window.SkriblSongText.of(file)
: new Promise((resolve, reject) => { const r = new FileReader();
r.onload = () => resolve(r.result); r.onerror = () => reject(r.error); r.readAsDataURL(file); });
songText.then((text) => {
if (audioEl === thisAudio && thisAudio) thisAudio._draftData = text;
}, () => {}).then(() => { endMediaRead(); });
audioEl._fileName = file.name;
audioEl.addEventListener('loadedmetadata', () => {
if (audioEl !== thisAudio) return;
audioDuration = audioEl.duration;
trimStart = 0;
trimEnd = Math.min(audioDuration, 20);
musicDetail.hidden = false;
musicUploadBtn.classList.add('loaded');
resetMusicToggle();
resetMusicView();
musicTabDot.hidden = false;
document.getElementById('musicRemove').hidden = false;
updateTrimUI();
padMusicRow();
const _restoringTrim = (typeof pendingMusicMeta !== 'undefined' && pendingMusicMeta);
if (!_restoringTrim) { musicTempo = null; musicFollow = null; loopCutOnSilence = !_giftTune; }
const _pick = !_restoringTrim && padDrawer ? padDrawer.applyPick() : null;
if (_pick && _pick.fits) showToast('Loop set to your drawing length', musicUploadBtn);
if (typeof pendingMusicMeta !== 'undefined' && pendingMusicMeta) {
const _meta = pendingMusicMeta;
applyPendingMusicSettings(_meta);
pendingMusicMeta = null;
if (_meta.enabled === false) {
musicEnabled = false;
syncLayerToggle(document.getElementById('musicToggle'), false);
padMusicRow();
}
const mCard = document.getElementById('musicPending');
if (mCard) mCard.hidden = true;
musicUploadBtn.hidden = false;
refreshPendingCards();
}
if (typeof scheduleAutosave === 'function') scheduleAutosave();
});
if (!audioCtx) audioCtx = new (window.AudioContext || window.webkitAudioContext)();
window._skriblDecodePending = file.arrayBuffer().then(buf => audioCtx.decodeAudioData(buf)).then(audioBuffer => {
if (seq !== musicSelectionSeq) return;
currentAudioBuffer = audioBuffer;
setTimeout(() => {
if (seq !== musicSelectionSeq) return;
syncMusicDrawer();
}, 50);
}).catch(() => {}).finally(() => {
if (seq === musicSelectionSeq) window._skriblDecodePending = null;
});
});
function validateMusicFile(file) { return window.SkriblMedia.validateAudioFile(file); }
let binnedAudio = null, binAgain = false;
function forgetBinned() {
if (binnedAudio && binnedAudio !== audioEl && binnedAudio._objectUrl) URL.revokeObjectURL(binnedAudio._objectUrl);
binnedAudio = null;
}
function putSongBack(k) {
if (audioEl || binnedAudio !== k.audio || k.seq !== skriblLoadSeq) return;
binnedAudio = null;
musicSelectionSeq++;
audioEl = k.audio; audioDuration = k.duration; trimStart = k.start; trimEnd = k.end; currentAudioBuffer = k.buffer;
loopCrossfadeMs = k.ms; musicTempo = k.tempo; musicFollow = k.follow || null; loopCutOnSilence = k.cut; musicEnabled = k.enabled;
syncLayerToggle(document.getElementById('musicToggle'), musicEnabled);
musicDetail.hidden = false;
musicUploadBtn.classList.add('loaded');
musicTabDot.hidden = false;
document.getElementById('musicRemove').hidden = false;
setCrossfadeUI();
updateTrimUI();
padMusicRow();
syncMusicDrawer();
if (typeof padMediaBack === 'function') padMediaBack('music', k.file, audioEl._draftData, audioEl._fileName);
if (typeof scheduleAutosave === 'function') scheduleAutosave();
}
function binSongAgain() {
binAgain = true;
try {
if (window.SkriblPendingCards && window.SkriblPendingCards.removeNow) window.SkriblPendingCards.removeNow('music');
else musicRemove.click();
} finally { binAgain = false; }
}
musicRemove.addEventListener('click', (e) => {
musicSelectionSeq++;
e.stopPropagation();
stopLoopPreview();
if (typeof pendingMusicMeta !== 'undefined') pendingMusicMeta = null;
{ const c = document.getElementById('musicPending'); if (c) c.hidden = true; }
const kept = (e.isTrusted || binAgain) && padDrawer && audioEl && audioEl._draftData && currentAudioBuffer
? { audio: audioEl, duration: audioDuration, start: trimStart, end: trimEnd, buffer: currentAudioBuffer,
ms: loopCrossfadeMs, tempo: musicTempo, follow: musicFollow, cut: loopCutOnSilence, enabled: musicEnabled, seq: skriblLoadSeq,
file: typeof padMediaFile === 'function' ? padMediaFile('music') : null }
: null;
forgetBinned();
if (audioEl) {
audioEl.pause();
if (kept) binnedAudio = audioEl;
else if (audioEl._objectUrl) URL.revokeObjectURL(audioEl._objectUrl);
audioEl = null;
}
musicDetail.hidden = true;
musicInput.value = '';
musicUploadBtn.classList.remove('loaded');
padMusicRow();
musicTabDot.hidden = true;
document.getElementById('musicRemove').hidden = true;
currentAudioBuffer = null;
loopCrossfadeMs = 0; if (typeof setCrossfadeUI === 'function') setCrossfadeUI();
musicTempo = null; musicFollow = null;
loopCutOnSilence = false;
syncMusicDrawer();
if (kept) padDrawer.binned({ put: () => putSongBack(kept), drop: binSongAgain });
});
let padPlayTimer = null;
function padMusicOn() {
if (!audioEl || !playing) return;
if (playPaused) { if (currentAudioBuffer) pausedMusic = 'wa'; return; }
playMusicLooped(playTotal, null, Math.min(playTotal, (performance.now() - playStart) * replayRate));
}
function padMusicOff() {
if (padPlayTimer) { clearInterval(padPlayTimer); padPlayTimer = null; }
stopWebAudioLoop();
if (audioEl) audioEl.pause();
if (padDrawer) padDrawer.playhead(null);
if (playPaused) pausedMusic = null;
}
function drawingAt() { return scrubbing ? lastTargetMs : (performance.now() - playStart) * replayRate; }
function playMusicLooped(drawingMs, onStarted, fromMs) {
if (!audioEl) {
if (onStarted) onStarted();
return;
}
const from = fromMs || 0;
let handedOff = false;
const nativeFallback = () => {
if (handedOff) return;
handedOff = true;
playNativeLooped(drawingMs, onStarted, from);
};
if (startWebAudioLoop(nativeFallback, from / replayRate * musicRate() / 1000)) {
if (onStarted) onStarted();
if (padPlayTimer) clearInterval(padPlayTimer);
const loopCheckWA = padPlayTimer = setInterval(() => {
if (!playing) { stopWebAudioLoop(); if (padDrawer) padDrawer.playhead(null); clearInterval(loopCheckWA); return; }
if (playPaused) return;
if (padDrawer) padDrawer.playhead(webAudioLoopSongTime());
if (!padRepeat && drawingAt() >= drawingMs) { stopWebAudioLoop(); if (padDrawer) padDrawer.playhead(null); clearInterval(loopCheckWA); }
}, 100);
return;
}
nativeFallback();
}
function playNativeLooped(drawingMs, onStarted, fromMs) {
if (!audioEl) { if (onStarted) onStarted(); return; }
const from = fromMs || 0, len = trimEnd - trimStart;
audioEl.currentTime = trimStart + (len > 0 ? (from / replayRate / 1000) % len : 0);
const playPromise = audioEl.play();
let begun = false;
const begin = () => { begun = true; if (onStarted) onStarted(); };
if (playPromise && typeof playPromise.then === 'function') {
playPromise.then(begin).catch(begin);
} else {
begin();
}
if (padPlayTimer) clearInterval(padPlayTimer);
const loopCheck = padPlayTimer = setInterval(() => {
if (!playing) {
audioEl.pause();
if (padDrawer) padDrawer.playhead(null);
clearInterval(loopCheck);
return;
}
if (playPaused) return;
if (audioEl.currentTime >= trimEnd - 0.05) {
audioEl.currentTime = trimStart;
audioEl.play();
}
if (padDrawer) padDrawer.playhead(audioEl.currentTime);
if (begun && !padRepeat && drawingAt() >= drawingMs) {
audioEl.pause();
if (padDrawer) padDrawer.playhead(null);
clearInterval(loopCheck);
}
}, 100);
}

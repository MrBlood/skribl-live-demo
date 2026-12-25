// Editor-only: the Pad's half of the music drawer.
//
// THE DRAWER'S CONTROLS ARE lib/musicdrawer.js's, one copy shared with Flip
// (owner: "it needs to be the same music editor on both pad and flip"): the
// one view and its four doors, Skribl's pick, the timeline and the Restart view
// (lib/musictimeline.js, lib/musicrestart.js), nudges and typed times, Smooth
// restart, Cut on silence, As long as my drawing, Whole song, Follow the
// music, the hear buttons, Play with my drawing, Tap the beat and the switch. The Pad hands it its
// own state through the hooks below. What is left here is the
// Pad's own: the file row (add and remove), the hooks, and Play's music loop,
// which follows the replay's speed.
//
// WHAT STAYED IN app.js, and why. The drawer's STATE and the functions the
// PLAYER reaches through loadSkribl (clampTrim, updateTrimUI,
// showToast and the rest) are still in app.js. A binding declared in an
// editor-only file does not exist on the player at all, so any player code
// touching it throws — state can never live here. This file only holds things
// nothing on the player names.
//
// LOAD ORDER: classic script reading globals app.js declares. Keep it after
// app.js and lib/musicdrawer.js, and out of skribl_player.html.
let padDrawer = null;
let _litCv = null, _litKey = '';   // the line lit on the drawing (padLineLit, below): the wiring asks for it at once
// A GIFT'S TUNE (?tune=1, the Add a tune layer; lib/drawpaper.js): it plays
// once, so it never restarts: no smooth restart and no cut, whatever Skribl's
// pick would say for a loop, so what Hear the tune plays is what the gift
// gets (editor_post.js useTune builds it with neither), and the timeline has
// no drawing's lane (lib/musictimeline.js).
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
  // The timeline's drawing lane: each stroke when it replays, at 1x with
  // Pauses as they replay (the replay's own timeline, so a recolour's moment
  // is in it), in the ink it was drawn in (an eraser's, the lane's own).
  // Walked again only when the drawing changes (laneKey).
  // Which line each is, counted from 0 (lib/musicfit.js lines()): the last of
  // its five, null for a recolour's moment.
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
  // FOLLOW THE MUSIC (below): the setting, and a line as the lane shows it held.
  follow: _giftTune ? undefined : () => musicFollow,
  setFollow: (f) => { musicFollow = f; padFollowSaid(); },
  // The lines put somewhere that are there: { line: second of the replay }.
  linesPut: () => { const f = padFollowOn() ? padFollow(buildPlaybackTimeline(true)) : null; return (f && f.put) || {}; },
  lineArt: (n) => padLineArt(n),
  points: () => strokes.length,
  // A line tapped on the drawing itself (below), and the one chosen, lit on it.
  lineTap: () => finishedRecording && !recording,
  lineLit: (n) => padLineLit(n),
  changed: () => { if (typeof scheduleAutosave === 'function') scheduleAutosave(); },
  // The replay's length at 1x, pauses as Pauses replays them: the hand's own,
  // whatever it follows, so As long as my drawing never chases itself.
  drawingSeconds: () => strokes.length ? getPlaybackDuration(true) / 1000 : 0,
  // A new song's loop is as long as the drawing already there, as it was
  // (a gift's tune has no drawing in its layer).
  fitsByDefault: !_giftTune,
  // Skribl has listened and the loop it started on is as long as the drawing
  // (a song with no steady beat): said once it is true, not before.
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
  // The row says "Muted" while the track is switched off.
  syncRow: () => { syncLayerToggle(document.getElementById('musicToggle'), musicEnabled); padMusicRow(); },
  tempo: () => musicTempo,
  setTempo: (t) => { musicTempo = t; },
  // The drawer's notes (the end setting the beat, with its Undo): the Pad's
  // toast, just under the header.
  say: (words, action) => showToast(words, null, action),
});
/* ---- FOLLOW THE MUSIC (lib/musicfit.js; the owner's "Music yes to your
 * picks", Dec 22). The Pad's half: whether this drawing follows its song, how
 * long that makes it, and where its lines go, worked out from the drawing, the
 * loop and its beat as they are now, and once for each of those. A song still
 * loading back leaves them where they were kept (its `at` and `ms`). */
function padFollowOn() { return !!(musicFollow && !musicFollow.off && musicEnabled && strokes.length && window.SkriblMusicFit); }
// UNDER A WHOLE SONG IT DOES NOT FOLLOW (lib/looptrim.js long()): how long the
// song is, in ms, or 0. The drawing is drawn once at the hand's pace and rests
// while the song plays on (lib/holdtiming.js lay()).
function padSongMs() {
  const s = musicEnabled && strokes.length && !padFollowOn() ? padFollowSong() : null;
  return s && SkriblLoopTrim.long(s.len) ? Math.round(s.len * 1000) : 0;
}
function padFollowSong() {
  if (!audioEl || !(audioDuration > 0) || !(trimEnd > trimStart)) return null;
  return { len: SkriblMusicDrawer.heard({ start: trimStart, end: trimEnd }, loopCrossfadeMs), start: trimStart, tempo: SkriblMusicDrawer.tempoFrom(musicTempo) };
}
// `own`: the replay at the hand's own pace, in ms.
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
// The fit for the replay's list `tl` (at its own pace), or null at the hand's own.
function padFollow(tl) {
  if (!padFollowOn()) return padSongMs() ? { ms: padSongMs() } : null;
  const s = padFollowSong();
  if (!s) return musicFollow.at ? musicFollow : null;
  const end = tl[tl.length - 1], key = [tl.length, end.playT, end.x, end.y, padFollowKey()].join(' ');
  if (key !== _followedKey) {
    // A short one under a whole song draws itself again (lib/musicfit.js), as
    // many times as leave it no quicker than it was drawn, or as the artist says.
    const o = { len: s.len, start: s.start, tempo: s.tempo, points: strokes.length, times: musicFollow.times, near: musicFollow.near / 100, marks: musicFollow.marks };
    if (SkriblLoopTrim.long(s.len)) o.turns = SkriblMusicFit.turns(getPlaybackDuration(true) / 1000, o, musicFollow.turns);
    _followed = SkriblMusicFit.fit(SkriblMusicFit.lines(tl, strokes), o);
    _followedKey = key;
  }
  return _followed;
}
// The setting as a draft, a backup or a post keeps it: { follow }, or {} for a
// drawing that never had one, which writes what it always did.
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
// ...and as a post says it: its lines and marks as they fall in the clip,
// which starts at the stretch's start (`by` seconds into the song) and lasts
// `len`; or how long the song is, for a drawing that rests under one.
function padFollowPosted(by, len) {
  if (padFollowOn()) return SkriblMusicFit.moved(padFollowKept().follow, -by, len);
  return padSongMs() ? { off: true, ms: padSongMs() } : null;
}
/* IN TIME ALL THE WAY. A drawing that follows its music takes its time from the
 * song's own clock, as heard (lib/holdtiming.js songClock), as a link's player
 * and the feed's do: a song that began a moment late, a stall, headphones a
 * fifth of a second behind, and its lines still start on the beat. Asked on
 * every frame of its replay (app.js editorReplayFrame) with where the page's
 * clock has the drawing; answers where it is.
 * THE SONG GOES WHERE THE DRAWING IS TAKEN. A scrub moved the drawing alone,
 * and from there on neither was in time with the other. So a drawing found
 * away from where it was left (a scrub, a key, a new speed) has its song begun
 * again at its place.
 * AND IT ENDS ON ITS LAST BEAT: the drawing is done as the loop comes round, and
 * the song, stopped once it was, had begun again.
 * At a speed the song does not keep, or on the <audio> hand-off, the page's
 * clock has it, as every other replay. */
const padSong = window.SkriblHold ? SkriblHold.songClock() : null;
let padSongSrc = null, padSongAt = 0, padSongWall = 0;
window.padInTime = (at) => {
  if (!padSong || !_waLoop.playing() || musicRate() !== replayRate) { padSongSrc = null; if (padSong) padSong.ended(); return at; }
  const now = performance.now(), len = _waLoop.duration() * 1000, off = () => _waLoop.began().off * 1000;
  // Where the drawing was as the source began, in the round nearest to it.
  const place = () => off() + Math.round((at - off()) / len) * len;
  const away = _waLoop.source() === padSongSrc ? Math.abs(at - padSongAt - (now - padSongWall) * replayRate) > 40 : Math.abs(place() - at) > 60;
  if (away) startWebAudioLoop(null, (at % len) / 1000);
  const src = _waLoop.source();
  if (!src) return at;   // its sound still waking (a phone call, a screen that slept): it joins the drawing once it has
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
// The replay's length, on the canvas's own readout, once it changes.
function padFollowSaid() { if (durationBadge && !playing) { const t = formatDuration(getPlaybackDuration()); if (durationBadge.textContent !== t) durationBadge.textContent = t; } }
// One line of the drawing in full, the rest of it faint: what the lane shows
// over the finger that holds it, for the drawing itself may be scrolled away.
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
  n %= at.length - 1;   // whichever time through it is (a short drawing under a whole song)
  line(x, at[n], at[n + 1]);
  return c;
}

/* ---- TAP A LINE ON THE DRAWING (the whole song's mock, its second pick: the
 * owner's "All yes", Dec 22). A song of a minute and a half may have a hundred
 * lines under it, each three pixels wide in the strip; on the drawing each is
 * itself. So with the music drawer open on a finished drawing that follows its
 * song, a finger on a line chooses it: it stays as it is and the rest goes
 * faint, its block is ringed in the strip, and the drawer's row says where in
 * the song it is and moves it. It is the strip's own choice (lib/musicdrawer.js
 * takeLine), so a line chosen there is lit here too.
 * A finger that slides takes the line it comes to, so a crowded corner can be
 * aimed at; the paper puts the choice down, and with nothing chosen it says
 * what a finished drawing always says. It lays no ink, so the drawing stays
 * finished (editor_draw.js startDraw asks here above the lock). Two fingers are
 * the pinch, and leave the choice as it was; a lift the page never heard
 * (lib/lostlift.js) never holds the next finger off. Not Flip's: its pages turn
 * on the beat already, and a page is caught in its strip. */
const LINE_REACH = 14;   // CSS px round a line that still take it
function padLineAt(i) { let n = -1; for (let k = 0; k <= i; k++) if (!k || strokes[k].start) n++; return n; }
let _linePress = null;   // the press under way: { had: the line chosen before it, end() }
function padLinePress(e) {
  const before = _linePress;
  if (before) before.end();
  if (!padDrawer || !window.SkriblRecolor || !finishedRecording || recording || !_padDrawerCtl.isOpen('music')) return false;
  if (padDrawer.lines() < 2) return false;
  const ix = SkriblRecolor.index(strokes, strokeGroups), turn = padDrawer.lines() * padDrawer.turnSeen();   // the time through that is looked at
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
// The light: the drawing's own paper laid over it, and on that the one line, cut
// from the picture as the screen has it, so what was rubbed out stays so. Drawn
// again only when the line, the drawing or its size has changed; styles.css
// shows it on a finished drawing alone, and never over a replay.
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
  cut.width = cut.height = 0;   // a phone keeps few big canvases
  _litCv.classList.add('on');
}
// The drawer put away: nothing chosen, and the drawing as it is.
function padLinesDown() { if (padDrawer && padDrawer.line() != null) padDrawer.takeLine(null); padLineLit(null); }
if (window.ResizeObserver) new ResizeObserver(() => { if (_litKey) padLineLit(padDrawer.line()); }).observe(canvas);

// app.js reaches these by name, typeof-guarded, because the player has no drawer.
function stopLoopPreview() { if (padDrawer) padDrawer.stopPreview(); }
function setCrossfadeUI() { if (padDrawer) padDrawer.syncCrossfade(); }
function syncMusicDrawer() { if (padDrawer) padDrawer.sync(); }
function resetMusicView() { if (padDrawer) padDrawer.resetView(); }

// The file row: the drop area until a track is added, then the track itself
// (lib/pendingcards.js renderRow writes its name and "Loops under the drawing
// · 0:08"). Called after every change this drawer makes to them, and by
// app.js's loadSkribl through a typeof guard, because the player loads app.js
// and has no drawer.
function padMusicRow() {
  if (!window.SkriblPendingCards || !window.SkriblPendingCards.renderRow) return;
  window.SkriblPendingCards.renderRow('music', {
    name: audioEl && audioEl._fileName, dur: audioDuration, on: musicEnabled,
    song: SkriblMusicDrawer.songOf({ start: trimStart, end: trimEnd, duration: audioDuration })
  });
}

// Drops are taken by the whole media card (lib/pendingcards.js bindDrops,
// wired in editor_bar.js), not by the row.
musicUploadBtn.addEventListener('click', (e) => {
  if (e.target.closest('.dropzone-remove')) return;
  if (!musicUploadBtn.classList.contains('loaded')) {
    musicInput.click();
  }
});
musicInput.addEventListener('change', async (e) => {
  const file = e.target.files[0];
  const seq = ++musicSelectionSeq;
  // THE DRAFT IS TOLD WHICH WAY IT WENT (editor_draft.js, A PICK IS THE
  // DRAWING'S ONCE THE EDITOR HAS TAKEN IT): refused, and the song that was
  // there is still the drawing's; taken (below), and this file is.
  const refused = () => { if (typeof padPickRefused === 'function') padPickRefused('music', file); };
  const err = validateMusicFile(file);
  if (err) { if (seq === musicSelectionSeq) showToast(err, musicUploadBtn); refused(); return; }
  // Bytes, not just the label. (Round 6, #7)
  const decodeErr = await skriblDecodeCheckAudio(file);
  if (seq !== musicSelectionSeq) return;          // superseded or removed mid-decode
  if (decodeErr) { showToast(decodeErr, musicUploadBtn); musicInput.value = ''; refused(); return; }
  if (typeof padPickTaken === 'function') padPickTaken('music', file);
  forgetBinned();   // the bin's Undo is for the song before this one
  if (audioEl && audioEl._objectUrl) URL.revokeObjectURL(audioEl._objectUrl);
  const url = URL.createObjectURL(file);
  audioEl = new Audio(url);
  audioEl._objectUrl = url;
  // Keep a base64 copy so drafts can embed the full song. Made off the page
  // (lib/songtext.js, the speed fixes, Nov 5): FileReader made it here, and a
  // two-minute song's text held a slower phone's page up to 1.9 s.
  const thisAudio = audioEl;
  beginMediaRead();
  const songText = window.SkriblSongText ? window.SkriblSongText.of(file)
    : new Promise((resolve, reject) => { const r = new FileReader();
        r.onload = () => resolve(r.result); r.onerror = () => reject(r.error); r.readAsDataURL(file); });
  songText.then((text) => {
    // Only attach if this is still the same audio object (guards against a
    // fast remove/replace before the text was made).
    if (audioEl === thisAudio && thisAudio) thisAudio._draftData = text;
  }, () => {}).then(() => { endMediaRead(); });
  audioEl._fileName = file.name;
  audioEl.addEventListener('loadedmetadata', () => {
    if (audioEl !== thisAudio) return;   // taken away, or another chosen, before its length came
    audioDuration = audioEl.duration;
    trimStart = 0;
    trimEnd = Math.min(audioDuration, 20);
    musicDetail.hidden = false;
    musicUploadBtn.classList.add('loaded');
    resetMusicToggle();
    // A new song's timeline starts where it belongs, as Flip's does: the
    // last track's view belonged to a different song.
    resetMusicView();
    musicTabDot.hidden = false;
    document.getElementById('musicRemove').hidden = false;
    updateTrimUI();
    padMusicRow();
    // "Just works" default: Skribl's pick (lib/musicdrawer.js). With a
    // recording already there the loop is as long as the drawing, so the
    // music and the replay come round together, with a smooth restart; the
    // levels are one tap away. Skipped while restoring saved trim from an
    // autosave/draft, so a user's chosen loop is never overwritten.
    const _restoringTrim = (typeof pendingMusicMeta !== 'undefined' && pendingMusicMeta);
    // A new song's beat is its own: tapped again; and it is cut on silence,
    // but for a gift's tune, which plays once (setCut, above).
    if (!_restoringTrim) { musicTempo = null; musicFollow = null; loopCutOnSilence = !_giftTune; }
    const _pick = !_restoringTrim && padDrawer ? padDrawer.applyPick() : null;
    if (_pick && _pick.fits) showToast('Loop set to your drawing length', musicUploadBtn);
    // Reapply any pending trim from an autosave restore, from THIS path so it
    // can't race a separately-attached listener.
    if (typeof pendingMusicMeta !== 'undefined' && pendingMusicMeta) {
      const _meta = pendingMusicMeta;
      applyPendingMusicSettings(_meta);
      pendingMusicMeta = null;
      // The switch comes back as it was left: the autosave keeps it, as Flip's does.
      if (_meta.enabled === false) {
        musicEnabled = false;
        syncLayerToggle(document.getElementById('musicToggle'), false);
        padMusicRow();
      }
      const mCard = document.getElementById('musicPending');
      if (mCard) mCard.hidden = true;
      musicUploadBtn.hidden = false;
      // Same omission as the photo path above — the dot kept its amber
      // .pending class after the file was successfully re-added.
      refreshPendingCards();
    }
    if (typeof scheduleAutosave === 'function') scheduleAutosave();
  });

  if (!audioCtx) audioCtx = new (window.AudioContext || window.webkitAudioContext)();
  // v211 (v210 review F2): the decode is RETAINED as a promise the poster
  // can await. mediaBusy is cleared by the FileReader's onload — a different
  // async chain from this one — so "media ready" and "decoded" were never the
  // same instant, and a post in the gap saw currentAudioBuffer === null and
  // silently skipped the loop crop, shipping the full source. Same
  // readiness/decode split as Bug A, on the write side.
  // THE SEQ CHECK HAS TO BE INSIDE THE DECODE, not only before it.
  // `seq` was captured at the top of this handler and checked twice above, but
  // both checks run BEFORE decodeAudioData is awaited — so they prove the
  // selection was current when the decode STARTED, which is not the question.
  // Select A, select B, let B finish first and A finish last, and A's
  // completion wrote its buffer over B's: reproduced with A=3.00s and B=9.00s
  // leaving currentAudioBuffer at 3.00s while audioDuration still read 9.00s.
  // A split state, not just a stale waveform — the poster crops from
  // currentAudioBuffer, so the track shown and the audio shipped were different
  // recordings.
  window._skriblDecodePending = file.arrayBuffer().then(buf => audioCtx.decodeAudioData(buf)).then(audioBuffer => {
    if (seq !== musicSelectionSeq) return;        // superseded while decoding
    currentAudioBuffer = audioBuffer;
    setTimeout(() => {
      if (seq !== musicSelectionSeq) return;      // and superseded before the paint
      syncMusicDrawer();                          // the timeline, with the song's waveform
    }, 50);
  }).catch(() => {}).finally(() => {
    // Only the CURRENT decode may clear the shared flag. An older completion
    // clearing it told shareSkribl "nothing is decoding" while the newer decode
    // was still in flight, which is the same readiness/decode split this flag
    // was added to close.
    if (seq === musicSelectionSeq) window._skriblDecodePending = null;
  });
});

// lib/media_validation.js's rule, which Flip asks too. It mirrors
// ALLOWED_AUDIO_SUBTYPES in app.py, so the editor refuses at selection time what
// the server would refuse at post time. (Review round 5, #3)
function validateMusicFile(file) { return window.SkriblMedia.validateAudioFile(file); }

// THE BIN'S WAY BACK (the owner, of the Undo, reach and Repeat page: "All
// yes"). A tap on the bin takes the song away at once, and the note under the
// header says so with an Undo, which puts it back as it was: the song, its
// loop, the loop's own Undo (lib/musicdrawer.js binned) and its bytes in the
// draft's store (editor_draft.js padMediaBack). Only the person's own tap
// offers it: New Skribl clears the song with everything else and has its own
// Undo. A song still being read has nothing whole to put back, and goes as
// before. The song's element is kept, its address with it, until another song
// comes.
let binnedAudio = null, binAgain = false;
function forgetBinned() {
  if (binnedAudio && binnedAudio !== audioEl && binnedAudio._objectUrl) URL.revokeObjectURL(binnedAudio._objectUrl);
  binnedAudio = null;
}
function putSongBack(k) {
  if (audioEl || binnedAudio !== k.audio || k.seq !== skriblLoadSeq) return;
  binnedAudio = null;
  musicSelectionSeq++;   // a decode still on its way belongs to another song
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
// Redo: the bin again, past its question, and its note again.
function binSongAgain() {
  binAgain = true;
  try {
    if (window.SkriblPendingCards && window.SkriblPendingCards.removeNow) window.SkriblPendingCards.removeNow('music');
    else musicRemove.click();
  } finally { binAgain = false; }
}
musicRemove.addEventListener('click', (e) => {
  musicSelectionSeq++;   // a pending decode must not restore what was just removed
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

// ---- Play's music loop ---------------------------------------------------
//
// CARVED FROM app.js, which every shared link downloads (owner: "1, carve
// it"). A shared link plays its music through its own loop bed (app.js,
// "Player audio") and never named any of this. Preview Loop and Test Seam,
// carved with it, are lib/musicdrawer.js's now. WHAT STAYED in app.js:
// `previewingLoop`, the flag stopPlayback reads, and the Web Audio engine
// with its wrappers (startWebAudioLoop and the rest), which editor_draw.js
// calls too.
//
// ONE TIMER: switched off and on again mid-Play, the music starts again, and
// the timer that ran it before is the one replaced.
let padPlayTimer = null;

// The switch turned on while the drawing plays: its music joins the drawing
// where it is, as Flip's comes back. Paused, it waits for the resume
// (editor_draw.js resumePlayback restarts the loop it was told of).
function padMusicOn() {
  if (!audioEl || !playing) return;
  if (playPaused) { if (currentAudioBuffer) pausedMusic = 'wa'; return; }
  playMusicLooped(playTotal, null, Math.min(playTotal, (performance.now() - playStart) * replayRate));
}
// ...and off, both engines and the playhead with them; the drawing plays on.
function padMusicOff() {
  if (padPlayTimer) { clearInterval(padPlayTimer); padPlayTimer = null; }
  stopWebAudioLoop();
  if (audioEl) audioEl.pause();
  if (padDrawer) padDrawer.playhead(null);
  if (playPaused) pausedMusic = null;
}

// THE MUSIC ENDS WHEN THE DRAWING DOES, by the drawing's own clock (its
// place, in its own time, where a scrub holds it). It counted the timer's
// ticks before, and a tick never knew of a scrub: from three quarters back to
// a tenth, the music stopped 1.5s on while the drawing played 5.6s more
// (measured on the Pad). While Repeat is on it never ends here: each round
// begins it again (editor_draw.js replayAgain).
function drawingAt() { return scrubbing ? lastTargetMs : (performance.now() - playStart) * replayRate; }

// fromMs: where in the drawing the music joins it (0, from the top).
function playMusicLooped(drawingMs, onStarted, fromMs) {
  if (!audioEl) {
    if (onStarted) onStarted();
    return;
  }
  const from = fromMs || 0;

  // Primary: sample-accurate Web Audio loop (gapless, drift-free) — the same
  // clip the post uses. The drawing replay (onStarted) starts immediately in
  // lockstep. The interval only drives the playhead + the total-time stop.
  // The native path is a FUNCTION now, not just the code below, because the
  // Web Audio attempt can fail asynchronously (an unlock that never reaches
  // 'running'). Called at most once, by whichever path gives up first.
  let handedOff = false;
  const nativeFallback = () => {
    if (handedOff) return;
    handedOff = true;
    playNativeLooped(drawingMs, onStarted, from);
  };
  // The loop runs at musicRate(): the drawing's time, over the drawing's rate
  // and times the music's, is where in the clip it has got to (resumePlayback).
  if (startWebAudioLoop(nativeFallback, from / replayRate * musicRate() / 1000)) {
    if (onStarted) onStarted();
    if (padPlayTimer) clearInterval(padPlayTimer);
    const loopCheckWA = padPlayTimer = setInterval(() => {
      if (!playing) { stopWebAudioLoop(); if (padDrawer) padDrawer.playhead(null); clearInterval(loopCheckWA); return; }
      if (playPaused) return;   // a pause is not music played
      if (padDrawer) padDrawer.playhead(webAudioLoopSongTime());
      if (!padRepeat && drawingAt() >= drawingMs) { stopWebAudioLoop(); if (padDrawer) padDrawer.playhead(null); clearInterval(loopCheckWA); }
    }, 100);
    return;
  }
  nativeFallback();
}

function playNativeLooped(drawingMs, onStarted, fromMs) {
  // Timer-wrapped <audio> loop. On iOS this is the path that actually plays:
  // the element's own gesture-driven play() has none of Web Audio's unlock
  // conditions, which is why Test Seam works on the owner's phone while the
  // Web Audio preview does not.
  if (!audioEl) { if (onStarted) onStarted(); return; }
  const from = fromMs || 0, len = trimEnd - trimStart;
  audioEl.currentTime = trimStart + (len > 0 ? (from / replayRate / 1000) % len : 0);

  const playPromise = audioEl.play();
  // The drawing's clock is the last replay's until it begins (onStarted sets
  // it), so the end is not read before then.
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

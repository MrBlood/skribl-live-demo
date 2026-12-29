
(function initPostComposer() {
const titleInput = document.getElementById('postTitleInput');
const captionInput = document.getElementById('postCaptionInput');
const submitBtn = document.getElementById('postSubmitBtn');
const publicInput = document.getElementById('postPublicInput');
const submitLabel = document.getElementById('postSubmitLabel');
let lastPostUrl = null, lastPostTitle = '';
let pendingLocalId = null;
const status = document.getElementById('postStatus');
const statusLabel = document.getElementById('postStatusLabel');
const ui = window.SkriblPostSheet.attach({
compose: window.SKRIBL_MODE === 'compose',
toast: showToast,
submit: () => submit(),
backup: () => openSaveBackup(),
cancel: () => { if (sendSkribl._abort) sendSkribl._abort.abort(); },
another: () => {
if (recording) { showToast('Tap Done to finish this take first'); return; }
clearAllWithUndo();
if (window.SkriblWrapPaper) window.SkriblWrapPaper.none();
},
onOpen: () => {
pendingLocalId = null; openChips(false); renderSpeed();
baseDecoded().then((late) => { if (late && ui.isOpen()) ui.repaint(); });
setTimeout(() => { if (audioEl && musicEnabled && !window.SKRIBL_TUNE) SkriblPostedAudio.ready(postedSong()); }, 600);
},
start: () => {
if (!speedSeg) return null;
const cur = authorSpeed || 'auto';
if (typeof cur === 'number') return window.SkriblReplayLine ? SkriblReplayLine.label(cur) : null;
const b = speedSeg.querySelector('button[data-speed="' + cur + '"]');
return b ? b.textContent.trim() : null;
},
bloob: () => bloob,
plays: { get: () => authorLoop, set: (on) => { authorLoop = !!on; } },
changed: () => { if (typeof scheduleAutosave === 'function') scheduleAutosave(); },
under: () => serializeSkribl(),
rewrapClosed: () => { if (window.SkriblRewrap) SkriblRewrap.back(); },
preview: () => {
const src = buildPreviewDataURL();
return src ? { src, bg: bgColor || '#0d0f14',
ratio: (canvas.width && canvas.height) ? (canvas.width / canvas.height) : 1.6 } : null;
},
wrap: {
kind: () => (wrapLineStarts().length >= 1 ? 'moment' : null),
steps: () => wrapLineStarts().length,
at: () => { const st = wrapLineStarts(), n = wrapPoints(); const k = n ? st.indexOf(n) : -1; return k > 0 ? k : st.length; },
set: (k) => { const st = wrapLineStarts(); wrapAt = k >= st.length ? 0 : st[k]; },
say: (k) => {
const st = wrapLineStarts(), C = window.SkriblReplayLine, t0 = strokes[0].t || 0;
if (k >= st.length) return 'The finished drawing.' + (st.length > 1 ? ' Drag to any moment, or step a line at a time.' : '');
const at = (strokes[st[k] - 1].t || 0) - t0, all = (strokes[strokes.length - 1].t || 0) - t0;
return C ? C.clock(at) + ' of ' + C.clock(all) + '. Play starts it from the first line.' : '';
},
line: (k) => {
const st = wrapLineStarts(), C = window.SkriblReplayLine;
if (k >= st.length) return 'the finished drawing';
return !C ? null : 'the drawing at ' + C.clock((strokes[st[k] - 1].t || 0) - (strokes[0].t || 0));
}
}
});
function wrapLineStarts() {
const out = [];
for (let i = 0; i < strokes.length; i++) if (i === 0 || strokes[i].start) out.push(i);
return out;
}
const speedSeg = document.getElementById('postSpeedSeg');
const speedHint = document.getElementById('postSpeedHint');
const speedPick = document.getElementById('postSpeedPick');
const speedChips = document.getElementById('postSpeedChips');
const SPEED_HINTS = {
auto: 'As drawn if it took under a minute, fit to about 30 seconds if longer.',
drawn: 'In real time, with your pause setting.',
fit: 'The whole drawing in about 30 seconds.',
};
function openChips(on) {
if (!speedChips) return;
speedChips.hidden = !on;
speedPick.setAttribute('aria-expanded', String(on));
}
function renderSpeed() {
if (!speedSeg) return;
const cur = authorSpeed || 'auto';
const rate = typeof cur === 'number' ? cur : null;
if (speedPick) {
speedPick.firstChild.textContent = rate == null ? 'Speed' : SkriblReplayLine.label(rate);
speedPick.setAttribute('aria-label', rate == null ? 'Pick a speed' : 'Speed, ' + SkriblReplayLine.label(rate) + ', pick another');
}
speedSeg.querySelectorAll('button').forEach(b => b.classList.toggle('on',
b === speedPick ? rate != null : b.dataset.speed === String(cur)));
if (speedChips) speedChips.querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', String(+b.dataset.rate === rate)));
const says = cur !== 'auto' && cur !== 'drawn' ? SPEED_HINTS[cur] : padFollowOn() ? 'In time with its music.' : padSongMs() ? 'As you drew it, while the whole song plays.' : SPEED_HINTS[cur];
speedHint.textContent = (says || 'At ' + SkriblReplayLine.label(rate) + '.') + ' Anyone watching can change it.';
}
const glide = (parts, change) => (ui && ui.settle ? ui.settle(parts, change) : change());
if (speedSeg) speedSeg.addEventListener('click', (e) => {
const b = e.target.closest('button');
if (!b || b.hidden) return;
if (b === speedPick) {
glide([speedChips, speedHint], () => {
const open = speedChips.hidden;
openChips(open);
if (!open) { renderSpeed(); return; }
speedSeg.querySelectorAll('button').forEach(x => x.classList.toggle('on', x === speedPick));
speedHint.textContent = 'Pick a speed.';
});
return;
}
glide([speedChips, speedHint], () => {
openChips(false);
authorSpeed = b.dataset.speed;
renderSpeed();
});
if (typeof scheduleAutosave === 'function') scheduleAutosave();
});
if (speedChips) speedChips.addEventListener('click', (e) => {
const b = e.target.closest('button');
if (!b) return;
glide([speedChips, speedHint], () => {
authorSpeed = +b.dataset.rate;
openChips(false);
renderSpeed();
});
if (typeof scheduleAutosave === 'function') scheduleAutosave();
speedPick.focus();
});
async function sendSkribl(payload) {
const apiBase = (typeof window !== 'undefined' && window.SKRIBL_API_BASE) || null;
if (apiBase) {
let body = JSON.stringify(payload);
const work = JSON.stringify(payload, (k, v) =>
(k === 'draftId' || k === 'createdAt' || k === 'updatedAt') ? undefined : v);
if (sendSkribl._idemWork !== work) {
sendSkribl._idemKey = null;
sendSkribl._idemTok = null;
sendSkribl._idemWork = work;
sendSkribl._idemBody = body;
} else {
body = sendSkribl._idemBody;
}
if (!sendSkribl._idemKey) {
sendSkribl._idemKey = (typeof crypto !== 'undefined' && crypto.randomUUID)
? crypto.randomUUID()
: 'k' + Date.now().toString(36) + Math.random().toString(36).slice(2, 12);
}
const baseHeaders = skriblPostHeaders();
baseHeaders['Idempotency-Key'] = sendSkribl._idemKey;
if (window.SkriblPosted) {
const cid = window.SkriblPosted.clientId();
if (cid) baseHeaders['X-Skribl-Client'] = cid;
if (!sendSkribl._idemTok) sendSkribl._idemTok = window.SkriblPosted.mintSecret();
if (sendSkribl._idemTok) baseHeaders['X-Skribl-Delete-Token'] = sendSkribl._idemTok;
}
const MAX_POST_BYTES = 24_000_000;
const bodyBytes = (typeof Blob !== 'undefined') ? new Blob([body]).size : body.length;
if (bodyBytes > MAX_POST_BYTES) {
throw new Error('This ' + ((window.SKRIBL_WORDS || {}).piece || 'Skribl') + ' is too large to post. Try a smaller photo or a shorter audio loop.');
}
let res;
const packed = (typeof skriblPackBody === 'function')
? await skriblPackBody(body, baseHeaders)
: { body: body, headers: baseHeaders };
sendSkribl._abort = (typeof AbortController === 'function') ? new AbortController() : null;
try {
res = await fetch(apiBase, {
method: 'POST',
headers: packed.headers,
body: packed.body,
signal: sendSkribl._abort ? sendSkribl._abort.signal : undefined
});
} catch (netErr) {
if (netErr && netErr.name === 'AbortError') {
throw new Error(SkriblPostSheet.failure('cancelled'));
}
console.warn('sendSkribl: network error, saving locally —', netErr);
return saveLocalFallback(payload, true, 'offline');
}
if (res.ok) {
const data = await res.json().catch(() => null);
if (data && data.id && data.url) {
const tok = data.deleteToken || sendSkribl._idemTok || null;
sendSkribl._idemKey = null;
sendSkribl._idemTok = null;
return { id: data.id, url: data.url, local: false, deleteToken: tok };
}
throw new Error(SkriblPostSheet.failure('odd'));
}
if (res.status >= 500) {
console.warn('sendSkribl: server ' + res.status + ', saving locally');
return saveLocalFallback(payload, true, 'server');
}
let reason = null;
try { const e = await res.json(); if (e && e.error) reason = e.error; } catch (e) {}
throw new Error(SkriblPostSheet.failure('refused', reason));
}
return saveLocalFallback(payload);
}
async function saveLocalFallback(payload, retryable, why) {
await new Promise((resolve) => setTimeout(resolve, 300));
const id = 'local_' + Date.now().toString(36) + Math.random().toString(36).slice(2, 6);
const post = {
id,
createdAt: new Date().toISOString(),
title: payload.title,
caption: payload.caption,
hasAudio: !!((normalizeSkribl(payload).music) || {}).data,
skribl: payload
};
try {
localStorage.setItem('skribl_post_' + id, JSON.stringify(post));
} catch (e) {
throw new Error('Local storage full — could not save Skribl');
}
return { id, url: '#skribl=' + id, local: true, retryable: !!retryable, why: why || null };
}
function photoInto(octx, w, h, share) {
if (!photoBgImg || photoBgImg.style.display === 'none' || !photoBgImg.src) return;
octx.save();
octx.globalAlpha = share * (photoOpacityVal_ != null ? photoOpacityVal_ : 1);
const iw = photoBgImg.naturalWidth || w, ih = photoBgImg.naturalHeight || h;
let r;
if (photoFit === 'stretch') {
r = { x: 0, y: 0, w: w, h: h };
} else {
let scale = photoFit === 'contain' ? Math.min(w/iw, h/ih) : Math.max(w/iw, h/ih);
if (photoFit === 'cover') scale *= photoZoom;
const dw = iw * scale, dh = ih * scale;
const fx = photoFit === 'cover' ? photoOffsetX : 0.5;
const fy = photoFit === 'cover' ? photoOffsetY : 0.5;
r = { x: (w-dw)*fx, y: (h-dh)*fy, w: dw, h: dh };
}
const PB = window.SkriblPhotoBlur;
if (PB) PB.paint(octx, photoBgImg, r, photoBlur_, w / (authoredW || w), w, h);
else octx.drawImage(photoBgImg, r.x, r.y, r.w, r.h);
octx.restore();
}
window.skriblPhotoInto = photoInto;
function buildPreviewCanvas(own, whole) {
if (typeof playing !== 'undefined' && playing && typeof stopPlayback === 'function') stopPlayback();
try {
const moment = !own && !whole && momentPixels();
const src = moment || drawingPixels();
const w = src.width, h = src.height;
const out = document.createElement('canvas');
out.width = w; out.height = h;
const octx = out.getContext('2d');
octx.fillStyle = bgColor || '#0d0f14';
octx.fillRect(0, 0, w, h);
grainInto(octx, 'under', w, h);
if (!window.SKRIBL_FACE) photoInto(octx, w, h, 1);
if (!own && window.SkriblDrawBack && window.SkriblDrawBack.paintUnder) window.SkriblDrawBack.paintUnder(octx, w);
if (typeof padWaterPicture === 'function') padWaterPicture(octx, w, h, moment ? wrapPoints() : 0);
octx.drawImage(src, 0, 0, w, h);
grainInto(octx, 'over', w, h);
if (!own && !whole && window.SkriblWrapPaper) window.SkriblWrapPaper.over(out);
return out;
} catch (e) {
return null;
}
}
function baseDecoded() {
if (baseReadyNow()) return Promise.resolve(false);
const src = preRecordSnapshot, img = new Image();
return new Promise((resolve) => {
img.onload = () => { if (!baseReadyNow()) _baseImgCache = { src, img }; resolve(true); };
img.onerror = () => resolve(false);
img.src = src;
});
}
function momentPixels() {
const n = wrapPoints();
if (!n || !baseReadyNow()) return null;
let laid = false;
clearAndRestore(() => { paintStrokesStatic(strokes.slice(0, n)); laid = true; });
let out = null;
if (laid) {
const px = drawingPixels();
out = document.createElement('canvas');
out.width = px.width; out.height = px.height;
out.getContext('2d').drawImage(px, 0, 0);
}
clearAndRestore(() => paintStrokesStatic(strokes));
return out;
}
function wrapPaperOut() {
const WP = window.SkriblWrapPaper;
if (!WP || !WP.on() || window.SKRIBL_FACE) return null;
const px = drawingPixels(), picture = WP.picture(px.width, px.height);
const t = WP.tune ? WP.tune() : null;
return picture ? { json: WP.json(), picture, drawing: WP.recording ? WP.recording() : null,
tune: t && typeof t.data === 'string' ? t.data : null } : null;
}
window.skriblPreviewCanvas = function () { return buildPreviewCanvas(false, true); };
function buildPreviewDataURL() {
const out = buildPreviewCanvas();
return out ? out.toDataURL('image/png') : null;
}
function buildShareCardPair() {
var PC = window.SkriblPostedCard;
if (!PC || !PC.buildPair) {
var only = buildShareCardDataURL();
return only ? { full: only, small: null } : null;
}
var flat = buildPreviewCanvas(), pair = PC.buildPair(flat);
if (pair && PC.sharp && !window.SKRIBL_FACE) pair.large = PC.sharp(flat);
return pair;
}
function buildShareCardDataURL() {
var PC = window.SkriblPostedCard;
if (!PC || !PC.build) return null;
return PC.build(buildPreviewCanvas());
}
let songTooBig = false;
function postedSong() {
return { currentAudioBuffer, trimStart, trimEnd, loopCrossfadeMs, cut: loopCutOnSilence, file: audioEl && audioEl._draftData };
}
async function buildPostPayload() {
if (mediaBusy > 0) {
showToast('Preparing media — try again in a moment', submitBtn);
return null;
}
if (window._skriblDecodePending) { try { await window._skriblDecodePending; } catch (e) {} }
const payload = serializeSkribl();
if (window.SKRIBL_FACE) {
payload.photo = null;
(payload.frames || []).forEach(function (f) { if (f) f.photo = null; });
}
const gallery = !!(publicInput && publicInput.checked);
payload.title = (titleInput.value || '').trim() || 'Untitled Skribl';
payload.caption = window.SKRIBL_MODE === 'compose' && !gallery ? '' : (captionInput.value || '').trim();
if (gallery) payload.visibility = 'public';
await baseDecoded();
const cards = buildShareCardPair();
if (cards && cards.full) payload.thumbnail = cards.full;
if (cards && cards.full && cards.small) payload.thumbnailSmall = cards.small;
if (cards && cards.full && cards.large) payload.thumbnailLarge = cards.large;
const paper = wrapPaperOut();
if (paper) { payload.wrap = Object.assign({}, payload.wrap || {}, { paper: paper.json }); payload.wrapPaper = paper.picture; }
if (paper && paper.drawing) payload.wrapPaperDrawing = paper.drawing;
if (paper && paper.tune) payload.wrapPaperTune = paper.tune;
if (window.SkriblDrawBack && window.SkriblDrawBack.state && window.SkriblDrawBack.state()) {
const PC = window.SkriblPostedCard;
const ownFlat = PC ? buildPreviewCanvas(true) : null;
const ownCard = PC && PC.build ? PC.build(ownFlat) : null;
if (ownCard) payload.thumbnailOwn = ownCard;
const ownTile = PC && PC.tile && ownFlat ? PC.tile(ownFlat) : null;
if (ownTile) payload.thumbnailTile = ownTile;
}
let media = window.SkriblPayload.currentFrameMedia(payload);
if (media.music && media.music.enabled === false) {
media.setMusic(null);
media = window.SkriblPayload.currentFrameMedia(payload);
}
if (media.music && media.music.data && !currentAudioBuffer) {
console.warn('skribl: music not decoded at post time — posting the full sample');
}
if (media.music && media.music.data && currentAudioBuffer) {
const PA = window.SkriblPostedAudio, song = postedSong();
let cropped = null;
try {
await PA.ready(song);
cropped = PA.posted(song);
} catch (e) {
console.warn('skribl: loop crop failed, posting the full sample', e);
}
if (!cropped && PA.isLong(song) && !PA.small(media.music.data)) { songTooBig = true; return null; }
const music = cropped ? { data: cropped.dataUrl, name: media.music.name, trimStart: 0, trimEnd: cropped.duration, crossfadeMs: 0 }
: Object.assign({}, media.music);
const by = cropped ? trimStart : 0, follow = padFollowPosted(by, cropped ? cropped.duration : audioDuration);
if (follow) music.follow = follow; else delete music.follow;
if (cropped && follow && follow.at && musicTempo) music.tempo = Object.assign({}, musicTempo, { phase: musicTempo.phase - by });
media.setMusic(music);
}
await bloob.ready();
return bloob.into(payload);
}
const TUNE_MAX = 4000000;
async function useTune() {
if (mediaBusy > 0) { showToast('Preparing the song — try again in a moment', postBtn); return; }
if (window._skriblDecodePending) { try { await window._skriblDecodePending; } catch (e) {} }
if (!audioEl || !currentAudioBuffer) { showToast('Add a song first', postBtn); return; }
let clip = null;
try {
clip = window.SkriblPostedAudio.buildPostedLoopWav({ currentAudioBuffer, trimStart, trimEnd,
loopCrossfadeMs: 0, cut: false });
} catch (e) { clip = null; }
if (!clip) { showToast('That song couldn’t be used. Try another.', postBtn); return; }
if ((clip.dataUrl.length - clip.dataUrl.indexOf(',') - 1) * 3 / 4 > TUNE_MAX) {
showToast('That’s too much song for a gift. Try a shorter stretch.', postBtn);
return;
}
window.SkriblCompose.deliver({ tune: {
data: clip.dataUrl, seconds: clip.duration, name: audioEl._fileName || '',
song: audioEl._draftData || null, of: audioDuration, start: trimStart, end: trimEnd,
tempo: musicTempo || null } }, null);
}
async function submit() {
if (window.SKRIBL_TUNE) return useTune();
if (window.SkriblRewrap) return saveRewrap();
const B = window.SkriblPointBudget;
if (B && !B.padFits(strokes.length, strokeGroups.length)) {
if (!ui.isOpen()) ui.open();
ui.offerBackup(SkriblPostSheet.failure('long'));
return;
}
ui.setState('sending');
songTooBig = false;
const payload = await buildPostPayload();
if (!payload) {
ui.setState('idle');
if (songTooBig) { if (!ui.isOpen()) ui.open(); ui.refuse(SkriblPostSheet.failure('song')); }
return;
}
if (window.SkriblReedit) return saveReedit(payload);
if (window.SkriblPostTarget && window.SkriblPostTarget.deliver(payload, buildPreviewDataURL())) return;
if (window.SkriblCompose) {
if (window.SkriblCompose.deliver(payload, buildPreviewDataURL())) return;
ui.setState('idle');
if (ui.isOpen()) ui.close();
return;
}
try {
const res = await sendSkribl(payload);
lastPostUrl = (res && res.url) || null;
lastPostTitle = payload.title || '';
const localOnly = !!(res && res.local);
if (localOnly && res && res.id && window.SkriblPosted) {
window.SkriblPosted.add({
id: res.id, kind: 'pad', pages: 1, local: true,
url: location.pathname + location.search + res.url,
title: (titleInput.value || '').trim(),
caption: (captionInput.value || '').trim()
});
if (window._skriblPostedUI) window._skriblPostedUI.render();
}
if (!localOnly && pendingLocalId && window.SkriblPosted) {
window.SkriblPosted.remove(pendingLocalId);
pendingLocalId = null;
}
if (!localOnly && res && res.id && window.SkriblPosted) {
const kept = window.SkriblPosted.add({
id: res.id, url: res.url, kind: 'pad', pages: 1,
title: (titleInput.value || '').trim(),
caption: (captionInput.value || '').trim(),
visibility: (publicInput && publicInput.checked && window.SKRIBL_MODE !== 'compose') ? 'public' : 'unlisted',
tok: res.deleteToken || null,
has_audio: typeof res.hasAudio === 'boolean' ? res.hasAudio : null
});
if (window._skriblPostedUI) window._skriblPostedUI.render();
if (kept && !kept.durable && kept.key && window.SkriblRecoveryKey) {
window.SkriblRecoveryKey.present({ key: kept.key, url: res.url });
}
}
ui.setState('success');
if (window.SkriblOtherTab) window.SkriblOtherTab.done();
if (typeof clearAutosave === 'function') clearAutosave();
if (localOnly) {
statusLabel.textContent = (res && res.why) ? SkriblPostSheet.failure(res.why, true)
: 'Saved on this device. This page has no server to post to.';
status.classList.add('error');
showToast('Couldn\u2019t post \u2014 your drawing is still here', null);
if (pendingLocalId && res && pendingLocalId !== res.id && window.SkriblPosted) {
window.SkriblPosted.remove(pendingLocalId);
if (window._skriblPostedUI) window._skriblPostedUI.render();
}
pendingLocalId = null;
if (res && res.retryable) {
pendingLocalId = res.id;
submitBtn.hidden = false;
submitBtn.disabled = false;
submitLabel.textContent = 'Try again';
}
}
ui.result(lastPostUrl, lastPostTitle, { localOnly, payload,
key: (!localOnly && res && res.deleteToken) || null });
} catch (e) {
ui.setState('error');
if (e && e.message) statusLabel.textContent = e.message;
}
}
postBtn.addEventListener('click', (window.SKRIBL_PAPER || window.SKRIBL_TUNE) ? () => submit() : ui.press);
async function saveRewrap() {
ui.rewrapSaving(true);
await baseDecoded();
const n = wrapPoints(), paper = wrapPaperOut();
const wrap = Object.assign({}, n ? { at: n } : {}, paper ? { paper: paper.json } : {});
const why = await SkriblRewrap.save(Object.keys(wrap).length ? wrap : null, buildShareCardPair(), paper && paper.picture, paper && paper.drawing,
paper && paper.tune);
if (why) { ui.rewrapSaving(false, why); return; }
ui.rewrapDone();
showToast('Wrapped. That\u2019s what everyone sees now.');
setTimeout(SkriblRewrap.back, 900);
}
async function saveReedit(payload) {
const why = await SkriblReedit.save(payload);
if (why) { ui.setState('error'); ui.refuse(why); return; }
ui.setState('idle');
if (ui.isOpen()) ui.close();
showToast('Saved. Its link is the same, and shows it as it is now.');
setTimeout(SkriblReedit.back, 900);
}
if (window.SkriblReedit) {
SkriblReedit.start({
load: (d) => { loadSkribl(d, 'Your drawing, to change'); if (window.padUndoAfterLoad) window.padUndoAfterLoad(); },
ready: (title, caption) => ui.edit({ title, caption }),
toast: showToast });
}
if (window.SkriblRewrap) {
const opened = (title) => {
if (!baseReadyNow()) { setTimeout(() => opened(title), 50); return; }
clearAndRestore(() => paintStrokesStatic(strokes));
ui.rewrap(title);
};
SkriblRewrap.start({ load: (d) => loadSkribl(d, 'Your post, to wrap again'), open: opened, toast: showToast });
}
})();

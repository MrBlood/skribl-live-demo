
(function initExport() {
const exportItem = document.getElementById('exportItem');
const overlay = document.getElementById('exportOverlay');
const sheet = document.getElementById('exportSheet');
const pngBtn = document.getElementById('exportPng');
const videoBtn = document.getElementById('exportVideo');
const progress = document.getElementById('exportProgress');
const progressFill = document.getElementById('exportProgressFill');
const progressLabel = document.getElementById('exportProgressLabel');
const exportCancel = document.getElementById('exportCancel');
let _exportAbort = false;
if (exportCancel) exportCancel.addEventListener('click', () => {
_exportAbort = true;
if (progressLabel) progressLabel.textContent = 'Cancelling…';
});
const videoDesc = document.getElementById('exportVideoDesc');
const gifBtn = document.getElementById('exportGif');
const gifDesc = document.getElementById('exportGifDesc');
const gifToggle = document.getElementById('exportGifToggle');
let gifBgMode = 'color';
let closeTimer = null;
function openExport() {
if (playing) stopPlayback();
if (window.SkriblName && window.SkriblName.seedExport) window.SkriblName.seedExport();
const videoTitle = videoBtn.querySelector('.export-opt-title');
if (!strokes.length) {
videoDesc.textContent = 'Record a drawing first to export video';
videoBtn.disabled = true;
} else {
videoDesc.textContent = audioEl ? 'Replay of your drawing with music' : 'Replay of your drawing';
videoBtn.title = audioEl ? 'Save it as a video file, with its music' : 'Save it as a video file';
videoBtn.disabled = false;
if (videoTitle) {
expectedVideoFormat().then((fmt) => {
videoTitle.textContent = 'Video (' + fmt + ')';
}).catch(() => { videoTitle.textContent = 'Video'; });
}
}
pngBtn.disabled = !hasContent;
if (gifBtn) {
const gifReady = !!(window.gifenc && window.gifenc.GIFEncoder)
|| !!(window.SKRIBL_VENDOR && window.SKRIBL_VENDOR.gifenc);
if (!strokes.length) {
gifBtn.disabled = true;
if (gifDesc) gifDesc.textContent = 'Record a drawing first to export a GIF';
if (gifToggle) gifToggle.hidden = true;
} else if (!gifReady) {
gifBtn.disabled = true;
if (gifDesc) gifDesc.textContent = 'GIF encoder didn’t load — try reloading';
if (gifToggle) gifToggle.hidden = true;
} else {
gifBtn.disabled = false;
const hasPhoto = photoBgImg && photoBgImg.src && photoBgImg.style.display !== 'none';
if (gifDesc) gifDesc.textContent = hasPhoto
? 'Strokes only · your photo won’t be included (use Video for that)'
: 'Just the strokes — loops, no sound';
if (gifToggle) gifToggle.hidden = false;
}
}
progress.hidden = true;
clearTimeout(closeTimer);
overlay.hidden = false;
requestAnimationFrame(() => {
overlay.classList.add('open');
if (window.SkriblModal) window.SkriblModal.open(sheet);
});
}
function closeExport() {
overlay.classList.remove('open');
if (videoPage && videoPage.isOpen()) setTimeout(() => { if (!overlay.classList.contains('open')) videoPage.close(); }, 350);
if (videoPage) videoPage.hush();
if (window.SkriblSaveFile) window.SkriblSaveFile.reset();
if (window.SkriblModal) window.SkriblModal.close(sheet);
closeTimer = setTimeout(() => { overlay.hidden = true; }, 350);
}
exportItem.addEventListener('click', () => {
closeMenu();
openExport();
});
overlay.addEventListener('click', (e) => {
if (!e.target.closest('.menu-sheet')) closeExport();
});
document.addEventListener('keydown', (e) => {
if (e.key === 'Escape' && !overlay.hidden) closeExport();
});
if (sheet && window.SkriblSheetSwipe) {
window.SkriblSheetSwipe.attach(sheet, { handle: sheet.querySelector('.menu-handle'), close: closeExport });
}
if (gifToggle) {
gifToggle.querySelectorAll('.gif-seg-btn').forEach((btn) => {
btn.addEventListener('click', () => {
gifBgMode = btn.getAttribute('data-gif-bg') || 'color';
gifToggle.querySelectorAll('.gif-seg-btn').forEach((b) => b.classList.toggle('active', b === btn));
});
});
const gifSeg = gifToggle.querySelector('.gif-seg');
if (gifSeg && typeof attachSegSlider === 'function') attachSegSlider(gifSeg);
}
function exportRecolor(timeline, strokeCanvas, sctx, sDot, sLine, drawBase, unit) {
unit = unit || (() => window.devicePixelRatio || 1);
const repaint = (pts, comp) => {
if (comp) comp.finish();
sctx.save(); sctx.setTransform(1, 0, 0, 1, 0, 0);
sctx.clearRect(0, 0, strokeCanvas.width, strokeCanvas.height);
sctx.restore();
drawBase();
const c2 = strokeCompositor(sctx, strokeCanvas, unit());
const dot = c2 ? c2.dotFn : sDot, line = c2 ? c2.lineFn : sLine;
let pen;
for (let k = 0; k < pts.length; k++) {
const p = pts[k];
if (p.start || k === 0) dot(p.x, p.y, p.color, p.size, p.erase, pen = p.pen);
else { const q = pts[k - 1]; line(q.x, q.y, p.x, p.y, p.color, p.size, p.erase, pen); }
}
if (c2) { c2.finish(); c2.present(); }
if (comp) comp.reseed();
};
timeline.wipe = (comp) => repaint([], comp);
if (!timeline.rc || !window.SkriblRecolorPlay) return () => strokeCanvas;
const rc = timeline.rc = SkriblRecolorPlay.player({ canvas: strokeCanvas, overlay: false, unit, repaint });
return (ms) => rc.compose(ms) || strokeCanvas;
}
function layInk(c, timeline, ms, draw) { c.save(); c.globalAlpha = SkriblHold.ink(timeline, ms); draw(); c.restore(); }
function exportNib(ctx, p, sx, sy) {
if (window.SkriblNib) window.SkriblNib.paint(ctx, p, sx, sy);
}
function fileEnds(timeline, hold) {
const n = timeline.length, ends = n ? timeline[n - 1].playT || 0 : 0;
if (!timeline.thru) return [ends, hold];
const drawn = n > 1 && timeline[n - 1].rest ? timeline[n - 2].playT : ends;
return [drawn, Math.max(1, ends - drawn)];
}
function fileWater(timeline, totalMs, holdMs) {
timeline.water = (typeof waterFor === 'function') ? waterFor(strokes) : null;
if (!timeline.water) return null;
const lg = getCanvasLogicalSize(), W = window.SkriblWatercolor;
return {
at: (ti, ms) => {
if (ms <= totalMs) W.follow(timeline, ti, ms, true);
else W.dryOver(timeline, (ms - totalMs) / (holdMs * 2 / 3));
},
lay: (c, w, h) => { const a = w.k ? w : { k: w / lg.width, y: 0, x: 0 }; c.save(); c.setTransform(a.k, 0, 0, w.k || h / lg.height, a.x, a.y); timeline.water.draw(c); c.restore(); }
};
}
async function exportGif() {
try {
await skriblLoadVendor('gifenc');
} catch (e) {
showToast('GIF encoder didn\u2019t load — check your connection', null);
return;
}
const G = window.gifenc;
if (!(G && G.GIFEncoder && G.quantize && G.applyPalette)) {
showToast('GIF export needs gifenc.min.js', null);
return;
}
const timeline = buildPlaybackTimeline(wantsMusic() && SkriblPostedAudio.isLong(_loopNow()));
if (!timeline.length) return;
const transparent = (gifBgMode === 'transparent');
const ending = window.SkriblCredit ? await window.SkriblCredit.ready(window.SkriblCredit.from(document)) : null;
const px = drawingPixelSize(), dpr = px.dpr;
const logicalW = px.w / dpr, logicalH = px.h / dpr;
const MAX_EDGE = 480;
const scale = Math.min(1, MAX_EDGE / Math.max(logicalW, logicalH));
const outW = Math.max(2, Math.round(logicalW * scale));
const outH = Math.max(2, Math.round(logicalH * scale));
_exportAbort = false;
videoBtn.disabled = true; pngBtn.disabled = true; gifBtn.disabled = true;
progress.hidden = false; progressFill.style.width = '0%'; progressLabel.textContent = 'Rendering GIF…';
try {
const strokeCanvas = document.createElement('canvas'); strokeCanvas.width = px.w; strokeCanvas.height = px.h;
const sctx = strokeCanvas.getContext('2d'); sctx.scale(dpr, dpr);
const sDot = (x, y, c, s, er, pen) => { if (!er && penOn(sctx, pen, c, s, x, y)) return; sctx.globalCompositeOperation = er ? 'destination-out' : 'source-over'; sctx.beginPath(); sctx.arc(x, y, s / 2, 0, Math.PI * 2); sctx.fillStyle = er ? 'rgba(0,0,0,1)' : c; sctx.fill(); sctx.globalCompositeOperation = 'source-over'; };
const sLine = (x1, y1, x2, y2, c, s, er, pen) => { if (!er && penOn(sctx, pen, c, s, x1, y1, x2, y2)) return; sctx.globalCompositeOperation = er ? 'destination-out' : 'source-over'; sctx.beginPath(); sctx.moveTo(x1, y1); sctx.lineTo(x2, y2); sctx.strokeStyle = er ? 'rgba(0,0,0,1)' : c; sctx.lineWidth = s; sctx.lineCap = 'round'; sctx.lineJoin = 'round'; sctx.stroke(); sctx.globalCompositeOperation = 'source-over'; };
let baseImg = null;
const drawBase = () => { if (baseImg) { try { sctx.drawImage(baseImg, 0, 0, logicalW, logicalH); } catch (e) {} } };
if (preRecordSnapshot) {
await new Promise((res) => { const im = new Image(); im.onload = () => { baseImg = im; drawBase(); res(); }; im.onerror = () => res(); im.src = preRecordSnapshot; });
}
const comp = strokeCompositor(sctx, strokeCanvas);
const layerAt = exportRecolor(timeline, strokeCanvas, sctx, sDot, sLine, drawBase);
const out = document.createElement('canvas'); out.width = outW; out.height = outH;
const octx = out.getContext('2d');
function frameData(ms, p) {
octx.clearRect(0, 0, outW, outH);
if (!transparent) { octx.fillStyle = bgColor || '#0d0f14'; octx.fillRect(0, 0, outW, outH); grainInto(octx, 'under', outW, outH); }
if (fw) fw.lay(octx, outW, outH);
octx.drawImage(layerAt(ms), 0, 0, outW, outH);
if (!transparent) grainInto(octx, 'over', outW, outH);
exportNib(octx, p, outW / logicalW, outH / logicalH);
return octx.getImageData(0, 0, outW, outH);
}
const enc = G.GIFEncoder();
const fps = 15, delay = Math.round(1000 / fps);
const [totalMs, holdMs] = fileEnds(timeline, 600);
const totalFrames = Math.max(1, Math.ceil(((totalMs + holdMs) / 1000) * fps));
const fw = fileWater(timeline, totalMs, holdMs);
const fmt = transparent ? 'rgba4444' : 'rgb565';
function writeImg(img, ms, first) {
const palette = G.quantize(img.data, 256, { format: fmt, oneBitAlpha: transparent });
const index = G.applyPalette(img.data, palette, fmt);
const opts = { palette, delay: ms };
if (first) opts.repeat = 0;
if (transparent) {
let tIdx = palette.findIndex((c) => c.length > 3 && c[3] === 0);
if (tIdx < 0) tIdx = 0;
opts.transparent = true; opts.transparentIndex = tIdx; opts.dispose = 2;
}
enc.writeFrame(index, outW, outH, opts);
}
const stopped = () => {
if (!_exportAbort) return false;
videoBtn.disabled = false; pngBtn.disabled = false; gifBtn.disabled = false;
progress.hidden = true; showToast('Export cancelled', null);
return true;
};
let ti = 0;
for (let f = 0; f < totalFrames; f++) {
if (stopped()) return;
const elapsed = f * (1000 / fps);
if (comp) { ti = replayTimelineToCanvas(timeline, ti, elapsed, comp.dotFn, comp.lineFn, comp); comp.present(); }
else { ti = replayTimelineToCanvas(timeline, ti, elapsed, sDot, sLine); }
if (f === totalFrames - 1 && comp) { comp.finish(); comp.present(); }
if (fw) fw.at(ti, elapsed);
const img = frameData(elapsed, elapsed < totalMs && ti > 0 ? timeline[ti - 1] : null);
writeImg(img, delay, f === 0);
if ((f & 3) === 0) { progressFill.style.width = Math.min(95, (f / totalFrames) * 95) * (ending ? 0.8 : 1) + '%'; await new Promise((r) => setTimeout(r, 0)); }
}
if (ending) {
const pic = document.createElement('canvas'); pic.width = outW; pic.height = outH;
pic.getContext('2d').drawImage(out, 0, 0);
const paper = bgColor || '#0d0f14', ends = window.SkriblCredit.steps(fps);
for (let e = 0; e < ends.length; e++) {
if (stopped()) return;
window.SkriblCredit.paint(octx, outW, outH, ends[e].t,
{ credit: ending, picture: pic, paper: transparent ? null : paper, chip: paper });
writeImg(octx.getImageData(0, 0, outW, outH), ends[e].ms, false);
progressFill.style.width = (76 + (e / ends.length) * 19) + '%';
if ((e & 3) === 0) await new Promise((r) => setTimeout(r, 0));
}
}
enc.finish();
const bytes = enc.bytes();
const waits = handOver(new Blob([bytes], { type: 'image/gif' }), (window.SkriblName ? window.SkriblName.exportName('gif') : 'skribl.gif'), [outW, outH]);
progressFill.style.width = '100%'; progressLabel.textContent = 'Done!';
videoBtn.disabled = false; pngBtn.disabled = false; gifBtn.disabled = false;
if (!waits) { showToast('GIF exported', null); setTimeout(closeExport, 800); }
} catch (err) {
console.error('GIF export failed:', err);
showToast('GIF export failed', null);
progress.hidden = true;
videoBtn.disabled = false; pngBtn.disabled = false; gifBtn.disabled = false;
}
}
if (gifBtn) gifBtn.addEventListener('click', () => { exportGif(); });
function drawComposite(targetCtx, w, h) {
targetCtx.fillStyle = bgColor || '#0d0f14';
targetCtx.fillRect(0, 0, w, h);
grainInto(targetCtx, 'under', w, h);
if (photoBgImg && photoBgImg.style.display !== 'none' && photoBgImg.src) {
targetCtx.save();
targetCtx.globalAlpha = photoOpacityVal_ != null ? photoOpacityVal_ : 1;
drawPhotoFitted(targetCtx, photoBgImg, w, h, photoFit, photoOffsetX, photoOffsetY, photoZoom);
targetCtx.restore();
}
if (typeof padWaterPicture === 'function') padWaterPicture(targetCtx, w, h, 0);
targetCtx.drawImage(canvas, 0, 0, w, h);
grainInto(targetCtx, 'over', w, h);
}
function drawPhotoFitted(c, img, w, h, fit, ox, oy, zoom) {
const iw = img.naturalWidth || w, ih = img.naturalHeight || h;
const r = window.SkriblPhotoFit.rect(iw, ih, w, h,
{ fit: fit, offX: ox, offY: oy, zoom: zoom });
const PB = window.SkriblPhotoBlur;
if (PB) PB.paint(c, img, r, photoBlur_, w / (authoredW || w), w, h); else c.drawImage(img, r.x, r.y, r.w, r.h);
}
pngBtn.addEventListener('click', () => {
const { w, h } = drawingPixelSize();
const out = document.createElement('canvas');
out.width = w; out.height = h;
const octx = out.getContext('2d');
drawComposite(octx, w, h);
out.toBlob((blob) => {
if (!blob) { showToast('Export failed', null); return; }
if (handOver(blob, (window.SkriblName ? window.SkriblName.exportName('png') : 'skribl.png'), [w, h])) return;
showToast('Image exported', null);
closeExport();
}, 'image/png');
});
function pickAvcCodec(w, h) { return window.SkriblMp4.pickAvcCodec(w, h); }
function aacSupported(sr, ch) { return window.SkriblMp4.aacSupported(sr, ch); }
function mediaRecorderFormat() {
if (typeof MediaRecorder === 'undefined' || !MediaRecorder.isTypeSupported) return null;
const types = ['video/webm;codecs=vp9,opus', 'video/webm;codecs=vp8,opus', 'video/webm;codecs=vp9', 'video/webm;codecs=vp8', 'video/webm', 'video/mp4'];
for (const t of types) { if (MediaRecorder.isTypeSupported(t)) return t.indexOf('mp4') >= 0 ? 'mp4' : 'webm'; }
return null;
}
async function webcodecsMp4Ready() {
if (!(window.Mp4Muxer || (window.SKRIBL_VENDOR && window.SKRIBL_VENDOR.mp4muxer))) return false;
if (typeof VideoEncoder === 'undefined' || typeof VideoFrame === 'undefined') return false;
const k = Math.min(1080 / Math.min(authoredW, authoredH), 1920 / Math.max(authoredW, authoredH));
if (!(await pickAvcCodec(Math.round(authoredW * k / 2) * 2, Math.round(authoredH * k / 2) * 2))) return false;
const hasAudio = !!(audioEl && (audioEl._objectUrl || audioEl.src)) && (typeof musicEnabled === 'undefined' ? true : musicEnabled);
if (hasAudio && !(await aacSupported(44100, 2))) return false;
return true;
}
async function expectedVideoFormat() {
if (await webcodecsMp4Ready()) return 'MP4';
return mediaRecorderFormat() === 'mp4' ? 'MP4' : 'WebM';
}
function wantsMusic() {
return !!(audioEl && (audioEl._objectUrl || audioEl.src)) &&
(typeof musicEnabled === 'undefined' ? true : musicEnabled);
}
async function exportLoop(song) {
if (SkriblPostedAudio.isLong(_loopNow())) return song ? song(_loopNow()) : buildLoopAudioBuffer();
try {
const built = (typeof buildTrimmedLoopWav === 'function') ? buildTrimmedLoopWav() : null;
if (!built || !built.dataUrl) return null;
const tmpCtx = new (window.AudioContext || window.webkitAudioContext)();
const ab = await fetch(built.dataUrl).then(r => r.arrayBuffer());
const buf = await tmpCtx.decodeAudioData(ab);
try { tmpCtx.close(); } catch (e) {}
return buf;
} catch (e) { return null; }
}
let videoPage = null;
const forVideo = {
sheet: sheet, recolor: exportRecolor, layInk: layInk, nib: exportNib, fileEnds: fileEnds, fileWater: fileWater, photo: drawPhotoFitted,
wantsMusic: wantsMusic, loop: exportLoop, loopNow: _loopNow, ctx: () => audioCtx, unlock: unlockWebAudio, handOver: handOver, close: closeExport,
say: (what) => showToast(what, null),
bar: () => (wantsMusic() && musicTempo && musicTempo.bpm > 0 ? 60 / musicTempo.bpm * (musicTempo.bar || 4) : 0)
};
videoBtn.addEventListener('click', async () => {
if (!strokes.length) return;
stopPlayback();
stopLoopPreview();
videoBtn.setAttribute('aria-busy', 'true');
try {
await Promise.all(['videopage', 'video', 'videorecord'].map((n) => skriblLoadVendor(n)));
if (!videoPage) videoPage = window.SkriblPadVideo(forVideo);
} catch (e) {
showToast('That didn\u2019t load. Check your connection and try again.', null);
return;
} finally { videoBtn.removeAttribute('aria-busy'); }
if (!overlay.classList.contains('open')) return;
await videoPage.open();
});
function downloadBlob(blob, filename) {
const url = URL.createObjectURL(blob);
const a = document.createElement('a');
a.href = url; a.download = filename;
document.body.appendChild(a); a.click(); document.body.removeChild(a);
setTimeout(() => URL.revokeObjectURL(url), 2000);
}
function handOver(blob, filename, dims) {
const S = window.SkriblSaveFile;
if (!S) { downloadBlob(blob, filename); return false; }
const waits = S.deliver(blob, filename, {
dims: dims, open: openExport, done: closeExport,
still: () => { try { return canvas.toDataURL('image/jpeg', 0.8); } catch (e) { return null; } },
}) === 'ready';
if (waits) progress.hidden = true;
return waits;
}
})();

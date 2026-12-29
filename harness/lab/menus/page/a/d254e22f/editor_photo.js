
canvasWrap.addEventListener('pointermove', (e) => {
if (e.pointerType === 'touch') return;
if (tool === 'shape' && typeof shapeCursor !== 'undefined') {
if (finishedRecording && !recording) { shapeCursor.style.display = 'none'; return; }
const r = canvas.getBoundingClientRect();
updateShapeCursor(e.clientX - r.left, e.clientY - r.top);
shapeCursor.style.display = 'block';
return;
}
if (tool !== 'eraser') return;
if (finishedRecording && !recording) { eraserCursor.style.display = 'none'; return; }
const rect = canvas.getBoundingClientRect();
updateEraserCursor(e.clientX - rect.left, e.clientY - rect.top);
eraserCursor.style.display = 'block';
});
canvasWrap.addEventListener('mouseleave', () => {
eraserCursor.style.display = 'none';
if (typeof shapeCursor !== 'undefined') shapeCursor.style.display = 'none';
});
canvasWrap.addEventListener('touchmove', (e) => {
if (tool === 'shape' && typeof shapeCursor !== 'undefined') {
if (finishedRecording && !recording) { shapeCursor.style.display = 'none'; return; }
const r = canvas.getBoundingClientRect();
const t0 = SkriblEventPoint.at(e);
updateShapeCursor(t0.clientX - r.left, t0.clientY - r.top);
shapeCursor.style.display = 'block';
return;
}
if (tool !== 'eraser') return;
if (finishedRecording && !recording) { eraserCursor.style.display = 'none'; return; }
const rect = canvas.getBoundingClientRect();
const touch = SkriblEventPoint.at(e);
updateEraserCursor(touch.clientX - rect.left, touch.clientY - rect.top);
eraserCursor.style.display = 'block';
}, { passive: true });
function hideEraserCursor() {
eraserCursor.style.display = 'none';
if (typeof shapeCursor !== 'undefined') shapeCursor.style.display = 'none';
}
canvasWrap.addEventListener('touchend', hideEraserCursor);
canvasWrap.addEventListener('touchcancel', hideEraserCursor);
function padPhotoRow() {
if (!window.SkriblPendingCards || !window.SkriblPendingCards.renderRow) return;
window.SkriblPendingCards.renderRow('photo', {
name: photoBgImg._fileName, src: photoBgImg.getAttribute('src'), fit: photoFit, on: photoEnabled
});
}
photoUploadBtn.addEventListener('click', (e) => {
if (e.target.closest('.dropzone-remove')) return;
if (!photoUploadBtn.classList.contains('loaded')) photoInput.click();
});
bindEl('photoToggle', 'click', () => { padPhotoRow(); if (typeof scheduleAutosave === 'function') scheduleAutosave(); });
photoInput.addEventListener('change', async (e) => {
const file = e.target.files[0];
const seq = ++photoSelectionSeq;
if (!file) return;
const refused = () => { if (typeof padPickRefused === 'function') padPickRefused('photo', file); };
if (!isImageFile(file)) {
if (seq === photoSelectionSeq) showToast('Please choose an image file — jpg, png, gif, or webp', photoUploadBtn);
photoInput.value = '';
refused();
return;
}
const decodeErr = await skriblDecodeCheckImage(file);
if (seq !== photoSelectionSeq) return;
if (decodeErr) { showToast(decodeErr, photoUploadBtn); photoInput.value = ''; refused(); return; }
if (typeof padPickTaken === 'function') padPickTaken('photo', file);
resetPhotoAdjustments();
if (photoBgImg._objectUrl) URL.revokeObjectURL(photoBgImg._objectUrl);
const url = URL.createObjectURL(file);
photoBgImg._objectUrl = url;
photoBgImg.src = url;
const readToken = Symbol('photoRead');
photoBgImg._readToken = readToken;
const photoDraftReader = new FileReader();
beginMediaRead();
photoDraftReader.onload = () => {
const original = photoDraftReader.result;
const attach = (data) => {
if (photoBgImg._readToken === readToken && photoBgImg.getAttribute('src')) {
photoBgImg._draftData = data;
}
};
Promise.resolve(normalizePhotoDataURL(file, original))
.then((finalData) => { attach(finalData); })
.catch(() => { attach(original); })
.finally(() => { endMediaRead(); });
};
photoDraftReader.onerror = () => { endMediaRead(); };
photoDraftReader.onabort = () => { endMediaRead(); };
photoDraftReader.readAsDataURL(file);
photoBgImg.style.display = 'block';
photoBgImg.style.objectFit = 'cover';
photoBgImg.style.opacity = 1;
photoOffsetX = 0.5; photoOffsetY = 0.5;
photoZoom = 1; setZoomSliderUI();
applyPhotoPosition();
photoBg = photoBgImg;
canvasWrap.style.backgroundColor = bgColor;
photoBgImg._fileName = file.name;
document.getElementById('photoDetail').hidden = false;
photoUploadBtn.classList.add('loaded');
resetPhotoToggle();
document.getElementById('photoTabDot').hidden = false;
document.getElementById('photoRemove').hidden = false;
updateRepositionUI();
padPhotoRow();
});
bindEl('photoRemove', 'click', (e) => {
photoSelectionSeq++;
e.stopPropagation();
if (typeof pendingPhotoMeta !== 'undefined') pendingPhotoMeta = null;
{ const c = document.getElementById('photoPending'); if (c) c.hidden = true; }
photoBg = null;
if (photoBgImg._objectUrl) { URL.revokeObjectURL(photoBgImg._objectUrl); photoBgImg._objectUrl = null; }
photoBgImg.src = '';
photoBgImg.style.display = 'none';
canvasWrap.style.backgroundColor = bgColor;
document.getElementById('photoDetail').hidden = true;
photoInput.value = '';
photoUploadBtn.classList.remove('loaded');
document.getElementById('photoTabDot').hidden = true;
document.getElementById('photoRemove').hidden = true;
document.getElementById('photoOpacity').value = 100;
document.getElementById('photoOpacityVal').textContent = '100%';
photoOpacityVal_ = 1;
photoBlur_ = 0;
photoBgImg.style.filter = '';
const blEl = document.getElementById('photoBlur');
if (blEl) { blEl.value = 0; document.getElementById('photoBlurVal').textContent = '0px'; updateSliderFill(blEl); }
updateSliderFill(document.getElementById('photoOpacity'));
document.querySelectorAll('.photo-fit-btn').forEach(b => {
const sel = b.dataset.fit === 'cover';
b.classList.toggle('active', sel);
b.setAttribute('aria-pressed', String(sel));
});
photoOffsetX = 0.5; photoOffsetY = 0.5;
photoZoom = 1; setZoomSliderUI();
exitReposition();
updateRepositionUI();
padPhotoRow();
});
function markPhotoFit(fit) {
const want = normalPhotoFit(fit);
document.querySelectorAll('.photo-fit-btn').forEach(b => {
b.classList.toggle('active', normalPhotoFit(b.dataset.fit) === want);
});
}
document.querySelectorAll('.photo-fit-btn').forEach((btn) => {
btn.addEventListener('click', () => {
photoFit = btn.dataset.fit;
document.querySelectorAll('.photo-fit-btn').forEach(b => {
const sel = b === btn;
b.classList.toggle('active', sel);
b.setAttribute('aria-pressed', String(sel));
});
const fitMap = { cover: 'cover', contain: 'contain', stretch: 'fill' };
photoBgImg.style.objectFit = fitMap[photoFit];
applyPhotoPosition();
updateRepositionUI();
padPhotoRow();
});
});
(function initReposition() {
const btn = document.getElementById('repositionBtn');
if (btn) btn.addEventListener('click', () => {
if (repositioning) exitReposition(); else enterReposition();
});
const zoom = document.getElementById('photoZoom');
if (zoom) zoom.addEventListener('input', () => {
photoZoom = Math.max(1, Math.min(3, (parseInt(zoom.value, 10) || 100) / 100));
const v = document.getElementById('photoZoomVal');
if (v) v.textContent = Math.round(photoZoom * 100) + '%';
if (typeof updateSliderFill === 'function') updateSliderFill(zoom);
applyPhotoPosition();
if (typeof scheduleAutosave === 'function') scheduleAutosave();
});
updateRepositionUI();
})();
photoOpacityEl.addEventListener('input', (e) => {
photoOpacityVal_ = parseInt(e.target.value) / 100;
document.getElementById('photoOpacityVal').textContent = e.target.value + '%';
photoBgImg.style.opacity = photoOpacityVal_;
updateSliderFill(e.target);
});
photoBlurEl.addEventListener('input', (e) => {
photoBlur_ = parseInt(e.target.value, 10);
photoBlurValEl.textContent = photoBlur_ + 'px';
applyPhotoFilter();
updateSliderFill(e.target);
});
updateSliderFill(photoOpacityEl);
updateSliderFill(photoBlurEl);
(function initSliderExtras() {
['photoOpacity', 'photoBlur', 'photoZoom', 'opacitySlider'].forEach(id => {
const el = document.getElementById(id);
if (el) addSliderNudgers(el, { step: parseFloat(el.step) || 1 });
});
})();
async function normalizePhotoDataURL(file, originalDataUrl) {
try {
if (typeof createImageBitmap !== 'function' ||
typeof document === 'undefined' || !document.createElement) {
return originalDataUrl;
}
let bmp;
try {
bmp = await createImageBitmap(file, { imageOrientation: 'from-image' });
} catch (optErr) {
bmp = await createImageBitmap(file);
}
const srcW = bmp.width, srcH = bmp.height;
const t = photoTargetDims(srcW, srcH, PHOTO_MAX_EDGE);
const cv = document.createElement('canvas');
cv.width = t.w; cv.height = t.h;
const c = cv.getContext('2d');
if ('imageSmoothingQuality' in c) c.imageSmoothingQuality = 'high';
c.drawImage(bmp, 0, 0, t.w, t.h);
if (bmp.close) bmp.close();
let hasAlpha = false;
if (file.type !== 'image/jpeg' && file.type !== 'image/jpg') {
try {
const px = c.getImageData(0, 0, t.w, t.h).data;
for (let i = 3; i < px.length; i += 4) {
if (px[i] !== 255) { hasAlpha = true; break; }
}
} catch (readErr) {
hasAlpha = true;
}
}
const webpOK = canEncodeWebP();
let out, outFormat;
if (hasAlpha) {
if (webpOK) { out = cv.toDataURL('image/webp', PHOTO_WEBP_ALPHA_QUALITY); outFormat = 'webp-alpha'; }
else        { out = cv.toDataURL('image/png');                            outFormat = 'png'; }
} else {
if (webpOK) { out = cv.toDataURL('image/webp', PHOTO_WEBP_QUALITY);       outFormat = 'webp'; }
else        { out = cv.toDataURL('image/jpeg', PHOTO_JPEG_QUALITY);       outFormat = 'jpeg'; }
}
const smaller = !!(out && originalDataUrl && out.length < originalDataUrl.length);
if (typeof window !== 'undefined' && window.__SKRIBL_PHOTO_DEBUG) {
try {
console.log('[photo] normalize', {
srcW: srcW, srcH: srcH, outW: t.w, outH: t.h,
format: outFormat,
origBytes: originalDataUrl ? originalDataUrl.length : null,
outBytes: out ? out.length : null,
kept: smaller ? 'downscaled' : 'original'
});
} catch (logErr) {   }
}
return smaller ? out : originalDataUrl;
} catch (e) {
return originalDataUrl;
}
}
function resetPhotoAdjustments() {
photoFit = 'cover';
photoOpacityVal_ = 1;
photoBlur_ = 0;
photoOffsetX = 0.5; photoOffsetY = 0.5;
photoZoom = 1; setZoomSliderUI();
photoBgImg.style.objectFit = 'cover';
photoBgImg.style.opacity = 1;
photoBgImg.style.filter = '';
applyPhotoPosition();
const opEl = document.getElementById('photoOpacity');
opEl.value = 100;
_authoringCtl('photoOpacityVal').textContent = '100%';
updateSliderFill(opEl);
const blEl = document.getElementById('photoBlur');
if (blEl) {
blEl.value = 0;
_authoringCtl('photoBlurVal').textContent = '0px';
updateSliderFill(blEl);
}
document.querySelectorAll('.photo-fit-btn').forEach(btn => {
btn.classList.toggle('active', btn.dataset.fit === 'cover');
});
updateRepositionUI();
padPhotoRow();
}
function beginPhotoDrag(e) {
const start = getPos(e);
const startOX = photoOffsetX, startOY = photoOffsetY;
const { width: w, height: h } = getCanvasLogicalSize();
const iw = photoBgImg.naturalWidth || w, ih = photoBgImg.naturalHeight || h;
const scale = Math.max(w / iw, h / ih) * photoZoom;
const overflowX = iw * scale - w;
const overflowY = ih * scale - h;
const move = (ev) => {
ev.preventDefault();
const p = getPos(ev);
const dx = p.x - start.x, dy = p.y - start.y;
if (overflowX > 0) photoOffsetX = Math.max(0, Math.min(1, startOX - dx / overflowX));
if (overflowY > 0) photoOffsetY = Math.max(0, Math.min(1, startOY - dy / overflowY));
applyPhotoPosition();
};
const up = () => {
window.removeEventListener('pointermove', move);
window.removeEventListener('pointerup', up);
window.removeEventListener('pointercancel', up);
if (typeof scheduleAutosave === 'function') scheduleAutosave();
};
window.addEventListener('pointermove', move, { passive: false });
window.addEventListener('pointerup', up);
window.addEventListener('pointercancel', up);
}
bindEl('resetPhotoBtn', 'click', resetPhotoAdjustments);

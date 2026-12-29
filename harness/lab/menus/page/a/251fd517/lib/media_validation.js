
(function (global) {
'use strict';
var AUDIO_MIMES = new Set([
'audio/wav', 'audio/x-wav', 'audio/wave', 'audio/vnd.wave', 'audio/mpeg',
'audio/mp3', 'audio/mp4', 'audio/x-m4a', 'audio/m4a', 'audio/aac', 'audio/ogg',
'audio/opus', 'audio/webm', 'audio/flac', 'audio/x-flac'
]);
var IMAGE_MIMES = new Set([
'image/png', 'image/jpeg', 'image/jpg', 'image/gif', 'image/webp'
]);
var AUDIO_EXTENSIONS = /\.(mp3|m4a|mp4|wav|ogg|opus|aac|flac|webm)$/i;
var IMAGE_EXTENSIONS = /\.(jpe?g|png|gif|webp)$/i;
var DECODE_TIMEOUT_MS = 10000;
var MSG = {
image: 'That image could not be opened — it may be damaged, or a format this browser cannot read.',
audio: 'That audio could not be played — it may be damaged, or a format this browser cannot read.',
imageSlow: 'That image took too long to check. Please try another file.',
audioSlow: 'That audio took too long to check. Please try another file.',
notAudio: 'That file type is not supported for audio.',
pickAudio: 'Please choose an audio file (mp3, m4a, wav, flac, ogg, webm).'
};
function hasUsableMime(file) {
return !!file.type && file.type.toLowerCase() !== 'application/octet-stream';
}
function validateAudioFile(file) {
if (!file) return 'No file selected.';
if (hasUsableMime(file)) {
return AUDIO_MIMES.has(file.type.toLowerCase()) ? null : MSG.notAudio;
}
return AUDIO_EXTENSIONS.test(file.name || '') ? null : MSG.pickAudio;
}
function isImageFile(file) {
if (!file) return false;
if (hasUsableMime(file)) return IMAGE_MIMES.has(file.type.toLowerCase());
return IMAGE_EXTENSIONS.test(file.name || '');
}
function decodeCheckImage(file) {
return new Promise(function (resolve) {
var done = false;
var timer = null;
var cleanup = null;
function finish(msg) {
if (done) return;
done = true;
if (timer) clearTimeout(timer);
if (cleanup) { try { cleanup(); } catch (_) {} cleanup = null; }
resolve(msg);
}
timer = setTimeout(function () { finish(MSG.imageSlow); }, DECODE_TIMEOUT_MS);
if (typeof createImageBitmap === 'function') {
createImageBitmap(file).then(function (bm) {
if (done) { if (bm && bm.close) bm.close(); return; }
if (bm && bm.close) bm.close();
finish(null);
}).catch(function () { finish(MSG.image); });
return;
}
var url = URL.createObjectURL(file);
var img = new Image();
var revoked = false;
cleanup = function () {
img.onload = null;
img.onerror = null;
try { img.removeAttribute('src'); } catch (_) {}
if (!revoked) { revoked = true; URL.revokeObjectURL(url); }
};
img.onload = function () { finish(img.naturalWidth > 0 ? null : MSG.image); };
img.onerror = function () { finish(MSG.image); };
img.src = url;
});
}
function decodeCheckAudio(file) {
return new Promise(function (resolve) {
var url = URL.createObjectURL(file);
var a = document.createElement('audio');
a.preload = 'metadata';
var done = false;
var timer = null;
function finish(msg) {
if (done) return;
done = true;
if (timer) clearTimeout(timer);
a.onloadedmetadata = null;
a.onerror = null;
try { a.removeAttribute('src'); a.load(); } catch (_) {}
URL.revokeObjectURL(url);
resolve(msg);
}
a.onloadedmetadata = function () { finish(null); };
a.onerror = function () { finish(MSG.audio); };
timer = setTimeout(function () { finish(MSG.audioSlow); }, DECODE_TIMEOUT_MS);
a.src = url;
});
}
global.SkriblMedia = {
AUDIO_MIMES: AUDIO_MIMES,
IMAGE_MIMES: IMAGE_MIMES,
AUDIO_EXTENSIONS: AUDIO_EXTENSIONS,
IMAGE_EXTENSIONS: IMAGE_EXTENSIONS,
DECODE_TIMEOUT_MS: DECODE_TIMEOUT_MS,
MSG: MSG,
hasUsableMime: hasUsableMime,
validateAudioFile: validateAudioFile,
isImageFile: isImageFile,
decodeCheckImage: decodeCheckImage,
decodeCheckAudio: decodeCheckAudio
};
global.SKRIBL_AUDIO_MIMES = AUDIO_MIMES;
global.SKRIBL_IMAGE_MIMES = IMAGE_MIMES;
global.SKRIBL_AUDIO_EXTENSIONS = AUDIO_EXTENSIONS;
global.SKRIBL_IMAGE_EXTENSIONS = IMAGE_EXTENSIONS;
global.skriblHasUsableMime = hasUsableMime;
global.skriblDecodeCheckImage = decodeCheckImage;
global.skriblDecodeCheckAudio = decodeCheckAudio;
})(window);

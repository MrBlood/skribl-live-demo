
(function (global) {
'use strict';
var doc = global.document;
var state = null;
function el(id) { return doc.getElementById(id); }
function touchFirst() {
try { return global.matchMedia('(pointer: coarse)').matches; } catch (e) { return false; }
}
function canHand(file) {
var n = global.navigator;
if (!n || typeof n.share !== 'function' || typeof n.canShare !== 'function') return false;
try { return !!n.canShare({ files: [file] }); } catch (e) { return false; }
}
function download(blob, name) {
var a = doc.createElement('a');
a.href = URL.createObjectURL(blob);
a.download = name;
doc.body.appendChild(a);
a.click();
a.remove();
setTimeout(function () { URL.revokeObjectURL(a.href); }, 4000);
}
function kindOf(type) {
if (type === 'image/gif') return 'gif';
return /^image\//.test(type || '') ? 'picture' : 'video';
}
function show(on) {
var sheet = el('exportSheet'), ready = el('exportReady'), sub = el('exportSub');
if (!sheet || !ready) return;
if (sub && !sub.hasAttribute('data-was')) sub.setAttribute('data-was', sub.textContent);
sheet.classList.toggle('is-ready', on);
ready.hidden = !on;
if (!on && sub) sub.textContent = sub.getAttribute('data-was');
}
function reset() {
if (state && state.pic) { try { URL.revokeObjectURL(state.pic); } catch (e) {   } }
state = null;
show(false);
var pic = el('exportReadyPic');
if (pic) pic.removeAttribute('src');
}
function deliver(blob, name, opts) {
opts = opts || {};
var type = blob && blob.type || '';
var file = null;
try { file = new global.File([blob], name, { type: type }); } catch (e) { file = null; }
if (!file || !touchFirst() || !canHand(file)) {
download(blob, name);
return 'download';
}
var ready = el('exportReady');
if (!ready) { download(blob, name); return 'download'; }
reset();
var kind = kindOf(type);
var words = ready.dataset;
state = { blob: blob, file: file, name: name, opts: opts,
pic: kind === 'video' ? null : URL.createObjectURL(blob) };
var overlay = el('exportOverlay');
if (overlay && !overlay.classList.contains('open') && typeof opts.open === 'function') opts.open();
var sub = el('exportSub');
show(true);
if (sub) sub.textContent = words['ready' + (kind === 'gif' ? 'Gif' : kind === 'video' ? 'Video' : 'Picture')];
var picEl = el('exportReadyPic');
if (picEl) {
var still = state.pic || (typeof opts.still === 'function' ? opts.still() : null);
if (still) picEl.src = still; else picEl.removeAttribute('src');
}
el('exportReadyName').textContent = name;
var label = words['kind' + (kind === 'gif' ? 'Gif' : kind === 'video' ? 'Video' : 'Picture')];
el('exportReadySize').textContent = opts.dims ? label + ' \u00b7 ' + opts.dims[0] + ' \u00d7 ' + opts.dims[1] : label;
el('exportReadyVerb').textContent = kind === 'video' ? words.verbVideo : words.verbImage;
var save = el('exportReadySave');
if (save) {
save.disabled = false;
global.requestAnimationFrame(function () {
setTimeout(function () { try { save.focus({ preventScroll: true }); } catch (e) {   } }, 60);
});
}
return 'ready';
}
function hand() {
if (!state) return;
var was = state, save = el('exportReadySave');
if (save) save.disabled = true;
var done = function () {
if (save) save.disabled = false;
reset();
if (typeof was.opts.done === 'function') was.opts.done();
};
var p;
try { p = global.navigator.share({ files: [was.file] }); } catch (e) { p = Promise.reject(e); }
Promise.resolve(p).then(done, function (err) {
if (save) save.disabled = false;
if (err && err.name === 'AbortError') return;
download(was.blob, was.name);
done();
});
}
function wire() {
var save = el('exportReadySave'), other = el('exportReadyOther');
if (save && !save.__wired) { save.__wired = true; save.addEventListener('click', hand); }
if (other && !other.__wired) {
other.__wired = true;
other.addEventListener('click', function () {
reset();
var first = doc.querySelector('#exportSheet .export-list .export-opt:not([disabled])');
if (first) { try { first.focus({ preventScroll: true }); } catch (e) {   } }
});
}
}
if (doc.readyState === 'loading') doc.addEventListener('DOMContentLoaded', wire); else wire();
global.SkriblSaveFile = { deliver: deliver, reset: reset, download: download };
})(window);

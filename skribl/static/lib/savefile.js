/* SAVE TO PHOTOS: on a phone or a tablet an exported picture, GIF or video
 * waits in the Export sheet for the phone's own share sheet; elsewhere it
 * downloads, as before.
 *
 * The owner, Dec 20: "Where is it exporting the .png to?", then "yes, put
 * save to photos on the list. Mock that", then "All yes" to its mock's two
 * answers (the ready step for every format; phones and tablets only). One
 * for both editors, as the Export sheet is (_skribl_export.html): the Pad's
 * editor_export.js and Flip's download() hand every file they make here.
 *
 *     SkriblSaveFile.deliver(blob, name, { dims, open, done }) -> 'ready' | 'download'
 *     SkriblSaveFile.reset()      the formats again (the sheet closing, or
 *                                 Choose another format)
 *
 * ON A PHONE OR A TABLET (a finger first, and a share sheet that takes the
 * file): the Export sheet says it is ready ("Your picture is ready", its
 * picture, its name and its size) with Save to Photos, which opens the
 * phone's own sheet, where Save Image or Save Video puts it in Photos (and
 * AirDrop, Messages and Save to Files sit beside it). A tap of the person's
 * own, because the phone opens its sheet only for one, and a video or a GIF
 * takes seconds to make. The line under the button says what to tap next.
 * Their sheet closed without choosing (AbortError), it waits again; any
 * other refusal saves it as a download, as before, so nothing is lost.
 *
 * ELSEWHERE (a desk, or a browser whose sheet takes no files): a download,
 * as it always was, to the Downloads folder.
 */
(function (global) {
  'use strict';
  var doc = global.document;
  var state = null;    // { blob, file, name, opts } while one waits

  function el(id) { return doc.getElementById(id); }

  /* A finger first, and a share sheet that can be handed a file. */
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

  /* What it is, in the sheet's words: a picture, a GIF or a video. */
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
    if (state && state.pic) { try { URL.revokeObjectURL(state.pic); } catch (e) { /* none */ } }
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
    /* The sheet went down as the export began (Flip's does at once, the
       Pad's once a video is made): up again, its closing called off. */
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
      /* After the sheet's own focus lands (it takes its first control a frame on). */
      global.requestAnimationFrame(function () {
        setTimeout(function () { try { save.focus({ preventScroll: true }); } catch (e) { /* none */ } }, 60);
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
      /* Their own sheet closed without a choice: it waits here again. */
      if (err && err.name === 'AbortError') return;
      /* Anything else: a download, as before, so nothing is lost. */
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
        if (first) { try { first.focus({ preventScroll: true }); } catch (e) { /* none */ } }
      });
    }
  }
  if (doc.readyState === 'loading') doc.addEventListener('DOMContentLoaded', wire); else wire();

  global.SkriblSaveFile = { deliver: deliver, reset: reset, download: download };
})(window);

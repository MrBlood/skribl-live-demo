// Editor-only: export (PNG, GIF, WebM/MP4 encoders, share card)
//
// Lifted VERBATIM out of app.js, which served the editor AND the public player:
// every visitor opening a shared link downloaded this code to run none of it.
// The code is unchanged — only its file moved — so the editor keeps one
// implementation and there is no second copy to drift.
//
// LOAD ORDER MATTERS. This is a classic script, not a module, and it reads
// globals that app.js declares (strokes, canvas, showToast, renderStrokes...). It must stay
// AFTER app.js in the template, and it is deliberately absent from
// skribl_player.html.
// ==================== EXPORT ====================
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
  let gifBgMode = 'color';   // 'color' | 'transparent'
  let closeTimer = null;

  function openExport() {
    // A REPLAY ENDS FIRST (after v326, the Pad review): the image is the live
    // canvas, and with a replay running or paused part-way that is the replay
    // so far, under an option called "The final drawing as a still image".
    // Post and Video end it the same way.
    if (playing) stopPlayback();
    // Seed the file-name field from the title, unless the author has
    // already typed one for this export (lib/nametab.js keeps that flag).
    if (window.SkriblName && window.SkriblName.seedExport) window.SkriblName.seedExport();
    // Update the video option description based on what's available
    const videoTitle = videoBtn.querySelector('.export-opt-title');
    if (!strokes.length) {
      videoDesc.textContent = 'Record a drawing first to export video';
      videoBtn.disabled = true;
    } else {
      videoDesc.textContent = audioEl ? 'Replay of your drawing with music' : 'Replay of your drawing';
      // The tooltip says the music only when there is some (the Pad review).
      videoBtn.title = audioEl ? 'Save it as a video file, with its music' : 'Save it as a video file';
      videoBtn.disabled = false;
      // Label the button with the format this browser will actually output.
      // The container lives in the TITLE only — the description's job is the
      // tradeoff, and repeating "WebM" in both lines said it twice.
      if (videoTitle) {
        expectedVideoFormat().then((fmt) => {
          videoTitle.textContent = 'Video (' + fmt + ')';
        }).catch(() => { videoTitle.textContent = 'Video'; });
      }
    }
    pngBtn.disabled = !hasContent;
    // GIF option: needs strokes AND the vendored gifenc library.
    if (gifBtn) {
      // Availability is now 'the server has the file', not 'the file is already
      // in memory' — gifenc is fetched on the click. Asking for the global here
      // would disable the option on every page load; see _skribl_vendor.html.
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
      // Focus AFTER the reveal: modalfocus skips anything with no offsetParent,
      // and while the overlay is still hidden that is every control in it.
      if (window.SkriblModal) window.SkriblModal.open(sheet);
      // The GIF toggle's pill is placed when the sheet gains layout: the
      // ResizeObserver lib/segslider.js keeps on each option fires on reveal.
    });
  }
  function closeExport() {
    overlay.classList.remove('open');
    // A file waiting for Save to Photos goes with the sheet (lib/savefile.js).
    if (window.SkriblSaveFile) window.SkriblSaveFile.reset();
    // Restore focus now rather than on the 350ms timer: the sheet is already
    // going and a keyboard user should not be focus-less for a third of a
    // second while it animates out.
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
  // Close on Escape, consistent with the main menu.
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && !overlay.hidden) closeExport();
  });
  // Mobile: tap the grabber or swipe the sheet down (lib/sheetswipe.js).
  if (sheet && window.SkriblSheetSwipe) {
    window.SkriblSheetSwipe.attach(sheet, { handle: sheet.querySelector('.menu-handle'), close: closeExport });
  }

  // GIF background toggle (Background color | Transparent)
  if (gifToggle) {
    gifToggle.querySelectorAll('.gif-seg-btn').forEach((btn) => {
      btn.addEventListener('click', () => {
        gifBgMode = btn.getAttribute('data-gif-bg') || 'color';
        gifToggle.querySelectorAll('.gif-seg-btn').forEach((b) => b.classList.toggle('active', b === btn));
      });
    });
    // Same sliding-pill highlight as the smoothing/focus/magnifier segments.
    const gifSeg = gifToggle.querySelector('.gif-seg');
    if (gifSeg && typeof attachSegSlider === 'function') attachSegSlider(gifSeg);
  }

  // ---- GIF export (strokes only; looping; silent) ------------------------
  // Renders the SAME replay frames as the video path, but strokes-only (no
  // photo) at a capped size/framerate, and encodes an animated GIF via the
  // vendored `gifenc` global. Transparent mode keys out the background (GIF's
  // 1-bit alpha → crisp for bold line art); color mode paints the pad's solid
  // background (no fringe). Gated on gifenc; dormant/handled if absent.
  /* A RECOLOUR PLAYS IN AN EXPORT AS IT DOES ON SCREEN (lib/recolorplay.js).
     buildPlaybackTimeline hands every timeline the editor canvas's own `rc`;
     an export draws on a stroke layer of its own, so it takes one for that
     layer: the moment paints the layer again in its colours as of then (the
     base under it, through a compositor when see-through layering is on, as
     the replay itself draws), and frame(ms) is what each frame shows of the
     layer, the colour running along its line while it runs.
     AND ONE DRAWN AGAIN UNDER ITS SONG STARTS ON BARE PAPER (lib/holdtiming.js
     lay()): `wipe` takes this layer's ink off, as the screen's own is. */
  function exportRecolor(timeline, strokeCanvas, sctx, sDot, sLine, drawBase) {
    const repaint = (pts, comp) => {
      if (comp) comp.finish();
      sctx.save(); sctx.setTransform(1, 0, 0, 1, 0, 0);
      sctx.clearRect(0, 0, strokeCanvas.width, strokeCanvas.height);
      sctx.restore();
      drawBase();
      const c2 = strokeCompositor(sctx, strokeCanvas);
      const dot = c2 ? c2.dotFn : sDot, line = c2 ? c2.lineFn : sLine;
      let pen;   // a line's pen, from its first point (app.js penOn)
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
    const dpr = window.devicePixelRatio || 1;
    const rc = timeline.rc = SkriblRecolorPlay.player({ canvas: strokeCanvas, overlay: false, unit: () => dpr, repaint });
    return (ms) => rc.compose(ms) || strokeCanvas;
  }
  // A file's layers, its paint and its ink, as much of them as show at `ms`: the
  // finished drawing fades before it is drawn again (lib/holdtiming.js ink()).
  function layInk(c, timeline, ms, draw) { c.save(); c.globalAlpha = SkriblHold.ink(timeline, ms); draw(); c.restore(); }

  /* THE GLOWING DOT IN THE FILES (the owner, of the desktop checks: "does the
     nip dissappear on mp4, on gif"; it did, and then "all yes" to keeping it).
     The bead rides the point just drawn, as the player's does (app.js
     showNibAtIndex), drawn over each frame after the drawing so the drawing
     never holds it: 1.9 times the line's width at the file's scale, 5 to 90
     px, tinted to the ink (nibRGB), its halo of the same ink outside it as the
     stylesheet's box-shadow casts one (player.css .player-nib), the halo and
     its blur scaled with the bead so a 480 px GIF and a full-size video keep
     its look. At a colour's moment the timeline's own entry is the tap the
     colour runs from, so the bead sits there in the new colour while it runs,
     as on screen. None while erasing (the screen's is a faint hollow ring that
     is not ink), and none once the drawing is done: the finished drawing is
     held without it, as the player's finished poster is. Flip's files draw
     the same dot on a page that draws itself (flip.js drawFrameTo). */
  function exportNib(ctx, p, sx, sy) {
    // lib/nib.js draws it, for Flip's files too (the owner, after v328).
    if (window.SkriblNib) window.SkriblNib.paint(ctx, p, sx, sy);
  }

  /* Where a file's drawing is done, and how long its last picture holds: `hold`
   * ms, or, for one as long as its music, what is left of the music
   * (lib/holdtiming.js lay(): its last beat, or the rest of a whole song), so
   * the file ends exactly as its music does and the two come round together. */
  function fileEnds(timeline, hold) {
    const n = timeline.length, ends = n ? timeline[n - 1].playT || 0 : 0;
    if (!timeline.thru) return [ends, hold];
    const drawn = n > 1 && timeline[n - 1].rest ? timeline[n - 2].playT : ends;
    return [drawn, Math.max(1, ends - drawn)];
  }
  /* ITS WATER IN A FILE (lib/watercolor.js; watercolor, step 2): the
   * replay's own (app.js waterFor), where the replay stands at each frame,
   * worked out exactly (follow), not a frame's few ms, so the file is the
   * same every time; dried out over the first two thirds of the hold after
   * its last point (dryOver), so it ends on the drawing as it rests, as the
   * replay does; laid over the paper and the photo, under the ink. Null for
   * a drawing with no watercolor. */
  function fileWater(timeline, totalMs, holdMs) {
    timeline.water = (typeof waterFor === 'function') ? waterFor(strokes) : null;
    if (!timeline.water) return null;
    const lg = getCanvasLogicalSize(), W = window.SkriblWatercolor;
    return {
      at: (ti, ms) => {
        if (ms <= totalMs) W.follow(timeline, ti, ms, true);
        else W.dryOver(timeline, (ms - totalMs) / (holdMs * 2 / 3));
      },
      lay: (c, w, h) => { c.save(); c.setTransform(w / lg.width, 0, 0, h / lg.height, 0, 0); timeline.water.draw(c); c.restore(); }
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
    // UNDER A WHOLE SONG a GIF keeps the hand's own pace: it has no sound, and
    // minutes of it would be a file nobody could send.
    const timeline = buildPlaybackTimeline(wantsMusic() && SkriblPostedAudio.isLong(_loopNow()));
    if (!timeline.length) return;
    const transparent = (gifBgMode === 'transparent');
    // THE CREDIT AT THE END (I28; lib/exportcredit.js), when the sheet's
    // Ending says Credit: its icon is loaded before the first frame.
    const ending = window.SkriblCredit ? await window.SkriblCredit.ready(window.SkriblCredit.from(document)) : null;

    // Cap output size so GIFs stay a sane weight (256-color, no inter-frame delta).
    // The drawing's own size, not the canvas's: the canvas may have grown to
    // fit a big window (app.js canvasGrowth), and a file never does.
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
      // Strokes accumulate on a transparent canvas (the live canvas is already
      // transparent — bg color/photo live behind it — so this is strokes-only).
      const strokeCanvas = document.createElement('canvas'); strokeCanvas.width = px.w; strokeCanvas.height = px.h;
      const sctx = strokeCanvas.getContext('2d'); sctx.scale(dpr, dpr);
      const sDot = (x, y, c, s, er, pen) => { if (!er && penOn(sctx, pen, c, s, x, y)) return; sctx.globalCompositeOperation = er ? 'destination-out' : 'source-over'; sctx.beginPath(); sctx.arc(x, y, s / 2, 0, Math.PI * 2); sctx.fillStyle = er ? 'rgba(0,0,0,1)' : c; sctx.fill(); sctx.globalCompositeOperation = 'source-over'; };
      const sLine = (x1, y1, x2, y2, c, s, er, pen) => { if (!er && penOn(sctx, pen, c, s, x1, y1, x2, y2)) return; sctx.globalCompositeOperation = er ? 'destination-out' : 'source-over'; sctx.beginPath(); sctx.moveTo(x1, y1); sctx.lineTo(x2, y2); sctx.strokeStyle = er ? 'rgba(0,0,0,1)' : c; sctx.lineWidth = s; sctx.lineCap = 'round'; sctx.lineJoin = 'round'; sctx.stroke(); sctx.globalCompositeOperation = 'source-over'; };
      // Seed prior strokes (pre-record snapshot is drawing-only on transparent).
      let baseImg = null;
      const drawBase = () => { if (baseImg) { try { sctx.drawImage(baseImg, 0, 0, logicalW, logicalH); } catch (e) {} } };
      if (preRecordSnapshot) {
        await new Promise((res) => { const im = new Image(); im.onload = () => { baseImg = im; drawBase(); res(); }; im.onerror = () => res(); im.src = preRecordSnapshot; });
      }
      // AFTER THE BASE, as the two video exports have it: the compositor's dry
      // layer starts as a copy of the stroke layer, and made before the base it
      // started empty, so its first present() wiped the base out of every GIF
      // with see-through layering on.
      const comp = strokeCompositor(sctx, strokeCanvas);
      const layerAt = exportRecolor(timeline, strokeCanvas, sctx, sDot, sLine, drawBase);

      const out = document.createElement('canvas'); out.width = outW; out.height = outH;
      const octx = out.getContext('2d');
      function frameData(ms, p) {
        octx.clearRect(0, 0, outW, outH);
        if (!transparent) { octx.fillStyle = bgColor || '#0d0f14'; octx.fillRect(0, 0, outW, outH); grainInto(octx, 'under', outW, outH); }
        if (fw) fw.lay(octx, outW, outH);
        octx.drawImage(layerAt(ms), 0, 0, outW, outH);
        // The paper's shadow over the ink; a see-through GIF has no ground for a paper.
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
        if (first) opts.repeat = 0;                   // loop forever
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
      // THE CREDIT AT THE END: the finished drawing, as its last frame held
      // it, settles smaller and the line comes in under it, a frame each
      // 1/15 s while anything moves and the rest held in one.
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

  // ---- Build a flattened composite of bg color + photo + drawing ----
  function drawComposite(targetCtx, w, h) {
    // Background color
    targetCtx.fillStyle = bgColor || '#0d0f14';
    targetCtx.fillRect(0, 0, w, h);
    grainInto(targetCtx, 'under', w, h);   // its paper (the papers, A; app.js)
    // Photo (respect fit + opacity + blur; the blur in drawPhotoFitted)
    if (photoBgImg && photoBgImg.style.display !== 'none' && photoBgImg.src) {
      targetCtx.save();
      targetCtx.globalAlpha = photoOpacityVal_ != null ? photoOpacityVal_ : 1;
      drawPhotoFitted(targetCtx, photoBgImg, w, h, photoFit, photoOffsetX, photoOffsetY, photoZoom);
      targetCtx.restore();
    }
    // Its water, dried out as the drawing rests (editor_draw.js, as the post's card)
    if (typeof padWaterPicture === 'function') padWaterPicture(targetCtx, w, h, 0);
    // Drawing canvas on top
    targetCtx.drawImage(canvas, 0, 0, w, h);
    grainInto(targetCtx, 'over', w, h);
  }

  // Geometry is shared with Flip via lib/photofit.js — this
  // function is now just "compute the rect, then draw it". The two copies of
  // the arithmetic agreed on cover/contain but not on the third mode's NAME,
  // which is how a value one surface posts became unreadable to the other.
  // And its softening, in the drawing's own pixels (w / authoredW of the
  // file's to one of them) with no rim: lib/photoblur.js. Every
  // caller here draws the Pad's own photo, so the blur is the Pad's.
  function drawPhotoFitted(c, img, w, h, fit, ox, oy, zoom) {
    const iw = img.naturalWidth || w, ih = img.naturalHeight || h;
    const r = window.SkriblPhotoFit.rect(iw, ih, w, h,
      { fit: fit, offX: ox, offY: oy, zoom: zoom });
    const PB = window.SkriblPhotoBlur;
    if (PB) PB.paint(c, img, r, photoBlur_, w / (authoredW || w), w, h); else c.drawImage(img, r.x, r.y, r.w, r.h);
  }

  // ---- PNG export ----
  pngBtn.addEventListener('click', () => {
    const { w, h } = drawingPixelSize();   // the drawing's own size (app.js)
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

  // ---- MP4 export via WebCodecs + mp4-muxer (Route A) --------------------
  // Produces a real H.264/AAC MP4 by stepping the SAME replay core frame-by-
  // frame into a VideoEncoder and looping the baked WAV into an AudioEncoder,
  // muxed by the vendored `Mp4Muxer` global. Everything is capability-gated:
  // if WebCodecs, the codecs, or the muxer aren't present it returns false and
  // the caller falls back to the MediaRecorder path — so this is never worse
  // than today, and stays dormant until mp4-muxer is deployed.
  // The codec checks and the encoder pipeline are lib/mp4export.js's, shared
  // with Flip (v315); these names stay for the label logic below.
  function pickAvcCodec(w, h) { return window.SkriblMp4.pickAvcCodec(w, h); }
  function aacSupported(sr, ch) { return window.SkriblMp4.aacSupported(sr, ch); }

  // What format will the Video button actually produce in THIS browser? Used to
  // label the export option honestly (MP4 vs WebM).
  function mediaRecorderFormat() {
    if (typeof MediaRecorder === 'undefined' || !MediaRecorder.isTypeSupported) return null;
    const types = ['video/webm;codecs=vp9,opus', 'video/webm;codecs=vp8,opus', 'video/webm;codecs=vp9', 'video/webm;codecs=vp8', 'video/webm', 'video/mp4'];
    for (const t of types) { if (MediaRecorder.isTypeSupported(t)) return t.indexOf('mp4') >= 0 ? 'mp4' : 'webm'; }
    return null;
  }
  async function webcodecsMp4Ready() {
    // Deliberately does NOT load the muxer. This runs when the export SHEET
    // OPENS, only to choose between the "MP4 (H.264)" and "WebM" labels, and
    // pulling 32 KB to pick a word would move the cost from every page load to
    // every sheet open — better, but still paid by people who never export.
    // Whether MP4 is possible depends on the browser's encoder support and on
    // the muxer being DEPLOYED; presence of the URL answers the second without
    // fetching it. exportViaWebCodecsMp4() does the real load, on the click.
    if (!(window.Mp4Muxer || (window.SKRIBL_VENDOR && window.SKRIBL_VENDOR.mp4muxer))) return false;
    if (typeof VideoEncoder === 'undefined' || typeof VideoFrame === 'undefined') return false;
    const px = drawingPixelSize(), w = px.w & ~1, h = px.h & ~1;
    if (!(await pickAvcCodec(w, h))) return false;
    // If the Skribl has music, MP4 needs AAC too — else the export falls back to
    // MediaRecorder, so don't promise MP4 in the label.
    const hasAudio = !!(audioEl && (audioEl._objectUrl || audioEl.src)) && (typeof musicEnabled === 'undefined' ? true : musicEnabled);
    if (hasAudio && !(await aacSupported(44100, 2))) return false;
    return true;
  }
  async function expectedVideoFormat() {
    if (await webcodecsMp4Ready()) return 'MP4';
    return mediaRecorderFormat() === 'mp4' ? 'MP4' : 'WebM';
  }

  // THE MUSIC BOTH VIDEO PATHS CARRY: whether there is any, and the loop
  // itself -- the same window and fold the post uses (buildTrimmedLoopWav
  // slices [trimStart,trimEnd] and folds the crossfade), decoded at full rate
  // rather than the post's mono 22.05 kHz, because a download is not a
  // payload. One builder, so the MP4 and the WebM cannot carry different music.
  function wantsMusic() {
    return !!(audioEl && (audioEl._objectUrl || audioEl.src)) &&
           (typeof musicEnabled === 'undefined' ? true : musicEnabled);
  }
  // (A whole song is not turned into a file and back first: the MP4 reads it
  // where it is, lib/mp4export.js song(), and the WebM plays the stretch as Play does.)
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

  async function exportViaWebCodecsMp4() {
    // ---- capability pre-check (NO UI side effects; false ⇒ clean fallback) ----
    const px = drawingPixelSize();
    const ready = await window.SkriblMp4.prepare(px.w, px.h);
    if (!ready) return false;
    const w = ready.w, h = ready.h;
    const timeline = buildPlaybackTimeline();
    if (!timeline.length) return false;

    // Audio: only if the Skribl has enabled music. If it does but we can't
    // AAC-encode, decline so the MediaRecorder fallback keeps the audio rather
    // than us shipping a silent MP4.
    const hasAudio = wantsMusic();
    let audioBuf = null, useAudio = false;
    if (hasAudio) {
      audioBuf = await exportLoop(window.SkriblMp4.song);
      try { useAudio = !!audioBuf && await aacSupported(audioBuf.sampleRate, audioBuf.numberOfChannels); }
      catch (e) { useAudio = false; }
      if (!useAudio) return false;
    }

    // ---- commit: from here we own the export UI ----
    _exportAbort = false;
    videoBtn.disabled = true; pngBtn.disabled = true;
    progress.hidden = false; progressFill.style.width = '0%'; progressLabel.textContent = 'Preparing…';
    const cleanup = () => { videoBtn.disabled = false; pngBtn.disabled = false; };

    try {
      // Offscreen frame renderer (mirrors renderFrameUpTo in the MediaRecorder path).
      const rec = document.createElement('canvas'); rec.width = w; rec.height = h;
      const rctx = rec.getContext('2d');
      const strokeCanvas = document.createElement('canvas'); strokeCanvas.width = w; strokeCanvas.height = h;
      const sctx = strokeCanvas.getContext('2d');
      const dpr = window.devicePixelRatio || 1; sctx.scale(dpr, dpr);
      const sDot = (x, y, c, s, er, pen) => { if (!er && penOn(sctx, pen, c, s, x, y)) return; sctx.globalCompositeOperation = er ? 'destination-out' : 'source-over'; sctx.beginPath(); sctx.arc(x, y, s / 2, 0, Math.PI * 2); sctx.fillStyle = er ? 'rgba(0,0,0,1)' : c; sctx.fill(); sctx.globalCompositeOperation = 'source-over'; };
      const sLine = (x1, y1, x2, y2, c, s, er, pen) => { if (!er && penOn(sctx, pen, c, s, x1, y1, x2, y2)) return; sctx.globalCompositeOperation = er ? 'destination-out' : 'source-over'; sctx.beginPath(); sctx.moveTo(x1, y1); sctx.lineTo(x2, y2); sctx.strokeStyle = er ? 'rgba(0,0,0,1)' : c; sctx.lineWidth = s; sctx.lineCap = 'round'; sctx.lineJoin = 'round'; sctx.stroke(); sctx.globalCompositeOperation = 'source-over'; };
      const comp = strokeCompositor(sctx, strokeCanvas);
      function composite() {
        rctx.fillStyle = bgColor || '#0d0f14'; rctx.fillRect(0, 0, w, h);
        grainInto(rctx, 'under', w, h);
        if (photoBgImg && photoBgImg.style.display !== 'none' && photoBgImg.src) {
          rctx.save(); rctx.globalAlpha = (photoOpacityVal_ != null ? photoOpacityVal_ : 1);
          drawPhotoFitted(rctx, photoBgImg, w, h, photoFit, photoOffsetX, photoOffsetY, photoZoom);
          rctx.restore();
        }
        layInk(rctx, timeline, at, () => { if (fw) fw.lay(rctx, w, h); rctx.drawImage(layerAt(at), 0, 0, w, h); });
        grainInto(rctx, 'over', w, h);
        exportNib(rctx, at < totalMs ? nibOf(timeline, ti) : null, dpr, dpr);
      }

      // Seed the pre-record base drawing, if any.
      let baseImg = null, at = 0;
      const drawBase = () => { if (baseImg) { try { sctx.drawImage(baseImg, 0, 0, w / dpr, h / dpr); } catch (e) {} } };
      if (preRecordSnapshot) {
        await new Promise((res) => { const im = new Image(); im.onload = () => { baseImg = im; drawBase(); res(); }; im.onerror = () => res(); im.src = preRecordSnapshot; });
      }
      const layerAt = exportRecolor(timeline, strokeCanvas, sctx, sDot, sLine, drawBase);

      const [totalMs, holdMs] = fileEnds(timeline, 700);
      const fw = fileWater(timeline, totalMs, holdMs);
      // THE CREDIT AT THE END (I28; lib/exportcredit.js): after the hold, the
      // finished drawing settles and the line comes in, the music fading out
      // under it to the file's last sample.
      const ending = window.SkriblCredit ? await window.SkriblCredit.ready(window.SkriblCredit.from(document)) : null;
      const endAt = totalMs + holdMs;
      let ti = 0, pic = null;
      const buffer = await window.SkriblMp4.encode({
        ready, canvas: rec, durationSec: (endAt + (ending ? window.SkriblCredit.MS : 0)) / 1000, audio: useAudio ? audioBuf : null,
        level: ending ? (sec) => window.SkriblCredit.gain(sec * 1000 - endAt) : null,
        once: useAudio && SkriblPostedAudio.isLong(_loopNow()),
        drawFrame: (f, isLast) => {
          const elapsed = f * (1000 / 30);
          if (ending && elapsed > endAt) {
            if (!pic) {
              // The finished drawing, as the hold has shown it, finished.
              if (comp) { comp.finish(); comp.present(); }
              composite();
              pic = document.createElement('canvas'); pic.width = w; pic.height = h;
              pic.getContext('2d').drawImage(rec, 0, 0);
            }
            window.SkriblCredit.paint(rctx, w, h, elapsed - endAt, { credit: ending, picture: pic, paper: bgColor || '#0d0f14' });
            return;
          }
          if (comp) { ti = replayTimelineToCanvas(timeline, ti, elapsed, comp.dotFn, comp.lineFn, comp); comp.present(); }
          else { ti = replayTimelineToCanvas(timeline, ti, elapsed, sDot, sLine); }
          if (isLast && comp) { comp.finish(); comp.present(); }
          at = elapsed;
          if (fw) fw.at(ti, elapsed);
          composite();
        },
        aborted: () => _exportAbort,
        progress: (frac, label) => { progressFill.style.width = Math.min(100, frac * 100) + '%'; if (label) progressLabel.textContent = label; },
      });
      if (!buffer) {
        progress.hidden = true; cleanup(); showToast('Export cancelled', null);
        return true;
      }
      const waits = handOver(new Blob([buffer], { type: 'video/mp4' }), (window.SkriblName ? window.SkriblName.exportName('mp4') : 'skribl.mp4'));
      cleanup();
      if (!waits) { showToast('MP4 exported', null); setTimeout(closeExport, 800); }
      return true;
    } catch (err) {
      console.error('WebCodecs MP4 export failed:', err);
      showToast('MP4 failed — using standard video', null);
      progress.hidden = true;
      cleanup();
      return false;    // let the caller fall back to the MediaRecorder export
    }
  }

  // ---- Video export ----
  videoBtn.addEventListener('click', async () => {
    if (!strokes.length) return;
    if (typeof MediaRecorder === 'undefined') {
      showToast('Video export not supported on this browser', null);
      return;
    }
    // Stop any live playback, and the music drawer's preview (Preview Loop or
    // Test Seam, one preview in lib/musicdrawer.js), so live audio doesn't
    // overlap the export.
    stopPlayback();
    stopLoopPreview();

    // Prefer a real MP4 (H.264/AAC) via WebCodecs + muxer when available. Returns
    // false (cleanly, no UI left dangling) if unsupported or on failure, so we
    // fall through to the MediaRecorder path below — never worse than today.
    try {
      const okMp4 = await exportViaWebCodecsMp4();
      if (okMp4) return;
    } catch (e) { /* fall through to MediaRecorder */ }

    // THE WEBM (or Safari's MediaRecorder MP4) is lib/videorecord.js's
    // recordVideo(), the one exporter Flip uses too (the v321 audit's
    // SK-AUD-001/002/003: the two copies had drifted, and neither refused an
    // empty recording). The Pad says only what is its own: how many frames,
    // how to paint one -- the replay's timeline up to that frame's moment,
    // then the finished drawing held for 0.7s -- and which loop plays under.
    videoBtn.disabled = true; pngBtn.disabled = true;
    progress.hidden = false;
    progressFill.style.width = '0%';
    progressLabel.textContent = 'Preparing…';
    const release = () => { videoBtn.disabled = false; pngBtn.disabled = false; };
    try {
      const { w, h } = drawingPixelSize();
      const rec = document.createElement('canvas');
      rec.width = w; rec.height = h;
      const rctx = rec.getContext('2d');
      const fps = 30;
      // Compressed timeline so export matches preview (capped idle gaps).
      const timeline = buildPlaybackTimeline();
      const [totalMs, HOLD_MS] = fileEnds(timeline, 700);
      const want = wantsMusic();
      const loop = want ? await exportLoop() : null;

      // Offscreen canvas that accumulates strokes during export (so we don't disturb the live one)
      const strokeCanvas = document.createElement('canvas');
      strokeCanvas.width = w; strokeCanvas.height = h;
      const sctx = strokeCanvas.getContext('2d');
      const dpr = window.devicePixelRatio || 1;
      sctx.scale(dpr, dpr);
      function sDot(x,y,c,s,erase,pen){ if (!erase && penOn(sctx, pen, c, s, x, y)) return; sctx.globalCompositeOperation = erase?'destination-out':'source-over'; sctx.beginPath(); sctx.arc(x,y,s/2,0,Math.PI*2); sctx.fillStyle = erase?'rgba(0,0,0,1)':c; sctx.fill(); sctx.globalCompositeOperation='source-over'; }
      function sLine(x1,y1,x2,y2,c,s,erase,pen){ if (!erase && penOn(sctx, pen, c, s, x1, y1, x2, y2)) return; sctx.globalCompositeOperation = erase?'destination-out':'source-over'; sctx.beginPath(); sctx.moveTo(x1,y1); sctx.lineTo(x2,y2); sctx.strokeStyle = erase?'rgba(0,0,0,1)':c; sctx.lineWidth=s; sctx.lineCap='round'; sctx.lineJoin='round'; sctx.stroke(); sctx.globalCompositeOperation='source-over'; }
      function renderFrame() {
        // Composite: bg + photo + the strokes drawn so far
        rctx.fillStyle = bgColor || '#0d0f14';
        rctx.fillRect(0, 0, w, h);
        grainInto(rctx, 'under', w, h);
        if (photoBgImg && photoBgImg.style.display !== 'none' && photoBgImg.src) {
          rctx.save();
          rctx.globalAlpha = photoOpacityVal_ != null ? photoOpacityVal_ : 1;
          drawPhotoFitted(rctx, photoBgImg, w, h, photoFit, photoOffsetX, photoOffsetY, photoZoom);
          rctx.restore();
        }
        layInk(rctx, timeline, at, () => { if (fw) fw.lay(rctx, w, h); rctx.drawImage(layerAt(at), 0, 0, w, h); });
        grainInto(rctx, 'over', w, h);
        exportNib(rctx, at < totalMs ? nibOf(timeline, idx) : null, dpr, dpr);
      }
      // The pre-record base drawing, if any, goes under the strokes first.
      let baseImg = null, at = 0;
      const drawBase = () => { if (baseImg) sctx.drawImage(baseImg, 0, 0, w / dpr, h / dpr); };
      if (preRecordSnapshot) {
        await new Promise((res) => { const im = new Image(); im.onload = () => { baseImg = im; drawBase(); res(); }; im.onerror = res; im.src = preRecordSnapshot; });
      }
      const layerAt = exportRecolor(timeline, strokeCanvas, sctx, sDot, sLine, drawBase);
      // Wet/dry compositor for low-opacity strokes, targeting the export stroke
      // layer. Seeds dry from strokeCanvas (base already painted). Flag-gated.
      const comp = strokeCompositor(sctx, strokeCanvas);
      let idx = 0, finished = false;
      const drawn = Math.ceil(totalMs * fps / 1000) + 1;
      const fw = fileWater(timeline, totalMs, HOLD_MS);
      // THE CREDIT AT THE END (I28; lib/exportcredit.js): after the hold, its
      // frames, and the music fading out under them.
      const ending = window.SkriblCredit ? await window.SkriblCredit.ready(window.SkriblCredit.from(document)) : null;
      const held = drawn + Math.round(HOLD_MS * fps / 1000);
      const endFrames = ending ? Math.round(window.SkriblCredit.MS * fps / 1000) : 0;
      let pic = null;
      progressLabel.textContent = 'Recording…';
      _exportAbort = false;
      window.SkriblVideoRecord.recordVideo({
        canvas: rec, fps, frames: held + endFrames, music: loop, once: want && SkriblPostedAudio.isLong(_loopNow()),
        fade: ending ? { from: held, gain: window.SkriblCredit.gain } : null,
        draw: (k) => {
          if (ending && k >= held) {
            if (!pic) { pic = document.createElement('canvas'); pic.width = w; pic.height = h; pic.getContext('2d').drawImage(rec, 0, 0); }
            window.SkriblCredit.paint(rctx, w, h, (k - held + 1) * 1000 / fps, { credit: ending, picture: pic, paper: bgColor || '#0d0f14' });
            return;
          }
          if (k < drawn) {
            at = Math.min(totalMs, k * 1000 / fps);
            if (comp) { idx = replayTimelineToCanvas(timeline, idx, at, comp.dotFn, comp.lineFn, comp); comp.present(); }
            else idx = replayTimelineToCanvas(timeline, idx, at, sDot, sLine);
          } else if (!finished) {
            at = Infinity;   // the finished drawing, held
            finished = true;
            if (comp) { comp.finish(); comp.present(); }
          }
          if (fw) fw.at(idx, k < drawn ? Math.min(totalMs, k * 1000 / fps) : totalMs + (k - drawn + 1) * 1000 / fps);
          renderFrame();
        },
        progress: (f) => { progressFill.style.width = Math.min(100, f * 100) + '%'; },
        cancelled: () => _exportAbort,
        cancel: () => { release(); progress.hidden = true; },
        done: (blob, ext, info) => {
          const waits = handOver(blob, window.SkriblName ? window.SkriblName.exportName(ext) : 'skribl.' + ext);
          progressLabel.textContent = 'Done!';
          progressFill.style.width = '100%';
          // Said either way: without its music is worth knowing before it is saved.
          if (!waits || (want && (!loop || info.withoutMusic))) {
            showToast(want && (!loop || info.withoutMusic) ? 'Video exported, without its music: this browser could not add it' : 'Video exported', null);
          }
          release();
          if (!waits) setTimeout(closeExport, 800);
        },
        fail: (why) => {
          release();
          progress.hidden = true;
          showToast(why === 'start' ? 'Video export not supported here'
            : 'The video came out empty, so nothing was saved. Try again.', null);
        },
      });
    } catch (err) {
      // Any failure in setup must not leave the export sheet stuck with
      // disabled buttons.
      showToast('Video export failed', null);
      release();
      progress.hidden = true;
    }
  });

  function downloadBlob(blob, filename) {
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url; a.download = filename;
    document.body.appendChild(a); a.click(); document.body.removeChild(a);
    setTimeout(() => URL.revokeObjectURL(url), 2000);
  }

  // SAVE TO PHOTOS (the owner's "All yes", Dec 20; lib/savefile.js): on a
  // phone or a tablet the file waits in this sheet for Save to Photos, and
  // the sheet stays up; elsewhere it downloads, as before. True when it waits.
  function handOver(blob, filename, dims) {
    const S = window.SkriblSaveFile;
    if (!S) { downloadBlob(blob, filename); return false; }
    // It downloads the file itself where nothing waits (a desk, a browser whose
    // share sheet takes no files): once, never here as well.
    const waits = S.deliver(blob, filename, {
      dims: dims, open: openExport, done: closeExport,
      still: () => { try { return canvas.toDataURL('image/jpeg', 0.8); } catch (e) { return null; } },
    }) === 'ready';
    if (waits) progress.hidden = true;
    return waits;
  }
})();


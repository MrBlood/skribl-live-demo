/* The Pad's video: what paints it, the page it is seen on, and the file.
 *
 * Loaded at the first tap on Video in the Export sheet (SKRIBL_VENDOR.video),
 * after lib/videopage.js, whose page this gives its frames to. Until Dec 22 the
 * Pad's exporter was in editor_export.js, came with every first open, painted a
 * file at the drawing's own size times the screen's dots (816 by 612 from a
 * desk, 2448 by 1836 from an iPhone), twice over in two copies, and began at
 * the tap. The owner's "all yes" to the video's mock: DECISIONS.md, "The video".
 *
 * ONE FILM. film() paints the replay into a frame of any size, the drawing
 * where the page has put it: the page plays it small, and both exporters (the
 * MP4 through WebCodecs, lib/mp4export.js; the WebM, lib/videorecord.js) step
 * the same thing at 1080. What is seen is what is saved.
 *
 * LAYERS, as the replay has them: the paper, carried on to the frame's edges;
 * the photo, in the drawing's own bounds; the water; the ink, on a layer the
 * drawing's size painted at the dots it is shown at (four to a unit at the
 * most: past that a phone holds too much), so lines are crisp and nothing drawn
 * off the page shows; the paper's shadow; the nib; its name; the credit. */
(function () {
  'use strict';

  const DOTS = 4;

  window.SkriblPadVideo = function (X) {
    const V = window.SkriblVideo, C = window.SkriblCredit;
    const paperNow = () => bgColor || '#0d0f14';

    /* A Promise of the film, in `cv` at W by H; null with nothing drawn. */
    async function film(cv, W, H, look) {
      const lg = getCanvasLogicalSize(), lw = lg.width, lh = lg.height, x = cv.getContext('2d');
      const timeline = buildPlaybackTimeline();
      if (!timeline.length) return null;
      const [totalMs, holdMs] = X.fileEnds(timeline, 700), endAt = totalMs + holdMs;
      const credit = C ? await C.ready(C.from(document)) : null;
      let base = null;   // the drawing it began on, if any
      if (preRecordSnapshot) await new Promise((res) => { const im = new Image(); im.onload = () => { base = im; res(); }; im.onerror = res; im.src = preRecordSnapshot; });
      const inks = { paper: paperNow(), ink: C ? C.inks(paperNow()).ink : '#fff' };
      const layer = document.createElement('canvas'), s = layer.getContext('2d');
      const dot = (x1, y1, c, w, er, pen) => {
        if (!er && penOn(s, pen, c, w, x1, y1)) return;
        s.globalCompositeOperation = er ? 'destination-out' : 'source-over';
        s.beginPath(); s.arc(x1, y1, w / 2, 0, Math.PI * 2); s.fillStyle = er ? 'rgba(0,0,0,1)' : c; s.fill();
        s.globalCompositeOperation = 'source-over';
      };
      const line = (x1, y1, x2, y2, c, w, er, pen) => {
        if (!er && penOn(s, pen, c, w, x1, y1, x2, y2)) return;
        s.globalCompositeOperation = er ? 'destination-out' : 'source-over';
        s.beginPath(); s.moveTo(x1, y1); s.lineTo(x2, y2); s.strokeStyle = er ? 'rgba(0,0,0,1)' : c;
        s.lineWidth = w; s.lineCap = 'round'; s.lineJoin = 'round'; s.stroke();
        s.globalCompositeOperation = 'source-over';
      };
      const drawBase = () => { if (base) { try { s.drawImage(base, 0, 0, lw, lh); } catch (e) {} } };
      let at = V.place(lw, lh, W, H, look), k = 0, comp = null, layerAt = null, water = null, ti = 0, last = -1, pic = null;

      // From bare paper, at the size it is shown.
      function fresh() {
        k = Math.min(DOTS, at.k);
        layer.width = Math.max(1, Math.round(lw * k)); layer.height = Math.max(1, Math.round(lh * k));
        s.setTransform(layer.width / lw, 0, 0, layer.height / lh, 0, 0);
        drawBase();
        comp = strokeCompositor(s, layer, k);
        layerAt = X.recolor(timeline, layer, s, dot, line, drawBase, () => k);
        water = X.fileWater(timeline, totalMs, holdMs);
        ti = 0; last = -1; pic = null;
      }
      function to(ms) {
        if (ms < last || !k) fresh();   // back: from the start again
        const short = last < totalMs;   // not there yet: its water is worked to the last line before it dries
        last = ms;
        const m = Math.min(ms, totalMs);
        if (comp) { ti = replayTimelineToCanvas(timeline, ti, m, comp.dotFn, comp.lineFn, comp); if (ms >= totalMs) comp.finish(); comp.present(); }
        else ti = replayTimelineToCanvas(timeline, ti, m, dot, line);
        if (water) { if (short && ms > totalMs) water.at(ti, totalMs); water.at(ti, ms); }
      }
      /* THE PAPER CARRIES ON. Its grain is made from the drawing's top left; past
       * the drawing it is laid again, side by side, so there is no edge where the
       * drawing ends. In the drawing's own bounds it is the grain it always was. */
      function grain(which) {
        if (!bgGrain || !window.SkriblGrain) return;
        x.save();
        x.setTransform(at.k, 0, 0, at.k, at.x, at.y);
        for (let gx = -Math.ceil(at.x / at.k / lw); gx * lw * at.k + at.x < W; gx++)
          for (let gy = -Math.ceil(at.y / at.k / lh); gy * lh * at.k + at.y < H; gy++) {
            x.save(); x.translate(gx * lw, gy * lh);
            SkriblGrain.draw(x, bgGrain, which, lw, lh, bgColor);
            x.restore();
          }
        x.restore();
      }
      function compose(ms) {
        x.setTransform(1, 0, 0, 1, 0, 0); x.globalAlpha = 1; x.globalCompositeOperation = 'source-over';
        x.fillStyle = inks.paper; x.fillRect(0, 0, W, H);
        grain('under');
        if (photoBgImg && photoBgImg.style.display !== 'none' && photoBgImg.src) {
          x.save();
          x.translate(at.x, at.y); x.beginPath(); x.rect(0, 0, lw * at.k, lh * at.k); x.clip();
          x.globalAlpha = photoOpacityVal_ != null ? photoOpacityVal_ : 1;
          X.photo(x, photoBgImg, lw * at.k, lh * at.k, photoFit, photoOffsetX, photoOffsetY, photoZoom);
          x.restore();
        }
        x.imageSmoothingEnabled = true; x.imageSmoothingQuality = 'high';
        X.layInk(x, timeline, ms, () => {
          if (water) { x.save(); x.beginPath(); x.rect(at.x, at.y, lw * at.k, lh * at.k); x.clip(); water.lay(x, at); x.restore(); }
          x.drawImage(layerAt(ms), at.x, at.y, lw * at.k, lh * at.k);
        });
        grain('over');
        if (ms < totalMs) { x.save(); x.translate(at.x, at.y); X.nib(x, nibOf(timeline, ti), at.k, at.k); x.restore(); }
      }
      return {
        total: endAt + (credit ? C.MS : 0), endAt: endAt,
        done: endAt,   // the finished drawing, before the credit
        show(ms) {
          to(Math.min(ms, endAt));
          if (credit && ms > endAt) {
            if (!pic) { compose(endAt); pic = document.createElement('canvas'); pic.width = W; pic.height = H; pic.getContext('2d').drawImage(cv, 0, 0); }
            V.ending(x, W, H, ms - endAt, { credit: credit, picture: pic, paper: inks.paper, foot: at.y + lh * at.k });
            return;
          }
          compose(ms);
          if (look.name && look.plan) V.title(x, W, H, look.plan, ms / 1000, inks);
        },
        look(l) { look = l; at = V.place(lw, lh, W, H, look); pic = null; },
        size(w, h) { if (w === W && h === H && cv.width === W) return; W = w; H = h; cv.width = W; cv.height = H; at = V.place(lw, lh, W, H, look); pic = null; },
        sharpen() { if (Math.abs(Math.min(DOTS, at.k) - k) > k * 0.02) { const m = Math.max(0, last); fresh(); to(m); } },
        drop() { layer.width = layer.height = 0; if (pic) pic.width = pic.height = 0; cv.width = cv.height = 2; }
      };
    }

    /* ---- its song, for the page: from `ms`, as Play plays it ---- */
    let src = null, out = null, gen = 0;
    function hush() {
      gen++;
      if (src) { try { src.stop(); } catch (e) {} }
      if (out) { try { out.disconnect(); } catch (e) {} }
      if (src && window.SkriblAudioSession) window.SkriblAudioSession.release();
      src = out = null;
    }
    // Hands back the video's own time: the song's clock while there is one, or the page's.
    function play(ms, f) {
      hush();
      const mine = gen, t0 = performance.now() - ms;
      let clock = () => performance.now() - t0, level = null;
      const now = () => { const t = clock(); if (level && C) level.gain.value = t > f.endAt ? C.gain(t - f.endAt) : 1; return t; };
      if (!X.wantsMusic() || !audioCtx) return now;
      const loop = SkriblAudioLoop.loopSource(_loopNow()), len = loop ? loop.to - loop.from : 0, once = SkriblPostedAudio.isLong(_loopNow());
      if (!(len > 0)) return now;
      if (window.SkriblAudioSession) window.SkriblAudioSession.claim();
      unlockWebAudio();
      Promise.resolve(audioCtx.state === 'running' ? 0 : audioCtx.resume()).then(() => {
        if (mine !== gen || audioCtx.state !== 'running') return;
        const from = clock(), sec = from / 1000;
        if (once && sec >= len) return;
        src = audioCtx.createBufferSource();
        src.buffer = loop.buffer; src.loop = !once; src.loopStart = loop.from; src.loopEnd = loop.to;
        level = out = audioCtx.createGain(); out.connect(audioCtx.destination);
        const fade = SkriblAudioLoop.fadeIn(audioCtx, src, out), L = SkriblAudioLoop.LEAD;
        const begin = loop.from + (once ? sec + L : (sec + L) % len);
        if (once) src.start(fade.at, begin, Math.max(0, loop.to - begin)); else src.start(fade.at, begin);
        const began = fade.at - L;
        clock = () => from + (audioCtx.currentTime - began) * 1000;
      }).catch(() => {});
      return now;
    }

    /* ---- the file ---- */
    async function make(look, size) {
      const W = size[0], H = size[1], rec = document.createElement('canvas');
      rec.width = W; rec.height = H;
      X.begin();
      let f = null;
      const over = (closed) => { if (f) f.drop(); rec.width = rec.height = 0; X.end(); page.made(); if (closed) page.close(); };
      const said = (what) => { X.idle(); showToast(what, null); over(false); };
      try {
        f = await film(rec, W, H, look);
        if (!f) return said('Record a drawing first to export video');
        const want = X.wantsMusic(), once = want && SkriblPostedAudio.isLong(_loopNow());
        const name = (ext) => (window.SkriblName ? window.SkriblName.exportName(ext) : 'skribl.' + ext);
        // A real MP4 (H.264 and AAC, WebCodecs and the muxer) where this browser makes one.
        try {
          const ready = await window.SkriblMp4.prepare(W, H);
          const song = ready && want ? await X.loop(window.SkriblMp4.song) : null;
          if (ready && (!want || (song && await window.SkriblMp4.aacSupported(song.sampleRate, song.numberOfChannels)))) {
            const file = await window.SkriblMp4.encode({
              ready: ready, canvas: rec, durationSec: f.total / 1000, audio: song, once: once,
              level: f.total > f.endAt ? (sec) => C.gain(sec * 1000 - f.endAt) : null,
              drawFrame: (n) => f.show(n * 1000 / window.SkriblMp4.FPS),
              aborted: X.aborted, progress: X.progress
            });
            if (!file) return said('Export cancelled');
            const waits = X.handOver(new Blob([file], { type: 'video/mp4' }), name('mp4'), size);
            if (!waits) { showToast('MP4 exported', null); setTimeout(X.close, 800); }
            return over(waits);
          }
        } catch (err) {
          console.error('WebCodecs MP4 export failed:', err);
          showToast('MP4 failed \u2014 using standard video', null);
        }
        // Else the browser's own recorder (lib/videorecord.js, Flip's too).
        if (typeof MediaRecorder === 'undefined') return said('Video export not supported on this browser');
        const loop = want ? await X.loop() : null, fps = 30, frames = Math.ceil(f.total * fps / 1000) + 1;
        X.progress(0, 'Recording\u2026');
        window.SkriblVideoRecord.recordVideo({
          canvas: rec, fps: fps, frames: frames, music: loop, once: once,
          fade: f.total > f.endAt ? { from: Math.round(f.endAt * fps / 1000), gain: C.gain } : null,
          draw: (n) => f.show(Math.min(f.total, n * 1000 / fps)),
          progress: (p) => X.progress(p), cancelled: X.aborted,
          cancel: () => { X.idle(); over(false); },
          done: (blob, ext, info) => {
            const waits = X.handOver(blob, name(ext), size), mute = want && (!loop || info.withoutMusic);
            X.progress(1, 'Done!');
            // Said either way: without its music is worth knowing before it is saved.
            if (!waits || mute) showToast(mute ? 'Video exported, without its music: this browser could not add it' : 'Video exported', null);
            if (!waits) setTimeout(X.close, 800);
            over(waits);
          },
          fail: (why) => said(why === 'start' ? 'Video export not supported here' : 'The video came out empty, so nothing was saved. Try again.')
        });
      } catch (err) {
        console.error('Video export failed:', err);
        said('Video export failed');
      }
    }

    // Its name: the drawing's own, or its song's; and whose it is (skribl/brand.py `credit`).
    function names() {
      const N = window.SkriblName, own = N && N.get && !(N.isAuto && N.isAuto(N.get())) ? N.get() : '';
      const song = X.wantsMusic() && audioEl && audioEl._fileName ? audioEl._fileName.replace(/\.[a-z0-9]{2,4}$/i, '').replace(/[_]+/g, ' ').trim() : '';
      const row = document.getElementById('exportEnd');
      return [own || song, row ? row.getAttribute('data-credit-name') || (row.getAttribute('data-credit-who') || '').replace(/^@/, '') : ''];
    }

    const page = V.page({
      drawing: getCanvasLogicalSize, film: film, play: play, hush: hush, make: make, names: names,
      song: X.wantsMusic, sheet: X.sheet, back: () => { page.close(); X.back(); }, cancel: X.cancel,
      beat: () => (X.wantsMusic() && musicTempo && musicTempo.bpm > 0 ? 60 / musicTempo.bpm * (musicTempo.bar || 4) : 0)
    });
    return page;
  };
})();

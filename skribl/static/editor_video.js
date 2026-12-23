/* The Pad's video: its replay as a film, for the page it is seen on and for the file.
 *
 * Loaded at the first tap on Video in the Export sheet (SKRIBL_VENDOR.video),
 * after lib/videopage.js, whose film and page this gives its drawing to. Until
 * Dec 22 the Pad's exporter was in editor_export.js, came with every first
 * open, painted a file at the drawing's own size times the screen's dots (816
 * by 612 from a desk, 2448 by 1836 from an iPhone), twice over in two copies,
 * and began at the tap. The owner's "all yes" to the video's mock: DECISIONS.md,
 * "The video". Flip's is flip_video.js.
 *
 * LAYERS, as the replay has them: the photo; the water; the ink, on a layer the
 * drawing's size painted at the dots it is shown at, so lines are crisp and
 * nothing drawn off the page shows; the nib, over the paper's shadow. */
(function () {
  'use strict';

  window.SkriblPadVideo = function (X) {
    const V = window.SkriblVideo, C = window.SkriblCredit;

    /* A Promise of the film, in `cv` at W by H; null with nothing drawn. */
    async function film(cv, W, H, look) {
      const lg = getCanvasLogicalSize(), lw = lg.width, lh = lg.height;
      const timeline = buildPlaybackTimeline();
      if (!timeline.length) return null;
      const [totalMs, holdMs] = X.fileEnds(timeline, 700);
      const credit = C ? await C.ready(C.from(document)) : null;
      let base = null;   // the drawing it began on, if any
      if (preRecordSnapshot) await new Promise((res) => { const im = new Image(); im.onload = () => { base = im; res(); }; im.onerror = res; im.src = preRecordSnapshot; });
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
      let k = 0, comp = null, layerAt = null, water = null, ti = 0, last = Infinity;

      // From bare paper, at the size it is shown.
      function fresh() {
        layer.width = Math.max(1, Math.round(lw * k)); layer.height = Math.max(1, Math.round(lh * k));
        s.setTransform(layer.width / lw, 0, 0, layer.height / lh, 0, 0);
        drawBase();
        comp = strokeCompositor(s, layer, k);
        layerAt = X.recolor(timeline, layer, s, dot, line, drawBase, () => k);
        water = X.fileWater(timeline, totalMs, holdMs);
        ti = 0; last = -1;
      }
      function to(ms) {
        if (ms < last) fresh();   // back, or its layer to be made again: from the start
        last = ms;
        const m = Math.min(ms, totalMs);
        if (comp) { ti = replayTimelineToCanvas(timeline, ti, m, comp.dotFn, comp.lineFn, comp); if (ms >= totalMs) comp.finish(); comp.present(); }
        else ti = replayTimelineToCanvas(timeline, ti, m, dot, line);
        if (water) water.at(ti, ms);
      }
      return V.film(cv, W, H, look, {
        w: lw, h: lh, paper: bgColor || '#0d0f14', grain: bgGrain, end: totalMs, held: holdMs, credit: credit,
        done: totalMs + holdMs,   // the finished drawing, before the credit
        dots: (n) => { k = n; last = Infinity; },
        photo: (x) => {
          if (!photoBgImg || photoBgImg.style.display === 'none' || !photoBgImg.src) return;
          x.globalAlpha = photoOpacityVal_ != null ? photoOpacityVal_ : 1;
          X.photo(x, photoBgImg, lw, lh, photoFit, photoOffsetX, photoOffsetY, photoZoom);
        },
        paint: (x, at, ms) => {
          to(ms);
          X.layInk(x, timeline, ms, () => {
            if (water) { x.save(); x.beginPath(); x.rect(at.x, at.y, lw * at.k, lh * at.k); x.clip(); water.lay(x, at); x.restore(); }
            x.drawImage(layerAt(ms), at.x, at.y, lw * at.k, lh * at.k);
          });
        },
        over: (x, at, ms) => { if (ms < totalMs) { x.save(); x.translate(at.x, at.y); X.nib(x, nibOf(timeline, ti), at.k, at.k); x.restore(); } },
        drop: () => { layer.width = layer.height = 0; }
      });
    }

    return V.page(Object.assign({}, X, { drawing: getCanvasLogicalSize, film: film, none: 'Record a drawing first to export video', song: () => audioEl && audioEl._fileName }));
  };
})();

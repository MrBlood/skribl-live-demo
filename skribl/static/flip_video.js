/* Flip's video: its pages as a film, for the page it is seen on and for the file.
 *
 * Loaded at the first tap on Video in the Export sheet (SKRIBL_VENDOR.flipvideo),
 * after lib/videopage.js, whose film and page this gives its pages to,
 * as the Pad's gives its replay (editor_video.js). The owner's "all yes", Dec
 * 22, to the video's mock ("FLIP: the same page, its pages turning in the
 * frame; one module"): DECISIONS.md, "The video, Flip's". Until then flip.js
 * made its own two files, at the Flip's own size, from the tap.
 *
 * ITS PAGES IN THE ORDER AND FOR THE TIME THE PLAYERS GIVE THEM: flip.js's
 * exportUnits says which page each beat shows (holds, a loop's rounds, Pages),
 * and exTurns how many times round (Loops, or as long as its song). A page that
 * draws itself is drawn to the moment, not to the beat: on a Flip of six pages
 * a second its line grew in six steps.
 *
 * EACH PAGE IS PAINTED ONCE, at the dots it is shown at (flip.js paintFilmPage),
 * its ink alone, and kept while there is room: under a whole song the same few
 * pages go round for minutes. */
(function () {
  'use strict';

  const ROOM = 64e6;   // bytes of layers: seven pages kept at 1080, none at the most dots there are

  window.SkriblFlipVideo = function (X) {
    const V = window.SkriblVideo;

    /* A Promise of the film, in `cv` at W by H; null with nothing to turn to. */
    async function film(cv, W, H, look) {
      const r = exRange(), units = frames.length > 1 ? exportUnits(r.from - 1, r.to - 1) : [];
      if (!units.length) return null;
      // ITS OWN LIST OF PAGES, and its own size: put away while it is made, it goes on, and a page taken out meanwhile is still the film's.
      const credit = await X.credit(), slot = 1000 / fps, end = units.length * exTurns() * slot, pages = frames.slice(), stays = _validUnder(), w = CW, h = CH;
      const under = (i) => (stays && i >= stays.from && i <= stays.to ? pages[stays.page] : null), draws = units.some((u) => frameDraw(pages[u.i]));
      // The beat each page began on: a page that draws itself starts again where its share drawn falls back.
      let first = 0;
      const began = units.map((u, j) => { if (j && (u.i !== units[j - 1].i || u.prog <= units[j - 1].prog)) first = j; return first; });
      const next = began.findIndex((b) => b > 0);

      // The page at a moment, and how much of it is drawn: null, all of it.
      function at(ms) {
        const beat = Math.max(0, Math.min(Math.round(end / slot) - 1, Math.floor(ms / slot + 1e-6))), j = beat % units.length, f = pages[units[j].i];
        if (!frameDraw(f)) return [units[j].i, null];
        // To the end of a frame, so its last shows it whole. AND TO THE THOUSANDTH OF A MILLISECOND, so a moment is the same
        // moment each time round: worked out as it came, the same frame of two loops stood a hair either side of a whole
        // millisecond (600.0000000000001 and 599.9999999999999), and a point recorded at exactly that millisecond was in
        // one loop's frame and not the other's (main, Dec 23 and 24: "the second loop differs ... first at frame 27").
        const gone = Math.round((ms - (beat - j + began[j]) * slot + 1000 / 30) * 1000) / 1000;
        return [units[j].i, Math.min(1, gone / window.SkriblHold.pageMs(f, fps))];
      }

      let k = 0, kept = new Map(), one = null, layers = null;
      const sheet = () => { const c = document.createElement('canvas'); c.width = Math.max(1, Math.round(w * k)); c.height = Math.max(1, Math.round(h * k)); const x = c.getContext('2d'); x.setTransform(c.width / w, 0, 0, c.height / h, 0, 0); return x; };
      const bin = (x) => { if (x) x.canvas.width = x.canvas.height = 0; };
      function empty() { kept.forEach(bin); kept.clear(); bin(one); if (layers) layers.forEach(bin); one = layers = null; }
      function page(i, prog) {
        if (prog == null && kept.has(i)) return kept.get(i);
        layers = layers || [sheet(), sheet()];
        let x = null;
        if (prog == null && (kept.size + 3) * w * h * k * k * 4 < ROOM) kept.set(i, x = sheet());
        else x = one = one || sheet();
        paintFilmPage(x, pages[i], under(i), prog, k, layers);
        return x;
      }

      return V.film(cv, W, H, look, {
        w: w, h: h, paper: bgColor, grain: bgGrain, end: end, held: credit ? X.hold : 0, credit: credit,
        done: (next > 0 ? next * slot : end) - 1,   // its first page, whole
        fps: draws || credit || look.name ? 0 : fps,
        dots: (n) => { k = n; empty(); },
        photo: drawPhoto,
        paint: (x, a, ms) => { const p = at(ms); x.drawImage(page(p[0], p[1]).canvas, a.x, a.y, w * a.k, h * a.k); },
        key: (ms) => at(ms).join(),
        drop: empty
      });
    }

    return V.page(Object.assign({}, X, { drawing: () => ({ width: CW, height: CH }), film: film, none: 'Add a page or two first' }));
  };
})();

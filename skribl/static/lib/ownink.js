/* A full screen in the drawing's own ink, on its own paper: the quiet player.
 *
 * THE OWNER, Jan 1, of a player made of the drawing: "The player needs to be signature"; of three
 * drawn as far as they would go: "they seem gimmicky, but I like the ideas"; and of this one, pressed
 * on a page of ten: "I like the quiet player." So when a drawing has the whole screen, what stands
 * round it is in its own ink, as deep or as pale as its paper needs to be read on, with no glass, no
 * fog and no light behind a word: no two are alike. The line is a plain one. Under a finger it opens
 * into the movement of the hand that drew it, and shuts again as the finger lifts.
 *
 * IT IS WORN OVER THE BAND THAT WAS THERE, AND DOES NOTHING OF ITS OWN. Every full screen already has
 * its band (the link page's, app.js; a post's, the Gallery's and the Library's, lib/fullbar.js; the
 * Pad's and Flip's, lib/watchfull.js), wired to its own player. This one reads that band and presses
 * it: what its Play says it does next, whether its Loop is lit, where its line is, which speeds it
 * has. So nothing was wired twice and nothing it could do is lost; and where this file never comes
 * (lib/immersive.js dress), the band is there as it was.
 *
 *   SkriblOwnInk.wear(wrap, bar, { exit, who, canvas, photo, pages }) -> { read, off }
 *     wrap    what has the screen;  bar  the band in it
 *     exit    the x in the corner, and `who` drew it, where a host says: worn too
 *     canvas  function returning the canvas that shows the drawing
 *     photo   function saying whether it is on a photo
 *     pages   function returning a Flip's pages, where its line does not say them itself
 *     bare    it stands on the page, under its drawing (lib/quietline.js): nothing to keep clear of, no focus taken, and a mouse that goes by opens nothing
 *     read()  what shows has changed (a play, a pause, the end): look at it again
 *
 * THE BAND'S LINE is found by what lib/replayline.js leaves on it: `_skScrub`, the scrubber (its points,
 * its length, its clock, how it is moved), and `_skHand`, what a finger drawn across the drawing calls.
 * Flip's editor has no such line and says both for itself (flip.js). ITS WORDS ARE READ WHERE THEY STAND
 * on the page, and its speeds pressed there, so a post carries nothing for this (a few bytes of it: every
 * page with a drawing on it has lib/replayline.js, and very few are ever opened on the whole screen).
 */
(function (global) {
  'use strict';
  const doc = global.document, still = global.matchMedia ? matchMedia('(prefers-reduced-motion: reduce)') : { matches: false };
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), dpr = () => Math.min(3, global.devicePixelRatio || 1);

  const pale = doc.createElement('canvas');      // (what is still to come, before it is put down pale: one sheet for every line there is)

  /* ---- color ------------------------------------------------------------------------------------ */
  const lin = (v) => (v /= 255) <= 0.04045 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4);
  const lum = (c) => 0.2126 * lin(c[0]) + 0.7152 * lin(c[1]) + 0.0722 * lin(c[2]);
  const reads = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); };
  const css = (c) => 'rgb(' + c.map(Math.round).join(' ') + ')';
  /* Any color a drawing may keep, over `under` where it is see-through (a brush's, water's). */
  let pot = null;
  function rgb(c, under) {
    pot = pot || doc.createElement('canvas').getContext('2d');
    pot.fillStyle = '#000'; pot.fillStyle = c || '#000';
    const s = pot.fillStyle, m = /^#(..)(..)(..)$/.exec(s), v = m ? m.slice(1).map((x) => parseInt(x, 16)) : (s.match(/[\d.]+/g) || [0, 0, 0]).map(Number);
    const a = m || v[3] == null ? 1 : v[3];
    return [0, 1, 2].map((k) => v[k] * a + (under || [255, 255, 255])[k] * (1 - a));
  }
  // OKLCH and back: a color made deeper or paler stays that color (WORKING-AGREEMENTS measures in WCAG, above, and never in this).
  function lch(c) {
    const r = lin(c[0]), g = lin(c[1]), b = lin(c[2]), l = Math.cbrt(0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b),
      m = Math.cbrt(0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b), s = Math.cbrt(0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b),
      A = 1.9779984951 * l - 2.428592205 * m + 0.4505937099 * s, B = 0.0259040371 * l + 0.7827717662 * m - 0.808675766 * s;
    return [0.2104542553 * l + 0.793617785 * m - 0.0040720468 * s, Math.hypot(A, B), Math.atan2(B, A)];
  }
  function back(L, C, h) {   // ...as strong a color as a screen has there
    for (let k = C; ; k -= 0.004) {
      const a = k * Math.cos(h), b = k * Math.sin(h), l = Math.pow(L + 0.3963377774 * a + 0.2158037573 * b, 3),
        m = Math.pow(L - 0.1055613458 * a - 0.0638541728 * b, 3), s = Math.pow(L - 0.0894841775 * a - 1.291485548 * b, 3),
        v = [4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s, -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s, -0.0041960863 * l - 0.7034186147 * m + 1.707614701 * s];
      if (k <= 0 || v.every((x) => x > -0.0005 && x < 1.0005)) return v.map((x) => { x = clamp(x, 0, 1); return 255 * (x <= 0.0031308 ? 12.92 * x : 1.055 * Math.pow(x, 1 / 2.4) - 0.055); });
    }
  }
  /* WHOSE INK. The drawing's commonest that can be read on its paper (4.8 to 1 on it bare, so 4.5 where a
   * drawing lies faint under its words), made a little deeper or paler if that is all it wants. A LITTLE:
   * a yellow taken down as far as white paper needs is mud, so then it is the next one; and where none will
   * do, the commonest one's color taken right down, or right up, as far as it has to go to be read. */
  const READS = 4.8, LITTLE = 0.15;
  function inkOn(paper, inks) {
    const light = lum(paper) > 0.18, step = light ? -0.01 : 0.01;
    for (const c of inks) {
      if (reads(c, paper) >= READS) return c;
      const [L, C, h] = lch(c);
      for (let d = step; Math.abs(d) <= LITTLE; d += step) { const v = back(clamp(L + d, 0, 1), C, h); if (reads(v, paper) >= READS) return v; }
    }
    const [, C, h] = lch(inks[0] || [31, 27, 46]);
    for (let L = light ? 0.27 : 0.94; L > 0 && L < 1; L += step) { const v = back(L, Math.min(C, 0.05), h); if (reads(v, paper) >= READS) return v; }
    return light ? [0, 0, 0] : [255, 255, 255];
  }

  /* ---- the hand's own movement, pulled out along the line ---------------------------------------- */
  /* Where the hand was at each moment, less where it had been on the whole around then; made even in size,
   * so a whisker is as plain as a great curve; thin where it was quick and thick where it was slow.
   * A LONG ONE IS NO THICKET: a stretch of the line has room for so many seconds of a hand (DENSE ms to a
   * px) and no more, so where more than that went by there it has those seconds out of the middle of it,
   * and runs on into the next stretch. Only those are worked out, so two hours cost what two minutes do. */
  const DENSE = 50, STEP = 10, SLOT = 44, PALE = 0.36, LONG = 3000;
  function even(v, r) {
    const n = v.length, c = new Float64Array(n + 1), o = new Float64Array(n);
    for (let i = 0; i < n; i++) c[i + 1] = c[i] + v[i];
    for (let i = 0; i < n; i++) { const a = Math.max(0, i - r), b = Math.min(n, i + r + 1); o[i] = (c[b] - c[a]) / (b - a); }
    return o;
  }
  function hand(P, t0, t1) {
    const n = Math.max(60, Math.round((t1 - t0) / STEP)), X = new Float64Array(n), Y = new Float64Array(n), up = new Float64Array(n), per = (t1 - t0) / (n - 1);
    let lo = 0, hi = P.length - 1;
    while (lo < hi - 1) { const m = (lo + hi) >> 1; if (P[m].playT <= t0) lo = m; else hi = m; }
    for (let i = 0, j = lo; i < n; i++) {      // (off a curve through a moment's neighbours: a small loop of a few points is round)
      const t = t0 + i * per;
      while (j < P.length - 2 && P[j + 1].playT < t) j++;
      const a = P[j], b = P[j + 1] || a, d = (b.playT - a.playT) || 1, u = clamp((t - a.playT) / d, 0, 1), z = !b.start && !a.start && P[j - 1] || a, y = !b.start && P[j + 2] && !P[j + 2].start ? P[j + 2] : b, q = u * u, c = q * u;
      const go = (k) => b.start ? a[k] + (b[k] - a[k]) * (q * (3 - 2 * u)) : (2 * c - 3 * q + 1) * a[k] + (c - 2 * q + u) * (b[k] - z[k]) / ((b.playT - z.playT) || 1) * d + (3 * q - 2 * c) * b[k] + (c - q) * (y[k] - a[k]) / ((y.playT - a.playT) || 1) * d;
      X[i] = go('x'); Y[i] = go('y'); up[i] = b.start ? 0.34 : 1;
    }
    const R = (ms) => Math.max(1, Math.round(ms / per)), mid = (v) => Float64Array.from(v).sort();
    const wave = (v) => {
      const s = even(even(v, R(38)), R(38)), about = even(s, R(820)), e = s.map((x, i) => x - about[i]), big = even(e.map(Math.abs), R(1900)), all = mid(big)[Math.floor(n * 0.8)] || 1;
      return e.map((x, i) => 1.7 * Math.tanh(x / (0.55 * big[i] + 0.45 * all + 1e-6) * 0.4));      // (a swing too wide for the line bends, and is never cut off)
    };
    const sp = even(X.map((_, i) => { const k = Math.min(n - 1, i + 1); return Math.hypot(X[k] - X[i], Y[k] - Y[i]); }), R(110)), top = mid(sp)[Math.floor(n * 0.9)] || 1;
    return { t0, per, n, x: wave(X), y: wave(Y), w: even(sp.map((s, i) => (1 - 0.62 * Math.min(1, s / top)) * (0.42 + 0.58 * up[i])), R(120)) };
  }
  const KS = ['x', 'y', 'w'];
  function pick(h, t, k) { const i = clamp((t - h.t0) / h.per, 0, h.n - 1), a = Math.floor(i), v = h[k]; return v[a] + (v[Math.min(h.n - 1, a + 1)] - v[a]) * (i - a); }
  /* ...laid along `W` px of line: [across, up or down, how thick], `r` of them to a px. */
  function laid(P, T, W) {
    const per = T / W, whole = per <= DENSE * 1.15, n = Math.max(1, Math.round(W / SLOT)), wide = W / n, edge = 0.22, hs = [];
    if (whole) hs.push(hand(P, 0, T));
    else for (let m = 0; m < n; m++) { const c = (m + 0.5) * wide * per, half = wide * DENSE * 0.75; hs.push(hand(P, Math.max(0, c - half), Math.min(T, c + half))); }
    const r = Math.round(clamp(Math.min(per, DENSE) / 9, 2, 6)), N = Math.round(W * r), o = new Float32Array(N * 3 + 3);
    for (let i = 0; i <= N; i++) {
      const x = i / r, e = Math.min(1, x / 16, (W - x) / 16);
      let v;
      if (whole) v = KS.map((k) => pick(hs[0], x * per, k));
      else {
        const s = x / wide, a = clamp(Math.floor(s), 0, n - 1), f = s - a, at = (m) => (m + 0.5) * wide * per + (x - (m + 0.5) * wide) * DENSE;
        const b = clamp(f > 1 - edge ? a + 1 : f < edge ? a - 1 : a, 0, n - 1), g = b === a ? 0 : f > 0.5 ? (f - 1 + edge) / (2 * edge) : 0.5 - f / (2 * edge), c = g * g * (3 - 2 * g);
        v = KS.map((k) => pick(hs[a], at(a), k) * (1 - c) + (c ? pick(hs[b], at(b), k) * c : 0));
      }
      o[i * 3] = v[0] * e; o[i * 3 + 1] = v[1] * e; o[i * 3 + 2] = v[2];
    }
    o.r = r;
    return o;
  }

  /* ---- marks: one pen for all of them, 2px as the line is; and under each the same in the paper's color, so a line of the drawing that runs there stops short of it ---- */
  const mark = (d, solid) => '<svg viewBox="0 0 24 24" aria-hidden="true"><g class="own-gap' + (solid ? ' so' : '') + '">' + d + '</g><g' + (solid ? ' class="so"' : '') + '>' + d + '</g></svg>';
  const SPEAKER = '<path d="M11 5.2 6.6 9H3.200v6h3.400l4.400 3.800Z"/>';
  const MARK = {
    again: mark('<path d="M3.600 12.600a8.400 8.400 0 1 0 2.700-6.700L3.600 8.400"/><path d="M3.600 3.700v4.700h4.700"/>'),
    loop: mark('<path d="M12 12c-2-2.700-4-4.100-6.100-4.100a4.100 4.100 0 1 0 0 8.200C8 16.100 10 14.700 12 12Zm0 0c2 2.700 4 4.100 6.100 4.100a4.100 4.100 0 0 0 0-8.200C16 7.900 14 9.300 12 12Z"/>'),
    play: mark('<path d="M7.200 4.700v14.600c0 .9 1 1.500 1.800 1l11.600-7.300c.7-.5.7-1.500 0-2L9 3.700c-.8-.5-1.800.1-1.800 1Z"/>', 1),
    pause: mark('<path d="M7.600 4.200h1.300c.7 0 1.200.5 1.200 1.200v13.200c0 .7-.5 1.200-1.200 1.200H7.600c-.7 0-1.200-.5-1.200-1.200V5.400c0-.7.5-1.200 1.200-1.200Zm7.500 0h1.300c.7 0 1.200.5 1.200 1.200v13.200c0 .7-.5 1.200-1.200 1.200h-1.300c-.7 0-1.200-.5-1.200-1.200V5.400c0-.7.5-1.200 1.200-1.200Z"/>', 1),
    sound: mark(SPEAKER + '<path d="M15.200 9a4.400 4.400 0 0 1 0 6M18.300 6.200a8.300 8.300 0 0 1 0 11.600"/>'),
    mute: mark(SPEAKER + '<path d="m15.600 9.600 4.800 4.800m0-4.800-4.800 4.800"/>'),
    out: mark('<path d="M5.500 5.500l13 13M18.500 5.500l-13 13"/>')
  };
  const CARET = '<svg viewBox="0 0 12 12" aria-hidden="true"><path d="M2.800 4.500 6 7.800l3.200-3.300"/></svg>';
  function make(tag, cls, host) { const e = doc.createElement(tag); e.className = cls; if (tag === 'button') e.type = 'button'; if (host) host.appendChild(e); return e; }
  const put = (e, name, v) => { if (e.getAttribute(name) !== v) e.setAttribute(name, v); };
  const write = (e, v) => { if (e._own !== v) { e._own = v; e.innerHTML = v; } };      // (a button whose mark is made again under a press gives no click: lib/fullbar.js)

  function wear(wrap, bar, o) {
    const RL = global.SkriblReplayLine;
    if (!RL || !bar) return null;
    const q = (s) => bar.querySelector(s), old = { play: q('.player-btn.primary'), again: q('[aria-label="Restart"]'), loop: q('[aria-label="Loop"], .rl-repeat'), mute: q('[aria-label="Mute"], [aria-label="Unmute"]') };
    const foot = make('div', 'own-foot'), line = make('div', 'own-track', foot), words = make('div', 'own-words', foot), at = make('span', 'own-at', foot), tx = at.appendChild(new Text()),
      picks = make('div', 'own-picks', foot), row = make('div', 'own-row', foot), again = make('button', 'own-again', row), go = make('button', 'own-go', row), loop = make('button', 'own-loop', row), more = make('div', 'own-more', foot), sound = make('button', 'own-sound', foot);
    at.setAttribute('aria-hidden', 'true');
    picks.hidden = more.hidden = true;
    picks.setAttribute('role', 'group'); picks.setAttribute('aria-label', 'Speed');
    again.innerHTML = MARK.again; again.setAttribute('aria-label', 'Restart');
    loop.innerHTML = MARK.loop; loop.setAttribute('aria-label', 'Loop');
    const x = o.exit, xWas = x && x.innerHTML;
    if (x) x.innerHTML = MARK.out;
    const had = !o.bare && (!doc.activeElement || doc.activeElement === doc.body || !wrap.contains(doc.activeElement) || bar.contains(doc.activeElement));
    bar.insertBefore(foot, bar.firstChild);      // (ahead of what it stands for: lib/signedname.js stands a name on the head of the first line it finds)
    bar.classList.add('own-on'); wrap.classList.add('own-ink');

    /* WHAT IS BEING WATCHED: the line's own (S), the words' own (W), and this one's line on top. */
    let S = null, W = null, unwear = () => {}, bed = null, strip = null, cv = null, g = null, gp = null;
    const S0 = { opened: 0, v: 0, want: 0, from: 0.5, held: false, mine: false, over: false, f: 0 };
    const playing = () => !!old.play && old.play.getAttribute('aria-label') === 'Pause';
    const pages = () => { const g = o.pages || S && S.o.pages, p = g && g(); return p && p.length > 1 ? p : null; };
    const pageAt = (f) => { const p = pages(); return p ? 'Page ' + (Math.min(p.length - 1, Math.floor(f * p.length + 1e-6)) + 1) + ' of ' + p.length : ''; };
    const total = () => S ? S.o.total() || 0 : 0, share = () => S ? clamp(S.o.frac() || 0, 0, 1) : 0;
    const turns = () => !!pages() && playing() && !S0.held;      // (while a Flip's pages turn it says how many there are: a number turning twelve times a second flickers)
    const round = () => turns() && total() < LONG;      // (...and where it goes round in a moment its line is all its pages, and nothing runs along it. One of 179 pages is fifteen seconds of film, and where it has got to is worth seeing: the owner, Jan 2)
    function find() {
      let s = null, h = null;
      const w = q('.replay-line, .flip-speeds');
      for (let e = bar.firstElementChild; e; e = e.nextElementSibling) if (e._skScrub) { s = e._skScrub; h = e._skHand; }
      if (w !== W) { W = w; say(); }
      if (s === S) return;
      unwear();
      S = s; seen = null; lay = null;
      if (bed) bed.remove();
      bed = make('div', 'own-line', line); bed.setAttribute('aria-label', 'Scrub');
      cv = make('canvas', 'own-hand', bed); cv.setAttribute('aria-hidden', 'true');
      if (!S) return;
      strip = RL.scrub(bed, {
        ...S.o,
        draw: () => true, shape: null, tip: pageAt,
        start: () => { begin(); S.o.start(); },
        end: () => { S.o.end(); lift(); }
      });
      /* WHAT WAS THE OLD LINE'S IS THIS ONE'S, FOR AS LONG AS IT IS WORN: to be painted, and to be moved by a finger drawn
       * across the drawing (whose three calls a line leaves on its bar: lib/replayline.js). */
      const paints = S.paint, was3 = h && { start: h.start, seek: h.seek, end: h.end };
      S.paint = kick;
      if (h) { strip.drag(make('i', ''), () => false); const mine = bed._skHand; h.start = mine.start; h.seek = mine.seek; h.end = mine.end; }
      unwear = () => { unwear = () => {}; s.paint = paints; if (h) Object.assign(h, was3); };
      if (global.SkriblScrub) SkriblScrub.attach(bed, { seek: (f) => { S.o.start(); S.o.seek(f); S.o.end(); kick(); }, frac: share });
      bed.addEventListener('pointerdown', (e) => { const r = bed.getBoundingClientRect(); S0.from = clamp((e.clientX - r.left) / (r.width || 1), 0, 1); S0.mine = true; }, true);
      let wait = 0;      // A MOUSE THAT RESTS ON IT OPENS IT, so a place can be aimed at; one on its way to a button does not
      bed.addEventListener('pointerenter', (e) => { if (e.pointerType === 'mouse' && !o.bare) wait = setTimeout(() => { const r = bed.getBoundingClientRect(); S0.over = true; if (!S0.held) S0.from = clamp((e.clientX - r.left) / (r.width || 1), 0, 1); S0.want = 1; kick(); }, 110); });
      bed.addEventListener('pointerleave', () => { clearTimeout(wait); S0.over = false; if (!S0.held) { S0.want = 0; kick(); } });
      size();
    }
    function begin() { if (!S0.mine) S0.from = share(); S0.held = true; S0.want = 1; wrap.classList.add('own-drag'); kick(); }      // (`mine`: a finger on the line itself, and not on the drawing)
    function lift() { S0.held = S0.mine = false; S0.from = share(); S0.want = S0.over ? 1 : 0; wrap.classList.remove('own-drag'); kick(); soon(); }

    /* ---- the colors: read off what is on the screen ---- */
    /* THE TOP AND THE FOOT, EACH BY ITSELF. What is under the words is nearly always the paper, and where
     * it is (or one flat color painted over it), they take the drawing's ink, and a gap in that color
     * round each letter keeps the drawing's own lines off them: crisp, and never seen on bare paper.
     * ON A PICTURE (a photo, or a painted sky) there is no one paper: they take the picture's own light, or
     * its own dark, whichever reads there; and a gap would be a smudge round every word, so only a word
     * that does not read on what is under it has one. What cannot be read (another site's picture) is
     * stood on as paper. */
    let inks = null, seen = null, small = null;
    function ground(e) { for (; e && e.nodeType === 1; e = e.parentElement) { const m = getComputedStyle(e).backgroundColor.match(/[\d.]+/g); if (m && (m.length < 4 || +m[3] > 0.5)) return [+m[0], +m[1], +m[2]]; } return [255, 255, 255]; }
    function inksOf(paper) {
      const P = points(), by = {};
      if (seen === P && inks) return inks;
      seen = P;
      const n = P.length, step = Math.max(1, Math.floor(n / 24000));
      for (let i = 1; i < n; i += step) { const a = P[i - 1], b = P[i]; if (!b.start && !b.erase && !b.rc && b.color) by[b.color] = (by[b.color] || 0) + Math.hypot(b.x - a.x, b.y - a.y); }
      return (inks = Object.keys(by).sort((a, b) => by[b] - by[a]).slice(0, 12).map((c) => rgb(c, paper)));
    }
    function points() { const p = pages(); return p ? p.slice(0, 12).flatMap((f) => f.strokes || []) : (S && S.o.points()) || []; }
    /* THE SCREEN AS IT IS PAINTED, small: every layer of it in its order, a ground, a sky (lib/evening.js lays one
     * over the whole screen), a photo, the drawing; each where it stands and fitted as the page fits it. */
    function shot() {
      const R = wrap.getBoundingClientRect(), k = 120 / (R.width || 1), c = doc.createElement('canvas'), base = ground(wrap), cvs = o.canvas && o.canvas();
      c.width = 120; c.height = Math.max(8, Math.round(R.height * k));
      const t = c.getContext('2d', { willReadFrequently: true });
      t.fillStyle = css(base); t.fillRect(0, 0, c.width, c.height);
      for (const e of wrap.querySelectorAll('div, canvas, img')) {
        const r = e.getBoundingClientRect(), x0 = (r.left - R.left) * k, y0 = (r.top - R.top) * k, w0 = r.width * k, h0 = r.height * k;
        if (w0 * h0 < 0.15 * c.width * c.height || e.closest('.player-bar, .fb-who, .db-end')) continue;
        const z = getComputedStyle(e);
        if (z.visibility === 'hidden') continue;
        t.globalAlpha = +z.opacity;
        if (!/, 0\)$|^transparent$/.test(z.backgroundColor)) { t.fillStyle = z.backgroundColor; t.fillRect(x0, y0, w0, h0); }
        const sky = /^linear-gradient\((rgb.*)\)$/.exec(z.backgroundImage);
        if (sky) {
          const all = sky[1].match(/rgba?\([^)]*\)( [\d.]+%)?/g), g0 = t.createLinearGradient(0, y0, 0, y0 + h0);
          all.forEach((v, i) => { const m = / ([\d.]+)%$/.exec(v); g0.addColorStop(m ? clamp(m[1] / 100, 0, 1) : i / (all.length - 1 || 1), v.replace(/ [\d.]+%$/, '')); });
          t.fillStyle = g0; t.fillRect(x0, y0, w0, h0);
        }
        const w = e.naturalWidth || e.width, h = e.naturalHeight || e.height;
        if (e.tagName === 'DIV' || !w || !h) continue;
        const f = z.objectFit === 'contain' ? Math.min(w0 / w, h0 / h) : z.objectFit === 'cover' ? Math.max(w0 / w, h0 / h) : 0, W2 = f ? w * f : w0, H2 = f ? h * f : h0;
        t.save(); t.beginPath(); t.rect(x0, y0, w0, h0); t.clip();
        if (e.tagName === 'IMG' && cvs) { const v = cvs.getBoundingClientRect(); t.beginPath(); t.rect((v.left - R.left) * k, (v.top - R.top) * k, v.width * k, v.height * k); t.clip(); }      // (a photo zoomed past the drawing's edge is cut at it)
        t.drawImage(e, x0 + (w0 - W2) / 2, y0 + (h0 - H2) / 2, W2, H2);
        t.restore();
      }
      return { photo: !!(o.photo && o.photo()), base, w: c.width, h: c.height, k, top: R.top, left: R.left, d: t.getImageData(0, 0, c.width, c.height).data };
    }
    const MED = (v) => v.sort((a, b) => a - b)[v.length >> 1];
    function cut(s, r) {      // the pixels under a box of the screen
      const a = clamp(Math.floor((r.left - s.left) * s.k), 0, s.w - 1), b = clamp(Math.floor((r.top - s.top) * s.k), 0, s.h - 1), c = clamp(Math.ceil((r.right - s.left) * s.k), a + 1, s.w), e = clamp(Math.ceil((r.bottom - s.top) * s.k), b + 1, s.h), v = [];
      for (let y = b; y < e; y++) for (let x1 = a; x1 < c; x1++) { const i = (y * s.w + x1) * 4; v.push([s.d[i], s.d[i + 1], s.d[i + 2]]); }
      return v;
    }
    const near = (a, b) => Math.max(Math.abs(a[0] - b[0]), Math.abs(a[1] - b[1]), Math.abs(a[2] - b[2])) < 22;
    function region(s, els, y0, y1) {
      const cols = [];
      for (let i = 0; i < 12; i++) { const v = cut(s, { left: s.left + s.w / s.k * i / 12, right: s.left + s.w / s.k * (i + 1) / 12, top: y0, bottom: y1 }); cols.push([0, 1, 2].map((k) => MED(v.map((c) => c[k])))); }
      const mid = [0, 1, 2].map((k) => MED(cols.map((c) => c[k]))), flat = !s.photo && cols.filter((c) => near(c, mid)).length >= 9, paper = flat && near(mid, s.base) ? s.base : mid;
      let ink, far = null;
      if (flat) ink = inkOn(paper, inksOf(paper));
      else {
        const all = []; for (let i = 0; i < s.d.length; i += 20) all.push([s.d[i], s.d[i + 1], s.d[i + 2]]);
        all.sort((a, b) => lum(a) - lum(b));
        const mean = (v) => v.reduce((t, c) => c.map((z, i) => t[i] + z / v.length), [0, 0, 0]), lo = lch(mean(all.slice(0, Math.max(1, all.length * 0.04 | 0)))), hi = lch(mean(all.slice(all.length * 0.955 | 0)));
        const A = back(Math.max(0.93, hi[0]), Math.min(hi[1], 0.075), hi[2]), B = back(Math.min(0.26, lo[0]), Math.min(lo[1], 0.06), lo[2]);
        ink = reads(A, mid) >= reads(B, mid) ? A : B; far = ink === A ? B : A;
      }
      // (Read of them all, and then written: one after the other, the page was worked out anew for each.)
      const gaps = els.map((e) => {
        if (!e || !e.getClientRects().length) return 0;
        let gap = o.bare ? 'transparent' : css(paper);
        if (far) {
          const r = e.getBoundingClientRect(), v = cut(s, r).map((c) => reads(ink, c)).sort((a, b) => a - b), t = (p) => v[Math.floor((v.length - 1) * p)];
          gap = t(0.5) >= (e.tagName === 'BUTTON' || e === line ? 3 : 4.5) && t(0.06) >= 3 ? 'transparent' : css(far);
        }
        return gap;
      });
      gaps.forEach((gap, i) => { if (gap) { const z = els[i].style; z.setProperty('--own-ink', css(ink)); z.setProperty('--own-gap', gap); z.setProperty('--own-on', css(paper)); } });
      return { ink, paper, picture: !!far };
    }
    let tones = null;
    function look() {
      if (!on || !wrap.isConnected) return;
      const R = wrap.getBoundingClientRect();
      if (!R.width) return;
      try { small = shot(); } catch (e) { const b = ground(wrap); small = { base: b, w: 1, h: 1, k: 1e-6, top: 0, left: 0, d: new Uint8ClampedArray([...b, 255]) }; }
      const y = line.getBoundingClientRect().top, kids = [line, words, at, picks, more, again, go, loop];
      const f = region(small, kids, Math.min(y, R.bottom - 20), R.bottom), h = region(small, [x, o.who, sound], R.top, R.top + 64);
      // Draw back, where a host raises it, is the one button that is a button: all ink, its words in the paper's color.
      wrap.style.setProperty('--own-ink', css(f.ink)); wrap.style.setProperty('--own-on', css(f.paper)); wrap.style.setProperty('--own-gap', f.picture ? 'transparent' : css(f.paper));
      tones = { foot: f, head: h };
      drew = '';
      paint();
    }
    let due = 0;
    function soon() { if (!due) due = requestAnimationFrame(() => { due = 0; look(); }); }

    /* ---- the line ---- */
    let lay = null, drew = '', LW = 0, LH = 0;
    function sheet(c, w, h) { const d = dpr(); c.width = Math.round(w * d); c.height = Math.round(h * d); const t = c.getContext('2d'); t.setTransform(d, 0, 0, d, 0, 0); return t; }
    function size() {
      const w = wrap.clientWidth;
      foot.classList.toggle('wide', w >= 700); wrap.classList.toggle('own-wide', w >= 700);
      if (!cv) return;
      LW = bed.clientWidth; LH = cv.clientHeight; lay = null; drew = '';
      if (!LW) return;
      g = sheet(cv, LW + 32, LH);
      room(); paint(); soon(); ahead();
    }
    /* TOO LITTLE ROOM FOR ALL THE WORDS (a narrow phone; a piece of many sittings, "Drawn in 14 hr 52 min over 11 months"): they go by
     * degrees, and the numbers stay: first "watching at", then "Drawn in", then over how long. Beside the time at its widest, which is the end's. */
    const LESS = ['short', 'shorter', 'shortest'];
    function room() {
      if (!S || o.bare) return;      // (its words there are not among what is said)
      foot.classList.remove(...LESS);
      const t = tx.data, all = foot.clientWidth - 2 * (foot.classList.contains('wide') ? 40 : 22);
      tx.data = pageAt(1) || clockAt(1);
      const wide = at.offsetWidth + 12;
      tx.data = t;
      for (const k of LESS) { if (words.scrollWidth + wide <= all) break; foot.classList.add(k); }
    }
    /* WORKED OUT ONCE FOR A WIDTH, AND BEFORE A FINGER ASKS FOR IT, in an idle moment: at the touch itself the line would
     * wait for it (a tenth of a second on a slow phone). */
    function hands() {
      if (lay) return lay;
      const p = pages(), sorted = (v) => v.filter((e) => !e.rc && isFinite(e.x) && isFinite(e.y));
      if (!p) { const P = sorted(S.o.points() || []); return P.length > 2 && total() > 0 ? (lay = laid(P, total(), LW)) : []; }
      const gapW = dash(p.length), w = (LW - gapW * (p.length - 1)) / p.length;
      return (lay = w < 12 ? [] : p.map((f) => {
        let T = 0, last = null;
        const P = sorted(f.strokes || []).map((e) => { if (last) T += clamp(e.t - last.t, 1, 650); last = e; return { x: e.x, y: e.y, start: e.start, playT: T }; });
        return P.length > 2 ? laid(P, Math.max(600, T), w) : null;
      }));
    }
    let idle = 0;
    function ahead() {
      if (lay || idle || !on || !S || !LW) return;
      const does = () => { idle = 0; if (on && S && LW) hands(); };
      idle = global.requestIdleCallback ? requestIdleCallback(does, { timeout: 1200 }) : setTimeout(does, 400);
    }
    const dash = (n) => LW / n > 9 ? 6 : LW / n > 4 ? 2 : 0;
    /* SHUT, A PLAIN LINE: whole behind you, pale ahead. OPENED, THE HAND'S: whole as far as it has come. It
     * opens from under the finger, outwards. What is still to come is laid whole on a sheet of its own and put
     * down pale, so it is one shade however it crosses itself. A break where a sitting ended (the artist came
     * back another day), and, opened, a dot of its new color where a line was given one. */
    function paint() {
      if (!g || !LW || !S) return;
      const k = clamp(S0.f, 0, 1), open = S0.opened, goes = round(), col = tones ? css(tones.foot.ink) : getComputedStyle(foot).color, gapCol = line.style.getPropertyValue('--own-gap') || 'transparent', p = pages(), n = p ? p.length : 0;
      const key = [Math.round(k * LW * dpr()), open, goes, open ? S0.from : 0, col, gapCol, n].join();
      if (key === drew) return;
      drew = key;
      const H = open ? hands() : null, m = LH / 2, big = foot.classList.contains('wide') ? 17 : 13.5, far = S0.from * LW,
        gw = n && dash(n), w = (LW - gw * (n - 1)) / n, here = Math.min(n - 1, Math.floor(k * n + 1e-6)), at1 = !n ? k * LW : goes ? LW : here * (w + gw) + w / 2;
      const part = (px) => { const v = clamp(open * 1.7 - Math.abs(px - far) / LW * 0.7, 0, 1); return v * v * (3 - 2 * v); };
      if (!gp || pale.width !== cv.width || pale.height !== cv.height) gp = sheet(pale, LW + 32, LH);
      for (const t of [g, gp]) { t.clearRect(0, 0, LW + 32, LH); t.save(); t.translate(16, m); t.lineCap = t.lineJoin = 'round'; }
      const none = () => [0, 0, 0.5], flat = open < 0.004;
      // (The paper's own color under it, a little wider, so that the drawing's lines stop short of it. All of a line's is laid before any of the line: a page's at a time it covered the pages before it.)
      function under(a, b, get) {
        if (b - a < 0.2 || gapCol === 'transparent') return;
        g.strokeStyle = gapCol; g.lineWidth = flat ? 9 : 8; g.beginPath(); g.moveTo(a, 0);
        if (flat) g.lineTo(b, 0); else for (let px = a; px <= b; px += 0.5) { const u = get(px), v = part(px); g.lineTo(px + u[0] * v, u[1] * v); }
        g.stroke();
      }
      function run(a, b, get, r, ahead) {
        if (b - a < 0.2) return;
        const thin = ahead ? 0.85 : 1, t = ahead ? gp : g;
        t.strokeStyle = col;
        if (flat) { t.lineWidth = 2; t.beginPath(); t.moveTo(a, 0); t.lineTo(b, 0); t.stroke(); return; }
        let was = null, w0 = -1, c = 0;      // (pieces of one thickness go down together)
        t.beginPath();
        for (let px = a; ; px += 1 / r) {
          const X = Math.min(px, b), u = get(X), v = part(X), e = [X + u[0] * v, u[1] * v], wide = Math.round(Math.max(0.7, 2 + ((0.95 + 2.15 * u[2]) * thin - 2) * v) * 5) / 5;
          if (was) { if (wide !== w0) { if (c) t.stroke(); t.lineWidth = w0 = wide; t.beginPath(); t.moveTo(was[0], was[1]); c = 0; } t.lineTo(e[0], e[1]); c++; }
          was = e;
          if (X >= b) break;
        }
        if (c) t.stroke();
      }
      const down = () => { gp.restore(); g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = PALE; g.drawImage(pale, 0, 0); g.restore(); };
      let dot = [at1, 0];
      if (gw) {      // (so many pages that there is no room between two are one line, as a drawing's is)
        const each = (does) => { for (let i = 0; i < n; i++) { const a = i * (w + gw), L = H && H[i]; does(a, a + w, L ? (px) => { const j = clamp(Math.round((px - a) * L.r), 0, Math.round(w * L.r)) * 3; return [L[j] * big * 0.5, L[j + 1] * big * 0.8, L[j + 2]]; } : none, L ? L.r : 2, !goes && i > here); } };
        each(under); each(run); down();
      } else {
        const L = H && H.r ? H : null, r = L ? L.r : 2, get = L ? (px) => { const j = clamp(Math.round(px * r), 0, Math.round(LW * r)) * 3; return [L[j] * big * 0.74, L[j + 1] * big, L[j + 2]]; } : none;
        const cuts = ((S.o.sittings && S.o.sittings()) || []).map((v) => v * LW), to = (a, b, ahead) => { let c = a; for (const e of cuts.concat(Infinity)) { const end = Math.min(b, e - 3); if (end > c) { under(c, end, get); run(c, end, get, r, ahead); } c = Math.max(c, e + 3); if (e > b) break; } };
        to(at1, LW, true); down(); to(0, at1, false);
        const u = get(at1), v = part(at1);
        dot = [at1 + u[0] * v, u[1] * v];
        if (open > 0.5 && strip && strip.moments) for (const e of strip.moments()) { const z = get(e.f * LW); g.globalAlpha = e.f < k ? 1 : 0.55; g.fillStyle = gapCol; g.beginPath(); g.arc(e.f * LW + z[0], z[1], 5.5, 0, 7); g.fill(); g.fillStyle = e.c; g.beginPath(); g.arc(e.f * LW + z[0], z[1], 3.5, 0, 7); g.fill(); g.globalAlpha = 1; }
      }
      if (!goes) {
        const r = 5.5 + 2 * open;
        if (gapCol !== 'transparent') { g.fillStyle = gapCol; g.beginPath(); g.arc(dot[0], dot[1], r + 3.5, 0, 7); g.fill(); }
        g.fillStyle = col; g.beginPath(); g.arc(dot[0], dot[1], r, 0, 7); g.fill();
      }
      g.restore();
    }

    /* ---- the words, and the marks ---- */
    /* THEY ARE READ WHERE THEY STAND: off the line's own (lib/replayline.js), or Flip's row of speeds. And what is picked
     * here is pressed there. What a song does is said once the speeds are open, so they are opened. */
    const lit = (b) => b.getAttribute('aria-pressed') === 'true' || b.classList.contains('on');      // (Flip's row says it so)
    function told() {
      const v = (s) => { const e = W.querySelector(s); return e && !e.hidden ? e : null; }, all = (s) => [...W.querySelectorAll(s)].filter((b) => !b.hidden), rates = all('[data-r], [data-rate]'), sp = v('.rl-speed'), on = rates.find(lit), made = v('.rl-drawn');
      return { made: made && !pages() ? made.innerHTML : '', time: !!sp && !v('.rl-at'), speed: sp ? sp.firstElementChild.textContent : on ? on.textContent : '', skips: !!v('.rl-skip'), rates, songs: v('.rl-song') ? all('[data-s]') : [] };
    }
    const sum = (s) => [s.made, s.time, s.speed, s.skips].join('|');
    function say() {
      if (!W) { words.textContent = ''; return; }
      const s = told();
      words.innerHTML = s.made + (s.time ? '' : '<span class="own-w">watching at </span>') + '<button type="button" class="own-speed" aria-expanded="false"></button>';
      const b = words.lastElementChild;
      b.innerHTML = '<span></span>' + CARET; b.firstChild.textContent = s.speed;
      b.addEventListener('click', (e) => speeds(picks.hidden, !e.detail));
      said = sum(s);
      room();
    }
    let said = '';
    function fresh() { if (W && picks.hidden && sum(told()) !== said) { say(); soon(); } }
    const theirs = (open) => { const e = W.querySelector('.rl-speed'); if (e && (e.getAttribute('aria-expanded') === 'true') !== open) e.click(); };
    function speeds(open, key) {
      if (!W) return;
      theirs(open);
      if (open) {
        const s = told(), one = (b, k, v) => '<button type="button" data-' + k + '="' + v + '" aria-pressed="' + lit(b) + '">' + b.textContent + '</button>';
        picks.innerHTML = s.rates.map((b) => one(b, 'r', b.dataset.r || b.dataset.rate)).join('');
        more.innerHTML = (s.songs.length ? '<span aria-hidden="true">Song</span>' + s.songs.map((b) => one(b, 's', b.dataset.s)).join('') : '') + (s.skips ? '<em>Long pauses skipped</em>' : '');
      }
      picks.hidden = !open; more.hidden = !open || !more.innerHTML;
      foot.classList.toggle('picking', open);
      const b = words.querySelector('.own-speed');
      if (b) b.setAttribute('aria-expanded', String(open));
      if (open && key) { const e = picks.querySelector('[aria-pressed="true"]'); if (e) e.focus({ preventScroll: true }); }
      if (open) soon();
    }
    // One press picks and shuts, a speed or what the song does.
    foot.addEventListener('click', (e) => {
      const b = e.target.closest('.own-picks button, .own-more button');
      if (!b) return;
      W.querySelector(b.dataset.s ? '[data-s="' + b.dataset.s + '"]' : '[data-r="' + b.dataset.r + '"], [data-rate="' + b.dataset.r + '"]').click();
      speeds(false); say(); soon();
      if (!e.detail) { const s = words.querySelector('.own-speed'); if (s) s.focus({ preventScroll: true }); }
    });
    // (Ahead of the full screen's own Escape, and wherever the keys are: a Safari leaves them where they were when a button is pressed, which is nowhere.)
    const esc = (e) => { if (e.key === 'Escape' && !picks.hidden) { e.preventDefault(); e.stopPropagation(); speeds(false); const s = words.querySelector('.own-speed'); if (s) s.focus({ preventScroll: true }); } };
    global.addEventListener('keydown', esc, true);
    const away = (e) => { if (!picks.hidden && !(e.target.closest && e.target.closest('.own-picks, .own-more, .own-speed'))) speeds(false); };
    doc.addEventListener('pointerdown', away, true);

    go.addEventListener('click', () => { if (old.play) old.play.click(); kick(); });
    again.addEventListener('click', () => {
      if (old.again) old.again.click();
      else if (S) { S.o.start(); S.o.seek(0); S.o.end(); if (!playing() && old.play) old.play.click(); }
      kick();
    });
    loop.addEventListener('click', () => { if (old.loop) old.loop.click(); });
    sound.addEventListener('click', () => { if (old.mute) old.mute.click(); });

    const clockAt = (f) => { const m = S.o.map && S.o.map(); return RL.clock(m ? m(f * total()) : f * total()); };
    function time(f) {
      if (!S) return;
      const t = turns() ? pages().length + ' pages' : pageAt(f) || clockAt(f);
      if (tx.data !== t) tx.data = t;      // (into the words that are there, as the clock over a finger is: lib/replayline.js say)
    }
    let was = null;
    function sync() {
      if (!on) return;
      find();
      const now = playing();
      write(go, now ? MARK.pause : MARK.play); put(go, 'aria-label', now ? 'Pause' : 'Play');
      if (loop.hidden !== !old.loop) loop.hidden = !old.loop;
      if (old.loop) put(loop, 'aria-pressed', old.loop.getAttribute('aria-pressed') || 'false');
      const silent = !old.mute || old.mute.hidden, label = old.mute && old.mute.getAttribute('aria-label') || 'Mute';
      if (sound.hidden !== silent) { sound.hidden = silent; soon(); }
      write(sound, label === 'Unmute' ? MARK.mute : MARK.sound); put(sound, 'aria-label', label); put(sound, 'aria-pressed', String(label === 'Unmute'));
      if (now !== was) { was = now; soon(); }
      fresh(); kick(); ahead();
    }

    /* ---- what moves ---- */
    /* IT GATHERS, GOES AND SETTLES: a spring with no bounce in it. Under Reduce Motion it is there, or it is not. */
    let raf = 0, last = 0;
    function kick() { if (!raf && on) { last = 0; raf = requestAnimationFrame(frame); } }
    function frame(now) {
      raf = 0;
      if (!on) return;
      const dt = last ? Math.min(34, now - last) : 16; last = now;      // (a frame that was long is two frames' travel and no more: it never jumps to catch up)
      let goesOn = playing() || S0.held;
      if (S0.opened !== S0.want || S0.v) {
        if (still.matches) { S0.opened = S0.want; S0.v = 0; }
        else for (let i = 0, w = S0.want ? 19 : 15, h = dt / 4000; i < 4; i++) { S0.v += (w * w * (S0.want - S0.opened) - 2 * w * S0.v) * h; S0.opened += S0.v * h; }
        if (Math.abs(S0.opened - S0.want) < 0.003 && Math.abs(S0.v) < 0.05) { S0.opened = S0.want; S0.v = 0; }
        goesOn = true;
      }
      S0.f = share();
      paint(); time(S0.f);
      if (bed && global.SkriblScrub) SkriblScrub.sync(bed, S0.f);
      if (goesOn) { last = now; raf = requestAnimationFrame(frame); }
    }

    let on = true;
    const mo = new MutationObserver((all) => { if (all.some((m) => !foot.contains(m.target))) sync(); });      // (never to itself: what it writes would call for it again, for ever)
    mo.observe(bar, { attributes: true, subtree: true, childList: true, attributeFilter: ['aria-label', 'aria-pressed', 'hidden'] });
    /* WHILE A SKY OR A TIDE GOES OVER THE SCREEN (a drawing's words coming that way: lib/signedname.js) what stands round it
     * steps aside, and is there again in what has come (whose own words are another line, so it is read again: fresh, above). */
    const mw = new MutationObserver((all) => {
      if (all.every((m) => foot.contains(m.target) || m.type === 'attributes' && m.target === wrap)) return;
      const going = !!wrap.querySelector('.is-way');
      if (going !== wrap.classList.contains('own-way')) wrap.classList.toggle('own-way', going);
    });
    mw.observe(wrap, { childList: true, subtree: true, attributes: true, attributeFilter: ['class'] });
    const ro = new ResizeObserver(size);
    ro.observe(wrap);
    sync(); size(); look();
    if (had) { try { go.focus({ preventScroll: true }); } catch (e) { /* not to be had */ } }

    const me = {
      read: () => { sync(); soon(); },
      /* The screen is being left: everything as it was, and nothing of this goes on. */
      off: () => {
        on = false;
        mo.disconnect(); mw.disconnect(); ro.disconnect();
        cancelAnimationFrame(raf); cancelAnimationFrame(due);
        if (idle) (global.cancelIdleCallback || clearTimeout)(idle);
        doc.removeEventListener('pointerdown', away, true); global.removeEventListener('keydown', esc, true);
        unwear();
        const mine = foot.contains(doc.activeElement);
        foot.remove();
        if (cv) cv.width = cv.height = 0;
        if (x) { x.innerHTML = xWas; }
        bar.classList.remove('own-on'); wrap.classList.remove('own-ink', 'own-wide', 'own-drag', 'own-way');
        for (const e of [wrap, x, o.who]) if (e) for (const k of ['--own-ink', '--own-gap', '--own-on']) e.style.removeProperty(k);
        return mine;
      },
      // For a suite, off the foot (`_skOwn`): what it chose, how far the line is open, and whether the hand's movement is worked out.
      state: () => ({ open: S0.opened, ready: !!lay, tones })
    };
    foot._skOwn = me;
    return me;
  }

  global.SkriblOwnInk = { wear, inkOn, reads };
})(window);

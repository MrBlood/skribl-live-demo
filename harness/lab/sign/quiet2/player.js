/* THE QUIET PLAYER, drawn to be pressed: a drawing on the whole screen, and everything round it in that drawing's own ink on its own paper.
 *
 *   Quiet(el, post, o) -> { play, pause, show(share), open(0..1), wake, ... }      `el` is filled; `post` is one of TEN (ten.js); `o.onExit`, `o.at`
 *
 * It wears what is the site's own where it can: lib/tappause.js (a finger on the drawing), lib/chromefade.js (stepping back) and lib/scrubkeys.js (the keys)
 * are the live files, as they are. */
(function (global) {
  'use strict';
  const doc = document, clamp = (v, a, b) => Math.max(a, Math.min(b, v)), dpr = () => Math.min(3, global.devicePixelRatio || 1), still = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
  const RATES = [.25, .5, 1, 2, 4, 8, 16], said = (r) => r === .25 ? '¼×' : r === .5 ? '½×' : (r < 10 ? Math.round(r * 10) / 10 : Math.round(r)) + '×';

  /* ---- color: which ink, and is it deep or pale enough to read there ---- */
  const hex = (c) => { const m = /^#?([0-9a-f]{6})/i.exec(c), n = parseInt(m ? m[1] : '000000', 16); return [n >> 16, n >> 8 & 255, n & 255]; };
  const lin = (v) => (v /= 255) <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4, lum = (c) => .2126 * lin(c[0]) + .7152 * lin(c[1]) + .0722 * lin(c[2]);
  const reads = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + .05) / (Math.min(x, y) + .05); };
  const rgb = (c, a) => `rgb(${c.map(Math.round).join(' ')}${a == null ? '' : ' / ' + a})`;
  function lch(c) {
    const [r, g, b] = c.map(lin), l = Math.cbrt(.4122214708 * r + .5363325363 * g + .0514459929 * b), m = Math.cbrt(.2119034982 * r + .6806995451 * g + .1073969566 * b), s = Math.cbrt(.0883024619 * r + .2817188376 * g + .6299787005 * b);
    const A = 1.9779984951 * l - 2.428592205 * m + .4505937099 * s, B = .0259040371 * l + .7827717662 * m - .808675766 * s; return [.2104542553 * l + .793617785 * m - .0040720468 * s, Math.hypot(A, B), Math.atan2(B, A)];
  }
  function back(L, C, h) {      // ...and to what a screen has, its color as strong as fits
    for (let k = C; ; k -= .004) {
      const a = k * Math.cos(h), b = k * Math.sin(h), l = (L + .3963377774 * a + .2158037573 * b) ** 3, m = (L - .1055613458 * a - .0638541728 * b) ** 3, s = (L - .0894841775 * a - 1.291485548 * b) ** 3;
      const v = [4.0767416621 * l - 3.3077115913 * m + .2309699292 * s, -1.2684380046 * l + 2.6097574011 * m - .3413193965 * s, -.0041960863 * l - .7034186147 * m + 1.707614701 * s];
      if (k <= 0 || v.every((x) => x > -.0005 && x < 1.0005)) return [v.map((x) => { x = clamp(x, 0, 1); return 255 * (x <= .0031308 ? 12.92 * x : 1.055 * x ** (1 / 2.4) - .055); }), Math.max(0, k)];
    }
  }
  /* THE INK. The drawing's commonest that reads on its paper (4.5 to 1), made a little deeper or paler if that is all it wants; where it would have to go
   * so far that the color went out of it, the next; and where none will do, the first one's color taken right down, or right up. */
  function ink(paper, inks) {
    const dark = lum(paper) > .18, q = (c) => reads(c, paper);
    for (const c of inks) {
      if (q(c) >= 4.5) return c;
      const [L, C, h] = lch(c);
      for (let d = .01; d <= .15; d += .01) { const [v, k] = back(clamp(L + (dark ? -d : d), 0, 1), C, h); if (q(v) >= 4.5) { if (k > C * .62) return v; break; } }
    }
    const [, C, h] = lch(inks[0] || [31, 27, 46]); return back(dark ? .27 : .94, Math.min(C, .05), h)[0];
  }

  /* ---- time ------------------------------------------------------------- */
  const clock = (ms) => { const s = Math.floor(ms / 1000 + .001), h = Math.floor(s / 3600), m = Math.floor(s / 60) % 60; return (h ? h + ':' + String(m).padStart(2, '0') : m) + ':' + String(s % 60).padStart(2, '0'); };
  const long = (ms) => { const s = Math.round(ms / 1000), m = Math.round(ms / 60000); return s < 60 ? Math.max(1, s) + ' sec' : m < 60 ? m + ' min' : Math.floor(m / 60) + ' hr' + (m % 60 ? ' ' + m % 60 + ' min' : ''); };

  /* ---- the hand's own movement, pulled out along the line ---------------- */
  /* How far each moment swings from the line and how thick it is there: where the hand was, less where it had been on the whole around then; made even in
   * size, so a whisker is as plain as a great curve; thin where it was quick and thick where it was slow. A LONG ONE IS NOT A THICKET: what a stretch of the
   * line has room for is some seconds of a hand (DENSE of them to a px), so where more went by than that, each stretch has those seconds out of the middle of
   * it, and runs on into the next. */
  const PALE = .36, DENSE = 50, STEP = 10;
  function even(v, r) { const c = new Float64Array(v.length + 1), o = new Float64Array(v.length); for (let i = 0; i < v.length; i++) c[i + 1] = c[i] + v[i]; for (let i = 0; i < v.length; i++) { const a = Math.max(0, i - r), b = Math.min(v.length, i + r + 1); o[i] = (c[b] - c[a]) / (b - a); } return o; }
  function hand(P, T) {
    const n = Math.max(240, Math.round(T / STEP)), X = new Float64Array(n), Y = new Float64Array(n), up = new Float64Array(n); let j = 0;
    for (let i = 0; i < n; i++) {
      const t = i / (n - 1) * T; while (j < P.length - 2 && P[j + 1].q < t) j++; const a = P[j], b = P[j + 1] || a, d = (b.q - a.q) || 1, u = clamp((t - a.q) / d, 0, 1), z = !b.s && !a.s && P[j - 1] || a, y = !b.s && P[j + 2] && !P[j + 2].s ? P[j + 2] : b;
      const go = (k) => { const m = (b[k] - z[k]) / ((b.q - z.q) || 1) * d, w = (y[k] - a[k]) / ((y.q - a.q) || 1) * d, q = u * u, c = q * u; return b.s ? a[k] + (b[k] - a[k]) * (q * (3 - 2 * u)) : (2 * c - 3 * q + 1) * a[k] + (c - 2 * q + u) * m + (3 * q - 2 * c) * b[k] + (c - q) * w; };
      X[i] = go('x'); Y[i] = go('y'); up[i] = b.s ? .34 : 1;
    }
    const k = 1 / (T / n), R = (ms) => Math.max(1, Math.round(ms * k)), wave = (v) => { const s = even(even(v, R(38)), R(38)), mid = even(s, R(820)), e = s.map((x, i) => x - mid[i]), big = even(e.map(Math.abs), R(1900)), all = Array.from(big).sort((a, b) => a - b)[Math.floor(n * .8)] || 1; return e.map((x, i) => 1.7 * Math.tanh(x / (.55 * big[i] + .45 * all + 1e-6) * .4)); };      // (a swing too wide for the line bends, and is never cut off)
    const sp = even(X.map((_, i) => Math.hypot(X[Math.min(n - 1, i + 1)] - X[i], Y[Math.min(n - 1, i + 1)] - Y[i])), R(110)), top = Array.from(sp).sort((a, b) => a - b)[Math.floor(n * .9)] || 1;
    return { n, T, x: wave(X), y: wave(Y), w: even(sp.map((s, i) => (1 - .62 * Math.min(1, s / top)) * (.42 + .58 * up[i])), R(120)) };
  }
  /* ...laid along `W` px: [across, up or down, how thick], `r` of them to a px, as many as make a small loop round. */
  function laid(h, W) {
    const per = h.T / W, r = Math.round(clamp(Math.min(per, DENSE) / 9, 2, 6)), n = Math.round(W * r), o = new Float32Array(n * 3 + 3), slot = 44, KS = ['x', 'y', 'w'], pick = (t, k) => { const i = clamp(t / h.T * (h.n - 1), 0, h.n - 1), a = Math.floor(i), f = i - a; return h[k][a] + ((h[k][Math.min(h.n - 1, a + 1)]) - h[k][a]) * f; };
    for (let i = 0; i <= n; i++) {
      const x = i / r, e = Math.min(1, x / 16, (W - x) / 16); let v;
      if (per <= DENSE * 1.15) v = KS.map((k) => pick(x * per, k));
      else { const s = x / slot, a = Math.floor(s), f = s - a, at = (m) => clamp((m + .5) * slot * per + (x - (m + .5) * slot) * DENSE, 0, h.T), edge = .22, g = f > 1 - edge ? (f - 1 + edge) / (2 * edge) : f < edge ? .5 - f / (2 * edge) : 0, m = f > 1 - edge ? a + 1 : a - 1, c = g * g * (3 - 2 * g); v = KS.map((k) => pick(at(a), k) * (1 - c) + (c ? pick(at(m), k) * c : 0)); }
      o[i * 3] = v[0] * e; o[i * 3 + 1] = v[1] * e; o[i * 3 + 2] = v[2];
    }
    o.r = r; return o;
  }

  /* ---- marks: one pen for all of them, and each keeps the drawing's lines off itself ---- */
  const mark = (d, solid) => `<svg viewBox="0 0 24 24" aria-hidden="true"><g class="gap${solid ? ' so' : ''}">${d}</g><g class="${solid ? 'so' : ''}">${d}</g></svg>`;
  const MARK = {
    again: mark('<path d="M3.600 12.600a8.400 8.400 0 1 0 2.700-6.700L3.600 8.400"/><path d="M3.600 3.700v4.700h4.700"/>'),
    loop: mark('<path d="M12 12c-2-2.700-4-4.100-6.100-4.100a4.100 4.100 0 1 0 0 8.200C8 16.100 10 14.700 12 12Zm0 0c2 2.700 4 4.100 6.100 4.100a4.100 4.100 0 0 0 0-8.200C16 7.900 14 9.300 12 12Z"/>'),
    play: mark('<path d="M7.200 4.700v14.600c0 .9 1 1.500 1.800 1l11.600-7.300c.7-.5.7-1.500 0-2L9 3.700c-.8-.5-1.800.1-1.800 1Z"/>', 1),
    pause: mark('<path d="M7.600 4.200h1.300c.7 0 1.200.5 1.200 1.200v13.200c0 .7-.5 1.200-1.200 1.200H7.600c-.7 0-1.200-.5-1.200-1.200V5.400c0-.7.5-1.200 1.200-1.200Zm7.500 0h1.300c.7 0 1.200.5 1.200 1.200v13.200c0 .7-.5 1.200-1.200 1.200h-1.300c-.7 0-1.200-.5-1.200-1.200V5.400c0-.7.5-1.200 1.200-1.200Z"/>', 1),
    sound: mark('<path d="M11 5.200 6.600 9H3.200v6h3.400l4.400 3.800Z"/><path d="M15.200 9a4.400 4.400 0 0 1 0 6M18.300 6.200a8.300 8.300 0 0 1 0 11.600"/>'),
    mute: mark('<path d="M11 5.200 6.600 9H3.200v6h3.400l4.400 3.800Z"/><path d="m15.600 9.600 4.800 4.800m0-4.800-4.800 4.800"/>'),
    out: mark('<path d="M5.500 5.500l13 13M18.500 5.500l-13 13"/>'),
    pen: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 15.500 15.700 4.800a2 2 0 0 1 2.800 0l.7.7a2 2 0 0 1 0 2.800L8.500 19l-4.300.8Z"/><path d="M4.500 22c2.500-1.300 4.500.8 7-.2s4-1 6.500 0" /></svg>'
  };
  const SHELL = `<canvas class="art" aria-hidden="true"></canvas>
<div class="top side"><div class="who"><b></b><span></span></div><div class="ways"><button class="snd" type="button" hidden></button><button class="out" type="button" aria-label="Leave the whole screen">${MARK.out}</button></div></div>
<div class="foot"><div class="line" aria-label="Where you are in the drawing"><canvas aria-hidden="true"></canvas></div>
<div class="say side"><span class="at"></span><span class="words"></span></div>
<div class="picks side" role="group" aria-label="Speed" hidden></div>
<div class="row side"><button class="again" type="button" aria-label="From the start">${MARK.again}</button><button class="go" type="button"></button><button class="loop" type="button" aria-label="Again and again">${MARK.loop}</button><button class="back" type="button" tabindex="-1">${MARK.pen}<span>Draw back</span></button></div>
<div class="songs side" hidden></div></div><output class="over" aria-hidden="true"></output>`;

  function Quiet(el, post, o) {
    o = o || {}; el.classList.add('quiet'); el.innerHTML = SHELL; const $ = (q) => el.querySelector(q), pages = post.pages, flip = !!pages;
    /* Every point with when it was drawn (t) and when it is shown (q: a stop longer than CAP is that long and no longer). A Flip is its pages, each at once. */
    const CAP = 650, P = [], all = flip ? pages : [post.strokes]; let drawn = 0, T = 0;
    all.forEach((list, g) => list.forEach((s) => { let t0 = -1; for (let i = 0; i < s.p.length; i += 4) { const t = s.p[i + 3], was = P[P.length - 1]; if (was && was.g === g) { const d = Math.max(0, t - was.raw); drawn += d; T += Math.min(d, CAP); } P.push({ x: s.p[i], y: s.p[i + 1], w: s.p[i + 2], c: s.c, s: i === 0, raw: t, d: drawn, q: T, g }); t0 = t; } }));
    const play = flip ? pages.length * 1000 / post.fps : T, H = flip ? pages.map((_, g) => { const p = P.filter((x) => x.g === g), a = p[0].q; return hand(p.map((x) => ({ ...x, q: x.q - a })), Math.max(600, p[p.length - 1].q - a)); }) : hand(P, T);
    const skips = !flip && drawn - T >= drawn / 10 && drawn - T >= 1000, FIT = Math.max(1, play / 30000);
    /* The paper and the ink. */
    const paper = hex(post.paper), by = {}; P.forEach((p, i) => { if (!p.s) by[p.c] = (by[p.c] || 0) + Math.hypot(p.x - P[i - 1].x, p.y - P[i - 1].y); });
    const inks = Object.keys(by).sort((a, b) => by[b] - by[a]).map(hex); let deep = ink(paper, inks), photo = null, small = null;
    function wear() { el.style.setProperty('--ink', rgb(deep)); el.style.setProperty('--paper', rgb(paper)); el.style.setProperty('--on', rgb(paper)); }
    wear();
    if (post.photo) { photo = new Image(); photo.onload = () => { small = doc.createElement('canvas'); small.width = 90; small.height = Math.round(90 * post.h / post.w); const g = small.getContext('2d', { willReadFrequently: true }); g.drawImage(photo, 0, 0, small.width, small.height); S.size(); }; photo.src = post.photo; }
    /* On a photograph there is no one paper: what stands on it is the photograph's own light, or its own dark, whichever reads at its foot, and each word
     * keeps the picture off itself in the color that is right there. */
    function fromPhoto() {
      const g = small.getContext('2d'), px = g.getImageData(0, 0, small.width, small.height).data, v = []; for (let i = 0; i < px.length; i += 4) v.push([px[i], px[i + 1], px[i + 2]]); v.sort((a, b) => lum(a) - lum(b));
      const mean = (a) => a.reduce((s, c) => c.map((x, i) => s[i] + x / a.length), [0, 0, 0]), lo = mean(v.slice(0, v.length * .04 | 0)), hi = mean(v.slice(v.length * .955 | 0)), foot = mid(0, .8, 1, .2), pale = lch(hi), low = lch(lo), A = back(Math.max(.93, pale[0]), Math.min(pale[1], .075), pale[2])[0], B = back(Math.min(.26, low[0]), Math.min(low[1], .06), low[2])[0];
      deep = reads(A, foot) >= reads(B, foot) ? A : B; far = deep === A ? B : A; el.style.setProperty('--ink', rgb(deep)); el.style.setProperty('--on', rgb(foot));
    }
    function cut(x, y, w, h) { const a = clamp(Math.round(x * small.width), 0, small.width - 1), b = clamp(Math.round(y * small.height), 0, small.height - 1), c = Math.max(1, Math.min(small.width - a, Math.round(w * small.width))), d = Math.max(1, Math.min(small.height - b, Math.round(h * small.height))); return small.getContext('2d').getImageData(a, b, c, d).data; }
    function mid(x, y, w, h) { const px = cut(x, y, w, h), v = [[], [], []]; for (let i = 0; i < px.length; i += 4) for (let k = 0; k < 3; k++) v[k].push(px[i + k]); return v.map((q) => q.sort((m, n) => m - n)[q.length >> 1]); }
    /* A GAP ONLY WHERE IT IS WANTED. On one plain paper it is always there and never seen. On a photograph it would be a smudge round every word, so a word that
     * reads on what is under it, and is still plain on the brightest of it, has none; one that does not is kept off by the photograph's own dark, or its light. */
    let far = null;
    function gapAt(x, y, w, h, need) { if (y > 1 || y + h < 0) return 'transparent'; const px = cut(x, y, w, h), r = []; for (let i = 0; i < px.length; i += 4) r.push(reads(deep, [px[i], px[i + 1], px[i + 2]])); r.sort((a, b) => a - b); const at = (q) => r[Math.floor((r.length - 1) * q)]; return at(.5) >= (need || 4.5) && at(.06) >= 3 ? 'transparent' : rgb(far); }
    function gaps() { if (!small || !fit) return; const R = el.getBoundingClientRect(); el.querySelectorAll('.who, .top button, .at, .words, .picks, .row button, .songs, .over').forEach((n) => { const r = n.getBoundingClientRect(); if (r.width) n.style.setProperty('--paper', gapAt((r.left - R.left - fit.x) / fit.w, (r.top - R.top - fit.y) / fit.h, r.width / fit.w, r.height / fit.h, n.matches('button') ? 3 : 4.5)); }); }

    /* ---- what is on the screen ---- */
    const art = $('.art'), lineEl = $('.line'), cv = $('.line canvas'), S = { el, post, t: 0, playing: false, loop: false, choice: !flip && T > 60000 ? 'fit' : 1, opened: 0, v: 0, want: 0, from: .5, held: false, over: false }; let gA, gL, gF, fv = doc.createElement('canvas'), fit, shown = 0, page = -1, W = 0, LW = 0, LH = 64, lay = null, lastAt = '', raf = 0, was = 0;
    const rate = () => S.choice === 'fit' ? FIT : S.choice, share = () => clamp(S.t / play, 0, 1);
    $('.who b').textContent = post.name; $('.who span').textContent = post.by;
    function sheet(c, w, h) { const d = dpr(); c.width = Math.round(w * d); c.height = Math.round(h * d); const g = c.getContext('2d'); g.setTransform(d, 0, 0, d, 0, 0); return g; }
    S.size = function () {
      const w = el.clientWidth, h = el.clientHeight; if (!w || !h) return; el.classList.toggle('wide', w >= 700); gA = sheet(art, w, h); const k = Math.min(w / post.w, h / post.h); fit = { k, w: post.w * k, h: post.h * k, x: (w - post.w * k) / 2, y: (h - post.h * k) / 2 };
      LW = lineEl.clientWidth; LH = lineEl.clientHeight; gL = sheet(cv, LW + 32, LH); gF = sheet(fv, LW + 32, LH); lay = flip ? null : laid(H, LW); shown = 0; page = -1; drew = ''; W = w; if (small) try { fromPhoto(); } catch (_) { small = null; deep = [255, 246, 226]; far = [20, 16, 30]; wear(); } words(); S.show(true); gaps();
    };
    function pen(list, from, to) {      // the ink, as the Pad lays it: round, and as wide as the hand pressed
      gA.save(); gA.beginPath(); gA.rect(fit.x, fit.y, fit.w, fit.h); gA.clip(); gA.lineCap = gA.lineJoin = 'round'; const k = fit.k;
      for (let i = from; i < to; i++) { const p = list[i], x = p.x * k + fit.x, y = p.y * k + fit.y; if (p.s) { gA.fillStyle = p.c; gA.beginPath(); gA.arc(x, y, Math.max(.35, p.w * k / 2), 0, 7); gA.fill(); continue; } const a = list[i - 1]; gA.strokeStyle = p.c; gA.lineWidth = Math.max(.7, (p.w + a.w) / 2 * k); gA.beginPath(); gA.moveTo(a.x * k + fit.x, a.y * k + fit.y); gA.lineTo(x, y); gA.stroke(); }
      gA.restore();
    }
    const upto = (q) => { let a = 0, b = P.length; while (a < b) { const m = (a + b) >> 1; if (P[m].q <= q) a = m + 1; else b = m; } return a; };
    function ground() { gA.clearRect(0, 0, el.clientWidth, el.clientHeight); if (photo && photo.complete && photo.naturalWidth) gA.drawImage(photo, fit.x, fit.y, fit.w, fit.h); }
    function picture() {
      if (flip) { const n = Math.min(pages.length - 1, Math.floor(share() * pages.length)); if (n === page) return; page = n; ground(); pen(P, P.findIndex((p) => p.g === n), P.length - [...P].reverse().findIndex((p) => p.g === n)); return; }
      const m = upto(S.t); if (m < shown || !shown) { ground(); shown = 0; } if (m > shown) { pen(P, shown, m); shown = m; }
    }
    /* THE LINE. Shut, a plain one: whole behind you, faint ahead. Opened, the hand's own movement, whole as far as it has come. It opens from under the finger. */
    let drew = '';
    function line() {
      const now = [Math.round(share() * LW * dpr()), S.opened, round() ? 1 : 0, S.opened ? S.from : 0, String(deep), LW].join(); if (now === drew) return; drew = now;
      const g = gL, m = LH / 2, k = share(), big = el.classList.contains('wide') ? 17 : 13.5, far = S.from * LW, open = (x) => { const o = clamp(S.opened * 1.7 - Math.abs(x - far) / LW * .7, 0, 1); return o * o * (3 - 2 * o); };
      g.clearRect(0, 0, LW + 32, LH); gF.clearRect(0, 0, LW + 32, LH); gF.save(); gF.translate(16, m); gF.lineCap = gF.lineJoin = 'round'; g.save(); g.translate(16, m); g.lineCap = 'round'; g.lineJoin = 'round'; const deepest = rgb(deep), gapOf = small ? gapAt(.06, clamp((lineEl.getBoundingClientRect().top - el.getBoundingClientRect().top + m - fit.y) / fit.h - .012, 0, .97), .88, .024, 3) : rgb(paper);
      const at = k * LW; let dot = [at, 0], res = 2;
      function run(a, b, get, alpha, thin) {      // from a to b px, shut or open as it is there
        if (b - a < .2) return; const plain = S.opened < .004;
        for (const under of [1, 0]) {
          const g = under || alpha === 1 ? gL : gF; g.strokeStyle = under ? gapOf : deepest;
          if (plain) { g.lineWidth = under ? 9 : 2; g.beginPath(); g.moveTo(a, 0); g.lineTo(b, 0); g.stroke(); continue; }
          if (under) { g.lineWidth = 8; g.beginPath(); for (let x = a; x <= b; x += .5) { const [u, v] = get(x), q = open(x); x === a ? g.moveTo(x + u * q, v * q) : g.lineTo(x + u * q, v * q); } g.stroke(); continue; }
          const d = 1 / res; let px = null, w0 = -1, n = 0; g.beginPath();
          for (let x = a; ; x += d) { const X = Math.min(x, b), [u, v, w] = get(X), q = open(X), p = [X + u * q, v * q], wide = Math.round(Math.max(.7, 2 + ((.95 + 2.15 * w) * thin - 2) * q) * 5) / 5; if (px) { if (wide !== w0) { if (n) g.stroke(); g.lineWidth = w0 = wide; g.beginPath(); g.moveTo(px[0], px[1]); n = 0; } g.lineTo(p[0], p[1]); n++; } px = p; if (X >= b) break; }
          if (n) g.stroke();
        }
      }
      const down = () => { gF.restore(); g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = PALE; g.drawImage(fv, 0, 0); g.restore(); };
      if (flip) {      // a dash to a page; opened, each page's own hand
        const n = pages.length, gp = 6, w = (LW - gp * (n - 1)) / n;
        for (let i = 0; i < n; i++) { const a = i * (w + gp), L = (H[i].at = H[i].at && H[i].wide === w ? H[i].at : laid(H[i], w)), now = round() || i < k * n - .001 || (i === 0 && !k); H[i].wide = w; res = L.r; run(a, a + w, (x) => { const j = clamp(Math.round((x - a) * res), 0, Math.round(w * res)) * 3; return [L[j] * big * .5, L[j + 1] * big * .8, L[j + 2]]; }, now ? 1 : PALE, now ? 1 : .85); }
        down(); const i = Math.min(n - 1, Math.floor(k * n)); dot = [i * (w + gp) + w / 2, 0];
      } else {
        res = lay.r; const get = (x) => { const j = clamp(Math.round(x * res), 0, Math.round(LW * res)) * 3; return [lay[j] * big * .74, lay[j + 1] * big, lay[j + 2]]; };
        run(at, LW, get, PALE, .85); down(); run(0, at, get, 1, 1); const [u, v] = get(at), q = open(at); dot = [at + u * q, v * q];
      }
      g.globalAlpha = 1; if (round()) { g.restore(); return; } const r = 5.5 + 2 * S.opened; g.fillStyle = gapOf; g.beginPath(); g.arc(dot[0], dot[1], r + 3.5, 0, 7); g.fill(); g.fillStyle = deepest; g.beginPath(); g.arc(dot[0], dot[1], r, 0, 7); g.fill(); g.restore(); S.dot = [dot[0] + 16, dot[1] + m];
    }
    const artists = () => flip ? 0 : S.t >= T - .5 ? drawn : (() => { const i = clamp(upto(S.t), 1, P.length - 1), a = P[i - 1], b = P[i]; return a.d + (b.d - a.d) * clamp((S.t - a.q) / ((b.q - a.q) || 1), 0, 1); })();
    const here = () => flip ? (round() ? pages.length + ' pages' : 'Page ' + (Math.min(pages.length - 1, Math.floor(share() * pages.length)) + 1) + ' of ' + pages.length) : clock(artists());
    const round = () => flip && S.playing && !S.held;
    S.show = function () { if (!gA) return; picture(); line(); const a = here(); if (a !== lastAt) { $('.at').textContent = lastAt = a; lineEl.setAttribute('aria-valuetext', a); } global.SkriblScrub && SkriblScrub.sync(lineEl, share()); };

    /* ---- words, and the buttons ---- */
    function words() {
      const r = rate(), made = flip ? '' : `${post.wrote ? 'Written' : 'Drawn'} in <b>${long(drawn)}</b><i> · </i>`, sp = S.choice === 'fit' ? 'Fit · ' + said(r) : said(r);
      $('.words').innerHTML = `${made}<span class="w">watching at </span><button class="sp" type="button" aria-expanded="false" aria-label="Speed, ${sp}">${sp}<svg viewBox="0 0 12 12" aria-hidden="true"><path d="M2.800 4.500 6 7.800l3.200-3.300"/></svg></button>`; el.classList.remove('short'); if (el.clientWidth && $('.words').scrollWidth + $('.at').offsetWidth + 12 > $('.say').clientWidth) el.classList.add('short'); $('.sp').onclick = (e) => speeds($('.picks').hidden, !e.detail);
      $('.picks').innerHTML = RATES.concat(flip ? [] : 'fit').map((v) => `<button type="button" data-r="${v}" aria-pressed="${v === S.choice}">${v === 'fit' ? 'Fit' : said(v).replace('×', '')}</button>`).join('');
      $('.songs').innerHTML = (post.song ? '<span>Song</span><button type="button" aria-pressed="true">With the drawing</button><button type="button" aria-pressed="false">Normal speed</button>' : '') + (skips ? '<em>Long pauses are skipped</em>' : '');
      $('.songs').querySelectorAll('button').forEach((b) => b.onclick = () => { $('.songs').querySelectorAll('button').forEach((x) => x.setAttribute('aria-pressed', x === b)); S.wake(); });
    }
    function speeds(on, key) { $('.picks').hidden = !on; $('.songs').hidden = !on || !$('.songs').innerHTML; el.classList.toggle('picking', on); const b = $('.sp'); b && b.setAttribute('aria-expanded', on); if (on) { const x = key && $('.picks [aria-pressed=true]'); x && x.focus({ preventScroll: true }); gaps(); } S.wake(); }
    $('.picks').onclick = (e) => { const b = e.target.closest('button'); if (!b) return; S.choice = b.dataset.r === 'fit' ? 'fit' : +b.dataset.r; words(); speeds(false); if (!e.detail) $('.sp').focus({ preventScroll: true }); gaps(); };
    el.addEventListener('pointerdown', (e) => { if (!$('.picks').hidden && !e.target.closest('.picks, .songs, .sp')) { speeds(false); } }, true);
    function face() {
      const end = S.t >= play - .5 && !S.playing; $('.go').innerHTML = S.playing ? MARK.pause : MARK.play; $('.go').setAttribute('aria-label', S.playing ? 'Pause' : 'Play'); $('.loop').setAttribute('aria-pressed', S.loop); el.classList.toggle('ended', end); $('.back').tabIndex = end ? 0 : -1;
      if (post.song) { $('.snd').hidden = false; $('.snd').innerHTML = S.sound ? MARK.sound : MARK.mute; $('.snd').setAttribute('aria-label', S.sound ? 'Mute' : 'Unmute'); }
    }
    S.play = () => { if (S.t >= play - .5) { S.t = 0; shown = 0; } S.playing = true; face(); fade && fade.poke(); tune(); go(); };
    S.pause = () => { S.playing = false; face(); fade && fade.poke(); tune(); };
    S.toggle = () => S.playing ? S.pause() : S.play(); S.wake = () => fade && fade.poke();
    $('.go').onclick = S.toggle; $('.again').onclick = () => { S.t = 0; shown = 0; S.show(); S.play(); }; $('.loop').onclick = () => { S.loop = !S.loop; face(); }; $('.out').onclick = () => o.onExit && o.onExit(); $('.snd').onclick = () => { S.sound = !S.sound; face(); tune(); }; $('.back').onclick = () => o.onBack ? o.onBack() : S.say && S.say();
    art.addEventListener('click', S.toggle);

    /* ---- the finger: on the line, and on the drawing ---- */
    const over = $('.over'), LIFT = 56, FINE = [[110, .25], [48, .5]];
    function begin(f) { S.held = true; S.from = f == null ? share() : f; S.want = 1; el.classList.add('drag'); go(); }
    function end() { S.held = false; S.want = S.over ? 1 : 0; S.from = share(); el.classList.remove('drag'); if (S.t >= play - .5 && !S.loop) S.playing = false; face(); S.wake(); tune(); go(); }
    function to(f, e, fine, fast) { S.t = clamp(f, 0, 1) * play; S.show(); face(); over.textContent = here() + (fine < 1 ? '  fine ' + said(fine).replace('×', '') : '') + (fast ? '  ' + said(fast) : ''); const R = el.getBoundingClientRect(), L = lineEl.getBoundingClientRect(), foot = e && e.pointerType !== 'mouse' ? e.clientY - LIFT - R.top : L.top - R.top + 4, x = L.left - R.left + share() * LW, half = over.offsetWidth / 2; over.style.transform = `translate(${clamp(x - half, 10, W - half * 2 - 10)}px, ${Math.max(62, foot - 26)}px)`; if (small) gaps(); }
    S.drag = null;
    lineEl.addEventListener('pointerdown', (e) => { if (e.button > 0 || S.drag) return; try { lineEl.setPointerCapture(e.pointerId); } catch (_) {} e.preventDefault(); const r = lineEl.getBoundingClientRect(), f = clamp((e.clientX - r.left) / r.width, 0, 1); S.drag = { id: e.pointerId, x: e.clientX, f }; begin(f); to(f, e, 1); });
    lineEl.addEventListener('pointermove', (e) => { const d = S.drag; if (!d || e.pointerId !== d.id) return; const r = lineEl.getBoundingClientRect(), up = r.top - e.clientY; let fine = 1; FINE.forEach((p) => { if (fine === 1 && up > p[0]) fine = p[1]; }); d.f = clamp(d.f + (e.clientX - d.x) / r.width * fine, 0, 1); d.x = e.clientX; to(d.f, e, fine); });
    const lift = (e) => { if (S.drag && e.pointerId === S.drag.id) { S.drag = null; end(); } }; lineEl.addEventListener('pointerup', lift); lineEl.addEventListener('pointercancel', lift);
    let hov = 0; lineEl.addEventListener('pointerenter', (e) => { if (e.pointerType !== 'mouse') return; hov = setTimeout(() => { const r = lineEl.getBoundingClientRect(); S.over = true; S.from = clamp((e.clientX - r.left) / r.width, 0, 1); S.want = 1; go(); }, 110); }); lineEl.addEventListener('pointerleave', () => { clearTimeout(hov); S.over = false; if (!S.held) { S.want = 0; go(); } });
    global.SkriblScrub && SkriblScrub.attach(lineEl, { seek: (f) => { S.t = f * play; S.show(); face(); S.wake(); }, frac: share });
    global.SkriblTapPause && SkriblTapPause.scratch(art, { on: () => true, total: () => play, frac: share, start: () => begin(), seek: (f, r, e) => to(f, e, 1, r), end });

    /* ---- a song, where there is one: made here, a pluck at a time ---- */
    let ac = null, gain = null, next = 0;
    function tune() { if (!post.song) return; const on = S.sound && S.playing && !S.held; if (on && !ac) { const A = global.AudioContext || global.webkitAudioContext; if (!A) return; ac = new A(); gain = ac.createGain(); gain.connect(ac.destination); } if (!ac) return; ac.resume && ac.resume(); gain.gain.cancelScheduledValues(ac.currentTime); gain.gain.setTargetAtTime(on ? .5 : 0, ac.currentTime, .03); next = -1; }
    function plucks() { if (!post.song || !ac || !S.sound || !S.playing || S.held) return; const k = Math.floor(S.t / 430); if (k === next) return; next = k; const n = post.song[k % post.song.length], f = 440 * 2 ** ((n - 69) / 12), t = ac.currentTime; [[1, .3], [2, .1]].forEach(([m, v]) => { const a = ac.createOscillator(), g = ac.createGain(); a.frequency.value = f * m; g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(v, t + .006); g.gain.exponentialRampToValueAtTime(.0008, t + 1.5); a.connect(g); g.connect(gain); a.start(t); a.stop(t + 1.6); }); }

    /* ---- going on ---- */
    function go() { if (!raf) { was = 0; raf = requestAnimationFrame(frame); } }
    function frame(now) {
      raf = 0; const dt = was ? Math.min(60, now - was) : 16; was = now; let more = false;
      if (S.opened !== S.want || S.v) { const w = S.want ? 19 : 15, h = dt / 4000; if (still()) { S.opened = S.want; S.v = 0; } else for (let i = 0; i < 4; i++) { S.v += (w * w * (S.want - S.opened) - 2 * w * S.v) * h; S.opened += S.v * h; } if (Math.abs(S.opened - S.want) < .003 && Math.abs(S.v) < .05) { S.opened = S.want; S.v = 0; } more = true; }
      if (S.playing && !S.held) { S.t = Math.min(play, S.t + dt * rate()); more = true; plucks(); if (S.t >= play) { if (flip || S.loop) { S.t = flip || !S.rest ? (flip ? 0 : play) : 0; if (!flip) { S.rest = S.rest || now; if (now - S.rest > 1300) { S.rest = 0; S.t = 0; shown = 0; } } } if (!flip && !S.loop || flip && !S.loop && ++S.turns >= 6) { S.playing = false; S.t = play; S.turns = 0; face(); S.wake(); tune(); } } }
      S.show(); if (more) raf = requestAnimationFrame(frame);
    }
    S.turns = 0; if (flip) S.loop = false;
    const fade = o.calm === false || !global.SkriblChromeFade ? null : SkriblChromeFade.attach(el, { tapWakes: true, awake: () => (!S.playing && S.t < play) || S.held || !$('.picks').hidden }); S.fade = fade;
    S.start = () => { fade && fade.start(); }; S.stop = () => { S.playing = false; face(); fade && fade.stop(); tune(); if (raf) cancelAnimationFrame(raf); raf = 0; };
    /* Gone for good: nothing of it goes on, and its canvases give their room back. */
    S.end = () => { S.stop(); ro.disconnect(); clearTimeout(hov); ac && ac.close && ac.close().catch(() => {}); ac = null; art.width = art.height = cv.width = cv.height = fv.width = fv.height = 0; gA = gL = gF = null; };
    S.hold = (f, open) => { S.playing = false; S.t = f * play; S.want = S.opened = open || 0; S.v = 0; S.from = f; shown = 0; face(); S.show(); gaps(); };
    const ro = new ResizeObserver(() => S.size()); ro.observe(el); face(); words(); S.size(); S.info = { drawn, play, T, points: P.length, deep: () => deep, paper, reads: () => reads(deep, paper) };
    return S;
  }
  global.Quiet = Quiet; global.QuietColor = { ink, reads, hex, lch, back, lum };
})(window);

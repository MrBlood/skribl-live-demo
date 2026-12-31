/* A FLOWER OF INKS, on one canvas. Round it is the hue, out from its heart is how strong, and a stroke beside it goes from light to dark. Each petal is a dab of the brush, drawn on the real Pad.
 *   const f = Flower(canvas, { w, h, x, y, R, dark, petals, from: [x, y], hex, kind: 'petals' | 'dots', on: (hex, done) => {} });  f.open(); f.shut(); f.draw(now); */
(function () {
  'use strict';
  const TAU = Math.PI * 2, clamp = (v, a, b) => Math.max(a, Math.min(b, v)), mix = (a, b, t) => a + (b - a) * t;
  /* ---- Colour: OKLab, where an even step looks like one ---- */
  const lin = (c) => c <= .04045 ? c / 12.92 : ((c + .055) / 1.055) ** 2.4, gam = (c) => c <= .0031308 ? 12.92 * c : 1.055 * c ** (1 / 2.4) - .055;
  function lab(r, g, b) { r = lin(r); g = lin(g); b = lin(b); const l = Math.cbrt(.4122214708 * r + .5363325363 * g + .0514459929 * b), m = Math.cbrt(.2119034982 * r + .6806995451 * g + .1073969566 * b), s = Math.cbrt(.0883024619 * r + .2817188376 * g + .6299787005 * b); return [.2104542553 * l + .793617785 * m - .0040720468 * s, 1.9779984951 * l - 2.428592205 * m + .4505937099 * s, .0259040371 * l + .7827717662 * m - .808675766 * s]; }
  function rgb(L, a, b) { const l = (L + .3963377774 * a + .2158037573 * b) ** 3, m = (L - .1055613458 * a - .0638541728 * b) ** 3, s = (L - .0894841775 * a - 1.291485548 * b) ** 3; return [4.0767416621 * l - 3.3077115913 * m + .2309699292 * s, -1.2684380046 * l + 2.6097574011 * m - .3413193965 * s, -.0041960863 * l - .7034186147 * m + 1.707614701 * s].map((v) => clamp(gam(Math.max(0, v)), 0, 1)); }
  const hexOf = (v) => '#' + v.map((x) => Math.round(255 * x).toString(16).padStart(2, '0')).join(''), rgbOf = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16) / 255);
  // The purest of every hue a screen has: round the edge of its cube, by OKLab's own angle.
  const PURE = (() => { const q = []; for (let i = 0; i < 720; i++) { const t = i / 120, k = Math.floor(t), f = t - k, c = [[1, f, 0], [1 - f, 1, 0], [0, 1, f], [0, 1 - f, 1], [f, 0, 1], [1, 0, 1 - f]][k], [L, a, b] = lab(...c); q.push([(Math.atan2(b, a) + TAU) % TAU, L, Math.hypot(a, b)]); } return q.sort((a, b) => a[0] - b[0]); })();
  function pure(h) { h = ((h % TAU) + TAU) % TAU; let a = 0, b = PURE.length - 1; if (h <= PURE[0][0] || h >= PURE[b][0]) { const p = PURE[b], q = PURE[0], w = q[0] + TAU - p[0], t = ((h - p[0] + TAU) % TAU) / w; return [mix(p[1], q[1], t), mix(p[2], q[2], t)]; } while (b - a > 1) { const m = (a + b) >> 1; if (PURE[m][0] <= h) a = m; else b = m; } const p = PURE[a], q = PURE[b], t = (h - p[0]) / (q[0] - p[0]); return [mix(p[1], q[1], t), mix(p[2], q[2], t)]; }
  // An ink is not a lamp: a screen's own greens and blue-greens glare, so at rest they are a little deeper than it can go. (degrees: how much of its light)
  const INK = [[0, .97], [29, .95], [50, .98], [70, 1], [100, 1], [116, .97], [130, .86], [146, .76], [165, .76], [185, .77], [205, .84], [230, .95], [255, 1], [295, 1], [328, .93], [345, .96], [360, .97]];
  function ink(h) { const d = (((h % TAU) + TAU) % TAU) * 360 / TAU; for (let i = 1; i < INK.length; i++) if (d <= INK[i][0]) { const [a, x] = INK[i - 1], [b, y] = INK[i], t = (d - a) / (b - a); return mix(x, y, t * t * (3 - 2 * t)); } return .97; }
  /* hue, how strong (0 white .. 1), tone (1 all the light there is, 0 as ink, -1 black) */
  const part = (h, s) => { const [Lc] = pure(h), a = (1 - ink(h)) * s, b = (1 - Lc) * s + .02; return a / (a + b); };      // (how much of the way up is its own light, before it begins to pale)
  function colour(h, s, tone) { const [Lc, Cc] = pure(h), k = 1 - (1 - ink(h)) * s, q = part(h, s), up = Math.max(0, tone), v = tone < 0 ? k * (1 + tone) : up < q ? mix(k, 1, up / q) : 1, w = up > q ? (up - q) / (1 - q) : 0, L = mix(v * (1 - (1 - Lc) * s), 1, w), C = v * Cc * s * (1 - w); return hexOf(rgb(L, C * Math.cos(h), C * Math.sin(h))); }
  function read(hex) { const [L, a, b] = lab(...rgbOf(hex)), C = Math.hypot(a, b), h = (Math.atan2(b, a) + TAU) % TAU; if (C < .012) return { h: 5.1, s: 0, tone: L - 1 }; const [Lc, Cc] = pure(h), s = clamp(C / (L * Cc + C * (1 - Lc)), 0, 1), v = C / (Cc * s), k = 1 - (1 - ink(h)) * s; return { h, s, tone: clamp(v >= k ? (k >= .999 ? 0 : part(h, s) * (v - k) / (1 - k)) : v / k - 1, -1, 1) }; }
  const lum = (hex) => { const v = rgbOf(hex).map(lin); return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]; };

  function Flower(cv, o) {
    const g = cv.getContext('2d'), P = (o.petals || []).map((p) => ({ w: p.w, path: new Path2D(p.d) })), dots = o.kind === 'dots', R = o.R, now = () => performance.now();
    // rings, from the outside in: how many, where a petal begins and ends, how strong its ink is
    const RINGS = o.rings || (dots ? [{ n: 20, at: .87, r: .135, s: .96 }, { n: 14, at: .6, r: .13, s: .62 }, { n: 8, at: .335, r: .118, s: .27 }] : [{ n: 18, a: .3, z: 1, s: .97, w: 1.12 }, { n: 14, a: .2, z: .735, s: .62, w: 1.06 }, { n: 10, a: .1, z: .47, s: .27, w: 1.04 }]);
    const petals = []; RINGS.forEach((r, i) => { for (let j = 0; j < r.n; j++) petals.push({ i, j, r, h: (j + (i % 2 ? .5 : 0)) / r.n * TAU, k: (j * 5 + i * 3) % Math.max(1, P.length), lean: Math.sin(j * 12.9 + i * 78.2) * .012, long: 1 }); petals.push({ ...petals.find((p) => p.i === i), again: true }); });
    const st = Object.assign({ h: 5.1, s: 1, tone: 0 }, read(o.hex)), TURN = o.turn == null ? -Math.PI / 2 - 1.92 : o.turn;      // (yellow at the top)
    let at = null, hover = null, lit = 0, shown = 0, knob = st.tone, opened = 0, shutting = 0, raf = 0, hex = o.hex, press = 0, pressT = 0;
    const ground = () => o.ground || (o.dark ? '#18142a' : '#f3f0ff'), back = (x) => 1 + 2.2 * (x - 1) ** 3 + 1.2 * (x - 1) ** 2, out = (x) => 1 - (1 - x) ** 3;
    const edge = (c, own) => { const l = lum(c), a = o.dark ? clamp((.05 - l) / .05, 0, 1) * .3 : own ? clamp((l - .7) / .2, 0, 1) * .3 : 0; return a > .01 ? o.dark ? `rgba(255,255,255,${a.toFixed(3)})` : `rgba(74,52,160,${a.toFixed(3)})` : null; };
    const strengthAt = (d) => { const q = RINGS.slice().reverse(), c = q.map((r) => dots ? r.at : (r.a + r.z) / 2 + (r.z - r.a) * .2), s = q.map((r) => r.s); d /= R; if (d <= .12) return 0; if (d <= c[0]) return mix(0, s[0], (d - .12) / (c[0] - .12)); for (let i = 1; i < c.length; i++) if (d <= c[i]) return mix(s[i - 1], s[i], (d - c[i - 1]) / (c[i] - c[i - 1])); return mix(s[s.length - 1], 1, clamp((d - c[c.length - 1]) / (1 - c[c.length - 1]), 0, 1)); };
    const ARC = o.arc || { r: R + 33, a: -.86, z: .86 };
    const say = (done) => { hex = colour(st.h, st.s, st.tone); o.on && o.on(hex, done); ask(); };
    const seen = (v) => clamp(v, -.62, .56), toneY = () => (1 - knob) / 2;      // (the flower never goes out, nor quite to white: what a petal shows is what it gives) ... 0 at the light end
    function ask() { if (!raf) raf = requestAnimationFrame((t) => { raf = 0; draw(t); }); }
    function draw(t) {
      const dpr = cv.width / o.w, e = shutting ? (t - shutting) : (t - opened); let busy = false;
      g.setTransform(dpr, 0, 0, dpr, 0, 0); g.clearRect(0, 0, o.w, o.h); g.lineJoin = 'round';
      const grow = (i, j, n) => { let x; if (shutting) { x = 1 - clamp((e - i * 26) / 170, 0, 1); x = x * x * (3 - 2 * x); } else { const wait = 70 + (2 - i) * 62 + ((j * 7) % n) / n * 70; x = clamp((e - wait) / 330, 0, 1); if (x < 1) busy = true; x = x <= 0 ? 0 : back(x); } if (shutting && x > 0) busy = true; return x; };
      const heartT = shutting ? 1 - clamp((e - 60) / 210, 0, 1) : clamp(e / 260, 0, 1), hq = shutting ? heartT * heartT * (3 - 2 * heartT) : out(heartT), hx = mix(o.from[0], o.x, hq), hy = mix(o.from[1], o.y, hq); if (heartT > 0 && heartT < 1) busy = true;
      const pk = at ? 1 : 0; const step = 1 - Math.exp(-Math.max(0, Math.min(80, t - pressT)) / 45); press += (pk - press) * step; pressT = t; if (Math.abs(pk - press) > .01) busy = true; const tone = lit === null ? seen(st.tone) : lit; shown += (tone - shown) * step; if (Math.abs(tone - shown) > .004) busy = true; else shown = tone; knob = at && at.arc ? st.tone : knob + (st.tone - knob) * step; if (Math.abs(st.tone - knob) > .004) busy = true; else knob = st.tone; petals.forEach((p) => { const to = at && at.petal === p ? 1 : hover === p ? .6 : 0; p.up = (p.up || 0) + (to - (p.up || 0)) * step; if (Math.abs(to - p.up) > .01) busy = true; else p.up = to; });
      petals.forEach((p) => { const x = grow(p.i, p.j, p.r.n); if (x <= .02) return; if (p.again) { const q = petals.find((v) => v.i === p.i); p.up = q.up; g.save(); g.beginPath(); g.moveTo(hx, hy); g.arc(hx, hy, R * 1.3, p.h + TURN + (1 - x) * -.7 - Math.PI / 3, p.h + TURN + (1 - x) * -.7); g.closePath(); g.clip(); } const c = colour(p.h, p.r.s, shown), a = p.h + TURN, near = p.up || 0, k = x * (1 + near * (dots ? .3 : .09));
        g.save(); g.translate(hx, hy); g.rotate(a + Math.PI / 2 + p.lean + (1 - x) * -.7); g.fillStyle = c; const ed = edge(c);
        if (dots) { g.translate(0, -p.r.at * R * x); g.beginPath(); g.arc(0, 0, p.r.r * R * k, 0, TAU); g.fill(); if (ed) { g.strokeStyle = ed; g.lineWidth = 1; g.stroke(); } }
        else { const Lp = (p.r.z - p.r.a) * R * p.long, q = P[p.k], want = TAU * p.r.z * R / p.r.n * p.r.w; g.translate(0, -p.r.a * R * x); g.scale(want / q.w * k, Lp / 100 * k); g.strokeStyle = ground(); g.lineWidth = 2.6 * 100 / Lp; g.stroke(q.path); g.fill(q.path); if (ed) { g.strokeStyle = ed; g.lineWidth = 1 * 100 / Lp; g.stroke(q.path); } }
        g.restore(); if (p.again) g.restore(); });      // (the first of a ring is over the last, as each is over the one before it: no first and no last)
      // its heart: the ink in hand
      const hr = mix(o.fromR || 12, R * (dots ? .19 : .175), hq) * (1 + press * .06), c = hex; g.save(); g.translate(hx, hy); g.beginPath(); for (let i = 0; i <= 40; i++) { const a = i / 40 * TAU, r = hr * (1 + .028 * Math.sin(a * 2 + 1) + .02 * Math.sin(a * 3 + 2.4)); g[i ? 'lineTo' : 'moveTo'](Math.cos(a) * r, Math.sin(a) * r); } g.closePath(); g.lineWidth = 5; g.strokeStyle = ground(); g.stroke(); g.fillStyle = c; g.fill(); const ed = edge(c, 1); if (ed) { g.lineWidth = 1; g.strokeStyle = ed; g.stroke(); } g.restore();
      // light to dark: one stroke of the pen, pressed harder as it goes
      const ax = shutting ? 1 - clamp(e / 130, 0, 1) : clamp((e - 260) / 300, 0, 1); if (!shutting && ax < 1) busy = true;
      if (ax > 0) { const n = 60, q = out(ax), pt = (u) => { const a = mix(ARC.a, ARC.z, u); return [o.x + Math.cos(a) * ARC.r, o.y + Math.sin(a) * ARC.r]; }, wide = (u) => mix(5, 15, u ** .8) * (1 - .18 * Math.sin(u * 9) * .3);
        g.save(); g.globalAlpha = shutting ? ax : 1; g.lineCap = 'round'; for (let k2 = 0; k2 < 2; k2++) for (let i = 0; i < n * q; i++) { const u = i / n, v = Math.min(q, (i + 1.6) / n), c2 = colour(st.h, st.s, 1 - 2 * u), line = edge(c2, 1); if (!k2 && !line) continue; g.beginPath(); g.moveTo(...pt(u)); g.lineTo(...pt(v)); g.lineWidth = wide(u) + (k2 ? 0 : 2); g.strokeStyle = k2 ? c2 : line; if (!k2) { g.save(); g.globalAlpha = (shutting ? ax : 1) * .5; g.stroke(); g.restore(); } else g.stroke(); } g.restore();
        if (q >= toneY()) { const u = toneY(), k = pt(u), r = 11 + (at && at.arc ? press * 2.5 : 0), pop = q >= 1 ? 1 : clamp((q - u) * 6, 0, 1); g.save(); g.globalAlpha = shutting ? ax : 1; g.translate(...k); g.scale(pop, pop); g.beginPath(); g.arc(0, 0, r, 0, TAU); g.fillStyle = hex; g.fill(); g.lineWidth = 3; g.strokeStyle = o.dark ? '#fff' : '#fff'; g.stroke(); g.beginPath(); g.arc(0, 0, r + 2, 0, TAU); g.lineWidth = 1; g.strokeStyle = o.dark ? 'rgba(0,0,0,.5)' : 'rgba(40,24,110,.45)'; g.stroke(); g.restore(); } }
      // under a finger it can't be seen, so it stands above it as a drop
      if (at && at.finger && !at.arc && press > .05) { const x = at.x, y = at.y - 46 * press, r = 17 * press; g.save(); g.beginPath(); g.moveTo(x, y + r * 1.75); g.bezierCurveTo(x - r * .5, y + r * 1.15, x - r, y + r * .6, x - r, y); g.arc(x, y, r, Math.PI, 0); g.bezierCurveTo(x + r, y + r * .6, x + r * .5, y + r * 1.15, x, y + r * 1.75); g.closePath(); g.lineWidth = 5; g.strokeStyle = ground(); g.stroke(); g.fillStyle = hex; g.fill(); if (ed) { g.lineWidth = 1; g.strokeStyle = ed; g.stroke(); } g.restore(); }
      if (shutting && e > 290) { shutting = 0; opened = 0; g.clearRect(0, 0, o.w, o.h); o.gone && o.gone(); } else if (busy || shutting) ask();
    }
    const where = (e) => { const r = cv.getBoundingClientRect(); return [(e.clientX - r.left) * o.w / r.width, (e.clientY - r.top) * o.h / r.height]; };
    const nearest = (x, y) => { let best = null, bd = 1e9; petals.forEach((p) => { if (p.again) return; const pr = (dots ? p.r.at : mix(p.r.a, p.r.z, .72)) * R, pa = p.h + TURN, q = Math.hypot(o.x + Math.cos(pa) * pr - x, o.y + Math.sin(pa) * pr - y); if (q < bd) { bd = q; best = p; } }); return best; };
    function take(x, y, finger, first) {
      const dx = x - o.x, dy = y - o.y, d = Math.hypot(dx, dy), a = Math.atan2(dy, dx);
      if (first) { if (d < R * .2) return 'heart'; const arc = Math.abs(d - ARC.r) < 26 && a > ARC.a - .16 && a < ARC.z + .16; if (!arc && d > R * 1.12) return 'off'; at = { arc, finger }; }
      if (at.arc) { lit = null; st.tone = 1 - 2 * clamp((a - ARC.a) / (ARC.z - ARC.a), 0, 1); if (Math.abs(st.tone) < .045) st.tone = 0; }
      else { st.tone = lit !== null ? lit : seen(st.tone); lit = null; const h = ((a - TURN) % TAU + TAU) % TAU; const best = nearest(x, y); at.petal = best; at.x = x; at.y = y; if (d > 6) st.h = h; st.s = strengthAt(d); if (first && best) { st.h = best.h; st.s = best.r.s; } }
      say(); return 'on';
    }
    return { st, draw, ask, take, hexAt: colour, get hex() { return hex; }, set(h) { hex = h; Object.assign(st, read(h)); lit = st.tone < -.35 ? 0 : null; ask(); }, lift() { if (!at) return; at = null; say(true); },
      open() { opened = pressT = now(); shutting = 0; lit = shown = 0; ask(); }, shut() { shutting = now(); at = null; ask(); }, down(e) { const [x, y] = where(e), r = take(x, y, e.pointerType === 'touch', true); return r; }, move(e) { if (at) return take(...where(e), at.finger); if (e.pointerType !== 'mouse') return; const [x, y] = where(e), d = Math.hypot(x - o.x, y - o.y), h = !shutting && d > R * .2 && d < R * 1.03 ? nearest(x, y) : null; if (h !== hover) { hover = h; ask(); } }, away() { if (hover) { hover = null; ask(); } }, light(v) { st.tone = knob = v; lit = null; shown = seen(v); hex = colour(st.h, st.s, v); }, still() { opened = -1e6; shutting = 0; lit = null; shown = st.tone; }, dark(v, gr) { o.dark = v; o.ground = gr; ask(); } };
  }
  /* THE FAN: the colour you are on, pressed again, opens into its own shades. Round it from light to dark, stronger further out. */
  function Fan(cv, o) {
    const g = cv.getContext('2d'), P = o.petals.map((p) => ({ w: p.w, path: new Path2D(p.d) })), R = o.R, base = read(o.hex), grey = base.s < .02, RING = [{ n: 9, a: .22, z: 1, s: 1 }, { n: 7, a: .1, z: .62, s: .5 }], petals = [];
    RING.forEach((q, i) => { for (let j = 0; j < q.n; j++) petals.push({ i, j, q, u: (j + .5) / q.n, up: 0 }); });
    const shade = (u, s) => colour(base.h, grey ? 0 : Math.max(.12, base.s) * (s * .8 + .2), grey ? -u * .95 : .78 - u * 1.56 + base.tone * .3);
    let t0 = 0, shutAt = 0, hot = null, raf = 0, last = 0, hex = o.hex;
    const ask = () => { if (!raf) raf = requestAnimationFrame((t) => { raf = 0; draw(t); }); };
    function draw(t) {
      const e = shutAt ? t - shutAt : t - t0, z = cv.width / o.w, step = 1 - Math.exp(-clamp(t - last, 0, 80) / 45); last = t; let busy = false; g.setTransform(z, 0, 0, z, 0, 0); g.clearRect(0, 0, o.w, o.h);
      petals.forEach((p) => { const to = hot === p ? 1 : 0; p.up += (to - p.up) * step; if (Math.abs(to - p.up) > .01) busy = true; let k = shutAt ? 1 - clamp(e / 170, 0, 1) : clamp((e - 30 - (1 - p.i) * 60 - Math.abs(p.u - .5) * 90) / 300, 0, 1); if (shutAt ? k > 0 : k < 1) busy = true; if (k <= .02) return; if (!shutAt) k = 1 + 2 * (k - 1) ** 3 + (k - 1) ** 2;
        const a = Math.PI * (1 - p.u), q = P[(p.j * 5 + p.i * 3) % P.length], L = (p.q.z - p.q.a) * R, want = Math.PI * p.q.z * R / p.q.n * 1.12, kk = k * (1 + p.up * .09), c = shade(p.u, p.q.s), l = o.dark ? clamp((.05 - lum(c)) / .05, 0, 1) * .3 : 0;
        g.save(); g.translate(mix(o.from, o.x, k), o.y); g.rotate(a + Math.PI / 2 + (1 - k) * -.5); g.translate(0, -p.q.a * R * k); g.scale(want / q.w * kk, L / 100 * kk); g.lineJoin = 'round'; g.strokeStyle = o.ground; g.lineWidth = 260 / L; g.stroke(q.path); g.fillStyle = c; g.fill(q.path); if (l > .01) { g.strokeStyle = `rgba(255,255,255,${l.toFixed(3)})`; g.lineWidth = 100 / L; g.stroke(q.path); } g.restore(); });
      if (busy) ask(); else if (shutAt) { shutAt = 0; g.clearRect(0, 0, o.w, o.h); o.gone && o.gone(); }
    }
    return { open() { t0 = last = performance.now(); ask(); }, shut() { if (shutAt) return; shutAt = performance.now(); hot = null; ask(); }, lift() { hot = null; ask(); },
      over(e, done) { const b = cv.getBoundingClientRect(), dx = e.clientX - b.left - o.x, dy = e.clientY - b.top - o.y, d = Math.hypot(dx, dy); if (d < 18 || d > R * 1.3) return false; const u = 1 - clamp(Math.atan2(Math.max(0, dy), dx) / Math.PI, 0, 1), s = clamp((d / R - .3) / .5, 0, 1); let bd = 1e9; petals.forEach((p) => { const pa = Math.PI * (1 - p.u), pq = (p.q.a * .3 + p.q.z * .7) * R, q = Math.hypot(Math.cos(pa) * pq - dx, Math.sin(pa) * pq - dy); if (q < bd) { bd = q; hot = p; } }); hex = shade(u, .5 + s * .5); o.on(hex, done); ask(); return true; } };
  }
  Flower.colour = colour; Flower.read = read; window.Flower = Flower; window.Fan = Fan;
})();

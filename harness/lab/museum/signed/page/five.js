/* FIVE MORE WAYS (Dec 28, the third time of asking), each on the same drawing as all the others. set(p, s): every moment between the two. */
const DPR = Math.min(3, devicePixelRatio || 1), PAPER = '#f6f2ea', $1 = (e, q) => e.querySelector(q), SIDES = [DRAWN, WRITTEN], END = SIDES.map(endOf);
const cv = (p, cls, w, h) => `<canvas class="${cls}" data-r="${p.dpr}" width="${Math.round(w * p.dpr)}" height="${Math.round(h * p.dpr)}"></canvas>`, full = (p, cls) => `<canvas class="${cls}" width="${p.cw}" height="${p.ch}"></canvas>`;
const at816 = (p, e) => { const c = e.getContext('2d'), k = p.cw / U; c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1; c.globalCompositeOperation = 'source-over'; c.clearRect(0, 0, e.width, e.height); c.setTransform(k, 0, 0, k, 0, 0); return c; };
const small = (e) => { const c = e.getContext('2d'), r = +e.dataset.r; c.setTransform(r, 0, 0, r, 0, 0); c.lineCap = c.lineJoin = 'round'; return c; };
const show = (e, on) => { e.style.visibility = on ? 'visible' : 'hidden'; }, wrote = (p) => p.typed ? 7100 : Infinity;
const toggle = (p, e, s) => { const back = s > .5; e.dataset.side = back ? 0 : 1; e.setAttribute('aria-label', back ? p.names[0] + ', the drawing' : 'Bloob, its words'); };
const NOISE = Array.from({ length: 256 }, (_, i) => { const v = Math.sin(i * 127.1 + 11.7) * 43758.5453; return v - Math.floor(v); });
function lines(c, S, at, col, move) {      // ink, in another colour, or carried off by something
  c.lineCap = c.lineJoin = 'round'; for (const [k, p] of S) {
    if (p[3] > at) break; c.strokeStyle = c.fillStyle = col ? col(k) : k; let [x0, y0] = move ? move(p[0], p[1]) : p; c.beginPath(); c.arc(x0, y0, p[2] / 2, 0, 7); c.fill();
    for (let i = 4; i < p.length && p[i + 3] <= at; i += 4) { let x = p[i], y = p[i + 1]; if (move) [x, y] = move(x, y); c.lineWidth = (p[i + 2] + p[i - 2]) / 2; c.beginPath(); c.moveTo(x0, y0); c.lineTo(x, y); c.stroke(); x0 = x; y0 = y; }
  }
}
function caret(c, col) { let t = 0; for (const [, p] of WRITTEN) { if (p[3] > 7100) break; for (let i = 0; i < p.length && p[i + 3] <= 7100; i += 4) t = p[i]; } c.fillStyle = col; c.fillRect(t + 12, 314, 4.4, 48); }

/* ---- 14. The colours of an evening ---- */
const SKY = [[0, '#f6f2ea', '#f6f2ea', '#f6f2ea'], [.26, '#ebe1fb', '#fbe0de', '#ffe4c0'], [.5, '#8d78ea', '#ee97c0', '#ffbd8c'], [.72, '#3c2899', '#7d50c6', '#d183c0'], [1, '#150f3e', '#241864', '#3b2696']].map(([t, ...c]) => [t, ...c.map(rgb)]);
const hour = (s) => { let i = 0; while (i < SKY.length - 2 && s > SKY[i + 1][0]) i++; const f = part(s, SKY[i][0], SKY[i + 1][0]); return [1, 2, 3].map((k) => shade(SKY[i][k], SKY[i + 1][k], f)); };
const NIGHT = { '#1f1b2e': '#0a0628', '#7c5cff': '#5a43cc', '#ff6f91': '#fbf4ff' }, STARS = [];
WRITTEN.forEach(([, p], i) => { let L = 0; for (let k = 4; k < p.length; k += 4) L += Math.hypot(p[k] - p[k - 4], p[k + 1] - p[k - 3]); if (L > 9) STARS.push([p[0], p[1], 1.5 + 2.1 * NOISE[i % 256] ** 2, .56 + .34 * NOISE[(i * 7) % 256], true, p[3]]); });
for (let i = 0; i < 44; i++) STARS.push([20 + 776 * NOISE[i * 3 + 1], 14 + 330 * NOISE[i * 5 + 2] ** 1.3, .8 + .9 * NOISE[i * 2 + 9], .5 + .4 * NOISE[i + 60], false]);
function evening(c, s, at) {
  const g = c.createLinearGradient(0, 0, 0, V), h = hour(s); g.addColorStop(0, h[0]); g.addColorStop(.56, h[1]); g.addColorStop(1, h[2]); c.fillStyle = g; c.fillRect(0, 0, U, V);
  for (const [x, y, r, t, mine] of STARS) { const a = part(s, t, t + .1); if (a <= 0) continue; c.fillStyle = `rgba(250,244,255,${(a * (mine ? 1 : .62)).toFixed(2)})`; if (r > 2.6) spark(c, x, y, r * 2.3 * (2 - smooth(a))); else { c.beginPath(); c.arc(x, y, r, 0, 7); c.fill(); } }
  const m = {}; for (const k in NIGHT) m[k] = shade(rgb(k), rgb(NIGHT[k]), smooth(part(s, .2, .95))); lines(c, DRAWN, at, (k) => m[k] || k);
}
function spark(c, x, y, r) { c.beginPath(); for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4, d = i % 2 ? r * .26 : i % 4 ? r * .72 : r; c[i ? 'lineTo' : 'moveTo'](x + Math.sin(a) * d, y - Math.cos(a) * d); } c.closePath(); c.fill(); }

const WAYS = {
  /* ---- 14. The stars are there all day ---- */
  night: { ms: 2500, ease: (x) => mix(x, smooth(x), .5), slide: { dir: 1, span: 1.05 }, pace: 2.2,
    html: (p) => `<div class="paper">${full(p, 'c0')}${full(p, 'sky')}${full(p, 'c1')}${full(p, 'fly')}</div><button type="button" class="first" data-side="1">${cv(p, 'fs', 44, 44)}</button>`,
    made(p) { p.inks = WRITTEN.map(([, q]) => ['#f8f3ff', q]); const b = $1(p.stage, '.first'); b.style.transform = `scale(${p.w > 500 ? 1.4 : 1})`; },
    leave(p) { evening(at816(p, $1(p.stage, '.sky')), 1, p.at[0]); },
    set(p, s) {
      const go = s > 0 && s < 1, f = $1(p.stage, '.fly'); show(p.c[0], s === 0); show($1(p.stage, '.sky'), s === 1); show(f, go); show(p.c[1], s > .8); p.c[1].style.opacity = part(s, .84, 1); if (go) evening(at816(p, f), s, p.at[0]); if (s === 1 && !p.skied) { p.skied = 1; this.leave(p); }
      const b = $1(p.stage, '.first'), c = small($1(b, '.fs')); toggle(p, b, s); c.clearRect(0, 0, 44, 44); c.fillStyle = shade(rgb('#6d4cf0'), rgb('#fffaff'), part(s, .3, .7)); spark(c, 22, 22, 9.4 + 1.4 * Math.sin(Math.PI * s));
    } },

  /* ---- 15. A drawing in still water ---- */
  water: { ms: 2100, ease: (x) => x, whole: true, anywhere: true, drops: true,
    html: (p) => `<div class="paper">${full(p, 'c0')}${full(p, 'c1')}${full(p, 'fly')}</div><button type="button" class="all" data-side="1"></button>`,
    made(p) { p.touch = [430, 330]; },
    set(p, s) {
      const go = s > 0 && s < 1; show(p.c[0], s === 0); show(p.c[1], s === 1); const f = $1(p.stage, '.fly'); show(f, go); toggle(p, $1(p.stage, '.all'), s); if (!go) return;
      const back = p.side === 1, u = back ? 1 - s : s; this.rings(p, at816(p, f), u, back);
    },
    rings(p, c, u, back, faint) {
      const [cx, cy] = p.touch, far = Math.hypot(Math.max(cx, U - cx), Math.max(cy, V - cy)) + 60, R = far * 1.02 * (1 - (1 - part(u, 0, .74)) ** 1.7), calm = 1 - smooth(part(u, .5, 1)), A = (faint ? 5 : 15) * calm;
      const move = (x, y) => { const dx = x - cx, dy = y - cy, d = Math.hypot(dx, dy) || 1, k = R - d, a = k > 0 ? A * Math.sin(k / 15) * Math.exp(-k / 190) : -(faint ? 3 : 8) * calm * Math.exp(k / 20); return [x + dx / d * a, y + dy / d * a]; };
      const draw = (words) => { if (words) { lines(c, WRITTEN, wrote(p), null, move); if (p.typed) caret(c, '#7c5cff'); } else lines(c, DRAWN, p.at[0], null, move); };
      if (faint) draw(false); else {
        c.save(); c.beginPath(); c.rect(-20, -20, U + 40, V + 40); c.moveTo(cx + R, cy); c.arc(cx, cy, R, 0, 2 * Math.PI); c.clip('evenodd'); draw(back); c.restore();
        c.save(); c.beginPath(); c.arc(cx, cy, R, 0, 7); c.clip(); c.fillStyle = `rgba(236,228,255,${(.8 * calm).toFixed(3)})`; c.fillRect(0, 0, U, V); draw(!back); c.restore();
      }
      [[0, 2.8, .95], [46, 2.2, .7], [98, 1.7, .45], [156, 1.3, .28]].forEach(([d, w, a]) => { const r = R - d; if (r < 4) return; c.lineWidth = w; c.strokeStyle = `rgba(124,92,255,${(a * calm * (faint ? 1 - part(u, .35, 1) : 1)).toFixed(3)})`; c.beginPath(); c.arc(cx, cy, r, 0, 7); c.stroke(); });
    },
    /* A drop falls, once, and the lines rock a little: it is water. */
    drop(p) { p.dropped = true; const f = $1(p.stage, '.fly'); let t0 = 0; p.touch = [560, 470]; const go = (now) => { t0 = t0 || now; const u = (now - t0) / 2400; if (u >= 1 || p.moving || p.s || p.side || !p.stage.isConnected) { if (!p.moving && !p.s) { show(f, false); show(p.c[0], !p.side); } p.stir = 0; return; } show(f, true); show(p.c[0], false); this.rings(p, at816(p, f), u * .8, false, true); p.stir = requestAnimationFrame(go); }; p.stir = requestAnimationFrame(go); } },

  /* ---- 16. The tide ---- */
  tide: { ms: 2700, ease: (x) => x, whole: true,
    html: (p) => `<div class="paper">${full(p, 'c0')}${full(p, 'c1')}${full(p, 'sea')}</div><button type="button" class="shore" data-side="1"></button>`,
    made(p) {
      p.wave = 0; const b = $1(p.stage, '.shore'); let id = null, y0 = 0, far = 0;
      b.addEventListener('pointerdown', (e) => { if (p.moving) return; id = e.pointerId; y0 = e.clientY; far = 0; try { b.setPointerCapture(id); } catch (x) {} });
      b.addEventListener('pointermove', (e) => { if (e.pointerId !== id) return; const d = (y0 - e.clientY) / p.stage.getBoundingClientRect().height; far = Math.max(far, Math.abs(d)); if (far < .03) return; p.pull = clamp(d) * .5; this.sea(p, p.pull, p.side); });
      const up = (e) => { if (e.pointerId !== id) return; id = null; const v = p.pull || 0; p.pull = 0; if (far < .03) return; p.held = true; setTimeout(() => { p.held = false; }, 0); p.from = v; if (v > .13) p.turn(p.side ? 0 : 1); else this.ebb(p, v); }; b.addEventListener('pointerup', up); b.addEventListener('pointercancel', up);
    },
    ebb(p, v) { let t0 = 0; const go = (now) => { t0 = t0 || now; const q = clamp((now - t0) / 420); this.sea(p, v * (1 - smooth(q)), p.side); if (q < 1) requestAnimationFrame(go); }; requestAnimationFrame(go); },
    set(p, s) { const back = p.side === 1, u0 = back ? 1 - s : s, u = p.from ? mix(p.from, 1, u0) : u0; if (s === 0 || s === 1) { p.from = 0; this.sea(p, 0, s === 1 ? 1 : 0); } else this.sea(p, u, u < .5 ? p.side : 1 - p.side, part(u, .44, .56)); toggle(p, $1(p.stage, '.shore'), s); },
    /* The water `u` of its way in and out again (it covers all at .5), over the drawing or the words. */
    sea(p, u, words, mixd) {
      if (mixd == null || mixd <= 0 || mixd >= 1) { p.c[0].style.opacity = words ? 0 : 1; p.c[1].style.opacity = words ? 1 : 0; } else { const w = p.side ? 1 - mixd : mixd; p.c[0].style.opacity = 1 - w; p.c[1].style.opacity = w; }
      const c = at816(p, $1(p.stage, '.sea')), t = p.wave, up = u < .5 ? sine(u * 2) : sine(2 - u * 2), y = mix(V - 17, -64, up), big = 1 + 2.6 * Math.sin(Math.PI * clamp(up)), ebb = u > .5;
      const edge = (o, a, f) => (x) => y + o + big * a * (Math.sin(x * .0105 * f + t * .9 + o) + .55 * Math.sin(x * .0236 * f - t * 1.25 + o * 2)), area = (e) => { c.beginPath(); c.moveTo(-4, V + 6); for (let x = -4; x <= U + 16; x += 12) c.lineTo(x, e(x)); c.lineTo(U + 16, V + 6); c.closePath(); };
      const far = edge(-15 * (1 + up), 3.4, 1), near = edge(0, 3, 1.15); if (ebb && up > .02) { c.fillStyle = 'rgba(222,211,255,.42)'; const wet = edge(-88 * Math.min(1, (1 - up) * 3 + .2), 4, .8); area(wet); c.fill(); }
      c.fillStyle = 'rgba(190,172,255,.72)'; area(far); c.fill(); c.lineWidth = 2; c.strokeStyle = 'rgba(255,255,255,.9)'; c.beginPath(); for (let x = -4; x <= U + 16; x += 12) c[x < 0 ? 'moveTo' : 'lineTo'](x, far(x)); c.stroke();
      const g = c.createLinearGradient(0, y, 0, y + 780); g.addColorStop(0, 'rgba(150,125,255,.93)'); g.addColorStop(.12, 'rgba(133,104,252,.94)'); g.addColorStop(.42, 'rgba(105,73,238,.96)'); g.addColorStop(1, 'rgba(76,46,204,.97)'); c.fillStyle = g; area(near); c.fill(); c.lineWidth = 3.4; c.strokeStyle = '#fff'; c.lineJoin = 'round'; c.beginPath(); for (let x = -4; x <= U + 16; x += 12) c[x < 0 ? 'moveTo' : 'lineTo'](x, near(x)); c.stroke();
      if (up > .1) { c.lineWidth = 2; c.strokeStyle = 'rgba(255,255,255,.34)'; [70, 168, 300].forEach((o, i) => { const e = edge(o, 3 + i, .7 + i * .2); c.beginPath(); for (let x = -4 + i * 90; x <= U * (.62 + .13 * i); x += 12) c[x === -4 + i * 90 ? 'moveTo' : 'lineTo'](x, e(x)); c.stroke(); }); }
    },
    idle(p, d) { if (p.still) return; p.wave += d / 1000; if (!p.moving && !p.pull) this.sea(p, 0, p.side); } },

  /* ---- 17. The flipbook ---- */
  flip: { ms: 1750, ease: (x) => x, whole: true, slide: { dir: 1, span: 1 }, pages: 18,
    html: (p) => `${cv(p, 'book', p.w + 24, p.h + 24)}<div class="paper">${full(p, 'trace')}${full(p, 'c0')}${full(p, 'c1')}${full(p, 'fly')}</div><button type="button" class="corner" data-side="1"></button>`,
    made(p) { const b = $1(p.stage, '.book'); b.style.cssText = `width:${p.w + 24}px;height:${p.h + 24}px`; },
    leave(p) { p.T = threads(DRAWN, WRITTEN, p.at[0], wrote(p)); if (!p.typed) p.at[1] = END[1]; p.painted[1] = -1; p.paint(); },
    set(p, s) {
      const go = s > 0 && s < 1, n = this.pages, i = Math.min(n - 1, Math.floor(s * n)), f = $1(p.stage, '.fly'); show(p.c[0], s === 0); show(p.c[1], s === 1); show(f, go); toggle(p, $1(p.stage, '.corner'), s); this.edges(p, go ? i + 1 : 0, s); if (!go) return;
      const c = at816(p, f), q = s * n - i; c.fillStyle = PAPER; c.fillRect(0, 0, U, V); weave(c, p.T, (i + .5) / n, .5, null, i + 1);
      const x = mix(U + 30, U * .42, smooth(q)), y = mix(V + 30, V * .3, smooth(q)), a = 1 - part(q, .55, 1); if (a > 0) { c.beginPath(); c.moveTo(x, V + 6); c.quadraticCurveTo(mix(x, U, .72), mix(y, V, .66), U + 6, y); c.lineTo(U + 6, V + 6); c.closePath(); c.fillStyle = `rgba(233,225,255,${(.94 * a).toFixed(2)})`; c.fill(); c.lineWidth = 1.6; c.strokeStyle = `rgba(150,126,232,${(.9 * a).toFixed(2)})`; c.beginPath(); c.moveTo(x, V + 6); c.quadraticCurveTo(mix(x, U, .72), mix(y, V, .66), U + 6, y); c.stroke(); }
    },
    edges(p, i, s) {      // the pages under the first, and the thumb's corner
      const e = $1(p.stage, '.book'), key = i + '|' + p.dark; if (p.edged === key) return; p.edged = key; const c = small(e), w = p.w, h = p.h, r = p.r, left = 6 - Math.round(3 * s); c.clearRect(0, 0, w + 24, h + 24); c.translate(0, 0); const [A, B] = p.dark ? ['#cfc4ee', '#8f82bd'] : ['#fdfbf6', '#cdbff0'];
      for (let k = 6; k >= 1; k--) { const o = k * 1.7 * (k > left ? .8 : 1), j = i && k === 1 + i % 4 ? 1.6 : 0; c.beginPath(); c.roundRect(o + j, o, w, h, r); c.fillStyle = A; c.fill(); c.lineWidth = .8; c.strokeStyle = B; c.stroke(); }
    } },

  /* ---- 18. The wind ---- */
  wind: { ms: 2300, ease: (x) => mix(x, sine(x), .4), whole: true, slide: { dir: 1, span: 1.1 }, gusts: true,
    html: (p) => `<div class="paper">${full(p, 'trace')}${full(p, 'c0')}${full(p, 'c1')}${full(p, 'fly')}</div><button type="button" class="gust" data-side="1">${cv(p, 'gs', 48, 44)}</button>`,
    made(p) { const b = $1(p.stage, '.gust'); b.style.transform = `scale(${p.w > 500 ? 1.4 : 1})`; const c = small($1(b, '.gs')); c.strokeStyle = '#6d4cf0'; [[12, 21, 15, 3.6], [15, 26.5, 19, 4.6], [10, 32, 10, 0]].forEach(([x, y, l, r], i) => { const n = 26; let px = x, py = y; for (let k = 1; k <= n; k++) { const t = k / n, a = Math.max(0, (t - .56) / .44) * 4.4, qx = r && t > .56 ? x + l + Math.sin(a) * r * (1 - a * .09) : x + l * Math.min(1, t / (r ? .56 : 1)), qy = r && t > .56 ? y - r + Math.cos(a) * r * (1 - a * .09) : y + .5 * Math.sin(t * 5); c.lineWidth = 2.5 - 1.1 * t - (i === 2 ? .5 : 0); c.beginPath(); c.moveTo(px, py); c.lineTo(qx, qy); c.stroke(); px = qx; py = qy; } }); },
    leave(p) { p.T = threads(DRAWN, WRITTEN, p.at[0], wrote(p)); if (!p.typed) p.at[1] = END[1]; p.painted[1] = -1; p.paint(); },
    set(p, s) { const go = s > 0 && s < 1, f = $1(p.stage, '.fly'); show(p.c[0], s === 0); show(p.c[1], s === 1); show(f, go); toggle(p, $1(p.stage, '.gust'), s); if (go) blow(at816(p, f), p.T, s); },
    /* Now and then a breath of it: every line leans, from the left to the right, and stands again. */
    breath(p) { const f = $1(p.stage, '.fly'); let t0 = 0; const go = (now) => { t0 = t0 || now; const u = (now - t0) / 1900; if (u >= 1 || p.moving || p.s || p.side || !p.stage.isConnected) { if (!p.moving && !p.s) { show(f, false); show(p.c[0], !p.side); } p.stir = 0; return; } show(f, true); show(p.c[0], false); const F = u * 1.7 - .35; lines(at816(p, f), DRAWN, p.at[0], null, (x, y) => { const a = Math.exp(-((((x / U) - F) / .2) ** 2)), h = (V - y) / V; return [x + 11 * a * (.4 + h), y + 3.2 * a * Math.sin(x * .03 + now * .012)]; }); p.stir = requestAnimationFrame(go); }; p.stir = requestAnimationFrame(go); } }
};

/* A gust, from the left to the right. Each line leans before it goes, streams, and settles as writing. */
function blow(c, list, s) {
  const band = .52, F = s * (1 + band); c.lineCap = 'round'; let n = 0;
  for (const T of list) {
    let px = 0, py = 0, pq = 0; const seed = NOISE[n++ % 256] * 6.28;
    for (let j = 0; j < T.n; j++) {
      const from = .62 * T.x0[j] / U + .3 * T.u[j], r = clamp((F - from) / band), q = smooth(r), up = smooth(part(r, .56, 1)), a = Math.sin(Math.PI * q), lean = part(F, from - .16, from) * (1 - q), h = 1 - T.y0[j] / V;
      const x = mix(T.x0[j], T.bx[j], q) + (T.x1[j] - T.bx[j]) * up + 104 * a * (.5 + .7 * h) + 9 * lean * (.4 + h), y = mix(T.y0[j], T.by[j], q) + (T.y1[j] - T.by[j]) * up - 44 * a + a * (17 * Math.sin(j * .062 + s * 17 + seed) + 6 * Math.sin(j * .15 - s * 23)) + 2.4 * lean * Math.sin(T.x0[j] * .03 + s * 40);
      if (j) { const m = (q + pq) / 2, w = mix((T.w0[j] + T.w0[j - 1]) / 2, (T.w1[j] + T.w1[j - 1]) / 2, part(m, 0, .5)) * (T.gap[j] ? 1 - part(m, .55, .95) : 1); if (w > .15) { c.lineWidth = w; c.strokeStyle = shade(T.col, INK, part(m, .3, 1)); c.beginPath(); c.moveTo(px, py); c.lineTo(x, y); c.stroke(); } }
      px = x; py = y; pq = q;
    }
  }
  c.fillStyle = `rgb(${INK.join()})`; for (const [x, y, w, u] of list.dots || []) { const q = part((F - (.3 * u + .62 * x / U)) / band, .75, 1); if (q > 0) { c.beginPath(); c.arc(x, y, w / 2 * q, 0, 7); c.fill(); } }
}

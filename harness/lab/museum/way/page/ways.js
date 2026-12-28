/* HOW THE WORDS ARRIVE, once a name is touched: eleven ways, each for any drawing and any words. draw(c, v, s) paints any moment between the two, s from 0, the drawing, to 1.
   `v`: W, H, the drawing (`drawn`, up to `at`), its `words`, their `ink`, the paper's `ground`, where the lines of writing stand (`base`, `wide`, `left`, `cap`, `pitch`),
   `touch`: the middle of the name; `px`: how many of the drawing's own measures there are to one of the screen's; `back`: it is on its way from the words to the drawing. */
const DPR = Math.min(3, devicePixelRatio || 1), PAPER = '#f6f2ea', $1 = (e, q) => e.querySelector(q), NOISE = Array.from({ length: 256 }, (_, i) => { const v = Math.sin(i * 127.1 + 11.7) * 43758.5453; return v - Math.floor(v); });
const lumi = (h) => { const c = rgb(h); return (c[0] * 2 + c[1] * 5 + c[2]) / 8; }, isDark = (h) => lumi(h) < 110;
function pale(h, ground) {      // a line, as it shows from under the words
  const c = rgb(h), p = rgb(ground), l = lumi(h); if (isDark(ground)) return shade(p, [150, 128, 255], .24); if (l < 60) return shade(p, [124, 92, 255], .115); if (l < 110 && c[0] > c[2] + 25) return '#f1e5d9'; return shade(p, c, .17);
}
function lines(c, S, at, col, move) {      // ink, in another colour, or carried off by something
  c.lineCap = c.lineJoin = 'round'; for (const [k, p] of S) {
    if (p[3] > at) break; c.strokeStyle = c.fillStyle = col ? col(k) : k; let [x0, y0] = move ? move(p[0], p[1]) : p; c.beginPath(); c.arc(x0, y0, p[2] / 2, 0, 7); c.fill();
    for (let i = 4; i < p.length && p[i + 3] <= at; i += 4) { let x = p[i], y = p[i + 1]; if (move) [x, y] = move(x, y); c.lineWidth = (p[i + 2] + p[i - 2]) / 2; c.beginPath(); c.moveTo(x0, y0); c.lineTo(x, y); c.stroke(); x0 = x; y0 = y; }
  }
}
function spark(c, x, y, r) { c.beginPath(); for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4, d = i % 2 ? r * .26 : i % 4 ? r * .72 : r; c[i ? 'lineTo' : 'moveTo'](x + Math.sin(a) * d, y - Math.cos(a) * d); } c.closePath(); c.fill(); }
const till = (v) => v.words.length ? endOf(v.words) : 0, sheet = (c, w, h) => { const e = document.createElement('canvas'); e.width = w || c.canvas.width; e.height = h || c.canvas.height; const x = e.getContext('2d'), t = c.getTransform(); x.setTransform(t.a, 0, 0, t.d, 0, 0); return x; };
/* Something painted once, at its own size, and laid down whole: so it can fade as one. */
function layer(v, c, key, paint) { const m = Math.round((v.edge || 0) * 1), w = c.canvas.width - 2 * m, h = c.canvas.height - 2 * m, id = key + w; v.L = v.L || {}; if (!v.L[id]) { const x = sheet(c, w, h); paint(x); v.L[id] = x.canvas; } return v.L[id]; }
function lay(c, v, img, a) { if (a <= 0) return; const m = Math.round(v.edge || 0); c.save(); c.setTransform(1, 0, 0, 1, m, m); c.globalAlpha = Math.min(1, a); c.drawImage(img, 0, 0); c.restore(); }
const theDrawing = (v, c) => layer(v, c, 'drawn', (x) => lines(x, v.drawn, v.at)), itsShadow = (v, c) => layer(v, c, 'pale', (x) => lines(x, v.drawn, Infinity, (k) => pale(k, v.ground)));
/* Light behind the paper. */
function glow(c, v, a, stops) { if (a <= 0) return; c.save(); c.globalAlpha = a; const g = c.createRadialGradient(0, 0, 0, 0, 0, 1); stops.forEach(([t, k]) => g.addColorStop(t, k)); c.translate(v.W * .5, v.H * .48); c.scale(v.W * 1.06, v.H * 1.18); c.fillStyle = g; c.fillRect(-1, -1, 2, 2); c.restore(); }
const WARM = [[0, '#ffffff'], [.41, '#fffdf6'], [.73, '#fff3d3'], [1, '#ffe6ae']], WHITE = [[0, '#ffffff'], [.45, '#fffefb'], [.76, '#fbf7ef'], [1, '#f6f2ea']];
function tipOf(S, t) { let q = null; for (const [, a] of S) { if (a[3] > t) break; let i = 0; while (i + 4 < a.length && a[i + 7] <= t) i += 4; q = [a[i], a[i + 1]]; } return q; }

/* ---- An evening: the sky goes through its colours, the drawing is a silhouette, and each letter is written from its own star ---- */
const SKY = [[0, '#f6f2ea', '#f6f2ea', '#f6f2ea'], [.26, '#ebe1fb', '#fbe0de', '#ffe4c0'], [.5, '#8d78ea', '#ee97c0', '#ffbd8c'], [.72, '#3c2899', '#7d50c6', '#d183c0'], [1, '#150f3e', '#241864', '#3b2696']].map(([t, ...c]) => [t, ...c.map(rgb)]);
const hour = (s) => { let i = 0; while (i < SKY.length - 2 && s > SKY[i + 1][0]) i++; const f = part(s, SKY[i][0], SKY[i + 1][0]); return [1, 2, 3].map((k) => shade(SKY[i][k], SKY[i + 1][k], f)); };
const dusk = (h) => lumi(h) < 70 ? [10, 6, 40] : rgb(h).map((x, i) => Math.round(mix(x, [58, 40, 140][i], .66)));
function evening(c, v, s) {
  if (!v.stars) {
    v.stars = []; v.words.forEach(([, p], i) => { let L = 0; for (let k = 4; k < p.length; k += 4) L += Math.hypot(p[k] - p[k - 4], p[k + 1] - p[k - 3]); if (L > 9) v.stars.push([p[0], p[1], 1.5 + 2.1 * NOISE[i % 256] ** 2, .56 + .34 * NOISE[(i * 7) % 256], true]); });
    const n = Math.round(44 * v.H / 612); for (let i = 0; i < n; i++) v.stars.push([20 + (v.W - 40) * NOISE[(i * 3 + 1) % 256], 14 + v.H * .54 * NOISE[(i * 5 + 2) % 256] ** 1.3, .8 + .9 * NOISE[(i * 2 + 9) % 256], .5 + .4 * NOISE[(i + 60) % 256], false]);
  }
  const k = part(s, 0, .62), g = c.createLinearGradient(0, 0, 0, v.H), h = hour(k); g.addColorStop(0, h[0]); g.addColorStop(.56, h[1]); g.addColorStop(1, h[2]); c.fillStyle = g; c.fillRect(-2, -2, v.W + 4, v.H + 4);
  for (const [x, y, r, t, mine] of v.stars) { const a = part(k, t, t + .1); if (a <= 0) continue; c.fillStyle = `rgba(250,244,255,${(a * (mine ? 1 : .62)).toFixed(2)})`; if (r > 2.6) spark(c, x, y, r * 2.3 * (2 - smooth(a))); else { c.beginPath(); c.arc(x, y, r, 0, 7); c.fill(); } }
  const q = smooth(part(k, .2, .95)), m = {}; lines(c, v.drawn, v.at, (col) => m[col] || (m[col] = shade(rgb(col), v.night && v.night[col] || dusk(col), q)));
  const w = part(s, .55, 1); if (w > 0) lines(c, v.words, w * till(v), () => '#f8f3ff');
}

/* ---- The tide: it comes in over the drawing, and goes out from the words ---- */
function tide(c, v, s) {
  const u = v.back ? 1 - s : s, m = part(u, .44, .56), show = (words, a) => { if (a <= 0) return; c.globalAlpha = a; if (words) lines(c, v.words, Infinity); else lines(c, v.drawn, v.at); c.globalAlpha = 1; }; show(v.back, 1 - m); show(!v.back, m);
  const up = u < .5 ? sine(u * 2) : sine(2 - u * 2), y = mix(v.H + 34, -70, up), t = u * 7, big = 1 + 2.6 * Math.sin(Math.PI * clamp(up)), X = v.W + 16;
  const edge = (o, a, f) => (x) => y + o + big * a * (Math.sin(x * .0105 * f + t * .9 + o) + .55 * Math.sin(x * .0236 * f - t * 1.25 + o * 2)), area = (e) => { c.beginPath(); c.moveTo(-4, v.H + 6); for (let x = -4; x <= X; x += 12) c.lineTo(x, e(x)); c.lineTo(X, v.H + 6); c.closePath(); }, line = (e, x0, x1) => { c.beginPath(); for (let x = x0; x <= x1; x += 12) c[x === x0 ? 'moveTo' : 'lineTo'](x, e(x)); c.stroke(); };
  const far = edge(-15 * (1 + up), 3.4, 1), near = edge(0, 3, 1.15); c.lineJoin = 'round'; if (u > .5 && up > .02) { c.fillStyle = 'rgba(222,211,255,.42)'; area(edge(-88 * Math.min(1, (1 - up) * 3 + .2), 4, .8)); c.fill(); }
  c.fillStyle = 'rgba(190,172,255,.72)'; area(far); c.fill(); c.lineWidth = 2; c.strokeStyle = 'rgba(255,255,255,.9)'; line(far, -4, X);
  const g = c.createLinearGradient(0, y, 0, y + v.H * 1.27); g.addColorStop(0, 'rgba(150,125,255,.93)'); g.addColorStop(.12, 'rgba(133,104,252,.95)'); g.addColorStop(.42, 'rgba(105,73,238,.97)'); g.addColorStop(1, 'rgba(76,46,204,.98)'); c.fillStyle = g; area(near); c.fill(); c.lineWidth = 3.4; c.strokeStyle = '#fff'; line(near, -4, X);
  if (up > .1) { c.lineWidth = 2; c.strokeStyle = 'rgba(255,255,255,.34)'; [70, 168, 300, 470, 660].forEach((o, i) => { if (o > v.H) return; line(edge(o, 3 + i, .7 + i * .2), -4 + (i % 3) * 90, v.W * (.62 + .13 * (i % 3))); }); }
}

/* ---- Still water: rings go out from the name, and when it is calm again it is the words ---- */
function water(c, v, s) {
  const u = v.back ? 1 - s : s, [cx, cy] = v.touch, U = v.W, V = v.H, far = Math.hypot(Math.max(cx, U - cx), Math.max(cy, V - cy)) + 60, R = far * 1.02 * (1 - (1 - part(u, 0, .74)) ** 1.7), calm = 1 - smooth(part(u, .5, 1)), A = 15 * calm;
  const move = (x, y) => { const dx = x - cx, dy = y - cy, d = Math.hypot(dx, dy) || 1, k = R - d, a = k > 0 ? A * Math.sin(k / 15) * Math.exp(-k / 190) : -8 * calm * Math.exp(k / 20); return [x + dx / d * a, y + dy / d * a]; }, draw = (words) => words ? lines(c, v.words, Infinity, null, move) : lines(c, v.drawn, v.at, null, move);
  c.save(); c.beginPath(); c.rect(-20, -20, U + 40, V + 40); c.moveTo(cx + R, cy); c.arc(cx, cy, R, 0, 2 * Math.PI); c.clip('evenodd'); draw(v.back); c.restore();
  c.save(); c.beginPath(); c.arc(cx, cy, R, 0, 7); c.clip(); c.fillStyle = `rgba(236,228,255,${(.8 * calm).toFixed(3)})`; c.fillRect(0, 0, U, V); draw(!v.back); c.restore();
  [[0, 2.8, .95], [46, 2.2, .7], [98, 1.7, .45], [156, 1.3, .28]].forEach(([d, w, a]) => { const r = R - d; if (r < 4) return; c.lineWidth = w; c.strokeStyle = `rgba(124,92,255,${(a * calm).toFixed(3)})`; c.beginPath(); c.arc(cx, cy, r, 0, 7); c.stroke(); });
}

/* ---- The flipbook: the lines change a page at a time, each page drawn again by hand ---- */
function flipbook(c, v, s) {
  v.T = v.T || threads(v.drawn, v.words, v.at); const n = 18, i = Math.min(n - 1, Math.floor(s * n)), q = s * n - i, U = v.W, V = v.H; c.fillStyle = v.ground; c.fillRect(-2, -2, U + 4, V + 4); weave(c, v.T, (i + .5) / n, .5, rgb(v.ink), i + 1);
  const x = mix(U + 30, U * .42, smooth(q)), y = mix(V + 30, V * .3, smooth(q)), a = 1 - part(q, .55, 1), curl = () => { c.beginPath(); c.moveTo(x, V + 6); c.quadraticCurveTo(mix(x, U, .72), mix(y, V, .66), U + 6, y); }; if (a <= 0) return;
  curl(); c.lineTo(U + 6, V + 6); c.closePath(); c.fillStyle = `rgba(233,225,255,${(.94 * a).toFixed(2)})`; c.fill(); c.lineWidth = 1.6; c.strokeStyle = `rgba(150,126,232,${(.9 * a).toFixed(2)})`; curl(); c.stroke();
}

/* ---- The wind: each line leans before it goes, streams, and settles as writing ---- */
function wind(c, v, s) {
  v.T = v.T || threads(v.drawn, v.words, v.at); const list = v.T, U = v.W, V = v.H, band = .52, F = s * (1 + band), to = rgb(v.ink); c.lineCap = 'round'; let n = 0;
  for (const T of list) {
    let px = 0, py = 0, pq = 0; const seed = NOISE[n++ % 256] * 6.28;
    for (let j = 0; j < T.n; j++) {
      const from = .62 * T.x0[j] / U + .3 * T.u[j], r = clamp((F - from) / band), q = smooth(r), up = smooth(part(r, .56, 1)), a = Math.sin(Math.PI * q), lean = part(F, from - .16, from) * (1 - q), h = 1 - T.y0[j] / V;
      const x = mix(T.x0[j], T.bx[j], q) + (T.x1[j] - T.bx[j]) * up + 104 * a * (.5 + .7 * h) + 9 * lean * (.4 + h), y = mix(T.y0[j], T.by[j], q) + (T.y1[j] - T.by[j]) * up - 44 * a + a * (17 * Math.sin(j * .062 + s * 17 + seed) + 6 * Math.sin(j * .15 - s * 23)) + 2.4 * lean * Math.sin(T.x0[j] * .03 + s * 40);
      if (j) { const m = (q + pq) / 2, w = mix((T.w0[j] + T.w0[j - 1]) / 2, (T.w1[j] + T.w1[j - 1]) / 2, part(m, 0, .5)) * (T.gap[j] ? 1 - part(m, .55, .95) : 1); if (w > .15) { c.lineWidth = w; c.strokeStyle = shade(T.col, to, part(m, .3, 1)); c.beginPath(); c.moveTo(px, py); c.lineTo(x, y); c.stroke(); } }
      px = x; py = y; pq = q;
    }
  }
  c.fillStyle = `rgb(${to.join()})`; for (const [x, y, w, u] of list.dots || []) { const q = part((F - (.3 * u + .62 * x / U)) / band, .75, 1); if (q > 0) { c.beginPath(); c.arc(x, y, w / 2 * q, 0, 7); c.fill(); } }
}

/* ---- A wash of paint: a loaded brush goes over each line of writing, and the words are left light in it ---- */
function washRows(v) {
  if (v.path) return; v.high = v.pitch * 1.1; v.hairs = Math.max(14, Math.round(v.high / 3.1)); v.path = []; v.base.forEach((y, i) => { if (v.wide[i] > 1) v.path.push({ n: v.path.length, x0: v.left - 30, x1: v.left + v.wide[i] + 24, y: y - v.cap * .42 }); }); v.long = v.path.reduce((a, q) => a + q.x1 - q.x0 + 60, 0) || 1;
}
function hair(c, v, q, h, x0, x1) { const o = (h / (v.hairs - 1) - .5) * v.high; c.beginPath(); for (let i = 0; i <= 14; i++) { const x = mix(x0, x1, i / 14), y = q.y + o + 2.6 * Math.sin(x * .011 + q.n * 1.7) + .7 * Math.sin(x * .05 + h * 2.1); if (i) c.lineTo(x, y); else c.moveTo(x, y); } c.stroke(); }
function wash(c, v, s) {
  washRows(v); lay(c, v, theDrawing(v, c), 1); if (s <= 0 || !v.path.length) return;
  const look = layer(v, c, 'look', (l) => {
    const g = l.createLinearGradient(0, v.path[0].y - v.high, v.W, v.path[v.path.length - 1].y + v.high); g.addColorStop(0, '#6a47ec'); g.addColorStop(.5, '#6f4df0'); g.addColorStop(1, '#5f3ce0'); l.fillStyle = g; l.fillRect(0, 0, v.W, v.H); l.lineCap = 'round'; l.lineWidth = 2.6;
    for (const q of v.path) for (let h = 0; h < v.hairs; h++) { const d = NOISE[(h * 7 + q.n * 13) % 64] - .5; if (Math.abs(d) < .2) continue; l.strokeStyle = d > 0 ? 'rgba(255,255,255,.085)' : 'rgba(38,8,130,.16)'; hair(l, v, q, h, q.x0 - 60, q.x1 + 60); }
    lines(l, v.drawn, v.at, (k) => lumi(k) < 60 ? '#4b2cc0' : shade(rgb(k), [112, 78, 240], .74)); lines(l, v.words, Infinity, () => '#fffdf8');
  }), b = (v.body && v.body.canvas.width === c.canvas.width ? v.body : v.body = sheet(c)), k = v.long * s; let gone = 0;
  b.save(); b.setTransform(1, 0, 0, 1, 0, 0); b.clearRect(0, 0, b.canvas.width, b.canvas.height); b.restore(); b.globalCompositeOperation = 'source-over'; b.lineCap = 'round'; b.lineWidth = 4.1; b.strokeStyle = '#000';
  for (const q of v.path) { const w = q.x1 - q.x0 + 60, f = clamp((k - gone) / w); gone += w; if (f <= 0) break; for (let h = 0; h < v.hairs; h++) { const l = q.x0 - 22 * NOISE[(h * 5 + q.n * 11) % 64], r = q.x1 + 26 * NOISE[(h * 3 + q.n * 17 + 9) % 64]; if (q.n % 2) hair(b, v, q, h, mix(r, l, f), r); else hair(b, v, q, h, l, mix(l, r, f)); } }
  b.save(); b.setTransform(1, 0, 0, 1, 0, 0); b.globalCompositeOperation = 'source-in'; b.drawImage(look, 0, 0); b.restore(); lay(c, v, b.canvas, 1);
}

/* ---- The pen goes on: it leaves the name, crosses the paper, and writes the words over the drawing it made ---- */
function pen(c, v, s) {
  const q = smooth(part(s, 0, .24)), t = part(s, .3, 1) * till(v); glow(c, v, q, WHITE); lay(c, v, theDrawing(v, c), 1 - clamp(q * 1.5)); lay(c, v, itsShadow(v, c), clamp(q * 1.6)); lines(c, v.words, s > .3 ? t : -1);
  const first = v.words.length ? [v.words[0][1][0], v.words[0][1][1]] : v.touch, f = smooth(part(s, .03, .3)), at = s < .3 ? [mix(v.touch[0], first[0], f), mix(v.touch[1], first[1], f) - 70 * Math.sin(Math.PI * f)] : tipOf(v.words, t) || first, a = part(s, 0, .03) * (1 - part(s, .975, 1));
  if (a > 0) { c.globalAlpha = a; c.fillStyle = '#fffdf9'; c.beginPath(); c.arc(at[0], at[1], 6 * v.px, 0, 7); c.fill(); c.fillStyle = '#6d4cf0'; c.beginPath(); c.arc(at[0], at[1], 4.5 * v.px, 0, 7); c.fill(); c.globalAlpha = 1; }
}

/* ---- The lamp: light comes from behind the paper, the drawing goes faint, and the words write themselves over it ---- */
function lamp(c, v, s) { const q = smooth(part(s, 0, .3)); glow(c, v, q, WARM); lay(c, v, theDrawing(v, c), 1 - clamp(q * 1.6)); lay(c, v, itsShadow(v, c), clamp(q * 2)); if (s > .28) lines(c, v.words, part(s, .28, 1) * till(v)); }

/* ---- The violet light, which shows what is written underneath: it opens from the name, or is carried in a finger ---- */
const glowing = (v, c) => layer(v, c, 'violet', (x) => { const g = x.createRadialGradient(v.W * .5, v.H * .42, 0, v.W * .5, v.H * .42, Math.max(v.W, v.H) * .68); g.addColorStop(0, '#4129a6'); g.addColorStop(.55, '#2d1b7c'); g.addColorStop(1, '#1d1157'); x.fillStyle = g; x.fillRect(-2, -2, v.W + 4, v.H + 4); lines(x, v.drawn, Infinity, (k) => lumi(k) < 60 ? '#6a55c8' : shade(rgb(k), [90, 68, 187], .72)); lines(x, v.words, Infinity, () => '#f7f3ff'); });
function beam(c, v, x, y, r, rim) { if (r <= 0) return; c.save(); c.beginPath(); c.arc(x, y, r, 0, 7); c.clip(); lay(c, v, glowing(v, c), 1); c.restore(); if (rim) { c.lineWidth = 1.6 * v.px; c.strokeStyle = '#cbbcff'; c.beginPath(); c.arc(x, y, r, 0, 7); c.stroke(); } }
function violet(c, v, s) { const [x, y] = v.touch, far = Math.hypot(Math.max(x, v.W - x), Math.max(y, v.H - y)) + 8; if (s < 1) lay(c, v, theDrawing(v, c), 1); beam(c, v, x, y, far * s, s < 1); }

/* ---- A leaf of tissue, as fine old books lay over a picture: it comes over, and down, with the words on it ---- */
function leaf(c, v, s) {
  const u = v.px, w = v.W, h = v.H, x0 = 4 * u, t = part(s, 0, .56), e = t < .5 ? 2 * t * t : 1 - (-2 * t + 2) ** 2.4 / 2; lay(c, v, theDrawing(v, c), 1 - .84 * part(t, .8, 1)); if (s <= 0) return;
  const f = (1 - e) * Math.PI / 2, z = 1 / (1 - .17 * Math.sin(f)), y = Math.max(1, (h - x0) * Math.cos(f) * z), half = (w / 2 - x0) * z, land = part(e, .82, 1), r = Math.max(0, 12 * u) * land, y0 = x0 * land, C = w / 2;
  c.save(); c.lineJoin = 'round'; c.beginPath(); c.moveTo(x0, y0 + r); c.quadraticCurveTo(x0, y0, x0 + r, y0); c.lineTo(w - x0 - r, y0); c.quadraticCurveTo(w - x0, y0, w - x0, y0 + r); c.lineTo(C + half, y - r); c.quadraticCurveTo(C + half, y, C + half - r, y); c.lineTo(C - half + r, y); c.quadraticCurveTo(C - half, y, C - half, y - r); c.closePath();
  c.save(); c.clip(); c.fillStyle = '#fdfcff'; c.fillRect(-60 * u, -4, w + 120 * u, h + 60 * u); lay(c, v, layer(v, c, 'through', (x) => lines(x, v.drawn, Infinity, (k) => shade(rgb('#fdfcff'), lumi(k) < 60 ? [150, 122, 240] : rgb(k), lumi(k) < 60 ? .36 : .28))), 1); c.fillStyle = `rgba(150,122,255,${(.2 * Math.sin(f)).toFixed(3)})`; c.fillRect(-60 * u, -4, w + 120 * u, h + 60 * u); c.restore(); c.lineWidth = .8 * u; c.strokeStyle = '#c9bbef'; c.stroke(); c.restore();
  if (s > .54) lines(c, v.words, part(s, .54, 1) * till(v));
}

/* `trace`: how much of the drawing's pale shadow is there; `under`: how much of a painted ground; `lit`: how light the name has to be; `margin`: it reaches past the paper's edge; `at`: the moment that is its small picture. */
const none = () => 0, whole = () => 1, theWords = (c, v) => lines(c, v.words, Infinity);
const ARRIVE = {
  ink: { name: 'Ink', ms: 1750, at: .46, ease: (x) => mix(x, smooth(x), .6), traced: true, trace: (s) => clamp(s * 7), under: (s) => mix(1, .15, smooth(clamp(s * 1.7))), lit: none, draw(c, v, s) { v.T = v.T || threads(v.drawn, v.words, v.at); weave(c, v.T, s, .42, rgb(v.ink)); }, still: theWords },
  evening: { name: 'Evening', ms: 3100, back: .6, at: .86, ease: (x) => x, trace: none, under: whole, lit: (s) => part(s, .2, .34), draw: evening },
  tide: { name: 'Tide', ms: 2700, at: .3, ease: (x) => x, trace: none, under: (s, back) => (back ? 1 - s : s) < .5 !== !!back ? 1 : 0, lit: (s) => part(sine(s < .5 ? s * 2 : 2 - s * 2), .03, .12) * (s > 0 && s < 1 ? 1 : 0), draw: tide, still: theWords },
  water: { name: 'Still water', ms: 2300, at: .5, ease: (x) => x, trace: none, under: none, lit: none, draw: water, still: theWords },
  flip: { name: 'Flipbook', ms: 1900, at: .5, ease: (x) => x, trace: none, under: none, lit: none, draw: flipbook, still: theWords },
  wind: { name: 'The wind', ms: 2300, at: .46, ease: (x) => mix(x, sine(x), .4), trace: none, under: none, lit: none, draw: wind, still: theWords },
  wash: { name: 'The wash', ms: 1700, back: .7, at: .62, ease: (x) => mix(x, sine(x), .7), trace: none, under: whole, lit: (s, back, v) => v && v.over ? part(s, v.over - .08, v.over) : 0, draw: wash },
  pen: { name: 'The pen', ms: 4200, back: .3, at: .62, ease: (x) => x, trace: none, under: none, lit: none, draw: pen },
  violet: { name: 'Violet', ms: 950, at: .6, ease: inout, trace: none, under: none, lit: (s) => part(s, .02, .08), draw: violet, beam },
  leaf: { name: 'The leaf', ms: 2900, back: .5, at: .5, ease: (x) => x, trace: none, under: none, lit: none, draw: leaf, margin: 40 },
  lamp: { name: 'The lamp', ms: 3300, back: .32, at: .7, ease: (x) => x, trace: none, under: none, lit: none, draw: lamp }
};

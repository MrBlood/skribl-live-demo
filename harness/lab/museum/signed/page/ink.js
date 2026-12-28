/* THE DRAWING'S OWN INK, MOVED. A drawing and a poem are both lines with their time; here the one becomes the other, the paper is walked along, stepped into
   and painted over. Everything is worked out on 816 by 612, the drawing's own measure. */
const U = 816, V = 612, mix = (a, b, s) => a + (b - a) * s, clamp = (v) => Math.max(0, Math.min(1, v)), part = (s, a, b) => clamp((s - a) / (b - a));
const smooth = (x) => x * x * (3 - 2 * x), inout = (x) => x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2, sine = (x) => .5 - .5 * Math.cos(Math.PI * x);
const rgb = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16)), shade = (a, b, s) => `rgb(${Math.round(mix(a[0], b[0], s))},${Math.round(mix(a[1], b[1], s))},${Math.round(mix(a[2], b[2], s))})`;

/* Every point of some ink, with how much of it has gone by before. `at`: the point at a length, on the stroke it belongs to. */
function lengths(strokes, until) {
  const S = []; let L = 0;
  for (const [col, p] of strokes) {
    if (p[3] > until) break; const q = { col: rgb(col), x: [], y: [], w: [], l: [], from: L, t0: p[3], t1: p[3] };
    for (let i = 0; i < p.length && p[i + 3] <= until; i += 4) { if (i) L += Math.hypot(p[i] - p[i - 4], p[i + 1] - p[i - 3]); q.x.push(p[i]); q.y.push(p[i + 1]); q.w.push(p[i + 2]); q.l.push(L); q.t1 = p[i + 3]; }
    q.to = L; if (L > q.from) S.push(q);
  }
  return { S, L };
}
function on(q, l) {
  const a = q.l; let i = 0, j = a.length - 1; if (l <= a[0]) return [q.x[0], q.y[0], q.w[0]]; if (l >= a[j]) return [q.x[j], q.y[j], q.w[j]];
  while (j - i > 1) { const m = (i + j) >> 1; if (a[m] <= l) i = m; else j = m; } const f = (l - a[i]) / ((a[j] - a[i]) || 1); return [mix(q.x[i], q.x[j], f), mix(q.y[i], q.y[j], f), mix(q.w[i], q.w[j], f)];
}

/* THE SAME INK. The first line drawn becomes the first words written, and so on to the last: each line of the drawing is given as much of the writing as
   its share of all the ink, and is cut only where the pen left one word for the next. A thread knows where each of its points is in the drawing, where in
   the words, and where along the line of writing before any letter rises from it: in the air it is a smooth line, and the letters come as it settles. */
function threads(drawn, written, until, wrote) {
  const D = lengths(drawn, until), W = lengths(written, wrote == null ? Infinity : wrote), out = []; if (!D.L || !W.L) return out;
  const words = []; W.S.forEach((q, i) => { const gap = i ? q.t0 - W.S[i - 1].t1 : 1e9; if (gap > 45) words.push({ from: q.from, to: q.to, S: [] }); const w = words[words.length - 1]; w.to = q.to; w.S.push(q); });
  for (const w of words) {      // the line of the writing under each word, its letters taken out
    w.line = []; const n = Math.max(2, Math.ceil((w.to - w.from) / 9)); for (let i = 0; i <= n; i++) { const l = w.from + (w.to - w.from) * i / n; let k = 0; while (k < w.S.length - 1 && l > w.S[k].to) k++; w.line.push(on(w.S[k], l)); }
    const L = w.line, soft = L.map((_, i) => { let x = 0, y = 0, m = 0; for (let j = Math.max(0, i - 9); j <= Math.min(L.length - 1, i + 9); j++) { const f = 10 - Math.abs(i - j); x += L[j][0] * f; y += L[j][1] * f; m += f; } return [x / m, y / m]; }); w.soft = soft;
    w.under = (l) => { const f = (l - w.from) / ((w.to - w.from) || 1) * (soft.length - 1), i = Math.min(soft.length - 2, Math.max(0, Math.floor(f))); return [mix(soft[i][0], soft[i + 1][0], f - i), mix(soft[i][1], soft[i + 1][1], f - i)]; };
  }
  for (const d of D.S) {
    const g0 = d.from / D.L * W.L, g1 = d.to / D.L * W.L;
    for (const w of words) {
      const a = Math.max(g0, w.from), b = Math.min(g1, w.to); if (b - a < 1) continue;
      let fat = 0; for (const w of d.w) fat += w; fat /= d.w.length;      // (fine enough for the writing, and for the line it was; a broad brush hides its corners)
      const n = Math.max(3, Math.ceil((b - a) / 3.1), Math.ceil((b - a) / W.L * D.L / Math.max(4, Math.min(12, fat * .45)))), F = () => new Float32Array(n), T = { n, col: d.col, x0: F(), y0: F(), w0: F(), x1: F(), y1: F(), w1: F(), bx: F(), by: F(), u: F(), gap: new Uint8Array(n) };
      let was = -1; for (let j = 0; j < n; j++) {
        const l = a + (b - a) * j / (n - 1), p = on(d, l / W.L * D.L); let k = Math.max(0, was); while (k < w.S.length - 1 && l > w.S[k].to + 1e-6) k++;
        const r = on(w.S[k], l), m = w.under(l); T.x0[j] = p[0]; T.y0[j] = p[1]; T.w0[j] = p[2]; T.x1[j] = r[0]; T.y1[j] = r[1]; T.w1[j] = r[2]; T.bx[j] = m[0]; T.by[j] = m[1]; T.u[j] = l / W.L;
        if (j && k !== was && Math.hypot(r[0] - T.x1[j - 1], r[1] - T.y1[j - 1]) > 6) T.gap[j] = 1; was = k;
      }
      out.push(T);
    }
  }
  out.dots = []; let l = 0; for (const [, p] of written) { if (p[3] > (wrote == null ? Infinity : wrote)) break; let len = 0; for (let i = 4; i < p.length; i += 4) len += Math.hypot(p[i] - p[i - 4], p[i + 1] - p[i - 3]); if (len < 4) out.dots.push([p[0], p[1], p[2], l / W.L]); l += len; }
  return out;
}
/* All the threads at one moment: a wave goes along the ink, from the first line to the last, and `band` of it is in the air at once. */
const INK = rgb('#1f1b2e');
function weave(c, list, s, band, to, boil) {      // (`boil`: a page of a flipbook, drawn again by hand, never quite the same)
  const F = s * (1 + band); c.lineCap = 'round'; to = to || INK; let who = 0;
  for (const T of list) {
    let px = 0, py = 0, pq = 0; who++;
    for (let j = 0; j < T.n; j++) {
      const r = clamp((F - T.u[j]) / band), q = smooth(r), up = smooth(part(r, .5, 1)), dx = T.bx[j] - T.x0[j], dy = T.by[j] - T.y0[j], h = .17 * Math.sin(Math.PI * q);
      let x = T.x0[j] + dx * q + dy * h + (T.x1[j] - T.bx[j]) * up, y = T.y0[j] + dy * q - dx * h + (T.y1[j] - T.by[j]) * up;
      if (boil) { x += 1.5 * Math.sin(j * .19 + boil * 2.3 + who) + .7 * Math.sin(j * .53 - boil * 1.7); y += 1.5 * Math.sin(j * .23 - boil * 3.1 + who * 1.3) + .7 * Math.sin(j * .47 + boil * 2.9); }
      if (j) { const m = (q + pq) / 2, w = mix((T.w0[j] + T.w0[j - 1]) / 2, (T.w1[j] + T.w1[j - 1]) / 2, part(m, 0, .55)) * (T.gap[j] ? 1 - part(m, .55, .95) : 1); if (w > .15) { c.lineWidth = w; c.strokeStyle = shade(T.col, to, part(m, .3, 1)); c.beginPath(); c.moveTo(px, py); c.lineTo(x, y); c.stroke(); } }
      px = x; py = y; pq = q;
    }
  }
  c.fillStyle = `rgb(${to.join()})`; for (const [x, y, w, u] of list.dots || []) { const q = part((F - u) / band, .7, 1); if (q > 0) { c.beginPath(); c.arc(x, y, w / 2 * q, 0, 7); c.fill(); } }
}

/* THE DRAWING, COME CLOSE TO. A line keeps its own width at any size, and is rounded between its points, so it never shows corners. `v`: { z, tx, ty, sx, sy }:
   the point tx, ty of the drawing stands at sx, sy, everything z times its size. */
function near(c, strokes, at, v, W, H, pick) {
  c.lineCap = c.lineJoin = 'round'; const X = (x) => (x - v.tx) * v.z + v.sx, Y = (y) => (y - v.ty) * v.z + v.sy, step = 9;
  for (const [col, p] of strokes) {
    if (p[3] > at) break; c.strokeStyle = c.fillStyle = pick ? pick(col) : col; const n = p.length / 4;
    for (let i = 0; i < n && p[i * 4 + 3] <= at; i++) {
      const o = (k, j) => p[Math.max(0, Math.min(n - 1, k)) * 4 + j], x = X(o(i, 0)), y = Y(o(i, 1)), r = o(i, 2) * v.z / 2;
      if (!i || r > 22) { if (x > -r && y > -r && x < W + r && y < H + r) { c.beginPath(); c.arc(x, y, r, 0, 7); c.fill(); } } if (!i) continue;
      const x0 = X(o(i - 1, 0)), y0 = Y(o(i - 1, 1)), m = Math.max(r, 30) + 60; if (Math.max(x, x0) < -m || Math.max(y, y0) < -m || Math.min(x, x0) > W + m || Math.min(y, y0) > H + m) continue;
      const k = Math.min(24, Math.max(1, Math.ceil(Math.hypot(x - x0, y - y0) / step))), w0 = o(i - 1, 2) * v.z, w1 = 2 * r;
      if (k === 1) { c.lineWidth = (w0 + w1) / 2; c.beginPath(); c.moveTo(x0, y0); c.lineTo(x, y); c.stroke(); continue; }
      const ax = X(o(i - 2, 0)), ay = Y(o(i - 2, 1)), bx = X(o(i + 1, 0)), by = Y(o(i + 1, 1)); let px = x0, py = y0;
      for (let j = 1; j <= k; j++) { const t = j / k, t2 = t * t, t3 = t2 * t, f = (a, b, d, e) => .5 * (2 * b + (d - a) * t + (2 * a - 5 * b + 4 * d - e) * t2 + (3 * b - a - 3 * d + e) * t3), qx = f(ax, x0, x, bx), qy = f(ay, y0, y, by); c.lineWidth = mix(w0, w1, t - .5 / k); c.beginPath(); c.moveTo(px, py); c.lineTo(qx, qy); c.stroke(); px = qx; py = qy; }
    }
  }
}

/* A LOADED BRUSH: its mark at one moment, never quite round, and never the same way up twice. */
const BLOB = [1, .95, 1.04, .93, 1.02, .97, 1.05, .94, 1.01, .96, 1.03, .95];
function dab(c, x, y, r, turn) {
  const n = BLOB.length, P = BLOB.map((b, i) => { const a = i / n * 2 * Math.PI + turn; return [x + Math.cos(a) * r * b, y + Math.sin(a) * r * b]; }); c.beginPath();
  for (let i = 0; i < n; i++) { const p = P[i], q = P[(i + 1) % n], m = [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2]; if (!i) { const l = P[n - 1]; c.moveTo((l[0] + p[0]) / 2, (l[1] + p[1]) / 2); } c.quadraticCurveTo(p[0], p[1], m[0], m[1]); } c.closePath(); c.fill();
}

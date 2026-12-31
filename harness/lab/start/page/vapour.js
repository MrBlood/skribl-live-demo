/* A LINE OF HANDWRITING GOES TO VAPOUR. `vapour(canvas, strokes, kind, ink, o)` -> { at(ms), long }: the writing as it is `ms` after it begins to go; at(0) is the writing itself.
 * strokes: [[ [x, y], ... ], ...] in px, o.wide the line's own width, o.box [w, h] what it is drawn in, o.pen the colour it goes by way of, o.ground what it is on. Nothing is random twice: the same writing goes the same way. */
function vapour(canvas, strokes, kind, ink, o) {
  const g = canvas.getContext('2d'), D = canvas.width / o.box[0], R = o.wide / 2; let seed = 7;
  const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; }, out = (q) => 1 - (1 - q) ** 3, part = (t, a, d) => Math.max(0, Math.min(1, (t - a) / d));
  const mix = (a, b, k) => a.map((v, i) => Math.round(v + (b[i] - v) * k)), css = (c, a) => `rgba(${c[0]},${c[1]},${c[2]},${a})`;
  // The writing as short pieces, each with where along the line of it (0 to 1, left to right) it is.
  let x0 = 1 / 0, x1 = -1 / 0; strokes.forEach((s) => s.forEach((p) => { x0 = Math.min(x0, p[0]); x1 = Math.max(x1, p[0]); }));
  const all = strokes.map((s) => { const q = [s[0]]; for (let i = 1; i < s.length; i++) { const a = s[i - 1], b = s[i], n = Math.max(1, Math.round(Math.hypot(b[0] - a[0], b[1] - a[1]) / 1.5)); for (let k = 1; k <= n; k++) q.push([a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n]); } return q; });
  const go = (x) => (x - x0) / (x1 - x0 || 1);
  function clear() { g.setTransform(D, 0, 0, D, 0, 0); g.clearRect(0, 0, o.box[0], o.box[1]); g.lineCap = g.lineJoin = 'round'; }
  function solid(from) {      // (what has not begun to go: its own line, whole)
    g.strokeStyle = css(ink, 1); g.lineWidth = o.wide; g.beginPath();
    all.forEach((q) => { let on = false; q.forEach((p, i) => { if (from(p, i, q)) { if (on) g.lineTo(p[0], p[1]); else g.moveTo(p[0], p[1]); on = true; if (q.length === 1) g.lineTo(p[0] + .01, p[1]); } else on = false; }); }); g.stroke();
  }
  if (kind === 'mist') {      // it comes apart in grains, from its first letter to its last, and they rise and are gone
    const grains = []; all.forEach((q) => q.forEach((p, i) => { p.t = go(p[0]) * 560 + rnd() * 200; for (let k = 0; k < 3; k++) { const a = rnd() * 6.283, d = Math.sqrt(rnd()) * R * .8; grains.push({ x: p[0] + Math.cos(a) * d, y: p[1] + Math.sin(a) * d, r: .55 + rnd() * .75, t: p.t + rnd() * 120, life: 560 + rnd() * 540, up: 12 + rnd() * 30, over: 3 + rnd() * 13, sway: rnd() * 6.283 }); } }));
    return { long: 1900, at(t) { clear(); solid((p) => t < p.t); grains.forEach((b) => { const q = (t - b.t) / b.life; if (q <= 0 || q >= 1) return; const e = out(q), a = (1 - q) ** 1.35; g.fillStyle = css(mix(ink, o.pen, Math.min(1, q * 1.5)), a); g.beginPath(); g.arc(b.x + b.over * e + Math.sin(b.sway + q * 4) * 2.2 * q, b.y - b.up * (q * .55 + e * .45), b.r * (1 - q * .55), 0, 6.283); g.fill(); }); } };
  }
  if (kind === 'steam') {      // the lines themselves loosen, wave and thin out as they rise
    return { long: 1900, at(t) { clear(); all.forEach((q) => { for (let i = 1; i < q.length; i++) { const p = q[i], w = q[i - 1], k = part(t, go(p[0]) * 480, 1300), m = part(t, go(w[0]) * 480, 1300); if (k >= 1) continue; const lift = (v, z) => [v[0] + Math.sin(v[1] * .16 + z * 5) * 7 * z + 9 * z * z, v[1] - 34 * z * z - 5 * z + Math.sin(v[0] * .11 + z * 6) * 4.5 * z]; const a = lift(w, m), b = lift(p, k);
      g.strokeStyle = css(mix(mix(ink, o.pen, Math.min(1, k * 1.4)), o.ground, 1 - (1 - k) ** 1.25), 1); g.lineWidth = Math.max(.35, o.wide * (1 - k * .8)); g.beginPath(); g.moveTo(a[0], a[1]); g.lineTo(b[0], b[1]); g.stroke(); } }); } };
  }
  // dries: it thins where it lies, as water does off a page, and the last of it is a hair
  const n = []; all.forEach((q) => { let v = rnd(); q.forEach((p) => { v += (rnd() - .5) * .22; v = Math.max(0, Math.min(1, v)); p.t = go(p[0]) * 420 + v * 420; }); });
  return { long: 1650, at(t) { clear(); all.forEach((q) => { for (let i = 1; i < q.length; i++) { const p = q[i], w = q[i - 1], k = part(t, p.t, 800); if (k >= 1) continue; g.strokeStyle = css(mix(mix(ink, o.pen, Math.min(1, k * 1.3)), o.ground, k ** 3), 1); g.lineWidth = Math.max(.3, o.wide * (1 - k) ** .8); g.beginPath(); g.moveTo(w[0], w[1]); g.lineTo(p[0], p[1]); g.stroke(); } }); } };
}

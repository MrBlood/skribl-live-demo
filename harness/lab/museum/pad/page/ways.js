/* HOW THE WORDS ARRIVE: the signature's own way, for any drawing and any words. draw(c, v, s) paints any moment between the two, s from 0, the drawing, to 1.
   `v`: W, H, the drawing (`drawn`, up to `at`), its `words`, their `ink`, the paper's `ground`, and where the lines of writing stand (`base`, `wide`, `left`, `cap`, `pitch`). */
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
/* Where the lines of writing stand, so what lies over them can be told. */
function washRows(v) {
  if (v.path) return; v.high = v.pitch * 1.1; v.hairs = Math.max(14, Math.round(v.high / 3.1)); v.path = []; v.base.forEach((y, i) => { if (v.wide[i] > 1) v.path.push({ n: v.path.length, x0: v.left - 30, x1: v.left + v.wide[i] + 24, y: y - v.cap * .42 }); }); v.long = v.path.reduce((a, q) => a + q.x1 - q.x0 + 60, 0) || 1;
}

/* `trace`: how much of the drawing's pale shadow is there; `under`: how much of a painted ground; `lit`: how light the name has to be; `at`: the moment that is its small picture. */
const ARRIVE = {
  ink: { name: 'Ink', ms: 1750, at: .46, ease: (x) => mix(x, smooth(x), .6), traced: true, trace: (s) => clamp(s * 7), under: (s) => mix(1, .15, smooth(clamp(s * 1.7))), lit: () => 0,
    draw(c, v, s) { v.T = v.T || threads(v.drawn, v.words, v.at); weave(c, v.T, s, .42, rgb(v.ink)); }, still(c, v) { lines(c, v.words, Infinity); } }
};

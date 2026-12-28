/* THE LETTERS: any words at all, written in the hands Blooby has (lib/textwrite.js, as it is on the site), each a set of lines with their time. */
const HAND = (() => {
  const T = window.SkriblText, dec = (doc) => {
    const u = doc.u || 1000, g = {}; for (const k in doc.g) { const raw = doc.g[k], out = []; let adv = null, st = 0; if (doc.kind === 'font') { adv = raw[0] / u; st = 1; }
      for (let i = st; i < raw.length; i++) { const p = T.undelta(raw[i], doc.kind === 'hand' ? 3 : 2).map((q) => [q[0] / u, q[1] / u, doc.kind === 'hand' ? q[2] : null, 1]); if (p.length) out.push(p); } g[k] = { lines: out, adv, timed: doc.kind === 'hand' }; }
    return { kind: doc.kind, name: doc.name, x: (doc.x || .7 * u) / u, adv: (doc.adv || 0) / u, g };
  }, F = {}; for (const k in FONTS) F[k] = dec(FONTS[k]);
  const known = new Map(), wide = (s, h) => { const key = h + '|' + s; if (!known.has(key)) known.set(key, s ? T.layoutLine(s, F[h], F.print).width : 0); return known.get(key); }, space = (h) => wide('n n', h) - 2 * wide('n', h);
  function rows(text, h, room) {
    const out = []; for (const para of text.split('\n')) { let row = ''; for (const w of para.split(/( +)/)) { const t = row + w; if (row.trim() && w.trim() && wide(t.trimEnd(), h) > room) { out.push(row); row = w; } else row = t; } out.push(row); } return out;
  }
  /* `o`: hand, cap (a capital's height), pitch (from one line to the next, in capitals), weight, ink, left, top (the first line's foot), W */
  function write(text, o) {
    const R = o.rows || rows(text, o.hand, (o.W - o.left - (o.right == null ? o.left : o.right)) / o.cap), said = R.map((r) => r.trimEnd()), laid = said.map((r, i) => { const l = T.layoutLine(r, F[o.hand], F.print); return { glyphs: l.glyphs, width: l.width, skipped: l.skipped, x: o.left / o.cap, y: o.top / o.cap + i * o.pitch }; });
    const p = said.some(Boolean) ? T.makePlan({ laid, font: F[o.hand], print: F.print, size: o.cap / 612, speed: '4', canvas: { width: 816, height: 612 }, pen: { size: o.weight, color: o.ink } }) : { strokes: [] };
    const last = R.length - 1, tail = R[last].length - said[last].length;
    return { rows: said, words: p.strokes.map((s) => [o.ink, s.flatMap((q) => [+q.x.toFixed(1), +q.y.toFixed(1), q.size, q.t])]), wide: laid.map((l) => l.width * o.cap), base: laid.map((l) => l.y * o.cap), cap: o.cap, pitch: o.pitch * o.cap, left: o.left, caret: [o.left + (laid[last].width + tail * space(o.hand)) * o.cap, laid[last].y * o.cap] };
  }
  function name(text, hand, slant) { const w = write(text, { rows: [text], hand, cap: 73.44, pitch: 1.7, weight: 4, ink: '#000000', left: 0, top: 0, W: 9999 }); return { s: w.words.map(([, p]) => { const q = []; for (let i = 0; i < p.length; i += 4) q.push([p[i], p[i + 1]]); return q; }), wide: w.wide[0], slant }; }
  return { write, name };
})();

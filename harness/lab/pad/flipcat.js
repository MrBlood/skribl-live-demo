// The agreed page's cat, flicking her tail: six pages of a flip, as Flip keeps one on a phone: node flipcat.js (window.KEPTFLIP)
const fs = require('fs'), path = require('path');
const CAT = new Function(fs.readFileSync(path.join(__dirname, '../page/data.js'), 'utf8') + ';return CAT')();
const DX = -104, TAIL = 5, base = [503 + DX, 560], turns = [0, -5, -11, -14, -9, -3];
const frames = turns.map((deg) => {
  const a = deg * Math.PI / 180, strokes = [], groups = [];
  CAT.forEach(([color, p], n) => { for (let i = 0; i < p.length; i += 4) { let x = p[i] + DX, y = p[i + 1];
      if (n === TAIL) { const u = Math.min(1, Math.hypot(x - base[0], y - base[1]) / 120), c = Math.cos(a * u), s = Math.sin(a * u), ax = x - base[0], ay = y - base[1]; x = base[0] + ax * c - ay * s; y = base[1] + ax * s + ay * c; }
      const q = { x: +x.toFixed(2), y: +y.toFixed(2), color, size: p[i + 2], t: p[i + 3], erase: false }; if (!i) q.start = true; strokes.push(q); } groups.push(p.length / 4); });
  return { strokes, strokeGroups: groups, background: '#f6f2ea', hold: 2 };
});
console.log('window.KEPTFLIP=' + JSON.stringify(JSON.stringify({ schemaVersion: 2, version: 2, playbackMode: 'flip', fps: 12, canvasSize: { cssWidth: 612, cssHeight: 612, dpr: 1 }, title: 'Untitled Skribl', savedAt: '2026-12-27T12:00:00.000Z', takes: [{ at: 1798370000000, end: 1798370600000 }], editIdx: 3, bgImage: null, music: null, photo: null, musicMeta: null, frames })) + ';');

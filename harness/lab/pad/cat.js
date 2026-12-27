// The agreed page's cat, as the Pad keeps a drawing on a phone: node cat.js > cat-kept.js (window.KEPT)
const fs = require('fs'), path = require('path');
const CAT = new Function(fs.readFileSync(path.join(__dirname, '../page/data.js'), 'utf8') + ';return CAT')();
const strokes = [], groups = [];
CAT.forEach(([color, p]) => { let n = 0; for (let i = 0; i < p.length; i += 4) { const q = { x: p[i], y: p[i + 1], size: p[i + 2], t: p[i + 3], color }; if (!i) q.start = true; strokes.push(q); n++; } groups.push(n); });
console.log('window.KEPT=' + JSON.stringify(JSON.stringify({ version: 1, writerId: 'lab', savedAt: '2026-12-27T12:00:00.000Z', baseSnapshot: null, takes: [{ at: 1798370000000, from: 0 }], strokes, strokeGroups: groups, redoStrokes: null, redoStrokeGroups: null, canvasSize: { cssWidth: 816, cssHeight: 612 }, background: { color: '#f6f2ea' }, photoMeta: null, musicMeta: null, pauseMode: 'tight' })) + ';');

/* One side of the paper, painted up to a moment: strokes are [colour, [x, y, size, t, ...]] on 816 by 612. */
function paintSide(cv, strokes, at, ground, from) {   // `from`: what is on it already
  const c = cv.getContext('2d'), k = cv.width / (cv.base || 816); from = from || 0; c.setTransform(1, 0, 0, 1, 0, 0);
  if (!from) { c.clearRect(0, 0, cv.width, cv.height); if (ground) { c.fillStyle = ground; c.fillRect(0, 0, cv.width, cv.height); } }
  if (at <= 0) return null;   // nothing yet
  c.setTransform(k, 0, 0, k, 0, 0); c.lineCap = c.lineJoin = 'round'; let tip = null;
  for (const [col, p] of strokes) {
    if (p[3] > at) break;
    if (p[p.length - 1] <= from) { tip = [p[p.length - 4], p[p.length - 3], p[p.length - 2]]; continue; }
    c.strokeStyle = c.fillStyle = col; if (p[3] >= from) { c.beginPath(); c.arc(p[0], p[1], p[2] / 2, 0, 7); c.fill(); }
    for (let i = 4; i < p.length && p[i + 3] <= at; i += 4) { if (p[i + 3] <= from) continue; c.lineWidth = (p[i + 2] + p[i - 2]) / 2; c.beginPath(); c.moveTo(p[i - 4], p[i - 3]); c.lineTo(p[i], p[i + 1]); c.stroke(); tip = [p[i], p[i + 1], p[i + 2]]; }
  }
  return tip;
}
const endOf = (s) => { const p = s[s.length - 1][1]; return p[p.length - 1]; };

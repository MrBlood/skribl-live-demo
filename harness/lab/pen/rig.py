"""A way, looked at a moment at a time: python3 rig.py WAY OUT.png "cat:cat house:house ..." [--n 20] [--back] [--wide 370] [--from .0 --to 1] [--photo] [--dark]
each pair is a drawing (fix/draws.json) and its words (fix/words.json)."""
import sys, json, io, base64, pathlib, argparse, time
from PIL import Image
from playwright.sync_api import sync_playwright
ap = argparse.ArgumentParser(); ap.add_argument('way'); ap.add_argument('out'); ap.add_argument('pairs')
ap.add_argument('--n', type=int, default=20); ap.add_argument('--wide', type=int, default=370); ap.add_argument('--a', type=float, default=0); ap.add_argument('--b', type=float, default=1)
ap.add_argument('--photo', default=''); ap.add_argument('--ground', default='#f6f2ea'); ap.add_argument('--cols', type=int, default=5); ap.add_argument('--w', type=int, default=360); ap.add_argument('--nochip', action='store_true'); ap.add_argument('--bare', action='store_true'); ap.add_argument('--dpr', type=int, default=2); ap.add_argument('--look', default='nib'); ap.add_argument('--at', default='')
A = ap.parse_args()
ROOT = pathlib.Path('/home/user/skribl-live-demo/skribl/static/lib'); FIX = pathlib.Path(__file__).parent / 'fix'
D, W = json.loads((FIX / 'draws.json').read_text()), json.loads((FIX / 'words.json').read_text())
PAGE = """async ([strokes, size, ground, photo]) => {
  const c = document.createElement('canvas'), k = 1600 / size[0]; c.width = 1600; c.height = Math.round(size[1] * k); const x = c.getContext('2d'); x.fillStyle = ground; x.fillRect(0, 0, c.width, c.height);
  if (photo) { const i = new Image(); i.src = photo; await i.decode(); const s = Math.max(c.width / i.width, c.height / i.height); x.drawImage(i, (c.width - i.width * s) / 2, (c.height - i.height * s) / 2, i.width * s, i.height * s); }
  x.setTransform(k, 0, 0, k, 0, 0); x.lineCap = x.lineJoin = 'round'; let p = null;
  for (const q of strokes) { if (q.start) { p = q; x.fillStyle = q.color; x.beginPath(); x.arc(q.x, q.y, q.size / 2, 0, 7); x.fill(); continue; } x.strokeStyle = q.color; x.lineWidth = q.size; x.beginPath(); x.moveTo(p.x, p.y); x.lineTo(q.x, q.y); x.stroke(); p = q; }
  window.PIC = { of: c, x: 0, y: 0, w: c.width, h: c.height }; window.SIZE = size; window.GROUND = ground;
  const lines = []; let s = null; for (const q of strokes) { if (q.start) lines.push(s = { color: q.color, pts: [] }); s.pts.push(q); } window.LINES = lines; return lines.length; }"""
MAKE = """([way, as, wide]) => { const L = SkriblBloobWatch.lay(as, .11), w = way === 'ink' ? null : SkriblWays[way]; if (w && w.ink) { L.ink = w.ink; L.strokes.forEach((s) => { s.color = w.ink; }); }
  const name = (size) => { const pts = []; for (let i = 0; i <= 30; i++) pts.push({ x: size[0] * (.78 + .16 * i / 30), y: size[1] * (.9 + .03 * Math.sin(i * .9)), size: 5 }); return [{ color: '#5d3ce0', pts }]; };
  window.LIFT = SkriblInkLift.make({ way: w, wide, size: L.page, ground: GROUND, picture: PIC, lines: LINES, source: name, words: L, wrote: 1 / 0, pace: as.pace }); }"""
with sync_playwright() as pw:
    b = pw.chromium.launch()
    c = b.new_context(viewport={'width': 500, 'height': 700}, device_scale_factor=A.dpr); p = c.new_page(); errs = []
    p.on('pageerror', lambda e: errs.append(str(e))); p.on('console', lambda m: errs.append(m.text) if m.type in ('error', 'warning') else None)
    p.set_content('<!doctype html><body></body>'); p.evaluate("(l) => { window.SKRIBL_PEN = { look: l }; }", A.look)
    if A.nochip: p.evaluate("() => { const G = HTMLCanvasElement.prototype.getContext; HTMLCanvasElement.prototype.getContext = function (k, ...a) { return String(k).startsWith('webgl') ? null : G.call(this, k, ...a); }; }")
    for f in ('bloobwatch.js', 'inklift.js', *([A.way + '.js'] if A.way != 'ink' else [])): p.add_script_tag(content=(ROOT / f).read_text())
    photo = 'data:image/jpeg;base64,' + base64.b64encode(pathlib.Path(A.photo).read_bytes()).decode() if A.photo else None
    rows = []
    for pair in A.pairs.split():
        d, w = pair.split(':'); size = W[w]['as']['page']
        p.evaluate(PAGE, [[] if A.bare else D[d], size, A.ground, photo]); p.evaluate(MAKE, [A.way, W[w]['as'], A.wide])
        ims, t0 = [], time.time()
        for s in ([float(v) for v in A.at.split(',')] if A.at else [A.a + (A.b - A.a) * n / max(1, A.n - 1) for n in range(A.n)]):
            u = p.evaluate("(s) => LIFT.picture(s).toDataURL('image/png')", s)
            im = Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))).convert('RGB'); ims.append(im.resize((A.w, round(A.w * im.height / im.width)), Image.LANCZOS))
        print(pair, round(time.time() - t0, 1), 's'); rows.append(ims)
    b.close()
H = [r[0].height for r in rows]; lines = sum(-(-len(r) // A.cols) * (h + 6) for r, h in zip(rows, H)); sheet = Image.new('RGB', (A.cols * (A.w + 6) - 6, lines - 6), '#777'); y = 0
for r, h in zip(rows, H):
    for n, im in enumerate(r): sheet.paste(im, ((n % A.cols) * (A.w + 6), y + (n // A.cols) * (h + 6)))
    y += -(-len(r) // A.cols) * (h + 6)
sheet.save(A.out); print(sheet.size, errs[:5])

"""The words painted from what a post keeps, against the editor's own ink: each style, with and without an outline, and what it weighs."""
import json, sys, gzip, io, os
from playwright.sync_api import sync_playwright
from PIL import Image, ImageChops
BASE = sys.argv[1]; OUT = sys.argv[2]; os.makedirs(OUT, exist_ok=True)
POEM = "Nobody asked her.\nShe came with the house,\nthe way the rain does…\nand “stayed” – it’s ok 🙂\n\nЭто тоже слова, of course"
SONG = ("I kept the porch light on for you all winter long, and every night I swept the snow away from both the steps.\n" * 14)[:1550]
HAND = """() => { const g = {}; 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'.split('').forEach((c, i) => { const p = []; for (let k = 0; k < 26; k++) p.push([40 + 30 * Math.sin(k / 4 + i), 60 + 30 * Math.cos(k / 5 + i * 2), 2 + 2 * Math.abs(Math.sin(k / 3)), k * 16]); g[c] = { p, n: [14, 12], b: [0, 0, 100, 100], l: [0.16, 0.334, 0.74, 0.94] }; }); localStorage.setItem('skribl.letters.v1', JSON.stringify({ v: 1, g, l: [0.16, 0.334, 0.74, 0.94] })); }"""
TWO = """async ([text, look, page]) => {
  bloob.laid({ v: 1, at: 1, text, look }); await skriblSide('bloob'); await new Promise((r) => setTimeout(r, 700));
  const W = SkriblSides.words, as = W.writing(), n = W.now(), out = {};
  if (!window.SkriblBloobWatch) await new Promise((ok) => { const s = document.createElement('script'); s.src = '/static/skribl/lib/bloobwatch.js'; s.onload = ok; document.head.appendChild(s); });
  const t0 = performance.now(), laid = SkriblBloobWatch.lay(JSON.parse(JSON.stringify(as))), took = performance.now() - t0;
  const draw = (f) => { const c = document.createElement('canvas'); c.width = as.page[0] * 2; c.height = Math.min(n.tall, as.page[1]) * 2; const x = c.getContext('2d'); x.fillStyle = '#f6f2ea'; x.fillRect(0, 0, c.width, c.height); x.scale(2, 2); f(x); return c.toDataURL('image/png'); };
  out.a = draw((x) => W.picture(x)); out.b = draw((x) => SkriblBloobWatch.paint(x, laid, 0, Infinity));
  out.bytes = JSON.stringify({ text, look: W.look(), as }).length; out.json = JSON.stringify({ text, look: W.look(), as }); out.letters = as.letters.length; out.lines = as.lines.length; out.pens = as.pens; out.pace = as.pace; out.ms = [Math.round(W.length()), Math.round(laid.ms)]; out.took = Math.round(took); out.points = laid.strokes.reduce((a, s) => a + s.pts.length, 0);
  return out; }"""
import base64
with sync_playwright() as p:
    b = p.chromium.launch(); c = b.new_context(viewport={"width": 1280, "height": 860}); pg = c.new_page(); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
    pg.goto(BASE + "/skribl-pad"); pg.evaluate(HAND); pg.reload(); pg.wait_for_function("() => window.__skriblBoot && __skriblBoot.pad"); pg.evaluate("() => skriblLoadSides()"); pg.wait_for_timeout(400)
    for text, tname in ((POEM, "poem"), (SONG, "song")) if len(sys.argv) < 4 else (((POEM, "poem"),) if sys.argv[3] == "poem" else ((SONG, "song"),)):
        for style in ("skribl", "print", "script", "blooby", "yours"):
            for rim in (None, "#ff48b0"):
                if rim and style in ("blooby",): continue
                look = {"style": style, "size": .06 if tname == "poem" else .05, "weight": 5, "speed": 8, "align": "center" if style == "script" else "left", "rim": {"line": 4, "edge": rim}}
                r = pg.evaluate(TWO, [text, look, None])
                a, z = (Image.open(io.BytesIO(base64.b64decode(r[k].split(",")[1]))).convert("RGB") for k in "ab")
                d = ImageChops.difference(a, z); h = d.convert("L").histogram(); far = sum(h[40:]); ink = sum(1 for q in a.convert("L").resize((a.width // 4, a.height // 4)).getdata() if q < 200) * 16
                name = f"{tname}-{style}{'-rim' if rim else ''}"; a.save(f"{OUT}/{name}-a.png"); z.save(f"{OUT}/{name}-b.png")
                gz = len(gzip.compress(r["json"].encode()))
                print(f"{name:<20} far {far:>6} of ink {ink:>7}  max {max(i for i, v in enumerate(h) if v):>3}  {r['bytes']:>7} B, gz {gz:>6}  letters {r['letters']:>3} lines {r['lines']:>3}  ms {r['ms']}  laid in {r['took']} ms, {r['points']} points", flush=True)
    print("errs", errs); b.close()

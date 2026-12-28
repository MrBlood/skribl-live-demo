"""A name signed in the poem's own hand (Text's Script, by the site's own planner), and the stroke under it: the one the site already wears, recorded in the Pad."""
import json
from playwright.sync_api import sync_playwright
R = "/home/user/skribl-live-demo/"
with sync_playwright() as pw:
    b = pw.chromium.launch(); q = b.new_page(); q.set_content("<!doctype html><body></body>"); q.add_script_tag(path=R + "skribl/static/lib/textwrite.js")
    fonts = [json.load(open(R + f"skribl/static/fonts/text-{n}.json")) for n in ("script", "print")]
    out = q.evaluate("""([sc, pr]) => { const T = window.SkriblText, dec = (doc) => { const u = doc.u || 1000, g = {}; for (const k in doc.g) { const raw = doc.g[k], lines = []; let adv = null, st = 0; if (doc.kind === 'font') { adv = raw[0] / u; st = 1; } for (let i = st; i < raw.length; i++) { const p = T.undelta(raw[i], doc.kind === 'hand' ? 3 : 2).map(p => [p[0] / u, p[1] / u, doc.kind === 'hand' ? p[2] : null, 1]); if (p.length) lines.push(p); } g[k] = { lines, adv, timed: doc.kind === 'hand' }; } return { kind: doc.kind, name: doc.name, x: (doc.x || .7 * u) / u, adv: (doc.adv || 0) / u, g }; };
      const f = dec(sc), pl = T.makePlan({ text: 'Juno', font: f, print: dec(pr), size: .12, speed: '1', canvas: { width: 816, height: 612 }, pen: { size: 4, color: '#000' } }); return { box: pl.box, s: pl.strokes.map(s => (s.points || s).map(p => [+p.x.toFixed(2), +p.y.toFixed(2)])) }; }""", fonts); b.close()
tab = json.load(open(R + "harness/tools/flourish_pad.json"))["tab"]["points"]
print(out["box"], len(out["s"]), "strokes", sum(len(s) for s in out["s"]), "points; under it", len(tab), tab[0], tab[-1])
xs, ys = [p[0] for p in tab], [p[1] for p in tab]; x0, x1, y1 = min(xs), max(xs), tab[0][1]
bx = out["box"]; W = bx["x1"] - bx["x0"]; k = W * 1.02 / (x1 - x0)
under = [[round(bx["x0"] - 1 + (p[0] - x0) * k, 2), round(bx["y1"] + 9 + (p[1] - y1) * k, 2), round(p[3] * k, 2)] for p in tab]
json.dump({"name": out["s"], "under": under, "box": bx}, open("sign.json", "w"), separators=(",", ":"))

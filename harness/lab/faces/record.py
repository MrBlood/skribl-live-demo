"""A face drawn through the real Pad in its face mode, and once more over it; or some of a Flip's pages through the real Flip. What the editor recorded is kept.
    record.py pad juno            record.py flip 0,1,2,3"""
import json, pathlib, sys, time
HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = ['/home/user/skribl-live-demo/harness/tools', '/home/user/skribl-live-demo/harness', str(HERE)]
import artdraw, people, browsing
from playwright.sync_api import sync_playwright
BASE = 'http://127.0.0.1:5001'
READ = "() => strokes.map((q) => [+q.x.toFixed(1), +q.y.toFixed(1), +q.size.toFixed(2), Math.round(q.t), q.color, q.erase ? 1 : 0, q.start ? 1 : 0])"
kind, what = sys.argv[1:3]
with sync_playwright() as pw:
    b = pw.chromium.launch(); pg = b.new_context(viewport={'width': 1100, 'height': 1000}).new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    if kind == 'pad':
        browsing.goto(pg, BASE, '/skribl-pad?compose=1&face=1'); pg.wait_for_timeout(1500)
        pg.evaluate("() => { if (window.SkriblHints) SkriblHints.hide(); setTool('pen'); if (window.SkriblPressure) SkriblPressure.setEnabled(true); }")
        lg = pg.evaluate("() => { const s = getCanvasLogicalSize(); return [s.width, s.height]; }"); base, over = people.FACES[what]; sq = (0, 0, 700)      # whole, as somebody draws it: placed in the circle after, as the site does
        b_, o_ = people.placed(base(), sq, lg[0]), people.placed(over(), sq, lg[0])
        artdraw.draw(pg, b_, tempo=1.0, pause_tempo=1.6); n = pg.evaluate("() => strokes.length")
        pg.wait_for_timeout(500); artdraw.draw(pg, o_, tempo=1.0, pause_tempo=1.6, seed=7); pg.wait_for_timeout(300)
        out = dict(size=lg, base=n, strokes=pg.evaluate(READ), paper=pg.evaluate("() => bgColor"))
        pg.locator('#canvas').screenshot(path=str(HERE/f'rec_{what}.png'))
    else:
        browsing.goto(pg, BASE, '/flip'); pg.wait_for_timeout(1200)
        pg.evaluate("() => { if (window.SkriblHints) SkriblHints.hide(); const t = window.SkriblCanvasSizes, id = t.SIZES.find((s) => s.label === '1:1').id, x = document.querySelector(`[data-size='${id}']`); if (x) x.click(); }"); pg.wait_for_timeout(400)
        pg.evaluate(f"() => {{ setBg('{artdraw.PAPER}'); onion = false; if (window.SkriblPressure) SkriblPressure.setEnabled(true); setTool('pen'); }}")
        lg = pg.evaluate("() => [CW, CH]"); pages = {}
        for k, i in enumerate(int(x) for x in what.split(',')):
            if k: pg.evaluate("() => addFrame(false)"); pg.wait_for_timeout(200)
            artdraw.draw(pg, people.placed(people.juno(**people.PAGES[i]), people.ROOM['juno'], lg[0]), seed=1 + i, canvas='#pad', logical=lg, tempo=1.5, pause_tempo=4); pg.wait_for_timeout(250)
            pages[i] = pg.evaluate("(k) => frames[k].strokes.map((q) => [+q.x.toFixed(1), +q.y.toFixed(1), +q.size.toFixed(2), Math.round(q.t), q.color, q.erase ? 1 : 0, q.start ? 1 : 0])", k)
            print(i, len(pages[i]), flush=True)
        out = dict(size=lg, pages=pages); what = 'flip_' + what.replace(',', '_')
    json.dump(out, open(HERE/f'rec_{what}.json', 'w')); print(what, lg, len(out.get('strokes', [])), out.get('base'), out.get('paper'), errs); b.close()

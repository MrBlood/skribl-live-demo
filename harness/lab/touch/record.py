"""Each of them drawn through the real Pad with a real pen: record.py NAME -> NAME.json {w, h, ground, base, touch, goes}"""
import json, pathlib, sys
sys.path[:0] = ['.', '/home/user/skribl-live-demo/harness/tools']
from art import ALL
import artdraw
from playwright.sync_api import sync_playwright
S = pathlib.Path('/tmp/claude-0/s/719999496223/scratchpad'); st = json.loads((S / 'site2/STATE.json').read_text()); base_ = json.loads((S / 'site2/site.json').read_text())['base']
with sync_playwright() as pw:
    b = pw.chromium.launch(); c = b.new_context(viewport={'width': 1280, 'height': 900}); c.add_cookies([{k: v for k, v in q.items() if k in ('name', 'value', 'domain', 'path', 'httpOnly', 'secure', 'sameSite')} for q in st['people']['theo']['cookies']]); c.add_init_script("try { localStorage.setItem('skribl.hello.v1', '1'); sessionStorage.setItem('blooby.splash.launch', '1'); } catch (e) {}")
    pg = c.new_page(); pg.goto(base_ + '/skribl-pad'); pg.wait_for_function("() => !!window.__skriblBoot && !!document.getElementById('sidePill')"); pg.wait_for_timeout(900)
    for n in sys.argv[1:]:
        base, touch, goes, ground = ALL[n](); out = {}
        for part, strokes in (('base', base), ('touch', touch)):
            if n == 'cat' and part == 'base':
                d = json.loads(pathlib.Path('/home/user/skribl-live-demo/skribl/static/help/demos/cat.json').read_text())
            else:
                pg.evaluate("(g) => { loadSkribl({ version: 2, schemaVersion: 2, playbackMode: 'replay', canvasSize: { cssWidth: 816, cssHeight: 612 }, background: { color: g }, frames: [{ strokes: [], strokeGroups: [], background: { color: g } }] }); }", ground); pg.wait_for_timeout(500)
                artdraw.draw(pg, strokes, seed=3 if part == 'base' else 7, tempo=1.5, pause_tempo=2.2); pg.wait_for_timeout(250)
                d = pg.evaluate("() => { if (recording) endRecordingTake(); return serializeSkribl(); }")
            f = d['frames'][0]; out[part] = {'strokes': f['strokes'], 'groups': f.get('strokeGroups')}; cs = d['canvasSize']
            if part == 'base': out['payload'] = {k: v for k, v in d.items() if k in ('version', 'schemaVersion', 'playbackMode', 'canvasSize', 'background', 'frames', 'pauseMode')}
        out.update(w=cs['cssWidth'], h=cs['cssHeight'], ground=ground, goes=goes); pathlib.Path(n + '.json').write_text(json.dumps(out)); print(n, cs, len(out['base']['strokes']), len(out['base']['groups'] or []), len(out['touch']['strokes']), len(out['touch']['groups'] or []), round(max(p['t'] for p in out['touch']['strokes']) / 1000, 1), 's', flush=True)
    b.close()

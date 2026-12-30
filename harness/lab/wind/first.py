"""How a flight's first moment differs from the drawing that was there: python3 first.py WAY pair..."""
import sys, json, io, base64, pathlib
from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright
sys.argv, args = ['rig.py', 'x', 'y', 'cat:cat'], sys.argv[1:]
src = pathlib.Path(__file__).with_name('rig.py').read_text()
ns = {}
PAGE = src.split('PAGE = """')[1].split('"""')[0]; MAKE = src.split('MAKE = """')[1].split('"""')[0]
ROOT = pathlib.Path('/home/user/skribl-live-demo/skribl/static/lib'); FIX = pathlib.Path(__file__).parent / 'fix'
D, W = json.loads((FIX / 'draws.json').read_text()), json.loads((FIX / 'words.json').read_text())
way = args[0]
D['dots'] = [{**q} for q in D['house']] + [{"x": 380, "y": 300, "t": 9999, "color": "#e00000", "size": 26, "start": True}, {"x": 382, "y": 301, "t": 10010, "color": "#e00000", "size": 26}, {"x": 480, "y": 300, "t": 10999, "color": "#e00000", "size": 26, "start": True}, {"x": 480, "y": 300, "t": 11010, "color": "#e00000", "size": 26}]
with sync_playwright() as pw:
    b = pw.chromium.launch(); p = b.new_context(device_scale_factor=2).new_page(); p.set_content('<!doctype html><body></body>')
    for f in ('bloobwatch.js', 'inklift.js', *([way + '.js'] if way != 'ink' else [])): p.add_script_tag(content=(ROOT / f).read_text())
    for pair in args[1:]:
        d, w = pair.split(':'); size = W[w]['as']['page']
        p.evaluate(PAGE, [D[d], size, '#f6f2ea', None]); p.evaluate(MAKE, [way, W[w]['as'], 370])
        get = lambda js, *a: Image.open(io.BytesIO(base64.b64decode(p.evaluate(js, *a).split(',')[1]))).convert('RGB')
        was = get("() => { const c = document.createElement('canvas'), s = LIFT.picture(0); c.width = s.width; c.height = s.height; const x = c.getContext('2d'); x.imageSmoothingQuality = 'high'; x.drawImage(PIC.of, 0, 0, c.width, c.height); return c.toDataURL(); }")
        for s in (0, .02, .06, .1):
            im = get("(s) => LIFT.picture(s).toDataURL()", s)
            dif = ImageChops.difference(was, im).convert('L').point(lambda v: 255 if v > 90 else 0)
            print(way, pair, s, 'unlike by', round(100 * sum(dif.histogram()[200:]) / (im.width * im.height), 3), '% of it')
            if s == .02:
                o = Image.new('RGB', (im.width * 2 + 8, im.height)); o.paste(was, (0, 0)); o.paste(im, (im.width + 8, 0)); o.resize((o.width // 2 * 1, o.height // 2)).save(f'first-{way}-{d}.png')
    b.close()

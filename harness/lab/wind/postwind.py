"""Post drawings whose words come on the wind, on the practice Blooby, through the real Pad and its Post sheet: python3 postwind.py cat oak photo"""
import base64, json, pathlib, sys
from playwright.sync_api import sync_playwright
H = pathlib.Path(__file__).parent; S = H.parent / 'site'; base = json.loads((S / 'site.json').read_text())['base']; st = json.loads((S / 'STATE.json').read_text())
D, W = json.loads((H / 'fix/draws.json').read_text()), json.loads((H / 'fix/words.json').read_text())
CAT = json.loads(pathlib.Path('/home/user/skribl-live-demo/skribl/static/help/demos/cat.json').read_text())
def payload(strokes, size=(816, 612), ground='#f6f2ea', photo=None):
    groups = []
    for p in strokes: groups.append(1) if p.get('start') else groups.__setitem__(-1, groups[-1] + 1)
    f = {'strokes': strokes, 'strokeGroups': groups, 'background': {'color': ground}, **({'photo': photo} if photo else {})}
    return {'frames': [f], 'background': {'color': ground}, 'canvasSize': {'cssWidth': size[0], 'cssHeight': size[1]}, 'playbackMode': 'replay', 'version': 2, 'schemaVersion': 2}
PH = {'data': 'data:image/jpeg;base64,' + base64.b64encode((H / 'photo.jpg').read_bytes()).decode(), 'name': 't.jpg', 'fit': 'cover', 'offset': {'x': .5, 'y': .5}, 'zoom': 1, 'opacity': 1, 'blur': 0}
HEART = [{'x': 300 + 0 * i, 'y': 0} for i in range(0)]
WHAT = {'cat': (CAT, 'cat', 'She lives here'), 'oak': (payload(D['oak']), 'long', 'The oak on the hill'), 'photo': (payload([{'x': 300 + i * 3, 'y': 150 - 26 * __import__('math').sin(i / 6), 't': i * 12, 'color': '#fff4e3', 'size': 7, **({'start': True} if not i else {})} for i in range(60)], photo=PH), 'house', 'Tuesday morning'), 'house': (payload(D['house']), 'house', 'Come round')}
out = json.loads((H / 'posted.json').read_text()) if (H / 'posted.json').exists() else {}
with sync_playwright() as pw:
    b = pw.chromium.launch(); ctx = b.new_context(viewport={'width': 402, 'height': 812}, is_mobile=True, has_touch=True, device_scale_factor=2)
    ctx.add_cookies([{k: v for k, v in c.items() if k in ('name', 'value', 'domain', 'path', 'httpOnly', 'secure', 'sameSite')} for c in st['people']['mira']['cookies']])
    ctx.add_init_script("try { localStorage.setItem('skribl.hello.v1', '1'); sessionStorage.setItem('blooby.splash.launch', '1'); } catch (e) {}")
    for n in sys.argv[1:]:
        p, w, title = WHAT[n]; pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200])); pg.on('console', lambda m: errs.append(m.text[:200]) if m.type == 'error' else None)
        pg.goto(base + '/skribl-pad'); pg.wait_for_function("() => !!window.__skriblBoot && !!document.getElementById('sidePill')"); pg.wait_for_timeout(400)
        pg.evaluate("(p) => { loadSkribl(p); }", {**p, 'bloob': {k: v for k, v in W[w].items() if k != 'as'}})
        pg.wait_for_function("() => (window.bloob || bloob).kept()"); pg.wait_for_timeout(500)
        pg.locator('#postBtn').tap(); pg.wait_for_function("() => [...document.querySelectorAll('#postComes .post-comes-pic')].every((e) => e.firstElementChild)", timeout=20000)
        pg.locator('#postChoice-comes').tap(); pg.wait_for_timeout(500)
        pg.locator('#postComes [data-comes=wind]').tap(); pg.wait_for_timeout(600); pg.screenshot(path=str(H / f'sheet-{n}.png'))
        pg.wait_for_function("() => !document.querySelector('.post-words').hidden && !document.querySelector('#postPreview .skribl-lift')", timeout=15000)
        pg.fill('#postTitleInput', title); pg.locator('#postSubmitBtn').tap(); pg.wait_for_url('**/p/**', timeout=25000)
        out[n] = pg.url.split('/p/')[1].split('#')[0].split('?')[0]; print(n, out[n], errs); pg.close(); (H / 'posted.json').write_text(json.dumps(out))
    b.close()
(H / 'posted.json').write_text(json.dumps(out))

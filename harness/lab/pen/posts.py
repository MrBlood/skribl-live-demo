"""Three people sign, and post a drawing whose words come by the pen, through the real Pad and its Post sheet: posts.py [cat coffee jelly kite]. Kept in posted.json"""
import base64, json, math, pathlib, sys
from playwright.sync_api import sync_playwright
H = pathlib.Path(__file__).parent; S = H.parent / 'site'; R = pathlib.Path('/home/user/skribl-live-demo'); base = json.loads((S / 'site.json').read_text())['base']; st = json.loads((S / 'STATE.json').read_text())
sys.path[:0] = [str(R), str(H)]
from social import signature as sg
from kite import cat as smooth
A = H.parent / 'lab/harness/lab/museum/posts/page/a'
def unpack(f):
    d = json.loads((A / f).read_text()); d = d.get('skribl') or d
    for fr in d['frames']:
        out, groups = [], []
        for more, v in fr.pop('_s', []):
            x = y = s = t = 0; groups.append(len(v) // 4)
            for i in range(0, len(v), 4):
                x += v[i]; y += v[i + 1]; s += v[i + 2]; t += v[i + 3]; p = {'x': x / 10, 'y': y / 10, 'size': s / 100, 't': t}
                for k in more:
                    if not i or k == 'color': p[k] = more[k]
                if not i: p['start'] = True
                out.append(p)
        fr['strokes'], fr['strokeGroups'] = out, groups
    return {k: d[k] for k in ('frames', 'background', 'canvasSize', 'playbackMode', 'pauseMode', 'version', 'schemaVersion') if k in d}
demo = lambda n: json.loads((R / f'skribl/static/help/demos/{n}.json').read_text())
WHAT = {
 'cat': ('theo', lambda: demo('cat'), "She found the warm spot\nbefore I did, and looked at me\nas if I had been late.", {'style': 'script', 'size': .062}, 'The warm spot'),
 'coffee': ('mira', lambda: unpack('66.json'), "Monday came in\ntoo hot to drink.\nI gave it a boat\nand waited.", {'style': 'script', 'size': .078}, 'Monday'),
 'jelly': ('juno', lambda: demo('jellyfish'), "All night it opens\nand closes, a small lamp\ngoing nowhere, gladly.", {'style': 'script', 'size': .066, 'ink': '#3a2690'}, 'Lamp'),
 'kite': ('mira', lambda: unpack('135.json'), "You can let go\nof almost\nanything.\n\nNot this.", {'style': 'skribl', 'size': .085}, 'Hold on')}
SIGNS = json.loads((H / 'signs.json').read_text()) if (H / 'signs.json').exists() else {}
out = json.loads((H / 'posted.json').read_text()) if (H / 'posted.json').exists() else {}
with sync_playwright() as pw:
    b = pw.chromium.launch(); ctxs = {}
    def somebody(who):
        if who in ctxs: return ctxs[who]
        c = ctxs[who] = b.new_context(viewport={'width': 402, 'height': 812}, is_mobile=True, has_touch=True, device_scale_factor=2)
        c.add_cookies([{k: v for k, v in q.items() if k in ('name', 'value', 'domain', 'path', 'httpOnly', 'secure', 'sameSite')} for q in st['people'][who]['cookies']])
        c.add_init_script("try { localStorage.setItem('skribl.hello.v1', '1'); sessionStorage.setItem('blooby.splash.launch', '1'); } catch (e) {}"); return c
    for n in sys.argv[1:] or list(WHAT):
        who, make, text, look, title = WHAT[n]; ctx = somebody(who); p = make()
        if who in SIGNS and ('signed ' + who) not in out:
            pg = ctx.new_page(); pg.goto(base + '/you/edit'); pg.wait_for_timeout(700)
            got = pg.evaluate("""async (name) => { const t = document.querySelector('meta[name="social-csrf"]'), h = { 'Content-Type': 'application/json', 'X-Social-CSRF': t.content }; const r = await fetch('/you/signature', { method: 'POST', headers: h, body: JSON.stringify({ name }) }); return [r.status, (await r.text()).slice(0, 160)]; }""", SIGNS[who])
            print('signed', who, got); out['signed ' + who] = got[0] == 200; pg.close()
        pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200])); pg.on('console', lambda m: errs.append(m.text[:200]) if m.type == 'error' else None)
        pg.goto(base + '/skribl-pad'); pg.wait_for_function("() => !!window.__skriblBoot && !!document.getElementById('sidePill')"); pg.wait_for_timeout(500)
        pg.evaluate("(p) => { loadSkribl(p); }", {**p, 'bloob': {'v': 1, 'text': text, 'look': {'speed': 8, **look}}})
        pg.wait_for_function("() => (window.bloob || bloob).kept()"); pg.wait_for_timeout(700)
        pg.locator('#postBtn').tap(); pg.wait_for_function("() => { const t = [...document.querySelectorAll('#postComes .post-comes-pic')]; return t.length && t.every((e) => e.firstElementChild); }", timeout=25000)
        pg.locator('#postChoice-comes').tap(); pg.wait_for_timeout(500); t = pg.locator('#postComes [data-comes=pen]'); t.scroll_into_view_if_needed(); pg.wait_for_timeout(300); t.tap(); pg.wait_for_timeout(2600); pg.screenshot(path=str(H / f'sheet-{n}.png'))
        pg.wait_for_function("() => !document.querySelector('.post-words').hidden && !document.querySelector('#postPreview .skribl-lift')", timeout=20000)
        pg.fill('#postTitleInput', title); pg.locator('#postSubmitBtn').tap(); pg.wait_for_url('**/p/**', timeout=25000)
        out[n] = pg.url.split('/p/')[1].split('#')[0].split('?')[0]; print(n, out[n], errs[:3]); pg.close(); (H / f'posted-{n}.json').write_text(json.dumps(out))
    b.close()

import json, pathlib, sys
from playwright.sync_api import sync_playwright
S = pathlib.Path('/tmp/claude-0/s/719999496223/scratchpad'); st = json.loads((S / 'site2/STATE.json').read_text()); base = json.loads((S / 'site2/site.json').read_text())['base']
WHO = {'boat': ('juno', 'Small boat'), 'dandelion': ('mira', 'Make a wish'), 'cat': ('theo', 'Pet her'), 'night': ('juno', 'Somebody’s home')}
n = sys.argv[1]; who, title = WHO[n]; d = json.loads(pathlib.Path(n + '.json').read_text())
with sync_playwright() as pw:
    b = pw.chromium.launch(); c = b.new_context(viewport={'width': 402, 'height': 812}, is_mobile=True, has_touch=True, device_scale_factor=2); c.add_cookies([{k: v for k, v in q.items() if k in ('name', 'value', 'domain', 'path', 'httpOnly', 'secure', 'sameSite')} for q in st['people'][who]['cookies']]); c.add_init_script("try { localStorage.setItem('skribl.hello.v1', '1'); sessionStorage.setItem('blooby.splash.launch', '1'); } catch (e) {}")
    pg = c.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200])); pg.goto(base + '/skribl-pad'); pg.wait_for_function("() => !!window.__skriblBoot && !!document.getElementById('sidePill')"); pg.wait_for_timeout(600)
    pg.evaluate("(p) => { loadSkribl(p); }", d['payload']); pg.wait_for_timeout(800); pg.locator('#postBtn').tap(); pg.wait_for_function("() => { const t = document.getElementById('postTitleInput'); return t && t.getClientRects().length; }"); pg.wait_for_timeout(900)
    pg.fill('#postTitleInput', title); pg.wait_for_timeout(300); pg.locator('#postSubmitBtn').tap(); pg.wait_for_url('**/p/**', timeout=30000); pid = pg.url.split('/p/')[1].split('#')[0].split('?')[0]; pathlib.Path(f'posted-{n}.json').write_text(json.dumps({n: pid})); print(n, pid, errs[:2]); b.close()

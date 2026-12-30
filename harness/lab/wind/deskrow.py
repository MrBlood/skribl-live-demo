"""The Post sheet on the owner's computer's window (1504 by 744), the row of ways up: what fits, light and dark."""
import json, pathlib
from playwright.sync_api import sync_playwright
H = pathlib.Path(__file__).parent; S = H.parent / 'site'; base = json.loads((S / 'site.json').read_text())['base']; st = json.loads((S / 'STATE.json').read_text())
W = json.loads((H / 'fix/words.json').read_text()); CAT = json.loads(pathlib.Path('/home/user/skribl-live-demo/skribl/static/help/demos/cat.json').read_text())
with sync_playwright() as pw:
    b = pw.chromium.launch()
    for th in ('light', 'dark'):
        ctx = b.new_context(viewport={'width': 1504, 'height': 744}, color_scheme=th); ctx.add_cookies([{k: v for k, v in c.items() if k in ('name', 'value', 'domain', 'path', 'httpOnly', 'secure', 'sameSite')} for c in st['people']['mira']['cookies']])
        ctx.add_init_script("try { localStorage.setItem('skribl.hello.v1', '1'); sessionStorage.setItem('blooby.splash.launch', '1'); } catch (e) {}")
        pg = ctx.new_page(); pg.goto(base + '/skribl-pad'); pg.wait_for_function("() => !!window.__skriblBoot && !!document.getElementById('sidePill')"); pg.wait_for_timeout(400)
        pg.evaluate("(p) => { loadSkribl(p); }", {**CAT, 'bloob': {k: v for k, v in W['cat'].items() if k != 'as'}}); pg.wait_for_function("() => (window.bloob || bloob).kept()"); pg.wait_for_timeout(500)
        pg.locator('#postBtn').click(); pg.wait_for_function("() => [...document.querySelectorAll('#postComes .post-comes-pic')].every((e) => e.firstElementChild)", timeout=20000)
        pg.locator('#postChoice-comes').click(); pg.wait_for_timeout(700)
        print(th, json.dumps(pg.evaluate("""() => { const r = document.querySelector('.post-comes-row'), s = document.getElementById('postSheet').getBoundingClientRect(), a = r.getBoundingClientRect(); return { sheet: [s.left, s.top, s.width, s.height].map(Math.round), row: [a.left, a.width].map(Math.round), wide: [r.clientWidth, r.scrollWidth], tiles: [...r.children].map((e) => { const q = e.getBoundingClientRect(); return [e.dataset.comes, Math.round(q.left - a.left), Math.round(q.width)]; }) }; }""")))
        pg.screenshot(path=str(H / f'desk-{th}.png'), clip={'x': 480, 'y': 0, 'width': 544, 'height': 744}); ctx.close()
    b.close()

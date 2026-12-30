"""The wind in full screen, a phone and a desk, at five moments: python3 full.py POST NAME"""
import io, json, pathlib, sys
from PIL import Image
from playwright.sync_api import sync_playwright
H = pathlib.Path(__file__).parent; S = H.parent / 'site'; base = json.loads((S / 'site.json').read_text())['base']; st = json.loads((S / 'STATE.json').read_text())
src = pathlib.Path('/home/user/skribl-live-demo/harness/tools/wayfilm.py').read_text(); HELD = src.split('HELD = """')[1].split('"""')[0]; NAME = "[data-skribl-name]"
with sync_playwright() as pw:
    b = pw.chromium.launch()
    for where, kw in (('phone', dict(viewport={'width': 402, 'height': 812}, is_mobile=True, has_touch=True, device_scale_factor=2)), ('desk', dict(viewport={'width': 1504, 'height': 744}))):
        ctx = b.new_context(**kw); ctx.add_cookies([{k: v for k, v in c.items() if k in ('name', 'value', 'domain', 'path', 'httpOnly', 'secure', 'sameSite')} for c in st['people']['mira']['cookies']]); ctx.add_init_script(HELD)
        pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200])); pg.goto(f'{base}/p/{sys.argv[1]}'); pg.wait_for_selector(NAME)
        pg.evaluate("(n) => { const L = document.querySelector(n).nextElementSibling._skriblInline; return L.load().then(() => L.seek(1e9)); }", NAME); pg.wait_for_timeout(3000)
        pg.locator(".post-page [aria-label*='ull screen']").first.click(); pg.wait_for_timeout(900); pg.evaluate("() => document.querySelector('.skribl-post-stage').classList.add('chrome-asleep')"); pg.wait_for_timeout(500)
        pg.evaluate("() => { HOLD = true; }"); (pg.locator(NAME).first.tap if where == 'phone' else pg.locator(NAME).first.click)(); pg.wait_for_function("() => !!document.querySelector('.skribl-lift')", polling=40)
        ims, at = [], 0
        for s in (.12, .3, .42, .55, .72):
            pg.evaluate("(n) => { for (let i = 0; i < n; i++) frame(16); }", round((s - at) * 2600 / 16)); at = s; pg.wait_for_timeout(80); ims.append(Image.open(io.BytesIO(pg.screenshot())).convert('RGB'))
        pg.evaluate("() => letGo()"); pg.wait_for_function("() => !document.querySelector('.skribl-lift')"); pg.wait_for_timeout(300)
        w = 300 if where == 'phone' else 700; h = round(w * ims[0].height / ims[0].width); o = Image.new('RGB', (5 * (w + 6), h) if where == 'phone' else (3 * (w + 6), 2 * (h + 6)), '#777')
        for k, im in enumerate(ims): o.paste(im.resize((w, h), Image.LANCZOS), (k * (w + 6), 0) if where == 'phone' else ((k % 3) * (w + 6), (k // 3) * (h + 6)))
        o.save(str(H / f'full-{sys.argv[2]}-{where}.png')); print(where, errs, 'left behind:', pg.evaluate("() => { const st = document.querySelector('.skribl-post-stage'); return [!!st._sky, [...st.children].filter((e) => e.tagName === 'CANVAS').length]; }")); ctx.close()
    b.close()

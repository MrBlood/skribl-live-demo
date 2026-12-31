"""The Flower as built, on the Pad, looked at in an engine: how long its frames are as it opens and as a finger goes round it, and pictures of it (handed back in the log).
    SKRIBL_BASE=... ENG=webkit python look.py"""
import base64, io, json, math, os
from PIL import Image
from playwright.sync_api import sync_playwright
BASE = os.environ.get('SKRIBL_BASE', 'http://127.0.0.1:5001'); ENG = os.environ.get('ENG', 'webkit'); ims = []; errs = []
FR = "(n) => { window.GOT = new Promise((ok) => { const f = []; let l = 0; requestAnimationFrame(function go(t) { if (l) f.push(t - l); l = t; f.length < n ? requestAnimationFrame(go) : ok(f.sort((a, b) => a - b).map((v) => Math.round(v))); }); }); }"
say = lambda what, f: print(f"FRAMES {ENG} {what}: half under {f[len(f) // 2]} ms, nine in ten under {f[int(len(f) * .9)]}, the longest {f[-1]}")
with sync_playwright() as pw:
    b = getattr(pw, ENG).launch()
    for th in ('light', 'dark'):
        c = b.new_context(viewport={'width': 402, 'height': 812}, is_mobile=True, has_touch=True, device_scale_factor=3, color_scheme=th); c.add_init_script("try { localStorage.setItem('skribl.hello.v1', '1'); localStorage.setItem('skribl.hello.v2', '1'); localStorage.setItem('blooby.hello.v1', '1'); } catch (e) {}")
        pg = c.new_page(); pg.on('pageerror', lambda e: errs.append(str(e))); pg.goto(BASE + '/skribl-pad'); pg.wait_for_function("() => !!window.SkriblFlower", timeout=30000); pg.evaluate("() => document.documentElement.style.setProperty('--home-bar', '34px')"); pg.wait_for_timeout(900)
        snap = lambda: ims.append(Image.open(io.BytesIO(pg.screenshot())).convert('RGB').resize((603, 1218)))
        pg.locator('#penToolBtn').tap(); pg.wait_for_timeout(900); snap()
        pg.evaluate(FR, 60); pg.locator('.color-custom-wrap .fl-door').first.tap(); say(th + ', as it opens', pg.evaluate('() => GOT')); pg.wait_for_timeout(500); snap()
        x, y, R = pg.evaluate("() => { const r = document.querySelector('.fl-way').getBoundingClientRect(); return [r.left + r.width / 2, r.bottom, r.width / 2]; }")
        pg.evaluate(FR, 90); pg.mouse.move(x - R * .8, y); pg.mouse.down()
        for i in range(75): pg.mouse.move(x + math.cos(math.pi + i / 12) * R * .8, y + math.sin(math.pi + i / 12) * R * .8); pg.wait_for_timeout(10)
        say(th + ', under a finger', pg.evaluate('() => GOT')); pg.wait_for_timeout(200); snap(); pg.mouse.up()
        A = R + 32; pg.mouse.move(x + A, y); pg.mouse.down()
        for i in range(20): pg.mouse.move(x + math.cos(i / 40) * A, y + math.sin(i / 40) * A); pg.wait_for_timeout(16)
        pg.wait_for_timeout(300); snap(); pg.mouse.up(); c.close()
        # The papers' own, in the tray over an empty canvas.
        c = b.new_context(viewport={'width': 402, 'height': 812}, is_mobile=True, has_touch=True, device_scale_factor=3, color_scheme=th); c.add_init_script("try { localStorage.setItem('skribl.hello.v1', '1'); localStorage.setItem('skribl.hello.v2', '1'); localStorage.setItem('blooby.hello.v1', '1'); } catch (e) {}")
        pg = c.new_page(); pg.on('pageerror', lambda e: errs.append(str(e))); pg.goto(BASE + '/skribl-pad'); pg.wait_for_function("() => !!window.SkriblFlower", timeout=30000); pg.evaluate("() => document.documentElement.style.setProperty('--home-bar', '34px')"); pg.wait_for_timeout(2600)
        pg.locator('#paperBtn').tap(); pg.wait_for_timeout(700); snap(); pg.evaluate(FR, 50); pg.locator('.paper-any .fl-door').tap(); say(th + ", the papers', as it opens", pg.evaluate('() => GOT')); pg.wait_for_timeout(700)
        x, y, R = pg.evaluate("() => { const r = document.querySelector('.fl-way').getBoundingClientRect(); return [r.left + r.width / 2, r.bottom, r.width / 2]; }")
        pg.evaluate(FR, 90); pg.mouse.move(x - R * .5, y); pg.mouse.down()
        for i in range(75): pg.mouse.move(x + math.cos(math.pi + i / 12) * R * .5, y + math.sin(math.pi + i / 12) * R * .5); pg.wait_for_timeout(10)
        say(th + ", the papers', under a finger", pg.evaluate('() => GOT')); pg.wait_for_timeout(200); snap(); pg.mouse.up(); pg.locator('.fl-done').tap(); pg.wait_for_timeout(700); snap(); c.close()
    b.close()
print('ERRORS', json.dumps(errs))
o = Image.new('RGB', (len(ims) * 615 - 12, 1218), (90, 80, 120)); [o.paste(m, (i * 615, 0)) for i, m in enumerate(ims)]
if os.environ.get('SAVE'): o.save(os.environ['SAVE'])
f = io.BytesIO(); o.save(f, 'JPEG', quality=80); t = base64.b64encode(f.getvalue()).decode()
if not os.environ.get('SAVE'):
    for i in range(0, len(t), 3000): print(f'PIC {i // 3000:04d} {t[i:i + 3000]}')

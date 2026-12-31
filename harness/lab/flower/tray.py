"""The papers' tray with the Flower in it, pressed and pictured: phone and desk, light and dark."""
import json, math, pathlib, sys
R = pathlib.Path(__file__).resolve().parents[3]; sys.path[:0] = [str(R / 'harness/tools'), str(R / 'harness')]
import ownphone
from playwright.sync_api import sync_playwright
H = pathlib.Path(__file__).resolve().parent; PORT = sys.argv[1]; which = sys.argv[2:] or ['phone-light']
with sync_playwright() as pw:
    b = pw.chromium.launch()
    for w in which:
        dev, th = w.split('-'); path = '/flip' if dev == 'flip' else '/skribl-pad'
        if dev == 'desk': c = b.new_context(viewport={'width': 1440, 'height': 900}, device_scale_factor=2, color_scheme=th)
        elif dev == 'small': c = b.new_context(viewport={'width': 320, 'height': 568}, is_mobile=True, has_touch=True, device_scale_factor=2, color_scheme=th)
        elif dev == 'side': c = b.new_context(viewport={'width': 844, 'height': 390}, is_mobile=True, has_touch=True, device_scale_factor=2, color_scheme=th)
        else: c = b.new_context(color_scheme=th, **ownphone.SCREEN); ownphone.dress(c)
        c.add_init_script("try { localStorage.setItem('skribl.hello.v1', '1'); localStorage.setItem('skribl.hello.v2', '1'); localStorage.setItem('blooby.hello.v1', '1'); } catch (e) {}")
        pg = c.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: m.type == 'error' and errs.append(m.text[:160]))
        if dev in ('phone', 'flip'): ownphone.frame(pg)
        pg.goto(f'http://127.0.0.1:{PORT}{path}'); pg.wait_for_function("() => window.SkriblFlower", timeout=20000); pg.wait_for_timeout(2600)
        go = (lambda q: pg.locator(q).first.click()) if dev == 'desk' else (lambda q: pg.locator(q).first.tap())
        T = "() => { const t = document.getElementById('paperTray'), r = t.getBoundingClientRect(), f = document.getElementById('paperBtn').getBoundingClientRect(), v = getComputedStyle(t, '::after'); return { tray: [r.left, r.top, r.width, r.height].map(Math.round), hidden: t.hidden, fan: Math.round(f.left + f.width / 2), v: Math.round(r.left + 1 + parseFloat(v.left) + parseFloat(v.width) / 2), bg: typeof bgColor === 'undefined' ? '' : bgColor, up: SkriblFlower.up(), wide: Math.max(0, document.documentElement.scrollWidth - innerWidth) }; }"
        snap = lambda n: pg.screenshot(path=str(H / f'tray-{w}-{n}.png'))
        go('#paperBtn'); pg.wait_for_timeout(600); print(w, 'papers', json.dumps(pg.evaluate(T))); snap(1)
        go('.paper-any .fl-door'); pg.wait_for_timeout(1300); print(w, 'flower', json.dumps(pg.evaluate(T))); snap(2)
        x, y, r = pg.evaluate("() => { const r = document.querySelector('.fl-way').getBoundingClientRect(); return [r.left + r.width / 2, r.bottom, r.width / 2]; }")
        pg.mouse.move(x + r * .3, y + r * .74); pg.mouse.down(); [ (pg.mouse.move(x + math.cos(1.2 + i / 20) * r * .55, y + math.sin(1.2 + i / 20) * r * .55), pg.wait_for_timeout(14)) for i in range(20)]; pg.wait_for_timeout(300); print(w, 'slid', json.dumps(pg.evaluate(T))); snap(3); pg.mouse.up(); pg.wait_for_timeout(200)
        go('.fl-done'); pg.wait_for_timeout(700); print(w, 'done', json.dumps(pg.evaluate(T)), 'left', pg.evaluate("() => [document.querySelectorAll('.fl').length, document.getElementById('paperTray').className, document.getElementById('paperTray').style.minHeight]")); snap(4)
        go('#paperBtn'); pg.wait_for_timeout(600); print(w, 'papers again', json.dumps(pg.evaluate(T)), errs); snap(5); c.close()
    b.close()

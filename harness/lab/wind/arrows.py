import json, pathlib
from playwright.sync_api import sync_playwright
src = pathlib.Path('deskrow.py').read_text().replace("for th in ('light', 'dark'):", "for th in ('light',):").replace("        print(th, json.dumps(", """        SEE = "() => { const r = document.querySelector('.post-comes-row'), a = r.getBoundingClientRect(); return [Math.round(r.scrollLeft), [...document.querySelectorAll('.post-comes-go')].map((b) => getComputedStyle(b).display), [...r.children].map((e) => { const q = e.getBoundingClientRect(); return +(Math.max(0, Math.min(q.right, a.right) - Math.max(q.left, a.left)) / q.width).toFixed(2); })]; }"
        print('at rest', pg.evaluate(SEE)); pg.locator('.post-comes-go[data-go="1"]').click(); pg.wait_for_timeout(600); print('›', pg.evaluate(SEE)); pg.screenshot(path='desk-end.png', clip={'x': 480, 'y': 460, 'width': 544, 'height': 170})
        pg.locator('.post-comes-go[data-go="-1"]').click(); pg.wait_for_timeout(600); print('‹', pg.evaluate(SEE))
        r = pg.locator('.post-comes-row').bounding_box(); pg.mouse.move(r['x'] + 100, r['y'] + 40); pg.mouse.wheel(0, 120); pg.wait_for_timeout(200); print('wheel', pg.evaluate(SEE)); pg.mouse.wheel(0, -200); pg.wait_for_timeout(200); print('wheel back', pg.evaluate(SEE))
        pg.locator('#postComes [data-comes=wind]').click(); pg.wait_for_timeout(700); print('picked', pg.evaluate(SEE)); pg.wait_for_function("() => !document.querySelector('.post-words').hidden && !document.querySelector('#postPreview .skribl-lift')", timeout=15000)
        for k in range(3): pg.keyboard.press('Shift+Tab')
        print('by the keys', pg.evaluate("() => document.activeElement.dataset.comes || document.activeElement.className"), pg.evaluate(SEE))
        print(th, json.dumps(""")
exec(compile(src.replace('Path(__file__)', "Path('/tmp/claude-0/s/651654901693/scratchpad/wind/deskrow.py')"), 'a', 'exec'))

"""When "Draw anything" is gone, counted from the page's load, in the check's own two pages: as served, and with its stylesheets put through a route."""
import re, sys, time
from playwright.sync_api import sync_playwright
BASE = 'http://127.0.0.1:5012'; SLOW = float(sys.argv[1]) if len(sys.argv) > 1 else 0; CPU = float(sys.argv[2]) if len(sys.argv) > 2 else 0
CALM = "*,*::before,*::after{transition:none!important;animation:none!important;caret-color:auto!important}"
def one(b, path, raw):
    ctx = b.new_context(viewport={"width": 390, "height": 844}, reduced_motion="reduce"); p = ctx.new_page()
    if raw:
        def sw(route):
            time.sleep(SLOW); resp = route.fetch(url=route.request.url.split("?")[0]); route.fulfill(response=resp, body=resp.body())
        p.route(re.compile(r".*\.css(\?.*)?$"), sw)
    if CPU: ctx.new_cdp_session(p).send('Emulation.setCPUThrottlingRate', {'rate': CPU})
    p.clock.set_fixed_time(time.time())
    p.goto(BASE + path, wait_until="load"); t = time.monotonic()
    p.add_style_tag(content=CALM)
    p.wait_for_function("() => { const w = document.querySelector('.canvas-empty-hand'); return w && w.getAttribute('data-state') === 'gone'; }", polling=10, timeout=15000)
    took = round((time.monotonic() - t) * 1000); ctx.close(); return took
with sync_playwright() as pw:
    b = pw.chromium.launch()
    for path in ('/skribl-pad', '/flip'):
        print(path, 'as served', [one(b, path, False) for _ in range(3)], '| through the route', [one(b, path, True) for _ in range(3)])
    b.close()

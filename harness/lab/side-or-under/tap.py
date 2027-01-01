"""The tool's own tap on the rainbow, so many ms after its drawer was opened: does it move the page?"""
import sys, json
sys.path[:0] = ["/home/user/skribl-live-demo", "/home/user/skribl-live-demo/harness"]
import waits
from playwright.sync_api import sync_playwright
PEN = ".color-custom-wrap .fl-door"
SPY = "(() => { window.INTO = []; for (const n of ['scrollIntoView', 'scrollIntoViewIfNeeded']) { const w = Element.prototype[n]; if (w) Element.prototype[n] = function (o) { INTO.push([n, JSON.stringify(o) || '', Math.round(scrollY)]); return w.apply(this, arguments); }; } })()"
WHERE = "() => { const w = [...document.querySelectorAll('.fl-way')].map((e) => e.getBoundingClientRect()), p = document.getElementById('drawPanel').getBoundingClientRect(), r = (x) => Math.round(x * 10) / 10; return { y: r(w[0].bottom), R: r(w[0].width / 2), top: r(p.top), page: r(scrollY), most: document.documentElement.scrollHeight - innerHeight, into: window.INTO }; }"
with sync_playwright() as p:
    b = p.chromium.launch()
    for m in [int(x) for x in sys.argv[1].split(",")]:
        c = b.new_context(viewport={"width": 402, "height": 812}, device_scale_factor=3, is_mobile=True, has_touch=True, color_scheme="light")
        c.add_init_script(SPY); pg = c.new_page(); pg.goto("http://127.0.0.1:5001/skribl-pad"); pg.wait_for_function(waits.EDITOR_UP, polling=50)
        pg.wait_for_function("() => !!window.SkriblFlower", polling=50, timeout=30000)
        pg.evaluate("() => document.documentElement.style.setProperty('--home-bar', '34px')")
        pg.evaluate("() => document.getElementById('penToolBtn').click()"); pg.wait_for_timeout(m)
        at = pg.evaluate("() => Math.round(scrollY)"); pg.locator(PEN).first.tap(); pg.wait_for_timeout(900)
        print(m, "tapped at", at, json.dumps(pg.evaluate(WHERE))); c.close()
    b.close()

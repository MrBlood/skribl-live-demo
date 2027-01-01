"""Every move of the page after the pen's drawer opens, and who asked for it."""
import sys, json
sys.path[:0] = ["/home/user/skribl-live-demo", "/home/user/skribl-live-demo/harness"]
import waits
from playwright.sync_api import sync_playwright
N = int(sys.argv[1]); BAR = sys.argv[2] == "bar"; PATH = sys.argv[3] if len(sys.argv) > 3 else "/skribl-pad"
SPY = """(() => { window.ASK = []; for (const n of ['scrollTo', 'scrollBy']) { const w = window[n]; window[n] = function (a, b) { ASK.push([Math.round(performance.now()), n, typeof a === 'object' ? (a.top ?? null) + '/' + a.behavior : b, (new Error().stack || '').split('\\n').slice(2, 5).map((l) => l.trim().replace(/https?:.*\\/static\\/skribl\\//, '').replace(/\\?v=[^:]*/, '')).join(' < ')]); return w.apply(this, arguments); }; } })()"""
REC = "() => { window.YS = []; const t0 = performance.now(); window.T0 = t0; const go = () => { const t = performance.now() - t0, p = document.getElementById('drawPanel').getBoundingClientRect(); const l = YS[YS.length - 1]; const v = [Math.round(scrollY * 10) / 10, Math.round(p.height * 10) / 10, document.documentElement.scrollHeight]; if (!l || l[1] !== v[0] || l[2] !== v[1] || l[3] !== v[2]) YS.push([Math.round(t), ...v]); if (t < 1900) requestAnimationFrame(go); }; document.getElementById('penToolBtn').click(); go(); }"
with sync_playwright() as p:
    b = p.chromium.launch()
    for i in range(N):
        c = b.new_context(viewport={"width": 402, "height": 812}, device_scale_factor=3, is_mobile=True, has_touch=True, color_scheme="light")
        c.add_init_script(SPY); pg = c.new_page()
        pg.goto("http://127.0.0.1:5001" + PATH); pg.wait_for_function(waits.EDITOR_UP, polling=50)
        pg.wait_for_function("() => !!window.SkriblFlower", polling=50, timeout=30000)
        if BAR: pg.evaluate("() => document.documentElement.style.setProperty('--home-bar', '34px')")
        pg.evaluate(REC); pg.wait_for_timeout(2000)
        ys, ask, t0 = pg.evaluate("() => [YS, ASK, T0]")
        ask = [[round(a[0] - t0)] + a[1:] for a in ask if a[0] >= t0 - 5]
        print(i, "ends", ys[-1], "| last steps", ys[-5:]); [print("      ", a) for a in ask]
        c.close()
    b.close()

"""The rainbow pressed so many ms after its drawer was: where the flower ends, and where the page does."""
import sys, json
sys.path[:0] = ["/home/user/skribl-live-demo", "/home/user/skribl-live-demo/harness"]
import waits
from playwright.sync_api import sync_playwright
ms = [int(x) for x in sys.argv[1].split(",")]; PATH = sys.argv[2] if len(sys.argv) > 2 else "/skribl-pad"
PEN = ".color-custom-wrap .fl-door"
GO = """([q, ms]) => new Promise((ok) => { document.getElementById('penToolBtn').click(); const t0 = performance.now(); const go = () => { const t = performance.now() - t0; if (t < ms) return requestAnimationFrame(go);
  const at = Math.round(scrollY * 10) / 10; document.querySelector(q).click(); setTimeout(() => { const w = [...document.querySelectorAll('.fl-way')].map((e) => e.getBoundingClientRect()), p = document.getElementById('drawPanel').getBoundingClientRect(), r = (x) => Math.round(x * 10) / 10;
  ok({ pressed: Math.round(t), scrolled: at, x: r(w[0].left + w[0].width / 2), y: r(w[0].bottom), R: r(w[0].width / 2), top: r(p.top), foot: r(p.bottom), page: r(scrollY), box: r(document.querySelector('.fl').getBoundingClientRect().top), gap: r(p.bottom - document.querySelector('.fl').getBoundingClientRect().bottom) }); }, 1100); }; go(); })"""
with sync_playwright() as p:
    b = p.chromium.launch()
    for m in ms:
        c = b.new_context(viewport={"width": 402, "height": 812}, device_scale_factor=3, is_mobile=True, has_touch=True, color_scheme="light")
        pg = c.new_page(); pg.goto("http://127.0.0.1:5001" + PATH); pg.wait_for_function(waits.EDITOR_UP, polling=50)
        pg.wait_for_function("() => !!window.SkriblFlower", polling=50, timeout=30000)
        pg.evaluate("() => document.documentElement.style.setProperty('--home-bar', '34px')")
        print(m, json.dumps(pg.evaluate(GO, [PEN, m]))); c.close()
    b.close()

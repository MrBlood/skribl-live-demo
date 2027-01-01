"""The rainbow pressed while its drawer is still on its way up: how large is the flower?   early.py [BASE]"""
import json, sys
sys.path.insert(0, '/home/user/skribl-live-demo/harness')
import waits
from playwright.sync_api import sync_playwright
BASE = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:5001"
WHERE = """() => { const b = document.querySelector('.fl'), c = b.querySelector('canvas').getBoundingClientRect(), p = document.getElementById('drawPanel').getBoundingClientRect(), w = b.querySelectorAll('.fl-way')[0].getBoundingClientRect(); return { R: w.width / 2, tall: Math.round(c.height), drawer: [Math.round(p.top), Math.round(p.bottom)], view: innerHeight }; }"""
with sync_playwright() as p:
    b = p.chromium.launch()
    for path in ("/skribl-pad", "/flip"):
        for vw, vh in ((320, 568), (375, 667), (402, 812), (844, 390)):
            out = []
            for wait in (0, 60, 150, 300, 900):
                c = b.new_context(viewport={"width": vw, "height": vh}, is_mobile=True, has_touch=True, device_scale_factor=1)
                g = c.new_page(); g.goto(BASE + path); g.wait_for_function(waits.EDITOR_UP, polling=50); g.wait_for_function("() => !!window.SkriblFlower", polling=50)
                g.evaluate("""async (n) => { const t = document.querySelector('#sideTabs [data-drawer="draw"]'); (t && t.getClientRects().length ? t : document.getElementById('penToolBtn')).click();
                  await new Promise((ok) => setTimeout(ok, n)); document.querySelector('#drawPanel .color-custom-wrap .fl-door').click(); }""", wait)
                g.wait_for_timeout(1100); r = g.evaluate(WHERE); out.append((wait, r["R"], r["tall"], r["drawer"])); c.close()
            print(path, f"{vw}x{vh}", json.dumps(out), flush=True)
    b.close()

"""Where the page comes to rest when the pen's drawer opens on the owner's phone, over and over, at several speeds of processor."""
import sys, json, collections
sys.path[:0] = ["/home/user/skribl-live-demo", "/home/user/skribl-live-demo/harness"]
import waits
from playwright.sync_api import sync_playwright
RATE, N, PATH = float(sys.argv[1]), int(sys.argv[2]), (sys.argv[3] if len(sys.argv) > 3 else "/skribl-pad")
STILL = "() => new Promise((ok) => { let y = -1, n = 0; const go = () => { const v = window.scrollY + document.getElementById('drawPanel').getBoundingClientRect().top; n = v === y ? n + 1 : 0; y = v; n > 12 ? ok() : requestAnimationFrame(go); }; go(); })"
AT = "() => { const p = document.getElementById('drawPanel').getBoundingClientRect(), d = document.documentElement; return [p.top, p.height, scrollY, d.scrollHeight - innerHeight, [...document.body.children].filter((e) => e.getClientRects().length && /^(static|relative)$/.test(getComputedStyle(e).position)).map((e) => Math.round(e.getBoundingClientRect().height))]; }"
seen = collections.Counter(); first = {}
with sync_playwright() as p:
    b = p.chromium.launch()
    for i in range(N):
        c = b.new_context(viewport={"width": 402, "height": 812}, device_scale_factor=3, is_mobile=True, has_touch=True, color_scheme="light")
        pg = c.new_page(); cdp = c.new_cdp_session(pg); cdp.send("Emulation.setCPUThrottlingRate", {"rate": RATE})
        pg.goto("http://127.0.0.1:5001" + PATH); pg.wait_for_function(waits.EDITOR_UP, polling=50)
        pg.wait_for_function("() => !!window.SkriblFlower", polling=50, timeout=30000)
        pg.evaluate("() => document.documentElement.style.setProperty('--home-bar', '34px')")
        pg.evaluate("() => document.getElementById('penToolBtn').click()")
        pg.wait_for_function("() => !document.getElementById('drawPanel').hidden", polling=30); pg.evaluate(STILL)
        a = pg.evaluate(AT); pg.wait_for_timeout(700); z = pg.evaluate(AT)
        k = json.dumps([[round(x, 1) for x in a[:4]], [round(x, 1) for x in z[:4]]]); seen[k] += 1; first.setdefault(k, z[4])
        c.close()
    b.close()
print("rate", RATE, PATH)
for k, n in seen.most_common(): print("  ", n, k, first[k])

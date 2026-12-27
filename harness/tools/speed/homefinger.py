"""Home opened again on a slow phone: when its first drawing is on the screen, and how long a finger put down then would wait.
usage: homefinger.py STATE A=http://..,B=http://.. RUNS [PATH]"""
import json, statistics, sys
from playwright.sync_api import sync_playwright
STATE = json.load(open(sys.argv[1])); SIDES = dict(x.split("=", 1) for x in sys.argv[2].split(",")); RUNS = int(sys.argv[3]); PATH = sys.argv[4] if len(sys.argv) > 4 else "/"
OBS = """(() => { window.__L = []; window.__P = {}; try { new PerformanceObserver(l => { for (const e of l.getEntries()) window.__L.push([e.startTime, e.duration]); }).observe({ type: 'longtask', buffered: true });
  new PerformanceObserver(l => { for (const e of l.getEntries()) if (!window.__P.pic && e.element && (e.element.tagName === 'IMG' || e.element.tagName === 'CANVAS')) window.__P.pic = e.renderTime || e.startTime; }).observe({ type: 'largest-contentful-paint', buffered: true }); } catch (e) {} })()"""
got = {k: [] for k in SIDES}
with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = {}
    for k, base in SIDES.items():
        c = ctx[k] = b.new_context(viewport={"width": 402, "height": 812}, device_scale_factor=3, is_mobile=True, has_touch=True, service_workers="block")
        c.add_cookies([dict(x, domain="127.0.0.1", secure=False) if "domain" in x else x for x in STATE["people"]["owner"]["cookies"]]); c.add_init_script(OBS)
        for i in range(2):
            q = c.new_page(); q.goto(base + PATH, wait_until="load"); q.wait_for_timeout(1500); q.close()
    for r in range(RUNS):
        for k, base in SIDES.items():
            q = ctx[k].new_page(); q.goto("about:blank"); d = ctx[k].new_cdp_session(q)
            d.send("Network.enable"); d.send("Network.emulateNetworkConditions", {"offline": False, "latency": 150, "downloadThroughput": 1.6 * 1048576 / 8, "uploadThroughput": 750 * 1024 / 8})
            d.send("Emulation.setCPUThrottlingRate", {"rate": 4})
            q.goto(base + PATH, wait_until="load"); q.wait_for_timeout(3500)
            L, P, fcp, n = q.evaluate("() => [window.__L, window.__P, (performance.getEntriesByName('first-contentful-paint')[0] || {}).startTime, document.querySelectorAll('.skribl-inline').length]")
            at = P.get("pic") or fcp
            waits = [max([s + dur - t for s, dur in L if s <= t < s + dur] or [0]) for t in [at + 25 * i for i in range(60)]]
            free = max([s + dur for s, dur in L if s < at + 2500] or [0])
            got[k].append((at, free, max(waits), sum(dur for s, dur in L if s + dur > at)))
            if r == 0: print(k, n, "drawings; long tasks", [(round(s), round(dur)) for s, dur in L], flush=True)
            q.close()
    b.close()
for k, v in got.items():
    m = lambda i: round(statistics.median(x[i] for x in v))
    print(f"{k}: a drawing on the screen at {m(0)} ms; free of long work at {m(1)} ms; a finger waits {m(2)} ms at worst; long work after it {m(3)} ms   {[tuple(round(y) for y in x) for x in v]}")

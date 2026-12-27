"""How many times each of How it works' six files is asked of the server, and how long it takes, when it is asked for before the page has asked by itself: once each is one trip. argv: engine"""
import collections, os, re, sys, time, urllib.request
from playwright.sync_api import sync_playwright
B = os.environ.get("SKRIBL_BASE", "http://127.0.0.1:5001"); NAMES = r"/help/pages/|/lib/(?:helpsearch|helplearn|ask|drawalong|book)\.js"
LOG = "/tmp/lab-server.log" if B.endswith("5001") else "/tmp/lab-server-5002.log"
with sync_playwright() as pw:
    b = getattr(pw, sys.argv[1]).launch()
    for i in range(3):
        c = b.new_context(viewport={"width": 402, "height": 812}); p = c.new_page(); asked = []
        p.on("request", lambda r: asked.append((r.url.split("?")[0].rsplit("/", 1)[-1], r.resource_type)) if re.search(NAMES, r.url) else None)
        p.add_init_script("window.requestIdleCallback = () => 0;")      # (the page's own fetch as it goes idle, kept out of the count)
        p.goto(B + "/skribl-pad"); p.wait_for_function("() => window.__skriblBoot && __skriblBoot.pad"); before = len(open(LOG).read()) if os.path.exists(LOG) else 0
        ms = p.evaluate("async () => { const t = performance.now(); await skriblLoadHelp(); return Math.round(performance.now() - t); }")
        time.sleep(.4); got = re.findall(r'GET (\S*?(?:' + NAMES + r')\S*) HTTP[^"]*" (\d+)', open(LOG).read()[before:]) if os.path.exists(LOG) else []
        print("one trip?", ms, "ms; asked by the page", dict(collections.Counter(asked)), "; came to the server", dict(collections.Counter((u.split("?")[0].rsplit("/", 1)[-1], s) for u, s in got))); c.close()
    b.close()

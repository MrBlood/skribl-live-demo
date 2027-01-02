"""How soon a post's own page shows itself on a slow phone line, as it is (it waits for every file of its own) and with that one word taken out. Cold, and with its files already kept."""
import json, statistics as st
from playwright.sync_api import sync_playwright
S = "/tmp/claude-0/s/687834978695/scratchpad/"
P0 = next(iter(json.load(open(S + "practice_q/STATE.json"))["people"].values())); CK = [{k: v for k, v in q.items() if k in ("name", "value", "domain", "path", "httpOnly", "secure", "sameSite", "expires")} for q in (P0["cookies"] if isinstance(P0, dict) else P0)]
with sync_playwright() as pw:
    b = pw.chromium.launch()
    for net, kb, rtt in (("a good phone line", 1200, 60), ("a weak one", 200, 300)):
        for kept in (False, True):
            for word in (True, False):
                out = []
                for n in range(3):
                    c = b.new_context(viewport={"width": 402, "height": 812}, device_scale_factor=2, is_mobile=True, has_touch=True, service_workers="block"); c.add_cookies(CK); p = c.new_page()
                    if not word: p.route("**/p/*", lambda r: (lambda a: r.fulfill(response=a, body=a.text().replace(' blocking="render"', "")))(r.fetch()))
                    if kept: p.goto("http://localhost:5012/p/BYG38ZXMUdI"); p.wait_for_timeout(1200); p.goto("about:blank")
                    cd = c.new_cdp_session(p); cd.send("Network.enable"); cd.send("Network.emulateNetworkConditions", {"offline": False, "latency": rtt, "downloadThroughput": kb * 1000, "uploadThroughput": kb * 500}); cd.send("Emulation.setCPUThrottlingRate", {"rate": 4})
                    p.goto("http://localhost:5012/p/BYG38ZXMUdI", wait_until="load", timeout=60000); p.wait_for_timeout(300)
                    out.append(p.evaluate("() => [Math.round(performance.getEntriesByName('first-contentful-paint')[0]?.startTime), Math.round(performance.getEntriesByType('navigation')[0].domContentLoadedEventStart)]")); c.close()
                print(net, "| files kept" if kept else "| nothing kept", "| as it is" if word else "| without waiting", "| shows at", sorted(v[0] for v in out), "ms; its files all run at", sorted(v[1] for v in out), flush=True)
    b.close()

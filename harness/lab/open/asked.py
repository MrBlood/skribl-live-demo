"""Each time a page is made to lay itself out while it opens, in order, with who asked and who called them: asked.py BASE PATH BOOT [least ms]"""
import sys
from playwright.sync_api import sync_playwright
BASE, PATH, BOOT, LEAST = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]) if len(sys.argv) > 4 else 1.5
with sync_playwright() as p:
    b = p.chromium.launch(); c = b.new_context(viewport={"width": 402, "height": 812}, device_scale_factor=2, is_mobile=True, has_touch=True); q = c.new_page(); q.goto(BASE + PATH); q.wait_for_timeout(1500); q.close()
    pg = c.new_page(); cdp = c.new_cdp_session(pg); ev = []; done = []; cdp.on("Tracing.dataCollected", lambda e: ev.extend(e["value"])); cdp.on("Tracing.tracingComplete", lambda e: done.append(1))
    cdp.send("Emulation.setCPUThrottlingRate", {"rate": 4})
    cdp.send("Tracing.start", {"transferMode": "ReportEvents", "categories": "devtools.timeline,disabled-by-default-devtools.timeline,disabled-by-default-devtools.timeline.stack"})
    pg.goto(BASE + PATH, wait_until="commit"); pg.wait_for_function(f"() => window.__skriblBoot && window.__skriblBoot.{BOOT}"); pg.wait_for_timeout(700); cdp.send("Tracing.end"); k = 0
    while not done and k < 100: pg.wait_for_timeout(50); k += 1
    t0 = min(e["ts"] for e in ev if e.get("name") == "navigationStart" or e.get("name") == "ResourceSendRequest"); n = tot = 0
    short = lambda f: f"{f.get('functionName') or '-'}@{(f.get('url') or '').split('/')[-1].split('?')[0] or 'page'}:{f.get('lineNumber')}"
    for e in sorted(ev, key=lambda e: e.get("ts", 0)):
        if e.get("ph") == "X" and e["name"] in ("UpdateLayoutTree", "Layout"):
            a = e.get("args", {}); st = (a.get("beginData") or {}).get("stackTrace") or (a.get("data") or {}).get("stackTrace") or []
            if st:
                n += 1; tot += e.get("dur", 0) / 1000
                if e.get("dur", 0) / 1000 >= LEAST: print(f"{(e['ts'] - t0) / 1000:7.0f} ms {e['name'][:6]} {e.get('dur', 0) / 1000:6.1f}  " + " < ".join(short(f) for f in st[:4]))
    print("==", PATH, "forced", round(tot), "ms in", n); b.close()

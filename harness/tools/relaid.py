#!/usr/bin/env python3
"""Who makes the page work itself out again while an editor opens (FUTURE.md 18b; not a suite).

    python3 harness/tools/relaid.py BASE /skribl-pad pad        # or: /flip flip

startcost.py says which files are dear as an editor opens; this says why, for the ones that are small: each time a
script reads a size or a style just after something was written, the browser has to lay the page out there and then.
Chrome's own timeline names the function that asked. An everyday open (the files already there), the processor slowed
4x; the lines are of the files as they are served, their comments taken out, so go by the function's name.
"""
import collections, sys
from playwright.sync_api import sync_playwright
BASE, PATH, BOOT = sys.argv[1], sys.argv[2], sys.argv[3]
with sync_playwright() as p:
    b = p.chromium.launch(); c = b.new_context(viewport={"width": 402, "height": 812}, device_scale_factor=2, is_mobile=True, has_touch=True); q = c.new_page(); q.goto(BASE + PATH); q.wait_for_timeout(1500); q.close()
    pg = c.new_page(); cdp = c.new_cdp_session(pg); ev = []; done = []; cdp.on("Tracing.dataCollected", lambda e: ev.extend(e["value"])); cdp.on("Tracing.tracingComplete", lambda e: done.append(1)); cdp.send("Emulation.setCPUThrottlingRate", {"rate": 4})
    cdp.send("Tracing.start", {"transferMode": "ReportEvents", "categories": "devtools.timeline,disabled-by-default-devtools.timeline,disabled-by-default-devtools.timeline.stack"}); pg.goto(BASE + PATH, wait_until="commit"); pg.wait_for_function(f"() => window.__skriblBoot && window.__skriblBoot.{BOOT} && performance.getEntriesByType('navigation')[0].domContentLoadedEventEnd > 0", timeout=60000); cdp.send("Tracing.end"); k = 0
    while not done and k < 100: pg.wait_for_timeout(50); k += 1
    own, n = collections.Counter(), collections.Counter()
    for e in ev:
        if e.get("ph") == "X" and e["name"] in ("UpdateLayoutTree", "Layout"):
            a = e.get("args", {}); st = (a.get("beginData") or {}).get("stackTrace") or (a.get("data") or {}).get("stackTrace") or []
            if st: f = st[0]; key = f"{e['name'][:6]} {f.get('url', '').split('/')[-1].split('?')[0] or 'the page'}:{f.get('lineNumber')} {f.get('functionName', '')[:24]}"; own[key] += e.get("dur", 0) / 1000; n[key] += 1
    print("==", PATH, "forced", round(sum(own.values())), "ms in", sum(n.values())); [print(f"   {v:6.1f} ms  x{n[k]:<3} {k}") for k, v in own.most_common(16)]; b.close()

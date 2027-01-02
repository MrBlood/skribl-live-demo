"""What made the browser work out the style of how many elements: each big UpdateLayoutTree of an open, its element count, and the invalidations just before it. inval.py BASE PATH BOOT"""
import sys, collections
from playwright.sync_api import sync_playwright
BASE, PATH, BOOT = sys.argv[1:4]
with sync_playwright() as p:
    b = p.chromium.launch(); c = b.new_context(viewport={"width": 402, "height": 812}, device_scale_factor=2, is_mobile=True, has_touch=True); q = c.new_page(); q.goto(BASE + PATH); q.wait_for_timeout(1500); q.close()
    pg = c.new_page(); cdp = c.new_cdp_session(pg); ev = []; done = []; cdp.on("Tracing.dataCollected", lambda e: ev.extend(e["value"])); cdp.on("Tracing.tracingComplete", lambda e: done.append(1))
    cdp.send("Emulation.setCPUThrottlingRate", {"rate": 4})
    cdp.send("Tracing.start", {"transferMode": "ReportEvents", "categories": "devtools.timeline,disabled-by-default-devtools.timeline,disabled-by-default-devtools.timeline.stack,disabled-by-default-devtools.timeline.invalidationTracking"})
    pg.goto(BASE + PATH, wait_until="commit"); pg.wait_for_function(f"() => window.__skriblBoot && window.__skriblBoot.{BOOT}"); pg.wait_for_timeout(300); cdp.send("Tracing.end"); k = 0
    while not done and k < 200: pg.wait_for_timeout(50); k += 1
    b.close()
ev.sort(key=lambda e: e.get("ts", 0)); t0 = min(e["ts"] for e in ev if e.get("name") == "ResourceSendRequest"); why = []
for e in ev:
    n = e.get("name", "")
    if n in ("StyleRecalcInvalidationTracking", "StyleInvalidatorInvalidationTracking", "ScheduleStyleInvalidationTracking"):
        d = e.get("args", {}).get("data", {}); st = d.get("stackTrace") or []; f = st[0] if st else {}
        why.append((d.get("reason") or n[:8], (d.get("extraData") or d.get("invalidatedSelectorId") or "")[:40], str(d.get("nodeName") or "")[:60], d.get("changedClass") or d.get("changedAttribute") or d.get("changedPseudo") or d.get("changedId") or "", f"{f.get('functionName', '') or '-'}@{(f.get('url') or '').split('/')[-1].split('?')[0]}:{f.get('lineNumber')}"))
    if e.get("ph") == "X" and n == "UpdateLayoutTree":
        cnt = e.get("args", {}).get("elementCount", 0)
        if e.get("dur", 0) > 9000:
            st = (e["args"].get("beginData") or {}).get("stackTrace") or []
            print(f"{(e['ts'] - t0) / 1000:6.0f} ms  {e.get('dur', 0) / 1000:5.1f} ms  {cnt} elements  asked by " + (f"{st[0].get('functionName')}@{st[0]['url'].split('/')[-1].split('?')[0]}:{st[0].get('lineNumber')}" if st else "the frame"))
            big = [w for w in why if (w[2].startswith('HTML') or w[2].startswith('BODY')) and w[0] not in ('Schedule',)]
            for w, k_ in collections.Counter(big).most_common(9): print('          ', k_, w)
        why = []

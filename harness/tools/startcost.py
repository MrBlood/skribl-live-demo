#!/usr/bin/env python3
"""What an EVERYDAY open costs, file by file (FUTURE.md 18b; not a suite).

    python3 harness/tools/startcost.py [base] [slower] [runs]        # http://127.0.0.1:5001, 4, 3

firstopen.py and firstink.py time the first open after an update, with nothing on the phone. This is every one
after it: the files are already there (kept by the browser, and it says how many were), the processor slowed
`slower` times, and Chrome's own timeline is read for how long each file ran as the page opened. What a file
asks of the page while it runs (its styles worked out, its boxes laid) is in its own time, so a small file that
reads a width after something was written can be dearer than one ten times its size.

Medians of `runs`. Times are this machine's: compare two trees on one machine, minutes apart, with nothing else
running. Needs a server.
"""
import collections, json, statistics, sys
from playwright.sync_api import sync_playwright
BASE, RATE, RUNS = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:5001", float(sys.argv[2]) if len(sys.argv) > 2 else 4, int(sys.argv[3]) if len(sys.argv) > 3 else 3
KINDS = [("music", "music|loop|songtext|audio|postedaudio"), ("posting", "post|pendingcards|sharecard|credit|labels|segslider"), ("watercolor", "watercolor|paintrow|wetsign"), ("text", "textwrite|editor_text|handwords"), ("recolor", "recolor|eyedropper|colorselect|recent|palette"), ("the card on a button", "learncard|hints|tooltip"),
         ("export", "export|mp4|capmore|savefile"), ("photo", "photo|media_valid|editor_photo"), ("drafts", "draft|othertab|autosave|savedrafts|wrapbytes|recoverykey"), ("the editor itself", "app.js|flip.js|editor_")]
import re
with sync_playwright() as p:
    b = p.chromium.launch()
    for name, path, boot in (("the Pad", "/skribl-pad", "pad"), ("Flip", "/flip", "flip")):
        runs, files = [], collections.defaultdict(list)
        c = b.new_context(viewport={"width": 402, "height": 812}, device_scale_factor=2, is_mobile=True, has_touch=True); q = c.new_page(); q.goto(BASE + path); q.wait_for_timeout(1500); q.close()
        for _ in range(RUNS):
            pg = c.new_page(); cdp = c.new_cdp_session(pg); ev = []; done = []
            cdp.on("Tracing.dataCollected", lambda e: ev.extend(e["value"])); cdp.on("Tracing.tracingComplete", lambda e: done.append(1))
            cdp.send("Emulation.setCPUThrottlingRate", {"rate": RATE}); cdp.send("Tracing.start", {"transferMode": "ReportEvents", "categories": "devtools.timeline,disabled-by-default-devtools.timeline,v8"})
            pg.goto(BASE + path, wait_until="commit"); pg.wait_for_function(f"() => window.__skriblBoot && window.__skriblBoot.{boot} && performance.getEntriesByType('navigation')[0].domContentLoadedEventEnd > 0", timeout=60000)
            t = pg.evaluate("() => { const n = performance.getEntriesByType('navigation')[0], f = performance.getEntriesByName('first-contentful-paint')[0]; return { paper: Math.round(f ? f.startTime : 0), ready: Math.round(n.domContentLoadedEventEnd), kept: performance.getEntriesByType('resource').filter(r => r.transferSize === 0 && r.decodedBodySize).length, asked: performance.getEntriesByType('resource').length }; }")
            cdp.send("Tracing.end"); k = 0
            while not done and k < 100: pg.wait_for_timeout(50); k += 1
            own = collections.defaultdict(float)
            for e in ev:
                if e.get("ph") == "X" and e["name"] in ("EvaluateScript", "v8.compile"):
                    u = (e.get("args", {}).get("data") or {}).get("url") or ""
                    if "/static/" in u: own[u.split("/static/")[-1].split("?")[0].replace("skribl/", "").replace("lib/", "")] += e.get("dur", 0) / 1000
            other = collections.Counter()
            for e in ev:
                if e.get("ph") == "X" and e["name"] in ("Layout", "UpdateLayoutTree", "ParseHTML", "Paint", "FunctionCall", "MajorGC", "MinorGC"): other[e["name"]] += e.get("dur", 0) / 1000
            for f, v in own.items(): files[f].append(v)
            runs.append((t, sum(own.values()), dict(other))); pg.close()
        mid = {f: statistics.median(v) for f, v in files.items()}; tot = sum(mid.values())
        print(f"\n== {name}, the processor slowed {RATE:g}x, {RUNS} everyday opens: paper at {statistics.median(r[0]['paper'] for r in runs):.0f} ms, ready at {statistics.median(r[0]['ready'] for r in runs):.0f} ms; {runs[-1][0]['kept']} of {runs[-1][0]['asked']} files kept on the phone; its scripts run {tot:.0f} ms; else", {k: round(v) for k, v in runs[-1][2].items()})
        print("   the dearest:", ", ".join(f"{f} {v:.0f}" for f, v in sorted(mid.items(), key=lambda x: -x[1])[:22]))
        left = dict(mid); out = []
        for say, rx in KINDS:
            own = {f: v for f, v in left.items() if re.search(rx, f)}; [left.pop(f) for f in own]; out.append((say, sum(own.values()), len(own)))
        print("   by what it is for:", ", ".join(f"{s} {v:.0f} ms ({n})" for s, v, n in sorted(out, key=lambda x: -x[1])), f", the rest {sum(left.values()):.0f} ms ({len(left)})")
        c.close()
    b.close()

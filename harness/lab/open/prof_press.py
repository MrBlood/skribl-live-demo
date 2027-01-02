"""What the first press on blank paper runs, by function (a phone, the processor slowed 4x). python3 prof_press.py URL [pad|flip]"""
import collections, json, sys
from playwright.sync_api import sync_playwright
U, KIND = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else "pad")
SEL = "#canvas" if KIND == "pad" else "#pad"
with sync_playwright() as p:
    b = p.chromium.launch()
    c = b.new_context(viewport={"width": 402, "height": 812}, device_scale_factor=3, is_mobile=True, has_touch=True); q = c.new_page(); d = c.new_cdp_session(q)
    q.goto(U + ("/skribl-pad" if KIND == "pad" else "/flip")); q.wait_for_timeout(3000)
    r = q.evaluate("(s) => { const r = document.querySelector(s).getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }", SEL)
    d.send("Emulation.setCPUThrottlingRate", {"rate": 4})
    d.send("Profiler.enable"); d.send("Profiler.setSamplingInterval", {"interval": 250}); d.send("Profiler.start")
    f = lambda t, k: d.send("Input.dispatchTouchEvent", {"type": t, "touchPoints": [] if t == "touchEnd" else [{"x": r[0] + r[2] * (.25 + .5 * k), "y": r[1] + r[3] * .4}]})
    f("touchStart", 0); q.wait_for_timeout(250)
    prof = d.send("Profiler.stop")["profile"]
    nodes = {n["id"]: n for n in prof["nodes"]}; up = {}
    for n in prof["nodes"]:
        for k in n.get("children", []): up[k] = n["id"]
    own = collections.Counter(); tot = collections.Counter()
    for s, dt in zip(prof["samples"], prof["timeDeltas"]):
        n = nodes[s]; fr = n["callFrame"]; nm = f'{fr["functionName"] or "(anon)"}@{fr["url"].split("/")[-1].split("?")[0]}:{fr["lineNumber"] + 1}'
        own[nm] += dt / 1000; seen = set(); k = s
        while k in nodes:
            fr = nodes[k]["callFrame"]; nm = f'{fr["functionName"] or "(anon)"}@{fr["url"].split("/")[-1].split("?")[0]}:{fr["lineNumber"] + 1}'
            if nm not in seen: tot[nm] += dt / 1000; seen.add(nm)
            k = up.get(k)
    print("IN ALL, with what it calls:"); [print(f"  {v:7.1f} ms  {k}") for k, v in tot.most_common(34) if not k.startswith("(")]
    print("ITS OWN:"); [print(f"  {v:7.1f} ms  {k}") for k, v in own.most_common(16)]
    f("touchEnd", 0); b.close()

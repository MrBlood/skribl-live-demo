"""What Home's scripts do with a slow phone's processor as it opens, everything already kept."""
import json, sys, collections
STATEF, BASE, PATH = sys.argv[1], sys.argv[2], sys.argv[3]
from playwright.sync_api import sync_playwright
st = json.load(open(STATEF))
with sync_playwright() as p:
    b = p.chromium.launch(); c = b.new_context(viewport={"width":402,"height":874}, device_scale_factor=1, is_mobile=True, has_touch=True, service_workers="block")
    c.add_cookies(st["people"]["owner"]["cookies"])
    for i in range(2):
        q = c.new_page(); q.goto(BASE + PATH, wait_until="load"); q.wait_for_timeout(1500); q.close()
    q = c.new_page(); q.goto("about:blank"); d = c.new_cdp_session(q); d.send("Emulation.setCPUThrottlingRate", {"rate": 4})
    d.send("Profiler.enable"); d.send("Profiler.setSamplingInterval", {"interval": 200}); d.send("Profiler.start")
    q.goto(BASE + PATH, wait_until="load"); q.wait_for_timeout(1200)
    prof = d.send("Profiler.stop")["profile"]
    nodes = {n["id"]: n for n in prof["nodes"]}; par = {}
    for n in prof["nodes"]:
        for k in n.get("children", []): par[k] = n["id"]
    dt = prof["timeDeltas"]; self_ = collections.Counter(); incl = collections.Counter(); files = collections.Counter()
    for s, t in zip(prof["samples"], dt):
        n = nodes[s]; f = n["callFrame"]; self_[(f["functionName"] or "(anon)", f["url"].split("/")[-1].split("?")[0], f["lineNumber"] + 1)] += t / 1000
        seen = set(); x = s; fl = None
        while x is not None:
            g = nodes[x]["callFrame"]; k = (g["functionName"] or "(anon)", g["url"].split("/")[-1].split("?")[0], g["lineNumber"] + 1)
            if k not in seen: incl[k] += t / 1000; seen.add(k)
            if g["url"] and fl is None: fl = g["url"].split("/")[-1].split("?")[0]
            x = par.get(x)
        if fl: files[fl] += t / 1000
    print(PATH, "by file (ms on a phone 4x slower):", {k: round(v) for k, v in files.most_common(12)})
    print(" idle/program:", {k[0]: round(v) for k, v in self_.items() if k[0] in ("(idle)", "(program)", "(garbage collector)")})
    for k, v in self_.most_common(16):
        if k[1]: print(f"   self {v:6.0f} ms {k}")
    for k, v in incl.most_common(34):
        if k[1]: print(f"   incl {v:6.0f} ms {k}")
    b.close()

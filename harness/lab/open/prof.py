"""Which functions an everyday open spends itself in: prof.py BASE PATH BOOT [file filter,...]   (Chrome's own sampling profiler, the processor slowed 4x)"""
import sys, collections
from playwright.sync_api import sync_playwright
BASE, PATH, BOOT = sys.argv[1:4]; FIL = sys.argv[4].split(",") if len(sys.argv) > 4 else None
with sync_playwright() as p:
    b = p.chromium.launch(); c = b.new_context(viewport={"width": 402, "height": 812}, device_scale_factor=2, is_mobile=True, has_touch=True); q = c.new_page(); q.goto(BASE + PATH); q.wait_for_timeout(1500); q.close()
    pg = c.new_page(); cdp = c.new_cdp_session(pg); cdp.send("Emulation.setCPUThrottlingRate", {"rate": 4}); cdp.send("Profiler.enable"); cdp.send("Profiler.setSamplingInterval", {"interval": 250}); cdp.send("Profiler.start")
    pg.goto(BASE + PATH, wait_until="commit"); pg.wait_for_function(f"() => window.__skriblBoot && window.__skriblBoot.{BOOT}"); pr = cdp.send("Profiler.stop")["profile"]; b.close()
N = {n["id"]: n for n in pr["nodes"]}; par = {ch: n["id"] for n in pr["nodes"] for ch in n.get("children", [])}; self_ = collections.Counter()
for s, d in zip(pr["samples"], pr["timeDeltas"]): self_[s] += d
nm = lambda n: f"{(n['callFrame']['url'] or '').split('/')[-1].split('?')[0] or '(native)'}:{n['callFrame']['lineNumber'] + 1} {n['callFrame']['functionName'] or '-'}"
tot = collections.Counter(); own = collections.Counter()
for i, d in self_.items():
    own[nm(N[i])] += d; seen = set(); k = i
    while k is not None:
        x = nm(N[k])
        if x not in seen: seen.add(x); tot[x] += d
        k = par.get(k)
print("== self"); [print(f"  {v / 1000:6.1f} ms  {k}") for k, v in own.most_common(24) if not FIL or any(f in k for f in FIL)]
print("== with what it calls"); [print(f"  {v / 1000:6.1f} ms  {k}") for k, v in tot.most_common(90 if FIL else 50) if not FIL or any(f in k for f in FIL)]

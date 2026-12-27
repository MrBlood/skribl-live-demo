#!/usr/bin/env python3
"""The first line, by a finger that goes down the moment an editor says it is ready.

    python3 harness/tools/firstline.py STATE.json NAME=BASE[,NAME=BASE] [pad|flip] [again|first] [RUNS]

firstink.py's hand is an impatient one: a stroke every half second from the tap, so what it reads is a person's
wait, to the nearest stroke. Two trees a tenth of a second apart read the same through it, or the wrong way round
(Dec 26: Flip ready sooner and its line "later", which was the stroke's own place in the half second, over a real fault
half its size). This one says each part: when the editor is ready, how long after that the line shows, and what the
page was busy with meanwhile (its long tasks), at a slow phone's speed (firstink.py's), the trees in turns. `again`: its
files kept from an open before; `first`: none.

Through HTTP/2 (h2front.py) the certificate has to be one the browser takes for good, or nothing is kept and `again` is
`first`: SPKI=$(openssl x509 -pubkey -noout -in c.pem | openssl pkey -pubin -outform der | openssl dgst -sha256 -binary | base64)

A measuring rig, not a suite. The box must be quiet.
"""
import collections
import json
import os
import statistics
import sys
import time

ARGS = sys.argv[1:]
if len(ARGS) < 2:
    sys.exit(__doc__)
sys.argv = ["firstink.py", ARGS[0]]
import firstink as fi  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

BASES = [x.split("=", 1) for x in ARGS[1].split(",")]
KIND = ARGS[2] if len(ARGS) > 2 else "pad"
AGAIN = (ARGS[3] if len(ARGS) > 3 else "again") == "again"
RUNS = int(ARGS[4]) if len(ARGS) > 4 else 3
PATH = {"pad": "/skribl-pad", "flip": "/flip"}[KIND]
WATCH = """(() => { const L = window.__long = []; try { new PerformanceObserver(l => { for (const e of l.getEntries()) L.push([Math.round(e.startTime), Math.round(e.duration)]); })
  .observe({ type: 'longtask', buffered: true }); } catch (e) {}
  let v; const at = window.__bootAt = {}; Object.defineProperty(window, '__skriblBoot', { configurable: true, get: () => v,
    set: (x) => { v = x; if (x) for (const k of Object.keys(x)) if (x[k] && !(k in at)) at[k] = Math.round(performance.now()); } }); })()"""


def one(b, base):
    c = b.new_context(**fi.PHONE)
    c.add_cookies(fi.STATE["people"][fi.WHO]["cookies"])
    c.add_init_script(WATCH)
    if AGAIN:
        w = c.new_page()
        w.goto(base + PATH, wait_until="load")
        w.wait_for_timeout(1500)
        w.close()
    q = c.new_page()
    q.goto("about:blank")
    d = c.new_cdp_session(q)
    d.send("Network.enable")
    d.send("Network.emulateNetworkConditions", fi.NET)
    d.send("Emulation.setCPUThrottlingRate", {"rate": fi.CPU})
    film, t0, strokes = fi.Screen(q), time.time(), []
    q.goto(base + PATH, wait_until="commit")
    q.wait_for_function("() => !!window.__skriblBoot", timeout=60000, polling=20)
    for k in range(4):
        strokes.append((time.time(), 120, 250 + 42 * k))
        fi.finger(d, 120, 250 + 42 * k)
        q.wait_for_timeout(200)
    q.wait_for_timeout(1500)
    got = fi.read(film.stop(), t0, strokes, (200, 430, lambda px: True))
    r = q.evaluate("() => ({ long: window.__long, ready: Math.min(...Object.values(window.__bootAt)), from: performance.timeOrigin })")
    c.close()
    shows = round((t0 + got["ink"]) * 1000 - r["from"]) if got["ink"] else None
    return {"ready": r["ready"], "line": shows, "after ready": shows and shows - r["ready"], "stroke": got["stroke"],
            "long tasks after ready": [x for x in r["long"] if sum(x) > r["ready"]][:6]}


with sync_playwright() as p:
    b = p.chromium.launch(args=["--ignore-certificate-errors-spki-list=" + os.environ["SPKI"]] if os.environ.get("SPKI") else [])
    rows = collections.defaultdict(list)
    for _ in range(RUNS):
        for name, base in BASES:
            rows[name].append(one(b, base))
    b.close()
for name, _ in BASES:
    v = rows[name]
    print(f"{KIND} {'again' if AGAIN else 'first'}, {name}: " + "; ".join(
        f"{k} {statistics.median([x[k] for x in v if x[k] is not None])} ms {[x[k] for x in v]}" for k in ("ready", "after ready", "line")),
        "| strokes", [x["stroke"] for x in v], "| long tasks after ready", v[0]["long tasks after ready"], flush=True)

"""Eight plays in one instant, of songs of N MB each its own: what the web process holds at the most. main (song in the drawing), the change with the song inside still, and moved."""
import sys; sys.path.insert(0, "/tmp/claude-0/s/687834978695/scratchpad/reader/mine")
from mylib import *
from base import fresh
import resource
out = {}
for mb in (3, 11):
    url = fresh("eight"); who = people(CHANGE, url, ["ana", "boss"], admin=["boss"]); a = Mine(LIVE, url, 7031)
    ids = [sid_of(url, newpost(a, who["ana"], drawing(k, 1500, music=tune(wav(f"{mb} {k}", mb * 1_000_000))), f"{k}")) for k in range(8)]; a.stop()
    def eight(tree, label):
        srv = Mine(tree, url, 7032); raw(srv, "GET", f"/api/skribls/{ids[0]}", headers=far()); most, stop = [srv.rss()], threading.Event()
        def look():
            while not stop.is_set(): most.append(srv.rss()); time.sleep(.01)
        t_ = threading.Thread(target=look); t_.start(); took = []
        for again in range(3):
            def one(i): t = time.monotonic(); s, h, d = raw(srv, "GET", f"/api/skribls/{i}", headers=far()); took.append((s, round(time.monotonic() - t, 2), len(d)))
            ts = [threading.Thread(target=one, args=(i,)) for i in ids]; [t.start() for t in ts]; [t.join() for t in ts]
        stop.set(); t_.join(); print(f"{mb} MB, {label}: {most[0]} -> {max(most)} MB; longest {max(t for s, t, l in took)} s", collections.Counter(s for s, t, l in took), flush=True); srv.stop()
    eight(LIVE, "main"); eight(CHANGE, "the change, songs inside")
    srv = Mine(CHANGE, url, 7032); print("   moved", sum(j["moved"] for w, s, j, t in press(srv, who["boss"], room=False))); srv.stop()
    eight(CHANGE, "the change, songs moved"); dropdb(url)

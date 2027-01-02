"""What a post, and a change, of a drawing with a song costs now that the song is put in its table, beside what is live: how long, and the server's memory at its highest. Ordinary (1,500 points), long (50,000) and as long as may be."""
import statistics
from rig import *
def long_(seed, n):
    rnd = random.Random(seed); pts = [{"x": round(rnd.uniform(0, 816), 1), "y": round(rnd.uniform(0, 612), 1), "t": i * 9, "color": "#1f1b2e", "size": 7, **({"start": True} if i % 100 == 0 else {})} for i in range(n)]
    return {"frames": [{"strokes": pts, "strokeGroups": [100] * (n // 100), "background": {"color": "#f6f2ea"}, "music": tune(wav(f"pc {seed}", 2_200_000))}], "background": {"color": "#f6f2ea"}, "canvasSize": {"cssWidth": 816, "cssHeight": 612}, "playbackMode": "replay", "version": 2, "schemaVersion": 2, "thumbnail": CARD}
for tag, tree in (("live", LIVE), ("change", CHANGE), ("mended", WORK + "/trees/mended")):
    url = newdb("pc"); migrate(LIVE, url); P = people(LIVE, url, ["juno"]); juno = P["juno"]
    for n in (1500, 50_000, 199_900):
        b = serve(tree, url, 7310); rss0, peak, STOP = b.rss(), [0], threading.Event()
        def meter():
            while not STOP.is_set(): peak[0] = max(peak[0], b.rss()); time.sleep(.01)
        m = threading.Thread(target=meter); m.start(); ps, es = [], []
        for i in range(3):
            d = long_(i, n); t = time.monotonic(); s, j = juno.post(b, "/posts", {"words": "x", "payload": d}); ps.append(time.monotonic() - t); assert s == 200, j
            d = long_(i, n); t = time.monotonic(); s, j = juno.post(b, f"/p/{j['post']}/edit", {"payload": d}); es.append(time.monotonic() - t); assert s == 200, j
        STOP.set(); m.join(); print(f"{tag:7} {n:7} points: a post {statistics.median(ps):.2f} s, a change {statistics.median(es):.2f} s; memory {rss0} to {peak[0]} MB", flush=True); b.stop()
    dropdb(url)

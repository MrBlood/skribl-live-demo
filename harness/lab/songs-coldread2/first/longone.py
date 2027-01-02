"""One long drawing with a song, played once by one person: the server's memory at its highest, on what is live and on the change; then on a server with the live plan's 512 MB. POINTS, SONG."""
from rig import *
N, SONG = [int(x) for x in os.environ.get("POINTS", "20000,50000,100000,150000,199900").split(",")], int(os.environ.get("SONG", 2_200_000))
url = newdb("long"); migrate(LIVE, url); a = serve(LIVE, url, 7195); P = people(LIVE, url, ["juno", "boss"], admin=["boss"]); juno = P["juno"]
def long_(seed, n):
    rnd = random.Random(seed); pts = [{"x": round(rnd.uniform(0, 816), 1), "y": round(rnd.uniform(0, 612), 1), "t": i * 9, "color": "#1f1b2e", "size": 7, **({"start": True} if i % 100 == 0 else {})} for i in range(n)]
    return {"frames": [{"strokes": pts, "strokeGroups": [100] * (n // 100), "background": {"color": "#f6f2ea"}, "music": tune(wav(f"long {seed}", SONG))}], "background": {"color": "#f6f2ea"}, "canvasSize": {"cssWidth": 816, "cssHeight": 612}, "playbackMode": "replay", "version": 2, "schemaVersion": 2, "thumbnail": CARD}
M = {n: [sid_of(url, newpost(a, juno, long_(n + i, n), "x")) for i in range(3)] for n in N}; a.stop()
for tag, tree in (("live", LIVE), ("change", CHANGE)) + ((("mended", WORK + "/trees/mended"),) if os.environ.get("MENDED") else ()):
    for n in N:
        b = serve(tree, url, 7196, SKRIBL_TRUSTED_PROXIES=1); rss0 = b.rss(); peak, STOP = [0], threading.Event()
        def meter():
            while not STOP.is_set(): peak[0] = max(peak[0], b.rss()); time.sleep(.01)
        m = threading.Thread(target=meter); m.start(); t = time.monotonic(); i = 0 if tag == "live" else 1 if tag == "change" else 2
        try: s = NOBODY.get(b, f"/api/skribls/{M[n][i]}", {**far(), "Accept-Encoding": "gzip"})[0]
        except Exception as e: s = type(e).__name__
        took = time.monotonic() - t; STOP.set(); m.join(); print(f"{tag:7} {n:7} points: {s} in {took:.2f} s; memory {rss0} to {peak[0]} MB; its song", "inside" if "data:audio" in json.dumps(q(url, "select payload_json->'frames'->0->'music' from skribl_posts where public_id = %s", M[n][i])[0][0]) else "moved", flush=True); b.stop()

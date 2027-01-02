"""What the first play of an older drawing costs beside the play it was on what is live, and the play it is from then on: alone, and eight at once; for a song of 2.2 MB, one as large as may be, and a long drawing (150,000 points) with a
song. Each on a fresh server, its memory with it."""
import statistics
from rig import *
url0 = newdb("first"); migrate(LIVE, url0); a = serve(LIVE, url0, 7190); P = people(LIVE, url0, ["juno"]); juno = P["juno"]
def long_(seed, n=150_000):
    rnd = random.Random(seed); pts = [{"x": round(rnd.uniform(0, 816), 1), "y": round(rnd.uniform(0, 612), 1), "t": i * 9, "color": "#1f1b2e", "size": 7, **({"start": True} if i % 100 == 0 else {})} for i in range(n)]
    return {"frames": [{"strokes": pts, "strokeGroups": [100] * (n // 100), "background": {"color": "#f6f2ea"}, "music": tune(wav(f"long {seed}", 2_200_000))}], "background": {"color": "#f6f2ea"}, "canvasSize": {"cssWidth": 816, "cssHeight": 612}, "playbackMode": "replay", "version": 2, "schemaVersion": 2, "thumbnail": CARD}
KINDS = {"2.2 MB": lambda i: drawing(i, 1500, music=tune(wav(f"f {i}", 2_200_000))), "11 MB": lambda i: drawing(i, 1500, music=tune(wav(f"g {i}", 11_000_000))), "long": long_}
KINDS = {k: v for k, v in KINDS.items() if k in os.environ.get("KINDS", "2.2 MB,11 MB,long").split(",")}
MADE = {k: [sid_of(url0, newpost(a, juno, f(i), k)) for i in range(20 if k != "long" else 14)] for k, f in KINDS.items()}; a.stop()
name0 = url0.rsplit("/", 1)[1]
def go(tree, tag):
    name = f"cold_f_{uuid.uuid4().hex[:6]}"; 
    with psycopg.connect(PG + "/postgres", autocommit=True) as c: c.execute(f'create database "{name}" template "{name0}"')
    DBS.append(name); url = f"{PG}/{name}"
    for k, sids in MADE.items():
        b = serve(tree, url, 7191, SKRIBL_TRUSTED_PROXIES=1); get(b, "/healthz"); rss0 = b.rss(); warm = NOBODY.get(b, f"/api/skribls/{sids[-1]}?for=wrap", {"Accept-Encoding": "gzip"}); NOBODY.get(b, f"/api/skribls/{sids[-1]}", {**far(), "Accept-Encoding": "gzip"})
        def one(sid, out=None):
            t = time.monotonic(); s, h, d = NOBODY.get(b, f"/api/skribls/{sid}", {**far(), "Accept-Encoding": "gzip"}); v = time.monotonic() - t; assert s == 200; out is not None and out.append(v); return v
        half = len(sids) - 9; first = [one(s) for s in sids[:half]]; then = [one(s) for s in sids[:half]]; peak, STOP = [0], threading.Event()
        def meter():
            while not STOP.is_set(): peak[0] = max(peak[0], b.rss()); time.sleep(.02)
        M = threading.Thread(target=meter); M.start(); out = []; ts = [threading.Thread(target=one, args=(s, out)) for s in sids[half:half + 8]]; t0 = time.monotonic(); [t.start() for t in ts]; [t.join() for t in ts]; eight = time.monotonic() - t0
        out2 = []; ts = [threading.Thread(target=one, args=(s, out2)) for s in sids[half:half + 8]]; t0 = time.monotonic(); [t.start() for t in ts]; [t.join() for t in ts]; eight2 = time.monotonic() - t0; STOP.set(); M.join()
        print(f"{tag:7} {k:7} first {statistics.median(first):.2f} s (longest {max(first):.2f}), then {statistics.median(then):.2f}; eight at once {eight:.2f} s, and again {eight2:.2f}; memory {rss0} to {peak[0]} MB; still inside", q(url, "select count(*) from skribl_posts where public_id = any(%s) and payload_json::text like '%%data:audio%%'", sids)[0][0], "of", len(sids), flush=True); b.stop()
    dropdb(url)
go(LIVE, "live"); go(CHANGE, "change")

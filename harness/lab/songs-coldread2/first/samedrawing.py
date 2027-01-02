"""Eight people press Play on the SAME older drawing (2.2 MB of song) in the same moment, each from an address of their own, so that each is counted: how long each waited, on what is live and on the change; the plays counted."""
import statistics
from rig import *
url = newdb("same"); migrate(LIVE, url); a = serve(LIVE, url, 7280, SKRIBL_TRUSTED_PROXIES=1); b = serve(CHANGE, url, 7281, SKRIBL_TRUSTED_PROXIES=1); P = people(LIVE, url, ["juno"]); G = int(os.environ.get("GOES", 8))
for tag, s in (("live", a), ("change", b), ("live", a), ("change", b)):
    all_, n = [], []
    for g in range(G):
        sid = sid_of(url, newpost(a, P["juno"], drawing(g, 1500, music=tune(wav(f"{tag}{g}{random.random()}", 2_200_000))))); B = threading.Barrier(8); out = []
        def one():
            B.wait(); t = time.monotonic(); r = NOBODY.get(s, f"/api/skribls/{sid}", {**far(), "Accept-Encoding": "gzip"}); out.append((time.monotonic() - t, r[0]))
        ts = [threading.Thread(target=one) for _ in range(8)]; [t.start() for t in ts]; [t.join() for t in ts]; assert all(c == 200 for _, c in out); all_ += [x for x, _ in out]; n.append(q(url, "select views_total from skribl_posts where public_id = %s", sid)[0][0])
    print(f"{tag:7} the middle {statistics.median(all_):.2f} s, the longest {max(all_):.2f} s; counted {set(n)}", flush=True)

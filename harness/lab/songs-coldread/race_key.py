"""Two posts to Skribl's own address under one Idempotency-Key, each with a song of its own: what the one that loses leaves."""
from lab import *
import collections
import logging; logging.disable(logging.CRITICAL)
SIZE = int(os.environ.get("SIZE", "1000000"))
csrf = None
def client():
    c = app.test_client(); r = c.get("/skribl-pad", base_url=BASE)
    tok = c.get_cookie("skribl_csrf", domain="localhost")
    return c, {"X-Skribl-CSRF": tok.value} if tok else {}
said = collections.Counter()
for n in range(10):
    out = {}; go = threading.Barrier(2)
    def post(k):
        c, h = CL[k]; p = drawing(); p["frames"][0]["music"] = tune(wav(f"key {n} {k}", SIZE)); p["visibility"] = "unlisted"
        go.wait(); r = c.post("/api/skribls", json=p, headers={**h, "Idempotency-Key": f"one-key-for-two-{n}-abcdefgh", "X-Skribl-Client": "the-same-client-0001-abcdefghijklmnop"}, base_url=BASE)
        out[k] = r.status_code
    CL = {k: client() for k in (0, 1)}
    ts = [threading.Thread(target=post, args=(k,)) for k in (0, 1)]; [t.start() for t in ts]; [t.join() for t in ts]
    said[tuple(sorted(out.values()))] += 1
print("answers:", dict(said)); print("drawings:", one("select count(*) from skribl_posts")[0], "songs:", one("select count(*) from skribl_songs")[0], "held by nobody:", len(orphans()), "bytes", sum(s for _, s in orphans()))
N.SRV.shutdown()

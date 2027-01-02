"""HOW LONG ONE DRAWING IS HELD as it is written again, on a tenth of a processor: of 8, 10, 15 and 23.5 MB; and a play of it that begins just then, over HTTP."""
from slowone import *
M = 1_000_000; SZ = [8 * M, 10 * M, 15 * M, int(23.5 * M)]
u, boss, ids = site([30 * M // 10] * 20 + SZ + [300_000] * 5, range(20), "big"); q(u, "vacuum (truncate off) skribl_posts"); b = serve(CHANGE, u, 7460, SKRIBL_TRUSTED_PROXIES=1); pid = dict(q(u, "select id, public_id from skribl_posts")); slow(); time.sleep(1)
from sqlalchemy import text
AG = "UPDATE skribl_posts SET payload_json = CAST(CAST(payload_json AS text) AS json) WHERE id = (SELECT id FROM skribl_posts WHERE id = %s FOR NO KEY UPDATE SKIP LOCKED)"
for n, i in zip(SZ, ids[20:24]):
    t = time.monotonic(); NOBODY.get(b, f"/api/skribls/{pid[i]}", far(), timeout=300); alone = time.monotonic() - t; time.sleep(1.5)
    out = []
    def wr():
        with psycopg.connect(u) as c: t = time.monotonic(); c.execute(AG, (i,)); c.commit(); out.append(time.monotonic() - t)
    th_ = threading.Thread(target=wr); th_.start(); time.sleep(.15); t = time.monotonic(); s, h, d = NOBODY.get(b, f"/api/skribls/{pid[i]}", far(), timeout=300); p = time.monotonic() - t; th_.join(); time.sleep(1.5)
    print(f"   a drawing of {n / M:.1f} MB: written again in {out[0]:.1f} s; played alone {alone:.1f} s, played as it is being written {p:.1f} s ({s}, {len(d) / 1e6:.1f} MB)", flush=True)
quick(); b.stop(); dropdb(u)

"""TWO (or more) PRESS AT ONCE, over HTTP, as the page does it; nobody else there. What each is told, what came back, each drawing the same. e9.py <tabs> <goes> [drawings] [bytes]"""
from base import *
tabs, goes = int(sys.argv[1]), int(sys.argv[2]); N = int(sys.argv[3]) if len(sys.argv) > 3 else 150; SZ = int(sys.argv[4]) if len(sys.argv) > 4 else 500_000; port = int(os.environ.get("PORT", 7420))
u0 = fresh("tpl"); ids = bulk(u0, [SZ] * N); P = people(CHANGE, u0, ["boss"], admin=["boss"]); boss = P["boss"]; gone(u0, [i for n, i in enumerate(ids) if n % 3], sweep=False); q(u0, "vacuum (truncate off) skribl_posts"); name = u0.rsplit("/", 1)[1]; print("a table of", sizes(u0), flush=True)
same_ = lambda u: dict(q(u, "select id, md5(p::text) from skribl_posts p"))
def page(b, out, wait):
    time.sleep(wait); goes_, log = 0, []
    while True:
        at, n, wrote, t = None, 0, 0, time.monotonic()
        while True:
            s, j = boss.post(b, "/running/songs", {"tidy": True, "before": at}, timeout=600)
            if s != 200: out.append(f"REFUSED {s} {j}"); return
            n += 1; wrote += j["written"]; at = j["before"]
            if not j["more"]: break
        log.append(f"{n} askings, {wrote} written, waits {j['waits']}, still {j['still'] / 1e6:.0f}, {time.monotonic() - t:.1f} s"); goes_ += 1
        if j["still"] and not j["waits"] and goes_ < 3: continue
        break
    out.append(" | ".join(log))
said = collections.Counter()
for go in range(goes):
    u = copydb(name, "two"); b = serve(CHANGE, u, port); was = same_(u); outs = [[] for _ in range(tabs)]; r = random.Random(go)
    T = [threading.Thread(target=page, args=(b, o, r.uniform(0, .6))) for o in outs]; [t.start() for t in T]; [t.join() for t in T]
    s, j = boss.post(b, "/running/songs", {"tidy": True}); print(f"go {go + 1}:", *[o[0] for o in outs], "; the table", sizes(u)["table"], "; the same", same_(u) == was, "; pressed once more:", j, flush=True, sep="\n     "); b.stop(); dropdb(u)
dropdb(u0)

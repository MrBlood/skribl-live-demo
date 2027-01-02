"""A host that did as INTEGRATION.md says: "let the database have one connection more than your pool". A pool of POOL (none over), max_connections POOL + 1, people playing (as many at once as the pool), the button pressed. Who is refused?"""
import sys; sys.path.insert(0, "/tmp/claude-0/s/687834978695/scratchpad/reader/mine")
from mylib import *
os.environ["KEEP"] = "1"
POOL = int(os.environ.get("POOL", 5)); PORT = int(os.environ.get("PORT", 7020)); TREE = os.environ.get("TREE", CHANGE); PRESS = not os.environ.get("NOPRESS")
url = rig.PG + "/c4_day"; P, MADE = load(); nolimits(url)
sids = [r[0] for r in q(url, "select public_id from skribl_posts where id < 306 order by id")]
srv = Mine(TREE, url, PORT, POOL_SIZE=POOL, POOL_OVER=0, **({"WRAP_MORE": os.environ["WRAP_MORE"]} if os.environ.get("WRAP_MORE") else {}))
bad, n, stop, took = [], [0], threading.Event(), []
def player(k):
    r = random.Random(k)
    while not stop.is_set():
        t = time.monotonic()
        try: s, h, d = raw(srv, "GET", f"/api/skribls/{r.choice(sids)}", headers=P["ana"].h(far()), timeout=120)
        except Exception as e: s, d = type(e).__name__, str(e).encode()
        n[0] += 1; took.append(time.monotonic() - t)
        if s != 200: bad.append((round(time.monotonic() - T0, 1), s, d[:60]))
        stop.wait(r.random() * float(os.environ.get("PS", .4)))
def pages():
    while not stop.is_set():
        for w in ("/", "/gallery"):
            s = P["ben"].get(srv, w, timeout=120)[0]; n[0] += 1
            if s != 200: bad.append((round(time.monotonic() - T0, 1), "page " + w, s))
            stop.wait(.5)
T0 = time.monotonic()
ts = [threading.Thread(target=player, args=(k,)) for k in range(int(os.environ.get("PEOPLE", 5)))] + [threading.Thread(target=pages)]; [t.start() for t in ts]
time.sleep(5); print("before the press:", n[0], "asked,", len(bad), "refused", bad[:5], flush=True); b0, n0 = len(bad), n[0]
got = []
if PRESS:
    after = 0
    for _ in range(int(os.environ.get("GOES", 12))):
        s, j = P["boss"].post(srv, "/running/songs", {"after": after}, timeout=300); got.append((s, j if s != 200 else {k: j[k] for k in ("moved", "left", "more", "rests")}))
        if s == 200: after = j["after"]
        if s == 200 and (not j["more"] or j["rests"]): break
else: time.sleep(25)
time.sleep(1); stop.set(); [t.join() for t in ts]
print("the button:", got); print("while it was pressed:", n[0] - n0, "asked,", len(bad) - b0, "not answered yes:", collections.Counter(str(b[1:]) for b in bad[b0:]).most_common(6))
srv.stop()
print("the web's log:", collections.Counter(re.findall(r"(FATAL:[^\n]+|TimeoutError[^\n]+)", open(srv.log.name).read())).most_common(5))

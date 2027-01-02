"""A host with a pool of N connections (POOL1=1): the button pressed, alone and with two tabs and people about."""
from lib import *
P, MADE = load(); boss, juno = P["boss"], P["juno"]; n = os.environ.get("POOL1", "1")
url = copydb("cold2_moved"); b = serve(CHANGE, url, int(os.environ.get("PORT", 7180)), PYTHONPATH=MINE + "/site1", POOL1=n); was = letters(url)
print("connections held by the server:", q(url, "select count(*) from pg_stat_activity where datname = current_database() and pid <> pg_backend_pid()"))
t = time.monotonic(); o = press(b, boss, songs=False); print("alone:", told(o), round(time.monotonic() - t, 1), "s", sizes(url), flush=True)
b.stop(); dropdb(url); url = copydb("cold2_moved"); b = serve(CHANGE, url, int(os.environ.get("PORT", 7180)), PYTHONPATH=MINE + "/site1", POOL1=n); STOP, CODES, LAT = threading.Event(), collections.Counter(), collections.defaultdict(list)
SIDS = [r[0] for r in q(url, "select public_id from skribl_posts")]
def asks(what, fn):
    while not STOP.is_set():
        t = time.monotonic()
        try: s = fn()
        except Exception as e: s = type(e).__name__
        CODES[what, s] += 1; LAT[what].append(time.monotonic() - t); time.sleep(.2)
T = [threading.Thread(target=asks, args=a) for a in (("play", lambda: NOBODY.get(b, f"/api/skribls/{random.choice(SIDS)}")[0]), ("Home", lambda: juno.get(b, "/")[0]), ("post", lambda: juno.post(b, "/posts", {"words": "n", "payload": drawing(random.random(), 60)})[0]), ("healthz", lambda: get(b, "/healthz")[0]))]
[t.start() for t in T]; outs = []; W = [threading.Thread(target=lambda: outs.append(press(b, boss, songs=False))) for _ in range(2)]; t = time.monotonic(); [w.start() for w in W]; [w.join() for w in W]
print("two tabs, people about:", [told(o) for o in outs], round(time.monotonic() - t, 1), "s"); STOP.set(); [t.join(60) for t in T]; print({f"{a} {c}": n for (a, c), n in CODES.items()}, {w: f"{max(v):.1f}" for w, v in LAT.items()}); print(sizes(url), "log:", open(b.log.name).read()[-700:]); b.stop(); dropdb(url)

"""The button pressed on the live plan's share of a processor (a tenth; 256 MB), the site used meanwhile: what each person waits, in each phase. Two drawings of an 8 MB photo among the rest.
slowday.py build (on the same database, fast) | run"""
import os; os.environ.setdefault("RIG_PG", "postgresql://postgres@127.0.0.1:5562")
from lib import *
P, MADE = load(); boss, juno, ana = P["boss"], P["juno"], P["ana"]; url = rig.PG + "/cold2_day"; port = int(os.environ.get("PORT", 7130))
if sys.argv[1] == "build":
    nolimits(url); a = serve(LIVE, url, port)
    for i in range(int(os.environ.get("BIG", 2))): print("a large one", newpost(a, juno, drawing(900 + i, 1500, photo=jpeg(f"big {i}", 12600)), "a large photo"))
    for i in range(3): print("one to change", newpost(a, ana, drawing(950 + i, 300), f"to change {i}"))
    a.stop(); print(sizes(url)); sys.exit()
b = serve(CHANGE, url, port, SKRIBL_TRUSTED_PROXIES=1)
big = [r[0] for r in q(url, "select public_id from skribl_posts order by pg_column_size(payload_json) desc limit 2")]; anaposts = [r[0] for r in q(url, "select public_id from social_posts where words like 'to change%%' and deleted_at is null")] if False else None
sids = [r[0] for r in q(url, "select public_id from skribl_posts where not has_audio")]
PHASE, LAT, CODES, STOP = ["before"], collections.defaultdict(list), collections.Counter(), threading.Event()
def note(what, t, s): LAT[PHASE[0], what].append((time.monotonic() - t, round(t - T0, 1))); CODES[PHASE[0], what, s] += 1
def asks(what, fn, rest):
    def run():
        while not STOP.is_set():
            t = time.monotonic()
            try: s = fn()
            except Exception as e: s = type(e).__name__
            note(what, t, s); time.sleep(rest)
    return threading.Thread(target=run)
rnd = random.Random(2); mine = q(url, "select public_id from social_posts where author_id = %s and skribl_id is not null order by id desc limit 3", ana.rowid) if False else []
T0 = time.monotonic()
ts = [asks("play a large one", lambda: NOBODY.get(b, f"/api/skribls/{rnd.choice(big)}", {**far(), "Accept-Encoding": "gzip"}, timeout=600)[0], 1.0),
      asks("play any other", lambda: NOBODY.get(b, f"/api/skribls/{rnd.choice(sids)}", {**far(), "Accept-Encoding": "gzip"}, timeout=600)[0], 1.0),
      asks("Home", lambda: juno.get(b, "/?feed=everyone", far(), timeout=600)[0], 1.5),
      asks("healthz", lambda: get(b, "/healthz", timeout=600)[0], 1.0),
      asks("post", lambda: ana.post(b, "/posts", {"words": "now", "payload": drawing(rnd.random(), 120)}, timeout=600)[0], 3.0)]
[t.start() for t in ts]; time.sleep(float(os.environ.get("BEFORE", 20))); print("before", sizes(url), flush=True); was = letters(url)
if not os.environ.get("NOSONGS"):
    PHASE[0] = "moving"; t = time.monotonic(); o = press(b, boss, room=False); print("moved", told(o), round(time.monotonic() - t, 1), "s", sizes(url), flush=True)
PHASE[0] = "giving back"; AG = []
def watch():
    """The longest each statement of the pass's own was seen at it"""
    with psycopg.connect(url, autocommit=True) as c:
        while not STOP.is_set():
            for pid, qs, secs, txt in c.execute("select pid, query_start, extract(epoch from clock_timestamp() - query_start), left(query, 30) from pg_stat_activity where datname = current_database() and state = 'active' and (query like 'UPDATE skribl_posts SET payload_json = CAST%%' or query like 'VACUUM%%')").fetchall(): AG.append((str(qs), round(float(secs), 2), txt))
            time.sleep(.1)
W = threading.Thread(target=watch); W.start(); t = time.monotonic(); o = press(b, boss, songs=False); print("given back", told(o), round(time.monotonic() - t, 1), "s", sizes(url), flush=True); print("   each asking:", [(x[3], x[2].get("written"), x[2].get("left")) for x in o if isinstance(x[2], dict)])
m = {}
for at, secs, txt in AG: m[at, txt] = max(secs, m.get((at, txt), 0))
print("   its own statements, the longest:", sorted(((s, x[:12]) for (a, x), s in m.items()), reverse=True)[:10])
from ends import owners; print("   at the end of the file:", *owners(url), sep="\n      "); print("   the newest there were as it was pressed: id", max(was))
PHASE[0] = "after"; time.sleep(8); STOP.set(); [t.join(120) for t in ts]
for ph in ("before", "moving", "giving back", "after"):
    print(f"  {ph:12}", {w: f"{sorted(x[0] for x in v)[len(v)//2]:.2f} / {max(x[0] for x in v):.2f} s ({len(v)})" for (p, w), v in LAT.items() if p == ph})
print("  the longest as it was given back:", sorted([(round(x[0], 1), w, x[1]) for (p, w), v in LAT.items() if p == "giving back" for x in v], reverse=True)[:8])
print({f"{p} {w} {s}": n for (p, w, s), n in CODES.items() if s != 200}); print("log", open(b.log.name).read()[-600:])
b.stop()

"""The MOVING alone, on the live plan's share of a processor: how long each drawing's transaction is open (its row, and its song's, are somebody's no longer than that), seen from the database's side; and what /healthz (asked every half second, five
seconds' patience), a phone's Home with eight pictures, a play and a save do meanwhile. The same first with nothing pressed. TREE=change."""
import collections, pickle
from rig import *
from day import copydb
P, MADE = pickle.load(open(WORK + "/day.pkl", "rb")); boss = P["boss"]; url = copydb(); b = serve(CHANGE, url, 7410, SKRIBL_TRUSTED_PROXIES=1); sids = [r[0] for r in q(url, "select public_id from skribl_posts order by id desc")]; mine = [p for p, w in MADE.values() if w == "ana"]
PHASE, LAT, CODES, STOP, OPEN, LOCKS = ["nothing pressed"], collections.defaultdict(list), collections.Counter(), threading.Event(), {}, collections.Counter()
def timed(what, f):
    t = time.monotonic()
    try: s = f()
    except Exception as e: s = type(e).__name__
    LAT[PHASE[0], what].append(time.monotonic() - t); CODES[PHASE[0], what, s] += 1
def health():
    while not STOP.is_set(): timed("/healthz", lambda: get(b, "/healthz", timeout=5)[0]); time.sleep(.5)
def phone():
    rnd = random.Random(1)
    while not STOP.is_set():
        timed("Home", lambda: P["juno"].get(b, "/?feed=everyone", far())[0]); ts = [threading.Thread(target=timed, args=("a picture", lambda s=s: get(b, f"/s/{s}/poster?w=s", far())[0])) for s in rnd.sample(sids, 8)]; [t.start() for t in ts]; [t.join() for t in ts]; time.sleep(.3)
def player():
    rnd = random.Random(2)
    while not STOP.is_set(): timed("a play", lambda: NOBODY.get(b, f"/api/skribls/{rnd.choice(sids)}", {**far(), "Accept-Encoding": "gzip"})[0]); time.sleep(.4)
def saver():
    i = 0
    while not STOP.is_set(): i += 1; timed("a save", lambda: P["ana"].post(b, f"/p/{mine[i % len(mine)]}/edit", {"payload": drawing(i, 120, music=tune(wav(f"day {i % 20}", 2_190_000)))})[0]); time.sleep(.6)
def seen():
    """The transactions the button's requests have open, by when each began; and what of the two tables each holds."""
    with psycopg.connect(url, autocommit=True) as c:
        while not STOP.is_set():
            for pid, began, age in c.execute("select a.pid, a.xact_start, extract(epoch from clock_timestamp() - a.xact_start) from pg_stat_activity a where a.datname = current_database() and a.pid <> pg_backend_pid() and a.xact_start is not null and a.backend_type = 'client backend' and exists (select 1 from pg_locks l where l.pid = a.pid and l.relation = 'skribl_songs'::regclass and l.mode = 'RowExclusiveLock')"): OPEN[PHASE[0], pid, began] = float(age)
            for n, in c.execute("select count(*) from pg_stat_activity where datname = current_database() and wait_event_type = 'Lock'"): LOCKS[PHASE[0], n] += 1
            time.sleep(.015)
busy = os.environ.get("BUSY", "1") == "1"; ts = [threading.Thread(target=f) for f in [health, seen] + ([phone, player, saver] if busy else [])]; [t.start() for t in ts]; time.sleep(15 if busy else 3); PHASE[0] = "the songs moving"; at, t0, n = 0, time.monotonic(), 0
while True:
    t = time.monotonic(); s, j = boss.post(b, "/running/songs", {"after": at}); n += 1; LAT[PHASE[0], "one asking of the button"].append(time.monotonic() - t); CODES[PHASE[0], "one asking of the button", s] += 1
    if s != 200: print(s, j); break
    at = j["after"]
    if not j["more"]: break
print("moved in", round(time.monotonic() - t0, 1), "s,", n, "askings;", j); STOP.set(); [t.join(60) for t in ts]
for ph in ("nothing pressed", "the songs moving"):
    print(" ", ph); [print(f"     {w:26} the middle {sorted(v)[len(v) // 2]:.2f} s, the longest {max(v):.2f} s, of {len(v)}", {str(c): k for (p, x, c), k in CODES.items() if p == ph and x == w}) for (p, w), v in LAT.items() if p == ph]
    o = sorted(v for (p, _, _), v in OPEN.items() if p == ph); o and print(f"     a transaction with a song in hand was open: the middle {o[len(o) // 2]:.2f} s, the longest {o[-1]:.2f} s, of {len(o)}"); w = {n: k for (p, n), k in LOCKS.items() if p == ph}; print("     how many waited for a lock, by how often seen:", w)

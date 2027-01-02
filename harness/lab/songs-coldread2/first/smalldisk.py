"""The room given back on a disk with too little room for the copy it writes: what the one who pressed is told, how long everybody waits and how often it is tried, what it does to somebody posting meanwhile, and to the database."""
import pickle, shutil
from rig import *
P, MADE = pickle.load(open(WORK + "/day.pkl", "rb")); boss, juno = P["boss"], P["juno"]
url = PG + "/cold_day"; SMALL = WORK + "/small"; b = serve(CHANGE, url, 7170)
free = lambda: shutil.disk_usage(SMALL).free >> 20
def ballast(leave):
    n = free() - leave
    with open(SMALL + "/ballast", "ab") as f:
        for _ in range(max(0, n)): f.write(b"\0" * (1 << 20))
def step():
    after = 0
    while True:
        s, j = boss.post(b, "/running/songs", {"after": after})
        if s != 200: return s, j
        after = j["after"]
        if not j["more"]: return s, j
print("free", free(), "MB; moving:", step(), "; free", free(), "MB; database", q(url, "select pg_database_size('cold_day') >> 20")[0][0])
q(url, "checkpoint"); need = q(url, "select pg_total_relation_size('skribl_posts') >> 20, (select sum(pg_column_size(payload_json)) >> 20 from skribl_posts)")[0]; print("the drawings' table", need[0], "MB, of it drawings", need[1], "MB")
sids = [r[0] for r in q(url, "select public_id from skribl_posts order by id")]
for leave in [int(x) for x in os.environ.get("LEAVE", "40").split(",")]:
    ballast(leave); STOP, LAT, CODES = threading.Event(), [], {}
    def poster():
        i = 0
        while not STOP.is_set():
            i += 1; t = time.monotonic()
            try: s, j = juno.post(b, "/posts", {"words": "now", "payload": drawing(i, 120, photo=jpeg(1, 100))})
            except Exception as e: s, j = type(e).__name__, ""
            CODES[("post", s, str(j)[:60] if s != 200 else "")] = CODES.get(("post", s, str(j)[:60] if s != 200 else ""), 0) + 1; LAT.append(("post", round(time.monotonic() - t, 2)))
    def reader():
        rnd = random.Random(3)
        while not STOP.is_set():
            t = time.monotonic()
            try: s, h, d = get(b, f"/s/{rnd.choice(sids)}/poster?w=s")
            except Exception as e: s = type(e).__name__
            CODES[("picture", s)] = CODES.get(("picture", s), 0) + 1; LAT.append(("picture", round(time.monotonic() - t, 2))); time.sleep(.02)
    ts = [threading.Thread(target=poster), threading.Thread(target=reader)]; [t.start() for t in ts]; time.sleep(1)
    t0 = time.monotonic(); said = boss.post(b, "/running/songs", {"tidy": True}); took = time.monotonic() - t0; time.sleep(1); STOP.set(); [t.join(30) for t in ts]
    print(f"with {leave} MB free: the page is told {said} after {took:.1f} s; free now {free()} MB; the longest a picture waited {max([x for w, x in LAT if w == 'picture'] or [0])} s, a post {max([x for w, x in LAT if w == 'post'] or [0])} s", CODES)
    os.path.exists(SMALL + "/ballast") and os.remove(SMALL + "/ballast")
print("with room:", boss.post(b, "/running/songs", {"tidy": True}), "free", free())
print("answers", {get(b, f"/api/skribls/{s}?for=wrap")[0] for s in sids}, "orphans", len(orphans(url)), "dangling", len(dangling(url)))
L = open(WORK + "/small/pg.log").read(); print("the database's log: no space", L.count("No space left"), "; PANIC", L.count("PANIC"), "; VACUUM tried", L.count("VACUUM (FULL)")); print("\n".join(l for l in L.splitlines() if "PANIC" in l or "crash" in l or "recovery" in l)[:900])

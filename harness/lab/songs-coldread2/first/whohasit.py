"""Nobody on the site but the one who presses. The songs moved and the room asked for straight after, as the page does it, and again each time it is refused, as somebody would who reads 'Somebody was using the drawings' and presses
'Give it back' five seconds later: how often it is done at the first asking, and who had the table."""
import pickle
from rig import *
from day import copydb
P, MADE = pickle.load(open(WORK + "/day.pkl", "rb")); boss = P["boss"]; TREE = os.environ.get("TREE", "change"); tree = CHANGE if TREE == "change" else WORK + "/trees/" + TREE
for go in range(int(os.environ.get("GOES", 5))):
    url = copydb(); b = serve(tree, url, int(os.environ.get("PORT", 7176))); at, t0 = 0, time.monotonic(); WHO, STOP = set(), threading.Event()
    def looks():
        with psycopg.connect(url, autocommit=True) as c:
            while not STOP.is_set():
                for bt, mode, rel in c.execute("select a.backend_type, l.mode, c.relname from pg_locks l join pg_stat_activity a on a.pid = l.pid join pg_class c on c.oid = l.relation where l.granted and a.pid <> pg_backend_pid() and l.mode in ('ShareUpdateExclusiveLock', 'AccessExclusiveLock', 'ShareLock') and (c.relname = 'skribl_posts' or c.oid = (select reltoastrelid from pg_class where relname = 'skribl_posts')) and a.query not like 'VACUUM (FULL)%%'"): WHO.add((bt, mode, rel if not rel.startswith("pg_toast") else "its songs' own pieces"))
                time.sleep(.05)
    while True:
        s, j = boss.post(b, "/running/songs", {"after": at}); at = j["after"]
        if not j["more"]: break
    moved = time.monotonic() - t0; L = threading.Thread(target=looks); L.start(); tries = []
    for i in range(12):
        t = time.monotonic(); s, j = boss.post(b, "/running/songs", {"tidy": True}); tries.append((j.get("ok"), round(time.monotonic() - t, 1)))
        if j.get("ok"): break
        time.sleep(5)
    STOP.set(); L.join(); print(TREE, "go", go + 1, f"moved in {moved:.0f} s; the room asked for:", tries, "; who had it besides:", sorted(WHO) or "nobody", flush=True); b.stop(9); dropdb(url)

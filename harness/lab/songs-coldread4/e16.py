"""NOTHING HELD BACK BY ANYBODY, and yet? A real server with a warm pool; (idle) a session left open that has read a drawing, which keeps no dead row; or (play N REST) people who only play. The room alone, as the page presses it. What it says.
e16.py <goes> idle|play|none [people] [rest]"""
from base import *
from concurrent.futures import ThreadPoolExecutor
goes, what = int(sys.argv[1]), sys.argv[2]; n_ = int(sys.argv[3]) if len(sys.argv) > 3 else 4; rest_ = float(sys.argv[4]) if len(sys.argv) > 4 else .02; port = int(os.environ.get("PORT", 7550)); tree = COLD + "/wasttree" if os.environ.get("OLD") else os.environ.get("TREE", CHANGE); NN = int(os.environ.get("N", 200))
if "5574" in PG: open("/sys/fs/cgroup/cpu/cold4_pg/cpu.cfs_quota_us", "w").write("-1")
u0 = fresh("idle"); P = people(CHANGE, u0, ["boss"], admin=["boss"]); ids = bulk(u0, [400_000] * NN); gone(u0, [i for n, i in enumerate(ids) if n % 8 >= 3], sweep=False); name = u0.rsplit("/", 1)[1]; boss = P["boss"]; said = collections.Counter()
for go in range(goes):
    u = copydb(name, "i"); was = dict(q(u, "select id, md5(payload_json::text) from skribl_posts")); b = serve(tree, u, port, SKRIBL_TRUSTED_PROXIES=1); pids = [r[0] for r in q(u, "select public_id from skribl_posts")]
    with ThreadPoolExecutor(8) as ex: list(ex.map(lambda i: boss.get(b, "/running")[0], range(24)))
    if "5574" in PG: open("/sys/fs/cgroup/cpu/cold4_pg/cpu.cfs_quota_us", "w").write("10000")
    conns = q(u, "select count(*) from pg_stat_activity where datname = current_database() and pid <> pg_backend_pid()")[0][0]; c = None; stop, took = threading.Event(), []
    if what == "idle": c = psycopg.connect(u); c.execute("select id, length(payload_json::text) from skribl_posts limit 1").fetchall()
    def plays():
        r = random.Random(os.urandom(4))
        while not stop.is_set(): t = time.monotonic(); NOBODY.get(b, f"/api/skribls/{r.choice(pids)}", far(), timeout=300); took.append(round(time.monotonic() - t, 2)); time.sleep(r.uniform(0, 2 * rest_))
    T = [threading.Thread(target=plays) for _ in range(n_ if what == "play" else 0)]; [t.start() for t in T]; time.sleep(.5)
    z = sizes(u)["table"]; t = time.monotonic(); o = press(b, boss, songs=False); dt = time.monotonic() - t; stop.set(); [x.join() for x in T]; last = o[-1][2]; said[(last["waits"], last["still"] > 0)] += 1
    if "5574" in PG: open("/sys/fs/cgroup/cpu/cold4_pg/cpu.cfs_quota_us", "w").write("-1")
    print(f"go {go + 1} ({what}{' ' + str(n_) + ' people' if T else ''}, {conns} connections): {z} -> {sizes(u)['table']} MB in {dt:.1f} s; askings (written, waits, s)", [(x[2]["written"], x[2]["waits"], x[3]) for x in o], "; still", round(last["still"] / 1e6), "MB; plays", len(took), max(took or [0]), "s at the most; the same", dict(q(u, "select id, md5(payload_json::text) from skribl_posts")) == was, flush=True)
    if c: c.rollback(); c.close()
    b.stop(); dropdb(u)
print("(waits, still some):", dict(said)); dropdb(u0)

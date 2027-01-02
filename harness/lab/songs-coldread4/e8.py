"""THE WHOLE BUTTON, as the page presses it, on a real server whose pool is warm (as a site's is: eight people asked at once a moment before), NOBODY THERE and nothing open anywhere: the songs moved, then the room. How often does it say "The database had the room in use just now"?
e8.py <goes> <drawings with a song> <bytes of a song> [people who look at Home meanwhile]"""
from base import *
import pickle
goes, N, SZ = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]); look = int(sys.argv[4]) if len(sys.argv) > 4 else 0; port = int(os.environ.get("PORT", 7500)); warm = int(os.environ.get("WARM", 8)); SLOWQ = "/sys/fs/cgroup/cpu/cold4_pg/cpu.cfs_quota_us"
def speed(v):
    if "5574" in PG: open(SLOWQ, "w").write(v)
speed("-1"); u0 = fresh("songs"); P = people(CHANGE, u0, ["boss", "juno"], admin=["boss"]); a = serve(CHANGE, u0, port, SKRIBL_SONGS_ONCE=0); S_ = [wav(f"s {i}", SZ) for i in range(max(2, N // 4))]
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(3) as ex: list(ex.map(lambda i: newpost(a, P["juno"], drawing(f"c {i}", 300, music=tune(S_[i % len(S_)])), "x"), range(N)))
a.stop(); name = u0.rsplit("/", 1)[1]; boss = P["boss"]; print("a site of", sizes(u0), flush=True); said = collections.Counter()
for go in range(goes):
    u = copydb(name, "w"); b = serve(CHANGE, u, port, SKRIBL_TRUSTED_PROXIES=1); speed("10000")
    with ThreadPoolExecutor(8) as ex: list(ex.map(lambda i: boss.get(b, "/running")[0], range(warm * 3))) if warm else None
    conns = q(u, "select count(*) from pg_stat_activity where datname = current_database() and pid <> pg_backend_pid()")[0][0]; stop = threading.Event()
    def looks():
        while not stop.is_set(): boss.get(b, "/"); time.sleep(.05)
    T = [threading.Thread(target=looks) for _ in range(look)]; [t.start() for t in T]
    t = time.monotonic(); o = press(b, boss); took = time.monotonic() - t; stop.set(); [x.join() for x in T]; speed("-1"); r = [x for x in o if x[0] == "room"]; last = r[-1][2]; z = sizes(u)
    said[(last["waits"], bool(last["still"]))] += 1
    print(f"go {go + 1}: {conns} connections; songs {sum(1 for x in o if x[0] == 'songs')} askings, the room {[(x[2]['written'], x[2]['waits'], round(x[2].get('still', 0) / 1e6), x[3]) for x in r]}; table {z['table']} MB holds {z['held']}; {took:.1f} s", flush=True); b.stop(); dropdb(u)
print("(waits, still some to give):", dict(said)); dropdb(u0)

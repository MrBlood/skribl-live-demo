"""The button pressed and pressed again on a server of my own (fast), while the web process is killed (-9), or the database stopped as in a power cut, at any moment; people changing and deleting a few; at the end every drawing beside what main said, to the letter."""
import sys; sys.path.insert(0, "/tmp/claude-0/s/687834978695/scratchpad/reader/mine")
from mylib import *
from before import ask_all
os.environ["KEEP"] = "1"
NAME, PGPORT, PORT = os.environ["NAME"], os.environ["PGPORT"], int(os.environ["PORT"]); sh = HERE + "/mine/pgm.sh"
rig.PG = f"postgresql://postgres@127.0.0.1:{PGPORT}"; url = rig.PG + "/c4_day"; P, MADE = load(); nolimits(url); rnd = random.Random(int(os.environ.get("SEED", 1)))
was = pickle.load(open("mine/work/was.pkl", "rb")); n = collections.Counter(); W = {"WRAP_MORE": HERE + "/mine/norest.py"}
srv = Mine(CHANGE, url, PORT, **W); done = 0; t0 = time.monotonic()
for go in range(int(os.environ.get("GOES", 24))):
    end = {"v": None}
    def press():
        after = 0
        try:
            while True:
                s, j = P["boss"].post(srv, "/running/songs", {"after": after}, timeout=100)
                if s != 200: end["v"] = (s, j); return
                after = j["after"]; n["moved"] += j["moved"]
                if not j["more"]: break
            before = None
            while True:
                s, j = P["boss"].post(srv, "/running/songs", {"tidy": True, "before": before}, timeout=100)
                if s != 200: end["v"] = (s, j); return
                before = j["before"]; n["written"] += j["written"]
                if not j["more"]: end["v"] = j; return
        except Exception as e: end["v"] = type(e).__name__
    t = threading.Thread(target=press); t.start(); time.sleep(rnd.uniform(.15, 2.2))
    how = ["web", "web", "db", "backend"][go % 4]
    if t.is_alive(): n["in the middle of it"] += 1
    if how == "web": srv.stop(9); t.join(); srv = Mine(CHANGE, url, PORT, **W)
    elif how == "db": subprocess.run([sh, "stop", NAME, "immediate"], capture_output=True); subprocess.run([sh, "start", NAME, PGPORT], capture_output=True, check=True); t.join()
    else:
        with psycopg.connect(rig.PG + "/postgres", autocommit=True) as c: c.execute("select pg_terminate_backend(pid) from pg_stat_activity where datname = 'c4_day'")
        t.join()
    n[how] += 1; n["ended: " + str(end["v"])[:60]] += 1
print(dict(n), round(time.monotonic() - t0), "s", flush=True)
end = {"v": None}; out = press(); print("a last press, whole:", end["v"], flush=True)
now = ask_all(srv, P["boss"], list(was), 4); print("compared", len(now), "not the same:", [(k, was[k], now[k]) for k in was if was[k] != now[k]][:5])
print("orphans", orphans(url), "dangling", dangling(url), "inside still", q(url, "select count(*) from skribl_posts p where has_audio and not exists (select 1 from skribl_post_media m where m.post_id = p.id)"), sizes(url), q(url, "select count(*) from pg_class where relname like 'skribl_again%'"))
srv.stop()

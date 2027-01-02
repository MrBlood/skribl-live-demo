"""'Give it back' pressed once, with so much room on the disk (the database's own copy put back for each go), people posting and looking as it is: whether it was done, what the page was told, and whether the database is still there.
TREE=change|mended; LEAVE=a list of MB free; RIG_PG the small disk's."""
import pickle, shutil
from rig import *
P, MADE = pickle.load(open(WORK + "/day.pkl", "rb")); boss, juno = P["boss"], P["juno"]; SMALL = WORK + "/small"; url = PG + "/cold_day"
tree = CHANGE if os.environ.get("TREE", "change") == "change" else WORK + "/trees/mended"; OPT = f"-c max_connections=100 -c max_wal_size={os.environ.get('MAXWAL', '128MB')} -c min_wal_size=32MB -c checkpoint_timeout=30s".split()
def own(*a): return subprocess.run([WORK + "/ownpg.sh", *a], capture_output=True, text=True)
def up(): return subprocess.run(["pg_isready", "-q", "-h", "127.0.0.1", "-p", "5545"]).returncode == 0
free = lambda: shutil.disk_usage(SMALL).free >> 20
out = []
for leave in [int(x) for x in os.environ["LEAVE"].split(",")]:
    own("stop", SMALL + "/pg", "immediate"); subprocess.run(["rm", "-rf", SMALL + "/pg", SMALL + "/ballast"]); subprocess.run(["cp", "-a", WORK + "/pgown/snap", SMALL + "/pg"]); open(SMALL + "/pg.log", "w").close(); own("start", SMALL + "/pg", "5545", *OPT)
    b = serve(tree, url, 7172); sids = [r[0] for r in q(url, "select public_id from skribl_posts order by id")]
    with open(SMALL + "/ballast", "wb") as f:
        for _ in range(free() - leave): f.write(b"\0" * (1 << 20))
    STOP, CODES, LONG = threading.Event(), {}, [0]
    def poster():
        i = 0
        while not STOP.is_set():
            i += 1
            try: s = juno.post(b, "/posts", {"words": "now", "payload": drawing(i, 120, photo=jpeg(1, 100))})[0]
            except Exception as e: s = type(e).__name__
            CODES["post", s] = CODES.get(("post", s), 0) + 1; time.sleep(.2)
    def reader():
        while not STOP.is_set():
            t = time.monotonic()
            try: s = get(b, f"/s/{random.choice(sids)}/poster?w=s")[0]
            except Exception as e: s = type(e).__name__
            CODES["picture", s] = CODES.get(("picture", s), 0) + 1; LONG[0] = max(LONG[0], time.monotonic() - t); time.sleep(.05)
    ts = [threading.Thread(target=poster), threading.Thread(target=reader)]; [t.start() for t in ts]; time.sleep(.6); t0 = time.monotonic()
    said = boss.post(b, "/running/songs", {"tidy": True}); took = time.monotonic() - t0; time.sleep(1.5); STOP.set(); [t.join(30) for t in ts]
    L = open(SMALL + "/pg.log", errors="replace").read(); alive = up()
    if alive: q(url, "select 1")
    r = (leave, "GIVEN BACK" if isinstance(said[1], dict) and said[1].get("ok") else f"told {said[0]} {str(said[1])[:50]}", f"{took:.1f} s", "tries", L.count("STATEMENT:  VACUUM (FULL)") + (1 if "GIVEN" in str(said) else 0), "PANIC" if "PANIC" in L else "", "the database is " + ("up" if alive else "DOWN"), f"free {free()}", f"longest wait {LONG[0]:.1f} s", {f"{a} {c}": n for (a, c), n in CODES.items()})
    print(r, flush=True); out.append(r); b.stop(9)
own("stop", SMALL + "/pg", "immediate")
print(tree.rsplit("/", 1)[1], "of", len(out), ": given back", sum(r[1] == "GIVEN BACK" for r in out), ", panicked", sum(r[5] == "PANIC" for r in out), ", down afterwards", sum("DOWN" in r[6] for r in out))

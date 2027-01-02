"""ONE person watching one of the long drawings at a time (200,000 points; never two at once), one watching ordinary ones, one turning pages. And the button, or not, at the songs of the six long ones. How often is the small database stopped? TREE, NOPRESS, NAME (a server of mine: pgm.sh), TIMES."""
import sys; sys.path.insert(0, "/tmp/claude-0/s/687834978695/scratchpad/reader/mine")
from mylib import *
os.environ["KEEP"] = "1"
NAME, PGPORT, PORT = os.environ["NAME"], os.environ["PGPORT"], int(os.environ["PORT"]); TREE = os.environ.get("TREE", CHANGE); PRESS = not os.environ.get("NOPRESS"); LONGP = int(os.environ.get("LONGP", 1))
rig.PG = f"postgresql://postgres@127.0.0.1:{PGPORT}"; url = rig.PG + "/c4_day"; P, MADE = load(); G = f"/sys/fs/cgroup/memory/reader_pg_{NAME}/"
WG = os.environ.get("WEBCG"); webkills = lambda: int([l for l in open(f"/sys/fs/cgroup/memory/{WG}/memory.oom_control")][-1].split()[1]) if WG else 0
kills = lambda: int([l for l in open(G + "memory.oom_control")][-1].split()[1])
def fresh_server():
    sh = HERE + "/mine/pgm.sh"; subprocess.run([sh, "stop", NAME, "immediate"], capture_output=True)
    subprocess.run(["rm", "-rf", f"{HERE}/mine/pg/{NAME}"], check=True); subprocess.run(["cp", "-a", f"{HERE}/mine/pg/{os.environ.get('FROM', 'pristine')}", f"{HERE}/mine/pg/{NAME}"], check=True)
    subprocess.run([sh, "start", NAME, PGPORT, "slow"], check=True, stdout=subprocess.DEVNULL); nolimits(url)
LONG = drawing(77, 199_980, music=tune(wav("by hand", 3_000_000)), photo=jpeg("by hand", 700)) if os.environ.get("SAVER") else None
for again in range(int(os.environ.get("TIMES", 3))):
    fresh_server(); rows = q(url, "select public_id, id from skribl_posts where replaced_by is null order by id"); big = [a for a, i in rows if i >= int(os.environ.get("BIGFROM", 306))]; small = [a for a, i in rows if i < 306]
    srv = Mine(TREE, url, PORT); bad, n, took, stop = [], collections.Counter(), collections.defaultdict(list), threading.Event(); k0 = kills(); w0 = webkills(); T0 = time.monotonic()
    def ask(what, path):
        t = time.monotonic()
        try: s = raw(srv, "GET", path, headers=P["ana"].h(far()), timeout=120)[0]
        except Exception as e: s = type(e).__name__
        n[what] += 1; took[what].append(round(time.monotonic() - t, 1))
        if s not in (200, 302): bad.append((round(time.monotonic() - T0, 1), what, s))
    peak = [0]
    def weigh():
        while not stop.is_set(): peak[0] = max(peak[0], srv.rss()); stop.wait(.2)
    def watcher(k):
        r = random.Random(k)
        while not stop.is_set(): ask("long", f"/api/skribls/{r.choice(big)}"); stop.wait(1)
    def other():
        r = random.Random(7)
        while not stop.is_set(): ask("play", f"/api/skribls/{r.choice(small)}"); stop.wait(1)
    def saver():
        k = 0
        while not stop.is_set():
            k += 1; t = time.monotonic()
            try: s, j = P["juno"].post(srv, "/posts", {"words": f"long by hand {k}", "payload": LONG}, timeout=120)
            except Exception as e: s = type(e).__name__
            n["save"] += 1; took["save"].append(round(time.monotonic() - t, 1)); stop.wait(4)
            if s != 200: bad.append((round(time.monotonic() - T0, 1), "save", s))
    def pages():
        while not stop.is_set():
            for w in ("/", "/gallery", "/healthz"): ask("page", w); stop.wait(1)
    ts = [threading.Thread(target=watcher, args=(k,)) for k in range(LONGP)] + [threading.Thread(target=other), threading.Thread(target=pages), threading.Thread(target=weigh)] + ([threading.Thread(target=saver)] if os.environ.get("SAVER") else []); [t.start() for t in ts]; time.sleep(15); k1 = kills()
    got, after = [], 305
    if PRESS:
        while True:
            t = time.monotonic()
            try: s, j = P["boss"].post(srv, "/running/songs", {"after": after}, timeout=600)
            except Exception as e: s, j = type(e).__name__, None
            got.append((s, j.get("moved") if isinstance(j, dict) else j, round(time.monotonic() - t, 1)))
            if s != 200: time.sleep(6); got.append("pressed again"); 
            if len(got) > 40: break
            if s == 200:
                after = j["after"]
                if j["rests"]: time.sleep(5); continue
                if not j["more"]: break
    else: time.sleep(float(os.environ["NOPRESS"]))
    k2 = kills(); stop.set(); [t.join() for t in ts]; srv.stop()
    print(f"{again + 1}: {'main' if TREE == LIVE else 'change'} {'pressed' if PRESS else 'no press'} {round(time.monotonic() - T0)} s; the database stopped {k1 - k0} before, {k2 - k1} {'as it was pressed' if PRESS else 'after'}; the web process stopped {webkills() - w0}, most {peak[0]} MB; asked {dict(n)}, longest { {k: max(v) for k, v in took.items()} }; not answered {len(bad)} {bad[:4]}; button {got}", flush=True)

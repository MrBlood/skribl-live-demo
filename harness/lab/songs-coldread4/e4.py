"""PEOPLE AT IT ALL THE WHILE, and nobody with anything open: the button pressed over HTTP on a real server, as its page presses it (three passes at the most), several presses in a row. What it says, what it gave.
e4.py <makers> <rest between, s> <presses> [watchers] [bytes of each of theirs]"""
from base import *
import hashlib
def same_(u): return dict(q(u, "select id, md5(payload_json::text) from skribl_posts"))
makers, rest_, presses = int(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3]); watchers = int(sys.argv[4]) if len(sys.argv) > 4 else 2; SZ = int(sys.argv[5]) if len(sys.argv) > 5 else 400
port = int(os.environ.get("PORT", 7400)); u = fresh("busy"); names = ["boss"] + [f"m{i}" for i in range(makers)]; P = people(CHANGE, u, names, admin=["boss"])
b = serve(CHANGE, u, port, SKRIBL_TRUSTED_PROXIES=1); PH = [jpeg(f"p{i}", SZ) for i in range(6)]
MADE = [newpost(b, P[names[1 + i % makers]], drawing(f"s{i}", 300, photo=PH[i % 6]), "x") for i in range(12)]
ids = bulk(u, [700_000] * 90); q(u, "delete from skribl_posts where id = any(%s)", ids[:60]); q(u, "vacuum (truncate off) skribl_posts"); was = same_(u); print("a site of", sizes(u), flush=True)
Q_ = "/sys/fs/cgroup/cpu/cold4_pg/cpu.cfs_quota_us"
if "5574" in PG: open(Q_, "w").write("10000")
STOP, WANT, N, SLOW = threading.Event(), {}, collections.Counter(), []
def maker(w):
    r, mine, k = random.Random(w), [], 0
    while not STOP.is_set():
        k += 1; t = time.monotonic(); op = r.choice(["post", "edit", "delete"]) if len(mine) > 2 else "post"
        d = drawing(f"{w} {k}", 210, photo=PH[r.randrange(6)])
        if op == "post":
            s, j = P[w].post(b, "/posts", {"words": "now", "payload": d}); ok = s == 200 and j.get("ok")
            if ok: mine.append(j["post"]); WANT[j["post"]] = d
        elif op == "edit":
            p = r.choice(mine); s, j = P[w].post(b, f"/p/{p}/edit", {"payload": d}); ok = s == 200 and j.get("ok")
            if ok: WANT[p] = d
        else:
            p = mine.pop(0); s, j = P[w].post(b, f"/p/{p}/delete", {}); ok = s == 200; WANT.pop(p, None)
        N[op + ("" if ok else f" REFUSED {s}")] += 1; SLOW.append((round(time.monotonic() - t, 2), op)); time.sleep(r.uniform(0, 2 * rest_))
def watcher(n):
    r = random.Random(n)
    while not STOP.is_set():
        pid = r.choice(MADE); t = time.monotonic(); s, h, d = NOBODY.get(b, f"/api/skribls/{SID[pid]}", far()); N["play" + ("" if s == 200 else f" REFUSED {s}")] += 1; SLOW.append((round(time.monotonic() - t, 2), "play")); time.sleep(r.uniform(0, .1))
SID = {p: sid_of(u, p) for p in MADE}
T = [threading.Thread(target=maker, args=(w,)) for w in names[1:]] + [threading.Thread(target=watcher, args=(i,)) for i in range(watchers)]; [t.start() for t in T]; time.sleep(1)
boss = P["boss"]
for go in range(presses):
    log = []
    for passes in range(3):
        at, n, wrote, t = None, 0, 0, time.monotonic()
        while True:
            s, j = boss.post(b, "/running/songs", {"tidy": True, "before": at}, timeout=600)
            if s != 200: print("REFUSED", s, j); break
            at = j["before"]; n += 1; wrote += j["written"]
            if not j["more"]: break
        log.append(f"{n} askings, {wrote} written, waits {j.get('waits')}, still {j.get('still', 0) / 1e6:.1f}, {time.monotonic() - t:.1f} s")
        if not (j.get("still") and not j.get("waits")): break
    print(f"   press {go + 1}:", " | ".join(log), "; table", sizes(u)["table"], flush=True)
    time.sleep(.3)
STOP.set(); [t.join(60) for t in T]
if "5574" in PG: open(Q_, "w").write("-1")
now = same_(u)
bad = []
for p, d in WANT.items():
    s, h, x = NOBODY.get(b, f"/api/skribls/{sid_of(u, p)}", far()); f = json.loads(x)["skribl"]["frames"][0]
    if f["strokes"] != d["frames"][0]["strokes"]: bad.append(p)
print("  ", dict(N), "; the slowest", sorted(SLOW)[-4:], "; of those there from before, gone", len([i for i in was if i not in now]), ", other than they were", len([i for i, v in was.items() if i in now and now[i] != v]), "; of theirs not as last made", bad); b.stop(); dropdb(u)

"""ON A TENTH OF A PROCESSOR AND 256 MB, as live's database has: a go's own time, what it says with people playing, two at once, and how long whoever wants a large one waits. slowone.py <what>"""
import os, sys; os.environ["RIG_PG"] = "postgresql://postgres@127.0.0.1:5574"
from base import *
Q = "/sys/fs/cgroup/cpu/cold4_pg/cpu.cfs_quota_us"
def quick(): open(Q, "w").write("-1")
def slow(): open(Q, "w").write("10000")
def page(b, boss, out, wait=0):
    time.sleep(wait); goes_, log = 0, []
    while True:
        at, n, wrote, t, most = None, 0, 0, time.monotonic(), 0
        while True:
            t1 = time.monotonic(); s, j = boss.post(b, "/running/songs", {"tidy": True, "before": at}, timeout=900); most = max(most, time.monotonic() - t1)
            if s != 200: out.append(f"REFUSED {s} {j}"); return
            n += 1; wrote += j["written"]; at = j["before"]
            if not j["more"]: break
        log.append(f"{n} askings (the longest {most:.1f} s), {wrote} written, waits {j['waits']}, still {j['still'] / 1e6:.0f}, {time.monotonic() - t:.1f} s"); goes_ += 1
        if j["still"] and not j["waits"] and goes_ < 3: continue
        break
    out.append(" | ".join(log))
def site(sizes_, goners, label="slow"):
    quick(); u = fresh(label); P = people(CHANGE, u, ["boss"], admin=["boss"]); ids = bulk(u, sizes_); gone(u, [ids[i] for i in goners], sweep=False); q(u, "checkpoint"); return u, P["boss"], ids
def plays(b, pids, stop, took, rest_=.1):
    r = random.Random(os.urandom(4))
    while not stop.is_set():
        p = r.choice(pids); t = time.monotonic(); s, h, d = NOBODY.get(b, f"/api/skribls/{p}", far(), timeout=300); took.append((round(time.monotonic() - t, 2), s, len(d))); time.sleep(r.uniform(0, 2 * rest_))
if __name__ == "__main__":
    what = sys.argv[1]; M = 1_000_000
    if what in ("alone", "two", "plays"):
        u, boss, ids = site([700_000] * 150, [i for i in range(150) if i % 3]); b = serve(CHANGE, u, 7450, SKRIBL_TRUSTED_PROXIES=1); print(what, sizes(u), flush=True); slow(); outs = [[] for _ in range(2 if what == "two" else 1)]; stop, took = threading.Event(), []
        left = [r[0] for r in q(u, "select public_id from skribl_posts")]; T2 = [threading.Thread(target=plays, args=(b, left, stop, took)) for _ in range(3 if what == "plays" else 0)]; [t.start() for t in T2]
        T = [threading.Thread(target=page, args=(b, boss, o, i * .7)) for i, o in enumerate(outs)]; [t.start() for t in T]; [t.join() for t in T]; stop.set(); [t.join() for t in T2]; quick()
        print(*[o[0] for o in outs], "the table then " + str(sizes(u)), sep="\n   "); took and print("   plays", len(took), "the slowest", sorted(took)[-4:], collections.Counter(s for _, s, _ in took)); b.stop(); dropdb(u)

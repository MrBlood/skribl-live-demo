"""The button pressed as running.js presses it on my copy of the day's site (nine long drawings more), on a server of my own (RIG_PG), people at it; how long each asking took, by what the button was doing then."""
import sys, os, pickle, collections, threading
HERE = "/tmp/claude-0/s/687834978695/scratchpad/reader"; sys.path.insert(0, HERE); os.chdir(HERE)
os.environ["KEEP"] = "1"
from lib import *
from before import ask_all
DB = os.environ.get("DB", "c4_day"); PORT = int(os.environ["PORT"]); CG = os.environ.get("CG"); DISK = os.environ.get("DISK"); TREE = os.environ.get("TREE", CHANGE)
PEOPLE = int(os.environ.get("PEOPLE", 3)); MAKERS = int(os.environ.get("MAKERS", 2)); PRESS = not os.environ.get("NOPRESS"); LEAD = float(os.environ.get("LEAD", 40)); PSLEEP = float(os.environ.get("PSLEEP", 1.5))
url = f"{rig.PG}/{DB}"; nolimits(url)
P, MADE = pickle.load(open(os.environ.get("PKL", "day.pkl"), "rb"))
if os.environ.get("WRAP_MORE"):
    sys.path.insert(0, HERE + "/mine"); from mylib import Mine; srv = Mine(TREE, url, PORT, log=f"mine/logs/{os.environ.get('NAME', 'at')}_web.log", WRAP_MORE=os.environ["WRAP_MORE"])
else: srv = serve(TREE, url, PORT, log=f"mine/logs/{os.environ.get('NAME', 'at')}_web.log")
rows = q(url, "select public_id, id, pg_column_size(payload_json) from skribl_posts where payload_json is not null and replaced_by is null order by id")
sids = [r[0] for r in rows]; big = [r[0] for r in rows if r[1] >= 306]
phase = ["lead"]; bad, took, stop = [], collections.defaultdict(list), threading.Event(); T0 = time.monotonic()
def note(what, s, t0, extra=""):
    dt = time.monotonic() - t0; took[(phase[0], what)].append(round(dt, 2))
    if s != 200: bad.append((round(time.monotonic() - T0, 1), phase[0], what, s, round(dt, 2), str(extra)[:160]))
def player(n):
    r = random.Random(n)
    while not stop.is_set():
        i = r.choice(sids) if r.random() > float(os.environ.get("BIG", .06)) or not big else r.choice(big); t = time.monotonic()
        try:
            s, h, d = raw(srv, "GET", f"/api/skribls/{i}", headers=P["ana"].h(far()), timeout=120); note("play long" if i in big else "play", s, t, i)
            if s == 200 and re.search(rb'"data":\s*"/media/', d): bad.append(("SILENT", i))
        except Exception as e: note("play", type(e).__name__, t, e)
        stop.wait(r.random() * PSLEEP * 2)
def home():
    while not stop.is_set():
        for w in ("/", "/gallery", "/healthz"):
            t = time.monotonic()
            try: s = P["ben"].get(srv, w, timeout=120)[0]; note("page " + w, s if s != 302 else 200, t)
            except Exception as e: note("page " + w, type(e).__name__, t, e)
            stop.wait(2)
def maker(n):
    r = random.Random(100 + n); w = P[["juno", "cleo"][n % 2]]; k = 0
    while not stop.is_set():
        k += 1; t = time.monotonic()
        try:
            s, j = w.post(srv, "/posts", {"words": f"new {n} {k}", "payload": drawing(r.random(), 300, music=tune(wav(f"new {n} {k % 4}", 400_000)))}, timeout=120); note("post", s if isinstance(j, dict) and j.get("ok") else (s, str(j)[:80]), t, j)
            pid = j["post"] if isinstance(j, dict) and j.get("ok") else None; stop.wait(5)
            if pid:
                t = time.monotonic(); s, j = w.post(srv, f"/p/{pid}/edit", {"payload": drawing(r.random(), 300, music=tune(wav(f"new {n} {k % 4 + 10}", 400_000)))}, timeout=120); note("change", s, t, j)
                if k % 3: stop.wait(3); t = time.monotonic(); s, h, d = w.ask(srv, f"/p/{pid}/delete", {}, timeout=120); note("delete", 200 if s in (200, 302, 303) else s, t, d[:80])
        except Exception as e: note("make", type(e).__name__, t, e)
        stop.wait(5)
seen = []
def watch():
    while not stop.is_set():
        x = dict(t=round(time.monotonic() - T0), web=srv.rss(), ph=phase[0])
        try:
            if CG:
                m = f"/sys/fs/cgroup/memory/{CG}/"; x["rss"] = int(next(l for l in open(m + "memory.stat") if l.startswith("total_rss ")).split()[1]) // 10 ** 6; x["shmem"] = int(next(l for l in open(m + "memory.stat") if l.startswith("total_shmem ")).split()[1]) // 10 ** 6
                x["oom"] = [l.strip() for l in open(m + "memory.oom_control")][-1]; x["fail"] = open(m + "memory.failcnt").read().strip()
            if DISK: v = os.statvfs(DISK); x["free"] = v.f_bavail * v.f_frsize // 10 ** 6
        except Exception as e: x["err"] = str(e)
        seen.append(x); stop.wait(1)
ts = [threading.Thread(target=player, args=(i,)) for i in range(PEOPLE)] + [threading.Thread(target=home)] + [threading.Thread(target=maker, args=(i,)) for i in range(MAKERS)] + [threading.Thread(target=watch)]
[t.start() for t in ts]; time.sleep(LEAD)
print("before:", sizes(url), seen[-1], flush=True)
out = []
def ask(body, ph):
    phase[0] = ph; t = time.monotonic(); s, j = P["boss"].post(srv, "/running/songs", body, timeout=900); dt = round(time.monotonic() - t, 2)
    out.append((round(t - T0), body, s, j, dt)); rested = isinstance(j, dict) and j.get("rests")
    if not (rested and len(out) > 1 and isinstance(out[-2][3], dict) and out[-2][3].get("rests")): print(out[-1], {k: seen[-1].get(k) for k in ("web", "rss", "oom", "free")}, flush=True)
    return j if s == 200 and j.get("ok") else None
def press_js():
    after, goes, ph = 0, 0, "songs"
    while True:
        j = ask({"after": after}, "songs")
        if not j: return False
        after = j["after"]
        if not j["more"]: break
        if j["rests"]: phase[0] = "rest"; time.sleep(10)
    before = None
    while True:
        j = ask({"tidy": True, "before": before}, "room")
        if not j: return False
        if j["more"]:
            before = j["before"]
            if j["rests"]: phase[0] = "rest"; time.sleep(10)
            continue
        goes += 1
        if j["still"] and not j["waits"] and goes < 3: before = None; continue
        return j
if PRESS:
    for p_ in range(6):
        j = press_js(); print(f"PRESS {p_ + 1} ended at {round(time.monotonic() - T0)} s:", j or out[-1][2:], seen[-1], flush=True)
        if j and not j["still"]: break
        time.sleep(12)
else: phase[0] = "nopress"; time.sleep(float(os.environ["NOPRESS"]))
phase[0] = "after"; time.sleep(float(os.environ.get("TAIL", 30))); stop.set(); [t.join() for t in ts]
print("askings", len(out), "longest", max([o[4] for o in out] or [0]), "; moved", sum(o[3].get("moved", 0) for o in out if isinstance(o[3], dict)), "written", sum(o[3].get("written", 0) for o in out if isinstance(o[3], dict)))
print("after:", sizes(url)); print("card", card(srv, P["boss"]))
for k in sorted(took): v = sorted(took[k]); print(f"   {k[0]:8} {k[1]:14} n {len(v):4}  middle {v[len(v) // 2]:6}  95th {v[int(len(v) * .95)]:6}  longest {v[-5:]}")
print("NOT A YES:", len(bad), bad[:30]); print("orphans", orphans(url), "dangling", dangling(url))
print("web most", max(r["web"] for r in seen), "pg rss most", max(r.get("rss", 0) for r in seen), "least free", min(r.get("free", 0) for r in seen), seen[-1])
if os.path.exists(os.environ.get("WAS", "mine/work/was.pkl")):
    was = pickle.load(open(os.environ.get("WAS", "mine/work/was.pkl"), "rb")); now = ask_all(srv, P["boss"], list(was), 2); print("compared", len(now), "not the same:", [(k, was[k], now[k]) for k in was if was[k] != now[k]][:10])
srv.stop()

"""The slow database, and everybody at the SAME few drawings (one of them a large one, MB=...) as the room is given back: who waits longest, and for what. slowhot.py"""
import os; os.environ.setdefault("RIG_PG", "postgresql://postgres@127.0.0.1:5544"); os.environ.setdefault("SMALLWEB", "1")
from common import *
port = int(os.environ.get("PORT", 7300)); MB = float(os.environ.get("MB", 10.6)); url = newdb("hot"); migrate(CHANGE, url); P = people(CHANGE, url, ["boss", "juno", "ana"], admin=["boss"]); boss, juno, ana = P["boss"], P["juno"], P["ana"]
b = serve(CHANGE, url, port, SKRIBL_TRUSTED_PROXIES=1)
def photo(mb): return {"data": "data:image/jpeg;base64," + base64.b64encode(b"\xff\xd8\xff\xe0" + os.urandom(int(mb * 750_000))).decode(), "name": "t.jpg", "fit": "cover", "offset": {"x": .5, "y": .5}, "zoom": 1, "opacity": 1, "blur": 0}
pids = []
for i in range(3):
    pg = [page(i * 10 + k, 300, photo=photo(MB / max(1, int(-(-MB // 10))))) for k in range(max(1, int(-(-MB // 10))))]
    pids.append(newpost(b, juno, drawing(i, 300, pages=pg) if len(pg) > 1 else drawing(i, 300, photo=photo(MB)), "large"))
g = put(url, [2_900_000] * 25); gone(url, g, sweep=False); print("made", sizes(url), flush=True)
sids = [sid_of(url, p) for p in pids]; LAT, CODES, STOP = collections.defaultdict(list), collections.Counter(), threading.Event(); PHASE = ["before"]
def asks(what, fn, rest):
    def run():
        while not STOP.is_set():
            ph, t = PHASE[0], time.monotonic(); s = fn(); LAT[ph, what].append(round(time.monotonic() - t, 2)); CODES[ph, what, s] += 1; time.sleep(rest)
    return threading.Thread(target=run)
rnd = random.Random(1)
ts = [asks("play a large one", lambda: NOBODY.get(b, f"/api/skribls/{rnd.choice(sids)}", {**far(), "Accept-Encoding": "identity"}, timeout=600)[0], .3), asks("its words changed", lambda: juno.post(b, f"/p/{rnd.choice(pids)}/edit", {"words": "large " + str(rnd.random())}, timeout=600)[0], .5),
      asks("a heart on it", lambda: ana.post(b, f"/p/{rnd.choice(pids)}/like", {}, timeout=600)[0], .5), asks("Home", lambda: ana.get(b, "/?feed=everyone", far(), timeout=600)[0], 1), asks("healthz", lambda: get(b, "/healthz", timeout=600)[0], .5), asks("post", lambda: ana.post(b, "/posts", {"words": "now", "payload": drawing(rnd.random(), 120)}, timeout=600)[0], 2)]
[t.start() for t in ts]; time.sleep(15); PHASE[0] = "giving back"; t = time.monotonic(); before = None; each = []
while True:
    t1 = time.monotonic(); s, j = boss.post(b, "/running/songs", {"tidy": True, "before": before}, timeout=600); each.append((round(time.monotonic() - t1, 1), j.get("written"), j.get("waits"), round((j.get("still") or 0) / 1e6))); before = j["before"]
    if not j["more"] and not (j["still"] and not j["waits"] and len(each) < 12): break
    if not j["more"]: before = None
print("given back in", round(time.monotonic() - t, 1), each, sizes(url), flush=True); PHASE[0] = "after"; time.sleep(6); STOP.set(); [t.join(120) for t in ts]
for ph in ("before", "giving back", "after"): print(f"  {ph:12}", {w: f"{sorted(v)[len(v) // 2]} / {max(v)} s ({len(v)})" for (p, w), v in LAT.items() if p == ph})
print({f"{a} {c} {s}": n for (a, c, s), n in CODES.items() if s != 200}); b.stop()

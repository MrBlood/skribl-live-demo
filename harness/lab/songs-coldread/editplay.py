"""A maker saves a change, or takes a drawing back, as people at other addresses press play on it. KIND: old (song inside), new (song put away), none (no song). Nothing held."""
from lab import *
import collections, re as _re, logging; logging.disable(logging.CRITICAL)
import social.accounts as acc
SIZE = int(os.environ.get("SIZE", "3000000")); SPREAD = float(os.environ.get("SPREAD", ".04")); KIND = os.environ.get("KIND", "old"); ACT = os.environ.get("ACT", "edit"); PLAYERS = int(os.environ.get("PLAYERS", "1")); TOLD = os.environ.get("TOLD", "0") == "1"
why = collections.Counter(); _r = acc._resting
def resting(j):
    s = str(sys.exc_info()[1]).replace("\n", " "); m = _re.search(r"\(psycopg\.errors\.(\w+)\)", s); w = _re.search(r"\[SQL: (.{0,64})", s)
    why[(m.group(1) if m else s[:60], w.group(1) if w else "")] += 1; return _r(j)
acc._resting = resting
said = collections.Counter(); slow = 0; lost = 0; t00 = time.time(); n = 0
while time.time() - t00 < float(os.environ.get("SEC", "24")):
    n += 1; raw = wav(f"ep {n}", SIZE); d = drawing(lines=MINE)
    if KIND == "none": pid = Asks(juno).post("/posts", {"words": "w", "payload": {**drawing(), **({"told": "a house"} if TOLD else {})}})["post"]
    elif KIND == "old":
        with inside(): pid = with_song(raw)
    else: pid = with_song(raw)
    if KIND != "none": d["frames"][0]["music"] = tune(raw)
    sid = sid_of(pid); go = threading.Barrier(1 + PLAYERS); out = {}; rnd = random.Random(n); late = [rnd.uniform(-SPREAD / 4, SPREAD) for _ in range(PLAYERS)]
    def act():
        c = Asks(juno); go.wait(); time.sleep(SPREAD / 4); t = time.time()
        r = c.ask(f"/p/{pid}/{ACT}", {"payload": d} if ACT == "edit" else {}); out["act"] = (r.status_code, round(time.time() - t, 2))
    def play(k):
        c = app.test_client(); go.wait(); time.sleep(SPREAD / 4 + late[k]); t = time.time()
        r = c.get(f"/api/skribls/{sid}", base_url=BASE, environ_base={"REMOTE_ADDR": f"10.{k + 1}.{n % 250}.9"}); out[k] = (r.status_code, round(time.time() - t, 2))
    ts = [threading.Thread(target=act)] + [threading.Thread(target=play, args=(k,)) for k in range(PLAYERS)]; [t.start() for t in ts]; [t.join() for t in ts]
    said[out["act"][0]] += 1; slow += any(v[1] > .9 for v in out.values())
print(f"{TREE.rsplit('/', 1)[-1]:8} {KIND:5} {ACT}: {n} goes, answers {dict(said)}, somebody waited a second in {slow}", *[f"\n      {v} {k}" for k, v in why.most_common(4)])
if SkriblSong: print("      orphans", len(orphans()))
N.SRV.shutdown()

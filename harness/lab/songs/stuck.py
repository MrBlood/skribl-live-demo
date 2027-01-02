"""My break S25 (the turn's lock not let go of by a go that failed), in the real thing: a go whose database connection is taken away in the middle, then the button pressed again, and again, and whether the site still answers."""
import sys; sys.path.insert(0, "/tmp/claude-0/s/687834978695/scratchpad/reader/mine")
from mylib import *
from base import fresh
TREE = os.environ.get("TREE", CHANGE)
url = fresh("stuck"); who = people(CHANGE, url, ["ana", "boss"], admin=["boss"]); a = Mine(LIVE, url, 7033)
for k in range(12): newpost(a, who["ana"], drawing(k, 1500, music=tune(wav(f"s {k}", 2_000_000))), f"{k}")
a.stop(); srv = Mine(TREE, url, 7034, WRAP_MORE=HERE + "/mine/norest.py"); said = []
def press():
    t = time.monotonic()
    try: s, j = who["boss"].post(srv, "/running/songs", {"after": 0}, timeout=12)
    except Exception as e: s, j = type(e).__name__, None
    said.append((s, j.get("moved") if isinstance(j, dict) else None, round(time.monotonic() - t, 1)))
t = threading.Thread(target=press); t.start()
for _ in range(400):
    n = q(url, "select count(pg_terminate_backend(pid)) from pg_stat_activity where datname = current_database() and pid <> pg_backend_pid() and position('payload_json' in query) > 0 and state = 'active'")[0][0]
    if n or not t.is_alive(): break
    time.sleep(.002)
t.join(); print("taken away from it in the middle:", n, said, flush=True)
ts = [threading.Thread(target=press) for _ in range(9)]; [x.start() for x in ts]; time.sleep(6)
try: s = get(srv, "/healthz", timeout=5)[0]
except Exception as e: s = type(e).__name__
print("the site, as it is pressed nine times more:", s, flush=True); [x.join() for x in ts]; print(said[1:]); srv.stop(9); dropdb(url)

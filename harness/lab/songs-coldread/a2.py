"""A maker saves a change to an older drawing (its song unchanged) as somebody plays it. Plain requests, nothing held, over and over."""
from lab import *
import collections
SIZE = int(os.environ.get("SIZE", "2000000"))
TRIALS = int(os.environ.get("TRIALS", "12"))
import logging
logging.getLogger("app").setLevel(logging.CRITICAL)
said = collections.Counter(); worst = []
t00 = time.time()
for n in range(TRIALS):
    if time.time() - t00 > 42: break
    a = wav(f"edit {n}", SIZE)
    with inside():
        pid = with_song(a)
    sid = sid_of(pid)
    body = {"payload": {**drawing(lines=MINE), "frames": [dict(drawing(lines=MINE)["frames"][0], music=tune(a))]}}
    out = {}
    go = threading.Barrier(2)
    wait = random.Random(n).uniform(0, float(os.environ.get("SPREAD", ".04")))
    def edit():
        c = Asks(juno); go.wait(); t = time.time()
        r = c.ask(f"/p/{pid}/edit", body); out["edit"] = (r.status_code, (r.get_json() or {}).get("error"), round(time.time() - t, 2))
    def play():
        c = Asks(owner); go.wait(); time.sleep(wait); t = time.time()
        r = c.c.get(f"/api/skribls/{sid}", base_url=BASE); out["play"] = (r.status_code, round(time.time() - t, 2))
    ts = [threading.Thread(target=f) for f in (edit, play)]
    [t.start() for t in ts]; [t.join() for t in ts]
    said[(out["edit"][0], out["edit"][1], out["play"][0])] += 1
    worst.append((round(wait, 3), out))
    now = one("select public_id from skribl_posts where public_id = (select skribl_id from social_posts where public_id = ?)", pid)[0]
    if out["edit"][0] != 200: assert now == sid, "changed after all?"
for w in worst:
    if w[1]["edit"][0] != 200 or w[1]["edit"][2] > .8 or w[1]["play"][1] > .8: print(w)
print("edit status, its error, play status:", dict(said))
print("orphans", orphans())
N.SRV.shutdown()

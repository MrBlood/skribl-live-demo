from lab import *
import collections, traceback
import social.accounts as acc
SIZE = int(os.environ.get("SIZE", "3000000"))
errs = collections.Counter(); first = {}
_r = acc._resting
def resting(j):
    e = sys.exc_info()
    k = e[0].__name__ + ": " + str(e[1])[:260].replace("\n", " ")
    errs[k[:90]] += 1
    if k[:60] not in first:
        first[k[:60]] = traceback.format_exc()
    return _r(j)
acc._resting = resting
said = collections.Counter(); t00 = time.time(); n = 0
while time.time() - t00 < 30:
    n += 1
    a = wav(f"edit {n}", SIZE)
    with inside():
        pid = with_song(a)
    sid = sid_of(pid)
    body = {"payload": {**drawing(lines=MINE), "frames": [dict(drawing(lines=MINE)["frames"][0], music=tune(a))]}}
    out = {}
    go = threading.Barrier(2); wait = random.Random(n).uniform(0, .04)
    def edit():
        c = Asks(juno); go.wait(); t = time.time()
        r = c.ask(f"/p/{pid}/edit", body); out["edit"] = (r.status_code, (r.get_json() or {}).get("error"), round(time.time() - t, 2))
    def play():
        c = Asks(owner); go.wait(); time.sleep(wait); t = time.time()
        r = c.c.get(f"/api/skribls/{sid}", base_url=BASE); out["play"] = (r.status_code, round(time.time() - t, 2))
    ts = [threading.Thread(target=f) for f in (edit, play)]
    [t.start() for t in ts]; [t.join() for t in ts]
    said[(out["edit"][0], out["play"][0])] += 1
print(n, dict(said)); print(dict(errs))
for k, v in first.items():
    print("-----"); print("\n".join(l[:300] for l in v.splitlines()[-45:]))
N.SRV.shutdown()

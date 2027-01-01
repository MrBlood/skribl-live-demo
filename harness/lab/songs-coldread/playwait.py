"""How long a play waits when its drawing is being saved: a play begun at every moment of the save."""
from lab import *
import statistics, logging; logging.disable(logging.CRITICAL)
SIZE = int(os.environ.get("SIZE", "3000000")); raw = wav("pw", SIZE); got = []; saves = []; t00 = time.time(); n = 0
base_ = None
d = drawing(lines=MINE); d["frames"][0]["music"] = tune(raw); d["frames"][0]["photo"] = photo()
while time.time() - t00 < 20:
    n += 1; pid = with_song(raw); sid = sid_of(pid); go = threading.Barrier(2); out = {}; late = (n % 12) * .012
    def save(): c = Asks(juno); go.wait(); t = time.time(); out["code"] = c.ask(f"/p/{pid}/edit", {"payload": d}).status_code; saves.append(time.time() - t)
    def play(): c = app.test_client(); go.wait(); time.sleep(late); t = time.time(); r = c.get(f"/api/skribls/{sid}", base_url=BASE, environ_base={"REMOTE_ADDR": f"10.3.{n % 250}.{n // 250 + 1}"}); got.append((round(late, 3), round(time.time() - t, 3), r.status_code))
    ts = [threading.Thread(target=f) for f in (save, play)]; [t.start() for t in ts]; [t.join() for t in ts]
quiet = []
for k in range(12):
    pid = with_song(raw); sid = sid_of(pid); t = time.time(); app.test_client().get(f"/api/skribls/{sid}", base_url=BASE, environ_base={"REMOTE_ADDR": f"10.4.{k}.1"}); quiet.append(time.time() - t)
print(TREE.rsplit("/", 1)[-1], n, "saves", round(statistics.median(saves), 3), "s | a play by itself", round(statistics.median(quiet), 3), "| a play beside one: median", round(statistics.median(g[1] for g in got if g[2] == 200), 3), "longest", max(g[1] for g in got), "| answers", {c: sum(1 for g in got if g[2] == c) for c in {g[2] for g in got}})
N.SRV.shutdown()

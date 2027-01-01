"""Two people, each at an address of their own, press play on the same older drawing in nearly the same moment. Nothing held."""
from lab import *
import collections, logging; logging.disable(logging.CRITICAL)
SIZE = int(os.environ.get("SIZE", "3000000")); SPREAD = float(os.environ.get("SPREAD", ".06")); OLD = os.environ.get("OLD", "1") == "1"
took, said = [], collections.Counter(); t00 = time.time(); n = 0
while time.time() - t00 < float(os.environ.get("SEC", "25")):
    n += 1; raw = wav(f"two {n}", SIZE)
    if OLD:
        with inside(): pid = with_song(raw)
    else: pid = with_song(raw)
    sid = sid_of(pid); go = threading.Barrier(2); out = {}; late = random.Random(n).uniform(0, SPREAD)
    def play(k):
        c = Asks(owner).c if k else Asks(None).c; go.wait(); time.sleep(late * k); t = time.time()
        r = c.get(f"/api/skribls/{sid}", base_url=BASE, environ_base={"REMOTE_ADDR": f"10.0.{n % 250}.{k + 1}"}); out[k] = (r.status_code, round(time.time() - t, 2))
    ts = [threading.Thread(target=play, args=(k,)) for k in (0, 1)]; [t.start() for t in ts]; [t.join() for t in ts]
    took.append(max(out[0][1], out[1][1])); views = one("select views_total from skribl_posts where public_id = ?", sid)[0]
    moved = one("select count(*) from skribl_post_media m join skribl_posts p on p.id = m.post_id where p.public_id = ?", sid)[0] if SkriblSong else None
    said[(out[0][0], out[1][0], f"counted {views}", f"moved {moved}", "waited a second" if took[-1] > .9 else "at once")] += 1
print(TREE.rsplit("/", 1)[-1], n, "goes"); [print("  ", v, k) for k, v in said.most_common()]
N.SRV.shutdown()

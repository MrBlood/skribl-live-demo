"""A play pressed as its drawing is being saved: where is it counted afterwards?"""
from lab import *
import collections, logging; logging.disable(logging.CRITICAL)
raw = wav("ct", 2_000_000); said = collections.Counter(); t00 = time.time(); n = 0; d = drawing(lines=MINE); d["frames"][0]["music"] = tune(raw)
while time.time() - t00 < 16:
    n += 1; pid = with_song(raw); sid = sid_of(pid); go = threading.Barrier(2); out = {}; late = (n % 10) * .012
    def save(): c = Asks(juno); go.wait(); out["code"] = c.ask(f"/p/{pid}/edit", {"payload": d}).status_code
    def play(): c = app.test_client(); go.wait(); time.sleep(late); out["play"] = c.get(f"/api/skribls/{sid}", base_url=BASE, environ_base={"REMOTE_ADDR": f"10.5.{n % 250}.{n // 250 + 1}"}).status_code
    ts = [threading.Thread(target=f) for f in (save, play)]; [t.start() for t in ts]; [t.join() for t in ts]
    if out["play"] != 200: continue
    now = one("select id, views_total from skribl_posts where public_id = ?", sid_of(pid)); v = one("select count(*) from skribl_views where post_id = ?", now[0])[0]
    said[f"total {now[1]}, for Hot {v}"] += 1
print(TREE.rsplit("/", 1)[-1], "the newest version's plays after one play beside a save:", dict(said)); N.SRV.shutdown()

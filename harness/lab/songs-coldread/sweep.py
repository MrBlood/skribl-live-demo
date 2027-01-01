"""`python -m skribl.sweep --delete` on a store that rides, as somebody posts a song nobody had held for two days."""
from lab import *
import datetime
from skribl import create_post, read_payload
raw = wav("swept"); said = {}; held, go = threading.Event(), threading.Event()
with app.app_context():      # (left behind: a post refused under somebody else's key, a delete in the deploy's minute)
    db.session.add(SkriblSong(key=name(raw), data=raw, size=len(raw), kept_at=N.utcnow() - datetime.timedelta(days=2))); db.session.commit()
def posts():
    with app.test_request_context("/", base_url=BASE):
        p = drawing(); p["frames"][0]["music"] = tune(raw); said["id"] = create_post(p, author_id=juno[1]).public_id; held.set(); go.wait(8); db.session.commit()
def sweeps():
    with app.app_context():
        said["swept"] = len(storage.sweep_orphans(STORE, db.session, dry_run=False)); db.session.commit()
a, b = threading.Thread(target=posts), threading.Thread(target=sweeps); a.start(); held.wait(8); b.start(); time.sleep(1); go.set(); a.join(); b.join()
with app.app_context(): print(said, "the song of the drawing just posted:", read_payload(said["id"], viewer_id=juno[1])["frames"][0]["music"]["data"][:30], "| in the table:", one("select count(*) from skribl_songs")[0])
N.SRV.shutdown()

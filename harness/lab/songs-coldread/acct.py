"""Somebody deletes their account as one of their older drawings is played: two drawings of theirs share a song, the first moved already."""
from lab import *
import collections, logging; logging.disable(logging.CRITICAL)
from skribl import delete_author
said = collections.Counter(); t00 = time.time(); n = 0
while time.time() - t00 < 20:
    n += 1; who = person(f"leaver{n}", f"Leaver {n}"); raw = wav(f"lv {n}", 3_000_000)
    p1 = with_song(raw, who=who)
    with inside(): p2 = with_song(raw, who=who)
    sid = sid_of(p2); go = threading.Barrier(2); out = {}; late = random.Random(n).uniform(0, .05)
    def leave():
        from sqlalchemy import exc
        go.wait(); time.sleep(late)
        with app.test_request_context("/", base_url=BASE):
            try: delete_author(who[1]); db.session.commit(); out["left"] = "gone"
            except exc.SQLAlchemyError as e: db.session.rollback(); out["left"] = type(e.orig).__name__ if getattr(e, "orig", None) else type(e).__name__
    def play():
        c = app.test_client(); go.wait(); out["play"] = c.get(f"/api/skribls/{sid}", base_url=BASE, environ_base={"REMOTE_ADDR": f"10.9.{n % 250}.9"}).status_code
    ts = [threading.Thread(target=leave), threading.Thread(target=play)]; [t.start() for t in ts]; [t.join() for t in ts]
    said[(out["left"], out["play"])] += 1
print(n, dict(said), "orphans", len(orphans())); N.SRV.shutdown()

"""The button reaches a drawing its maker is taking back; and one its maker is changing."""
from lab import *
import logging; logging.disable(logging.CRITICAL)
from skribl import delete_post, replace_post
def run(what, first):
    raws = [wav(f"{what} {i}") for i in range(4)]
    with inside(): pids = [with_song(r) for r in raws]
    sids = [sid_of(p) for p in pids]; held, go, out = threading.Event(), threading.Event(), {}
    def holds():
        with app.test_request_context("/", base_url=BASE): first(sids[1], pids[1], raws); db.session.flush(); held.set(); go.wait(8); db.session.commit()
    def press():
        t = time.time(); r = Asks(owner).ask("/running/songs", {"after": 0}); out["said"] = (r.status_code, r.get_json(silent=True), round(time.time() - t, 1))
    a, b = threading.Thread(target=holds), threading.Thread(target=press); a.start(); held.wait(8); b.start(); time.sleep(1); go.set(); a.join(); b.join()
    print(what, out["said"], "orphans", len(orphans()), [(s[:4], (one("select length(cast(payload_json as text)) from skribl_posts where public_id = ?", s) or ["gone"])[0]) for s in sids])
run("taken back", lambda sid, pid, raws: delete_post(sid, author_id=juno[1]))
def change(sid, pid, raws):
    d = drawing(lines=MINE); d["frames"][0]["music"] = tune(raws[1]); new = replace_post(sid, d, author_id=juno[1]).public_id
    db.session.execute(sa.text("update social_posts set skribl_id = :n where public_id = :p"), {"n": new, "p": pid})
run("changed, its song the same", change)
def change2(sid, pid, raws):
    d = drawing(lines=MINE); d["frames"][0]["music"] = tune(raws[3]); new = replace_post(sid, d, author_id=juno[1]).public_id
    db.session.execute(sa.text("update social_posts set skribl_id = :n where public_id = :p"), {"n": new, "p": pid})
run("changed, for the song of a later one", change2)
N.SRV.shutdown()

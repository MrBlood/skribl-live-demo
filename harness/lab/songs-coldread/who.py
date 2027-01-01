"""Whoever may not have the drawing, may they have its song? Each case: what the drawing's own address answers and what the song's does."""
from lab import *
import logging; logging.disable(logging.CRITICAL)
from skribl import set_post_visibility
from social.models import Person, Block
kit = person("kit", "Kit Vale")
PEOPLE = [("signed out", None), ("kit", kit), ("admin", owner), ("its maker", juno)]
def ask(tag, sid, key):
    a = [Asks(w).c.get(f"/api/skribls/{sid}?for=wrap", base_url=BASE).status_code for _, w in PEOPLE]; r = [Asks(w).c.get("/media/" + key, base_url=BASE) for _, w in PEOPLE]
    b = [x.status_code for x in r]
    print(f"{tag:34} drawing {a} song {b} {'SAME' if a == b else '*** DIFFERENT ***'} kept: {sorted({x.headers.get('Cache-Control') for x in r if x.status_code == 200})}")
def fresh(n):
    raw = wav(n); pid = with_song(raw); return pid, sid_of(pid), name(raw), raw
def vis(sid, v, **k):
    with app.test_request_context("/", base_url=BASE): set_post_visibility(sid, v, **k); db.session.commit()
pid, sid, key, _ = fresh("open"); ask("as posted", sid, key)
vis(sid, "private", author_id=juno[1]); ask("private", sid, key)
pid, sid, key, _ = fresh("down"); vis(sid, SkriblPost.WITHHELD, require_author=False); ask("withheld by the site", sid, key)
pid, sid, key, _ = fresh("person")
with app.app_context(): db.session.execute(sa.update(Person).where(Person.id == juno[0]).values(taken_down_at=N.utcnow())); db.session.commit()
ask("its maker taken down", sid, key)
with app.app_context(): db.session.execute(sa.update(Person).where(Person.id == juno[0]).values(taken_down_at=None)); db.session.commit()
import social
with app.app_context():
    db.session.execute(sa.update(SkriblPost).where(SkriblPost.public_id == sid).values(visibility=social.LETTER)); db.session.commit()
ask("a letter's (and no letter row)", sid, key)
pid, sid, key, raw = fresh("earlier"); Asks(kit).post("/posts", {"words": "", "draw_back": pid, "payload": drawing(lines=MINE)})
Asks(juno).post(f"/p/{pid}/edit", {"payload": drawing(lines=MINE)})
print("the song its maker took out, in the version a draw-back keeps:"); ask("  that earlier version", sid, key)
N.SRV.shutdown()

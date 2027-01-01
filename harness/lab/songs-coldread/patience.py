"""Is a request's own lock_timeout always as it was after put_away: moved, in somebody's hands, unreadable, taken back, nothing inside?"""
from lab import *
import logging; logging.disable(logging.CRITICAL)
def row(pid): return db.session.execute(sa.select(SkriblPost).where(SkriblPost.public_id == sid_of(pid))).scalar_one()
def older(seed):
    with inside(): return with_song(wav(seed))
def ask(tag, pid, before=None, was="7s"):
    hold = None
    with app.test_request_context("/", base_url=BASE):
        r = row(pid); db.session.execute(sa.text(f"set local lock_timeout = '{was}'")) if was else None; first = db.session.execute(sa.text("show lock_timeout")).scalar()
        if before: hold = before(r)
        t = time.time(); got = storage.put_away(r); took = round(time.time() - t, 3); after = db.session.execute(sa.text("show lock_timeout")).scalar(); act = db.session.is_active
        db.session.execute(sa.text("select 1")); db.session.commit()
    if hold: hold()
    print(f"  {tag:34} moved {got} in {took} s, patience {first} -> {after}", "" if first == after else "*** NOT PUT BACK", "session fine" if act else "*** session not active")
import psycopg
def taken(r):
    c = psycopg.connect(OWN.url); c.execute("select 1 from skribl_posts where id = %s for update", (r.id,)); return lambda: (c.rollback(), c.close())
def song_taken(seed):
    def f(r):
        c = psycopg.connect(OWN.url); c.execute("insert into skribl_songs (key, data, size, kept_at) values (%s, 'x', 1, now())", (name(wav(seed)),)); return lambda: (c.rollback(), c.close())
    return f
def gone(r):
    with psycopg.connect(OWN.url, autocommit=True) as c: c.execute("delete from social_posts where skribl_id = %s", (r.public_id,)); c.execute("delete from skribl_posts where id = %s", (r.id,))
def spoilt(r):
    p = json.loads(json.dumps(r.payload_json)); p["frames"][0]["music"]["data"] = "data:audio/wav;base64,UklGRg"; r.payload_json = p; db.session.flush()
ask("moved", older("p1")); ask("moved, nothing set", older("p2"), was=None); ask("its row in somebody's hands", older("p3"), taken); ask("its song in somebody's hands", older("p4"), song_taken("p4")); ask("unreadable", older("p5"), spoilt); ask("taken back meanwhile", older("p6"), gone)
N.SRV.shutdown()

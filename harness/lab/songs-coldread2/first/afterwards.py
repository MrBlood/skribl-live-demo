"""Every connection the site keeps, as it is after the room was given back, and after it was refused (somebody reading): its patience, whether it commits by itself, its isolation. And who may: a role that does not own the table."""
import sys
sys.path.insert(0, "/tmp/claude-0/s/828744287579/scratchpad/cold/work")
from rig import *
url = newdb("aft"); migrate(CHANGE, url)
os.environ.update(env_for(url)); sys.path.insert(0, CHANGE); os.chdir(CHANGE); sys.dont_write_bytecode = True
from app import app, db
from skribl import give_room_back
import sqlalchemy as sa
def conns(tag):
    with app.app_context():
        e = db.engine; cs = [e.connect() for _ in range(6)]; out = [(c.execute(sa.text("show lock_timeout")).scalar(), c.connection.driver_connection.autocommit, c.get_isolation_level()) for c in cs]; [c.close() for c in cs]; print(tag, set(out))
conns("before")
with app.app_context():
    for i in range(6): print("given back", give_room_back(), end="; ")
    print()
conns("after it was given back six times")
with app.app_context():
    h = psycopg.connect(url); h.execute("select count(*) from skribl_posts"); t = time.monotonic(); print("somebody reading all the while:", give_room_back(), round(time.monotonic() - t, 2), "s"); h.rollback(); h.close()
conns("after it was refused")
with app.app_context():      # the connection ended in the middle
    q(url, "insert into skribl_posts (public_id, title, caption, payload_json, has_audio, kind, pages, views_total, created_at, visibility) select 'x' || g, 't', '', to_json(repeat(md5(g::text), 20000)), false, 'pad', 1, 0, now(), 'unlisted' from generate_series(1, 400) g")
    def end(): time.sleep(.15); print("ended:", q(url, "select pg_terminate_backend(pid) from pg_stat_activity where query like 'VACUUM (FULL)%%' and datname = current_database()"))
    threading.Thread(target=end).start(); t = time.monotonic()
    try: print("its connection ended in the middle:", give_room_back(), round(time.monotonic() - t, 2), "s")
    except Exception as e: print("its connection ended in the middle:", type(e).__name__, str(e)[:100])
    db.session.remove()
conns("after that")
with psycopg.connect(url, autocommit=True) as c:
    c.execute("drop role if exists cold_guest"); c.execute("create role cold_guest login"); c.execute("grant all on all tables in schema public to cold_guest")
e2 = sa.create_engine(url.replace("postgresql://postgres@", "postgresql+psycopg://cold_guest@"))
import skribl.room as room
was = room.session; from sqlalchemy.orm import Session
q(url, "delete from skribl_posts"); before = q(url, "select pg_total_relation_size('skribl_posts') >> 20")[0][0]; room.session = lambda: Session(e2); print("asked by a role that does not own the table:", room.give_room_back(), "; the table", before, "MB, then", q(url, "select pg_total_relation_size('skribl_posts') >> 20")[0][0]); room.session = was; e2.dispose()
q(url, "drop owned by cold_guest"); q(url, "drop role cold_guest")

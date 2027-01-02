"""The connection that gives the room back ended in the middle of it: what the seam says, and what the connections are afterwards."""
import sys
sys.path.insert(0, "/tmp/claude-0/s/828744287579/scratchpad/cold/work")
from rig import *
url = newdb("mid"); migrate(CHANGE, url); os.environ.update(env_for(url)); sys.path.insert(0, CHANGE); os.chdir(CHANGE); sys.dont_write_bytecode = True
from app import app, db
from skribl import give_room_back
import sqlalchemy as sa
q(url, "insert into skribl_posts (public_id, title, caption, payload_json, has_audio, kind, pages, views_total, created_at, visibility) select 'x' || g, 't', '', to_json((select string_agg(md5(random()::text || i || g), '') from generate_series(1, 30000) i)), false, 'pad', 1, 0, now(), 'unlisted' from generate_series(1, 200) g"); print("the table", q(url, "select pg_total_relation_size('skribl_posts') >> 20")[0][0], "MB")
for how in ("terminate", "cancel"):
    def end(): time.sleep(.5); print(f"   {how}:", q(url, f"select pg_{how}_backend(pid) from pg_stat_activity where query like 'VACUUM (FULL)%%' and datname = current_database() and state = 'active' and pid <> pg_backend_pid()"))
    with app.app_context():
        threading.Thread(target=end).start(); t = time.monotonic()
        try: print(how, "->", give_room_back(), round(time.monotonic() - t, 2), "s")
        except Exception as e: print(how, "->", type(e).__name__, str(e)[:120], round(time.monotonic() - t, 2), "s")
        db.session.remove(); cs = [db.engine.connect() for _ in range(6)]; print("   afterwards", {(c.execute(sa.text("show lock_timeout")).scalar(), c.connection.driver_connection.autocommit) for c in cs}, "rows", q(url, "select count(*) from skribl_posts")[0][0]); [c.close() for c in cs]

"""give_room_back on a database of its own: giveback.py TREE   (DATABASE_URL: a PostgreSQL, or none for SQLite)"""
import base64, os, random, struct, sys, tempfile, time
tree = sys.argv[1]; sys.path[:0] = [tree, tree + "/harness"]; os.chdir(tree)
import owndb
own = owndb.fresh(tempfile.mkdtemp() + "/t.db"); os.environ.update(DATABASE_URL=own.url, SECRET_KEY="x", BLOOBY_LOCK="0", SKRIBL_CSRF_PROTECT="1")
from app import app, db
import sqlalchemy as sa, skribl
from skribl import create_post, give_room_back, put_songs_away, room_taken, songs_inside
store = app.blueprints["skribl"].skribl_media_store
def wav(seed, n=2_000_000):
    pcm = random.Random(seed).randbytes(n); return "data:audio/wav;base64," + base64.b64encode(b"RIFF" + struct.pack("<I", 36 + n) + b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 1, 1, 44100, 88200, 2, 16) + b"data" + struct.pack("<I", n) + pcm).decode()
def whole(): return db.session.execute(sa.text("select pg_database_size(current_database())")).scalar() if db.engine.dialect.name == "postgresql" else os.path.getsize(db.engine.url.database)
with app.test_request_context("/", base_url="http://localhost"):
    db.create_all(); kinds, store._kinds = store._kinds, ()
    songs = [wav(i) for i in range(5)]
    for i in range(30):
        pts = [{"x": 40 + k, "y": 200 + k % 60, "t": k * 16, "color": "#7c5cff", "size": 5, **({"start": True} if not k else {})} for k in range(400)]
        create_post({"version": 2, "playbackMode": "replay", "canvasSize": {"cssWidth": 816, "cssHeight": 612}, "visibility": "unlisted", "frames": [{"strokes": pts, "strokeGroups": [400], "music": {"data": songs[i % 5], "name": "a.wav"}}]}, author_id="me"); db.session.commit()
    store._kinds = kinds
    mb = lambda b: round(b / 1e6, 1)
    print("before", mb(whole()), [(p["what"], mb(p["bytes"]), p["count"]) for p in room_taken()][:4], "inside", songs_inside()); db.session.commit()
    t, at = time.time(), 0
    while True:
        g = put_songs_away(after=at); db.session.commit(); at = g["after"]
        if not g["more"]: break
    print("moved", g, round(time.time() - t, 2), "s;", mb(whole()), [(p["what"], mb(p["bytes"]), p["count"]) for p in room_taken()][:4]); db.session.commit()
    t = time.time(); ok = give_room_back(); print("given back:", ok, round(time.time() - t, 2), "s;", mb(whole()), [(p["what"], mb(p["bytes"]), p["count"]) for p in room_taken()][:4])
    if not ok:
        try:
            with db.engine.connect().execution_options(isolation_level="AUTOCOMMIT") as c: c.execute(sa.text("VACUUM"))
        except Exception as e: print("why:", str(e)[:300])

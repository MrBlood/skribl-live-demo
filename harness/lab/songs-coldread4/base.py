"""My own ground: an empty migrated site kept as a template, copied for each thing tried; drawings put in as rows (so a shape is what I say it is); and the room asked for as the page asks it."""
from common import *
TPLE = "c4_empty"
def fresh(label="x"):
    with psycopg.connect(PG + "/postgres", autocommit=True) as c:
        if not c.execute("select 1 from pg_database where datname = %s", (TPLE,)).fetchone():
            c.execute(f"create database {TPLE}"); migrate(CHANGE, f"{PG}/{TPLE}")
    return copydb(TPLE, label)
def bulk(url, sizes_, chunk=4000):
    """Drawings of so many bytes each, in this order, quick: made by the database itself of its own noise (base64 of random bytes: it does not shrink)."""
    with psycopg.connect(url, autocommit=True) as c:
        ids = []
        for n in sizes_:
            p = json.dumps({"frames": [{"strokes": [], "strokeGroups": [], "background": {"color": "#f6f2ea"}, "photo": {"data": "data:image/jpeg;base64," + noise(n)}}], "schemaVersion": 2, "version": 2})
            ids.append(c.execute("insert into skribl_posts (public_id, title, payload_json, has_audio, delete_token_hash, created_at, visibility, views_total) values (%s, '', %s, false, %s, now(), 'public', 0) returning id", (uuid.uuid4().hex[:12], p, "x" * 64)).fetchone()[0])
        return ids
PAGE = """
import json, os, sys, time
sys.path.insert(0, os.getcwd())
from app import app, db
from skribl import give_room_back, room_taken
import social.running as running
import sqlalchemy as sa
running.SPARE = int(os.environ.get("SPARE", 20_000_000))
size = lambda: db.session.execute(sa.text("select pg_total_relation_size('skribl_posts')")).scalar()
with app.test_request_context():
    out = []
    for p in range(int(os.environ.get("PRESSES", 1))):
        goes, log = 0, []
        while True:
            at, n, wrote, t = None, 0, 0, time.monotonic()
            while True:
                if at is None and not running.spare(room_taken()): g = dict(written=0, before=0, left=0, more=False, waits=False, none=True)
                else: g = give_room_back(before=at, commit=db.session.commit)
                at = g["before"]; n += 1; wrote += g["written"]; still = 0 if g["more"] else running.spare(room_taken())
                if not g["more"]: break
            log.append(dict(askings=n, wrote=wrote, waits=g["waits"], still=round(still / 1e6, 1), none=g.get("none", False), s=round(time.monotonic() - t, 2), table=round(size() / 1e6, 1)))
            db.session.commit()
            goes += 1
            if still and not g["waits"] and goes < 3: continue
            break
        out.append(log)
    e = next((p for p in room_taken() if p["what"] == "empty"), {})
print("@@" + json.dumps([out, e.get("bytes", 0), e.get("to_give", 0)]))
"""
def page_press(url, tree=CHANGE, **env):
    """The button as the page presses it, room alone, PRESSES times over: [[a pass's own numbers, ...] a press, ...], empty, to_give"""
    r = subprocess.run([PY, "-c", PAGE], cwd=tree, env=env_for(url, **env), capture_output=True, text=True)
    return json.loads(r.stdout.split("@@")[-1]) if "@@" in r.stdout else r.stderr[-1800:]
def show(x):
    if isinstance(x, str): return x
    return "\n".join(f"   press {i + 1}: " + " | ".join(f"{p['askings']} askings, {p['wrote']} written, waits {p['waits']}, still {p['still']}, table {p['table']} MB, {p['s']} s" + (", NOTHING TO GIVE" if p["none"] else "") for p in log) for i, log in enumerate(x[0])) + f"\n   empty then {x[1] / 1e6:.1f} MB, to_give {x[2] / 1e6:.1f}"

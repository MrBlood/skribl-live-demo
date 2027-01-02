"""Skribl's own calls made straight (no browser, no page), in a process of their own: room_call(url, tree, seconds=..., straight=True) as the page asks them, one asking after another."""
from lib import *
CODE = """
import json, os, sys, time
sys.path.insert(0, os.getcwd())
from app import app, db
from skribl import give_room_back, put_songs_away
import sqlalchemy as sa
SECS = float(os.environ.get("SECS_A_GO", 2.0)); GOES = int(os.environ.get("GOES_MOST", 10 ** 6))
with app.test_request_context():
    at, out = None, []
    if os.environ.get("SONGS"):
        a = 0
        while True:
            g = put_songs_away(after=a, seconds=SECS, commit=db.session.commit); a = g["after"]
            if not g["more"]: break
    size = lambda: db.session.execute(sa.text("select pg_total_relation_size('skribl_posts')")).scalar()
    while len(out) < GOES:
        t = time.monotonic(); g = give_room_back(before=at, seconds=SECS, commit=db.session.commit); at = g["before"]
        out.append((g["written"], g["left"], g["waits"], round(time.monotonic() - t, 2), round(size() / 1e6, 2))); db.session.commit()
        if not g["more"]: break
print("@@" + json.dumps(out))
"""
def room_call(url, tree=CHANGE, **env):
    r = subprocess.run([PY, "-c", CODE], cwd=tree, env=env_for(url, **env), capture_output=True, text=True)
    return json.loads(r.stdout.split("@@")[-1]) if "@@" in r.stdout else r.stderr[-1500:]
noise = lambda n, seed=None: base64.b64encode((random.Random(seed).randbytes if seed is not None else os.urandom)(int(n * 3 / 4))).decode()
def put(url, sizes_, **more):
    """Drawings of so many bytes each, in this order, each committed by itself."""
    with psycopg.connect(url, autocommit=True) as c:
        ids = []
        for n in sizes_:
            p = json.dumps({"frames": [{"strokes": [], "strokeGroups": [], "background": {"color": "#f6f2ea"}, "photo": {"data": "data:image/jpeg;base64," + noise(n)}}], "schemaVersion": 2, "version": 2})
            ids.append(c.execute("insert into skribl_posts (public_id, title, payload_json, has_audio, delete_token_hash, created_at, visibility, views_total) values (%s, '', %s, false, %s, now(), 'public', 0) returning id", (uuid.uuid4().hex[:12], p, "x" * 64)).fetchone()[0])
        return ids
def gone(url, ids, sweep=True):
    with psycopg.connect(url, autocommit=True) as c:
        c.execute("delete from skribl_posts where id = any(%s)", (ids,))
        if sweep: c.execute("vacuum (index_cleanup on, truncate off) skribl_posts")

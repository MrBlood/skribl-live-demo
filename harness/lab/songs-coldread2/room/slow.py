"""The room given back a few drawings at a time ON THE LIVE PLAN'S SHARE OF A PROCESSOR (a tenth; 256 MB): how long it takes, how long any one statement has a row, and how long somebody reading or saving waits. By Skribl's own give_room_back (this tree's).
python3 slow.py build | run"""
import base64, os, random, sys, threading, time
import psycopg
B = os.environ.get("PGAT", "postgresql://postgres@127.0.0.1:5544/")
if sys.argv[1] == "build":
    with psycopg.connect(B + "postgres", autocommit=True) as a: a.execute("drop database if exists slow_try"); a.execute("create database slow_try")
os.environ.update({"DATABASE_URL": B + "slow_try", "SECRET_KEY": "slow", "SKRIBL_CSRF_PROTECT": "1"})
sys.path.insert(0, "/tmp/claude-0/s/828744287579/scratchpad/songs")
from app import app, db
import sqlalchemy as sa
from skribl import give_room_back, room_taken
from skribl.models import SkriblPost
c = psycopg.connect(B + "slow_try", autocommit=True)
size = lambda: round(c.execute("select pg_total_relation_size('skribl_posts')").fetchone()[0] / 1e6)
if sys.argv[1] == "build":
    with app.app_context(): db.create_all()
    noise = lambda n: base64.b64encode(os.urandom(int(n * 3 / 4))).decode()
    rnd, kinds = random.Random(7), [True] * 75 + [False] * 230; rnd.shuffle(kinds); ids = []
    with app.app_context():
        for k, s in enumerate(kinds):
            p = {"frames": [{"strokes": [], "noise": noise(rnd.choice([20_000, 60_000, 150_000, 300_000, 1_500_000])), "music": {"data": "data:audio/wav;base64," + noise(2_900_000)} if s else None}]}
            db.session.add(SkriblPost(public_id=f"slow{k:07d}", title="", payload_json=p, delete_token_hash="x" * 64, has_audio=False)); db.session.commit()
        c.execute("vacuum skribl_posts")
        for (i,) in c.execute("select id from skribl_posts where length(payload_json::text) > 2500000 order by id").fetchall():
            row = db.session.get(SkriblPost, i); p = dict(row.payload_json); p["frames"] = [dict(p["frames"][0], music=None)]; row.payload_json = p; db.session.commit(); db.session.expunge_all()
    print("built:", size(), "MB"); sys.exit()
was = c.execute("select md5(string_agg(public_id || md5(payload_json::text), ',' order by id)) from skribl_posts").fetchone()[0]
stop, waits = threading.Event(), {"read": [], "save": []}
ids = [r[0] for r in c.execute("select id from skribl_posts").fetchall()]; rnd = random.Random(1)
small = [r[0] for r in c.execute("select id from skribl_posts where length(payload_json::text) < 400000").fetchall()]
def go(kind, sql):
    with psycopg.connect(B + "slow_try", autocommit=True) as r:
        while not stop.is_set():
            t = time.monotonic(); r.execute(sql, (rnd.choice(small),)); waits[kind].append(time.monotonic() - t); time.sleep(.4)
alone = []
for sql in ("select length(payload_json::text) from skribl_posts where id = %s", "update skribl_posts set title = title where id = %s"):
    ts = []
    for _ in range(12): t = time.monotonic(); c.execute(sql, (rnd.choice(small),)); ts.append(time.monotonic() - t); time.sleep(.3)
    alone.append((round(sorted(ts)[6], 2), round(max(ts), 2)))
print("with nothing pressed: a read, a save (the middle, the longest):", alone)
T = [threading.Thread(target=go, args=("read", "select length(payload_json::text) from skribl_posts where id = %s")), threading.Thread(target=go, args=("save", "update skribl_posts set title = title where id = %s"))]; [t.start() for t in T]
t0, s0, at, n, goes = time.monotonic(), size(), None, 0, []
with app.test_request_context():
    while True:
        t = time.monotonic(); g = give_room_back(before=at, commit=db.session.commit); goes.append(round(time.monotonic() - t, 1)); n += 1; at = g["before"]
        if not g["more"]: break
took = time.monotonic() - t0; stop.set(); [t.join() for t in T]
say = lambda v: (len(v), round(sorted(v)[len(v) // 2], 2), round(max(v), 2))
print(f"given back: {s0} -> {size()} MB in {took:.0f} s, {n} askings, the longest {max(goes)} s; a read (how many, the middle, the longest) {say(waits['read'])}; a save {say(waits['save'])}; every drawing the same: {c.execute('select md5(string_agg(public_id || md5(payload_json::text), chr(44) order by id)) from skribl_posts').fetchone()[0] == was}")

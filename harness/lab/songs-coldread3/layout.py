"""The room's own pass on a small table (45 drawings, half of them of half a megabyte, half small with a song of theirs just moved), somebody reading and saving meanwhile, asked .05 s at a time as the suite asks it: how often is the room NOT given by one whole pass, by two, by three? And what stands at the end when it is not.
layout.py GOES"""
from common import *
import threading as th
HOLD = float(os.environ.get("HOLD", 0))
CODE2 = """
import json, os, sys, time
sys.path.insert(0, os.getcwd())
from app import app, db
import skribl.room as room
from skribl import give_room_back
import sqlalchemy as sa
with app.test_request_context():
    size = lambda: db.session.execute(sa.text("select pg_total_relation_size('skribl_posts')")).scalar()
    out = []
    for p in range(3):
        at, goes, wrote, waits = None, 0, 0, False
        while True:
            g = give_room_back(before=at, seconds=float(os.environ.get("SECS_A_GO", .05)), commit=db.session.commit); at = g["before"]; goes += 1; wrote += g["written"]; waits = waits or g["waits"]
            if not g["more"]: break
        out.append((goes, wrote, waits, round(size() / 1e6, 1))); db.session.commit()
print("@@" + json.dumps(out))
"""
res = []
for go in range(int(sys.argv[1])):
    url = newdb("lay"); migrate(CHANGE, url); rnd = random.Random(go); small, big = [], []
    for i in range(20):
        small += put(url, [930_000]); big += put(url, [667_000])
        with psycopg.connect(url, autocommit=True) as c: c.execute("select 1")
    for i in small: q(url, "update skribl_posts set payload_json = '{\"frames\": []}'::json where id = %s", i)      # (its song moved)
    z = sizes(url); STOP = th.Event()
    def looks(n):
        r = random.Random(n)
        with psycopg.connect(url) as c:
            while not STOP.is_set():
                for sql in ("select length(cast(payload_json as text)) from skribl_posts where id = %s", "update skribl_posts set title = title where id = %s"): c.execute(sql, (r.choice(small + big),)); time.sleep(HOLD); c.commit()
                time.sleep(.004)
    T = [th.Thread(target=looks, args=(n,)) for n in range(int(os.environ.get("PEOPLE", 1)))]; [t.start() for t in T]
    r = subprocess.run([PY, "-c", CODE2], cwd=CHANGE, env=env_for(url), capture_output=True, text=True); STOP.set(); [t.join() for t in T]
    o = json.loads(r.stdout.split("@@")[-1]) if "@@" in r.stdout else r.stderr[-800:]; res.append(o); print(go + 1, z["table"], "holds", z["held"], "->", o, flush=True); dropdb(url)

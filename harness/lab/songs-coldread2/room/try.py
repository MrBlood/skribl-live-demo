"""CAN THE ROOM THE SONGS LEFT BE GIVEN BACK A LITTLE AT A TIME, WITH NOBODY WAITING? (Jan 1; FUTURE.md 6bq.)
A table like live's: 75 drawings with a song inside (3 MB), 230 without, in the order they were made; the songs taken out of them one row at a time; then, in place of VACUUM FULL, each drawing written
again by the database itself, newest first, and plain VACUUMs between. What the table takes after each, how long any one statement holds a row, and how long somebody reading a drawing ever waits.
python3 try.py [scale]      (a database of its own on 127.0.0.1:5433)"""
import os, random, sys, threading, time
import psycopg
K = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
ADMIN = "postgresql://postgres@127.0.0.1:5433/postgres"
DB = "compact_try"
with psycopg.connect(ADMIN, autocommit=True) as a:
    a.execute(f"drop database if exists {DB}"); a.execute(f"create database {DB}")
URL = ADMIN.replace("/postgres", "/" + DB, 1).replace("postgresql:/" + DB, "postgresql://postgres") if False else f"postgresql://postgres@127.0.0.1:5433/{DB}"
c = psycopg.connect(URL, autocommit=True)
c.execute("create table skribl_posts (id serial primary key, song boolean, payload_json json)")
c.execute("alter table skribl_posts set (autovacuum_enabled = false, toast.autovacuum_enabled = false)")
def noise(n):      # (base64 of noise, as a song or a photo is: nothing of it gets smaller)
    import base64
    return base64.b64encode(os.urandom(int(n * 3 / 4))).decode()
rnd, kinds = random.Random(7), [True] * 75 + [False] * 230
rnd.shuffle(kinds)
for k in kinds:
    lines = noise(rnd.choice([20_000, 60_000, 150_000, 300_000, 1_500_000]) * K)
    c.execute("insert into skribl_posts (song, payload_json) values (%s, json_build_object('lines', %s::text, 'song', %s::text))", (k, lines, noise(2_900_000 * K) if k else None))
size = lambda: round(c.execute("select pg_total_relation_size('skribl_posts')").fetchone()[0] / 1e6, 1)
live = lambda: round(c.execute("select sum(pg_column_size(payload_json)) from skribl_posts").fetchone()[0] / 1e6, 1)
was = c.execute("select md5(string_agg(id || ':' || md5(payload_json->>'lines'), ',' order by id)) from skribl_posts").fetchone()[0]
c.execute("vacuum skribl_posts")
print(f"as it is: the table {size()} MB, what its rows hold {live()} MB")
# somebody reading, all the while
stop, waits = threading.Event(), []
def reads():
    with psycopg.connect(URL, autocommit=True) as r:
        while not stop.is_set():
            t = time.monotonic(); r.execute("select length(payload_json::text) from skribl_posts where id = %s", (rnd.randint(1, 305),)).fetchone(); waits.append(time.monotonic() - t); time.sleep(.01)
def saves():
    with psycopg.connect(URL, autocommit=True) as r:
        while not stop.is_set():
            t = time.monotonic(); r.execute("update skribl_posts set song = song where id = %s", (rnd.randint(1, 305),)); waits.append(time.monotonic() - t); time.sleep(.05)
ts = [threading.Thread(target=f) for f in (reads, saves)]; [t.start() for t in ts]
held = []
def one(sql, *a):
    t = time.monotonic(); c.execute(sql, a); held.append(time.monotonic() - t)
def vacuum():
    t = time.monotonic(); c.execute("vacuum skribl_posts"); return round(time.monotonic() - t, 2)
ids = [r[0] for r in c.execute("select id from skribl_posts where song order by id").fetchall()]
for n, i in enumerate(ids):
    one("update skribl_posts set payload_json = json_build_object('lines', payload_json->>'lines') where id = %s", i)
v = vacuum()
print(f"its songs taken out, one drawing at a time: {size()} MB, rows hold {live()} MB (the vacuum {v} s)")
every = [r[0] for r in c.execute("select id from skribl_posts order by id desc").fetchall()]
for turn in range(3):
    for n, i in enumerate(every):
        one("update skribl_posts set payload_json = (payload_json::text)::json where id = %s", i)
        if n % 40 == 39: vacuum()
    v = vacuum()
    print(f"each written again, the newest first, turn {turn + 1}: {size()} MB (the last vacuum {v} s)")
stop.set(); [t.join() for t in ts]
same = c.execute("select md5(string_agg(id || ':' || md5(payload_json->>'lines'), ',' order by id)) from skribl_posts").fetchone()[0] == was
print(f"every drawing as it was: {same}; the longest any one of ours held a row {max(held) * 1000:.0f} ms; somebody reading or saving waited at the most {max(waits) * 1000:.0f} ms, in {len(waits)} goes")
c.execute("vacuum full skribl_posts"); print(f"(written anew whole, as it was to be: {size()} MB)")
c.close()
with psycopg.connect(ADMIN, autocommit=True) as a: a.execute(f"drop database {DB}")

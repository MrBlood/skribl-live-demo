"""Where along the turn the table is at its smallest: sizes after each sweep. python3 curve.py SCALE SWEEP_EVERY [vacuum-while-moving 0|1] [seed]"""
import base64, os, random, sys, time
import psycopg
K, EVERY, VM, SEED = float(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 0, int(sys.argv[4]) if len(sys.argv) > 4 else 7
DB = f"compact_c{os.getpid()}"; ADMIN = "postgresql://postgres@127.0.0.1:5433/postgres"
with psycopg.connect(ADMIN, autocommit=True) as a: a.execute(f"create database {DB}")
c = psycopg.connect(f"postgresql://postgres@127.0.0.1:5433/{DB}", autocommit=True)
c.execute("create table skribl_posts (id serial primary key, song boolean, payload_json json)"); c.execute("alter table skribl_posts set (autovacuum_enabled = false, toast.autovacuum_enabled = false)")
noise = lambda n: base64.b64encode(os.urandom(int(n * 3 / 4))).decode()
rnd, kinds = random.Random(SEED), [True] * 75 + [False] * 230; rnd.shuffle(kinds)
for k in kinds: c.execute("insert into skribl_posts (song, payload_json) values (%s, json_build_object('lines', %s::text, 'song', %s::text))", (k, noise(rnd.choice([20_000, 60_000, 150_000, 300_000, 1_500_000]) * K), noise(2_900_000 * K) if k else None))
size = lambda: c.execute("select pg_total_relation_size('skribl_posts')").fetchone()[0] / 1e6
c.execute("vacuum (index_cleanup on) skribl_posts"); s0 = size()
for n, (i,) in enumerate(c.execute("select id from skribl_posts where song order by id").fetchall()):
    c.execute("update skribl_posts set payload_json = json_build_object('lines', payload_json->>'lines') where id = %s", (i,))
    if VM and n % 10 == 9: c.execute("vacuum (index_cleanup on) skribl_posts")
c.execute("vacuum (index_cleanup on) skribl_posts"); s1 = size(); held = c.execute("select sum(pg_column_size(payload_json)) from skribl_posts").fetchone()[0] / 1e6
curve = []
for n, (i,) in enumerate(c.execute("select id from skribl_posts order by id desc").fetchall()):
    c.execute("update skribl_posts set payload_json = (payload_json::text)::json where id = %s", (i,))
    if n % EVERY == EVERY - 1: c.execute("vacuum (index_cleanup on) skribl_posts"); curve.append((n + 1, round(size())))
c.execute("vacuum (index_cleanup on) skribl_posts"); end = size()
t = c.execute("select reltoastrelid::regclass::text from pg_class where oid = 'skribl_posts'::regclass").fetchone()[0]
order = {r[0]: k for k, r in enumerate(c.execute(f"select chunk_id, count(*) from {t} group by 1 order by 1").fetchall())}
tail = c.execute(f"select chunk_id, min((ctid::text::point)[0]::int), max((ctid::text::point)[0]::int), count(*) from {t} group by 1 order by 3 desc limit 6").fetchall()
pages = c.execute(f"select pg_relation_size('{t}') / 8192").fetchone()[0]
print("pages", pages, "; the last in the file: (which of the written, from its page, to its page, pieces)", [(order[a], b, d, e) for a, b, d, e in tail], "of", len(order))
c.execute("vacuum full skribl_posts")
print(f"scale {K}, a sweep every {EVERY}, {'swept' if VM else 'not swept'} while moving, seed {SEED}: {s0:.0f} -> {s1:.0f} MB, rows hold {held:.0f}; then {curve}; at the end {end:.0f}; written anew {size():.0f}")
c.close()
with psycopg.connect(ADMIN, autocommit=True) as a: a.execute(f"drop database {DB}")

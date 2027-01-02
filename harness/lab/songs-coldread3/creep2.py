"""As creep.py, and the room was let go of AFTER somebody's transaction began (the songs moved meanwhile): nothing of it is room. Small drawings, so that each asking writes under a megabyte.
creep2.py <small drawing bytes> <how many> <MB let go of>"""
from common import *
n, many, mb = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
url = newdb("creep"); migrate(CHANGE, url)
g = put(url, [1_000_000] * mb)
q(url, "create extension if not exists pgcrypto")
q(url, "insert into skribl_posts (public_id, title, payload_json, has_audio, delete_token_hash, created_at, visibility, views_total) select 't' || n, '', json_build_object('frames', json_build_array(json_build_object('strokes', json_build_array(), 'x', (select string_agg(encode(gen_random_bytes(960), 'base64'), '') from generate_series(1, %s) where n > 0)))), false, repeat('x', 64), now(), 'public', 0 from generate_series(1, %s) n", max(1, n // 1300), many)
q(url, "vacuum analyze skribl_posts")
hold = psycopg.connect(url); hold.execute("set transaction isolation level repeatable read"); hold.execute("select count(*) from skribl_posts")
gone(url, g)
print("before", sizes(url), "each", q(url, "select avg(pg_column_size(payload_json))::int from skribl_posts"), flush=True)
t = time.time()
for press_ in range(int(os.environ.get("PRESSES", 1))):
    o = room_call(url); print(f"one pass of what the page asks ({press_ + 1}):", len(o), "askings, waits said:", any(x[2] for x in o) if isinstance(o, list) else o, o[:3], "...", o[-3:], sizes(url), round(time.time() - t), "s", flush=True)
hold.rollback(); hold.close()

"""ONLY TINY ONES, at the page's own threshold (twenty megabytes), nobody there; then with something open since before."""
from base import *
def held(url): c = psycopg.connect(url); c.execute("select txid_current()"); return c
u = fresh("tiny2"); t = time.time()
q(u, """insert into skribl_posts (public_id, title, payload_json, has_audio, delete_token_hash, created_at, visibility, views_total)
select substr(md5(g::text), 1, 12), '', json_build_object('frames', '[]'::json, 'k', (select string_agg(md5(g::text || i::text), '') from generate_series(1, 45) i)), false, repeat('x', 64), now(), 'public', 0 from generate_series(1, 28000) g""")
q(u, "delete from skribl_posts where mod(id, 4) <> 0"); q(u, "vacuum (index_cleanup on) skribl_posts"); print("28,000 drawings of", q(u, "select min(pg_column_size(payload_json)), max(pg_column_size(payload_json)) from skribl_posts")[0], "bytes, three in four taken back:", sizes(u), "made in", round(time.time() - t), "s", flush=True)
w0 = q(u, "select pg_current_wal_lsn()")[0][0]; print(" nobody there"); print(show(page_press(u, PRESSES=2)), sizes(u), "; written to the log", q(u, "select pg_size_pretty(pg_current_wal_lsn() - %s::pg_lsn)", w0)[0][0], flush=True)
h = held(u); print(" something open since before"); print(show(page_press(u, PRESSES=4)), sizes(u), flush=True); h.rollback(); h.close(); dropdb(u)

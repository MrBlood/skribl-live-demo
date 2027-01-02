"""How much is said to be empty of a table that is packed as tight as it goes (VACUUM FULL), for sites of other shapes: where the button would be offered for ever."""
from lib import *
def go(label, n, lo, hi, comp=False):
    url = newdb("est"); migrate(CHANGE, url); q(url, "create extension if not exists pgcrypto")
    q(url, f"""insert into skribl_posts (public_id, title, payload_json, has_audio, delete_token_hash, created_at, visibility, views_total, line_json, told, caption)
      select 't' || n, 'a title', json_build_object('x', (select string_agg(encode(gen_random_bytes(1000), 'base64'), '') from generate_series(1, greatest(1, (({lo} + random() * ({hi} - {lo})) / 1370)::int + n * 0))), 'y', repeat('a', (random() * 300)::int)), false, repeat('x', 64), now(), 'public', 0, repeat('{{"a":1}}', 12), null, null from generate_series(1, %s) n""", n)
    q(url, "vacuum full skribl_posts"); z = sizes(url); i, h, m, w = q(url, "select pg_indexes_size('skribl_posts'), sum(pg_column_size(payload_json)), count(*), pg_total_relation_size('skribl_posts') from skribl_posts")[0]
    said = int(w - i - float(h) * 16 / 15 - m * 600); draws = int(w) - max(0, said); print(f"{label}: table {w / 1e6:.1f} MB, drawings {float(h) / 1e6:.1f}, said empty {said / 1e6:.1f} MB; offered: {said >= max(20_000_000, draws // 4)}", flush=True); dropdb(url)
go("20,000 of 1.4 to 7 KB", 20000, 1400, 7000); go("60,000 of 1.4 KB", 60000, 1370, 1380); go("40,000 of 2.7 KB", 40000, 2740, 2750); go("30,000 of 4.1 KB", 30000, 4110, 4120)

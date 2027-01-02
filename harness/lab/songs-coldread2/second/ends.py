"""What stands at the end of the drawings' file, and whose it is: ends.py <url>"""
from lib import *
def ends(url, n=8):
    t = q(url, "select reltoastrelid::regclass::text from pg_class where oid = 'skribl_posts'::regclass")[0][0]
    rows = q(url, f"select chunk_id, min((ctid::text::point)[0])::int, max((ctid::text::point)[0])::int, sum(length(chunk_data)) from {t} group by chunk_id order by 3 desc limit {n}")
    by = {}
    for i, s, pid, at in q(url, "select id, pg_column_size(payload_json), public_id, created_at from skribl_posts"): by.setdefault(s, []).append((i, pid))
    return [(f"{a * 8 / 1000:.1f} to {z * 8 / 1000:.1f} MB", f"{int(s) / 1e6:.2f} MB", by.get(int(s), "another column's, or dead")) for c, a, z, s in rows]
def owners(url, n=6):
    """The same, each by its toast pointer, read off the row itself (pageinspect): (where, how much, id, when it was made)"""
    q(url, "create extension if not exists pageinspect"); rel, oid = q(url, "select reltoastrelid::regclass::text, reltoastrelid::int from pg_class where oid = 'skribl_posts'::regclass")[0]
    at = [r[0] for r in q(url, "select attnum from pg_attribute where attrelid = 'skribl_posts'::regclass and attnum > 0 order by attnum")]; col = at.index(q(url, "select attnum from pg_attribute where attrelid = 'skribl_posts'::regclass and attname = 'payload_json'")[0][0])
    whose, living = {}, {}
    for blk, lp, i in q(url, "select (ctid::text::point)[0]::int, (ctid::text::point)[1]::int, id from skribl_posts"): living.setdefault(blk, {})[lp] = i
    for blk, lps in living.items():
        for lp, attrs in q(url, "select lp, t_attrs from heap_page_item_attrs(get_raw_page('skribl_posts', %s), 'skribl_posts'::regclass) where t_attrs is not null", blk):
            v = bytes(attrs[col] or b"")
            if lp in lps and len(v) == 18 and v[0] == 1: whose[int.from_bytes(v[10:14], "little")] = lps[lp]
    rows = q(url, f"select chunk_id::bigint, min((ctid::text::point)[0])::int, max((ctid::text::point)[0])::int, sum(length(chunk_data)) from {rel} group by chunk_id order by 3 desc limit {n}")
    return [(f"{a * 8192 / 1e6:.1f} to {z * 8192 / 1e6:.1f} MB", f"{int(s) / 1e6:.3f} MB", "drawing", whose.get(c, "?")) for c, a, z, s in rows]
if __name__ == "__main__": print(sizes(sys.argv[1])); print(*ends(sys.argv[1]), sep="\n")

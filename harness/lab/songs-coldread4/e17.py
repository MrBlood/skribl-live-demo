"""THE COUNT, looked at by itself: two drawings written again on one connection within a second; swept on another, which leaves nothing (VACUUM's own words); and the count read before and after the first connection says anything more."""
from base import *
u = fresh("count"); ids = bulk(u, [400_000] * 6); x, y = psycopg.connect(u, autocommit=True), psycopg.connect(u, autocommit=True); notes = []; y.add_notice_handler(lambda d: notes.append(d.message_primary + " " + (d.message_detail or "")))
dead = lambda: y.execute("SELECT pg_stat_get_dead_tuples(reltoastrelid) FROM pg_class WHERE oid = 'skribl_posts'::regclass").fetchone()[0]
x.execute("select 1"); time.sleep(1.2)
for i in ids[:3]: x.execute("update skribl_posts set payload_json = (payload_json::text)::json where id = %s", (i,))
y.execute("vacuum (index_cleanup on, verbose) skribl_posts"); t = " ".join(n for n in notes if "pg_toast" in n); print("VACUUM's own words of the pieces:", re.findall(r"tuples: [^\n]*", t)); print("the count just after it:", dead()); time.sleep(1.1); x.execute("select 1"); time.sleep(.05); print("the count once the other connection has said 'select 1':", dead()); x.close(); y.close(); dropdb(u)

"""AN IDLE SESSION: begun, a drawing read, and left there (no id, no snapshot; the lock a read leaves till its transaction's end). And one left in the middle of reading (a cursor). How the button goes, and how long each asking is."""
from base import *
u0 = fresh("idle"); ids = bulk(u0, [400_000] * 200); gone(u0, [i for n, i in enumerate(ids) if n % 8 >= 3], sweep=False); name = u0.rsplit("/", 1)[1]
for what in sys.argv[1:]:
    u = copydb(name, "i"); was = letters(u); c = psycopg.connect(u)
    if what == "read": c.execute("select id, length(payload_json::text) from skribl_posts limit 1").fetchall()
    if what == "cursor":
        k = c.cursor(name="k"); k.itersize = 1; k.execute("select id, payload_json from skribl_posts order by id"); k.fetchone()
    if what == "prepared": pass
    print(what, sizes(u)["table"], "MB:"); print(show(page_press(u, PRESSES=2)), sizes(u)["table"], "MB; the same", letters(u) == was, flush=True); c.rollback(); c.close(); print("  ...then over:", show(page_press(u, PRESSES=1))); dropdb(u)
dropdb(u0)

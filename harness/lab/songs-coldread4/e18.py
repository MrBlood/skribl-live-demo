"""A HOST WITH ONE CONNECTION A THREAD AND NO MORE (pool_size 1, max_overflow 0, one thread asking): the room, with something open since before, in this version and the one before. e18.py new|old"""
from base import *
u = fresh("onec"); ids = bulk(u, [400_000] * 120); gone(u, [i for n, i in enumerate(ids) if n % 8 >= 3], sweep=True); c = psycopg.connect(u); c.execute("select txid_current()"); q(u, "update skribl_posts set payload_json = (payload_json::text)::json where mod(id, 2) = 0")
t = time.monotonic(); x = page_press(u, tree=COLD + ("/pooltree" if sys.argv[1] == "new" else "/wasttree"), PRESSES=1, POOL_SIZE=1, POOL_OVER=0); print(sys.argv[1], f"{time.monotonic() - t:.0f} s:", x[-700:] if isinstance(x, str) else show(x)); c.rollback(); c.close(); dropdb(u)

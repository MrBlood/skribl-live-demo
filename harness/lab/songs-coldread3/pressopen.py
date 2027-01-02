"""The whole page's button on a site like live's while somebody's transaction is open since before, pressed again and again; then let go. And the same where the open one is WRITING (an xid of its own) or only idle in a transaction that has read."""
from lib import *
from two import page
P, MADE = load(); boss = P["boss"]; port = int(os.environ.get("PORT", 7210))
for how in sys.argv[1].split(","):
    url = copydb(os.environ.get("FROM", "c3_day")); b = serve(CHANGE, url, port); hold = psycopg.connect(url)
    if how == "dump": hold.execute("set transaction isolation level repeatable read"); hold.execute("select count(*) from skribl_posts")
    if how == "write": hold.execute("create table left_open (x int)")
    if how == "read": hold.execute("select count(*) from skribl_posts")
    if how == "elsewhere":      # (an open transaction in ANOTHER database of the same server)
        hold.close(); hold = psycopg.connect(rig.PG + "/postgres"); hold.execute("set transaction isolation level repeatable read"); hold.execute("select count(*) from pg_class")
    print("==", how, sizes(url), flush=True)
    for go in range(int(os.environ.get("GOES", 3))):
        out = []; t = time.monotonic(); page(b, out, None); print("   pressed", go + 1, out, sizes(url), f"{time.monotonic() - t:.1f} s", flush=True)
    hold.rollback(); hold.close(); out = []; page(b, out, None); print("   let go, pressed:", out, sizes(url), flush=True); b.stop(); dropdb(url)

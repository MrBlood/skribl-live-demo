"""THE COUNT ITSELF: (1) track_counts off; (2) pg_stat_reset all the while; (3) another database on the same server with an id taken, and somebody reading in ours; (4) an open read (a snapshot) as a backup has; with room under it that is not enough for all: how much does each press add?"""
from base import *
M = 1_000_000
def held(url, snap=False):
    c = psycopg.connect(url)
    if snap: c.execute("set transaction isolation level repeatable read"); c.execute("select count(*) from skribl_posts")
    else: c.execute("select txid_current()")
    return c
def site(label):
    """60 drawings of 400 KB, 100 taken back among them and swept; then 40 MB of them rewritten past a stand: made by who asks."""
    u = fresh(label); ids = bulk(u, [400_000] * 160); gone(u, [i for n, i in enumerate(ids) if n % 8 >= 3]); return u
for what in sys.argv[1:]:
    u = site(what[:6]); n = u.rsplit("/", 1)[1]; was = letters(u); print(f"== {what}:", sizes(u), flush=True)
    if what == "nocount": 
        with psycopg.connect(PG + "/postgres", autocommit=True) as c: c.execute(f'alter database "{n}" set track_counts = off')
        h = held(u); print("  something open since before, and PostgreSQL told to count nothing"); print(show(page_press(u, PRESSES=5)), sizes(u), flush=True); h.rollback(); h.close(); print("  let go of"); print(show(page_press(u, PRESSES=2)), sizes(u))
    if what == "reset":
        stop = threading.Event()
        def resets():
            with psycopg.connect(u, autocommit=True) as c:
                while not stop.is_set(): c.execute("select pg_stat_reset()"); time.sleep(.0005)
        h = held(u); t = threading.Thread(target=resets); t.start(); print("  something open since before, and the counts reset all the while"); print(show(page_press(u, PRESSES=5)), sizes(u), flush=True); stop.set(); t.join(); h.rollback(); h.close(); print("  let go of"); print(show(page_press(u, PRESSES=2)), sizes(u))
    if what == "other":
        o = fresh("oth"); h = held(o); stop = threading.Event()
        def reads(k):
            r = random.Random(k); all_ = [i for i, in q(u, "select id from skribl_posts")]
            with psycopg.connect(u, autocommit=True) as c:
                while not stop.is_set(): c.execute("select length(payload_json::text) from skribl_posts where id = any(%s)", (r.sample(all_, 8),)).fetchall()
        T = [threading.Thread(target=reads, args=(k,)) for k in range(3)]; [t.start() for t in T]
        print("  an id taken and kept in ANOTHER database of the server, three people reading ours without a rest"); print(show(page_press(u, PRESSES=4)), sizes(u), flush=True); stop.set(); [t.join() for t in T]; print("  nobody reading, the other one still open"); print(show(page_press(u, PRESSES=2)), sizes(u)); h.rollback(); h.close(); dropdb(o)
    if what == "backup":
        h = held(u, True); print("  a long look (a backup's snapshot) from before"); print(show(page_press(u, PRESSES=4)), sizes(u), flush=True); h.rollback(); h.close(); print("  over"); print(show(page_press(u, PRESSES=2)), sizes(u))
    print("  the same to the letter", letters(u) == was); dropdb(u)

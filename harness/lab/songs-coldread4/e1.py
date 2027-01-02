"""Something open since before (a hand on the database, an id taken): only tiny drawings; the newest one of 24 MB; each pressed four times."""
from base import *
def held(url):
    c = psycopg.connect(url); c.execute("select txid_current()"); return c
which = sys.argv[1]
if which == "tiny":
    u = fresh("tiny"); ids = bulk(u, [1100] * 9000); gone(u, [i for i in ids if i % 3]); q(u, "vacuum skribl_posts"); print("tiny: 9,000 of 1.5 KB, two in three taken back", sizes(u), flush=True)
    c = held(u); print("  with something open since before"); print(show(page_press(u, PRESSES=5, SPARE=1_000_000)), flush=True); print("  ", sizes(u)); c.rollback(); c.close()
    print("  let go of"); print(show(page_press(u, PRESSES=3, SPARE=1_000_000)), flush=True); print("  ", sizes(u))
if which == "newest":
    M = 1_000_000; u = fresh("newest"); ids = bulk(u, [300_000] * 20 + [1 * M] * 40 + [200_000] * 10 + [int(23.5 * M)]); gone(u, ids[20:60]); was = letters(u)
    print("the newest one of 23.5 MB, 40 MB of room under it", sizes(u), flush=True); c = held(u); print("  with something open since before"); print(show(page_press(u, PRESSES=4)), flush=True); print("  ", sizes(u)); c.rollback(); c.close()
    print("  let go of"); print(show(page_press(u, PRESSES=2)), flush=True); print("  ", sizes(u), "same to the letter", letters(u) == was)

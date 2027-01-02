"""Somebody has a transaction open since before (repeatable read, as a dump or a long look has), and the drawings are small, so each asking writes under a megabyte: is it ever seen that nothing let go of is room? How large does the table come?
creep.py <small drawing bytes> <how many> <empty MB>      (RIG_PG says which database; SECS_A_GO as the page: 2.0)"""
from common import *
n, many, mb = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
url = newdb("creep"); migrate(CHANGE, url)
g = put(url, [1_000_000] * mb); put(url, [n] * many); gone(url, g)
print("before", sizes(url), flush=True)
hold = psycopg.connect(url); hold.execute("set transaction isolation level repeatable read"); hold.execute("select count(*) from skribl_posts")
for press_ in range(int(os.environ.get("PRESSES", 2))):
    o = room_call(url); print(f"pressed ({press_ + 1}):", len(o), "askings;", o if len(o) < 12 or isinstance(o, str) else [o[:5], "...", o[-4:]], sizes(url), flush=True)
hold.rollback(); hold.close()
o = room_call(url); print("let go, pressed again:", len(o), o[-1], sizes(url), flush=True)

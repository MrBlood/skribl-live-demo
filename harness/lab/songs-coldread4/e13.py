"""One press, room alone, with an idle session that has read a drawing (READ COMMITTED, no id): every asking's own time, and every VACUUM's. e13.py <read|nobody> <new|old> [free: also leave the rows' own end empty]"""
from base import *
import base as _b
CODE = PAGE.replace("with app.test_request_context():\n    out = []", """import skribl.room as room
sw, was_ = [], room._sweep
def sweep_():
    t = time.monotonic(); r = was_(); sw.append((r, round(time.monotonic() - t, 2))); return r
room._sweep = sweep_
give_ = give_room_back; asks = []
def give_room_back(**k):
    t = time.monotonic(); g = give_(**k); asks.append((g["written"], g["waits"], round(time.monotonic() - t, 1))); return g
with app.test_request_context():
    out = []""").replace('print("@@" + json.dumps([out, e.get("bytes", 0), e.get("to_give", 0)]))', 'print("@@" + json.dumps([out, e.get("bytes", 0), e.get("to_give", 0), asks, sw]))')
_b.PAGE = CODE; who, tree = sys.argv[1], sys.argv[2]
u = fresh("idle"); ids = bulk(u, [400_000] * 200); gone(u, [i for n, i in enumerate(ids) if n % 8 >= 3], sweep=False); was = letters(u); c = psycopg.connect(u)
if who == "read": c.execute("select id, length(payload_json::text) from skribl_posts limit 1").fetchall()
z = sizes(u)["table"]; t = time.monotonic(); x = _b.page_press(u, tree=CHANGE if tree == "new" else COLD + "/wasttree")
if isinstance(x, str): print(x)
else: print(who, tree, f"{z} MB -> {sizes(u)['table']} MB in {time.monotonic() - t:.0f} s;", show(x), "\n   askings (written, waits, s):", x[3], "\n   sweeps (done, s):", x[4], "; the same", letters(u) == was)
c.rollback(); c.close(); dropdb(u)

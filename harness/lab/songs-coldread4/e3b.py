"""NOBODY THERE AT ALL, and a pool with several connections in it (as a site's is after a busy minute): how often does the button say that somebody had the database in use?
e3.py <connections in the pool> <times> [drawings] [bytes each]"""
from base import *
import base as _b
POOL = int(sys.argv[1]); TIMES = int(sys.argv[2]); N = int(sys.argv[3]) if len(sys.argv) > 3 else 120; SZ = int(sys.argv[4]) if len(sys.argv) > 4 else 500_000
CODE = PAGE.replace("with app.test_request_context():\n    out = []", """import skribl.room as room
was_, rounds = room._stuck, []
import time as _t
dead_ = []
def stuck_(s, commit):
    t = _t.monotonic(); r = was_(s, commit); rounds.append((r, round(_t.monotonic() - t, 2))); return r
room._stuck = stuck_
with app.test_request_context():
    from sqlalchemy.pool import QueuePool
    o_ = db.engine.pool; db.engine.pool = QueuePool(o_._creator, pool_size=int(os.environ["POOL"]), max_overflow=5, pre_ping=True, dialect=o_._dialect)
    cs = [db.engine.connect() for _ in range(int(os.environ["POOL"]))]
    [c.execute(sa.text("select 1")) for c in cs]; [c.close() for c in cs]
    pool_ = db.engine.pool.status()
    out = []""").replace('print("@@" + json.dumps([out, e.get("bytes", 0), e.get("to_give", 0)]))', 'print("@@" + json.dumps([out, e.get("bytes", 0), e.get("to_give", 0), rounds, pool_]))')
assert CODE.count("rounds") > 2
_b.PAGE = CODE
u0 = fresh("tpl"); ids = bulk(u0, [SZ] * N * 2); gone(u0, [i for i in ids if i % 2], sweep=False); q(u0, "vacuum (truncate off) skribl_posts"); name = u0.rsplit("/", 1)[1]; print("a table of", sizes(u0), "every other drawing taken back", flush=True); said = collections.Counter()
for go in range(TIMES):
    u = copydb(name, "p"); x = _b.page_press(u, POOL=POOL)
    if isinstance(x, str): print(x); break
    last = x[0][0][-1]; said[(last["waits"], last["still"])] += 1; r = x[3]
    print(f"go {go + 1}:", show(x).replace("\n", ""), "; asked whether stuck", len(r), "times,", sum(1 for a in r if a[1] > .45), "swept again,", sum(1 for a in r if a[0]), "said so;", x[4], flush=True); dropdb(u)
print(dict(said)); dropdb(u0)

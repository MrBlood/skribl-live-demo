"""Eight threads, each taking back a drawing with a song of its own in the same moment (let_go's connection of its own beside the one each has). The pool as it is (5 and 10 over), and as a host may have it: as many as its threads, none over."""
from kit import *
import statistics
warned = []
class H(logging.Handler):
    def emit(self, r): warned.append(r.getMessage())
logging.disable(logging.NOTSET); app.logger.addHandler(H()); app.logger.propagate = False; app.logger.setLevel(logging.WARNING)
def eight(rounds):
    took, codes = [], collections.Counter()
    for g in range(rounds):
        pids = [with_song(wav(f"{os.getpid()} {g} {i} {time.time()}", 300_000)) for i in range(8)]
        def one_(p):
            def f(): a = time.time(); r = delete(p); took.append(time.time() - a); return r
            return f
        for c in free([one_(p) for p in pids], .001, g): codes[c] += 1
    return took, codes
def said(what, t, c): print(f"{NAME:10} {what}: {dict(c)}, each took {statistics.median(t):.2f} s, longest {max(t):.2f}; songs nobody holds: {len(orphans())}; the log: {collections.Counter(warned).most_common(2)}", flush=True); warned.clear()
said(f"the pool as it is ({ENGINE.pool.size()} + {ENGINE.pool._max_overflow})", *eight(6))
size, over = (int(x) for x in os.environ.get("POOL", "1,0").split(","))
ENGINE.dispose(); P = type(ENGINE.pool); ENGINE.pool = P(ENGINE.pool._creator, pool_size=size, max_overflow=over, timeout=30, pre_ping=True, dialect=ENGINE.dialect)
said(f"a pool of {size} + {over}", *eight(1)); bye()

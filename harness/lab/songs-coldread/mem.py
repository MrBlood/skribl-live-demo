"""What one play costs the server: memory at its most, and time, by the size of the song."""
from lab import *
import resource, tracemalloc, gc
SIZE = int(os.environ.get("SIZE", "3000000")); N_AT_ONCE = int(os.environ.get("AT_ONCE", "1"))
with inside(): pid = with_song(wav("m", SIZE))
sid = sid_of(pid); gc.collect()
peak = lambda: resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
def reset():
    try: open("/proc/self/clear_refs", "w").write("5")
    except Exception as e: print("no reset", e)
def hwm():
    for l in open("/proc/self/status"):
        if l.startswith("VmHWM"): return int(l.split()[1]) / 1024
def rss():
    for l in open("/proc/self/status"):
        if l.startswith("VmRSS"): return int(l.split()[1]) / 1024
def go(tag):
    gc.collect(); reset(); was = rss(); t = time.time()
    def one_(): r = Asks(owner).c.get(f"/api/skribls/{sid}", base_url=BASE); assert r.status_code == 200, r.status_code
    ts = [threading.Thread(target=one_) for _ in range(N_AT_ONCE)]; [x.start() for x in ts]; [x.join() for x in ts]
    print(f"  {tag}: +{hwm() - was:.0f} MB at its most, {time.time() - t:.2f} s")
print(TREE.rsplit("/", 1)[-1], f"song {SIZE / 1e6:g} MB, {N_AT_ONCE} at once")
go("the first play"); go("the next"); go("the next")
N.SRV.shutdown()

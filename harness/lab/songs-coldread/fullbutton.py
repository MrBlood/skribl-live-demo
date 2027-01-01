"""The button over what the live site has (seventy-five drawings, some 3 MB of song each, twenty-five songs): memory, time, and how large the database is as it goes."""
from lab import *
import logging; logging.disable(logging.CRITICAL)
def status(k):
    for l in open("/proc/self/status"):
        if l.startswith(k): return int(l.split()[1]) // 1024
def size(): return round(one("select pg_database_size(current_database())")[0] / 1e6)
MANY, SONGS, SIZE = int(os.environ.get("MANY", "75")), int(os.environ.get("SONGS", "25")), int(os.environ.get("SIZE", "2200000"))
RAWS = [wav(f"f{i}", SIZE) for i in range(SONGS)]
with inside():
    for i in range(MANY): with_song(RAWS[i % SONGS], words=f"older {i}")
del RAWS
import gc; gc.collect(); open("/proc/self/clear_refs", "w").write("5"); was = status("VmRSS"); print("drawings", MANY, "songs", SONGS, "database", size(), "MB; memory", was, "MB")
at, said, peak = 0, [], 0
wal0 = one("select pg_wal_lsn_diff(pg_current_wal_lsn(), '0/0')")[0]
while True:
    t = time.time(); j = Asks(owner).ask("/running/songs", {"after": at}).get_json(); at = j["after"]; said.append((j["moved"], j["left"], round(time.time() - t, 2), size()))
    if not j["more"]: break
print("each go (moved, left, seconds, database MB):", said); print("memory at its most", status("VmHWM"), "MB (", was, "before )")
t = time.time(); r = Asks(owner).ask("/running/songs", {"tidy": True}).get_json(); print("given back", r, round(time.time() - t, 2), "s; database", size(), "MB; written to the log in all:", round((one("select pg_wal_lsn_diff(pg_current_wal_lsn(), '0/0')")[0] - wal0) / 1e6), "MB")
N.SRV.shutdown()
